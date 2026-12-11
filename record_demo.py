"""Record a silent ~110-second EdgeGraph AI hackathon demonstration.

Uses deterministic Streamlit query parameters rather than dropdown selectors.
Run while Streamlit is serving localhost:8507. Video saved under recordings/.
"""
from pathlib import Path
import sys
import time

from playwright.sync_api import sync_playwright, Error as PlaywrightError

BASE_URL = "http://127.0.0.1:8507"
REPOSITORY = "https://github.com/harishp647/edgegraph-ai-relate-hackathon"
OUT = Path(__file__).resolve().parent / "recordings"
OUT.mkdir(parents=True, exist_ok=True)


def show_scenario(page, key, expected):
    url = f"{BASE_URL}/?scenario={key}"
    print(f"Opening {url}", flush=True)
    page.goto(url, wait_until="domcontentloaded", timeout=20000)
    page.get_by_text("Knowledge graph nodes", exact=True).wait_for(timeout=20000)
    page.get_by_text("SIMULATED DEMO:", exact=False).wait_for(timeout=20000)
    page.get_by_text(expected, exact=False).last.wait_for(timeout=20000)
    page.wait_for_timeout(1200)


def record():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1440, "height": 900},
            device_scale_factor=1,
            record_video_dir=str(OUT),
            record_video_size={"width": 1440, "height": 900},
        )
        page = context.new_page()
        video = page.video
        finished = False
        try:
            # 0–18 seconds: show dashboard and graph counts.
            show_scenario(page, "llm_offline", "LLM Gateway → DEPENDS_ON → llama.cpp")
            page.evaluate("window.scrollTo(0, 0)")
            print("Scene 1: Relate graph overview", flush=True)
            time.sleep(18)

            # 18–50 seconds: LLM gateway dependency path / recommended checks.
            page.get_by_text("LLM Gateway → DEPENDS_ON → llama.cpp", exact=False).last.scroll_into_view_if_needed()
            print("Scene 2: LLM gateway → llama.cpp → Qwen", flush=True)
            time.sleep(17)
            page.get_by_text("Check 1: Check llama.cpp health", exact=False).last.scroll_into_view_if_needed()
            time.sleep(15)

            # 50–78 seconds: independent high-RAM scenario.
            show_scenario(page, "high_ram", "High Jetson RAM usage")
            page.get_by_text("91.3%", exact=False).first.wait_for(timeout=12000)
            page.get_by_text("Inspect memory pressure", exact=False).last.scroll_into_view_if_needed()
            print("Scene 3: high Jetson RAM (SIMULATED)", flush=True)
            time.sleep(26)

            # 78–98 seconds: real persisted graph's edges.
            page.get_by_text("3. Knowledge graph connections", exact=True).scroll_into_view_if_needed()
            print("Scene 4: persistent graph connections", flush=True)
            time.sleep(20)

            # 98–113 seconds: show project repo (optional noncritical transition).
            try:
                page.goto(REPOSITORY, wait_until="domcontentloaded", timeout=10000)
                print("Scene 5: GitHub project", flush=True)
            except PlaywrightError:
                print("GitHub unavailable; finishing with dashboard", flush=True)
                page.goto(f"{BASE_URL}/?scenario=llm_offline", wait_until="domcontentloaded", timeout=20000)
                page.get_by_text("Knowledge graph nodes", exact=True).wait_for(timeout=20000)
            time.sleep(15)
            finished = True
        except Exception:
            print("A scene failed; saving diagnostic screenshot and any captured video.", file=sys.stderr)
            try:
                page.screenshot(path=str(OUT / "recording-error.png"), full_page=True, timeout=3000)
            except PlaywrightError:
                pass
            raise
        finally:
            # Playwright must close the context to flush the WebM recording.
            try:
                context.close()
            except PlaywrightError as exc:
                print("Browser was closed before recording finalized:", exc, file=sys.stderr)
            try:
                if video:
                    print("Recording file:", video.path(), flush=True)
            except PlaywrightError:
                print("The browser closed before the recording path could be retrieved.", file=sys.stderr)
            try:
                browser.close()
            except PlaywrightError:
                pass
            if finished:
                print("Recording scenes completed. Review the .webm before submission.", flush=True)


if __name__ == "__main__":
    record()
