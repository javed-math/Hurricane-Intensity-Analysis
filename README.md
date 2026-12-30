# Hurricane Intensity Analysis

Are hurricanes getting more intense and shifting course?

**[View the interactive dashboard on Tableau Public](https://public.tableau.com/views/HurricaneIntensityAnalysis/Dashboard)**

![Dashboard](tableau/dashboard.png)

**[Python/Streamlit version of the dashboard](https://hurricane-intensity-analysis-mgons4sgg83zfzxrnjbsqu.streamlit.app/)**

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

## SQL + Tableau vs. Python

I built the same analysis twice, once with SQL and Tableau and once in Python, to compare how the two approaches work in practice and what each one adds.

| | SQL + Tableau | Python |
|---|---|---|
| **Workflow** | Query in BigQuery, export the results as CSVs, build charts and the dashboard in Tableau | One pipeline: pull, clean, analyze, chart, and deploy from code |
| **Speed to a first result** | Fast for exploring and for simple summaries | Slower to set up, faster to repeat once written |
| **Depth of analysis** | Descriptive: decade averages, a rolling average, a severity index (ACE) | Statistical: trend tests, regression with confidence intervals, robustness checks |
| **Dashboard** | Polished and quick to design by drag and drop | Interactive and fully customizable, hosted with Streamlit |
| **Reproducibility** | Manual steps (export, upload, rebuild) | Re-runnable end to end from the notebooks |

### What was easier in SQL and Tableau
SQL and Tableau were the more approachable route. Aggregations such as decade summaries and a 10-year rolling average take only a few lines in SQL, and Tableau turns the results into a clean dashboard quickly. The cost was the hand-off between tools: each result table had to be exported from BigQuery as a CSV and uploaded to Tableau before I could chart it, and any change to a query meant repeating those steps. That made iteration slower than I expected.

### What Python added
In Python, the whole project lives in one place. I pulled the raw observations, cleaned them, ran the analysis, made the charts, and built the dashboard without switching tools, and changing a step meant re-running code instead of re-exporting files. The Streamlit app turned the charts into an interactive dashboard that anyone can open from a link, with a season filter that updates every chart.

The larger difference was depth. The SQL and Tableau version describes what happened. The Python version tests whether it is more than noise, using Mann-Kendall trend tests, regression with confidence intervals, and a robustness check by storm strength.

### Where the two versions agreed and differed
The two pipelines produce the same data. The Python storm table matches the SQL table storm for storm (1,747 of 1,747, with identical peak winds and ACE within 0.01), and the decade summaries agree. The versions differ in what they let me conclude. The Tableau charts suggested no northward shift in where storms peak. The Python tests added that peak latitude is lower after about 1980 than before (28.5°N vs. 26.3°N on average) and that the drift is not explained by better detection of weak storms, but that the cause is not identified and no clear trend continues within 1980–2023. They also showed that the apparent rise in seasonal ACE depends on the start year, which a chart alone doesn't reveal.

### Takeaway
SQL and Tableau are the faster way to explore data and communicate a first answer. Python is the better choice when an answer needs to be tested, repeated, and shared as a working app. I would use SQL and Tableau to explore and present, and Python to check whether the pattern holds.

## Tools
SQL (BigQuery) · Tableau · Python (pandas, Plotly, Streamlit)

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
