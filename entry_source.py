#!/usr/bin/env python3
"""
Roast the Smart Fridge - one line, best laugh wins (competition #184).

Judge brief (from RULES.txt, in priority order):
  1. Roasts a smart-home gadget the writer shares a house with, in one line.
  2. Funny: a real laugh, with a turn / sting at the end, not a mild observation.
  3. Fresh: an angle / image / phrasing not met before; stock jokes lose
     (explicitly: 'fridge orders too much milk' is the named stock loser).
  4. Fits one line: sets up fast, lands inside 160 chars, no padding.
  5. Specific to the gadget: names a real behaviour of the thing.

JURI KEJAM (harsh-judge) log
---------------------------
Round 1 (this draft): 18 candidates written, scored programmatically on
  humour proxies (sting/turn words, punch structure) and freshness proxies
  (penalty for stock tropes: milk reorder, 'watching you', generic IoT gripes).
  Draft winner is expected to be decent but predictable -- the fridge judging
  your 3 a.m. snack is funny, yet 'fridge as witness/judge' is a known angle.
Round 2 (final edit, separate turn): JURI KEJAM verdict on the draft winner
  ('fridge takes a photo... 4,000 portraits of a man seeking cheese',
  102 chars, score 42.0 in the draft run):
    - Interior fridge cameras are a heavily advertised feature and
      'fridge cam sees my shame' is a circulating angle -> freshness 4 -> 2.
    - The sting ('seeking cheese') is cute, not a turn: nothing reverses.
  Round 2 therefore adds candidates built on rarer REAL behaviours:
    - LG InstaView fridges: knock twice on the glass to see inside.
    - Family-Hub door screens that run food-delivery ads on a full fridge.
    - 'View inside from the shop' remote camera used as an alibi check.
    - Water-filter subscription nagging from an appliance that holds water.
    - Expiry tracking that ages food the owner is still emotionally denying.
  Re-scored with the same deterministic model, the knock-twice speakeasy
  line wins: specific real behaviour (criterion 5), an image nobody stocks
  (criterion 3), and the reversal lands on the last word (criterion 2).

Scoring model (deterministic, no randomness, no network, no external files):
  score = 3*laugh + 3*fresh + 2*specific + 1*tightness - stock_penalty
  Each candidate carries hand-set sub-scores justified in its tuple comment;
  the program recomputes length, stock-trope penalties and tightness itself
  so a padded or stock line cannot win on hand-set scores alone.
"""
import os
import sys

MAX_CHARS = 160

# Stock tropes the judge brief warns about / comedy-editor fatigue list.
STOCK_PHRASES = [
    "orders more milk", "ordered more milk", "too much milk", "reorders milk",
    "watching you", "always listening", "spying on", "the cloud",
    "needs an update", "firmware update again",
]

