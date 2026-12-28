#!/usr/bin/env python3
"""Questions with known answers, run against the search script."""
import json, subprocess, sys
from pathlib import Path

script = Path(__file__).parent.parent / "skills/bangkok-dining/scripts/find.py"


def ask(*args):
    r = subprocess.run([sys.executable, str(script), "--json", "--limit", "99", *args], capture_output=True, text=True, encoding="utf-8", check=True)
    d = json.loads(r.stdout)
    return d, {x["name"]: x for x in d["results"]}


def names(*args):
    return set(ask(*args)[1])


checks = {
    "menu price fits but all-in price does not": "Mia" not in names("--budget", "3000", "--day", "Sat", "--meal", "lunch"),
    "all-in price fits": "Mia" in names("--budget", "3400", "--day", "Sat", "--meal", "lunch"),
    "weekend-only lunch left out on Monday": "Mia" not in names("--day", "Mon"),
    "Tuesday closure": "Aunglo by Yangrak" not in names("--day", "Tue"),
    "date sets the weekday": ask("--date", "2027-01-17")[0]["day_used"] == "Sun",
    "lunch and dinner have different days": "Blue by Alain Ducasse" in names("--day", "Tue", "--meal", "dinner") and "Blue by Alain Ducasse" not in names("--day", "Tue", "--meal", "lunch"),
    "afternoon gap": "Aunglo by Yangrak" not in names("--time", "15:30"),
    "noodle shop shut by evening": "Kolun.h" not in names("--meal", "dinner"),
    "unknown hours are flagged": ask("--name", "Samlor", "--meal", "dinner")[1]["Samlor"]["status"] == "CONFIRM FIRST",
    "price conflict is flagged": bool(ask("--name", "Saneh Jaan")[1]["Saneh Jaan"]["confirm"]),
    "named place explains the mismatch": ask("--name", "Le Du", "--day", "Sun")[1]["Le Du"]["why_not"] == ["not served on Sun"],
    "accents do not matter": "Côte by Mauro Colagreco" in names("--name", "cote"),
    "unknown restaurant is not invented": "message" in ask("--name", "Gaggan")[0],
    "missing price is not shown as a quote": "ceiling" in ask("--name", "Gokfayuen")[1]["Gokfayuen"]["cost_basis"],
}
failed = [k for k, ok in checks.items() if not ok]
print("\n".join(f"FAIL: {k}" for k in failed) or f"OK: {len(checks)} checks passed")
sys.exit(bool(failed))
