<!-- source: DeepWiki mcp.deepwiki.com · repo soot-oss/soot · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CHANGES](CHANGES)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [background6.gif](background6.gif)
- [credits](credits)
- [eclipse/background6.gif](eclipse/background6.gif)
- [eclipse/different-main.html](eclipse/different-main.html)
- [eclipse/eclipse-plugin-install.html](eclipse/eclipse-plugin-install.html)
- [eclipse/index.html](eclipse/index.html)
- [eclipse/soot-eclipse-plugin-howto.html](eclipse/soot-eclipse-plugin-howto.html)
- [index.html](index.html)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [soot_download.html](soot_download.html)
- [soot_in_eclipse_howto.html](soot_in_eclipse_howto.html)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)
- [tutorial/pldi03/eclipse-attributes.tex](tutorial/pldi03/eclipse-attributes.tex)

</details>



Soot is a Java optimization framework that provides four intermediate representations for analyzing and transforming Java bytecode: **Jimple** (typed 3-address code), **Shimple** (SSA form), **Baf** (streamlined bytecode), and **Grimp** (aggregated representation for decompilation). It can be used as a standalone tool to optimize or inspect class files, or as a framework to develop optimizations and transformations on Java bytecode.

## Purpose and Capabilities

Soot serves multiple purposes in Java program analysis and transformation:

1. **Multi-Format Input Processing**: Reads Java bytecode (`.class` files), Android applications (`.dex`/`.apk`), Java 9+ modules, and Java source code (`.java`)
2. **Intermediate Representation**: Converts input into Jimple IR, a typed 3-address intermediate representation suitable for optimization and analysis
3. **Program Analysis**: Provides built-in analyses including call graphs, points-to analysis, type inference, and exception analysis
4. **Code Transformation**: Implements a flexible pack-based transformation pipeline with both whole-program and intraprocedural optimizations
5. **Multi-Format Output**: Generates optimized bytecode (`.class`), Jimple files, Android DEX, and decompiled Java source

