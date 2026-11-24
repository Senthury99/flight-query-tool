
"""Reading CSV files into flight records and error messages."""

import csv
from pathlib import Path

from validator import validate_row, to_record


ERROR_MESSAGES = {
    "WRONG_FIELD_COUNT": "Expected exactly 6 fields",
    "MISSING_FIELD": "A field is empty",
    "INVALID_FLIGHT_ID": "Invalid flight ID",
    "INVALID_ORIGIN": "Invalid origin airport",
    "INVALID_DESTINATION": "Invalid destination airport",
    "SAME_ORIGIN_DESTINATION": "Origin and destination are the same",
    "INVALID_DEPARTURE": "Invalid departure date and time",
    "INVALID_ARRIVAL": "Invalid arrival date and time",
    "ARRIVAL_NOT_AFTER_DEPARTURE": "Arrival is not after departure",
    "INVALID_PRICE": "Invalid price",
    "NON_POSITIVE_PRICE": "Price must be positive",
    "DUPLICATE_FLIGHT": "Duplicate flight",
}


def parse_files(paths: list[str], airports: set[str]) -> tuple[list[dict], list[str]]:
    """Process CSV files and return valid records and errors."""

    records = []
    errors = []
    seen_flights = set()

    for path in paths:
        filename = Path(path).name

        with open(path, "r", encoding="utf-8-sig", newline="") as file:
            reader = csv.reader(file)

            for row in reader:
                line_number = reader.line_num

                if not row:
                    continue

                if row[0].strip() == "flight_id":
                    continue

                if row[0].strip().startswith("#"):
                    continue

                error_code = validate_row(row, airports)

                if error_code is not None:
                    message = ERROR_MESSAGES.get(error_code, "Invalid row")
                    errors.append(
                        f"{filename}:{line_number}: {error_code} | {message}"
                    )
                    continue

                record = to_record(row)
                duplicate_key = (
                    record["flight_id"],
                    record["departure_datetime"],
                )

                if duplicate_key in seen_flights:
                    errors.append(
                        f"{filename}:{line_number}: DUPLICATE_FLIGHT | "
                        f"{ERROR_MESSAGES['DUPLICATE_FLIGHT']}"
                    )
                    continue

                seen_flights.add(duplicate_key)
                records.append(record)

    return records, errors
