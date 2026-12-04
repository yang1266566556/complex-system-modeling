# Templates — intentionally empty

This folder is empty on purpose. A template is only useful if it is a **real
native project that has been opened and run in the target AnyLogic version**. At
the time this skill was written:

- The only complete model available is a project-specific intersection whose
  object IDs, road names and parameter names are tied to that project. Copying it
  verbatim would propagate a specific ID space into every future model.
- That model has passed static checks only. Its run has not been confirmed, so
  shipping it as a "working template" would be a false claim.

Per the skill's own rule — *do not create fake templates to fill a directory* —
nothing is placed here yet.

## How to create the first real template

1. In the IDE, build the smallest model that demonstrates the feature
   (one road, one CarSource, one CarMoveTo, one CarDispose).
2. Save it as `templates/minimal-road/model.alp`, run it, confirm vehicles move.
3. Record the verification level in `templates/minimal-road/README.md`:
   version, what was run, what was observed.
4. Run `scripts/inspect_model.py` on it and paste the inventory into that README —
   that is the "object list" a future agent needs.

Repeat for: `car-source/`, `traffic-light/`, `intersection/`,
`simulation-experiment/`.

## What a template README must contain

```
Version      : AnyLogic 8.9.9 PLE
Verified     : L4 (ran 60 s, 12 vehicles created, 12 disposed)
Objects      : <paste inspect_model.py output>
Geometry     : <coordinates, in canvas units, and what 1 unit means>
Assumptions  : <anything the template does not model>
Known issues : <anything that fails>
```

Until a folder like that exists, treat every model as project-specific and derive
from the user's own working file instead.