> **Note**: As of December 2022, Soot has been succeeded by [SootUp](https://soot-oss.github.io/SootUp/), which features a completely overhauled architecture. However, the original Soot continues to be maintained for projects requiring instrumentation capabilities or robust Android support.

Sources: [README.md:4-7](), [README.md:35-43](), [pom.xml:8-10](), [index.html:58-72]()

## Core Architecture

Soot's architecture consists of several interconnected subsystems that handle input processing, program representation, analysis, transformation, and output generation.

### System Architecture

**Overall Data Flow and Key Components**

```mermaid
graph TB
    subgraph "Input Layer"
        JavaSrc["Java Source<br/>.java files"]
        ByteCode["Java Bytecode<br/>.class files"]
        AndroidDex["Android DEX<br/>.dex/.apk"]
        JimpleFiles["Jimple IR Files<br/>.jimple"]
    end
    
    subgraph "Frontend Layer"
        JastAdd["JastAdd Frontend"]
        AsmFrontend["ASM Frontend"]
        Dexpler["Dexpler"]
        JimpleParser["Jimple Parser"]
    end
    
    subgraph "Scene - Program State Manager"
        Scene["soot.Scene"]
        SourceLocator["soot.SourceLocator"]
        SootResolver["soot.SootResolver"]
        SootClass["soot.SootClass<br/>soot.SootMethod<br/>soot.SootField"]
    end
    
    subgraph "Intermediate Representation"
        Jimple["soot.jimple.JimpleBody<br/>Typed 3-address code"]
        Shimple["soot.shimple.ShimpleBody<br/>SSA Form"]
        Baf["soot.baf.BafBody<br/>Bytecode-like"]
        Grimp["soot.grimp.GrimpBody<br/>Aggregated"]
    end
    
    subgraph "Analysis Engine"
        FastHierarchy["soot.FastHierarchy<br/>Type System"]
        CallGraph["soot.jimple.toolkits.callgraph"]
        PointsTo["soot.jimple.spark<br/>Points-to Analysis"]
    end
    
    subgraph "Transformation Pipeline"
        PackManager["soot.PackManager<br/>Pipeline Orchestrator"]
        Packs["Transformation Packs<br/>jb, jtp, wjop, etc."]
        Transforms["Individual Transforms"]
    end
    
    subgraph "Configuration"
        Options["soot.options.Options<br/>XML-driven Config"]
        PhaseOptions["Phase Options"]
    end
    
    subgraph "Output Layer"
        OptimizedClass["Optimized .class"]
        JimpleOut["Jimple Output"]
        DexOut["Android DEX"]
    end
    
    JavaSrc --> JastAdd
    ByteCode --> AsmFrontend
    AndroidDex --> Dexpler
    JimpleFiles --> JimpleParser
    
    JastAdd --> Jimple
    AsmFrontend --> Jimple
    Dexpler --> Jimple
    JimpleParser --> Jimple
    
    SourceLocator -.-> JavaSrc
    SourceLocator -.-> ByteCode
    Scene --> SootClass
    Scene --> SourceLocator
    Scene --> SootResolver
    SootResolver --> SootClass
    
    Jimple --> Scene
    SootClass --> Jimple
    
    Jimple --> FastHierarchy
    Jimple --> CallGraph
    FastHierarchy --> CallGraph
    CallGraph --> PointsTo
    
    Jimple --> PackManager
    PackManager --> Packs
    Packs --> Transforms
    Transforms --> Jimple
    
    Options --> PackManager
    Options --> PhaseOptions
    PhaseOptions --> Packs
    
    FastHierarchy --> Transforms
    CallGraph --> Transforms
    
    Jimple --> Shimple
    Jimple --> Baf
    Jimple --> Grimp
    
    Baf --> OptimizedClass
    Jimple --> JimpleOut
    Jimple --> DexOut
```

The architecture has these key layers:

1. **Input Layer**: Multiple frontends convert different formats to Jimple IR
2. **Scene Management**: `soot.Scene` manages program state, class loading, and resolution
3. **Intermediate Representations**: Four IR variants serve different analysis/transformation needs
4. **Analysis Infrastructure**: Call graphs, points-to analysis, and type hierarchy
5. **Transformation Pipeline**: `soot.PackManager` orchestrates configurable transformation packs
6. **Configuration**: XML-driven options system controls all aspects of Soot's behavior

Sources: [README.md:35-43](), [CHANGES:53-54](), [pom.xml:92-166]()

### Intermediate Representations

Soot provides four distinct intermediate representations, each serving different purposes:

| IR | Description | Purpose | Format |
|----|-------------|---------|--------|
| **Jimple** | Typed 3-address code | Main IR for optimization and analysis | Statements with at most 3 operands |
| **Shimple** | SSA form of Jimple | Simplified data flow analysis with phi nodes | Static Single Assignment form |
| **Grimp** | Aggregated Jimple | Decompilation and code inspection | Expression trees (not 3-address) |
| **Baf** | Streamlined bytecode | Low-level bytecode optimizations | Stack-based like JVM bytecode |

**Key Implementation Classes:**
- Jimple: `soot.jimple.JimpleBody`, `soot.jimple.Stmt`
- Shimple: `soot.shimple.ShimpleBody`, `soot.shimple.PhiExpr`
- Grimp: `soot.grimp.GrimpBody`, `soot.grimp.Grimp`
- Baf: `soot.baf.BafBody`, `soot.baf.Inst`

All intermediate representations share a common abstraction through `soot.Body`, which contains:
- Units (statements/instructions) organized in a `soot.PatchingChain`
- Locals (variables) with type information
- Traps (exception handlers)

Sources: [README.md:37-42](), [index.html:58-72](), [CHANGES:1-7]()

### Class Management and Scene

**Program State Management**

The `soot.Scene` class is Soot's central program state manager, acting as a global registry for classes, types, and method bodies. It coordinates class loading through `soot.SourceLocator` and `soot.SootResolver`.

```mermaid
graph TB
    subgraph "Configuration"
        Options["soot.options.Options"]
        ProcessDir["Process Directories"]
    end
    
    subgraph "Scene - Global Singleton"
        Scene["soot.Scene.v()"]
        ClassRegistry["Class Registry<br/>nameToClass Map"]
        TypeRegistry["Type Registry<br/>RefType Cache"]
        MethodBodies["Active Bodies<br/>JimpleBody Cache"]
    end
    
    subgraph "File Location"
        SourceLocator["soot.SourceLocator"]
        PathCache["Path Type Cache"]
        ArchiveCache["Archive Entry Cache"]
    end
    
    subgraph "Class Providers"
        AsmProvider["AsmClassProvider<br/>.class files"]
        DexProvider["DexClassProvider<br/>.dex files"]
        JimpleProvider["JimpleClassProvider<br/>.jimple files"]
    end
    
    subgraph "Resolution Pipeline"
        SootResolver["soot.SootResolver"]
        ClassSource["ClassSource"]
        ResolvingLevels["Resolution Levels<br/>DANGLING → HIERARCHY<br/>→ SIGNATURES → BODIES"]
    end
    
    subgraph "Program Representation"
        SootClass["soot.SootClass"]
        SootMethod["soot.SootMethod"]
        SootField["soot.SootField"]
        MethodSource["MethodSource<br/>Lazy Body Loading"]
    end
    
    Options --> Scene
    ProcessDir --> Scene
    
    Scene --> ClassRegistry
    Scene --> TypeRegistry
    Scene --> MethodBodies
    
    Scene --> SourceLocator
    
    SourceLocator --> PathCache
    SourceLocator --> ArchiveCache
    SourceLocator --> AsmProvider
    SourceLocator --> DexProvider
    SourceLocator --> JimpleProvider
    
    AsmProvider --> ClassSource
    DexProvider --> ClassSource
    JimpleProvider --> ClassSource
    
    Scene --> SootResolver
    SootResolver --> ClassSource
    SootResolver --> ResolvingLevels
    
    SootResolver --> SootClass
    SootClass --> SootMethod
    SootClass --> SootField
    SootMethod --> MethodSource
    
    SootClass --> ClassRegistry
```

**Scene Responsibilities:**
- Class registry (`nameToClass` map) for all loaded `SootClass` instances
- Type registry for `RefType`, `ArrayType`, and other type caches
- Active method bodies cache for `JimpleBody` instances
- Fast hierarchy for type system queries
- Call graph storage (when constructed)
- Entry point management

**Resolution Levels:**

Classes are loaded incrementally through four resolution levels:
1. **DANGLING**: Class name is known but not yet loaded
2. **HIERARCHY**: Superclass and interfaces are resolved
3. **SIGNATURES**: Method and field signatures are loaded
4. **BODIES**: Method bodies are converted to Jimple IR

Sources: [README.md:124-159](), [Main.java:239]()

### Transformation Pipeline

**Pack-Based Transformation System**

Soot's transformation system is organized around "packs" – collections of related transformations. The `soot.PackManager` orchestrates execution of these packs in a defined order.

```mermaid
graph LR
    subgraph "Pipeline Entry"
        PackManager["soot.PackManager"]
        PackRegistry["Pack Registry"]
    end
    
    subgraph "Body Creation Packs"
        JB["jb Pack<br/>Jimple Body Creation<br/>17 transforms"]
        JJ["jj Pack<br/>Java to Jimple"]
        BB["bb Pack<br/>Baf Body Creation"]
    end
    
    subgraph "Whole-Program Packs"
        WJPP["wjpp Pack<br/>Whole Jimple Preprocessing"]
        CG["cg Pack<br/>Call Graph Construction"]
        WJTP["wjtp Pack<br/>Whole Jimple Transform"]
        WJOP["wjop Pack<br/>Whole Jimple Optimization"]
    end
    
    subgraph "Intraprocedural Packs"
        JTP["jtp Pack<br/>Jimple Transformation"]
        JOP["jop Pack<br/>Jimple Optimization"]
        JAP["jap Pack<br/>Jimple Annotation"]
        BOP["bop Pack<br/>Baf Optimization"]
    end
    
    subgraph "Key Transformations"
        CSE["Common Subexpression<br/>Elimination"]
        CopyProp["Copy Propagator"]
        DeadCode["Dead Assignment<br/>Eliminator"]
        ConstProp["Constant Propagator"]
        Inliner["Static Inliner"]
    end
    
    subgraph "Output Generation"
        Writers["Output Writers"]
        Jasmin["Jasmin<br/>Bytecode Assembly"]
        DexBackend["Dex Backend"]
    end
    
    PackManager --> PackRegistry
    PackRegistry --> JB
    PackRegistry --> JJ
    PackRegistry --> BB
    
    PackRegistry --> WJPP
    PackRegistry --> CG
    PackRegistry --> WJTP
    PackRegistry --> WJOP
    
    PackRegistry --> JTP
    PackRegistry --> JOP
    PackRegistry --> JAP
    PackRegistry --> BOP
    
    JOP --> CSE
    JOP --> CopyProp
    JOP --> DeadCode
    JOP --> ConstProp
    WJOP --> Inliner
    
    PackManager --> Writers
    Writers --> Jasmin
    Writers --> DexBackend
    
    CG -.->|"enables"| WJTP
    CG -.->|"enables"| WJOP
```

**Main Transformation Packs:**

| Pack | Full Name | Level | Purpose |
|------|-----------|-------|---------|
| `jb` | Jimple Body Creation | Body | Initial conversion from bytecode to Jimple (17 transforms) |
| `jj` | Java to Jimple | Body | Convert Java source to Jimple |
| `cg` | Call Graph | Whole-program | Construct call graph for interprocedural analysis |
| `wjpp` | Whole Jimple Pre-processing | Whole-program | Preprocessing before main optimizations |
| `wjtp` | Whole Jimple Transformation | Whole-program | Interprocedural transformations |
| `wjop` | Whole Jimple Optimization | Whole-program | Interprocedural optimizations (inlining, etc.) |
| `jtp` | Jimple Transformation | Intraprocedural | Method-level transformations |
| `jop` | Jimple Optimization | Intraprocedural | Method-level optimizations (CSE, copy prop, etc.) |
| `jap` | Jimple Annotation | Intraprocedural | Add analysis annotations |
| `bb` | Baf Body Creation | Body | Convert Jimple to Baf |
| `bop` | Baf Optimization | Intraprocedural | Optimize Baf representation |

**Pipeline Execution:**

The pipeline has three main levels:
1. **Body Creation**: Converts bytecode/source to Jimple with initial cleanup
2. **Whole-Program**: Performs interprocedural analyses requiring call graph
3. **Intraprocedural**: Optimizes individual method bodies

Sources: [Main.java:242](), [CHANGES:80-85](), [README.md:189-197]()

## Analysis Infrastructure

**Built-in Analysis Frameworks**

Soot provides comprehensive analysis infrastructure for program understanding and optimization:

**1. Call Graph Construction** (`soot.jimple.toolkits.callgraph`)
   - `OnFlyCallGraphBuilder`: Incremental call graph construction
   - Virtual method resolution using `soot.FastHierarchy`
   - Reflection handling with trace-based and type-based models
   - Support for callbacks via VirtualEdgesSummaries (XML-defined)
   - Multiple algorithms: CHA (Class Hierarchy Analysis), RTA (Rapid Type Analysis), VTA (Variable Type Analysis)

**2. Points-to Analysis** (`soot.jimple.spark`)
   - SPARK: Scalable flow-insensitive points-to analysis
   - Pointer Assignment Graph (PAG) representation
   - Context-insensitive (base) and context-sensitive variants
   - Geometric encoding for memory-efficient context sensitivity
   - Demand-driven refinement-based analysis
   - Integration with call graph construction

**3. Type System** (`soot.FastHierarchy`, `soot.jimple.toolkits.typing`)
   - `FastHierarchy`: Interval-based O(1) subtype checking
   - `TypeAssigner`: Fast type inference for Jimple variables
   - Virtual method resolution and interface dispatch
   - Handles Java generics and type parameters

**4. Exception Analysis** (`soot.jimple.toolkits.annotation`)
   - `UnitThrowAnalysis`: Instruction-level exception analysis
   - `DalvikThrowAnalysis`: Android-specific exception handling
   - Nullness analysis for null pointer detection
   - Array bounds check analysis

**5. Data Flow Analysis Framework**
   - Forward and backward flow analysis abstractions
   - Branch-sensitive flow analysis
   - Live variables, reaching definitions, available expressions
   - Dominators and post-dominators

**Key Analysis Classes:**
- Call graphs: `soot.jimple.toolkits.callgraph.CallGraph`, `soot.jimple.toolkits.callgraph.Edge`
- Points-to: `soot.jimple.spark.pag.PAG`, `soot.jimple.spark.sets.PointsToSetInternal`
- Type hierarchy: `soot.FastHierarchy`, `soot.Hierarchy`
- Flow analysis: `soot.toolkits.scalar.ForwardFlowAnalysis`, `soot.toolkits.scalar.BackwardFlowAnalysis`

Sources: [CHANGES:84-93](), [CHANGES:114-119](), [CHANGES:151-172](), [CHANGES:178-184]()

## Configuration System

**XML-Driven Options Architecture**

Soot uses a unique XML-driven code generation approach for its configuration system. The file `soot_options.xml` serves as the single source of truth, from which XSLT transformations generate multiple interfaces.

```mermaid
graph TB
    subgraph "Single Source of Truth"
        XML["src/main/xml/options/<br/>soot_options.xml"]
    end
    
    subgraph "Code Generation"
        XSLT["XSLT Transformations<br/>make-soot-options.xsl<br/>ant-task.xsl<br/>phase_options_dialog.xsl"]
    end
    
    subgraph "Generated Interfaces"
        OptionsClass["soot.options.Options.java<br/>Command-line Parser"]
        AntTask["soot.AntTask.java<br/>Ant Build Task"]
        PhaseDialog["PhaseOptionsDialog.java<br/>Eclipse UI"]
        HTMLDoc["doc/soot_options.html<br/>Documentation"]
    end
    
    subgraph "Runtime Configuration"
        Singleton["Options.v()<br/>Global Singleton"]
        PhaseOptions["Phase Option Map<br/>-p phase opt:val"]
        MainOptions["Main Options<br/>-cp, -d, -f"]
    end
    
    subgraph "Consumers"
        PackManager["soot.PackManager"]
        Scene["soot.Scene"]
        Transforms["Individual Transforms"]
        CallGraphBuilder["Call Graph Builder"]
    end
    
    XML --> XSLT
    XSLT --> OptionsClass
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> HTMLDoc
    
    OptionsClass --> Singleton
    AntTask --> Singleton
    PhaseDialog --> Singleton
    
    Singleton --> PhaseOptions
    Singleton --> MainOptions
    
    Singleton --> PackManager
    Singleton --> Scene
    PhaseOptions --> Transforms
    MainOptions --> CallGraphBuilder
```

This architecture ensures consistency across all interfaces (command-line, Eclipse GUI, Ant task, documentation) by generating them from a single source.

**Configuration Features:**
- Global options for general behavior (classpath, output format, etc.)
- Fine-grained phase-specific options using `-p phase option:value` syntax
- Support for both whole-program (`-w`) and one-at-a-time (`-oaat`) modes
- Configurable verbosity and debugging output
- Integration with IDE plugins

Sources: [pom.xml:92-166](), [Main.java:81-126]()

## Standard Execution Flow

**Main Execution Process**

The standard Soot execution follows this sequence (implemented in `soot.Main`):

1. **Option Processing** ([Main.java:81-126]()):
   - Parse command-line arguments
   - Set configuration via `soot.options.Options.v()`
   - Auto-configure dependent options

2. **Class Loading** ([Main.java:239]()):
   - `Scene.v().loadNecessaryClasses()` loads application and library classes
   - `SootResolver` incrementally resolves classes through resolution levels
   - Classes converted to Jimple IR on demand

3. **Pack Execution** ([Main.java:242]()):
   - `PackManager.v().runPacks()` executes transformation pipeline
   - Body creation packs convert bytecode to Jimple
   - Analysis packs construct call graphs and perform points-to analysis
   - Optimization packs apply transformations
   - Each pack contains multiple transforms that run in sequence

4. **Output Generation** ([Main.java:244]()):
   - `PackManager.v().writeOutput()` generates output files
   - Format determined by `-f` option (jimple, class, dex, etc.)
   - Output directory specified by `-d` option

**Typical Command-Line Usage:**

```bash
# Optimize and output as Jimple
java -jar soot.jar -cp /path/to/classes -process-dir /path/to/app -f jimple -d output

# Whole-program optimization with call graph
java -jar soot.jar -w -cp /path/to/classes -main-class Main -process-dir /path/to/app

# Android DEX processing
java -jar soot.jar -src-prec apk -process-dir app.apk -android-jars /path/to/platforms
```

Sources: [Main.java:224-268](), [README.md:125-128]()

## Java 9+ Module Support

**Module-Aware Scene Extensions**

Soot supports Java 9+ modules through `soot.ModuleScene` and related infrastructure, enabling analysis of modular Java applications while maintaining backward compatibility with classpath-based programs.

**Supported Module Features:**
- **Automatic modules**: Modules automatically created from JARs on the module path
- **Named modules**: Explicit `module-info.class` declarations
- **Exploded modules**: Modules stored as directory structures
- **Modular JAR files**: Standard JAR files with module descriptors
- **Module path resolution**: `ModulePathSourceLocator` for discovering modules

**Key Classes:**
- `soot.ModuleScene`: Extended Scene for module-aware programs
- `soot.ModuleUtil`: Utilities for module operations and validation
- `soot.ModulePathSourceLocator`: Locates classes within module paths
- `soot.SootModuleInfo`: Represents module metadata
- `soot.ModuleRefType`: Module-qualified type references

**Usage Examples:**

```java
// Enable module mode
Options.v().set_soot_modulepath(modulePath);

// Load classes from modules
Map<String, List<String>> map = ModulePathSourceLocator.v()
    .getClassUnderModulePath(modulePath);
for (String module : map.keySet()) {
    for (String klass : map.get(module)) {
        SootClass c = ModuleScene.v().loadClassAndSupport(klass, Optional.of(module));
        c.setApplicationClass();
    }
}

// Must be called after loading
Scene.v().loadNecessaryClasses();
```

**Command-Line Usage:**

```bash
# Module path mode
java -jar soot.jar -pp -soot-modulepath modules/ -process-dir app/

# Mixed classpath for JDK 9+ with virtual filesystem
java -jar soot.jar -cp VIRTUAL_FS_FOR_JDK -process-dir app/
```

**Known Limitations:**
- Anonymous modules (mixing module and class paths) not yet supported
- Multi-module JAR files not yet supported

Sources: [README.md:21-34](), [README.md:125-208]()

## Maven Integration

**Including Soot as a Dependency**

Soot is published to Maven Central and can be included in Maven, Gradle, or other build tools:

```xml
<dependencies>
  <dependency>
    <groupId>org.soot-oss</groupId>
    <artifactId>soot</artifactId>
    <version>4.6.0</version>
  </dependency>
</dependencies>
```

For SNAPSHOT builds from the `develop` branch:

```xml
<repositories>
  <repository>
    <id>sonatype-snapshots</id>
    <url>https://oss.sonatype.org/content/repositories/snapshots</url>
    <releases>
      <enabled>false</enabled>
    </releases>
  </repository>
</repositories>

<dependencies>
  <dependency>
    <groupId>org.soot-oss</groupId>
    <artifactId>soot</artifactId>
    <version>4.7.0-SNAPSHOT</version>
  </dependency>
</dependencies>
```

**Key Dependencies:**

Soot requires these main dependencies (managed automatically by Maven):
- `org.ow2.asm:asm` (version 9.8): JVM bytecode manipulation
- `org.smali:dexlib2` (version 2.5.2): Android DEX file support
- `de.upb.cs.swt:heros` (version 1.2.3): IFDS/IDE dataflow framework
- `org.slf4j:slf4j-api` (version 2.0.16): Logging facade

**Build Requirements:**
- Java 11 or higher for compilation and runtime
- Maven 3.x for building from source

Sources: [README.md:52-93](), [pom.xml:442-581]()

## Integration with Other Tools

Soot integrates with various development environments and tools:

1. **Eclipse Plugin**: Provides a GUI for Soot within Eclipse, including:
   - Visual attribute display
   - Interactive control flow graphs
   - Jimple editor with syntax highlighting
   - Decompilation with Dava

2. **Maven/Gradle Integration**: Soot can be included as a dependency in Maven or Gradle projects:
   ```xml
   <dependency>
     <groupId>org.soot-oss</groupId>
     <artifactId>soot</artifactId>
     <version>4.3.0</version>
   </dependency>
   ```

Sources: [README.md:57-93](), [eclipse/index.html:37-45]()

This overview provides a technical introduction to Soot. For more detailed information on specific components, refer to the other pages in this wiki.

Sources: [README.md:1-124](), [index.html:58-71](), [CHANGES:1-444]()

---

