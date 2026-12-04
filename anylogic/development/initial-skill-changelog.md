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
