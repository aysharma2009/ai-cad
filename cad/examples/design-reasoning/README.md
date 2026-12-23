# Worked design reasoning

These exercises use the course build observations and the [independent roller transfer](../frcdesign-stage-2/README.md#independent-brief--compact-roller-transfer). The new quantities marked as assumptions are for calculation practice. Each exercise starts with a decision, makes a prediction, and identifies the test that would change it.

## Belt length versus contact gap

**Decision.** Keep the order of design clear when a stock belt and game-piece compression both want to set roller locations.

The independent transfer uses two nominal 2-inch rollers and equal 24T pulleys on a 5 mm pitch. For a 45T belt, calculated centers are (45 − 24) × 5/2 = 52.5 mm or 2.067 inches. The gap between the two roller outlines along the line of centers is 1.7 mm. In this transfer the rollers contact the same side of the piece, so that number describes spacing between roller envelopes. The opposing guide establishes the working pinch with the piece. Switching to a hypothetical compatible 46T belt gives 55 mm centers and 4.2 mm between the roller outlines. Availability and engagement of the alternate belt still need checking.

For an opposed roller arrangement with the same pulley geometry, a one-tooth longer belt increases the gap by 2.5 mm and reduces nominal squeeze by 2.5 mm. The indexer course build's squeeze was 0.714 inch, or 18.14 mm. If tests established a 0.250-inch target, it would need 11.79 mm more gap. In an **illustrative equal-pulley 5 mm design**, five added teeth would open the gap by 12.5 mm and miss that target by about 0.71 mm. The indexer's actual route requires its own calculation.

**Layout choice.** If feed reliability is sensitive to a sub-millimeter gap change, give the contact axes a hard datum and route the belt with a separate adjustable axis or compatible idler. If a bench test shows a broad usable gap range, a simpler fixed two-pulley layout might fit an available belt. Test at least three measured gaps with centered and skewed pieces and compare capture, jam counts, speed under load and current. Set the gap from the measured performance window before committing plate holes. [Indexer build](../frcdesign-stage-1/practice-mechanisms.md) · [Power train practice](../../design-practices/power-trains.md)

## Sizing a roller from a new brief

**Decision.** Is the independent transfer's 2.5:1 reduction a plausible candidate for a new feed load?

Assume a 2.000-inch effective roller diameter, 1.50 m/s surface speed and 30 N equivalent total tangential load referred to the input roller. The equal rollers have the same speed. Assume 85% mechanical efficiency from motor to rollers for this pass and omit transient acceleration.

| Quantity | Calculation | Estimate |
| --- | --- | --- |
| Roller angular speed | 1.50 / 0.0254 | 59.06 rad/s or 564 rpm |
| Equivalent output torque | 30 × 0.0254 | 0.762 N·m |
| Motor speed using 2.5:1 | 564 × 2.5 | 1,410 rpm |
| Motor torque at that speed | 0.762 / (2.5 × 0.85) | 0.359 N·m |
| Mechanical motor power | 30 × 1.50 / 0.85 | 52.9 W |

At 3.75:1 the required motor point becomes approximately 2,115 rpm and 0.239 N·m at the same assumed efficiency. The higher reduction moves the demand to a different part of the motor curve and changes pulley size, belt center and clearance. With a 1.5-inch roller at the original 2.5:1, speed rises by one third and torque falls by one quarter for the same contact conditions. It also changes contact height and the guide layout. Choose the candidate whose actual torque-speed curve meets the operating point with room for acceleration, repeated operation and a measured load change. The numbers above permit comparison. They leave motor selection open. [Game-piece mechanism practice](../../design-practices/game-piece-mechanisms.md)

## A gearbox that is clear in CAD can bind

**Decision.** Keep the original spacer selection, add adjustability, or change the plate stack before machining?

The library gearbox has a nominal gap of 0.750 inch, gear thickness of roughly 0.498 inch and two 0.125-inch spacers, giving 0.002 inch nominal clearance. For a sensitivity exercise, assume the gap can vary by ±0.004 inch, the gear by ±0.002 inch and each spacer by ±0.001 inch. These are hypothetical variation bounds.

| Condition | Calculation | Predicted free space |
| --- | --- | ---: |
| Smallest gap, largest stack | 0.746 − 0.500 − 2 × 0.126 | −0.006 in |
| Largest gap, smallest stack | 0.754 − 0.496 − 2 × 0.124 | +0.010 in |

The useful constraint is a range that keeps the shaft free while maintaining gear-face engagement and safe retention. Check actual supplier dimensions and whether the two bearing seats can shift relative to each other. If the possible range still crosses interference, change which shoulder locates the gear or leave space for a measured shim selection. If the stack is free but the pair is noisy during hand rotation, inspect tooth alignment, clocking and center distance before changing spacers. [Library gearbox](../frcdesign-stage-1/frcdesignlib-components.md) · [Structure and integration](../../design-practices/structure-and-integration.md)

## A longer reach changes elevator loads

**Decision.** Compare a cascade with a direct carriage lift for the same payload reach and speed.

Assume an ideal cascade with 3 kg on the first stage and 5 kg for carriage plus payload. For 0.50 m/s carriage travel, the first stage moves at 0.25 m/s. If the actuator pulls directly on the first stage, the quasi-static requirement is (3 + 2 × 5) × 9.81 = 127.53 N at 0.25 m/s, about 31.9 W. The nominal acceleration contribution per 1 m/s² of first-stage acceleration is 3 + 4 × 5 = 23 N. A direct single-stage carriage lift with only the 5 kg moving would require 49.05 N at 0.50 m/s, or about 24.5 W. The cascade uses first-stage motion to achieve carriage reach within a smaller retracted height, while lifting the added moving structure.

Now assume the 5 kg carriage load acts horizontally 0.20 m from the guide line. Gravity produces a moment of 9.81 N·m. If the engaged guide reaction spacing drops from 0.30 m to 0.15 m, the ideal moment reaction on each opposed guide doubles from 32.7 N to 65.4 N in this simplified model. An elevator that needs more force near the top may be racking because the guide spacing is smaller there. Measure skew and unloaded versus loaded drag through the stroke before changing motors. [Course cascade build](../frcdesign-stage-2/README.md#2d--cascade-elevator) · [Arms and elevators](../../design-practices/arms-and-elevators.md)
