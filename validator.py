
"""Row validation: airport list loading, single-row checks, record building."""

import math
import re
from datetime import datetime


def load_airports(path: str) -> set[str]:
    """Read an airport list file and return the set of codes."""
    airports = set()

    with open(path, "r", encoding="utf-8") as file:
        for line in file:
            code = line.strip()

            if code and not code.startswith("#"):
                airports.add(code)

    return airports


def validate_row(fields: list[str], airports: set[str]) -> str | None:
    """Validate one CSV row and return the first error code."""

    # 1. WRONG_FIELD_COUNT
    if len(fields) != 6:
        return "WRONG_FIELD_COUNT"

    # 2. MISSING_FIELD
    fields = [field.strip() for field in fields]

    if any(field == "" for field in fields):
        return "MISSING_FIELD"

    flight_id, origin, destination, departure, arrival, price_text = fields

    # 3. INVALID_FLIGHT_ID
    if re.fullmatch(r"[A-Za-z0-9]{2,8}", flight_id) is None:
        return "INVALID_FLIGHT_ID"

    # 4. INVALID_ORIGIN
    if re.fullmatch(r"[A-Z]{3}", origin) is None or origin not in airports:
        return "INVALID_ORIGIN"

    # 5. INVALID_DESTINATION
    if re.fullmatch(r"[A-Z]{3}", destination) is None or destination not in airports:
        return "INVALID_DESTINATION"

    # 6. SAME_ORIGIN_DESTINATION
    if origin == destination:
        return "SAME_ORIGIN_DESTINATION"

    # 7. INVALID_DEPARTURE
    try:
        departure_dt = datetime.strptime(departure, "%Y-%m-%d %H:%M")

        if departure_dt.strftime("%Y-%m-%d %H:%M") != departure:
            return "INVALID_DEPARTURE"
    except ValueError:
        return "INVALID_DEPARTURE"

    # 8. INVALID_ARRIVAL
    try:
        arrival_dt = datetime.strptime(arrival, "%Y-%m-%d %H:%M")

        if arrival_dt.strftime("%Y-%m-%d %H:%M") != arrival:
            return "INVALID_ARRIVAL"
    except ValueError:
        return "INVALID_ARRIVAL"

    # 9. ARRIVAL_NOT_AFTER_DEPARTURE
    if arrival_dt <= departure_dt:
        return "ARRIVAL_NOT_AFTER_DEPARTURE"

    # 10. INVALID_PRICE
    try:
        price = float(price_text)
    except ValueError:
        return "INVALID_PRICE"

    if not math.isfinite(price):
        return "INVALID_PRICE"

    # 11. NON_POSITIVE_PRICE
    if price <= 0:
        return "NON_POSITIVE_PRICE"

    return None


def to_record(fields: list[str]) -> dict:
    """Turn a valid row into a flight record dictionary."""
    return {
        "flight_id": fields[0].strip(),
        "origin": fields[1].strip(),
        "destination": fields[2].strip(),
        "departure_datetime": fields[3].strip(),
        "arrival_datetime": fields[4].strip(),
        "price": float(fields[5].strip()),
    }
