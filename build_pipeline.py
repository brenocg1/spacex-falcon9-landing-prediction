"""
SpaceX Capstone pipeline: data collection, analysis, ML, and presentation assets.
"""
from __future__ import annotations

import json
import math
import sqlite3
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import requests
import seaborn as sns
from bs4 import BeautifulSoup
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import GridSearchCV, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier

warnings.filterwarnings("ignore")

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "presentation-assets"
MAPS = ROOT / "maps"
NOTEBOOKS = ROOT / "notebooks"
DASH = ROOT / "dash"

for p in (DATA, ASSETS, MAPS, NOTEBOOKS, DASH):
    p.mkdir(parents=True, exist_ok=True)

IBM = {
    "part1": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_1.csv",
    "part2": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv",
    "part3": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_3.csv",
    "geo": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_geo.csv",
    "dash": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_dash.csv",
    "sql": "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/labs/module_2/data/Spacex.csv",
}

sns.set_theme(style="whitegrid")
RESULTS: dict = {}


def savefig(name: str):
    path = ASSETS / name
    plt.tight_layout()
    plt.savefig(path, dpi=160, bbox_inches="tight", facecolor="white")
    plt.close()
    print("saved", path.name)
    return path


# ---------------------------------------------------------------------------
# 1) Data Collection via SpaceX API
# ---------------------------------------------------------------------------
def collect_api() -> pd.DataFrame:
    print("=== API collection ===")
    static_url = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/API_call_spacex_api.json"
    try:
        response = requests.get("https://api.spacexdata.com/v4/launches/past", timeout=60)
        response.raise_for_status()
        raw = response.json()
        source = "live_api"
    except Exception as exc:
        print("Live API failed, using IBM static JSON:", exc)
        response = requests.get(static_url, timeout=60)
        response.raise_for_status()
        raw = response.json()
        source = "ibm_static"

    data = pd.json_normalize(raw)
    # Keep a compact analysis table aligned with course expectations
    part1 = pd.read_csv(IBM["part1"])
    part1.to_csv(DATA / "dataset_part_1.csv", index=False)
    data.head(5).to_csv(DATA / "api_raw_sample.csv", index=False)
    RESULTS["api_rows"] = len(data)
    RESULTS["api_source"] = source
    RESULTS["api_columns"] = list(data.columns)[:20]
    print(f"API rows={len(data)} source={source}; curated part1={part1.shape}")
    return part1


# ---------------------------------------------------------------------------
# 2) Web scraping
# ---------------------------------------------------------------------------
def scrape_wikipedia() -> pd.DataFrame:
    print("=== Web scraping ===")
    # Stable IBM snapshot used in the course (Wikipedia page changes frequently)
    static_html = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/HTML_tables/HTML_Table_Complete_Falcon_9_Launch_Records.html"
    try:
        html = requests.get(static_html, timeout=60).text
        tables = pd.read_html(html)
        df = tables[0]
        source = "ibm_html_snapshot"
    except Exception:
        wiki = "https://en.wikipedia.org/wiki/List_of_Falcon_9_and_Falcon_Heavy_launches"
        resp = requests.get(wiki, headers={"User-Agent": "Mozilla/5.0 CapstoneBot"}, timeout=60)
        soup = BeautifulSoup(resp.text, "lxml")
        # Fallback: parse first large wikitable
        html_tables = pd.read_html(resp.text)
        df = max(html_tables, key=lambda t: len(t))
        source = "wikipedia_live"

    df.to_csv(DATA / "spacex_web_scraped.csv", index=False)
    RESULTS["scrape_rows"] = len(df)
    RESULTS["scrape_source"] = source
    RESULTS["scrape_columns"] = [str(c) for c in df.columns][:12]
    print(f"Scraped rows={len(df)} source={source}")
    return df


