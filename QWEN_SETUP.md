# 通义千问配置指南

## 获取 API Key

1. 访问阿里云 DashScope：https://dashscope.aliyun.com/
2. 登录/注册账号
3. 进入控制台 → API-KEY 管理
4. 创建新的 API Key

## 设置环境变量

### Windows
```bash
set DASHSCOPE_API_KEY=sk-xxxxxx
```

### Linux/Mac
```bash
export DASHSCOPE_API_KEY=sk-xxxxxx
```

### 或在代码中直接设置
```python
# app.py
API_KEY = "sk-xxxxxx"
```

## 可用模型

| 模型 | 特点 | 价格 |
|------|------|------|
| qwen-turbo | 快速响应 | 便宜 |
| qwen-plus | 平衡性能 | 中等 |
| qwen-max | 最强能力 | 较贵 |

## 修改模型

在 `app.py` 中修改：
```python
grader = HomeworkGrader(api_key=API_KEY, model="qwen-max")  # 改为 qwen-max
```

## 价格对比

| 模型 | 输入 | 输出 |
|------|------|------|
| qwen-turbo | ¥0.003/千tokens | ¥0.006/千tokens |
| qwen-plus | ¥0.004/千tokens | ¥0.012/千tokens |
| qwen-max | ¥0.04/千tokens | ¥0.12/千tokens |

比 OpenAI GPT-4 便宜约 10 倍！

## 测试连接

```python
from langchain_community.chat_models import ChatTongyi
import os

llm = ChatTongyi(
    model="qwen-plus",
    dashscope_api_key=os.getenv("DASHSCOPE_API_KEY")
)

response = llm.predict("你好")
print(response)
```
