from trino.dbapi import connect
from trino.auth import OAuth2Authentication, JWTAuthentication
import streamlit as st
import requests
import os
os.environ['REQUESTS_CA_BUNDLE'] = r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"
os.environ['CURL_CA_BUNDLE'] = r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"


@st.cache_resource
def get_trino_connection1():

    conn = connect(
        host="trino-rer-vera.prod.margherita.ad.lepida.it",
        port=443,
        user="salvatore.digiorno",
        catalog="iceberg",
        schema="rer_vera",
        http_scheme="https",
        auth=OAuth2Authentication(),
        verify="/usr/local/share/ca-certificates/LepidaRootCA.crt",
        request_timeout=120
    )

    return conn

def get_trino_connection2():

    conn = connect(
        host="trino-lepida-dhcp.prod.margherita.ad.lepida.it",
        port=443,
        user="salvatore.digiorno",
        catalog="iceberg",
        schema="lepida_dhcp",
        http_scheme="https",
        auth=OAuth2Authentication(),
        verify="/usr/local/share/ca-certificates/LepidaRootCA.crt",
        request_timeout=120
    )

    return conn



# docker run -v ~/.secrets/LepidaRootCA.crt:/usr/local/share/ca-certificates/LepidaRootCA.crt:ro -p 8501:8501 trino-dashboard