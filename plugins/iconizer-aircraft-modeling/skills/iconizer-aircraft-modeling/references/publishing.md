# File size, publishing and verification (step 7)

## File size

- Target under 1.5 MB for an airliner (bizjets land around 0.9-1.1 MB); hard limit 3 MiB.
- About 69 bytes per triangle. Every loft has at least 12 rings of 24 points (~572 triangles), so the saving comes from fewer lofts: merge repeated lofts (tyre pairs into dumbbells), convert small non-round parts to CSG one group at a time, revert anything that looks worse. Keep NURBS on fuselage, wings, tail, nacelles and nose.
- Rough costs: a cut 15-25 KB, a fan about 26 KB (more blades cost more), a flap-track fairing pair about 20 KB, a per-tyre loft about 54 KB per symmetric part.
- Step 7 has no part tools; the size pass means going back (no new approval needed).
- A CSG pod with no side trace keeps full height to its tail and looks like a block. A CSG fairing shows pointed darts at its ends unless it stays inside the body.

## Embedded textures

- Check each embedded image against the uploader’s 4096 × 4096 limit. MIR2’s 3072 × 7440 atlas failed upload. Splitting it between detail strips, packing the panels side by side and remapping UVs produced a 4096 × 3740 texture that passed. Render both sides to check lettering and seams after repacking.

- `publish_prepare` queues the session's own unpainted build. Painted GLBs were uploaded by hand on adsb.win (BOOM, MIR2, DUCE).
- Finish the shape before painting. A geometry change needs a new download and a repaint, so keep the painter a script that finds its parts by position (DUCE).

## Before asking for approval (each step) and before submitting

- [ ] Every wheel is round, separated and on the ground line.
- [ ] Blades visible, inlet rims even with Punch off; both spinner cones forward; rotation directions match the aircraft (human checks Spin).
- [ ] No flat nose disc, no creases, nothing extruding that belongs to the body; gear legs do not poke through the wing.
- [ ] Open edges 0, no warnings, size within budget, bounds close to the entered dimensions.
- [ ] No temporary parts, `hiddenParts` empty, `hideMainModel` true.
- [ ] The human has checked the top-down icon (`model_view` `view: icon` returns only SVG text; `svgBytes` is a hint), the underside and the rear.
- [ ] Everything unverified is listed in the summary (photo-derived sizes, tyre data, positions).

## Publishing

1. Only when the user says to submit: `publish_prepare`, then `workflow_request_approval` with a summary (under 2000 characters).
2. The human ticks the item and the artwork terms and presses Approve. The terms ask the user to confirm they can grant rights in the artwork; manufacturer drawings and unknown-source rasters are their decision.
3. `workflow_status` then shows the outbox item `sent` with `svg`, `glb`, `plens` done.

## Verify the live file

- The model page `https://adsb.win/aircraft/models/<ICAO>` links the GLB on `cdn.adsb.win/glb/<ICAO>/`. Live pages show database sizes, not the model's: read the GLB (bytes, triangles, bounds, rotor nodes) with `scripts/glb_info.py` and compare with the session's last build.
- Record session, revision, outbox id, live URL and the read-back figures in the model folder (`current-publication.json`, see `templates/`), then move the folder into `_completed/`.

## Catalog and variants

- `codex_lookup` confirms iconizer's catalog, not adsb.win's. If adsb.win rejects SVG/GLB ("Choose a known aircraft model" / "Unknown subtype"), the catalog row or variant must be created there first (admin model submission or a reviewed contribution), then refresh the publication.
- Create sessions with the plain catalog model unless the catalog lists the variant.

## Republishing (B17)

- A sent session reopens with `workflow_go_to_step` and can be edited and rebuilt, but `publish_prepare` cannot republish it. Download the GLB from the review page with the page dimensions set to the session's (B18: the download rebuilds at the page's dimensions), check bytes and bounds against the session's build, and the user uploads it by hand on adsb.win.
