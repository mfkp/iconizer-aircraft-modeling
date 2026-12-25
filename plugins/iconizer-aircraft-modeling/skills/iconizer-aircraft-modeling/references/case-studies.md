# Case studies (per-aircraft findings)

Short notes from models that were built and published. Each is evidence from one session, not a universal rule: check before reusing coordinates or gains. The topic references hold the generalized rules. Newest first. Add new entries with `/iconizer-aircraft-modeling:add-finding`.

## Bakeng Duce (DUCE)
Fixed-gear parasol taildragger with two open cockpits. Low-resolution two-view raster (side and top), front view constructed from both and photos.
- Temporary main gear and lift struts on their real lines kept step 3 front fit at 0.856. A single centre post would have dropped it from 0.936 to 0.731.
- The main legs traced from the drawing looked about 0.35 m too long. Fitting a photo's camera to points on the airframe put the wheels 0.32-0.40 m higher than the model's, and the leg slope in a head-on photo agreed. The height went from 2.51 m to 2.16 m against a 2.10 m catalog value.
- The same camera fit was used to project the photographed stripes onto the model, which placed them closely enough to match the photo from its own viewpoint.
- The owner asked for deeper cowl inlets: 0.27 m showed the back wall from a front quarter view, 0.40 m did not.
- The published textured GLB matched the local file byte for byte at 1,279,708 bytes and 13,924 triangles. Prop size, tyre size and Spin were not verified.

## MQ-1 Predator (Q1)

Single pusher with two downward-canted fins and a vertical center fin. Dimensioned MQ-1B raster and photos.

- The MQ-1B sheet gave a 16.84 m span against the catalog's 14.8 m. With owner agreement we used the sheet span. Detection missed both main wheels in front view, making the height 8.6% short. Restoring the legs and wheels resolved the scale mismatch.
- In a side photo the far canted fin looked like a swept leading edge on the center fin. A second angle showed a rectangle. A constant 0.69 m chord aligned with the outer roots matched the reviewed silhouette.
- The upright two-blade prop reached 2.422 m above ground while the airframe measured 2.096 m. This triggered a height halt against 2.1 m. The owner accepted the difference and checked Spin.
- The painted GLB hit a 200,000-vertex upload limit. Summing POSITION counts across primitives gave 208,180 because several materials shared full vertex arrays. Packing only the vertices used by each primitive gave 42,724. The accepted file retained all 17,042 triangles, normals, UVs and rotor metadata.
- The nose probe looked exaggerated in the top-down icon. Rounding just the exported SVG path preserved the probe in 3D. A fresh export requires reapplying the edit.

## MQ-9 Reaper (Q9)

Single pusher with two raised fins and a ventral fin. Dimensioned raster and photos.

- Removing blades from all three base outlines raised front fit from 84.9% to 92.0%. Side fit fell from 99.7% to 98.1%.
- Spin revealed a fixed cone inside the rotating spinner. Trimming the fuselage to the mount and moving the rotor 0.10 m aft left 0.089 m between the fixed tail and the blade plane.
- The divided dorsal intake showed a flat back wall. Extending the maximum recess depth from about 0.38 m to 1.38 m and sloping the end preserved the divider with zero open edges.

## Dassault Mirage 2000 (MIR2)
Tailless delta, single jet with paired side intakes. Illustrator EPS three-view and photos.
- The drawing omitted the external stores. Adding the secondary features, including six stores, dropped front fit from 0.738 to 0.617 and triggered a halt despite zero build warnings. The owner cleared it after review.
- The short intake fairings pinched into the fuselage too early. Extending both aft by 2.54 m and blending them into the exhaust surround matched the photos more closely.
- A mirrored camouflage pattern looked artificial. Independent wing patterns and a continuous underside pattern crossing the centre line resolved the symmetry.
- The published textured GLB matched the local export byte for byte at 1,991,908 bytes and 19,516 triangles.

