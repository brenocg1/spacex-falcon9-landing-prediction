"""Fill Coursera Capstone PPTX with project content and assets."""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Emu, Inches, Pt

ROOT = Path(__file__).resolve().parent
BASE = ROOT.parent
ASSETS = ROOT / "presentation-assets"
RESULTS = json.loads((ROOT / "data" / "results_summary.json").read_text(encoding="utf-8"))

REPO = "https://github.com/brenocg1/spacex-falcon9-landing-prediction"
URLS = {
    "api": f"{REPO}/blob/main/notebooks/01_Data_Collection_API.ipynb",
    "scrape": f"{REPO}/blob/main/notebooks/02_Data_Collection_WebScraping.ipynb",
    "wrangle": f"{REPO}/blob/main/notebooks/03_Data_Wrangling.ipynb",
    "eda_viz": f"{REPO}/blob/main/notebooks/04_EDA_Data_Visualization.ipynb",
    "sql": f"{REPO}/blob/main/notebooks/05_EDA_SQL.ipynb",
    "folium": f"{REPO}/blob/main/notebooks/06_Interactive_Visual_Analytics_Folium.ipynb",
    "dash": f"{REPO}/blob/main/dash/spacex_dash_app.py",
    "ml": f"{REPO}/blob/main/notebooks/08_Machine_Learning_Prediction.ipynb",
    "repo": REPO,
}

SRC = BASE / "ds-capstone-template-coursera.pptx"
OUT = ROOT / "Data_Science_Capstone_Project_Presentation.pptx"


def clear_text_frame(tf):
    for p in tf.paragraphs:
        for r in p.runs:
            r.text = ""
        p.text = ""


def set_shape_text(shape, text: str, size: int | None = None, bold: bool | None = None):
    if not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    run = p.add_run()
    run.text = text
    if size:
        run.font.size = Pt(size)
    if bold is not None:
        run.font.bold = bold


def replace_placeholders(shape, mapping: dict[str, str]):
    if not hasattr(shape, "text") or not shape.has_text_frame:
        return
    full = shape.text
    new = full
    for old, val in mapping.items():
        if old in new:
            new = new.replace(old, val)
    # Also replace common instruction phrases wholesale when mapping has exact keys
    if new != full:
        # Keep first paragraph styling roughly
        tf = shape.text_frame
        # Simple approach: put all text in first paragraph
        tf.clear()
        # Split by newlines for bullets
        lines = new.split("\n")
        for i, line in enumerate(lines):
            p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            run = p.add_run()
            run.text = line
            run.font.size = Pt(14)


def find_body_shape(slide):
    """Largest text shape that is not the title."""
    candidates = []
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        if shape == slide.shapes.title:
            continue
        text = shape.text.strip()
        if not text:
            continue
        candidates.append((shape.width * shape.height, shape))
    if not candidates:
        return None
    candidates.sort(reverse=True)
    return candidates[0][1]


def set_body(slide, text: str, font_size: int = 16):
    shape = find_body_shape(slide)
    if shape is None:
        # create a text box
        shape = slide.shapes.add_textbox(Inches(0.6), Inches(1.6), Inches(12), Inches(5))
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    lines = text.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        run = p.add_run()
        run.text = line
        run.font.size = Pt(font_size)
        run.font.color.rgb = RGBColor(40, 40, 40)


def add_picture_fit(slide, image_path: Path, left=0.7, top=2.0, width=12.0):
    if not image_path.exists():
        print("missing image", image_path)
        return
    slide.shapes.add_picture(str(image_path), Inches(left), Inches(top), width=Inches(width))


def sql_text(key: str) -> str:
    rows = RESULTS.get("sql", {}).get(key, [])
    return json.dumps(rows, ensure_ascii=False)


