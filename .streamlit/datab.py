# from trino.auth import JWTAuthentication
# from trino.dbapi import connect
# import streamlit as st
# import requests
# import os
# os.environ['REQUESTS_CA_BUNDLE'] = r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"
# os.environ['CURL_CA_BUNDLE'] = r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"


# #Configura i parametri per chiamare l'API di Keycloak
# keycloak_url = "https://keycloak.prod.margherita.ad.lepida.it"
# realm = "lepida-dhcp" #Sostituire  e  con il nome dell'ente e del progetto
# client_id = "app-authentication"
# client_secret = "qlsy7FNemXevzX89MXlCtw8SKs4Yig9E"
# username = "salvatore.digiorno" #Sostituire con l'utente utilizzato per autenticarsi a Keycloak. Solitamente nome.cognome
# password = "Erotavlas12345_" #sostituire con la password utilizzata per autenticarsi a Keycloak


#     #Funzione che effettua una chiamata all'API di Keycloak per staccare l'access token 
# def get_access_token(keycloak_url, realm, client_id, client_secret, username, password):
#     url = f"{keycloak_url}/realms/{realm}/protocol/openid-connect/token"
#     headers = {"Content-Type": "application/x-www-form-urlencoded"}
#     data = {
#         "grant_type": "password",
#         "client_id": client_id,
#         "client_secret": client_secret,
#         "username": username,
#         "password": password,
#         "scope": "openid profile email offline_access"
#     }

#     response = requests.post(url, data=data, headers=headers, verify=r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem") 
#     response.raise_for_status()
#     return response.json()["access_token"]


# #Chiamata API e ottenimento del token
# token = get_access_token(keycloak_url, realm, client_id, client_secret, username, password)
# #Crea una connessione a Trino utilizzando l'access token staccato in precedenza


# def get_trino_connection3():
#     conn = connect(
#     host="trino-lepida-dhcp.prod.margherita.ad.lepida.it", #Sostituire  e  con il nome dell'ente e del progetto
#     port=443,
#     http_scheme="https",
#     catalog="iceberg",
#     schema="lepida_dhcp", #Sostituire  e  con il nome dell'ente e del progetto
#     auth=JWTAuthentication(token),
#     #http_headers={'X-Trino-Client-Info': 'jupyter-notebook'},
#     verify=r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"
#     )

#     return conn




import os
import requests
from trino.auth import JWTAuthentication
from trino.dbapi import connect

# Certificato
CERT_PATH = r"C:\Users\salvatore.digiorno\Downloads\.secrets\full_chain.pem"

os.environ['REQUESTS_CA_BUNDLE'] = CERT_PATH
os.environ['CURL_CA_BUNDLE'] = CERT_PATH


def get_access_token(keycloak_url, realm, client_id, client_secret, username, password):
    url = f"{keycloak_url}/realms/{realm}/protocol/openid-connect/token"

    data = {
        "grant_type": "password",
        "client_id": client_id,
        "client_secret": client_secret,
        "username": username,
        "password": password,
        "scope": "openid profile email offline_access"
    }

    headers = {"Content-Type": "application/x-www-form-urlencoded"}

    response = requests.post(url, data=data, headers=headers, verify=CERT_PATH)
    response.raise_for_status()

    return response.json()["access_token"]


# Config
KEYCLOAK_URL = "https://keycloak.prod.margherita.ad.lepida.it"

# #Meglio usare variabili ambiente!
# CLIENT_ID = os.getenv("CLIENT_ID")
# CLIENT_SECRET_DHCP = os.getenv("CLIENT_SECRET_DHCP")
# CLIENT_SECRET_VERA = os.getenv("CLIENT_SECRET_VERA")
# USERNAME = os.getenv("KC_USERNAME")
# PASSWORD = os.getenv("KC_PASSWORD")
import streamlit as st

CLIENT_ID = st.secrets["CLIENT_ID"]
CLIENT_SECRET_DHCP=st.secrets["CLIENT_SECRET_DHCP"]
CLIENT_SECRET_VERA=st.secrets["CLIENT_SECRET_VERA"]
USERNAME=st.secrets["USERNAME"]
PASSWORD=st.secrets["PASSWORD"]

# Token separati
# token_dhcp = get_access_token(
#     KEYCLOAK_URL, "lepida-dhcp",
#     CLIENT_ID, CLIENT_SECRET_DHCP,
#     USERNAME, PASSWORD
# )

# token_vera = get_access_token(
#     KEYCLOAK_URL, "rer-vera",
#     CLIENT_ID, CLIENT_SECRET_VERA,
#     USERNAME, PASSWORD
# )


# def get_trino_connection(host, schema, token):
#     return connect(
#         host=host,
#         port=443,
#         http_scheme="https",
#         catalog="iceberg",
#         schema=schema,
#         auth=JWTAuthentication(token),
#         verify=CERT_PATH
#     )


# # Connessioni corrette
# conn_dhcp = get_trino_connection(
#     "trino-lepida-dhcp.prod.margherita.ad.lepida.it",
#     "lepida_dhcp",
#     token_dhcp
# )

# conn_vera = get_trino_connection(
#     "trino-rer-vera.prod.margherita.ad.lepida.it",
#     "rer_vera",
#     token_vera
# )


def get_trino_connection(source="vera"):
    if source == "vera":
        token = get_access_token(
            KEYCLOAK_URL,
            "rer-vera",
            CLIENT_ID,
            CLIENT_SECRET_VERA,
            USERNAME,
            PASSWORD
        )

        return connect(
            host="trino-rer-vera.prod.margherita.ad.lepida.it",
            port=443,
            http_scheme="https",
            catalog="iceberg",
            schema="rer_vera",
            auth=JWTAuthentication(token),
            verify=CERT_PATH
        )

    else:
        token = get_access_token(
            KEYCLOAK_URL,
            "lepida-dhcp",
            CLIENT_ID,
            CLIENT_SECRET_DHCP,
            USERNAME,
            PASSWORD
        )

        return connect(
            host="trino-lepida-dhcp.prod.margherita.ad.lepida.it",
            port=443,
            http_scheme="https",
            catalog="iceberg",
            schema="lepida_dhcp",
            auth=JWTAuthentication(token),
            verify=CERT_PATH
        )