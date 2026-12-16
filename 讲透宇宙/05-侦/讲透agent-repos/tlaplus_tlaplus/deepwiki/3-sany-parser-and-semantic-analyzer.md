<!-- source: DeepWiki mcp.deepwiki.com · repo tlaplus/tlaplus · page 3 SANY: Parser and Semantic Analyzer · fetched 2026-11-19 -->

# SANY: Parser and Semantic Analyzer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANYExitException.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanyExitCode.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java)
- [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java](tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java](tlatools/org.lamport.tlatools/test/tla2sany/drivers/IllegalOperatorTest.java)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning2Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarning3Test.tla)
- [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla](tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsWarningTest.tla)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest16.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest2.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test210.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test212.java)
- [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java](tlatools/org.lamport.tlatools/test/tlc2/tool/suite/Test213.java)
- [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java](toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java)

</details>



## Purpose and Scope

SANY (Semantic ANalYzer) is the TLA+ front-end responsible for parsing `.tla` source files, constructing the semantic graph that models the specification, and performing level checking to ensure the specification's correctness according to TLA+ rules. It operates as the initial stage before model checking or other analysis, taking raw text and transforming it into a richly structured semantic representation suitable for subsequent tools such as the TLC model checker or the TLA+ Toolbox IDE.

SANY's processing is divided into three major phases:

1. Parsing the concrete syntax into a syntax tree.
2. Semantic analysis which resolves identifiers, types, scopes, and builds the semantic graph.
3. Level checking that verifies consistent usage of operators in temporal contexts.

This page provides a high-level overview of the SANY architecture and its principal components. Detailed explanations of parsing internals, semantic analysis structure, and error handling are provided in the child pages:
- [Parser Architecture](#3.1)
- [Semantic Analysis and Code Generation](#3.2)
- [Error Handling and Reporting](#3.3)

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:37-42](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:39-51]()

---

## Architecture Overview

SANY functions as a coordinated multi-phase pipeline orchestrated by the main driver class `SANY`. It transforms input `.tla` files through successive stages:

```mermaid
graph LR
    Input["Input: .tla Files"]
    FrontEndParse["SANY.frontEndParse()"]
    FrontEndSemanticAnalysis["SANY.frontEndSemanticAnalysis()"]
    FrontEndLinting["SANY.frontEndLinting()"]

    TLAplusParser["TLAplusParser (JavaCC)"]
    Generator["Generator (Semantic Analyzer)"]
    Linter["Linter"]

    ParseTree["SyntaxTreeNode Tree"]
    ModuleNode["ModuleNode Semantic Graph"]
    ExternalModuleTable["ExternalModuleTable"]

    Input --> FrontEndParse
    FrontEndParse --> TLAplusParser
    TLAplusParser --> ParseTree

    ParseTree --> FrontEndSemanticAnalysis
    FrontEndSemanticAnalysis --> Generator
    Generator --> ModuleNode
    ModuleNode --> ExternalModuleTable

    ExternalModuleTable --> FrontEndLinting
    FrontEndLinting --> Linter

    Errors["Errors Object"]
    TLAplusParser -.->|"ParseException"| Errors
    Generator -.->|"AbortException"| Errors
    Linter -.-> Errors
```

- The input `.tla` files are first parsed into syntax trees by `TLAplusParser`.
- The `Generator` performs semantic analysis over these trees, creating a semantic graph, rooted in `ModuleNode` objects representing modules.
- The `ExternalModuleTable` manages references across modules during semantic analysis.
- Finally, the `Linter` optionally inspects the semantic graph to produce style warnings.
- Errors and warnings accumulate into `Errors` objects linked to the specification.

This pipeline ensures that specifications are thoroughly analyzed and validated before any downstream processing by TLC or the Toolbox.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:142-195](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:52-82]()

---

## Main Components

### SANY Driver Class

The `SANY` class ([SANY.java](tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java)) is the principal orchestrator of the parsing and semantic analysis process. It exposes several methods for running the pipeline on a TLA+ specification, supporting both legacy and modern usage through flexible settings.

| Method                           | Role                                                     |
|---------------------------------|----------------------------------------------------------|
| `parse(SpecObj, String, SanyOutput, SanySettings)` | Primary entry accepting a specification object, root filename, output sink, and settings object to control phases and behavior. |
| `frontEndInitialize()`           | Resets global parsing and semantic state before a new run. |
| `frontEndParse(SpecObj, SanyOutput, boolean)` | Performs syntax parsing for the root module and all dependencies, producing parse trees. |
| `frontEndSemanticAnalysis(SpecObj, SanyOutput, boolean)` | Runs semantic analysis and level checking, building the semantic graph. |
| `frontEndLinting(SpecObj, SanyOutput)` | Optionally performs linting on the semantic graph. |
| `SANYmain(String[])`             | Legacy command-line entry point for SANY (deprecated in favor of `parse`). |

Settings controlling which phases run, and other behaviors like error severity, are encapsulated in the immutable `SanySettings` class.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:115-175](), [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:30-90]()

