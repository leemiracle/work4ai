<!-- source: DeepWiki mcp.deepwiki.com · repo Nuitka/Nuitka · page 2 Core Compilation Pipeline · fetched 2026-11-17 -->

# Core Compilation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nuitka/MainControl.py](nuitka/MainControl.py)
- [nuitka/build/Backend.scons](nuitka/build/Backend.scons)
- [nuitka/build/CCompilerVersion.scons](nuitka/build/CCompilerVersion.scons)
- [nuitka/build/Offsets.scons](nuitka/build/Offsets.scons)
- [nuitka/build/Onefile.scons](nuitka/build/Onefile.scons)
- [nuitka/build/SconsCompilerSettings.py](nuitka/build/SconsCompilerSettings.py)
- [nuitka/build/SconsInterface.py](nuitka/build/SconsInterface.py)
- [nuitka/build/SconsPythonBuild.py](nuitka/build/SconsPythonBuild.py)
- [nuitka/build/SconsUtils.py](nuitka/build/SconsUtils.py)
- [nuitka/freezer/Onefile.py](nuitka/freezer/Onefile.py)
- [nuitka/nodes/BuiltinTypeNodes.py](nuitka/nodes/BuiltinTypeNodes.py)
- [nuitka/optimizations/OptimizeBuiltinCalls.py](nuitka/optimizations/OptimizeBuiltinCalls.py)
- [nuitka/tools/general/generate_header/GenerateHeader.py](nuitka/tools/general/generate_header/GenerateHeader.py)
- [nuitka/tree/Building.py](nuitka/tree/Building.py)
- [nuitka/tree/ComplexCallHelperFunctions.py](nuitka/tree/ComplexCallHelperFunctions.py)
- [nuitka/tree/ReformulationAssignmentStatements.py](nuitka/tree/ReformulationAssignmentStatements.py)
- [nuitka/tree/ReformulationBooleanExpressions.py](nuitka/tree/ReformulationBooleanExpressions.py)
- [nuitka/tree/ReformulationCallExpressions.py](nuitka/tree/ReformulationCallExpressions.py)
- [nuitka/tree/ReformulationClasses.py](nuitka/tree/ReformulationClasses.py)
- [nuitka/tree/ReformulationClasses3.py](nuitka/tree/ReformulationClasses3.py)
- [nuitka/tree/ReformulationComparisonExpressions.py](nuitka/tree/ReformulationComparisonExpressions.py)
- [nuitka/tree/ReformulationContractionExpressions.py](nuitka/tree/ReformulationContractionExpressions.py)
- [nuitka/tree/ReformulationDictionaryCreation.py](nuitka/tree/ReformulationDictionaryCreation.py)
- [nuitka/tree/ReformulationExecStatements.py](nuitka/tree/ReformulationExecStatements.py)
- [nuitka/tree/ReformulationFunctionStatements.py](nuitka/tree/ReformulationFunctionStatements.py)
- [nuitka/tree/ReformulationLambdaExpressions.py](nuitka/tree/ReformulationLambdaExpressions.py)
- [nuitka/tree/ReformulationSequenceCreation.py](nuitka/tree/ReformulationSequenceCreation.py)
- [nuitka/tree/ReformulationTryExceptStatements.py](nuitka/tree/ReformulationTryExceptStatements.py)
- [nuitka/tree/ReformulationTryFinallyStatements.py](nuitka/tree/ReformulationTryFinallyStatements.py)
- [nuitka/tree/ReformulationWithStatements.py](nuitka/tree/ReformulationWithStatements.py)
- [nuitka/tree/VariableClosure.py](nuitka/tree/VariableClosure.py)

</details>



This document describes Nuitka's end-to-end compilation process from Python source code to native binary. It covers the orchestration logic in `MainControl.py` and the major transformation phases: AST building, node tree construction, optimization, C code generation, and binary compilation.

