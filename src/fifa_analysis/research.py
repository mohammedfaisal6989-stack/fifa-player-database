"""Research-question analysis: compute real answers from the dataset.

Each function here backs one or more questions in
``docs/RESEARCH_QUESTIONS.md``. Run ``python3 src/main.py research`` to
regenerate the headline findings from the current data.
"""

from __future__ import annotations

import statistics
from collections import Counter, defaultdict

from .analysis import group_analysis
from .data import STAT_NAMES
from .dream_team import FORMATIONS, build_dream_team


def pearson(xs, ys) -> float:
    """Pearson correlation coefficient; 0.0 when it is undefined."""
    if len(xs) < 3 or len(set(xs)) < 2 or len(set(ys)) < 2:
        return 0.0
    mean_x, mean_y = statistics.mean(xs), statistics.mean(ys)
    numerator = sum((x - mean_x) * (y - mean_y) for x, y in zip(xs, ys))
    denominator = (
        sum((x - mean_x) ** 2 for x in xs) * sum((y - mean_y) ** 2 for y in ys)
    ) ** 0.5
    return round(numerator / denominator, 3) if denominator else 0.0


def age_vs_overall(players) -> dict:
    """RQ: How do age and overall rating relate? When do players peak?"""
    bands = [(16, 21), (22, 25), (26, 29), (30, 33), (34, 60)]
    band_averages = {}
    for low, high in bands:
        group = [p.rating for p in players if low <= p.age <= high]
        band_averages[f"{low}-{high}"] = {
            "players": len(group),
            "average_overall": round(statistics.mean(group), 2) if group else None,
        }
    peak_band = max(
        (b for b in band_averages.items() if b[1]["average_overall"] is not None),
        key=lambda item: item[1]["average_overall"],
    )[0]
    by_group = {}
    for group_name in ("Goalkeeper", "Defence", "Midfield", "Attack"):
        group = [p for p in players if p.position_group == group_name]
        if group:
            by_group[group_name] = {
                "players": len(group),
                "average_age": round(statistics.mean(p.age for p in group), 1),
                "average_overall": round(statistics.mean(p.rating for p in group), 2),
                "age_overall_correlation": pearson(
                    [p.age for p in group], [p.rating for p in group]
                ),
            }
    return {
        "correlation": pearson([p.age for p in players], [p.rating for p in players]),
        "age_bands": band_averages,
        "peak_age_band": peak_band,
        "by_position_group": by_group,
    }


def stat_importance_by_position(players) -> dict:
    """RQ: Which basic stats are most associated with high overall per line?"""
    result = {}
    for group_name in ("Defence", "Midfield", "Attack"):
        group = [p for p in players if p.position_group == group_name]
        correlations = {
            stat: pearson([p.stat(stat) for p in group], [p.rating for p in group])
            for stat in STAT_NAMES
        }
        result[group_name] = {
            "players": len(group),
            "correlations": correlations,
            "strongest_stat": max(correlations, key=correlations.get),
        }
    return result


def elite_by_nationality(players, threshold: int = 87) -> list:
    """RQ: Which nationality produces the most elite players?"""
    elite = [p for p in players if p.rating >= threshold]
    counts = Counter(p.nationality for p in elite)
    return [
        {"nationality": name, "elite_players": count,
         "positions": dict(Counter(p.position for p in elite if p.nationality == name))}
        for name, count in counts.most_common()
    ]


def formation_comparison(players) -> list:
    """RQ: How much does formation choice change the Dream Team rating?"""
    rows = []
    for formation in FORMATIONS:
        team = build_dream_team(players, formation)
        rows.append({
            "formation": formation,
            "average_overall": team["average_overall"],
            "line_ratings": team["line_ratings"],
            "captain": team["captain"],
        })
    return sorted(rows, key=lambda row: row["average_overall"], reverse=True)


