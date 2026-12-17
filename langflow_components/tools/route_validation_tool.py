
import json
from datetime import datetime

from langflow.custom import Component
from langflow.io import MessageTextInput, Output
from langflow.schema import Data


class LahoreRouteValidatorTool(Component):

    display_name = "Lahore Route Validator"
    description = "Validates Lahore trip routes against time, budget, opening hours and venue preferences."
    icon = "map"
    name = "LahoreRouteValidatorTool"

    inputs = [
        MessageTextInput(
            name="route_request",
            display_name="Route Request JSON",
            info='JSON with route_ids, budget, available_hours, preference and optional start_time.',
            tool_mode=True
        )
    ]

    outputs = [
        Output(
            name="result",
            display_name="Validation Result",
            method="validate_route"
        )
    ]

    def validate_route(self) -> Data:

        venues = [
            {"id": 1, "name": "Lahore Museum", "hours": "09:00 to 16:00", "fee": 200, "duration": 60, "type": "indoor"},
            {"id": 2, "name": "Lahore Fort", "hours": "09:00 to 17:00", "fee": 300, "duration": 60, "type": "outdoor"},
            {"id": 3, "name": "Badshahi Mosque", "hours": "08:00 to 20:00", "fee": 0, "duration": 40, "type": "indoor"},
            {"id": 4, "name": "Shalimar Gardens", "hours": "08:00 to 17:00", "fee": 100, "duration": 45, "type": "outdoor"},
            {"id": 5, "name": "Minar e Pakistan", "hours": "07:00 to 19:00", "fee": 50, "duration": 30, "type": "outdoor"},
            {"id": 6, "name": "Lahore Zoo", "hours": "09:00 to 17:00", "fee": 100, "duration": 120, "type": "outdoor"}
        ]

        travel = {
            (1, 2): (15, 250), (1, 3): (12, 200),
            (1, 4): (30, 400), (1, 5): (12, 200),
            (1, 6): (20, 300), (2, 3): (5, 100),
            (2, 4): (35, 450), (2, 5): (10, 150),
            (2, 6): (25, 350), (3, 4): (30, 400),
            (3, 5): (8, 150), (3, 6): (20, 300),
            (4, 5): (35, 450), (4, 6): (45, 550),
            (5, 6): (20, 300)
        }

        try:
            raw = self.route_request
            if hasattr(raw, "text"):
                raw = raw.text

            req = json.loads(str(raw))

            route_ids = [int(i) for i in req["route_ids"]]
            budget = float(req["budget"])
            available_minutes = float(req["available_hours"]) * 60
            preference = req.get("preference", "any").lower()
            start_time = req.get("start_time", "09:00")

            if len(route_ids) not in (2, 3):
                raise ValueError("Route must contain 2 or 3 stops.")

            if len(set(route_ids)) != len(route_ids):
                raise ValueError("Duplicate venues are not allowed.")

            venue_map = {v["id"]: v for v in venues}

            if any(i not in venue_map for i in route_ids):
                raise ValueError("Unknown venue ID.")

            if preference not in ("indoor", "outdoor", "any"):
                raise ValueError("Invalid venue preference.")

            current = (
                datetime.strptime(start_time, "%H:%M").hour * 60
                + datetime.strptime(start_time, "%H:%M").minute
            )

            total_cost = 0
            travel_minutes = 0
            visit_minutes = 0
            schedule = []
            reasons = []

            for index, venue_id in enumerate(route_ids):
                venue = venue_map[venue_id]

                if preference != "any" and venue["type"] != preference:
                    reasons.append(
                        f"{venue['name']} does not match preference."
                    )

                if index > 0:
                    previous_id = route_ids[index - 1]
                    key = tuple(sorted((previous_id, venue_id)))

                    if key not in travel:
                        reasons.append("Travel data missing.")
                        continue

                    minutes, cost = travel[key]
                    current += minutes
                    travel_minutes += minutes
                    total_cost += cost

                opening, closing = venue["hours"].split(" to ")

                open_min = (
                    int(opening[:2]) * 60 + int(opening[3:])
                )
                close_min = (
                    int(closing[:2]) * 60 + int(closing[3:])
                )

                arrival = current
                departure = current + venue["duration"]

                if arrival < open_min or departure > close_min:
                    reasons.append(
                        f"{venue['name']} is outside opening hours."
                    )

                schedule.append({
                    "venue": venue["name"],
                    "arrival": f"{arrival // 60:02d}:{arrival % 60:02d}",
                    "departure": f"{departure // 60:02d}:{departure % 60:02d}"
                })

                current = departure
                visit_minutes += venue["duration"]
                total_cost += venue["fee"]

            total_minutes = travel_minutes + visit_minutes

            if total_minutes > available_minutes:
                reasons.append("Route exceeds available time.")

            if total_cost > budget:
                reasons.append("Route exceeds budget.")

            result = {
                "valid": len(reasons) == 0,
                "stops": [venue_map[i]["name"] for i in route_ids],
                "total_cost_per_person": total_cost,
                "travel_minutes": travel_minutes,
                "visit_minutes": visit_minutes,
                "total_minutes": total_minutes,
                "schedule": schedule,
                "reasons": reasons,
                "note": "Travel and fee values are demo estimates."
            }

            return Data(value=result)

        except Exception as error:
            return Data(value={
                "valid": False,
                "error": str(error)
            })
