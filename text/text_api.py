import requests
import json

url = "https://xiaoai.plus/v1/chat/completions"
headers = {
    "Content-Type": "application/json",
    "Authorization": "Bearer sk-WA9KfvMJHqyoTnP6LVe7afWIaCXhPetJ9LoJkyU7Rgtfg5NA"
}
data = {
    "model": "gpt-4",
    "messages": [
        {"role": "system", "content": "你是一个大语言模型机器人"},
        {"role": "user", "content": "你好"}
    ]
}

response = requests.post(url, headers=headers, json=data)
print(response.json())