"""Dream Team builder: pick the best XI for a formation, automatically or manually."""

from __future__ import annotations

import statistics

from .analysis import find_player
from .data import normalize

FORMATIONS = {
    "4-3-3": ["GK", "LB", "CB", "CB", "RB", "CM", "CDM", "CM", "LW", "ST", "RW"],
    "4-4-2": ["GK", "LB", "CB", "CB", "RB", "LM", "CM", "CM", "RM", "ST", "ST"],
    "3-5-2": ["GK", "CB", "CB", "CB", "LWB", "CDM", "CM", "CAM", "RWB", "ST", "ST"],
    "4-2-3-1": ["GK", "LB", "CB", "CB", "RB", "CDM", "CDM", "LW", "CAM", "RW", "ST"],
}

# Positions a player can cover with only a small penalty.
COMPATIBLE = {
    "GK": {"GK"},
    "LB": {"LB", "LWB", "CB"},
    "RB": {"RB", "RWB", "CB"},
    "CB": {"CB", "LB", "RB", "CDM"},
    "LWB": {"LWB", "LB", "LM"},
    "RWB": {"RWB", "RB", "RM"},
    "CDM": {"CDM", "CM", "CB"},
    "CM": {"CM", "CDM", "CAM"},
    "CAM": {"CAM", "CM", "LW", "RW", "CF"},
    "LM": {"LM", "LW", "LWB", "CM"},
    "RM": {"RM", "RW", "RWB", "CM"},
    "LW": {"LW", "LM", "RW", "CAM"},
    "RW": {"RW", "RM", "LW", "CAM"},
    "ST": {"ST", "CF", "LW", "RW"},
    "CF": {"CF", "ST", "CAM"},
}

# Which attributes matter most for each line of the team.
LINE_WEIGHTS = {
    "Goalkeeper": {"defending": 0.5, "physical": 0.3, "passing": 0.2},
    "Defence": {"defending": 0.45, "physical": 0.25, "pace": 0.15, "passing": 0.15},
    "Midfield": {"passing": 0.35, "dribbling": 0.25, "defending": 0.2, "physical": 0.2},
    "Attack": {"shooting": 0.35, "pace": 0.25, "dribbling": 0.25, "physical": 0.15},
}

SLOT_GROUP = {}
for _slot in ("GK",):
    SLOT_GROUP[_slot] = "Goalkeeper"
for _slot in ("LB", "CB", "RB", "LWB", "RWB"):
    SLOT_GROUP[_slot] = "Defence"
for _slot in ("CDM", "CM", "CAM", "LM", "RM"):
    SLOT_GROUP[_slot] = "Midfield"
for _slot in ("LW", "RW", "ST", "CF"):
    SLOT_GROUP[_slot] = "Attack"


def slot_score(player, slot: str) -> float:
    """How well a player fits a formation slot (higher is better)."""
    if slot == "GK" and player.position != "GK":
        return -1
    if player.position == "GK" and slot != "GK":
        return -1
    fit = 10 if player.position == slot else 0 if player.position in COMPATIBLE.get(slot, set()) else -15
    weights = LINE_WEIGHTS[SLOT_GROUP[slot]]
    attribute_score = sum(player.stat(name) * weight for name, weight in weights.items())
    return player.rating + fit + attribute_score / 10


def build_dream_team(players, formation: str = "4-3-3", club=None,
                     nationality=None, max_overall=None, max_age=None) -> dict:
    """Greedily pick the best available player for each slot.

    Optional constraints: only players from one club / nationality, an
    overall-rating cap (a simple "budget"), or a maximum age (youth team).
    """
    if formation not in FORMATIONS:
        raise ValueError(f"Unknown formation {formation}. Choose from {', '.join(FORMATIONS)}.")
    pool = list(players)
    if club:
        pool = [p for p in pool if normalize(club) in normalize(p.club)]
    if nationality:
        pool = [p for p in pool if normalize(nationality) in normalize(p.nationality)]
    if max_overall is not None:
        pool = [p for p in pool if p.rating <= max_overall]
    if max_age is not None:
        pool = [p for p in pool if p.age <= max_age]

    chosen, used = [], set()
    # Fill scarce slots (GK, full-backs) before flexible ones.
    slots = FORMATIONS[formation]
    order = sorted(range(len(slots)), key=lambda i: (slots[i] not in ("GK", "LB", "RB", "LWB", "RWB"), i))
    picks = {}
    for index in order:
        slot = slots[index]
        candidates = [p for p in pool if p.name not in used and slot_score(p, slot) > 0]
        if not candidates:
            raise ValueError(
                f"Not enough eligible players to fill the {slot} slot "
                "with those constraints. Loosen the club/nationality/budget filter."
            )
        best = max(candidates, key=lambda p: slot_score(p, slot))
        picks[index] = (slot, best)
        used.add(best.name)
    chosen = [picks[i] for i in range(len(slots))]
    return team_report(formation, chosen)


def build_manual_team(players, formation: str, selections) -> dict:
    """Build a team from user-chosen player names, one per formation slot."""
    if formation not in FORMATIONS:
        raise ValueError(f"Unknown formation {formation}. Choose from {', '.join(FORMATIONS)}.")
    slots = FORMATIONS[formation]
    if len(selections) != len(slots):
        raise ValueError(f"Formation {formation} needs {len(slots)} players, got {len(selections)}.")
    chosen, used = [], set()
    for slot, name in zip(slots, selections):
        player = find_player(players, name)
        if player is None:
            raise ValueError(f"Player not found: {name}")
        if player.name in used:
            raise ValueError(f"{player.name} is already in the team.")
        used.add(player.name)
        chosen.append((slot, player))
    return team_report(formation, chosen)


def team_report(formation: str, chosen) -> dict:
    lines = {"Goalkeeper": [], "Defence": [], "Midfield": [], "Attack": []}
    for slot, player in chosen:
        lines[SLOT_GROUP[slot]].append(player.rating)
    line_ratings = {
        line: round(statistics.mean(values), 1) if values else 0
        for line, values in lines.items()
    }
    return {
        "formation": formation,
        "slots": [{"slot": slot, "player": player} for slot, player in chosen],
        "average_overall": round(statistics.mean(p.rating for _, p in chosen), 2),
        "line_ratings": line_ratings,
        "captain": max((p for _, p in chosen), key=lambda p: p.rating).name,
    }


def format_team(team: dict) -> str:
    """Simple text formation display, attack at the top."""
    rows = {"Attack": [], "Midfield": [], "Defence": [], "Goalkeeper": []}
    for entry in team["slots"]:
        rows[SLOT_GROUP[entry["slot"]]].append(f"{entry['slot']}: {entry['player'].name} ({entry['player'].rating})")
    lines = [f"Dream Team ({team['formation']}) — average overall {team['average_overall']}"]
    for line in ("Attack", "Midfield", "Defence", "Goalkeeper"):
        lines.append("  " + " | ".join(rows[line]))
    ratings = team["line_ratings"]
    lines.append(
        f"  Attack {ratings['Attack']} · Midfield {ratings['Midfield']} · "
        f"Defence {ratings['Defence']} · Goalkeeper {ratings['Goalkeeper']} · "
        f"Captain: {team['captain']}"
    )
    return "\n".join(lines)
