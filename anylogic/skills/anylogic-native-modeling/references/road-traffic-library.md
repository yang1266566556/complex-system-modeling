# Road Traffic Library — object semantics that actually bite

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

Version basis: AnyLogic 8.9 PLE, Road Traffic Library. Only behaviours observed in
real runs are stated as fact; the rest is marked *inferred*.

## Topology objects

### Road
- `ForwardLanesCount` / `BackwardLanesCount` — lanes in each direction.
  `Bidirectional=true` gives both.
- Forward direction = from the first polyline point to the last. For an approach
  leg that means the last point is at the junction.
- **A bidirectional road puts a source and a disposal at the same end.**
  `CarSource` spawns at the forward lane's *start*; `CarMoveTo` disposes at the
  backward lane's *end*. Same location, opposite lanes. When traffic queues at
  that end, the source is blocked and the approach silently starves
  (`known-errors.md#4`).
- Consequence: for anything with real demand, give each direction its **own road
  element**, laterally offset by ≥ 2 lane widths. The legs may stay bidirectional
  (1+1 lanes) — what matters is that a source road never carries a disposal and
  an exit road never carries a source. In practice only the forward lane of each
  leg is used; the backward lane stays empty.

### RoadJunction
- One junction per intersection; the number of legs equals the number of road ends
  attached to it.
- Lane connectors live in a nested `<Presentation>` node **inside** the junction —
  `junc.remove(connector)` fails with "Element is not a child of this node"; use
  `connector.getparent().remove(connector)`.

### LaneConnector
- `SourceId`/`TargetId` reference road IDs; `SourceLane`/`TargetLane` are
  **0-based lane indices**.
- A connector joins the *end* of the source lane to the *start* of the target lane.
  A connector built for lane 0 does not serve lane 1. If cars are placed on lane 1
  they will have no way across, without any error being raised.

### RoadStopline
- `Offset` is measured along the road **from its start point**, not from the end.
  Compute it as `road_length - distance_before_end`.
- `OnForwardSide` selects which approach the line governs.
- `LeftLane` is an **upper bound (lane count)**, not an index: a two-lane approach
  is `LeftLane=2, RightLane=0`, i.e. the covered range is `[RightLane, LeftLane-1]`.
  Copying `Left=2` onto a one-lane road leaves the line covering a non-existent
  lane.

### TrafficLight
- `Duration[]` — one entry per phase.
- `State[]` — a **flat list, line-major**: every consecutive block of *n* values
  (n = number of phases) is one line's timeline. Total = lines × phases.
  **This is the opposite of what the element order suggests.**
- Evidence: across the shipped examples the state count is always lines × phases
  (`Traffic Light` 15×6, `City Square` 13×5, `Border Checkpoint` 7×2,
  `Displaying Traffic Jams` 4×4), and that last model's first four states are
  `GREEN, YELLOW, RED, YELLOW` — one line across four phases, not four lines in
  one phase.
- **Symptom of getting this wrong**: the intersection runs, most approaches work,
  but one axis never receives a green. Written phase-major into a four-line model,
  the engine reads line 2 as `YELLOW, YELLOW, RED, RED` and line 4 as
  `RED, RED, YELLOW, YELLOW` — those two approaches are permanently red, their
  queues spill back and their CarSources stop producing. No Java exception.
- `<Line>` children reference stop-line **IDs**; their order defines the line index
  used by the state blocks.

## Car flow blocks

### CarSource
| Parameter | Note |
|---|---|
| `road` | road **name**, resolved at code generation |
| `rate` + unit | unit is a `RateUnits` value such as `PER_HOUR`; `<Code>` holds the expression, `<Unit>` the unit |
| `laneIndex` | **0-based from the roadside inward**. Out of range → runtime error naming the road |
| `isRandomLane` | `false` + explicit `laneIndex` is the predictable combination |
| `arrivalType` | leave unset; setting it to a bare constant (`RATE`) fails to compile |
| `limitArrivals` | leave unset unless you actually need a cap |

Behaviour to be aware of: **the source is throttled by lane occupancy**. If a car
cannot be placed at the lane start, the source waits — it does not queue an
unbounded backlog, and the demand you configured is *not* the demand that enters.
Always log created vs disposed counts.

### CarMoveTo
| Parameter | Note |
|---|---|
| `road` | target road name |
| `destination` | `self.END_OF_BACKWARD_LANE` when the car uses that road's backward lane; `self.END_OF_FORWARD_LANE` only when the exit road is one-way and points outward |
| `onWayNotFound` | wire this — a routing failure otherwise surfaces as a bare exception |
| `movesTo` | defaults to ROAD; leave it alone unless you need parking/stop-line targets |

### CarDispose
One per exit flow. Put the statistics code here (see below).

## Instrumentation that works

Writing to a file from block action code is the only reliable way to see what the
model is doing when you cannot watch the animation:

```java
carsOut++;
timeInSystemSum += time() - car.startTime;
try {
  java.nio.file.Files.writeString(
      java.nio.file.Path.of("diag.txt"),
      "CREATED t=" + time() + " pos=" + Math.round(car.getX()) + "," + Math.round(car.getY())
        + " src=" + "north_through" + "\n",
      java.nio.file.StandardOpenOption.CREATE,
      java.nio.file.StandardOpenOption.APPEND);
} catch (Exception ex) {}
```

Cautions, both learned the hard way:

1. **APPEND accumulates across runs.** Two runs look like duplicated log lines with
   identical timestamps. Delete the log before every run, or you will misread the
   data.
2. **`catch` hides real failures.** If a write fails you get silence, not an error.
   When counts look impossible, suspect the logger before the model.

The spawn position (`car.getX()/getY()`) is the fastest way to confirm which lane a
car was placed on: compare it against the lane centre you computed.

## What is *not* verified

- Whether a junction with eight legs routes as cleanly as one with four (the
  eight-road rebuild reached static check only).
- Whether `movesTo = PARKING_LOT` with a mid-road parking lot is a viable disposal
  point that avoids the source/disposal collision. Proposed, not tested.
- Multi-lane behaviour with connectors built for every lane. Proposed, not tested.
