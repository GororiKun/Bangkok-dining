---
name: bangkok-dining
description: Answers questions about where to eat in Bangkok (Michelin-starred set menus and Bib Gourmand places) by budget, date, time, area or dish, using a sourced data set instead of memory. Use for Bangkok restaurant picks, prices, opening days, or checking whether a named place fits a plan.
---

# Bangkok dining

Look the answer up with `scripts/find.py`. Never state a Bangkok restaurant's price, days or hours from memory.

## Steps

1. Turn the request into filters. If the budget is not in THB, look up today's exchange rate first. Use `--date` when the user gives a date, so the weekday is worked out for you.
2. Run the script from this skill's folder:

```
python3 scripts/find.py --budget 3500 --date 2027-01-16 --meal lunch
python3 scripts/find.py --text noodle --area "Old Town" --time 14:30
python3 scripts/find.py --name "Le Du" --day Sun --budget 5000
```

3. Offer the best three to five matches, `MATCH` before `CONFIRM FIRST`.
4. If web search is available, re-check the price and hours of the places you recommend, preferring the restaurant's own site. If the web disagrees with the data, give both and say which is newer.

If you cannot run scripts, read `data/places.json` and apply the same rules.

## Rules for the answer

- `budget_cost_thb` is what to compare with the budget. For starred menus it is food only, with 10% service and 7% VAT added. Say drinks are extra.
- "Guide ceiling" means the restaurant's price was not found. Say "budget under 1,000 THB", never "costs 1,000 THB".
- A single-dish price is not the cost of a meal. Say it is per dish.
- Pass on every `Confirm` line for a place you recommend.
- Give the price date and at least one source link for each place.
- `NO MATCH` means the place does not fit. Say why instead of recommending it.
- If the script says a place is not in the data set, say so and search the web. The data holds 41 places, not all of Bangkok, so do not call a result "the best" or "the only" one in the city.
- The data does not cover allergies, halal or vegetarian suitability, step-free access, or table availability. Do not guess: tell the user to ask the restaurant.
- Reply in the user's language.
