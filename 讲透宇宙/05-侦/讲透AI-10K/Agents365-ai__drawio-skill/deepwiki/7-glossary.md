<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 7 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [docs/index.html](docs/index.html)
- [references/style-extraction.md](references/style-extraction.md)
- [styles/built-in/corporate.json](styles/built-in/corporate.json)
- [styles/built-in/default.json](styles/built-in/default.json)
- [styles/built-in/handdrawn.json](styles/built-in/handdrawn.json)
- [styles/schema.json](styles/schema.json)

</details>



This page provides definitions for the technical terms, internal concepts, and domain-specific jargon used within the `drawio-skill` codebase. It serves as a reference for engineers to understand the mapping between natural language requirements and the underlying implementation.

## Core Concepts

### mxGraph XML
The underlying XML schema used by draw.io (and diagrams.net). The skill generates these files directly to represent diagrams as collections of cells (vertices and edges) [SKILL.md:15-16]().
*   **Vertex:** A shape or container in the diagram (e.g., a rectangle, cylinder, or swimlane) [references/style-extraction.md:118-120]().
*   **Edge:** A connector between two vertices [references/style-extraction.md:118-120]().
*   **Cell ID:** Unique identifiers within the XML; `id="0"` is the document root and `id="1"` is the default parent layer [references/style-extraction.md:39-40]().

### Style Preset
A JSON-based configuration that defines the visual "brand" of a diagram. It includes color palettes, shape mappings for semantic roles, font settings, and edge styles [styles/schema.json:6-8]().
*   **Active Preset:** The specific style (e.g., `corporate`, `handdrawn`) resolved at the start of the workflow based on user intent or defaults [SKILL.md:74-80]().
*   **Semantic Role:** A functional label (e.g., `database`, `gateway`, `service`) mapped to specific colors and shapes in a preset [styles/schema.json:37-49]().

### Self-Check Loop
An automated quality assurance cycle where the agent uses vision capabilities to inspect a rendered PNG for visual defects (like overlapping shapes or clipped text) and applies XML fixes before showing the result to the user [SKILL.md:92-95]().

---

## Technical Terms & Jargon

| Term | Definition | Implementation Detail |
| :--- | :--- | :--- |
| **IEND Repair** | A post-processing step to fix corrupt PNGs. | draw.io CLI truncates 8 bytes from the IEND chunk when using `-e`; the skill manually appends them [SKILL.md:90-91](). |
| **Embedded XML** | Storing the editable diagram source inside an export. | Enabled via the `-e` (or `--embed-diagram`) flag in the draw.io CLI [SKILL.md:19-20](). |
| **Flow Animation** | Moving "marching ants" on connectors. | Implemented by adding `flowAnimation=1` to the edge style string [README.md:10-11](). |
| **Browser Fallback** | A URL-based alternative to local export. | Generates a `viewer.diagrams.net` URL with Raw Deflate + Base64 encoded XML [README.md:13-14](). |
| **Hub-Center Strategy** | A layout pattern for star topologies. | Places a central component (hub) in the middle with spoke components distributed around it [SKILL.md:88-89](). |
| **Tensor Annotation** | Specialized ML labeling. | Format `(B, C, H, W)` used in the ML/Deep Learning preset for neural network layers [README.md:11-12](). |

**Sources:** [SKILL.md:15-20](), [SKILL.md:88-91](), [README.md:10-14]().

---

## Code Entity Space Mapping

The following diagrams bridge the gap between high-level concepts and specific code entities found in the repository.

### Diagram 1: Style Resolution & Extraction Flow
This diagram shows how the system moves from a user request to a concrete `style` object.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User: 'Draw in corporate style'"]
        LearnReq["User: 'Learn style from file.drawio'"]
    end

    subgraph "Code Entity Space (Logic)"
        SKILL["SKILL.md (Workflow Step 0.5)"]
        Extractor["references/style-extraction.md"]
        Schema["styles/schema.json"]
    end

    subgraph "Data Entities (Storage)"
        BuiltIn["styles/built-in/*.json"]
        UserStyles["~/.drawio-skill/styles/*.json"]
    end

    UserReq -->|"Match Name"| SKILL
    LearnReq -->|"Trigger"| Extractor
    SKILL -->|"Lookup"| BuiltIn
    SKILL -->|"Lookup"| UserStyles
    Extractor -->|"Validate"| Schema
    Extractor -->|"Save"| UserStyles
    BuiltIn -.->|"Implements"| Schema
```
**Sources:** [SKILL.md:74-83](), [references/style-extraction.md:1-3](), [styles/schema.json:1-10]().

### Diagram 2: XML Generation & Export Pipeline
This diagram tracks the transformation of data from abstract plan to final file.

```mermaid
graph LR
    subgraph "Logical Steps"
        Plan["Step 2: Plan"]
        Gen["Step 3: Generate XML"]
        Draft["Step 4: Export Draft"]
        Fix["Step 5: Self-Check"]
        Final["Step 7: Final Export"]
    end

    subgraph "Code Entities & Files"
        MXFILE["mxfile (XML Structure)"]
        CLI["draw.io CLI executable"]
        Repair["IEND Repair Snippet"]
        PNG["output.png"]
        EMBED_PNG["output.drawio.png"]
    end

    Plan --> Gen
    Gen -->|"Writes"| MXFILE
    MXFILE -->|"CLI -x (no -e)"| Draft
    Draft -->|"Produces"| PNG
    PNG -->|"Vision API"| Fix
    Fix -->|"Edits"| MXFILE
    MXFILE -->|"CLI -x -e"| Final
    Final -->|"Produces"| EMBED_PNG
    EMBED_PNG --> Repair
```
**Sources:** [SKILL.md:84-91](), [references/style-extraction.md:33-40]().

---

## Abbreviations

*   **CLI**: Command Line Interface (specifically the `draw.io` or `drawio` binary) [SKILL.md:34-35]().
*   **ERD**: Entity Relationship Diagram [SKILL.md:59-60]().
*   **ML/DL**: Machine Learning / Deep Learning [SKILL.md:59-60]().
*   **LR / TB**: Left-to-Right / Top-to-Bottom (Layout orientations) [SKILL.md:85-86]().
*   **UML**: Unified Modeling Language [SKILL.md:59-60]().

**Sources:** [SKILL.md:34-60]().