---

### SpecObj: Specification State Container

The `SpecObj` class manages global state during parsing and semantic analysis. It holds collections of parsed modules, semantic graphs, error objects, and module dependencies accumulated while processing the entire specification.

```mermaid
graph TB
    SpecObj["SpecObj"]
    ParseUnitContext["parseUnitContext<br/>Hashtable<ModuleName, ParseUnit>"]
    SemanticVector["semanticAnalysisVector<br/>Vector<ModuleNode>"]
    ExternalModuleTable["externalModuleTable<br/>ExternalModuleTable"]
    ParseErrors["parseErrors: Errors"]
    SemanticErrors["semanticErrors: Errors"]

    SpecObj --> ParseUnitContext
    SpecObj --> SemanticVector
    SpecObj --> ExternalModuleTable
    SpecObj --> ParseErrors
    SpecObj --> SemanticErrors
```

- `parseUnitContext` holds syntax trees (`ParseUnit`) keyed by module name.
- `semanticAnalysisVector` collects the `ModuleNode` semantic graphs.
- `externalModuleTable` manages external module references.
- `parseErrors` and `semanticErrors` accumulate reported problems from parsing and semantic phases.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/SpecObj.java:1-50](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:144-181]()

---

### ParseUnit: Per-Module Parsing Unit

Each module `.tla` file is represented by a `ParseUnit`, which contains the root of the syntax tree for the module.

- It encapsulates the `SyntaxTreeNode` tree generated by the parser.
- Acts as a handle to the syntactic form of the module for subsequent semantic processing.

This decouples the parsing phase from semantic analysis and allows incremental or modular processing.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/modanalyzer/ParseUnit.java:1-100](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:29-30]()

---

## Processing Phases

### Phase 1: Parsing (`frontEndParse`)

Parsing is performed by the `TLAplusParser` class, which is generated using JavaCC. It constructs a concrete syntax tree:

- Raw `.tla` source text is parsed into a tree of `SyntaxTreeNode` objects.
- This phase enforces grammar correctness but does not resolve names or types.
- Syntax errors during parsing throw `ParseException`.

This phase results in `ParseUnit` instances stored in the `SpecObj`.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:153-160](), [tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:157]()

---

### Phase 2: Semantic Analysis (`frontEndSemanticAnalysis`)

Semantic analysis is handled by the `Generator` class, which converts syntax trees into detailed semantic graphs:

```mermaid
graph TB
    Generator["Generator.generate()"]
    SymbolTable["SymbolTable<br/>(Scope Management)"]
    Context["Context<br/>(Identifier Resolution)"]
    ModuleNode["ModuleNode<br/>(Semantic Graph Root)"]

    Generator --> SymbolTable
    SymbolTable --> Context
    Generator --> ModuleNode

    OpDefNode["OpDefNode"]
    OpApplNode["OpApplNode"]
    ModuleNode --> OpDefNode
    ModuleNode --> OpApplNode
```

- `Generator` visits parse trees and fills symbol tables representing nested scopes.
- Constructs semantic nodes like `ModuleNode` (modules), `OpDefNode` (operator definitions), and `OpApplNode` (operator applications).
- Cross-module references are managed via `ExternalModuleTable`.
- This phase raises errors if definitions are inconsistent or unresolved.

