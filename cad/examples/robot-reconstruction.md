# Reconstructing an FRC robot from incomplete references

- **Source** — FRCShaper community discussion, December 27–31, 2026. Technical observations are summarized here for use without Discord.
- **Context** — Recover one subsystem from released drawings, technical binders and photos. Track the difference between reproducing a known design and developing a new one.
- **Evidence** — Community reports and preview observations. The proposed experiments have not been run here. The examples supply no approved dimensions, supplier selections or physical test results.

## How this fits the library

| Decision | Use in this repository |
| --- | --- |
| Photo estimate disagrees with the brief | Keep both values with their sources. Use the approved requirement for a new design. For a historical reconstruction, identify the target revision and flag the discrepancy before describing the result as faithful. |
| Simple motor envelope versus exact catalog part | Use envelopes for space planning. Before checking fit, load the pinned variant and verify the datum, shaft, mounting pattern and connector clearance using the [component workflow](../cadquery-build.md). |
| Editable CAD versus a STEP export | Keep CadQuery parameters and source as the editable model. Reimport STEP to check the exchange geometry. Validate native mates and feature history separately if requested. |
| Recognizable model versus verified mechanism | Record resemblance, interface accuracy, motion and fabrication readiness separately. Apply the [verification guide](../design-practices/verification.md). |
| Suspected original flaw versus a design change | Reproduce supported geometry in the baseline. Record a proposed correction separately so a change to belt wrap or plate shape cannot silently change the reference. |

