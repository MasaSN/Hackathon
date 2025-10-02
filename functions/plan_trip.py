
from google.genai import types
from functions.retrive_places import find_relevent_areas
import json
import os

def format_trip_plan(trip_data, days=2):
    print("🔹 format_trip_plan called with:", trip_data, days)
    if "result" in trip_data:
        trip_data = trip_data["result"]
    """
    Converts raw trip_data from find_relevent_areas into a structured itinerary
    with daily schedule, suggested times, and estimated costs.
    """
    trip_context = trip_data.get("trip_context", {"location": trip_data.get("location"), "note": trip_data.get("note")})
    places = trip_data.get("places", [])
    restaurants = trip_data.get("restaurants", [])

    itinerary = []
    num_places = len(places)
    num_restaurants = len(restaurants)
    
    # Simple round-robin distribution of places/restaurants across days
    for day_idx in range(days):
        day_label = f"Day {day_idx + 1}"
        schedule = []
        hour = 9

        # Add a place for the day
        if day_idx < num_places:
            place = places[day_idx]
            schedule.append({
                "time": f"{hour}:00",
                "activity": f"Visit {place['name']}",
                "estimated_cost_per_person": f"${place.get('estimated_cost', 20)}"  # default $20
            })
            hour += 2

        # Add a restaurant for the day
        if day_idx < num_restaurants:
            restaurant = restaurants[day_idx]
            schedule.append({
                "time": f"{hour}:00",
                "activity": f"Lunch/Dinner at {restaurant['name']}",
                "estimated_cost_per_person": f"{restaurant.get('price_range', '$$')}"
            })

        itinerary.append({
            "day": day_label,
            "schedule": schedule
        })

    return {
        "trip_summary": f"{days}-day trip in {trip_context['location']}",
        "itinerary": itinerary,
        "note": trip_context.get("note")
    }

def plan_trip(location: str, days: int = 2, place_tag: str = None, restaurant_tag: str = None, user_note: str = None):
    print("plan trip called with :",location,days,place_tag,restaurant_tag,user_note)
    """
    Wrapper tool that first calls find_relevent_areas, then feeds the result into format_trip_plan.
    This ensures structured JSON output every time.
    """
    trip_data = find_relevent_areas(location, place_tag, restaurant_tag, user_note)
    return format_trip_plan(trip_data, days)


# Schema for the wrapper tool
schema_plan_trip = types.FunctionDeclaration(
    name="plan_trip",
    description=(
        "Generates a complete structured itinerary for a trip. "
        "First finds relevant areas (places & restaurants) in the given city, "
        "then formats them into a day-by-day trip plan."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "location": types.Schema(
                type=types.Type.STRING,
                description="City name to search for relevant areas, e.g., 'Istanbul'."
            ),
            "days": types.Schema(
                type=types.Type.INTEGER,
                description="Number of days to distribute the activities and meals across."
            ),
            "place_tag": types.Schema(
                type=types.Type.STRING,
                description="Optional filter for places, e.g., 'historical', 'museum'."
            ),
            "restaurant_tag": types.Schema(
                type=types.Type.STRING,
                description="Optional filter for restaurants, e.g., 'luxury', 'budget', 'seafood'."
            ),
            "user_note": types.Schema(
                type=types.Type.STRING,
                description="Optional note from the user to attach to the results."
            ),
        },
        required=["location", "days"]
    ),
)


# schema_format_trip_plan = types.FunctionDeclaration(
#     name="format_trip_plan",
#     description=(
#         "Takes the raw trip data from find_relevent_areas and formats it into a structured, day-by-day itinerary. "
#     ),
#     parameters=types.Schema(
#         type=types.Type.OBJECT,
#         properties={
#             "trip_data": types.Schema(
#                 type=types.Type.OBJECT,
#                 description="The output of find_relevent_areas, must include trip_context, places, and restaurants.",
#                 properties={
#                     "trip_context": types.Schema(
#                         type=types.Type.OBJECT,
#                         properties={
#                             "location": types.Schema(type=types.Type.STRING),
#                             "note": types.Schema(type=types.Type.STRING)
#                         },
#                         required=["location"]
#                     ),
#                     "places": types.Schema(
#                         type=types.Type.ARRAY,
#                         items=types.Schema(type=types.Type.OBJECT)
#                     ),
#                     "restaurants": types.Schema(
#                         type=types.Type.ARRAY,
#                         items=types.Schema(type=types.Type.OBJECT)
#                     )
#                 },
#                 required=["trip_context", "places", "restaurants"]
#             ),
#             "days": types.Schema(
#                 type=types.Type.INTEGER,
#                 description="Number of days to distribute the activities and meals across."
#             )
#         },
#         required=["trip_data", "days"]
#     ),
# )
