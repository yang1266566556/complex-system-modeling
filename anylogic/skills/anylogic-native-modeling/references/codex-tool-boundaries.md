# C0 tool boundaries

Evidence for this note: standard-library checkers migrated from project handoff; regression cases from an existing ALP fixture; AnyLogic IDE 8.9.9 PLE on Windows. The checker tests are not IDE tests. Run them with a known static fixture and its sibling resources:

```powershell
python -B .agents/skills/anylogic-native-modeling/scripts/test_checkers.py xiaozhai_signal/xiaozhai_v9.alp
```

- `inspect_model.py MODEL [--json]`: inventory. Exit 0 does not mean geometrically valid. It covers one primary active-object class, not arbitrary ALP projects or full flow semantics.
- `validate_references.py MODEL`: selected ALP road IDs, point counts, lane indexes, signal size, stop lines and simple road bindings. Exit 1 means findings. Do not claim complete unique-ID, process-port, direction, route reachability, signal-state order or ALPX checks.
- `check_portability.py MODEL`: structured folder-qualified assets and detectable absolute paths. Exit 1 means findings. A missing bare-name asset currently emits a note, not proof it is shipped by the IDE.
- `diff_model.py BEFORE AFTER`: coarse diagnostic; exit 0 means no difference in its projection, 1 detected changes, 2 parse/input error. It can miss ordered repeated states, same-count coordinate moves, nested Java or metadata, and identical tag/name collisions. Use raw diff and schema-aware comparisons alongside it.
- These tools do not convert, generate, build or run a model. ALPX conversion should use the target IDE and exercise open, build, run, save/reopen and resource portability. [AnyLogic formats](https://www.anylogic.help/anylogic/ui/model-formats.html).

## Historical evidence

Read inherited [format notes](alp-format.md), [road traffic notes](road-traffic-library.md), [error catalogue](known-errors.md), [verification ledger](verification-status.md), and [script smoke tests](script-tests.md) as version-bound handover records. This independent C0 does not upgrade any earlier L2–L6 claims. In particular: the two-point geometry is a reproduced **checker rejection** and consistent with the earlier reported failed open, not a successful IDE recovery; the v9 line-major correction is a hypothesis backed by a concrete state sequence and documented row/column organization, not a verified traffic fix; an eight-road split is not proven to resolve entry blockage. Apparent road/lane facts in older examples are not global modeling rules.

The [AnyLogic Design-time Python API](https://anylogic.help/advanced/code/dt-api.html) requires AnyLogic 8.9.7+ Professional or University Researcher according to the official guide; PLE is not supported. The installed files are not proof that a needed road object is supported. Do not use it without verifying the exact action on a clean project copy.
