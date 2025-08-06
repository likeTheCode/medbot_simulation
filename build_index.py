import os
import json

def build_index(folder, key):
    # 列出目录中所有 .json 文件名
    files = [f for f in os.listdir(folder) if f.endswith(".json")]
    return {key: files}

if __name__ == "__main__":
    # 确保data文件夹名正确，下面按你的实际情况写
    index = {}
    index.update(build_index("data/scenes", "scenes"))
    index.update(build_index("data/personas", "personas"))

    # 写入 index.json 到 data 目录下
    os.makedirs("app/static/data", exist_ok=True)
    with open("app/static/data/index.json", "w", encoding="utf-8") as f:
        json.dump(index, f, ensure_ascii=False, indent=2)

    print("索引生成完成，保存在 data/index.json")
