# Training model archives

These are frozen exports from the course and independent design builds. Each archive can be extracted separately. The [inventory](../../cad/training-inventory.md) links the design and verification record for each model. The [manifest](manifest.json) lists archive counts, sizes and SHA-256 digests.

| Archive | Contents |
| --- | --- |
| [Stage 1A and 1B inspection meshes](stage-1a-1b-meshes.zip) | 35 inch-based OBJ files, companion material file, SVG previews, and execution report |
| [Stage 1B gearboxes](stage-1b-step.zip) | Five STEP presentations, including the original single-stage export and the latest FRCDesignLib rebuilds |
| [Stage 1C practice mechanisms](stage-1c-step.zip) | Eleven STEP files, including three layout edits |
| [Stage 1D and 1E integration](stage-1d-1e-step.zip) | Four STEP files for chassis layouts and integrated subsystems |
| [Stage 2A and 2B shooter and pivot](stage-2a-2b-step.zip) | Four STEP files for shooter and dead-axle pivot layouts |
| [Stage 2C and 2D intake and elevator](stage-2c-2d-step.zip) | Five STEP files for deployed, stowed, retracted, intermediate and extended poses |
| [Independent roller transfer](independent-transfer-step.zip) | One STEP assembly with 26 solids |

Keep the OBJ material file beside the meshes. The STEP exports use self-contained assembly geometry. To edit the designs, use the corresponding [geometry sources and reproducible build commands](../../cad/agent-handoff.md#reproduce-a-model). Raw supplier cache files are fetched by the [pinned catalog procedure](../../cad/agent-handoff.md#reconstruct-the-purchased-part-cache).
