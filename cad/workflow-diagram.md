# How a CAD design gets made

```mermaid
flowchart TD
    A["Design brief or course exercise"] --> B["Define job, interfaces, constraints and acceptance checks"]
    B --> C["Sketch motion, contact, drive and load paths"]
    C --> D["Compare layouts and solve governing dimensions"]
    D --> E{"Does a purchased part govern an interface?"}
    E -->|Yes| F["Select exact FRCDesignLib or supplier configuration"]
    F --> G{"Verified pinned STEP in cache?"}
    G -->|Yes| I["Place parts by axes and seating faces"]
    G -->|No| H["Export named version, inspect solids and pin source"]
    H --> I
    E -->|No| J["Model custom geometry from shared datums"]
    I --> J
    J --> K["Assemble and check fit, stack, travel and service access"]
    K --> L["Change one controlling input and recheck"]
    L --> M{"Did the design meet the checked requirements?"}
    M -->|No| C
    M -->|Yes| N["Export STEP, reimport and inspect solid count"]
    N --> O["Deliver STEP or Onshape Assembly and Part Studio"]
    N --> P["Record source, decisions, results and open tests in Git"]
    P --> Q["Update reusable practices when evidence changes them"]
    Q -.-> B
```

- Start at the [main workflow](workflow.md). Use the [mechanism handbook](design-practices/README.md) to plan the design and the [CadQuery build procedure](cadquery-build.md) to assemble it.
- The same pipeline starts from a lesson or a new brief. When the task is training, use the [course-learning workflow](course-learning.md) to preserve both the original lesson and the design rule it taught.
- [Verification practices](design-practices/verification.md) define what each check can support. The output record names which physical tests remain open.
