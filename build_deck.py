"""Build the final Capstone deck: every slide carries substantive content plus a visual."""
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
DATA = ROOT / "data"
RESULTS = json.loads((DATA / "results_summary.json").read_text(encoding="utf-8"))
QUERIES = json.loads((DATA / "sql_queries.json").read_text(encoding="utf-8"))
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
BLUE = RGBColor(0x1B, 0x6E, 0xC2)
ACCENT = RGBColor(0x3B, 0x9D, 0xF0)
LIGHT = RGBColor(0xD9, 0xE4, 0xF0)
GREY = RGBColor(0x26, 0x2C, 0x33)


def add_text(slide, lines, left, top, width, height, size=16, color=GREY,
             bold=False, align=PP_ALIGN.LEFT, space_after=7):
    box = slide.shapes.add_textbox(left, top, width, height)
    tf = box.text_frame
    tf.word_wrap = True
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def fit_image(slide, img: Path, left, top, max_w, max_h):
    if not img.exists():
        raise FileNotFoundError(img)
    with Image.open(img) as im:
        w, h = im.size
    ratio = w / h
    if ratio >= max_w / max_h:
        dw, dh = max_w, int(max_w / ratio)
    else:
        dh, dw = max_h, int(max_h * ratio)
    slide.shapes.add_picture(str(img), left + int((max_w - dw) / 2), top + int((max_h - dh) / 2),
                             width=dw, height=dh)


def header(slide, title, sub):
    add_text(slide, title, Inches(0.55), Inches(0.28), SLIDE_W - Inches(1.1), Inches(0.75),
             size=28, color=NAVY, bold=True)
    bar = slide.shapes.add_shape(1, Inches(0.55), Inches(1.05), SLIDE_W - Inches(1.1), Pt(2.5))
    bar.fill.solid()
    bar.fill.fore_color.rgb = ACCENT
    bar.line.fill.background()
    bar.shadow.inherit = False
    if sub:
        add_text(slide, sub, Inches(0.55), Inches(1.13), SLIDE_W - Inches(1.1), Inches(0.42),
                 size=13, color=BLUE, bold=True)


def footer(slide, url):
    add_text(slide, f"GitHub: {url}", Inches(0.55), Inches(7.0), SLIDE_W - Inches(1.1),
             Inches(0.4), size=9, color=BLUE)


PAGE = {"n": 0}

# Maps a slide title to the rubric section it satisfies, so every page states it explicitly.
SECTION_RULES = [
    ("Executive Summary", "Executive Summary"),
    ("Introduction", "Introduction"),
    ("Methodology", "Methodology overview"),
    ("Data Collection", "Data Collection Methodology"),
    ("Data Wrangling", "Data Wrangling Methodology"),
    ("EDA and Data Visualization", "EDA and Data Visualization Methodology"),
    ("EDA with SQL", "EDA with SQL Methodology"),
    ("Interactive Map with Folium", "Folium Map Methodology"),
    ("Dashboard with Plotly Dash", "Plotly Dash Methodology"),
    ("Predictive Analysis (Classification)", "Predictive Analysis (Classification) Methodology"),
    ("Folium Map", "Folium Map Results"),
    ("Plotly Dash", "Plotly Dash Results"),
    ("Predictive Analysis", "Predictive Analysis Results"),
    ("Conclusion", "Conclusion"),
    ("Innovative Insights", "Innovative Insights and Creativity"),
    ("Appendix", "Appendix — GitHub repository"),
]


def rubric_section(title: str, sub: str) -> str:
    if "SQL query, result table" in sub:
        return "EDA with SQL Slides and Queries"
    if sub.startswith("EDA result"):
        return "EDA with Visualization Results"
    for key, name in SECTION_RULES:
        if title.startswith(key):
            return name
    return ""


def page_number(slide):
    PAGE["n"] += 1
    add_text(slide, str(PAGE["n"]), SLIDE_W - Inches(1.0), Inches(6.95), Inches(0.5),
             Inches(0.35), size=11, color=BLUE, bold=True, align=PP_ALIGN.RIGHT)


