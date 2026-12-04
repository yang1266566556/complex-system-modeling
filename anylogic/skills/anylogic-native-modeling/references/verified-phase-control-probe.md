# Native phase-control probe

Verified on AnyLogic 8.9.9 PLE with a native STOP_LINES traffic-light object and a recurring event. Do not infer that other signal modes or versions have the same scheduling semantics.

1. Preserve a pinned fixed-policy control. Reuse the existing queue event and obtain each queue value once. First make a shadow run: write decisions but do not switch. Require arrival dispatch, geometry, timing, movement/crossing and native colors to match before attributing differences to the controller.
2. The documented [TrafficLightDelegate API](https://anylogic.help/api/com/anylogic/engine/markup/TrafficLightDelegate.html) provides `switchToNextPhase()`. In the verified scenario a same-event `getCurrentPhaseIndex()` comparison right after requesting a switch did not yet return the following phase. Do not equate return from the API with observed signal output.
3. Require the action to target only a known green phase followed by its own yellow. Leave clearance transitions native and never invoke the API from a clearance state. Use an independent, color-only transition trace to verify legal state order across all controlled lines, minimum/maximum green, yellow duration, horizon and observed correspondence to requests. A 0.1 s observer quantizes transition timestamps; avoid claims below its resolution.
4. Compare paired traffic metrics after the control invariants pass. A short visible queue need not mean low demand when the source cannot admit cars. Keep the pending-dispatch ledger separate from physical lane queues; qualify it as a simulated accounting metric. Reject an active policy on poor outcomes even if the native implementation passes its functional tests.

Evidence: one executed shadow run and one executed active run at the declared horizon, plus preserved failed first attempt. No portable template, field clearance or adaptive timing efficacy certified.


## Pending-admission accounting

In a native replay model, increment an axis or movement counter immediately before dispatch and decrement only in the verified CarSource admission callback. Check that no other path injects or removes requests. Reconstruct from independent dispatch and admission logs; at a shared sample time, check bounds from events strictly before that time plus possible coincident increments/decrements. First run in shadow mode and verify baseline behavior. Validated on a 3600 s shadow and active run. This ledger is not a field sensor or a measurement of physical queue length.
