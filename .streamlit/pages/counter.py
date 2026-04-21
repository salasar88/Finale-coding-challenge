import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import timedelta
from database import get_trino_connection2

# -----------------------
# PAGE CONFIG
# -----------------------
st.set_page_config(layout="wide")
st.title("📡 DHCP Dashboard")

# -----------------------
# CONNECTION (cached)
# -----------------------
@st.cache_resource
def get_conn():
    return get_trino_connection2()

conn = get_conn()

# -----------------------
# QUERY FUNCTION
# -----------------------
@st.cache_data(ttl=300, show_spinner=False)
def run_query(query: str):
    cursor = conn.cursor()
    cursor.execute(query)
    return pd.DataFrame(cursor.fetchall(), columns=[col[0] for col in cursor.description])

# -----------------------
# REFRESH BUTTON
# -----------------------
if st.button("🔄 Refresh data"):
    st.cache_data.clear()
    st.rerun()

# -----------------------
# DATE FILTERS
# -----------------------
today = pd.Timestamp.today()
one_month_ago = today - pd.DateOffset(months=1)

col1, col2 = st.columns(2)

with col1:
    start_date = st.date_input("Data iniziale", value=one_month_ago)

with col2:
    end_date = st.date_input("Data finale", value=today)

if (end_date - start_date).days > 60:
    st.warning("⚠️ Max 60 days for better performance")

start = start_date.strftime("%Y-%m-%d")
end = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")

# -----------------------
# LAYOUT CONTAINERS

st.subheader("📊 DHCP Stats")

with st.spinner("Loading DHCP stats..."):
    # df_dhcp = run_query(f"""
    # SELECT 
    # dhcptype,
    # total_count,
    # sum(total_count) OVER () AS total_all
    # FROM (
    # SELECT 
    #     dhcptype,
    #     count(*) AS total_count
    # FROM iceberg.lepida_dhcp.v_dhcp_events
    # WHERE ts >= TIMESTAMP '{start}'
    # AND ts < TIMESTAMP '{end}'
    # GROUP BY dhcptype
    # ) t
    # ORDER BY total_count DESC
    # """)

    df_dhcp = run_query(f"""
        WITH counts AS (
        SELECT 
            dhcptype,
            count(*) AS total_count
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE ts >= TIMESTAMP '{start}'
        AND ts < TIMESTAMP '{end}'
        GROUP BY dhcptype
    ),
    total AS (
        SELECT SUM(total_count) AS total_all FROM counts
    )

    SELECT 
        c.dhcptype,
        c.total_count,
        t.total_all
    FROM counts c
    CROSS JOIN total t
    ORDER BY c.total_count DESC
    """)

    # df_unique = run_query(f"""SELECT 
    # COUNT(DISTINCT leasemacaddress) AS unique_devices
    # FROM iceberg.lepida_dhcp.v_dhcp_events
    # WHERE ts >= TIMESTAMP '{start}'
    # AND ts < TIMESTAMP '{end}'
    # """)


    df_unique = run_query(f"""SELECT 
    approx_distinct(leasemacaddress) AS unique_devices
    FROM iceberg.lepida_dhcp.v_dhcp_events
    WHERE ts >= TIMESTAMP '{start}'
    AND ts < TIMESTAMP '{end}'
    """)
    
    # st.subheader("Counts per DHCP Type")
        # st.dataframe(df_dhcp)

        # st.subheader("Unique Devices per DHCP Type")
        # st.dataframe(df_unique)

col1, col2 = st.columns(2)
col1.dataframe(df_dhcp, use_container_width=True)
col2.metric("Unique Devices", int(df_unique.iloc[0, 0]))

