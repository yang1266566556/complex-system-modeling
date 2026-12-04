# Verification status — what you may and may not claim

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

This file exists because the rest of the skill mixes hard-won facts with educated
guesses. Check here before repeating a claim.

Legend: **L1** static check passed · **L2** IDE opened · **L3** compiled ·
**L4** ran · **U** unverified inference.

## Counter-example: static pass, IDE fail

The strongest lesson in this skill came from a real failure.

| What | Result |
|---|---|
| `inspect_model.py` on the file | clean, full object inventory |
| `validate_references.py` | 0 findings |
| `check_portability.py` | 0 findings |
| IDE open | **`Index -1 out of bounds for length 0`** |

Cause: every `<Road>` had a 2-point `<Points>` list. AnyLogic converts the list into
segments, gets 0, and calls `ArrayList.remove(-1)`. A scan of 525 shipped models
shows road point counts of 6/9/12/15/… and connector counts of 6/9/12 — never 2.

**Rules that follow**

1. Never author a `<Points>` list. Deep-copy an existing road/connector and change
   only `X`/`Y` (translation) plus `Name`/`Id`/`SourceId`/`TargetId`.
2. L1 clean means "no reference errors", nothing more. It is not evidence of L2.
3. Capture the stack trace from the IDE log before theorising. The message alone was
   ambiguous; the frame `Road.setPointList` was what identified the cause.

## Verified facts (safe to rely on)

| # | Claim | Level | Evidence |
|---|---|---|---|
| 1 | Lane indices are 0-based, counted from the roadside inward | L4 | runtime error text, then a successful run |
| 2 | `RoadStopline.LeftLane` is an upper bound (count), not an index | L4 | two-lane model ran with `Left=2, Right=0` |
| 3 | Plain variables read `<Properties><InitialValue>`, parameters read `<DefaultValue>` | L4 | `rateNorth=0` bug, then correct counts |
| 4 | Moving `<Points>` out of schema position makes the file unopenable (`Index -1 out of bounds`) | L2 | reproduced, then fixed by in-place insert |
| 5 | `END_OF_FORWARD_LANE` is invalid as a destination for a car on the target road's backward lane | L4 | runtime route error |
| 6 | TrafficLight `State` is **line-major** (states = lines × phases) | L4 | shipped-example counting + a running model that reproduced the failure |
| 7 | `StopOption` takes human-readable strings; `Never` means no automatic stop | L1 | 800+ shipped examples scanned |
| 8 | AnyLogic ignores on-disk `.alp` edits while the model is cached in its workspace | L4 | identical results to 13 decimals across three "new" runs |
| 9 | `ExperimentSimulation.run()` cannot be driven headlessly on PLE | L4 (negative) | 4/4 failure modes reproduced |
| 10 | A failing dynamic `ShapeText` expression blanks the whole animation layer | L4 | red banner, then normal render after removal |
| 11 | A source is throttled by lane occupancy; configured demand ≠ entered demand | L4 | created counts far below configured rates |
| 12 | Lane connectors must exist for the lane the cars are actually placed on | L4 | lane-1 placement with lane-0 connectors starved the source |

## Verified as a *problem*, fix not yet confirmed by a run

| # | Claim | Level | Note |
|---|---|---|---|
| 13 | On a bidirectional road the source spawn and the disposal end coincide, and the two approaches of an axis deadlock each other | L1 + L4 symptom | the deadlock itself is inferred from the counters; the eight-road split that should fix it is only L1 |

## Unverified inferences (do not state as fact)

| # | Inference | Why it is unverified |
|---|---|---|
| 14 | A junction with eight legs routes as reliably as one with four | never opened in the IDE |
| 15 | `movesTo = PARKING_LOT` with a mid-road parking lot is a workable disposal point | proposed, never built |
| 16 | Multi-lane approaches work once every lane has connectors | proposed, never built |
| 17 | `laneIndex=1` on a two-lane road places cars on the second lane (not the first) | consistent with the error message, never confirmed visually |

## Deliberately out of scope

- Pedestrians / non-motorised users (Pedestrian Library crossings were removed from
  this project's lineage and never re-added).
- Left-turn protected phases.
- Multi-lane channelisation.
- Any claim that the model reproduces real geometry or real demand of a specific
  intersection. The geometry descends from a shipped example; the demand descends
  from a news-reported hourly total, scaled to fit the model's capacity.

## How to promote an entry

1. Reproduce it at the next level up (e.g. U → L1 → L4).
2. Add the evidence line: file name, command, observed output.
3. Move the row into "Verified facts" and note the promotion in `CHANGELOG.md`.
