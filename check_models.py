import google.generativeai as genai
import os
from dotenv import load_dotenv

load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

print("🔍 妳的 API Key 支援以下模型：")
print("-" * 30)

for m in genai.list_models():
    if 'generateContent' in m.supported_generation_methods:
        print(m.name)
        
print("-" * 30)
print("👉 請從上面挑選一個名稱 (例如 models/gemini-1.5-flash) 放回 main.py 中")
