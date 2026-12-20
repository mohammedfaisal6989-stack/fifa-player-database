# FIFA Player Database & Analysis ⚽

A Python project that started as a simple FIFA player lookup — type a name, see the player's overall rating and club — and has grown into a small **player analysis toolkit**: search, compare players, rank the best by any basic stat, analyse clubs and nationalities, classify playing styles, and automatically build a **Dream Team** in your favourite formation.

Everything runs locally with the Python standard library only. No API keys, no paid services, no internet needed.

## ✨ Features

- **Player search** — partial and fuzzy name matching (`messi`, `Mbappe`, `haaland` all work), showing overall, club, position, nationality, age, playing role and a text bar chart of the six basic stats: pace, shooting, passing, dribbling, defending, physical.
- **Club search** — full squad list for a club, sorted by overall.
- **Top players** — rank by overall or any individual stat, with filters for position, club, nationality, minimum overall and age range (find wonderkids with `--max-age 21`).
- **Player comparison** — two players side by side, stat by stat, with a winner per stat and an overall verdict.
- **⭐ Dream Team builder** — automatically picks the best XI for **4-3-3, 4-4-2, 3-5-2 or 4-2-3-1**, respecting positions and weighting the stats that matter for each line of the team. Optional constraints:
  - `--max-overall 87` — a "budget" team with no superstars
  - `--max-age 26` — a youth team
  - `--club` / `--nationality` — build from one club or country (needs enough players in the dataset)
  - `--manual` — pick every player yourself, position by position
  - Shows team average overall, attack/midfield/defence/goalkeeper ratings, a formation display and a captain.
