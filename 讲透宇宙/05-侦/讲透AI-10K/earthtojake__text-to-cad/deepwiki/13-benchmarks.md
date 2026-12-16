<!-- source: DeepWiki mcp.deepwiki.com · repo earthtojake/text-to-cad · page 13 Benchmarks · fetched 2026-11-19 -->

# Benchmarks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [README.md](README.md)
- [assets/text-to-cad-demo.gif](assets/text-to-cad-demo.gif)
- [scripts/test/test-docs.sh](scripts/test/test-docs.sh)

</details>



The `benchmarks/` directory contains a curated set of ten modeling tasks designed to evaluate the performance of LLM coding agents using the Text-to-CAD harness. These benchmarks range from simple calibration blocks to complex mechanical assemblies like planetary gear stages. They serve as both evaluation targets for agentic workflows and reference modeling patterns for developers.

### Purpose and Scope

Benchmarks in this repository provide a standardized way to measure an agent's ability to translate natural language requirements into valid, functional CAD code using the `build123d` library [README.md:25-25](). Each benchmark includes a specific natural language prompt, a set of verifiable geometric test cases, and a reference GIF preview for visual confirmation [README.md:3-3](), [README.md:41-62]().

Because benchmark assets (STEP files, GLBs, and GIFs) are binary-heavy, they are managed via **Git LFS** [.gitattributes:1-20](). By default, these are excluded from lightweight clones to keep the repository size manageable; developers must explicitly pull them for local testing [scripts/test/test-docs.sh:10-14]().

### Benchmark Workflow

The interaction between the Natural Language Space (the prompt) and the Code Entity Space (the generated CAD script) follows a structured evaluation loop where the agent invokes CLI tools like `gen_step_part` to produce artifacts.

**Agent Evaluation Loop**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Benchmark Prompt"]
        B["Test Case Requirements"]
    end

    subgraph "CodeEntitySpace"
        C["gen_step_part / gen_step_assembly"]
        D["build123d Script"]
        E[".part.step / topology.json"]
    end

    A -->|"Agent interprets"| C
    C -->|"Executes"| D
    D -->|"Produces Artifacts"| E
    E -->|"Validated against"| B
```
**Sources:** [README.md:37-39](), [README.md:71-71](), [.gitattributes:18-20]()

### Task Catalog Overview

The benchmarks are organized by increasing difficulty to test different aspects of the CAD skill, such as hole patterns, chamfers, complex sweeps, and assembly constraints.

| # | Target | Key Features Tested |
|---|---|---|
| 1 | **Rectangular Calibration Block** | Centering, vertical through-holes, perimeter chamfers. |
| 2 | **Circular Flange** | Polar bolt-hole patterns, boss extrusions. |
| 5 | **Spiral Staircase** | Mathematical loops, polar arrays, z-axis translations. |
| 10 | **Planetary Gear Stage** | Complex assemblies, gear tooth geometry, component relationships. |

For a complete list of all ten tasks and their specific prompts, see [Benchmark Task Catalog](#13.1).

### Evaluation and Verification

Evaluation is performed by checking the generated artifacts against a "Design Ledger" of expected properties. This includes verifying the number of solids, bounding box dimensions, and the presence of specific features like holes or fillets. The harness uses specialized topology and mesh artifacts for these checks [.gitattributes:18-20]().

**Geometry Validation Mapping**

```mermaid
graph LR
    subgraph "ValidationLogic"
        V["scripts/common/validators.py"]
    end

    subgraph "CADArtifacts"
        STEP[".step file"]
        TOPO["topology.json"]
    end

    subgraph "SuccessCriteria"
        BB["Bounding Box Match"]
        HC["Hole Count Match"]
        CC["Chamfer/Fillet Check"]
    end

    STEP --> V
    TOPO --> V
    V --> BB
    V --> HC
    V --> CC
```
**Sources:** [README.md:71-72](), [.gitattributes:5-10](), [.gitattributes:19-20]()

For details on the specific pass/fail criteria and how visual previews are generated, see [Benchmark Evaluation Methodology](#13.2).

### Reference Modeling Patterns

Beyond evaluation, the benchmarks serve as a "Gold Set" of examples. Developers can use the benchmark source files to understand:
*   **Coordinate Conventions:** How to properly center parts and use the Y-up convention required by the generator contract.
*   **API Usage:** Best practices for using `gen_step_part` and `gen_step_assembly` to return valid part or assembly shapes [README.md:71-71]().
*   **Topology Referencing:** How stable `@cad[...]` references are generated for the benchmark models to enable follow-up edits.

**Sources:**
- [README.md:37-39]()
- [README.md:71-75]()
- [.gitattributes:1-20]()
- [scripts/test/test-docs.sh:10-15]()

---

