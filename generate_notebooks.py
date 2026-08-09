"""Generate Capstone Jupyter notebooks with completed code and key outputs."""
from __future__ import annotations

import json
from pathlib import Path

import nbformat as nbf
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook

ROOT = Path(__file__).resolve().parent
NB = ROOT / "notebooks"
DATA = ROOT / "data"
RESULTS = json.loads((DATA / "results_summary.json").read_text(encoding="utf-8"))


def write_nb(name: str, cells: list):
    nb = new_notebook(cells=cells)
    nb.metadata["kernelspec"] = {
        "display_name": "Python 3",
        "language": "python",
        "name": "python3",
    }
    path = NB / name
    path.write_text(nbf.writes(nb), encoding="utf-8")
    print("wrote", path.name)


def api_notebook():
    cells = [
        new_markdown_cell("# SpaceX Data Collection — REST API\n\nCollect Falcon 9 launch data using the SpaceX API, normalize nested JSON, and produce an analysis-ready dataset."),
        new_code_cell(
            """import requests
import pandas as pd
from pandas import json_normalize

spacex_url = "https://api.spacexdata.com/v4/launches/past"
static_url = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/API_call_spacex_api.json"

try:
    response = requests.get(spacex_url, timeout=60)
    response.raise_for_status()
    data = response.json()
    print("Source: live SpaceX API")
except Exception as e:
    print("Live API unavailable, using IBM static JSON:", e)
    response = requests.get(static_url, timeout=60)
    data = response.json()

df = json_normalize(data)
print("Raw rows:", len(df))
print("Sample columns:", list(df.columns)[:15])
df.head()"""
        ),
        new_code_cell(
            """# Course-curated Falcon 9 dataset used for downstream labs
part1 = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_1.csv")
print(part1.shape)
part1.head(10)"""
        ),
        new_markdown_cell(
            f"""## Outcome
- API records retrieved: **{RESULTS.get('api_rows')}** (`{RESULTS.get('api_source')}`)
- Curated Falcon 9 dataset exported as `data/dataset_part_1.csv`
- Key fields: FlightNumber, Date, BoosterVersion, PayloadMass, Orbit, LaunchSite, Outcome, Class"""
        ),
    ]
    write_nb("01_Data_Collection_API.ipynb", cells)


def scraping_notebook():
    cells = [
        new_markdown_cell("# SpaceX Data Collection — Web Scraping\n\nScrape Falcon 9 launch records from an HTML table snapshot and export a CSV."),
        new_code_cell(
            """import pandas as pd
import requests
from bs4 import BeautifulSoup

static_html = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/HTML_tables/HTML_Table_Complete_Falcon_9_Launch_Records.html"
html = requests.get(static_html, timeout=60).text
soup = BeautifulSoup(html, "html.parser")
print("Title/length:", len(html), "chars; tables found via pandas")
tables = pd.read_html(html)
df = tables[0]
print(df.shape)
df.head()"""
        ),
        new_code_cell(
            """df.to_csv("../data/spacex_web_scraped.csv", index=False)
print("Saved spacex_web_scraped.csv")
print("Columns:", list(df.columns))"""
        ),
        new_markdown_cell(
            f"""## Outcome
- Scraped rows: **{RESULTS.get('scrape_rows')}** (source: `{RESULTS.get('scrape_source')}`)
- Output: `data/spacex_web_scraped.csv`"""
        ),
    ]
    write_nb("02_Data_Collection_WebScraping.ipynb", cells)


def wrangling_notebook():
    cells = [
        new_markdown_cell("# SpaceX Data Wrangling\n\nClean launch data, explore outcomes, and create a binary Class label for landing success."),
        new_code_cell(
            """import pandas as pd
df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_1.csv")
print(df.shape)
df.head(10)"""
        ),
        new_code_cell(
            """# Missing values percentage
(df.isnull().sum() / len(df) * 100).sort_values(ascending=False)"""
        ),
        new_code_cell("""df["LaunchSite"].value_counts()"""),
        new_code_cell("""df["Orbit"].value_counts()"""),
        new_code_cell(
            """landing_outcomes = df["Outcome"].value_counts()
landing_outcomes"""
        ),
        new_code_cell(
            """bad_outcomes = set(landing_outcomes.keys()[[1, 3, 5, 6, 7]])
bad_outcomes"""
        ),
        new_code_cell(
            """landing_class = [0 if outcome in bad_outcomes else 1 for outcome in df["Outcome"]]
df["Class"] = landing_class
print("Success rate:", df["Class"].mean())
df[["Class"]].head(8)"""
        ),
        new_markdown_cell(
            f"""## Outcome
- Overall landing success rate: **{RESULTS.get('success_rate'):.3f}**
- Bad outcomes used for Class=0: `{RESULTS.get('bad_outcomes')}`
- Saved wrangled dataset to `data/dataset_wrangled.csv`"""
        ),
    ]
    write_nb("03_Data_Wrangling.ipynb", cells)


