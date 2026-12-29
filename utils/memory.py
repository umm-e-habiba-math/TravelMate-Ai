import json

TRIP_KEYS = ("destination", "days", "budget_pkr", "interests", "plan")


def update_trip(trip: dict, store: dict) -> dict:
    itinerary = store.get("itinerary")
    return {k: itinerary[k] for k in TRIP_KEYS} if itinerary else trip


def build_context(history: list, trip: dict) -> str:
    recent = [{"role": m["role"], "content": m["content"][:1500]} for m in history[-8:]]
    return json.dumps({"current_trip": trip, "recent_messages": recent}, ensure_ascii=False)
