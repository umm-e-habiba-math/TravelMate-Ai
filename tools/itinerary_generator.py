from typing import Any
import json

from crewai.tools import BaseTool
from pydantic import BaseModel, Field

SPLIT = {"Lodging": .40, "Food": .30, "Local transport": .18, "Entry and extras": .12}


def build_itinerary(destination: str, days: int, attractions: list, budget_pkr: float | None = None,
                    interests: str = "", hours_per_day: float = 8, relaxed_days: list | None = None) -> dict:
    if not destination.strip() or not 1 <= days <= 14 or not 2 <= hours_per_day <= 14:
        raise ValueError("Need a destination, 1-14 days and 2-14 hours per day.")
    if budget_pkr is not None and budget_pkr <= 0:
        raise ValueError("Budget must be positive.")
    queue = list(dict.fromkeys(a.strip() for a in attractions if a.strip()))
    plan = []
    for day in range(1, days + 1):
        limit = max(1, min(3, int(hours_per_day // 2.5)))
        if day in (relaxed_days or []):
            limit = max(1, limit - 1)
        # spread stops evenly so later days are not left empty
        take = min(limit, -(-len(queue) // (days - day + 1)))
        stops, queue = queue[:take], queue[take:]
        times = ["09:00", "12:30", "16:00"]
        plan.append({"day": day, "stops": [{"name": s, "start": times[i], "hours": 2.5}
                     for i, s in enumerate(stops)], "note": "" if stops else "Free time or departure."})
    budget = None
    if budget_pkr:
        budget = {k: round(budget_pkr * v) for k, v in SPLIT.items()}
    return {"destination": destination, "days": days, "interests": interests, "budget_pkr": budget_pkr,
            "budget_split_estimate": budget, "plan": plan, "not_scheduled": queue,
            "notes": "Times and costs are estimates. Confirm opening hours, fares and travel time."}


class ItineraryInput(BaseModel):
    destination: str
    days: int
    attractions: list[str] = Field(description="Real places found by search, ordered so nearby ones are together")
    budget_pkr: float | None = None
    interests: str = ""
    hours_per_day: float = 8
    relaxed_days: list[int] = []


class ItineraryGeneratorTool(BaseTool):
    name: str = "ItineraryGeneratorTool"
    description: str = "Create or update a day-wise itinerary with a budget estimate."
    args_schema: type[BaseModel] = ItineraryInput
    store: Any  # Any keeps the same dict; a dict annotation would copy it

    def _run(self, **kwargs) -> str:
        try:
            result = build_itinerary(**kwargs)
        except ValueError as e:
            return json.dumps({"error": str(e)})
        self.store["itinerary"] = result
        return json.dumps(result)
