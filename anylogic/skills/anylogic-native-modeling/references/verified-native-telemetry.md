# Nonintrusive telemetry in a native ALP (AnyLogic 8.9.9 PLE)

Runtime-verified in one same-version, fixed-seed, 3600-second run; saved/reopened edits and other IDE versions were not tested. Keep source untouched and copy to a fresh directory with its relative resources. Add observers only, without changing demand, signal phases, route logic, or the random stream.

- Append simple CSV recording to existing CarSource on exit and CarDispose on enter. Preserve earlier logic. Successful entries need not equal requested arrivals; count departures independently. Record time in system separately from delay.
- Use a same-version native cyclic Event from an installed project as the structural exemplar. Assign a new ID. In the verified run the start was 1 s and the interval was 5 s; each event sampled the stop lines via the installed StopLine.queueSize() API.
- Initialize logs at startup and write the actual simulation time in the experiment After simulation run hook. Require the declared horizon, an exact sample grid, valid event counts and monotonic timestamps. Launching the experiment alone is not acceptance.
- Check paired control and observer runs for unchanged movements, departures and in-system time. Sum of entries minus departures is an unreconciled count, not necessarily a stop-line queue. Sample maxima are not continuous-time maxima.
- The project's C2/tools/analyze_c2.py is a working comparator building block with regression tests. Its eight-movement and four-stop-line schema is case-specific: adapt expected names, horizon and sample period instead of assuming they apply to a new model.

API: https://anylogic.help/markup/stopline.html
