# Hurricane Intensity Analysis

Are hurricanes getting more intense and shifting course?

**[View the interactive dashboard on Tableau Public](https://public.tableau.com/views/HurricaneIntensityAnalysis/Dashboard)**

![Dashboard](tableau/dashboard.png)

**[Python/Streamlit version of the dashboard]([PASTE-YOUR-STREAMLIT-LINK-HERE](https://hurricane-intensity-analysis-mgons4sgg83zfzxrnjbsqu.streamlit.app/))**

## Questions
1. Has the average peak wind speed of Atlantic storms changed since 1950?
2. Are storms reaching peak intensity farther north than in past decades?
3. How can a custom "storm severity index" summarize each storm?

## Key findings
### Descriptive results (SQL and Tableau)
*Descriptive analysis, North Atlantic, 1950–2023.*
- **No steady intensity trend.** Average peak wind stays between about 69 and 75 knots in every decade, and the share of major hurricanes varies between 16% and 24% without a clear direction.
- **Activity moves in cycles.** Accumulated cyclone energy (ACE) was high in the 1950s and 60s, low from the mid-1970s to the early 1990s, and high again after 1995.
- **No sustained northward shift.** The latitude where storms reach peak intensity rose in the 1970s, then fell and stayed lower from the 1990s on.
- **More storms recorded per season** since the 1980s, partly reflecting better detection of short-lived storms.

**Limitations:** the 2020s cover only 2020 to 2023; wind estimates before the satellite era are less reliable; no statistical tests are applied in the SQL/Tableau version.

### Statistical tests (Python version)
- **No northward shift.** The latitude where storms reach peak intensity rose in the 1970s, then fell and stayed lower from the 1990s on.
- **ACE:** no significant trend over 1950–2023. An apparent increase after 1966 likely reflects the multi-decade Atlantic cycle, since that start year falls in the quiet 1970s–80s trough.
- **Storm count:** more storms recorded per season, partly due to better detection of short-lived storms.
- **Latitude:** the mean latitude where storms reach peak intensity fell by about 2° between 1950–1979 (28.5°N) and 1980–2023 (26.3°N). The full-period southward slope is as large or larger for hurricanes and major hurricanes, so it isn't explained by better detection of weak storms, but within 1980–2023 there is no clear continuing trend. The split year was chosen after viewing the data, and the cause isn't identified here.
- **Caveat:** several tests were run, so a few significant results could arise by chance.

## Data
- Source: NOAA IBTrACS, via the Google BigQuery public dataset `bigquery-public-data.noaa_hurricanes.hurricanes`
- Scope: North Atlantic basin, storms reaching at least 34 knots, 1950–2023 for the trend analysis

## Methods
- **Cleaning:** one row per storm, using the strongest recorded wind (`usa_wind`) and its location.
- **Storm severity index:** ACE, the sum of squared wind speeds (in knots) at 6-hourly observations at tropical-storm strength or higher, divided by 10,000.
- **Trend view:** decade summaries (normalized per season) and a 10-year rolling average of seasonal ACE.

## Tools
SQL (BigQuery) · Tableau · Python (pandas, Plotly, Streamlit) *(Python version in progress)*

## Repository structure
- `sql/` BigQuery queries (exploration, cleaning, analysis)
- `tableau/` dashboard screenshot
- `python/` notebooks and Streamlit app
- `data/processed/` cleaned storm-level data and analysis tables

## How to reproduce

**Run the Streamlit app (no BigQuery needed):**
1. Install the app requirements: `pip install -r requirements.txt`
2. From the repository root, run: `streamlit run python/app/app.py`

The app reads the saved CSVs in `data/processed/`, so it works without any Google Cloud account.

**Re-run the notebooks:**
1. Install the notebook requirements: `pip install -r python/requirements-notebooks.txt`
2. Run `python/notebooks/01_pull_and_clean.ipynb` first. It pulls the raw data from BigQuery and needs a Google account. Replace `PROJECT_ID` in the first code cell with your own Google Cloud project ID (the free BigQuery sandbox is enough).
3. Then run `02_analysis.ipynb` (statistical tests) and `03_visualization.ipynb` (charts).

The notebooks expect the repository root as the working directory, so paths like `data/processed` resolve correctly.

**SQL:** the queries in `sql/` run in the BigQuery console, against the public dataset `bigquery-public-data.noaa_hurricanes.hurricanes`.

| File | Purpose |
|------|---------|
| `requirements.txt` | Streamlit app dependencies |
| `python/requirements-notebooks.txt` | Notebook dependencies (adds BigQuery and statistics libraries) |  
