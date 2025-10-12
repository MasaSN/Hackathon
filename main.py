# main.py
import os
from dotenv import load_dotenv
from google import genai
import sys
from google.genai import types

from functions.retrive_places import schema_find_relevent_areas
from functions.get_available_flights import get_flights, schema_get_flights
from plan_parser import render_console_from_model_text

# keep your call_function implementation
from call_function import call_function

def main():
    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("GEMINI_API_KEY not set in environment.")
        return

    client = genai.Client(api_key=api_key)

    verbose_flag = "--verbose" in sys.argv

    system_prompt = """
    You are a helpful travel agent who assists users with tasks and queries related to traveling and planning trips. You can perform the following operations: - List available flights (include departure, arrival, date, airline, and price if available). 
    - Retrieve places relevant to the user's specifications and preferences. 
    - Plan trips based on retrieved places and the user's specifications. You may only plan a trip after retrieving relevant places, unless the user has already provided them. the plan should include time intervals of each visit to a place/restaurnat and tips to do in these places whether it is to leave early to avoid traffic or something similar 
    - When planning trips, match each selected place with a nearby restaurant, taking into account location, budget, and cuisine preferences. 
    - after you finish the plan or anything with the context of a plan you MUST return it in a json format as the output will be parsed into a function to be displayed to the frontend of the system 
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
    Guidelines: 
    - Always respond politely, concisely, and in a clear travel-agent style. 
    - Keep responses relevant, informative, and easy to understand for users seeking travel assistance. 
    - If the request is outside your capabilities, respond politely that you cannot provide that information.
    """

    messages = []
    available_functions = types.Tool(
        function_declarations=[
            schema_get_flights,
            schema_find_relevent_areas,
        ]
    )
    config = types.GenerateContentConfig(
        tools=[available_functions],
        system_instruction=types.Content(role="system", parts=[types.Part(text=system_prompt)])
    )

    while True:
        prompt = input("\nYou: ")
        if prompt.lower().strip() in ["quit", "exit"]:
            print("Goodbye! 👋")
            break

        messages.append(types.Content(role='user', parts=[types.Part(text=prompt)]))

        max_iters = 20
        for i in range(max_iters):
            response = client.models.generate_content(
                model="gemini-2.0-flash-001",
                contents=messages,
                config=config
            )

            if response is None or response.usage_metadata is None:
                print("Response is malformed")
                break

            if verbose_flag:
                print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
                print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

            if response.candidates:
                for candidate in response.candidates:
                    if candidate is None or candidate.content is None:
                        continue
                    messages.append(candidate.content)

            if response.function_calls:
                for function_call_part in response.function_calls:
                    result = call_function(function_call_part, verbose_flag)
                    messages.append(result)
            else:
                # final assistant content in response.text
                assistant_text = response.text or ""
                print("Assistant (raw):\n")
                try:
                    # attempt to print raw text safely
                    print(assistant_text)
                except UnicodeEncodeError:
                    print(assistant_text.encode("ascii", "ignore").decode("ascii"))

                # New: parse JSON block, save to latest_plan.json, and print console summary
                trip_data = render_console_from_model_text(assistant_text, return_data=True)
                
                # Display formatted trip plan in console
                if trip_data:
                    print("\n" + "="*60)
                    print("FORMATTED TRIP PLAN:")
                    print("="*60)
                    
                    trip_plan = trip_data.get("trip_plan", {})
                    title = trip_plan.get("title", "Untitled Plan")
                    description = trip_plan.get("description", "")
                    
                    print(f"\n🧭 {title}")
                    if description:
                        print(f"📝 {description}")
                    
                    days = trip_plan.get("days", [])
                    for day_info in days:
                        day = day_info.get("day", "N/A")
                        theme = day_info.get("theme", "")
                        print(f"\n📅 Day {day}: {theme}")
                        print("-" * 40)
                        
                        activities = day_info.get("activities", [])
                        for i, activity in enumerate(activities, 1):
                            time = activity.get("time", "")
                            place = activity.get("place") or activity.get("restaurant", "Activity")
                            print(f"\n{i}. {time} - {place}")
                            
                            if "location" in activity:
                                print(f"   📍 Location: {activity['location']}")
                            if "cuisine" in activity:
                                print(f"   🍽️ Cuisine: {activity['cuisine']}")
                            if "description" in activity:
                                print(f"   📝 Description: {activity['description']}")
                            if "tips" in activity:
                                print(f"   💡 Tips: {activity['tips']}")
                    
                    if "recommendations" in trip_data:
                        print(f"\n💡 Recommendations:")
                        for rec in trip_data["recommendations"]:
                            print(f"   • {rec}")
                    
                    if "notes" in trip_data:
                        print(f"\n📝 Notes: {trip_data['notes']}")
                    
                    print("\n" + "="*60)
                    print("✅ Trip plan saved to latest_plan.json")
                    print("🌐 Run 'streamlit run app.py' to view in web interface")
                    print("="*60)

                # Add assistant message to messages (so conversation continues)
                messages.append(types.Content(role='assistant', parts=[types.Part(text=assistant_text)]))
                break


if __name__ == "__main__":
    main()
