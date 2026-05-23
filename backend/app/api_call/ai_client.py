import os
from openai import AsyncOpenAI
from google.genai import Client, types # Import trực tiếp Client từ đây
from .session_manager import Turn
from dotenv import load_dotenv
load_dotenv()  # Đảm bảo load GEMINI_API_KEY và HF_TOKEN từ .env

class AIClient:
    def __init__(self):
        # Khởi tạo trực tiếp bằng Client đã import
        self.google_client = Client(api_key=os.getenv("GEMINI_API_KEY"))
        
        self.hf_client = AsyncOpenAI(
            base_url="https://router.huggingface.co/v1",
            api_key=os.getenv("HF_TOKEN")
        )

    async def generate(self, system_prompt: str, user_message: str, history: list[Turn], model_name: str) -> str:
        model_name = model_name.lower()

        if model_name == "gemini":
            contents = []
            for t in history:
                contents.append(types.Content(role="user", parts=[types.Part(text=t.user_message)]))
                contents.append(types.Content(role="model", parts=[types.Part(text=t.assistant_message)]))
            
            contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

            # Gọi đồng bộ trong môi trường async có thể gây treo server, 
            # nhưng để đơn giản nhất cho bạn:
            response = self.google_client.models.generate_content(
                model="gemini-3-flash-preview",
                contents=contents,
                config=types.GenerateContentConfig(
                    system_instruction=system_prompt,
                    temperature=0.8,
                )
            )
            return response.text

        # --- NHÁNH HUGGING FACE (Dùng OpenAI SDK) ---
        else:
            hf_model_id = os.getenv(f"HF_MODEL_{model_name.replace('-', '_').upper()}")
            if not hf_model_id:
                return f"Thông báo: Chưa cấu hình model {model_name}"

            # Dùng chuẩn OpenAI để gọi HF cực ngắn gọn
            response = await self.hf_client.chat.completions.create(
                model=hf_model_id,
                messages=[
                    {"role": "system", "content": system_prompt},
                    *[{"role": "user", "content": t.user_message} for t in history],
                    {"role": "user", "content": user_message}
                ],
                temperature=0.8
            )
            return response.choices[0].message.content

