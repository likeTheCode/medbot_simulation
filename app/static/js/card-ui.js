// 卡片渲染与分页逻辑
export let selectedScenario = null;
export let selectedRole   = null;

export async function loadAllCardData() {
    try {
        const indexRes = await fetch("/static/data/index.json");
        const index = await indexRes.json();

        const scenes = [];
        for (const f of index.scenes) {
            const res = await fetch(`/static/data/scenes/${f}`);
            scenes.push(await res.json());
        }

        const roles = [];
        for (const f of index.personas) {
            const res = await fetch(`/static/data/personas/${f}`);
            roles.push(await res.json());
        }

        paginate(scenes, document.getElementById("scenario-cards"),
            document.getElementById("scenario-pagination"), renderScenarioCard, "scenario");

        paginate(roles, document.getElementById("role-cards"),
            document.getElementById("role-pagination"), renderRoleCard, "role");

    } catch (err) {
        console.error("加载卡片数据失败:", err);
        alert("加载数据失败，请检查控制台");
    }
}

// ----------------- 分页 -----------------
function paginate(items, container, pagination, renderFn, type, perPage = 6) {
    let page = 1;
    const total = Math.ceil(items.length / perPage);

    function renderPage() {
        container.innerHTML = "";
        const visible = items.slice((page - 1) * perPage, page * perPage);
        visible.forEach(item => renderFn(item, container));
        renderPagination();
    }

    function renderPagination() {
        pagination.innerHTML = "";
        for (let i = 1; i <= total; i++) {
            const btn = document.createElement("button");
            btn.textContent = i;
            btn.classList.toggle("active", i === page);
            btn.onclick = () => { page = i; renderPage(); };
            pagination.appendChild(btn);
        }
    }
    renderPage();
}

// ----------------- 场景卡片 -----------------
function renderScenarioCard(scene, container) {
    const div = document.createElement("div");
    div.className = "card";
    div.innerHTML = `
        <h3 class="card-title">${scene.title}</h3>
        <p class="card-setting">设置: ${scene.setting}</p>
        <p class="card-talk-type">对话类型: ${scene.talk_type}</p>
        <p class="card-event">事件: ${scene.event}</p>
        <p class="card-frequency">频率: ${scene.frequency}</p>
        <p class="card-turn-count">回合数: ${scene.turn_count.join(", ")}</p>
        <p class="card-event-supplement">事件补充: ${scene.event_supplement}</p>
    `;
    div.onclick = () => { selectedScenario = scene.id; markSelected(container, div); };
    container.appendChild(div);
}

// ----------------- 角色卡片 -----------------
function renderRoleCard(role, container) {
    const div = document.createElement("div");
    div.className = "card";
    div.innerHTML = `
        <h3 class="card-identity">${role.identity}</h3>
        <p class="card-name">姓名: ${role.name}</p>
        <p class="card-age">年龄: ${role.age}</p>
        <p class="card-gender">性别: ${role.gender}</p>
        <p class="card-personality-traits">性格特征: ${role.personality_traits.join(", ")}</p>
    `;
    div.onclick = () => { selectedRole = role.id; markSelected(container, div); };
    container.appendChild(div);
}

// ----------------- 高亮 -----------------
function markSelected(container, selectedCard) {
    container.querySelectorAll(".card").forEach(c => c.classList.remove("selected"));
    selectedCard.classList.add("selected");
}