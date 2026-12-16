<!-- source: DeepWiki mcp.deepwiki.com · repo tt-a1i/archify · page 9 Experiments · fetched 2026-11-19 -->

# Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/cases/mco-runtime.architecture.html](docs/cases/mco-runtime.architecture.html)
- [experiments/mco-showcase/mco-runtime.html](experiments/mco-showcase/mco-runtime.html)

</details>





The **Experiments** section documents the empirical research and visual validation trials conducted during the development of Archify. These experiments serve as the foundation for major architectural pivots, specifically regarding the role of auto-layout engines versus LLM-driven coordinate placement and the refinement of the "Evidence Console" aesthetic.

The primary focus of this section is the **v3 Mermaid Validation Experiment**, which determined the project's stance on Mermaid parsing, and the **Visual Evolution Research**, which shaped the four-preset system used in production today.

## v3 Mermaid Validation Experiment Overview

This experiment was conducted on 2026-04-16 to test the hypothesis that applying Archify’s CSS and color palette to stock Mermaid diagrams (using the `dagre` layout engine) would produce professional-grade architectural diagrams [experiments/v3-mermaid-validation/RESULT.md:3]().

### Methodology
The experiment utilized real-world Mermaid `flowchart` diagrams as source material [experiments/v3-mermaid-validation/INDEX.md:7-11](). The original run used five inputs, though the retained evidence was later reduced to three diagrams due to redistribution license verification [experiments/v3-mermaid-validation/INDEX.md:3]():
1.  **Mermaid Official Canonical**: A decision-loop example from official syntax docs [experiments/v3-mermaid-validation/INDEX.md:9]().
2.  **Kubernetes Observability**: A log aggregation pipeline from the official K8s website [experiments/v3-mermaid-validation/INDEX.md:10]().
3.  **Microservices (moke-kit)**: A layered Go toolkit with 5 subgraphs [experiments/v3-mermaid-validation/INDEX.md:11]().

Three variants were generated for each source and blind-rated:
*   **Variant A (Stock)**: Default Mermaid via `mmdc` with no customization [experiments/v3-mermaid-validation/RESULT.md:9]().
*   **Variant B (Themed)**: Mermaid via `mmdc` + Archify-style `themeVariables` and CSS [experiments/v3-mermaid-validation/RESULT.md:10]().
*   **Variant C (Archify)**: Hand-placed coordinates using Archify's JSON IR and semantic classes [experiments/v3-mermaid-validation/RESULT.md:11]().

### The "Layout is the Product" Decision
The experiment resulted in a **conclusive failure** for Variant B. The project owner found that swapping CSS without changing layout did not bridge the aesthetic gap; Variant B is not meaningfully better than Variant A [experiments/v3-mermaid-validation/RESULT.md:63]().

**Key Consequences:**
*   **Parser Killed**: The planned Mermaid flowchart parser (P1) was killed [experiments/v3-mermaid-validation/RESULT.md:66]().
*   **Coordinate Stability**: The system moved to a stable JSON Intermediate Representation (IR) where coordinates are mandatory to solve coordinate-drift [experiments/v3-mermaid-validation/RESULT.md:67]().
*   **Prompt Engineering**: Mermaid remains supported only as an *input dialect* for LLMs via `SKILL.md`, rather than a first-class code target [experiments/v3-mermaid-validation/RESULT.md:68]().

