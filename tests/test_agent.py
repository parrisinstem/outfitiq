"""Checks on the agent's tools, the plan rules and the loop. No real calls."""

import datetime as dt
from types import SimpleNamespace

import pytest
import requests

from outfitiq import agent_tools
from outfitiq.agent import OutOfSteps, describe_call, run_turn
from outfitiq.agent_tools import StylistTools
from outfitiq.config import MAX_STEPS
from outfitiq.wardrobe import Wardrobe, load_wardrobe
from outfitiq.weather import Weather

MONDAY = dt.date(2027, 1, 4)
TUESDAY = dt.date(2027, 1, 5)


def item(item_id, **details):
    base = {"id": item_id, "name": f"Name of {item_id}", "colour": "black", "occasions": ["work"], "seasons": ["all"]}
    return base | details


WARDROBE = Wardrobe(
    hijabs=[item("h1", texture="jersey")],
    tops=[item("t1", colour="navy"), item("t2")],
    trousers=[item("b1")],
    tracksuits=[item("g1", occasions=["gym"])],
    shoes=[item("s1", occasions=["work", "gym"])],
    coats=[item("c1", occasions=["work", "gym"])],
)


@pytest.fixture
def tools(tmp_path, monkeypatch):
    def week(city):
        return [
            Weather(
                place=city,
                date=MONDAY + dt.timedelta(days=n),
                feels_like_low=1,
                feels_like_high=25 if city == "Dubai" else 7,
                rain_chance=20,
            )
            for n in range(7)
        ]

    monkeypatch.setattr(agent_tools, "get_forecast", week)
    return StylistTools(WARDROBE, "London", tmp_path / "week_plan.json")


def day(date, *item_ids, occasion="work"):
    return {"date": str(date), "occasion": occasion, "item_ids": list(item_ids), "reason": "Smart."}


def work(date, top):
    return day(date, "h1", top, "b1", "s1", "c1")


def gym(date):
    return day(date, "h1", "g1", "s1", "c1", occasion="gym")


def save(tools, *days):
    tools.run("get_forecast", {})
    return tools.run("save_week_plan", {"days": list(days)})


def test_a_good_plan_is_saved(tools):
    answer, failed = save(tools, work(MONDAY, "t1"), work(TUESDAY, "t2"))
    assert not failed
    assert "Tuesday 05 January (work): Name of h1, Name of t2" in answer
    assert '"t2"' in tools.plan_file.read_text()


@pytest.mark.parametrize(
    ("days", "problem"),
    [
        ([work(MONDAY, "made-up")], "'made-up' is not one of the listed ids"),
        ([day(MONDAY, "t1", "b1", "s1", "c1")], "exactly one item from hijabs"),
        ([work(MONDAY, "t1"), work(TUESDAY, "t1")], "t1 was worn the day before"),
        ([work(MONDAY, "t1"), work(MONDAY, "t2")], "same occasion is planned twice"),
        ([work(dt.date(2027, 3, 1), "t1")], "no forecast for 2027-03-01"),
        ([day(MONDAY, "t1", occasion="brunch")], "isn't valid"),
        ([], "no outfits"),
    ],
)
def test_a_bad_plan_is_not_saved(tools, days, problem):
    answer, failed = save(tools, *days)
    assert failed
    assert problem in answer
    assert not tools.plan_file.exists()


def test_a_day_can_have_an_outfit_for_each_occasion(tools):
    answer, failed = save(tools, work(MONDAY, "t1"), gym(MONDAY), work(TUESDAY, "t2"))
    assert not failed
    assert "Monday 04 January (work)" in answer and "Monday 04 January (gym)" in answer


def test_a_repeat_is_caught_on_a_day_with_two_outfits(tools):
    answer, failed = save(tools, work(MONDAY, "t1"), gym(MONDAY), work(TUESDAY, "t1"))
    assert failed
    assert "Tuesday 05 January (work): t1 was worn the day before" in answer


def test_it_is_told_what_the_plan_leaves_out(tools):
    tools.run("get_forecast", {})
    for occasion in ("work", "gym"):
        tools.run("get_clothes_for_day", {"date": str(MONDAY), "occasion": occasion})
    answer, _ = tools.run("save_week_plan", {"days": [work(MONDAY, "t1")]})
    assert "not in the plan: Monday 04 January (gym)" in answer
    answer, _ = tools.run("save_week_plan", {"days": [work(MONDAY, "t1"), gym(MONDAY)]})
    assert "not in the plan" not in answer


