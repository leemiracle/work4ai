<!-- source: DeepWiki mcp.deepwiki.com · repo Agents365-ai/drawio-skill · page 6 Reference Assets & Examples · fetched 2026-11-19 -->

# Reference Assets & Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/microservices-example.png](assets/microservices-example.png)
- [assets/workflow-cn.drawio](assets/workflow-cn.drawio)
- [assets/workflow-cn.png](assets/workflow-cn.png)
- [assets/workflow.drawio](assets/workflow.drawio)
- [assets/workflow.png](assets/workflow.png)
- [docs/issue-8/microservices.drawio](docs/issue-8/microservices.drawio)
- [docs/issue-8/microservices.drawio.png](docs/issue-8/microservices.drawio.png)

</details>



This page provides an overview of the visual assets and reference diagrams shipped with the `drawio-skill` repository. These assets serve as the gold standard for the skill's generation capabilities, providing a benchmark for layout logic, style application, and multi-language support.

The repository includes both technical workflow diagrams explaining the skill's internal logic and a gallery of demo diagrams covering various domains like architecture, databases, and machine learning.

## Skill Pipeline Workflow

The core logic of the `drawio-skill` generation and refinement process is documented through a set of workflow diagrams located in the `assets/` directory. These diagrams illustrate the iterative nature of the skill, including dependency checks, XML generation, and the vision-based self-check loop.

*   **English Workflow**: `assets/workflow.drawio` and its rendered counterpart `assets/workflow.png` [assets/workflow.drawio:1-121]().
*   **Chinese Workflow**: `assets/workflow-cn.drawio` and `assets/workflow-cn.png` [assets/workflow-cn.drawio:1-121]().

### Workflow Logic Overview
The following diagram maps the high-level Natural Language steps to the technical pipeline execution.

**System Pipeline Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_Start["User Request"]
        NL_Plan["Plan Diagram"]
        NL_Check["Quality Review"]
    end

    subgraph "Code Entity Space"
        Step1["1. Check deps"]
        Step3["3. Generate .drawio XML"]
        Step5["5. Self-check & auto-fix"]
        Step7["7. Final export"]
    end

    NL_Start --> Step1
    Step1 --> Step3
    Step3 --> Step5
    Step5 -- "Visual Defects Found" --> Step3
    Step5 -- "Passed" --> Step7
    Step7 --> NL_Check
```
Sources: [assets/workflow.drawio:9-67](), [SKILL.md:65-105]()

For a detailed breakdown of each step in the pipeline, see [Workflow Diagrams](#6.1).

## Demo Diagram Gallery

The `assets/` directory contains a comprehensive collection of example diagrams. These serve as test cases for the `mxGraph` XML generation engine and as reference outputs for users. These examples demonstrate the skill's ability to handle different topologies and semantic shape requirements.

### Featured Example: Microservices Architecture
The microservices example demonstrates the use of tiered layouts, specialized shapes (cylinders for databases), and labeled orthogonal connectors.

*   **Source**: `docs/issue-8/microservices.drawio` [docs/issue-8/microservices.drawio:1-57]()
*   **Output**: `docs/issue-8/microservices.drawio.png` [docs/issue-8/microservices.drawio.png:1-26]()

**Microservices Entity Mapping**
```mermaid
graph LR
    subgraph "Diagram Elements"
        ID2["mxCell id='2' (API Gateway)"]
        ID6["mxCell id='6' (PostgreSQL)"]
        ID7["mxCell id='7' (RabbitMQ)"]
    end

    subgraph "Visual Attributes"
        StyleGW["fillColor=#ffe6cc"]
        StyleDB["shape=cylinder3"]
        StyleMQ["fillColor=#fff2cc"]
    end

    ID2 --> StyleGW
    ID6 --> StyleDB
    ID7 --> StyleMQ
```
Sources: [docs/issue-8/microservices.drawio:8-25](), [assets/microservices-example.png:1-23]()

### Available Demo Types
The gallery includes several preset-specific examples:
*   **Architecture**: Layered, Star, Ring, and Microservices patterns.
*   **Software Design**: UML Class and Sequence diagrams.
*   **Data & ML**: Entity Relationship Diagrams (ERD) and Deep Learning/Neural Network architectures.

For the full visual gallery and technical details on each example, see [Demo Diagram Gallery](#6.2).

## Related Pages
* [Core Workflow](#2) — Detailed explanation of the pipeline shown in the workflow assets.
* [Diagram Type Presets](#3) — How the skill selects styles for the various demo types.
* [Style Preset System](#4) — Technical details on the color palettes and shape vocabularies used in these examples.

Sources: [assets/workflow.drawio:1-121](), [docs/issue-8/microservices.drawio:1-57](), [assets/microservices-example.png:1-23]()

---

