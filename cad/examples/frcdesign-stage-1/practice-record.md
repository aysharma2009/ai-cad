# Exercise execution and review record

The models were authored and executed in JSCAD. The public Onshape viewer was used for Exercise 0 navigation and the connector was used read-only to inspect template tabs and the published gearbox assembly structures. The models use a common inch-coordinate convention, including converting 5 mm and 9 mm belt dimensions by 25.4 mm/in. The course exercises were worked from the web lessons, with the Onshape references consulted where noted. The local builds use simplified commercial component geometry and fixed placements. They cover the geometry, assembly planning, and editing exercises without duplicating the Onshape timeline or every tutorial gesture. [Stage 1 course outline](https://frcdesign.org/learning-course/)

## Reproduce the work

From [practice](practice/), with Node.js and npm available, run:

```sh
npm install --no-package-lock
npm run practice
npm run practice -- ./output
```

With the optional output directory, the runner exports all 35 scenes as named, material-grouped OBJ files with the shared `practice.mtl` file. Keep the OBJ and MTL files together. The OBJ vertex coordinates are in inches. Import as inches or scale by 25.4 in a millimeter-based viewer. It also writes seven SVG previews and a JSON report. The OBJ exports are inspection meshes. Use the generator source to change dimensions. [Geometry primitives](practice/geometry.cjs) · [Stage 1A source](practice/stage-1a.cjs) · [Stage 1B source](practice/stage-1b.cjs) · [Runner](practice/run.cjs)

## Stage 1A coverage

| Course exercise | Model or action performed | What to inspect in the result |
| --- | --- | --- |
| S1 E0 · Navigation | Switched between top, right, and isometric views of the live template and opened its Assembly tab. Generated local top, side, and isometric views in `1a-s1-e0-navigation`. | Distinguish feature list from instance list. Identify the rail faces, wheel axes, and origin. |
| S1 E1 · First tubes | Built two hollow profiles and rebuilt the first with depth increased from 4 to 6 inches. | Body count, stock axis, wall, and independent axial extent. |
| S1 E2 · More tubes | Built independent cross rails between the sides of the existing frame. | Both ends terminate at the interior rail interfaces. |
| S1 E3 · Sketch basics | Built a deliberately joined trial, four independent symmetric tubes, a mirrored pair, and two cross rails supported by one spacing parameter. | One trial body becomes four. Tube extents are −1 and +1 inches. Cross rails measure 8 inches between centers. |
| S1 E4 · Drivetrain frame | Generated a mirrored square frame with corner gaps and cross rails. | Confirm six independent rail bodies and measured zero overlap among the rails. |
| S1 E5 · Box frame | Added two posts and an upper crossmember. Rebuilt with 10-inch cross-rail spacing and an extra inch of rise. | The posts move with the rails and the upper tube spans the new post positions. |
| S1 E6 · Triangle frame | Built a square-cut diagonal, base and upright. Increased the rise from 7 to 9 inches. | The diagonal bounding box moves with the upright. Intersection volume remains zero for the three modeled members in both versions. |
| S2 E1 · Plate workflow | Built a symmetric two-bearing plate, rebuilt an offset pair, and added a third bearing. | 0.250-inch radial allowance around the course bore and a perimeter driven by bearing centers. |
| S2 E2 · Gusset | Made a corner gusset and a distinct cross-rail gusset from shared hole center data. | Inspect the stock faces, hole rows and edge distance at each joint. |
| S2 E3 · Superstructure plates | Built three gussets and a polycarbonate side plate using repeated row data. | Right and left repeats share their dimensions. The plate and gussets remain separate parts. |
| S2 E4 · Motor mounting | Built the stand-alone 2.5-inch motor-envelope plate with a 1.25-inch opening and transferred the pattern to the superstructure. | Pattern rotation, boss opening, and motor clearances. |
| S3 E1 · Rivets | Placed four modeled rivets on each of two opposing gusset faces. | Head orientation checked on both sides. |
| S3 E2 · Swerve | Created fixed module surrogates, rivets, and four rotated corner sets. | Four independent wheel instances share one seed pattern, rotated about chassis center. |
| S3 E3 · Gusset setup | Added a cross-rail-to-frame gusset for downstream assembly work. | Check both stock planes and hole alignment. |
| S3 E4 · Full frame | Populated the frame with modules and six module mounting screws per corner. | Verified the local 4-corner and 24-screw counts. |
| S3 E5 · Finish frame | Assembled the practice chassis, box frame, three gussets, side plate, and simplified hardware. | 102 solids in the final practice scene, including separately represented module surrogates and fasteners. |

The public Exercise 0 parts list showed four 17.5-inch perimeter tubes and two 24-inch cross rails of 2 × 1 stock. The local layout uses those lengths, a derived 26-inch square envelope, and a 4.25-inch corner gap. The 2-inch rail center elevation, detailed hole sizing and row phasing, portal height, angle/length of the diagonal, panel thickness, and module surrogate dimensions are practice decisions. The local Triangle Frame has a square-cut relieved diagonal. Its endpoints do not reconstruct the starter sketch's exact joint profile. [Exercise 0 Part Studio](https://cad.onshape.com/documents/1992f75680b0b5ae817636b8/w/7cd54748186a27d162af0a87/e/2cb2d376790249e2cb89e8c9) · [Exercise 0 Assembly](https://cad.onshape.com/documents/1992f75680b0b5ae817636b8/w/7cd54748186a27d162af0a87/e/2cc8d6cf50a39f2b033fe9b5)

## Stage 1B coverage

| Lesson or exercise | Work performed | Measured or calculated result |
| --- | --- | --- |
| Intro, motors, shafts and bearings | Modeled the can, mounting circle, shafts, seats, and spacer stack in the gearbox scenes. | The script uses the nominal 1.125-inch bearing OD where specified and a rounded-hex seat envelope of 13.75 mm from the reference names. |
| Torque, speed, and gear basics | Solved pitch-circle positions and checked each gear path and direction. | 5:1 reverse, 125:12 same direction, and 9:1 reverse for the three exercises. |
| E1 · Simple gearbox | Built the motor plate, opposing plate, seed spacer and an assembled layout. | 1.800-inch center distance. 26 modeled bodies. |
| E2 · Two-stage gearbox | Built the baseline plate, pocketed version, duplicated plate, and compound gearbox assembly. | 1.550 and 1.750-inch meshes. About 0.1503 in³ removed per local plate. 37 assembled bodies. |
| Belt lesson | Built a separate 18T/36T two-pulley layout and generated the 80T smooth belt. | 400 mm pitch length. About 5.186 inches center distance. |
| Chain lesson | Built the 16T/48T #25 sprocket pair with a smooth 80-link chain envelope. | 20 inches pitch length. About 5.862 inches center distance from the approximate chain equation. |
| E3 · Gear and belt gearbox | Built the frame, gusset, plates, spacer, shafts and belt, then populated the assembly and regenerated it with different belt and gear counts. | 300 mm and 325 mm belt closure. Gear centers of 2.000 and 2.050 inches. Baseline belt checked against both plates. 48 assembled bodies. |
| Summary and review | Consolidated practice into the Part Studio, plate, assembly, transmission, and gearbox workflow pages. | The linked Onshape references differ from published instance counts. The differences are retained with each exercise. |

## Verification and open details

- The runner requires positive finite volume and finite bounds for each body. It also checks 15 geometric and arithmetic conditions. These are deliberately scoped to model edits, selected interference pairs, basic placement, and pitch geometry. A complete assembly collision scan and motion study are pending.
- Part Studio examples use sharp-corner hollow tube stock and representative drill rows. The course uses specific stocks and converter settings. Verify faces, tube wall gauges, joint edge distance, and exact hole pattern against the selected parts before fabrication.
- The swerve model uses a simplified body, wheel and motor envelopes. Bearings, shafts, gear teeth, belt tooth profiles, chain links, threads and installed rivet tails are simplified. Supplier CAD, component fits, exact BOM, physical assembly sequence, fastener grip and engagement, strength, manufacturability, and mass were outside the executed checks.
- Key feedback from the practice was to keep planar center geometry distinct from axial geometry and to include an exaggerated edit as part of review. A nominal ratio or expected instance count can be right even though a component shifted to a different axial plane. Inspect both views and name the driving parameters so the next edit is easy to trace.
