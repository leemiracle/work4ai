<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 3 Visual Types · fetched 2026-11-19 -->

# Visual Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/diagram-design/SKILL.md](skills/diagram-design/SKILL.md)
- [skills/diagram-design/assets/index.html](skills/diagram-design/assets/index.html)

</details>



This page provides an overview of the 42 visual types supported by the `diagram-design` system, along with guidance on how to select the appropriate type. It also introduces the rule against hybridizing grammars and the role of the semantic pattern router. Detailed information for each group of types is provided in linked child pages.

The `diagram-design` system supports **42 distinct diagram types** as of version 2.6 [SKILL.md:3](). These types are designed with an editorial style guide to produce high-fidelity visuals that align with a project's brand identity [README.md:3-7]().

A core principle of the system is the **rule against hybridizing grammars**: users must select the dominant axis for their information and adhere to the specific rules of that diagram type, rather than mixing different grammars [SKILL.md:88-89]().

### Diagram Selection Guide

Before generating a diagram, the system evaluates the request against a complexity budget (target density 4/10) and selects the most appropriate type based on the information structure [SKILL.md:46-48, 68-84]().

| If you're showing… | Use | Reference |
|---|---|---|
| Components + connections in one system snapshot | **Architecture** | [references/type-architecture.md]() |
| Structural change between synchronized Before / After topologies, with a Changes ledger | **Architecture delta** | [references/type-architecture-delta.md]() |
| Legacy IT landscape by phase or department; shows the *before* state | **IT current-state** | [references/type-it-state.md]() |
| Decision logic with branches | **Flowchart** | [references/type-flowchart.md]() |
| Time-ordered messages between actors | **Sequence** | [references/type-sequence.md]() |
| States + transitions + guards | **State machine** | [references/type-state.md]() |
| Entities + fields + relationships | **ER / data model** | [references/type-er.md]() |
| Events positioned in time | **Timeline** | [references/type-timeline.md]() |
| Cross-functional process with handoffs | **Swimlane** | [references/type-swimlane.md]() |
| Two-axis positioning / prioritization | **Quadrant** | [references/type-quadrant.md]() |
| Multiple entities scored across 3–5 quantitative criteria | **Radar / Spider** | [references/type-radar.md]() |
| One quantitative series across cyclic categories; angle=category, radius=magnitude | **Polar chart** | [references/type-polar.md]() |
| Reinforcing cycle; the last step feeds the first and a hub accumulates state | **Loop** | [references/type-loop.md]() |
| Hierarchy through containment / scope | **Nested** | [references/type-nested.md]() |
| Parent → children relationships | **Tree** | [references/type-tree.md]() |
| Reporting, routing, or ownership | **Org chart** | [references/type-org-chart.md]() |
| Stacked abstraction levels | **Layer stack** | [references/type-layers.md]() |
| Overlap between sets | **Venn** | [references/type-venn.md]() |
| Ranked hierarchy or conversion drop-off | **Pyramid / funnel** | [references/type-pyramid.md]() |
| Part-of-whole by area | **Treemap** | [references/type-treemap.md]() |
| Trends or categorical data | **Line / Bar / Scatter** | [SKILL.md:103-105]() |
| Tasks + phases on a timeline | **Gantt** | [SKILL.md:104]() |
| End-to-end stack on a cluster | **High-Level** | [SKILL.md:105]() |
| Data flow | **Data flow** | [SKILL.md:3]() |
| Medallion architecture | **Medallion** | [SKILL.md:3]() |
| DP integration | **DP integration** | [SKILL.md:3]() |
| DP security matrix | **DP security matrix** | [SKILL.md:3]() |
| Sankey diagram | **Sankey** | [SKILL.md:3]() |
| Fishbone diagram | **Fishbone** | [SKILL.md:3]() |
| Wardley map | **Wardley map** | [SKILL.md:3]() |
| Kanban board | **Kanban** | [SKILL.md:3]() |
| User journey | **User journey** | [SKILL.md:3]() |
| Deployment diagram | **Deployment** | [SKILL.md:3]() |
| Dependency graph | **Dependency graph** | [SKILL.md:3]() |
| UML class diagram | **UML class** | [SKILL.md:3]() |
| Story map | **Story map** | [SKILL.md:3]() |
| Database schema | **Database schema** | [SKILL.md:3]() |
| Lifecycle phase maps | **Lifecycle phase map** | [SKILL.md:3, 79]() |
| Block decomposition trees | **Traceable block decomposition** | [SKILL.md:3, 78]() |

Sources: [SKILL.md:3, 70-105](), [README.md:35-78]()

---

### Semantic Patterns

New in v2.3, **Semantic Patterns** describe *what a system does* independently of the visual layout [README.md:16-17](). The system uses a semantic pattern router to map behavioral triggers (like "bottlenecks" or "trust boundaries") to the most effective visual grammar [SKILL.md:65-79]().

