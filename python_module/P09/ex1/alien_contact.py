#!/usr/bin/env python3

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


# Enum: a closed set of named choices, any other value is rejected.
class ContactType(Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(ge=0.0, le=10.0)
    duration_minutes: int = Field(ge=1, le=1440)
    witness_count: int = Field(ge=1, le=100)
    message_received: str | None = Field(default=None, max_length=500)
    is_verified: bool = False

    # "after": these rules read fields that are already converted and valid.
    # Validators run in declaration order, the first raise stops the others.
    @model_validator(mode='after')
    def check_contact_id_start_with_ac(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC" (Alien Contact)')
        return self

    @model_validator(mode='after')
    def check_contact_reports_is_verified(self) -> "AlienContact":
        if self.contact_type == ContactType.PHYSICAL:
            if not self.is_verified:
                raise ValueError('Physical contact reports must be verified')
        return self

    @model_validator(mode='after')
    def check_telepathic_contact_need_3_witnesses(self) -> "AlienContact":
        if self.contact_type == ContactType.TELEPATHIC:
            if self.witness_count < 3:
                raise ValueError(
                    'Telepathic contact requires at least 3 witnesses')
        return self

    @model_validator(mode='after')
    def check_strong_signals_should_include_msg(self) -> "AlienContact":
        if self.signal_strength > 7.0:
            if not self.message_received:
                raise ValueError(
                    'Strong signals (> 7.0) should include received messages')
        return self


def display_contact(contact: AlienContact) -> None:
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    if contact.message_received is not None:
        print(f"Message: '{contact.message_received}'")


def main() -> None:
    separator = "=" * 38

    print("Alien Contact Log Validation")
    print(separator)
    print("Valid contact report:")
    try:
        contact = AlienContact(
            contact_id="AC_2024_001",
            timestamp=datetime(2024, 1, 15, 22, 30),
            location="Area 51, Nevada",
            contact_type=ContactType.RADIO,
            signal_strength=8.5,
            duration_minutes=45,
            witness_count=5,
            message_received="Greetings from Zeta Reticuli",
        )
    except ValidationError as e:
        for err in e.errors():
            print(err["msg"])
    else:
        display_contact(contact)

    print()
    print(separator)
    print("Expected validation error:")
    try:
        contact = AlienContact(
            contact_id="AC_2024_002",
            timestamp=datetime(2024, 1, 16, 3, 22),
            location="Area 51, Nevada",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=10,
            duration_minutes=5,
            witness_count=2,
            message_received="Greetings from Naboo",
        )
    except ValidationError as e:
        for err in e.errors():
            # Pydantic prefixes msg when a validator raises ("Value error, "),
            # ctx["error"] keeps the original exception without it.
            if err["type"] in {"value_error", "assertion_error"}:
                print(err["ctx"]["error"])
            else:
                print(err["msg"])
    else:
        display_contact(contact)


if __name__ == "__main__":
    main()
