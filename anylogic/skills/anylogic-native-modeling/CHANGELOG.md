# Changelog

## 2026-12-02 — initial skeleton

**Context** — distilled from building an 8-road signalised intersection model on
AnyLogic 8.9 PLE over one session (≈40 iterations, 11 distinct failure modes).

**Added**
- `SKILL.md` — capability probe, native-first rules, reference index, working
  procedure, acceptance levels L0–L6, update rules.
- `references/alp-format.md` — container, element order, IDs, variables
  (Parameter vs PlainVariable), experiment settings, resources.
- `references/road-traffic-library.md` — road/junction/connector/stop-line/
  signal/car-block semantics, plus the source-disposal collision.
- `references/known-errors.md` — 11 error signatures with cause and fix.
- `references/validation-guide.md` — what each verification level requires, metric
  definitions, comparison rules.
- `references/verification-status.md` — explicit verified / unverified split.
- `scripts/inspect_model.py` — object inventory. **Tested** on a real model (L1).
- `scripts/validate_references.py` — dangling IDs, lane bounds, phase/line wiring.
  **Tested** on a real model (L1).
- `scripts/check_portability.py` — missing assets, absolute paths.
  **Tested** on a real model (L1).
- `scripts/diff_model.py` — object-level diff between two `.alp` files.
  **Tested** on two real consecutive versions (L1).

**Not yet present**
- `templates/` — no template ships with this version. The only candidate artifact
  is a project-specific model whose ID space cannot be reused verbatim, and whose
  run has not been confirmed. Creating empty template folders would be worse than
  having none. See `templates/README.md`.

**Known gaps**
- Everything above L1 requires a human at the IDE; nothing in this skill has been
  proven past "opens" for the eight-road topology.
- Pedestrian library, left-turn phases and multi-lane channelisation are out of
  scope and untested.

## 2026-12-02 — 反例驱动修订

**Trigger** — `xiaozhai_v10_GUI_TEST.alp` passed every static check but the IDE
refused to open it (`Index -1 out of bounds for length 0`).

**Corrected**
- `known-errors.md` #1 — split into 1a (proven: 2-point road list, stack trace in
  `Road.setPointList`) and 1b (unverified: element order). The earlier entry
  conflated the two.
- `verification-status.md` — added a "static pass, IDE fail" counter-example and the
  rules that follow from it.
- `road-traffic-library.md` — corrected "eight one-way roads" to "each direction on
  its own road element; legs may stay bidirectional".

**Added**
- `validate_references.py` — point-list rule: every Road / LaneConnector must have
  >= 6 points and a multiple of 3. Verified against v10 (20 findings) and v9 (clean).
- `references/script-tests.md` — records this real failure as the negative test.

**Rule added to SKILL.md workflow** — never author `<Points>`; copy an existing
element and translate it.

## 2026-12-03 — Codex C0 migration

- Preserved the four inherited ALP tools; added fixture-driven tests that use disposable copies, including explicit expected failures for known blind spots.
- Established an independent evidence guide and corrected the multipart ALPX description against official documentation.
- In AnyLogic 8.9.9 PLE, a real IDE window responded to its Open shortcut; no model build, run, repair, or template was promoted in C0. Validation receipts stay in the project report.

## 2026-12-03 — C1 native relocation evidence

- In 8.9.9 PLE, confirmed identical ALP bytes at the new path, IDE open and Simulation window launch. The operator subsequently confirmed the relocated copy reached its configured stop time without errors; per-direction traffic counts remain unverified. Added package-conflict and upgrade-save cautions; no native template was promoted.

## 2026-12-03: native telemetry run
- AnyLogic 8.9.9 PLE: original-versus-observer same-seed check passed at 3600 s; cyclic Event, CSV callbacks, stop-line queue reads and the completion hook worked. IDE edit/save/reopen not verified for this change.

## 2026-12-03: fixed-time comparison runs
- Two native green-time variants ran to 3600 seconds on 8.9.9 PLE. Preserved pre-run hashes and separated later saves from the logs. Matched configured input and seed did not imply equal realized entries.

- Package-only isolation verified through one full C4 IDE run; original bytes recoverable by reverse substitution.

## 2026-12-03: native planned-arrival replay
- AnyLogic 8.9.9 PLE: two builds and full paired runs verified manual CarSource injection via a cyclic Event and independent arrival traces; added replay verifier and separated calls from actual admission. IDE edit/save/reopen not tested.

## 2026-12-03: native stop-line crossing callback
- Verified single-stop-line callback in a completed 8.9.9 PLE run and captured native save diff. Color and per-lane queue at crossing are observations, not saturation calibration; saved file rerun not yet verified.

## C6: verified native stop-line coverage check

- AnyLogic 8.9.9 PLE: fixed a native lane-bound error by reading the stop line's inclusive lane range before sampling. Disk-loaded corrected copy ran to 3600 s; see `references/verified-stopline-crossings.md`.
- Same offered input, but strict queue / vehicle timing equivalence failed against the C5 baseline. No saturation calibration has been promoted.

- C7 matched stress replication: four paired seeds, eight 3600 s native AnyLogic 8.9.9 PLE runs; verified planned and dispatched traces, signal transitions, and admission/exit accounting. See references/verified-paired-stress.md. No field-calibrated timings claimed.

- C8 verified phase controller probe: shadow telemetry preserved baseline traffic, and separate active run validated native phase order, yellow and bounded green using independent colors. Same-event phase readback failure preserved; controller outcome not recommended.

- C9: verified pending-admission counters in a baseline-equivalent shadow run and independent phase/ledger checks in a separate active pilot. Monitoring pattern verified; tested policy not adopted.

## 2026-12-04 project handoff verification

- Recorded independently observed Windows 8.9.9 native Image, ZIP-extracted run and edit/save/reopen proof. Added sparse green-route reference and paired, window-censored all-demand analysis; no second-PC claim or native template promotion.

## Mixed traffic and physical exit telemetry
Native AnyLogic 8.9.9 PLE full-hour stress verified separate vehicle lengths, callback/queue separation, and independent correct exits for every completed vehicle. No field calibration or cross-machine compatibility claimed.

## Lane request ledger and clearance
- Native 8.9.9 PLE matched timing pilot verified stable demand IDs, FIFO order, late admissions still attributable to original requests, absolute-hour and extended-cutoff accounting, observed signal timelines, and detector/exit joins. The stress pilot included a rejected alternate timing with a red callback; never hide such negative evidence to pass a controller. A conservative synthetic headway and a single case are not field-calibrated evidence.

## Arrival-paired cycle and entry-gap verification

- Recorded verified 155 s / 200 s comparisons over three arrival traces and a native 0 m additional-gap control, preserving the fixed engine seed, execution horizon, and rejected red-callback evidence. See references/verified-entry-ledger.md.

- P11: Verified three common-horizon clearance pairs in AnyLogic 8.9.9 PLE; used the immutable demand and checked that extending the stop time did not alter the original reporting window. Preserved incomplete clearance and signal callback evidence.
- P12: Verified completed clearance in two native runs and documented package-consistent copies and post-disposal coordinate handling.

### 2026-12-04: Image-backed presentation parity

Added verified-basemap-layout.md: native open, build and full matched replay in AnyLogic 8.9.9 PLE after layout-only changes; no cross-machine claim.
