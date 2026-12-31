"""The alert model: one draft alert as plain, structured fields.

A municipal civil-defence team with no communications staff should be able
to fill these fields in a JSON file (or through the template library) and
immediately see what is missing. Every field maps to one element of the
Warning Response Model (Mileti & Sorensen) or to a CAP field.
"""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass, field

HAZARDS = (
    "flood",
    "landslide",
    "dam",
    "wildfire_smoke",
    "extreme_heat",
    "storm",
    "other",
)

CERTAINTIES = ("observed", "likely", "possible", "unlikely", "unknown")

CHANNELS = ("sms", "cell_broadcast")


@dataclass
class Alert:
    source: str = ""          # who is speaking (named body + municipality)
    hazard: str = ""          # one of HAZARDS
    headline: str = ""        # the main message sentence
    location: str = ""        # where (municipality at minimum)
    location_detail: str = "" # the specific part: neighbourhood, river, road
    onset: str = ""           # when it starts (ISO 8601 or plain text)
    expires: str = ""         # when it ends (ISO 8601 or plain text)
    action: str = ""          # the protective action: what to DO
    consequences: str = ""    # what can happen if nothing is done
    certainty: str = ""       # one of CERTAINTIES
    language: str = "pt-BR"
    channel: str = "sms"      # one of CHANNELS
    info_url: str = ""
    contact: str = ""
    identifier: str = ""      # CAP identifier (generated on export if empty)
    geocode_ibge: str = ""    # IBGE municipality code, for CAP geocode

    @classmethod
    def from_dict(cls, data: dict) -> "Alert":
        known = {f for f in cls.__dataclass_fields__}
        return cls(**{k: v for k, v in data.items() if k in known})

    @classmethod
    def from_json(cls, text: str) -> "Alert":
        return cls.from_dict(json.loads(text))

    def to_dict(self) -> dict:
        return asdict(self)

    def message_text(self) -> str:
        """The text a resident would actually receive, composed from fields."""
        parts = []
        if self.source:
            parts.append(self.source + ":")
        if self.headline:
            parts.append(self.headline)
        where = self.location
        if self.location_detail:
            where = (where + " — " + self.location_detail) if where else self.location_detail
        if where:
            parts.append("Local: " + where + ".")
        if self.onset:
            parts.append("Início: " + self.onset + ".")
        if self.expires:
            parts.append("Até: " + self.expires + ".")
        if self.consequences:
            parts.append(self.consequences)
        if self.action:
            parts.append(self.action)
        if self.contact:
            parts.append(self.contact)
        return " ".join(p.strip() for p in parts if p.strip())
