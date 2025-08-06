运行
rasa init --no-prompt
```angular2html
medcomm_ai_project/
├── app/                        # Flask 前端交互与页面逻辑
│   ├── static/                 # 静态资源（CSS, JS, 图标）
│   ├── templates/              # HTML 模板（Jinja2）
│   ├── routes.py               # 路由与业务逻辑
│   ├── api_client.py           # 向 Rasa 发消息的逻辑
│   └── __init__.py             # Flask app 初始化
│
├── rasa/                  # Rasa 项目根目录
│   ├── actions/                # 自定义动作（LLM调用点）
│   │   ├── actions.py          # 调用LLM生成回复/点评/安抚
│   │   └── prompts/            # 系统提示词（按功能分类）
│   ├── data/                   # 训练数据
│   │   ├── nlu.yml
│   │   ├── rules.yml
│   │   ├── stories.yml
│   │   └── dict/
│   ├── models/                 # 模型目录
│   ├── domain.yml              # 槽位、意图、动作、响应定义
│   ├── config.yml              # 管道与策略配置
│   └── endpoints.yml           # 自定义动作等服务地址
│
├── scenarios/                  # 场景与角色数据（JSON/DB）
│   ├── scenarios.json          # 场景列表与结构
│   └── roles.json              # 角色画像
│
├── tests/                      # 单元测试与LLM提示词测试
│
├── run.py                      # 项目启动入口（启动 Flask）
├── requirements.txt            # 依赖包列表
└── README.md                   # 项目说明文档
```

| 模块目录               |  功能说明                    |
|--------------------|--------------------------|
| `app/`             | 用户界面，发送消息到Rasa，显示LLM反馈结果 |
| `rasa_core/`       | 对话管理逻辑，意图识别、对话策略、LLM调用   |
| `scenarios/`       | 预设教学素材：角色画像与场景配置         |
| `actions/prompts/` | 存放LLM系统提示词模板，便于统一管理与微调   |
| `tests/`           | 测试各模块和LLM生成质量，辅助调试与校对    |
