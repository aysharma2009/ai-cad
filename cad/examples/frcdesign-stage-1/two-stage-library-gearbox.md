# Stage 1B Exercise 2 · Two-stage gearbox with library parts

The exercise teaches how to lay out a compound transmission, create one shared gearbox plate design, place the two gear stages on their axial planes, and lighten the plates while preserving the mounting areas. The local rebuild uses CadQuery for the custom geometry and FRCDesignLib STEP solids for the purchased parts. [Course lesson](https://frcdesign.org/learning-course/stage1/1b/exercise2/) · [Reference assembly](https://cad.onshape.com/documents/ce41613fac38db8c00e65020/w/a65651477167d5e36fe871c0/e/c3e5ef3db7b29c62589dbacb)

## Design knowledge to keep

- Lay out the second stage from the output back toward the intermediate shaft. On that shaft, give the driven first-stage gear and the second-stage pinion separate axial positions. Calculate each mesh center from its own pair of pitch diameters.
- The two motors contribute torque to the same first-stage gear. Both branches use the same 50:12 reduction. Only multiply by 50:20 when following the rotation into the output stage. At 20 DP the center distances are 1.550 and 1.750 inches. The combined reduction is 125:12, about 10.417:1. Two external meshes preserve input-to-output rotation direction.
- Build both plates from the same hole definition. Select actual motor bolt locations on the bolt circle, and keep them clear of the bearing bores. Add lightening after the holes, edge distances and stock thickness are established. Be explicit about how the cutting tool and load paths limit the pocket shape.
- When two gears share a hex shaft, align the actual hex bores before checking tooth engagement. Check pulley or gear width, bearing positions, axial endplay, and retention separately from the pitch-circle sketch.

## Reproduce the build

1. Ground the intermediate axis and place the two motor axes symmetrically. Set the output axis from the second-stage mesh. Use the nominal 1.125-inch bearing bores, 1.25-inch boss openings, 2-inch motor bolt circles and 1/4-inch plate thickness from the exercise.
2. Reuse the Falcon motor, 12T pinion, bearing, motor spacers and fastener selections from the single-stage build. Pull the configured WCP 50T pocketed gear, WCP 20T steel gear, output shaft spacers, and 2-inch socket-head screws. The [component catalog](../../components/frcdesignlib.json) pins the cached exports. [Versioned WCP gears](https://cad.onshape.com/documents/8ca1bcd2ce433ef31ae559db/v/3b6bb2afc54c21e3691d79c4/e/77cc8576a7ce824614e92f59)
3. Set the plate gap to 1.125 inches. Use one symmetric plate profile on both sides. Lighten it with two rounded through-cuts while retaining at least 0.15 inch of modeled material to nearby edges or holes.
4. Clock and place the installed gears. Place both pinions against the first-stage gear, then mount the 20T on the same shaft and match its output gear. Use the actual library gear widths to locate the spacers. Keep the purchased components as distinct assembly instances.
5. Verify selected solid intersections at the modeled pose, and export an assembly STEP. The source layout uses XY for shaft locations and Z for stack distances.

## Decisions from the build

- Both shafts have opposed flanged bearings. With the flanges facing outward, the local compound shaft is 1.750 inches long to span the bearing stack. The reference uses a 1.625-inch compound shaft and has three bearings in its instance list. The local output shaft retains the 5-inch length.
- The first local fit left about 0.065 inch of nominal output axial play. The revised position uses a 1/2-inch and a 1/8-inch library spacer behind the output gear and leaves 0.002 inch of nominal clearance in the stack. The compound shaft stack leaves 0.004 inch at the front. Setting the axial position from available spacer thickness made the residual measurable and reproducible.
- The assembly uses four motor mounting screws and four through-bolts with locknuts. The local fastener pattern and hole placement follow the supported interfaces. The screw engagement, full-rotation backlash, and physical bearing fits remain unchecked.

The final STEP round trip preserved 48 valid solids. Both first-stage meshes, the second-stage mesh, shaft bores, bearing seats, and selected assembly clearances passed the modeled interference checks. The second-stage gears overlap axially by 0.496 inch. Each plate's lightening cuts remove 0.133 in³.

From the workspace root with Python 3.12, CadQuery 2.6.1 and the selected cache files available:

```sh
python -m cad.components.two_stage_gearbox gearbox-exercise-2.step
```

The tested Windows headless invocation in the [single-stage rebuild notes](frcdesignlib-components.md#rebuild-locally) also works with the module name `cad.components.two_stage_gearbox`. The [builder](../../components/two_stage_gearbox.py) contains the geometry and checks.
