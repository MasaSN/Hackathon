# plan_parser.py
import json
import re
import sys
from typing import Optional, Dict, Any


JSON_BLOCK_RE = re.compile(r"```(?:json)?\s*(.*?)\s*```", re.DOTALL | re.IGNORECASE)


def extract_json_block(text: str) -> Optional[str]:
    text = text.strip()
    m = JSON_BLOCK_RE.search(text)
    if m:
        return m.group(1).strip()
    # fallback: try to find first "{" ... "}" balanced
    start = text.find("{")
    if start == -1:
        return None
    # naive: take substring from first { to last }
    end = text.rfind("}")
    if end == -1:
        return None
    return text[start:end+1].strip()


def safe_load_json(json_text: str) -> Optional[Dict[str, Any]]:
    try:
        return json.loads(json_text)
    except json.JSONDecodeError:
        # try mild cleanup: remove trailing commas
        cleaned = re.sub(r",\s*([}\]])", r"\1", json_text)
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            return None


def save_json_file(data: Dict[str, Any], path: str = "latest_plan.json") -> None:
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def remove_non_ascii(text: str) -> str:
    return text.encode("ascii", "ignore").decode("ascii")


def safe_print(text: str) -> None:
    """
    Try to print Unicode (emoji) normally. If the terminal can't handle it,
    fall back to ASCII (drop non-ascii characters).
    """
    try:
        print(text)
    except UnicodeEncodeError:
        print(remove_non_ascii(text))


def render_console_from_model_text(model_text: str, return_data: bool = False) -> Optional[Dict[str, Any]]:
    """
    Extract the JSON, parse, print a compact human-readable summary
    to the console (without using Streamlit).
    """
    raw = extract_json_block(model_text)
    if not raw:
        safe_print("❌ No JSON block found in the model response.")
        return None if return_data else None

    data = safe_load_json(raw)
    if not data:
        safe_print("❌ Failed to parse model JSON. Saving raw for inspection to 'latest_plan_raw.txt'.")
        with open("latest_plan_raw.txt", "w", encoding="utf-8") as f:
            f.write(raw)
        return None if return_data else None

    # Save the parsed plan for Streamlit to read
    try:
        save_json_file(data, path="latest_plan.json")
    except Exception as e:
        safe_print(f"⚠️ Could not save latest_plan.json: {e}")
    
    if return_data:
        return data

    # Pretty console summary
    trip_plan = data.get("trip_plan", {})
    title = trip_plan.get("title", "Untitled Plan")
    description = trip_plan.get("description", "")
    safe_print(f"\n=== Trip Plan: {title} ===")
    if description:
        safe_print(description)
    safe_print("")

    days = trip_plan.get("days", [])
    if not days:
        safe_print("No day-by-day plan available.")
        return

    for d in days:
        day_label = d.get("day", "N/A")
        theme = d.get("theme", "")
        safe_print(f"\n--- Day {day_label}: {theme} ---")
        activities = d.get("activities", [])
        if not activities:
            safe_print("  (no activities)")
            continue
        for act in activities:
            time = act.get("time", "")
            place = act.get("place") or act.get("restaurant") or act.get("name") or "Activity"
            line = f"  {time} — {place}"
            safe_print(line)
            if "location" in act:
                safe_print(f"     Location: {act['location']}")
            if "cuisine" in act:
                safe_print(f"     Cuisine: {act['cuisine']}")
            if "description" in act:
                safe_print(f"     Desc: {act['description']}")
            if "tips" in act:
                safe_print(f"     Tips: {act['tips']}")

    # optional: recommendations / notes
    if "recommendations" in data:
        safe_print("\nRecommendations:")
        for r in data["recommendations"]:
            safe_print(f"- {r}")
    if "notes" in data:
        safe_print("\nNotes:")
        safe_print(str(data["notes"]))
    
    return None

