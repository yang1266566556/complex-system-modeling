# Mixed traffic stress and actual exit telemetry

Verified in native AnyLogic 8.9.9 PLE full-hour runs. This is not a general ALP schema, field calibration, or second-machine compatibility test.

- Give each class its own native CarSource with a length expression and native connection to the compatible CarMoveTo; verify reference uniqueness and actual length using car.getLength() at source exit (meters). Explicit insertion lane does not ensure the same lane at the stop line. Log injection attempts independently of the observed admission callback.
- Do not pass the crossing callback's laneIndex to queueSize for the named callback gate. Under load callbacks supplied indices outside the gate's lane range and failed the run. Record the gate identity, raw lane and signal separately; sample queueSize with the configured lane index on a separate event. Report the time sampling interval.
- CarDispose.onEnter can expose nonfinite coordinates. Add a non-controlling downstream detector to each outgoing road before disposal, confirm its lane coverage and finite physical position, and join admission, crossing, detector and disposal by vehicle ID. Require one physical expected exit before disposal. In the verified cases, adding detectors did not change admission, completion, or crossing-light counts.
- Do not confuse injected, admitted, crossed, completed, still in network and not observed to enter by cutoff. This experiment does not validate an external FIFO or distinguish every rejected request from pending native insertion.
