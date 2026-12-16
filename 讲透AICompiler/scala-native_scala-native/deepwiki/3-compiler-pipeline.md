<!-- source: DeepWiki mcp.deepwiki.com · repo scala-native/scala-native · page 3 Compiler Pipeline · fetched 2026-11-17 -->

# Compiler Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.sbt](build.sbt)
- [junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala](junit-runtime/src/main/scala/org/junit/internal/InexactComparisonCriteria.scala)
- [nir/src/main/scala/scala/scalanative/nir/Attrs.scala](nir/src/main/scala/scala/scalanative/nir/Attrs.scala)
- [nir/src/main/scala/scala/scalanative/nir/Ops.scala](nir/src/main/scala/scala/scalanative/nir/Ops.scala)
- [nir/src/main/scala/scala/scalanative/nir/Show.scala](nir/src/main/scala/scala/scalanative/nir/Show.scala)
- [nir/src/main/scala/scala/scalanative/nir/Transform.scala](nir/src/main/scala/scala/scalanative/nir/Transform.scala)
- [nir/src/main/scala/scala/scalanative/nir/Types.scala](nir/src/main/scala/scala/scalanative/nir/Types.scala)
- [nir/src/main/scala/scala/scalanative/nir/Vals.scala](nir/src/main/scala/scala/scalanative/nir/Vals.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinaryDeserializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala](nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala)
- [nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala](nir/src/main/scala/scala/scalanative/nir/serialization/Tags.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExports.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenPhase.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativeOptions.scala)
- [nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-2/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNIR.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenNativeExports.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/GenReflectiveInstantisation.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirCodeGen.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirDefinitions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenName.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenType.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenUtil.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirPositions.scala)
- [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala](nscplugin/src/main/scala-3/scala/scalanative/nscplugin/ScalaNativePlugin.scala)
- [project/Deps.scala](project/Deps.scala)
- [project/MyScalaNativePlugin.scala](project/MyScalaNativePlugin.scala)
- [project/build.sbt](project/build.sbt)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePlugin.scala)
- [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala](sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala)
- [scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala](scala-partest/src/main/scala/scala/tools/partest/scalanative/PartestTask.scala)
- [tools/src/main/scala/scala/scalanative/build/Build.scala](tools/src/main/scala/scala/scalanative/build/Build.scala)
- [tools/src/main/scala/scala/scalanative/build/Config.scala](tools/src/main/scala/scala/scalanative/build/Config.scala)
- [tools/src/main/scala/scala/scalanative/build/Discover.scala](tools/src/main/scala/scala/scalanative/build/Discover.scala)
- [tools/src/main/scala/scala/scalanative/build/LLVM.scala](tools/src/main/scala/scala/scalanative/build/LLVM.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala](tools/src/main/scala/scala/scalanative/build/NativeConfig.scala)
- [tools/src/main/scala/scala/scalanative/build/NativeLib.scala](tools/src/main/scala/scala/scalanative/build/NativeLib.scala)
- [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala](tools/src/main/scala/scala/scalanative/build/ScalaNative.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Generate.scala](tools/src/main/scala/scala/scalanative/codegen/Generate.scala)
- [tools/src/main/scala/scala/scalanative/codegen/Lower.scala](tools/src/main/scala/scala/scalanative/codegen/Lower.scala)
- [tools/src/main/scala/scala/scalanative/linker/Infos.scala](tools/src/main/scala/scala/scalanative/linker/Infos.scala)
- [tools/src/main/scala/scala/scalanative/linker/Reach.scala](tools/src/main/scala/scala/scalanative/linker/Reach.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala](unit-tests/native/src/test/scala/scala/scalanative/IssuesTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala](unit-tests/native/src/test/scala/scala/scalanative/reflect/ReflectiveInstantiationTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/StackallocTest.scala)
- [unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala](unit-tests/native/src/test/scala/scala/scalanative/unsafe/ZoneTest.scala)

</details>



## Purpose and Scope