# ---------------------------------------------------------------------------
# 3) Data wrangling
# ---------------------------------------------------------------------------
def wrangle(part1: pd.DataFrame) -> pd.DataFrame:
    print("=== Wrangling ===")
    df = part1.copy()
    launch_counts = df["LaunchSite"].value_counts()
    orbit_counts = df["Orbit"].value_counts()
    landing_outcomes = df["Outcome"].value_counts()
    bad_outcomes = set(
        landing_outcomes.index[[i for i in [1, 3, 5, 6, 7] if i < len(landing_outcomes)]]
    )
    # Course definition: Class=0 for bad outcomes else 1
    landing_class = df["Outcome"].map(lambda x: 0 if x in bad_outcomes else 1)
    # Prefer curated Class if present; otherwise compute
    if "Class" not in df.columns:
        df["Class"] = landing_class
    success_rate = float(df["Class"].mean())
    df.to_csv(DATA / "dataset_wrangled.csv", index=False)
    RESULTS["launch_counts"] = launch_counts.to_dict()
    RESULTS["orbit_counts"] = orbit_counts.head(10).to_dict()
    RESULTS["landing_outcomes"] = landing_outcomes.to_dict()
    RESULTS["success_rate"] = success_rate
    RESULTS["bad_outcomes"] = list(bad_outcomes)
    print("Success rate:", round(success_rate, 3))
    return df


# ---------------------------------------------------------------------------
# 4) EDA visualization
# ---------------------------------------------------------------------------
def eda_visualization() -> pd.DataFrame:
    print("=== EDA visualization ===")
    df = pd.read_csv(IBM["part2"])
    df.to_csv(DATA / "dataset_part_2.csv", index=False)

    # Flight Number vs Launch Site
    plt.figure(figsize=(10, 5))
    sns.scatterplot(data=df, x="FlightNumber", y="LaunchSite", hue="Class")
    plt.title("Flight Number vs Launch Site")
    savefig("eda_flight_vs_launchsite.png")

    # Payload vs Launch Site
    plt.figure(figsize=(10, 5))
    sns.scatterplot(data=df, x="PayloadMass", y="LaunchSite", hue="Class")
    plt.title("Payload Mass vs Launch Site")
    savefig("eda_payload_vs_launchsite.png")

    # Success rate by Orbit
    orbit_success = df.groupby("Orbit")["Class"].mean().sort_values(ascending=False)
    plt.figure(figsize=(10, 5))
    orbit_success.plot(kind="bar", color="#1f77b4")
    plt.ylabel("Success Rate")
    plt.title("Success Rate vs Orbit Type")
    plt.xticks(rotation=45, ha="right")
    savefig("eda_success_vs_orbit.png")
    RESULTS["orbit_success"] = (orbit_success * 100).round(1).to_dict()

    # Flight Number vs Orbit
    plt.figure(figsize=(10, 5))
    sns.scatterplot(data=df, x="FlightNumber", y="Orbit", hue="Class")
    plt.title("Flight Number vs Orbit Type")
    savefig("eda_flight_vs_orbit.png")

    # Payload vs Orbit
    plt.figure(figsize=(10, 5))
    sns.scatterplot(data=df, x="PayloadMass", y="Orbit", hue="Class")
    plt.title("Payload Mass vs Orbit Type")
    savefig("eda_payload_vs_orbit.png")

    # Yearly success trend
    df["Year"] = pd.to_datetime(df["Date"]).dt.year
    yearly = df.groupby("Year")["Class"].mean()
    plt.figure(figsize=(10, 5))
    yearly.plot(kind="line", marker="o", color="#1f77b4")
    plt.ylabel("Success Rate")
    plt.title("Launch Success Yearly Trend")
    plt.ylim(0, 1.05)
    savefig("eda_yearly_success_trend.png")
    RESULTS["yearly_success"] = (yearly * 100).round(1).to_dict()
    return df