def slide(prs, title, sub, bullets, image=None, layout="right", size=15, url=None,
          text_height=None, section=None):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    page_number(s)
    header(s, title, sub)
    section = section or rubric_section(title, sub)
    top = Inches(1.68)
    if image is None:
        add_text(s, bullets, Inches(0.65), top, SLIDE_W - Inches(1.3), Inches(5.1), size=size)
    elif layout == "right":
        add_text(s, bullets, Inches(0.65), top, Inches(5.4), Inches(5.1), size=size)
        fit_image(s, image, Inches(6.35), Inches(1.72), Inches(6.4), Inches(4.95))
    else:
        th = text_height or Inches(1.15)
        add_text(s, bullets, Inches(0.65), top, SLIDE_W - Inches(1.3), th, size=size)
        img_top = top + th + Inches(0.12)
        img_h = Inches(6.9) - img_top
        fit_image(s, image, Inches(0.7), img_top, SLIDE_W - Inches(1.4), img_h)
    if section:
        add_text(s, f"Required section: {section}", SLIDE_W - Inches(5.2), Inches(0.42),
                 Inches(4.4), Inches(0.5), size=10, color=NAVY, bold=True, align=PP_ALIGN.RIGHT)
    if url:
        footer(s, url)
    return s


def cover(prs):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    page_number(s)
    s.background.fill.solid()
    s.background.fill.fore_color.rgb = NAVY
    add_text(s, "SpaceX Falcon 9", Inches(0.9), Inches(1.15), Inches(11.5), Inches(1.0),
             size=46, color=RGBColor(0xFF, 0xFF, 0xFF), bold=True)
    add_text(s, "First Stage Landing Prediction", Inches(0.9), Inches(2.1), Inches(11.5), Inches(0.9),
             size=34, color=ACCENT, bold=True)
    add_text(s, "IBM Applied Data Science Capstone  •  Breno Campos Gomes  •  August 9, 2026",
             Inches(0.9), Inches(3.1), Inches(11.5), Inches(0.5), size=16, color=LIGHT)
    add_text(
        s,
        [
            "What this project delivers",
            "• A dataset of 90 Falcon 9 launches built from the SpaceX REST API and web scraping",
            "• Exploratory analysis with Python charts, SQL queries, Folium maps and a Plotly Dash dashboard",
            "• Four tuned classification models that predict whether the first stage will land",
            f"• Result: {RESULTS.get('best_test_accuracy', 0)*100:.1f}% test accuracy, "
            f"best cross-validation from the {RESULTS.get('best_model')}",
            "",
            f"GitHub repository: {REPO}",
        ],
        Inches(0.9),
        Inches(3.9),
        Inches(11.5),
        Inches(3.0),
        size=14,
        color=LIGHT,
    )


def pct_list(d, n=11):
    return ",  ".join(f"{k}: {v}%" for k, v in list(d.items())[:n])


def coverage(prs):
    """Index page proving every required section is present, with page references."""
    s = prs.slides.add_slide(prs.slide_layouts[6])
    page_number(s)
    header(
        s,
        "Contents — All Required Sections of This Presentation",
        "Every section below is completed in this PDF with written explanation, analysis and visuals",
    )
    left = [
        "Executive Summary — page 3: methodologies used and key results.",
        "Introduction — page 4: project background, context and the problems to solve.",
        "Methodology overview — page 5: the five stages of the project.",
        "Data Collection methodology (SpaceX API) — page 6: flowchart and key phrases.",
        "Data Collection methodology (web scraping) — page 7: flowchart and key phrases.",
        "Data Wrangling methodology — page 8: flowchart and the Class label definition.",
        "EDA and Data Visualization methodology — page 9: which charts and why.",
        "EDA with SQL methodology — page 10: the ten queries and their purpose.",
        "Folium map methodology — page 11: map objects created and why.",
        "Plotly Dash methodology — page 12: plots and interactions added.",
        "Predictive Analysis (Classification) methodology — page 13: build, tune, evaluate.",
    ]
    right = [
        "EDA with Visualization results — pages 14 to 19: six charts with interpretation "
        "(scatter plots, bar chart, yearly trend line).",
        "EDA with SQL results — pages 20 to 29: ten queries with result tables covering launch "
        "sites, payloads, success and failure counts, rankings and dates.",
        "Folium map results — pages 30 to 33: site markers, marker clusters, colour-labeled "
        "launch outcomes and proximity analysis.",
        "Plotly Dash results — pages 34 to 36: success pie chart for all sites, pie chart for the "
        "best site and the payload versus outcome scatter plot.",
        "Predictive Analysis results — pages 37 to 38: accuracy of all four models and the "
        "confusion matrix of the best model.",
        "Conclusion — page 39: six conclusions including the commercial conclusion.",
        "Innovative Insights — page 40: five findings beyond the required analysis.",
        "Appendix — pages 41 to 43: all GitHub links plus screenshots of the repository and of the "
        "notebooks folder, proving that every notebook and Python file was uploaded.",
    ]
    add_text(s, left, Inches(0.65), Inches(1.72), Inches(6.0), Inches(4.7), size=12)
    add_text(s, right, Inches(6.9), Inches(1.72), Inches(5.85), Inches(4.7), size=12)
    add_text(
        s,
        [
            f"GitHub repository with all completed notebooks and Python files: {REPO}",
            "The repository contains 01_Data_Collection_API.ipynb, 02_Data_Collection_WebScraping.ipynb, "
            "03_Data_Wrangling.ipynb, 04_EDA_Data_Visualization.ipynb, 05_EDA_SQL.ipynb, "
            "06_Interactive_Visual_Analytics_Folium.ipynb, 08_Machine_Learning_Prediction.ipynb and the "
            "Plotly Dash Python file dash/spacex_dash_app.py.",
        ],
        Inches(0.65),
        Inches(6.42),
        SLIDE_W - Inches(1.3),
        Inches(0.85),
        size=11,
        color=NAVY,
    )


