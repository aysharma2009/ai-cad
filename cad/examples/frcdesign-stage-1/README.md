# FRCDesign.org Stage 1A and 1B practice

This entry records independent CAD practice based on the FRCDesign.org course. The user asked the library to retain the lessons from exercises carried out in a CAD environment of our choice. Course dimensions and techniques appear in their original context. Local modeling decisions, exercise differences, and checks are identified alongside them.

| Open this page | Use it for |
| --- | --- |
| [Part Studio fundamentals](part-studios.md) | Origin and plane planning, sketch constraints, independent extrudes, tube conversion, rectangular and angled frames |
| [Plates and gussets](plates.md) | Bearing plates, tangent outlines, tube-hole references, patterns, motor mounting, and material selection |
| [Assemblies](assemblies.md) | Mate selection, hardware, replication, swerve instances, and frame review |
| [Power transmission](power-transmission.md) | Motor and shaft interfaces, gear ratios, timing belts, and roller chain |
| [Gearbox builds](gearbox-builds.md) | The three Stage 1B Part Studio and assembly exercises |
| [FRCDesignLib components in CadQuery](frcdesignlib-components.md) | A reproducible workflow for replacing practice envelopes with versioned purchased parts |
| [Two-stage gearbox with library parts](two-stage-library-gearbox.md) | Exercise 2 requirements, component choices, and the verified CadQuery assembly |
| [Practice mechanisms](practice-mechanisms.md) | Eight Stage 1C builds and three layout edits |
| [Drivebase and subsystems](drivebase-subsystems.md) | Top-down chassis, top-level integration, and Stage 1E packaging |
| [Practice record](practice-record.md) | Coverage, reproducible CAD, verification results, and remaining checks |

## Set up and work through a lesson

1. Read the lesson and identify its deliverable, its fixed inputs, and what it expects to remain editable. For slides and videos, inspect the course site alongside the written material when a view, reference, or setting is missing. Call out any dimension inherited from a template so it is distinguishable from an explicit requirement. [Course overview](https://frcdesign.org/learning-course/) · [Website feature guide](https://frcdesign.org/feature-guide/)
2. Work from a copy or a separate workspace. The two course templates divide work into Part Studios and Assemblies, and Stage 1B also includes reference assemblies. In Onshape, use the Stage 1A and 1B exercise documents and add the listed custom features and library if needed. FRCDesignApp is the Onshape inserter. FRCDesignLib is the component collection it makes available. [Stage 1A setup](https://frcdesign.org/learning-course/stage1/1a/section1-setup/) · [Stage 1B setup](https://frcdesign.org/learning-course/stage1/1b/exercise1/) · [Part library](https://frcdesign.org/learning-course/course-setup/required-course-tools/part-library/) · [Custom features](https://frcdesign.org/learning-course/course-setup/required-course-tools/featurescripts/)
3. Build the part and do a first review from the requirements. Check the parts list, affected faces, holes, offsets, interfaces, and what might bind or collide. Pause before the review when practical. Keep a failure trial when it makes a problem easier to reproduce.
4. Compare against the available solution after the first pass. Record where it uses a different dependency, which edit should expose the difference, and whether the lesson or the selected reference configuration governs. A course assembly can evolve independently from its instructions. Treat its instance list as evidence of what is present in that particular CAD. [Course introduction](https://frcdesign.org/learning-course/stage1/introduction/) · [Focusing on improvement](https://frcdesign.org/learning-course/stage1/1a/focusing-on-improvement/)
5. Save the design intent and evidence. Record a dimension or relation as a reusable practice only when its conditions are clear. Preserve course-specific recipes as examples. For a real robot, use approved assembly dimensions and selected hardware.

## Translate the same task across tools

| Onshape course tool | Equivalent in the local exercise models | Evidence that carries across tools |
| --- | --- | --- |
| Sketch constraint, construction line, symmetry | Relationships and named inputs in the layout code | Editing the controlling quantity updates dependent geometry |
| Extrude Individual and Tube Converter | Separate per-member solids with a subtracted cavity and drilled faces | Solid count, open ends, wall thickness, and tube orientation |
| Use, sketch mirror, linear or circular pattern | Shared centers, edge datums, and repeated transforms | Projected and repeated parts start from the same definition |
| Group, Fastened, Replicate | Fixed relative transforms, a shared seed placement, and explicit copies | Positions, orientation, instances, and joint interfaces |
| Origin Cube functions and Belt & Chain Gen | Analytical pitch geometry, center distance solve, and a swept envelope | Belt closure, spacing, width, and plane offset |
| Robot Shaft, Robot Spacer, Part Lighten | Shaft/seat envelopes, annular spacers, and Boolean cutouts | Axial stack and change in plate volume |

The local model scripts use JSCAD's solid booleans and tessellated curves. They exercise design relationships and geometry. Onshape gestures, interactive mates, FeatureScript behavior, exact commercial models, and manufacturing fit require their own checks. [JSCAD modeling project](https://github.com/jscad/OpenJSCAD.org/tree/master/packages/modeling)
