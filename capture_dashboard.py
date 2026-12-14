"""Capture a local Streamlit view of the generated example store."""

import subprocess
import sys
from urllib.request import urlopen
from time import sleep
from playwright.sync_api import sync_playwright


def capture():
    origin = "http://127.0.0.1:8513"
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "streamlit",
            "run",
            "dashboard.py",
            "--server.headless=true",
            "--server.address=127.0.0.1",
            "--server.port=8513",
            "--browser.gatherUsageStats=false",
            "--theme.base=light",
        ]
    )
    try:
        for _ in range(60):
            if process.poll() is not None:
                raise RuntimeError("Server exited")
            try:
                with urlopen(origin + "/_stcore/health", timeout=1) as response:
                    if response.status == 200:
                        break
            except OSError:
                sleep(0.3)
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport={"width": 1080, "height": 810})
            page.route(
                "**/*",
                lambda r: r.continue_()
                if r.request.url.startswith(origin + "/")
                else r.abort(),
            )
            page.goto(origin)
            page.get_by_text("First 7 days", exact=True).wait_for()
            page.locator("canvas").first.wait_for()
            page.evaluate("document.fonts.ready")
            page.wait_for_timeout(1200)
            assert not page.locator('[data-testid="stException"]').count()
            top = page.get_by_text("Repeat buyers", exact=True).first.bounding_box()
            bottom = page.get_by_text("First 7 days", exact=True).first.bounding_box()
            page.screenshot(
                path="reports/dashboard.png",
                clip={
                    "x": 45,
                    "y": top["y"] - 20,
                    "width": 990,
                    "height": bottom["y"] - top["y"] + 10,
                },
            )
            browser.close()
    finally:
        process.terminate()
        process.wait(timeout=10)


if __name__ == "__main__":
    capture()
