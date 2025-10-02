from google.genai import types
import json
import os

def load_json(file_path):
    abs_path = os.path.abspath(file_path)
    with open(abs_path, "r", encoding="utf-8") as f:
        return json.load(f)
    
locations = load_json("databases/locations.json")
places = load_json("databases/places.json")
restaurants = load_json("databases/restaurant.json")

def find_relevent_areas(location: str, place_tag: str = None, restaurant_tag: str = None, user_note: str = None):
    print("🔎 find_relevent_areas called with:", {
        "location": location,
        "place_tag": place_tag,
        "restaurant_tag": restaurant_tag,
        "user_note": user_note
    })
    
    # Filter places
    selected_places = [p for p in places["places"] if p["city"].lower() == location.lower()]
    if place_tag:
        selected_places = [p for p in selected_places if place_tag.lower() in [t.lower() for t in p.get("tags", [])]]
    for p in selected_places:
        if "price_range" not in p:
            p["price_range"] = "$$"  # or None if unknown


    # Filter restaurants
    selected_restaurants = [r for r in restaurants["restaurants"] if r["city"].lower() == location.lower()]
    if restaurant_tag:
        selected_restaurants = [r for r in selected_restaurants if restaurant_tag.lower() in [t.lower() for t in r.get("tags", [])]]
    for r in selected_restaurants:
        if "estimated_cost" not in r:
            r["estimated_cost"] = None  # could also estimate based on price_range

    candidates = {
        "trip_context": {"location": location, "note": user_note},
        "places": selected_places,
        "restaurants": selected_restaurants
    }
    print("--------------------------")
    print(candidates)
    print("-----------------------")
    return candidates


# result = find_relevent_areas("Istanbul")
# print(result)
# # print(places)

schema_find_relevent_areas = types.FunctionDeclaration(
    name="find_relevent_areas",
    description=(
        "Retrieves relevant places and restaurants for a given city from local JSON data. "
        "Places can optionally be filtered by tags (e.g., 'historical', 'museum'). "
        "Restaurants can optionally be filtered by tags (e.g., 'luxury', 'budget', 'seafood'). "
        "The function returns raw candidate data (location, matching places, restaurants, "
        "and an optional user note). This data can later be formatted into a structured "
        "trip plan using another function."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "location": types.Schema(
                type=types.Type.STRING,
                description="City name to search for relevant areas, e.g., 'Istanbul'."
            ),
            "place_tag": types.Schema(
                type=types.Type.STRING,
                description="Optional filter for places, e.g., 'historical', 'museum'."
            ),
            "restaurant_tag": types.Schema(
                type=types.Type.STRING,
                description="Optional filter for restaurants, e.g., 'luxury', 'budget'."
            ),
            "user_note": types.Schema(
                type=types.Type.STRING,
                description="Optional note from the user to attach to the results."
            ),
        },
        required=["location"]
    ),
)

