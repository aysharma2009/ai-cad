# FRC bellypan electronics

Use [catalog.json](catalog.json) for XY centers and XYZ bounding boxes in millimeters relative to each STEP origin. Bounds are minimum XYZ followed by maximum XYZ. The bore is a measured model diameter, **never an automatic drill specification**. Match fasteners, thread engagement, head clearance and installation direction to the actual revision before cutting. Choose one controller and distribution architecture. Other devices depend on the robot.

| Key | Local model | Centers | Bore mm | FRCDesignLib V142 |
|---|---|---:|---:|---|
| battery | [Robot Battery](frc-robot-battery.step) | — | — | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/d4fb95979d4ad65e959318a5) |
| rio | [roboRIO](roboRIO.step) | 4 | 2.261 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/9ab551bdb91ea59eeb4479be) |
| pdh | [Power Distribution Hub (PDH)](rev-pdh.step) | 4 | 5 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/0ef93e9d0e823b55448015a0) |
| servo | [Servo Hub](Servo_Hub.step) | 4 | 5 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/cd76b5baf5426f0cfda19e51) |
| pdp | [Power Distribution Panel (PDP)](Power_Distribution_Panel__PDP_.step) | 4 | 5.334 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/5dbd8474f77dc06f72dba5af) |
| breaker | [120A Main Breaker](frc-120a-breaker.step) | 2 | 6.604 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/36a27db0718a30acff00a6b0) |
| vrm | [Voltage Regulator Module (VRM)](Voltage_Regulator_Module__VRM_.step) | 4 | 3.81 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/ab746dd8c392db23b46cbabe) |
| ph | [Pneumatic Hub (PH)](Pneumatic_Hub__PH_.step) | 4 | 5 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/1cd6fa24a880bf3e28de3c6e) |
| pcm | [Pneumatic Control Module (PCM)](Pneumatic_Control_Module__PCM_.step) | 4 | 3.677 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/3eba7178e2b64fc99f8ca509) |
| rpm | [Radio Power Module (RPM)](Radio_Power_Module__RPM_.step) | 2 | 5 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/738c68c3e357f7bcca4ee76f) |
| canivore | [CANivore](CANivore.step) | 2 | 3.264 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/08a4635ea91cab75a731c3b8) |
| rsl | [Robot Signal Light (RSL)](frc-rsl.step) | — | — | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/cdd030fb5b249212646d02b7) |
| connector | [Battery Connector](Battery_Connector.step) | 2 | 3.658 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/4826f2620dbc3df453b98aff) |
| radio | [Robot Radio (VH-109) (2025+)](Robot_Radio__VH-109___2025__.step) | — | — | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/5afcc0ad45a27fa157b0e1c7) |
| max | [SPARK MAX Brushless Motor Controller](SPARK_MAX_Brushless_Motor_Controller.step) | — | — | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/83e33bed86955620408c185f) |
| candle | [CANdle LED Driver](CANdle_LED_Driver.step) | 2 | 4.877 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/a79f896ca7289288acfce22d) |
| pdp2 | [PDP 2.0](PDP_2_0.step) | 4 | 4.978 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/564727006a40ef065b5f268d) |
| flex | [SPARK Flex Brushless Motor Controller](SPARK_Flex_Brushless_Motor_Controller.step) | 6 | 4.039 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/2e576d7d7bcf2fc5f408e0d1) |
| systemcore | [SystemCore](SystemCore.step) | 4 | 4.496 | [Source](https://cad.onshape.com/documents/913294293c53429a987b0e72/v/1935affef663e243a4b4ba57/e/a0e28e4531551bc2e36f5d72) |

[Placement helper](mounts.py) returns a projected pad and circle tuples (X, Y, diameter) in inches. For example, place("canivore", 2, 3, 90, 3.4) rotates the diagonal pattern counterclockwise about the STEP origin before translating. The example clearance is illustrative. Omit the final argument for a placement footprint without holes. Use solid_zones to retain sheet underneath. Select just the desired mounting pair on the Flex. Check the CANdle underside and connector recesses before seating. The roboRIO recess diameter is especially easy to confuse with the pan clearance.

The radio and MAX have no confirmed mounting bores in these exports. Use a separately dimensioned holder or retain a solid pad. Check [radio placement guidance](https://frc-radio.vivid-hosting.net/overview/support/frequently-asked-questions). The battery uses a restraint, never case holes. The RSL needs a visible mounting location and a separate panel interface. Rotate the battery to its installed orientation before projecting its footprint.

[Measurements](measurements.txt) record model bounds and candidate cylinders, including non-mounting features. Run measure.py with STEP paths using cadquery-ocp-novtk to repeat. Cylinder columns give axis, diameter, transverse coordinates, axial start and end in mm. Only selected centers are in the catalog. Cached PDH, breaker, battery and RSL configurations are in [the parent manifest](../frcdesignlib.json). Other STEP exports use V142 defaults. Check supplier revisions before reuse.
