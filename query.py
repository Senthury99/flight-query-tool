
"""Running queries against the flight database."""

import math
from datetime import datetime


VALID_FIELDS = {
    "origin",
    "destination",
    "flight_id",
    "price",
    "departure_datetime",
    "arrival_datetime",
}

ALLOWED_QUERY_KEYS = VALID_FIELDS | {
    "min_price",
    "sort_by",
    "order",
    "limit",
}


def valid_datetime(value):
    if not isinstance(value, str):
        return False

    try:
        parsed = datetime.strptime(value, "%Y-%m-%d %H:%M")
        return parsed.strftime("%Y-%m-%d %H:%M") == value
    except ValueError:
        return False


def valid_query(query):
    if not isinstance(query, dict):
        return False

    if not set(query).issubset(ALLOWED_QUERY_KEYS):
        return False

    for key in ("origin", "destination", "flight_id"):
        if key in query:
            if not isinstance(query[key], str) or not query[key].strip():
                return False

    for key in ("departure_datetime", "arrival_datetime"):
        if key in query and not valid_datetime(query[key]):
            return False

    if "price" in query:
        value = query["price"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        if not math.isfinite(value) or value <= 0:
            return False

    if "min_price" in query:
        value = query["min_price"]
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return False
        if not math.isfinite(value) or value < 0:
            return False

    if "sort_by" in query:
        if not isinstance(query["sort_by"], str):
            return False
        if query["sort_by"] not in VALID_FIELDS:
            return False

    if "order" in query:
        if query["order"] not in ("asc", "desc"):
            return False
        if "sort_by" not in query:
            return False

    if "limit" in query:
        value = query["limit"]
        if isinstance(value, bool) or not isinstance(value, int) or value < 0:
            return False

    return True


def run_query(db: list[dict], query: dict) -> dict:
    """Return one response entry for one query object."""

    if not valid_query(query):
        return {
            "query": query,
            "error": "INVALID_QUERY",
            "matches": [],
        }

    matches = []

    for flight in db:

        # Exact text filters.
        matched = True

        for key in ("origin", "destination", "flight_id"):
            if key in query and flight.get(key) != query[key]:
                matched = False
                break

        if not matched:
            continue

        # Departure must be at or after the requested datetime.
        if "departure_datetime" in query:
            if flight["departure_datetime"] < query["departure_datetime"]:
                continue

        # Arrival must be at or before the requested datetime.
        if "arrival_datetime" in query:
            if flight["arrival_datetime"] > query["arrival_datetime"]:
                continue

        # Minimum price.
        if "min_price" in query:
            if flight["price"] < query["min_price"]:
                continue

        # Maximum price.
        if "price" in query:
            if flight["price"] > query["price"]:
                continue

        matches.append(flight)

    # Sort matching flights.
    if "sort_by" in query:
        field = query["sort_by"]
        reverse = query.get("order", "asc") == "desc"

        matches.sort(
            key=lambda flight: flight[field],
            reverse=reverse,
        )

    # Limit the number of results.
    if "limit" in query:
        matches = matches[:query["limit"]]

    return {
        "query": query,
        "matches": matches,
    }


def run_queries(db: list[dict], queries: dict | list) -> list[dict]:
    """Accept one query object or a list of them; always return a list."""

    if isinstance(queries, dict):
        queries = [queries]

    if not isinstance(queries, list):
        return [run_query(db, queries)]

    return [run_query(db, query) for query in queries]
