# model_handler.py
import os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.retrive_places import schema_find_relevent_areas
from functions.get_available_flights import schema_get_flights
from call_function import call_function


def get_model_response(prompt: str, chat_history=None,  verbose: bool = False):
    """
    Calls the Gemini model and returns the assistant's text.
    """
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not set in environment.")

    client = genai.Client(api_key=api_key)

    system_prompt = """
    You are a helpful travel agent who assists users with tasks and queries related to traveling and planning trips.
    You can perform the following operations:
    - List available flights (include departure, arrival, date, airline, and price if available).
    - Retrieve places relevant to the user's specifications and preferences.
    - Plan trips based on retrieved places and the user's specifications The plan MUST be from information from the database.
    - When planning trips, match each selected place with a nearby restaurant considering location, budget, and cuisine preferences.
    - After you finish the plan, you MUST return it in a JSON format as shown below.

    The JSON must follow this exact structure:
    ```json
    {
      "trip_plan": {
        "city": "string",
        "days": [
          {
            "day": integer,
            "theme": "string",
            "activities": [
              {
                "time": "string",
                "place": "string",
                "description": "string",
                "type": "string",
                "tags": ["string", "string", ...],
                "cuisine": "string (optional)"
              }
            ]
          }
        ]
      }
    }
    ```
    Guidelines:
    - You MUST respond in Turkish.
    - Always respond politely, concisely, and clearly.
    - Keep responses relevant and informative.
    - If outside your scope, politely refuse.
    """

    available_functions = types.Tool(
        function_declarations=[
            schema_get_flights,
            schema_find_relevent_areas,
        ]
    )

    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=types.Content(role="system", parts=[types.Part(text=system_prompt)]),
        
    )

    gemini_messages = []
    if chat_history:
        for msg in chat_history:
            role = msg["role"]
            text = msg.get("content") or msg.get("text", "")
            gemini_messages.append(types.Content(role=role, parts=[types.Part(text=text)]))

    # Append the new user message
    gemini_messages.append(types.Content(role="user", parts=[types.Part(text=prompt)]))

    for _ in range(20):
        response = client.models.generate_content(
            model="gemini-2.0-flash-001",
            contents=gemini_messages,
            config=config
            
        )

        if not response or not response.candidates:
            return {"error": "No response from model."}

        if response.function_calls:
            for fc in response.function_calls:
                result = call_function(fc, verbose)
                gemini_messages.append(result)
        else:
            assistant_text = response.text or ""
            return {"text": assistant_text}

    return {"error": "Max iterations reached without valid response."}
