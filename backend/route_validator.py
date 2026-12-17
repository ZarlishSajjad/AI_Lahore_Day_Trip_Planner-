
import json
import os
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

with open(os.path.join(BASE_DIR, "data", "venues.json"), encoding="utf-8") as f:
    venues = json.load(f)

with open(os.path.join(BASE_DIR, "data", "travel_matrix.json"), encoding="utf-8") as f:
    travel_data = json.load(f)["travel_data"]


def validate_route(route_ids, budget, available_hours, preference="any",
                   start_time="09:00"):

    reasons = []
    details = []
    total_cost = 0
    travel_minutes = 0
    visit_minutes = 0

    if len(route_ids) not in (2, 3):
        return {"valid": False, "reasons": ["Route must have 2 or 3 stops."]}

    if len(set(route_ids)) != len(route_ids):
        return {"valid": False, "reasons": ["Duplicate venues are not allowed."]}

    venue_map = {v["id"]: v for v in venues}

    try:
        route = [venue_map[int(i)] for i in route_ids]
        current_minutes = (
            datetime.strptime(start_time, "%H:%M").hour * 60
            + datetime.strptime(start_time, "%H:%M").minute
        )
        available_minutes = int(available_hours * 60)
    except (ValueError, KeyError, TypeError):
        return {"valid": False, "reasons": ["Invalid route ID, time, or input."]}

    preference = preference.lower()

    if preference not in ("indoor", "outdoor", "any"):
        return {"valid": False, "reasons": ["Invalid venue preference."]}

    for index, venue in enumerate(route):

        if preference != "any" and venue["type"] != preference:
            reasons.append(f"{venue['name']} does not match your preference.")

        if index > 0:
            previous_id = route[index - 1]["id"]
            travel = next(
                (t for t in travel_data
                 if {t["from"], t["to"]} == {previous_id, venue["id"]}),
                None
            )

            if travel is None:
                reasons.append(f"Travel data missing for {venue['name']}.")
                continue

            travel_minutes += travel["minutes"]
            total_cost += travel["cost_per_person"]
            current_minutes += travel["minutes"]

        arrival = current_minutes
        opening, closing = venue["opening_hours"].split(" to ")
        open_minutes = int(opening[:2]) * 60 + int(opening[3:])
        close_minutes = int(closing[:2]) * 60 + int(closing[3:])

        if arrival < open_minutes or arrival + venue["visit_duration"] > close_minutes:
            reasons.append(f"{venue['name']} is not open for the planned visit.")

        current_minutes += venue["visit_duration"]
        visit_minutes += venue["visit_duration"]
        total_cost += venue["entry_fee"]

        details.append({
            "venue": venue["name"],
            "arrival_minutes": arrival,
            "visit_duration": venue["visit_duration"]
        })

    total_minutes = travel_minutes + visit_minutes

    if total_minutes > available_minutes:
        reasons.append("Route exceeds available time.")

    if total_cost > budget:
        reasons.append("Route exceeds budget.")

    return {
        "valid": len(reasons) == 0,
        "stops": [v["name"] for v in route],
        "total_cost_per_person": total_cost,
        "travel_minutes": travel_minutes,
        "visit_minutes": visit_minutes,
        "total_minutes": total_minutes,
        "available_minutes": available_minutes,
        "details": details,
        "reasons": reasons
    }
