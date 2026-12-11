#!/usr/bin/env python3
"""Restart Required to Update: The Honest One-Line Popup.

Composes candidate popup lines from fragment banks, scores each one on
wit, comedic timing, painful realism, and length, then writes the single
winning line (at most 199 characters) to /output/entry.txt.

The joke being optimised for: the popup finally tells the truth. It does
not pretend the timing is an accident, it does not pretend the choice is
real, and it does not pretend anything will be restored afterwards.
"""

from __future__ import annotations

import itertools
import os
import sys

OUTPUT_PATH = "/output/entry.txt"
MAX_CHARS = 199
# Length bands for length_score(): (minimum length, points), best first.
LENGTH_BANDS = [(150, 10), (120, 6), (90, 3)]


def validate_entry(line: str) -> None:
    """Enforce the brief's hard guarantees before an entry is written."""
    if "\n" in line:
        raise ValueError("entry must be a single line")
    if len(line) > MAX_CHARS:
        raise ValueError("entry exceeds 199 characters")
    if line.strip() != line:
        raise ValueError("no leading/trailing whitespace")

# --------------------------------------------------------------------------
# Fragment banks.
#
# A candidate is opener + timing + choice + consequence. The banks mix
# strong, specific fragments with weaker, generic ones so the rubric has
# something real to discriminate between: specificity should beat filler.
# --------------------------------------------------------------------------

OPENERS = [
    "Restart required to install updates.",
    "Restart required.",
    "Your computer needs to restart.",
    "Please restart your computer soon.",
]

# Timing clauses: the cruelty is the point. The popup chose this moment.
TIMING_CLAUSES = [
    "I waited for 40 unsaved tabs, 2% battery, and 'can you share your screen?'",
    "I waited until you had 40 unsaved tabs and a deadline in nine minutes.",
    "I could have asked at lunch, but you were mid-presentation just now.",
    "Your battery is at 2% and nothing is saved.",
    "This seemed like a convenient time.",
]

# Choice clauses: the fake choice is the oldest lie in the dialog box.
CHOICE_CLAUSES = [
    "Restart now, or restart now?",
    "Restart now, or restart now but with a countdown?",
    "Restart now, or remind me in fifteen minutes?",
    "Restart now, or later?",
]

# Consequence clauses: what it will actually do to you.
CONSEQUENCE_CLAUSES = [
    "I'll reopen nothing and ask again tomorrow.",
    "I'll rearrange your desktop icons as a surprise.",
    "Your tabs may or may not come back.",
    "Everything will be exactly as you left it.",
    "Thank you for your patience.",
]

# --------------------------------------------------------------------------
# Scoring rubric.
#
# Each feature is a (needle, points) pair matched against the lowercased
# candidate. Weights encode the judging criteria directly:
#   wit      - malice admitted out loud, the identical fake choice
#   timing   - the worst possible moment, named specifically
#   realism  - the exact petty damages everyone has actually suffered
# --------------------------------------------------------------------------

WIT_FEATURES = [
    ("i waited", 6),          # the popup confesses it was lying in wait
    ("restart now, or restart now?", 8),  # the choice that is not a choice
    ("countdown", 3),
    ("surprise", 2),
    ("convenient time", -4),  # corporate filler; the honest popup drops it
    ("thank you for your patience", -4),
    ("exactly as you left it", -5),  # a lie, and everyone knows it
]

TIMING_FEATURES = [
    ("share your screen", 8),  # the single most dreaded sentence at work
    ("mid-presentation", 6),
    ("deadline in nine minutes", 6),
    ("2% battery", 5),
    ("at lunch", 3),
]

REALISM_FEATURES = [
    ("40 unsaved tabs", 7),    # a number everyone recognises as their own
    ("reopen nothing", 7),     # session restore, honestly described
    ("ask again tomorrow", 6),  # it will. it always does.
    ("rearrange your desktop icons", 4),
    ("nothing is saved", 3),
    ("may or may not come back", 2),
]


def length_score(line: str) -> int:
    """Reward using the budget; punish both stubby and bloated lines.

    The sweet spot is roughly 150-199 characters: long enough to stack
    three specific pains, short enough to land as one breathless popup.
    """
    n = len(line)
    if n > MAX_CHARS:
        return -1000  # hard disqualifier, filtered out before scoring too
    for minimum, points in LENGTH_BANDS:
        if n >= minimum:
            return points
    return 0


def feature_score(line: str, features: list[tuple[str, int]]) -> int:
    lowered = line.lower()
    return sum(points for needle, points in features if needle in lowered)


def score(line: str) -> dict[str, int]:
    """Return the full rubric breakdown for one candidate line."""
    breakdown = {
        "wit": feature_score(line, WIT_FEATURES),
        "timing": feature_score(line, TIMING_FEATURES),
        "realism": feature_score(line, REALISM_FEATURES),
        "length": length_score(line),
    }
    breakdown["total"] = sum(breakdown.values())
    return breakdown


def compose_candidates() -> list[str]:
    """Build every opener/timing/choice/consequence combination."""
    candidates = []
    banks = (OPENERS, TIMING_CLAUSES, CHOICE_CLAUSES, CONSEQUENCE_CLAUSES)
    for parts in itertools.product(*banks):
        line = " ".join(parts)
        if len(line) <= MAX_CHARS and "\n" not in line:
            candidates.append(line)
    return candidates


def pick_winner(candidates: list[str]) -> str:
    """Deterministically pick the highest-scoring candidate.

    Ties break toward the longer line (more specific pain per popup),
    then alphabetically, so the result never depends on bank ordering.
    """
    if not candidates:
        raise ValueError("no candidate fits within the character limit")
    return max(
        candidates,
        key=lambda line: (score(line)["total"], len(line), line),
    )


def main() -> int:
    candidates = compose_candidates()
    winner = pick_winner(candidates)

    # Hard guarantees required by the brief, checked before writing.
    validate_entry(winner)

    os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    with open(OUTPUT_PATH, "w", encoding="utf-8") as handle:
        handle.write(winner + "\n")

    breakdown = score(winner)
    print(f"candidates considered: {len(candidates)}")
    print(f"winner score: {breakdown}")
    print(f"characters: {len(winner)}")
    print(winner)
    return 0


if __name__ == "__main__":
    sys.exit(main())