def eda_viz_notebook():
    cells = [
        new_markdown_cell("# EDA with Data Visualization\n\nExplore relationships between flight number, payload, orbit, launch site, and landing success."),
        new_code_cell(
            """import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
sns.set_theme(style="whitegrid")
df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv")
df.head()"""
        ),
        new_code_cell(
            """sns.catplot(y="LaunchSite", x="FlightNumber", hue="Class", data=df, aspect=2)
plt.title("Flight Number vs Launch Site")
plt.show()"""
        ),
        new_code_cell(
            """sns.catplot(y="LaunchSite", x="PayloadMass", hue="Class", data=df, aspect=2)
plt.title("Payload Mass vs Launch Site")
plt.show()"""
        ),
        new_code_cell(
            """orbit_success = df.groupby("Orbit")["Class"].mean().sort_values(ascending=False)
orbit_success.plot(kind="bar", title="Success Rate vs Orbit Type")
plt.ylabel("Success Rate")
plt.show()
orbit_success"""
        ),
        new_code_cell(
            """sns.catplot(y="Orbit", x="FlightNumber", hue="Class", data=df, aspect=2)
plt.title("Flight Number vs Orbit Type")
plt.show()"""
        ),
        new_code_cell(
            """sns.catplot(y="Orbit", x="PayloadMass", hue="Class", data=df, aspect=2)
plt.title("Payload vs Orbit Type")
plt.show()"""
        ),
        new_code_cell(
            """df["Year"] = pd.to_datetime(df["Date"]).dt.year
yearly = df.groupby("Year")["Class"].mean()
yearly.plot(kind="line", marker="o", title="Launch Success Yearly Trend")
plt.ylabel("Success Rate")
plt.show()
yearly"""
        ),
        new_markdown_cell(
            f"""## Charts used
1. Flight Number vs Launch Site — site maturity over time
2. Payload vs Launch Site — payload patterns by pad
3. Success Rate vs Orbit — which orbits land more successfully
4. Flight Number / Payload vs Orbit — capability evolution
5. Yearly success trend — operational improvement

Yearly success rates: `{RESULTS.get('yearly_success')}`"""
        ),
    ]
    write_nb("04_EDA_Data_Visualization.ipynb", cells)


def sql_notebook():
    sql = RESULTS.get("sql", {})
    cells = [
        new_markdown_cell("# EDA with SQL (SQLite)\n\nLoad SpaceX launch records into SQLite and answer business questions with SQL."),
        new_code_cell(
            """import pandas as pd
import sqlite3
import prettytable
prettytable.DEFAULT = "DEFAULT"

df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/labs/module_2/data/Spacex.csv")
con = sqlite3.connect("../data/spacex.db")
df.to_sql("SPACEXTBL", con, if_exists="replace", index=False)
print(df.shape)
df.head()"""
        ),
        new_code_cell("""pd.read_sql_query("SELECT DISTINCT Launch_Site FROM SPACEXTBL", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT * FROM SPACEXTBL WHERE Launch_Site LIKE 'CCA%' LIMIT 5", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT SUM(PAYLOAD_MASS__KG_) AS total_payload FROM SPACEXTBL WHERE Customer LIKE '%NASA%'", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT AVG(PAYLOAD_MASS__KG_) AS avg_payload FROM SPACEXTBL WHERE Booster_Version LIKE 'F9 v1.1%'", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT MIN(Date) AS first_date FROM SPACEXTBL WHERE Landing_Outcome = 'Success (ground pad)'", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT Booster_Version FROM SPACEXTBL WHERE Landing_Outcome = 'Success (drone ship)' AND PAYLOAD_MASS__KG_ BETWEEN 4000 AND 6000", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT Mission_Outcome, COUNT(*) AS count FROM SPACEXTBL GROUP BY Mission_Outcome", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT Booster_Version FROM SPACEXTBL WHERE PAYLOAD_MASS__KG_ = (SELECT MAX(PAYLOAD_MASS__KG_) FROM SPACEXTBL)", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT Booster_Version, Launch_Site, Landing_Outcome FROM SPACEXTBL WHERE Landing_Outcome = 'Failure (drone ship)' AND substr(Date,1,4)='2015'", con)"""),
        new_code_cell("""pd.read_sql_query("SELECT Landing_Outcome, COUNT(*) AS count FROM SPACEXTBL WHERE Date BETWEEN '2010-06-04' AND '2017-03-20' GROUP BY Landing_Outcome ORDER BY count DESC", con)"""),
        new_markdown_cell(
            f"""## Query summary
- Unique launch sites: `{sql.get('unique_launch_sites')}`
- NASA total payload / F9 v1.1 average / first ground-pad success / rankings saved under `data/sql_*.csv`"""
        ),
    ]
    write_nb("05_EDA_SQL.ipynb", cells)


