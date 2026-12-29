import json

import pytest

from tools.itinerary_generator import ItineraryGeneratorTool, build_itinerary


def test_spread_and_budget():
    out = build_itinerary("Islamabad", 3, list("ABCDEF"), 25000)
    assert [len(d["stops"]) for d in out["plan"]] == [2, 2, 2]
    assert sum(out["budget_split_estimate"].values()) == 25000


def test_relaxed_day_and_invalid():
    out = build_itinerary("Murree", 2, list("ABCDEF"), relaxed_days=[2])
    assert len(out["plan"][1]["stops"]) == 2
    with pytest.raises(ValueError):
        build_itinerary("Murree", 0, [])


def test_tool_run():
    store = {}
    out = json.loads(ItineraryGeneratorTool(store=store).run(destination="Multan", days=1, attractions=["Fort"]))
    assert out == store["itinerary"]
