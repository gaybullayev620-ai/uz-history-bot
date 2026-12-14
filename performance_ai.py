"""Gemini-based analysis of Instagram Reel performance.

Input is aggregated metrics from Meta Instagram Insights. The output is saved
as a compact strategy note that the content-generation prompt can consume.
"""
import json
import os
import requests

GEMINI_KEY = (os.getenv("GEMINI_API_KEY") or "").strip()
MODEL = os.getenv("GEMINI_ANALYTICS_MODEL", "gemini-3.8-flash")
BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def analyze_reel_performance(rows):
    if not GEMINI_KEY:
        raise RuntimeError("GEMINI_API_KEY topilmadi.")
    if not rows:
        return {
            "summary": "Hozircha tahlil uchun Reels statistikasi yo‘q.",
            "recommendations": [],
            "prompt_guidance": "",
        }

    prompt = """
Sen Instagram Reels kontent tahlilchisisan. Quyidagi JSON statistikani
o‘zbek tilida tahlil qil. Faqat mavjud dalillarga tayangan holda:
- eng yaxshi natija ko‘rsatgan mavzu va formatlarni aniqlash;
- ko‘rish, qamrov, ulashish, saqlash va izohlar nisbatini solishtirish;
- ma’lumot yetarli bo‘lmasa, buni ochiq aytish;
- keyingi videolar uchun 3-5 ta aniq, xavfsiz va faktlarga asoslangan tavsiya berish.
Kafolatlangan viral natija va’da qilma. JSON'dan boshqa matn yozma.

Format:
{
  "summary": "qisqa xulosa",
  "recommendations": ["tavsiya 1", "tavsiya 2"],
  "prompt_guidance": "keyingi ssenariylar uchun qisqa yo‘riqnoma"
}

Statistika:
""" + json.dumps(rows, ensure_ascii=False)[:28000]

    response = requests.post(
        f"{BASE}/{MODEL}:generateContent",
        params={"key": GEMINI_KEY},
        json={
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        },
        timeout=(20, 120),
    )
    try:
        response.raise_for_status()
        payload = response.json()
    finally:
        response.close()

    text = payload["candidates"][0]["content"]["parts"][0]["text"]
    result = json.loads(text)
    return {
        "summary": str(result.get("summary", "")),
        "recommendations": result.get("recommendations", [])[:5],
        "prompt_guidance": str(result.get("prompt_guidance", ""))[:3000],
    }


def save_strategy(strategy, path="output/ai_strategy.json"):
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8") as file:
        json.dump(strategy, file, ensure_ascii=False, indent=2)


def load_prompt_guidance(path="output/ai_strategy.json"):
    try:
        with open(path, encoding="utf-8") as file:
            data = json.load(file)
        return str(data.get("prompt_guidance", "")).strip()
    except (OSError, ValueError, TypeError):
        return ""
