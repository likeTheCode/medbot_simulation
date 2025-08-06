import requests
# rasa_client.py
RASA_BASE = "http://localhost:5005"

def set_slots_and_trigger_rasa(sender_id, scenario_id, role_id):
    events_url = f"http://localhost:5005/conversations/{sender_id}/tracker/events"

    for slot_name, slot_value in {
        "scenario_id": scenario_id,
        "role_id": role_id
    }.items():
        r = requests.post(events_url, json={
            "event": "slot",
            "name": slot_name,
            "value": slot_value
        })
        if r.status_code != 200:
            return False, []

    # 发送启动意图 __start__
    message_url = "http://localhost:5005/webhooks/rest/webhook"
    r = requests.post(message_url, json={
        "sender": sender_id,
        "message": "__start__"
    })
    if r.status_code != 200:
        return False, []

    return True, r.json()
