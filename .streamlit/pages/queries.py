import pandas as pd
from database import get_trino_connection


def run_query(sql):

    conn = get_trino_connection()

    cursor = conn.cursor()
    cursor.execute(sql)

    columns = [col[0] for col in cursor.description]
    rows = cursor.fetchall()

    return pd.DataFrame(rows, columns=columns)