# import streamlit as st
# import pandas as pd
# from database import get_trino_connection2
# import plotly.express as px
# from datetime import timedelta

# st.title("DHCP Dashboard")


# conn = get_trino_connection2()

# cursor = conn.cursor()


# # Date inputs
# col1, col2 = st.columns(2)
# with col1:
#     start_date = st.date_input("Data iniziale", value=pd.to_datetime("2026-01-01"))
# with col2:
#     end_date = st.date_input("Data finale", value=pd.Timestamp.now())

# if (end_date - start_date).days > 60:
#     st.warning("Please select max 60 days for better performance")
#     # st.stop()

# start = start_date.strftime("%Y-%m-%d")
# end = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")



# # -----------------------
# with st.spinner("Loading data from Trino..."):

#     @st.cache_data(ttl=300)
#     def run_query(query):
#         cursor = conn.cursor()
#         cursor.execute(query)
#         return pd.DataFrame(cursor.fetchall(), columns=[col[0] for col in cursor.description])


#     # ---------------------------
#     # 1. EVENTS OVER TIME
#     # ---------------------------
#     df_time = run_query(f"""
#     SELECT date(ts) AS day, count(*) AS events
#     FROM iceberg.lepida_dhcp.v_dhcp_events
#     WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end_date}'
#     GROUP BY 1
#     ORDER BY day DESC
#     """)

#     fig = px.line(df_time, x="day", y="events", title="📈 DHCP Events Over Time")
#     st.plotly_chart(fig, use_container_width="stretch")


#     # ---------------------------
#     # 2. DHCP TYPE DISTRIBUTION
#     # ---------------------------
#     df_pie = run_query(f"""
#     SELECT dhcptype, count(*) AS count
#     FROM iceberg.lepida_dhcp.v_dhcp_events
#     WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end_date}'
#     GROUP BY dhcptype
#     """)

#     fig = px.pie(df_pie, names="dhcptype", values="count", title="🥧 DHCP Type Distribution")
#     st.plotly_chart(fig, use_container_width="stretch")


#     # ---------------------------
#     # 3. TOP DEVICES
#     # # ---------------------------
#     # df_devices = run_query(f"""
#     # SELECT leasemacaddress, SUM(count) AS count
#     # FROM iceberg.lepida_dhcp.mv_top_devices
#     # WHERE day BETWEEN DATE '{start}' AND DATE '{end_date}'
#     # GROUP BY leasemacaddress
#     # ORDER BY count DESC
#     # LIMIT 10
#     # """)

#     df_devices = run_query(f"""    -- Step 1: aggregazione intermedia per ridurre memoria
#     WITH agg_partitioned AS (
#         SELECT leasemacaddress, SUM(count) AS total_count
#         FROM iceberg.lepida_dhcp.mv_top_devices
#         WHERE day BETWEEN DATE'{start}' AND DATE'{end_date}'
#         GROUP BY leasemacaddress
#     )

#     -- Step 2: ordine e limit finale
#     SELECT leasemacaddress, total_count
#     FROM agg_partitioned
#     ORDER BY total_count DESC
#     LIMIT 10
#     """)

#     fig = px.bar(df_devices, x="leasemacaddress", y="count", title="📊 Top 10 Devices")
#     st.plotly_chart(fig, use_container_width=True)


#     # ---------------------------
#     # 4. TOP IPs
#     # ---------------------------
#     df_ips = run_query(f"""
#     SELECT leaseip, count(*) AS count
#     FROM iceberg.lepida_dhcp.v_dhcp_events
#     WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end_date}'
#     GROUP BY leaseip
#     ORDER BY count DESC
#     LIMIT 10
#     """)

#     fig = px.bar(df_ips, x="leaseip", y="count", title="🌐 Top 10 IPs")
#     st.plotly_chart(fig, use_container_width=True)


#     # ---------------------------
#     # 5. TOP HOSTNAMES
#     # ---------------------------
#     df_ips = run_query(f"""
#     SELECT leaseip, count(*) AS count
#     FROM iceberg.lepida_dhcp.v_dhcp_events
#     WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end_date}'
#     GROUP BY leaseip
#     ORDER BY count DESC
#     LIMIT 10
#     """)

#     fig = px.bar(df_ips, x="leaseip", y="count", title="🌐 Top 10 IPs")
#     st.plotly_chart(fig, use_container_width=True)




import streamlit as st
import pandas as pd
from database import get_trino_connection2
#from datab import get_trino_connection3
import plotly.express as px
from datetime import timedelta

st.title("DHCP Dashboard")

SEA_COLORS = [
    "#0B3D3B",
    "#0F5C5A",
    "#14817E",
    "#1CA39C",
    "#45C4B0",
    "#7ADBCB"
]

# --- Connessione a Trino ---
conn = get_trino_connection2()

# --- Funzione per eseguire query con cache ---
@st.cache_data(ttl=300)
def run_query(query):
    cursor = conn.cursor()
    cursor.execute(query)
    df = pd.DataFrame(cursor.fetchall(), columns=[col[0] for col in cursor.description])
    return df



today = pd.Timestamp.today()
one_month_ago = today - pd.DateOffset(months=1)


# --- Input date ---
col1, col2 = st.columns(2)
with col1:
    
    start_date = st.date_input("Data iniziale", value=one_month_ago)
with col2:
     end_date = st.date_input("Data finale", value=today)

if (end_date - start_date).days > 60:
    st.warning("Please select a maximum of 60 days for better performance")

start = start_date.strftime("%Y-%m-%d")
end = (end_date + timedelta(days=1)).strftime("%Y-%m-%d")

