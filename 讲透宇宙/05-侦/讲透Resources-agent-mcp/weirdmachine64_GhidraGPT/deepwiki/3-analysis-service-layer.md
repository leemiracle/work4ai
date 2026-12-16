<!-- source: DeepWiki mcp.deepwiki.com · repo weirdmachine64/GhidraGPT · page 3 Analysis Service Layer · fetched 2026-11-16 -->

# Analysis Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/ghidragpt/service/CodeAnalysis.java](src/main/java/ghidragpt/service/CodeAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionAnalysis.java](src/main/java/ghidragpt/service/FunctionAnalysis.java)
- [src/main/java/ghidragpt/service/FunctionRewrite.java](src/main/java/ghidragpt/service/FunctionRewrite.java)
- [src/main/java/ghidragpt/service/VariableAnalysis.java](src/main/java/ghidragpt/service/VariableAnalysis.java)

</details>



The **Analysis Service Layer** is the core orchestration engine of GhidraGPT. It bridges the gap between Ghidra's static analysis data (Decompiler output, Symbol Tables, and Data Types) and Large Language Models (LLMs). This layer is responsible for extracting context from the binary, managing the lifecycle of decompiler interfaces, and executing specialized workflows for code enhancement, vulnerability detection, and explanation.

### Architecture Overview

The service layer is structured with `CodeAnalysis` as the central entry point. It delegates complex, stateful operations—specifically those involving database mutations—to the `FunctionRewrite` service. Supporting these services are domain models that categorize Ghidra entities to optimize LLM prompting.

#### Service Coordination Diagram
This diagram illustrates how the `CodeAnalysis` coordinator interacts with Ghidra's `DecompInterface` and the specialized `FunctionRewrite` sub-service.

```mermaid
graph TD
    subgraph "Ghidra Core"
        G_PROG["Program / DB"]
        G_DECOMP["DecompInterface"]
    end

    subgraph "Analysis Service Layer"
        CA["CodeAnalysis (Coordinator)"]
        FR["FunctionRewrite (Sub-service)"]
        FA["FunctionAnalysis (Domain Model)"]
        VA["VariableAnalysis (Domain Model)"]
    end

    subgraph "LLM Communication"
        API["APIClient"]
    end

    CA -->|Initializes| G_DECOMP
    CA -->|Delegates| FR
    FR -->|Populates| FA
    FA -->|Contains| VA
    FR -->|Requests Suggestions| API
    FR -->|Applies Mutations| G_PROG
    CA -->|Queries| G_DECOMP
```
**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java:23-35](), [src/main/java/ghidragpt/service/FunctionRewrite.java:56-76]()

---

### Core Components

#### [CodeAnalysis: Orchestration & Workflows](#3.1)
The `CodeAnalysis` class serves as the primary API for the UI layer. It manages the `DecompInterface` lifecycle [src/main/java/ghidragpt/service/CodeAnalysis.java:37-46]() and dispatches high-level requests to the appropriate internal logic.
*   **Workflow Dispatch:** It handles `rewriteFunction`, `detectVulnerabilities`, and `explainFunction` [src/main/java/ghidragpt/service/CodeAnalysis.java:51-180]().
*   **UI Feedback:** It coordinates with the `Console` to provide real-time streaming updates to the user during long-running LLM requests [src/main/java/ghidragpt/service/CodeAnalysis.java:108-143]().

For details, see [CodeAnalysis: Orchestration & Workflows](#3.1).

#### [FunctionRewrite: Automated Code Enhancement](#3.2)
`FunctionRewrite` is a specialized service focused on "Human-in-the-loop" reverse engineering automation. Unlike simple explanation, this service modifies the Ghidra database based on LLM suggestions.
*   **Data Extraction:** It uses `HighFunction` and `HighSymbol` data from the decompiler to build a rich context for the LLM [src/main/java/ghidragpt/service/FunctionRewrite.java:102-110]().
*   **Transactional Updates:** It applies changes to function names, variable names, and data types using `GhidraFunctionModifier` and `HighFunctionDBUtil` [src/main/java/ghidragpt/service/FunctionRewrite.java:28-36]().

For details, see [FunctionRewrite: Automated Code Enhancement](#3.2).

#### [FunctionAnalysis & VariableAnalysis: Domain Models](#3.3)
These classes provide a semantic abstraction of Ghidra's low-level types, allowing the plugin to make "smart" decisions about what needs analysis.
*   **Heuristics:** `FunctionAnalysis` determines `FunctionComplexity` (SIMPLE to VERY_COMPLEX) based on instruction and parameter counts [src/main/java/ghidragpt/service/FunctionAnalysis.java:64-77]().
*   **Categorization:** `VariableAnalysis` identifies "temporary" or "stack" variables (e.g., `uVar1`, `local_10`) using regex patterns to prioritize them for renaming [src/main/java/ghidragpt/service/VariableAnalysis.java:25-43]().

For details, see [FunctionAnalysis & VariableAnalysis: Domain Models](#3.3).

---

### Mapping Code Entities to Analysis Space

The following diagram shows how Ghidra's internal objects are transformed into the domain models used by the service layer to generate prompts.

```mermaid
classDiagram
    class "ghidra.program.model.listing.Function" {
        +getName()
        +getParameters()
        +getReturnType()
    }
    class "ghidragpt.service.FunctionAnalysis" {
        +FunctionComplexity complexity
        +List~VariableAnalysis~ variables
        +needsAnalysis() bool
    }
    class "ghidragpt.service.VariableAnalysis" {
        +VariableCategory category
        +needsTypeAnalysis() bool
    }
    class "ghidra.program.model.listing.Parameter" {
        +getDataType()
        +getName()
    }

    "ghidra.program.model.listing.Function" ..> "ghidragpt.service.FunctionAnalysis" : "Analyzed by"
    "ghidra.program.model.listing.Parameter" ..> "ghidragpt.service.VariableAnalysis" : "Categorized as"
    "ghidragpt.service.FunctionAnalysis" *-- "ghidragpt.service.VariableAnalysis" : "Contains"
```
**Sources:** [src/main/java/ghidragpt/service/FunctionAnalysis.java:24-31](), [src/main/java/ghidragpt/service/VariableAnalysis.java:18-23]()

### Service Layer Responsibilities

| Service | Primary Responsibility | Key Method |
| :--- | :--- | :--- |
| `CodeAnalysis` | Orchestration & Decompiler Management | `rewriteFunction()` [src/main/java/ghidragpt/service/CodeAnalysis.java:51]() |
| `FunctionRewrite` | DB Mutation & JSON Response Handling | `rewriteFunction()` [src/main/java/ghidragpt/service/FunctionRewrite.java:81]() |
| `FunctionAnalysis` | Complexity Heuristics & Logic Gating | `determineComplexity()` [src/main/java/ghidragpt/service/FunctionAnalysis.java:64]() |
| `VariableAnalysis` | Variable Pattern Matching & Categorization | `categorizeVariable()` [src/main/java/ghidragpt/service/VariableAnalysis.java:25]() |

**Sources:** [src/main/java/ghidragpt/service/CodeAnalysis.java](), [src/main/java/ghidragpt/service/FunctionRewrite.java](), [src/main/java/ghidragpt/service/FunctionAnalysis.java](), [src/main/java/ghidragpt/service/VariableAnalysis.java]()

---

