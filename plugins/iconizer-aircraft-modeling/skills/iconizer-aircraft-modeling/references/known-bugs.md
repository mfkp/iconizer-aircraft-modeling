# Known iconizer bugs

Status as last reported by contributors. Report new bugs to the iconizer maintainer, and when a bug is fixed, update its row and remove workarounds that are no longer needed.

| ID | Bug | Workaround |
| --- | --- | --- |
| B1 | On first load the review page matches the master list and can overwrite the session's dimensions if saved; parts can shift | Do not press Save after a reload; restore a checkpoint to recover |
| B2 | After `publish_prepare` the session stays `active` with no Approve button | Call `workflow_request_approval` by hand |
| B3 | An edit after queuing leaves the old item marked queued at the older revision | Call `publish_prepare` again |
| B4 | The build moves a part by about 1.2x the gap to the nearest body vertex when its overlap check fails (lofts, gear) | Check bounds and overlays after every build; overlap parts generously; list holders before the parts they hold |
| B5 | The top-down icon subtracted every negative part's top trace. Possibly fixed: in December 2026 a CSG negative with a top trace, floating above the model, left the icon path unchanged both mirrored and one-sided (DUCE). A cut that meets the model was not retested | CSG negatives still need only side and front traces. A NURBS negative needs a top trace; one lying inside the host nacelle's plan left the icon unchanged (DH8C). Compare the icon SVG before and after. Do not use negatives to mask the icon; see "Keeping gear out of the icon" in gear.md |
| B6 | Spin preview ignores rpm | Choose rpm without relying on the preview |
| B7 | `outerRadius` is the hub tip radius (undocumented); a fan radius there gives 0.1 mm blades | See the fan recipe |
| B8 | `gear` sets do not appear in `model_view` | Use traced gear parts, or ask the human |
| B9 | No tool shows what a human edit changed | Keep your own trace record (generator scripts) |
| B10 | `model_view` has no free orbit matching the human's view | Ask the user for screenshots of rear and underside |
| B11 | Agents cannot clear a halt | Avoid tests that move parts far or drop fit; checkpoint first |
| B13 | Mirrored NURBS lofts build unequal sides | Separate left/right nacelles; size tyres to straddle the target |
| B14 | NURBS lofts build larger than their traces | Pre-scale traces (see surfaces.md) |
| B15 | An open review tab can rewrite dimensions after a restore | Close review tabs on models whose dimensions differ from the master list; re-check dimensions after builds |
| B16 | Approve is rate-limited ("could not verify your feeder (HTTP 429)") | Space approvals out |
| B17 | A sent session cannot be republished | Download the GLB and upload by hand |
| B18 | The review page's GLB download is rebuilt at the page's dimensions | Set the page dimensions to the session's first; check the GLB |
| B19 | Main-outline symmetry handling is misleading; half outlines with `symmetric: true` built open edges | Complete outlines, explicit centre lines, `symmetric: false` |

B12 (feature request): there is no unattended mode; every step needs a human Approve and every drawing a human upload. Do not work around it.
