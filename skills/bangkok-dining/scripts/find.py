#!/usr/bin/env python3
"""Search the Bangkok dining data. Standard library only. Run with --help."""
import argparse, datetime as dt, json, unicodedata
from pathlib import Path

G = json.loads((Path(__file__).parent.parent / "data/places.json").read_text(encoding="utf-8"))
DAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
WINDOW = {"lunch": (690, 840), "dinner": (1080, 1230)}  # 11:30-14:00, 18:00-20:30


def mins(t):
    return int(t[:2]) * 60 + int(t[3:])


def fold(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if c.isalnum())


def cost(p, o):
    """All-in THB used for budget checks, and how sure it is."""
    if p["award"] == "Bib Gourmand" and (o["price"] is None or o["unit"] == "dish"):
        return G["bib_ceiling"], "guide ceiling, not a quoted price"
    if o["unit"] == "dish":
        return o["price"], "one dish at the top of the range, not a full meal"
    if o["plus"]:
        return round(o["price"] * G["surcharge"]), "food only, incl. 10% service and 7% VAT"
    return o["price"], "typical spend per person"


def is_open(o, a, b):
    """True, False or None (cannot tell) for being open at some point in a..b minutes."""
    if not o["hours"]:
        return None
    unsure = False
    for s, e in o["hours"]:
        if s and mins(s) > b or e and mins(e) <= a:
            continue
        if s and e:
            return True
        if s is None and mins(e) > b or e is None and mins(s) >= a:
            return True
        unsure = True
    return None if unsure else False


def judge(p, o, q):
    """Reasons an offer fails, and points still to confirm."""
    no, ask = [], []
    c, _ = cost(p, o)
    if q.budget is not None and c > q.budget:
        no.append(f"about {c:,} THB is over {q.budget:,}")
    if q.day and o["days"] is None:
        ask.append("opening days unknown")
    elif q.day and q.day not in o["days"]:
        no.append(f"not served on {q.day}")
    spans = []
    if q.meal:
        spans.append((q.meal, *WINDOW[q.meal]))
    if q.time:
        spans.append((q.time, mins(q.time), mins(q.time)))
    for label, a, b in spans:
        ok = is_open(o, a, b)
        if ok is False:
            no.append(f"not open for {label}")
        elif ok is None:
            ask.append(f"opening hours for {label} not confirmed")
    return no, ask


def hours(o):
    if not o["hours"]:
        return "hours unknown"
    return ", ".join(f"{s or '?'}-{e or '?'}" for s, e in o["hours"])


def show(p, o, no, ask):
    c, basis = cost(p, o)
    menu = o["label"] or "no menu price found"
    if o["price"] and o["plus"]:
        menu += f", {o['price']:,}++ THB"
    elif o["price"] and o["unit"] == "dish" and "-" not in o["label"]:
        menu += f" {o['price']:,} THB"
    elif o["price"]:
        menu += " THB"
    return {
        "name": p["name"], "award": p["award"], "area": f"{p['area']} ({p['zone']})", "food": p["food"],
        "menu": menu, "budget_cost_thb": c, "cost_basis": basis, "price_as_of": o["price_asof"],
        "days": " ".join(o["days"]) if o["days"] else "unknown", "hours": hours(o),
        "status": "NO MATCH" if no else "CONFIRM FIRST" if ask or p.get("check") else "MATCH",
        "why_not": no, "confirm": ask + ([p["check"]] if p.get("check") else []), "note": p.get("note"),
        "sources": [f"{G['sources'][k]['name']} {G['sources'][k]['url']}" for k in p["sources"]],
    }