For details on behavioral triggers and routing, see [Semantic Patterns](#3.6).

Sources: [SKILL.md:65-80]()

---

### System & Process Diagrams
These diagrams focus on the flow of logic, data, or time. They are primary tools for technical documentation of software behavior and infrastructure. This category includes:

*   **Architecture, Architecture Delta, High-Level:** For component mapping, structural changes, and high-level system overviews.
*   **IT Current-State:** For documenting legacy landscapes and modernization efforts.
*   **Data Flow, Flowchart, Process:** For illustrating data movement, decision logic, and procedural steps.
*   **Sequence, Swimlane:** For showing time-ordered messages and cross-functional handoffs.
*   **Deployment, Dependency Graph:** For visualizing deployment environments and inter-component dependencies.

For details on layout conventions, anti-patterns, and example files, see [System & Process Diagrams](#3.1).

### Data & State Diagrams
These diagrams model underlying structures, data lifecycle, and behavioral states. This category includes:

*   **ER / Data Model, Database Schema, UML Class:** For defining entities, fields, relationships, and class structures.
*   **State Machine (incl. Lifecycle variant):** For illustrating finite states, transitions, and guard conditions.
*   **Medallion, DP Integration, DP Security Matrix:** For modeling multi-tier data storage, data pipeline integration, and access control.

For details on entities, cardinality, transitions, layering conventions, and example files, see [Data & State Diagrams](#3.2).

### Hierarchy & Containment Diagrams
These diagrams visualize how items relate to one another in terms of scale, depth, or abstraction. This category includes:

*   **Nested, Tree (incl. Traceable Block Decomposition):** For showing hierarchy through containment and parent-child relationships.
*   **Layer Stack, Pyramid/Funnel:** For representing stacked abstractions, ranked importance, or conversion funnels.
*   **Org Chart, Story Map:** For illustrating ownership, reporting structures, and user story decomposition.

For details on nesting and depth limits, layout conventions, anti-patterns, and examples, see [Hierarchy & Containment Diagrams](#3.3).

### Analytical & Comparative Diagrams
Used for decision-making, categorization, and historical context. This category includes:

*   **Quadrant (incl. Consultant variant), Venn:** For positioning, scenario matrices, and set overlaps.
*   **Timeline, Treemap and Marimekko, Heatmap:** For chronological events, part-of-whole by area, and data density visualization.
*   **Loop/Flywheel, Fishbone, Wardley Map, Kanban, User Journey:** For reinforcing cycles, root cause analysis, strategic mapping, workflow management, and user experience flows.

For details on when to use each type, their limits, label-fit rules, and examples, see [Analytical & Comparative Diagrams](#3.4).

### Chart Types & Quantitative Diagrams
This category introduces data-driven chart types for quantitative comparison and trend analysis. This includes:

*   **Bar and Dumbbell, Waterfall:** For categorical comparisons and sequential changes.
*   **Line family (Slopegraph, Ridgeline, Streamgraph, Bump):** For trends over time and comparative changes.
*   **Scatter family (Bubble, Beeswarm):** For distribution, correlation, and density.
*   **Radar/Spider, Polar, Sankey, Gantt:** For multi-axis scoring, cyclic data, flow visualization, and project scheduling.

For details on axis conventions, series palettes, complexity budgets, and dedicated verifiers, see [Chart Types & Quantitative Diagrams](#3.5).

---

### Mapping Natural Language to Code Entities

The following diagrams illustrate how the `diagram-design` system maps high-level user requests to specific code entities and file structures.

#### Selection and Dispatch Logic
This diagram shows how `SKILL.md` acts as a router, loading specific reference files based on the detected diagram type or semantic pattern.

```mermaid
graph TD
    UserRequest["User Request (Natural Language)"] -- "e.g., 'Draw a lifecycle phase map for user onboarding'" --> SKILL_MD["SKILL.md (Skill Manifest)"]
    SKILL_MD -- "Routes based on keywords" --> SemanticPatternRouter["Semantic Pattern Router (SKILL.md:65-79)"]
    SemanticPatternRouter -- "Matches 'lifecycle phase map'" --> PatternMatch["Semantic Pattern: Lifecycle phase map (SKILL.md:79)"]
    PatternMatch -- "Suggests nearest Visual Type" --> StateMachineType["Visual Type: State Machine (type-state.md)"]
    StateMachineType -- "Loads Type Reference" --> TypeStateRef["references/type-state.md"]
    TypeStateRef -- "Applies Design System" --> StyleGuideRef["references/style-guide.md"]
    StyleGuideRef -- "Generates HTML Output" --> TemplateHTML["assets/template.html"]

    subgraph "Natural Language Space"
        UserRequest
    end

    subgraph "Code Entity Space"
        SKILL_MD
        SemanticPatternRouter
        PatternMatch
        StateMachineType
        TypeStateRef
        StyleGuideRef
        TemplateHTML
    end
```
Sources: [SKILL.md:65-79](), [SKILL.md:79]()

#### Export Pipeline
This diagram shows the transformation of generated HTML into portable formats using the export utility.

```mermaid
graph LR
    GeneratedHTML["Generated HTML (e.g., diagram.html)"] --> ExportCommand["commands/export-diagram.md (CLI Command)"]
    ExportCommand -- "Invokes Export Logic" --> ExportRef["references/export.md (Export Logic)"]
    
    subgraph "Export Process"
        ExportRef -- "Extracts SVG content (Regex Extraction)" --> IntermediateSVG["Intermediate SVG Data"]
        ExportRef -- "Uses Playwright/Chromium for rasterization" --> IntermediatePNG["Intermediate PNG Data"]
    end
    
    IntermediateSVG -- "Injects Google Fonts, applies CSS re-scoping" --> FinalSVG["Final SVG Output (diagram.svg)"]
    IntermediatePNG -- "Applies device_scale_factor, handles rgba normalization" --> FinalPNG["Final PNG Output (diagram.png)"]
```
Sources: [references/export.md:1-51](), [commands/export-diagram.md]()

---

