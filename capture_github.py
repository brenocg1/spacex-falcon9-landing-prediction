"""Capture GitHub repository screenshots as proof that all notebooks and files are uploaded."""
from __future__ import annotations

import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "presentation-assets"

REPO = "https://github.com/brenocg1/spacex-falcon9-landing-prediction"
TARGETS = [
    (f"{REPO}", "github_repo_root.png"),
    (f"{REPO}/tree/main/notebooks", "github_notebooks.png"),
    (f"{REPO}/tree/main/dash", "github_dash.png"),
]

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--window-size=1500,1000")
opts.add_argument("--hide-scrollbars")
opts.add_argument("--force-device-scale-factor=1.25")

driver = webdriver.Chrome(options=opts)
try:
    for url, out in TARGETS:
        driver.get(url)
        time.sleep(7)
        path = ASSETS / out
        driver.save_screenshot(str(path))
        title = driver.title
        print(f"{out}: {path.stat().st_size} bytes | {title}")
finally:
    driver.quit()
print("DONE")
