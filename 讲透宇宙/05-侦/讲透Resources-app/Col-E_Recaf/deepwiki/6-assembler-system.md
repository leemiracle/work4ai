<!-- source: DeepWiki mcp.deepwiki.com · repo Col-E/Recaf · page 6 Assembler System · fetched 2026-11-16 -->

# Assembler System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java](recaf-core/src/main/java/software/coley/recaf/info/member/FieldMember.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AndroidAssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/AssemblerPipelineManager.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipeline.java)
- [recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java](recaf-core/src/main/java/software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java](recaf-ui/src/main/java/software/coley/recaf/ui/control/BoundLabel.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AssemblerToolTabs.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/AstUsages.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/LabelData.java)
- [recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java](recaf-ui/src/main/java/software/coley/recaf/ui/pane/editing/assembler/VariableData.java)

</details>



## Overview

The Assembler System in Recaf provides the core functionality for converting between textual assembly code and bytecode. It enables users to inspect, modify, and create class files through a text-based representation of the bytecode using the JASM language. The system supports both JVM and Android bytecode formats.

This system sits between the user interface and the bytecode manipulation core, allowing for more intuitive editing than direct bytecode modification. For information about the bytecode manipulation core, see [Bytecode Manipulation](#5).

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204]()

## Architecture

The Assembler System is built around a pipeline architecture that processes textual assembly code through multiple stages to produce executable bytecode, and vice versa.

```mermaid
flowchart TB
    subgraph "Input/Output"
        textInput["Assembly Text Input"]
        bytecodeOutput["Bytecode Output"]
        bytecodeInput["Bytecode Input"]
        textOutput["Assembly Text Output"]
    end

    subgraph "Pipeline Stages"
        tokenize["tokenize()"]
        roughParse["roughParse()"]
        concreteParse["concreteParse()"]
        assemble["assemble()"]
        disassemble["disassemble()"]
    end

    textInput --> tokenize
    tokenize --> roughParse
    roughParse --> concreteParse
    concreteParse --> assemble
    assemble --> bytecodeOutput
    
    bytecodeInput --> disassemble
    disassemble --> textOutput
    
    style assemble stroke-width:2px
    style disassemble stroke-width:2px
```

**Diagram: Assembler Pipeline Flow**

The pipeline consists of the following stages defined in the `AssemblerPipeline` interface:

1.  **Tokenization**: Converts input text into `Token` objects using a `Tokenizer` [software/coley/recaf/services/assembler/AssemblerPipeline.java:45-47]().
2.  **Rough Parsing**: Initial parsing of tokens into `ASTElement` declarations using a `DeclarationParser` [software/coley/recaf/services/assembler/AssemblerPipeline.java:66-68]().
3.  **Concrete Parsing**: Finalizes the AST construction, processing the contents of declarations [software/coley/recaf/services/assembler/AssemblerPipeline.java:80-80]().
4.  **Assembly**: Converts the complete AST into bytecode representation [software/coley/recaf/services/assembler/AssemblerPipeline.java:114-114]().
5.  **Disassembly**: Converts bytecode back into textual assembly using a `ClassPrinter` [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:108-110]().

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204](), [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:33-199]()

## Pipeline Components

The Assembler System uses a hierarchical structure of interfaces and implementations to provide its functionality. The `AssemblerPipelineManager` is responsible for selecting the correct pipeline based on the `PathNode` context [software/coley/recaf/services/assembler/AssemblerPipelineManager.java:65-78]().

