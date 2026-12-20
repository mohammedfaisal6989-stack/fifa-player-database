"""Unit tests for the FIFA Player Database & Analysis logic.

Run from the repository root:
    python3 -m unittest discover -s tests -v
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from fifa_analysis.analysis import (
    classify_role, compare_players, dataset_summary, find_player,
    group_analysis, search_club, search_players, top_players,
)
from fifa_analysis.data import load_players
from fifa_analysis.dream_team import build_dream_team, build_manual_team, format_team
from fifa_analysis.research import (
    age_vs_overall, club_depth_vs_strength, elite_by_nationality,
    formation_comparison, pearson, research_report,
    stat_importance_by_position, underrated_players,
)


class PlayerDataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.players = load_players()

    def test_dataset_loads_with_original_players_preserved(self):
        names = {p.name for p in self.players}
        for original in ("Iniesta", "Lionel Messi", "Kylian Mbappe", "Bukayo Saka"):
            self.assertIn(original, names)
        self.assertGreaterEqual(len(self.players), 60)

    def test_every_player_has_basic_stats(self):
        for player in self.players:
            self.assertTrue(40 <= player.rating <= 99)
            for value in player.stats().values():
                self.assertTrue(0 <= value <= 99)
            self.assertTrue(player.position)
            self.assertTrue(player.nationality)

    def test_partial_and_fuzzy_search(self):
        self.assertEqual(find_player(self.players, "messi").name, "Lionel Messi")
        self.assertEqual(find_player(self.players, "Mbappe").name, "Kylian Mbappe")
        self.assertEqual(find_player(self.players, "haaland").name, "Erling Haaland")
        self.assertTrue(search_players(self.players, "vinicius"))
        self.assertEqual(search_players(self.players, "zzzznotaplayer"), [])

    def test_club_search(self):
        squad = search_club(self.players, "Real Madrid")
        self.assertGreaterEqual(len(squad), 5)
        self.assertTrue(all(p.club == "Real Madrid" for p in squad))

    def test_top_players_and_filters(self):
        top = top_players(self.players, limit=5)
        self.assertEqual(len(top), 5)
        self.assertTrue(all(top[i].rating >= top[i + 1].rating for i in range(4)))
        fastest = top_players(self.players, by="pace", limit=3)
        self.assertGreaterEqual(fastest[0].pace, 95)
        young = top_players(self.players, limit=20, max_age=21)
        self.assertTrue(all(p.age <= 21 for p in young))
        strikers = top_players(self.players, limit=5, position="ST", min_overall=88)
        self.assertTrue(all(p.position == "ST" and p.rating >= 88 for p in strikers))

    def test_compare_players(self):
        messi = find_player(self.players, "Messi")
        mbappe = find_player(self.players, "Mbappe")
        result = compare_players(messi, mbappe)
        pace_row = [r for r in result["rows"] if r["stat"] == "pace"][0]
        self.assertEqual(pace_row["winner"], "Kylian Mbappe")
        self.assertIn("edges it", result["verdict"])

    def test_group_analysis(self):
        clubs = group_analysis(self.players, "club")
        self.assertTrue(clubs)
        self.assertIn("average_overall", clubs[0])
        nations = group_analysis(self.players, "nationality")
        self.assertTrue(any(entry["name"] == "Brazil" for entry in nations))

    def test_role_classification(self):
        self.assertEqual(classify_role(find_player(self.players, "Mbappe"))["role"], "Speedster")
        self.assertEqual(classify_role(find_player(self.players, "De Bruyne"))["role"], "Playmaker")
        self.assertEqual(classify_role(find_player(self.players, "Van Dijk"))["role"], "The Wall")
        self.assertEqual(classify_role(find_player(self.players, "Courtois"))["role"], "Shot-Stopper")

    def test_summary(self):
        summary = dataset_summary(self.players)
        self.assertEqual(summary["total_players"], len(self.players))
        self.assertEqual(summary["highest_rating"], 91)


class DreamTeamTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.players = load_players()

    def test_auto_dream_team_433(self):
        team = build_dream_team(self.players, "4-3-3")
        self.assertEqual(len(team["slots"]), 11)
        names = [entry["player"].name for entry in team["slots"]]
        self.assertEqual(len(set(names)), 11)  # no duplicates
        goalkeeper = [e for e in team["slots"] if e["slot"] == "GK"][0]
        self.assertEqual(goalkeeper["player"].position, "GK")
        self.assertGreater(team["average_overall"], 85)
        self.assertIn("Dream Team (4-3-3)", format_team(team))

    def test_all_formations(self):
        for formation in ("4-3-3", "4-4-2", "3-5-2", "4-2-3-1"):
            team = build_dream_team(self.players, formation)
            self.assertEqual(len(team["slots"]), 11, formation)

    def test_budget_and_youth_constraints(self):
        budget = build_dream_team(self.players, "4-3-3", max_overall=87)
        self.assertTrue(all(e["player"].rating <= 87 for e in budget["slots"]))
        youth = build_dream_team(self.players, "4-3-3", max_age=26)
        self.assertTrue(all(e["player"].age <= 26 for e in youth["slots"]))

    def test_impossible_constraint_raises(self):
        with self.assertRaises(ValueError):
            build_dream_team(self.players, "4-3-3", club="Coventry City")

    def test_manual_team(self):
        selections = [
            "Courtois", "Davies", "Van Dijk", "Saliba", "Hakimi",
            "Pedri", "Rodri", "Bellingham", "Vinicius Jr", "Haaland", "Salah",
        ]
        team = build_manual_team(self.players, "4-3-3", selections)
        self.assertEqual(len(team["slots"]), 11)
        with self.assertRaises(ValueError):
            build_manual_team(self.players, "4-3-3", ["Messi"] * 11)


class ResearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.players = load_players()

    def test_pearson(self):
        self.assertEqual(pearson([1, 2, 3], [2, 4, 6]), 1.0)
        self.assertEqual(pearson([1, 1, 1], [2, 4, 6]), 0.0)

    def test_age_vs_overall(self):
        result = age_vs_overall(self.players)
        self.assertIn(result["peak_age_band"], result["age_bands"])
        total = sum(band["players"] for band in result["age_bands"].values())
        self.assertEqual(total, len(self.players))

    def test_stat_importance(self):
        result = stat_importance_by_position(self.players)
        for group in ("Defence", "Midfield", "Attack"):
            self.assertIn(result[group]["strongest_stat"],
                          ("pace", "shooting", "passing", "dribbling", "defending", "physical"))

    def test_elite_and_underrated(self):
        elite = elite_by_nationality(self.players)
        self.assertTrue(elite)
        self.assertGreaterEqual(elite[0]["elite_players"], elite[-1]["elite_players"])
        gems = underrated_players(self.players, limit=5)
        self.assertEqual(len(gems), 5)
        self.assertGreaterEqual(gems[0]["gap"], gems[-1]["gap"])

    def test_formation_comparison_and_club_depth(self):
        formations = formation_comparison(self.players)
        self.assertEqual(len(formations), 4)
        self.assertGreaterEqual(formations[0]["average_overall"],
                                formations[-1]["average_overall"])
        clubs = club_depth_vs_strength(self.players)
        self.assertTrue(all(row["players_in_dataset"] >= 3 for row in clubs))

    def test_research_report(self):
        report = research_report(self.players)
        self.assertIn("Research Findings", report)
        self.assertIn("Dream Team formation", report)


if __name__ == "__main__":
    unittest.main()
