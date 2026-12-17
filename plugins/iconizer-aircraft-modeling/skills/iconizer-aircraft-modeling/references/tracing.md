# Align and trace (step 2)

## Orientation and outlines

- `view_orient`: top nose up, side nose left, front upright. A quarter turn clockwise maps a nose-left top crop as `x' = (H - 1) - y, y' = x` (H = crop height). Transform your own traced points the same way.
- `view_set_outline` takes cropped pixels. Each view's outline bounding box maps to the full dimension, so a front outline stopping above the wheels stretches parts downward, and ground stubs push tyres above the bbox bottom.
- The side and front outlines must reach wheel level, including the nose wheel in the front view.
- Keep outlines under about 200 points (220 halts).

## Tracers

- `view_detect_outline` works on clean CAD renders. On resampled rasters it can return ragged outlines outside the edges with hundreds of points (E35L: 556). Then use a pixel tracer: threshold, close small gaps (dilate), flood-fill from outside, shrink back, optional open, Moore boundary trace, Douglas-Peucker. `scripts/raster_trace.py`.
- Set the opening size to 0 for views with thin parts (front-view winglets, fins, struts), or the opening deletes them.
- Moore tracing keeps only the first blob: join detached gear to the body before tracing.
- `scripts/trace_views.py` traces from CAD segments (`segments.json` from `boeing_3views.py render`). It needs `--drop-long-flat 700` (or `--erase view=x,y,w,h`) to drop ground lines, which can open flattened tyres into C-shapes: replace those tyres with filled circles by hand.
- Check every outline: compare its polygon area with the filled silhouette. A leaking flood fill can wind the outline around an interior pocket and build a hollow fuselage with no warning (B773). A dent where a drawn line is faint needs removing by hand.

## Symmetry

- Use complete mirrored outlines with explicit centre lines and `symmetric: false` (B19). Half outlines with `symmetric: true` built open edges and shortened models on several sessions.
- Centre line: average the wingtips, fin and gear in the drawing; a drawn fuselage can sit 1-2 px off.

## Scale check

- `scale_check` uses one drawing scale for every view. A view drawn too tall in one region gets clipped at the entered height (B350's T-tail vanished). Lowering only the offending outline points can fix it without a waiver.
- Prefer catalog dimensions. If the drawing disagrees, either waive with a reason or enter the drawing's value with the user's approval, and record the choice.
- Rebuilding at step 2 after step 3 parts exist can halt on height if there is no gear; avoid it or add the temporary strut first.

## After step 2

Read `model_project` overview and record the calibration mappings in your step 3 generator. Every later trace uses them.