Upon completion, the semantic graph is a navigable representation of the entire TLA+ specification suitable for analysis and tooling.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:58-82](), [tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java:41-80]()

---

### Phase 3: Level Checking

Level checking is integrated into semantic analysis or performed immediately after, ensuring temporal correctness of expressions:

- Checks that constant expressions do not erroneously include variables or primed variables.
- Validates that action-level and temporal-level operators follow TLA+ temporal semantics.
- Ensures constructs like state components, variables, and temporal operators appear only at valid levels.

This verification step is essential for correct TLA+ specifications, preventing subtle semantic errors.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:53-59](), [tlatools/org.lamport.tlatools/test/tla2sany/semantic/corpus/RecordsTest.tla:6-11]()

---

## Error Handling Overview

SANY reports errors and warnings through the `Errors` class, distinguishing between parsing and semantic problems:

| Error Type | Reporter Component | Example Test Case                             | Description                          |
|------------|--------------------|----------------------------------------------|------------------------------------|
| Syntax     | `TLAplusParser`    | `ETest5`                                     | Grammar violations, unknown tokens |
| Semantic   | `Generator`        | `ETest1`                                     | Type errors, unknown or misused identifiers |
| Level      | `ModuleNode`       | `Test213`                                    | Temporal level violations           |

All errors accumulate in the `Errors` instance within `SpecObj`, alongside rich metadata to support tooling diagnostics.

Sources: [tlatools/org.lamport.tlatools/src/tla2sany/semantic/Errors.java:1-50](), [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest5.java:42-47](), [tlatools/org.lamport.tlatools/test/tlc2/tool/suite/ETest1.java:39-44]()

---

## Tool Integration

### SANY in External Tools

SANY is invoked by several TLA+ ecosystem components, notably the Toolbox IDE and TLC model checker. The following diagram relates SANY to its clients:

```mermaid
graph TB
    SANY["tla2sany.drivers.SANY.parse()"]

    ModuleParserLauncher["Toolbox ModuleParserLauncher"]
    SpecProcessor["TLC SpecProcessor"]

    IMarker["Eclipse IMarker System"]

    ModuleParserLauncher -->|Calls| SANY
    SpecProcessor -->|Calls| SANY

    ModuleParserLauncher -->|Maps Errors to Markers| IMarker
```

- The Toolbox uses `ModuleParserLauncher` to parse and semantically analyze modules through SANY, converting errors into Eclipse problem markers.
- TLC uses SANY to build semantic graphs before performing model checking.
- Both consumers rely on accurate error reporting and semantic graph construction from SANY.

Sources: [toolbox/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:124-163](), [tlatools/org.lamport.tla.tools/src/tla2sany/drivers/SANY.java:318-332]()

---

# References for detailed topics

- For a comprehensive explanation of the parsing internals, including the JavaCC-generated `TLAplusParser` and the parse tree structure `SyntaxTreeNode`, see the child page: [Parser Architecture](#3.1).
- To understand the semantic graph construction process, the role of `Generator`, symbol tables, and `ModuleNode`, consult: [Semantic Analysis and Code Generation](#3.2).
- For in-depth coverage of error message handling, standardized error codes, and exception mechanisms in SANY, please refer to: [Error Handling and Reporting](#3.3).

---

# Summary

SANY is an essential foundational component of the TLA+ toolchain, bridging raw TLA+ source text to a fully annotated semantic graph necessary for model checking, proof management, and IDE features. Its clear separation of parsing, semantic analysis, and error reporting phases enables modular development and integration with other tools in the TLA+ environment.

---

Sources:  
[tlatools/org.lamport.tlatools/src/tla2sany/drivers/SANY.java:37-195](),  
[tlatools/org.lamport.tlatools/src/tla2sany/semantic/Generator.java:39-82](),  
[tlatools/org.lamport.tlatools/src/tla2sany/semantic/ModuleNode.java:41-80](),  
[tlatools/org.lamport.tlatools/src/tla2sany/drivers/SanySettings.java:30-90](),  
[tlatools/org.lamport.tla.toolbox/src/org/lamport/tla/toolbox/spec/parser/ModuleParserLauncher.java:124-163]()

---