def main():
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("--budget", type=int, help="most each person will pay, THB, all-in, food only")
    a.add_argument("--day", type=str.title, choices=DAYS)
    a.add_argument("--date", type=dt.date.fromisoformat, help="YYYY-MM-DD; sets --day")
    a.add_argument("--meal", choices=WINDOW)
    a.add_argument("--time", help="HH:MM, 24-hour")
    a.add_argument("--area", help="zone or street, e.g. Sukhumvit")
    a.add_argument("--award", choices=["star", "bib"])
    a.add_argument("--text", help="word in the name, food or area, e.g. noodle")
    a.add_argument("--name", help="look up one restaurant and explain any mismatch")
    a.add_argument("--sort", choices=["low", "high"], default="low")
    a.add_argument("--limit", type=int, default=8)
    a.add_argument("--json", action="store_true")
    q = a.parse_args()
    if q.time:
        try:
            q.time = dt.datetime.strptime(q.time, "%H:%M").strftime("%H:%M")
        except ValueError:
            a.error("--time must be HH:MM")
    if q.date:
        if q.day and q.day != DAYS[q.date.weekday()]:
            a.error(f"{q.date} is a {DAYS[q.date.weekday()]}, not {q.day}")
        q.day = DAYS[q.date.weekday()]
    hits, missed, found = [], [], False
    for p in G["places"]:
        blob = fold(" ".join([p["name"], p["food"], p["area"], p["zone"]]))
        if q.name and fold(q.name) not in fold(p["name"]):
            continue
        if q.text and fold(q.text) not in blob or q.area and fold(q.area) not in fold(p["area"] + p["zone"]):
            continue
        if q.award and (q.award == "bib") != (p["award"] == "Bib Gourmand"):
            continue
        found = True
        rows = [show(p, o, *judge(p, o, q)) for o in p["offers"]]
        good = [r for r in rows if r["status"] != "NO MATCH"]
        if good:
            hits += sorted(good, key=lambda r: r["budget_cost_thb"])[: None if q.name else 1]
        elif q.name:
            hits += rows
        else:
            missed.append(f"{p['name']}: " + " / ".join("; ".join(r["why_not"]) for r in rows))
    hits.sort(key=lambda r: r["budget_cost_thb"] * (1 if q.sort == "low" else -1))
    # Fully matching places come before ones that need a call, whatever the sort.
    hits.sort(key=lambda r: ["MATCH", "CONFIRM FIRST", "NO MATCH"].index(r["status"]))
    age = max(0, (dt.date.today() - dt.date.fromisoformat(G["checked"])).days)
    out = {"data_checked": G["checked"], "data_age_days": age, "day_used": q.day, "total": len(hits),
           "results": hits[: q.limit], "left_out": missed}
    if not found:
        out["message"] = "Not in this data set. Say so and search the web; do not answer from memory."
    if age > 90:
        out["warning"] = "Data is over 90 days old. Re-check prices and hours on the web."
    if q.date and (q.date.month, q.date.day) in {(12, 24), (12, 25), (12, 31), (1, 1), (4, 13), (4, 14), (4, 15)}:
        out["holiday_warning"] = "Festive date: special menus or closures are likely. Confirm with the restaurant."
    if q.json:
        print(json.dumps(out, ensure_ascii=False, indent=1))
        return
    print(f"Data checked {G['checked']} ({age} days ago). Day: {q.day or 'any'}. {len(hits)} result(s), showing {min(len(hits), q.limit)}.")
    for k in ("message", "warning", "holiday_warning"):
        if k in out:
            print("!", out[k])
    for r in out["results"]:
        print(f"\n[{r['status']}] {r['name']} | {r['award']} | {r['area']}\n  Food: {r['food']}\n  Menu: {r['menu']}"
              + (f" (as of {r['price_as_of']})" if r["price_as_of"] else "")
              + f"\n  Budget cost: {r['budget_cost_thb']:,} THB ({r['cost_basis']})\n  Open: {r['days']} | {r['hours']}")
        for k, t in (("why_not", "Does not fit"), ("confirm", "Confirm")):
            for x in r[k]:
                print(f"  {t}: {x}")
        if r["note"]:
            print("  Note:", r["note"])
        for s in r["sources"]:
            print("  Source:", s)
    if missed and len(hits) < 4:
        print("\nLeft out:", *missed[:10], sep="\n  ")


if __name__ == "__main__":
    main()
