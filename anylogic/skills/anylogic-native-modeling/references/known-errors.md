# Known errors — symptom → cause → fix

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

Every entry below was hit for real while building an 8-road intersection model on
AnyLogic 8.9 Personal Learning Edition (8.9.9). Verification level is stated per
entry. Treat unverified entries as hypotheses.

---

## 1. Model refuses to open: `Index -1 out of bounds for length 0`

**This message has two different causes. Check the stack trace before assuming.**

### 1a. Road point list is too short (confirmed by stack trace)

**Stack trace fingerprint**

```
java.lang.IndexOutOfBoundsException: Index -1 out of bounds for length 0
  at java.util.ArrayList.remove(ArrayList.java:504)
  at ...markup.SegmentModelImpl.updateSegmets(SourceFile:57)
  at ...markup.road.Road.setPointList(SourceFile:201)
  at com.anylogic.serialization.n.hk(SourceFile:8027)
```

**Cause** — a `<Road>` whose `<Points>` contains only 2 points. AnyLogic converts the point
list into "segments"; 2 points yield 0 segments, and `updateSegmets` then calls
`ArrayList.remove(-1)`.

**Evidence** — a scan of 525 shipped models: every `<Road>` has 6, 9, 12, 15, … points
(never 2); every `<LaneConnector>` has 6, 9 or 12. The encoding is not a plain polyline:
a straight six-point road looks like

```
(0,0) (25,0) (25,0) (254.331,0) (229.331,0) (229.331,0)
```

i.e. it carries curve handles. **Do not author point lists by hand.**

**Fix** — never synthesise a `<Points>` list. To create or move a road, deep-copy an
existing same-orientation road and change only `X`/`Y` (a translation) plus `Name`/`Id`.
The point list stays structurally valid because it is copied verbatim. Same rule for
`<LaneConnector>`: copy an existing one, change `SourceId`/`TargetId`/`X`/`Y`.

**Status** — L2 verified (stack trace captured from a real failed open).

### 1b. Element moved out of its schema position (unconfirmed)

**Symptom** — same message, but the stack trace does **not** mention `Road.setPointList`.

**Hypothesis** — a `<Points>` element was appended after `<Presentation>` instead of
replaced in place, so the loader indexed an empty child list.

**Status** — unverified. No stack trace was captured for this variant; it may be the same
cause as 1a. Keep the "replace in place" rule anyway, it costs nothing.

## 2. `Lane index specified in <carEnter> block exceeds the number of lanes`

**Full message** — `Lane index specified in <carEnter> block exceeds the number of
lanes on road <road1>. Indexing starts from lane 0, closest to the roadside.`

**Cause** — `laneIndex` on a `CarSource` was `1` on a one-lane road.

**Fix** — lane indices are **0-based, counted from the roadside inward**. One lane
per direction → `laneIndex = 0`.

**Consequence to remember** — with two forward lanes, `laneIndex = 1` is legal but
points at the second lane. If the lane connectors were only built for lane 0, cars
placed on lane 1 have no way across the junction and the source silently starves.

**Status** — L4 verified (error reproduced, fix ran).

---

## 3. `Route to the specified destination cannot be found`

**Symptom** — runtime exception naming a `CarMoveTo` block:
`root.to_west_right: Route to the specified destination cannot be found`.

**Cause** — the block's `destination` was set to `self.END_OF_FORWARD_LANE` while
the car travels on the target road's **backward** lane. The forward lane's end is
behind the car, so no route exists.

**Fix** — match the destination to the lane the car actually uses:
`END_OF_BACKWARD_LANE` for a car entering a bidirectional road's backward lane;
`END_OF_FORWARD_LANE` only when the exit road is one-way and points outward.

**Status** — L4 verified (error reproduced, corrected version ran).

---

## 4. Sources silently stop producing cars (no error at all)

**Symptom** — the simulation runs, some approaches generate traffic, others emit
2–10 vehicles and then nothing for the rest of the run. No exception, no
`onWayNotFound` callback, `carsOut` roughly equals the number created.

**Cause** — on a **bidirectional** road, the forward lane *starts* and the
backward lane *ends* at the same physical location. `CarSource` spawns at the lane
start; `CarMoveTo` disposes at the lane end. Cars arriving on the backward lane
block the source on the forward lane, and the two approaches of one axis deadlock
each other. Which approach starves depends on which one is busier.

**Fix** — separate the directions into distinct road elements (eight one-way
roads: four entry legs carrying sources, four exit legs carrying disposals),
offset laterally by at least two lane widths.

**Status** — L1 static (structure built and checked); the fix has **not** been
confirmed by a run at time of writing. See `verification-status.md`.

---

## 5. A variable is silently zero

**Symptom** — a `PlainVariable` such as `rateNorth` reads `0` at startup even
though the `.alp` "obviously" sets it. Sources therefore generate nothing.

**Cause** — the value was written into `<Properties><DefaultValue>`. For a
**plain variable** AnyLogic reads `<InitialValue>`; `DefaultValue` is for
`Parameter` elements.

**Fix** — write the initial value to `Properties/InitialValue/Code`. Keep
`DefaultValue` in sync only if you also want it visible in the properties panel.

**How to catch it** — log the variable at t=0 from the agent's startup code:
`Files.writeString(Path.of("boot.txt"), "rate=" + rateNorth)`.