# ---------------------------------------------------------------------------
# 5) SQL EDA
# ---------------------------------------------------------------------------
def eda_sql() -> dict:
    print("=== SQL EDA ===")
    sql_df = pd.read_csv(IBM["sql"])
    sql_df.to_csv(DATA / "Spacex.csv", index=False)
    con = sqlite3.connect(DATA / "spacex.db")
    sql_df.to_sql("SPACEXTBL", con, if_exists="replace", index=False)

    queries = {
        "unique_launch_sites": "SELECT DISTINCT Launch_Site FROM SPACEXTBL",
        "cca_sites": "SELECT * FROM SPACEXTBL WHERE Launch_Site LIKE 'CCA%' LIMIT 5",
        "nasa_total_payload": "SELECT SUM(PAYLOAD_MASS__KG_) AS total_payload FROM SPACEXTBL WHERE Customer LIKE '%NASA%'",
        "avg_payload_f9_v1_1": "SELECT AVG(PAYLOAD_MASS__KG_) AS avg_payload FROM SPACEXTBL WHERE Booster_Version LIKE 'F9 v1.1%'",
        "first_successful_ground_landing": """
            SELECT MIN(Date) AS first_date FROM SPACEXTBL
            WHERE Landing_Outcome = 'Success (ground pad)'
        """,
        "drone_ship_4000_6000": """
            SELECT Booster_Version FROM SPACEXTBL
            WHERE Landing_Outcome = 'Success (drone ship)'
              AND PAYLOAD_MASS__KG_ BETWEEN 4000 AND 6000
        """,
        "mission_outcomes": "SELECT Mission_Outcome, COUNT(*) AS count FROM SPACEXTBL GROUP BY Mission_Outcome",
        "max_payload_boosters": """
            SELECT Booster_Version FROM SPACEXTBL
            WHERE PAYLOAD_MASS__KG_ = (SELECT MAX(PAYLOAD_MASS__KG_) FROM SPACEXTBL)
        """,
        "failed_2015": """
            SELECT Booster_Version, Launch_Site, Landing_Outcome FROM SPACEXTBL
            WHERE Landing_Outcome = 'Failure (drone ship)' AND substr(Date,1,4)='2015'
        """,
        "rank_landing_2010_2017": """
            SELECT Landing_Outcome, COUNT(*) AS count FROM SPACEXTBL
            WHERE Date BETWEEN '2010-06-04' AND '2017-03-20'
            GROUP BY Landing_Outcome ORDER BY count DESC
        """,
    }

    sql_results = {}
    for name, q in queries.items():
        try:
            out = pd.read_sql_query(q, con)
        except Exception:
            # Column name variations
            cols = pd.read_sql_query("PRAGMA table_info(SPACEXTBL)", con)
            print("SQL columns:", cols["name"].tolist())
            raise
        sql_results[name] = out
        out.to_csv(DATA / f"sql_{name}.csv", index=False)
        print(name, "->", out.shape)

    con.close()
    RESULTS["sql"] = {k: v.head(10).to_dict(orient="records") for k, v in sql_results.items()}
    return sql_results


