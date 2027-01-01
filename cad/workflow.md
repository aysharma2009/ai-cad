# FRC CAD workflow

Use the [course-learning workflow](course-learning.md) to capture reusable design knowledge from exercises. Use the [CadQuery build workflow](cadquery-build.md) to turn a design brief into a checked assembly with FRCDesignLib parts.

The [workflow diagram](workflow-diagram.md) shows how the steps connect. The [agent handoff](agent-handoff.md) describes how to reproduce them in a new environment.

For a mechanism starting from a blank page, open the [mechanism design practices](design-practices/README.md). Draw the operating motion, contact, drive, and reaction paths, then use the chapter for the governing constraint before selecting parts.

## For a new part or revision

1. Identify the part's job, its assembly interfaces, and how it will be made. Record the known dimensions, hardware, material, and manufacturing constraints that affect the design.
2. Search the [library index](index.md) for similar parts or techniques. Check why the examples worked and whether the same conditions apply.
3. Plan the model around the dimensions and references the designer expects to change. Choose the feature order and any assembly references with those changes in mind.
4. Model the part and check the requirements that apply, such as fit and motion in the assembly, tool or fastener access, and fabrication constraints. Record any checks that still need the original assembly, a supplier model, or a physical prototype.
5. Deliver the requested CAD or design guidance. Include the design inputs, meaningful assumptions, and relevant library examples so the next designer can follow the choices.

## Reconstructing an existing robot

Use the [robot reconstruction example](examples/robot-reconstruction.md) when working from photos, drawings or technical binders. Identify the team, season and revision. Separate measured dimensions from estimates and keep proposed improvements separate from the reference model. Use the [CadQuery build workflow](cadquery-build.md) for catalog selection and export checks.

## Practices from the Stage 1A and 1B builds

- Start from the intended coordinate system and mounting interfaces. Drive symmetry, tube ends, and downstream part geometry from shared layout references. Rebuild after a meaningful layout edit and inspect the parts that were expected to follow. [Part Studio fundamentals](examples/frcdesign-stage-1/part-studios.md)
- Lock the mounting holes, bearing seats, and clearance envelopes before drawing the plate perimeter. Pattern holes from an appropriate seed. Defer lightening until mounting geometry and load paths are reviewed. [Plates and gussets](examples/frcdesign-stage-1/plates.md) · [Gearbox builds](examples/frcdesign-stage-1/gearbox-builds.md)
- Set the assembly base and seat one instance at the actual contact faces. Then replicate. Confirm instance orientations, selected hole matches, and bolt or rivet engagement with the real stack and insertion direction. [Frame assemblies](examples/frcdesign-stage-1/assemblies.md)
- For a transmission, solve pitch geometry in the layout and record the ratio and direction before placing components. Verify the stack and component envelopes in an axial view. For belt and chain, use an available whole-length component and rebuild the center distance from it. [Power transmissions](examples/frcdesign-stage-1/power-transmission.md)
- Review geometry first against the supplied requirements, then against the reference model. Record assumptions, which checks ran, and what requires the exact supplier part, assembly, or physical verification. [Course practice process](examples/frcdesign-stage-1/README.md) · [Practice record](examples/frcdesign-stage-1/practice-record.md)
- When a purchased part governs an interface, select its exact library configuration. Record its source version and import datum, and recheck the surrounding geometry against the actual component. [FRCDesignLib components in CadQuery](examples/frcdesign-stage-1/frcdesignlib-components.md)

## Practices from the mechanism projects

- Draw the game-piece path and motion limits first. Identify the fixed supports, driven bodies, and axes before modeling the supporting plates. Test both ends of travel and check intermediate poses when an obstacle lies in the sweep. [Practice mechanisms](examples/frcdesign-stage-1/practice-mechanisms.md) · [Stage 2 projects](examples/frcdesign-stage-2/README.md)
- Use real mounting faces to resolve a source-dimension conflict. Validate imported solids before reuse, check whether a simpler supplier representation preserves the needed interface, and record the exact geometry used in the checks. [Drivebase and subsystems](examples/frcdesign-stage-1/drivebase-subsystems.md)
- Derive ratios and displacement from the selected stages and check the result against the source. Keep a short record of what was expected to change after an edit and compare it to the measured result. [Stage 2 projects](examples/frcdesign-stage-2/README.md)
- Size the drive for the required output speed and torque together. Solve the function-critical gap or stroke first, then see which purchased parts preserve it. Use the actual axial stack and component datums when judging fit and play. [Power trains](design-practices/power-trains.md) · [Worked design reasoning](examples/design-reasoning/README.md)
- Record the original assumption, the result that challenged it, and the next test that could change the decision. Check the most consequential uncertainty first and state which operating conditions the evidence covers. [Verification](design-practices/verification.md)

## Bellypans

Follow the team’s [frame-first bellypan process](examples/frcdesign-stage-1/bellypan.md). Derive the pan from the actual frame, place the chosen electronics and battery, then check the rest of the robot for interference and service access. Transfer mounting holes only after placement passes. Protect supports and wiring before lightening. Finish with a manufacturing review of every profile, including frame notches, strap slots and trimmed diamonds. Use configurable cutter-compatible radii and verify the finished toolpaths.
Use electronics footprints for placement checks. Continue the dense diamond pattern underneath them. Leave local stock around holes and slots, and specify any additional solid support zones explicitly. See [local mounting support](examples/frcdesign-stage-1/bellypan.md#local-mounting-support).
