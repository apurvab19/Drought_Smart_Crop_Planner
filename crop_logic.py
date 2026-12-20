import pandas as pd


def assess_crop(crop, precipitation, soil_moisture, crop_data):
    """
    Deterministic yield-optimizer logic.

    Parameters
    ----------
    crop          : str   – crop name (must exist in crop_data)
    precipitation : float – 3-month precipitation forecast (mm)
    soil_moisture : float – current soil moisture (%)
    crop_data     : DataFrame – crop reference table

    Returns a dict with assessment details.
    """
    crop_row = crop_data[crop_data["Crop"] == crop]

    if crop_row.empty:
        return {
            "crop": crop,
            "water_requirement": "Unknown",
            "drought_resistance": "Unknown",
            "alert": "⚠️ Unknown Crop",
            "recommendation": "No data available for this crop",
        }

    crop_info = crop_row.iloc[0]
    water_requirement = crop_info["Water_Requirement"]
    drought_resistance = crop_info["Drought_Resistance"]

    # Core drought rule: severe drought when 3-mo precip < 180 mm AND
    # soil moisture ≤ 30 %
    severe_drought = precipitation < 180 and soil_moisture <= 30

    if severe_drought:
        if drought_resistance == "Low":
            alert = "🚨 High Risk"

            recommendations = {
                "Corn": "Switch to Sorghum",
                "Soybeans": "Switch to Millet",
                "Rice": "Switch to Drought-Resistant Variety",
                "Cotton": "Delay Planting",
                "Wheat": "Switch to Barley",
            }
            recommendation = recommendations.get(crop, "Consider a drought-resistant crop")

        else:
            alert = "✅ Safe to Plant"
            recommendation = "Minimal Watering Required"

    else:
        alert = "✅ Safe to Plant"

        if drought_resistance in ("High", "Very High"):
            recommendation = "Minimal Watering Required"
        elif crop == "Barley":
            recommendation = "Monitor Soil Moisture"
        else:
            recommendation = "Standard Watering Schedule"

    return {
        "crop": crop,
        "water_requirement": water_requirement,
        "drought_resistance": drought_resistance,
        "alert": alert,
        "recommendation": recommendation,
    }


def analyze_farm(farm_id, farm_data, crop_data):
    """
    Look up a farm by ID and run the yield-optimizer assessment.

    Returns the assessment dict, or None if the farm is not found.
    """
    farm_rows = farm_data[farm_data["Farm_ID"] == farm_id]

    if farm_rows.empty:
        return None

    farm = farm_rows.iloc[0]
    crop = farm["Crop_Selected"]
    precipitation_3mo = farm["3Mo_Precip_Forecast_mm"]
    soil_moisture = farm["Current_Soil_Moisture_pct"]

    result = assess_crop(crop, precipitation_3mo, soil_moisture, crop_data)

    # Attach raw farm values for display purposes
    result["farm_id"] = farm_id
    result["precipitation_3mo"] = precipitation_3mo
    result["soil_moisture"] = soil_moisture

    return result


def load_datasets(farm_file, crop_file):
    """
    Load both datasets and return (farm_df, crop_df).
    Raises FileNotFoundError with a helpful message if a file is missing.
    """
    farm_data = pd.read_excel(farm_file)
    crop_data = pd.read_csv(crop_file)
    return farm_data, crop_data


def dataset_summary(farm_data):
    """
    Return a summary dict for the dataset overview section.
    """
    total = len(farm_data)

    # Alert_Flag column contains emoji strings like "🚨 High Risk"
    high_risk = farm_data["Alert_Flag"].str.contains("High Risk", na=False).sum()
    safe = total - high_risk

    most_common_crop = farm_data["Crop_Selected"].mode()[0] if total > 0 else "N/A"

    return {
        "total_farms": total,
        "high_risk": int(high_risk),
        "safe": int(safe),
        "most_common_crop": most_common_crop,
    }


# ── Standalone test (not executed on import) ────────────────────────────────
if __name__ == "__main__":
    crop_data = pd.read_csv("data/crop_reference.csv")
    farm_data = pd.read_excel("data/Synthetic Data - Drought-Smart Crop Planner.xlsx")

    result = analyze_farm("F1001", farm_data, crop_data)

    print("Yield Optimizer Result")
    print("----------------------")
    print("Farm ID  :", result["farm_id"])
    print("Crop     :", result["crop"])
    print("3-Mo Precip:", result["precipitation_3mo"], "mm")
    print("Soil Moist :", result["soil_moisture"], "%")
    print("Water Req  :", result["water_requirement"])
    print("Drought Res:", result["drought_resistance"])
    print("Risk       :", result["alert"])
    print("Recommend  :", result["recommendation"])
