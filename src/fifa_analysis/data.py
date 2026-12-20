"""Data loading for the FIFA Player Database.

The original project stored only ``name,club,rating``. The dataset now also
carries position, nationality, age and the six basic FIFA-style attributes
(pace, shooting, passing, dribbling, defending, physical). Those extra values
are approximate sample data for analysis practice — see README "Data notes".
Older CSV files with only the original three columns still load: missing
fields get sensible defaults and the six attributes are estimated
transparently from the overall rating.
"""

from __future__ import annotations

import csv
import unicodedata
from dataclasses import dataclass
from pathlib import Path

STAT_NAMES = ("pace", "shooting", "passing", "dribbling", "defending", "physical")

POSITION_GROUPS = {
    "GK": "Goalkeeper",
    "LB": "Defence", "CB": "Defence", "RB": "Defence",
    "LWB": "Defence", "RWB": "Defence",
    "CDM": "Midfield", "CM": "Midfield", "CAM": "Midfield",
    "LM": "Midfield", "RM": "Midfield",
    "LW": "Attack", "RW": "Attack", "ST": "Attack", "CF": "Attack",
}


def default_data_path() -> Path:
    """Return the bundled dataset path, wherever the app is launched from."""
    return Path(__file__).resolve().parents[2] / "data" / "raw" / "players.csv"


def normalize(text: str) -> str:
    """Lowercase and strip accents so 'Mbappe' matches 'Mbappé'."""
    decomposed = unicodedata.normalize("NFKD", text or "")
    return "".join(ch for ch in decomposed if not unicodedata.combining(ch)).lower().strip()


@dataclass(frozen=True)
class Player:
    name: str
    club: str
    rating: int  # overall rating (original column name kept for compatibility)
    position: str = "CM"
    nationality: str = "Unknown"
    age: int = 25
    pace: int = 50
    shooting: int = 50
    passing: int = 50
    dribbling: int = 50
    defending: int = 50
    physical: int = 50

    @property
    def overall(self) -> int:
        return self.rating

    @property
    def position_group(self) -> str:
        return POSITION_GROUPS.get(self.position.upper(), "Midfield")

    def stat(self, name: str) -> int:
        if name == "overall" or name == "rating":
            return self.rating
        if name not in STAT_NAMES:
            raise ValueError(f"Unknown stat: {name}. Choose from {', '.join(STAT_NAMES)} or overall.")
        return getattr(self, name)

    def stats(self) -> dict:
        return {name: getattr(self, name) for name in STAT_NAMES}

    @property
    def stat_average(self) -> float:
        return sum(self.stats().values()) / len(STAT_NAMES)

    def to_dict(self) -> dict:
        return {
            "name": self.name,
            "club": self.club,
            "overall": self.rating,
            "position": self.position,
            "nationality": self.nationality,
            "age": self.age,
            **self.stats(),
        }


def _int_or(value, default: int) -> int:
    try:
        return int(float(str(value).strip()))
    except (TypeError, ValueError):
        return default


def load_players(path=None) -> list:
    """Load players from CSV. Supports both the new and original schemas."""
    csv_path = Path(path) if path else default_data_path()
    players = []
    with open(csv_path, newline="", encoding="utf-8-sig") as handle:
        reader = csv.DictReader(handle)
        for row in reader:
            if not row.get("name"):
                continue
            rating = _int_or(row.get("rating", row.get("overall")), 50)
            estimated = max(30, rating - 5)  # transparent fallback for old CSVs
            players.append(
                Player(
                    name=row["name"].strip(),
                    club=(row.get("club") or "Unknown").strip(),
                    rating=rating,
                    position=(row.get("position") or "CM").strip().upper(),
                    nationality=(row.get("nationality") or "Unknown").strip(),
                    age=_int_or(row.get("age"), 25),
                    pace=_int_or(row.get("pace"), estimated),
                    shooting=_int_or(row.get("shooting"), estimated),
                    passing=_int_or(row.get("passing"), estimated),
                    dribbling=_int_or(row.get("dribbling"), estimated),
                    defending=_int_or(row.get("defending"), estimated),
                    physical=_int_or(row.get("physical"), estimated),
                )
            )
    if not players:
        raise ValueError(f"No players found in {csv_path}")
    return players