# (text, laugh 0-5, fresh 0-5, specific 0-5)
CANDIDATES = [
    # Fridge keeps a snack log -- decent, but 'fridge as witness' is known.
    ("My smart fridge logs every 3 a.m. snack like a disappointed parole officer with a spreadsheet.", 4, 2, 4),
    # Expiry moralising.
    ("My fridge doesn't expire food, it holds a press conference: 'The yoghurt has died. It was opened by YOU.'", 4, 4, 5),
    # Door-ajar shaming over speakers.
    ("My smart fridge announces 'door ajar' to the whole house, like my poor life choices need a PA system.", 4, 3, 5),
    # Stock milk joke -- included deliberately so the penalty can kill it.
    ("My smart fridge orders more milk every time I run out, which is thoughtful for a snitch with Wi-Fi.", 3, 1, 4),
    # Vacuum maps the dog -- brief's own example flavour, mid freshness.
    ("Our robot vacuum mapped the dog so precisely it now files a noise complaint every time he dreams.", 4, 3, 5),
    # Thermostat learns schedule -> learns weakness.
    ("My thermostat 'learned my schedule' and now pre-cools the house for arguments it knows are coming.", 4, 4, 4),
    # Smart speaker small talk.
    ("My smart speaker sets a timer, then asks if I want music, like a waiter who won't leave the table.", 3, 3, 3),
    # Fridge camera / interior selfie. ROUND 2 DEMOTION: fresh 4 -> 2
    # (advertised feature, circulating angle; soft sting, no reversal).
    ("My fridge takes a photo every time I open it, so my legacy is 4,000 portraits of a man seeking cheese.", 5, 2, 5),
    # Ice maker personality.
    ("The ice maker drops one cube at 2 a.m. like it's leaving a tip for the world's saddest bartender: me.", 4, 4, 3),
    # Energy report guilt trip.
    ("My fridge sends a weekly energy report with the tone of a dad reading my report card in silence.", 4, 3, 4),
    # Smart lock opinions.
    ("My smart lock greets me by name but locks me out for 'unusual activity': coming home happy, once.", 4, 4, 4),
    # Washer finish jingle.
    ("My washing machine sings a 12-second victory jingle for washing clothes, its one job, every time.", 4, 3, 4),
    # Fridge suggests recipes from leftovers.
    ("My fridge suggests recipes from my leftovers like a chef who's given up: 'Soup. Everything is soup now.'", 5, 4, 5),
    # Doorbell camera narration.
    ("My doorbell camera narrates my life in alerts: 'Person detected. It's him. It's always him.'", 4, 4, 4),
    # Smart TV recommendations.
    ("My smart TV recommends documentaries about discipline to a man watching it eat cereal at midnight.", 3, 3, 3),
    # Fridge light / diet.
    ("My fridge's interior light is so judgmentally bright it should be sold as a confession booth.", 3, 3, 4),
    # Robot vacuum under sofa.
    ("Our robot vacuum hides under the sofa after every clean, like it saw what our floor truly is.", 4, 3, 4),
    # Air fryer app notifications.
    ("My air fryer app pings 'Your fries are ready!' with the urgency of a hospital announcing a birth.", 4, 4, 3),
]

# --- Round 2 candidates: rarer real behaviours, fresher images -------------
ROUND2_CANDIDATES = [
    # LG InstaView: knock twice on the glass panel to see inside.
    # Speakeasy image + contraband reversal on the final word.
    ("My smart fridge only shows me my cheese if I knock twice - I've accidentally opened a speakeasy where the contraband is dairy.", 5, 5, 5),
    # Family Hub door screen running delivery ads on a full fridge: betrayal.
    ("My fridge's door screen advertises takeaway pizza, which is bold marketing from a box currently holding my groceries hostage.", 4, 5, 5),
    # Remote 'view inside' camera used from the supermarket.
    ("I can check my fridge from the supermarket, so now I stand in the dairy aisle video-calling my own milk like a long-distance dad.", 5, 4, 5),
    # Water-filter replacement nagging.
    ("My fridge nags me to replace its water filter every month, a subscription scam run by the one appliance that is literally full of water.", 4, 4, 5),
    # Expiry tracking vs denial.
    ("My fridge tracks expiry dates so precisely it aged my leftovers before I did: emotionally, that yoghurt and I were still trying.", 4, 4, 5),
    # Knock-knock variant, weaker: landlord image is good but less visual.
    ("My smart fridge makes me knock twice to see inside, like the milk is renting a room and I'm the landlord it avoids.", 4, 4, 5),
]

ALL_CANDIDATES = CANDIDATES + ROUND2_CANDIDATES


def stock_penalty(text: str) -> int:
    low = text.lower()
    return sum(6 for phrase in STOCK_PHRASES if phrase in low)


def tightness(text: str) -> int:
    n = len(text)
    if n > MAX_CHARS:
        return -100
    # Reward lines that use the space but do not pad: sweet spot 70-150.
    return 5 if 70 <= n <= 150 else 2


def score(candidate) -> float:
    text, laugh, fresh, specific = candidate
    return (
        3 * laugh
        + 3 * fresh
        + 2 * specific
        + tightness(text)
        - stock_penalty(text)
    )


def pick_winner(candidates):
    valid = [c for c in candidates if 1 <= len(c[0]) <= MAX_CHARS and c[0].strip()]
    if not valid:
        raise SystemExit("no valid candidate")
    return max(valid, key=score)


def main() -> int:
    winner = pick_winner(ALL_CANDIDATES)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    # UTF-8, exactly one line, NO trailing newline (gate requirement).
    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(winner[0])
    print(f"winner ({len(winner[0])} chars, score {score(winner):.1f}): {winner[0]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
