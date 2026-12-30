from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Atlantic Hurricane Intensity", layout="wide")

# app.py lives in <repo>/python/app/, data lives in <repo>/data/processed/
DATA = Path(__file__).resolve().parents[2] / "data" / "processed"


@st.cache_data
def load():
    storms = pd.read_csv(DATA / "python_storms_clean.csv")
    trends = pd.read_csv(DATA / "python_trend_tests.csv")
    robust = pd.read_csv(DATA / "python_latitude_robustness.csv")
    storms = storms[storms["season"].between(1950, 2023)].copy()
    return storms, trends, robust


storms_all, trends, robust = load()

st.title("Are Atlantic hurricanes getting more intense? 1950–2023")
st.caption("Short answer: no steady trend in storm intensity. Activity moves in multi-decade cycles.")

# ---- Sidebar filter ----
lo, hi = st.sidebar.slider("Season range", 1950, 2023, (1950, 2023))
st.sidebar.caption("Filters every tab except 'Statistical tests', which always use the full 1950–2023 period.")
storms = storms_all[storms_all["season"].between(lo, hi)].copy()
storms["major"] = storms["peak_wind_kt"] >= 96

# ---- KPI row ----
n_seasons = hi - lo + 1
k1, k2, k3, k4 = st.columns(4)
k1.metric("Storms", f"{len(storms):,}")
k2.metric("Avg peak wind (kt)", f"{storms['peak_wind_kt'].mean():.1f}")
k3.metric("Major hurricanes (≥96 kt)", f"{storms['major'].mean() * 100:.1f}%")
k4.metric("ACE per season", f"{storms['ace'].sum() / n_seasons:.0f}")

tab1, tab2, tab3, tab4, tab5 = st.tabs(
    ["Activity (ACE)", "Intensity by decade", "Peak latitude", "Storm map", "Statistical tests"]
)

# ---- Tab 1: ACE by season + 10-year rolling average ----
with tab1:
    seasons = (storms.groupby("season")["ace"].sum()
               .reindex(range(lo, hi + 1), fill_value=0).rename("season_ace").reset_index())
    seasons["ace_10yr_avg"] = seasons["season_ace"].rolling(10, min_periods=1).mean()
    fig = go.Figure()
    fig.add_bar(x=seasons["season"], y=seasons["season_ace"], name="Season ACE", marker_color="#F28E2B")
    fig.add_scatter(x=seasons["season"], y=seasons["ace_10yr_avg"], name="10-year average",
                    mode="lines", line=dict(color="#4E79A7", width=3))
    fig.update_layout(title="Atlantic hurricane activity moves in multi-decade cycles",
                      xaxis_title="Season", yaxis_title="ACE (10⁴ kt²)",
                      template="plotly_white", legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig)
    st.caption("ACE = accumulated cyclone energy. The first nine rolling-average points use fewer than 10 seasons.")

# ---- Tab 2: intensity by decade ----
with tab2:
    dec = storms.groupby("decade").agg(avg_peak_wind=("peak_wind_kt", "mean"),
                                       storms=("sid", "count"),
                                       seasons=("season", "nunique")).reset_index()
    fig = px.bar(dec, x=dec["decade"].astype(str), y="avg_peak_wind",
                 text=dec["avg_peak_wind"].round(1), hover_data={"seasons": True, "storms": True},
                 labels={"x": "Decade", "avg_peak_wind": "Average peak wind (knots)"},
                 title="Average peak wind has stayed in a narrow band",
                 color_discrete_sequence=["#4E79A7"])
    fig.update_traces(textposition="outside")
    fig.update_layout(template="plotly_white", yaxis_range=[0, 90])
    st.plotly_chart(fig)
    st.caption("Decades at the edges of your season range may include fewer than 10 seasons (hover to see).")

# ---- Tab 3: peak latitude by decade ----
with tab3:
    lat = storms.groupby("decade")["peak_lat"].agg(median="median", mean="mean").reset_index()
    fig = go.Figure()
    fig.add_scatter(x=lat["decade"].astype(str), y=lat["median"], mode="lines+markers",
                    name="Median", line=dict(color="#F28E2B", width=3))
    fig.add_scatter(x=lat["decade"].astype(str), y=lat["mean"], mode="lines+markers",
                    name="Average", line=dict(color="#4E79A7", width=3))
    fig.update_layout(title="Peak latitude fell from the 1970s and stayed lower",
                      xaxis_title="Decade", yaxis_title="Latitude of peak intensity (°N)",
                      template="plotly_white")
    st.plotly_chart(fig)

# ---- Tab 4: storm map ----
with tab4:
    min_wind = st.slider("Minimum peak wind (knots)", 34, 140, 34, step=5)
    m = storms[storms["peak_wind_kt"] >= min_wind]
    st.write(f"Showing {len(m):,} storms")
    fig = px.scatter_geo(m, lat="peak_lat", lon="peak_lon", color="peak_wind_kt",
                         color_continuous_scale="OrRd", hover_name="name",
                         hover_data={"season": True, "max_category": True,
                                     "peak_lat": False, "peak_lon": False},
                         labels={"peak_wind_kt": "Peak wind (knots)"})
    fig.update_traces(marker=dict(size=6, opacity=0.7))
    fig.update_geos(lonaxis_range=[-110, 10], lataxis_range=[5, 65],
                    showland=True, landcolor="#EEEEEE", showcountries=True)
    fig.update_layout(template="plotly_white", height=550)
    st.plotly_chart(fig)

# ---- Tab 5: statistical tests (full period only) ----
with tab5:
    st.subheader("Mann-Kendall trend tests (season level)")
    st.dataframe(trends, hide_index=True)
    st.caption("p_value_autocorr_adj accounts for the multi-decade cycles in the data. "
               "Seasonal ACE shows no trend from 1950 but an apparent increase from 1966, "
               "likely reflecting the Atlantic cycle.")
    st.subheader("Does the southward latitude drift hold for stronger storms?")
    fig = go.Figure()
    fig.add_scatter(x=robust["slope_deg_per_year"], y=robust["group"], mode="markers",
                    marker=dict(size=10, color="#C0392B"),
                    error_x=dict(type="data", symmetric=False,
                                 array=robust["ci_high"] - robust["slope_deg_per_year"],
                                 arrayminus=robust["slope_deg_per_year"] - robust["ci_low"]))
    fig.add_vline(x=0, line_dash="dash", line_color="gray")
    fig.update_layout(xaxis_title="Change in peak latitude (degrees per year, 95% CI)",
                      template="plotly_white", showlegend=False)
    st.plotly_chart(fig)

st.divider()
st.caption("Data: NOAA IBTrACS via Google BigQuery public data (North Atlantic, storms ≥ 34 kt). "
           "Descriptive analysis plus trend tests; causes are not identified.")