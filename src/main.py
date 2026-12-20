"""Entry point for the FIFA Player Database & Analysis app.

Run from the repository root:

    python3 src/main.py                 # interactive menu
    python3 src/main.py search Messi    # search a player
    python3 src/main.py dream-team --formation 4-3-3
    python3 src/main.py --help          # all commands

The original version of this file loaded ``../data/raw/players.csv`` relative
to the current folder and offered Search Player / Search Club / Show Top
Players. Those features still exist (menu options 1-3); the analysis features
live in the ``fifa_analysis`` package next to this file.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from fifa_analysis.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
