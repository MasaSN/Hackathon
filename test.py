from google.genai import types
import os 
from dotenv import load_dotenv
import requests
from google.genai import types
import pprint
load_dotenv()
api_key = os.environ.get("AVIATIONSTAK_KEY")

BASE_URL = "https://api.aviationstack.com/v1/flights"


params = {
    "access_key": api_key,
    "limit": 5  # minimal query, no filters
}

res = requests.get(BASE_URL, params=params)
print(res.status_code)
print(res.json())
