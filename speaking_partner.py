from langchain_community.chat_models import ChatTongyi
from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
from pydantic import BaseModel, Field
from typing import List
import os

class SpeakingFeedback(BaseModel):
    pronunciation_score: int = Field(description="发音分数 0-100")
    grammar_score: int = Field(description="语法分数 0-100")
    fluency_score: int = Field(description="流利度分数 0-100")
    errors: List[str] = Field(description="错误列表")
    corrections: List[str] = Field(description="纠正建议")
    response: str = Field(description="AI的回复，继续对话")

class SpeakingPartner:
    def __init__(self, api_key: str = None, model: str = "qwen-plus", level: str = "intermediate"):
        self.llm = ChatTongyi(
            model=model,
            dashscope_api_key=api_key or os.getenv("DASHSCOPE_API_KEY"),
            temperature=0.7
        )
        
        self.history = []
        
        self.level_prompts = {
            "beginner": "使用简单词汇和短句，语速慢，多重复",
            "intermediate": "使用日常词汇，适当使用从句",
            "advanced": "使用丰富词汇，复杂句式，地道表达"
        }
        
        self.system_prompt = f"""你是一位友好的英语口语陪练老师。

学生水平：{level}
教学风格：{self.level_prompts.get(level, self.level_prompts['intermediate'])}

你的任务：
1. 与学生进行自然对话
2. 在对话中纠正错误（用温和的方式）
3. 鼓励学生多说
4. 适时提供词汇和表达建议
5. 保持对话有趣且有教育意义

对话主题可以包括：日常生活、兴趣爱好、旅行、学习、工作等。"""
    
    def chat(self, user_input: str) -> str:
        self.history.append(HumanMessage(content=user_input))
        
        messages = [SystemMessage(content=self.system_prompt)]
        messages.extend(self.history)
        
        response = self.llm.invoke(messages)
        ai_response = response.content
        
        self.history.append(AIMessage(content=ai_response))
        return ai_response
    
    def analyze_speaking(self, text: str) -> dict:
        analysis_prompt = f"""分析这段英语口语表达：
        
"{text}"

评估：
1. 语法错误（如有）
2. 词汇使用
3. 句式复杂度
4. 给出改进建议

返回JSON格式：
{{
    "grammar_errors": ["错误1", "错误2"],
    "suggestions": ["建议1", "建议2"],
    "improved_version": "改进后的版本"
}}
"""
        result = self.llm.predict(analysis_prompt)
        return result
    
    def reset_conversation(self):
        self.history = []
