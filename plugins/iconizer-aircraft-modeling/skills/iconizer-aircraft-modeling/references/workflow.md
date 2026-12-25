# Workflow, gates and tool behaviour

## Human gates (never work around these)

- A human approves every step, clears every halt, uploads every drawing and sends every publish. Agents cannot.
- Never queue a model (`publish_prepare`) until the user says to submit it.
- Never call the review page's approval API directly. The gate is deliberate.
- Never use `workflow_request_approval` as a probe. A stray call with a placeholder summary fails on exit checks.
- If a human edit appears in the session, read it with `model_project` / `model_inspect` before changing anything, and save a checkpoint first.

## The seven steps

| Step | Parts and tools |
| --- | --- |
| 1 Setup | image upload, crops, dimensions |
| 2 Align and trace | `view_orient`, outlines, symmetry, `scale_check` |
| 3 Primary surfaces | fuselage, wing, stabilizer-v, stabilizer-h |
| 4 Secondary features | nacelle, fin (struts, pylons, plates, fairings), canopy |
| 5 Rotors and gear | gear, retractable, rotors, gear sets |
| 6 Negative cuts | negative parts (inlets, intakes) |
| 7 Publish | `publish_prepare`, then `workflow_request_approval` |

- Parts belong to their step. Fin and strut parts can only be edited in their own step. `part_remove` of a step 4 temporary strut was accepted from step 5 (E35L).
- Going back to any reached step needs no new approval; going forward needs a current build. Report edits made after an approval.
- `workflow_go_to_step` needs a `reason`. Going to the current step withdraws a pending approval (a pending approval blocks edits).
- `dimensions_set` works in steps 1 and 2 only. `session_restore` only restores checkpoints made in the current step.
- Rebuild before moving to a later step. Send step changes on their own, not alongside edits that depend on them.
- End every reply with the session's `reviewLine` (`https://iconizer.plens.win/?ai=<session>`). Each session has its own link.

## Halts and checkpoints

- Any new build warning halts the session, and an agent cannot clear a halt. Save a checkpoint before every experiment.
- Bounds halt: height 4.4% off passed, 7.4% off halted. A step 3 build without gear can be well short: add a disclosed temporary nose strut (`part_add ... temporary: "<reason>"`) before the first build that needs the height.
- Fit halt: 0.953 to 0.744 halted, 0.953 to 0.925 did not. `controls_set` predicts fit regressions when hiding classes and refuses unless `confirm: true` (do not confirm; ask the human).
- The build halts if an outline has more than 220 points after simplification. Keep to about 200.
- Input limits: checkpoint names at most 40 characters, `step_waive.reason` at most 500, approval summaries at most 2000, image/view sizes at most 1024.

## Controls

- Set `hideMainModel: true` once step 3 parts exist, or the blocky step 2 outline body stays in the build.
- `hiddenParts` must be empty before publishing. Hiding `canopy` also hides rotors. Read `hiddenParts` (via `model_project` overview) before leaving step 6; `controls_set` is not legal at step 7.
- `controls_set` with only a session id bumps the revision; rebuild afterwards.

## Reading the project

- `model_project` (section `overview`) gives the calibration between views. Use its mappings (`top.y = a * side.x + b`, `side.y = c * front.y + d`, `front.x -> top.x`) instead of assuming views align. The front view is usually mirrored against the top view.
- `model_project` section `table` lists every part with built bounds and triangle counts; `rotors` lists rotor fields and world positions.
- There is no tool to read what a human edit changed (B9). Keep your own record of every trace you send: a generator script per step that writes the payloads (see `templates/`).
- Trace calls are logged as "hand" traces unless they match a recent detection. Pixel-accurate traces from your own scripts are fine; say so in the approval summary.

## Measuring

- `model_view` at 1024 is good to about 0.02-0.06 m per pixel depending on zoom. Overlays hide errors of about 3 px: measure numerically, row by row, or difference against the outline.
- Measure left and right separately. Bounds and side views show only the larger side.
- After a cut, compare per-part triangle counts with the build before it. A jump on a neighbouring part can mean the cutter shaved it: a windscreen went from 112 to 136 triangles and back to 112 once the cut moved 0.013 m (DUCE).
- Equal bounds, triangle counts and GLB sizes do not prove equal geometry. Compare renders or vertices.
- `model_view` has no free orbit for the human's angles. Rear, underside, top-down icon and Spin need the human (B10).
- When many agents share a machine, call views one at a time (parallel calls hit "Rate Exceeded"), and use the exact file paths tools return.
- `model_view` with `focus: {kind: rotor, id}` frames a fan; zoom 1 shows the whole inlet, zoom 3 only the hub.
