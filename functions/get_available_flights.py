
import os 
from dotenv import load_dotenv
import requests
from google.genai import types
import pprint
import json

load_dotenv()
api_key = os.environ.get("AVIATIONSTAK_KEY")
# print(api_key)

BASE_URL = "https://api.aviationstack.com/v1/flights"



def get_flights(dep_city: str = None, arr_city: str = None, date: str = None, file_path="databases/flights.json"):
    """
    Read flights from a JSON file and filter based on departure/arrival cities and optional date.
    
    dep_city: departure city name (e.g., 'Paris')
    arr_city: arrival city name (e.g., 'London')
    date: optional flight date in YYYY-MM-DD format (matches departure date)
    file_path: path to the JSON file containing flight data
    """
    try:
        abs_path = os.path.abspath(file_path)
        with open(abs_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        flights_data = data.get("departures", [])
        flights = []

        for f in flights_data:
            # Extract cities and departure date
            dep_city_name = f.get("departure", {}).get("city")
            arr_city_name = f.get("arrival", {}).get("city")
            dep_date = f.get("departure", {}).get("scheduledTimeLocal", "").split(" ")[0]

            # Apply filters
            if dep_city and dep_city_name.lower() != dep_city.lower():
                continue
            if arr_city and arr_city_name.lower() != arr_city.lower():
                continue
            if date and dep_date != date:
                continue

            # Add simplified flight info
            flights.append({
                "flight_number": f.get("number"),
                "airline": f.get("airline", {}).get("name"),
                "from_city": dep_city_name,
                "from_airport": f.get("departure", {}).get("airport", {}).get("iata"),
                "to_city": arr_city_name,
                "to_airport": f.get("arrival", {}).get("airport", {}).get("iata"),
                "departure_time": f.get("departure", {}).get("scheduledTimeLocal"),
                "arrival_time": f.get("arrival", {}).get("scheduledTimeLocal"),
                "terminal": f.get("departure", {}).get("terminal"),
                "gate": f.get("departure", {}).get("gate"),
                "status": f.get("status"),
                "codeshare": f.get("codeshareStatus"),
                "aircraft": f.get("aircraft", {}).get("model")
            })

        return flights if flights else "No flights found with the requested information."

    except Exception as e:
        return {"error": str(e)}

# dep_iata = "NYM"        # Nadym
# arr_iata = "OMS"        # Omsk
# date = "2025-09-29"     # Flight date

# # Call the function
# results = get_flights(dep_city="Paris", arr_city="London", date="2025-09-29")
# print(results)


schema_get_flights = types.FunctionDeclaration(
    name="get_flights",
    description="Fetches flights from local JSON data given departure city, optional arrival city, and optional date.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "dep_city": types.Schema(
                type=types.Type.STRING,
                description="Departure city name, e.g., 'Paris'."
            ),
            "arr_city": types.Schema(
                type=types.Type.STRING,
                description="Arrival city name, e.g., 'London'."
            ),
            "date": types.Schema(
                type=types.Type.STRING,
                description="Date in YYYY-MM-DD format, e.g., '2025-09-29'."
            ),
        },
        required=["dep_city"]
    ),
)

