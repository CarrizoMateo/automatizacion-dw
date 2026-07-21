"""
Toma una captura de pantalla de la landing ya publicada, usando Playwright.
Requiere: playwright install chromium (una sola vez, ver README).
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

from config import settings


def capture_screenshot(url: str, business_id: int) -> Path:
    out_path = settings.SCREENSHOTS_DIR / f"{business_id}.png"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1280, "height": 800})
        page.goto(url, wait_until="networkidle", timeout=30000)
        page.screenshot(path=str(out_path))
        browser.close()
    return out_path
