# Engines: nacelles, pylons, fans, inlet cuts (steps 4-6)

## Nacelles (step 4)

- NURBS `nacelle`, `loftAxis: z`, top and side traces (the front trace is ignored). Off-centre nacelles: separate left and right parts with `symmetric: false` (mirrored NURBS build unequal sides, B13).
- Order matters: pylon first, then cowl, then core. Parts listed before the part holding them get pulled (B4).
- Built nacelles do not sit where their traces say (one moved 0.5 m up and 5.5 px outboard; another 5 px inboard after an unrelated pylon edit). Re-measure the built nacelle after every step 4 change before placing cuts and fans.
- Follow photos for the shape when the drawing disagrees, and tell the user. Users have flagged:
  - straight cylinders: a typical bizjet cowl is fullest at 20-40% of its length and tapers over the rear half to a rounded end;
  - a full-size oval lip as "fat": give the lip its own vertical profile (nearly round ring, swelling to the oval body by about 25% of the length);
  - inlets placed high in an oval cowl: keep the inlet on the cowl's vertical centre.
- The first ring of a single nacelle loft is a flat face. Either carry the lip in the same loft (lip ring about 0.95 of the body, easing out) or add a short separate lip loft whose first radius sits inside the cut and whose rear tucks inside the cowl. A lip that stays constant and ends inside a growing body builds a groove.
- Engine rear: fan cowl plus a narrower core cowl plus a pointed plug as separate lofts reads better than one tapered loft.
- Turboprop chin intakes: one nacelle loft whose front runs deep below the spinner axis, plus a negative mouth cut. Separate scoop lofts did not blend.
- Turboprop cowl front (DH8C): make the loft's flat first ring an upright cowl face with the top and bottom lines level up to it, and sit the spinner base flush on it. Users rejected a face slanting forward-down and a scoop protruding ahead of the face. Square the section (superellipse n about 4) and widen the face to about 0.94 of the nacelle width so the lower face holds a mouth about 80% of its width.

## Pylons

- Stub CSG `fin` pylon, `symmetric: true`, at mid-nacelle height, a blade rather than the drawn outline block. Start it behind the cut's back wall, and keep its lower edge above the cut top through the cavity.

## Measuring the built nacelle

1. Build, then `model_view` front at 1024, zoom 3.
2. Use rows away from the pylon; find each nacelle's outer silhouette extents, so centre = mid of extents. Convert with the returned `metresPerPixel` and `frameCenter` (image x right = world -X in the front view).
3. Convert world X/Y to front-view pixels with the calibration (`front.x = centre + X * ppm`, `front.y = ground - Y * ppm`), and place cut and fan together on that centre.
4. After cutting, check concentricity: centroid of the non-face fan pattern vs the outline centre. Within 0.005 m is achievable.
5. Do not steer by oblique screenshots: the fan sits 0.5-1 m deep, so parallax shifts it. Ask for a head-on check.

## Fans (step 5)

`rotor_add` on the front view with `center` and `edge` (edge sets the blade tip radius), then `rotor_update`:

| Field | Value |
| --- | --- |
| tip radius | about 1.5 px inside the planned cut radius |
| `outerRadius` | 0.04 m (hub tip, not the fan radius, B7) |
| `hubBaseRadius` | 0.16-0.18 m bizjet, 0.3-0.4 m airliner |
| `capHeight` | 0.3 m bizjet (spinner must stay inside the lip), 0.4-0.5 m airliner |
| `shaftLength` | 0.02 |
| `hubProfile` | null (a custom profile removes the spinner cone) |
| `bladeShape` | trapezoid, angle 45, twist 0, thickness 0.1, chord 0.15 m (bizjet) to 0.45 m (3.2 m fan) |
| `bladeCount` | 18-24 (max 32) |
| `rpm` | 600 (Spin ignores rpm, B6) |

- Depth: the rotor base sits at world Z = -depth (`model_project` rotors section prints positions). Put the fan base 0.5-0.65 m behind the lip. Aft-mounted engines take a negative depth.
- Spin and cones: `flip: true` lost the forward spinner cone on several models. Use `flip: false` on both rotors with opposite `direction` (+1 / -1), check both cones in oblique `model_view` focus renders after the cuts, and ask the human to check Spin. Pusher props use `flip: true` on both with opposite directions.
- Fans are invisible until the inlet cuts exist; hiding nacelles to look is refused on fit grounds.
- Props: `bladeOutline` for slim blades; start it inside the spinner. It takes absolute front-view pixels, not offsets from the rotor centre, and the blade can lie at any angle (DUCE). A vertical blade can rise above the fin and add to the measured height (2.59 m instead of 2.51 m), so park it near horizontal. `trapezoid` ignores `tipRatio`; `paddle` ignores `chord`.
- Blades attach at the rotor's mount plane. With the spinner flush on a cowl face, 45 deg blades cut about 0.1 m into the face. Set `shaftLength` about 0.2 m with `shaftRadius` equal to `hubBaseRadius`: the shaft reads as the spinner's cylindrical back, still flush, and the blades move forward of the face. Shorten `capHeight` by the same amount to keep the spinner tip (DH8C).
- For a tail-mounted pusher, end the fixed fuselage at the spinner mount. Remove any temporary cone when adding the rotor. Check the blade plane against both the fixed tail and the fin tips, then ask the owner to check Spin. The blade plane sat 0.089 m aft of the fixed tail on Q9 and 0.112 m aft on Q1. These distances depend on blade pitch and shape.

## Inlet cuts (step 6)

- CSG `negative`, side and front traces only. A CSG negative does not need a top trace, and older builds subtracted it from the icon (B5).
- Small openings cannot be round in CSG: under about 10 px tall, the 1.5 px simplification collapses round ends to single points (a hexagon). A chamfered rectangle is the best CSG shape. For a smooth oval or rounded-rectangle mouth use a NURBS `negative`, `loftAxis: z`, with a `loftProfile` (ellipse, or superellipse n 4 for a rounded rectangle; 24-32 points, Y flipped) and top + side rectangles. On DH8C the top trace lay inside the nacelle's plan and the `model_view` icon SVG was byte-identical before and after (no B5 notch); compare the icon each time.
- Front circle sides: the most N with `r * (1 - cos(360/N)) > 1.5` px (r 19 px: 15; r 20.75 px: 16; r 38.5 px: 22). Denser circles simplify to rough polygons.
- Side trace: from just ahead of the lip to a back wall behind the fan blades and ahead of the pylon start and any other part's face.
- Cut radius is limited by the lip, not the body: keep the lip ring at least 3-4 px outside the cut radius all round, on the narrow axis of an oval too. To enlarge an inlet, widen the lip in step 4 first, then the fan (step 5), then the cut (step 6). A reference front photo gives the target ratio (bizjet: opening about 77-80% of cowl width).
- After cutting: side render at the lip for wall holes, head-on render for even rims, oblique focus renders for blades and cones.
- A widen test (temporarily enlarge the cut into the lip chamfer and read the remaining ring as measured rays) checks concentricity when face colours hide the cut edge. Checkpoint first and restore after.
