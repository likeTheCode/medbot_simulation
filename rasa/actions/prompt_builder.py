# prompt_builder.py
import os
import json

def read_file_content(file_path: str) -> str:
    """读取文件内容"""
    try:
        print(f"尝试读取文件: {file_path}")
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
            print(f"读取成功，内容前100字: {content[:100]}...")
            return content
    except FileNotFoundError:
        print("文件未找到")
        return ""
    except Exception as e:
        print(f"读取错误: {e}")
        return ""

def describe_role(role_json: dict) -> str:
    """将角色信息转换为自然语言描述"""
    desc = (
        f"你是一名“{role_json.get('identity')}”，名叫{role_json.get('name')}，"
        f"{role_json.get('age')}岁，性别为{role_json.get('gender')}。\n"
        f"性格特点：{'、'.join(role_json.get('personality_traits', []))}。\n"
        f"背景信息：学历为{role_json['background'].get('education')}，医学知识水平为{role_json['background'].get('medical_knowledge')}，家庭收入水平为{role_json['background'].get('household_income_level')}。\n"
        f"补充说明：{role_json.get('notes')}"
    )
    return desc

def describe_scene(scene_json: dict) -> str:
    """将场景信息转换为自然语言描述"""
    desc = (
        f"当前场景是“{scene_json.get('title')}”，地点在{scene_json.get('setting')}。\n"
        f"发生的事件是：{scene_json.get('event')}（{scene_json.get('event_supplement')}）。\n"
        f"沟通类型为“{scene_json.get('talk_type')}”，沟通目标是：{scene_json.get('task_goal')}。"
    )
    return desc

def extract_prompt_components(scenario_id,role_id):

    # 定位数据路径
    current_dir = os.path.dirname(os.path.abspath(__file__))
    base_dir = os.path.join(current_dir, '../../app/static/data')
    scenarios_dir = os.path.join(base_dir, 'scenes')
    personas_dir = os.path.join(base_dir, 'personas')

    scenario_path = os.path.join(scenarios_dir, f"{scenario_id}.json")
    role_path = os.path.join(personas_dir, f"{role_id}.json")

    # 读取数据
    scenario_data = json.loads(read_file_content(scenario_path))
    role_data = json.loads(read_file_content(role_path))

    return scenario_data, role_data

def build_prompt(scenario_id,role_id,dialogue_history) -> str:
    """
    构造完整的 Prompt，返回字符串
    """
    scenario_data, role_data = extract_prompt_components(scenario_id,role_id)

    # 转换为文本
    scenario_text = describe_scene(scenario_data)
    role_text = describe_role(role_data)

    print(scenario_text, role_text, dialogue_history)
    prompt = f"""
        {role_text}
        {scenario_text}
        你现在将参与一场医患沟通模拟，你的任务是**模拟出符合你身份与情绪状态的自然语言对话行为**，制造出一定的情绪挑战，以帮助医学生训练应对突发场景。
        请务必注意：
        - 你的语言必须贴合角色特点：表达焦虑、急躁、可能有误解、听不清、容易重复等。
        - 可以在适当时候制造情绪对抗、冲突，但请保持真实，不要刻意夸张。
        - 医学生的话可能存在冷漠、语焉不详、态度不当等问题，你要据此真实反馈。
        - 请务必**保持对话语境的一致性和上下文记忆**。
        
        以下是医学生与你的对话记录：
        
        {dialogue_history}
        
        请你输出以下三部分内容：
        【家属模拟】（模拟作为角色的自然回应，注意语气、情绪、语言节奏）  
k        【上一轮会话评析】（从患者角度评价医学生的话术是否合适，有无冒犯、模糊表达、缺乏安慰等）  
        【指导】（针对医学生上一轮，提供一个“更优表达”的句式，语言应温和、清晰、有安抚性）
    """
    return prompt

def build_guidance_repoter(scenario_id,role_id,dialogue_history) -> str:
    scenario_data, role_data = extract_prompt_components(scenario_id,role_id)
    # 转换为文本
    scenario_text = describe_scene(scenario_data)
    role_text = describe_role(role_data)
    prompt = f"""
    【医患沟通模拟报告】\n\n"
        f"场景信息：\n{scenario_text}\n\n"
        f"角色信息：\n{role_text}\n\n"
        f"对话记录：\n{dialogue_history}\n\n"
        "请按以下结构输出完整报告：\n"
        "1.【总结】用 2–3 句话概括本次对话流程与关键节点。\n"
        "2.【评估】从患者角度评价医学生在“共情、清晰、专业、态度”四项的表现，每项一句话。\n"
        "3.【建议】针对不足给出 2 条可操作的改进建议，并示范一句更优表达。\n"
        "要求：中文、条理清晰、总字数 50 字。
    """
    print(prompt)
    return (prompt)



if __name__ == "__main__":
    # 示例参数
    test_scenario_id = "sence_3"
    test_role_id = "personas_3"
    test_dialogue_history = """
医学生：您好，我是今天负责接诊的实习医生，您感觉哪里不舒服呢？
患者：我也说不清楚，就是感觉胸口闷，心里慌。
医学生：这种情况大概持续多久了？
患者：有个把星期了吧，有时候严重，有时候还好。
"""

    prompt = build_prompt(test_scenario_id, test_role_id, test_dialogue_history)
    print("========= 模拟对话 Prompt =========")
    print(prompt)

    print("\n========= 指导报告 Prompt =========")
    report = build_guidance_repoter(test_scenario_id, test_role_id, test_dialogue_history)
    print(report)