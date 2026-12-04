# ALP / ALPX file format notes

> Inherited handoff evidence, not an independent C0 pass. Read [C0 tool boundaries](codex-tool-boundaries.md) first. Treat uncorroborated historical claims as hypotheses and verify them on the target IDE before use.

Version basis: AnyLogic 8.9 Personal Learning Edition (8.9.9). Everything here was
observed in real files; anything inferred is labelled.

## Container

- **`.alp`** — a single UTF-8 XML file. Verified.
- **`.alpx`** — the main file of the multipart model; keep the sibling `_alp` directory and resources. [Official format description](https://www.anylogic.help/anylogic/ui/model-formats.html). *Not exercised in this project.* Do not switch
  formats unless the target version's IDE has been shown to save and reopen the
  converted file.

## Top-level skeleton (verified)

```
<Model>
  <Name>Display name</Name>            <!-- NOT the project/model name, see below -->
  <ActiveObjectClasses>
    <ActiveObjectClass> ... </ActiveObjectClass>   <!-- Main, Car, ... -->
  </ActiveObjectClasses>
  <Experiments>
    <SimulationExperiment> ... </SimulationExperiment>
  </Experiments>
  <ModelResources>
    <Resource><Id/><Path/><ReferencedFromUserCode/><Location>FILE_SYSTEM</Location></Resource>
  </ModelResources>
</Model>
```

**Model name trap.** `Model/Name` is only the display string. The name AnyLogic
actually uses — the one in `Simulation.setName("X : Simulation")` and in the
headless start-location check — is the **project name**, which comes from the
`.alp` file name / workspace project. Two files with different `Model/Name` but
the same file name behave identically; the same `Model/Name` under two file names
produces two different projects.

## Element order is part of the schema

AnyLogic indexes children positionally. Observed orders (do not reorder):

```
Road:        Id, Name, X, Y, Label, PublicFlag, PresentationFlag, ShowLabel,
             DrawMode, Z, DelimiterWidth, RoadDelimiterColor, RoadDelimiterMaterial,
             ForwardLanesCount, Bidirectional, BackwardLanesCount, Points, Presentation

LaneConnector: Id, Name, X, Y, Label, PublicFlag, PresentationFlag, ShowLabel,
             DrawMode, Z, Points, SourceLane, TargetLane

RoadStopline:  Id, Name, X, Y, Label, PublicFlag, PresentationFlag, ShowLabel,
             DrawMode, Offset, OnForwardSide, LeftLane, RightLane, Junction, ...
```

Replacing an element must happen **in place** (`el.insert(index, new)`) — appending
produces a file the IDE refuses to open. See `known-errors.md#1`.

## Coordinates

- Shape positions are relative to their parent (`X`/`Y` of the containing
  `RoadNetwork` or agent).
- `<Points><Point><X/><Y/></Point>...</Points>` is a polyline in the parent frame.
- Road polylines inherited from example models frequently contain **arc control
  points** and even non-monotonic segments (e.g. `262.7 → 237.7 → 287.7`). They
  are valid for rendering but were never exercised by vehicles in the example they
  came from. Prefer replacing them with plain two-point segments when the road is
  meant to carry traffic.

## IDs and references

- `<Id>` is a numeric string, unique per model.
- Cross-references use attributes, not child elements:
  `<LaneConnector SourceId="1794000000034" TargetId="1794000000066">`.
- `<TrafficLight><Line>1794...</Line>...</TrafficLight>` references stop-line IDs.
- Never copy an ID from another model. Regenerate and keep uniqueness.

## Text content

- Names and code are usually wrapped in CDATA:
  `<Name><![CDATA[sl_north]]></Name>`, `<Code><![CDATA[...]]></Code>`.
- Plain text works for numbers, but CDATA is safest for anything containing
  `<`, `&`, quotes or non-ASCII.

## Variables: two different elements

| Kind | Element | Where the value lives |
|---|---|---|
| Parameter (shown in IDE parameter panel, usable by experiments) | `<Variable Class="Parameter">` | `Properties/DefaultValue/Code` + `UnitType` / `UnitOfValue` |
| Plain variable (agent field) | `<Variable Class="PlainVariable">` | `Properties/InitialValue/Code` |

Writing a plain variable's value into `DefaultValue` leaves it at 0 — this is a
silent failure. See `known-errors.md#5`.

## Experiment settings (verified)

```xml
<SimulationExperiment>
  <Name>Simulation</Name>
  ...
  <ModelTimeProperties>
    <StopOption>Stop at specified time</StopOption>
    <InitialTime>0.0</InitialTime>
    <FinalTime>3600.0</FinalTime>
  </ModelTimeProperties>
</SimulationExperiment>
```

`StopOption` takes **human-readable strings**, not enum constants. Values seen
across the shipped example library: `Never` (306 uses), `Stop at specified time`
(495), `Stop at specified date` (17). With `Never` the run does not stop by
itself, so two runs are not comparable.

## Resources

```xml
<Resource>
  <Id>...</Id><Path>3d/car.dae</Path>
  <ReferencedFromUserCode>false</ReferencedFromUserCode>
  <Location>FILE_SYSTEM</Location>
</Resource>
```

Paths are relative to the model folder. The resource must be copied alongside the
`.alp` when the project moves — a missing `3d/car.dae` silently drops the vehicle
3D model.

## `model.properties` (build output, not the `.alp`)

Lives in the build's `classes/<package>/` folder. Contains `MODEL_NAME`,
`IMPORTS_MODEL`, `DATABASE_*`, `DB_DESCRIPTOR_CLASS`. Two practical notes:

- `DB_DESCRIPTOR_CLASS` pointing at an empty stub breaks startup
  (`known-errors.md#10`).
- Placing a copy of `model.properties` at the **classpath root** changed the
  engine's start-location behaviour and produced `Invalid start location`. Keep it
  only inside the package folder.
