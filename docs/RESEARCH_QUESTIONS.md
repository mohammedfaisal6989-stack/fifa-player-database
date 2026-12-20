# Research Questions

This project is not only a player lookup tool — it is a small database that
can answer questions about footballers. This document frames **10 research
questions** suited to a coursework/database project (CS251), explains why each
matters, which data it uses, which code answers it, and how to reproduce the
analysis.

All headline findings below were **computed from the bundled dataset**
(72 players) by running:

```bash
python3 src/main.py research
```

Re-run that command after editing `data/raw/players.csv` and the numbers
update automatically. The implementing code is `src/fifa_analysis/research.py`.

---

## RQ1. How do age and overall rating relate — and when do players peak?

- **Why it matters:** Clubs and scouts care about peak age: signing a player
  before their peak is cheaper; signing after it risks decline.
- **Data used:** `age`, `rating`, `position`.
- **Method:** Pearson correlation between age and overall, plus average
  overall per age band and per position group
  (`research.age_vs_overall`).
- **Reproduce:** `python3 src/main.py research`
- **Finding in this dataset:** The overall age/rating correlation is
  **−0.544**, but that is heavily influenced by the older former stars in the
  original data (e.g. players aged 34+ average 80.08). Average overall is
  almost flat through the prime years — 86.58 (22–25), 86.92 (26–29),
  **87.15 (30–33, the peak band)** — then drops sharply after 34. Goalkeepers
  are the exception: their age/rating correlation is positive (+0.207),
  consistent with keepers peaking later.

## RQ2. Which basic stats are most associated with a high overall in each position?

- **Why it matters:** It tests whether the "overall" rating rewards the right
  skills for each role — e.g. pace for wingers, passing for midfielders,
  defending for defenders.
- **Data used:** the six attributes (`pace`, `shooting`, `passing`,
  `dribbling`, `defending`, `physical`), `rating`, `position`.
- **Method:** Pearson correlation of each attribute with overall, split by
  position group (`research.stat_importance_by_position`).
- **Reproduce:** `python3 src/main.py research`
- **Finding:** The strongest correlate differs by line, exactly as football
  intuition suggests — **defending for defenders (r = 0.648)**, **passing for
  midfielders (r = 0.642)**, and **shooting for attackers (r = 0.862)**,
  followed by dribbling for attackers (r = 0.782).

## RQ3. Which nationality produces the most elite players, and in which positions?

- **Why it matters:** National-team strength and talent pipelines differ by
  country and by position (some nations produce goalkeepers, others wingers).
- **Data used:** `nationality`, `rating`, `position`.
- **Method:** Count players rated 87+ per nationality with a position
  breakdown (`research.elite_by_nationality`); squad-level ranking via
  `python3 src/main.py nations`.
- **Reproduce:** `python3 src/main.py research` and `python3 src/main.py nations`
- **Finding:** **England and Brazil lead with 5 elite (87+) players each**,
  followed by Argentina and France (4 each). Brazil's elite group is
  distinctive: 2 goalkeepers and 2 left-wingers. England's is concentrated in
  attacking midfield (2 CAMs).

## RQ4. What does the optimal Dream Team look like under different formations?

- **Why it matters:** Formation choice is a real tactical decision; this
  quantifies how much it changes team quality with the same player pool.
- **Data used:** `position`, `rating`, six attributes.
- **Method:** The Dream Team builder scores every player for every slot
  (overall + position fit + line-weighted attributes) and picks the best XI
  per formation (`research.formation_comparison`, `dream_team.build_dream_team`).
- **Reproduce:** `python3 src/main.py research`, or individually, e.g.
  `python3 src/main.py dream-team --formation 3-5-2`
- **Finding:** Formation matters, but only slightly at the very top:
  **3-5-2 and 4-2-3-1 both average 89.0 overall**, 4-3-3 averages 88.91 and
  4-4-2 averages 88.73 — a spread of just 0.27. The 3-5-2 wins because it
  fits two elite strikers (Mbappe and Haaland) plus three elite midfielders.

## RQ5. Which clubs have the deepest squads vs. the strongest core?

- **Why it matters:** A strong starting XI wins matches; squad depth wins
  long seasons. The two are not the same thing.
- **Data used:** `club`, `rating`, `position`.
- **Method:** For each club, compare the best-five average with the full
  squad average; the gap measures top-heaviness
  (`research.club_depth_vs_strength`). Clubs are ranked by best-five average
  with missing spots padded, so one superstar cannot outrank a deep squad.
- **Reproduce:** `python3 src/main.py research` and `python3 src/main.py clubs`
- **Finding:** **Manchester City** combine the strongest core (best-five
  90.0) with depth (squad average 89.67, gap only 0.33). PSG are similar
  (89.0 / 88.67). Real Madrid have the most players in the dataset (10) but a
  bigger depth gap (88.2 vs 86.2), suggesting a top-heavy squad in this sample.

## RQ6. How balanced are the top clubs across attack, midfield and defence?

- **Why it matters:** A club can be elite overall yet vulnerable in one line
  (e.g. great attack, weak defence) — balance predicts consistency.
