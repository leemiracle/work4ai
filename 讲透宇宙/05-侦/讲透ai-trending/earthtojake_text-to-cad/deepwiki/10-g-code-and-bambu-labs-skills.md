<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 10 G-code and Bambu Labs Skills · fetched 2026-11-19 -->

# G-code and Bambu Labs Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/bambu-labs/SKILL.md](skills/bambu-labs/SKILL.md)
- [skills/bambu-labs/scripts/bambu_lan_print.py](skills/bambu-labs/scripts/bambu_lan_print.py)
- [skills/gcode/SKILL.md](skills/gcode/SKILL.md)
- [skills/gcode/references/slicer-backends.md](skills/gcode/references/slicer-backends.md)
- [skills/gcode/scripts/gcode_tool.py](skills/gcode/scripts/gcode_tool.py)

</details>



The `gcode` and `bambu-labs` subsystems provide a complete two-stage manufacturing pipeline for Fused Deposition Modeling (FDM) 3D printing. The `gcode` skill handles the geometry-to-toolpath conversion (slicing) using industry-standard engines, while the `bambu-labs` skill manages the secure delivery and execution of those toolpaths on physical hardware over a local area network (LAN).

### Manufacturing Pipeline Overview

The workflow begins with a validated 3D mesh and concludes with a physical print. This pipeline is designed with "safety-first" defaults, requiring explicit confirmation and execution flags before any physical action occurs.

#### Pipeline Flow
1.  **Mesh Preparation**: Confirm the input is a supported mesh format (STL/OBJ/3MF/PLY/GLB/GLTF) [skills/gcode/SKILL.md:16-16](). Non-mesh CAD files (STEP) must be exported to STL via the CAD skill first [skills/gcode/SKILL.md:123-123]().
2.  **Slicing (`gcode` skill)**: Generate printer-agnostic `.gcode` using a local slicer backend [skills/gcode/SKILL.md:12-12]().
3.  **Validation**: Statically analyze the G-code for safety bounds, temperature commands, and motion limits [skills/gcode/SKILL.md:52-59]().
4.  **Handoff (`bambu-labs` skill)**: Upload the validated G-code to a Bambu Lab printer and cautiously initiate the job [skills/bambu-labs/SKILL.md:12-13]().

**Natural Language to Code Entity Mapping: Manufacturing Workflow**

| Natural Language Concept | Code Entity / Command | File Path |
| :--- | :--- | :--- |
| **Slicer Discovery** | `gcode_tool.py discover` | [skills/gcode/scripts/gcode_tool.py:198-210]() |
| **G-code Generation** | `gcode_tool.py slice` | [skills/gcode/scripts/gcode_tool.py:734-802]() |
| **G-code Validation** | `gcode_tool.py validate` | [skills/gcode/scripts/gcode_tool.py:813-840]() |
| **Printer Status** | `bambu_lan_print.py status` | [skills/bambu-labs/scripts/bambu_lan_print.py:657-695]() |
| **Print Initiation** | `bambu_lan_print.py send` | [skills/bambu-labs/scripts/bambu_lan_print.py:530-655]() |

Sources: [skills/gcode/SKILL.md:14-60](), [skills/bambu-labs/SKILL.md:35-87](), [skills/gcode/scripts/gcode_tool.py:1-118]()

---

### G-code Skill: Slicing Workflow

The `gcode` skill acts as an orchestrator for real-world slicer CLIs. It abstracts the differences between OrcaSlicer, PrusaSlicer, and CuraEngine, providing a unified interface for agents to generate and validate toolpaths.

*   **Supported Inputs**: Directly accepts `.stl`, `.obj`, and unsliced `.3mf` [skills/gcode/scripts/gcode_tool.py:20-20](). Formats like `.glb`, `.ply`, and `.gltf` are converted to temporary STLs via `trimesh` at execution time [skills/gcode/SKILL.md:119-119]().
*   **Backend Preference**: Preferred order is `orcaslicer`, `prusa-slicer`, then `curaengine` [skills/gcode/scripts/gcode_tool.py:67-67]().
*   **Profile Contract**: Every slice requires a wrapper profile JSON containing `native_config` (absolute path to native slicer profile), `machine` bounds (bed size, Z height), and `filament` settings [skills/gcode/SKILL.md:61-85]().
*   **Static Validation**: The `validate` subcommand checks for non-empty content, temperature commands, extrusion moves, and XYZ motion within `motion_bounds_mm` [skills/gcode/SKILL.md:129-133]().

