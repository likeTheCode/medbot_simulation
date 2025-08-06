# app/routes/main_routes.py
from flask import Blueprint, request, jsonify, render_template
import requests
from app.rasa_client import set_slots_and_trigger_rasa  # 注意路径变化

main = Blueprint("main", __name__)
RASA_URL = "http://localhost:5005"  # 放在这里，方便统一配置

# --------------------------------------------------
# 页面首页
@main.route("/")
def index():
    return render_template("index.html")

# --------------------------------------------------
# 设置上下文（场景 + 角色）
@main.route("/rasa/trigger_context", methods=["POST"])
def trigger_context():
    data = request.json
    scenario_id = data.get("scenario_id")
    role_id = data.get("role_id")
    sender_id = data.get("sender_id")

    if not scenario_id or not role_id or not sender_id:
        return jsonify({"error": "Missing fields"}), 400

    success, rasa_response = set_slots_and_trigger_rasa(sender_id, scenario_id, role_id)
    if not success:
        return jsonify({"error": "Failed to trigger Rasa"}), 500

    return jsonify({"status": "success", "rasa_response": rasa_response})

# --------------------------------------------------
# 发送用户消息给 Rasa
@main.route("/rasa/send_message", methods=["POST"])
def rasa_send_message():
    data = request.json
    sender_id = data.get("sender_id")
    message = data.get("message")
    if not sender_id or not message:
        return jsonify({"error": "Missing sender_id or message"}), 400

    try:
        rasa_res = requests.post(
            f"{RASA_URL}/webhooks/rest/webhook",
            json={"sender": sender_id, "message": message},
            timeout=60
        )
        rasa_res.raise_for_status()
    except requests.exceptions.RequestException as e:
        return jsonify({"error": "无法连接 Rasa", "detail": str(e)}), 503

    responses = rasa_res.json()
    custom = next((r["custom"] for r in responses if "custom" in r), {})
    return jsonify({
        "responses": responses,
        "analysis": custom.get("analysis"),
        "guidance": custom.get("guidance")
    })

@main.route("/rasa/conversations/<sender_id>/tracker", methods=["GET"])
def get_tracker(sender_id):
    rasa_url = f"http://localhost:5005/conversations/{sender_id}/tracker"
    r = requests.get(rasa_url)
    if r.status_code != 200:
        return jsonify({"error": "Failed to get tracker from Rasa"}), 500
    return jsonify(r.json())

# 生成报告
@main.route("/rasa/generate_report", methods=["POST"])
def generate_report():
    data = request.json
    sender_id = data.get("sender_id")
    if not sender_id:
        return jsonify({"error": "sender_id missing"}), 400

    # 1. 让 Rasa 执行 action
    exec_url = f"{RASA_URL}/conversations/{sender_id}/execute"
    r = requests.post(exec_url, json={"name": "action_generate_report"}, timeout=60)
    if r.status_code != 200:
        return jsonify({"error": "action failed"}), 500

    # 2. 立即把最新 report 槽回给前端
    tracker = requests.get(f"{RASA_URL}/conversations/{sender_id}/tracker").json()
    report = tracker.get("slots", {}).get("report", "")
    return jsonify({"report": report})


# 回退
@main.route("/rasa/rollback", methods=["POST"])
def rollback():
    data = request.json
    sender_id = data.get("sender_id")
    if not sender_id:
        return jsonify({"error": "Missing sender_id"}), 400

    try:
        # 1. 拉取完整 tracker
        resp = requests.get(f"{RASA_URL}/conversations/{sender_id}/tracker")
        resp.raise_for_status()
        events = resp.json().get("events", [])

        # 2. 找最后一轮 user + bot
        last_user_idx = None
        for i in reversed(range(len(events))):
            if events[i].get("event") == "user" and not events[i].get("metadata", {}).get("hidden"):
                last_user_idx = i
                break
        if last_user_idx is None:
            return jsonify({"error": "No user event"}), 400

        last_bot_idx = None
        for j in range(last_user_idx + 1, len(events)):
            if events[j].get("event") == "bot" and not events[j].get("metadata", {}).get("hidden"):
                last_bot_idx = j
                break

        # 3. 就地打 hidden 标记
        for idx in (last_user_idx, last_bot_idx):
            if idx is not None:
                meta = events[idx].setdefault("metadata", {})
                meta["hidden"] = True

        # 4. 整表 PUT 回 Rasa
        put_resp = requests.put(
            f"{RASA_URL}/conversations/{sender_id}/tracker/events",
            json=events
        )
        put_resp.raise_for_status()

        return jsonify({"status": "ok"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500