def test_each_call_is_described_on_screen():
    assert describe_call("get_forecast", {}) == "get_forecast"
    clothes = {"date": "2027-01-04", "occasion": "gym"}
    assert describe_call("get_clothes_for_day", clothes) == "get_clothes_for_day: 2027-01-04, gym"
    assert describe_call("get_forecast", {"city": ""}) == "get_forecast"
    assert describe_call("save_week_plan", {"days": [1, 2]}) == "save_week_plan: 2 outfits"


def test_a_repeat_is_allowed_when_there_is_nothing_else(tools):
    _, failed = save(tools, gym(MONDAY), gym(TUESDAY))
    assert not failed


def test_clothes_need_a_forecast_first(tools):
    request = {"date": str(MONDAY), "occasion": "work"}
    assert tools.run("get_clothes_for_day", request) == ("Call get_forecast first", True)
    tools.run("get_forecast", {})
    answer, failed = tools.run("get_clothes_for_day", request)
    assert not failed
    assert "[t1]" in answer and "[g1]" not in answer


def test_a_day_away_uses_that_citys_weather(tools):
    request = {"date": str(MONDAY), "occasion": "work", "city": "Dubai"}
    tools.run("get_forecast", {})
    assert tools.run("get_clothes_for_day", request) == ("Call get_forecast for Dubai first", True)
    tools.run("get_forecast", {"city": "dubai "})  # the same place, typed differently
    tools.run("get_forecast", {"city": "Dubai"})
    assert len(tools.forecasts) == 2


def test_a_plan_is_checked_against_the_right_city(tools):
    tools.run("get_forecast", {"city": "Dubai"})
    no_coat = day(MONDAY, "h1", "t1", "b1", "s1")
    answer, failed = save(tools, no_coat)
    assert failed and "coats" in answer
    answer, failed = save(tools, no_coat | {"city": "Dubai"})
    assert not failed
    assert "(work, Dubai)" in answer


def test_it_says_when_a_day_has_no_outfit(tools):
    tools.run("get_forecast", {})
    answer, _ = tools.run("get_clothes_for_day", {"date": str(MONDAY), "occasion": "event"})
    assert "Nothing makes a full event outfit" in answer


def test_search(tools):
    answer, _ = tools.run("search_wardrobe", {"words": "Navy"})
    assert "[t1]" in answer and "[t2]" not in answer
    assert "Nothing matches" in tools.run("search_wardrobe", {"words": "tartan"})[0]


def test_tool_failures_are_reported_not_raised(tools, monkeypatch):
    def no_network(city):
        raise requests.ConnectionError("down")

    monkeypatch.setattr(agent_tools, "get_forecast", no_network)
    assert tools.run("get_forecast", {}) == ("The weather service can't be reached", True)
    assert tools.run("buy_shoes", {})[1]


def test_every_tool_is_described_strictly(tools):
    for tool in tools.definitions():
        assert tool["description"] and tool["strict"]
        assert tool["input_schema"]["additionalProperties"] is False


def test_the_real_wardrobe_has_unique_ids():
    all_ids = [i.id for i in load_wardrobe().all_items()]
    assert len(all_ids) == len(set(all_ids))


def text(words):
    return SimpleNamespace(type="text", text=words)


def call(call_id, name, **tool_input):
    return SimpleNamespace(type="tool_use", id=call_id, name=name, input=tool_input)


def reply(stop_reason, *content):
    return SimpleNamespace(stop_reason=stop_reason, content=list(content))


class FakeClaude:
    """Gives prepared replies in order, repeating the last, and keeps what it was sent."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.sent = []
        self.messages = self

    def create(self, **request):
        self.sent.append(list(request["messages"]))
        return self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]


def ask(client, tools, history):
    return run_turn(client, tools, history, "system", report=lambda line: None)


QUESTION = [{"role": "user", "content": "What should I wear?"}]


def test_results_go_back_together_with_failures_marked(tools):
    client = FakeClaude(
        reply("tool_use", call("a", "get_forecast"), call("b", "buy_shoes")),
        reply("end_turn", text("Wear the navy top.")),
    )
    answer, history = ask(client, tools, QUESTION)
    assert answer == "Wear the navy top."
    results = client.sent[1][-1]["content"]
    assert [(r["tool_use_id"], r["is_error"]) for r in results] == [("a", False), ("b", True)]
    assert len(history) == 4


def test_it_stops_at_the_step_limit(tools):
    client = FakeClaude(reply("tool_use", call("a", "get_forecast")))
    with pytest.raises(OutOfSteps):
        ask(client, tools, QUESTION)
    assert len(client.sent) == MAX_STEPS
    assert len(QUESTION) == 1


def test_a_cut_off_reply_runs_no_tools(tools):
    client = FakeClaude(reply("max_tokens", call("a", "save_week_plan", days=[])))
    with pytest.raises(RuntimeError, match="max_tokens"):
        ask(client, tools, QUESTION)
    assert not tools.forecasts