For details, see [G-code Skill: Slicing Workflow](#10.1).

**System Architecture: G-code Skill Orchestration**

```mermaid
graph TD
    subgraph "G-code Skill Entity Space"
        A["gcode_tool.py"] -- "validates" --> C["GCodeProfile"]
        A -- "inspects" --> I["InputInspection"]
        A -- "runs" --> V["validate_gcode()"]
    end
    
    subgraph "Slicer CLI Entities"
        D["OrcaSlicer --slice"]
        E["prusa-slicer --export-gcode"]
        F["CuraEngine slice"]
    end

    A -- "subprocess.run" --> D
    A -- "subprocess.run" --> E
    A -- "subprocess.run" --> F
    
    C -- "native_config path" --> D
    C -- "native_settings list" --> D
```

Sources: [skills/gcode/SKILL.md:61-117](), [skills/gcode/scripts/gcode_tool.py:129-163](), [skills/gcode/references/slicer-backends.md:1-85]()

---

### Bambu Labs Skill: LAN Print Handoff

The `bambu-labs` skill manages communication with Bambu Lab hardware via FTPS (for file upload) and MQTT (for status and control). It is strictly a delivery and control mechanism; it does not perform slicing.

*   **Safety Policy**: Default behavior is non-networked dry-run [skills/bambu-labs/scripts/bambu_lan_print.py:2-8](). Physical actions require `--execute`, and starting a print requires `--confirm-start-print` [skills/bambu-labs/SKILL.md:17-20]().
*   **Configuration**: Printer credentials (IP, Access Code, Serial) are stored in `bambu-printers.json` [skills/bambu-labs/scripts/bambu_lan_print.py:45-45](). The `serial` can be fetched automatically from the printer's TLS certificate [skills/bambu-labs/SKILL.md:26-26]().
*   **Handoff Modes**:
    *   `template-project`: Replaces G-code inside a known-good `.gcode.3mf` template [skills/bambu-labs/SKILL.md:91-95]().
    *   `plain`: Uploads raw `.gcode` and publishes `gcode_file` command [skills/bambu-labs/SKILL.md:120-124]().
    *   `bambox-project`: Packages G-code with `bambox` for specific validated profiles like `p1s-0.4` [skills/bambu-labs/scripts/bambu_lan_print.py:84-92]().

For details, see [Bambu Labs Skill: LAN Print Handoff](#10.2).

**System Architecture: Bambu LAN Communication**

```mermaid
graph LR
    subgraph "Local Code Space"
        G["bambu_lan_print.py"]
        H["load_config()"]
        I["ImplicitFTP_TLS"]
    end

    subgraph "Bambu Lab Hardware"
        J["FTPS (Port 990)"]
        K["MQTT (Port 8883)"]
        L["bblp (Username)"]
    end

    G -- "reads bambu-printers.json" --> H
    G -- "authenticates" --> I
    I -- "upload to /cache" --> J
    G -- "print.project_file" --> K
    J -- "Metadata/plate_1.gcode" --> L
```

Sources: [skills/bambu-labs/SKILL.md:35-67](), [skills/bambu-labs/scripts/bambu_lan_print.py:32-35](), [skills/bambu-labs/scripts/bambu_lan_print.py:128-156]()

---

### Integration and Safety

After completing Bambu work that creates or modifies a local `.3mf` print artifact, the system requires a handoff to the `$cad-viewer` skill to provide visual confirmation [skills/bambu-labs/SKILL.md:31-33]().

**Handoff Sequence**
1.  **Agent** calls `gcode_tool.py slice --dry-run` to inspect the command.
2.  **Agent** calls `gcode_tool.py slice --execute` to generate G-code.
3.  **Agent** calls `gcode_tool.py validate` to check safety bounds.
4.  **Agent** calls `bambu_lan_print.py status` to check printer availability and plate status.
5.  **Agent** calls `bambu_lan_print.py send --action upload-start --execute --confirm-start-print` for final handoff.

Sources: [skills/gcode/SKILL.md:14-60](), [skills/bambu-labs/SKILL.md:35-87]()

---

