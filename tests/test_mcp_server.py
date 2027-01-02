"""Checks on the MCP server, through a real MCP client in memory. No real calls."""

import asyncio
import datetime as dt

import pytest
from mcp import Client, MCPError

from outfitiq import agent_tools, mcp_server
from outfitiq.wardrobe import Wardrobe
from outfitiq.weather import Weather

MONDAY = dt.date(2027, 1, 4)


def item(item_id, **details):
    base = {"id": item_id, "name": f"Name of {item_id}", "colour": "black", "occasions": ["work"], "seasons": ["all"]}
    return base | details


WARDROBE = Wardrobe(
    hijabs=[item("h1", texture="jersey")],
    tops=[item("t1", colour="navy"), item("t-gym", occasions=["gym"])],
    trousers=[item("b1")],
    shoes=[item("s1")],
)


@pytest.fixture(autouse=True)
def stand_ins(monkeypatch):
    def forecast(city):
        return [Weather(place=city, date=MONDAY, feels_like_low=1, feels_like_high=7, rain_chance=20)]

    monkeypatch.setattr(agent_tools, "get_forecast", forecast)
    monkeypatch.setattr(mcp_server, "load_wardrobe", lambda: WARDROBE)
    monkeypatch.setenv("OUTFITIQ_CITY", "London")


def ask(action):
    """Connect a client to the server, do one thing, and return the answer."""

    async def connect():
        async with Client(mcp_server.mcp) as client:
            return await action(client)

    return asyncio.run(connect())


def call(name, **arguments):
    result = ask(lambda client: client.call_tool(name, arguments))
    return result.content[0].text, bool(result.is_error)


def test_it_offers_only_tools_that_change_nothing():
    tools = ask(lambda client: client.list_tools()).tools
    assert {tool.name for tool in tools} == {"search_wardrobe", "get_forecast", "get_clothes_for_day"}
    assert all(tool.annotations.read_only_hint and tool.description for tool in tools)


def test_search():
    answer, failed = call("search_wardrobe", words="navy")
    assert not failed
    assert "[t1]" in answer and "[b1]" not in answer


def test_clothes_for_a_day_get_their_own_forecast():
    answer, failed = call("get_clothes_for_day", date=str(MONDAY), occasion="work")
    assert not failed
    assert "London, Monday 04 January" in answer
    assert "[t1]" in answer and "[t-gym]" not in answer


def test_a_day_away_from_home():
    answer, failed = call("get_clothes_for_day", date=str(MONDAY), occasion="work", city="Leeds")
    assert not failed
    assert "Leeds, Monday 04 January" in answer and "London" not in answer


@pytest.mark.parametrize(
    ("arguments", "problem"),
    [
        ({"date": "2027-03-01", "occasion": "work"}, "no forecast for 2027-03-01"),
        ({"date": str(MONDAY), "occasion": "brunch"}, "occasion"),
    ],
)
def test_the_model_is_told_what_went_wrong(arguments, problem):
    answer, failed = call("get_clothes_for_day", **arguments)
    assert failed
    assert problem in answer


def test_a_missing_city_only_stops_the_weather_tools(monkeypatch):
    monkeypatch.delenv("OUTFITIQ_CITY")
    assert call("search_wardrobe", words="navy")[1] is False
    answer, failed = call("get_forecast")
    assert failed and "OUTFITIQ_CITY" in answer
    assert call("get_forecast", city="Leeds")[1] is False


def test_resources():
    def read(uri):
        return ask(lambda client: client.read_resource(uri)).contents[0].text

    assert "hijabs: 1" in read("wardrobe://summary")
    assert "[h1]" in read("wardrobe://sections/hijabs")


def test_a_missing_section_is_an_error_not_an_empty_answer():
    async def read_missing(client):
        with pytest.raises(MCPError, match="No section called"):
            await client.read_resource("wardrobe://sections/capes")

    ask(read_missing)


def test_the_prompt_fills_in_what_the_person_chose():
    result = ask(lambda client: client.get_prompt("dress_me", {"occasion": "dinner"}))
    text = result.messages[0].content.text
    assert "for today" in text and "dinner" in text
