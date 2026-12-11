"""Record the Relate graph and Jetson capabilities in a <=2-minute silent demo.

The browser runs locally on Alienware. We probe the REAL Jetson monitoring
endpoint before deciding whether to include a live segment. Simulated
scenarios remain unmistakably labelled simulated.
"""
import os
from pathlib import Path
import sys
import time
from urllib.request import urlopen
from urllib.error import URLError

from playwright.sync_api import sync_playwright, Error as PlaywrightError

BASE_URL = "http://127.0.0.1:8507"
JETSON_IP = os.getenv("JETSON_IP", "192.168.1.170")
REPO_URL = "https://github.com/harishp647/edgegraph-ai-relate-hackathon"
OUTPUT = Path(__file__).resolve().parent / "recordings"
OUTPUT.mkdir(parents=True, exist_ok=True)


def jetson_monitoring_reachable():
    """True only when a real, correctly shaped monitoring response is received."""
    try:
        with urlopen(f"http://{JETSON_IP}:8000/system-info", timeout=5) as response:
            import json
            data = json.load(response)
        return (
            data.get("status") == "online"
            and isinstance(data.get("cpu_usage_percent"), (int, float))
            and isinstance(data.get("ram_usage_percent"), (int, float))
        )
    except (URLError, OSError, ValueError, TypeError) as exc:
        print("Live Jetson preflight not confirmed:", exc, flush=True)
        return False


def show(page, params, expected):
    url = BASE_URL + "/?" + params
    print("Loading", url, flush=True)
    page.goto(url, wait_until="domcontentloaded", timeout=20000)
    page.get_by_text("Knowledge graph nodes", exact=True).wait_for(timeout=20000)
    page.get_by_text(expected, exact=False).last.wait_for(timeout=20000)
    page.wait_for_timeout(700)


def scroll_to(page, text):
    page.get_by_text(text, exact=False).last.scroll_into_view_if_needed(timeout=10000)


def record():
    live_ok = jetson_monitoring_reachable()
    print(
        "Jetson segment: " + ("REAL monitoring / service-health view" if live_ok else
                             "capability overview in SIMULATED mode — Jetson not reachable"),
        flush=True,
    )

    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=1,
            record_video_dir=str(OUTPUT),
            record_video_size={"width": 1440, "height": 900},
        )
        page = context.new_page()
        video = page.video
        complete = False
        start = time.perf_counter()
        try:
            # Opening: real Relate knowledge graph, SIMULATED incident.
            show(page, "scenario=llm_offline&mode=demo", "SIMULATED DEMO:")
            page.evaluate("window.scrollTo(0, 0)")
            print("Scene 1 — 15 graph nodes, 16 relationships", flush=True)
            time.sleep(10)

            # Multi-hop graph reasoning for LLM gateway.
            scroll_to(page, "LLM Gateway → DEPENDS_ON → llama.cpp")
            print("Scene 2 — Cypher LLM Gateway -> llama.cpp -> Qwen", flush=True)
            time.sleep(12)
            scroll_to(page, "Check 1: Check llama.cpp health")
            time.sleep(10)

            # Alternative symptom and corresponding graph-proposed action.
            show(page, "scenario=high_ram&mode=demo", "SIMULATED DEMO:")
            page.get_by_text("91.3%", exact=False).first.wait_for(timeout=12000)
            # The text inside the Streamlit expander can be hidden or unstable
            # during rerenders. Scroll to the visible section heading instead.
            page.get_by_role("heading", name="2. Cypher dependency analysis").scroll_into_view_if_needed(timeout=12000)
            print("Scene 3 — SIMULATED RAM pressure and graph check", flush=True)
            time.sleep(16)

            # Jetson-specific features: CPU/RAM/GPU and optional services.
            if live_ok:
                show(page, "scenario=llm_offline&mode=live", "LIVE MODE:")
                # Live app performs actual HTTP calls on 8000, 8001 and 8002.
                scroll_to(page, "Jetson Orin Nano — edge AI capabilities")
                print("Scene 4 — REAL Jetson telemetry and API-health checks", flush=True)
            else:
                scroll_to(page, "Jetson Orin Nano — edge AI capabilities")
                print("Scene 4 — Jetson capability descriptions (SIMULATED mode)", flush=True)
            time.sleep(18)

            # Relate is the hackathon core: visual inspection of persisted edges.
            scroll_to(page, "3. Knowledge graph connections")
            print("Scene 5 — stored Relate graph relationships", flush=True)
            time.sleep(13)

            # Reproducibility: link to public source code.
            try:
                page.goto(REPO_URL, wait_until="domcontentloaded", timeout=7000)
                print("Scene 6 — public GitHub repository", flush=True)
                time.sleep(8)
            except PlaywrightError:
                print("GitHub navigation skipped; local dashboard remains the demo source.", flush=True)
            complete = True
        except Exception:
            print("A scene failed; preserving captured video and diagnostics.", file=sys.stderr)
            try:
                page.screenshot(path=str(OUTPUT / "recording-error.png"), full_page=True, timeout=3000)
            except PlaywrightError:
                pass
            raise
        finally:
            try:
                context.close()  # Flushes video to disk.
            except PlaywrightError as exc:
                print("Browser context closed unexpectedly:", exc, file=sys.stderr)
            try:
                print("Recorded file:", video.path(), flush=True)
            except PlaywrightError:
                print("Video path unavailable; inspect recordings/.", file=sys.stderr)
            try:
                browser.close()
            except PlaywrightError:
                pass
            elapsed = time.perf_counter() - start
            print(f"Elapsed recording: {elapsed:.1f} seconds", flush=True)
            if elapsed > 120:
                print("IMPORTANT: Trim exported video to <=120 seconds in Clipchamp.", flush=True)
            if complete:
                print("All scenes completed. Review before publishing.", flush=True)


if __name__ == "__main__":
    record()
