import os
import requests

# Use custom CA bundle from environment variable
ca_bundle = os.environ.get("REQUESTS_CA_BUNDLE")
print("Using CA bundle:", ca_bundle)

try:
    r = requests.get("https://trino-rer-vera.prod.margherita.ad.lepida.it")
    print("Status code:", r.status_code)
except requests.exceptions.SSLError as e:
    print("SSL Error:", e)