For details on specific pipeline stages, see:
- AST building and node representation: [AST Building and Node Representation](#2.1)
- Optimization algorithms and reformulation: [Code Optimization and Reformulation](#2.2)
- C compilation and linking: [Build System and SCons Integration](#2.3)

---

## Pipeline Overview

Nuitka compiles Python programs through a multi-stage pipeline where each stage transforms the representation of the program. The main control flow is orchestrated by `MainControl.py`, which coordinates all compilation phases.

```mermaid
flowchart TD
    Start["Python Source Files"] --> Parse["Parse to Python AST<br/>(ast module)"]
    Parse --> Build["Build Nuitka Node Tree<br/>Building.buildMainModuleTree()"]
    Build --> Closure["Variable Closure Resolution<br/>VariableClosure.completeVariableClosures()"]
    Closure --> OptLoop["Optimization Loop<br/>Optimization.optimizeModules()"]
    
    OptLoop --> OptPass["Optimization Pass<br/>TraceCollections"]
    OptPass --> Changes{"Changes Made?"}
    Changes -->|Yes| OptLoop
    Changes -->|No| Finalize["Finalization<br/>Finalization.prepareCodeGeneration()"]
    
    Finalize --> CodeGen["C Code Generation<br/>CodeGeneration.generateModuleCode()"]
    CodeGen --> CFiles["C Source Files<br/>(__helpers.c, __constants.c, module_*.c)"]
    CFiles --> Scons["SCons Compilation<br/>Backend.scons"]
    Scons --> Binary["Native Binary<br/>(.exe/.so/.pyd)"]
```

**Sources:** [nuitka/MainControl.py:1-1228](), [nuitka/tree/Building.py:1-1473](), [nuitka/optimizations/Optimization.py]()

---

## Main Control Flow

The `MainControl.py` module orchestrates the entire compilation process through several key functions that execute sequentially.

### Entry Point and Initialization

The `_main()` function serves as the primary entry point after command-line parsing. It initializes the compilation environment and coordinates all phases.

```mermaid
flowchart LR
    Entry["_main()"] --> Init["Initialize<br/>(options, plugins, PGO)"]
    Init --> Create["_createMainModule()"]
    Create --> Compile["compileTree()"]
    Compile --> Post["Post-Processing<br/>(standalone, onefile)"]
```

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `_main()` | [nuitka/MainControl.py:1045-1228]() | Main orchestration entry point |
| `setupImportingFromOptions()` | [nuitka/MainControl.py:1091]() | Configure import system |
| `setupValueTraceFromOptions()` | [nuitka/MainControl.py:1094]() | Initialize optimization traces |
| `onCompilationStartChecks()` | [nuitka/MainControl.py:1097]() | Plugin pre-compilation hooks |

**Sources:** [nuitka/MainControl.py:1045-1228]()

---

## Phase 1: Module Tree Construction

The `_createMainModule()` function builds the initial node tree from Python source code. This phase involves parsing, tree building, and initial module discovery.

```mermaid
flowchart TD
    Start["_createMainModule()"] --> Hook["onBeforeCodeParsing()<br/>(plugin hook)"]
    Hook --> Parse["buildMainModuleTree()<br/>(source_code)"]
    
    Parse --> AST["Python AST<br/>(ast.parse)"]
    AST --> NodeTree["Nuitka Node Tree<br/>(node objects)"]
    
    NodeTree --> Scan["Scan Entry Points<br/>(packages, modules)"]
    Scan --> Plugin["onModuleInitialSet()<br/>(plugin hook)"]
    Plugin --> Opt["optimizeModules()"]
```

**Key Operations:**

1. **Parse Source Code:** Convert Python source to AST using the `ast` module
2. **Build Node Tree:** Transform AST into Nuitka's internal node representation
3. **Scan Modules:** Process `--include-package` and `--follow-imports` directives
4. **Plugin Initialization:** Allow plugins to add implicit dependencies

**Main Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `_createMainModule()` | [nuitka/MainControl.py:203-355]() | Orchestrates module tree construction |
| `buildMainModuleTree()` | [nuitka/tree/Building.py:998-1154]() | Builds main module from source |
| `scanIncludedPackage()` | [nuitka/MainControl.py:291-294]() | Includes entire packages |
| `onModuleInitialSet()` | [nuitka/MainControl.py:323]() | Plugin hook for initial module set |

**Sources:** [nuitka/MainControl.py:203-355](), [nuitka/tree/Building.py:998-1154]()

---

## Phase 2: Optimization

The optimization phase repeatedly refines the node tree until no further improvements can be made. This is a multi-pass process coordinated by `optimizeModules()`.

### Optimization Loop Structure

```mermaid
flowchart TD
    Start["optimizeModules()"] --> Pass["Optimization Pass N"]
    Pass --> Module["For each module:<br/>module.computeModule()"]
    
    Module --> Trace["TraceCollection<br/>(variable tracking)"]
    Trace --> Node["For each node:<br/>node.computeExpression()"]
    
    Node --> Transform["Apply transformations<br/>(constant folding, etc.)"]
    Transform --> Record["Record changes"]
    
    Record --> Check{"Changes in<br/>this pass?"}
    Check -->|Yes| Pass
    Check -->|No 2x| Done["Optimization Complete"]
    
    Done --> Finalize["prepareCodeGeneration()"]
```

**Optimization Mechanisms:**

| Mechanism | Implementation | Purpose |
|-----------|----------------|---------|
| Constant Propagation | `computeExpressionOperation*` | Evaluate constant expressions at compile time |
| Dead Code Elimination | `computeStatementDel*` | Remove unreachable code |
| Type Specialization | Shape analysis | Generate specialized code paths |
| Trace Collection | `TraceCollections.py` | Track variable states and constraints |

**Key Files:**

- [nuitka/optimizations/Optimization.py]() - Main optimization loop
- [nuitka/optimizations/TraceCollections.py]() - Variable state tracking
- [nuitka/nodes/*/]() - Node-specific `computeExpression()` methods

**Sources:** [nuitka/optimizations/Optimization.py](), [nuitka/MainControl.py:329]()

---

## Phase 3: Code Generation

After optimization, the `makeSourceDirectory()` function generates C source files from the optimized node tree.

### Code Generation Process

```mermaid
flowchart TD
    Start["makeSourceDirectory()"] --> Prepare["Finalization.prepareCodeGeneration()"]
    Prepare --> Pick["pickSourceFilenames()<br/>(assign C filenames)"]
    
    Pick --> Progress["Setup Progress Bar"]
    Progress --> Loop["For each compiled module"]
    
    Loop --> Gen["generateModuleCode()<br/>(module, data_filename)"]
    Gen --> Write["writeSourceCode()<br/>(c_filename, source_code)"]
    Write --> Loop
    
    Loop --> Helpers["generateHelpersCode()<br/>(__helpers.c/h)"]
    Helpers --> Constants["Generate Constants<br/>(__constants.c/h)"]
    Constants --> Loader["Generate Loader<br/>(__loader.c)"]
```

**Generated C Files:**

| File Pattern | Purpose | Generated By |
|--------------|---------|--------------|
| `module.*.c` | Module-specific code | `generateModuleCode()` [nuitka/MainControl.py:527-534]() |
| `__helpers.c` | Runtime helper functions | `generateHelpersCode()` [nuitka/MainControl.py:543-551]() |
| `__constants.c` | Constant data blob | `generateHelpersCode()` [nuitka/MainControl.py:554-561]() |
| `__loader.c` | Module loading code | `LoaderCodes.getMetaPathLoaderBodyCode()` [nuitka/MainControl.py:976-980]() |

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `makeSourceDirectory()` | [nuitka/MainControl.py:452-562]() | Orchestrates C code generation |
| `pickSourceFilenames()` | [nuitka/MainControl.py:369-449]() | Assigns unique C filenames to modules |
| `generateModuleCode()` | [nuitka/code_generation/CodeGeneration.py]() | Generates C code for a module |
| `generateHelpersCode()` | [nuitka/code_generation/CodeGeneration.py]() | Generates helper and constant code |

**Sources:** [nuitka/MainControl.py:452-562](), [nuitka/code_generation/CodeGeneration.py]()

---

## Phase 4: Binary Compilation

The `runSconsBackend()` function invokes SCons to compile the generated C code into a native binary.

### SCons Backend Architecture

```mermaid
flowchart TD
    Start["runSconsBackend()"] --> Options["getCommonSconsOptions()<br/>(prepare build settings)"]
    Options --> Config["Configure scons_options:<br/>- source_dir<br/>- result_exe<br/>- Python flags<br/>- compiler settings"]
    
    Config --> PGO{"PGO Mode?"}
    PGO -->|python| PGOPython["Generate & Run PGO Binary<br/>_runPythonPgoBinary()"]
    PGO -->|c| PGOGen["Generate Phase:<br/>scons with pgo_mode=generate<br/>_runCPgoBinary()"]
    PGO -->|no| Build
    
    PGOPython --> Build
    PGOGen --> PGOUse["Use Phase:<br/>scons with pgo_mode=use"]
    PGOUse --> Build
    
    Build["runScons()<br/>(scons_options, env_values)"] --> Scons["Backend.scons<br/>(compiler setup)"]
    Scons --> Compile["C Compiler<br/>(gcc/clang/MSVC)"]
    Compile --> Link["Linker<br/>(link against Python)"]
    Link --> Result["Binary Output<br/>(result_exe)"]
```

**SCons Configuration:**

| Option | Purpose | Set In |
|--------|---------|--------|
| `source_dir` | Directory with generated C files | [nuitka/MainControl.py:683-685]() |
| `result_exe` | Output binary path | [nuitka/MainControl.py:701-703]() |
| `debug_mode` | Enable debug symbols | [nuitka/MainControl.py:687]() |
| `lto_mode` | Link-time optimization | [nuitka/build/SconsCompilerSettings.py:133-282]() |
| `pgo_mode` | Profile-guided optimization | [nuitka/MainControl.py:809-847]() |

**Key Functions:**

| Function | Location | Purpose |
|----------|----------|---------|
| `runSconsBackend()` | [nuitka/MainControl.py:677-863]() | Orchestrates SCons compilation |
| `getCommonSconsOptions()` | [nuitka/build/SconsInterface.py:512-689]() | Prepares build configuration |
| `runScons()` | [nuitka/build/SconsInterface.py:377-458]() | Executes SCons build |

**Sources:** [nuitka/MainControl.py:677-863](), [nuitka/build/SconsInterface.py:377-458](), [nuitka/build/Backend.scons:1-910]()

---

## Main Compilation Function

The `compileTree()` function ties together code generation and binary compilation.

```mermaid
flowchart TD
    Start["compileTree()"] --> Memory1["reportMemoryUsage()<br/>('before_c_code_generation')"]
    Memory1 --> Generate["makeSourceDirectory()<br/>(generate C files)"]
    
    Generate --> Memory2["reportMemoryUsage()<br/>('before_running_scons')"]
    Memory2 --> Stats["printInstanceCounterStats()<br/>(if isShowMemory())"]
    
    Stats --> Report["Reports.doMissingOptimizationReport()"]
    Report --> DataComp["runDataComposer()<br/>(optimize constants)"]
    
    DataComp --> Extra["writeExtraCodeFiles()<br/>(plugin hook)"]
    Extra --> Scons["runSconsBackend()"]
    
    Scons --> Success{"Compilation<br/>Success?"}
    Success -->|Yes| Return["Return (result, options)"]
    Success -->|No| Error["Compilation Failed"]
```

**Sources:** [nuitka/MainControl.py:945-1019]()

---

## Data Flow Through Pipeline

The following diagram shows how the program representation transforms through each compilation stage:

```mermaid
flowchart LR
    subgraph Input
        Source["Python Source Code<br/>.py files"]
    end
    
    subgraph "Stage 1: Parsing"
        AST["Python AST<br/>ast.Module"]
    end
    
    subgraph "Stage 2: Building"
        Nodes["Nuitka Node Tree<br/>CompiledPythonModule<br/>ExpressionFunctionBody<br/>StatementAssignment<br/>etc."]
    end
    
    subgraph "Stage 3: Optimization"
        OptNodes["Optimized Nodes<br/>(constants folded,<br/>dead code removed)"]
    end
    
    subgraph "Stage 4: Generation"
        CCode["C Source Code<br/>module.*.c<br/>__helpers.c<br/>__constants.c"]
    end
    
    subgraph "Stage 5: Compilation"
        Binary["Native Binary<br/>.exe / .so / .pyd"]
    end
    
    Source --> AST
    AST --> Nodes
    Nodes --> OptNodes
    OptNodes --> CCode
    CCode --> Binary
```

**Sources:** [nuitka/MainControl.py:1-1228]()

---

## Module Registry

Throughout compilation, the `ModuleRegistry` tracks all discovered modules and their compilation status.

**Key Registry Functions:**

| Function | Purpose |
|----------|---------|
| `addRootModule()` | Register a root module for compilation |
| `getDoneModules()` | Get all modules that have been processed |
| `getCompiledModules()` | Get only compiled Python modules |
| `getUncompiledTechnicalModules()` | Get frozen bytecode modules |
| `hasDoneModule()` | Check if a module has been processed |

**Usage in Pipeline:**

1. **Module Discovery:** Modules are added as they're discovered during tree building
2. **Optimization:** `optimizeModules()` iterates over all registered modules
3. **Code Generation:** `makeSourceDirectory()` generates C code for compiled modules
4. **Reporting:** Various stages query the registry for statistics

**Sources:** [nuitka/ModuleRegistry.py](), [nuitka/MainControl.py:347-364](), [nuitka/MainControl.py:474-502]()

---

## Output Directory Management

The `OutputDirectories` module manages all paths used during compilation.

```mermaid
flowchart TD
    Main["OutputDirectories"] --> Source["getSourceDirectoryPath()<br/>(C source files)"]
    Main --> Result["getResultFullpath()<br/>(binary output)"]
    Main --> Standalone["Standalone Paths<br/>(distribution folder)"]
    
    Source --> Normal["Normal:<br/>{output-dir}/<br>module.build/"]
    Source --> Onefile["Onefile:<br/>{output-dir}/<br>module.onefile-build/"]
    
    Result --> Binary["Binary Path:<br/>{output-dir}/<br>module.exe"]
    Result --> OnefileBin["Onefile Binary:<br/>{output-dir}/<br>module.onefile.exe"]
    
    Standalone --> Dist["Dist Folder:<br/>{output-dir}/<br>module.dist/"]
```

**Key Functions:**

| Function | Purpose |
|----------|---------|
| `getSourceDirectoryPath()` | Get build directory for C files |
| `getResultFullpath()` | Get output binary path |
| `initStandaloneDirectory()` | Create standalone distribution folder |
| `setMainModule()` | Register the main module for path computation |

**Sources:** [nuitka/OutputDirectories.py](), [nuitka/MainControl.py:258-265]()

---

## Error Handling

The compilation pipeline includes error handling at multiple levels:

**Syntax Errors:**
- Caught during AST parsing in `buildMainModuleTree()`
- Handled by `handleSyntaxError()` with enhanced error messages
- Source: [nuitka/MainControl.py:1021-1043](), [nuitka/MainControl.py:1104-1108]()

**Compilation Failures:**
- SCons compilation errors reported via `readSconsErrorReport()`
- Memory issues tracked with `reportMemoryUsage()`
- Source: [nuitka/MainControl.py:1117-1123]()

**Plugin Errors:**
- Plugin hooks can abort compilation via `sysexit()`
- Validation performed in `onCompilationStartChecks()`
- Source: [nuitka/MainControl.py:1097]()

**Sources:** [nuitka/MainControl.py:1021-1043](), [nuitka/MainControl.py:1104-1123]()

---

## Performance Profiling

The pipeline includes built-in profiling capabilities:

**Compile-Time Profiling:**
```python
with withProfiling(
    name="code-generation",
    logger=code_generation_logger,
    enabled=isCompileTimeProfile()
):
    makeSourceDirectory()
```

**Memory Tracking:**
- `reportMemoryUsage()` at key pipeline stages
- `printInstanceCounterStats()` for node allocation tracking
- Progress bars with `setupProgressBar()` / `reportProgressBar()`

**Sources:** [nuitka/MainControl.py:953-968](), [nuitka/MainControl.py:990-1000]()

---

## Summary

The Nuitka compilation pipeline follows a clear sequential flow:

1. **Parse & Build** (`_createMainModule`): Python source → AST → Node Tree
2. **Optimize** (`optimizeModules`): Multi-pass optimization until fixpoint
3. **Generate** (`makeSourceDirectory`): Node Tree → C Source Files
4. **Compile** (`runSconsBackend`): C Files → Native Binary

Each phase is orchestrated by `MainControl.py`, with specialized modules handling the details of each transformation. The pipeline is designed to be extensible through plugins and supports multiple output modes (module, standalone, onefile).

**Sources:** [nuitka/MainControl.py:1-1228](), [nuitka/tree/Building.py:1-1473](), [nuitka/optimizations/Optimization.py](), [nuitka/code_generation/CodeGeneration.py](), [nuitka/build/SconsInterface.py:1-689]()

---