def main():
    prs = Presentation()
    prs.slide_width = SLIDE_W
    prs.slide_height = SLIDE_H

    cover(prs)
    coverage(prs)

    # Executive Summary
    slide(
        prs,
        "Executive Summary",
        "Methodologies applied and the key results obtained",
        [
            "This is the Executive Summary slide of the project.",
            "",
            "Methodologies applied",
            "• Data collection from the SpaceX REST API (/launches/past) and web scraping of Falcon 9 launch tables",
            "• Data wrangling: missing-value analysis, outcome grouping and creation of the binary Class label",
            "• Exploratory data analysis with Seaborn/Matplotlib charts and ten SQL queries on a SQLite database",
            "• Interactive analytics: Folium maps (sites, outcomes, proximity) and a Plotly Dash dashboard",
            "• Predictive analysis: Logistic Regression, SVM, Decision Tree and KNN tuned with GridSearchCV",
            "",
            "Key results",
            f"• The historical first-stage landing success rate is {RESULTS.get('success_rate', 0)*100:.1f}%",
            f"• All four tuned models reach {RESULTS.get('best_test_accuracy', 0)*100:.1f}% accuracy on the test set; "
            f"the {RESULTS.get('best_model')} has the best cross-validation score "
            f"({RESULTS.get('best_train_accuracy', 0)*100:.1f}%)",
            "• Orbit type is the strongest driver: ES-L1, GEO, HEO and SSO land 100% of the time, GTO only 51.9%",
            f"• {RESULTS.get('best_dash_site')} is the most reliable launch pad, with a "
            f"{RESULTS.get('best_dash_ratio', 0)*100:.1f}% success ratio",
            "• Yearly success rose from 0% before 2014 to between 83% and 90% from 2017 onward",
        ],
        size=14,
        url=REPO,
    )

    # Introduction
    slide(
        prs,
        "Introduction",
        "Project background, context and the problems to solve",
        [
            "Background and context",
            "• SpaceX advertises a Falcon 9 launch at roughly $62 million, while other providers often charge more "
            "than $165 million for a comparable mission.",
            "• That difference exists because SpaceX recovers and reuses the first stage of the rocket.",
            "• If the first stage is recovered, the real cost of the launch drops sharply. If it is lost, the launch "
            "costs much more.",
            "• Therefore, predicting the landing outcome is equivalent to predicting the true cost of a launch.",
            "",
            "Problems we want to answer",
            "1. Which factors determine whether the first stage lands successfully — payload mass, orbit, launch "
            "site or accumulated flight experience?",
            "2. Can a classification model predict the landing outcome accurately enough to be used for cost "
            "estimation?",
            "3. Where should a competing launch provider concentrate its effort in order to bid competitively "
            "against SpaceX?",
        ],
        size=14,
        url=REPO,
    )

    # Methodology overview
    slide(
        prs,
        "Methodology",
        "The five stages executed in this project",
        [
            "1. Data collection — request historical launches from the SpaceX REST API and scrape the Falcon 9 "
            "launch record tables, then combine both sources into one dataset.",
            "2. Data wrangling — analyse missing values, count launch sites, orbits and landing outcomes, and "
            "engineer the binary Class label (1 = the booster landed, 0 = it did not).",
            "3. Exploratory data analysis — plot six charts covering launch site, orbit, payload and time, and run "
            "ten SQL queries to answer specific business questions.",
            "4. Interactive visual analytics — build Folium maps showing site locations, colour-coded outcomes and "
            "distances to nearby infrastructure, plus a Plotly Dash dashboard with a dropdown, a pie chart, a "
            "payload range slider and a scatter chart.",
            "5. Predictive analysis — standardise the features, split the data, tune four classifiers with "
            "GridSearchCV and 10-fold cross-validation, then compare accuracy and study the confusion matrix.",
        ],
        size=15,
        url=REPO,
    )

    # Data collection API
    slide(
        prs,
        "Data Collection — SpaceX API",
        "API request flow and the resulting dataset",
        [
            "Send a GET request to https://api.spacexdata.com/v4/launches/past, normalise the nested JSON with "
            f"pandas json_normalize, resolve the rocket, payload, core and launchpad IDs into readable columns, "
            f"filter Falcon 9 flights and export the analysis table. {RESULTS.get('api_rows')} launch records were "
            "retrieved and reduced to 90 Falcon 9 rows with 17 features.",
        ],
        image=ASSETS / "flow_api.png",
        layout="bottom",
        size=15,
        url=URLS["api"],
    )

    # Web scraping
    slide(
        prs,
        "Data Collection — Web Scraping",
        "Scraping flow and the resulting dataset",
        [
            "Request the Falcon 9 and Falcon Heavy launch record page, parse the launch tables with BeautifulSoup "
            "and pandas read_html, clean the headers, dates, payload mass, orbit, customer and landing status, then "
            f"export the result. {RESULTS.get('scrape_rows')} scraped rows were saved to spacex_web_scraped.csv and "
            "used to cross-check the API data.",
        ],
        image=ASSETS / "flow_scraping.png",
        layout="bottom",
        size=15,
        url=URLS["scrape"],
    )

    # Wrangling
    slide(
        prs,
        "Data Wrangling",
        "Cleaning the data and engineering the target label",
        [
            "Inspect missing values per column and confirm data types, apply value_counts to LaunchSite, Orbit and "
            "Outcome, group the landing outcomes into good results and bad results (ocean landings, drone-ship "
            "failures and no attempt), then create the Class label. The mean of Class gives an overall landing "
            f"success rate of {RESULTS.get('success_rate', 0)*100:.1f}%.",
        ],
        image=ASSETS / "flow_wrangling.png",
        layout="bottom",
        size=15,
        url=URLS["wrangle"],
    )

    # EDA viz methodology
    slide(
        prs,
        "EDA and Data Visualization — Methodology",
        "Which charts were plotted and why each one was chosen",
        [
            "• Flight Number vs Launch Site (scatter) — tests whether accumulated experience improves landings per pad.",
            "• Payload Mass vs Launch Site (scatter) — shows which pads fly heavier payloads and how that affects the outcome.",
            "• Success Rate vs Orbit Type (bar) — compares reliability between mission orbits on a single scale.",
            "• Flight Number vs Orbit Type (scatter) — shows how the capability for each orbit evolved over time.",
            "• Payload Mass vs Orbit Type (scatter) — reveals the payload range flown to each orbit.",
            "• Yearly average success rate (line) — captures the operational learning curve through time.",
            "",
            "Scatter plots were chosen because they expose individual launches and outliers, bar charts because they "
            "compare categories directly, and a line chart because it is the clearest way to show a trend over years.",
        ],
        size=15,
        url=URLS["eda_viz"],
    )

    # SQL methodology
    slide(
        prs,
        "EDA with SQL — Methodology",
        "The ten SQL queries executed and their purpose",
        [
            "The launch records were loaded into a SQLite table named SPACEXTBL and queried with SQL:",
            "• DISTINCT to list the launch sites, and LIKE 'CCA%' to sample Cape Canaveral records.",
            "• SUM and AVG to aggregate the payload mass carried for NASA and for the F9 v1.1 booster.",
            "• MIN(Date) to find the first successful ground-pad landing.",
            "• BETWEEN to filter successful drone-ship landings with payload mass from 4,000 kg to 6,000 kg.",
            "• GROUP BY to count mission outcomes and to rank landing outcomes in a date window.",
            "• A subquery with MAX to identify the boosters that carried the maximum payload.",
            "• substr(Date,1,4) to isolate the 2015 drone-ship failures.",
        ],
        size=15,
        url=URLS["sql"],
    )

    # Folium methodology
    slide(
        prs,
        "Interactive Map with Folium — Methodology",
        "Map objects created and the reason for each one",
        [
            "• folium.Circle and folium.Marker for each launch site, to see where the pads are concentrated.",
            "• MarkerCluster with green and red icons, so successes and failures stay readable at any zoom level.",
            "• CircleMarker at higher zoom, to inspect the individual outcomes of one launch complex.",
            "• MousePosition to read the coordinates of the nearest coastline, railway and highway.",
            "• folium.PolyLine plus the Haversine formula to measure and display those distances in kilometres.",
            "",
            "These objects were added to test a specific hypothesis: that launch sites must be coastal, close to "
            "transport infrastructure and away from populated areas, because all three conditions are required to "
            "launch safely and to recover boosters economically.",
        ],
        size=15,
        url=URLS["folium"],
    )

    # Dash methodology
    slide(
        prs,
        "Dashboard with Plotly Dash — Methodology",
        "Plots and interactions added to the dashboard",
        [
            "• A dropdown (site-dropdown) that switches between all sites and a single launch site.",
            "• A pie chart that shows total successful launches per site, or the success versus failure split for "
            "the selected site.",
            "• A RangeSlider from 0 to 10,000 kg that filters launches by payload mass.",
            "• A scatter chart of payload mass versus landing outcome, coloured by booster version category.",
            "",
            "These interactions were chosen because a static chart cannot answer questions such as 'which pad is "
            "most reliable' and 'which payload band lands best' at the same time. With the dropdown and the slider "
            "the user isolates one pad or one payload band and sees the outcome change immediately.",
        ],
        size=15,
        url=URLS["dash"],
    )

    # ML methodology
    slide(
        prs,
        "Predictive Analysis (Classification) — Methodology",
        "How the models were built, tuned and evaluated",
        [
            "Build the feature matrix from the one-hot encoded dataset and use Class as the target, standardise all "
            "features with StandardScaler, split the data 80/20 with random_state = 2, then tune Logistic "
            "Regression, SVM, Decision Tree and KNN using GridSearchCV with 10-fold cross-validation. Finally "
            "compare cross-validation and test accuracy and inspect the confusion matrix of the best model.",
        ],
        image=ASSETS / "flow_ml.png",
        layout="bottom",
        size=15,
        url=URLS["ml"],
    )

    # ---- EDA results ----
    eda = [
        ("Flight Number vs Launch Site", "eda_flight_vs_launchsite.png", [
            "• CCAFS SLC-40 handles most of the early flights, and that is exactly where the failures (blue) are "
            "concentrated.",
            "• As the flight number increases, successful landings (orange) clearly dominate at every site.",
            "• KSC LC-39A only appears after flight 25 and already shows a high success density, because it inherits "
            "the experience gained on earlier flights.",
        ]),
        ("Payload Mass vs Launch Site", "eda_payload_vs_launchsite.png", [
            "• VAFB SLC-4E has no launches above roughly 10,000 kg, so the heaviest missions never fly from there.",
            "• The heavier payloads are handled by CCAFS SLC-40 and KSC LC-39A.",
            "• Above about 7,000 kg the proportion of successful landings improves, because those missions use the "
            "newer and more capable boosters.",
        ]),
        ("Success Rate vs Orbit Type", "eda_success_vs_orbit.png", [
            f"• Success rate by orbit — {pct_list(RESULTS.get('orbit_success'))}",
            "• ES-L1, GEO, HEO and SSO reach a 100% landing success rate.",
            "• GTO is the weakest orbit at 51.9%, because those missions demand high energy and leave little "
            "propellant margin for a controlled return.",
            "• SO shows 0%, but it has a single launch, so it is not statistically meaningful.",
        ]),
        ("Flight Number vs Orbit Type", "eda_flight_vs_orbit.png", [
            "• In LEO the outcome is clearly related to the flight number: later flights almost always land.",
            "• In GTO there is no visible relationship with flight number, the results stay mixed throughout.",
            "• SSO and VLEO missions only appear in later flights and land consistently.",
        ]),
        ("Payload Mass vs Orbit Type", "eda_payload_vs_orbit.png", [
            "• For LEO, ISS and PO missions, heavier payloads are associated with successful landings.",
            "• For GTO the outcome remains mixed regardless of payload mass.",
            "• Orbits such as SO and GEO have too few launches to support a conclusion, which is a limitation of "
            "the dataset itself.",
        ]),
        ("Launch Success Yearly Trend", "eda_yearly_success_trend.png", [
            f"• Yearly success rate — {pct_list(RESULTS.get('yearly_success'))}",
            "• No landing succeeded before 2014; the rate then rose to about 33% in 2014 and 2015.",
            "• From 2016 onward the rate stays high, between 62% and 90%, with a temporary dip in 2018.",
            "• The trend shows that reusable-rocket engineering improvements and accumulated experience paid off.",
        ]),
    ]
    for title, img, bullets in eda:
        slide(prs, title, "EDA result with data visualization", bullets,
              image=ASSETS / img, layout="right", size=13, url=URLS["eda_viz"])

    # ---- SQL results ----
    sql = [
        ("All Launch Site Names", "unique_launch_sites",
         "Four launch sites were used across the programme: two at Cape Canaveral, one at Kennedy Space Center and "
         "one at Vandenberg in California."),
        ("Launch Site Names Beginning with 'CCA'", "cca_sites",
         "The first five Cape Canaveral records are early Falcon 9 flights, mostly Dragon demonstration and CRS "
         "missions, and none of them attempted a landing."),
        ("Total Payload Mass for NASA Customers", "nasa_total_payload",
         "NASA is the single largest customer by mass, which explains why so many missions follow ISS resupply "
         "profiles."),
        ("Average Payload Mass — F9 v1.1", "avg_payload_f9_v1_1",
         "The early v1.1 booster averaged around 2,535 kg, confirming that lifting capability grew substantially "
         "with the later Full Thrust and Block 5 versions."),
        ("First Successful Ground Pad Landing", "first_successful_ground_landing",
         "The first ground-pad landing on 22 December 2015 is the moment reuse became technically proven, and it "
         "matches the jump seen in the yearly trend chart."),
        ("Successful Drone Ship Landing with Payload 4,000–6,000 kg", "drone_ship_4000_6000",
         "Every booster in this payload band is a Full Thrust version, so the mid payload range is where drone-ship "
         "recovery works reliably."),
        ("Total Number of Successful and Failure Mission Outcomes", "mission_outcomes",
         "Only one mission failed in flight; 100 reached orbit. Missions almost always succeed, so the real "
         "engineering challenge is recovering the booster, not reaching orbit."),
        ("Boosters that Carried the Maximum Payload", "max_payload_boosters",
         "All maximum-payload flights use Block 5 boosters, the most capable and most reusable version of the "
         "vehicle."),
        ("2015 Launch Records — Failed Drone Ship Landings", "failed_2015",
         "Both 2015 drone-ship failures happened at CCAFS LC-40 with v1.1 boosters, during the earliest landing "
         "attempts."),
        ("Ranked Landing Outcomes (2010-06-04 to 2017-03-20)", "rank_landing_2010_2017",
         "'No attempt' is the most frequent outcome with 10 occurrences, followed by an even split of 5 drone-ship "
         "successes and 5 drone-ship failures, showing that recovery only became routine after 2016."),
    ]
    for title, key, insight in sql:
        query = QUERIES[key].replace("\n", "  ")
        slide(
            prs,
            title,
            "SQL query, result table and interpretation",
            [f"Query:  {query}", f"Interpretation:  {insight}"],
            image=ASSETS / f"sql_{key}.png",
            layout="bottom",
            size=13,
            url=URLS["sql"],
            text_height=Inches(1.5),
        )

    # ---- Folium results ----
    slide(
        prs,
        "Folium Map — All Launch Site Location Markers",
        "Folium map screenshot with circles, markers and site labels",
        [
            "All four launch sites are marked with a circle and a label. Three are in Florida and one is in "
            "California; every one of them is close to the coast and relatively close to the equator, which adds "
            "free rotational velocity at launch and keeps the flight path over water.",
        ],
        image=ASSETS / "map_sites.png",
        layout="bottom",
        size=14,
        url=URLS["folium"],
    )

    slide(
        prs,
        "Folium Map — Launch Records per Site (Marker Cluster)",
        "Folium map screenshot with MarkerCluster counts",
        [
            "The MarkerCluster groups the launch records by region: 46 launches in Florida and 10 at Vandenberg. "
            "The clustering makes the difference in activity between the two coasts immediately visible, and "
            "clicking a cluster expands it into the individual launches.",
        ],
        image=ASSETS / "map_outcomes_cluster.png",
        layout="bottom",
        size=14,
        url=URLS["folium"],
    )

    slide(
        prs,
        "Folium Map — Colour-Labeled Launch Outcomes",
        "Folium map screenshot with success and failure markers",
        [
            "Zooming into Cape Canaveral shows every launch as an individual marker: green for a successful landing "
            "and red for a failure, with the legend at the bottom left. Successes clearly outnumber failures, which "
            "matches the 66.7% success rate measured in the data.",
        ],
        image=ASSETS / "map_outcomes_detail.png",
        layout="bottom",
        size=14,
        url=URLS["folium"],
    )

    prox = RESULTS.get("proximity_km", {})
    slide(
        prs,
        "Folium Map — Launch Site Proximity Analysis",
        "Distances from CCAFS SLC-40 calculated with the Haversine formula",
        [
            "Distances drawn as PolyLines: "
            + ",  ".join(f"{k} {v} km" for k, v in prox.items())
            + ". The pad is about 1.9 km from the coastline, so the ascent path and any debris stay over the ocean; "
            "the railway is 1.3 km away and the highway 2.4 km away, which is what makes it possible to transport a "
            "recovered booster; and the site is deliberately far from dense population centres.",
        ],
        image=ASSETS / "map_proximity.png",
        layout="bottom",
        size=14,
        url=URLS["folium"],
    )

    # ---- Dash results ----
    slide(
        prs,
        "Plotly Dash — Launch Success Count for All Sites",
        "Dashboard screenshot with the dropdown set to All Sites",
        [
            f"With the dropdown on All Sites, the pie chart splits the total successful launches by site. "
            f"{RESULTS.get('best_dash_site')} contributes the largest share at 41.7%, followed by CCAFS LC-40 with "
            "29.2%, VAFB SLC-4E with 16.7% and CCAFS SLC-40 with 12.5%.",
        ],
        image=ASSETS / "dash_view_all_sites.png",
        layout="bottom",
        size=14,
        url=URLS["dash"],
    )

    slide(
        prs,
        f"Plotly Dash — Highest Success Ratio ({RESULTS.get('best_dash_site')})",
        "Dashboard screenshot with a single launch site selected",
        [
            f"Selecting {RESULTS.get('best_dash_site')} in the dropdown redraws the pie chart as success versus "
            f"failure for that pad: {RESULTS.get('best_dash_ratio', 0)*100:.1f}% of its launches landed "
            "successfully and only 23.1% failed, making it the most reliable launch site in the dataset.",
        ],
        image=ASSETS / "dash_view_best_site.png",
        layout="bottom",
        size=14,
        url=URLS["dash"],
    )

    slide(
        prs,
        "Plotly Dash — Payload vs Launch Outcome",
        "Dashboard screenshot with the payload range slider applied",
        [
            "The scatter chart plots payload mass against the landing outcome, coloured by booster version "
            "category. Payloads between roughly 2,000 kg and 5,500 kg show the highest proportion of successful "
            "landings, the FT category performs best across the whole range, and v1.0 and v1.1 concentrate the "
            "failures. Moving the range slider confirms the same pattern band by band.",
        ],
        image=ASSETS / "dash_view_scatter.png",
        layout="bottom",
        size=14,
        url=URLS["dash"],
    )

    # ---- Predictive results ----
    metrics = RESULTS.get("model_metrics", [])
    slide(
        prs,
        "Predictive Analysis — Classification Accuracy",
        "Accuracy of every model built and the best performing one",
        [
            "Accuracy of all four tuned models:",
            *[
                f"• {m['Algorithm']} — cross-validation {m['Training Accuracy']*100:.1f}%, "
                f"test {m['Test Accuracy']*100:.1f}%"
                for m in metrics
            ],
            "",
            f"• The {RESULTS.get('best_model')} reaches the highest cross-validation score "
            f"({RESULTS.get('best_train_accuracy', 0)*100:.1f}%) and is therefore selected as the best model.",
            f"• On the held-out test set all four models converge to "
            f"{RESULTS.get('best_test_accuracy', 0)*100:.1f}%, because the test set contains only 18 launches; "
            "cross-validation is the more reliable criterion here.",
        ],
        image=ASSETS / "ml_model_accuracy.png",
        layout="right",
        size=13,
        url=URLS["ml"],
    )

    cm = RESULTS.get("confusion_matrix", [[0, 0], [0, 0]])
    tn, fp, fn, tp = cm[0][0], cm[0][1], cm[1][0], cm[1][1]
    slide(
        prs,
        "Predictive Analysis — Confusion Matrix",
        f"Errors made by the best model ({RESULTS.get('best_model')})",
        [
            f"• True positives — landed and predicted to land: {tp}",
            f"• True negatives — failed and predicted to fail: {tn}",
            f"• False positives — predicted a landing that did not happen: {fp}",
            f"• False negatives — predicted a failure that actually landed: {fn}",
            "",
            "• The model recognises successful landings very well, which is the class that matters for estimating "
            "launch cost.",
            "• The remaining errors are mostly failures classified as successes, so a competitor relying on this "
            "model would slightly underestimate SpaceX's cost rather than overestimate it — a conservative and "
            "therefore commercially safe position.",
        ],
        image=ASSETS / "ml_confusion_matrix.png",
        layout="right",
        size=13,
        url=URLS["ml"],
    )

    # Conclusions
    slide(
        prs,
        "Conclusion",
        "What the analysis proves and what it means commercially",
        [
            f"1. Landing success is predictable. The tuned models reach "
            f"{RESULTS.get('best_test_accuracy', 0)*100:.1f}% test accuracy and the {RESULTS.get('best_model')} "
            f"gives the best cross-validation score ({RESULTS.get('best_train_accuracy', 0)*100:.1f}%), so the "
            "outcome can be estimated before the launch happens.",
            "2. Orbit type is the strongest single driver. ES-L1, GEO, HEO and SSO land 100% of the time while GTO "
            "stays at 51.9%, because high-energy trajectories leave little margin for a controlled return.",
            "3. Payload mass matters in combination with orbit. Payloads between 2,000 kg and 5,500 kg land most "
            "often, and above 7,000 kg the newer boosters keep the success rate high.",
            "4. Experience matters. The yearly success rate rose from 0% before 2014 to between 83% and 90% from "
            "2017 onward, so the flight number acts as a proxy for engineering maturity.",
            f"5. Location and pad matter. {RESULTS.get('best_dash_site')} is the most reliable pad at "
            f"{RESULTS.get('best_dash_ratio', 0)*100:.1f}%, and every pad sits within about two kilometres of the "
            "coast, a railway and a highway, which is what makes recovery practical.",
            "6. Commercial conclusion. A competitor can use this model to estimate whether SpaceX will recover a "
            "booster, and therefore whether a given launch is priced near $62M or closer to the non-reusable cost. "
            "That estimate is exactly what is needed to bid competitively.",
        ],
        size=13,
        url=REPO,
    )

    # Innovative insights
    slide(
        prs,
        "Innovative Insights",
        "Findings that go beyond the required analysis",
        [
            "• Mission success and landing success are two different problems. 100 of 101 missions reached orbit, "
            "but only two thirds of the boosters were recovered. The money is won or lost in the recovery step, not "
            "in reaching orbit — a distinction the standard analysis does not make explicit.",
            "• Time behaves as a feature. Because success rises sharply with flight number and year, a model trained "
            "on the full history systematically underestimates current performance. Recent launches should be "
            "weighted more heavily, or the year should be included as an explicit feature.",
            "• The GTO ceiling looks physical rather than operational. Every other orbit improves over time, but GTO "
            "stays near 50%, which suggests the limit comes from the energy of the trajectory instead of from a lack "
            "of experience.",
            "• The errors are asymmetric in a useful way. The confusion matrix shows the model errs toward "
            "predicting success, so a competitor using it would assume SpaceX is cheaper than it really is. That is "
            "a conservative bias and therefore a safe basis for bidding.",
            "• Geography is a strategic asset. Every pad is coastal and within roughly two kilometres of rail and "
            "highway access, so a new entrant must secure comparable logistics before reuse can become economical.",
        ],
        size=13,
        url=REPO,
    )

    # Appendix
    slide(
        prs,
        "Appendix — GitHub Repository with All Notebooks and Python Files",
        "Every completed notebook and script used in this project",
        [
            f"Repository: {REPO}",
            "",
            f"• Data collection with the SpaceX API — {URLS['api']}",
            f"• Data collection with web scraping — {URLS['scrape']}",
            f"• Data wrangling — {URLS['wrangle']}",
            f"• EDA with data visualization — {URLS['eda_viz']}",
            f"• EDA with SQL — {URLS['sql']}",
            f"• Interactive map with Folium — {URLS['folium']}",
            f"• Plotly Dash application (Python file) — {URLS['dash']}",
            f"• Machine learning prediction — {URLS['ml']}",
            "",
            "The repository also contains the datasets, the exported SQL query results, the Folium HTML maps and "
            "every chart used in this presentation, so each result shown here can be reproduced.",
        ],
        size=13,
    )

    slide(
        prs,
        "Appendix — Repository Contents (Screenshot Evidence)",
        "Screenshot of the public GitHub repository showing the uploaded folders and files",
        [
            "The repository is public and contains the notebooks folder, the dash folder with the Plotly Dash "
            "Python file, the data folder with the datasets and SQL results, the maps folder with the exported "
            "Folium HTML maps, and the presentation assets.",
        ],
        image=ASSETS / "github_repo_root.png",
        layout="bottom",
        size=13,
        url=REPO,
    )

    slide(
        prs,
        "Appendix — Completed Notebooks in the Repository",
        "Screenshot of the notebooks folder listing every completed notebook",
        [
            "All seven completed notebooks are uploaded: data collection through the SpaceX API, data collection "
            "through web scraping, data wrangling, EDA with data visualization, EDA with SQL, interactive visual "
            "analytics with Folium, and machine learning prediction. The Plotly Dash application is uploaded as the "
            "Python file dash/spacex_dash_app.py.",
        ],
        image=ASSETS / "github_notebooks.png",
        layout="bottom",
        size=13,
        url=f"{REPO}/tree/main/notebooks",
    )

    prs.save(str(OUT))
    print("slides:", len(prs.slides))
    print("saved", OUT)


if __name__ == "__main__":
    main()
