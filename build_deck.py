"""Build a clean, fully controlled Capstone deck (16:9) that fits all content on-slide."""
from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "presentation-assets"
RESULTS = json.loads((ROOT / "data" / "results_summary.json").read_text(encoding="utf-8"))
OUT = ROOT / "Data_Science_Capstone_Project_Presentation.pptx"

REPO = "https://github.com/brenocg1/spacex-falcon9-landing-prediction"
NB = f"{REPO}/blob/main/notebooks"
URLS = {
    "api": f"{NB}/01_Data_Collection_API.ipynb",
    "scrape": f"{NB}/02_Data_Collection_WebScraping.ipynb",
    "wrangle": f"{NB}/03_Data_Wrangling.ipynb",
    "eda_viz": f"{NB}/04_EDA_Data_Visualization.ipynb",
    "sql": f"{NB}/05_EDA_SQL.ipynb",
    "folium": f"{NB}/06_Interactive_Visual_Analytics_Folium.ipynb",
    "dash": f"{REPO}/blob/main/dash/spacex_dash_app.py",
    "ml": f"{NB}/08_Machine_Learning_Prediction.ipynb",
}

SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)

NAVY = RGBColor(0x0B, 0x1F, 0x3A)
BLUE = RGBColor(0x3B, 0x9D, 0xF0)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT = RGBColor(0xD9, 0xE4, 0xF0)
GREY = RGBColor(0x33, 0x33, 0x33)


def new_deck() -> Presentation:
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H
    return prs


def blank(prs: Presentation):
    return prs.slides.add_slide(prs.slide_layouts[6])


def fill_background(slide, color: RGBColor):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = color