## Rutan 202 Boomerang (BOOM)
Asymmetric piston twin with an offset boom. Low-resolution three-view raster.
- The automatic hull split the tailplane. Separate cabin and boom lofts with a continuous asymmetric wing and tailplane eliminated the gap.
- A front photo revealed twin wheels on both mains where the drawing showed single outlines.
- Both engines turn the same way according to [the flight report](https://www.planeimpressions.com/post/rutan-model-202-boomerang). Check each type before reversing a rotor.
- A manually uploaded GLB with embedded paint retained all 15,080 triangles and both rotor nodes. The CDN copy matched byte for byte.

## Dassault Falcon 900EX (F900)

Rear-engined trijet with plain wingtips, modeled from vector artwork and exterior photos.

- A rounded support left a ridge under the center intake. A single continuous loft filled in too much of the space below the lip. A thin web starting just behind the lip and widening aft into the duct matched the side photo more closely.
- The first center exhaust cut broke through both sides of the tail cone despite a zero open-edge count. Extending the plan trace to the side trace endpoint and retaining about 0.29 m half-width around the 0.21 m radius cut restored the rim. Side and rear oblique views confirmed clearance.
- Trimming the aft corners of the side pylons before cutting the exhausts kept them clear of the outlet rims.

## Dassault Falcon 2000EX (F2TH)

Low-wing business jet with twin rear engines. Three-view rendered from legacy Illustrator artwork.
- The drawing showed a 19.30 m span without winglets. Used that span for this build and left the 21.4 m catalog entry unchanged.
- The fin tip skewed despite a mirrored front trace. A 14-point circular profile scaled by the vertical loft produced an elliptical section. All nine sampled rows across the cap shared one midpoint in the overhead render.
- A rear photo showed open exhausts. Removed projecting plugs, recessed the outlets about 0.96 m and trimmed the pylon corners clear of the rims. Oblique views revealed the depth more clearly than the straight rear view.

## RQ-4 Global Hawk (Q4)

Dorsal single engine, long wings and V-tail. Raster three-view supplemented with exterior photos.

- A mirrored horizontal stabilizer pair followed the V-tail cant. Raising the roots 0.38 m and shortening their trailing edges 0.40 m concealed the panels inside the tapered tail deck.
- Insetting each ventral fin by 0.125 m kept the roots inside the deck at 21 degrees of outward cant. Straightening the leading edge removed a visible wedge.
- A separate wedge cut angled the intake face 29 degrees aft. The flat-bottomed arch was 1.22 m wide around a 0.88 m fan. These are visual model estimates.
- A tapered exhaust recess about 2.44 m deep reduced the visible back wall in the rear view.

## Bombardier Global 7000 (GL7T)

Rear-engine business jet with a T-tail, modeled from a raster three-view and photos.

- Each wing carried six underside strakes. Matching the outboard strakes to the inboard pair gave a consistent length of about 1.42 m and depth of 0.23 m.
- Rounding the outer nacelle still left a sharp inner inlet edge. A circular lofted cut tapered from a 0.785 m mouth radius to a 0.720 m throat radius over 0.18 m.
- Both spinner cones remained visible in oblique views. The revised cut preserved the top-down icon and the build had zero open edges.

## Dash 8-Q400 (DH8D)
High-wing twin turboprop, T-tail. Airline raster re-laid at 40 px/m. One build forked from the Dash 8-300.
- Assigning a different-size drawing to all three views cleared the part traces but left 16 part records and the hidden main model setting. The builder reported no shared volume even after the primary surfaces were retraced and rendered individually. After the owner removed the 12 empty records and changed visibility, the combined build succeeded. Check both the part table and hidden classes before rebuilding a fork.
- Side and underside photos showed two canted strakes aft of the main gear. A mirrored CSG fin about 3.6 m long reproduced the pair.
- Lowering the wing-root fairing crown into the wing and narrowing its shoulders removed a hump visible head-on. Some faceting remained under the wing.
- Rounded oblong chin cuts about 0.78 × 0.34 m used separate NURBS negatives. The top-down SVG stayed byte-identical. The recesses were clearer obliquely than head-on.

## Dash 8-300 (DH8C)
High-wing twin turboprop, T-tail. Drawing: 770 x 455 airline raster of the Dash 8-100/200 (sister type) plus -300 photos.
- The drawing measured about 21.5 m long and 24.3 m span at the 2.69 m fuselage scale. Re-laid at 30 px/m as a -300: plugs of 2.35 m ahead of and 1.08 m behind the wing (split from a side photo; gives a 10.0 m wheelbase), outer wings stretched x1.096. Front prop discs erased and the wing edges bridged from original columns.
- The drawing's heights were about 7% larger than its lengths in both side and front; the fuselage followed the published 2.69 m diameter instead.
- Nacelle side shape from photos (the drawing showed a spindle). User rounds: no protruding scoop, an upright cowl face for a flush spinner, a squarer section so the chin mouth spans most of the face.
- Wing-root fairing took five rounds: long hump, box, short flared fillet, slimmer fillet, smoothed back. The final fillet is in surfaces.md.
- Flap-track fairings as rounded NURBS pods, not CSG plates (user, from an underside photo).
- Props: shaft as spinner backplate to clear the cowl face. Chin mouths as NURBS negatives (CSG ovals collapsed to hexagons).
- File 1.21 MB with 18,268 triangles.

## Legacy 600 (E35L)
Twin rear-engine bizjet, T-tail. Drawing: 770 x 455 ERJ 135 raster (sister type) plus Legacy photos.
- Front view 7.8% larger than the top and overlapping its crop; re-laid at 40 px/m. The side scale came from the fin-top bullet (the aftmost feature in both views), not the stabilizer tip.
- Belly-to-ground looked 0.47 m different between side and front until fairing was compared with fairing.
- Legacy winglets drawn on from photos, canted to make the catalog span. Ventral strakes, belly fairing and flap-track fairings from photos.
- Nose disc fixed by tiny first stations (0.3/0.6/1.1 px). Winglet plate gap fixed by extending the plate root 3 px along its line.
- Dumbbell tyres built 7% small with the usual 1/1.08 pre-scale; unscaled was right.
- Main leg tops at the front trace's wing mid-height poked through the upper surface at 61% chord; lowered 0.13 m.
- User feedback on nacelles: taper like photos; inlets larger (lip widened first, cut r 0.52 m); centred, not high; round lip ring instead of a fat oval.

## King Air 350 (B350)
Twin turboprop, T-tail. the-blueprints.com raster.
- Side view drawn 2.2% small and front tilted 0.5 deg: abandoned the first session and re-laid. `view_set_offset` rotation can level a view, but scale cannot be fixed in a session.
- T-tail drawn too tall in the front view clipped at the entered height; lowering only those outline points fixed it.
- Dorsal fillet as a constant-width CSG plate ending inside the fin. Chin intakes in one deep nacelle loft plus a cut. Props from the spinner (`bladeOutline` starting inside the spinner). Gear sets with twin mains worked.

## G650 (GLF6)
Twin rear-engine bizjet. Blueprint poster, gear-up side view.
- Inverted the poster (threshold about 105); gear drawn on from photo stations using window pitch as a ruler.
- Canted winglets as flat CSG plates after loft versions gapped or built lumpy tops. Fin-top cap as a separate teardrop z-loft.
- A lip centred 3 px above the body made the inlet look high: keep lip stations on the body axis. Rotor depth 0 = model mid-length, about 1 m per unit.
- Gear-set test rejected (single wheels, vertical legs, no retraction).

## An-12 (AN12)
Four-turboprop. Low-res GIF with a squashed top view.
- Per-view scales resampled to 30 px/m. Drawn prop discs erased and the wing band rebuilt.
- HF antenna wires as round NURBS tubes. Prop blades from `bladeOutline`; `trapezoid` ignores `tipRatio`.
- Human-edited outlines cannot be read back (B9).

## A300-600, A350-1000, A340-300, A310 (A306, A35K, A343, A310)
Airbus DWGs (mm, 1:1), built in parallel by one agent each.
- Folder named A30B held an A300-600 DWG: check the ICAO against the drawing.
- Flat CSG arrowhead wingtip fences at the rear of the tip; canted A340 winglets buried on slanted tips; A350 sharklet folded into the wing loft.
- Gear drawn onto the A310 from the Airbus AC document. Height mismatches handled by waiver (A306) or entering the drawing height with approval (A343).

## 737 family (B734, B736, B737, B738, B739, B37M, B38M, B733, B735)
- B738 built from the winglets drawing under the plain catalog type (winglet span). Parts mapped from B739 with one linear map per view and region.
- Blended winglets: two-piece arc + blade with matched NACA sections; a small joint remains (iconizer limit).
- B736: airfoil fin and tailplane with thin front traces (drawn twice too thick); low dorsal fillet as a Bezier; side-view gear drawn 0.35 m long (raised to match the front). Engine station disagreed between views by 1.1 m: check against gear stations and a sibling drawing.
- B739: built nacelles sat 0.5 m higher than their traces; measure the built nacelle before cutting. Oblique screenshots misled the cut placement twice.
- B737: a long continuous forebody built a 0.64 m flat end; a tiny finite first section fixed it.
- B37M: tyres snapped to staggered positions until the axle became a narrow spine with end blocks buried in the tyres.

## 747 and 777 family (B742, B743, B744, B748, B772, B773, B77L, B77W, B779)
- B779: render over 16 MP was refused by the review page; cropped and restarted.
- B744: nose cap must share the fuselage `loftProfile`; dimension lines in the PNG erased per view. 18 tyres plus four fans took it to 1.6 MB.
- B742: one continuous nose loft beat cap + tip lofts; a short separate lip loft gave rounded inlet shoulders.
- B773: a leaking flood fill built a hollow fuselage with no warning; compare outline area with the silhouette. Cowl, core and plug as separate lofts.
- B772: a CSG strut with 1.7 px overlap built 13 px forward (B4); start legs 20-25 px inside the body.

## 707, 727, 757, 767, DC-10, MD-11, MD-90 and others (B701, B703, B721, B722, B752, B753, B762, B763, B764, DC10, MD11, MD90)
- B701: complex tyre attachment and rotor calibration findings; CSG horizontal tail accepted as a disclosed exception after NURBS built unequal tips.
- B753: `flip: true` lost a spinner cone; `flip: false` with opposite directions fixed it and became the default.
- B762: half outlines with `symmetric: true` built open edges (B19).
- DC10: built nacelle positions went stale after an unrelated pylon edit; a CSG plate with top + side + front traces made every build fail with a server error.
- B721: a support roof inside the inlet showed as prongs from a close angle; check supports through the whole cavity.

## P-180 Avanti (P180)
Canard twin pusher, T-tail. No-gear clean drawing.
- Gear composited from a low-res gear-down drawing. Pusher props `flip: true` with opposite directions, negative depth.
- `retractable` gear did not keep stubs out of the icon; two negative parts with top traces placed above the model did (a deliberate B5 exploit, with the user's go-ahead). This no longer works; see gear.md.
