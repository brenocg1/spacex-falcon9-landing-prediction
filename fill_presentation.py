"""Rebuild Capstone PPTX cleanly for peer review (clear placeholders, big visuals, GitHub URL)."""
from __future__ import annotations

import json
from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE_TYPE
from pptx.util import Inches, Pt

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

INSTRUCTION_MARKERS = [
    "present your",
    "add the github",
    "show the screenshot",
    "show a scatter",
    "show a bar",
    "show a line",
    "show screenshots",
    "replace <",
    "place your",
    "describe how",
    "you need to",
    "find the names",
    "find 5 records",
    "calculate the",
    "list the names",
    "list the failed",
    "rank the count",
    "explore the",
    "point 1",
    "include any relevant",
    "<folium",
    "<dashboard",
    "summary of methodologies",
    "summary of all results",
    "project background and context",
    "problems you want",
]


def is_instruction(text: str) -> bool:
    t = text.lower().strip()
    if not t:
        return False
    return any(m in t for m in INSTRUCTION_MARKERS)


def clear_shape_text(shape):
    if not shape.has_text_frame:
        return
    tf = shape.text_frame
    tf.clear()
    p = tf.paragraphs[0]
    p.text = ""


def write_bullets(shape, lines: list[str], size: int = 16):
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = line
        p.level = 0
        for run in p.runs:
            run.font.size = Pt(size)
            run.font.color.rgb = RGBColor(30, 30, 30)


def largest_content_shape(slide, exclude_titles: set[str] | None = None):
    exclude_titles = exclude_titles or set()
    cands = []
    for i, shape in enumerate(slide.shapes):
        if not shape.has_text_frame:
            continue
        if slide.shapes.title is not None and shape == slide.shapes.title:
            continue
        txt = shape.text.strip()
        # skip tiny page-number like shapes
        if txt.isdigit() and len(txt) <= 2:
            continue
        area = int(shape.width) * int(shape.height)
        cands.append((area, i, shape))
    if not cands:
        return None
    cands.sort(key=lambda x: x[0], reverse=True)
    return cands[0][2]


def wipe_instructions(slide):
    for shape in list(slide.shapes):
        if not shape.has_text_frame:
            continue
        txt = shape.text.strip()
        if is_instruction(txt) or txt.startswith("<") or "GitHub URL of" in txt:
            # keep titles that are real section titles even if short
            if len(txt) < 80 and not is_instruction(txt) and not txt.startswith("<"):
                continue
            if is_instruction(txt) or txt.startswith("<"):
                clear_shape_text(shape)


def set_or_create_body(slide, lines: list[str], size: int = 15, top=1.5, left=0.5, width=12.3, height=2.2):
    shape = largest_content_shape(slide)
    if shape is None or shape.width * shape.height < Inches(2) * Inches(1):
        shape = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    else:
        # move body upward a bit by rewriting text in existing box
        pass
    write_bullets(shape, lines, size=size)
    return shape


def add_image(slide, path: Path, left=0.6, top=3.0, width=12.0):
    if path.exists():
        slide.shapes.add_picture(str(path), Inches(left), Inches(top), width=Inches(width))


def rename_title_if_placeholder(slide, new_title: str):
    for shape in slide.shapes:
        if not shape.has_text_frame:
            continue
        t = shape.text.strip()
        if t.startswith("<") and t.endswith(">"):
            clear_shape_text(shape)
            tf = shape.text_frame
            p = tf.paragraphs[0]
            run = p.add_run()
            run.text = new_title
            run.font.size = Pt(24)
            run.font.bold = True


def sql_lines(key: str) -> list[str]:
    rows = RESULTS.get("sql", {}).get(key, [])
    out = []
    for row in rows[:8]:
        out.append("• " + ", ".join(f"{k}: {v}" for k, v in row.items()))
    if not out:
        out = ["• (see data/sql_*.csv on GitHub)"]
    return out


