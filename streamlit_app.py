# streamlit_app.py
import streamlit as st
import json
from plan_parser import extract_json_block, safe_load_json

st.set_page_config(page_title="AI Trip Planner", page_icon="🗺️", layout="wide")

st.title("AI Trip Planner — Streamlit Viewer")

col1, col2 = st.columns([2,1])

with col1:
    st.subheader("Load latest plan from file")
    if st.button("Reload latest_plan.json"):
        st.experimental_rerun()

    try:
        with open("latest_plan.json", "r", encoding="utf-8") as f:
            data = json.load(f)
        st.success("Loaded latest_plan.json")
    except FileNotFoundError:
        data = None
        st.warning("No latest_plan.json found. Ask your CLI to produce a plan, or paste model output below.")
    except Exception as e:
        data = None
        st.error(f"Failed to load latest_plan.json: {e}")

    st.markdown("---")
    st.subheader("Or paste model output (with or without ```json ... ``` block)")
    pasted = st.text_area("Paste model response here", height=250)
    if st.button("Parse pasted output"):
        if not pasted.strip():
            st.warning("Paste some model output first.")
        else:
            raw = extract_json_block(pasted)
            if not raw:
                st.error("No JSON block found in the pasted text.")
            else:
                parsed = safe_load_json(raw)
                if parsed:
                    data = parsed
                    st.success("Parsed JSON from pasted output.")
                else:
                    st.error("Could not parse JSON from pasted block. Check formatting.")

with col2:
    st.subheader("Raw files")
    try:
        with open("latest_plan.json", "r", encoding="utf-8") as f:
            st.download_button("Download latest_plan.json", f.read(), file_name="latest_plan.json")
    except FileNotFoundError:
        st.info("No saved plan yet.")

st.markdown("---")

def render_plan(data):
    if not data:
        st.info("No plan to render.")
        return
    trip_plan = data.get("trip_plan", {})
    title = trip_plan.get("title", "Untitled Plan")
    st.markdown(f"<h1 style='font-size:42px;color:#1E88E5'>{title}</h1>", unsafe_allow_html=True)
    if "description" in trip_plan:
        st.markdown(f"<p style='font-size:18px;color:#555'>{trip_plan['description']}</p>", unsafe_allow_html=True)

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
        else:
            for activity in activities:
                with st.container():
                    st.markdown("<div style='border:1px solid #ddd; border-radius:12px; padding:16px; margin-bottom:10px; background-color:#f9f9f9;'>", unsafe_allow_html=True)
                    time = activity.get("time", "")
                    place = activity.get("place") or activity.get("restaurant") or "Activity"
                    st.markdown(f"**{time} — {place}**")
                    if "location" in activity:
                        st.markdown(f"📍 **Location:** {activity['location']}")
                    if "cuisine" in activity:
                        st.markdown(f"🍽️ **Cuisine:** {activity['cuisine']}")
                    if "description" in activity:
                        st.markdown(f"📝 {activity['description']}")
                    if "tips" in activity:
                        st.markdown(f"💡 *{activity['tips']}*")
                    st.markdown("</div>", unsafe_allow_html=True)

    if "recommendations" in data:
        st.subheader("💡 Recommendations")
        for rec in data["recommendations"]:
            st.markdown(f"- {rec}")
    if "notes" in data:
        st.subheader("📝 Notes")
        st.markdown(data["notes"])


render_plan(data)
