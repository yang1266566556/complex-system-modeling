# Verified image-backed handoff and sparse-route reference

Evidence: Windows AnyLogic 8.9.9 PLE, independently verified native open/build/run after extraction into a different directory with spaces. A separate edit/save/reopen-run exercised a numeric parameter. This is same-machine evidence, not a second-PC compatibility claim.

## Image and editable model handoff

1. Use an IDE-native Image object for a supplied basemap. Keep the actual asset inside the project, retain attribution, and use relative resources; a picture is a display layer, not road geometry. Put it under the editable road network, check visible alignment in the editor, and verify resources after any IDE save. Without control points do not claim a measured scale or infer turns or lane usage.
2. Package the ALP, the actual Image/3D dependencies, and runtime input data together. Unzip to a new path (spaces are a useful check); close the already open same-package model rather than overwrite it. Open the exact extracted path, confirm the image loads, and run to a file-backed horizon. Compare hashes, actual dispatch, queues, signal changes and conserved flows. If comparing event logs, match event time with a documented tolerance and ignore internal runtime IDs only when not semantically required.
3. Prove editability on a disposable copy: change one native parameter in the IDE, save, close, reopen, then check the actual runtime settings and events. A copied ALP or a successful launch alone does not prove either editability or portability.

## Free-flow reference and oversaturated comparisons

- When direct free-flow travel time is unavailable but the simulated paths are known, use a separate run with identical route/vehicle settings. Dispatch isolated pulses inside that route's green window, avoid overlap, verify signal color at crossing and verify every pulse exits. Group per movement and use its observed travel-time median as a sparse reference. State the sample size and do not rename the excess of completed trips to field control delay.
- For high-load alternatives, keep the exact offered trace and random seed paired. Check both admissions and departures. Use the area under cumulative-requests minus cumulative-exits divided by offered requests as window-censored time per request; it captures waiting outside and travel within the modeled network. Check this area equals pre-admission area plus in-network area. Retain counts at several times and per direction. Report this alongside native stop-line queues and completed-trip measures, not as a replacement for any field-standard delay.
- To isolate green split, keep cycle and yellow fixed. Report each seed's paired delta; do not treat similarly small means or changes in direction as dependable improvement. The test used two matched traces and checked actual light changes, not only intended settings.

No native template or field calibration is implied by these observations.
