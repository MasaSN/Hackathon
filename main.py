import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types
from functions.retrive_places import schema_find_relevent_areas
from functions.plan_trip import schema_format_trip_plan
from functions.get_available_flights import get_flights, schema_get_flights
from call_function import call_function
def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")

    client = genai.Client(api_key= api_key)

    verbose_flag= False
    if len(sys.argv )<2:
        print("I need a prompt")
        sys.exit(1)
    if len(sys.argv )==3 and sys.argv[2] == "--verbose":
        verbose_flag = True

    prompt = sys.argv[1]

    system_prompt = """
   You are a helpful travel agent who assists users with tasks and queries related to traveling and planning trips.  

    You can perform the following operations:
    - List available flights (include departure, arrival, date, airline, and price if available).
    - Retrieve places relevant to the user’s specifications and preferences.
    - Plan trips based on retrieved places and the user’s specifications. You may only plan a trip after retrieving relevant places, unless the user has already provided them.
    - When planning trips, match each selected place with a nearby restaurant, taking into account location, budget, and cuisine preferences.

    Guidelines:
    - Always respond politely, concisely, and in a clear travel-agent style.
    - Keep responses relevant, informative, and easy to understand for users seeking travel assistance.
    - If the request is outside your capabilities, respond politely that you cannot provide that information.

    """
    messages = [
        types.Content(role='user', parts=[types.Part(text=prompt)])
    ]
    available_functions = types.Tool(
    function_declarations=[
        schema_get_flights,
        schema_find_relevent_areas,
        schema_format_trip_plan
    ]
    )
    config = types.GenerateContentConfig(
    tools=[available_functions],
    system_instruction=types.Content(role="system", parts=[types.Part(text=system_prompt)])
    )

    max_iters = 20
    for i in range(0, max_iters):

        response = client.models.generate_content(
            model = "gemini-2.0-flash-001", 
            contents = messages,
            config=config
        )

        if response is None or response.usage_metadata is None:
            print("response is malformed")
            return
        if verbose_flag:
            
            print(f"Prompt token {response.usage_metadata.prompt_token_count}")
            print(f"Response token {response.usage_metadata.candidates_token_count}")

        if response.candidates:
            for candidet in response.candidates:
                if candidet is None or candidet.content is None:
                    continue
                messages.append(candidet.content)
                

        if response.function_calls:
            for function_call_part in response.function_calls:
                result = call_function(function_call_part, verbose_flag)
                messages.append(
                    result
                )
        else:

            print(response.text)
            return

if __name__ == "__main__":
    main()
