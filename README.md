# 🎓 AI教育服务系统

基于 LangChain 的智能教育助手，提供作业批改和英语口语陪练功能。

## 功能特性

### 📝 作业批改
- 自动评分（0-100分）
- 识别语法、拼写、标点错误
- 指出优点和不足
- 提供改进建议
- 生成修改后的完整文本

### 💬 英语口语陪练
- 三个难度级别（初级/中级/高级）
- 自然对话交流
- 实时纠错和建议
- 保持对话上下文
- 鼓励式教学

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置通义千问 API Key

获取 API Key：https://dashscope.aliyun.com/

```bash
# Windows
set DASHSCOPE_API_KEY=sk-xxxxxx

# Linux/Mac
export DASHSCOPE_API_KEY=sk-xxxxxx
```

详细配置见 [QWEN_SETUP.md](QWEN_SETUP.md)

### 3. 启动服务

```bash
python app.py
```

服务将运行在 `http://localhost:8000`

### 4. 打开前端

在浏览器中打开 `index.html`

## API 接口

### 作业批改
```bash
POST /api/homework/grade
Content-Type: application/json

{
  "subject": "英语作文",
  "question": "Write about your favorite season",
  "answer": "My favorite season is summer..."
}
```

### 口语对话
```bash
POST /api/speaking/chat
Content-Type: application/json

{
  "user_id": "user_123",
  "message": "Hello, how are you?",
  "level": "intermediate"
}
```

### 重置对话
```bash
POST /api/speaking/reset/{user_id}
```

## 项目结构

```
edu/
├── homework_grader.py    # 作业批改 Agent
├── speaking_partner.py   # 口语陪练 Agent
├── app.py               # FastAPI 服务
├── index.html           # 前端页面
├── requirements.txt     # 依赖列表
└── README.md           # 说明文档
```

## 技术栈

- **LangChain**: AI Agent 框架
- **阿里云通义千问**: 大语言模型 (qwen-plus)
- **FastAPI**: 后端 API 框架
- **Pydantic**: 数据验证
- **Bootstrap 5**: 前端 UI

## 优势

✅ **成本低** - 比 OpenAI GPT-4 便宜 10 倍  
✅ **中文友好** - 对中文理解更好  
✅ **响应快** - 国内访问速度快  
✅ **无需翻墙** - 直接访问

## 使用示例

### 作业批改示例

**输入：**
```
科目：英语作文
题目：Write about your favorite season
答案：My favorite season is summer. Because I can go swimming and eat ice cream.
```

**输出：**
```json
{
  "score": 75,
  "strengths": ["主题明确", "句子简洁"],
  "errors": [
    {
      "location": "第一句",
      "correction": "避免用 'Because' 开头，应该用 'I like it because...'"
    }
  ],
  "suggestions": "可以增加更多细节描述，使用更丰富的词汇",
  "corrected_text": "My favorite season is summer. I like it because I can go swimming and eat ice cream..."
}
```

### 口语对话示例

**User:** Hello! I want to practice English speaking.

**AI:** Hi there! I'm so glad you want to practice with me! What topics are you interested in talking about today? We could discuss hobbies, travel, daily life, or anything else you'd like!

**User:** I very like play basketball on weekend.

**AI:** That's great! I can see you enjoy basketball! Just a small correction: we say "I really like playing basketball on weekends" or "I really like to play basketball on weekends." 

So, how long have you been playing basketball? Do you play with friends or in a team?

## 扩展功能

可以添加的功能：
- 语音输入/输出（集成 Whisper + TTS）
- 作业历史记录
- 学习进度追踪
- 多学科支持（数学、物理等）
- 个性化学习建议

## 注意事项

1. 需要有效的阿里云 DashScope API Key
2. 推荐使用 qwen-plus 模型（性能和成本平衡）
3. 生产环境建议添加用户认证
4. 建议添加请求限流和缓存

## License

MIT
