import asyncio
from api_call.ai_client import AIClient # Thay bằng tên file chứa class của bạn
from detector.predict import predict_depression # Thay bằng tên file chứa hàm của bạn

async def test():
    ai_client = AIClient()
    
    # Test hàm dự đoán mức độ trầm cảm
    text = "I feel so lonely and hopeless."
    level, tag, prob = predict_depression(text)
    print(f"Text: {text}\nPredicted Level: {level}, Tag: {tag}, Prob: {prob}\n")
    
    # Test hàm gọi AI (giả sử bạn có session history và prompt builder)
    system_prompt = "You are a helpful assistant."
    user_message = "What should I do if I feel sad?"
    history = []  # Giả sử không có lịch sử hội thoại nào
    model_name = "gemini"  # Hoặc "minimax"
    
    response = await ai_client.generate(system_prompt, user_message, history, model_name)
    print(f"AI Response: {response}")

if __name__ == "__main__":
    asyncio.run(test())