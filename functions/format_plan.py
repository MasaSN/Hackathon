import json

def format_trip_plan_to_json(trip_plan: dict) -> str:
        """
        Formats a trip plan dictionary into a JSON string.
        """
        return json.dumps(trip_plan, indent=4)  # indent for readability