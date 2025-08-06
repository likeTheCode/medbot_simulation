// card-script.js
const senderId = "student_" + Math.floor(Math.random() * 10000);
let selectedScenario = null;
let selectedRole = null;

document.addEventListener("DOMContentLoaded", () => {
    loadAllCardData();

    document.getElementById("start-btn").onclick = startSimulation;
    document.getElementById("send-btn").onclick = sendMessage;
    document.getElementById("btn-guidance").onclick = () => sendIntent("get_guidance");
    document.getElementById("btn-suggestion").onclick = () => sendIntent("get_suggestion");
});

// 先加载索引，再加载所有文件数据，合并成数组，分页展示
async function loadAllCardData() {
    try {
        const indexRes = await fetch("/static/data/index.json"); // 修改路径
        const index = await indexRes.json();

        const scenes = [];
        for (const f of index.scenes) {
            const res = await fetch(`/static/data/scenes/${f}`); // 修改路径
            const scene = await res.json();
            scenes.push(scene);
        }

        const roles = [];
        for (const f of index.personas) {
            const res = await fetch(`/static/data/personas/${f}`); // 修改路径
            const role = await res.json();
            roles.push(role);
        }

        paginate(scenes, document.getElementById("scenario-cards"), document.getElementById("scenario-pagination"), renderScenarioCard, "scenario");
        paginate(roles, document.getElementById("role-cards"), document.getElementById("role-pagination"), renderRoleCard, "role");

    } catch (err) {
        console.error("加载卡片数据失败:", err);
        alert("加载数据失败，请检查控制台");
    }
}

// 分页器
function paginate(items, container, pagination, renderFn, type, perPage = 6) {
    let page = 1;
    const total = Math.ceil(items.length / perPage);

    function renderPage() {
        container.innerHTML = "";
        const start = (page - 1) * perPage;
        const visible = items.slice(start, start + perPage);
        visible.forEach(item => renderFn(item, container));
        renderPagination();
    }

    function renderPagination() {
        pagination.innerHTML = "";
        for (let i = 1; i <= total; i++) {
            const btn = document.createElement("button");
            btn.textContent = i;
            if (i === page) btn.classList.add("active");
            btn.onclick = () => {
                page = i;
                renderPage();
            };
            pagination.appendChild(btn);
        }
    }

    renderPage();
}

// 场景卡片
function renderScenarioCard(scene, container) {
    const div = document.createElement("div");
    div.className = "card";

    // 创建标题
    const title = document.createElement("h3");
    title.className = "card-title";
    title.textContent = scene.title;

    // 创建设置
    const setting = document.createElement("p");
    setting.className = "card-setting";
    setting.textContent = `设置: ${scene.setting}`;

    // 创建对话类型
    const talkType = document.createElement("p");
    talkType.className = "card-talk-type";
    talkType.textContent = `对话类型: ${scene.talk_type}`;

    // 创建事件
    const event = document.createElement("p");
    event.className = "card-event";
    event.textContent = `事件: ${scene.event}`;

    // 创建频率
    const frequency = document.createElement("p");
    frequency.className = "card-frequency";
    frequency.textContent = `频率: ${scene.frequency}`;

    // 创建回合数
    const turnCount = document.createElement("p");
    turnCount.className = "card-turn-count";
    turnCount.textContent = `回合数: ${scene.turn_count.join(", ")}`;

    // 创建事件补充
    const eventSupplement = document.createElement("p");
    eventSupplement.className = "card-event-supplement";
    eventSupplement.textContent = `事件补充: ${scene.event_supplement}`;

    // 将元素添加到卡片中
    div.appendChild(title);
    div.appendChild(setting);
    div.appendChild(talkType);
    div.appendChild(event);
    div.appendChild(frequency);
    div.appendChild(turnCount);
    div.appendChild(eventSupplement);

    div.onclick = () => {
        selectedScenario = scene.id;
        markSelected(container, div);
    };
    container.appendChild(div);
}

