import os
from dotenv import load_dotenv

load_dotenv()

HF_TOKEN = os.getenv("HF_TOKEN")


def generate_explanation(result):
    """
    Send the deterministic assessment result to a Hugging Face instruct model
    and return a farmer-friendly natural-language explanation.

    If the API call fails for any reason, returns None so the caller can
    display a graceful fallback message instead of crashing.
    """
    if not HF_TOKEN:
        return None

    try:
        from huggingface_hub import InferenceClient

        client = InferenceClient(token=HF_TOKEN)

        prompt = f"""You are an agricultural advisor helping small-scale farmers understand crop risk.

A rule-based Yield Optimizer has already determined the following assessment:

- Crop: {result["crop"]}
- 3-Month Precipitation Forecast: {result["precipitation_3mo"]} mm
- Current Soil Moisture: {result["soil_moisture"]}%
- Water Requirement: {result["water_requirement"]}
- Drought Resistance: {result["drought_resistance"]}
- Risk Level: {result["alert"]}
- Recommendation: {result["recommendation"]}

Write a short, clear explanation (3–5 sentences) for the farmer that:
1. Explains why this crop is at this risk level given the conditions.
2. Explains why the recommendation was made.
3. Gives one practical next step the farmer should take.

Do NOT change the risk level or recommendation. Keep the language simple and friendly."""

        response = client.chat.completions.create(
            model="Qwen/Qwen2.5-7B-Instruct",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=300,
        )

        return response.choices[0].message.content.strip()

    except Exception:
        return None


# ── Standalone test (not executed on import) ────────────────────────────────
if __name__ == "__main__":
    test_result = {
        "crop": "Corn",
        "precipitation_3mo": 120,
        "soil_moisture": 25,
        "water_requirement": "High",
        "drought_resistance": "Low",
        "alert": "🚨 High Risk",
        "recommendation": "Switch to Sorghum",
    }

    explanation = generate_explanation(test_result)

    print("\nAI Explanation")
    print("--------------")
    if explanation:
        print(explanation)
    else:
        print("AI explanation unavailable (check HF_TOKEN in .env).")