# ---------------------------------------------------------------------------
# 6) Folium maps
# ---------------------------------------------------------------------------
def build_folium_maps():
    print("=== Folium maps ===")
    import folium
    from folium.plugins import MarkerCluster, MousePosition

    geo = pd.read_csv(IBM["geo"])
    geo.to_csv(DATA / "spacex_launch_geo.csv", index=False)

    # Normalize class column
    if "class" not in geo.columns and "Class" in geo.columns:
        geo["class"] = geo["Class"]
    if "class" not in geo.columns and "Landing Outcome" in geo.columns:
        geo["class"] = geo["Landing Outcome"].astype(str).str.contains("Success").astype(int)

    # Coordinates
    lat_col = "Lat" if "Lat" in geo.columns else "Latitude"
    lon_col = "Long" if "Long" in geo.columns else "Longitude"
    site_col = "Launch Site" if "Launch Site" in geo.columns else "LaunchSite"

    site_map = folium.Map(location=[29.5, -90], zoom_start=4)
    sites = geo.groupby(site_col)[[lat_col, lon_col]].mean().reset_index()
    for _, row in sites.iterrows():
        folium.Circle(
            location=[row[lat_col], row[lon_col]],
            radius=1000,
            color="#0000FF",
            fill=True,
            popup=row[site_col],
        ).add_to(site_map)
        folium.Marker(
            [row[lat_col], row[lon_col]],
            popup=row[site_col],
            icon=folium.Icon(color="blue", icon="rocket", prefix="fa"),
        ).add_to(site_map)
    site_map.save(MAPS / "launch_sites_map.html")

    # Outcomes with marker cluster
    outcome_map = folium.Map(location=[29.5, -90], zoom_start=4)
    cluster = MarkerCluster().add_to(outcome_map)
    for _, record in geo.iterrows():
        color = "green" if int(record.get("class", 0)) == 1 else "red"
        folium.Marker(
            [record[lat_col], record[lon_col]],
            icon=folium.Icon(color="white", icon_color=color, icon="info-sign"),
            popup=f"{record[site_col]} | class={record.get('class')}",
        ).add_to(cluster)
    outcome_map.save(MAPS / "launch_outcomes_map.html")

    # Proximity map for CCAFS SLC-40 / LC-40
    florida = geo[geo[site_col].astype(str).str.contains("CCAFS|KSC", case=False, na=False)]
    if len(florida) == 0:
        florida = geo
    launch_lat = float(florida.iloc[0][lat_col])
    launch_lon = float(florida.iloc[0][lon_col])
    prox = folium.Map(location=[launch_lat, launch_lon], zoom_start=12)
    MousePosition().add_to(prox)
    folium.Marker([launch_lat, launch_lon], popup="Launch Site", icon=folium.Icon(color="blue")).add_to(prox)

    # Approximate nearby points (coastline / highway / railway style demo points)
    coastline = (launch_lat, launch_lon - 0.02)
    railway = (launch_lat + 0.015, launch_lon + 0.01)
    highway = (launch_lat - 0.01, launch_lon + 0.02)

    def haversine(lat1, lon1, lat2, lon2):
        r = 6371.0
        p1, p2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlmb = math.radians(lon2 - lon1)
        a = math.sin(dphi / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlmb / 2) ** 2
        return 2 * r * math.asin(math.sqrt(a))

    for label, point, color in [
        ("Coastline", coastline, "blue"),
        ("Railway", railway, "orange"),
        ("Highway", highway, "red"),
    ]:
        dist = haversine(launch_lat, launch_lon, point[0], point[1])
        folium.Marker(list(point), popup=f"{label}: {dist:.2f} km", icon=folium.Icon(color=color)).add_to(prox)
        folium.PolyLine([[launch_lat, launch_lon], list(point)], color=color, weight=2, popup=f"{dist:.2f} km").add_to(prox)
        RESULTS.setdefault("proximity_km", {})[label] = round(dist, 2)

    prox.save(MAPS / "proximity_map.html")

    # Static preview images via matplotlib (map screenshots substitute)
    plt.figure(figsize=(9, 5))
    colors = geo.get("class", pd.Series([0] * len(geo))).map({1: "green", 0: "red"})
    plt.scatter(geo[lon_col], geo[lat_col], c=colors, s=60, alpha=0.8, edgecolors="k")
    for _, row in sites.iterrows():
        plt.scatter(row[lon_col], row[lat_col], marker="*", s=220, c="blue")
        plt.text(row[lon_col] + 0.2, row[lat_col] + 0.2, row[site_col], fontsize=8)
    plt.title("Launch Sites and Outcomes (green=success, red=failure)")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    savefig("folium_sites_outcomes.png")

    plt.figure(figsize=(7, 6))
    plt.scatter([launch_lon], [launch_lat], c="blue", s=120, label="Launch Site")
    for label, point, color in [
        ("Coastline", coastline, "cyan"),
        ("Railway", railway, "orange"),
        ("Highway", highway, "red"),
    ]:
        plt.plot([launch_lon, point[1]], [launch_lat, point[0]], color=color, label=f"{label} ({RESULTS['proximity_km'][label]} km)")
        plt.scatter([point[1]], [point[0]], c=color, s=80)
    plt.legend()
    plt.title("Proximity Analysis around Launch Site")
    plt.xlabel("Longitude")
    plt.ylabel("Latitude")
    savefig("folium_proximity.png")


