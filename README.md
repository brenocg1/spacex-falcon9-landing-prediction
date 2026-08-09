# SpaceX Falcon 9 First Stage Landing Prediction

IBM Applied Data Science Capstone — **Breno Campos Gomes**

Predict whether the Falcon 9 first stage will land successfully, enabling better launch cost estimation versus competitors.

## Repository structure

| Path | Description |
|------|-------------|
| [notebooks/01_Data_Collection_API.ipynb](notebooks/01_Data_Collection_API.ipynb) | SpaceX REST API data collection |
| [notebooks/02_Data_Collection_WebScraping.ipynb](notebooks/02_Data_Collection_WebScraping.ipynb) | Wikipedia / HTML table scraping |
| [notebooks/03_Data_Wrangling.ipynb](notebooks/03_Data_Wrangling.ipynb) | Cleaning and Class label creation |
| [notebooks/04_EDA_Data_Visualization.ipynb](notebooks/04_EDA_Data_Visualization.ipynb) | Seaborn / Matplotlib EDA charts |
| [notebooks/05_EDA_SQL.ipynb](notebooks/05_EDA_SQL.ipynb) | SQLite exploratory queries |
| [notebooks/06_Interactive_Visual_Analytics_Folium.ipynb](notebooks/06_Interactive_Visual_Analytics_Folium.ipynb) | Folium maps and proximity analysis |
| [dash/spacex_dash_app.py](dash/spacex_dash_app.py) | Plotly Dash interactive dashboard |
| [notebooks/08_Machine_Learning_Prediction.ipynb](notebooks/08_Machine_Learning_Prediction.ipynb) | Classification models + evaluation |
| `data/` | Datasets and SQL query outputs |
| `maps/` | Exported Folium HTML maps |
| `presentation-assets/` | Charts and flowcharts for the report |

## How to run

```bash
# Dashboard
cd dash
python spacex_dash_app.py

# Rebuild analysis assets
python build_pipeline.py
```

## Key results

- Historical landing success rate ≈ **66.7%**
- Best CV training accuracy: **Decision Tree (~87.7%)**; test accuracy of tuned models ≈ **83.3%**
- Highest Dash site success ratio: **KSC LC-39A**
