from langchain_community.chat_models import ChatTongyi
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser
from pydantic import BaseModel, Field
from typing import List
import os

class HomeworkFeedback(BaseModel):
    score: int = Field(description="分数 0-100")
    strengths: List[str] = Field(description="优点列表")
    errors: List[dict] = Field(description="错误列表，包含 location 和 correction")
    suggestions: str = Field(description="改进建议")
    corrected_text: str = Field(description="修改后的完整文本")

class HomeworkGrader:
    def __init__(self, api_key: str = None, model: str = "qwen-plus"):
        # 使用通义千问
        self.llm = ChatTongyi(
            model=model,  # qwen-plus, qwen-turbo, qwen-max
            dashscope_api_key=api_key or os.getenv("DASHSCOPE_API_KEY"),
            temperature=0.3
        )
        self.parser = PydanticOutputParser(pydantic_object=HomeworkFeedback)
        
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", """你是一位经验丰富的教师，负责批改学生作业。

{format_instructions}

批改要求：
1. 指出语法、拼写、标点错误
2. 评估内容质量、逻辑性、创意性
3. 给出具体的改进建议
4. 提供修改后的完整文本
5. 打分要公正，有理有据"""),
            ("user", """科目：{subject}
题目：{question}
学生答案：
{answer}

请批改这份作业。""")
        ])
        
        self.chain = self.prompt | self.llm | self.parser
    
    def grade(self, subject: str, question: str, answer: str) -> HomeworkFeedback:
        return self.chain.invoke({
            "format_instructions": self.parser.get_format_instructions(),
            "subject": subject,
            "question": question,
            "answer": answer
        })

# 使用示例
if __name__ == "__main__":
    # 设置 API Key: export DASHSCOPE_API_KEY=your-api-key
    grader = HomeworkGrader()
    
    result = grader.grade(
        subject="英语作文",
        question="Write about your favorite season",
        answer="My favorite season is summer. Because I can go swimming and eat ice cream. The weather is very hot but I like it."
    )
    
    print(f"分数: {result.score}/100")
    print(f"优点: {', '.join(result.strengths)}")
    print(f"错误: {len(result.errors)} 处")
    print(f"建议: {result.suggestions}")
