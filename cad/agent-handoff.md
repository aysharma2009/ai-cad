# CAD handoff for Codex, Claude, and other agents

## Start a session from Git

1. Read [AGENTS.md](../AGENTS.md), then the [main workflow](workflow.md) and [library index](index.md). Read the handbook section and one or two precedents covering the mechanism. The [inventory](training-inventory.md) names the exercise, implementation, and known limits.
2. Load the user's brief, existing assembly, known purchase options, and fabrication constraints. Write a compact design record before modeling. Include the intended job, fixed datum, driver dimensions and units, candidate architectures, and the check that would reject the chosen design.
3. Check for the capability you need in the current session. File and shell access support the local workflow. A browser can read the course and reference CAD. The connected Onshape import/export workflow requires a signed-in account with access to the referenced documents and sufficient API allocation. GitHub delivery requires repository write access.
4. Keep durable state in Git. End a session with changed files, build command, exact inputs and part revisions, observed results, open checks, artifact links, and the next unresolved design decision. Link the relevant entry from the index. Leave credentials and transient upload URLs in the host's credential system.

## Port the implementation

| Work | Codex setup used here | Equivalent in Claude or another host |
| --- | --- | --- |
| Repository instructions | AGENTS.md and the main workflow | CLAUDE.md points to the same instructions. In another host, give the agent the root README and AGENTS.md explicitly. |
| Course and references | Browser or web lookup, with Onshape read tools where useful | Open the course links and public references with the available browser. Record the lesson objective, inputs, and what was actually checked. |
| Parametric geometry | Local CadQuery scripts for STEP and JSCAD for original course meshes | Run the same scripts through the available shell. For a different kernel, port dimensions, named axes, rigid groups and checks before porting feature calls. |
| Purchased part library | FRCDesignLib discovery and configured Onshape STEP export | Use the same Onshape connector if enabled in that host, or open the pinned Onshape version and export the exact configuration manually. Transfer the verified STEP files into the local cache. |
| Onshape delivery | Import STEP via the connector, verify generated elements and use the tab manager to organize them | Import STEP in the application's UI, or use an authorized Onshape integration. For editable motion, build native mates by reusing the source axes, seating faces and travel limits. |
| GitHub | Authenticated connector or local Git | Use authenticated Git or the host's GitHub connector. Publish changes for review in the established repository branch workflow. |

Host permissions, browser sessions, and connector file IDs are account- and session-specific. A Claude agent should use its own authorized access and reacquire files by the stable Git paths and source document links. A STEP assembly preserves nominal geometry and positioned components. Native mates, constraints, FeatureScript, and editable feature history need explicit modeling in the destination CAD tool. OBJ practice models preserve inspection geometry and use inches.

## Reproduce a model

From a fresh clone, use Python 3.11 or newer with an environment supporting CadQuery 2.6.1. Activate your environment, install the dependency, and run the chosen command from the repository root. For shell instructions below, change paths for your OS as needed.

```sh
python -m pip install cadquery==2.6.1
python -m cad.components.gearbox_demo out/single-stage-gearbox.step
python -m cad.components.two_stage_gearbox out/two-stage-gearbox.step
python -m cad.components.gear_belt_gearbox out/gear-and-belt-gearbox.step
python -m cad.components.practice_mechanisms out/stage-1c
python -m cad.components.drivebase_subsystems out/stage-1d-1e
python -m cad.components.stage2_projects out/stage-2
python -m cad.components.independent_transfer out/independent-roller-transfer.step
```

For builders taking a single destination file, create the parent output directory first. For the original JSCAD practice, run the following from the repo root. The runner creates 35 OBJ scenes plus the companion material library, previews, and a JSON report.

```sh
cd cad/examples/frcdesign-stage-1/practice
npm install --no-package-lock
npm run practice -- ../../../../out/stage-1-practice
```

### Reconstruct the purchased-part cache

1. Inspect the chosen builder's load keys and their entries in [frcdesignlib.json](components/frcdesignlib.json). Start with the components that drive the layout. The catalog stores source document, named version, configuration, requested part or assembly, expected count, filename, and recorded digest.
2. Locate the exact source version in Onshape. Check exposed configuration values and part identity. Export STEP, download it, and place it in `cad/components/.cache/` under the catalog filename. Compare its SHA-256 to the saved value. Use a shared verified cache if the team has one.
3. Translation timestamps or changes in the exporter can alter STEP bytes. If a fresh export fails the digest check, review the selected version, configuration, body count, units, axes, dimensions and geometry against the pinned interface. When adopting a verified new binary, update its provenance and digest as a deliberate reviewable change. The loader rejects mismatched digests and malformed solids.
4. For the SDS swerve example, the catalog records the raw supplier source and its digest as well as the prepared file. Run [prepare_mk4i.py](components/prepare_mk4i.py) from the repo root as a module with arguments for raw source, output file, and raw SHA-256. Verify the generated component against the catalog and [drivebase notes](examples/frcdesign-stage-1/drivebase-subsystems.md).

### Deliver and verify in Onshape

Import a STEP assembly into the target workspace with parts kept separate. With a connector that stages the file separately, reserve an upload, transfer the local file, submit the import once, and check the returned translation until it finishes. When importing OBJ, use inches and label the result as an inspection mesh. Verify the created Assembly and Part Studio tabs and a representative part measure. In the tab manager, group the model and any pose or layout variants by exercise. Send stable document or element links. See [Onshape import options](https://cad.onshape.com/help/Content/Document/importing_files.htm) and [tab manager behavior](https://cad.onshape.com/help/Content/Document/document_tabs.htm).

### Pick up an unfinished design

Use this minimal update after a build. A short record with these fields is usually enough to avoid replaying a session.

```text
Job and acceptance criteria
Fixed datums, layout parameters, source version and assumptions
Chosen layout, alternative considered and why
Command, outputs, and expected solid or instance count
Predicted check and measured result, including an edit or second pose
Unknowns, checks deferred and the next decision
```

Link detail wherever it already exists. Save the reusable rule in [design practices](design-practices/README.md) only when it adds to the handbook. Keep case-specific values in the [examples](examples/).
