<!-- source: DeepWiki mcp.deepwiki.com · repo llvm/circt · page 7 firtool - FIRRTL Compiler Driver · fetched 2026-11-19 -->

# firtool - FIRRTL Compiler Driver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/circt-c/Firtool/Firtool.h](include/circt-c/Firtool/Firtool.h)
- [include/circt/Dialect/FIRRTL/Passes.h](include/circt/Dialect/FIRRTL/Passes.h)
- [include/circt/Dialect/FIRRTL/Passes.td](include/circt/Dialect/FIRRTL/Passes.td)
- [include/circt/Firtool/Firtool.h](include/circt/Firtool/Firtool.h)
- [lib/CAPI/Firtool/Firtool.cpp](lib/CAPI/Firtool/Firtool.cpp)
- [lib/Dialect/FIRRTL/Transforms/CMakeLists.txt](lib/Dialect/FIRRTL/Transforms/CMakeLists.txt)
- [lib/Firtool/CMakeLists.txt](lib/Firtool/CMakeLists.txt)
- [lib/Firtool/Firtool.cpp](lib/Firtool/Firtool.cpp)
- [tools/firtool/firtool.cpp](tools/firtool/firtool.cpp)

</details>



## Purpose and Scope

`firtool` is the primary command-line driver for compiling FIRRTL circuits to SystemVerilog. It orchestrates the complete FIRRTL compilation pipeline by coordinating multiple transformation stages, from initial FIRRTL parsing through final Verilog emission. The tool provides a unified interface to configure and execute the entire compilation flow described in the CIRCT architecture.

