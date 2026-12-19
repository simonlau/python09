#! /usr/bin/env python3


from collections.abc import Callable
from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from pydantic import (
    ConfigDict,
    Field,
    NonNegativeInt,
    PositiveInt,
    ValidationError,
    model_validator,
)
from pydantic.dataclasses import dataclass


class Rank(Enum):
    cadet = 1
    officer = 2
    lieutenant = 3
    captain = 4
    commander = 5


@dataclass(config=ConfigDict(strict=True, frozen=True, extra="forbid"))
class CrewMember:
    member_id: Annotated[str, Field(min_length=3, max_length=10)]
    name: Annotated[str, Field(min_length=2, max_length=50)]
    rank: Rank
    age: Annotated[int, Field(ge=18, le=80)]
    specialization: Annotated[str, Field(min_length=3, max_length=30)]
    years_experience: Annotated[NonNegativeInt, Field(le=50)]
    is_active: bool = True

    def __str__(self) -> str:
        return f"{self.name} ({self.rank.name}) - {self.specialization}"


@dataclass(config=ConfigDict(strict=True, frozen=True, extra="forbid"))
class SpaceMission:
    mission_id: Annotated[str, Field(min_length=5, max_length=15)]
    mission_name: Annotated[str, Field(min_length=3, max_length=100)]
    destination: Annotated[str, Field(min_length=3, max_length=50)]
    launch_date: datetime
    duration_days: Annotated[PositiveInt, Field(le=10 * 365)]
    crew: list[CrewMember]
    budget_millions: Annotated[float, Field(ge=1, le=10_000)]
    mission_status: str = "planned"

    @model_validator(mode="after")
    def check(self) -> "SpaceMission":

        for check in CHECKS:
            check_func, msg = check
            if not check_func(self):
                raise ValueError(msg)
        return self

    def info(self) -> str:
        crew_members = "\n".join(f"- {c}" for c in self.crew)
        return f"""
Mission: {self.mission_name}
ID: {self.mission_id}
Destination: {self.destination}
Duration: {self.duration_days} days
Budget: ${self.budget_millions}M
Crew size: {len(self.crew)}
Crew members:
{crew_members}
"""


def check_mission_id(sm: SpaceMission) -> bool:
    return sm.mission_id.startswith("M")


LEADER_RANKS = frozenset({Rank.captain, Rank.commander})


def check_leader(sm: SpaceMission) -> bool:
    return any(c.rank in LEADER_RANKS for c in sm.crew)


def check_long_mission(sm: SpaceMission) -> bool:
    one_year = 365
    if sm.duration_days <= one_year:
        return True
    num_crew = len(sm.crew)
    if num_crew == 0:
        return False
    experienced_years = 5
    experienced_num = sum(
        c.years_experience >= experienced_years for c in sm.crew
    )
    limit = 50 / 100
    return experienced_num / num_crew >= limit


def check_active_crew(sm: SpaceMission) -> bool:
    return all(c.is_active for c in sm.crew)


CHECKS: list[tuple[Callable[[SpaceMission], bool], str]] = [
    (
        check_mission_id,
        "Mission ID must start with 'M'",
    ),
    (
        check_leader,
        "Must have at least one Commander or Captain",
    ),
    (
        check_long_mission,
        "Long missions need 50% experienced crew (5+ years)",
    ),
    (
        check_active_crew,
        "All crew members must be active",
    ),
]


def main() -> None:
    print("Space Mission Crew Validation")
    print("-" * 40)
    print("Valid mission created:")
    mission = SpaceMission(
        mission_id="M2024_MARS",
        mission_name="Mars Colony Establishment",
        destination="Mars",
        duration_days=900,
        budget_millions=2500.0,
        crew=[
            CrewMember(
                member_id="scx",
                name="Sarah Connor",
                rank=Rank.commander,
                age=18,
                specialization="Mission Command",
                years_experience=10,
            ),
            CrewMember(
                member_id="jsx",
                name="John Smith",
                rank=Rank.lieutenant,
                age=18,
                specialization="Navigation",
                years_experience=10,
            ),
            CrewMember(
                member_id="ajx",
                name="Alice Johnson",
                rank=Rank.officer,
                age=18,
                specialization="Engineering",
                years_experience=10,
            ),
        ],
        launch_date=datetime.now(tz=timezone.utc),
    )
    print(mission.info())
    print()
    print("-" * 40)
    try:
        SpaceMission(
            mission_id="M2024_MARS",
            mission_name="Mars Colony Establishment",
            destination="Mars",
            duration_days=900,
            budget_millions=2500.0,
            crew=[
                CrewMember(
                    member_id="scx",
                    name="Sarah Connor",
                    rank=Rank.cadet,
                    age=18,
                    specialization="Mission Command",
                    years_experience=10,
                ),
                CrewMember(
                    member_id="jsx",
                    name="John Smith",
                    rank=Rank.lieutenant,
                    age=18,
                    specialization="Navigation",
                    years_experience=10,
                ),
                CrewMember(
                    member_id="ajx",
                    name="Alice Johnson",
                    rank=Rank.officer,
                    age=18,
                    specialization="Engineering",
                    years_experience=10,
                ),
            ],
            launch_date=datetime.now(tz=timezone.utc),
        )
    except ValidationError as error:
        print("Expected validation error:")
        print(error.errors()[0]["msg"])


if __name__ == "__main__":
    main()