with st.spinner("Loading data from Trino..."):

    # ---------------------------
    # 1. EVENTS OVER TIME
    # ---------------------------
    df_time = run_query(f"""
        SELECT DATE(ts) as day, count(*) AS events
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY 1
        ORDER BY day DESC
    """)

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
    # WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
    # GROUP BY dhcptype
    # ) t
    # ORDER BY total_count DESC
    # """)

    # df_unique = run_query(f"""SELECT 
    # COUNT(DISTINCT leasemacaddress) AS unique_devices
    # FROM iceberg.lepida_dhcp.v_dhcp_events
    # WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
    # """)
        
    
    fig = px.line(df_time, x="day", y="events", title="📈 DHCP Events Over Time", color_discrete_sequence=["#14817E"])
    st.plotly_chart(fig, use_container_width=True)


    # st.subheader("Counts per DHCP Type")
    # st.dataframe(df_dhcp)

    # st.subheader("Unique Devices per DHCP Type")
    # st.dataframe(df_unique)
    # ---------------------------
    # 2. DHCP TYPE DISTRIBUTION
    # ---------------------------
    df_pie = run_query(f"""
        SELECT DATE(ts) as day, dhcptype, count(*) AS count
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY DATE(ts), dhcptype
        LIMIT 500000
    """)
    fig = px.pie(df_pie, names="dhcptype", values="count", title="🥧 DHCP Type Distribution", color_discrete_sequence=SEA_COLORS)
    st.plotly_chart(fig, use_container_width=True)

    # ---------------------------
    # 3. TOP DEVICES
    # --------------------------
    # 
    df_devices = run_query(f"""SELECT leasemacaddress, count(*) AS total_count
        FROM (
            SELECT leasemacaddress
            FROM iceberg.lepida_dhcp.v_dhcp_events
            WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
            LIMIT 500000
        ) t
        GROUP BY leasemacaddress
        ORDER BY total_count DESC
        LIMIT 10""")
    
    fig = px.bar(df_devices, x="leasemacaddress", y="total_count", title="📊 Top 10 Devices", color="total_count",
    color_continuous_scale="Tealgrn")
    st.plotly_chart(fig, use_container_width=True)
    
    # ---------------------------
    # 4. TOP IPs
    # ---------------------------
    df_ips = run_query(f"""SELECT leaseip, count(*) AS total_count
    FROM (
        SELECT leaseip
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE DATE(TS) BETWEEN DATE '{start}' AND DATE '{end}'
        LIMIT 500000
    ) t
    GROUP BY leaseip
    ORDER BY total_count DESC
    LIMIT 10
    """)
    fig = px.bar(df_ips, x="leaseip", y="total_count", title="🌐 Top 10 IPs")
    st.plotly_chart(fig, use_container_width=True)

    # ---------------------------
    # 5. TOP HOSTNAMES
    # ---------------------------
    df_hosts = run_query(f"""SELECT hostname, count(*) AS total_count
    FROM (
        SELECT hostname
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE DATE(TS) BETWEEN DATE '{start}' AND DATE '{end}'
        LIMIT 500000
    ) t
    GROUP BY hostname
    ORDER BY total_count DESC
    LIMIT 10
    """)
    fig = px.bar(df_hosts, x="hostname", y="total_count", title="🏷️ Top 10 Hostnames")
    st.plotly_chart(fig, use_container_width=True)



#     #PERCENTILE

    df_percentiles = run_query(f"""
    SELECT
        day,
        events_per_day,
        approx_percentile(events_per_day, 0.5) OVER () AS p50,
        approx_percentile(events_per_day, 0.9) OVER () AS p90,
        approx_percentile(events_per_day, 0.99) OVER () AS p99
    FROM (
        SELECT DATE(ts) AS day, count(*) AS events_per_day
        FROM iceberg.lepida_dhcp.v_dhcp_events
        WHERE DATE(ts) BETWEEN DATE '{start}' AND DATE '{end}'
        GROUP BY 1
    ) t
    ORDER BY day
""")
    
#     fig = px.line(df_percentiles, x="day", y="events_per_day")
#     fig.add_hline(y=df_percentiles["p50"][0])
#     fig.add_hline(y=df_percentiles["p90"][0])
#     fig.add_hline(y=df_percentiles["p99"][0])
#     st.plotly_chart(fig, use_container_width=True)

    col1, col2, col3 = st.columns(3)

    col1.metric("P50 (median)", int(df_percentiles["p50"].iloc[0]))
    col2.metric("P90", int(df_percentiles["p90"].iloc[0]))
    col3.metric("P99", int(df_percentiles["p99"].iloc[0]))

    import plotly.graph_objects as go

    fig = go.Figure()

    # linea eventi
    fig.add_trace(go.Scatter(
        x=df_percentiles["day"],
        y=df_percentiles["events_per_day"],
        mode='lines+markers',
        name="Events per day"
    ))

    # linee percentili
    fig.add_hline(y=df_percentiles["p50"].iloc[0], line_dash="dot", annotation_text="P50")
    fig.add_hline(y=df_percentiles["p90"].iloc[0], line_dash="dot", annotation_text="P90")
    fig.add_hline(y=df_percentiles["p99"].iloc[0], line_dash="dot", annotation_text="P99")


    fig.update_layout(
        title="📈 DHCP Events with Percentiles",
        xaxis_title="Day",
        yaxis_title="Events",
        template="plotly_white"
    )

    st.plotly_chart(fig, use_container_width=True)
# USO DI SAMPLING CON LIMIT SIMIL PROD. 200K righe va bene, altri metodi tipo approx top n , oppure fare mv 

# select day cardinalità piu alta con grafici temporali va bene metterlo 
# con grafici di massa no ditpo top 10 devices