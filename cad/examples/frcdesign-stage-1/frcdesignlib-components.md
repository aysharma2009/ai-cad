# FRCDesignLib components in CadQuery

FRCDesignLib provides commercial component geometry in Onshape. FRCDesignApp is the catalog and Onshape insertion tool, and its GitHub repository contains the app implementation. Use the catalog to discover parts, then export the specific part and configuration when building outside Onshape. [FRCDesignLib](https://www.frcdesign.org/resources/frcdesignlib/) · [Standalone catalog](https://app.frcdesign.org/) · [FRCDesignApp source](https://github.com/frcdesign/FRCDesignApp)

## Select and cache a component

1. Start from the interface requirements. For gearing, identify pitch, tooth count, bore, and shaft type. Search the catalog or inspect a known example assembly. Verify the configuration's readable label in its source Part Studio. Some internal Onshape option IDs retain the name of a previous option. In this example the ID starting with `_9T` actually resolves to the 12T pinion option.
2. Select a named Onshape version. Export the selected part as STEP with that configuration. Store the document, version, element, part ID, and configuration in the [component catalog](../../components/frcdesignlib.json). Export once and reuse the checked file for subsequent local builds.
3. Save the STEP under `cad/components/.cache/` with the catalog filename. The cache stays local. Record the successful export's SHA-256 in the catalog. If someone exports the same version again, STEP header metadata may change the file digest. Review the source identity and verify the geometry before updating the recorded digest.
4. Load the part with [load_step.py](../../components/load_step.py). The loader verifies the expected digest and solid count, then reuses the parsed geometry in the current build. A purchased subassembly can record its expected solid count. A missing or different file stops the build with a specific message.
5. Identify the source axis, bore, and seating faces. Transform the source shape into the mechanism coordinate system. Keep purchased parts as separate assembly instances. Run interface checks after placement, especially if the geometry replaces a placeholder that used rounded dimensions.

When authoring directly in Onshape, keep the versioned component and configuration from FRCDesignApp linked in the assembly so its design identity remains visible. A local STEP copy carries the selected geometry. The catalog records the Onshape source and configuration separately so the selection can be reviewed and reproduced.

## Stage 1B single-stage gearbox rebuild

The configured components were traced through the [course's example assembly](https://cad.onshape.com/documents/ce41613fac38db8c00e65020/w/a65651477167d5e36fe871c0/e/84aaf7648165b504110d904c). The CadQuery build uses 13 versioned library selections and seven modeled custom solids consisting of two plates, four standoffs, and one output shaft. The [catalog](../../components/frcdesignlib.json) records exact versions and variants.

| Component | Configured part | Source |
| --- | --- | --- |
| Output gear | VEX 60T aluminum spur gear, 20 DP, 1/2-inch hex bore | [Versioned VEX gear Part Studio](https://cad.onshape.com/documents/8ca1bcd2ce433ef31ae559db/v/3b6bb2afc54c21e3691d79c4/e/5e0a5e8e991bf285cf21c91b) |
| Motor pinion | WCP 12T steel pinion, 20 DP, Falcon spline bore | [Versioned WCP pinion Part Studio](https://cad.onshape.com/documents/8ca1bcd2ce433ef31ae559db/v/3b6bb2afc54c21e3691d79c4/e/4be4e8454cbc4a0e08434f35) |
| Motor | Simplified Falcon 500 with long spline shaft | [Versioned Falcon assembly](https://cad.onshape.com/documents/1e490f667f2060acc06d66b0/v/10c0d00e492c5231f90f1b24/e/0791d0671d4ddb40541fca38) |
| Bearing | Generic flanged bearing, 13.75 mm rounded-hex shaft seat and 1.125-inch body OD | [Versioned course bearing](https://cad.onshape.com/documents/836cd26e60025118646fa104/v/012dfd9839386d9ff4af51d2/e/cfbd251bf34e4159e9b98da2) |
| Spacers | Three Falcon spacer lengths and two copies of the WCP 1/8-inch hex spacer | [Falcon spacer](https://cad.onshape.com/documents/c4dcc85e670893bc8e75e785/v/2073a074395a6cc522f964d8/e/1943bc9bddfea949a45288e3) · [Hex spacer](https://cad.onshape.com/documents/c4dcc85e670893bc8e75e785/v/2073a074395a6cc522f964d8/e/0383171bda5db2409b9b6f58) |
| Fasteners | #10-32 button-head screws and locknuts, a Falcon #8-32 retention screw, and a REV output shaft end screw | [Versioned #10-32 screw Part Studio](https://cad.onshape.com/documents/77461d97ef7c9d816f0c7351/v/9ce53707b26da327a5190f03/e/6e6c74d5d39254a715417f0b) |

Both gear source axes run along Y, while the practice gearbox runs along Z. The script rotates the STEP gear geometry and places it at the established motor and output centers, 1.800 inches apart. The nominal ratio remains 5:1. The VEX part measures 12.6492 mm axially, about 0.498 inch. Its two 1/8-inch spacers and 0.750-inch plate gap leave approximately 0.002 inch of nominal axial play. The WCP pinion measures 19.05 mm axially. Its position comes from the modeled Falcon shaft shoulder and the purchased spacers.

The two 1/4-inch plates use the course's nominal 1.125-inch bearing bore, 1.25-inch motor boss opening and two mounting holes on a 2-inch bolt circle. The outer plate keeps the motor-side access cutout. Retain the plate and standoff dimensions as exercise choices. The replacement #10-32 bolts use the same lengths and head style as the reference, selected in the current McMaster Part Studio. The older bearing Part Studio is marked deprecated. It is kept here to reproduce the course example.

The STEP round trip returned 30 valid solids, with the two solids of the Falcon model counted separately. Checks at the modeled position measured zero overlap at the gear mesh, output bore, and Falcon spline. The bearing seats, plate clearance paths, spacers, and output retention also passed the selected overlap checks.

The model uses nominal CAD fits. The 1-1/2-inch tie screws leave about 0.016 inch beyond the modeled 1.250-inch plate-and-standoff stack and 0.234-inch locknut, measured to the nominal screw tip. Verify engagement through the nylon insert against actual hardware before fabrication. Gear backlash over a full rotation and production bearing fits also require further review. See the [original gearbox exercise](gearbox-builds.md#exercise-1--single-stage-spur-gearbox) for the layout assumptions.

## Rebuild locally

Use Python 3.12 and CadQuery 2.6.1. With the recorded STEP files in the cache, run from the workspace root.

```sh
python -m pip install cadquery==2.6.1
python -m cad.components.gearbox_demo gearbox-with-frcdesignlib.step
```

The [demo](../../components/gearbox_demo.py) checks the imported parts, positions the two gears, checks selected solid overlaps at the modeled pose, and reimports its own assembly export to validate the solid count. Keep temporary download URLs out of the catalog. When adding a new component, apply the same process to its actual mounting datums and interfaces.

On this Windows host, CadQuery's VTK import stalled while loading optional visualization modules. The verified headless STEP run used this invocation to load only the VTK data model before running the same demo.

```sh
python -c 'import sys, runpy; from vtkmodules import vtkCommonDataModel; sys.modules["vtk"] = vtkCommonDataModel; runpy.run_module("cad.components.gearbox_demo", run_name="__main__")' gearbox-with-frcdesignlib.step
```
