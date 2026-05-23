"""
Entry point — run with:
  python run.py
or:
  uvicorn app.main:app --reload --port 8000
"""
import uvicorn
from dotenv import load_dotenv

load_dotenv()  # loads GEMINI_API_KEY from .env

if __name__ == "__main__":

    print("--- Server đang khởi động tại http://127.0.0.1:8000 ---")
    uvicorn.run(
        "app.main:app", 
        host="127.0.0.1", 
        port=8000, 
        reload=True  # Tự động load lại khi bạn sửa code
    )

