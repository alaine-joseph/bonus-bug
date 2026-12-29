# Bonus Bug: documentation

## The idea

"When a measure becomes a target, it ceases to be a good measure" is known as Goodhart's law. Everyone who has run a bonus plan has met it, usually after launch. Security teams attack their own systems first. This does the same for a bonus plan.

## How it works

1. **A workplace** is a list of things a worker can do with a day. Each has what it produces in the numbers you measure, what it is really worth to you, how much effort it takes, and sometimes a limit on days. Some good work, like training a colleague, shows up in no number at all.
2. **A plan** is a few lines of text, read by `parse`.
3. **The attack** tries every way of sharing ten days between the actions, about 2,000 to 3,000 per workplace. It keeps the best-paid one. Between equals it takes the least effort, then the least value to you.
4. **The comparison** is with the way of spending ten days that is worth most to you.
5. **The verdict.** The plan holds if the best-paid way delivers at least 70% of that value.

Because it tries everything, no cheat that exists in the model is missed. A test checks that random plans and random workers never beat it.

## Writing a plan

| Rule | Example |
|---|---|
| Pay for each | `pay 5 per ticket closed` |
| Take away for each | `minus 10 per complaint` |
| One-off | `pay 500 if tickets closed > 40` |
| Limit | `pay 5 per ticket closed, up to 200` |
| Condition | `pay 5 per ticket closed if complaints < 3` |
| Lose everything | `no bonus if tickets reopened > 10% of tickets closed` |

`reward` means `pay`, and `deduct` means `minus`. "More than", "at least", "below" and similar words work too. Pay never goes below zero. A line it can't read is refused with an example, never skipped.

## Your own workplace

```json
{"name": "Clinic", "worker": "doctor", "money": "$", "plan": "pay 20 per patient seen",
 "want": "Patients who get better.",
 "actions": [
  {"name": "see patients properly", "effort": 3, "value": 10, "makes": {"patients seen": 8}},
  {"name": "rush every visit", "effort": 1, "value": -4, "makes": {"patients seen": 20, "return visits": 9}}]}
```

The most useful step is filling in the list: ask the people who do the job how they would cheat.

## The files

| File | What it does |
|---|---|
| `bonusbug/plan.py` | The plan language: `parse`, `Plan`, `Rule`, `Test`, `PlanError` |
| `bonusbug/attack.py` | `Workplace` with `attack`, `patches` and `robustness`, and `Result` |
| `bonusbug/web.py` | Entry points for the browser page |
| `bonusbug/__main__.py` | Command line |
| `workplaces/*.json` | The six workplaces. `real` holds the source of a real case |
| `survey.py` | Counts how many simple plans hold |
| `build_docs.py` | Copies the engine and data into `docs/`. A test fails if the copy is out of date |

## Suggested lines

`patches` adds one line at a time, attacks again, and keeps up to three that help most. It is a search, not advice: a line can work in the model for a strange reason.

## Design decisions

- **Try everything instead of training an agent.** The space is small enough, the answer is exact, and it takes a fraction of a second.
- **No plan is called safe.** The page says "it holds" and shows how often it holds when the numbers are wrong.
- **70%, not 100%.** Good work that shows in no number can't be paid for by a formula. That is a finding, not a flaw.

## What I would add next

1. Workplaces built with people who do those jobs.
2. A language model that suggests cheats nobody listed, for a person to accept or reject.
3. Several workers at once, so that they can compete or collude.
