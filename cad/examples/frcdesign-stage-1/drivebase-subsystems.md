# Stages 1D and 1E · Top-down drivebase and subsystems

Stage 1D teaches a master layout for the drivebase, a common origin, a subsystem assembly, and top-level integration. Stage 1E fills the reserved volume with a battery restraint, electronics, bellypan cuts, bumpers and mounts. [1D lesson](https://frcdesign.org/learning-course/stage1/1d/top-down-design/) · [1D reference](https://cad.onshape.com/documents/6c6044229091a87cf359270b/w/ed9648f0c04c639a2561615a/e/67a7ed0c6038787281325a51) · [1E reference](https://cad.onshape.com/documents/86303b75f6f9790b01106a3b/w/6d34296fadf33319c731fa02/e/245e154bf8681866056b6985)

## Stage 1D layout

1. Use the chassis center at ground height as the origin. Define footprint, ground datum, stock sizes, wheel space and mounting planes in one layout. Keep the origin consistent so separate assemblies are placed without a series of fragile part-to-part references.
2. Use the 26-inch square lesson footprint and a 4.625-inch corner reserve. Four 2 × 1 perimeter rails share a stock definition and are rotated about the center. The 2 × 2 cross tube follows the inside faces. The rail height and bellypan elevation come from the ground and mounting datums. Test the width edit by rebuilding at 28 inches.
3. Mount the commercial swerve geometry from its installation interface. The initial FRCDesignLib STEP had three invalid solids, including major components. The [supplier STEP](https://www.swervedrivespecialties.com/collections/mk4i-module-kits/products/mk4i-swerve-module) supplied valid mounting plates, turret and wheel solids. The local model reuses simplified Falcon cans in the measured motor envelopes. The measured mounting face and wheel-ground datum place the rail bottom at 1.601 inches for this representation. The course side layout uses 1.75 inches. A steering-sweep verification still needs a module model with the moving parts and axes identified. The [extraction script](../../components/prepare_mk4i.py) records the pinned supplier subset.
4. Keep the drivebase and scoring mechanism as separate top-level instances. Place a common mounting envelope for integration checks. The local model uses a simplified payload envelope since export of the exact course scoring assembly was unavailable through the connector. The full public reference remains linked. [1678 scoring mechanism reference](https://cad.onshape.com/documents/28a750426de8e2bc07ff57d900/w/8e79c6217ae2ce07ff57d900/e/a4d266d03289620078d13a80)

## Stage 1E layout

| Exercise | Practice decision |
| --- | --- |
| [Battery holder](https://frcdesign.org/learning-course/stage1/1e/exercise1/) | Bring the actual battery into the layout. Use the 7.225 × 6.705-inch course capture opening and 1/8-inch plate above the bellypan. Leave insertion access and model a 2-inch strap. CAD checks the opening but does not establish load capacity or electrical safety. |
| [Electronics](https://frcdesign.org/learning-course/stage1/1e/exercise2/) | Place the PDH, main breaker, RSL, controller envelope and their reserves. Validate wrench access, wire routing and service access after the actual components are selected. |
| [Bellypan pocketing](https://frcdesign.org/learning-course/stage1/1e/exercise3/) | Reserve attachment and cable areas first. Model weight relief later so the cutouts can follow the surviving load paths. |
| [Bumpers](https://frcdesign.org/learning-course/stage1/1e/exercise4/) | Keep bumper envelope and frame linked. The exercise uses 3/4-inch ground clearance and 1/4-inch frame gap. The local wood and foam models represent packaging. Validate the current season's applicable rules before using a design on a field. |
| [Bumper mounting](https://frcdesign.org/learning-course/stage1/1e/exercise5/) | Place slotted mounting tabs from the bumper datum. Check retention, installation direction, and access on the assembled robot. |

Run `python -m cad.components.drivebase_subsystems OUTPUT_DIRECTORY` to regenerate the baseline drivebase, size edit, top-level integration model and detailed subsystem model. The [builder](../../components/drivebase_subsystems.py) records coordinate conventions and supplier placements.

The 26- and 28-inch drivebases each returned 40 valid STEP solids. The top-level package with scoring envelope returned 43, and the detailed drivebase returned 88. The detailed check measured the battery case against the capture plate and checked selected electronics spacing. The exported models do not contain a wiring harness or an all-pairs collision study.
