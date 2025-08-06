
// chat-ui.js
// 聊天区按钮与交互逻辑

import { selectedScenario, selectedRole } from "./card-ui.js";

const senderId = "student_" + Math.floor(Math.random() * 10000);
const dialogStack = [];   // 用于回退
let lastBotMsg = false;

export function initChatUI() {
    document.getElementById("start-btn").onclick   = startSimulation;
    document.getElementById("send-btn").onclick    = sendMessage;
    document.getElementById("btn-report").onclick  = showReport;
    document.getElementById("btn-rollback").onclick = rollbackLocal;
}

// --------------- 启动 ---------------
function startSimulation() {
    if (!selectedScenario || !selectedRole) {
        alert("请选择场景和角色！");
        return;
    }

    fetch("/rasa/trigger_context", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ scenario_id: selectedScenario, role_id: selectedRole, sender_id: senderId })
    })
        .then(r => r.json())
        .then(async data => {
            document.getElementById("chat-section").style.display = "block";
            (data.rasa_response || []).forEach(m => {
                appendMessage("模拟患者", m.text);
            });

            // 等上下文触发完成后再拉取槽值
            await fetchSlotValues(senderId);
        })
        .catch(err => {
            console.error(err);
            appendMessage("系统", "启动失败，请检查后端服务。");
        });
}
// --------------- 发消息 ---------------
function sendMessage() {
    const input = document.getElementById("user-input");
    const text = input.value.trim();
    if (!text) return;

    appendMessage("你", text);
    dialogStack.push({ sender: "user", text });

    lastBotMsg = false;

    fetch("/rasa/send_message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender_id: senderId, message: text })
    })
        .then(r => r.json())
        .then(data => {
            const replies = data.responses || [];
            replies.forEach(r => {
                if (r && r.text) {
                    appendMessage("模拟患者", r.text);
                    dialogStack.push({ sender: "bot", text: r.text });
                    lastBotMsg = true;
                }
            });
            fetchSlotValues(senderId);
        })
        .catch(err => {
            console.error("请求失败", err);
            appendMessage("系统", "发送失败，请检查网络或 Rasa 服务。");
        });

    input.value = "";
}
// --------------- 报告 ---------------
document.getElementById("btn-report").addEventListener("click", async () => {
    try {
        const resp = await fetch("/rasa/generate_report", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ sender_id: senderId })
        });   // ← 注意这里把 .then() 去掉了

        if (!resp.ok) {
            throw new Error(`HTTP ${resp.status}`);
        }

        const { report } = await resp.json();
        document.getElementById("report-box").innerText = report || "暂无报告";
        showReport();
    } catch (err) {
        console.error("获取报告失败：", err);
        document.getElementById("report-box").innerText = "报告生成失败，请稍后重试";
        showReport();
    }
});
function showReport() {
    document.getElementById("report-box").style.display = "block";
    document.getElementById("report-title").style.display = "block";
}
// --------------- 回退 ---------------

document.getElementById("btn-rollback").addEventListener("click", async () => {
    const res = await fetch("/rasa/rollback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender_id: senderId })
    });

    const data = await res.json();
    if (data.status === "ok") {
        rollbackLocal();
    } else {
        alert("回退失败：" + (data.error || "未知错误"));
    }
});

function rollbackLocal() {
    const chatBox = document.getElementById("chat-box");

    // 假设 dialogStack 里每条消息是 { sender: "user"|"bot", text: "..."}
    if (dialogStack.length === 0) return;

    // 先删除最后一条消息
    let last = dialogStack.pop();
    chatBox.removeChild(chatBox.lastChild);

    // 如果最后一条是 bot，继续删它对应的 user 消息（因为一轮是 user+bot）
    if (last.sender === "bot" && dialogStack.length > 0 && dialogStack[dialogStack.length - 1].sender === "user") {
        dialogStack.pop();
        chatBox.removeChild(chatBox.lastChild);
    }
}
// --------------- 追加消息 ---------------
function appendMessage(sender, text) {
    const box = document.getElementById("chat-box");
    const div = document.createElement("div");
    div.innerHTML = `<strong>${sender}:</strong> ${text}`;
    box.appendChild(div);
    box.scrollTop = box.scrollHeight;
}

// --------------- 获取槽值信息和展示一、展示二 ---------------
async function fetchSlotValues(senderId) {
    try {
        const response = await fetch(`http://localhost:5005/conversations/${senderId}/tracker`);
        const data = await response.json();

        const analysis = data.slots.analysis || "";
        const guidance = data.slots.guidance || "";

        updateAnalysisUI(analysis);
        updateGuidanceUI(guidance);
    } catch (err) {
        console.error("获取槽值失败：", err);
    }
}

function updateAnalysisUI(text) {
    document.getElementById("assistant-box").innerText = text || "";
}

function updateGuidanceUI(text) {
    document.getElementById("summary-box").innerText = text || "";
}