#! /usr/bin/env python3


import textwrap
from datetime import datetime, timezone
from enum import Enum
from typing import Annotated

from pydantic import (
    ConfigDict,
    Field,
    PastDatetime,
    StringConstraints,
    ValidationError,
    model_validator,
)
from pydantic.dataclasses import dataclass


class ContactType(Enum):
    radio = 1
    visual = 2
    physical = 3
    telepathic = 4


@dataclass(config=ConfigDict(strict=True, frozen=True, extra="forbid"))
class AlienContact:
    contact_id: Annotated[
        str,
        StringConstraints(
            strip_whitespace=True,
            min_length=5,
            max_length=15,
            pattern=r"^AC[\w]+$",
        ),
    ]
    time_stamp: PastDatetime
    location: Annotated[str, Field(min_length=3, max_length=100)]
    contact_type: ContactType
    signal_strength: Annotated[float, Field(ge=0, le=10)]
    duration_minutes: Annotated[int, Field(ge=1, le=24 * 60)]
    witness_count: Annotated[int, Field(ge=1, le=100)]
    message_received: Annotated[str | None, Field(max_length=500)] = None
    is_verified: bool = False

    @model_validator(mode="after")
    def check(self) -> "AlienContact":

        for check in CHECKS:
            check_func, msg = check
            if not check_func(self):
                raise ValueError(msg)
        return self

    def info(self) -> str:
        return textwrap.dedent(f"""\
            ID: {self.contact_id}
            Type: {self.contact_type}
            Location: {self.location}
            Signal: {self.signal_strength}/10
            Duration: {self.duration_minutes} minutes
            Witness: {self.witness_count}
            Message: '{self.message_received}'
        """)


def check_contact_id(ac: AlienContact) -> bool:
    return ac.contact_id.startswith("AC")


def check_physical_contact(ac: AlienContact) -> bool:
    if ac.contact_type != ContactType.physical:
        return True
    return ac.is_verified


def check_telepathic_contact(ac: AlienContact) -> bool:
    if ac.contact_type != ContactType.telepathic:
        return True
    min_witness_count = 3
    return ac.witness_count >= min_witness_count


def check_strong_signals(ac: AlienContact) -> bool:
    min_signal_strength = 7.0
    if ac.signal_strength <= min_signal_strength:
        return True
    if ac.message_received is None:
        return False
    return len(ac.message_received.strip()) > 0


CHECKS = [
    (
        check_contact_id,
        "Contact ID must start with 'AC' (Alien Contact)",
    ),
    (
        check_physical_contact,
        "Physical contact reports must be verified",
    ),
    (
        check_telepathic_contact,
        "Telepathic contact requires at least 3 witnesses",
    ),
    (
        check_strong_signals,
        "Strong signals (>7.0) should include received messages",
    ),
]


def main() -> None:
    print("Alien Contact Log Validation")
    print("-" * 40)
    contact = AlienContact(
        contact_id="AC_2024_001",
        contact_type=ContactType.radio,
        location="Area 51 Nevada",
        signal_strength=8.5,
        duration_minutes=45,
        witness_count=5,
        message_received="Greetings from Zeta Reticuli",
        time_stamp=datetime.now(tz=timezone.utc),
    )
    print(contact.info())
    print("-" * 40)
    try:
        AlienContact(
            contact_id="AC_2024_001",
            contact_type=ContactType.telepathic,
            location="Area 51 Nevada",
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=1,
            message_received="Greetings from Zeta Reticuli",
            time_stamp=datetime.now(tz=timezone.utc),
        )
    except ValidationError as error:
        print("Expected validation error:")
        print(error.errors()[0]["msg"])


if __name__ == "__main__":
    main()
