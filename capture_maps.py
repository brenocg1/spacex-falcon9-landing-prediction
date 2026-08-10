"""Capture Folium map screenshots with headless Chrome."""
from __future__ import annotations

import time
from pathlib import Path

from selenium import webdriver
from selenium.webdriver.chrome.options import Options

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "presentation-assets"
ASSETS.mkdir(exist_ok=True)

BASE = "http://127.0.0.1:8051"
TARGETS = [
    ("launch_sites_map.html", "map_sites.png", 8),
    ("launch_outcomes_map.html", "map_outcomes_cluster.png", 9),
    ("launch_outcomes_ccafs_map.html", "map_outcomes_detail.png", 9),
    ("proximity_map.html", "map_proximity.png", 9),
]

opts = Options()
opts.add_argument("--headless=new")
opts.add_argument("--window-size=1600,900")
opts.add_argument("--hide-scrollbars")
opts.add_argument("--force-device-scale-factor=1.25")

driver = webdriver.Chrome(options=opts)
try:
    for page, out, wait in TARGETS:
        url = f"{BASE}/{page}"
        driver.get(url)
        time.sleep(wait)
        # give leaflet tiles extra time
        for _ in range(4):
            loaded = driver.execute_script(
                "return document.querySelectorAll('img.leaflet-tile-loaded').length;"
            )
            if loaded and loaded > 4:
                break
            time.sleep(2)
        tiles = driver.execute_script(
            "return document.querySelectorAll('img.leaflet-tile-loaded').length;"
        )
        path = ASSETS / out
        driver.save_screenshot(str(path))
        print(f"{out}: tiles_loaded={tiles}, size={path.stat().st_size}")
finally:
    driver.quit()
print("DONE")
