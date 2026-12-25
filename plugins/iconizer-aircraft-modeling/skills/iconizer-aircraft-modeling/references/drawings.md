# Preparing drawings (step 1)

iconizer accepts PNG, JPEG or WebP, and the human uploads each drawing through the review link (`image_request_upload`). A session cannot take a replacement upload, so get the drawing right before asking.

## Hard limits

- The review page refuses a drawing over 6,000 px per side or 16 megapixels, even though the upload and `image_view` accept it. Check before asking for an upload. Crop unused margins if needed (every crop y shifts, scale unchanged).
- Crops are plain rectangles, one per view. If another view's ink falls inside a crop, or one view's extreme (wingtip, tail) sits beyond another's start, re-lay the drawing.
- Changing a crop resets the top view's rotation, and `view_orient` then clears the outline and centre line. Set crops wide enough first.

## Check the drawing against the catalog first

1. `codex_lookup <ICAO>` for catalog length, span, height and variants.
2. Check the drawing is the right type. A folder may hold a sister type (A30B held an A300-600; E35L held an ERJ 135; DH8C held a Dash 8-100/200). Ask before building, and tell the user which parts will follow photos instead of the drawing. A shorter sister can be re-laid as the stretch: insert fuselage plugs ahead of and behind the wing (split from a near-side-on photo, checked against the resulting wheelbase) and stretch the outer wings to the catalog span. Type certificate data sheets (for example EASA TCDS, "Dimensions" and "Wheels and Tires") give span, length, height, prop diameter and tyre sizes per series; downloaded PDFs extract with `pdftotext`.
3. Measure each view's px/m on both axes from features visible in two views (length nose to the same aftmost feature, span, fuselage width, tailplane span, nacelle spacing). Low-res and blueprint rasters often have per-view scale errors (AN12: top squashed; B350: side 2.2% small and front tilted 0.5 deg; E35L: front 7.8% large).
4. Compare belly-to-ground (or fairing-to-ground) in side and front views, matching like with like. A mismatch moves the wing relative to the fuselage.
5. Check the front view is level (wingtip rows) and symmetric about the fin.
6. Check main-gear leg length against photos, above all when the drawing shows wheel pants or the drawn height exceeds the catalog. In a head-on photo compare the leg's vertical-to-lateral ratio: the leg traced from DUCE's drawing gave 1.39 against 0.92-1.03 in the photo, and shortening it 0.35 m brought it to 0.91. The error was only found after step 6.

If anything is off, re-lay: separate the views (connected components, nearest-component ownership for small parts), resample each to one px/m (30-40 px/m works), level the front, and lay the views apart with margins. Record every native scale and offset in a `layout.json`. Example: `scripts/compose_example.py`.

## Drawings without gear, or gear-up

Draw gear onto a copy before upload:

- Ground = fin top minus catalog height, or the front view's tyre bottoms; all tyres on one ground line.
- Legs must touch the body in every view, or largest-component tracing drops them.
- Twin wheels need a real gap (about 0.15-0.2 m on bizjets).
- Leave no ground stubs under the tyres (they extend the outline bbox).
- Source positions and tyre sizes from the manufacturer's airport-planning document when possible (Boeing "Airplane Characteristics", Airbus "Aircraft Characteristics - Airport and Maintenance Planning" sections 2.2, 2.3, 7.2). Manufacturer sites often block automated fetches; ask the user to save the PDF. Otherwise use photos with a known ruler (window pitch, wheelbase) and say the sizes are unverified.

## Boeing and Airbus CAD

- `scripts/boeing_3views.py` stages: `list`, `download`, `render` (needs CADCraft), `photos` (Wikimedia Commons). Run from the workspace root; it skips `_completed/`.
- `scripts/prep_cad.py <FOLDER> "<photo search>" [render|photos|all]` runs the render and photo stages on a user-supplied DWG/DXF.
- CADCraft control: start with `--control <port>`, read the token from `/run/user/<uid>/cadcraft-control-<port>.token` without printing it, send JSON lines with `method`, `token`, `id`, `params`. `control.methods` lists commands; `drawing.inspect` returns geometry.
- Some old DWGs (AutoCAD R11/12, `AC1009`) open empty, and some load only a top view. Airbus AC1015/AC1018 DWGs in mm open directly.
- Drawings carry dimension lines, ground lines and frames: erase them per view before tracing. Boeing ground lines slope slightly.
- Boeing drawings carry a copyright notice and are for airport planning. The publish terms ask the user to confirm they can grant rights in the artwork: that is the user's decision.

## Raster three-views

- Blueprint posters (white on blue): crop away table and frame, invert with a threshold around 105.
- Low-res GIF/JPEG: resample (LANCZOS) to 30-40 px/m before tracing so the 1.5 px tolerance is small in metres.
- Erase drawn propeller discs fully and rebuild the wing band from measured edges; restoring original pixels leaves stubs.
- Photos are references only. They are never uploaded or published. Check that each photo shows the right variant.
