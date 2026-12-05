#!/usr/bin/env python3

# venv creation:
# uv venv # create venv
# source .venc/bin/activate
# uv pip install pydantic mypy flake8
# -> easier to have mypy close to pydantic

from datetime import datetime

from pydantic import BaseModel, Field, ValidationError


class SpaceStation(BaseModel):
    # BaseModel provides __init__: it converts, validates and sets the fields
    # Use case for data comming from outside the app:
    #  - config file, JSON from API, CSV: raw values to convert and validate
    station_id: str = Field(min_length=3, max_length=10)
    name: str = Field(min_length=1, max_length=50)
    crew_size: int = Field(ge=1, le=20)
    power_level: float = Field(ge=0.0, le=100.0)
    oxygen_level: float = Field(ge=0.0, le=100.0)
    last_maintenance: datetime
    is_operational: bool = True
    notes: str | None = Field(default=None, max_length=200)


def display_station(station: SpaceStation) -> None:
    status = "Operational" if station.is_operational else "Non-operational"
    print(f"ID: {station.station_id}")
    print(f"Name: {station.name}")
    print(f"Crew: {station.crew_size} people")
    print(f"Power: {station.power_level}%")
    print(f"Oxygen: {station.oxygen_level}%")
    print(f"Last Maintenance: {station.last_maintenance}")
    print(f"Status: {status}")


def main() -> None:
    separator = "=" * 40

    print("Space Station Data Validation")
    print(separator)
    print("Valid station created:")
    try:
        ss0 = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=6,
            power_level=85.5,
            oxygen_level=92.3,
            # Pydantic converts this str at runtime but mypy raise an error
            # last_maintenance="2026-12-05"
            last_maintenance=datetime(2026, 12, 5)
        )
    except ValidationError as e:
        # ValidationError.json() to understand the structure
        print(f"{e.__class__.__name__}:  {e.json()}")
    else:
        display_station(ss0)

    print()
    print(separator)
    print("Expected validation error:")
    try:
        ss1 = SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=21,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime.fromisoformat("2026-12-05")
        )
    except ValidationError as e:
        for err in e.errors():
            print(err["msg"])
    else:
        display_station(ss1)


if __name__ == "__main__":
    main()