def underrated_players(players, limit: int = 8) -> list:
    """RQ: Who has elite attributes but a lower overall (hidden gems)?

    Overall ratings normally sit above the raw attribute average, so players
    are ranked by their gap relative to the dataset's average gap.
    """
    mean_gap = statistics.mean(p.stat_average - p.rating for p in players)
    scored = sorted(
        players,
        key=lambda p: (p.stat_average - p.rating),
        reverse=True,
    )
    return [
        {"player": p.name, "club": p.club, "position": p.position,
         "overall": p.rating, "attribute_average": round(p.stat_average, 1),
         "gap": round(p.stat_average - p.rating, 1),
         "relative_gap": round((p.stat_average - p.rating) - mean_gap, 1)}
        for p in scored[:limit]
    ]


def club_depth_vs_strength(players) -> list:
    """RQ: Which clubs are deep squads vs top-heavy (strong XI, thin bench)?"""
    rows = []
    for entry in group_analysis(players, "club"):
        squad = entry["squad"]
        if len(squad) < 3:
            continue
        best_five = statistics.mean(p.rating for p in squad[:5])
        rows.append({
            "club": entry["name"],
            "players_in_dataset": len(squad),
            "best_five_average": round(best_five, 2),
            "squad_average": entry["average_overall"],
            "depth_gap": round(best_five - entry["average_overall"], 2),
            "depth_by_position": entry["depth_by_position"],
        })
    return sorted(rows, key=lambda row: row["best_five_average"], reverse=True)


def research_report(players) -> str:
    """Plain-text report answering the headline research questions."""
    age = age_vs_overall(players)
    stats = stat_importance_by_position(players)
    elite = elite_by_nationality(players)
    formations = formation_comparison(players)
    gems = underrated_players(players, limit=5)
    clubs = club_depth_vs_strength(players)

    lines = ["FIFA Player Database — Research Findings", "=" * 44, ""]
    lines.append("RQ: How do age and overall rating relate?")
    lines.append(f"  Age/overall correlation: {age['correlation']} "
                 f"(peak age band by average overall: {age['peak_age_band']})")
    for band, values in age["age_bands"].items():
        lines.append(f"  Age {band}: {values['players']} players, "
                     f"average overall {values['average_overall']}")
    lines.append("")
    lines.append("RQ: Which stats track overall rating most, by position group?")
    for group_name, values in stats.items():
        lines.append(f"  {group_name}: strongest = {values['strongest_stat']} "
                     f"(r={values['correlations'][values['strongest_stat']]}, "
                     f"n={values['players']})")
    lines.append("")
    lines.append("RQ: Which nationality has the most elite (87+) players?")
    for entry in elite[:5]:
        lines.append(f"  {entry['nationality']}: {entry['elite_players']} elite players")
    lines.append("")
    lines.append("RQ: Which Dream Team formation rates highest?")
    for row in formations:
        lines.append(f"  {row['formation']}: average overall {row['average_overall']} "
                     f"(attack {row['line_ratings']['Attack']}, "
                     f"midfield {row['line_ratings']['Midfield']}, "
                     f"defence {row['line_ratings']['Defence']})")
    lines.append("")
    lines.append("RQ: Who are the most underrated players (attributes vs overall)?")
    for gem in gems:
        lines.append(f"  {gem['player']} ({gem['club']}, {gem['position']}): "
                     f"{gem['overall']} OVR, attribute average {gem['attribute_average']} "
                     f"(relative gap {gem['relative_gap']:+})")
    lines.append("")
    lines.append("RQ: Which clubs combine a strong core with squad depth?")
    for row in clubs[:5]:
        lines.append(f"  {row['club']}: best-five {row['best_five_average']}, "
                     f"squad average {row['squad_average']}, "
                     f"depth gap {row['depth_gap']} ({row['players_in_dataset']} players)")
    lines.append("")
    lines.append("Note: findings describe this 72-player sample dataset, not all of")
    lines.append("world football. See docs/RESEARCH_QUESTIONS.md for limitations.")
    return "\n".join(lines)