**Status** — L4 verified (fixed the "no cars at all" bug).

---

## 6. `RATE cannot be resolved to a variable` (8 compile errors)

**Symptom** — one error per car block, e.g. `src_east_through: RATE cannot be
resolved to a variable`.

**Cause** — an enum-valued block parameter was written as a bare constant name in
the `.alp` (`<Code>RATE</Code>`). The code is emitted inside the block's setup
method where the constant is a member, not a local.

**Fix** — either leave the parameter unset (the default is usually correct) or
write the qualified form `self.RATE`. Do not guess: check the generated
`setupParameters_<block>_xjal` method in `<model>_BUILD/src.generated/` to see how
AnyLogic itself emits it.

**Status** — L3 verified (compile error reproduced, removing the override fixed it).

---

## 7. Blank animation with a red banner

**Symptom** — the run window renders nothing but a red banner:
`绘制动画时发生错误 可能是由动画图形的动态属性引起的`
("error while drawing the animation, possibly caused by dynamic shape properties").

**Cause** — a `ShapeText` whose `<Text>` was a `<Text Class="CodeValue">`
expression that failed at render time. One bad dynamic shape takes down the whole
animation layer, so the model looks empty even though it is running.

**Fix** — remove or simplify dynamic text shapes. Put read-outs in the experiment
log or a file instead.

**Status** — L4 verified.

---

## 8. Stale model: edits on disk are ignored

**Symptom** — you change the `.alp`, the user runs it, and the result is
*byte-identical* to the previous run (same `simTime` to 13 decimal places). Build
output in `<model>_BUILD/src.generated/` still shows the old values.

**Cause** — AnyLogic keeps the model in its workspace and restores it on reopen.
Replacing the `.alp` on disk does not force a reload.

**Fix / rule** — write each iteration to a **new filename** (`model_v7.alp`,
`model_v8.alp`). A new filename forces a new workspace project and a fresh build.
Always confirm the build actually changed:

```bash
grep -c "the_new_value" "$WORKSPACE/<model>_BUILD/src.generated/<pkg>/Main.java"
```

**Status** — L4 verified (this cost three wasted test cycles).

---

## 9. Headless run: `Invalid start location for AnyLogic Runtime`

**Symptom** — `ExperimentSimulation.run()` throws this and exits 0. When it does
start (roughly 1 in 4 attempts), `engine.getState()` becomes `RUNNING` but
`engine.getTime()` stays `Infinity` and nothing advances.

**Cause** — the experiment expects a GUI host; `Engine.start(root)` alone does not
drive the event loop.

**What was tried and failed** — a dynamic-proxy `IExperimentHost` (occasionally
starts, never advances), `engine.start(root)` + `engine.run()`, manual
`engine.step()` loops, placing `<modelname>.alp` in the working directory.

**Conclusion** — do not promise headless execution on PLE. Either the user runs
it, or the deliverable is static-only.

**Status** — verified negative result.

---

## 10. Database init error: `DBDescriptor cannot be cast to TableDataImporter`

**Symptom** — on startup, `Error during database initialization`.

**Cause** — a zero-byte `DBDescriptor.java` compiled to a stub class that the
engine then tried to use, because `model.properties` still declared
`DB_DESCRIPTOR_CLASS`.

**Fix** — for models with no database, remove the `DB_DESCRIPTOR_CLASS` line from
`model.properties` and delete the stub class from the build output.

**Status** — L4 verified (headless only; not re-tested in the IDE).

---

## 11. Run window empty, no error

**Symptom** — the simulation window opens but the canvas is blank.

**Cause** — either the `<Areas>` block was stripped (the window has no view area
to draw into), or the startup code calls `view3D.navigateTo()` on a machine
without WebGL.

**Fix** — keep the `<Areas>` elements; point the startup code at the 2D view
(`view2D.navigateTo()`), or delete the navigate call.

**Status** — L4 verified on the source machine.

## 12. One approach never gets a green light

**Symptom** — the model opens and runs, most approaches flow, but one axis sits on
red (or red/yellow) forever. Its queue backs up to the entry and its `CarSource`
stops producing after a handful of vehicles. No exception is thrown, so it looks
like a source or routing problem.

**Cause** — `TrafficLight` `<State>` values are stored **line-major**, not
phase-major. A four-line, four-phase light needs 16 values arranged as
`line1[phase1..4], line2[phase1..4], …`. Writing them as
`phase1[line1..4], phase2[line1..4], …` makes the engine read:

| line | values it actually reads | result |
|---|---|---|
| 1 | GREEN, GREEN, RED, RED | green |
| 2 | YELLOW, YELLOW, RED, RED | **never green** |
| 3 | RED, RED, GREEN, GREEN | green |
| 4 | RED, RED, YELLOW, YELLOW | **never green** |

**Diagnosis** — count the states: they must equal lines × phases. Then look at the
first block of `n` values in a shipped example; it is one line's timeline
(`GREEN, YELLOW, RED, YELLOW`), not one phase across lines.

**Fix** — reorder the flat list:
`new[line * phases + phase] = old[phase * lines + line]`.

**Status** — L4 verified (symptom reproduced on a running model; the shipped-example
counting and the per-line reading above match the observed pattern exactly).
