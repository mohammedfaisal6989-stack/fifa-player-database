"""Command-line interface: subcommands for scripting, menu for exploring."""

from __future__ import annotations

import argparse
import csv
import json
import sys
from pathlib import Path

from .analysis import (
    bar, classify_role, compare_players, dataset_summary, find_player,
    group_analysis, search_club, search_players, top_players,
)
from .data import STAT_NAMES, load_players
from .dream_team import FORMATIONS, build_dream_team, build_manual_team, format_team
from .research import research_report


def format_player(player) -> str:
    lines = [
        f"{player.name} — {player.rating} OVR · {player.position} · {player.club}",
        f"  Nationality: {player.nationality} · Age: {player.age} · Role: {classify_role(player)['role']}",
    ]
    for stat in STAT_NAMES:
        lines.append(f"  {stat.capitalize():<10} {player.stat(stat):>2} {bar(player.stat(stat))}")
    return "\n".join(lines)


def format_player_line(player) -> str:
    return (f"{player.name:<28} {player.rating} OVR  {player.position:<4} "
            f"{player.club:<22} {player.nationality}")


def cmd_summary(players, _args):
    summary = dataset_summary(players)
    print("\n===== FIFA PLAYER DATABASE & ANALYSIS =====")
    print(f"Total Players: {summary['total_players']}")
    print(f"Average Rating: {summary['average_rating']}")
    print(f"Highest Rating: {summary['highest_rating']}")
    print(f"Lowest Rating: {summary['lowest_rating']}")
    print(f"Clubs: {summary['clubs']} · Nationalities: {summary['nationalities']} · "
          f"Average Age: {summary['average_age']}")
    return 0


def cmd_search(players, args):
    results = search_players(players, args.query)
    if not results:
        print(f"No player found matching '{args.query}'.")
        return 1
    for player in results:
        print(format_player(player))
        print()
    return 0


def cmd_club(players, args):
    results = search_club(players, args.query)
    if not results:
        print(f"No players found for club '{args.query}'.")
        return 1
    print(f"\n{results[0].club} squad ({len(results)} players):")
    for player in results:
        print(" ", format_player_line(player))
    return 0


def cmd_top(players, args):
    results = top_players(
        players, by=args.by, limit=args.limit, position=args.position,
        club=args.club, nationality=args.nationality,
        min_overall=args.min_overall, min_age=args.min_age, max_age=args.max_age,
    )
    if not results:
        print("No players match those filters.")
        return 1
    print(f"\nTop {len(results)} players by {args.by}:")
    for rank, player in enumerate(results, start=1):
        print(f"{rank:>2}. {format_player_line(player)}  {args.by}={player.stat(args.by)}")
    return 0


def cmd_compare(players, args):
    first = find_player(players, args.player1)
    second = find_player(players, args.player2)
    if not first or not second:
        missing = args.player1 if not first else args.player2
        print(f"Player not found: {missing}")
        return 1
    result = compare_players(first, second)
    print(f"\n{first.name} ({first.club}) vs {second.name} ({second.club})")
    print(f"{'Stat':<12}{first.name:>24}{second.name:>24}  Winner")
    for row in result["rows"]:
        print(f"{row['stat'].capitalize():<12}{row[first.name]:>24}{row[second.name]:>24}  {row['winner']}")
    print(f"\nVerdict: {result['verdict']}")
    return 0


def cmd_dream_team(players, args):
    try:
        if args.manual:
            print(f"Pick {len(FORMATIONS[args.formation])} players for {args.formation}:")
            selections = []
            for slot in FORMATIONS[args.formation]:
                selections.append(input(f"  {slot}: ").strip())
            team = build_manual_team(players, args.formation, selections)
        else:
            team = build_dream_team(
                players, formation=args.formation, club=args.club,
                nationality=args.nationality, max_overall=args.max_overall,
                max_age=args.max_age,
            )
    except ValueError as error:
        print(error)
        return 1
    print("\n" + format_team(team))
    return 0


def cmd_groups(players, args):
    key = "club" if args.kind == "clubs" else "nationality"
    print(f"\nTop {args.kind} by squad quality:")
    for rank, entry in enumerate(group_analysis(players, key)[: args.limit], start=1):
        depth = ", ".join(f"{line} {count}" for line, count in entry["depth_by_position"].items())
        print(f"{rank:>2}. {entry['name']:<22} avg {entry['average_overall']:<6} "
              f"players {entry['players']:<3} best {entry['best_player']} ({entry['best_overall']}) · {depth}")
    return 0


def cmd_roles(players, args):
    pool = top_players(players, limit=args.limit)
    print("\nPlayer role analysis (top players by overall):")
    for player in pool:
        role = classify_role(player)
        print(f"  {player.name:<28} {player.position:<4} {role['role']:<24} — {role['reason']}")
    return 0


def cmd_export(players, args):
    rows = [p.to_dict() for p in sorted(players, key=lambda p: p.rating, reverse=True)]
    output = Path(args.output)
    if output.suffix.lower() == ".json":
        output.write_text(json.dumps(rows, indent=2), encoding="utf-8")
    else:
        with open(output, "w", newline="", encoding="utf-8") as handle:
            writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
            writer.writeheader()
            writer.writerows(rows)
    print(f"Exported {len(rows)} players to {output}")
    return 0