```mermaid
classDiagram
    class AssemblerPipeline {
        <<interface>>
        +tokenize(input, source)
        +roughParse(tokens)
        +concreteParse(elements)
        +assemble(elements, path)
        +disassemble(path)
    }
    
    class AbstractAssemblerPipeline {
        <<abstract>>
        #pipelineConfig
        #generalConfig
        #context
        +compile(elements, path)
        #classPrinter(path)
    }
    
    class JvmAssemblerPipeline {
        -processor ASTProcessor
        -inheritanceGraph InheritanceGraph
        -workspace Workspace
        +concreteParse(elements)
        #getCompiler() JvmCompiler
    }
    
    class AndroidAssemblerPipeline {
        -processor ASTProcessor
    }
    
    class AssemblerPipelineManager {
        -workspaceManager WorkspaceManager
        -graphService InheritanceGraphService
        +getPipeline(path)
        +newJvmAssemblerPipeline(workspace)
        +newAndroidAssemblerPipeline(workspace)
    }
    
    AssemblerPipeline <|-- AbstractAssemblerPipeline
    AbstractAssemblerPipeline <|-- JvmAssemblerPipeline
    AbstractAssemblerPipeline <|-- AndroidAssemblerPipeline
    AssemblerPipelineManager --> JvmAssemblerPipeline : creates
    AssemblerPipelineManager --> AndroidAssemblerPipeline : creates
```

**Diagram: Assembler Pipeline Class Structure**

Sources: [software/coley/recaf/services/assembler/AssemblerPipeline.java:34-204](), [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:33-199](), [software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:37-109](), [software/coley/recaf/services/assembler/AssemblerPipelineManager.java:29-108]()

### JVM Assembler Pipeline

The `JvmAssemblerPipeline` implementation leverages `JvmCompiler` and `JvmClassPrinter` from the JASM library. It integrates with Recaf's `InheritanceGraph` to provide an `InheritanceChecker` for stack map frame generation during assembly [software/coley/recaf/services/assembler/AbstractAssemblerPipeline.java:84-96](). It also supports value analysis through `ValuedJvmAnalysisEngine` [software/coley/recaf/services/assembler/JvmAssemblerPipeline.java:71-77]().

For details, see [Assembler Pipeline](#6.1).

## UI Components

The primary entry point for the assembler UI is the `AssemblerPane`. It contains an `Editor` configured with JASM syntax highlighting, problem tracking for compiler errors, and tab completion [software/coley/recaf/ui/pane/editing/assembler/AssemblerPane.java:111-123]().

The `AssemblerToolTabs` component manages supplementary panes such as:
*   **Stack Analysis**: `JvmStackAnalysisPane` for visualizing the operand stack.
*   **Variables**: `JvmVariablesPane` for tracking local variable states.
*   **Playground**: `JvmExpressionCompilerPane` for compiling Java expressions into bytecode.

```mermaid
flowchart LR
    subgraph "AssemblerPane"
        Editor["Editor (JASM)"]
        ToolTabs["AssemblerToolTabs"]
    end
    
    subgraph "Supplementary Panes"
        Stack["JvmStackAnalysisPane"]
        Vars["JvmVariablesPane"]
        Expr["JvmExpressionCompilerPane"]
        CFG["ControlFlowLines"]
    end
    
    ToolTabs --> Stack
    ToolTabs --> Vars
    ToolTabs --> Expr
    ToolTabs --> CFG
    Editor -- "notifies AST updates" --> ToolTabs
```

**Diagram: Assembler UI Architecture**

For details, see [Assembler UI](#6.2).

## Configuration System

The Assembler System uses a hierarchical configuration structure managed by CDI:

| Configuration | Description | Default |
|---------------|-------------|---------|
| `valueAnalysis` | Use detailed frame models with values for primitives and strings [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:18]() | `true` |
| `simulateJvmCalls` | Enhance analysis with field/method value lookup [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:19]() | `true` |
| `disassemblyIndent` | String used for code indentation [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:21]() | `"    "` |
| `disassemblyAstParseDelay` | Delay in ms between text changes and re-parsing [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:22]() | `100` |

Sources: [software/coley/recaf/services/assembler/AssemblerPipelineGeneralConfig.java:20-57](), [software/coley/recaf/services/assembler/JvmAssemblerPipelineConfig.java:17-47]()

## Summary

The Assembler System provides a robust interface for bytecode manipulation via the JASM language. It bridges the gap between raw class data and human-readable text through a multi-stage pipeline and a rich set of UI analysis tools.

- [Assembler Pipeline](#6.1) — Detail how the assembler pipeline processes and generates bytecode.
- [Assembler UI](#6.2) — Explain the user interface components for bytecode assembly.
- [Tab Completion and Assistance](#6.3) — Describe how code completion and assistance works in the assembler.

---