// 角色卡片
function renderRoleCard(role, container) {
    const div = document.createElement("div");
    div.className = "card";

    // 创建身份
    const identity = document.createElement("h3");
    identity.className = "card-identity";
    identity.textContent = role.identity;

    // 创建姓名
    const name = document.createElement("p");
    name.className = "card-name";
    name.textContent = `姓名: ${role.name}`;

    // 创建年龄
    const age = document.createElement("p");
    age.className = "card-age";
    age.textContent = `年龄: ${role.age}`;

    // 创建性别
    const gender = document.createElement("p");
    gender.className = "card-gender";
    gender.textContent = `性别: ${role.gender}`;

    // 创建性格特征
    const personalityTraits = document.createElement("p");
    personalityTraits.className = "card-personality-traits";
    personalityTraits.textContent = `性格特征: ${role.personality_traits.join(", ")}`;

    // 将元素添加到卡片中
    div.appendChild(identity);
    div.appendChild(name);
    div.appendChild(age);
    div.appendChild(gender);
    div.appendChild(personalityTraits);

    div.onclick = () => {
        selectedRole = role.id;
        markSelected(container, div);
    };
    container.appendChild(div);
}
// 高亮选中卡片
function markSelected(container, selectedCard) {
    container.querySelectorAll(".card").forEach(card => card.classList.remove("selected"));
    selectedCard.classList.add("selected");
}

// 启动模拟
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
        .then(res => res.json())
        .then(data => {
            document.getElementById("chat-section").style.display = "block";
            const messages = data.messages || data.responses || [];
            messages.forEach(m => appendMessage("模拟患者", m.text));
        })
        .catch(err => {
            console.error("启动模拟失败：", err);
            appendMessage("系统", "启动失败，请检查后端服务。");
        });
}

// 用户发言
function sendMessage() {
    const input = document.getElementById("user-input");
    const text = input.value.trim();
    if (!text) return;

    appendMessage("你", text);
    input.value = "";

    fetch("/rasa/send_message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender_id: senderId, message: text })
    })
        .then(res => res.json())
        .then(data => {
            (data.responses || []).forEach(r => appendMessage("模拟患者", r.text));
        })
        .catch(err => {
            console.error("发送消息失败：", err);
            appendMessage("系统", "发送失败，请检查网络或 Rasa 服务。");
        });
}

// 请求提示
function sendIntent(intentName) {
    fetch("/rasa/send_message", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ sender_id: senderId, message: "/" + intentName })
    })
        .then(res => res.json())
        .then(data => {
            const box = document.getElementById("assistant-box");
            box.innerHTML = "";
            (data.responses || []).forEach(r => {
                box.innerHTML += `<p>${r.text}</p>`;
            });
        });
}

function appendMessage(sender, text) {
    const box = document.getElementById("chat-box");
    const msg = document.createElement("div");
    msg.innerHTML = `<strong>${sender}:</strong> ${text}`;
    box.appendChild(msg);
    box.scrollTop = box.scrollHeight;
}


// 示例：点击生成报告后显示隐藏区域
document.getElementById("btn-report").addEventListener("click", () => {
    const reportBox = document.getElementById("report-box");
    const reportTitle = document.getElementById("report-title");
    reportBox.style.display = "block";
    reportTitle.style.display = "block";
    reportBox.innerText = "（这里是生成的报告内容，例如对话总结、反馈建议等）";
});

// 示例：点击回退按钮
document.getElementById("btn-rollback").addEventListener("click", () => {
    // 你可以根据逻辑删除 chat-box 的最后一轮消息等
    alert("回退功能待实现，例如撤回上一步对话");
});

document.getElementById("btn-rollback").addEventListener("click", () => {
    const chatBox = document.getElementById("chat-box");
    if (dialogStack.length === 0) return;

    const last = dialogStack[dialogStack.length - 1];

    // 判断是否 AI 回复了
    if (last.bot) {
        // 删除最后两个 <p> 元素：用户 + AI
        chatBox.removeChild(chatBox.lastChild); // AI
        chatBox.removeChild(chatBox.lastChild); // 用户
    } else {
        // 只删除用户发言
        chatBox.removeChild(chatBox.lastChild);
    }

    dialogStack.pop();

    // 告诉后端回退
    fetch("/rollback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ step: last.bot ? 2 : 1 })  // 回退 1 或 2 步
    });
});