<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 3 Diagram Type Presets · fetched 2026-11-19 -->

# Diagram Type Presets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [assets/microservices-example.png](assets/microservices-example.png)

</details>



This page provides an overview of the six built-in diagram type presets available in `drawio-skill`. Each preset defines a specific set of layout conventions, shape vocabularies, and semantic rules to ensure that generated diagrams are professional, consistent, and logically organized.

The skill resolves which preset to use based on explicit triggers in the user's request (e.g., "draw a flowchart") or by analyzing the complexity of the system being described [SKILL.md:21-29]().

## Overview of Built-in Presets

The skill categorizes visualizations into six primary types to optimize the layout engine for specific data structures (e.g., hierarchical, relational, or sequential).

| Preset | Primary Use Case | Key Layout Strategy |
| :--- | :--- | :--- |
| **Architecture** | Cloud infrastructure, microservices, network topologies. | Tier-based swimlanes & hub-center strategy. |
| **ERD** | Database schemas and entity relationships. | Table containers with PK/FK notation. |
| **UML Class** | Software class hierarchies and object relations. | Class boxes with inheritance/composition arrows. |
| **Sequence** | Logic flows between actors and systems. | Lifelines with activation boxes and timed flows. |
| **Flowchart** | Business processes and decision logic. | Semantic shapes (diamonds for decisions, etc.). |
| **ML/DL** | Neural network architectures and tensor flows. | Layer-type color coding and shape annotations. |

Sources: [SKILL.md:59-62](), [README.md:8-12](), [README.md:86-93]()

---

## 1. Architecture & Topology Diagrams
The Architecture preset is designed for high-level system overviews. It utilizes a **7-color semantic system** where specific colors represent specific roles (e.g., Blue for services, Green for databases, Purple for authentication) [README.md:48-49]().

*   **Layout Patterns:** Supports Top-to-Bottom (TB) and Left-to-Right (LR) flows, as well as star and ring topologies.
*   **Grouping:** Uses swimlanes and containers to represent tiers (e.g., Frontend, Backend, Data Layer) [README.md:88-89]().

For detailed layout rules and color mappings, see [Architecture & Topology Diagrams (#3.1)]().

Sources: [SKILL.md:85-86](), [README.md:48-50]()

---

## 2. ERD, UML, Sequence & Flowchart Presets
These presets follow industry-standard notation for software engineering and business process modeling.

*   **ERD:** Focuses on relational integrity using "Crow's Foot" notation and specialized table vertices [README.md:92]().
*   **Sequence Diagrams:** Organizes components horizontally as lifelines, with vertical time-progression for messages [README.md:91]().
*   **Flowcharts:** Implements specific geometry for logic, such as parallelograms for Input/Output and diamonds for decision points [README.md:90]().

For shape-specific conventions and relationship notation, see [ERD, UML, Sequence & Flowchart Presets (#3.2)]().

Sources: [README.md:8-9](), [README.md:90-92]()

---

## 3. ML/Deep Learning Diagram Preset
A specialized preset for academic and technical documentation of neural networks. It goes beyond simple boxes to include tensor shape annotations (e.g., `(B, C, H, W)`) and layer-specific styling for CNNs, Transformers, and LSTMs [README.md:11-12]().

*   **Color Coding:** Distinct palettes for different layer types (e.g., Convolution vs. Pooling).
*   **Annotations:** Automated labeling of data dimensions between layers.

For NeurIPS/ICML style conventions, see [ML/Deep Learning Diagram Preset (#3.3)]().

Sources: [README.md:11-12](), [README.md:81-82](), [README.md:89]()

---

## Mapping Natural Language to Code Entities

The following diagrams illustrate how the `drawio-skill` logic maps user intent and system components to internal code structures and assets.

### Diagram Resolution Logic
This diagram shows how the skill processes a request to select the correct preset and asset.

```mermaid
graph TD
    User["User Request"] -- "contains 'microservices'" --> Trigger["SKILL.md:23 (Trigger Detection)"]
    Trigger --> Resolver["SKILL.md:74 (Resolve active preset)"]
    Resolver -- "Match Found" --> Preset["Architecture Preset"]
    Preset --> Asset["assets/microservices-example.png"]
    Asset -- "Reference for" --> XMLGen["SKILL.md:86 (XML Generation)"]
```
Sources: [SKILL.md:23-74](), [SKILL.md:86](), [assets/microservices-example.png:1-5]()

### Codebase Entity Mapping
This diagram bridges the conceptual "Diagram Type" to the files and logic that govern their appearance.

```mermaid
graph LR
    subgraph "Natural Language Space"
        A["'Draw a database schema'"]
        B["'Show the CNN layers'"]
    end

    subgraph "Code Entity Space"
        A --> ERD["ERD Preset (README.md:92)"]
        B --> ML["ML/DL Preset (README.md:11)"]
        
        ERD --> Style["styles/built-in/ (v1.3 Style System)"]
        ML --> Style
        
        Style --> CLI["draw.io CLI (SKILL.md:34)"]
        CLI --> Export["Final PNG/SVG (SKILL.md:90)"]
    end
```
Sources: [SKILL.md:34-90](), [README.md:11-17](), [README.md:92]()

---