**Suggested first target.** Use one stage of Team 2056’s 2025 elevator. A contributor reported difficulty detailing the elevator after generating a convincing layout. Obtain the relevant release and reserve a reference view for scoring. Use the [Stage 2 elevator exercise](frcdesign-stage-2/README.md#2d--cascade-elevator) for checks on overlap, cable planes and stroke only where the observed mechanism supports them. Do not assume a cascade layout.

## 1. Preparing references

| Example | Community report | Proposed use |
|---|---|---|
| Reference preparation | Converted technical binders to Markdown and kept a table of strong teams’ CAD. Searched past games for similar mechanisms, especially elevators. Used whole-robot CAD as a last resort for in-season design. | Index by mechanism as well as team and year. Put drawing IDs, page numbers and images next to the extracted text. |
| 2056 | Drawing packages helped keep the model from inventing arbitrary parts. Considered 2024 or 2026 next. The earlier skills emphasized concepts and block CAD. | Give the model individual part drawings and require a source for each part. Reserve another year for testing transfer. |
| Reconstructing from limited evidence | Described using only photos and a technical binder. Would use the result as a reference while modeling manually, with very little trust in the details. | Keep a separate photo-only test and log which dimensions become knowable when drawings are added. |
| Subsystem reuse | Repeated FRC subsystems can be reused once understood. Showed a 2024 drivebase and intake described as built from scratch. | Save reviewed interface geometry, constraints and tests with every reusable mechanism. |
| Swerve selection | Reported roughly 20 minutes from block CAD to an initial arm and drive model. Claude chose the A version of the swerve unexpectedly. The author saw it as a starting point. | Lock catalog variants before generation. Time review and repairs separately from generation. |
| Scale | Used a photo of a tool next to a tape measure for Gridfinity organizers. | For our own photos, include a ruler in the feature plane. Use a second known dimension to catch perspective error. |

### Example source record

```yaml
target: "2056 / 2025"
subassembly: elevator
revision: unknown
inputs: []              # Add document, page, drawing number, revision and permission
held_out: []            # Reference views or measurements used only for scoring
units: null
datum: null             # Choose and document the frame origin and axis directions
interfaces: [frame_mounts, carriage, end_effector]
poses: [stowed, mid_travel, extended]
dimensions: []          # Each needs value, units, source, uncertainty and status
catalog_parts: []       # Manufacturer, exact SKU, configuration, quantity
unresolved: [stage_count, tube_sections, bearing_spacing, routing, travel_limits]
```

This is a blank project record. The unresolved fields are questions to answer from the source package. The channel did not supply verified values for them.

## 2. Robot examples and what reviewers caught

### 2056 · Keep different years separate

- A contributor identified **2025** as the detailed reconstruction exercise. The Dec 31 image shows blue 2056 bumpers, a tall elevator, diagonal supports and a wide roller assembly. The image alone cannot establish the internal routing, exact stock or travel.
- Another contributor posted a different 2056 model with red bumpers and a large upper structure, acknowledged weak pocketing, and was unsure whether they had done 2025. Don’t merge the two models into one reference set.
- **Proposed check:** Before cutting pockets, identify all mounts, bearing seats, edge distances and load paths. Preserve an unpocketed baseline so the geometry can be compared after material removal.

### 118 · 2024 recreation

Reviewers questioned the implementation even though they recognized the architecture. These are leads for inspection of the recreation. They do not establish defects on the team’s actual robot.

| Comment in the channel | Proposed inspection |
|---|---|
| Belt wrap came up more than once. | Draw the actual belt path, mark the driven pulley’s engaged arc, check teeth engaged against the selected belt’s requirements, and check tension adjustment and flange clearance. |
| Countersinking was questioned on a part labeled SRPP. The acronym was unexplained. | Identify the referenced part and material before deciding whether a countersink is appropriate. Check head geometry, countersink depth and remaining section. |
| Excessive billet, odd blue tube end | Compare stock and machining operations with the drawing. Verify whether the end color marks a distinct part, coating or rendering mistake. |
| Shooter base looked difficult to assemble. | Write the installation sequence. Show that a tool reaches each fastener and that the last shaft can actually be inserted. |
| Limelight mount and loft between two faces | Check camera view, connector clearance, vibration support and mounting access. A loft connecting two profiles can still be awkward to make. |
| Hood bearing question was dropped without resolution. | Inspect bearing axes, retention and hood travel. Leave this as an open question. |

### Double-jointed arm and swerve

The author questioned putting the whole pivot load on a hex shaft. Other comments challenged the gussets and apparently arbitrary plate outlines. A REV MAXSpline sample double-jointed arm was mentioned, then the comparison was played down. No specific sample link or measured comparison was provided.

**My checks:** Identify the shaft’s unsupported span, load path, bearings and torque transfer at maximum reach. Inspect gusset attachment on both members. Give each plate feature a purpose such as locating a bearing, clearing the other arm, transferring load or saving weight. Check the swerve configuration against the intended left/right layout and mounting pattern.

### Other visual tests worth retaining

- Green-bumper recreation — Reviewers spotted wrong top coral covers and polycarbonate color. Score missing or misplaced geometry separately from appearance. A polished render can obscure both.
- 2024 intake and base — A contributor flagged that the side plate should extend enough to protect the pulley. Check the exposed pulley envelope in the deployed and stowed states. Under-bumper designs were also discussed. Keep under-, through- and over-bumper layouts distinct when searching the library.
- 1389 match photo — Useful for comparing a physical robot with a render. Team performance comparisons in that conversation cannot isolate the effect of one mechanism.
- Infrastructure examples — Rolling tool cabinets, including a 72-inch variant, organizers and a driver station offer simpler calibration tasks. The earlier flip-up panels were described as screens. Blender MCP was mentioned for rendering.

## 3. How to build an editable model

### What the channel reported

1. **Plan locally.** A contributor suggested iterating locally, recreating the finalized feature tree on an Onshape branch and letting teammates review and merge it. A contributor reported moving most work to a custom Rust-based engine and carrying the result back to Onshape. The key benefit was teammate editability. No complete implementation was shared.
2. **Coordinate work around a master sketch.** A contributor described having models communicate and proposed multiple Haiku workers on a shared sketch. The discussion did not establish a reliable conflict-resolution scheme. Give one process ownership of shared datums and let workers propose changes to separate subsystems.
3. **Represent the feature tree as text.** Two contributors discussed editing a whole text representation to reduce repeated tool calls. They distinguished editing native features from modifying the generated FeatureScript representation. The exact MCP insertion behavior was uncertain. Verify the resulting native tree by changing a driving dimension.
4. **Check kernel differences.** [asib/featurescript-engine](https://github.com/asib/featurescript-engine) was shared in chat. A participant questioned its coverage of unusual Parasolid behavior and described the milestone as basic extrusion. Treat this as a research lead. Test lofts, cuts, patterns, fillets, sketch constraints and references after edits before depending on parity.
5. **Publish in small, recoverable steps.** The mod API discussion described recreating features individually. Some batching was suggested, but nobody established a single-call upload for an entire Part Studio or assembly. Track created feature IDs and resume at the first failed operation.

### Practical limits and small implementation details

- **Keep block CAD cheap.** A contributor reported losing time on detailed Kraken motors. Use a simple motor envelope with the correct shaft, bolt pattern and connector keep-out. Replace placeholders with exact catalog configurations before verifying interfaces. Built-in Claude artifacts were suggested for planning and smaller jobs. Participants disagreed on their value for full FRC assemblies.
- **Profile before optimizing.** One contributor blamed server latency, another found regeneration fast, and a third suspected the Onshape interface. Log model generation, tool transit, regeneration, rendering and human repair separately. The custom engine test also consumed substantial model usage. A local engine can move the cost into agent iterations.
- **Guard against incomplete code.** Gemini repeatedly returned a truncated FeatureScript block in one report. Someone suggested the copy control appeared before generation finished. Wait for completion, parse or compile the full file, and feed back the first concrete error. Stop on identical failed outputs.
- **Budget actual calls.** A contributor estimated around 2,000 requests across multiple robots and other work, without counting per robot. Another participant quoted 2,500 per year. Earlier claims about public apps drew a rate-limit objection. These are anecdotes about particular setups. Check the applicable plan before setting a budget. Cache catalog geometry, consolidate reads, and log retries.
- **Keep access supported.** A contributor reported an Onshape email warning against automating Glassworks. The Claude mod discussion described sketch and block CAD access, excluded account privacy/settings, and acknowledged full-robot limitations. Use documented, authorized integrations. Avoid quota workarounds. The team-specific Claude tools discussed here should not be assumed to ship with FRCShaper.
- **Keep source permissions explicit.** The group raised concerns about nonpublic CAD. Use team-released or authorized materials. Record whether each asset is original team CAD, a recreation, a photo, or an illustrative mesh. An OBJ or GLB can provide a silhouette but does not establish the original feature history or mates.

## 4. What reconstruction can and cannot establish

**Source availability changes the task.** A contributor suggested reveals and DDS. Others questioned DDS reliability and described missing Tide rotor photos until district championships. By reveal time, a rebuild may be unrealistic. A compression estimate or mechanism idea may still be useful. For roller compression, record the unloaded game-piece size and the modeled free gap at the same cross-section. Treat the difference as a geometric estimate and test the compliant parts physically.

**Block CAD is useful for communication.** A contributor wanted to show teammates an idea quickly, including an animation with the game piece. Compare the result to a whiteboard or KrayonCAD sketch. Does it reveal a blocked transfer, a collision or a missing degree of freedom? If it only adds surface detail, stop earlier.

**Strategy needs its own inputs.** A suggested exercise was to generate ten concepts from the game manual, then add build constraints and strategy. A contributor showed configurable archetypes and later clarified their scope. Require a scoring objective, team capacity, cycle assumptions and one experiment that could disprove each concept. Examples from the discussion follow.

- Compare a two-wide shooter with a corner turret and spindexer. Team 254 in 2017 and limited spindexer testing came up as reasons to prototype feeding under realistic load. Check jams, recovery and throughput before optimizing aiming.
- The 2056/1690-style architecture and turret benefits under defense were debated. Evaluate how often the robot actually has to aim while changing heading. Treat match anecdotes as hypotheses.
- JITB arms for pick-and-place were a running joke. Compare reach, stowage and cycle time against other options. Do not make the arm a universal default.
- A 2018 claim and a secondhand football-game block model did not demonstrate independently verified full-detail generation. A CADathon with few published solutions would be a stronger originality test. Guessing a kitbot reportedly failed for lack of information. The subsequent shipment speculation was challenged and supplies no reliable game-piece dimensions.

**Keep students responsible for decisions.** Participants disagreed over education, future capabilities and the value of AI assistance. A contributor described the work as an experiment. No competition policy was established in the channel. For this project, have a student explain the load path, point out uncertain dimensions, and approve each subsystem before merging it.

## 5. Proposed comparison

Use the same 2056 elevator stage in three runs. Keep the software version, task, time limit and evaluation views fixed. Start each run with fresh context.

| Run | Allowed inputs | What it tests |
|---|---|---|
| A | Public photos with a known scale reference | How well the system distinguishes visible geometry from guesses |
| B | A plus the relevant binder pages converted to Markdown with diagrams | Whether the design explanation fixes mistaken interfaces and motion |
| C | B plus dimensioned part drawings and exact catalog variants | Whether the system can produce an editable, mechanically coherent assembly |

Keep the full reference CAD or a separate set of measured dimensions out of all three runs. If unavailable, mark those checks unverified. Keep source revisions consistent. A later competition photo may show a genuine redesign.

### Review sheet

- [ ] **Evidence.** Tag every critical dimension as drawn, catalog, measured, inferred or unknown. Keep the page, image or SKU and units. List contradictory evidence.
- [ ] **Geometry.** Compare frame datums, hole centers, tube spacing, shaft axes and overall envelope. Record absolute errors in millimeters. Keep unknowns out of the error average and report their count.
- [ ] **Assembly.** Count missing, extra and wrong-variant parts. Check bearing retention, spacers, bolt lengths, tool access, shaft insertion and removal order.
- [ ] **Movement.** Sweep the full travel, including intermediate positions. Check hard stops, cable or belt routes, moving clearances, game-piece path and frame interference. Distinguish intended contact from collisions.
- [ ] **Editability.** Change a master dimension, regenerate, and check mates, mirrored features and references. Undo the change and confirm the baseline returns.
- [ ] **Independent review.** A contributor suggested AI review, and a reviewer noted the model may miss unfamiliar faults. Seed a wrong swerve variant, an exposed pulley and an inaccessible bolt in a test copy. Count true findings, misses and false alarms against a human review.
- [ ] **Time and cost.** Record generation, review, repair, API calls, model usage and human interventions. Compare total time to a manual rebuild. One reviewer found fixing many small errors slower than modeling by hand.
- [ ] **Decision.** Label the result as visual reference, editable concept, or reviewed reconstruction. A render alone cannot establish readiness for fabrication.

### Prompt for the first run

> Reconstruct only the selected elevator stage from the supplied sources. First list the reference revision, units, datums, known components and conflicting observations. For every interface, cite the drawing or view and identify unknown dimensions. Leave unsupported details as named parameters. Build a simplified envelope, then the editable stage and its mating interfaces. Show stowed, intermediate and extended positions. Report collisions, unconstrained motion, inaccessible hardware and assumptions. Return the feature list, parts list, unresolved questions, and the next photo or measurement that would remove the most uncertainty. Stop before adding cosmetic detail.

**Next target:** Reuse the reviewed subsystem on a different year or robot. Keep a separate score for adaptation. The useful result is knowing which dimensions, interfaces and checks survived the change.
