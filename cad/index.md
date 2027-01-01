# CAD library index

- [Course-learning workflow](course-learning.md)
- [CadQuery and FRCDesignLib build workflow](cadquery-build.md)
- [Designing FRC mechanisms from scratch](design-practices/README.md) covers architecture selection, power trains, structure, game-piece motion, arms and elevators, and verification.
- [Training and deliverable inventory](training-inventory.md) links the complete sequence, model archives, and integration notes.
- [Agent handoff](agent-handoff.md) maps the workflow to Codex, Claude, and other environments.

Examples are indexed here as they are captured. Each entry should make it possible to find a relevant precedent without opening the original CAD first.

| Example | Part or process | Reusable practice | Evidence |
| --- | --- | --- | --- |
| [Robot reconstruction](examples/robot-reconstruction.md) | Elevators, shooters, intakes and drivebases | Track source revisions, isolate inferred dimensions and test against withheld evidence | Community reports and proposed checks. No verified robot dimensions. |
| [FRCDesign.org Stage 1A and 1B](examples/frcdesign-stage-1/README.md) | Course practice and reference map | Translate the exercises to any CAD workflow and record assumptions with the source | Linked course lessons, reproducible local models and [execution record](examples/frcdesign-stage-1/practice-record.md) |
| [Part Studio fundamentals](examples/frcdesign-stage-1/part-studios.md) | Tube, sketch, drive frame, superstructure | Use stable planes, separate stock bodies, mirror about meaningful datums, and rebuild after a layout edit | 1A Section 1 exercise builds and targeted overlap/spacing checks |
| [Plates and gussets](examples/frcdesign-stage-1/plates.md) | Bearing plate, framing gusset, polycarbonate side plate, motor mount | Design around interface centers, pattern from a seed, and finish outlines and pockets around the load path | 1A Section 2 bearing, gusset and motor plate exercises |
| [Frame assemblies](examples/frcdesign-stage-1/assemblies.md) | Rivets, swerve modules, bolts, repeated instances | Anchor the frame and verify hardware seating, patterns and joint access | 1A Section 3 placements, opposing rivets and module pattern checks |
| [Power transmissions](examples/frcdesign-stage-1/power-transmission.md) | Motor, shafts and bearings, gears, timing belts, chain | Establish tooth geometry, shaft centers, axial planes and installable hardware | 1B source lessons, calculated centers, and belt and chain models |
| [Gearbox builds](examples/frcdesign-stage-1/gearbox-builds.md) | Single stage, two-stage compound, belt-and-gear | Solve layouts before detailing plates, verify axial stacks, and defer lightening until mounting geometry is stable | 1B exercise solids and comparisons with the published assemblies |
| [FRCDesignLib components in CadQuery](examples/frcdesign-stage-1/frcdesignlib-components.md) | Purchased gears, motor, bearings, spacers, and hardware | Cache the exact configuration, place from verified datums, and recheck the stack after replacing placeholders | Stage 1B gearbox rebuilt using 13 versioned library selections |
| [Two-stage CadQuery gearbox](examples/frcdesign-stage-1/two-stage-library-gearbox.md) | Stage 1B Exercise 2, dual motor compound gearbox | Clock both gears on the shared hex shaft, set the axial gear planes, and use actual spacer widths | FRCDesignLib component export, parametric plates and shafts, and STEP verification |
| [Practice mechanisms](examples/frcdesign-stage-1/practice-mechanisms.md) | Stage 1C, eight mechanisms | Design from contact paths, preserve the origin, and test a second operating or assembly position | CadQuery builds with cached parts and layout edit variants |
| [Drivebase and subsystems](examples/frcdesign-stage-1/drivebase-subsystems.md) | Stage 1D and 1E | Commit origin and packaging datums, then use them to place subsystems and check changes | Top-down drivebase and packaging exercises |
| [Stage 2 mechanism projects](examples/frcdesign-stage-2/README.md) | Shooter, pivot, slapdown, cascade elevator | Start from motion, load path and contact geometry, then model and test the governing interfaces | CadQuery projects, source studies and operating poses |
| [Worked design reasoning](examples/design-reasoning/README.md) | Roller contact, motor sizing, gearbox stack, and cascade elevator loads | Recalculate a design after changing a governing input, then choose the test that would change the decision | Course-build observations and labeled sensitivity calculations |
| [Bellypan practice](examples/frcdesign-stage-1/bellypan.md) | Stage 1E diamond pocketing | Fit frame, place equipment, check interference, drill, pocket and verify CNC access | Parametric tube grids and CSV schedules, dense ribs, CNC radii and two STEP builds |
| [Bellypan electronics](components/electronics/README.md) | 19 STEP models and 15 mounting patterns | Place from source datums and protect pads before pocketing | Measured centers, placement helper and [STEP pan builds](examples/frcdesign-stage-1/bellypan.md) |
