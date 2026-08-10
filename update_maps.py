"""Regenerate Folium maps with framing suitable for presentation screenshots."""
from __future__ import annotations

import math
from pathlib import Path

import folium
import pandas as pd
from folium.features import DivIcon
from folium.plugins import MarkerCluster, MousePosition

ROOT = Path(__file__).resolve().parent
MAPS = ROOT / "maps"
MAPS.mkdir(exist_ok=True)

GEO = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/IBM-DS0321EN-SkillsNetwork/datasets/spacex_launch_geo.csv"
df = pd.read_csv(GEO)
print(df.columns.tolist())

sites = df.groupby("Launch Site")[["Lat", "Long"]].mean().reset_index()

# 1) Launch site markers, framed on the continental US
site_map = folium.Map(location=[33.0, -100.0], zoom_start=4, tiles="OpenStreetMap")
for _, row in sites.iterrows():
    folium.Circle(
        [row["Lat"], row["Long"]],
        radius=30000,
        color="#d63333",
        fill=True,
        fill_opacity=0.25,
        popup=row["Launch Site"],
    ).add_to(site_map)
    folium.Marker(
        [row["Lat"], row["Long"]],
        icon=DivIcon(
            icon_size=(220, 36),
            icon_anchor=(0, 0),
            html=(
                '<div style="font-size:13px; font-weight:700; color:#0b1f3a;'
                'background:rgba(255,255,255,0.85); padding:2px 5px; border:1px solid #0b1f3a;'
                f'border-radius:3px; display:inline-block">{row["Launch Site"]}</div>'
            ),
        ),
    ).add_to(site_map)
site_map.save(MAPS / "launch_sites_map.html")

# 2) Outcomes with marker clusters, framed on the US so cluster counts are visible
outcome_map = folium.Map(location=[33.0, -100.0], zoom_start=4, tiles="OpenStreetMap")
cluster = MarkerCluster().add_to(outcome_map)
df["marker_color"] = df["class"].map({1: "green", 0: "red"})
for _, rec in df.iterrows():
    folium.Marker(
        [rec["Lat"], rec["Long"]],
        icon=folium.Icon(color="white", icon_color=rec["marker_color"], icon="info-sign"),
        popup=f"{rec['Launch Site']} — class={rec['class']}",
    ).add_to(cluster)
for _, row in sites.iterrows():
    folium.Marker(
        [row["Lat"], row["Long"]],
        icon=DivIcon(
            icon_size=(220, 36),
            icon_anchor=(0, 34),
            html=(
                '<div style="font-size:13px; font-weight:700; color:#0b1f3a;'
                'background:rgba(255,255,255,0.85); padding:2px 5px; border:1px solid #0b1f3a;'
                f'border-radius:3px; display:inline-block">{row["Launch Site"]}</div>'
            ),
        ),
    ).add_to(outcome_map)
outcome_map.save(MAPS / "launch_outcomes_map.html")

# 3) Individual green/red outcome markers at CCAFS (no clustering), zoomed in
ccafs = df[df["Launch Site"].str.contains("CCAFS", na=False)]
center_lat = float(ccafs["Lat"].mean())
center_lon = float(ccafs["Long"].mean())
detail_map = folium.Map(location=[center_lat, center_lon], zoom_start=13, tiles="OpenStreetMap")
# jitter identical coordinates slightly so overlapping launches are visible
for i, (_, rec) in enumerate(ccafs.iterrows()):
    angle = (i % 12) * (2 * math.pi / 12)
    radius = 0.004 + 0.0016 * (i // 12)
    lat = rec["Lat"] + radius * math.sin(angle)
    lon = rec["Long"] + radius * math.cos(angle)
    color = "green" if rec["class"] == 1 else "red"
    folium.CircleMarker(
        [lat, lon],
        radius=7,
        color=color,
        fill=True,
        fill_color=color,
        fill_opacity=0.9,
        popup=f"{rec['Launch Site']} — {'Success' if rec['class'] == 1 else 'Failure'}",
    ).add_to(detail_map)
for _, row in ccafs.groupby("Launch Site")[["Lat", "Long"]].mean().reset_index().iterrows():
    folium.Marker(
        [row["Lat"], row["Long"]],
        icon=DivIcon(
            icon_size=(240, 36),
            icon_anchor=(0, 0),
            html=(
                '<div style="font-size:13px; font-weight:700; color:#0b1f3a;'
                'background:rgba(255,255,255,0.9); padding:2px 5px; border:1px solid #0b1f3a;'
                f'border-radius:3px; display:inline-block">{row["Launch Site"]}</div>'
            ),
        ),
    ).add_to(detail_map)
legend = (
    '<div style="position:fixed; bottom:24px; left:24px; z-index:9999; background:white;'
    'padding:10px 14px; border:2px solid #0b1f3a; border-radius:4px; font-size:14px">'
    '<b>Landing outcome</b><br>'
    '<span style="color:green; font-size:18px">&#9679;</span> Success &nbsp;'
    '<span style="color:red; font-size:18px">&#9679;</span> Failure</div>'
)
detail_map.get_root().html.add_child(folium.Element(legend))
detail_map.save(MAPS / "launch_outcomes_ccafs_map.html")

# 4) Proximity map with distances
def haversine(lat1, lon1, lat2, lon2):
    R = 6373.0
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlon, dlat = lon2 - lon1, lat2 - lat1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))


launch_lat, launch_lon = 28.5623, -80.5774
points = {
    "Coastline": (28.5625, -80.5578, "#00b8d4"),
    "Railway": (28.5721, -80.5854, "#ff8f00"),
    "Highway": (28.5410, -80.5720, "#d32f2f"),
}
prox = folium.Map(location=[launch_lat, launch_lon], zoom_start=13, tiles="OpenStreetMap")
MousePosition().add_to(prox)
folium.Marker(
    [launch_lat, launch_lon],
    popup="CCAFS SLC-40 launch site",
    icon=folium.Icon(color="blue", icon="rocket", prefix="fa"),
).add_to(prox)
distances = {}
for label, (plat, plon, color) in points.items():
    d = haversine(launch_lat, launch_lon, plat, plon)
    distances[label] = round(d, 2)
    folium.PolyLine([[launch_lat, launch_lon], [plat, plon]], color=color, weight=3).add_to(prox)
    folium.Marker(
        [plat, plon],
        icon=DivIcon(
            icon_size=(200, 30),
            icon_anchor=(0, 0),
            html=(
                f'<div style="font-size:13px; font-weight:700; color:{color};'
                'background:rgba(255,255,255,0.9); padding:2px 5px; border:1px solid #999;'
                f'border-radius:3px; display:inline-block">{label}: {d:.2f} km</div>'
            ),
        ),
    ).add_to(prox)
prox.save(MAPS / "proximity_map.html")

print("distances:", distances)
print("maps saved in", MAPS)
