from functions.get_available_flights import get_flights
from functions.retrive_places import find_relevent_areas
from functions.plan_trip import format_trip_plan
from google.genai import types

def call_function(function_call_part, verbose=False):
    if verbose:
        print(f"Calling function: {function_call_part.name}({function_call_part.args})")
    else:
        print(f" - Calling function: {function_call_part.name}")
    result = ""
    
    if function_call_part.name == "get_flights":
        result = get_flights(**function_call_part.args )
    if function_call_part.name == "find_relevent_areas":
        result = find_relevent_areas(**function_call_part.args )
    if function_call_part.name == "format_trip_plan":
        result = format_trip_plan(**function_call_part.args )
    if function_call_part.name == "":
        return types.Content(
            role="tool",
            parts=[
                types.Part.from_function_response(
                    name=function_call_part.name,
                    response={"error": f"Unknown function: {function_call_part.name}"},
                    )
                ],
            )
    else:
           return types.Content(
                role="tool",
                parts=[
                    types.Part.from_function_response(
                        name=function_call_part.name,
                        response={"result": result},
                    )
                ],
            )