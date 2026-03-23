import os
import streamlit as st
from trino.auth import OAuth2Authentication
from trino.dbapi import connect


def _get_trino_verify_option():
    ca_path = os.environ.get("TRINO_CA_CERT")
    if ca_path:
        if not os.path.isfile(ca_path):
            raise FileNotFoundError(f"TRINO_CA_CERT file not found: {ca_path}")
        return ca_path
    return True


@st.cache_resource
def _create_trino_connection():
    verify = _get_trino_verify_option()

    return connect(
        host="trino-rer-vera.prod.margherita.ad.lepida.it",
        port=443,
        user="salvatore.digiorno",
        catalog="iceberg",
        schema="rer_vera",
        http_scheme="https",
        auth=OAuth2Authentication(),
        verify=verify,
    )


def get_trino_connection():
    if "conn" not in st.session_state:
        st.session_state["conn"] = _create_trino_connection()
        st.session_state["db_name"] = "Trino"
    return st.session_state["conn"]


def _render_database_page():
    st.title("Connessione a Trino")

    try:
        get_trino_connection()
        db_name = st.session_state.get("db_name", "Trino")
        st.success(f"Connected to: {db_name}")
    except Exception as exc:
        st.error(f"Connection failed: {exc}")
        st.stop()

    st.markdown(
        """
        <style>
        .footer {
            position: fixed;
            bottom: 10px;
            width: 100%;
            text-align: center;
            font-size: 13px;
            color: grey;
        }
        </style>

        <div class="footer">
        Â© Tutti i diritti riservati Lepida S.c.p.A.
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    _render_database_page()