def main():
    prs = Presentation(str(SRC))
    slides = list(prs.slides)

    # Slide 1 title
    s = slides[0]
    for shape in s.shapes:
        if shape.has_text_frame:
            t = shape.text
            if "<Name>" in t or "<Date>" in t or t.strip() in {"", "<Name>\n<Date>"}:
                set_shape_text(shape, "Breno Campos Gomes\nAugust 9, 2026", size=20)
            elif "IBM" in t or "Data Science" in t or "Capstone" in t:
                pass

    # Slide 3 Executive Summary
    set_body(
        slides[2],
        "Summary of methodologies\n"
        "• Collected Falcon 9 data via SpaceX REST API and web scraping\n"
        "• Performed data wrangling and created a binary landing Class label\n"
        "• EDA with visualization (Seaborn/Matplotlib) and SQL (SQLite)\n"
        "• Interactive analytics with Folium maps and Plotly Dash\n"
        "• Built/tuned Logistic Regression, SVM, Decision Tree, and KNN\n\n"
        "Summary of all results\n"
        f"• Historical success rate ≈ {RESULTS.get('success_rate', 0)*100:.1f}%\n"
        f"• Best model: {RESULTS.get('best_model')} "
        f"(CV train ≈ {RESULTS.get('best_train_accuracy', 0)*100:.1f}%, "
        f"test ≈ {RESULTS.get('best_test_accuracy', 0)*100:.1f}%)\n"
        f"• Highest Dash success ratio site: {RESULTS.get('best_dash_site')} "
        f"({RESULTS.get('best_dash_ratio', 0)*100:.1f}%)\n"
        "• Yearly success trend improved strongly after 2013\n"
        f"• GitHub: {URLS['repo']}",
        font_size=15,
    )

    # Slide 4 Introduction
    set_body(
        slides[3],
        "Project background and context\n"
        "SpaceX advertises Falcon 9 launches at about $62M, while competitors can exceed $165M. "
        "Most of that advantage comes from recovering and reusing the first stage.\n\n"
        "Problems we want to answer\n"
        "1. Which features (payload, orbit, site, flight history) drive successful landings?\n"
        "2. Can we classify landing success accurately enough to estimate true launch cost?\n"
        "3. Where should alternate providers focus operationally to compete?",
        font_size=16,
    )

    # Slide 6 Methodology overview
    set_body(
        slides[5],
        "Data collection methodology\n"
        "• SpaceX REST API (`/launches/past`) + IBM static JSON fallback\n"
        "• Web scraping of Falcon 9 HTML launch tables\n\n"
        "Data wrangling\n"
        "• Missing-value checks, outcome counting, Class=1 success / Class=0 failure\n\n"
        "EDA\n"
        "• Visualization + SQL queries on launch sites, payloads, and landing outcomes\n\n"
        "Interactive analytics\n"
        "• Folium site/outcome/proximity maps + Plotly Dash pie & scatter dashboard\n\n"
        "Predictive analysis\n"
        "• GridSearchCV for LR, SVM, Decision Tree, KNN; compare accuracy + confusion matrix",
        font_size=14,
    )

    # Slide 7 Data Collection overview
    set_body(
        slides[6],
        "Data sets were collected using two complementary approaches:\n"
        "1) SpaceX REST API — programmatic JSON extraction and normalization\n"
        "2) Web scraping — HTML Falcon 9 launch records\n\n"
        "Flowcharts on the next slides summarize each process.\n"
        f"Project repository: {URLS['repo']}",
        font_size=16,
    )

    # Slide 8 API
    set_body(
        slides[7],
        "SpaceX API flow\n"
        "GET /launches/past → json_normalize → resolve rocket/payload/core IDs → "
        "filter Falcon 9 → dataset_part_1.csv\n\n"
        f"GitHub URL: {URLS['api']}",
        font_size=15,
    )
    add_picture_fit(slides[7], ASSETS / "flow_api.png", top=3.2, width=11.5)

    # Slide 9 Scraping
    set_body(
        slides[8],
        "Web scraping flow\n"
        "Fetch HTML launch records → BeautifulSoup / pandas.read_html → clean columns → "
        "spacex_web_scraped.csv\n\n"
        f"GitHub URL: {URLS['scrape']}",
        font_size=15,
    )
    add_picture_fit(slides[8], ASSETS / "flow_scraping.png", top=3.2, width=11.5)

    # Slide 10 Wrangling
    set_body(
        slides[9],
        "Wrangling process\n"
        "Load dataset_part_1 → inspect nulls/dtypes → value_counts(LaunchSite/Orbit/Outcome) → "
        "define bad_outcomes → create Class label\n\n"
        f"Overall success rate: {RESULTS.get('success_rate', 0)*100:.1f}%\n"
        f"GitHub URL: {URLS['wrangle']}",
        font_size=15,
    )
    add_picture_fit(slides[9], ASSETS / "flow_wrangling.png", top=3.4, width=11.5)

    # Slide 11 EDA viz methodology
    set_body(
        slides[10],
        "Charts plotted and why\n"
        "• Flight Number vs Launch Site — site experience over time\n"
        "• Payload vs Launch Site — payload profiles by pad\n"
        "• Success Rate vs Orbit — which orbits land more reliably\n"
        "• Flight/Payload vs Orbit — capability evolution\n"
        "• Yearly success trend — operational learning curve\n\n"
        f"GitHub URL: {URLS['eda_viz']}",
        font_size=15,
    )

    # Slide 12 SQL methodology
    set_body(
        slides[11],
        "SQL queries performed\n"
        "• Distinct launch sites\n"
        "• Records where Launch_Site LIKE 'CCA%'\n"
        "• Total NASA payload mass; average F9 v1.1 payload\n"
        "• First successful ground-pad landing date\n"
        "• Successful drone-ship landings with payload 4000–6000 kg\n"
        "• Mission outcome counts; max-payload boosters\n"
        "• 2015 drone-ship failures; ranked landing outcomes 2010–2017\n\n"
        f"GitHub URL: {URLS['sql']}",
        font_size=14,
    )

    # Slide 13 Folium methodology
    set_body(
        slides[12],
        "Folium map objects\n"
        "• Circles + Markers for each launch site\n"
        "• MarkerCluster with green/red icons for success/failure\n"
        "• MousePosition, PolyLine, and Haversine distances to coastline/railway/highway\n\n"
        "Why: reveal geographic concentration of pads and proximity constraints.\n"
        f"GitHub URL: {URLS['folium']}",
        font_size=15,
    )

    # Slide 14 Dash methodology
    set_body(
        slides[13],
        "Plotly Dash interactions\n"
        "• Site dropdown (All Sites or specific pad)\n"
        "• Success pie chart\n"
        "• Payload range slider (0–10,000 kg)\n"
        "• Payload vs outcome scatter colored by booster category\n\n"
        f"Best site by success ratio: {RESULTS.get('best_dash_site')}\n"
        f"GitHub URL: {URLS['dash']}",
        font_size=15,
    )

    # Slide 15 Predictive methodology
    set_body(
        slides[14],
        "Model development process\n"
        "Features (one-hot part_3) → StandardScaler → train/test split → "
        "GridSearchCV for LR/SVM/Tree/KNN → compare CV & test accuracy → confusion matrix\n\n"
        f"Best model: {RESULTS.get('best_model')}\n"
        f"GitHub URL: {URLS['ml']}",
        font_size=15,
    )
    add_picture_fit(slides[14], ASSETS / "flow_ml.png", top=3.5, width=11.5)

    # Results EDA slides 18-23 (indices 17-22)
    eda_imgs = [
        (17, "Flight Number vs Launch Site", "eda_flight_vs_launchsite.png",
         "Later flights at mature sites show higher success density."),
        (18, "Payload vs Launch Site", "eda_payload_vs_launchsite.png",
         "Payload profiles differ by site; heavier payloads cluster at certain pads."),
        (19, "Success Rate vs Orbit Type", "eda_success_vs_orbit.png",
         f"Orbit success rates: {RESULTS.get('orbit_success')}"),
        (20, "Flight Number vs Orbit Type", "eda_flight_vs_orbit.png",
         "Success improves for several orbits as flight number increases."),
        (21, "Payload vs Orbit Type", "eda_payload_vs_orbit.png",
         "GTO missions often carry heavier payloads with lower landing success."),
        (22, "Launch Success Yearly Trend", "eda_yearly_success_trend.png",
         f"Yearly success (%): {RESULTS.get('yearly_success')}"),
    ]
    for idx, title, img, note in eda_imgs:
        set_body(slides[idx], f"{note}", font_size=14)
        add_picture_fit(slides[idx], ASSETS / img, top=2.2, width=11.0)

    # SQL result slides 24-33 (indices 23-32)
    sql_slides = [
        (23, "All Launch Site Names", "unique_launch_sites"),
        (24, "Launch Site Names Begin with 'CCA'", "cca_sites"),
        (25, "Total Payload Mass (NASA)", "nasa_total_payload"),
        (26, "Average Payload Mass by F9 v1.1", "avg_payload_f9_v1_1"),
        (27, "First Successful Ground Landing Date", "first_successful_ground_landing"),
        (28, "Successful Drone Ship Landing 4000–6000 kg", "drone_ship_4000_6000"),
        (29, "Total Successful and Failure Mission Outcomes", "mission_outcomes"),
        (30, "Boosters Carried Maximum Payload", "max_payload_boosters"),
        (31, "2015 Launch Records (Failed drone ship)", "failed_2015"),
        (32, "Rank Landing Outcomes 2010-06-04 to 2017-03-20", "rank_landing_2010_2017"),
    ]
    for idx, title, key in sql_slides:
        set_body(
            slides[idx],
            f"Query result for: {title}\n{sql_text(key)}\n\nGitHub: {URLS['sql']}",
            font_size=12,
        )

    # Folium screenshots slides 35-37 (indices 34-36)
    set_body(slides[34], "All launch site location markers on a global/regional map.\nBlue stars/points mark pads; green/red points show outcomes.", font_size=14)
    add_picture_fit(slides[34], ASSETS / "folium_sites_outcomes.png", top=2.3, width=11)

    set_body(slides[35], "Color-labeled launch outcomes (green = success, red = failure) clustered near Florida and California sites.", font_size=14)
    add_picture_fit(slides[35], ASSETS / "folium_sites_outcomes.png", top=2.3, width=11)

    set_body(
        slides[36],
        f"Proximity analysis with distances (km): {RESULTS.get('proximity_km')}. "
        "Launch pads are close to coastline and transport corridors.",
        font_size=14,
    )
    add_picture_fit(slides[36], ASSETS / "folium_proximity.png", top=2.4, width=9)

    # Dash screenshots 39-41 (indices 38-40)
    set_body(slides[38], "Launch success count for all sites (pie chart).", font_size=14)
    add_picture_fit(slides[38], ASSETS / "dash_pie_all_sites.png", top=2.2, width=10)

    set_body(
        slides[39],
        f"Pie chart for highest success-ratio site: {RESULTS.get('best_dash_site')} "
        f"({RESULTS.get('best_dash_ratio', 0)*100:.1f}%).",
        font_size=14,
    )
    add_picture_fit(slides[39], ASSETS / "dash_pie_best_site.png", top=2.2, width=10)

    set_body(
        slides[40],
        "Payload vs Launch Outcome scatter with booster version categories. "
        "Use the range slider in the Dash app to explore 0–10,000 kg payloads.",
        font_size=14,
    )
    add_picture_fit(slides[40], ASSETS / "dash_scatter_payload.png", top=2.3, width=10)

    # Classification accuracy slide 43 (index 42)
    metrics_txt = "\n".join(
        f"• {m['Algorithm']}: train={m['Training Accuracy']}, test={m['Test Accuracy']}"
        for m in RESULTS.get("model_metrics", [])
    )
    set_body(
        slides[42],
        f"Model accuracy comparison\n{metrics_txt}\n\n"
        f"Highest CV training accuracy: {RESULTS.get('best_model')} "
        f"({RESULTS.get('best_train_accuracy')}). Test accuracy of tuned models ≈ {RESULTS.get('best_test_accuracy')}.",
        font_size=14,
    )
    add_picture_fit(slides[42], ASSETS / "ml_model_accuracy.png", top=3.6, width=9)

    # Confusion matrix slide 44 (index 43)
    set_body(
        slides[43],
        f"Confusion matrix for {RESULTS.get('best_model')}. "
        f"Matrix values: {RESULTS.get('confusion_matrix')}. "
        "True positives/negatives dominate, supporting ~83% test accuracy.",
        font_size=14,
    )
    add_picture_fit(slides[43], ASSETS / "ml_confusion_matrix.png", top=2.5, width=6)

    # Conclusions slide 45 (index 44)
    set_body(
        slides[44],
        "1. Reusable first-stage success is the core cost advantage behind Falcon 9 pricing.\n"
        "2. Orbit type, payload mass, and site experience are strong predictors of landing outcome.\n"
        f"3. Tuned classifiers reach ~{RESULTS.get('best_test_accuracy', 0)*100:.1f}% test accuracy; "
        f"{RESULTS.get('best_model')} leads on CV training score.\n"
        "4. Insight: competitors should prioritize mission profiles similar to high-success orbits "
        "(e.g., SSO/ES-L1/GEO-like regimes) and invest in landing infrastructure near coastal pads.\n"
        f"5. Full project: {URLS['repo']}",
        font_size=15,
    )

    # Appendix
    set_body(
        slides[45],
        "Appendix assets\n"
        "• Notebooks under /notebooks\n"
        "• Dash app under /dash/spacex_dash_app.py\n"
        "• SQL outputs under /data/sql_*.csv\n"
        "• Folium HTML maps under /maps\n"
        "• Charts under /presentation-assets\n"
        f"• Repository: {URLS['repo']}",
        font_size=15,
    )

    prs.save(str(OUT))
    # Also copy to course root with Coursera-friendly names later
    print("saved", OUT)


if __name__ == "__main__":
    main()
