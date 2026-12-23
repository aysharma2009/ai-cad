# Game-piece mechanisms

## Design the entire trip

1. Sketch the piece entering at the intended height, at both lateral edges, and at a credible tilted or skewed pose. Include the ground, bumper, nearby mechanisms, and actual wheel gaps. Draw the center path and mark the first constraint that steers or carries the piece.
2. Draw a tangent arrow at each contact patch. The desired motion is the surface velocity there. Two opposed rollers may need opposite shaft rotations to move the piece in the same direction. Two sequential rollers meeting the same side of the piece may need the same rotation. Check in the same viewing direction and trace through every mesh.
3. Find the narrowest free gap along the path, including at the handoff, and compare it against representative new and worn pieces. For equal rollers on opposite sides with diameter D and center distance C, straight-line free gap is C − D. Piece width minus the gap estimates geometric squeeze along that line. Compliance divides between the piece, wheels and structure. Wheel deformation under load and available grip need measurement.
4. Mark the interval where the upstream roller loses useful contact and where the downstream roller first gains it. Look for a region with inadequate traction, a lip, or opposing velocities on the same piece. Set provisional surface speeds from the required acquisition and feed rates and compare with robot speed at first contact. Test capture while moving. The slapdown course's roller speed guideline is a starting hypothesis whose usefulness depends on contact, piece type, and drive conditions. [Course intake rules](https://frcdesign.org/learning-course/stage2/2c/intake-golden-rules/)
5. Plan piece sensing and jam recovery in the geometry. Identify a stable sensor view in the transfer zone, wiring clearance, hand access with the mechanism de-energized, and a reverse route that can actually free the piece. Include the second piece in layout if it can reach the same pinch region before the first clears.

## Choose what will guide, grip and yield

| Symptom during test | Check first | Design change to evaluate |
| --- | --- | --- |
| Piece stalls at entry | First contact height, surface direction and lead-in, then load and speed | Reposition the first roller or guide, or change compression |
| Centered pieces work and edge entries jam | Side paths, roller coverage and skew clearance | Add funnel geometry or a centering stage and verify the narrowed throat |
| Belt skips after a piece enters | Squeeze or collision load, engaged teeth, tension and shaft alignment | Remove excess squeeze or improve tooth wrap and support |
| Piece is gripped but fails to leave the first stage | Contact overlap and the downstream surface speed under load | Move the handoff or control feed timing and relative speeds |
| Shooter release varies with worn pieces | Exit contact, wrap, compression, wheel sag and feeder timing | Hold the launch datum fixed and tune a measured contact gap or feed sequence |

Hard pieces and compliant wheels can tolerate variation through the tire. Soft pieces against hard wheels can deform at the contact. Check whether the mechanism springs open as load rises and changes the gap elsewhere. Reserve a practical way to adjust the contact during development. Lock the resulting setting after measuring repeatability across the expected variation.

**Stock transmission geometry can quietly set the squeeze.** The indexer exercise's belt layout left 0.714 inch of nominal squeeze with its selected wheels and game-piece size. If prototype evidence calls for 0.250 inch, the design needs 0.464 inch more free gap along that contact line. In a directly opposed layout, change the center distance, wheel size, or route. Tell apart the across-piece contact gap and the distances between pulley axes. Preserve the contact gap while changing a belt route or using an adjuster where feasible. [Course indexer build record](../examples/frcdesign-stage-1/practice-mechanisms.md) · [Belt sensitivity example](../examples/design-reasoning/README.md#belt-length-versus-contact-gap)

## Shooter starting point

Set the release point and angle from the actual path at last useful contact. Draw the flight from that point to the target. The ideal point-mass, no-drag formula is v² = gx²/[2 cos²(θ)(x tan(θ) − y)] for horizontal distance x, rise y, and positive distance and denominator. The course build's 135-inch distance and 64-inch rise at 50° give about 24.70 ft/s. Keep drag, spin, release error, and measured spread as separate effects. [Course exit velocity](https://frcdesign.org/learning-course/stage2/2a/exit-velocity/) · [Local shooter](../examples/frcdesign-stage-2/README.md)

For an ideal circular piece between two opposed contacts without slip, the center speed is the average of the signed surface speeds along the path. Their difference sets spin, with sign depending on which face drives faster. Equal forward speeds give little spin in that ideal picture. A stationary opposite surface changes both speed and spin. Real wheels, moving hoods, and transient contact require measured exit speed for a given surface speed. Log pre-shot and post-shot wheel RPM, time to recover, exit speed, and hit spread. More flywheel inertia usually reduces speed drop for the same extracted energy and increases spin-up effort. Feeder timing and recovery can limit repeated shots even when a single shot reaches the target. [Course compression and wrap](https://frcdesign.org/learning-course/stage2/2a/compression-wrap/) · [Course spin control](https://frcdesign.org/learning-course/stage2/2a/spin-control/)
