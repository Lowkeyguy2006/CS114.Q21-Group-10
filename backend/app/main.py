from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from typing import Optional
import os

# Import từ các module bạn đã chia nhỏ
from .detector.predict import predict_depression, pipeline_explain
from .api_call.ai_client import AIClient
from .api_call.prompt_builder import build_system_prompt
from .api_call.session_manager import SessionManager

app = FastAPI(title="CS114 Depression Detection API")

# 1. Cấu hình CORS - Cực kỳ quan trọng để Streamlit gọi được API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 2. Khởi tạo công cụ
ai_client = AIClient()
session_manager = SessionManager(max_history=5)

class ChatRequest(BaseModel):
    session_id: str
    message: str
    model_name: Optional[str] = "qwen"  # Mặc định dùng model minimax của HF, bạn có thể đổi thành "gemini" nếu muốn

@app.post("/chat")
async def chat_endpoint(request: ChatRequest):
    try:
        user_msg = request.message
        session_id = request.session_id
        model_name = request.model_name
        # 1. Nhận diện mức độ (Dùng Pipeline)
        level, tag, prob = predict_depression(user_msg)
        
        # 2. Xây dựng System Prompt dựa trên kết quả nhận diện
        system_prompt, include_hotline = build_system_prompt(level, tag)
        
        # 3. Lấy lịch sử hội thoại từ SessionManager
        history = session_manager.get_history(session_id)
        # 4. Gọi AI Client
        ai_response = await ai_client.generate(
            system_prompt=system_prompt,
            user_message=user_msg,
            history=history,
            model_name=model_name
        )
        # 5. Lưu vào lịch sử (Đã sửa cách truyền detection)
        from types import SimpleNamespace
        session_manager.add_turn(
            session_id, 
            user_msg, 
            ai_response, 
            detection=SimpleNamespace(level=level, tag=tag)
        )
        
        return {
            "status": "success",
            "detection": {
                "level": level,
                "tag": tag,
                "probability": prob,
                "include_hotline": include_hotline
            },
            "response": ai_response,
            "session_id": session_id
        }
    except Exception as e:
        print(f"Logic Error: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ── Demo pipeline endpoint ──────────────────────────────────────────
class DemoRequest(BaseModel):
    text: str

@app.post("/demo/pipeline")
async def demo_pipeline(req: DemoRequest):
    try:
        result = pipeline_explain(req.text)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ── Static files ─────────────────────────────────────────────────────
FRONTEND_PATH = os.path.join(os.path.dirname(__file__), "../../frontend")
DEMO_PATH = os.path.join(os.path.dirname(__file__), "../../../demo")

if os.path.exists(DEMO_PATH):
    app.mount("/demo-assets", StaticFiles(directory=DEMO_PATH), name="demo-assets")

app.mount("/frontend", StaticFiles(directory=FRONTEND_PATH), name="frontend")

@app.get("/")
async def read_index():
    return FileResponse(os.path.join(FRONTEND_PATH, "index.html"))

@app.get("/demo")
async def read_demo():
    demo_file = os.path.join(DEMO_PATH, "index.html")
    if os.path.exists(demo_file):
        return FileResponse(demo_file)
    return {"error": "Demo file not found"}
