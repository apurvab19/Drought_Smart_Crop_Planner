# 🌾 Drought Smart Crop Planner

**AI-powered crop risk assessment for drought-aware farming decisions**

---

## Problem Statement

Small-scale farmers in drought-prone regions often lack timely, data-driven guidance on which crops to plant or whether to switch crops before a dry season causes yield failure. Drought-Smart Crop Planner combines a rule-based Yield Optimizer with a Generative AI advisor to deliver clear, actionable crop recommendations based on 3-month precipitation forecasts and soil moisture data.

---

## Features

- **Farm Assessment** — Select any farm from the synthetic dataset and run an instant crop risk analysis
- **Yield Optimizer** — Deterministic rule engine that classifies each farm as 🚨 High Risk or ✅ Safe to Plant and produces a crop recommendation
- **AI Agricultural Advisor** — Hugging Face LLM explains the assessment in plain, farmer-friendly language
- **Live Weather** — Real-time 7-day precipitation forecast and soil moisture from Open-Meteo (Pune demo location)
- **Precipitation Chart** — Visual bar chart of the 7-day forecast
- **Dataset Overview** — Summary statistics and risk distribution across all farms in the dataset

---

## Architecture

```
app.py  (Streamlit UI)
  ├── crop_logic.py   → Deterministic Yield Optimizer (rule engine)
  ├── weather.py      → Open-Meteo live weather API
  └── ai.py           → Hugging Face GenAI explanation
```

The rule engine **always** determines the risk and recommendation. The LLM only explains the result in natural language — it does not change the decision.

---

## Technologies Used

| Layer | Technology |
|---|---|
| UI | Streamlit |
| Data | Pandas, OpenPyXL |
| Weather API | Open-Meteo (free, no key required) |
| GenAI | Hugging Face `InferenceClient` — `Qwen/Qwen2.5-7B-Instruct` |
| Config | python-dotenv |
| Language | Python 3.10+ |

---

## Dataset Description

### `data/Synthetic Data - Drought-Smart Crop Planner.xlsx`

Synthetic farm assessment records with columns:

| Column | Description |
|---|---|
| `Farm_ID` | Unique farm identifier (e.g. F1001) |
| `Crop_Selected` | Current crop being grown |
| `3Mo_Precip_Forecast_mm` | 3-month precipitation forecast (mm) |
| `Current_Soil_Moisture_pct` | Current soil moisture (%) |
| `Alert_Flag` | Pre-labelled risk flag |
| `Action_Recommendation` | Pre-labelled recommendation |

### `data/crop_reference.csv`

Agronomic reference data:

| Column | Description |
|---|---|
| `Crop` | Crop name |
| `Water_Requirement` | Low / Medium / High / Very High |
| `Drought_Resistance` | Low / Medium / High / Very High |

---

## Open-Meteo Integration

`weather.py` calls the [Open-Meteo Forecast API](https://open-meteo.com/) — no API key required.

- **Endpoint:** `https://api.open-meteo.com/v1/forecast`
- **Data retrieved:** 7-day daily precipitation sum, hourly soil moisture (0–1 cm depth)
- **Demo location:** Pune, India (lat 18.5204, lon 73.8567)

> ⚠️ The 7-day Open-Meteo forecast is **not** the same as the 3-month synthetic precipitation used in farm assessment. Both are shown separately in the UI.

---

## Yield Optimizer Logic

The rule engine in `crop_logic.py` applies this logic:

```
IF 3-month precipitation < 180 mm AND soil moisture ≤ 30%:
    severe drought = True
ELSE:
    severe drought = False

IF severe drought AND drought_resistance == "Low":
    → 🚨 High Risk  +  crop-specific switch recommendation
ELSE:
    → ✅ Safe to Plant  +  watering schedule guidance
```

This runs entirely locally — no internet or API required for the assessment itself.

---

## Hugging Face GenAI Integration

`ai.py` uses `huggingface_hub.InferenceClient` with the `Qwen/Qwen2.5-7B-Instruct` model via Hugging Face Inference Providers.

- The LLM receives the **already-determined** risk and recommendation as context
- It generates a 3–5 sentence farmer-friendly explanation
- If the API is unavailable, the app shows the deterministic result with a friendly fallback message — it does **not** crash

---

## Installation

```bash
# 1. Clone or unzip the project
cd Drought-Smart-Crop-Planner

# 2. Create and activate a virtual environment
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux

# 3. Install dependencies
pip install -r requirements.txt
```

---

## Configure HF_TOKEN

1. Get a free token from [https://huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Open the `.env` file in the project root
3. Add your token:

```
HF_TOKEN=hf_your_token_here
```

> The token is read by `python-dotenv` at runtime. It is **never** printed, logged, or exposed in the UI.

---

## How to Run

```bash
streamlit run app.py
```

The app will open at `http://localhost:8501` in your browser.

---

## Expected Result for F1001

| Field | Value |
|---|---|
| Farm ID | F1001 |
| Crop | Corn |
| 3-Month Precipitation | 120 mm |
| Soil Moisture | 25% |
| Risk | 🚨 High Risk |
| Recommendation | Switch to Sorghum |

---

## How GenAI and the Rule Engine Work Together

The **Yield Optimizer (rule engine)** makes the decision — it is deterministic, reproducible, and does not depend on an internet connection or API quota.

The **Hugging Face LLM** receives the decision as context and writes a plain-language explanation for the farmer. It cannot override or change the risk level or recommendation. If the LLM is unavailable, the assessment is still fully shown.

---

##Screenshots

<img width="959" height="430" alt="image" src="https://github.com/user-attachments/assets/e48e79b7-2472-4420-a368-6bfc749bd857" />

<img width="815" height="370" alt="image" src="https://github.com/user-attachments/assets/58eca1f4-ee81-4159-93fd-e4a4e9a619ec" />

<img width="959" height="432" alt="image" src="https://github.com/user-attachments/assets/471b05fa-edbb-47ba-8edc-9c071fa4f3e2" />



