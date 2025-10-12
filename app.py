# app.py
import streamlit as st
import json
from pathlib import Path
from datetime import datetime
from model_handeler import get_model_response
from plan_parser import render_console_from_model_text  # optional, if you want JSON parsing

st.set_page_config(page_title="AI Travel Chat Assistant", page_icon="🌍", layout="centered")
st.title("🌍 AI Travel Chat Assistant")

if "messages" not in st.session_state:
    st.session_state.messages = []

# Save function
def save_trip(trip_data):
    Path("saved_trips").mkdir(exist_ok=True)
    filename = f"saved_trips/trip_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(trip_data, f, indent=4, ensure_ascii=False)
    return filename

# Display formatted trip (same layout as before)
def display_trip_plan(data: dict):
    if not data:
        st.error("No trip data to display")
        return
        
    trip_plan = data.get("trip_plan", {})
    title = trip_plan.get("title", "Untitled Trip")
    description = trip_plan.get("description", "")
    
    st.markdown(f"## 🧭 {title}")
    if description:
        st.markdown(f"_{description}_")

    days = trip_plan.get("days", [])
    if not days:
        st.warning("No day-by-day plan available.")
        return
        
    for day_info in days:
        day = day_info.get("day", "N/A")
        theme = day_info.get("theme", "")
        st.markdown(f"### 📅 Day {day}: {theme}")

        activities = day_info.get("activities", [])
        if not activities:
            st.info("No activities listed for this day.")
            continue
            
        for act in activities:
            with st.container():
                st.markdown(
                    "<div style='border:1px solid #ddd; border-radius:12px; padding:16px; margin-bottom:10px; background-color:#f9f9f9;'>",
                    unsafe_allow_html=True
                )
                
                time = act.get('time', '')
                place = act.get('place') or act.get('restaurant', 'Activity')
                st.markdown(f"**{time} — {place}**")
                
                if "location" in act:
                    st.markdown(f"📍 **Location:** {act['location']}")
                if "cuisine" in act:
                    st.markdown(f"🍽️ **Cuisine:** {act['cuisine']}")
                if "description" in act:
                    st.markdown(f"📝 {act['description']}")
                if "tips" in act:
                    st.markdown(f"💡 *{act['tips']}*")
                    
                st.markdown("</div>", unsafe_allow_html=True)
    
    # Display recommendations and notes if available
    if "recommendations" in data and data["recommendations"]:
        st.subheader("💡 Recommendations")
        for rec in data["recommendations"]:
            st.markdown(f"• {rec}")
    
    if "notes" in data and data["notes"]:
        st.subheader("📝 Notes")
        st.markdown(data["notes"])

# Display chat history
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        if msg["role"] == "assistant" and msg.get("trip_data"):
            display_trip_plan(msg["trip_data"])
        else:
            st.markdown(msg.get("content", ""))


# Chat input
user_input = st.chat_input("Ask about your trip...")
if user_input:
    st.chat_message("user").markdown(user_input)
    st.session_state.messages.append({"role": "user", "content": user_input})

    response = get_model_response(user_input, chat_history=st.session_state.messages)

    assistant_text = response.get("text", "")

    # Try to parse JSON
    trip_data = None
    try:
        # Extract JSON from the assistant text and parse it
        from plan_parser import extract_json_block, safe_load_json
        
        raw_json = extract_json_block(assistant_text)
        if raw_json:
            trip_data = safe_load_json(raw_json)
            print(f"Parsed trip data: {trip_data is not None}")
        else:
            print("No JSON block found in response")
    except Exception as e:
        print(f"Error parsing JSON: {e}")
        trip_data = None

    with st.chat_message("assistant"):
        if trip_data:
            # st.success("✅ Trip plan detected and formatted!")
            display_trip_plan(trip_data)
            if st.button("💾 Save to Trips", key=f"save_{len(st.session_state.messages)}"):
                path = save_trip(trip_data)
                st.success(f"✅ Trip saved to `{path}`")
        else:
            # st.info("📝 Regular response (no trip plan detected)")
            st.markdown(assistant_text)
            
            # Debug: Show if we tried to parse but failed
            if "```json" in assistant_text.lower() or "trip_plan" in assistant_text.lower():
                st.warning("⚠️ Trip plan might be present but parsing failed. Check the response format.")

    st.session_state.messages.append({
    "role": "assistant",
    "content": assistant_text,
    "trip_data": trip_data
})

