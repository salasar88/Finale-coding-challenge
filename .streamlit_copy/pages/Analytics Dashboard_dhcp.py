import streamlit as st
import pandas as pd
from database import get_trino_connection2

st.title("PM25 Dashboard")

conn = get_trino_connection2()

cursor = conn.cursor()

cursor.execute("""
SELECT ts
FROM iceberg.lepida_dhcp.v_dhcp_events
LIMIT 10
""")

rows = cursor.fetchall()

df = pd.DataFrame(rows, columns=["ts"])

st.dataframe(df)