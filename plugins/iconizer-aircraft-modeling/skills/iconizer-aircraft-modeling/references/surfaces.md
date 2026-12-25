# Surfaces (steps 3 and 4): fuselage, nose, wings, tails, fairings

Use NURBS for the fuselage, wings, tail, nacelles and nose. Keep CSG for small flat plates (winglet plates, fences, strakes, flap-track fairings, gear legs, pylons). `scripts/loft_helpers.py` has the NACA, Bezier, body and dumbbell helpers used below.

## Inflation

- NURBS lofts usually build larger than their traces (B14). Fuselages about 5-6%: pre-scale half-widths and side half-heights about each station's own mid-line by 1/1.055. Nacelles, caps and fairings by 1/1.03-1/1.055. Front traces have no effect on a z-loft once top and side exist.
- Not always: on DH8C the fuselage built its width exactly as traced and its depth only 1.6% over, so the 1/1.055 pre-scale left it 5% thin (2.54 m for 2.69 m); its nacelles and fairings also built at trace size. Build once, measure the part bounds, then set the pre-scale per axis.
- Lofts build a few px past their ends and tips overshoot: keep extreme points about 1.5 px inside the outline. Wing tips can also end short of their trace (E35L: 0.03 m): measure the built tip before attaching anything to it.
- Measure at several stations; the effect is closer to a fixed offset and relatively stronger on narrow sections.

## Fuselage and nose

- NURBS, `loftAxis: z`, full-width top trace, `symmetric: false`. Circular fuselages need no `loftProfile`; pear sections need one (front-view pixels, flip its Y). The flip applies to every z-loft `loftProfile` (nacelles and fairings too): an unflipped fairing section on DH8C built its wide rim at the keel as a skirt. Validate a custom profile's full circumference.
- Build the cockpit into the side trace. No separate canopy, no cut windows.
- Open cockpits (DUCE): trace the fuselage with a smooth deck, then cut in step 6 with CSG negatives (side + front). First a scoop across the full body width whose floor follows the drawn coaming line, then a narrower, deeper well that leaves a rim. Side fit rose from 0.911 to 0.953. Leave the deck uncut where struts or windscreens stand.
- Rings sit at `A + (0.0015 + k/47 * 0.997) * (E - A)` (A, E = normalized trace ends): ring 1 is just behind the tip, ring 2 about 2% of the length later. The trace value at ring 1 sets the flat disc seen head-on. Shrink the first three stations to fractions of a pixel (E35L: 0.3 / 0.6 / 1.1 px half-width gave a point; 0.6 / 1.5 / 3 px gave a 0.17 m disc). The nose becomes slightly more pointed; say so.
- Check the nose zoomed straight ahead. Side and iso views miss flat tips.
- Separate nose caps or tip lofts tend to show join rings. One continuous nose loft with tiny first sections has worked best (B742, B737, E35L). If a cap is used, it must share the fuselage `loftProfile`, and the fuselage stations must tuck inside it.
- Aft fuselage hidden behind engines in the drawing: interpolate from the visible cone end and the front view's roof height, and disclose it.

## Wings

- NURBS, `symmetric: true`, one half traced in top and front (left halves in both worked even though front is mirrored against top). An airfoil `loftProfile` in side-view coordinates (chord along side x, thickness along side y), shape only. Flip the Y of a cambered profile as for a z-loft: unflipped, DUCE's wing section built upside down.
- Sample the trailing edge between flap-track fairing tips, or the trace gets spikes.
- For a winglet joint, slant the front trace's tip end parallel to the winglet.

## Winglets

