<!-- source: DeepWiki mcp.deepwiki.com · repo rescript-lang/rescript · page 4 Static Analysis and Tooling · fetched 2026-11-17 -->

# Static Analysis and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md](analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md)
- [analysis/reanalyze/src/Arnold.ml](analysis/reanalyze/src/Arnold.ml)
- [analysis/reanalyze/src/CollectAnnotations.ml](analysis/reanalyze/src/CollectAnnotations.ml)
- [analysis/reanalyze/src/CollectAnnotations.mli](analysis/reanalyze/src/CollectAnnotations.mli)
- [analysis/reanalyze/src/CrossFileItems.ml](analysis/reanalyze/src/CrossFileItems.ml)
- [analysis/reanalyze/src/CrossFileItems.mli](analysis/reanalyze/src/CrossFileItems.mli)
- [analysis/reanalyze/src/DceConfig.ml](analysis/reanalyze/src/DceConfig.ml)
- [analysis/reanalyze/src/DceFileProcessing.ml](analysis/reanalyze/src/DceFileProcessing.ml)
- [analysis/reanalyze/src/DceFileProcessing.mli](analysis/reanalyze/src/DceFileProcessing.mli)
- [analysis/reanalyze/src/DeadCode.ml](analysis/reanalyze/src/DeadCode.ml)
- [analysis/reanalyze/src/DeadCommon.ml](analysis/reanalyze/src/DeadCommon.ml)
- [analysis/reanalyze/src/DeadException.ml](analysis/reanalyze/src/DeadException.ml)
- [analysis/reanalyze/src/DeadModules.ml](analysis/reanalyze/src/DeadModules.ml)
- [analysis/reanalyze/src/DeadOptionalArgs.ml](analysis/reanalyze/src/DeadOptionalArgs.ml)
- [analysis/reanalyze/src/DeadType.ml](analysis/reanalyze/src/DeadType.ml)
- [analysis/reanalyze/src/DeadValue.ml](analysis/reanalyze/src/DeadValue.ml)
- [analysis/reanalyze/src/Declarations.ml](analysis/reanalyze/src/Declarations.ml)
- [analysis/reanalyze/src/Declarations.mli](analysis/reanalyze/src/Declarations.mli)
- [analysis/reanalyze/src/Exception.ml](analysis/reanalyze/src/Exception.ml)
- [analysis/reanalyze/src/Log_.ml](analysis/reanalyze/src/Log_.ml)
- [analysis/reanalyze/src/Reanalyze.ml](analysis/reanalyze/src/Reanalyze.ml)
- [compiler/common/bs_version.ml](compiler/common/bs_version.ml)
- [package.json](package.json)
- [packages/@rescript/darwin-arm64/package.json](packages/@rescript/darwin-arm64/package.json)
- [packages/@rescript/darwin-x64/package.json](packages/@rescript/darwin-x64/package.json)
- [packages/@rescript/linux-arm64/package.json](packages/@rescript/linux-arm64/package.json)
- [packages/@rescript/linux-x64/package.json](packages/@rescript/linux-x64/package.json)
- [packages/@rescript/win32-x64/package.json](packages/@rescript/win32-x64/package.json)
- [rewatch/Cargo.lock](rewatch/Cargo.lock)
- [rewatch/Cargo.toml](rewatch/Cargo.toml)
- [tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt](tests/analysis_tests/tests-reanalyze/deadcode/expected/deadcode.txt)
- [yarn.config.cjs](yarn.config.cjs)

</details>



This document describes the static analysis tools and editor integration features provided by the ReScript compiler toolchain. These tools analyze compiled ReScript code to detect issues, generate type definitions, and provide IDE features.

