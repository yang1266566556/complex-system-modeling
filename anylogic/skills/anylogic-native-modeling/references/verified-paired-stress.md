# Verified pattern: matched traffic stress cases

Verified in AnyLogic 8.9.9 PLE native ALP with four paired seeds and a full run for each timed policy. This is a run/analysis pattern, not a timing recommendation or a model template.

1. Freeze geometry, resources, signal-state matrix, instrumentation, horizon and proportional demand inputs. Pre-generate offered request streams independently of the engine RNG and check the *dispatched* trace against the plan. Within each pair choose the same explicit engine seed. Keep scenarios with different demand levels separate.
2. Give each copy a distinct ALP basename **and** Java package in the same IDE workspace. Check exact path and runner identity before running. Once native telemetry is written, hash and preserve it. A model loaded in the IDE or a runner at idle is not evidence of completion.
3. Verify the 3600 s closure (or the declared horizon), movement ledger, and native signal color timeline. Byte normalization may mask the documented timing parameters and copy identity; compare the rest of the model literally when possible. Preserve planned/generated assets and actual dispatch records together.
4. Report offered, admitted, crossed the relevant line, and exited separately. Reconcile offered = admitted + not admitted by the horizon and admitted = exited + remains in the model when no other removal path exists. Backlog at the horizon is not evidence of discarded demand. Report paired results per seed and direction, not only aggregated averages.
5. Completed-trip means omit vehicles without a completed trip and are not automatically control delay. Under overload, apparent in-model queue improvements can occur simply because more requests remain outside the modeled road. Check performance under the same offered demand and use throughput and both backlog locations together.

Validation gate: native open/build and horizon closure with matching trace, stop-line callbacks, and colors; this pattern does not certify IDE edit/save/reopen or field calibration.

