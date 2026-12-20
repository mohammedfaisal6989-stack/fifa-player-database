"""Search, comparison, rankings, group analysis and role classification."""

from __future__ import annotations

import difflib
import statistics
from collections import Counter, defaultdict

from .data import STAT_NAMES, normalize


def search_players(players, query: str, limit: int = 10) -> list:
    """Partial + fuzzy name search. Exact/partial matches rank first."""
    q = normalize(query)
    if not q:
        return []
    scored = []
    for player in players:
        name = normalize(player.name)
        if name == q:
            score = 100
        elif name.startswith(q):
            score = 90
        elif q in name:
            score = 80
        elif all(part in name for part in q.split()):
            score = 70
        else:
            score = difflib.SequenceMatcher(None, q, name).ratio() * 60
        if score >= 45:
            scored.append((score, player.rating, player))
    scored.sort(key=lambda item: (item[0], item[1]), reverse=True)
    return [player for _, _, player in scored[:limit]]


def find_player(players, query: str):
    """Best single match for a name query, or None."""
    results = search_players(players, query, limit=1)
    return results[0] if results else None


def search_club(players, query: str) -> list:
    q = normalize(query)
    return sorted(
        [p for p in players if q in normalize(p.club)],
        key=lambda p: p.rating,
        reverse=True,
    )


def filter_players(players, position=None, club=None, nationality=None,
                   min_overall=None, max_overall=None, min_age=None, max_age=None) -> list:
    result = []
    for p in players:
        if position and p.position.upper() != position.upper():
            continue
        if club and normalize(club) not in normalize(p.club):
            continue
        if nationality and normalize(nationality) not in normalize(p.nationality):
            continue
        if min_overall is not None and p.rating < min_overall:
            continue
        if max_overall is not None and p.rating > max_overall:
            continue
        if min_age is not None and p.age < min_age:
            continue
        if max_age is not None and p.age > max_age:
            continue
        result.append(p)
    return result


def top_players(players, by: str = "overall", limit: int = 10, **filters) -> list:
    pool = filter_players(players, **filters)
    return sorted(pool, key=lambda p: (p.stat(by), p.rating), reverse=True)[:limit]


def compare_players(first, second) -> dict:
    """Side-by-side comparison with per-stat differences and a verdict."""
    rows = []
    for stat in ("overall",) + STAT_NAMES:
        a, b = first.stat(stat), second.stat(stat)
        rows.append({
            "stat": stat,
            first.name: a,
            second.name: b,
            "difference": a - b,
            "winner": first.name if a > b else second.name if b > a else "Tie",
        })
    first_score = first.rating * 2 + first.stat_average
    second_score = second.rating * 2 + second.stat_average
    if abs(first_score - second_score) < 1:
        verdict = f"Too close to call — {first.name} and {second.name} are evenly matched."
    else:
        winner, loser = (first, second) if first_score > second_score else (second, first)
        verdict = (
            f"{winner.name} edges it over {loser.name} "
            f"({winner.rating} vs {loser.rating} overall, "
            f"{winner.stat_average:.1f} vs {loser.stat_average:.1f} average attribute)."
        )
    return {"players": [first, second], "rows": rows, "verdict": verdict}


def group_analysis(players, key: str = "club") -> list:
    """Rank clubs or nationalities by squad quality and depth."""
    if key not in ("club", "nationality"):
        raise ValueError("key must be 'club' or 'nationality'")
    groups = defaultdict(list)
    for player in players:
        groups[getattr(player, key)].append(player)
    report = []
    for name, squad in groups.items():
        best = max(squad, key=lambda p: p.rating)
        report.append({
            "name": name,
            "players": len(squad),
            "average_overall": round(statistics.mean(p.rating for p in squad), 2),
            "best_player": best.name,
            "best_overall": best.rating,
            "depth_by_position": dict(Counter(p.position_group for p in squad)),
            "squad": sorted(squad, key=lambda p: p.rating, reverse=True),
        })
    # Rank by average, but tiny one-player groups shouldn't top the table
    # purely on a single star: require the average of the best 5 (or fewer).
    def rank_score(entry):
        # Best-five average, padding missing squad spots with 70 so a club
        # with a single superstar does not outrank deep squads.
        top = entry["squad"][:5]
        return (sum(p.rating for p in top) + 70 * (5 - len(top))) / 5

    return sorted(report, key=rank_score, reverse=True)


def classify_role(player) -> dict:
    """Classify a player's style from the six basic attributes."""
    s = player.stats()
    if player.position == "GK":
        role, reason = "Shot-Stopper", "goalkeeper rated on overall and physical presence"
    elif s["pace"] >= 90 and s["dribbling"] >= 85:
        role, reason = "Speedster", "elite pace combined with close control"
    elif s["passing"] >= 86 and s["dribbling"] >= 82:
        role, reason = "Playmaker", "creates chances through passing and ball control"
    elif s["shooting"] >= 86:
        role, reason = "Finisher", "clinical shooting is the standout attribute"
    elif s["defending"] >= 85 and s["physical"] >= 80:
        role, reason = "The Wall", "dominant defending backed by physical strength"
    elif s["defending"] >= 78 and s["passing"] >= 78:
        role, reason = "Deep-Lying Controller", "wins the ball and starts attacks from deep"
    elif s["dribbling"] >= 88:
        role, reason = "Dribbling Wizard", "beats opponents one-on-one"
    elif s["physical"] >= 85:
        role, reason = "Powerhouse", "physical dominance over opponents"
    else:
        best = max(s, key=s.get)
        role, reason = "All-Rounder", f"balanced profile, strongest attribute is {best} ({s[best]})"
    return {"player": player.name, "role": role, "reason": reason,
            "suggested_position": player.position}


def dataset_summary(players) -> dict:
    ratings = [p.rating for p in players]
    return {
        "total_players": len(players),
        "average_rating": round(statistics.mean(ratings), 2),
        "median_rating": statistics.median(ratings),
        "highest_rating": max(ratings),
        "lowest_rating": min(ratings),
        "clubs": len({p.club for p in players}),
        "nationalities": len({p.nationality for p in players}),
        "positions": dict(Counter(p.position for p in players)),
        "average_age": round(statistics.mean(p.age for p in players), 1),
    }


def bar(value: int, width: int = 20) -> str:
    """Text bar chart cell for a 0-99 attribute."""
    filled = round(value / 99 * width)
    return "█" * filled + "░" * (width - filled)