- Flat canted winglets: a CSG `stabilizer-v` plate, `roundness: 0`, `symmetric: true`: top quad (root chord at the built tip, tip chord outboard), side trapezoid, front slanted strip 0.13-0.18 m thick at the root. Root about 0.04 m above the wing mid-line; bury it in the built tip by extending the strip along its own line (E35L: 3 px), keeping the lower corner above the tip's lower surface. Inset the root chord to the built (rounded) tip chord. Loft winglets build lumpy tops and visible gaps (G650, A340).
- Blended winglets cannot be made seamless with two lofts (B738/B739): a visible joint remains. Give every piece the same airfoil profile; a 2 m bend radius blended best.
- Gentle sharklet upturns can fold into the wing's front trace (two straight facets, accepted on A35K).
- When the drawing lacks the winglets (sister type), size them from photos with a known ruler and set the cant so the projected span meets the catalog span.

## Vertical fin

- NURBS `stabilizer-v`, `loftAxis: y`, a NACA-style `loftProfile` in top-view coordinates over the fin's whole plan length (thickness along x about the centre line). No profile builds a flat slab; editing the top trace then changes nothing.
- Thickness comes from the front trace: about 0.36-0.44 m at the root easing to 0.15-0.18 m at the top. Drawings often draw the front fin twice too thick; the front fit drops, say so.
- Dorsal fillet: a quadratic Bezier in the fin side trace from the fuselage top (nearly tangent) to a point on the leading-edge line, control point on that line, 9 samples, low and long (meeting the LE at about 20% of fin height). A separate CSG wedge or a tapered loft looked wrong; a constant-width CSG plate also worked (B350).
- T-tail: the fin must end inside the stabilizer or a fin-top cap. A fin-top bullet that runs past the tailplane is a separate NURBS z-loft teardrop (`nacelle` class, step 4).

## Horizontal tail

- NURBS `stabilizer-h`, `symmetric: true`, an airfoil `loftProfile` in side-view coordinates, and a thin front trace about the drawn mid-line (about 0.25-0.37 m at the root to 0.12-0.15 m at the tip). Not the drawing's front thickness (a plank).
- Match a small surface's lateral extent in metres across its top and front traces; front views often draw the tailplane narrower or wider.

## Fairings and plates

- Belly (wing-body) fairing: NURBS `nacelle`, `loftAxis: z`, `symmetric: false`, full-width top trace, side trace whose top edge is buried in the fuselage; ends rise into the belly; rounded plan front. It can only be added in step 4, and the fuselage trace cannot fake it (it stretches the whole section).
- Flap-track fairings: CSG `fin`, `symmetric: true`, one part per station, from 45% chord to 30% chord behind the trailing edge, deepest at the trailing edge, pointed tail, top edge buried about 6 px in the wing. They show in the top-down icon as thin sticks.
- Where photos show slim rounded pods instead (Dash 8), the CSG plate reads as a tall angular strake: use NURBS `nacelle` z-loft teardrops, `symmetric: true`, about 0.30 m diameter, from 40% chord to 25% chord behind the trailing edge, top 0.08-0.1 m into the wing (DH8C: left and right built equal, about 70 KB per pair).
- High-wing root fillet (DH8C, five user rounds): a short NURBS `nacelle` z-loft around the wing root only, from about 0.4 m ahead of the root leading edge to about 2 m behind the trailing edge. It is widest (about 1.1x the fuselage width) under the wing, with a fillet `loftProfile`: a domed top hidden in the wing, concave sides that meet the fuselage almost tangentially about 0.25 m below the wing, and a keel deep inside the fuselage. The aft taper eases the top down onto the crown. A full-length hump, a flat-topped box section or a plain ellipse all read as a blob or a side blister.
- Ventral strakes: CSG `fin`, `symmetric: true`, `roundness: 0`, top + side + front traces; the front strip must start at the centre line where the tail cone is narrow, or the root floats.
- Wingtip fences: thin flat CSG plate at the rear of the tip (A306).
- A CSG plate with all three traces once made every build return "Internal Server Error" (DC10); the same plate with side + front only built. CSG plates without a top trace built arrow shapes elsewhere (P180). Try, and fall back.
- Thin cables (HF antennas): round NURBS z-loft tubes about 0.09 m, each piece 2.5 px past its joints.
