"""Acceptance check for the LinkedIn draft editor. Run: python3 test_linkedin.py (makes one real claude call)."""
import difflib
import re

from newsletter_app import linkedin_edit

DRAFT = """Last week we reviewed 212 supplier files against our checklist.

Only 9 were complete enough to survive an audit. The rest had a spreadsheet and a consultant's PDF from 2024.

The due diligence ask from lenders is coming whether you're ready or not. If your supplier data is stale the day it's delivered, it's not data, it's a liability.

What does your lender ask for today?"""

TAGS = {"repo-strategy", "repo-voice", "repo-repost", "humanizer", "fold", "hook-last", "short-hook", "early-engagement", "practitioner"}

r = linkedin_edit(DRAFT, quirks=True)
hooks = r["hooks"]
words = lambda s: re.findall(r"\w+", s.lower())
assert difflib.SequenceMatcher(None, words(DRAFT), words(r["edited"])).ratio() > 0.75, "edit too heavy"
sents = lambda s: len(re.findall(r"[.!?](?:\s|$)", s))
assert sents(r["edited"]) <= sents(DRAFT) + 1, "edit added new sentences"  # +1: edits may split a sentence
assert "212" in r["edited"] and "checklist" in r["edited"], "facts altered"
assert len(hooks) >= 3 and len({h["hook"] for h in hooks}) == len(hooks), "need 3+ distinct hooks"
assert len({h["pattern"] for h in hooks}) >= 3, "hook patterns not distinct"
assert all(len(h["hook"]) <= 140 and h["why"] and h["source"] in TAGS for h in hooks), "hook over 140 / missing rationale / bad source"
assert r["restructure"], "no restructure"
assert "—" not in r["edited"], "em dash"
print("PASS\n", r["edited"], *[f"\n- {h['hook']} [{h['source']}]" for h in hooks], sep="\n")
