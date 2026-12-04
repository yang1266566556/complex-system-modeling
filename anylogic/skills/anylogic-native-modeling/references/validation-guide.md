# Validation guide

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

## Why this file exists

A model that lxml can parse is not a model that AnyLogic can open; a model that
opens is not a model that compiles; a model that compiles is not a model whose
traffic actually flows. Most of the wasted effort in this project came from
collapsing those distinctions.

## Levels

| Level | Name | Evidence required | Who can produce it |
|---|---|---|---|
| L0 | parsed | `scripts/inspect_model.py` runs, object inventory printed | agent |
| L1 | static | `validate_references.py` and `check_portability.py` exit 0 | agent |
| L2 | opens | IDE opened the file with no error dialog | user |
| L3 | compiles | AnyLogic built it; error list empty | user |
| L4 | runs | simulation reached the configured stop time; counters moved | user |
| L5 | editable | user selected an object, changed a property, saved, reopened | user |
| L6 | portable | opened from another directory/machine with resources intact | user |

Only L0/L1 can be self-certified by an agent without GUI access. Everything from
L2 up needs a human or working GUI automation — say so explicitly.

## Recording rules

- Record **what was run**, not what was intended: exact file name, exact command,
  exact AnyLogic version, exact error text.
- A failed attempt is data. Log the error signature verbatim; it is what makes
  `known-errors.md` useful.
- Never paste a screenshot you did not take, a log you did not capture, or a
  result you did not observe.
- If a run produced numbers, record the raw counters, not just the derived metric:
  created, disposed, still in network, and the demand that was configured.
  A discrepancy between configured demand and created count is a finding, not
  noise — it usually means sources are being throttled.

## Per-stage checklist

```
[ ] backup taken (copy, not move) before editing
[ ] one object group changed
[ ] inspect_model.py  -> inventory looks as intended
[ ] validate_references.py -> 0 findings
[ ] check_portability.py   -> 0 findings
[ ] NEW file name written (never overwrite the previous version)
[ ] user opened it (L2)
[ ] user compiled it (L3)
[ ] user ran it to the stop time (L4)
[ ] counters reconciled: created = disposed + in-network
[ ] outcome logged in the project's docs/VALIDATION.md
```

## Metric definitions that must accompany any result table

- **Demand** — vehicles/hour *configured* at the source.
- **Entered** — vehicles actually placed into the network (source `onExit`).
  If entered < demand, say so; the source is throttled.
- **Disposed** — vehicles that completed their trip.
- **In network at end** — created − disposed.
- **Mean time in system** — Σ(disposal time − entry time) / disposed. This is
  **not** delay; delay needs a free-flow reference travel time.
- **Queue length** — undefined unless you state the speed threshold, the unit and
  the sampling rule. Do not report a queue metric without all three.

## Comparison rules

- Same demand, same simulated duration, same warm-up rule, same random seed set
  for every scenario. Otherwise the difference you measure is not the difference
  you claim.
- Scaling demand down to fit a capacity limit is allowed **as a modelling
  decision**, but then the absolute Webster/theoretical figures computed from the
  original demand no longer describe the model. Either recompute them from the
  scaled demand, or state plainly that only the relative ranking is being compared.
- Do not claim an optimisation benefit that exists only because demand was reduced.