This document covers the `firtool` driver architecture, its main components, and how it coordinates the compilation pipeline. For detailed information about configuration options and command-line flags, see [FirtoolOptions and Configuration](#7.1). For the multi-stage pass pipeline organization, see [Compilation Pipeline Stages](#7.2).

For information about individual FIRRTL transformation passes, see the [FIRRTL Dialect System](#2). For Verilog emission details, see the [Verilog Generation Pipeline](#5).

## Architecture Overview

The `firtool` system consists of three main layers: the command-line tool executable, a library of pipeline configuration functions, and a C API for programmatic access.

### Component Structure

```mermaid
graph TB
    subgraph "Command-Line Layer"
        CLI["firtool executable<br/>tools/firtool/firtool.cpp"]
        CLIOPTS["Command-line Options<br/>--format, -o, --disable-opt, etc."]
    end
    
    subgraph "Library Layer"
        FIRTOOLLIB["Firtool Library<br/>lib/Firtool/Firtool.cpp"]
        OPTS["FirtoolOptions<br/>Configuration State"]
        POPULATE["Pipeline Population Functions<br/>populatePreprocessTransforms<br/>populateCHIRRTLToLowFIRRTL<br/>populateLowFIRRTLToHW<br/>populateHWToSV<br/>populateExportVerilog"]
    end
    
    subgraph "C API Layer"
        CAPI["C API Bindings<br/>lib/CAPI/Firtool/Firtool.cpp"]
        CAPIHDR["C API Header<br/>include/circt-c/Firtool/Firtool.h"]
    end
    
    subgraph "MLIR Infrastructure"
        PM["PassManager"]
        DIALECTS["FIRRTL/HW/SV/Seq Dialects"]
        PASSES["Transformation Passes"]
    end
    
    CLI --> CLIOPTS
    CLIOPTS --> OPTS
    CLI --> FIRTOOLLIB
    FIRTOOLLIB --> OPTS
    FIRTOOLLIB --> POPULATE
    POPULATE --> PM
    PM --> PASSES
    PASSES --> DIALECTS
    
    CAPI --> FIRTOOLLIB
    CAPIHDR --> CAPI
    
    style CLI fill:#ffe1e1
    style OPTS fill:#e1f5ff
    style POPULATE fill:#e1ffe1
    style PM fill:#fff4e1
```

**Sources:** [tools/firtool/firtool.cpp](), [lib/Firtool/Firtool.cpp](), [include/circt/Firtool/Firtool.h](), [lib/CAPI/Firtool/Firtool.cpp]()

### Key Classes and Functions

| Component | Location | Purpose |
|-----------|----------|---------|
| `main()` | [tools/firtool/firtool.cpp:848]() | Entry point, parses command-line options |
| `executeFirtool()` | [tools/firtool/firtool.cpp:769]() | Top-level compilation orchestration |
| `processBuffer()` | [tools/firtool/firtool.cpp:398]() | Processes a single input buffer |
| `FirtoolOptions` | [include/circt/Firtool/Firtool.h:32]() | Configuration state container |
| `populatePreprocessTransforms()` | [lib/Firtool/Firtool.cpp:27]() | Initial annotation and type lowering |
| `populateCHIRRTLToLowFIRRTL()` | [lib/Firtool/Firtool.cpp:57]() | High to low FIRRTL transformation |
| `populateLowFIRRTLToHW()` | [lib/Firtool/Firtool.cpp:232]() | FIRRTL to HW dialect conversion |
| `populateHWToSV()` | [lib/Firtool/Firtool.cpp:324]() | HW to SystemVerilog dialect |
| `populateExportVerilog()` | [lib/Firtool/Firtool.cpp:413]() | Final Verilog emission |

**Sources:** [tools/firtool/firtool.cpp:1-941](), [lib/Firtool/Firtool.cpp:1-468](), [include/circt/Firtool/Firtool.h:1-502]()

## Compilation Flow

The `firtool` driver executes a linear sequence of compilation stages, each implemented as a call to a pipeline population function that adds passes to an MLIR `PassManager`.

### Main Execution Sequence

```mermaid
graph TB
    START["main()"] --> INIT["Initialize LLVM/MLIR<br/>Register dialects and passes"]
    INIT --> PARSECLI["Parse command-line options<br/>Create FirtoolOptions"]
    PARSECLI --> SETUPIO["Setup input/output files<br/>Create SourceMgr"]
    SETUPIO --> DETECT["Auto-detect input format<br/>.fir or .mlir/.mlirbc"]
    
    DETECT --> PARSE{"Input Format?"}
    PARSE -->|".fir"| FIRPARSE["FIRParser<br/>importFIRFile()"]
    PARSE -->|".mlir"| MLIRPARSE["MLIR Parser<br/>parseSourceFile()"]
    
    FIRPARSE --> MODULE["OwningOpRef<ModuleOp>"]
    MLIRPARSE --> MODULE
    
    MODULE --> PM["Create PassManager<br/>Enable timing/verification"]
    PM --> PREPROC["populatePreprocessTransforms()"]
    
    PREPROC --> PARSEONLY{"Output == ParseOnly?"}
    PARSEONLY -->|"Yes"| EMIT
    PARSEONLY -->|"No"| HIGHFIR["populateCHIRRTLToLowFIRRTL()"]
    
    HIGHFIR --> LOWFIR{"Output == IRFir?"}
    LOWFIR -->|"Yes"| EMIT
    LOWFIR -->|"No"| TOHW["populateLowFIRRTLToHW()"]
    
    TOHW --> IRHW{"Output == IRHW?"}
    IRHW -->|"Yes"| EMIT
    IRHW -->|"No"| TOSV["populateHWToSV()"]
    
    TOSV --> FORMAT{"Output Format?"}
    FORMAT -->|"Verilog"| VERILOG["populateExportVerilog()"]
    FORMAT -->|"SplitVerilog"| SPLITV["populateExportSplitVerilog()"]
    FORMAT -->|"BTOR2"| BTOR["populateHWToBTOR2()"]
    FORMAT -->|"IR*"| EMIT
    
    VERILOG --> RUN["pm.run(module)"]
    SPLITV --> RUN
    BTOR --> RUN
    
    RUN --> EMIT["Emit output<br/>printOp() or already emitted"]
    EMIT --> EXIT["Exit without teardown"]
    
    style START fill:#ffe1e1
    style MODULE fill:#e1f5ff
    style PM fill:#fff4e1
    style EMIT fill:#e1ffe1
```

**Sources:** [tools/firtool/firtool.cpp:769-842](), [tools/firtool/firtool.cpp:398-596]()

### Pipeline Population Functions

Each stage of the compilation is populated by calling a dedicated function that adds the appropriate passes to the `PassManager`. These functions are defined in the firtool library and can be called programmatically.

```mermaid
graph LR
    subgraph "Stage 1: Preprocessing"
        PREPROC["populatePreprocessTransforms"]
        PREPROC --> CHECKRECUR["CheckRecursiveInstantiation"]
        PREPROC --> CHECKLAYERS["CheckLayers"]
        PREPROC --> LOWEROAGG["LowerOpenAggs"]
        PREPROC --> RESOLVEPATHS["ResolvePaths"]
        PREPROC --> LOWERANNOS["LowerFIRRTLAnnotations"]
    end
    
    subgraph "Stage 2: CHIRRTL to Low FIRRTL"
        CHIRRTL["populateCHIRRTLToLowFIRRTL"]
        CHIRRTL --> LOWERSIG["LowerSignatures"]
        CHIRRTL --> INFERWIDTH["InferWidths"]
        CHIRRTL --> INFERRESET["InferResets"]
        CHIRRTL --> DEDUP["Dedup"]
        CHIRRTL --> LOWERTYPES["LowerFIRRTLTypes"]
        CHIRRTL --> EXPANDWHENS["ExpandWhens"]
    end
    
    subgraph "Stage 3: Low FIRRTL to HW"
        TOHW["populateLowFIRRTLToHW"]
        TOHW --> LOWERXMR["LowerXMR"]
        TOHW --> LOWERLAYERS["LowerLayers"]
        TOHW --> GRANDCENTRAL["GrandCentral"]
        TOHW --> LOWERFIRTOHW["LowerFIRRTLToHWPass"]
    end
    
    subgraph "Stage 4: HW to SV"
        TOSV["populateHWToSV"]
        TOSV --> LOWERSIM["LowerSimToSV"]
        TOSV --> LOWERSEQ["LowerSeqToSV"]
        TOSV --> LOWERVERIF["LowerVerifToSV"]
        TOSV --> HWMEM["HWMemSimImpl"]
    end
    
    subgraph "Stage 5: Export"
        EXPORT["populateExportVerilog"]
        EXPORT --> PREPEMIT["PrepareForEmission"]
        EXPORT --> EXPORTV["ExportVerilog"]
    end
```

**Sources:** [lib/Firtool/Firtool.cpp:27-468](), [include/circt/Firtool/Firtool.h:467-496]()

## FirtoolOptions Configuration

The `FirtoolOptions` class encapsulates all configuration parameters for the compilation pipeline. It provides both a programmatic API and command-line integration.

### FirtoolOptions Class Structure

The `FirtoolOptions` class contains numerous fields controlling different aspects of compilation:

| Category | Key Options | Default |
|----------|-------------|---------|
| **Output Control** | `outputFilename` | `"-"` (stdout) |
| | `outputAnnotationFilename` | `""` |
| | `blackBoxRootPath` | `""` |
| **Optimization** | `disableOptimization` | `false` |
| | `disableLayerSink` | `false` |
| | `disableAggressiveMergeConnections` | `false` |
| | `disableWireElimination` | `false` |
| **Type Preservation** | `preserveAggregate` | `None` |
| | `preserveMode` | `None` |
| **Debug** | `enableDebugInfo` | `false` |
| | `stripDebugInfo` | `false` |
| | `stripFirDebugInfo` | `false` |
| **Build Mode** | `buildMode` | `BuildModeDefault` |
| **Deduplication** | `noDedup` | `false` |
| | `dedupClasses` | `true` |
| **Memory Handling** | `lowerMemories` | `false` |
| | `replSeqMem` | `false` |
| | `ignoreReadEnableMem` | `false` |
| **Randomization** | `disableRandom` | `None` |
| **Verification** | `verificationFlavor` | - |
| | `lintStaticAsserts` | `false` |
| | `lintXmrsInDesign` | `false` |

**Sources:** [include/circt/Firtool/Firtool.h:32-463](), [lib/Firtool/Firtool.cpp:473-896]()

### Command-Line to Code Mapping

The following diagram maps major command-line flags to their internal representations:

```mermaid
graph TB
    subgraph "Input/Output Flags"
        INFLAG["-format=fir|mlir"]
        OUTFLAG["-o <filename>"]
        SPLITFLAG["--split-input-file"]
    end
    
    subgraph "Optimization Flags"
        DISABLEOPT["--disable-opt"]
        NOLAYERSINK["--disable-layer-sink"]
        NODEDUP["--no-dedup"]
    end
    
    subgraph "Preservation Flags"
        PRESAGG["--preserve-aggregate"]
        PRESVAL["--preserve-values"]
    end
    
    subgraph "Debug Flags"
        DEBUGG["-g"]
        STRIPFIR["--strip-fir-debug-info"]
        STRIPDEBUG["--strip-debug-info"]
    end
    
    subgraph "Code: FirtoolOptions Fields"
        OUTFIELD["outputFilename"]
        DISOPTFIELD["disableOptimization"]
        LAYERSINKFIELD["disableLayerSink"]
        NODEDUPFIELD["noDedup"]
        PRESAGGFIELD["preserveAggregate"]
        PRESVALFIELD["preserveMode"]
        DEBUGFIELD["enableDebugInfo"]
        STRIPFIRFIELD["stripFirDebugInfo"]
        STRIPDEBUGFIELD["stripDebugInfo"]
    end
    
    OUTFLAG --> OUTFIELD
    DISABLEOPT --> DISOPTFIELD
    NOLAYERSINK --> LAYERSINKFIELD
    NODEDUP --> NODEDUPFIELD
    PRESAGG --> PRESAGGFIELD
    PRESVAL --> PRESVALFIELD
    DEBUGG --> DEBUGFIELD
    STRIPFIR --> STRIPFIRFIELD
    STRIPDEBUG --> STRIPDEBUGFIELD
    
    subgraph "Code: executeFirtool()"
        EXEC["Line 769-842<br/>Creates FirtoolOptions<br/>from command-line"]
    end
    
    OUTFIELD --> EXEC
    DISOPTFIELD --> EXEC
    LAYERSINKFIELD --> EXEC
```

**Sources:** [tools/firtool/firtool.cpp:81-310](), [lib/Firtool/Firtool.cpp:473-896]()

### Build Modes

The `buildMode` option provides preset configurations:

```mermaid
graph LR
    BUILDMODE["buildMode setting"]
    
    BUILDMODE --> DEFAULT["BuildModeDefault<br/>Uses explicit preserveMode"]
    BUILDMODE --> DEBUG["BuildModeDebug<br/>Sets preserveMode=Named<br/>Retains meaningful names"]
    BUILDMODE --> RELEASE["BuildModeRelease<br/>Sets preserveMode=None<br/>Aggressive optimization"]
    
    DEFAULT --> GETPRES["getPreserveMode()"]
    DEBUG --> GETPRES
    RELEASE --> GETPRES
    
    GETPRES --> DROPNAME["DropName pass<br/>Uses preserve mode"]
```

**Sources:** [include/circt/Firtool/Firtool.h:75-85](), [lib/Firtool/Firtool.cpp:84]()

## Input Processing

The `firtool` driver supports two input formats: native FIRRTL (`.fir`) and MLIR text/bytecode (`.mlir`, `.mlirbc`).

### Input Format Detection and Parsing

```mermaid
graph TB
    OPENFILE["openInputFile(inputFilename)"]
    OPENFILE --> DETECT{"inputFormat specified?"}
    
    DETECT -->|"Yes"| USESPEC["Use specified format"]
    DETECT -->|"No"| AUTO["Auto-detect from extension"]
    
    AUTO --> CHECKFIR{"ends_with('.fir')?"}
    CHECKFIR -->|"Yes"| SETFIR["inputFormat = InputFIRFile"]
    CHECKFIR -->|"No"| CHECKMLIR{"ends_with('.mlir')<br/>or is bytecode?"}
    CHECKMLIR -->|"Yes"| SETMLIR["inputFormat = InputMLIRFile"]
    CHECKMLIR -->|"No"| ERROR["Error: unknown format"]
    
    USESPEC --> PARSE
    SETFIR --> PARSE
    SETMLIR --> PARSE
    
    PARSE{"inputFormat?"}
    PARSE -->|"FIR"| FIRPARSER["FIRParser<br/>importFIRFile()"]
    PARSE -->|"MLIR"| MLIRPARSER["parseSourceFile()"]
    
    FIRPARSER --> PARSETIMER["Nested timing scope"]
    MLIRPARSER --> PARSETIMER
    
    PARSETIMER --> MODULE["OwningOpRef<ModuleOp>"]
```

**Sources:** [tools/firtool/firtool.cpp:784-797](), [tools/firtool/firtool.cpp:428-457]()

### Split Input Processing

The `--split-input-file` flag enables processing multiple independent circuits from a single file:

```mermaid
graph TB
    SPLIT["splitInputFile flag"]
    SPLIT -->|"false"| SINGLE["processInputSplit()"]
    SPLIT -->|"true"| MULTI["splitAndProcessBuffer()"]
    
    MULTI --> SPLITBUF["Split buffer on<br/>'// -----' markers"]
    SPLITBUF --> LOOP["For each split"]
    LOOP --> SINGLE
    
    SINGLE --> SOURCEMGR["Create SourceMgr<br/>Add buffer"]
    SOURCEMGR --> HANDLER{"verifyDiagnostics?"}
    HANDLER -->|"Yes"| VERIFYHANDLER["SourceMgrDiagnosticVerifierHandler"]
    HANDLER -->|"No"| REGULARHANDLER["SourceMgrDiagnosticHandler<br/>FileLineColLocsAsNotesDiagnosticHandler<br/>ErrorDiagnosticDumper"]
    
    VERIFYHANDLER --> PROCBUF["processBuffer()"]
    REGULARHANDLER --> PROCBUF
```

**Sources:** [tools/firtool/firtool.cpp:736-764](), [tools/firtool/firtool.cpp:704-732]()

## Pass Manager Integration

The `firtool` driver extensively uses MLIR's `PassManager` infrastructure, with custom instrumentation for verbose output and timing.

### Pass Manager Setup

```mermaid
graph TB
    PM["PassManager pm(&context)"]
    PM --> ENABLEVERIFY["pm.enableVerifier(verifyPasses)"]
    ENABLEVERIFY --> ENABLETIMING["pm.enableTiming(ts)"]
    
    ENABLETIMING --> VERBOSE{"verbosePassExecutions?"}
    VERBOSE -->|"Yes"| INSTRUMENT["pm.addInstrumentation(<br/>VerbosePassInstrumentation)"]
    VERBOSE -->|"No"| APPLYCL
    
    INSTRUMENT --> APPLYCL["applyPassManagerCLOptions(pm)"]
    
    APPLYCL --> STAGE1["populatePreprocessTransforms(pm, opt)"]
    STAGE1 --> STAGE2["populateCHIRRTLToLowFIRRTL(pm, opt)"]
    STAGE2 --> STAGE3["populateLowFIRRTLToHW(pm, opt, inputFilename)"]
    STAGE3 --> STAGE4["populateHWToSV(pm, opt)"]
    STAGE4 --> STAGE5["populateExport*(pm, opt, ...)"]
    
    STAGE5 --> RUN["pm.run(module.get())"]
```

**Sources:** [tools/firtool/firtool.cpp:470-582]()

### Verbose Pass Execution Instrumentation

The `VerbosePassInstrumentation` class provides detailed logging of pass execution:

```mermaid
graph LR
    VERBOSE["verbosePassExecutions flag"]
    VERBOSE --> INSTRUMENT["VerbosePassInstrumentation<br/>CircuitOp, ModuleOp"]
    
    INSTRUMENT --> BEFORE["runBeforePass()<br/>Log pass name + timestamp"]
    BEFORE --> RUNPASS["Execute pass"]
    RUNPASS --> AFTER["runAfterPass()<br/>Log duration"]
    
    AFTER --> STDERR["stderr output:<br/>'[firtool] Running pass...'<br/>'[firtool] -- Done in X.XXX sec'"]
```

**Sources:** [tools/firtool/firtool.cpp:473-477](), [tools/firtool/firtool.cpp:421-466]()

## Plugin System

The `firtool` driver supports loading external pass plugins at four different pipeline stages.

### Plugin Insertion Points

```mermaid
graph TB
    PLUGIN["--load-pass-plugin<br/>Load .so/.dylib"]
    PLUGIN --> REGISTER["plugin.registerPassRegistryCallbacks()"]
    
    STAGE1["After FIR Parsing"] --> HIGH["--high-firrtl-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE2["Before HW Lowering"] --> LOW["--low-firrtl-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE3["After HW Lowering"] --> HW["--hw-pass-plugin<br/>Insert passes in MLIR text format"]
    STAGE4["After SV Lowering"] --> SV["--sv-pass-plugin<br/>Insert passes in MLIR text format"]
    
    HIGH --> PARSE1["parsePassPipeline(highFIRRTLPassPlugin, pm)"]
    LOW --> PARSE2["parsePassPipeline(lowFIRRTLPassPlugin, pm)"]
    HW --> PARSE3["parsePassPipeline(hwPassPlugin, pm)"]
    SV --> PARSE4["parsePassPipeline(svPassPlugin, pm)"]
```

**Sources:** [tools/firtool/firtool.cpp:146-171](), [tools/firtool/firtool.cpp:492-527](), [tools/firtool/firtool.cpp:859-870]()

## C API

The firtool library provides a C API for programmatic access, enabling integration with other tools and languages.

### C API Structure

The C API mirrors the C++ API structure with opaque handles and conversion functions:

| C API Function | C++ Implementation | Purpose |
|----------------|-------------------|---------|
| `circtFirtoolOptionsCreateDefault()` | `new FirtoolOptions()` | Create default options |
| `circtFirtoolOptionsDestroy()` | `delete unwrap(options)` | Destroy options |
| `circtFirtoolOptionsSet*()` | `unwrap(options)->set*()` | Configure options |
| `circtFirtoolPopulatePreprocessTransforms()` | `firtool::populatePreprocessTransforms()` | Add preprocessing passes |
| `circtFirtoolPopulateCHIRRTLToLowFIRRTL()` | `firtool::populateCHIRRTLToLowFIRRTL()` | Add CHIRRTL lowering |
| `circtFirtoolPopulateLowFIRRTLToHW()` | `firtool::populateLowFIRRTLToHW()` | Add FIRRTL to HW lowering |
| `circtFirtoolPopulateHWToSV()` | `firtool::populateHWToSV()` | Add HW to SV lowering |
| `circtFirtoolPopulateExportVerilog()` | `firtool::populateExportVerilog()` | Add Verilog export |
| `circtFirtoolPopulateExportSplitVerilog()` | `firtool::populateExportSplitVerilog()` | Add split Verilog export |

**Sources:** [lib/CAPI/Firtool/Firtool.cpp:1-385](), [include/circt-c/Firtool/Firtool.h:1-256]()

### C API Usage Pattern

```mermaid
graph TB
    CREATE["circtFirtoolOptionsCreateDefault()"]
    CREATE --> CONFIGURE["circtFirtoolOptionsSet*()<br/>Configure options"]
    
    CONFIGURE --> PM["Create MlirPassManager"]
    PM --> POP1["circtFirtoolPopulatePreprocessTransforms()"]
    POP1 --> POP2["circtFirtoolPopulateCHIRRTLToLowFIRRTL()"]
    POP2 --> POP3["circtFirtoolPopulateLowFIRRTLToHW()"]
    POP3 --> POP4["circtFirtoolPopulateHWToSV()"]
    POP4 --> POP5["circtFirtoolPopulateExportVerilog()"]
    
    POP5 --> RUN["mlirPassManagerRun()"]
    RUN --> DESTROY["circtFirtoolOptionsDestroy()"]
```

**Sources:** [lib/CAPI/Firtool/Firtool.cpp:324-384]()

## Output Formats

The `firtool` driver supports multiple output formats controlled by command-line flags.

### Output Format Selection

| Format | Flag | Description | Implementation |
|--------|------|-------------|----------------|
| Parse Only | `--parse-only` | FIRRTL after parsing and annotation lowering | Stop after preprocessing |
| IR FIR | `--ir-fir` | FIRRTL dialect after full pipeline | Stop after CHIRRTL lowering |
| IR HW | `--ir-hw` | HW dialect | Stop after FIRRTL to HW lowering |
| IR SV | `--ir-sv` | SV dialect | Stop after HW to SV lowering |
| IR Verilog | `--ir-verilog` | IR after Verilog preparation | Run ExportVerilog but discard output |
| Verilog | `--verilog` (default) | Single SystemVerilog file | `populateExportVerilog()` |
| Split Verilog | `--split-verilog` | Multiple files, one per module | `populateExportSplitVerilog()` |
| BTOR2 | `--btor2` | BTOR2 format for verification | `populateHWToBTOR2()` |
| Disabled | `--disable-output` | No output | Skip output emission |

**Sources:** [tools/firtool/firtool.cpp:173-202](), [tools/firtool/firtool.cpp:541-578]()

### Intermediate IR Dumps

Additional flags control intermediate IR output:

```mermaid
graph LR
    HWOUT["--output-hw-mlir"]
    FINALMLIR["--output-final-mlir"]
    
    HWOUT --> DUMPIR1["DumpIRPass after<br/>populateLowFIRRTLToHW()"]
    FINALMLIR --> FINALIZE["populateFinalizeIR()"]
    FINALIZE --> DUMPIR2["DumpIRPass after<br/>ExportVerilog"]
```

**Sources:** [tools/firtool/firtool.cpp:519-520](), [tools/firtool/firtool.cpp:571-577]()

## Diagnostic Handling

The `firtool` driver provides sophisticated diagnostic handling with multiple output modes.

### Diagnostic Handler Stack

```mermaid
graph TB
    VERIFY{"verifyDiagnostics?"}
    
    VERIFY -->|"No"| REGULAR["Regular diagnostics"]
    VERIFY -->|"Yes"| VERIFIER["Diagnostic verification mode"]
    
    REGULAR --> SOURCEMGR["SourceMgrDiagnosticHandler<br/>Emit to stderr"]
    SOURCEMGR --> FILELOC["FileLineColLocsAsNotesDiagnosticHandler<br/>Attach location notes"]
    FILELOC --> ERRORDUMP["ErrorDiagnosticDumper<br/>JSON output if configured"]
    
    VERIFIER --> VERIFYHANDLER["SourceMgrDiagnosticVerifierHandler<br/>Check against expected-error markers"]
```

**Sources:** [tools/firtool/firtool.cpp:598-623](), [tools/firtool/firtool.cpp:625-699](), [tools/firtool/firtool.cpp:719-731]()

### Error Diagnostics JSON Output

The `--output-error-diagnostics` flag enables JSON export of error diagnostics:

```mermaid
graph LR
    FLAG["--output-error-diagnostics"]
    FLAG --> HANDLER["ErrorDiagnosticDumper"]
    
    HANDLER --> CAPTURE["Capture error diagnostics<br/>convertToJSON()"]
    CAPTURE --> JSON["json::OStream<br/>Array of error objects"]
    
    JSON --> FIELDS["Fields:<br/>- message<br/>- location array<br/>- severity"]
```

**Sources:** [tools/firtool/firtool.cpp:625-699](), [tools/firtool/firtool.cpp:220-223]()

## Threading and Parallelism

The `firtool` driver supports parallel compilation through MLIR's threading infrastructure.

### Thread Pool Configuration

```mermaid
graph TB
    NUMTHREADS["--num-threads N<br/>(alias: -j N)"]
    NUMTHREADS --> STRATEGY["ThreadPoolStrategy =<br/>hardware_concurrency(numThreads)"]
    
    STRATEGY --> PARALLEL["llvm::parallel::strategy"]
    STRATEGY --> POOL["DefaultThreadPool(strategy)"]
    
    POOL --> CONTEXT["MLIRContext with<br/>Threading::DISABLED initially"]
    CONTEXT --> SETPOOL["context.setThreadPool(threadPool)"]
    
    SETPOOL --> PM["PassManager parallelizes<br/>eligible passes"]
```

**Sources:** [tools/firtool/firtool.cpp:301-309](), [tools/firtool/firtool.cpp:916-928]()

## Timing and Performance Measurement

The driver includes comprehensive timing measurement capabilities.

### Timing Infrastructure

```mermaid
graph LR
    TM["DefaultTimingManager tm"]
    TM --> CL["applyDefaultTimingManagerCLOptions(tm)"]
    CL --> ROOT["tm.getRootScope()"]
    
    ROOT --> NESTED["TimingScope nesting<br/>- FIR Parser<br/>- MLIR Parser<br/>- Pass execution<br/>- Output emission"]
    
    NESTED --> REPORT["Timing report to stderr"]
```

**Sources:** [tools/firtool/firtool.cpp:772-774](), [tools/firtool/firtool.cpp:429](), [tools/firtool/firtool.cpp:454]()

---

