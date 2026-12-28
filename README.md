# Bangkok-dining

A sourced guide to 41 Michelin-listed places to eat in Bangkok (15 starred, 26 Bib Gourmand), as a web page for people and a skill for AI assistants.

## Use the web page

Download the repository and open `index.html`. Nothing to install. Filter by budget, date, meal, area and rating, or search for a dish or street.

## Use the AI skill

Copy `skills/bangkok-dining` into `.claude/skills/` for Claude Code, or upload that folder as a skill in an app that supports skills. Then ask, for example:

> Where can two of us have a starred lunch in Bangkok on Saturday 16 January for under 3,500 baht each?

The assistant searches the data instead of answering from memory. The script:

- compares budgets with the full price, including service and tax
- works out the weekday from a date, and checks lunch and dinner separately
- marks each result as a match or as something to confirm first
- explains why a named place does not fit
- says when a place is not in the data, so the assistant does not make it up

You can also run it yourself with Python 3:

```
python3 skills/bangkok-dining/scripts/find.py --budget 3500 --date 2027-01-16 --meal lunch
```

## How reliable is it?

- Checked on 29 December 2026, using restaurant sites, MICHELIN Guide pages and dated price lists. Restaurants were not contacted directly.
- Opening days and hours for many Bib Gourmand places come from a single third-party list. Each entry shows its sources.
- Where sources disagree, the entry says so.
- No meal price was found for most Bib Gourmand places. They are treated as costing up to 1,000 baht, the guide's rough limit per meal.
- The skill has automated tests for its search rules. It has not been benchmarked against an assistant without the skill.

This is an unofficial guide with no link to the MICHELIN Guide or the restaurants.

## Update it

Edit `skills/bangkok-dining/data/places.json`, then run:

```
python3 tools/build.py
python3 tools/test.py
```

`skills/dining-guide-builder` tells an assistant how to refresh the data or make the same guide for another city.
