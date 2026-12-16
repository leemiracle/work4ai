<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 2 Core Workflow · fetched 2026-11-19 -->

# Core Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The `drawio-skill` follows a structured, end-to-end pipeline to transform natural language descriptions into professional diagrams. This process is designed to be self-correcting and iterative, ensuring high-quality visual output without requiring manual XML editing from the user.

The pipeline is defined primarily in the `Workflow` section of `SKILL.md` [SKILL.md:56-91]().

### High-Level Execution Pipeline

The workflow moves through seven distinct phases, transitioning from the "Natural Language Space" (user intent) to the "Code Entity Space" (XML and CLI operations), and finally to "Visual Space" (vision-based validation).

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Trigger Detection"] --> Clarify["Clarification (Optional)"]
        Clarify --> Preset["Preset Resolution"]
    end

    subgraph "Code Entity Space"
        Preset --> XML["XML Generation (mxGraph)"]
        XML --> Export["CLI Export (draw.io)"]
    end

    subgraph "Visual Space"
        Export --> SelfCheck["Vision Self-Check"]
        SelfCheck -- "Defects Found" --> XML
        SelfCheck -- "Clean" --> UserReview["User Review Loop"]
        UserReview -- "Feedback" --> XML
        UserReview -- "Approved" --> Final["Final Delivery"]
    end

    style Start stroke-dasharray: 5 5
    style Final stroke-width:4px
```
**Sources:** [SKILL.md:56-91](), [README.md:95-99]()

---

### 1. Trigger & Style Resolution
The skill activates based on explicit keywords (e.g., "flowchart", "UML") or proactive triggers when the agent detects a system with 3+ components [SKILL.md:21-31](). Before generation begins, the skill performs an auto-update check [SKILL.md:66-72]() and resolves the active style preset.

*   **Preset Selection:** The skill scans for specific phrases like "in the style of <name>" or defaults to `~/.drawio-skill/styles/default.json` [SKILL.md:74-82]().
*   **Platform Check:** Verifies `draw.io --version` to ensure the environment is ready [SKILL.md:84-84]().

For details, see [Trigger Detection & Preset Resolution](#2.1).

**Sources:** [SKILL.md:21-31](), [SKILL.md:66-82]()

---

### 2. XML Generation & Layout
The skill generates a `.drawio` file using the `mxGraph` XML schema. This phase maps the logical components identified in the user's request to specific XML entities.

| Entity Type | Code Representation | Layout Rule |
| :--- | :--- | :--- |
| **Root** | `mxCell id="0"`, `id="1"` | Mandatory base for all files [SKILL.md:144-145]() |
| **Vertex** | `mxCell vertex="1"` | Snaps to 10px grid multiples [SKILL.md:149-149]() |
| **Edge** | `mxCell edge="1"` | Must contain `mxGeometry` child [SKILL.md:154-155]() |
| **Container** | `swimlane` or `group` | Used for tiers and logical grouping [SKILL.md:162-163]() |

For details, see [XML Generation & Layout Rules](#2.2).

**Sources:** [SKILL.md:141-175](), [README.md:12-12]()

---

### 3. Export & Post-Processing
The skill utilizes the `draw.io` desktop CLI to convert XML into viewable formats. This phase includes a critical technical fix for a known bug in the draw.io CLI regarding PNG metadata.

```mermaid
sequenceDiagram
    participant S as SKILL.md Logic
    participant CLI as draw.io Desktop CLI
    participant P as Python Repair Script
    
    S->>CLI: Run export (draft) without -e
    CLI-->>S: Clean PNG for Vision API
    Note over S, CLI: After User Approval
    S->>CLI: Run export (final) with -e
    CLI-->>S: Truncated PNG (Missing IEND)
    S->>P: Execute IEND Repair Snippet
    P-->>S: Valid Embedded PNG
```
**Sources:** [SKILL.md:87-90](), [SKILL.md:120-139]()

*   **Draft Export:** Exported without the `--embed-diagram` (`-e`) flag to avoid Vision API errors [SKILL.md:87-87]().
*   **Final Export:** Exported with `-e` and post-processed with a Python snippet to fix the truncated IEND chunk [SKILL.md:120-139]().

For details, see [Export Pipeline & Post-Processing](#2.3).

---

### 4. Self-Check & Iteration
Before the user ever sees the diagram, the skill performs a vision-based "Self-Check" using the agent's internal vision capabilities [SKILL.md:92-94]().

*   **Vision Check:** Scans for 6 defect categories including overlapping shapes, clipped labels, and missing connections [SKILL.md:97-104]().
*   **Auto-Fix:** If issues are found, the skill performs up to 2 rounds of autonomous XML adjustments [SKILL.md:106-106]().
*   **Review Loop:** Once self-corrected, the user enters a 5-round review loop for manual refinements [SKILL.md:112-114]().

For details, see [Self-Check Loop & Review Iteration](#2.4).

**Sources:** [SKILL.md:92-118](), [README.md:79-79]()

---

