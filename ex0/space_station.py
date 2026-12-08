#! /usr/bin/env python3

from datetime import datetime, timezone
from typing import Annotated

from pydantic import ConfigDict, Field, PastDatetime, ValidationError
from pydantic.dataclasses import dataclass


@dataclass(config=ConfigDict(strict=True, frozen=True, extra="forbid"))
class SpaceStation:
    station_id: Annotated[str, Field(min_length=3, max_length=10)]
    name: Annotated[str, Field(min_length=1, max_length=50)]
    crew_size: Annotated[int, Field(ge=1, le=20)]
    power_level: Annotated[float, Field(ge=0, le=100)]
    oxygen_level: Annotated[float, Field(ge=0, le=100)]
    last_maintenance: PastDatetime
    is_operational: bool = True
    notes: Annotated[str | None, Field(le=200)] = None

    def info(self) -> str:
        return f"""
ID: {self.station_id}
Name: {self.name}
Crew: {self.crew_size} people
Power: {self.power_level}%
Oxygen: {self.oxygen_level}%
Status: {"Operational" if self.is_operational else "Offline"}"""


def main() -> None:
    print("Space Station Data Validation")
    print("-" * 40)
    station = SpaceStation(
        station_id="ISS001",
        name="International Space Station",
        crew_size=6,
        power_level=85.5,
        oxygen_level=92.3,
        last_maintenance=datetime.now(tz=timezone.utc),
    )
    print("Valid station created:")
    print(station.info())
    print()
    print("-" * 40)
    print("Expected validation error:")
    try:
        SpaceStation(
            station_id="ISS001",
            name="International Space Station",
            crew_size=21,
            power_level=85.5,
            oxygen_level=92.3,
            last_maintenance=datetime.now(tz=timezone.utc),
        )
    except ValidationError as error:
        print("Expected validation error:")
        print(error.errors()[0]["msg"])


if __name__ == "__main__":
    main()
