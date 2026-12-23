# Part Studio fundamentals

## Establish the coordinate system and inspect the starting model

Use the course’s Exercise 0 as orientation practice. Identify the Part Studio tab, assembly tab, feature list, and parts list. Show the same frame from above, the side, and an oblique view. Verify which face is the mounting plane, which direction is up, and which face you see through when you section or hide a part. In Onshape the course uses right drag to rotate, middle drag to pan, and scroll to zoom. Use a standard view when checking whether things line up. [1A S1 Exercise 0](https://frcdesign.org/learning-course/stage1/1a/section1-exercise0/)

A useful drivebase convention is plan view in XY, positive Z up, origin centered in plan, and ground at Z = 0. The course side layout locates the origin relative to the wheels and ground. A wheel radius and rail elevation serve different purposes. Record both or use a mate connector at the required Z height as the plane for the frame sketch. A bottom view should make it easy to see whether rails and module mount faces occupy the intended height.

## Create and review separate tube solids

1. Determine the outer profile, direction of the hollow core, axial length, wall thickness, and stock hole series. A 2 × 1 tube can be installed on edge or flat. State which face receives holes. Confirm the actual stock wall, corner radii, hole spacing, and offset before production.
2. For the first exercise, extrude each profile as a new body. Try a blind length and deliberately change it. Hollow along the intended stock axis. In Onshape inspect the new/add/remove/intersect choice and the selections in Tube Converter. A nearby body can make the default operation change. Always count parts and look into the open ends. [1A S1 Exercise 1](https://frcdesign.org/learning-course/stage1/1a/section1-exercise1/)
3. Add cross rails as new bodies. If the length is defined by the gap between rails, drive the end from the inside face. Inspect both ends in section and confirm the rails touch or clear as intended. An extrusion that goes to the outside face can look plausible from above while overlapping the side rail. [1A S1 Exercise 2](https://frcdesign.org/learning-course/stage1/1a/section1-exercise2/)
4. Reproduce the joined-body failure by extruding or unioning adjacent profiles in one operation. Then extrude each individually, using a batch operation such as Extrude Individual when suitable. The course exercise spans 2 inches across the symmetry plane. Confirm each body extends 1 inch on either side. A useful diagnostic is to hide one tube and see whether adjacent parts remain in the parts list. [1A S1 Exercise 3](https://frcdesign.org/learning-course/stage1/1a/section1-exercise3/)

## Reduce dimensions by expressing the design intent

- Anchor the design to the origin or to a named interface. Plan which dimensions control the layout. Use equal dimensions, symmetry, mirror, and coincident relations for geometry expected to remain related. Use construction centerlines to make the symmetry visible during edits.
- Drag a sketch entity or inspect solver state before accepting the sketch. An underdefined sketch can regenerate in more than one position. An overconstrained sketch often means an automatic horizontal, vertical, or coincident relation duplicates a dimension. Inspect the relations at the moving entity and remove only the redundant relation.
- For the Exercise 3.2 rails, use the existing 4.25-inch module gap and 1-inch tube-width definitions. Add a single dimension for the rail spacing of 8 inches. Mirror about the center instead of applying two independent offsets. Define clearly which lines the spacing relates to. The local exercise treats it as center-to-center.
- For Exercise 4, build one portion of the drive frame, then mirror it about both axes. Keep the gap to the module and the overall width driven independently if that matches the layout. Use equal to make width and length follow together for the square variant. Verify chassis centering, ride height, component independence, and room for modules. [1A S1 Exercise 4](https://frcdesign.org/learning-course/stage1/1a/section1-exercise4/)

## Build rectangular and angled superstructures from a side layout

**Exercise 5.** Make a side layout first. Locate the upper and lower surfaces of the structure, the rail profile, and the height above ground. Start the post sketch on the cross rail face and project the needed side layout references into that face. Terminate the posts at the upper frame interface and drive the horizontal member from the post geometry. The exercise asks for zero new dimension values in the downstream features because its layout already drives the dimensions. Local changes to rail spacing and height should move the posts and resize the upper member. [1A S1 Exercise 5](https://frcdesign.org/learning-course/stage1/1a/section1-exercise5/)

In this exercise the superstructure uses 1/16-inch wall and Tube Converter auto-offset. It uses the centered option for the drivetrain rails. Those offsets belong to the modeled stock and mating hole patterns. Before switching them on another design, identify the stock face, the direction that holes are measured from, and how a saw cut or tube flip moves the first usable hole. A matching pitch with a different start offset still creates a misaligned joint.

**Exercise 6.** Use the side layout to place the base, upright, and diagonal. Sketch the diagonal as an aligned rectangle or build it from a centerline and the section width. Constrain either its angle or the endpoints that determine its angle. Preserve the relation between the top corner of the diagonal and the top of the upright when reproducing the course example. Finish the ends in a way that can actually be cut. Check the entire end section for intrusion because a centerline endpoint can clear while a corner crosses the boundary. Revise the rise and rebuild. The local square-cut diagnostic gives the diagonal a corner relief derived from the neighboring member and checks that solid overlaps stay at zero. [1A S1 Exercise 6](https://frcdesign.org/learning-course/stage1/1a/section1-exercise6/)

## Diagnose common failures before adding detail

| Symptom | Check in the model | Fix at the driving feature |
| --- | --- | --- |
| Several members move as one body | Count solids and inspect the extrusion operation | Create independent bodies before hollowing or drilling |
| Tube looks solid in a hidden-line view | Look into both ends and cut a section | Hollow along the stock axis and ensure the cavity cutter opens the ends |
| Looks centered until a width edit | Compare opposite sides against the same datum | Mirror about the datum or constrain both sides to the shared layout |
| Posts float off the rail after moving the rail | Roll back to the post-profile plane | Place the sketch on the intended interface or derive both from one reference |
| Hole rows visually align but hardware will not fit | Measure seed offsets and axis directions | Drive from the correct stock face and center, then pattern from a seed |
| An angled tube intrudes at a corner | Intersect finite solids across the joint | Change the end treatment or add a verified gap in the layout |
