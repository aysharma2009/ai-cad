# Verification that changes the design

Record the claim, how it will be observed, which value would trigger a redesign, and how closely the test represents the final assembly. Verify early with the least expensive test that can distinguish between two design choices. Carry the result into the model or into the next experiment.

| Claim | Check and record | Typical trigger for another pass |
| --- | --- | --- |
| The layout does the required job | Sketch or calculate motion, direction, contact, ratios and required output at the same operating point | Stock parts or load force a different path or speed |
| The parts match their interfaces | Check exact part IDs, datums, nominal stack, engagement and editable design references | Another version changes a hub, mount height or tooth plane |
| The assembly moves as intended | Check the entire motion range, limiting clearances, relative motion and wire/fastener/tool volumes. In sampled CAD, record the poses and refine close regions | Closest approach occurs between endpoints or during service |
| It survives dimensional variation | Bound fits and clearances using supplier or measured limits. Consider loaded deflection and as-built squareness | Interference or insufficient engagement in a plausible stack |
| The assembly can be made and serviced | Rehearse tool approach, fastening order, installation of closed loops and removal of wear items | A captured part or tensioner needs access blocked by the robot |
| It performs repeatably | With the team, test the governing physics under controlled conditions and record results across multiple samples | High scatter, changing current or drag, feed jams, loosening or an unplanned wear pattern |

## Turn a surprising result into a design practice

- **Write the prediction first.** For a wider intake, expect the support plates and shaft lengths to track the new span, while the path and mounting plane stay tied to their chassis datums. If the model changes neighboring mounts, find the dimension that owns the relationship and fix it there.
- **Change one quantity that matters.** Try thin and thick stock, a new and worn piece, alternating load direction, the smallest guide overlap, and the extreme measured frame width where relevant. Record which changes are independent. Two dimensions controlled by the same face may move together.
- **Pick a baseline with evidence.** Run a low-effort section, hand calculation, or fit trial before a full mechanism test. After basic assembly and freedom of motion are checked, use team-supervised low-energy testing with the mechanism restrained and people clear of its travel. Measure a single adjustment at a time. For a roller gap trial, log sample dimensions and condition, gap, speed under contact, current, and capture or jam counts.
- **Change the variable the symptom points to.** A pivot that shifts with load while the motor holds may need a stiffer support. A pivot that waits on reversal may need reduced backlash. Mark and compare both ends of the drive before changing the controller. On a one-sided elevator, measure the left and right carriage positions under load before substituting a larger motor.
- **State the evidence boundary.** A valid STEP solid verifies import and modeling geometry. A nominal interference result covers the represented parts and tested position. A physical fit check covers a particular part set. Claim operating performance only for the loads, speeds and sample conditions exercised. Record which decision the evidence supports and which next test could change it.

## Save the result with the next designer in mind

For each practice worth keeping, capture the original assumption, the condition that challenged it, the measured or calculated observation, the change, and the next thing that would falsify the updated assumption. Attach the CAD or project reference. Keep example values with the example and put the reusable rule in the [practice guide](README.md) or [CAD workflow](../workflow.md).