def add_text(
    slide,
    text_lines,
    left,
    top,
    width,
    height,
    size=16,
    color=GREY,
    bold=False,
    align=PP_ALIGN.LEFT,
    space_after=6,
):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.05)
    if isinstance(text_lines, str):
        text_lines = [text_lines]
    for i, line in enumerate(text_lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def slide_title(slide, title: str, sub: str | None = None, dark=False):
    add_text(
        slide,
        title,
        Inches(0.6),
        Inches(0.35),
        SLIDE_W - Inches(1.2),
        Inches(0.8),
        size=30,
        color=WHITE if dark else NAVY,
        bold=True,
    )
    line = slide.shapes.add_shape(1, Inches(0.6), Inches(1.15), SLIDE_W - Inches(1.2), Pt(2.5))
    line.fill.solid()
    line.fill.fore_color.rgb = BLUE
    line.line.fill.background()
    line.shadow.inherit = False
    if sub:
        add_text(
            slide,
            sub,
            Inches(0.6),
            Inches(1.25),
            SLIDE_W - Inches(1.2),
            Inches(0.5),
            size=14,
            color=BLUE if not dark else LIGHT,
            bold=True,
        )


def fit_image(slide, img: Path, left, top, max_w, max_h):
    """Place image scaled to fit fully inside the given box."""
    if not img.exists():
        print("MISSING IMAGE:", img)
        return
    with Image.open(img) as im:
        w, h = im.size
    ratio = w / h
    box_ratio = max_w / max_h
    if ratio >= box_ratio:
        draw_w = max_w
        draw_h = int(max_w / ratio)
    else:
        draw_h = max_h
        draw_w = int(max_h * ratio)
    off_l = left + int((max_w - draw_w) / 2)
    off_t = top + int((max_h - draw_h) / 2)
    slide.shapes.add_picture(str(img), off_l, off_t, width=draw_w, height=draw_h)


def cover(prs):
    s = blank(prs)
    fill_background(s, NAVY)
    add_text(s, "SpaceX Falcon 9", Inches(1.0), Inches(2.0), Inches(11.3), Inches(1.0),
             size=48, color=WHITE, bold=True)
    add_text(s, "First Stage Landing Prediction", Inches(1.0), Inches(3.0), Inches(11.3), Inches(1.0),
             size=40, color=BLUE, bold=True)
    add_text(s, "IBM Applied Data Science Capstone", Inches(1.0), Inches(4.1), Inches(11.3), Inches(0.5),
             size=20, color=LIGHT)
    add_text(
        s,
        ["Breno Campos Gomes", "August 9, 2026", f"GitHub: {REPO}"],
        Inches(1.0),
        Inches(4.8),
        Inches(11.3),
        Inches(1.4),
        size=16,
        color=LIGHT,
    )


def outline(prs):
    s = blank(prs)
    slide_title(s, "Outline")
    add_text(
        s,
        [
            "1. Executive Summary",
            "2. Introduction",
            "3. Methodology (Data Collection, Wrangling, EDA, Interactive Analytics, ML)",
            "4. Results (EDA visualization, EDA with SQL, Folium, Plotly Dash, Predictive Analysis)",
            "5. Conclusion",
            "6. Appendix and GitHub repository",
        ],
        Inches(0.9),
        Inches(1.9),
        Inches(11.5),
        Inches(4.5),
        size=20,
    )


def section(prs, number: str, title: str):
    s = blank(prs)
    fill_background(s, NAVY)
    add_text(s, number, Inches(1.0), Inches(2.6), Inches(11.3), Inches(0.7), size=20, color=BLUE, bold=True)
    add_text(s, title, Inches(1.0), Inches(3.2), Inches(11.3), Inches(1.2), size=40, color=WHITE, bold=True)


def content_slide(prs, title, bullets, sub=None, size=16, image=None, image_side="right", github=None):
    s = blank(prs)
    slide_title(s, title, sub)
    top = Inches(1.9)
    if image is None:
        add_text(s, bullets, Inches(0.7), top, SLIDE_W - Inches(1.4), Inches(4.9), size=size)
    elif image_side == "right":
        add_text(s, bullets, Inches(0.7), top, Inches(5.5), Inches(4.9), size=size)
        fit_image(s, image, Inches(6.4), Inches(1.75), Inches(6.4), Inches(4.9))
    else:  # bottom
        add_text(s, bullets, Inches(0.7), top, SLIDE_W - Inches(1.4), Inches(1.5), size=size)
        fit_image(s, image, Inches(1.2), Inches(3.4), Inches(10.9), Inches(3.4))
    if github:
        add_text(
            s,
            f"GitHub: {github}",
            Inches(0.7),
            Inches(6.85),
            SLIDE_W - Inches(1.4),
            Inches(0.45),
            size=10,
            color=BLUE,
        )
    return s


def sql_rows(key, limit=8):
    rows = RESULTS.get("sql", {}).get(key, [])
    out = []
    for r in rows[:limit]:
        out.append("• " + ",  ".join(f"{k} = {v}" for k, v in r.items()))
    if len(rows) > limit:
        out.append(f"… {len(rows) - limit} more rows (see notebook)")
    return out or ["• (see notebook output)"]


def pct(d: dict, n=6):
    if not d:
        return ""
    items = list(d.items())[:n]
    return ",  ".join(f"{k}: {v}%" for k, v in items)


def main():
    prs = new_deck()

    # 1 cover, 2 outline
    cover(prs)
    outline(prs)

    # 3 Executive Summary
    content_slide(
        prs,
        "Executive Summary",
        [
            "Methodologies used",
            "• Data collection: SpaceX REST API (/launches/past) plus web scraping of Falcon 9 launch tables",
            "• Data wrangling: null analysis, outcome classification, binary Class label (1 = landed, 0 = failed)",
            "• EDA: Seaborn/Matplotlib charts and SQL queries executed on a SQLite database",
            "• Interactive analytics: Folium maps (sites, outcomes, proximity) and a Plotly Dash dashboard",
            "• Predictive analysis: GridSearchCV tuning of Logistic Regression, SVM, Decision Tree and KNN",
            "",
            "Key results",
            f"• Historical first-stage landing success rate: {RESULTS.get('success_rate', 0)*100:.1f}%",
            f"• All four tuned classifiers reach {RESULTS.get('best_test_accuracy', 0)*100:.1f}% test accuracy; "
            f"{RESULTS.get('best_model')} has the highest cross-validation score ({RESULTS.get('best_train_accuracy')})",
            f"• {RESULTS.get('best_dash_site')} shows the highest launch success ratio ({RESULTS.get('best_dash_ratio', 0)*100:.1f}%)",
            "• Orbit type and payload mass are the strongest drivers of landing outcome",
            "• Yearly success grew from 0% up to 2013 to 83–90% between 2017 and 2020",
        ],
        sub="Methods used and the key results of the project",
        size=14,
        github=REPO,
    )

    # 4 Introduction
    content_slide(
        prs,
        "Introduction",
        [
            "Project background and context",
            "• SpaceX advertises Falcon 9 launches near $62 million, while rival providers often exceed $165 million.",
            "• Nearly all of that cost advantage comes from recovering and reusing the rocket's first stage.",
            "• If we can predict whether the first stage will land, we can estimate the real cost of a launch.",
            "",
            "Problems we want to answer",
            "• Which factors (payload mass, orbit, launch site, flight experience) determine landing success?",
            "• Can a classification model predict landing success accurately enough for cost estimation?",
            "• Where should a competing launch provider focus in order to bid competitively against SpaceX?",
        ],
        sub="Project background and the problems to solve",
        size=15,
        github=REPO,
    )

    # 5 Section: Methodology
    section(prs, "Section 1", "Methodology")

    # 6 Methodology overview
    content_slide(
        prs,
        "Methodology",
        [
            "1. Data collection — SpaceX REST API requests plus web scraping of Falcon 9 HTML launch records.",
            "2. Data wrangling — clean missing values, count outcomes, and build the binary landing Class label.",
            "3. Exploratory data analysis — visual charts (site, orbit, payload, yearly trend) and SQL queries.",
            "4. Interactive visual analytics — Folium maps of sites, outcomes and proximity, plus a Plotly Dash app.",
            "5. Predictive analysis — build, tune and evaluate four classification models and compare their accuracy.",
        ],
        sub="Five stages from raw launch data to a tuned prediction model",
        size=17,
        github=REPO,
    )

    # 7 Data Collection API
    content_slide(
        prs,
        "Data Collection — SpaceX API",
        [
            "• Send a GET request to https://api.spacexdata.com/v4/launches/past",
            "• Normalize the nested JSON response with pandas json_normalize",
            "• Resolve rocket, payload, core and launchpad IDs into readable columns",
            "• Filter Falcon 9 launches and export the analysis table dataset_part_1.csv",
            f"• {RESULTS.get('api_rows')} launch records were retrieved and reduced to 90 Falcon 9 rows",
        ],
        sub="API request flow, from endpoint to analysis-ready dataset",
        size=15,
        image=ASSETS / "flow_api.png",
        image_side="bottom",
        github=URLS["api"],
    )

    # 8 Data Collection scraping
    content_slide(
        prs,
        "Data Collection — Web Scraping",
        [
            "• Request the Falcon 9 / Falcon Heavy launch records HTML page",
            "• Parse the launch tables with BeautifulSoup and pandas read_html",
            "• Clean column headers, dates, payload mass, orbit, customer and landing status",
            f"• Export {RESULTS.get('scrape_rows')} scraped rows to spacex_web_scraped.csv for cross-checking the API data",
        ],
        sub="Scraping flow, from HTML tables to a clean CSV",
        size=15,
        image=ASSETS / "flow_scraping.png",
        image_side="bottom",
        github=URLS["scrape"],
    )

    # 9 Data wrangling
    content_slide(
        prs,
        "Data Wrangling",
        [
            "• Inspect missing values per column and confirm data types",
            "• Apply value_counts to LaunchSite, Orbit and Outcome to understand the distribution",
            "• Group the landing outcomes into good and bad results (bad = ocean, drone-ship failure, none)",
            "• Create the Class label: 1 when the first stage landed successfully, 0 otherwise",
            f"• The resulting average of Class gives an overall success rate of {RESULTS.get('success_rate', 0)*100:.1f}%",
        ],
        sub="Cleaning the data and engineering the target label",
        size=15,
        image=ASSETS / "flow_wrangling.png",
        image_side="bottom",
        github=URLS["wrangle"],
    )

    # 10 EDA viz methodology
    content_slide(
        prs,
        "EDA with Data Visualization — Methodology",
        [
            "• Flight Number vs Launch Site — checks whether launch experience improves landing success per pad.",
            "• Payload Mass vs Launch Site — shows which pads handle heavier payloads and how that affects landings.",
            "• Success Rate vs Orbit Type (bar chart) — compares reliability across mission orbits.",
            "• Flight Number vs Orbit Type — shows how capability for each orbit evolved with experience.",
            "• Payload Mass vs Orbit Type — reveals the payload ranges flown to each orbit.",
            "• Yearly average success rate (line chart) — captures the operational learning curve over time.",
            "",
            "Scatter plots were chosen to expose individual launches and outliers, bar charts to compare categories, "
            "and a line chart to show the trend through time.",
        ],
        sub="Which charts were plotted and why",
        size=14,
        github=URLS["eda_viz"],
    )

    # 11 EDA SQL methodology
    content_slide(
        prs,
        "EDA with SQL — Methodology",
        [
            "• Load the SpaceX launch records into a SQLite table named SPACEXTBL.",
            "• Query the distinct launch sites and a sample of sites starting with 'CCA'.",
            "• Aggregate the total payload mass carried for NASA and the average payload of F9 v1.1 boosters.",
            "• Find the first successful ground-pad landing date with a MIN aggregation.",
            "• Filter successful drone-ship landings with payload mass between 4,000 kg and 6,000 kg.",
            "• Count successful and failed mission outcomes and identify the maximum-payload boosters.",
            "• List 2015 drone-ship failures and rank landing outcomes between 2010-06-04 and 2017-03-20.",
        ],
        sub="SQL queries used to answer the business questions",
        size=14,
        github=URLS["sql"],
    )

    # 12 Folium methodology
    content_slide(
        prs,
        "Interactive Map with Folium — Methodology",
        [
            "• folium.Circle and folium.Marker for every launch site, to see where the pads are concentrated.",
            "• MarkerCluster with green and red icons, so successful and failed landings are readable at any zoom.",
            "• MousePosition to read coordinates of nearby coastline, railway and highway points.",
            "• folium.PolyLine plus the Haversine formula to measure and display those distances.",
            "",
            "These objects were added to test whether launch sites are placed close to the coast and to transport "
            "infrastructure, which is a logistical requirement for recovering boosters.",
        ],
        sub="Map objects created and the reason for each",
        size=15,
        github=URLS["folium"],
    )

    # 13 Dash methodology
    content_slide(
        prs,
        "Dashboard with Plotly Dash — Methodology",
        [
            "• Dropdown (site-dropdown) to switch between all sites and a single launch site.",
            "• Pie chart showing total successful launches per site, or the success versus failure split for one site.",
            "• RangeSlider from 0 to 10,000 kg to filter launches by payload mass.",
            "• Scatter chart of payload mass versus launch outcome, colored by booster version category.",
            "",
            "The interactions let a user isolate one pad or one payload band and immediately see how the landing "
            "outcome changes, which a static chart cannot show.",
        ],
        sub="Plots and interactions added to the dashboard",
        size=15,
        github=URLS["dash"],
    )

    # 14 Predictive methodology
    content_slide(
        prs,
        "Predictive Analysis (Classification) — Methodology",
        [
            "• Build the feature matrix from the one-hot encoded dataset and the Class target column.",
            "• Standardize all features with StandardScaler so distance-based models are not biased by scale.",
            "• Split the data into training and test sets (80/20, random_state = 2).",
            "• Tune four classifiers with GridSearchCV and 10-fold cross-validation: Logistic Regression, SVM, "
            "Decision Tree and KNN.",
            "• Compare cross-validation and test accuracy, then inspect the confusion matrix of the best model.",
        ],
        sub="How the models were built, tuned and evaluated",
        size=15,
        image=ASSETS / "flow_ml.png",
        image_side="bottom",
        github=URLS["ml"],
    )

    # Section 2: EDA results
    section(prs, "Section 2", "Results — EDA with Data Visualization")

    eda_slides = [
        (
            "Flight Number vs Launch Site",
            "eda_flight_vs_launchsite.png",
            [
                "• CCAFS SLC-40 carries most of the early flights, where failures (blue) are concentrated.",
                "• As the flight number grows, successful landings (orange) clearly dominate at every site.",
                "• KSC LC-39A only appears after flight 25 and shows a high success density from the start, "
                "because it benefits from the experience already gained.",
            ],
        ),
        (
            "Payload Mass vs Launch Site",
            "eda_payload_vs_launchsite.png",
            [
                "• VAFB SLC-4E has no launches above roughly 10,000 kg.",
                "• Heavier payloads are handled by CCAFS SLC-40 and KSC LC-39A.",
                "• For payloads above about 7,000 kg the success rate is visibly better, so heavy missions are "
                "flown by the more mature boosters.",
            ],
        ),
        (
            "Success Rate vs Orbit Type",
            "eda_success_vs_orbit.png",
            [
                f"• Success rate by orbit: {pct(RESULTS.get('orbit_success'), 6)}",
                "• ES-L1, GEO, HEO and SSO reach a 100% landing success rate.",
                "• GTO is the weakest orbit, close to 50%, because those missions require high energy and leave "
                "little margin for a controlled return.",
            ],
        ),
        (
            "Flight Number vs Orbit Type",
            "eda_flight_vs_orbit.png",
            [
                "• In LEO the success is clearly related to the flight number: later flights almost always land.",
                "• GTO shows no visible relationship with flight number, the outcome stays mixed.",
                "• SSO and VLEO missions appear only in later flights and land consistently.",
            ],
        ),
        (
            "Payload Mass vs Orbit Type",
            "eda_payload_vs_orbit.png",
            [
                "• Heavy payloads correlate with successful landings for LEO, ISS and PO missions.",
                "• For GTO the results remain mixed regardless of payload mass.",
                "• Orbits such as SO and GEO have too few launches to draw a conclusion, which is itself a "
                "limitation of the dataset.",
            ],
        ),
        (
            "Launch Success Yearly Trend",
            "eda_yearly_success_trend.png",
            [
                f"• Yearly success rate: {pct(RESULTS.get('yearly_success'), 10)}",
                "• No landing succeeded before 2014, then the rate rose to about 33% in 2014–2015.",
                "• From 2016 onward it stays high (62% to 90%), with a small dip in 2018, showing that experience "
                "and reusable-rocket engineering improvements paid off.",
            ],
        ),
    ]
    for title, img, bullets in eda_slides:
        content_slide(
            prs, title, bullets, sub="Chart and interpretation", size=13,
            image=ASSETS / img, image_side="right", github=URLS["eda_viz"],
        )

    # Section 3: SQL results
    section(prs, "Section 3", "Results — EDA with SQL")

    sql_slides = [
        ("All Launch Site Names", "unique_launch_sites",
         "SELECT DISTINCT Launch_Site FROM SPACEXTBL",
         "Four launch sites are used: two at Cape Canaveral, one at Kennedy Space Center and one at Vandenberg."),
        ("Launch Site Names Beginning with 'CCA'", "cca_sites",
         "SELECT * FROM SPACEXTBL WHERE Launch_Site LIKE 'CCA%' LIMIT 5",
         "The first five Cape Canaveral records are early Falcon 9 flights, mostly Dragon demonstration missions."),
        ("Total Payload Mass — NASA Customers", "nasa_total_payload",
         "SELECT SUM(PAYLOAD_MASS__KG_) FROM SPACEXTBL WHERE Customer LIKE '%NASA%'",
         "NASA is the single largest customer by mass, which explains the focus on ISS resupply profiles."),
        ("Average Payload Mass — F9 v1.1", "avg_payload_f9_v1_1",
         "SELECT AVG(PAYLOAD_MASS__KG_) FROM SPACEXTBL WHERE Booster_Version LIKE 'F9 v1.1%'",
         "The early v1.1 booster averaged a modest payload, confirming that capability grew with later blocks."),
        ("First Successful Ground Pad Landing", "first_successful_ground_landing",
         "SELECT MIN(Date) FROM SPACEXTBL WHERE Landing_Outcome = 'Success (ground pad)'",
         "The first ground-pad landing marks the point where reuse became technically proven."),
        ("Drone Ship Success with Payload 4000–6000 kg", "drone_ship_4000_6000",
         "SELECT Booster_Version FROM SPACEXTBL WHERE Landing_Outcome = 'Success (drone ship)' "
         "AND PAYLOAD_MASS__KG_ BETWEEN 4000 AND 6000",
         "All of these are Full Thrust boosters, so the mid payload band is where drone-ship recovery works well."),
        ("Mission Outcomes — Success and Failure", "mission_outcomes",
         "SELECT Mission_Outcome, COUNT(*) FROM SPACEXTBL GROUP BY Mission_Outcome",
         "Almost every mission succeeded at the mission level; the difficulty is in recovering the booster, not in reaching orbit."),
        ("Boosters that Carried the Maximum Payload", "max_payload_boosters",
         "SELECT Booster_Version FROM SPACEXTBL WHERE PAYLOAD_MASS__KG_ = (SELECT MAX(PAYLOAD_MASS__KG_) FROM SPACEXTBL)",
         "All maximum-payload flights are Block 5 boosters, the most capable and most reusable version."),
        ("2015 Launch Records — Drone Ship Failures", "failed_2015",
         "SELECT Booster_Version, Launch_Site, Landing_Outcome FROM SPACEXTBL "
         "WHERE Landing_Outcome = 'Failure (drone ship)' AND substr(Date,1,4) = '2015'",
         "Both 2015 drone-ship failures happened at CCAFS with v1.1 boosters, during the early landing attempts."),
        ("Ranked Landing Outcomes (2010-06-04 to 2017-03-20)", "rank_landing_2010_2017",
         "SELECT Landing_Outcome, COUNT(*) FROM SPACEXTBL WHERE Date BETWEEN '2010-06-04' AND '2017-03-20' "
         "GROUP BY Landing_Outcome ORDER BY COUNT(*) DESC",
         "'No attempt' dominates the early period, showing that recovery only became routine after 2016."),
    ]
    for title, key, query, insight in sql_slides:
        content_slide(
            prs,
            title,
            [
                "Query:",
                query,
                "",
                "Result:",
                *sql_rows(key),
                "",
                f"Interpretation: {insight}",
            ],
            sub="SQL query, result and explanation",
            size=13,
            github=URLS["sql"],
        )

    # Section 4: Folium
    section(prs, "Section 4", "Results — Interactive Map with Folium")

    content_slide(
        prs,
        "All Launch Site Location Markers",
        [
            "• All launch sites sit within a few kilometres of the coastline, so failing stages fall over water.",
            "• Three of the four sites are in Florida, one is in California (VAFB SLC-4E).",
            "• All sites are relatively close to the equator, which adds free rotational velocity at launch.",
        ],
        sub="Global view of the launch sites",
        size=14,
        image=ASSETS / "folium_sites_outcomes.png",
        image_side="right",
        github=URLS["folium"],
    )

    content_slide(
        prs,
        "Color-Labeled Launch Outcomes",
        [
            "• Green markers are successful landings and red markers are failures, grouped by MarkerCluster.",
            "• Florida sites contain the majority of launches and therefore both most successes and most failures.",
            "• KSC LC-39A shows the highest proportion of green markers, so it is the most reliable pad.",
        ],
        sub="Success and failure markers per site",
        size=14,
        image=ASSETS / "folium_sites_outcomes.png",
        image_side="right",
        github=URLS["folium"],
    )

    prox = RESULTS.get("proximity_km", {})
    content_slide(
        prs,
        "Launch Site Proximity Analysis",
        [
            "Distances measured with the Haversine formula from CCAFS SLC-40:",
            *[f"• {k}: {v} km" for k, v in prox.items()],
            "",
            "• The pad is about 2 km from the coastline, keeping the ascent and debris path over the ocean.",
            "• Railway and highway access are within roughly the same distance, which is required to transport "
            "recovered boosters.",
            "• The site is deliberately kept away from dense population centres for safety.",
        ],
        sub="Distance to coastline, railway and highway",
        size=14,
        image=ASSETS / "folium_proximity.png",
        image_side="right",
        github=URLS["folium"],
    )

    # Section 5: Dash
    section(prs, "Section 5", "Results — Plotly Dash Dashboard")

    content_slide(
        prs,
        "Launch Success Count for All Sites",
        [
            "• The pie chart shows how the total successful launches are distributed across the four sites.",
            f"• {RESULTS.get('best_dash_site')} contributes the largest share of successful launches.",
            "• Vandenberg (VAFB SLC-4E) contributes the smallest share, because it hosts far fewer launches.",
        ],
        sub="Dashboard screenshot — success count by site",
        size=14,
        image=ASSETS / "dash_pie_all_sites.png",
        image_side="right",
        github=URLS["dash"],
    )

    content_slide(
        prs,
        f"Highest Success Ratio — {RESULTS.get('best_dash_site')}",
        [
            f"• {RESULTS.get('best_dash_site')} has the highest success ratio of all sites: "
            f"{RESULTS.get('best_dash_ratio', 0)*100:.1f}%.",
            "• Only a small fraction of its launches ended in a failed landing.",
            "• This pad handles heavy missions and newer boosters, which explains the strong result.",
        ],
        sub="Dashboard screenshot — best performing site",
        size=14,
        image=ASSETS / "dash_pie_best_site.png",
        image_side="right",
        github=URLS["dash"],
    )

    content_slide(
        prs,
        "Payload vs Launch Outcome",
        [
            "• Payloads between roughly 2,000 kg and 5,500 kg show the highest success rate.",
            "• Very heavy payloads (above about 10,000 kg) have few launches and a weaker success record.",
            "• The FT booster category performs best across the payload range, while v1.0 and v1.1 concentrate "
            "the failures.",
            "• Moving the range slider confirms this pattern for every individual payload band.",
        ],
        sub="Dashboard screenshot — payload versus outcome scatter",
        size=13,
        image=ASSETS / "dash_scatter_payload.png",
        image_side="right",
        github=URLS["dash"],
    )

    # Section 6: Predictive results
    section(prs, "Section 6", "Results — Predictive Analysis")

    metrics = RESULTS.get("model_metrics", [])
    content_slide(
        prs,
        "Classification Accuracy",
        [
            "Accuracy of all tuned models:",
            *[
                f"• {m['Algorithm']}: cross-validation {m['Training Accuracy']*100:.1f}%, "
                f"test {m['Test Accuracy']*100:.1f}%"
                for m in metrics
            ],
            "",
            f"• {RESULTS.get('best_model')} achieves the highest cross-validation score "
            f"({RESULTS.get('best_train_accuracy', 0)*100:.1f}%).",
            f"• On the held-out test set all four models converge to {RESULTS.get('best_test_accuracy', 0)*100:.1f}% "
            "accuracy, because the test set only contains 18 launches.",
            "• Therefore the Decision Tree is selected as the best model, based on cross-validation.",
        ],
        sub="Model comparison and best performing model",
        size=13,
        image=ASSETS / "ml_model_accuracy.png",
        image_side="right",
        github=URLS["ml"],
    )

    cm = RESULTS.get("confusion_matrix", [[0, 0], [0, 0]])
    tn, fp = cm[0][0], cm[0][1]
    fn, tp = cm[1][0], cm[1][1]
    content_slide(
        prs,
        "Confusion Matrix",
        [
            f"Confusion matrix of the best model ({RESULTS.get('best_model')}):",
            f"• True positives (landed and predicted to land): {tp}",
            f"• True negatives (failed and predicted to fail): {tn}",
            f"• False positives (predicted landing, actually failed): {fp}",
            f"• False negatives (predicted failure, actually landed): {fn}",
            "",
            "• The model identifies successful landings very well, which is the class that matters for cost "
            "estimation.",
            "• The remaining errors are mostly failures classified as successes, so a competitor using this model "
            "would slightly underestimate SpaceX's cost rather than overestimate it.",
        ],
        sub="Errors of the best performing model",
        size=13,
        image=ASSETS / "ml_confusion_matrix.png",
        image_side="right",
        github=URLS["ml"],
    )

    # Conclusion
    content_slide(
        prs,
        "Conclusions",
        [
            f"• Landing success is predictable: the tuned models reach {RESULTS.get('best_test_accuracy', 0)*100:.1f}% "
            f"test accuracy, and {RESULTS.get('best_model')} gives the best cross-validation score "
            f"({RESULTS.get('best_train_accuracy', 0)*100:.1f}%).",
            "• Orbit type is the strongest single driver: ES-L1, GEO, HEO and SSO land 100% of the time, while GTO "
            "stays near 50%.",
            "• Payload mass matters in combination with orbit: mid-range payloads (2,000–5,500 kg) land most often.",
            "• Launch experience matters: the yearly success rate rose from 0% before 2014 to between 83% and 90% "
            "from 2017 onward, so flight number behaves as a proxy for engineering maturity.",
            f"• KSC LC-39A is the most reliable pad ({RESULTS.get('best_dash_ratio', 0)*100:.1f}% success), and every "
            "pad sits a couple of kilometres from the coast to allow safe recovery.",
            "• Business conclusion: a competitor can use this model to estimate whether SpaceX will recover a booster "
            "and therefore whether the launch is priced near $62M or closer to the non-reusable cost, which makes it "
            "possible to bid competitively.",
        ],
        sub="What the analysis proves and what it means commercially",
        size=13,
        github=REPO,
    )

    # Innovative insights slide (creativity)
    content_slide(
        prs,
        "Innovative Insights",
        [
            "• Mission success and landing success are two different problems. Almost every mission reached orbit, "
            "but only about two thirds of the boosters were recovered, so the recovery step is where the money is won.",
            "• Time is itself a feature. Because success rises sharply with flight number and year, any model trained "
            "on the full history will underestimate current performance; recent launches should be weighted more.",
            "• The GTO ceiling is physical, not operational. GTO stays near 50% success while every other orbit "
            "improves, which suggests the limit comes from the energy of the trajectory rather than from experience.",
            "• Cost asymmetry of errors. The confusion matrix shows the model errs toward predicting success, so a "
            "competitor using it would assume SpaceX is cheaper than it really is — a conservative and therefore safe "
            "bidding position.",
            "• Geography is a strategic asset. Every pad is coastal and within about two kilometres of rail and "
            "highway access, so a new entrant must secure comparable logistics before reuse becomes economical.",
        ],
        sub="Findings that go beyond the required analysis",
        size=13,
        github=REPO,
    )

    # Appendix / GitHub
    content_slide(
        prs,
        "Appendix — GitHub Repository",
        [
            f"Repository: {REPO}",
            "",
            f"• Data collection with the SpaceX API: {URLS['api']}",
            f"• Data collection with web scraping: {URLS['scrape']}",
            f"• Data wrangling: {URLS['wrangle']}",
            f"• EDA with data visualization: {URLS['eda_viz']}",
            f"• EDA with SQL: {URLS['sql']}",
            f"• Interactive map with Folium: {URLS['folium']}",
            f"• Plotly Dash application: {URLS['dash']}",
            f"• Machine learning prediction: {URLS['ml']}",
            "",
            "The repository also contains the datasets, the SQL query outputs, the exported Folium HTML maps and "
            "every chart used in this presentation.",
        ],
        sub="All completed notebooks and Python files",
        size=13,
    )

    # Thank you
    s = blank(prs)
    fill_background(s, NAVY)
    add_text(s, "Thank you", Inches(1.0), Inches(2.8), Inches(11.3), Inches(1.2), size=44, color=WHITE, bold=True)
    add_text(
        s,
        ["Breno Campos Gomes — IBM Applied Data Science Capstone", REPO],
        Inches(1.0),
        Inches(4.1),
        Inches(11.3),
        Inches(1.0),
        size=16,
        color=LIGHT,
    )

    prs.save(str(OUT))
    print("slides:", len(prs.slides.__iter__.__self__._sldIdLst))
    print("saved", OUT)


if __name__ == "__main__":
    main()
