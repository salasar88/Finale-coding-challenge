import streamlit as st
import pandas as pd
#from database import get_trino_connection1
from datab import get_trino_connection
import plotly.express as px
from datetime import timedelta
import folium
from streamlit_folium import st_folium
from folium.plugins import HeatMap
from folium.plugins import MarkerCluster


# ---------------------------
# PAGE HEADER
# ---------------------------
st.markdown("# 🌫️ Air Quality Dashboard")
st.caption("Bologna monitoring stations · Interactive analysis")

# ---------------------------
# CONNECTION
# ---------------------------

@st.cache_data(ttl=60)
def run_query(query, source="vera"):
    conn = get_trino_connection(source)
    cursor = conn.cursor()
    cursor.execute(query)

    return pd.DataFrame(
        cursor.fetchall(),
        columns=[col[0] for col in cursor.description]
    )



# ---------------------------
# DATE FILTER
# ---------------------------
today = pd.Timestamp.today().date()
one_month_ago = today - pd.DateOffset(months=1)

col1, col2 = st.columns(2)
with col1:
    start_date = st.date_input("Start Date", value=one_month_ago)
with col2:
    end_date = st.date_input("End Date", value=today)

if (end_date - start_date).days > 60:
    st.warning("Please select a maximum of 60 days for better performance")

start = start_date.strftime("%Y-%m-%d")
end = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")

# ---------------------------
# LOAD DATA
# ---------------------------
with st.spinner("Loading data from Trino..."):

    # ---------------------------
    # 1. DAILY TREND
    # ---------------------------
    df_daily = run_query(f"""
        SELECT DATE(ts) AS day, AVG(value) AS pm25_avg
        FROM iceberg.rer_vera.v_pm25_bo
        WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY 1
        ORDER BY day
    """, source="vera"
    ) 
    df_daily['pm25_avg'] = pd.to_numeric(df_daily['pm25_avg'], errors='coerce')

    fig = px.line(df_daily, x="day", y="pm25_avg", title="📈 Average PM2.5 per Day")
    st.plotly_chart(fig, use_container_width=True)

    # ---------------------------
    # 2. STATION DATA
    # ---------------------------
#     df_stations = run_query(f"""
#     SELECT 
#         centralina_id,
#         descrizione_centralina,
#         gps_lat,
#         gps_lon,
#         sensore_desc,
#         classe_centralina_id,
#         classe_centralina_desc,
#         AVG(value) AS avg
#     FROM iceberg.rer_vera.v_environment_bo
#     WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
#     GROUP BY 
#         centralina_id,
#         descrizione_centralina,
#         gps_lat,
#         gps_lon,
#         sensore_desc,
#         classe_centralina_id,
#         classe_centralina_desc
#     ORDER BY avg DESC
# """)


    df_stations = run_query(f"""
    SELECT 
        centralina_id,
        descrizione_centralina,
        gps_lat,
        gps_lon,
        sensore_desc,
        classe_centralina_id,
        classe_centralina_desc,
        AVG(avg_day) AS avg
    FROM (
        SELECT
            centralina_id,
            descrizione_centralina,
            gps_lat,
            gps_lon,
            sensore_desc,
            classe_centralina_id,
            classe_centralina_desc,
            DATE(ts) AS day,
            AVG(value) AS avg_day
        FROM iceberg.rer_vera.v_environment_bo
        WHERE ts >= TIMESTAMP '{start}'
    AND ts < TIMESTAMP '{end}'
        GROUP BY 1,2,3,4,5,6,7,8
    ) t
    GROUP BY 1,2,3,4,5,6,7
    ORDER BY avg DESC
    """, source="vera")
    df_stations['avg'] = pd.to_numeric(df_stations['avg'], errors='coerce')
    df_stations = df_stations.dropna(subset=['avg'])

    
# FILTER PANEL
# ---------------------------
    st.markdown("## Filter Panel")