- **Data used:** `club`, `position`, `rating`.
- **Method:** Depth-by-position counts and line averages per club
  (`analysis.group_analysis`, shown by the `clubs` command).
- **Reproduce:** `python3 src/main.py clubs`
- **Finding:** In this sample, Liverpool are the most evenly covered top club
  (attack, midfield, defence and goalkeeper all represented by 87+ players),
  while Barcelona's sample squad is attack-heavy (3 attackers, 1 midfielder,
  1 defender, no goalkeeper in the dataset) — a data-coverage effect as much
  as a football one, which is itself a useful lesson about sample bias.

## RQ7. Which players are underrated relative to their attributes?

- **Why it matters:** "Hidden gems" — players whose underlying stats suggest
  a higher overall — are exactly what data-driven scouting looks for.
- **Data used:** six attributes vs. `rating`.
- **Method:** Rank by (attribute average − overall) relative to the dataset's
  average gap, since overalls normally sit above raw attribute averages
  (`research.underrated_players`).
- **Reproduce:** `python3 src/main.py research`
- **Finding:** **Federico Valverde** is the standout elite hidden gem
  (88 OVR, 84.3 attribute average, relative gap +8.1) — his all-round stats
  argue for an even higher overall. Full-backs Theo Hernandez and Alphonso
  Davies also rank highly, suggesting pace-heavy defenders are undervalued by
  overall ratings in this dataset.

## RQ8. Does overall rating predict a player's role?

- **Why it matters:** Two players with the same overall can play completely
  differently. Role classification tests whether attribute *shape* adds
  information beyond the single overall number.
- **Data used:** six attributes, `position`, `rating`.
- **Method:** Rule-based role classification (Speedster, Playmaker, Finisher,
  The Wall, etc.) applied across the rating range
  (`analysis.classify_role`).
- **Reproduce:** `python3 src/main.py roles --limit 20`
- **Finding:** At 91 OVR the dataset contains a Playmaker (Messi, De Bruyne),
  a Speedster (Mbappe), a Finisher (Haaland) and The Wall (Rodri) — identical
  overalls, four different jobs. Overall alone does not describe how a player
  plays; the attribute profile does.

## RQ9. How strong is the best possible team under constraints (budget / youth)?

- **Why it matters:** Real squad building happens under constraints: transfer
  budgets, homegrown/youth policies, one-club or one-nation rules.
- **Data used:** `rating`, `age`, `club`, `nationality`, `position`.
- **Method:** Re-run the Dream Team builder on filtered pools
  (`dream_team.build_dream_team` with `--max-overall`, `--max-age`,
  `--club`, `--nationality`).
- **Reproduce:**
  ```bash
  python3 src/main.py dream-team --formation 4-4-2 --max-overall 87
  python3 src/main.py dream-team --max-age 26
  ```
- **Finding:** Removing every 88+ superstar still produces an 86.45-average
  XI, and an under-27 team averages 87.45 — the drop from the unrestricted
  88.91 team is small, showing how much elite talent is young or "affordable"
  in this sample. Some constraints are impossible (e.g. a Coventry City-only
  XI, or an under-24 team with no eligible goalkeeper) and the app reports
  that clearly instead of building a broken team.

## RQ10. Which young players (21 and under) project as future stars?

- **Why it matters:** Identifying elite potential early is the core of
  academy and transfer strategy.
- **Data used:** `age`, `rating`, attributes.
- **Method:** Filtered ranking (`top --max-age 21`), then compare attribute
  profiles of the leaders.
- **Reproduce:** `python3 src/main.py top --max-age 21`
- **Finding:** Only 2 players in the sample are 21 or under, led by
  **Lamine Yamal (89 OVR at 18)** — already at an elite overall with 94
  dribbling. The small count also highlights a dataset limitation: a real
  scouting study needs hundreds of youth players.

---

## Limitations

- **Small, hand-picked sample (72 players).** Findings describe this dataset,
  not world football. Several clubs/nations have only 1–2 players, so
  group rankings are sensitive to who was included.
- **Approximate attributes.** The six basic stats are FIFA-style estimates
  added for analysis practice, not official measurements; correlations partly
  reflect how the estimates were assigned.
- **Mixed eras.** The original 20 players include former stars at later-career
  clubs/ratings alongside current elite players, which distorts age analysis
  (see RQ1).
- **Snapshot data.** Clubs and ages change every transfer window; the CSV is
  a fixed snapshot.
- **No performance data.** Goals, assists, minutes, injuries and match
  context are absent, so "quality" here means rating/attributes only.
- **Correlation ≠ causation.** RQ2 shows association between attributes and
  overall, not proof that improving one stat raises a player's true level.

## Future work

1. Replace the sample CSV with a full public FIFA dataset (thousands of
   players) and re-run every research question at scale.
2. Add value/wage columns for a true transfer-budget Dream Team and
   value-for-money research.
3. Add chemistry links (same club/nationality) to Dream Team scoring.
4. Visualise findings (matplotlib): age vs. overall scatter, attribute
   correlation heatmap, club balance charts.
5. "Similar players" finder using attribute distance, to answer
   "who is the next Modric?" style questions.
6. Track multiple seasons to study how ratings evolve with age over time.
