<!-- source: DeepWiki mcp.deepwiki.com · repo fkie-cad/dewolf · page 1 dewolf Decompiler — Project Overview · fetched 2026-11-16 -->

# dewolf Decompiler — Project Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [decompiler/backend/codegenerator.py](decompiler/backend/codegenerator.py)
- [decompiler/frontend/binaryninja/frontend.py](decompiler/frontend/binaryninja/frontend.py)
- [decompiler/pipeline/pipeline.py](decompiler/pipeline/pipeline.py)
- [decompiler/task.py](decompiler/task.py)
- [plugin.json](plugin.json)
- [update_for_release.py](update_for_release.py)

</details>



dewolf is a research decompiler developed through a collaboration between Fraunhofer FKIE and DSO National Laboratories [README.md:10-12](). It is designed to transform binary executables into a structured, readable C-like representation. While it functions as a standalone tool, it is primarily integrated as a plugin for **Binary Ninja**, leveraging its Medium-Level Intermediate Language (MLIL) as the foundation for decompilation [README.md:14-15]().

## Research Foundations
The core restructuring logic of dewolf is based on the **DREAM/DREAM++** research [README.md:12-13](). This approach focuses on pattern-independent control flow restructuring, allowing the decompiler to recover high-level control structures (like loops and complex conditionals) from arbitrary graphs without relying solely on rigid pattern matching.

## System Architecture

The dewolf architecture is centered around the `DecompilerTask` [decompiler/task.py:18-30](), which acts as a container for a single function's lifecycle: from its initial lifting via a frontend to its final C code emission.

### High-Level Component Interaction
The following diagram illustrates how the major system components bridge the gap between Binary Ninja's MLIL and the final C output.

**Diagram: Dataflow from Binary Ninja to C Code**
```mermaid
graph TD
    subgraph "Binary Ninja Space"
        BN_MLIL["MLIL SSA Form"]
        BN_Types["BN Type System"]
    end

    subgraph "dewolf Frontend [decompiler/frontend/]"
        Frontend["BinaryninjaFrontend"]
        Lifter["BinaryninjaLifter"]
        Parser["BinaryninjaParser"]
    end

    subgraph "dewolf Core [decompiler/pipeline/]"
        Task["DecompilerTask"]
        Pipeline["DecompilerPipeline"]
        CFG["ControlFlowGraph"]
        AST["AbstractSyntaxTree"]
    end

    subgraph "dewolf Backend [decompiler/backend/]"
        CodeGen["CodeGenerator"]
        CExprGen["CExpressionGenerator"]
        Visitor["CodeVisitor"]
    end

    BN_MLIL --> Parser
    BN_Types --> Lifter
    Parser --> CFG
    Lifter --> Task
    CFG --> Pipeline
    Pipeline --> AST
    AST --> Visitor
    Visitor --> CodeGen
    CodeGen --> OUT["C Source Code"]

    style Task stroke-dasharray: 5 5
```
Sources: [decompiler/frontend/binaryninja/frontend.py:21-83](), [decompiler/pipeline/pipeline.py:47-73](), [decompiler/backend/codegenerator.py:14-38]()

## Integration with Binary Ninja
dewolf is implemented as a Binary Ninja UI and Helper plugin [plugin.json:3-4](). It registers a custom dock widget (`DewolfWidget`) that allows users to view decompiled code side-by-side with the Binary Ninja linear or graph views [plugin.json:7]().

- **Frontend:** The `BinaryninjaFrontend` class manages the interaction with the Binary Ninja API, handling function resolution by name or address [decompiler/frontend/binaryninja/frontend.py:141-166]().
- **GUI:** The plugin provides asynchronous decompilation using a worker model to keep the UI responsive.
- **Configuration:** Settings can be managed directly within Binary Ninja via **Edit > Preferences > Settings** [README.md:105-107]().

For more details, see [Binary Ninja GUI Plugin and Widget](#1.2).

## The Decompilation Pipeline
The `DecompilerPipeline` coordinates the transformation of code through several distinct phases [decompiler/pipeline/pipeline.py:47-53]().

| Phase | Description | Key Stages |
| :--- | :--- | :--- |
| **Preprocessing** | Cleans up compiler-specific idioms and stack protections. | `RemoveStackCanary`, `CompilerIdiomHandling` [decompiler/pipeline/pipeline.py:31-42]() |
| **CFG Optimization** | Simplifies the graph and propagates expressions. | `ExpressionPropagation`, `DeadCodeElimination` [decompiler/pipeline/default.py]() |
| **Restructuring** | Converts the CFG into a structured AST. | `OutOfSsaTranslation`, `PatternIndependentRestructuring` [decompiler/pipeline/pipeline.py:44-45]() |
| **AST Refinement** | Polishes the AST for readability. | `ReadabilityBasedRefinement`, `VariableNameGeneration` [decompiler/pipeline/default.py]() |

**Diagram: Pipeline Stage Execution**
```mermaid
graph LR
    subgraph "Pipeline Execution [decompiler/pipeline/pipeline.py]"
        Start["run(DecompilerTask)"] --> Pre["PREPROCESSING_STAGES"]
        Pre --> CFG["CFG_STAGES (Optimization)"]
        CFG --> SSA["OutOfSsaTranslation"]
        SSA --> Restruct["PatternIndependentRestructuring"]
        Restruct --> AST["AST_STAGES (Refinement)"]
        AST --> End["generate_function()"]
    end

    subgraph "Task State [decompiler/task.py]"
        T_CFG["task.cfg"]
        T_AST["task.ast"]
    end

    Pre -.-> T_CFG
    CFG -.-> T_CFG
    Restruct -.-> T_AST
    AST -.-> T_AST
```
Sources: [decompiler/pipeline/pipeline.py:88-118](), [decompiler/task.py:18-30]()

## Subsystem Map

- **`decompiler.frontend`**: Ingests MLIL from Binary Ninja and builds the initial internal `ControlFlowGraph`.
- **`decompiler.structures`**: Defines the internal Pseudo IR, including `DataflowObject`, `Expression`, and the `Type` system.
- **`decompiler.pipeline`**: The engine that executes `PipelineStage` instances to transform the `DecompilerTask`.
- **`decompiler.backend`**: Translates the refined `AbstractSyntaxTree` into formatted C code using `CodeVisitor` and `CExpressionGenerator`.
- **`decompiler.util`**: Contains the `Options` system, serialization, and visualization tools.

## Child Pages
For deeper technical exploration, please refer to the following child pages:
- [Getting Started: Installation, Configuration, and Usage](#1.1) — Requirements, setup, and CLI/GUI usage instructions.
- [Binary Ninja GUI Plugin and Widget](#1.2) — Details on the UI implementation and asynchronous interaction model.

---
**Sources:**
- [README.md:1-131]()
- [plugin.json:1-32]()
- [decompiler/task.py:1-64]()
- [decompiler/pipeline/pipeline.py:1-159]()
- [decompiler/frontend/binaryninja/frontend.py:1-180]()
- [decompiler/backend/codegenerator.py:1-63]()

---

