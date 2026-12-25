# Landing gear (step 5)

## Tyres

- Every tyre is a true 24-point circle: a NURBS `gear` part with `loftAxis: x` and a 24-point circular `loftProfile` (`scripts/loft_helpers.py` `CIRC`). A dense CSG circle simplifies to a rough polygon at 1.5 px tolerance. The exception is a tyre that must stay out of the icon (below).
- Dumbbell loft per axle: top and front traces drawn as tyre, narrow neck, tyre, lined up with the ring stations. Twins need a clear gap below the axle head-on.
- Off-centre pairs: `symmetric: true` with one side drawn. Centre-line pairs (nose twins): `symmetric: false` with the full width. Never `symmetric: false` on an off-centre x-loft tyre (fell back to CSG and halted).
- Tyre overshoot varies: some sessions built dumbbells 7-12% large, E35L built them 7% small with a 1/1.08 pre-scale, DH8C built them unscaled at exactly the target diameter. Build once unscaled, measure the part bounds, then correct.
- Dumbbell inner faces taper into cones. Per-tyre lofts joined by a short CSG hub stub give flat faces at about 9-55 KB per pair.
- Set each view's trace size separately so the tyre is equally tall and long in metres. All tyres sit on one ground line, even if the drawing shows the nose wheel higher.

## Keeping gear out of the icon

- Apart from the prop, the icon appears to be drawn from top traces. Parts traced only in side and front did not show in it: on DUCE the gear legs reached ahead of the wing like the tyres, but only the tyres, which had a top trace, showed as stubs.
- So trace gear in side and front only. An `x` loft without a top trace falls back to CSG, and a `y` loft (side circle, front width) shows corners at the top and bottom of a small tyre.
- What worked: three nested CSG discs per tyre, each a side circle plus a front rectangle, the narrowest disc having the largest radius. Pick the side count with the circle rule in engines.md (18 sides at 26-29 px radius). The shoulders are stepped, the diameter came out exact, and the rest of the icon outline did not change.
- `retractable` does not hide gear from the icon (P180), and negatives placed above the model no longer do (B5).

## Legs and bogies

- CSG `gear` legs. End struts and beams on axle centres in every view, with no overhang (overhang slides tyres).
- Bury leg tops inside the body or wing in BOTH side and front views: CSG maps each view's y separately, so a top at the belly line in one view floats in the other.
- A leg top must also stay below the wing's upper surface at the leg's own chord station. Mid-height of the front trace poked through on E35L because the leg sits at about 61% chord where the airfoil is thin.
- Shallowly buried leg tops get pulled sideways (B4); bury them most of the way into the wing.
- Legs narrower than the twin-tyre gap, ending at the axle.
- Bogies: a comb or H-shaped top trace, bars hidden in the axle necks, ending inside the tyres. Not a plain rectangle (box through the wheels) or a plain spine (tyres slide).
- Tyre positions can snap in steps, and editing one gear part can move another. Re-measure after every gear edit.
- Keep required anchors even when another part supplies the visible leg: removing an old axle/anchor moved tyres on B701.

## Changing the gear height late

- Shortening the legs moves the ground line, so the outlines and entered height must follow. Order that built without a halt (DUCE, 0.35 m): edit legs and tyres in step 5, then the side and front outlines and `dimensions_set` in step 2, then one `model_build`. Do not call `model_build` between the two, when the height is far off. Other parts keep their pixels.

## Temporary height strut

- Add a disclosed temporary strut (fin class, side + front traces only, narrower than the future nose-tyre gap) at the nose gear station before the first build that needs full height. Replace it with a gear-class leg in step 5 and remove it.

## Gear sets (`gear_add`)

- Positions are metres from the model centre; Y=0 is not the ground (probe: lower Y until the height grows). They count toward bounds, do not appear in `model_view` (B8), and the viewer does not retract them. `double-axle` with `gearWidth` about 0.27 m gave twin wheels side by side (B350). Traced gear is more predictable.

## Sizes

- Prefer the manufacturer's airport-planning data for tyre sizes, wheelbase and track. Drawing glyphs can disagree between views. Record the chosen values and say which are unverified.
