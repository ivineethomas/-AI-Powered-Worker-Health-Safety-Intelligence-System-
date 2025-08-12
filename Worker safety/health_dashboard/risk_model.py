def predict_risk(vitals):
    score = 0
    if vitals["heart_rate"] > 100: score += 1
    if vitals["temperature"] > 38.0: score += 1
    if vitals["oxygen_saturation"] < 94: score += 1
    if vitals["respiratory_rate"] > 20: score += 1

    if score >= 3:
        return "High"
    elif score == 2:
        return "Moderate"
    else:
        return "Low"
