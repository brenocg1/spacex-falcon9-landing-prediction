"""Render SQL query results as table images for the presentation."""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
ASSETS = ROOT / "presentation-assets"
ASSETS.mkdir(exist_ok=True)

QUERIES = {
    "unique_launch_sites": "SELECT DISTINCT Launch_Site FROM SPACEXTBL",
    "cca_sites": "SELECT * FROM SPACEXTBL WHERE Launch_Site LIKE 'CCA%' LIMIT 5",
    "nasa_total_payload": "SELECT SUM(PAYLOAD_MASS__KG_) AS total_payload\nFROM SPACEXTBL WHERE Customer LIKE '%NASA%'",
    "avg_payload_f9_v1_1": "SELECT AVG(PAYLOAD_MASS__KG_) AS avg_payload\nFROM SPACEXTBL WHERE Booster_Version LIKE 'F9 v1.1%'",
    "first_successful_ground_landing": "SELECT MIN(Date) AS first_date FROM SPACEXTBL\nWHERE Landing_Outcome = 'Success (ground pad)'",
    "drone_ship_4000_6000": "SELECT Booster_Version FROM SPACEXTBL\nWHERE Landing_Outcome = 'Success (drone ship)'\n  AND PAYLOAD_MASS__KG_ BETWEEN 4000 AND 6000",
    "mission_outcomes": "SELECT Mission_Outcome, COUNT(*) AS count\nFROM SPACEXTBL GROUP BY Mission_Outcome",
    "max_payload_boosters": "SELECT Booster_Version FROM SPACEXTBL\nWHERE PAYLOAD_MASS__KG_ = (SELECT MAX(PAYLOAD_MASS__KG_) FROM SPACEXTBL)",
    "failed_2015": "SELECT Booster_Version, Launch_Site, Landing_Outcome\nFROM SPACEXTBL WHERE Landing_Outcome = 'Failure (drone ship)'\n  AND substr(Date,1,4) = '2015'",
    "rank_landing_2010_2017": "SELECT Landing_Outcome, COUNT(*) AS count FROM SPACEXTBL\nWHERE Date BETWEEN '2010-06-04' AND '2017-03-20'\nGROUP BY Landing_Outcome ORDER BY count DESC",
}

MAX_ROWS = 10
MAX_COLS = 6


def render(name: str):
    csv = DATA / f"sql_{name}.csv"
    if not csv.exists():
        print("missing", csv)
        return
    df = pd.read_csv(csv)
    total_rows = len(df)
    show = df.head(MAX_ROWS)
    if len(show.columns) > MAX_COLS:
        show = show.iloc[:, :MAX_COLS]

    # Shorten long cell text
    show = show.astype(str).applymap(lambda v: v if len(v) <= 28 else v[:25] + "…")

    n_rows, n_cols = show.shape
    fig_w = min(12, max(4, 1.7 * n_cols))
    fig_h = max(1.4, 0.42 * (n_rows + 1.6))
    fig, ax = plt.subplots(figsize=(fig_w, fig_h))
    ax.axis("off")

    table = ax.table(
        cellText=show.values,
        colLabels=[str(c) for c in show.columns],
        cellLoc="left",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(9 if n_cols <= 4 else 7.5)
    table.scale(1, 1.35)

    for (row, col), cell in table.get_celld().items():
        cell.set_edgecolor("#c9d6e4")
        if row == 0:
            cell.set_facecolor("#0B1F3A")
            cell.set_text_props(color="white", weight="bold")
        elif row % 2 == 0:
            cell.set_facecolor("#f2f6fb")

    caption = f"{total_rows} row(s) returned"
    if total_rows > MAX_ROWS:
        caption += f" — showing first {MAX_ROWS}"
    ax.set_title(caption, fontsize=9, color="#3B9DF0", pad=8)

    out = ASSETS / f"sql_{name}.png"
    plt.tight_layout()
    plt.savefig(out, dpi=170, bbox_inches="tight", facecolor="white")
    plt.close()
    print("saved", out.name, show.shape)


if __name__ == "__main__":
    for key in QUERIES:
        render(key)
    (DATA / "sql_queries.json").write_text(json.dumps(QUERIES, indent=2), encoding="utf-8")
    print("DONE")
