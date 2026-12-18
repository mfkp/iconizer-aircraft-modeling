---
name: iconizer-aircraft-modeling
description: Build aircraft icons and 3D models with the iconizer (Airframe) MCP, from a three-view drawing and reference photos through the seven human-approved steps to publishing on adsb.win. Recipes for fuselages, noses, wings, winglets, tails, nacelles, inlet cuts, fans and landing gear, plus known iconizer bugs and per-aircraft findings from published models. Use to draft Iconizer findings for contribution or whenever working with the iconizer MCP (session_create, part_add, rotor_add, model_build, publish_prepare...), preparing a three-view drawing for iconizer, or answering questions about building, fixing or publishing an aircraft model for adsb.win.
---

# Iconizer aircraft modeling

Shared, contributor-maintained guidance for building aircraft models with the iconizer MCP. Everything here comes from models that were actually built and published. Where a reference disagrees with an older habit, trust the reference. If you learn something new, add it (see "Contributing" at the end).

## Non-negotiable rules

- A human approves every step, clears every halt, uploads every drawing and sends every publish. Never work around these gates (no direct calls to the review page API, no approval calls as probes).
- Never queue a model (`publish_prepare`) until the user says to submit.
- Only claim what you checked. Name what you could not verify: rear and underside views, Spin, the top-down icon, photo-derived sizes, tyre data.
- End every reply during a session with the session's `reviewLine`.
- If a human edited the session, read the project before changing anything, and checkpoint first.
- Save a checkpoint before every experiment. Any new build warning halts, and you cannot clear a halt.

## Working setup

Live operations require a separate Iconizer MCP connection. If tools are unavailable, say so and continue with offline preparation or checks where possible.

Keep one folder per aircraft, named by ICAO type, in the user's workspace: the drawing, reference photos, and a `work/` folder with one generator script per step that writes the exact part payloads (iconizer has no tool to read back what changed, so your scripts are the record). Use `templates/model-README.md` for the build record. Move the folder to `_completed/` once the model is live.

Scripts in `scripts/` are relative to this SKILL.md (run them with the user's workspace as the working directory, with `python3 -I` when they read downloaded files):

| Script | Use |
| --- | --- |
| `boeing_3views.py` | Boeing CAD 3-views: list, download, render (needs CADCraft), Commons photos |
| `prep_cad.py` | render and photo stages for a user-supplied DWG/DXF folder |
| `trace_views.py` | outlines from CAD segments |
| `raster_trace.py` | outlines from raster drawings (thresholds, close/open, Moore trace, Douglas-Peucker) |
| `compose_example.py` | worked example: separate views, resample to one scale, draw gear and winglets |
| `loft_helpers.py` | NACA profiles, Bezier fillets, z-loft body traces with inflation, tyre dumbbells, cut circles |
| `glb_info.py` | read a GLB: bytes, triangles, bounds, nodes (live-file verification) |
| `glb_closeup.py`, `glb_slice.py`, `glb_parts.py` | orthographic close-ups and sections of a downloaded GLB |

Pure Python plus Pillow; numpy and scipy are not assumed.

## The steps

### 1. Setup — read [references/drawings.md](references/drawings.md)

1. `session_list` (resume, never duplicate), `codex_lookup <ICAO>` for catalog dimensions and variants.
2. Check the drawing is the right type, every view's px/m against the others and the catalog, front level and symmetry, and belly-to-ground in side vs front. Re-lay or composite (gear, winglets) on a copy before upload if anything is off. Check the 6,000 px / 16 MP limit.
3. `session_create` with the plain catalog model, `image_request_upload`, give the user the file name and size. After upload: `image_list`, crops (wide enough; changing a crop later resets orientation), `workflow_assess`, `workflow_request_approval`.

### 2. Align and trace — [references/tracing.md](references/tracing.md)

Orient (top nose up, side nose left), set complete outlines (under ~200 points) with `symmetric: false` and explicit centre lines, `scale_check`, build. Then record the calibration mappings from `model_project` overview.

### 3. Primary surfaces — [references/surfaces.md](references/surfaces.md)

Fuselage (z-loft, pre-scaled 1/1.055, tiny first nose stations), wing (airfoil profile), winglets, fin (y-loft, NACA profile, Bezier dorsal), tailplane (airfoil, thin front). Overlay every trace on the drawing before adding. Add a disclosed temporary nose strut before the first build if there is no gear. Set `hideMainModel: true`. Check the nose head-on.

### 4. Secondary features — [references/surfaces.md](references/surfaces.md), [references/engines.md](references/engines.md)

Fin-top caps, belly fairing, pylons before nacelles, separate left/right nacelles shaped from photos, strakes, flap-track fairings. Re-measure built nacelles after every step 4 change.

### 5. Rotors and gear — [references/gear.md](references/gear.md), [references/engines.md](references/engines.md)

Gear legs before the tyres they hold, round dumbbell tyres on one ground line, leg tops buried in both views and below the upper wing surface. Replace the temporary strut. Fans on the measured built nacelle centre, `flip: false`, directions +1/-1.

### 6. Negative cuts — [references/engines.md](references/engines.md)

Side + front traces only, side count from `r(1 - cos(360/N)) > 1.5`, lip at least 3-4 px outside the cut, back wall behind the fan and ahead of the pylon. Verify centring numerically, cones and blades in oblique renders, no wall holes in the side render.

### 7. Publish — [references/publishing.md](references/publishing.md)

Run the checklist. Only when the user says submit: `publish_prepare`, `workflow_request_approval`. After the human sends it, read the live GLB back and compare with the last build, record it, and archive the folder.

## Other references

- [references/workflow.md](references/workflow.md): step legality, halts, controls, measuring, tool limits.
- [references/known-bugs.md](references/known-bugs.md): B1-B19 and workarounds.
- [references/case-studies.md](references/case-studies.md): what happened on each published aircraft. Read the entries for the same family or layout before starting a new model.

## Reporting to the user

Give each approval request a summary of what changed, what was measured (numbers), and what is unverified. Report user feedback rounds and the fix in the build record. When the drawing and photos disagree, follow the photos and say so.

## Contributing

After a model is published, or when you hit a new bug or workaround, follow [the contribution procedure](references/add-finding.md) to draft the change to these references and a case-study entry. Keep findings general (no session ids, local paths, outbox ids or personal data), say whether a finding is a measured rule or a one-session observation, and never commit drawings or photos (they belong to third parties).
