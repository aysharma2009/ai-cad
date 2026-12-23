# Plates, gussets, and motor mounting

## Drive the outline from the mounting interfaces

1. Locate bearings, mounting holes, boss holes, and other interfaces first. Include construction geometry representing motor cans, rotating envelopes, and wrench or shaft insertion space when applicable.
2. Establish the critical material around each hole. In the bearing plate exercise the radial allowance outside the hole is 0.25 inch. With a 1.125-inch bore this makes a 1.625-inch construction diameter around the bearing. Use the actual edge-distance or strength requirement for a loaded part.
3. Use concentric corner arcs and connect them with tangent lines. Set equal radii when the lands serve the same purpose. The natural outer envelope of equal lands is a useful starting point for a convex plate. Use a concave perimeter or deliberate cutout when it frees access or removes area that supplies no useful load path. Preserve meaningful ligament around the holes.
4. Constrain the contacts and close the profile. Inspect for tiny segments, untrimmed lines, coincident edges, and redundant auto-constraints. In the course, holding Shift while placing sketch geometry temporarily suppresses automatic constraints. A simple debugging pass is to hide construction geometry and select the filled extrusion region.
5. Extrude as a separate body. Check thickness, material, bolt head and washer access, hole sizing after the chosen process, and interference at both faces.

For Section 2 Exercise 1, build the two-hole plate repeatedly using the same design intent. Try a different separation and angle and then a three-hole outline. The third hole changes which tangent segments are needed. Check that the outline follows the moved centers. The local run rebuilt the pair with a 0.75-inch rise and added a third bearing to force the change in outline. [1A S2 Exercise 1](https://frcdesign.org/learning-course/stage1/1a/section2-exercise1/)

## Connect tube interfaces with gussets

Place the gusset on the common mounting face. Use or Project the center of a deliberate hole in each attached tube, then control hole diameter for the specified fastener. Build an outline from the extreme centers. Reserve arcs for corners of the outer path. Connect the holes in both tubes with enough material for the load path. Check that all selected holes have corresponding holes underneath, allowing for layer order and insertion side. Repeat for a second joint with a different pattern. [1A S2 Exercise 2](https://frcdesign.org/learning-course/stage1/1a/section2-exercise2/)

For a plate that must follow the supplied tube’s precise holes, project the local interface deliberately. If the plate owns a mounting pattern and the stock is drilled to match, constrain it from tube faces or centerplanes and the stock datum. A chain of individually projected pattern edges gives the plate many opportunities to lose references when the length changes. The course asks you to model the gusset manually here because a generated gusset can restrict outline edits and break when a tube changes.

For Section 2 Exercise 3, make three gussets and a full side plate. Start each repeated hole row with one referenced seed per tube, then pattern from it. Mirror the repeated geometry across an explicit centerline if the interfaces are symmetric. If the stock changes, verify the pattern phase as well as the spacing. Use aluminum where stiffness and load transfer drive the connection and evaluate polycarbonate for flexible, impact-resistant panels. Check the required properties of the specific thickness and grade before using either as structure. This exercise does not prescribe all dimensions, so record your choices. [1A S2 Exercise 3](https://frcdesign.org/learning-course/stage1/1a/section2-exercise3/)

## Mount a motor as a component interface

Use the course's CIM-class practice pattern as a specific model. Locate the 2.5-inch motor can envelope from the face or edge of the tube with a dimension that represents clearance. Make the protruding boss opening 1.25 inches for this exercise. Add 0.196-inch clearance holes on a 2-inch diameter bolt circle for the exercise's #10-32 mounting screws. Orient the first hole to the chosen motor pattern and circular-pattern only the positions it supports. The local example uses four holes at 45-degree increments between axes, spaced 90 degrees apart. The top plate arc follows the motor envelope. [1A S2 Exercise 4](https://frcdesign.org/learning-course/stage1/1a/section2-exercise4/) · [CIM-class motor lesson](https://frcdesign.org/learning-course/stage1/1b/motors/)

Open the updated exercise in a side view. Inspect can-to-tube space, the central bore, and screw access. Reuse the interface on the superstructure to decide where the motor can sit without obstructing the panel or other hardware. Verify the selected motor's boss, threads, hole angles, shaft geometry, connectors, cable exit, and allowable thread engagement against its model or drawing.

## Prepare geometry for the driven process

- Lay out ribs and pocket boundaries after the bearing, bolt, and mounting interfaces settle. Add them after design review when the exercise permits. Keep a baseline to quantify volume removed and check every ligament. The tool radius and stock thickness limit which pocket corners can actually be produced. [Two-stage gearbox lesson](https://frcdesign.org/learning-course/stage1/1b/exercise2/)
- Use material, thickness, and a stable name in the CAD and downstream outputs. Measure it on the finished solid once. A drawing or flat export should make the profiled face, hole size, and affected stock obvious.
- Treat nominal bearing OD as an interface placeholder. A clearance, transition, or interference fit depends on the specific bearing and manufacturing process. Record the chosen fit, hole preparation, and how it will be checked.
