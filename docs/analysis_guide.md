# Analysis Guide

How the analysis features in this project work, in plain language.

## The six basic stats

Every player has an overall rating plus six FIFA-style attributes, each 0–99:

| Stat | Meaning |
| --- | --- |
| Pace | Speed with and without the ball |
| Shooting | Finishing quality |
| Passing | Passing accuracy and vision |
| Dribbling | Ball control and beating opponents |
| Defending | Tackling, marking and positioning (for goalkeepers, a rough shot-stopping proxy) |
| Physical | Strength, stamina and aerial presence |

These are approximate sample values for analysis practice — see the README's data notes.

## Player search

Search normalises names (lowercase, accents removed) and scores matches:
exact name first, then names starting with your query, then names containing
it, then fuzzy matches (Python's `difflib`). So `messi`, `Mbappe` and even a
slight typo still find the right player.

## Player comparison

Both players are shown stat by stat with a winner per stat. The verdict uses
one transparent formula:

```text
score = overall × 2 + average of the six attributes
```

## Player roles

Roles are simple rules on the basic stats, checked in order:

- **Shot-Stopper** — goalkeepers
- **Speedster** — pace ≥ 90 and dribbling ≥ 85
- **Playmaker** — passing ≥ 86 and dribbling ≥ 82
- **Finisher** — shooting ≥ 86
- **The Wall** — defending ≥ 85 and physical ≥ 80
- **Deep-Lying Controller** — defending ≥ 78 and passing ≥ 78
- **Dribbling Wizard** — dribbling ≥ 88
- **Powerhouse** — physical ≥ 85
- **All-Rounder** — everyone else (strongest attribute is named)

## Club & nationality rankings

Groups are ranked by the average overall of their **best five** players,
padding missing squad spots with 70. This stops a club with one superstar in
the dataset (e.g. Inter Miami with Messi) from outranking deep squads like
Manchester City or PSG. Each entry also shows squad size, average overall,
best player and depth by line (Goalkeeper / Defence / Midfield / Attack).

## Dream Team builder

Formations: **4-3-3, 4-4-2, 3-5-2, 4-2-3-1**.

For each formation slot, every eligible player gets a slot score:

```text
slot score = overall
           + position fit      (+10 exact position, 0 compatible position, −15 out of position)
           + weighted attributes for that line ÷ 10
```

Attribute weights per line:

- **Goalkeeper:** defending, physical, passing
- **Defence:** defending, physical, pace, passing
- **Midfield:** passing, dribbling, defending, physical
- **Attack:** shooting, pace, dribbling, physical

Scarce slots (goalkeeper, full-backs/wing-backs) are filled first so flexible
players are not wasted early, and no player can be picked twice. Goalkeepers
can only play in goal, and outfield players cannot.

Optional constraints filter the pool before picking:

- `--max-overall N` — budget team, nobody rated above N
- `--max-age N` — youth team
- `--club` / `--nationality` — one club or country (the dataset needs at
  least 11 eligible players covering all positions, otherwise you get a clear
  error instead of a broken team)
- `--manual` — you choose each player; duplicates and unknown names are rejected

The report shows the formation, team average overall, a rating per line
(attack / midfield / defence / goalkeeper) and a captain (highest overall).

## Tests

`tests/test_analysis.py` contains 14 `unittest` tests covering search,
filters, comparison, roles, group analysis and every Dream Team mode:

```bash
python3 -m unittest discover -s tests -v
```