def main():
    prs = Presentation(str(SRC))
    slides = list(prs.slides)

    # --- Slide 1 cover ---
    for shape in slides[0].shapes:
        if shape.has_text_frame and ("<Name>" in shape.text or "<Date>" in shape.text or "Breno" in shape.text or shape.text.strip() == ""):
            write_bullets(
                shape,
                [
                    "Breno Campos Gomes",
                    "August 9, 2026",
                    f"GitHub: {REPO}",
                ],
                size=18,
            )

    # Wipe instructions globally first
    for s in slides:
        wipe_instructions(s)

    # --- Slide 3 Executive Summary ---
    set_or_create_body(
        slides[2],
        [
            "Summary of methodologies",
            "• Data collection: SpaceX REST API + web scraping of Falcon 9 launch tables",
            "• Data wrangling: cleaned outcomes and created Class label (success=1 / failure=0)",
            "• EDA: Seaborn/Matplotlib charts + SQL queries in SQLite",
            "• Interactive analytics: Folium maps + Plotly Dash dashboard",
            "• Predictive analysis: GridSearchCV on Logistic Regression, SVM, Decision Tree, KNN",
            "",
            "Summary of key results",
            f"• Historical landing success rate ≈ {RESULTS.get('success_rate', 0)*100:.1f}%",
            f"• Best model: {RESULTS.get('best_model')} (CV ≈ {RESULTS.get('best_train_accuracy')}, test ≈ {RESULTS.get('best_test_accuracy')})",
            f"• Highest Dash success ratio: {RESULTS.get('best_dash_site')} ({RESULTS.get('best_dash_ratio', 0)*100:.1f}%)",
            "• Insight: orbit type + payload mass strongly influence landing success",
            f"• Project GitHub: {REPO}",
        ],
        size=14,
    )

    # --- Slide 4 Introduction ---
    set_or_create_body(
        slides[3],
        [
            "Project background",
            "• SpaceX Falcon 9 launches cost ~$62M vs competitors often >$165M",
            "• Most savings come from recovering and reusing the first stage",
            "",
            "Business problems to answer",
            "• Which features drive successful first-stage landings?",
            "• Can ML classify landing success well enough to estimate true launch cost?",
            "• Where should competing providers focus to bid competitively?",
        ],
        size=16,
    )

    # --- Slide 6 Methodology overview ---
    set_or_create_body(
        slides[5],
        [
            "End-to-end methodology",
            "1) Collect launches via SpaceX API and scrape Falcon 9 HTML tables",
            "2) Wrangle data: null checks, outcome counts, binary Class label",
            "3) EDA with visualization (site/orbit/payload/yearly trends) and SQL",
            "4) Build Folium maps (sites, outcomes, proximity) and Plotly Dash app",
            "5) Train/tune 4 classifiers; compare accuracy and confusion matrix",
            f"GitHub repository: {REPO}",
        ],
        size=15,
    )

    # --- Slide 7 Data collection overview ---
    set_or_create_body(
        slides[6],
        [
            "Two complementary collection methods",
            "• SpaceX REST API → nested JSON normalized into tabular Falcon 9 features",
            "• Web scraping → historical Falcon 9 launch HTML tables cleaned to CSV",
            "Flowcharts on next slides show each pipeline step.",
            f"Repo: {REPO}",
        ],
        size=16,
    )

    # --- Slide 8 API ---
    set_or_create_body(
        slides[7],
        [
            "SpaceX API data collection",
            "• GET /launches/past → json_normalize → resolve rocket/payload/core IDs",
            "• Filter Falcon 9 records → export dataset_part_1.csv",
            f"• Completed notebook: {URLS['api']}",
        ],
        size=15,
        height=2.0,
    )
    add_image(slides[7], ASSETS / "flow_api.png", top=3.3, width=12.0)

    # --- Slide 9 Scraping ---
    set_or_create_body(
        slides[8],
        [
            "Web scraping data collection",
            "• Fetch Falcon 9 HTML launch records",
            "• Parse tables with BeautifulSoup / pandas.read_html",
            "• Clean columns → spacex_web_scraped.csv",
            f"• Completed notebook: {URLS['scrape']}",
        ],
        size=15,
    )
    add_image(slides[8], ASSETS / "flow_scraping.png", top=3.3, width=12.0)

    # --- Slide 10 Wrangling ---
    set_or_create_body(
        slides[9],
        [
            "Data wrangling methodology",
            "• Inspect missing values and dtypes",
            "• value_counts for LaunchSite, Orbit, Outcome",
            "• Define bad_outcomes set and create Class label",
            f"• Overall success rate: {RESULTS.get('success_rate', 0)*100:.1f}%",
            f"• Completed notebook: {URLS['wrangle']}",
        ],
        size=15,
    )
    add_image(slides[9], ASSETS / "flow_wrangling.png", top=3.5, width=12.0)

    # --- Slide 11 EDA viz methodology ---
    set_or_create_body(
        slides[10],
        [
            "EDA with data visualization — charts and purpose",
            "• Flight Number vs Launch Site: site maturity over time",
            "• Payload vs Launch Site: payload profile by pad",
            "• Success Rate vs Orbit: which orbits land more reliably",
            "• Flight/Payload vs Orbit: capability evolution",
            "• Yearly success trend: operational learning curve",
            f"• Completed notebook: {URLS['eda_viz']}",
        ],
        size=15,
    )

    # --- Slide 12 SQL methodology ---
    set_or_create_body(
        slides[11],
        [
            "EDA with SQL — queries performed",
            "• Distinct launch sites; CCA% site sample",
            "• NASA total payload; average F9 v1.1 payload",
            "• First successful ground-pad landing date",
            "• Successful drone-ship landings with payload 4000–6000 kg",
            "• Mission outcome counts; max-payload boosters",
            "• 2015 drone-ship failures; ranked outcomes 2010-06-04 to 2017-03-20",
            f"• Completed notebook: {URLS['sql']}",
        ],
        size=14,
    )

    # --- Slide 13 Folium methodology ---
    set_or_create_body(
        slides[12],
        [
            "Interactive Folium map — objects added",
            "• Circles + Markers for each launch site",
            "• MarkerCluster with green/red icons for success/failure",
            "• MousePosition + PolyLine + Haversine distance to coastline/railway/highway",
            "Why: reveal geographic concentration and proximity constraints for operations",
            f"• Completed notebook: {URLS['folium']}",
        ],
        size=15,
    )

    # --- Slide 14 Dash methodology ---
    set_or_create_body(
        slides[13],
        [
            "Plotly Dash dashboard — plots and interactions",
            "• Dropdown: All Sites or a specific launch site",
            "• Pie chart: success counts / success-failure ratio",
            "• Range slider: payload 0–10,000 kg",
            "• Scatter: Payload vs outcome colored by booster category",
            f"• Best site by success ratio: {RESULTS.get('best_dash_site')}",
            f"• Completed app: {URLS['dash']}",
        ],
        size=15,
    )

    # --- Slide 15 Predictive methodology ---
    set_or_create_body(
        slides[14],
        [
            "Predictive analysis (classification) methodology",
            "• Features from one-hot encoded dataset_part_3 + StandardScaler",
            "• Train/test split (random_state=2)",
            "• GridSearchCV for Logistic Regression, SVM, Decision Tree, KNN",
            "• Compare CV/test accuracy and inspect confusion matrix",
            f"• Best model: {RESULTS.get('best_model')}",
            f"• Completed notebook: {URLS['ml']}",
        ],
        size=14,
    )
    add_image(slides[14], ASSETS / "flow_ml.png", top=3.6, width=11.5)

    # --- EDA result slides 18-23 ---
    eda = [
        (17, "Flight Number vs Launch Site", "eda_flight_vs_launchsite.png",
         "Later flights at mature sites show denser successful landings."),
        (18, "Payload vs Launch Site", "eda_payload_vs_launchsite.png",
         "Payload mass profiles differ by pad; heavier payloads concentrate on selected sites."),
        (19, "Success Rate vs Orbit Type", "eda_success_vs_orbit.png",
         f"Orbit success rates (%): {RESULTS.get('orbit_success')}"),
        (20, "Flight Number vs Orbit Type", "eda_flight_vs_orbit.png",
         "Success improves for several orbits as flight experience grows."),
        (21, "Payload vs Orbit Type", "eda_payload_vs_orbit.png",
         "GTO missions often combine heavier payloads with lower landing success."),
        (22, "Launch Success Yearly Trend", "eda_yearly_success_trend.png",
         f"Yearly success trend (%): {RESULTS.get('yearly_success')} — strong improvement after 2013."),
    ]
    for idx, title, img, note in eda:
        set_or_create_body(slides[idx], [note, f"GitHub EDA notebook: {URLS['eda_viz']}"], size=14)
        add_image(slides[idx], ASSETS / img, top=2.4, width=11.2)

    # --- SQL result slides 24-33 ---
    sql_map = [
        (23, "All unique launch sites", "unique_launch_sites"),
        (24, "Launch sites beginning with CCA (5 records)", "cca_sites"),
        (25, "Total payload mass carried for NASA customers", "nasa_total_payload"),
        (26, "Average payload mass for F9 v1.1 boosters", "avg_payload_f9_v1_1"),
        (27, "First successful ground-pad landing date", "first_successful_ground_landing"),
        (28, "Successful drone-ship landings with payload 4000–6000 kg", "drone_ship_4000_6000"),
        (29, "Mission outcome success vs failure counts", "mission_outcomes"),
        (30, "Boosters that carried the maximum payload", "max_payload_boosters"),
        (31, "Failed drone-ship landings in 2015", "failed_2015"),
        (32, "Ranked landing outcomes (2010-06-04 to 2017-03-20)", "rank_landing_2010_2017"),
    ]
    for idx, title, key in sql_map:
        lines = [title, *sql_lines(key), f"GitHub SQL notebook: {URLS['sql']}"]
        set_or_create_body(slides[idx], lines, size=13)

    # --- Folium screenshots 35-37 ---
    rename_title_if_placeholder(slides[34], "Launch Site Markers on Map")
    set_or_create_body(
        slides[34],
        [
            "Launch site markers across Florida and California pads.",
            "Blue markers = sites; green/red points = success/failure outcomes.",
            f"Notebook: {URLS['folium']}",
        ],
        size=14,
    )
    add_image(slides[34], ASSETS / "folium_sites_outcomes.png", top=2.5, width=11)

    rename_title_if_placeholder(slides[35], "Color-Labeled Launch Outcomes")
    set_or_create_body(
        slides[35],
        [
            "Marker clusters show successful (green) and failed (red) landings by geography.",
            "Failures and successes concentrate near active coastal launch complexes.",
            f"Notebook: {URLS['folium']}",
        ],
        size=14,
    )
    add_image(slides[35], ASSETS / "folium_sites_outcomes.png", top=2.5, width=11)

    rename_title_if_placeholder(slides[36], "Launch Site Proximity Analysis")
    set_or_create_body(
        slides[36],
        [
            f"Haversine proximity distances (km): {RESULTS.get('proximity_km')}",
            "Pads are close to coastline and transport corridors — operational constraint and advantage.",
            f"Notebook: {URLS['folium']}",
        ],
        size=14,
    )
    add_image(slides[36], ASSETS / "folium_proximity.png", top=2.6, width=9.5)

    # --- Dash screenshots 39-41 ---
    rename_title_if_placeholder(slides[38], "Success Count Pie Chart — All Sites")
    set_or_create_body(
        slides[38],
        [
            "Pie chart of total successful launches by site in the Dash app.",
            f"App: {URLS['dash']}",
        ],
        size=14,
    )
    add_image(slides[38], ASSETS / "dash_pie_all_sites.png", top=2.3, width=10)

    rename_title_if_placeholder(slides[39], f"Highest Success Ratio — {RESULTS.get('best_dash_site')}")
    set_or_create_body(
        slides[39],
        [
            f"{RESULTS.get('best_dash_site')} has the highest success ratio "
            f"({RESULTS.get('best_dash_ratio', 0)*100:.1f}%).",
            f"App: {URLS['dash']}",
        ],
        size=14,
    )
    add_image(slides[39], ASSETS / "dash_pie_best_site.png", top=2.3, width=10)

    rename_title_if_placeholder(slides[40], "Payload vs Launch Outcome Scatter")
    set_or_create_body(
        slides[40],
        [
            "Interactive scatter of payload mass vs outcome, colored by booster version category.",
            "Range slider explores 0–10,000 kg; mid payloads often show stronger success density.",
            f"App: {URLS['dash']}",
        ],
        size=14,
    )
    add_image(slides[40], ASSETS / "dash_scatter_payload.png", top=2.5, width=10)

    # --- ML results 43-44 ---
    metrics_lines = [
        "Classification model accuracy (GridSearchCV)",
        *[
            f"• {m['Algorithm']}: training={m['Training Accuracy']}, test={m['Test Accuracy']}"
            for m in RESULTS.get("model_metrics", [])
        ],
        f"Best by CV training score: {RESULTS.get('best_model')} ({RESULTS.get('best_train_accuracy')})",
        f"Test accuracy of tuned models ≈ {RESULTS.get('best_test_accuracy')}",
        f"Notebook: {URLS['ml']}",
    ]
    set_or_create_body(slides[42], metrics_lines, size=14)
    add_image(slides[42], ASSETS / "ml_model_accuracy.png", top=3.7, width=9)

    set_or_create_body(
        slides[43],
        [
            f"Confusion matrix — {RESULTS.get('best_model')}",
            f"Matrix values: {RESULTS.get('confusion_matrix')}",
            "Most predictions fall on the correct diagonal, supporting ~83% test accuracy.",
            "False negatives/positives remain — useful for risk-aware cost estimation.",
            f"Notebook: {URLS['ml']}",
        ],
        size=14,
    )
    add_image(slides[43], ASSETS / "ml_confusion_matrix.png", top=3.0, width=5.5)

    # --- Conclusions ---
    set_or_create_body(
        slides[44],
        [
            "Conclusions",
            "1. First-stage reuse is the main economic moat behind Falcon 9 pricing.",
            "2. Orbit, payload mass, and site experience are the strongest landing predictors.",
            f"3. Tuned models reach ~{RESULTS.get('best_test_accuracy', 0)*100:.1f}% test accuracy; "
            f"{RESULTS.get('best_model')} leads on CV score.",
            "4. Creative takeaway: competitors should prioritize high-success orbit profiles "
            "(SSO/ES-L1/GEO-like) and coastal landing logistics before chasing raw cadence.",
            "5. Innovative insight: yearly success jumped from ~10% (2013) toward ~100% (2020), "
            "so time/experience is itself a feature — early-program risk differs from mature ops.",
            f"6. Full reproducible project: {REPO}",
        ],
        size=14,
    )

    # --- Appendix ---
    set_or_create_body(
        slides[45],
        [
            "Appendix / assets",
            "• notebooks/ — API, scraping, wrangling, EDA, SQL, Folium, ML",
            "• dash/spacex_dash_app.py — interactive dashboard",
            "• maps/ — Folium HTML exports",
            "• data/ — CSVs and SQL query outputs",
            "• presentation-assets/ — charts used in this deck",
            f"• GitHub: {REPO}",
        ],
        size=15,
    )

    prs.save(str(OUT))
    print("saved", OUT)


if __name__ == "__main__":
    main()