# ---------------------------
# 1. STATION TYPE
# ---------------------------
    class_map = dict(
        zip(df_stations['classe_centralina_id'], df_stations['classe_centralina_desc'])
    )

    selected_labels = st.multiselect(
        "Station Type",
        options=list(class_map.values()),
        default=list(class_map.values()),
        key="class_filter"
        )
    

    selected_classes = [
        k for k, v in class_map.items() if v in selected_labels
    ]

    # ---------------------------
    # 2. SENSOR TYPE
    # ---------------------------
    sensor_options = df_stations['sensore_desc'].unique()

    selected_sensors = st.multiselect(
        "Sensor Type",
        options=sensor_options,
        default=[s for s in sensor_options if 'pm2.5' in s.lower()],
        key="sensor_filter"
    )


    # ---------------------------
    # TEMP DATA (before range)
    # ---------------------------
    df_temp = df_stations[
        (df_stations['classe_centralina_id'].isin(selected_classes)) &
        (df_stations['sensore_desc'].isin(selected_sensors))
    ]

    # ---------------------------
    # 3. RANGE (NOW CORRECT ✅)
    # ---------------------------
    min_pm = float(df_temp['avg'].min())
    max_pm = float(df_temp['avg'].max())

    if df_temp.empty:
        st.warning("No data for selected filters")
        st.stop()

  

    pm_range = st.slider(
        "Range (µg/m³)",
        min_value=min_pm,
        max_value=max_pm,
        value=(min_pm, max_pm),
        key="slider"
    )

    # ---------------------------
    # FINAL FILTER
    # ---------------------------
    df_filtered = df_temp[
        (df_temp['avg'] >= pm_range[0]) &
        (df_temp['avg'] <= pm_range[1])
    ]

    # ---------------------------
    # 4. STATIONS (LAST refinement)
    # ---------------------------
    selected_stations = st.multiselect(
        "Stations",
        df_filtered['descrizione_centralina'].unique(),
        default=df_filtered['descrizione_centralina'].unique(),
        key="station_filter"
    )

    df_filtered = df_filtered[
        df_filtered['descrizione_centralina'].isin(selected_stations)
    ]
    # ------------------
    # ---------------------------
    # KPI CARDS
    # ---------------------------
    col1, col2, col3 = st.columns(3)

    col1.metric("Avg", f"{df_filtered['avg'].mean():.1f}")
    col2.metric("Max", f"{df_filtered['avg'].max():.1f}")
    col3.metric("Stations", df_filtered['centralina_id'].nunique())

    # ---------------------------
    # MAP
    # ---------------------------
    st.subheader("Station (average)")

    m = folium.Map(location=[44.4949, 11.3426], zoom_start=11, tiles=None)

    tile_layers = {
        "OpenStreetMap": {
            "tiles": "OpenStreetMap",
            "attr": "© OpenStreetMap contributors"
        },
        "CartoDB Light": {
            "tiles": "CartoDB positron",
            "attr": "© OpenStreetMap contributors & CartoDB"
        },
        "CartoDB Dark": {
            "tiles": "CartoDB dark_matter",
            "attr": "© OpenStreetMap contributors & CartoDB"
        },
        "Satellite 🌍": {
            "tiles": "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
            "attr": "Tiles © Esri"
        }
    }

    # Select tile
    selected_tile = st.selectbox("Choose Map Style", list(tile_layers.keys()))

    # Add tile layer
    folium.TileLayer(
        tiles=tile_layers[selected_tile]["tiles"],
        attr=tile_layers[selected_tile]["attr"],
        name=selected_tile
    ).add_to(m)

    # ---------------------------
    # MARKERS
    # ---------------------------
    marker_cluster = MarkerCluster().add_to(m)

    import branca.colormap as cm

    colormap = cm.linear.Blues_09.scale(
        df_filtered['avg'].min(),
        df_filtered['avg'].max()
    )

    for row in df_filtered.itertuples():
        color = colormap(row.avg)

        folium.CircleMarker(
            location=[row.gps_lat, row.gps_lon],
            radius=6,
            color=color,
            fill=True,
            fill_color=color,
            fill_opacity=0.8,
            popup=f"{row.descrizione_centralina}: {row.avg:.1f}"
        ).add_to(m)

    colormap.add_to(m)  # 👈 legend
    # ---------------------------
    # HEATMAP
    # ---------------------------
    heat_data = [[row['gps_lat'], row['gps_lon'], row['avg']] for _, row in df_filtered.iterrows()]
    if len(heat_data) > 0:
        HeatMap(heat_data, radius=25, max_zoom=13).add_to(m)

    # ---------------------------
    # RENDER
    # ---------------------------
    st_folium(m, width=1200, height=600)
    # ---------------------------
    # TABLE
    # ---------------------------
    st.subheader("Station Data Table")
    st.dataframe(df_filtered)



    df_hourly = run_query(f"""
        SELECT DATE(ts) AS day, EXTRACT(HOUR FROM ts) AS hour, AVG(value) AS pm25_avg
        FROM iceberg.rer_vera.v_pm25_bo
        WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY 1, 2
        ORDER BY 1, 2
    """, source="vera")

    fig = px.density_heatmap(
        df_hourly, 
        x="hour", 
        y="day", 
        z="pm25_avg", 
        color_continuous_scale="OrRd",
        title="🕒 Hourly PM2.5 Heatmap"
    )
    st.plotly_chart(fig, use_container_width=True)

 # df_stations['avg'] = pd.to_numeric(df_stations['avg'], errors='coerce')
    # df_stations = df_stations.dropna(subset=['avg'])

    fig = px.box(
    df_stations, 
    x="classe_centralina_desc", 
    y="avg", 
    color="classe_centralina_desc",
    title="📦 Distribution by Station Type"
    )
    st.plotly_chart(fig, use_container_width=True)

