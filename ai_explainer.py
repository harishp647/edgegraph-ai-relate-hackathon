"""Optional grounded explanation. Graph lookup works independently of the LLM."""
import requests


def explain_with_jetson(ip, report):
    """Never infer root cause: summarize only graph-provided dependencies and checks."""
    prompt = (
        "You are summarizing a graph troubleshooting report. "
        "Only use facts below. A dependency is not proof of root cause. "
        "Describe the checks and what remains uncertain. Under 110 words.\n"
        + str(report)[:1500]
    )
    response = requests.post(
        f"http://{ip}:8002/generate",
        json={"prompt": prompt, "max_tokens": 160, "temperature": 0.1},
        timeout=200,
    )
    response.raise_for_status()
    return response.json()["answer"]
