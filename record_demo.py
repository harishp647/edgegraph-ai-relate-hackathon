"""Record a ~115-second, silent, reproducible EdgeGraph AI demo with Playwright.

Run on Alienware using .venv-recording, while Streamlit runs at localhost:8507.
The generated .webm video is saved under recordings/ after the browser closes.
Narrate separately using ElevenLabs; combine using Clipchamp.
"""
from pathlib import Path
import sys
import time
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

BASE_URL = "http://127.0.0.1:8507"
REPO_URL = "https://github.com/harishp647/edgegraph-ai-relate-hackathon"
OUTPUT = Path(__file__).resolve().parent / "recordings"
OUTPUT.mkdir(exist_ok=True)


def pause(seconds):
    time.sleep(seconds)


def choose_scenario(page, name):
    """Streamlit selectbox is a combobox; wait for the results to rerender."""
    page.get_by_role("combobox").first.click()
    page.get_by_role("option", name=name, exact=True).click()
    page.get_by_text(name, exact=True).first.wait_for(timeout=12000)
    page.wait_for_timeout(1600)


def record():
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
        try:
            page.goto(BASE_URL, wait_until="domcontentloaded", timeout=25000)
            page.get_by_text("Knowledge graph nodes", exact=True).wait_for(timeout=25000)
            page.get_by_text("SIMULATED DEMO:", exact=False).wait_for(timeout=15000)
            print("Dashboard loaded. Starting silent screen recording...")

            # 0:00–0:18 — graph size and problem statement.
            page.evaluate("window.scrollTo(0, 0)")
            pause(18)

            # 0:18–0:52 — simulate LLM failure and inspect multihop connections.
            choose_scenario(page, "LLM Gateway unavailable")
            page.get_by_text("LLM Gateway → DEPENDS_ON → llama.cpp", exact=False).wait_for(timeout=15000)
            page.get_by_text("LLM Gateway → DEPENDS_ON → llama.cpp", exact=False).first.scroll_into_view_if_needed()
            pause(15)
            page.get_by_text("Check 1: Check llama.cpp health on port 8080", exact=False).first.scroll_into_view_if_needed()
            pause(15)

            # 0:52–1:19 — high RAM symptoms and recommended checks.
            choose_scenario(page, "High Jetson RAM usage")
            page.get_by_text("Inspect memory pressure", exact=False).first.scroll_into_view_if_needed()
            pause(24)

            # 1:19–1:39 — real, persisted graph relationships.
            page.get_by_text("3. Knowledge graph connections", exact=True).scroll_into_view_if_needed()
            pause(20)

            # 1:39–1:54 — show the public repository/documentation.
            page.goto(REPO_URL, wait_until="domcontentloaded", timeout=25000)
            pause(15)
        finally:
            context.close()  # Required: flush and finalize Playwright video.
            if video:
                print("Video saved:", video.path())
            browser.close()


if __name__ == "__main__":
    try:
        record()
    except (PlaywrightTimeoutError, Exception) as exc:
        print("Recording stopped due to an error:", exc, file=sys.stderr)
        raise