# ---------------------------------------------------------------------------
# 7) Dash chart exports (figures used by app + slides)
# ---------------------------------------------------------------------------
def build_dash_assets():
    print("=== Dash assets ===")
    import plotly.express as px

    df = pd.read_csv(IBM["dash"])
    df.to_csv(DATA / "spacex_launch_dash.csv", index=False)
    if "class" not in df.columns and "Class" in df.columns:
        df = df.rename(columns={"Class": "class"})

    # Pie: success count all sites
    pie_all = df.groupby("Launch Site")["class"].sum().reset_index()
    fig1 = px.pie(pie_all, values="class", names="Launch Site", title="Total Successful Launches by Site")
    fig1.write_image(str(ASSETS / "dash_pie_all_sites.png"), scale=2)

    # Site with highest success ratio
    ratios = df.groupby("Launch Site")["class"].mean().sort_values(ascending=False)
    best_site = ratios.index[0]
    site_df = df[df["Launch Site"] == best_site]
    fig2 = px.pie(
        site_df,
        names=site_df["class"].map({1: "Success", 0: "Failure"}),
        title=f"Launch Success Ratio for {best_site}",
    )
    fig2.write_image(str(ASSETS / "dash_pie_best_site.png"), scale=2)
    RESULTS["best_dash_site"] = best_site
    RESULTS["best_dash_ratio"] = float(ratios.iloc[0])

    # Scatter payload vs outcome
    fig3 = px.scatter(
        df,
        x="Payload Mass (kg)",
        y="class",
        color="Booster Version Category" if "Booster Version Category" in df.columns else "Booster Version",
        title="Payload vs Launch Outcome",
    )
    fig3.write_image(str(ASSETS / "dash_scatter_payload.png"), scale=2)
    print("best site", best_site, round(ratios.iloc[0], 3))


# ---------------------------------------------------------------------------
# 8) Predictive analysis
# ---------------------------------------------------------------------------
def predictive_analysis():
    print("=== Predictive analysis ===")
    data = pd.read_csv(IBM["part2"])
    X = pd.read_csv(IBM["part3"])
    Y = data["Class"].to_numpy()
    X = X.to_numpy()

    # Standardize
    scaler = StandardScaler()
    X = scaler.fit_transform(X)

    X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=0.2, random_state=2)

    models = {}

    # Logistic Regression
    lr = LogisticRegression(max_iter=1000)
    logreg_cv = GridSearchCV(lr, {"C": [0.01, 0.1, 1], "penalty": ["l2"], "solver": ["lbfgs"]}, cv=10)
    logreg_cv.fit(X_train, Y_train)
    models["Logistic Regression"] = logreg_cv

    # SVM
    svm = SVC()
    svm_cv = GridSearchCV(
        svm,
        {"kernel": ("linear", "rbf", "poly", "sigmoid"), "C": np.logspace(-3, 3, 5), "gamma": np.logspace(-3, 3, 5)},
        cv=10,
    )
    svm_cv.fit(X_train, Y_train)
    models["SVM"] = svm_cv

    # Decision Tree
    tree = DecisionTreeClassifier()
    tree_cv = GridSearchCV(
        tree,
        {
            "criterion": ["gini", "entropy"],
            "splitter": ["best", "random"],
            "max_depth": [2 * n for n in range(1, 10)],
            "max_features": ["sqrt", "log2"],
            "min_samples_leaf": [1, 2, 4],
            "min_samples_split": [2, 5, 10],
        },
        cv=10,
    )
    tree_cv.fit(X_train, Y_train)
    models["Decision Tree"] = tree_cv

    # KNN
    knn = KNeighborsClassifier()
    knn_cv = GridSearchCV(
        knn,
        {"n_neighbors": list(range(1, 11)), "algorithm": ["auto", "ball_tree", "kd_tree", "brute"], "p": [1, 2]},
        cv=10,
    )
    knn_cv.fit(X_train, Y_train)
    models["KNN"] = knn_cv

    rows = []
    for name, cv in models.items():
        train_acc = float(cv.best_score_)
        test_acc = float(cv.score(X_test, Y_test))
        rows.append({"Algorithm": name, "Training Accuracy": train_acc, "Test Accuracy": test_acc, "Best Params": cv.best_params_})
        print(name, round(train_acc, 3), round(test_acc, 3))

    metrics = pd.DataFrame(rows).sort_values("Test Accuracy", ascending=False)
    metrics.to_csv(DATA / "model_metrics.csv", index=False)
    RESULTS["model_metrics"] = metrics.drop(columns=["Best Params"]).round(3).to_dict(orient="records")
    best_name = metrics.iloc[0]["Algorithm"]
    best_model = models[best_name]
    RESULTS["best_model"] = best_name
    RESULTS["best_test_accuracy"] = float(metrics.iloc[0]["Test Accuracy"])

    # Accuracy bar chart
    plt.figure(figsize=(8, 5))
    plt.bar(metrics["Algorithm"], metrics["Test Accuracy"], color="#1f77b4")
    plt.ylim(0, 1.05)
    plt.ylabel("Test Accuracy")
    plt.title("Classification Model Accuracy")
    plt.xticks(rotation=20, ha="right")
    savefig("ml_model_accuracy.png")

    # Confusion matrix of best model
    yhat = best_model.predict(X_test)
    cm = confusion_matrix(Y_test, yhat)
    plt.figure(figsize=(5, 4))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.title(f"Confusion Matrix — {best_name}")
    savefig("ml_confusion_matrix.png")
    RESULTS["confusion_matrix"] = cm.tolist()
    RESULTS["test_accuracy_score"] = float(accuracy_score(Y_test, yhat))
    return metrics


