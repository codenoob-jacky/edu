from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
from homework_grader import HomeworkGrader
from speaking_partner import SpeakingPartner
import dashscope
import base64
import os

app = FastAPI(title="教育服务系统")

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 初始化Agent - 使用通义千问
API_KEY = "sk-884658c702be4fb28ea9fd6204908690"
dashscope.api_key = API_KEY
grader = HomeworkGrader(api_key=API_KEY, model="qwen-plus")
speaking_partners = {}  # 存储每个用户的对话实例

# 请求模型
class HomeworkRequest(BaseModel):
    subject: str
    question: str
    answer: str

class SpeakingRequest(BaseModel):
    user_id: str
    message: str
    level: Optional[str] = "intermediate"

class AnalysisRequest(BaseModel):
    text: str

# 图像OCR识别接口
@app.post("/api/homework/ocr")
async def ocr_image(file: UploadFile = File(...)):
    try:
        image_data = await file.read()
        image_base64 = base64.b64encode(image_data).decode('utf-8')
        
        # 使用通义千问VL进行OCR
        from dashscope import MultiModalConversation
        messages = [{
            'role': 'user',
            'content': [
                {'image': f'data:image/jpeg;base64,{image_base64}'},
                {'text': '请识别图片中的文字内容，包括题目和学生的答案。'}
            ]
        }]
        
        response = MultiModalConversation.call(
            model='qwen-vl-plus',
            messages=messages
        )
        
        text = response.output.choices[0].message.content[0]['text']
        return {"success": True, "data": {"text": text}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 语音转文字接口
@app.post("/api/speaking/speech-to-text")
async def speech_to_text(file: UploadFile = File(...)):
    temp_path = None
    wav_path = None
    try:
        audio_data = await file.read()
        temp_path = f"temp_{file.filename}"
        wav_path = temp_path.replace('.webm', '.wav')
        
        with open(temp_path, "wb") as f:
            f.write(audio_data)
        
        # 使用ffmpeg转换为wav
        import subprocess
        ffmpeg_path = r"C:\Users\jackyhxu\OneDrive - Deloitte (CN)\Desktop\test _api\ffmpeg-8.0-essentials_build\bin\ffmpeg.exe"
        subprocess.run([ffmpeg_path, '-i', temp_path, '-ar', '16000', '-ac', '1', '-y', wav_path], 
                      capture_output=True, check=True)
        
        # 使用通义千问VL进行语音识别
        with open(wav_path, 'rb') as f:
            audio_content = f.read()
        
        audio_base64 = base64.b64encode(audio_content).decode('utf-8')
        
        from dashscope import MultiModalConversation
        messages = [{
            'role': 'user',
            'content': [
                {'audio': f'data:audio/wav;base64,{audio_base64}'},
                {'text': '请将这段语音转换为文字。'}
            ]
        }]
        
        response = MultiModalConversation.call(
            model='qwen-audio-turbo',
            messages=messages
        )
        
        text = response.output.choices[0].message.content[0]['text']
        return {"success": True, "data": {"text": text}}
    except Exception as e:
        print(f"语音识别错误: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)
        if wav_path and os.path.exists(wav_path):
            os.remove(wav_path)

# 文字转语音接口
@app.post("/api/speaking/text-to-speech")
async def text_to_speech(request: dict):
    try:
        text = request.get('text', '')
        
        from dashscope.audio.tts import SpeechSynthesizer
        result = SpeechSynthesizer.call(
            model='sambert-zhichu-v1',
            text=text,
            sample_rate=16000,
            format='wav'
        )
        
        audio_base64 = base64.b64encode(result.get_audio_data()).decode('utf-8')
        return {"success": True, "data": {"audio": audio_base64}}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 作业批改接口
@app.post("/api/homework/grade")
async def grade_homework(request: HomeworkRequest):
    try:
        result = grader.grade(
            subject=request.subject,
            question=request.question,
            answer=request.answer
        )
        return {
            "success": True,
            "data": {
                "score": result.score,
                "strengths": result.strengths,
                "errors": result.errors,
                "suggestions": result.suggestions,
                "corrected_text": result.corrected_text
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 口语对话接口
@app.post("/api/speaking/chat")
async def speaking_chat(request: SpeakingRequest):
    try:
        # 获取或创建用户的对话实例
        if request.user_id not in speaking_partners:
            speaking_partners[request.user_id] = SpeakingPartner(
                api_key=API_KEY,
                model="qwen-plus",
                level=request.level
            )
        
        partner = speaking_partners[request.user_id]
        response = partner.chat(request.message)
        
        return {
            "success": True,
            "data": {
                "response": response
            }
        }
    except Exception as e:
        print(f"对话错误: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

# 口语分析接口
@app.post("/api/speaking/analyze")
async def analyze_speaking(request: AnalysisRequest):
    try:
        # 使用临时实例进行分析
        partner = SpeakingPartner(api_key=API_KEY, model="qwen-plus")
        analysis = partner.analyze_speaking(request.text)
        
        return {
            "success": True,
            "data": {
                "analysis": analysis
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# 重置对话接口
@app.post("/api/speaking/reset/{user_id}")
async def reset_conversation(user_id: str):
    if user_id in speaking_partners:
        speaking_partners[user_id].reset_conversation()
        del speaking_partners[user_id]
    return {"success": True, "message": "对话已重置"}

# 健康检查
@app.get("/health")
async def health_check():
    return {"status": "healthy"}

# 前端页面
@app.get("/")
async def read_index():
    return FileResponse(r"C:\Users\jackyhxu\OneDrive - Deloitte (CN)\Desktop\test _api\edu\index.html")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