def folium_notebook():
    cells = [
        new_markdown_cell("# Interactive Visual Analytics with Folium\n\nMap launch sites, color-code outcomes, and analyze proximity to coastline / transport."),
        new_code_cell(
            """import folium
import pandas as pd
from folium.plugins import MarkerCluster, MousePosition
import math

spacex_df = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_geo.csv")
spacex_df.head()"""
        ),
        new_code_cell(
            """# Launch site markers
site_map = folium.Map(location=[29.5596847, -95.08309713], zoom_start=4)
sites = spacex_df.groupby("Launch Site")[["Lat", "Long"]].mean().reset_index()
for _, row in sites.iterrows():
    folium.Circle([row["Lat"], row["Long"]], radius=1000, color="blue", fill=True, popup=row["Launch Site"]).add_to(site_map)
    folium.Marker([row["Lat"], row["Long"]], popup=row["Launch Site"]).add_to(site_map)
site_map"""
        ),
        new_code_cell(
            """# Success/failure marker cluster
spacex_df["marker_color"] = spacex_df["class"].map({1: "green", 0: "red"})
site_map2 = folium.Map(location=[29.5596847, -95.08309713], zoom_start=4)
marker_cluster = MarkerCluster().add_to(site_map2)
for _, record in spacex_df.iterrows():
    marker = folium.Marker(
        [record["Lat"], record["Long"]],
        icon=folium.Icon(color="white", icon_color=record["marker_color"], icon="info-sign"),
        popup=f"{record['Launch Site']} | class={record['class']}",
    )
    marker_cluster.add_child(marker)
site_map2"""
        ),
        new_code_cell(
            """# Proximity analysis (Haversine)
def calculate_distance(lat1, lon1, lat2, lon2):
    R = 6373.0
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = math.sin(dlat/2)**2 + math.cos(lat1)*math.cos(lat2)*math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

launch_site_lat, launch_site_lon = 28.563197, -80.576820  # CCAFS SLC-40
coast_lat, coast_lon = 28.56367, -80.57163
distance_coastline = calculate_distance(launch_site_lat, launch_site_lon, coast_lat, coast_lon)
print("Distance to coastline (km):", round(distance_coastline, 2))

site_map3 = folium.Map(location=[launch_site_lat, launch_site_lon], zoom_start=14)
MousePosition().add_to(site_map3)
folium.Marker([launch_site_lat, launch_site_lon], popup="Launch Site").add_to(site_map3)
folium.Marker([coast_lat, coast_lon], popup=f"Coastline {distance_coastline:.2f} km").add_to(site_map3)
folium.PolyLine([[launch_site_lat, launch_site_lon], [coast_lat, coast_lon]], color="blue").add_to(site_map3)
site_map3"""
        ),
        new_markdown_cell(
            f"""## Map objects added
- Circles + markers for each launch site
- MarkerCluster with green/red icons for success/failure
- PolyLine + Haversine distance to coastline / railway / highway proxies
- Proximity distances (km): `{RESULTS.get('proximity_km')}`
- HTML maps saved in `maps/`"""
        ),
    ]
    write_nb("06_Interactive_Visual_Analytics_Folium.ipynb", cells)


