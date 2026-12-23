# Workflow for learning from a CAD course

Use this workflow when a lesson should improve how the team designs future mechanisms. Keep the lesson record in [examples](examples/) and link it from the [CAD library index](index.md).

1. Read the lesson, inspect its diagrams and reference CAD, and write down what to build. Capture dimensions, interfaces, material, stock, fasteners, and the checks the lesson expects. Preserve course values and show which dimensions you inferred.
2. Identify the design decisions the exercise teaches. Explain which reference drives the geometry, what it should follow when edited, and why the feature order matters. Record the CAD commands needed to execute the technique and equivalent steps for a different CAD system when relevant.
3. Build the exercise. Check against the written requirements first. Compare with the reference CAD afterward and record meaningful discrepancies, such as a different hardware count, configuration, or datum. Capture what broke during a design edit and how you corrected it.
4. Save an exercise record and a reusable summary. Include the source links, inputs, decisions, sequence, measured results, and remaining checks in the exercise record. Put the general technique where a future designer will look for it, such as [plates](examples/frcdesign-stage-1/plates.md), [assemblies](examples/frcdesign-stage-1/assemblies.md), or [power transmission](examples/frcdesign-stage-1/power-transmission.md).
5. When the user endorses a general practice, or several examples support applying it broadly, link it from the [main workflow](workflow.md). Keep it tied to the conditions in which it worked.
6. For independent practice, solve the layout from the design brief before opening the solution. Predict which dimensions should change together, edit an input, and compare the measured result with the prediction. Save the rule that explains a mismatch.

Keep notes compact by linking definitions already in the library. Each new exercise entry needs the source, the decisions that differ from earlier builds, a measured check, and any assumption that limits reuse.

Use the [CadQuery build workflow](cadquery-build.md) to turn the captured requirements into an assembly. The [Stage 1A and 1B practice record](examples/frcdesign-stage-1/practice-record.md) shows how to record hands-on work and its verification.
