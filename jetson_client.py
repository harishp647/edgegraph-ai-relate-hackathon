"""Read Jetson services over trusted LAN, or use transparent simulated data."""
import os
import requests

JETSON_IP = os.getenv("JETSON_IP", "192.168.1.170")


def fetch_status(ip=None):
    ip = ip or JETSON_IP
    result = {"source": "live", "monitor": "offline", "llm": "offline", "vision": "offline"}
    try:
        response = requests.get(f"http://{ip}:8000/system-info", timeout=5)
        response.raise_for_status()
        result["monitor"] = "online"
        result["metrics"] = response.json()
    except requests.RequestException as exc:
        result["monitor_error"] = str(exc)

    for name, port in (("llm", 8002), ("vision", 8001)):
        try:
            response = requests.get(f"http://{ip}:{port}/health", timeout=4)
            response.raise_for_status()
            result[name] = "online"
        except requests.RequestException as exc:
            result[f"{name}_error"] = str(exc)
    return result


def demo_status(case="llm_offline"):
    """Simulated metrics, clearly labelled in UI. No network calls."""
    status = {
        "source": "simulated",
        "monitor": "online", "llm": "online", "vision": "online",
        "metrics": {"device": "Jetson Orin Nano", "cpu_usage_percent": 11.2,
                    "ram_usage_percent": 52.4, "gpu_usage_percent": 0.0},
    }
    if case in ("llm_offline", "monitor_offline", "vision_offline"):
        status[case.split("_")[0]] = "offline"
        if case == "monitor_offline":
            status.pop("metrics")
    elif case == "high_ram":
        status["metrics"]["ram_usage_percent"] = 91.3
    return status


def detect_symptoms(status):
    symptoms = []
    for name, symptom in (("llm", "llm_offline"), ("monitor", "monitor_offline"), ("vision", "vision_offline")):
        if status.get(name) == "offline":
            symptoms.append(symptom)
    ram = status.get("metrics", {}).get("ram_usage_percent")
    if isinstance(ram, (int, float)) and ram >= 80:
        symptoms.append("high_ram")
    return symptoms
