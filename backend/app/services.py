import os

def risk_for(temp: float):
    warning = float(os.getenv("WARNING_TEMP_C", "28"))
    high = float(os.getenv("HIGH_TEMP_C", "30"))
    critical = float(os.getenv("CRITICAL_TEMP_C", "32"))
    if temp >= critical:
        return "CRITICAL"
    if temp >= high:
        return "HIGH"
    if temp >= warning:
        return "WARNING"
    return "NORMAL"