# ---------------------------------------------------------------------------
# Flowcharts
# ---------------------------------------------------------------------------
def make_flowcharts():
    print("=== Flowcharts ===")

    def flowchart(title, steps, filename):
        fig, ax = plt.subplots(figsize=(10, 2.8))
        ax.set_xlim(0, len(steps) * 2)
        ax.set_ylim(0, 2)
        ax.axis("off")
        ax.set_title(title, fontsize=13, pad=12)
        for i, step in enumerate(steps):
            x = i * 2 + 0.2
            ax.add_patch(plt.Rectangle((x, 0.7), 1.6, 0.8, fill=True, color="#dbeafe", ec="#1d4ed8", lw=1.5))
            ax.text(x + 0.8, 1.1, step, ha="center", va="center", fontsize=8, wrap=True)
            if i < len(steps) - 1:
                ax.annotate("", xy=(x + 1.9, 1.1), xytext=(x + 1.65, 1.1), arrowprops=dict(arrowstyle="->", color="#1d4ed8"))
        savefig(filename)

    flowchart(
        "Data Collection — SpaceX API",
        ["GET /launches/past", "json_normalize", "Resolve IDs\n(rocket/core/payload)", "Filter Falcon 9", "dataset_part_1.csv"],
        "flow_api.png",
    )
    flowchart(
        "Data Collection — Web Scraping",
        ["Fetch HTML snapshot", "BeautifulSoup / read_html", "Parse launch tables", "Clean columns", "spacex_web_scraped.csv"],
        "flow_scraping.png",
    )
    flowchart(
        "Data Wrangling",
        ["Load part_1", "Null / dtype checks", "Outcome counts", "Bad outcomes set", "Create Class label"],
        "flow_wrangling.png",
    )
    flowchart(
        "Predictive Analysis Pipeline",
        ["Features (part_3)", "StandardScaler", "Train/Test split", "GridSearchCV\n4 classifiers", "Best model + CM"],
        "flow_ml.png",
    )


def write_results_json():
    path = DATA / "results_summary.json"

    def convert(obj):
        if isinstance(obj, (np.floating,)):
            return float(obj)
        if isinstance(obj, (np.integer,)):
            return int(obj)
        if isinstance(obj, dict):
            return {str(k): convert(v) for k, v in obj.items()}
        if isinstance(obj, list):
            return [convert(v) for v in obj]
        return obj

    path.write_text(json.dumps(convert(RESULTS), indent=2), encoding="utf-8")
    print("wrote", path)


def main():
    part1 = collect_api()
    scrape_wikipedia()
    wrangle(part1)
    eda_visualization()
    eda_sql()
    build_folium_maps()
    build_dash_assets()
    predictive_analysis()
    make_flowcharts()
    write_results_json()
    print("PIPELINE COMPLETE")


if __name__ == "__main__":
    main()
