# Designing FRC mechanisms from scratch

Start with the physical interaction the robot has to deliver. For an intake, that means where and how an off-center piece first meets a roller. For an elevator, it means which body carries the payload at full reach and how the chassis reacts to that load. Draw that interaction before choosing motors, modeling plates, or searching the part library.

## Design sequence

1. **Define the job in observable terms.** Write down the starting and ending states, the required speed or cycle time, the available envelope, and what a failure looks like. Record which inputs came from the brief, which came from an exact part or measurement, and which are estimates. Give the most uncertain input a range.
2. **Draw the paths.** In plan, side view, or section, draw the piece or payload through the mechanism, the motion of each body, the torque path from the motor, and the load path back to the frame. Mark contact points, pivot centers, shear planes, axial seats, and the degrees of freedom you intend to keep. A joint that transmits torque, supports load, and defines position may need three distinct features.
3. **Compare two layouts around the dominant constraint.** A direct drive can shorten the load path. A remote drive can reduce moving mass or free space at the working end. Compare actual consequences such as ratio, shaft span, moving mass, cable motion, access, and flange clearance. Write down which observation would change the choice.
4. **Solve the layout with a few quantities you can check by hand.** Find signed speeds and displacements, operating loads, and the purchased parts that discretize the geometry. Check contact or travel over the full envelope and revisit the layout if a stock part changes the governing geometry.
5. **Constrain the assembly from physical interfaces.** Fix chassis, ground, and mechanism datums. Place supplier geometry from its axis and seating face. Model locating faces, spacers, retainers, drive interfaces, and material around supports before the outline and pockets. Use the [CadQuery and FRCDesignLib workflow](../cadquery-build.md) for the model and part provenance.
6. **Make a prediction and try to break it.** Name the expected contact, movement, or clearance and the input most likely to invalidate it. Check a baseline and perturb that input. Record observed values, supporting evidence, and what gets resolved by bench testing. Revise the design rule if the result disagrees with the prediction.

## Find the practice that matches the question

| Question | Start here |
| --- | --- |
| What ratio delivers the job, in which direction, and how do the real parts fit on their axes? | [Power trains](power-trains.md) |
| Where do the forces go, what locates the parts, and can the assembly be built and serviced? | [Structure and integration](structure-and-integration.md) |
| How will a piece be acquired, centered, handed off, or released repeatably? | [Game-piece mechanisms](game-piece-mechanisms.md) |
| How do I move and support a payload throughout a stroke or swing? | [Arms and elevators](arms-and-elevators.md) |
| What evidence would give me confidence in this design, and which uncertainty should I test first? | [Verification](verification.md) |
| Can I apply these ideas to a new brief without following a course model? | [Worked design reasoning](../examples/design-reasoning/README.md) |

## Keep design reasoning easy to retrieve

For the first pass, keep one short design record with the job, hard interfaces, governing calculations, rejected layout and tradeoff, assumptions, and next test. Open the matching practice above when a choice needs more depth. Keep detailed dimensions and measurements next to the assembly or example that generated them. When a build changes a practice, update the relevant entry with the observation and the conditions under which it applies. Use the [course-learning workflow](../course-learning.md) to capture comparable details from a new exercise.