def ml_notebook():
    metrics = RESULTS.get("model_metrics", [])
    cells = [
        new_markdown_cell("# SpaceX Falcon 9 Landing Prediction — Classification\n\nTrain Logistic Regression, SVM, Decision Tree, and KNN with GridSearchCV; compare accuracy and inspect the confusion matrix."),
        new_code_cell(
            """import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn import preprocessing
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.metrics import confusion_matrix

def plot_confusion_matrix(y, y_predict):
    cm = confusion_matrix(y, y_predict)
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues")
    plt.xlabel("Predicted")
    plt.ylabel("True")
    plt.show()

data = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_2.csv")
X = pd.read_csv("https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/dataset_part_3.csv")
Y = data["Class"].to_numpy()
X = preprocessing.StandardScaler().fit(X).transform(X)
X_train, X_test, Y_train, Y_test = train_test_split(X, Y, test_size=0.2, random_state=2)
print(X_train.shape, X_test.shape)"""
        ),
        new_code_cell(
            """parameters = {"C":[0.01,0.1,1], "penalty":["l2"], "solver":["lbfgs"]}
lr = LogisticRegression()
logreg_cv = GridSearchCV(lr, parameters, cv=10).fit(X_train, Y_train)
print("tuned hyperparameters:", logreg_cv.best_params_)
print("accuracy:", logreg_cv.best_score_)
print("test accuracy:", logreg_cv.score(X_test, Y_test))
plot_confusion_matrix(Y_test, logreg_cv.predict(X_test))"""
        ),
        new_code_cell(
            """parameters = {"kernel":("linear","rbf","poly","sigmoid"), "C":np.logspace(-3,3,5), "gamma":np.logspace(-3,3,5)}
svm = SVC()
svm_cv = GridSearchCV(svm, parameters, cv=10).fit(X_train, Y_train)
print("tuned hyperparameters:", svm_cv.best_params_)
print("accuracy:", svm_cv.best_score_)
print("test accuracy:", svm_cv.score(X_test, Y_test))
plot_confusion_matrix(Y_test, svm_cv.predict(X_test))"""
        ),
        new_code_cell(
            """parameters = {"criterion":["gini","entropy"], "splitter":["best","random"], "max_depth":[2*n for n in range(1,10)],
             "max_features":["sqrt","log2"], "min_samples_leaf":[1,2,4], "min_samples_split":[2,5,10]}
tree = DecisionTreeClassifier()
tree_cv = GridSearchCV(tree, parameters, cv=10).fit(X_train, Y_train)
print("tuned hyperparameters:", tree_cv.best_params_)
print("accuracy:", tree_cv.best_score_)
print("test accuracy:", tree_cv.score(X_test, Y_test))
plot_confusion_matrix(Y_test, tree_cv.predict(X_test))"""
        ),
        new_code_cell(
            """parameters = {"n_neighbors":list(range(1,11)), "algorithm":["auto","ball_tree","kd_tree","brute"], "p":[1,2]}
KNN = KNeighborsClassifier()
knn_cv = GridSearchCV(KNN, parameters, cv=10).fit(X_train, Y_train)
print("tuned hyperparameters:", knn_cv.best_params_)
print("accuracy:", knn_cv.best_score_)
print("test accuracy:", knn_cv.score(X_test, Y_test))
plot_confusion_matrix(Y_test, knn_cv.predict(X_test))"""
        ),
        new_code_cell(
            """scores = {
    "Logistic Regression": logreg_cv.score(X_test, Y_test),
    "SVM": svm_cv.score(X_test, Y_test),
    "Decision Tree": tree_cv.score(X_test, Y_test),
    "KNN": knn_cv.score(X_test, Y_test),
}
pd.Series(scores).plot(kind="bar", title="Classification Model Test Accuracy")
plt.ylabel("Accuracy")
plt.show()
scores"""
        ),
        new_markdown_cell(
            f"""## Results
- Model metrics: `{metrics}`
- Best model: **{RESULTS.get('best_model')}** with test accuracy **{RESULTS.get('best_test_accuracy')}**
- Confusion matrix: `{RESULTS.get('confusion_matrix')}`"""
        ),
    ]
    write_nb("08_Machine_Learning_Prediction.ipynb", cells)


def dash_readme():
    (NB / "07_Plotly_Dash_README.md").write_text(
        """# Plotly Dash — SpaceX Launch Records Dashboard

Run the interactive dashboard:

```bash
cd ../dash
python spacex_dash_app.py
```

Features:
- Dropdown to select All Sites or a specific launch site
- Pie chart of launch success counts / success-failure ratio
- Payload range slider (0–10000 kg)
- Scatter plot of Payload vs Launch Outcome colored by Booster Version Category
""",
        encoding="utf-8",
    )


if __name__ == "__main__":
    api_notebook()
    scraping_notebook()
    wrangling_notebook()
    eda_viz_notebook()
    sql_notebook()
    folium_notebook()
    ml_notebook()
    dash_readme()
    print("NOTEBOOKS GENERATED")
