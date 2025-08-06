# actions.py
import os
from openai import OpenAI
import re
import traceback
import logging
import requests

from typing import Any, Dict, List, Text, Tuple

from rasa_sdk import Action, Tracker
from rasa_sdk.executor import CollectingDispatcher
from rasa_sdk.events import Restarted, SlotSet, UserUtteranceReverted

from .prompt_builder import build_prompt, build_guidance_repoter
# -----------------------------------------
# 全局初始化，只执行一次
client = OpenAI(
    api_key="sk-WA9KfvMJHqyoTnP6LVe7afWIaCXhPetJ9LoJkyU7Rgtfg5NA",
    base_url="https://xiaoai.plus/v1"
)
# -----------------------------------------
logger = logging.getLogger(__name__)
# -----------------------------------------
def get_dialogue_history(tracker: Tracker) -> str:
    """提取对话历史：Student: ... / Patient: ..."""
    history = []
    for e in tracker.events:
        if e.get("event") == "user"and not e.get("metadata", {}).get("hidden"):
            history.append(f"Student: {e.get('text')}")
        elif e.get("event") == "bot"and not e.get("metadata", {}).get("hidden"):
            history.append(f"interlocutor: {e.get('text')}")
    return "\n".join(history)

# ------------------------------------------------------------------
# 1. 结束对话
class ActionEndSimulation(Action):
    def name(self) -> Text:
        return "action_end_simulate"

    def run(
            self,
            dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any],
    ) -> List[Dict[Text, Any]]:
        # Restarted 会把整段对话历史清空，相当于新建会话
        return [Restarted()]

# ------------------------------------------------------------------
# 2. 模拟对话主响应
def split_llm_response(text: str) -> Tuple[str, str, str]:
    family_reply = ""  # 家属模拟语言部分
    analysis = ""      # 对上一轮对话的评析
    guidance = ""      # 针对医学生的沟通指导

    # 清理文本：去除多余空行和前后空格
    def clean(t: str) -> str:
        return re.sub(r'\n{2,}', '\n', t.strip())

    # 尝试提取【家属模拟】到【上一轮会话评析】之间的文本
    m_family = re.search(r"【家属模拟】([\s\S]*?)【上一轮会话评析】", text)
    if m_family:
        family_reply = clean(m_family.group(1))
    else:
        # 如果没有标明【家属模拟】，但存在【上一轮会话评析】，截断前半部分
        if "【上一轮会话评析】" in text:
            family_reply = clean(text.split("【上一轮会话评析】")[0])
        else:
            # 如果都没有，就整个作为模拟语言
            family_reply = clean(text)

    # 尝试提取【上一轮会话评析】到【指导】之间的内容
    m_analysis = re.search(r"【上一轮会话评析】([\s\S]*?)【指导】", text)
    if m_analysis:
        analysis = clean(m_analysis.group(1))

    # 提取【指导】后的所有内容
    m_guidance = re.search(r"【指导】([\s\S]*)", text)
    if m_guidance:
        guidance = clean(m_guidance.group(1))

    return family_reply, analysis, guidance

class ActionLLMReply(Action):
    def name(self) -> Text:
        return "action_llm_reply"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker,
            domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        scenario_id = tracker.get_slot("scenario_id")
        role_id = tracker.get_slot("role_id")
        dialogue_history = get_dialogue_history(tracker)
        prompt = build_prompt(scenario_id, role_id, dialogue_history)

        try:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                timeout=60
            )
            llm_response = response.choices[0].message.content or ""
        except Exception as e:
            llm_response = f"[LLM 错误] {e}"

        family_reply, analysis, guidance = split_llm_response(llm_response)
        dispatcher.utter_message(text=family_reply)

        return [
            SlotSet("analysis", analysis),
            SlotSet("guidance", guidance)
        ]
# ------------------------------------------------------------------
# 3. 生成报告
class ActionGenerateReport(Action):
    def name(self) -> Text:
        return "action_generate_report"

    def run(self, dispatcher: CollectingDispatcher,
            tracker: Tracker, domain: Dict[Text, Any]) -> List[Dict[Text, Any]]:

        scenario_id = tracker.get_slot("scenario_id")
        role_id = tracker.get_slot("role_id")
        dialogue_history = get_dialogue_history(tracker)
        prompt = build_guidance_repoter(scenario_id, role_id, dialogue_history)

        try:
            response = client.chat.completions.create(
                model="gpt-4",
                messages=[{"role": "user", "content": prompt}],
                timeout=60
            )
            llm_text = response.choices[0].message.content.strip()
        except Exception as e:
            logger.exception("LLM 调用失败: %s", e)
            llm_text = "(报告生成失败，请稍后重试)"

        return [SlotSet("report", llm_text)]

# ------------------------------------------------------------------
# 4. 回退
# RASA_URL = "http://localhost:5005"
class ActionRollbackLastTurn(Action):
    def name(self):
        return "action_rollback_last_turn"

    def run(self, dispatcher: CollectingDispatcher, tracker: Tracker, domain: dict):
        sender_id = tracker.sender_id
        # 获取当前 tracker 事件列表
        resp = requests.get(f"http://localhost:5005/conversations/{sender_id}/tracker")
        resp.raise_for_status()
        events = resp.json().get("events", [])

        # 从后往前找到最近一轮 user+bot 事件，删除
        # 简单示例：倒序删除最近出现的最后两个 user+bot 事件
        count = 0
        new_events = []
        for e in reversed(events):
            if count < 2 and e.get("event") in ["user", "bot"]:
                count += 1
                continue
            new_events.insert(0, e)

        return []