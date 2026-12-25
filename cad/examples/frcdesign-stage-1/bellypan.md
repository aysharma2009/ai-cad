# Bellypan practice · Stage 1E

[Course pocketing lesson](https://frcdesign.org/learning-course/stage1/1e/exercise3/) · [Electronics layout](https://frcdesign.org/learning-course/stage1/1e/exercise2/) · [Local drivebase datums](drivebase-subsystems.md)

## Team workflow · frame first

The team requested this sequence and CNC-friendly corners. It supersedes the earlier sharp-corner study. The Stage 1E lesson supplies the mirrored 45° diamond idea. Its 0.150 in ribs are an example. This revision keeps 0.200 in ribs.

1. Derive the pan from frame geometry. Reference rail contact faces, crossmembers, wheel sweep and ground datum. In Onshape use a derived frame sketch and linked offsets. For the local generator enter dimensions or supply a simple XY perimeter in custom_outline. It replaces the rectangular blank and corner reserves. Allow for material added at concave fillets. Use the actual rail holes in additional_holes and set rail_pattern to null for irregular frames.
2. Select devices from the [electronics library](../../components/electronics/README.md). Place footprints from the STEP datums. Reserve battery insertion, connector exits, cable bends, hands and tools. Set battery to null to omit it.
3. Check interference before drilling. Enter projected robot obstacles including moving sweeps in robot_keepouts. Check the exact assembly at all operating positions, including above and below the sheet. The script only checks supplied planar geometry. Empty keepouts do not establish robot clearance.
4. Transfer confirmed holes and strap slots. Review fastener stacks and underside access. Keep bearing areas, cable routes and supports intact using solid_zones. Then pattern and trim diamonds. Omit fragments that cannot hold the radius or web.
5. Verify CNC access on the finished geometry. Match cutter, corner radius, slot width and stock to the shop. Inspect the CAM simulation for fixture clearance, tool reach, cut order and loose slugs. Verify drills separately. Deburr cut edges and inspect the first part before assembly.

## Configure and rebuild

Copy [pan.json](pan.json) to a project name and run python export_pan.py my-frame.json from this directory. The STEP and labeled SVG use the configuration basename. Without arguments the script rebuilds the two square examples with width and length overridden. Dependencies are Shapely 2 and cadquery-ocp-novtk. Run python test_pan.py to exercise alternate frames and rejection cases.

Coordinates are inches with the pan top at Z zero. Equipment rows contain catalog key, X, Y, counterclockwise degrees and proposed drill **in mm** or null for placement only. Additional holes use X, Y, diameter in inches. Keepouts and solid zones are lists of polygons made of XY pairs. Keepouts exclude components, holes and pocketing. A solid zone only blocks pocketing. The horizontal cross tube follows cross_tube_y. For other orientations set its width to zero and supply measured polygons and holes. The width-based rail inset is conservative on irregular shapes.

## Parametric tube mounting

Team guidance calls for tube-driven holes. [Reference frame](../../components/drivebase_subsystems.py) rail starts follow the top, left, bottom and right tubes in the +X, +Y, −X and −Y directions respectively. The perimeter tube end reserve is 4.625 in, distinct from the larger pan corner clearance. The default rail_pattern selects every sixth hole on the 0.500 in grid starting 0.250 in from each tube start. It seeds near midspan, leaves at least 1 in at the ends and follows rail width. The 0.196 in frame_drill matches the reference. Legacy rail_hole_y lists override the perimeter pattern.

The proposed cross_pattern starts at midspan and repeats at 4 in pitch, leaving at least 2 in from either end. Its offset is measured in +Y from the tube center. The cross tube runs from the left rail inner face to the right rail inner face. The source cross tube is undrilled. Confirm matching holes, gusset clearance and fastening access before machining. Set either pattern to null to omit it. On custom outlines disable both patterns unless their datums are confirmed.

[26 in tube coordinates](bellypan-26-tubes.csv) · [28 in tube coordinates](bellypan-28-tubes.csv). Each export includes 20 rail holes and five proposed cross holes. Coordinates are measured from the pan origin and stations from each tube start. Additional manual holes are excluded from these schedules.

## Local mounting support

The team wants more ribs and open material under electronics. Component and battery footprints check clearance only. The new defaults use 2.5 in pitch (previously 3.5), 0.200 in ribs and a 0.55 in perimeter band. The hole_margin setting protects 0.300 in from each hole and strap slot edge to relief cuts. Trim diamonds along the mounting area before rounding. The center tube blocks placement but can have relief underneath. Add solid_zones for actual bearing surfaces, frame attachment strips or adhesive. Verify support for the loaded battery and insulation from exposed terminals. The geometry checks do not establish strength.

## Rebuilt examples

| Frame | Layout | Solid | Through pockets |
| --- | --- | --- | ---: |
| 26 in | [SVG](bellypan-26.svg) | [STEP](bellypan-26.step) | 150 |
| 28 in | [SVG](bellypan-28.svg) | [STEP](bellypan-28.step) | 194 |

Both have 39 holes and two strap slots. These examples assume 1/8 in sheet, a 1/4 in end mill, 3/16 in outline and relief radii, 0.155 in slot radii and 0.320 in slot width. Profile corners are tangent circular arcs in STEP. The planar cutter sweep approximation allows 0.0005 in numerical tolerance. The 0.120 in minimum web check applies between attachment features and from them to edges and reliefs. Relief pairs retain 0.200 in. Each STEP reopened as one valid solid.

The battery seat moved 0.90 in left to clear the rail inset. The PDH is at (-4.6,-4.6). The radio has a placement outline only. Provide its holder pattern or a solid adhesive zone before machining. All hardware sizes, restraint dimensions, placements, wheel reserves and cutter assumptions require confirmation for a real build. The earlier assembly builder has independent coordinates. These examples have no supplied robot-specific keepouts, structural validation or CAM simulation.


