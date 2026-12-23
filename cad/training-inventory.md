# Training and deliverable inventory

The training began with the public [FRCDesign Learning Course](https://frcdesign.org/learning-course/) and moved from CAD practice to assembling purchased components, mechanism design from a brief, and independent design reasoning.

| Work completed | Project record | Geometry and evidence |
| --- | --- | --- |
| Stage 1A fundamentals | [Execution record](examples/frcdesign-stage-1/practice-record.md), [Part Studios](examples/frcdesign-stage-1/part-studios.md), [plates](examples/frcdesign-stage-1/plates.md), [assemblies](examples/frcdesign-stage-1/assemblies.md) | JSCAD scenes for tubes, frames, plates, gussets, rivets and swerve layouts. Original geometry, edit variants, OBJ inspection meshes in inches and SVG previews. |
| Stage 1B transmissions | [Power transmission](examples/frcdesign-stage-1/power-transmission.md), [gearbox exercises](examples/frcdesign-stage-1/gearbox-builds.md) | Belt, chain and gear calculations, three gearbox exercises, simplified practice meshes and verified STEP rebuilds. |
| FRCDesignLib integration | [Purchased component case](examples/frcdesign-stage-1/frcdesignlib-components.md), [two-stage rebuild](examples/frcdesign-stage-1/two-stage-library-gearbox.md), [catalog](components/frcdesignlib.json) | Exact supplier configurations, source IDs, transforms, solid counts and digests. Later builds use the pinned geometry. |
| Stage 1C mechanisms | [Eight practice mechanisms](examples/frcdesign-stage-1/practice-mechanisms.md) | Flat intake, dead-axle rollers, shooter, telescoping hook, sliding gearbox, reversing gears, vertical rollers, indexer and three edits. |
| Stage 1D and 1E integration | [Drivebase and subsystem record](examples/frcdesign-stage-1/drivebase-subsystems.md) | Baseline and width edit, top-level robot plus subsystem detail. Supplier geometry with named stand-ins where needed. |
| Stage 2A through 2D mechanisms | [Shooter, pivot, slapdown and elevator](examples/frcdesign-stage-2/README.md) | Nine nominal poses and layout variants. Any simplified replacement and pending motion, load and physical checks are identified in the record. |
| Independent design | [Compact Roller Transfer](examples/frcdesign-stage-2/README.md#independent-brief--compact-roller-transfer) | One motor drives two same-direction rollers in a fixed envelope. Validated nominal packaging and 26 STEP solids. |
| Design training and intuition | [Mechanism handbook](design-practices/README.md), [worked reasoning](examples/design-reasoning/README.md) | From-scratch design process, examples of challenged assumptions, sizing calculations, and experiments to distinguish failure causes. |

## Integrations and formats

- **FRCDesignLib and Onshape.** The catalog is read on demand for newly needed configurations. The local build uses pinned STEP files with digest and geometry checks. The [original gearbox Assembly](https://cad.onshape.com/documents/c1335d33919c8b871727f3bd/w/f28f2bfa719ea84e139252f8/e/9cdce0e3b42724c83b653d9e) demonstrates native tab organization. The [training document](https://cad.onshape.com/documents/5b8c5b1de2bce032f522be80/w/3ce1d9dd7bb05df3c8274c24) requires Onshape document access.
- **JSCAD.** The original course exercise sources generate tessellated inspection models and SVG views. Replay them through the [practice runner](examples/frcdesign-stage-1/practice/run.cjs). The meshes carry no parametric Onshape feature history.
- **CadQuery.** Scripted Part Studio-style geometry and assembly placement generate STEP solid models. Assembly poses are evaluated explicitly by builders. STEP model history and dynamic mates are authored separately if requested. Use the [build workflow](cadquery-build.md) and [handoff commands](agent-handoff.md).
- **GitHub.** The index, builders, catalog and notes are the portable source of truth. Refer to the [model archive index](../assets/models/README.md) for the frozen geometry snapshots, including deliverables previously exported for local download.

## Standalone utilities from the early builds

- [Single-stage gearbox exporter](examples/frcdesign-stage-1/tools/export-single-stage-gearbox.py) recreates the original simplified STEP and checks the round-trip solid count. Run it with one output STEP path and CadQuery installed.
- [Purchased-part inspector](examples/frcdesign-stage-1/tools/inspect-frc-gearbox-parts.py) prints bounding and cylinder diagnostics for the files in the cache when run from the repository root.
- [CadQuery component builders](components/) hold the main, reusable implementations. Follow the [handoff](agent-handoff.md) to rebuild them.

The exercises followed the published course through Stage 2 and added an independent transfer brief. The records capture planned dimensions, selected CAD measurements, valid exported solids and scoped comparisons. A model can require supplier fit, motor behavior, full-stroke clearance, wiring access, or real-game-piece tests before fabrication and operation.
