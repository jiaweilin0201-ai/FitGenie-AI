from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import google.generativeai as genai
import os, json, re
from dotenv import load_dotenv

# 1. 初始化設定
load_dotenv()
api_key = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=api_key)

# 2. 建立模型 (使用 JSON 模式確保穩定)
model = genai.GenerativeModel(
    'gemini-1.5-flash-latest',
    generation_config={"response_mime_type": "application/json"}
)

app = FastAPI(title="AI Fitness Coach API")

# 3. CORS 設定 (全開以確保網頁連線)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# 4. 資料模型
class NaturalLanguageMeal(BaseModel):
    user_input: str

class CoachRequest(BaseModel):
    goal: str
    weight: float
    activity_level: str

# 5. 防彈 JSON 解析器
def safe_json_loads(text: str):
    try:
        match = re.search(r'\{.*\}', text, re.DOTALL)
        clean_text = match.group() if match else text
        return json.loads(clean_text)
    except Exception as e:
        print(f"解析失敗原文：{text}")
        raise ValueError("AI 回傳格式非標準 JSON")

# 6. API 路由
@app.post("/coach/plan")
async def get_coach_plan(req: CoachRequest):
    prompt = f"""
    你是一位專業健身與營養教練。
    使用者目標：「{req.goal}」，體重 {req.weight}kg，活動量 {req.activity_level}。
    請嚴格回傳以下格式的 JSON：
    {{
      "target_muscles": "今日重點肌群說明",
      "workout_plan": ["動作1 (組數x次數)", "動作2", "動作3"],
      "nutrition_targets": {{ "daily_calories": 2000, "protein_grams": 150, "carbs_grams": 200, "fat_grams": 60 }},
      "daily_meal_plan": {{ "breakfast": "建議內容", "lunch": "建議內容", "dinner": "建議內容" }},
      "coach_tips": "一句鼓勵使用者的專業叮嚀"
    }}
    """
    try:
        response = model.generate_content(prompt)
        return {"status": "success", "plan": safe_json_loads(response.text)}
    except Exception as e:
        print(f"教練計畫錯誤：{str(e)}")
        raise HTTPException(status_code=500, detail="AI 生成失敗")

@app.post("/meals/analyze")
async def analyze_meal(meal: NaturalLanguageMeal):
    prompt = f"""
    分析此飲食內容："{meal.user_input}"。
    估算其熱量與三大營養素，回傳 JSON：
    {{ "name": "食物名稱", "protein": 0, "carbs": 0, "fat": 0, "calories": 0 }}
    """
    try:
        response = model.generate_content(prompt)
        return {"status": "success", "data": safe_json_loads(response.text)}
    except Exception as e:
        print(f"飲食解析錯誤：{str(e)}")
        raise HTTPException(status_code=500, detail="AI 解析失敗")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)