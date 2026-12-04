---
name: anylogic-native-modeling
description: Inspect, create, repair, and validate native editable AnyLogic models, including Road Traffic Library projects. Use for ALP audits, incremental IDE or file changes, native object templates, and AnyLogic handover; not for animation-only or exported Java replacements.
---

# AnyLogic native modeling

1. Establish the exact IDE build, edition, source model, resources, and allowed changes. Check actual GUI input and a documented build/run entry independently. A live process is not GUI access; a visible editor is not a successful build. Inspect ALP with the read-only scripts below. For ALPX, inspect only proven components or use the IDE; these scripts do not validate an ALPX project.
2. Pin the original files (hash or commit). Change only an authorized disposable copy, one independently testable object group at a time. Prefer same-version IDE-created instances and before/after saves. Do not infer XML layout, IDs, port types or Java APIs from plausible names. Use observed object fields and re-map references, then verify untouched areas and relative resources. Do not infer lane geometry or signal serialization solely from a count.
3. Record static parsing, static checks, IDE open, build, run to a documented horizon, edit/save/reopen, and portable handoff separately. A failed open is evidence of failure, not an L2 pass. If an earlier gate fails, stop and preserve the clean copy and error. If GUI/run is unverified or reserved to the operator, request exact version, file hash, step, and first error or runtime output.
4. After each verified native change, distill only transferable findings. Record source/version, minimal reproduction, prerequisites, before/after evidence, and the highest actually passed gate in the relevant reference and CHANGELOG. Keep observations separate from hypotheses. Only admit runnable templates after real same-version IDE checks, and editable templates after save/reopen. Keep project data, credentials, maps, and results out of the Skill.

## Tools and references

- For the inherited Python tools, supported scope, exits, limitations and reproducible tests, read [C0 tool boundaries](references/codex-tool-boundaries.md) first.
- For IDE gates and recording runs, read [validation guide](references/validation-guide.md). Check the evidence levels before reuse.
- For format, geometry, and road controls consult the [historical evidence map](references/codex-tool-boundaries.md#historical-evidence). These are observations and leads, not a public XML schema.
- The [template acceptance checklist](templates/README.md) does not contain a runnable template.
- For safe project-copy handoff and evidence gates, read [verified ALP relocation](references/verified-relocation.md).

- For runtime-validated queue and flow measurement, read [native ALP telemetry](references/verified-native-telemetry.md).

- For controlled timing parameter changes and run provenance, read [fixed-time ALP screening](references/verified-fixed-time-screening.md).

- For matched offered demand in native runs, read [verified arrival replay](references/verified-arrival-replay.md).

- For native stop-line callback telemetry, read [verified stop-line crossings](references/verified-stopline-crossings.md).

- For fixed-time stress comparisons and accounting for vehicles not yet admitted, read [verified paired stress cases](references/verified-paired-stress.md).

- For shadow-mode validation and independent observation of requested phase switches, read [native phase-control probe](references/verified-phase-control-probe.md).

- For an image-backed portable handoff, free-flow pulse reference and follow-up with censored demand, read [verified image and traffic comparisons](references/verified-image-and-censored-traffic.md).

- For an actual-exit test and scope of image-scale checks, read [verified native route endpoint check](references/verified-actual-route-endpoints.md).

- For a native lane-plus-turn and red-gating test, read [verified lane and phase gates](references/verified-lane-and-phase-gates.md).

- [Mixed traffic and actual exit telemetry](references/verified-mixed-traffic-exit-telemetry.md).

- For validated FIFO admission bookkeeping, see [lane request ledger and clearance](references/verified-entry-ledger.md).

- For separating a registered map, 3D window and native logic without changing behavior, see [verified image-backed layout](references/verified-basemap-layout.md).
