from rasa_sdk import Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.interfaces import Action
from rasa_sdk.events import UserUttered, BotUttered
from typing import Dict, Any, List

class DummyDispatcher:
    def __init__(self):
        self.messages = []

    def utter_message(self, text: str = None, **kwargs):
        self.messages.append(text)

# 构造模拟 tracker
events = [
    {"event": "user", "text": "你好，我是医生"},
    {"event": "bot", "text": "你好，我是患者，我现在呼吸困难"},
    {"event": "user", "text": "请问你现在感觉怎么样？"},
]
tracker = Tracker(sender_id="test", slots={}, latest_message={}, events=events, paused=False, followup_action=None, active_loop={}, latest_action_name=None)

dispatcher = DummyDispatcher()
action = ActionGenerateGuidance()  # 或 ActionGenerateHint()
action.run(dispatcher, tracker, {})

for msg in dispatcher.messages:
    print("LLM Output:", msg)
