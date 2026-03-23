import streamlit as st
import pandas as pd
import plotly.express as px

from database import get_trino_connection

# --------------------------------------------------
# PAGE CONFIG
# --------------------------------------------------

st.set_page_config(
    page_title="Big Data Dashboard",
    page_icon="📊",
    layout="wide"
)

st.title("📊 Big Data Analytics Dashboard")

# --------------------------------------------------
# CHECK DATABASE CONNECTION
# --------------------------------------------------

try:
    conn = get_trino_connection()
except Exception as exc:
    st.error(f"Connection failed: {exc}")
    st.page_link("database.py")
    st.stop()

db_name = st.session_state.get("db_name", "Trino")

st.success(f"Connected to: {db_name}")

# --------------------------------------------------
# INPUT FILTERS
# --------------------------------------------------

province_list = ["BO", "MO", "RE", "PR", "FC", "RA", "RN", "PC", "FE"]

col1, col2, col3 = st.columns(3)

with col1:
    selected_province = st.selectbox(
        "Provincia",
        province_list
    )

with col2:
    start_date = st.date_input(
        "Data iniziale",
        value=pd.to_datetime("2026-01-01")
    )

with col3:
    end_date = st.date_input(
        "Data finale",
        value=pd.Timestamp.now()
    )

# --------------------------------------------------
# LOAD ISTAT MAPPING
# --------------------------------------------------

@st.cache_data
def load_istat_mapping():

    path = r"C:\Users\salvatore.digiorno\Desktop\Dashboards_ingest_2\.streamlit\v_istat_comuni_202603041536.csv"

    df = pd.read_csv(path)

    df["istat_comune"] = df["istat_comune"].astype(str)

    return df


istat_df = load_istat_mapping()

# --------------------------------------------------
# QUERY DATA FROM TRINO
# --------------------------------------------------

@st.cache_data
def read_data(_conn, province, start_date, end_date):

    query = f"""
    SELECT 
        "day",
        "istat_comune",
        numdevice_day,
        tot_connection_time
    FROM iceberg.rer_vera.v_dhcp_agg_connection_comune_day_sc
    WHERE "day" BETWEEN DATE '{start_date}' AND DATE '{end_date}'
    """

    cursor = conn.cursor()
    cursor.execute(query)

    rows = cursor.fetchall()
    cols = [desc[0] for desc in cursor.description]

    df = pd.DataFrame(rows, columns=cols)

    return df


df = read_data(conn, selected_province, start_date, end_date)

if df.empty:
    st.warning("No data found.")
    st.stop()

# --------------------------------------------------
# DATA PREPARATION
# --------------------------------------------------

df["istat_comune"] = df["istat_comune"].astype(str)

df = df.merge(
    istat_df,
    on="istat_comune",
    how="left"
)

df = df[df["sigla_provincia"] == selected_province]

if df.empty:
    st.warning("No data for selected province.")
    st.stop()

# Convert connection time

df["tot_connection_time_hours"] = (
    pd.to_timedelta(df["tot_connection_time"])
    .dt.total_seconds() / 3600
)

# --------------------------------------------------
# SIDEBAR FILTERS
# --------------------------------------------------

st.sidebar.header("Filters")

municipalities = sorted(df["comune"].dropna().unique())

selected_municipalities = st.sidebar.multiselect(
    "Comune",
    municipalities
)

if selected_municipalities:
    df = df[df["comune"].isin(selected_municipalities)]

# --------------------------------------------------
# CONNECTION TIME FILTER
# --------------------------------------------------

min_time = float(df["tot_connection_time_hours"].min())
max_time = float(df["tot_connection_time_hours"].max())

time_range = st.slider(
    "Connection Time Range (Hours)",
    min_value=min_time,
    max_value=max_time,
    value=(min_time, max_time)
)

filtered_df = df[
    (df["tot_connection_time_hours"] >= time_range[0]) &
    (df["tot_connection_time_hours"] <= time_range[1])
]

if filtered_df.empty:
    st.warning("No data after applying filters.")
    st.stop()

# --------------------------------------------------
# DISPLAY TABLE
# --------------------------------------------------

st.subheader("Filtered Data")

st.dataframe(
    filtered_df,
    use_container_width=True
)

# --------------------------------------------------
# CHARTS
# --------------------------------------------------

st.subheader("Visual Analytics")

# Bar Chart

fig_bar = px.bar(
    filtered_df,
    x="comune",
    y="tot_connection_time_hours",
    color="comune",
    title="Total Connection Time by Municipality",
    labels={"tot_connection_time_hours": "Connection Time (hours)"}
)

st.plotly_chart(fig_bar, use_container_width=True)

# Pie Chart

fig_pie = px.pie(
    filtered_df,
    names="comune",
    values="tot_connection_time_hours",
    title="Connection Time Distribution",
    hole=0.4
)

st.plotly_chart(fig_pie, use_container_width=True)

# Scatter

fig_scatter = px.scatter(
    filtered_df,
    x="comune",
    y="tot_connection_time_hours",
    size="numdevice_day",
    color="numdevice_day",
    title="Devices vs Connection Time"
)

st.plotly_chart(fig_scatter, use_container_width=True)

# 3D Scatter

fig_3d = px.scatter_3d(
    filtered_df,
    x="comune",
    y="tot_connection_time_hours",
    z="numdevice_day",
    color="numdevice_day",
    title="3D Device Distribution"
)

st.plotly_chart(fig_3d, use_container_width=True)

# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.markdown(
"""
---
<center>
© Tutti i diritti riservati Lepida S.c.p.A.
</center>
""",
unsafe_allow_html=True
)