For information about the build process that produces the `.cmt` files these tools consume, see [Build Systems](#2.2). For configuration options, see [Configuration Options Reference](#5.2).

## Tooling Ecosystem Architecture

The ReScript toolchain provides three main categories of static analysis and tooling:

```mermaid
graph TB
    subgraph "Input"
        CMT[".cmt/.cmti files<br/>(Compiled Module Types)"]
        Config["rescript.json<br/>Configuration"]
    end
    
    subgraph "Reanalyze Static Analysis"
        DCE["Dead Code Elimination<br/>DeadCommon, DeadValue, DeadType"]
        Exception["Exception Analysis<br/>DeadException, Exception"]
        Termination["Termination Analysis<br/>Arnold"]
    end
    
    subgraph "Editor Integration"
        LSP["rescript-editor-analysis.exe<br/>LSP Server"]
        Hover["Hover Information"]
        Completion["Code Completion"]
        CodeActions["Code Actions"]
        Diagnostics["Real-time Diagnostics"]
    end
    
    subgraph "Code Generation"
        GenType["gentype<br/>TypeScript Definitions"]
        Formatter["rescript format<br/>Rust-based Formatter"]
    end
    
    CMT --> DCE
    CMT --> Exception
    CMT --> Termination
    CMT --> LSP
    CMT --> GenType
    
    Config --> DCE
    Config --> Exception
    Config --> Termination
    Config --> LSP
    
    LSP --> Hover
    LSP --> Completion
    LSP --> CodeActions
    LSP --> Diagnostics
    
    subgraph "Output"
        Issues["Analysis Issues<br/>Warnings & Errors"]
        TypeDefs["TypeScript .d.ts Files"]
        FormattedCode["Formatted ReScript Code"]
    end
    
    DCE --> Issues
    Exception --> Issues
    Termination --> Issues
    LSP --> Diagnostics
    GenType --> TypeDefs
    Formatter --> FormattedCode
```

**Diagram: Static Analysis and Tooling Architecture**

Sources: [CHANGELOG.md:36-37](), [package.json:46-49](), [packages/@rescript/linux-x64/package.json:32-40]()

## Reanalyze Static Analysis Tool

Reanalyze is a comprehensive static analysis tool that performs dead code elimination, exception analysis, and termination checking. It is invoked via the `rescript-tools` command:

```bash
rescript-tools reanalyze [options]
```

### Input and Processing Model

Reanalyze processes compiled `.cmt` and `.cmti` files produced by the ReScript compiler. These files contain the typed abstract syntax tree (AST) and module type information.

```mermaid
graph LR
    subgraph "Phase 1: Map"
        Files[".cmt/.cmti Files"]
        Process["DceFileProcessing.process_cmt_file<br/>Per-file AST Processing"]
        Builders["Mutable Builders<br/>FileAnnotations.builder<br/>Declarations.builder<br/>References.builder<br/>CrossFileItems.builder"]
        Files --> Process
        Process --> Builders
    end
    
    subgraph "Phase 2: Merge"
        MergeOp["Merge Operations<br/>FileAnnotations.merge_all<br/>Declarations.merge_all<br/>References.freeze_builder"]
        Immutable["Immutable Data Structures<br/>FileAnnotations.t<br/>Declarations.t<br/>References.t"]
        Builders --> MergeOp
        MergeOp --> Immutable
    end
    
    subgraph "Phase 3: Analysis"
        Solver["DeadCommon.solveDead<br/>Liveness Computation"]
        LivenessCheck["Liveness.compute_forward<br/>Forward Propagation"]
        Immutable --> Solver
        Solver --> LivenessCheck
    end
    
    subgraph "Phase 4: Report"
        Issues["Issue.t list<br/>Dead Code Warnings<br/>Exception Warnings"]
        LivenessCheck --> Issues
    end
```

**Diagram: Reanalyze Processing Pipeline**

Sources: [analysis/reanalyze/src/Reanalyze.ml:9-69](), [analysis/reanalyze/src/DceFileProcessing.ml:39-86](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:16-62]()

### Dead Code Elimination (DCE)

The DCE analysis identifies unused values, types, record labels, and variant cases. It uses a forward propagation liveness solver that marks declarations as live starting from entry points.

**Key Components:**

| Component | File | Purpose |
|-----------|------|---------|
| `DeadCommon` | [analysis/reanalyze/src/DeadCommon.ml]() | Core analysis utilities, liveness solver |
| `DeadValue` | [analysis/reanalyze/src/DeadValue.ml]() | Value binding and reference collection |
| `DeadType` | [analysis/reanalyze/src/DeadType.ml]() | Type declaration and reference analysis |
| `DeadOptionalArgs` | [analysis/reanalyze/src/DeadOptionalArgs.ml]() | Optional argument usage analysis |
| `Declarations` | [analysis/reanalyze/src/Declarations.ml]() | Declaration storage and merging |
| `References` | [analysis/reanalyze/src/References.ml]() | Reference graph construction |
| `Liveness` | [analysis/reanalyze/src/Liveness.ml]() | Forward liveness propagation |

**Entry Points:**

The liveness solver starts from these entry points:
- Module toplevel expressions (side effects)
- Exports (declarations annotated with `@genType`)
- Values/types annotated with `@live`
- Values/types matching configured `live-names` or `live-paths`

Sources: [analysis/reanalyze/src/DeadCommon.ml:245-371](), [analysis/reanalyze/src/CollectAnnotations.ml:8-37]()

**Configuration:**

DCE is configured via the `reanalyze` field in `rescript.json`:

```json
{
  "reanalyze": {
    "dce": {
      "transitive": true
    },
    "liveNames": ["keepThisAlive"],
    "livePaths": ["src/public"]
  }
}
```

Sources: [analysis/reanalyze/src/DceConfig.ml:1-33]()

### Exception Analysis

Exception analysis tracks which exceptions can be raised by functions and checks for:
- Uncaught exceptions
- Functions annotated with `@throws` that don't throw
- Functions annotated with `@doesNotThrow` that do throw

```mermaid
graph TB
    subgraph "Collection Phase"
        AST["Typedtree.structure<br/>AST Traversal"]
        Events["Exception Events<br/>Throws, Catches, Calls"]
        ValuesBuilder["values_builder<br/>Exception signatures per function"]
        
        AST --> Events
        Events --> ValuesBuilder
    end
    
    subgraph "Merge Phase"
        ValuesTable["values_table<br/>Merged exception signatures"]
        ValuesBuilder --> ValuesTable
    end
    
    subgraph "Analysis Phase"
        Combine["Event.combine<br/>Compute exceptions per expression"]
        Checks["Exception.runChecks<br/>Verify @throws/@doesNotThrow"]
        
        ValuesTable --> Combine
        Combine --> Checks
    end
    
    subgraph "Output"
        ExceptionIssues["Exception Analysis Issues<br/>Uncaught exceptions<br/>Annotation mismatches"]
        Checks --> ExceptionIssues
    end
```

**Diagram: Exception Analysis Flow**

**Exception Event Types:**

| Event | Description |
|-------|-------------|
| `Throws` | Explicit `raise` or `throw` expression |
| `Call` | Function call that may throw |
| `Catches` | Try-catch block handling exceptions |
| `DoesNotThrow` | Expression annotated with `@doesNotThrow` |

Sources: [analysis/reanalyze/src/Exception.ml:67-105](), [analysis/reanalyze/src/DeadException.ml:1-48]()

**Annotations:**

```rescript
// Function that throws
@throws(Not_found)
let findUser = id => ...

// Function that doesn't throw
@doesNotThrow
let safeOperation = () => ...
```

Sources: [CHANGELOG.md:186]()

### Termination Analysis

Termination analysis (code-named "Arnold") detects infinite loops by analyzing recursive function calls and ensuring each recursion makes progress toward a base case.

**Key Concepts:**

| Concept | Description |
|---------|-------------|
| `FunctionCall` | Representation of a function call with arguments |
| `FunctionArgs` | Substitutions for function arguments |
| `CallGraph` | Graph of function calls for cycle detection |
| `Hygiene` | Check that recursive calls use smaller arguments |

**Detection Algorithm:**

1. Build call graph from function calls
2. Find strongly connected components (SCCs) representing recursive groups
3. For each SCC, check hygiene: recursive calls must use structurally smaller arguments
4. Report infinite loops where hygiene check fails

Sources: [analysis/reanalyze/src/Arnold.ml:1-500]()

### Architecture: Pure Pipeline Design

Reanalyze uses a functional pipeline architecture to enable incremental and parallel analysis:

**Phase 1: Map (Per-File Processing)**

Each `.cmt` file is processed independently using local mutable builders:

```mermaid
graph LR
    CMT[".cmt File"]
    Process["DceFileProcessing.process_cmt_file"]
    Builders["file_data<br/>annotations: builder<br/>decls: builder<br/>refs: builder<br/>cross_file: builder<br/>file_deps: builder"]
    
    CMT --> Process
    Process --> Builders
```

Sources: [analysis/reanalyze/src/DceFileProcessing.ml:41-86]()

**Phase 2: Merge**

Builders from all files are combined into immutable data structures:

| Builder Type | Merge Function | Immutable Result |
|--------------|----------------|------------------|
| `FileAnnotations.builder` | `FileAnnotations.merge_all` | `FileAnnotations.t` |
| `Declarations.builder` | `Declarations.merge_all` | `Declarations.t` |
| `References.builder` | `References.freeze_builder` | `References.t` |
| `CrossFileItems.builder` | `CrossFileItems.merge_all` | `CrossFileItems.t` |
| `FileDeps.builder` | `FileDeps.merge_all` | `FileDeps.t` |

Sources: [analysis/reanalyze/src/Reanalyze.ml:248-341](), [analysis/reanalyze/DEADCODE_REFACTOR_PLAN.md:118-212]()

**Phase 3: Analysis**

The solver works on immutable data structures using forward propagation:

```mermaid
graph TB
    Immutable["Immutable Data<br/>Declarations.t<br/>References.t<br/>FileAnnotations.t"]
    
    Liveness["Liveness.compute_forward<br/>Forward Propagation<br/>Mark declarations live from roots"]
    
    Process["Process Declarations<br/>Check each decl against liveness<br/>Generate issues for dead decls"]
    
    OptArgs["Optional Args Analysis<br/>Check usage patterns<br/>Unused/always-supplied warnings"]
    
    Issues["AnalysisResult.t<br/>List of Issue.t"]
    
    Immutable --> Liveness
    Liveness --> Process
    Process --> OptArgs
    OptArgs --> Issues
```

**Diagram: Analysis Phase with Forward Liveness**

Sources: [analysis/reanalyze/src/DeadCommon.ml:245-371](), [analysis/reanalyze/src/Liveness.ml]()

**Phase 4: Report**

Issues are converted to warnings and output to the console or JSON:

Sources: [analysis/reanalyze/src/Reanalyze.ml:444-456](), [analysis/reanalyze/src/Log_.ml:61-148]()

### Reactive Incremental Analysis

Reanalyze supports reactive incremental analysis for faster iteration during development:

```bash
rescript-tools reanalyze -reactive
```

**Key Features:**

| Feature | Description |
|---------|-------------|
| File caching | Results cached per `.cmt` file by content hash |
| Incremental merge | Only re-merge changed files |
| Reactive solver | Maintains live/dead state across runs |
| Server mode | Long-lived `reanalyze-server` process |

**Reactive Components:**

| Component | Purpose |
|-----------|---------|
| `ReactiveAnalysis` | Per-file caching and incremental processing |
| `ReactiveMerge` | Incremental merge of reactive builders |
| `ReactiveLiveness` | Reactive liveness computation |
| `ReactiveSolver` | Maintains live/dead state across runs |
| `Reactive` | Base reactive graph infrastructure |

Sources: [CHANGELOG.md:36-37](), [analysis/reanalyze/src/ReactiveAnalysis.ml](), [analysis/reanalyze/src/Reanalyze.ml:194-209]()

## Editor Support (LSP)

The `rescript-editor-analysis.exe` binary implements a Language Server Protocol (LSP) server providing IDE features.

**LSP Server Binary:**

| Binary | Platform Packages | Invocation |
|--------|------------------|------------|
| `rescript-editor-analysis.exe` | All platform packages | VS Code extension, Vim plugins |

Sources: [packages/@rescript/linux-x64/package.json:37](), [CHANGELOG.md:103]()

**Supported Features:**

```mermaid
graph TB
    LSP["rescript-editor-analysis.exe<br/>LSP Server"]
    
    Hover["Hover Information<br/>Type signatures<br/>Documentation comments<br/>Source locations"]
    
    Completion["Code Completion<br/>Module members<br/>Record fields<br/>Variant constructors<br/>Function arguments"]
    
    CodeActions["Code Actions<br/>Create interface<br/>Extract to function<br/>Inline binding"]
    
    Diagnostics["Diagnostics<br/>Real-time errors<br/>Warnings<br/>Syntax errors"]
    
    SemanticTokens["Semantic Tokens<br/>Syntax highlighting"]
    
    Rename["Rename<br/>prepareRename<br/>Symbol renaming"]
    
    LSP --> Hover
    LSP --> Completion
    LSP --> CodeActions
    LSP --> Diagnostics
    LSP --> SemanticTokens
    LSP --> Rename
```

**Diagram: LSP Server Features**

Sources: [CHANGELOG.md:267-279](), [CHANGELOG.md:323-326](), [CHANGELOG.md:371]()

**Key Features from Changelog:**

- **Hover**: Shows type signatures with docstrings, module types, and inline record types
- **Completion**: Autocompletes module members, record fields, variant cases, first-class module unpacks
- **Code Actions**: Generates interfaces, extracts functions, provides various refactorings
- **Diagnostics**: Real-time error and warning display
- **Semantic Tokens**: Accurate syntax highlighting based on semantic analysis

Sources: [CHANGELOG.md:323-331](), [CHANGELOG.md:371](), [CHANGELOG.md:579]()

**Configuration:**

Editor features are configured via the `editor` field in `rescript.json`:

Sources: [CHANGELOG.md:59]()

## GenType - TypeScript Generation

GenType automatically generates TypeScript type definitions (`.d.ts` files) from ReScript code, enabling seamless interop with TypeScript codebases.

**Invocation:**

GenType runs automatically during compilation when the `@genType` annotation is used:

```rescript
@genType
let add = (x, y) => x + y

@genType
type user = {name: string, age: int}
```

**Type Mapping:**

| ReScript Type | TypeScript Type |
|---------------|-----------------|
| `int`, `float` | `number` |
| `string` | `string` |
| `bool` | `boolean` |
| `option<'a>` | `'a \| undefined` |
| `result<'ok, 'err>` | Mapped automatically |
| Records | Object types |
| Variants | Discriminated unions |
| Tuples | Tuple types |

Sources: [CHANGELOG.md:262](), [CHANGELOG.md:66]()

**Advanced Mapping:**

Standard library types are automatically mapped without requiring shims:

Sources: [CHANGELOG.md:262]()

## Formatter

The `rescript format` command provides code formatting, implemented in Rust for performance.

**Invocation:**

```bash
# Format all files in project
rescript format

# Check formatting without modifying
rescript format --check

# Format from stdin
echo "let x=1" | rescript format --stdin
```

Sources: [CHANGELOG.md:344](), [CHANGELOG.md:446]()

**Formatting Behavior:**

- Formats all non-dev files by default
- `--dev` flag includes dev-dependencies
- Respects `.gitignore` patterns
- Preserves doc comments and JSX formatting
- Handles multiline records and function signatures

Sources: [CHANGELOG.md:344-359](), [CHANGELOG.md:68](), [CHANGELOG.md:309]()

## Command-Line Interface

All static analysis and tooling features are accessible via CLI commands:

**Reanalyze:**

```bash
# Run all analyses
rescript-tools reanalyze

# Dead code elimination only
rescript-tools reanalyze -dce

# Exception analysis only
rescript-tools reanalyze -exception

# Termination analysis only
rescript-tools reanalyze -termination

# Reactive incremental mode
rescript-tools reanalyze -reactive

# JSON output
rescript-tools reanalyze -json
```

**Editor Analysis:**

```bash
# Start LSP server
rescript-editor-analysis

# Specific commands
rescript-editor-analysis hover <file> <line> <col>
rescript-editor-analysis completion <file> <line> <col>
rescript-editor-analysis codeAction <file> <startLine> <startCol> <endLine> <endCol>
rescript-editor-analysis semanticTokens <file>
```

**Formatter:**

```bash
# Format all files
rescript format

# Format with dev dependencies
rescript format --dev

# Check formatting
rescript format --check
```

Sources: [package.json:44-49](), [CHANGELOG.md:344]()

## Configuration Reference

Static analysis and tooling features are configured in `rescript.json`:

```json
{
  "reanalyze": {
    "dce": {
      "transitive": true
    },
    "exception": true,
    "termination": true,
    "liveNames": ["keepThisAlive"],
    "livePaths": ["src/public"],
    "excludePaths": ["src/generated"]
  },
  "editor": {
    // Editor-specific settings
  }
}
```

**DCE Configuration Options:**

| Option | Type | Description |
|--------|------|-------------|
| `dce.transitive` | `bool` | Enable transitive dead code detection |
| `liveNames` | `string[]` | Names to keep alive |
| `livePaths` | `string[]` | Paths to keep alive |
| `excludePaths` | `string[]` | Paths to exclude from analysis |

Sources: [analysis/reanalyze/src/DceConfig.ml:5-33](), [CHANGELOG.md:14]()

---

