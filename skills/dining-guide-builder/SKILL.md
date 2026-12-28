---
name: dining-guide-builder
description: Builds or updates a sourced dining data set in the bangkok-dining format, for Bangkok or another city. Use when asked to add restaurants, refresh prices and hours, or make the same guide for a different city.
---

# Build or update a dining guide

Edit `skills/bangkok-dining/data/places.json`, or a copy of the `bangkok-dining` folder for a new city.

## Research

1. Prefer the restaurant's own site, then the official guide page, then dated price lists.
2. Record the month of every price, and whether service and tax are extra.
3. When sources disagree, use the newest official one and describe the conflict in `check`.
4. Use `null` for anything you cannot confirm. Do not fill gaps from memory.
5. Write descriptions in your own words. Do not copy text, photos or code from other sites.

## Fields

| Field | Meaning |
|---|---|
| `award` | `1 star`, `2 stars`, `3 stars` or `Bib Gourmand` |
| `zone`, `area` | Filter group, and the street or building shown to readers |
| `offers[].price` | Menu price in local currency, or `null` |
| `offers[].plus` | `true` if service and tax are added on top |
| `offers[].unit` | `person`, or `dish` for a single-dish price |
| `offers[].days` | Days served, or `null` if unknown |
| `offers[].hours` | Pairs of opening and closing times. Use `null` for an unknown end |
| `offers[].price_asof` | Month of the price, `YYYY-MM` |
| `check` | Something the diner must confirm |
| `sources` | Keys from the `sources` list; at least one |

For a new city, also change `currency`, `surcharge`, `bib_ceiling` and `zones`, plus the wording that names Bangkok, THB, taxes and holidays in `SKILL.md`, `find.py` and `index.html`.

## Finish

Set `checked` to today, then run `python3 tools/build.py` and `python3 tools/test.py`. Compare every changed price and day with its source once more.