def cmd_research(players, _args):
    print("\n" + research_report(players))
    return 0


def interactive_menu(players):
    cmd_summary(players, None)
    while True:
        print("\n1. Search Player")
        print("2. Search Club")
        print("3. Show Top Players")
        print("4. Compare Two Players")
        print("5. Dream Team Builder")
        print("6. Club & Nationality Analysis")
        print("7. Player Role Analysis")
        print("8. Research Findings")
        print("9. Exit")
        try:
            choice = input("\nChoose option: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nProgram Ended")
            return 0
        try:
            if choice == "1":
                cmd_search(players, argparse.Namespace(query=input("Enter player name: ")))
            elif choice == "2":
                cmd_club(players, argparse.Namespace(query=input("Enter club name: ")))
            elif choice == "3":
                cmd_top(players, argparse.Namespace(
                    by="overall", limit=10, position=None, club=None,
                    nationality=None, min_overall=None, min_age=None, max_age=None))
            elif choice == "4":
                cmd_compare(players, argparse.Namespace(
                    player1=input("First player: "), player2=input("Second player: ")))
            elif choice == "5":
                formation = input(f"Formation {tuple(FORMATIONS)} [4-3-3]: ").strip() or "4-3-3"
                manual = input("Build manually? (y/N): ").strip().lower() == "y"
                cmd_dream_team(players, argparse.Namespace(
                    formation=formation, manual=manual, club=None,
                    nationality=None, max_overall=None, max_age=None))
            elif choice == "6":
                cmd_groups(players, argparse.Namespace(kind="clubs", limit=10))
                cmd_groups(players, argparse.Namespace(kind="nations", limit=10))
            elif choice == "7":
                cmd_roles(players, argparse.Namespace(limit=15))
            elif choice == "8":
                cmd_research(players, None)
            elif choice == "9":
                print("Program Ended")
                return 0
            else:
                print("Invalid option")
        except (EOFError, KeyboardInterrupt):
            print("\nProgram Ended")
            return 0


def build_parser():
    parser = argparse.ArgumentParser(
        prog="fifa-player-database",
        description="FIFA Player Database & Analysis — search, compare, rank and build a Dream Team.",
    )
    parser.add_argument("--data", help="Path to a players CSV (defaults to data/raw/players.csv)")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("summary", help="Dataset statistics")

    p = sub.add_parser("search", help="Search a player by partial/fuzzy name")
    p.add_argument("query")

    p = sub.add_parser("club", help="Show a club's squad")
    p.add_argument("query")

    p = sub.add_parser("top", help="Top players with filters")
    p.add_argument("--by", default="overall", choices=("overall",) + STAT_NAMES)
    p.add_argument("--limit", type=int, default=10)
    p.add_argument("--position")
    p.add_argument("--club")
    p.add_argument("--nationality")
    p.add_argument("--min-overall", type=int)
    p.add_argument("--min-age", type=int)
    p.add_argument("--max-age", type=int)

    p = sub.add_parser("compare", help="Compare two players")
    p.add_argument("player1")
    p.add_argument("player2")

    p = sub.add_parser("dream-team", help="Build a Dream Team XI")
    p.add_argument("--formation", default="4-3-3", choices=tuple(FORMATIONS))
    p.add_argument("--club", help="Only players from this club")
    p.add_argument("--nationality", help="Only players from this nationality")
    p.add_argument("--max-overall", type=int, help="Budget cap: maximum overall per player")
    p.add_argument("--max-age", type=int, help="Youth team: maximum age")
    p.add_argument("--manual", action="store_true", help="Pick each player yourself")

    p = sub.add_parser("clubs", help="Rank clubs by squad quality")
    p.add_argument("--limit", type=int, default=10)
    p = sub.add_parser("nations", help="Rank nationalities by squad quality")
    p.add_argument("--limit", type=int, default=10)

    p = sub.add_parser("roles", help="Classify top players by playing style")
    p.add_argument("--limit", type=int, default=15)

    p = sub.add_parser("export", help="Export the dataset to CSV or JSON")
    p.add_argument("output")

    sub.add_parser("research", help="Answer the research questions from the data")

    sub.add_parser("menu", help="Interactive menu (default when no command is given)")
    return parser


def main(argv=None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        players = load_players(args.data)
    except (OSError, ValueError) as error:
        print(f"Could not load player data: {error}", file=sys.stderr)
        return 2

    handlers = {
        "summary": cmd_summary,
        "search": cmd_search,
        "club": cmd_club,
        "top": cmd_top,
        "compare": cmd_compare,
        "dream-team": cmd_dream_team,
        "clubs": lambda p, a: cmd_groups(p, argparse.Namespace(kind="clubs", limit=a.limit)),
        "nations": lambda p, a: cmd_groups(p, argparse.Namespace(kind="nations", limit=a.limit)),
        "roles": cmd_roles,
        "export": cmd_export,
        "research": cmd_research,
    }
    if args.command in handlers:
        return handlers[args.command](players, args)
    return interactive_menu(players)


if __name__ == "__main__":
    raise SystemExit(main())
