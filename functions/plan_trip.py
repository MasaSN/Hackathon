
from google.genai import types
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
schema_format_trip_plan = types.FunctionDeclaration(
    name="format_trip_plan",
    description=(
        "Takes the raw trip data from find_relevent_areas and formats it into a structured, day-by-day itinerary. "
        "Each day includes time slots for activities and meals, with estimated cost per person. "
        "The output is a JSON object with 'trip_summary', 'itinerary', and optional 'note'."
    ),
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "trip_data": types.Schema(
                type=types.Type.OBJECT,
                description="The output of find_relevent_areas, including places, restaurants, and user note."
            ),
            "days": types.Schema(
                type=types.Type.INTEGER,
                description="Number of days to distribute the activities and meals across."
            )
        },
        required=["trip_data", "days"]
    ),
)
