# Structure and integration

## Trace the reaction back to the frame

Draw each loaded body in isolation. Put an arrow where the piece, belt, payload, or obstacle pushes on it and draw the reactions at the supports. Then apply those reactions to the next body. Repeat until the forces reach chassis rails and wheels. Include drive reactions, reversals, loads near the end of travel, and off-center loads. The torque at the motor and the load on a bearing or tube wall can be governed by different events.

A load F at an overhang e creates a bending moment F × e at the adjacent support. With two ideal radial supports spaced L apart and the same load beyond one support, the near support reaction has magnitude F(1 + e/L) and the far reaction has magnitude F × e/L in the opposite direction. Moving the load between the bearings can matter more than increasing shaft diameter. The ideal reactions give a first estimate. Check shaft deflection, bearing alignment, tube-wall deformation, and load sharing with the actual geometry.

Preserve material where force enters a plate and along the route between mounts. Find the narrow net section between holes, the edge distance in the load direction, and any region that can bend away from its support. A wider bracket can still rock if the fasteners are clustered. On hollow tube, distinguish a joint that clamps both walls through an appropriate sleeve from one that transfers load into a single wall or an insert. Inspect clamp retention, hole bearing, edge tear-out, and tube crush for the actual fastener, stock, and load. Evaluate permanent bending and repeated looseness separately.

## Choose what locates and what clamps

| Interface | Design question |
| --- | --- |
| Plate to frame | Which face sets height, and which features prevent shift or rotation when the joint is tightened? |
| Shaft and bearing | Which fits locate the assembly radially and axially, and how does the other support deal with manufacturing variation? |
| Guide to tube | Which surfaces constrain the intended motion, and what clearances prevent binding when rails are out of parallel? |
| Fastener stack | Are the usable threads, nut insert, washers, bearing rims, and tool sockets all represented where they matter? |
| Belt or chain adjuster | Can the adjuster be moved, measured, locked under load, and revisited after wear with the mechanism installed? |

Plan the actual build sequence with a section through the joint. For each captured nut, shaft, or closed belt, decide which face it enters from and what closes access. Model socket and wrench space for the steps that matter. Leave access to sensor connections, cable routes, pinch-sensitive wiring, hard stops, and parts expected to wear. Try removing a roller or motor from the whole robot assembly and check what else has to come out. A mechanically elegant subassembly can be an expensive repair if it must be extracted through a battery tray.

## Own shared dimensions at interfaces

Use a fixed robot coordinate system tied to physical chassis and ground interfaces. In a top-down layout, dimension across subsystem boundaries once. Build the roller axis, bearing pattern, and clearance space from that layout, then place the assembly by the same location. For purchased parts confirm the configuration, mounting surface, units, coordinate transform, and whether the export has usable solid bodies. Use a labeled envelope for early packaging when appropriate and name the checks it cannot support, such as hub engagement and fastener seating. [Course top-down design](https://frcdesign.org/learning-course/stage1/1d/top-down-design/) · [FRCDesignLib components](../examples/frcdesign-stage-1/frcdesignlib-components.md)

**The shared numbers were conditional.** The modeled swerve module's seating interface produced a 1.601-inch tube-bottom height where the course layout used 1.750 inches. Ground clearance had to be derived again from the selected assembly. The simple gearbox tie bolts projected only about 0.016 inch beyond the nominal nut and stack, measured to the tip. A tip or chamfer can be present while the usable threads have yet to engage the locknut insert. Carry a thread, nut, and stack check alongside the basic CAD seating check. [Drivebase case](../examples/frcdesign-stage-1/drivebase-subsystems.md) · [Gearbox fastener case](../examples/frcdesign-stage-1/frcdesignlib-components.md)
