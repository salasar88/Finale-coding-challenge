import streamlit as st
import pandas as pd 
import plotly_express as px 
import os
import warnings
warnings.filterwarnings('ignore')
import streamlit.components.v1 as components
from PIL import Image
import requests
import io
import time
import psycopg2
import plotly.express as px
from PIL import Image
from pages.database import get_trino_connection


st.set_page_config(page_title="Big Data!!!", page_icon=":bar_chart:", layout="wide")

st.header("Big Data")
st.markdown(
    """
    <style>
    h2 { 
        font-weight: 500; 
        color: #5A368C;
    }
    .st-emotion-cache-1dp5vir {
        visibility: hidden
    }
    
    .stAppViewBlockContainer block-container st-emotion-cache-1jicfl2 ea3mdgi5 {
        background-color: #f0f0f0;  /* Light gray background */
    }
    

    </style>
    """,
    unsafe_allow_html=True
)



# Google Drive image ID
image_id = "1qcJRFqOK0grCd_Gzn0_NyvDNtT1Tu7dq"
url = f"https://drive.google.com/uc?export=view&id={image_id}"
response = requests.get(url)
st.image(response.content, width=150)


# Image URLs

right_image_id = "1qcJRFqOK0grCd_Gzn0_NyvDNtT1Tu7dq"  # Lepida image

left= Image.open("C:/Users/salvatore.digiorno/Downloads/database-big-data.png")


# Use columns to show images side by side
col1, col2 = st.columns([1, 1])  # Adjust ratio if you want one image bigger

with col1:
    
    st.image(left, width=150)


st.markdown( 
    """

    </style>
     <p style='font-size:25px; color:#5A368C; text-align:left;'>
        Indicatori BigData rete Lepida
    </p>
    
    """,
    unsafe_allow_html=True)

st.markdown("""
Lepida coordina Enti e stakeholder interessati alla valorizzazione dei Big Data per le soluzioni in Analytics per la PA, interfacciandosi con i player di mercato in modo sinergico, sfruttando le capacità infrastrutturali regionali, la rete in Banda Ultra Larga e i quattro DataCenter nativamente interconnessi con la Rete Lepida, in grado di offrire nella massima sicurezza soluzioni e servizi di nuova generazione, con potenti capacità di calcolo e storage all flash array.
È in corso la sperimentazione in ambito di analisi dei dati pseudonimizzati provenienti dal DHCP di Emilia Romagna WiFi, che vanta oggi l'utilizzo da parte di oltre 4.4 milioni di utenti unici anno, oltre che nei settori della sanità, dell’ambiente, dell’energia, della produzione, dei trasporti, della ricerca scientifica e della smart-city, con attenzione alle normative e alla privacy.""")
st.markdown("""
Il modello Big Data di Lepida
Nel rispetto della LR 7/2019 in materia di Big Data, Lepida ha messo a punto un modello che cambia il paradigma di fruizione ed elaborazione dei dati presenti all’interno del dominio di Lepida. Il modello prevede che non sia il dato ad andare dall'algoritmo, ma che sia l'algoritmo ad andare dal dato. Ciò significa che i dati vengono elaborati all’interno del dominio Lepida e, ad elaborazione conclusa, è possibile esportare al di fuori del dominio Lepida solo l’output dell’elaborazione, che contiene dati opportunamente processati e aggregati. 
Le elaborazioni dei dati avvengono quindi esclusivamente all'interno del dominio Lepida con algoritmi messi a disposizione dal soggetto proponente, che ne mantiene la proprietà, ma che restano disponibili anche al soggetto titolare dei dati, per ogni possibile finalità istituzionale. 
Dal link che segue è possibile visualizzare i dettagli del modello Big Data di Lepida ScpA.""")

st.markdown(
    """
    <style>
    .footer {
        position: fixed;
        bottom: 10px;
        left: 0;
        width: 100%;
        text-align: center;
        color: #5A368C;
        font-size: 14px;
        opacity: 0.8;
    }
    </style>

    <div class="footer">
        © Tutti i diritti riservati Lepida S.c.p.A.
    </div>
    """,
    unsafe_allow_html=True
)


try:

    conn = get_trino_connection()

    cursor = conn.cursor()
    cursor.execute("SELECT current_user")

    user = cursor.fetchone()[0]

    st.success(f"Connected to Trino as: {user}")

except Exception as e:

    st.error(f"Connection failed: {e}")
