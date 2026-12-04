# Relocating a native ALP baseline

Scope: observed in a Windows AnyLogic 8.9.9 Personal Learning Edition road-traffic project. The relocated project was independently observed through IDE open and Simulation launch, and the operator subsequently confirmed it reached the configured stop time without errors. This is operator-confirmed runtime evidence, not an independent full run.

1. Pin the source ALP and relative resources by SHA-256; copy byte-for-byte into a new directory. Include structured resources and inspect nested dependencies where applicable. Record explicitly permitted omissions. Matching bytes prove content identity, not a runtime result. Never silently overwrite a source or an existing export.
2. The 8.9.9 IDE detected the same internal Java package when opening a differently named copy and wanted to close the original. A filename change is not a package rename. The original emitted a format-upgrade save prompt; cancel the save and recheck its hash. If independently changed or unsaved work is at risk, close or hand off deliberately rather than overwrite it.
3. Identify the file path in the active IDE before launching. In this example the native Simulation window retained the sample's UI title after rename, so the simulation title alone did not establish the active build target. A successful launch/start page is not an advancing model clock. Record run horizon and stop status separately.
4. For TrafficLight investigations, compare repeated ordered State children directly, not through a flat dictionary keyed by tag; this preserves the exact changed positions and leaves geometry and other changes independently checkable. Do not assign meaning to the grouping without same-version evidence and a run.

Project-specific paths, sequence values, original user runtime report and independent launch evidence are in the C1 work log, not a generic template. No native reusable template is promoted by this relocation.