For a deep dive into the specific scores and methodology, see [v3 Mermaid Validation Experiment](#9.1).

**Sources:** [experiments/v3-mermaid-validation/INDEX.md:1-34](), [experiments/v3-mermaid-validation/RESULT.md:1-92]()

---

## Visual Evolution Research and MCO Showcase

This research track documented the iterative refinement of Archify's visual identity, moving from early prototypes to the current "Evidence Console" north star. The MCO (Multi-Cloud Orchestrator) runtime architecture diagram serves as a concrete example of the visual evolution and the application of Archify's theming capabilities.

### Research Rounds and Findings
The research explored multiple aesthetic directions, ultimately leading to the adoption of **Signal Flow** as the primary production preset over earlier iterations like *Blueprint Review* and *Ember Ops*. Key milestones included:
*   **WebM Export Proof**: Verification of video export capabilities using `canvas.captureStream()` and `MediaRecorder` in the client-side runtime.
*   **The Four-Preset System**: The consolidation of visual styles into **Classic**, **Signal Flow**, **Blueprint**, and **Editorial** [experiments/mco-showcase/mco-runtime.html:2]().
*   **CSS Variable Architecture**: Implementation of a theme system that supports high-contrast dark and light modes through semantic variable sets [experiments/mco-showcase/mco-runtime.html:46-128]().

### MCO Runtime Showcase
The `mco-runtime.html` file is an example of a generated Archify diagram, showcasing the `signal-flow` preset and the theme system in action. It demonstrates how the CSS variables are defined for both dark and light themes, and how the `signal-flow` preset overrides these variables to achieve its distinct aesthetic [experiments/mco-showcase/mco-runtime.html:135-166](). This file serves as a real-repository evidence proof of Archify's rendering capabilities.

For details on the research rounds and the decision map, see [Visual Evolution Research and MCO Showcase](#9.2).

**Sources:** [experiments/mco-showcase/mco-runtime.html:1-181](), [experiments/v3-mermaid-validation/RESULT.md:63-68]()

---

## Technical Mapping: Experiment to Code

The following diagrams illustrate how experimental findings influenced the transition from "Natural Language/Mermaid Space" to the "Code Entity Space" within the `archify` repository.

### Logic Flow: From Hypothesis to Parser Deletion
This diagram shows how the experimental results led to the removal of the auto-layout parser pipeline in favor of the current LLM-assisted coordinate placement.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLDesc["NL Description"]
        MermaidSource["Mermaid .mmd Source"]
    end

    subgraph "CodeEntitySpace"
        SKILLMD["SKILL.md (Prompt Engineering)"]
        ResultMD["experiments/v3-mermaid-validation/RESULT.md"]
        RenderArchMJS["render-architecture.mjs"]
        JSONIRSchema["JSON IR Schema"]
    end

    NLDesc --> SKILLMD
    MermaidSource --> SKILLMD
    SKILLMD -- "Lays out from scratch" --> JSONIRSchema
    ResultMD -- "Killed Parser (P1)" --> RenderArchMJS
    JSONIRSchema -- "Drives" --> RenderArchMJS
```
**Sources:** [experiments/v3-mermaid-validation/RESULT.md:63-72](), [experiments/v3-mermaid-validation/INDEX.md:1-6]()

### Visual Identity Mapping
This diagram maps the experimental validation results to the specific code entities that enforce the "Layout is the Product" philosophy and the semantic theme system.

```mermaid
graph LR
    subgraph "ExperimentalFindings"
        CSSSwapIneffective["CSS Swap Ineffective"]
        LayoutIsProduct["Layout is the Product"]
        CoordinateStability["Coordinate Stability"]
        SignalFlowAdopted["Signal Flow Adopted"]
    end

    subgraph "CodeEntitySpace"
        MCOHTML["experiments/mco-showcase/mco-runtime.html"]
        GeometryMJS["renderers/shared/geometry.mjs"]
        RenderWorkflowMJS["renderers/render-workflow.mjs"]
        ThemeSystem["assets/template.html (Theme System)"]
    end

    CSSSwapIneffective -- "Rejected mmdc" --> MCOHTML
    LayoutIsProduct -- "Explicit Geometry" --> GeometryMJS
    CoordinateStability -- "Grid/Lane Math" --> RenderWorkflowMJS
    SignalFlowAdopted -- "Preset Definition" --> MCOHTML
    MCOHTML -- "Uses" --> ThemeSystem
```
**Sources:** [experiments/v3-mermaid-validation/RESULT.md:63-68](), [experiments/mco-showcase/mco-runtime.html:43-128]()

## Child Pages
*   [v3 Mermaid Validation Experiment](#9.1) — Deep dive into the experiment structure: the source Mermaid diagrams, the three output variants, the screenshot randomization methodology, and the final decision to kill the Mermaid parser.
*   [Visual Evolution Research and MCO Showcase](#9.2) — Documents the visual evolution research rounds: the decision to adopt Signal Flow, the WebM export proof, and how each round's findings shaped the current four-preset system, including the MCO runtime showcase.

---