This document provides an overview of the complete Scala Native compilation pipeline, from Scala source code to native executables. It describes the major transformation phases, intermediate representations, and how the components interact to produce native binaries.

For detailed information about specific phases:
- NIR generation from Scala AST: see [3.1](#3.1)
- The NIR type system and serialization: see [3.2](#3.2)
- Reachability analysis and dead code elimination: see [3.3](#3.3)
- Runtime integration and lowering: see [3.4](#3.4)
- LLVM IR generation and native compilation: see [3.5](#3.5)
- Optimization passes: see [3.6](#3.6)

For build system configuration and orchestration: see [2](#2)

## Pipeline Overview

The Scala Native compilation pipeline consists of three major phases:

1. **Frontend (Scala → NIR)**: The `nscplugin` compiler plugin intercepts Scala compilation and generates Native Intermediate Representation (`.nir` files)
2. **Backend (NIR → LLVM IR)**: The `tools` module performs linking, optimization, lowering, and generates LLVM IR
3. **Native Compilation (LLVM IR → Binary)**: The LLVM toolchain compiles IR and native C/C++ sources to object files and links them into the final binary

The pipeline is designed to support incremental compilation through cached `.nir` files and reusable LLVM IR generation.

Sources: [build.sbt:1-48](), [tools/src/main/scala/scala/scalanative/build/Build.scala:1-357](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:1-227]()

## Complete Pipeline Architecture

```mermaid
graph TB
    subgraph "Phase 1: Frontend"
        ScalaSource["Scala Source Code<br/>.scala files"]
        ScalaCompiler["Scala Compiler<br/>scalac"]
        NscPlugin["nscplugin<br/>NirGenExpr, NirGenStat, NirGenType"]
        NIRFiles[".nir Files<br/>BinarySerializer"]
    end
    
    subgraph "Phase 2: NIR Backend"
        Deserialize["BinaryDeserializer<br/>Load .nir files"]
        Reach["Reach Analysis<br/>Dead code elimination"]
        Optimize["Interflow Optimizer<br/>Optional"]
        Lower["Lower Transform<br/>Runtime integration"]
        Generate["Generate Metadata<br/>RTTI, vtables, etc."]
        CodeGen["LLVM IR Generation<br/>CodeGen"]
    end
    
    subgraph "Phase 3: Native Toolchain"
        CompileIR["Compile LLVM IR<br/>clang -c *.ll → *.o"]
        CompileNative["Compile Native Sources<br/>clang -c *.c/*.cpp → *.o"]
        Link["Link Object Files<br/>clang++ *.o → binary"]
        Binary["Native Executable"]
    end
    
    ScalaSource --> ScalaCompiler
    ScalaCompiler --> NscPlugin
    NscPlugin --> NIRFiles
    
    NIRFiles --> Deserialize
    Deserialize --> Reach
    Reach --> Optimize
    Optimize --> Lower
    Lower --> Generate
    Generate --> CodeGen
    
    CodeGen --> CompileIR
    CompileIR --> Link
    CompileNative --> Link
    Link --> Binary
```

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:127-161](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:22-75]()

## Phase 1: Frontend - Scala to NIR

The `nscplugin` is a Scala compiler plugin that runs during the backend phase of Scala compilation. It transforms the Scala Abstract Syntax Tree (AST) into Native Intermediate Representation (NIR), which is then serialized to `.nir` files.

### Key Components

| Component | Purpose | Main Classes |
|-----------|---------|--------------|
| `NirGenStat` | Generates NIR definitions for classes, traits, modules, and methods | `nscplugin.NirGenStat` |
| `NirGenExpr` | Generates NIR instructions for expressions and control flow | `nscplugin.NirGenExpr` |
| `NirGenType` | Converts Scala types to NIR types | `nscplugin.NirGenType` |
| `BinarySerializer` | Serializes NIR to binary `.nir` files | `nir.serialization.BinarySerializer` |

The plugin generates one `.nir` file per Scala compilation unit, containing all definitions from that unit. These files use a multi-section binary format with interning for efficient storage and lazy deserialization.

**Process Flow:**
1. Scala compiler invokes `nscplugin` during backend phase
2. Plugin traverses AST and generates `nir.Defn` objects
3. Definitions are serialized to `.nir` files using `BinarySerializer`
4. `.nir` files are placed in the classpath for consumption by the linker

For detailed information: see [3.1](#3.1) and [3.2](#3.2)

Sources: [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenStat.scala:1-800](), [nscplugin/src/main/scala-3/scala/scalanative/nscplugin/NirGenExpr.scala:1-1500](), [nir/src/main/scala/scala/scalanative/nir/serialization/BinarySerializer.scala:1-300]()

## Phase 2: NIR Backend Processing

The `tools` module processes NIR files to perform linking, optimization, and code generation. This phase operates under a closed-world assumption, meaning it has visibility into all reachable code.

### Reachability Analysis (Linking)

```mermaid
graph LR
    EntryPoints["Entry Points<br/>main, clinit, exports"]
    Loader["ClassLoader<br/>Load .nir from classpath"]
    Reach["Reach Analysis<br/>BFS traversal"]
    Linked["Linked Defns<br/>Closed world"]
    
    EntryPoints --> Reach
    Loader --> Reach
    Reach --> Linked
    
    Reach -->|"Marks reachable"| Methods["Methods"]
    Reach -->|"Resolves"| VirtualCalls["Virtual Calls"]
    Reach -->|"Tracks"| Allocations["Class Allocations"]
```

The `Reach` class performs a breadth-first traversal starting from entry points (e.g., `main` method, class initializers, exported methods). It:
- Loads `.nir` files on-demand using `BinaryDeserializer`
- Resolves method calls including virtual dispatch
- Tracks class allocations and builds type hierarchy information
- Eliminates dead code by only including reachable definitions
- Detects missing symbols and unsupported features

**Key outputs:**
- `ReachabilityAnalysis.Result` containing all reachable definitions
- Type hierarchy information (`infos` map)
- Dynamic method candidates (`dynsigs`, `dynimpls`)
- Service provider discovery results

For detailed information: see [3.3](#3.3)

Sources: [tools/src/main/scala/scala/scalanative/linker/Reach.scala:1-800](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:34-50]()

### Optimization

If optimization is enabled (`config.compilerConfig.optimize == true`), the `Interflow` optimizer performs interprocedural analysis and optimization:
- Inline eligible methods
- Constant propagation and folding
- Dead code elimination at the NIR level
- Devirtualization of method calls

After optimization, the code is re-linked to update reachability information.

For detailed information: see [3.6](#3.6)

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:52-74]()

### Lowering and Runtime Integration

The `Lower` transform converts high-level NIR operations into runtime-aware primitives:

| Transformation | Purpose |
|----------------|---------|
| Null checks | Insert `genGuardNotNull` before pointer dereferences |
| Bounds checks | Insert `genGuardInBounds` for array accesses |
| Virtual dispatch | Lower `Op.Method` to vtable lookups |
| Interface calls | Lower `Op.Dynmethod` to itable lookups |
| Field access | Convert to pointer arithmetic with struct layouts |
| Array operations | Lower to runtime allocation and access functions |
| Monitors | Insert `enterMonitor`/`exitMonitor` calls |
| Stack overflow checks | Add polling for recursive methods (Unix only) |
| GC yield points | Insert safepoints for garbage collection |

The lowering process also handles exception unwinding by generating slow-path blocks for error conditions (null pointer, division by zero, class cast, out of bounds, etc.).

For detailed information: see [3.4](#3.4)

Sources: [tools/src/main/scala/scala/scalanative/codegen/Lower.scala:1-1800]()

### Metadata Generation

The `Generate` phase produces runtime metadata and entry points:

```mermaid
graph TB
    Generate["Generate Phase"]
    
    Generate --> RTTI["Class RTTI<br/>ClassRtti structs"]
    Generate --> VTables["Virtual Tables<br/>Method pointers"]
    Generate --> ITables["Interface Tables<br/>Trait dispatch"]
    Generate --> ModuleArray["Module Array<br/>Static initialization"]
    Generate --> MainStub["Main Entry Point<br/>Initialization logic"]
    
    RTTI --> ClassId["classId: Int"]
    RTTI --> DynMap["dynmap: Ptr"]
    RTTI --> VTablePtr["vtable: Ptr"]
    RTTI --> ITableInfo["itables: Ptr + size"]
```

**Generated components:**
- **Class Metadata (`rtti`)**: Runtime type information structures for each class/trait containing class ID, vtable pointer, itable pointer, and dynamic method map
- **Module Array**: Array of all module instances for initialization
- **Main Stub**: Entry point that initializes runtime, calls static initializers, and invokes user's main method
- **Array Type IDs**: Mapping from array types to runtime IDs for GC scanning

Sources: [tools/src/main/scala/scala/scalanative/codegen/Generate.scala:1-500]()

### LLVM IR Generation

The `CodeGen` phase translates lowered NIR to LLVM IR:

1. Creates LLVM functions for each `nir.Defn.Define`
2. Translates NIR instructions to LLVM instructions
3. Generates debug metadata if source-level debugging is enabled
4. Produces multiple `.ll` files for parallel compilation

The generated LLVM IR includes:
- Function definitions with proper calling conventions
- Struct definitions for class layouts
- Global variables for static data
- Metadata for debugging and optimization

For detailed information: see [3.5](#3.5)

Sources: [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:207-225]()

## Phase 3: Native Compilation and Linking

The final phase uses the LLVM toolchain to compile IR and native sources to machine code.

### Compilation

```mermaid
graph LR
    LLVMFiles[".ll LLVM IR Files"]
    NativeSources["Native Sources<br/>.c, .cpp, .S files"]
    
    ClangIR["clang -c *.ll"]
    ClangNative["clang/clang++ -c *.c/*.cpp"]
    
    ObjectFiles[".o Object Files"]
    
    LLVMFiles --> ClangIR
    NativeSources --> ClangNative
    ClangIR --> ObjectFiles
    ClangNative --> ObjectFiles
```

The `LLVM.compile` function:
- Compiles each `.ll` file to `.o` using `clang`
- Compiles native C/C++ sources from `nativelib`, `clib`, `posixlib`, `windowslib`
- Applies platform-specific flags (optimization level, LTO, sanitizers, target triple)
- Uses incremental compilation (only recompiles if sources changed)

**Key flags:**
- Optimization: `-O0` (debug), `-O2` (fast), `-Oz` (size), `-O3` (full)
- LTO: `-flto=none|thin|full`
- Debug: `-gdwarf-4` (for source-level debugging)
- Platform: `-target` (for cross-compilation)

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:49-128]()

### Linking

The `LLVM.link` function links all object files into the final binary:

**Linker invocation:**
```
clang++ @config_file
```

Where the config file contains:
- All object file paths
- Library dependencies (`-l` flags)
- Linker options (`-Wl,...`)
- Build target flags (executable, static library, dynamic library)
- Output path

**Library dependencies:**
- Platform libraries: `pthread`, `dl`, `m` (Unix), `dbghelp` (Windows)
- GC libraries: Varies by GC type (Boehm, Immix, Commix)
- User-specified links from `@link` annotations

**Build targets:**
- `BuildTarget.Application`: Executable binary
- `BuildTarget.LibraryStatic`: Static library (`.a`)
- `BuildTarget.LibraryDynamic`: Dynamic library (`.so`, `.dylib`, `.dll`)

Sources: [tools/src/main/scala/scala/scalanative/build/LLVM.scala:143-336]()

## Pipeline Entry Points and Configuration

### SBT Plugin Integration

The `ScalaNativePluginInternal` provides SBT tasks that trigger the pipeline:

| Task | Description | Implementation |
|------|-------------|----------------|
| `nativeLink` | Link with user-configured mode | Calls `Build.buildCachedAwait` |
| `nativeLinkReleaseFast` | Link in release-fast mode | Forces `Mode.releaseFast` |
| `nativeLinkReleaseFull` | Link in release-full mode | Forces `Mode.releaseFull` |
| `run` | Link and execute binary | Links then runs with `ProcessBuilder` |

**Configuration flow:**
1. User configures `nativeConfig` in `build.sbt`
2. SBT plugin resolves classpath and main class
3. Plugin invokes `Build.buildCached` with `Config` object
4. Pipeline executes and caches result based on checksum

Sources: [sbt-scala-native/src/main/scala/scala/scalanative/sbtplugin/ScalaNativePluginInternal.scala:137-264]()

### Build Configuration

The `Config` object encapsulates all pipeline settings:

```mermaid
graph TB
    Config["Config"]
    
    Config --> Compiler["compilerConfig<br/>NativeConfig"]
    Config --> Paths["Paths<br/>classPath, workDir, etc."]
    Config --> Entry["Entry Point<br/>mainClass, entries"]
    
    Compiler --> GC["gc: GC<br/>Boehm, Immix, Commix, None"]
    Compiler --> Mode["mode: Mode<br/>debug, release-*"]
    Compiler --> LTO["lto: LTO<br/>none, thin, full"]
    Compiler --> Opts["optimize: Boolean"]
    Compiler --> MT["multithreading: Option[Boolean]"]
```

**Key configuration options:**
- **Garbage Collector**: Determines memory management implementation
- **Mode**: Controls optimization level and debug information
- **LTO**: Link-time optimization strategy
- **Multithreading**: Enable/disable/auto-detect threading support
- **Build Target**: Executable, static library, or dynamic library

Sources: [tools/src/main/scala/scala/scalanative/build/Config.scala:1-200](), [tools/src/main/scala/scala/scalanative/build/NativeConfig.scala:1-300]()

### Build Orchestration

The `Build.build` function orchestrates the complete pipeline:

1. **Validate configuration** (`Validator.validate`)
2. **Link NIR** (`ScalaNative.link`)
   - Load entry points
   - Perform reachability analysis
   - Detect multithreading usage (may re-link if disabled)
3. **Optimize** (`ScalaNative.optimize`) - optional
4. **Generate LLVM IR** (`ScalaNative.codegen`)
5. **Compile** (`Build.compile`)
   - Compile generated IR files
   - Compile native libraries
6. **Link** (`Build.link`)
7. **Post-process** (`Build.postProcess`)
   - Run `dsymutil` for debug symbols (macOS)

The pipeline supports caching via `Build.buildCached` which computes a checksum of the configuration and classpath, skipping compilation if unchanged.

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:35-161](), [tools/src/main/scala/scala/scalanative/build/ScalaNative.scala:22-227]()

## Pipeline Data Flow

```mermaid
graph TB
    subgraph "Artifacts"
        SrcScala["Scala Sources<br/>.scala"]
        SrcNative["Native Sources<br/>.c, .cpp"]
        NIR[".nir Files<br/>Binary format"]
        LLVMIR[".ll Files<br/>LLVM IR"]
        ObjFiles[".o Files<br/>Object code"]
        Binary["Final Binary"]
    end
    
    subgraph "Pipeline Stages"
        Stage1["nscplugin<br/>Scala → NIR"]
        Stage2["tools/linker<br/>NIR → NIR"]
        Stage3["tools/codegen<br/>NIR → LLVM IR"]
        Stage4["clang<br/>IR/C/C++ → .o"]
        Stage5["clang++<br/>.o → binary"]
    end
    
    SrcScala --> Stage1
    Stage1 --> NIR
    NIR --> Stage2
    Stage2 -->|"Linked NIR"| Stage3
    Stage3 --> LLVMIR
    LLVMIR --> Stage4
    SrcNative --> Stage4
    Stage4 --> ObjFiles
    ObjFiles --> Stage5
    Stage5 --> Binary
```

**Key observations:**
- `.nir` files are the primary interchange format between frontend and backend
- The pipeline supports incremental compilation at multiple levels (`.nir` caching, `.o` caching)
- Native C/C++ sources are compiled in parallel with generated LLVM IR
- The closed-world assumption enables aggressive optimization and dead code elimination

Sources: [tools/src/main/scala/scala/scalanative/build/Build.scala:127-200]()

---