- **Club & nationality analysis** — squads ranked by quality (best-five average, so one superstar doesn't outrank a deep squad), with best player and depth by position.
- **Player role analysis** — classifies players from their basic stats: Speedster, Playmaker, Finisher, The Wall, Deep-Lying Controller, Dribbling Wizard, Powerhouse, Shot-Stopper or All-Rounder.
- **Dataset summary** — total players, average/median/highest/lowest rating, clubs, nationalities, average age.
- **Export** — dump the whole dataset to CSV or JSON for your own analysis.
- **🔬 Research findings** — 10 research questions (peak age, which stats matter per position, elite nations, formation comparison, hidden gems, squad depth…) answered from the data itself. See [docs/RESEARCH_QUESTIONS.md](docs/RESEARCH_QUESTIONS.md).
- **Interactive menu** — the original menu (Search Player / Search Club / Show Top Players) is still there, extended with the new analysis options.

## 🚀 How to run

Requires Python 3.10+. No external libraries.

```bash
# Interactive menu
python3 src/main.py

# Or use commands directly
python3 src/main.py summary
python3 src/main.py search Messi
python3 src/main.py club "Real Madrid"
python3 src/main.py top --by pace --limit 5
python3 src/main.py top --position ST --min-overall 89
python3 src/main.py top --max-age 21
python3 src/main.py compare Messi Mbappe
python3 src/main.py dream-team --formation 4-3-3
python3 src/main.py dream-team --formation 4-4-2 --max-overall 87
python3 src/main.py dream-team --max-age 26
python3 src/main.py dream-team --manual
python3 src/main.py clubs
python3 src/main.py nations
python3 src/main.py roles
python3 src/main.py export players.json
python3 src/main.py research
python3 src/main.py --help
```

You can also point the app at your own CSV with the same columns:

```bash
python3 src/main.py --data path/to/players.csv summary
```

## 📋 Example output

```text
$ python3 src/main.py search Messi
Lionel Messi — 91 OVR · RW · Inter Miami
  Nationality: Argentina · Age: 38 · Role: Playmaker
  Pace       85 █████████████████░░░
  Shooting   92 ███████████████████░
  Passing    91 ██████████████████░░
  Dribbling  95 ███████████████████░
  Defending  35 ███████░░░░░░░░░░░░░
  Physical   65 █████████████░░░░░░░
```

```text
$ python3 src/main.py dream-team --formation 4-3-3
Dream Team (4-3-3) — average overall 88.91
  LW: Raphinha (89) | ST: Kylian Mbappe (91) | RW: Lionel Messi (91)
  CM: Vitinha (89) | CDM: Rodri (91) | CM: Federico Valverde (88)
  LB: Theo Hernandez (85) | CB: Virgil van Dijk (89) | CB: Ruben Dias (88) | RB: Achraf Hakimi (88)
  GK: Alisson Becker (89)
  Attack 90.3 · Midfield 89.3 · Defence 87.5 · Goalkeeper 89 · Captain: Rodri
```

```text
$ python3 src/main.py compare Messi Mbappe
Lionel Messi (Inter Miami) vs Kylian Mbappe (PSG)
Stat                    Lionel Messi           Kylian Mbappe  Winner
Overall                           91                      91  Tie
Pace                              85                      97  Kylian Mbappe
Shooting                          92                      90  Lionel Messi
Passing                           91                      80  Lionel Messi
Dribbling                         95                      92  Lionel Messi
Defending                         35                      36  Kylian Mbappe
Physical                          65                      78  Kylian Mbappe

Verdict: Kylian Mbappe edges it over Lionel Messi (91 vs 91 overall, 78.8 vs 77.2 average attribute).
```

The comparison verdict scores each player as `overall × 2 + average of the six attributes`, so all-round players can edge out specialists with the same overall.

## 🗂️ Project structure

```text
fifa-player-database/
├── data/
│   └── raw/
│       └── players.csv          # Player dataset (72 players)
├── docs/
│   ├── RESEARCH_QUESTIONS.md    # 10 research questions + computed findings
│   ├── analysis_guide.md        # How the analysis & Dream Team scoring works
│   └── midterm_revisions.md     # Original coursework notes/screenshots
├── src/
│   ├── main.py                  # Entry point (menu + commands)
│   └── fifa_analysis/
│       ├── data.py              # Player model + CSV loading
│       ├── analysis.py          # Search, compare, rankings, roles, groups
│       ├── dream_team.py        # Formations + Dream Team builder
│       ├── research.py          # Research-question analysis (correlations etc.)
│       └── cli.py               # Command-line interface and menu
├── tests/
│   └── test_analysis.py         # Unit tests (unittest)
├── README.md
└── requirements.txt             # No external libraries required
```

## 🧪 Tests

```bash
python3 -m unittest discover -s tests -v
```

20 tests cover dataset loading (including that the original players are preserved), partial/fuzzy search, club search, top-player filters, comparison, club/nationality analysis, role classification, all four Dream Team formations, budget/youth constraints, manual team building, the research-question functions and error cases.

## 🔬 Research questions

The project answers 10 research questions from its own data — for example:
when do players peak, which stats matter most in each position, which
nationality produces the most elite players, how much formation choice
changes Dream Team quality, and who the hidden gems are. Headline findings
(computed, not guessed): prime years run roughly 22–33 with a peak band at
30–33; defending/passing/shooting are the strongest overall correlates for
defenders/midfielders/attackers; England and Brazil lead on elite (87+)
players; and 3-5-2 / 4-2-3-1 produce the strongest Dream Teams (89.0 average).

Full questions, methods, findings, limitations and future work:
**[docs/RESEARCH_QUESTIONS.md](docs/RESEARCH_QUESTIONS.md)** — regenerate the
numbers any time with `python3 src/main.py research`.

## 📊 Data notes

- The original dataset had 20 players with `name,club,rating`. Those players, clubs and ratings are preserved.
- The dataset now has **72 players** and extra columns: `position`, `nationality`, `age`, and the six basic attributes (`pace`, `shooting`, `passing`, `dribbling`, `defending`, `physical`), added so analysis and Dream Team building have something to work with — including goalkeepers and defenders, which the original data lacked.
- Attribute values are **approximate, FIFA-style sample data** for a coursework/analysis project, not official ratings. Clubs and ages are a snapshot and may not reflect the latest transfers.
- Old CSV files with only `name,club,rating` still load: missing attributes are estimated from the overall rating (overall − 5), as documented in `src/fifa_analysis/data.py`.

## 💡 Future ideas

- Load a full Kaggle FIFA dataset (thousands of players) instead of the sample CSV.
- Chemistry links in the Dream Team (same club/nationality bonuses).
- Charts with matplotlib: rating distributions, club comparisons, age vs overall.
- A small web UI to pick a Dream Team visually on a pitch.
- Player value/wage columns and a real transfer-budget Dream Team mode.
- "Similar players" finder based on attribute distance.

## 🎓 Background

Originally created for the CS251 FIFA Player Database Project. See `docs/midterm_revisions.md` for the original coursework material and `docs/analysis_guide.md` for how the new analysis features work.
