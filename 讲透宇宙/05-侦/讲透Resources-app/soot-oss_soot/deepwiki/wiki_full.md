# Page: Overview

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

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/generated/singletons/soot/Singletons.java](src/main/generated/singletons/soot/Singletons.java)
- [src/main/java/soot/ArrayType.java](src/main/java/soot/ArrayType.java)
- [src/main/java/soot/ArrayTypeCache.java](src/main/java/soot/ArrayTypeCache.java)
- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/PackManager.java](src/main/java/soot/PackManager.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java](src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java](src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java)
- [src/main/java/soot/toolkits/graph/DominatorsFinder.java](src/main/java/soot/toolkits/graph/DominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java](src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java](src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/main/xml/options/ant-task.xsl](src/main/xml/options/ant-task.xsl)
- [src/main/xml/options/make-soot-options.xsl](src/main/xml/options/make-soot-options.xsl)
- [src/main/xml/singletons/make-singletons.xsl](src/main/xml/singletons/make-singletons.xsl)
- [src/main/xml/singletons/singletons.xml](src/main/xml/singletons/singletons.xml)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)
- [src/test/java/soot/util/backend/SootASMClassWriterTest.java](src/test/java/soot/util/backend/SootASMClassWriterTest.java)

</details>



Soot is a Java optimization and analysis framework that processes Java bytecode, Android DEX files, and Java source code through a flexible pipeline architecture. This page describes Soot's overall architecture, including the main components (Options, Scene, PackManager), data flow from input to output, and the role of intermediate representations.

## 1. High-Level Architecture

Soot's architecture consists of five main layers that process input files through various intermediate representations (IRs) before generating optimized output:

**High-Level Architecture Diagram**

```mermaid
graph TB
    subgraph Input["Input Layer"]
        JavaSrc["Java Source .java"]
        ByteCode["Java Bytecode .class"]
        AndroidDex["Android DEX"]
        JimpleFiles["Jimple Files"]
    end
    
    subgraph Frontend["Frontend Layer"]
        JastAdd["JastAddFrontend"]
        AsmFrontend["AsmClassProvider"]
        Dexpler["DexClassProvider"]
        JimpleParser["JimpleClassProvider"]
    end
    
    subgraph Core["Core Scene Management"]
        Scene["Scene"]
        SourceLocator["SourceLocator"]
        SootResolver["SootResolver"]
        SootClass["SootClass/Method/Field"]
    end
    
    subgraph IR["Intermediate Representation"]
        Jimple["Jimple IR<br/>3-address code"]
        Shimple["Shimple<br/>SSA Form"]
        Baf["Baf<br/>Bytecode-like"]
        Grimp["Grimp<br/>Aggregated"]
    end
    
    subgraph Analysis["Analysis Engine"]
        FastHierarchy["FastHierarchy"]
        CallGraph["OnFlyCallGraphBuilder"]
        PointsTo["Spark/GeometricPTA"]
    end
    
    subgraph Transform["Transformation Pipeline"]
        PackManager["PackManager"]
        Packs["Packs: jb,jtp,jop,wjop"]
        Transforms["Transforms: CSE,CopyProp"]
    end
    
    subgraph Config["Configuration"]
        Options["Options (soot_options.xml)"]
        PhaseOptions["Phase Options"]
        CLI["Command-line Parser"]
    end
    
    subgraph Output["Output Layer"]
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
    CallGraph --> PointsTo
    FastHierarchy --> CallGraph
    
    Jimple --> PackManager
    PackManager --> Packs
    Packs --> Transforms
    Transforms --> Jimple
    
    Options --> PackManager
    Options --> CLI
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

Sources: [src/main/java/soot/Scene.java:88-183](), [src/main/java/soot/PackManager.java:135-339](), [src/main/java/soot/SourceLocator.java:73-301](), [pom.xml:78-175]()

## 2. Core Components

### 2.1 Options System

The `Options` class is Soot's central configuration mechanism, generated from a single XML source file. It controls all aspects of Soot's behavior from input processing to output generation.

**Options System Architecture**

```mermaid
graph TB
    subgraph XML["Single Source of Truth"]
        OptionsXML["soot_options.xml"]
    end
    
    subgraph CodeGen["Code Generation"]
        XSLT["XSLT Transformations<br/>make-soot-options.xsl"]
    end
    
    subgraph Generated["Generated Interfaces"]
        OptionsClass["Options.java"]
        AntTask["AntTask.java"]
        PhaseDialog["PhaseOptionsDialog.java"]
        HTMLDoc["soot_options.html"]
    end
    
    subgraph Runtime["Runtime Configuration"]
        Singleton["Options.v()"]
        PhaseOptions["Phase Option Map"]
        MainOptions["Main Options"]
    end
    
    subgraph Consumers["Configuration Consumers"]
        PackManager["PackManager"]
        Scene["Scene"]
        Transforms["Individual Transforms"]
        CallGraphBuilder["Call Graph Builder"]
    end
    
    OptionsXML --> XSLT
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

Key characteristics:
- XML-driven code generation ensures consistency across all interfaces
- Supports both global options (`-cp`, `-d`, `-f`) and phase-specific options (`-p phase opt:val`)
- Accessed via singleton pattern: `Options.v()`

Sources: [src/main/xml/options/make-soot-options.xsl:1-136](), [pom.xml:109-165](), [src/main/generated/singletons/soot/Singletons.java:93-105]()

### 2.2 Scene and Program State Management

The `Scene` class serves as Soot's central program state manager, maintaining all classes, types, and method bodies during analysis. It acts as a global registry and coordinates between different subsystems.

**Scene and Class Management Architecture**

```mermaid
graph TB
    subgraph Config["Configuration"]
        Options["Options"]
        ProcessDir["Process Directories"]
    end
    
    subgraph SceneCore["Scene - Program State Manager"]
        Scene["Scene.v()"]
        ClassRegistry["nameToClass Map"]
        TypeRegistry["Type Numberer"]
        MethodBodies["Active Bodies Cache"]
    end
    
    subgraph FileLocation["File Location"]
        SourceLocator["SourceLocator"]
        PathCache["Path Type Cache"]
        ArchiveCache["ZIP File Pool"]
    end
    
    subgraph Providers["Class Providers"]
        AsmProvider["AsmClassProvider"]
        DexProvider["DexClassProvider"]
        JimpleProvider["JimpleClassProvider"]
    end
    
    subgraph Resolution["Resolution Pipeline"]
        SootResolver["SootResolver"]
        ClassSource["ClassSource"]
        ResolvingLevels["DANGLING → HIERARCHY<br/>→ SIGNATURES → BODIES"]
    end
    
    subgraph Program["Program Representation"]
        SootClass["SootClass"]
        SootMethod["SootMethod"]
        SootField["SootField"]
        MethodSource["MethodSource"]
    end
    
    subgraph ModuleSupport["Java 9+ Module Support"]
        ModuleScene["ModuleScene"]
        ModulePathSourceLocator["ModulePathSourceLocator"]
        SootModuleResolver["SootModuleResolver"]
        ModuleRefType["ModuleRefType"]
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
    
    Scene -.->|module mode| ModuleScene
    ModuleScene --> ModulePathSourceLocator
    ModuleScene --> SootModuleResolver
    ModuleScene --> ModuleRefType
```

Key responsibilities of `Scene`:
- **Class Registry**: Maintains `nameToClass` map (concurrent hash map) for fast lookups
- **Type System**: Manages type numberer for efficient type operations
- **Class Chains**: Segregates classes into application, library, and phantom chains
- **Analysis Cache**: Stores active analyses (call graph, points-to analysis, hierarchy)
- **Classpath Management**: Coordinates with `SourceLocator` for file discovery

The `SourceLocator` uses sophisticated caching:
- **Path Type Cache**: Determines if path is jar/zip/dex/directory (capacity: 100,000 entries)
- **Archive Entry Cache**: Pools ZIP file handles with soft references
- **Class Provider Chain**: Tries multiple providers based on source precedence

Resolution levels in `SootResolver`:
1. **DANGLING**: Class reference exists but not loaded
2. **HIERARCHY**: Superclass and interfaces resolved
3. **SIGNATURES**: Method/field signatures loaded
4. **BODIES**: Method bodies loaded and converted to IR

Sources: [src/main/java/soot/Scene.java:88-400](), [src/main/java/soot/SourceLocator.java:73-338](), [src/main/java/soot/SootResolver.java:41-246](), [src/main/java/soot/ModuleScene.java:49-150]()

### 2.3 Intermediate Representations

Soot supports four intermediate representations (IRs), each serving different analysis and transformation needs. All input formats converge to Jimple as the central IR.

**Intermediate Representation Conversion Pipeline**

```mermaid
graph LR
    subgraph Inputs["Input Formats"]
        JavaSrc["Java Source"]
        ByteCode["JVM Bytecode"]
        DexBytecode["Dalvik Bytecode"]
    end
    
    subgraph Frontends["Frontend Converters"]
        JastAdd["JastAdd<br/>JimpleBodyBuilder"]
        AsmMethod["AsmMethodSource<br/>Operand Stack Simulation"]
        DexBody["DexBody<br/>30+ Transforms"]
    end
    
    subgraph IRs["Intermediate Representations"]
        Jimple["Jimple<br/>3-address typed"]
        Shimple["Shimple<br/>SSA with Phi"]
        Baf["Baf<br/>Stack-based"]
        Grimp["Grimp<br/>Aggregated"]
    end
    
    subgraph Backends["Output Generation"]
        Jasmin["Jasmin<br/>Bytecode Assembly"]
        DexBackend["DexPrinter<br/>DEX Generation"]
    end
    
    JavaSrc --> JastAdd
    ByteCode --> AsmMethod
    DexBytecode --> DexBody
    
    JastAdd --> Jimple
    AsmMethod --> Jimple
    DexBody --> Jimple
    
    Jimple --> Shimple
    Jimple --> Baf
    Jimple --> Grimp
    
    Baf --> Jasmin
    Jimple --> DexBackend
```

**Jimple** is the primary IR - a typed three-address code that simplifies bytecode by:
- Breaking complex expressions into simple assignments
- Making implicit operations explicit (e.g., type casts)
- Using only 15 statement types
- Representation: `JimpleBody` with `Unit` chains

**Shimple** extends Jimple with SSA (Static Single Assignment):
- Each variable has exactly one definition
- Phi nodes (`PhiExpr`) at control flow merge points
- Simplifies dataflow analysis
- Representation: `ShimpleBody` extends `JimpleBody`

**Baf** is a streamlined bytecode representation:
- Stack-based like JVM bytecode
- Simplified instruction set
- Used as intermediate before Jasmin assembly
- Representation: `BafBody` with stack operations

**Grimp** aggregates Jimple expressions:
- Reconstructs complex expressions from 3-address code
- More readable, closer to source
- Used for decompilation
- Representation: `GrimpBody` with aggregated expressions

| IR | Form | Primary Use | Body Class |
|----|------|-------------|------------|
| Jimple | 3-address typed | Analysis & optimization | `JimpleBody` |
| Shimple | SSA | Dataflow analysis | `ShimpleBody` |
| Baf | Stack-based | Bytecode generation | `BafBody` |
| Grimp | Aggregated | Decompilation | `GrimpBody` |

Sources: [README.md:37-42](), [src/main/java/soot/jimple/JimpleBody.java:1-100](), [src/main/java/soot/shimple/ShimpleBody.java:1-80](), [src/main/java/soot/baf/BafBody.java:1-80](), [src/main/java/soot/grimp/GrimpBody.java:1-80]()

## 3. Class Resolution and Loading

Class resolution is the process of loading a class and its dependencies into Soot. This is mainly handled by the `SootResolver` and `SourceLocator` classes.

```mermaid
graph TD
    input["Input Sources"] --> sourceLocator["SourceLocator"]
    sourceLocator -->|locate class| classProviders["Class Providers"]
    
    classProviders --> asmProvider["AsmClassProvider"]
    classProviders --> jimpleProvider["JimpleClassProvider"]
    classProviders --> javaProvider["JavaClassProvider"]
    classProviders --> dexProvider["DexClassProvider"]
    
    classProviders -->|find| classSource["ClassSource"]
    classSource -->|resolve| sootResolver["SootResolver"]
    
    sootResolver -->|create or get| sootClass["SootClass"]
    sootResolver -->|resolve dependencies| sootResolver
    
    subgraph "Resolution Levels"
        hierarchy["HIERARCHY"]
        signatures["SIGNATURES"]
        bodies["BODIES"]
    end
    
    sootResolver -->|resolve to| hierarchy
    hierarchy -->|resolve to| signatures
    signatures -->|resolve to| bodies
    
    sootClass -->|add to| scene["Scene"]
    
    moduleUtil["ModuleUtil"] -->|module mode?| sourceLocator
    
    subgraph "Module Resolution"
        modulePathSourceLocator["ModulePathSourceLocator"]
        sootModuleResolver["SootModuleResolver"]
        moduleRefType["ModuleRefType"]
    end
    
    sourceLocator --- modulePathSourceLocator
    sootResolver --- sootModuleResolver
```

The resolution process has multiple levels:
1. **HIERARCHY** - Basic class information, superclass, interfaces
2. **SIGNATURES** - Method and field signatures  
3. **BODIES** - Method bodies

Resolution starts from an initial class and recursively resolves dependencies based on the desired level.

Sources: [src/main/java/soot/SootResolver.java:47-180](src/main/java/soot/SootResolver.java:47-180), [src/main/java/soot/SourceLocator.java:74-300](src/main/java/soot/SourceLocator.java:74-300)

## 3. Transformation Pipeline

The `PackManager` orchestrates Soot's transformation pipeline through "packs" - collections of related transformations that execute in a specific order.

**Transformation Pipeline Architecture**

```mermaid
graph LR
    subgraph Entry["Pipeline Entry"]
        PackManager["PackManager"]
        PackRegistry["Pack Registry"]
    end
    
    subgraph BodyCreation["Body Creation Packs"]
        JB["jb Pack<br/>17 transforms"]
        JJ["jj Pack<br/>Java to Jimple"]
        BB["bb Pack<br/>Baf Creation"]
        GB["gb Pack<br/>Grimp Creation"]
    end
    
    subgraph WholeProgram["Whole-Program Packs"]
        WJPP["wjpp Pack<br/>Preprocessing"]
        CG["cg Pack<br/>Call Graph"]
        WJTP["wjtp Pack<br/>Transform"]
        WJOP["wjop Pack<br/>Optimization"]
        WJAP["wjap Pack<br/>Annotation"]
    end
    
    subgraph Intraprocedural["Intraprocedural Packs"]
        JTP["jtp Pack<br/>Transform"]
        JOP["jop Pack<br/>Optimization"]
        JAP["jap Pack<br/>Annotation"]
        SOP["sop Pack<br/>Shimple Opt"]
        BOP["bop Pack<br/>Baf Opt"]
    end
    
    subgraph KeyTransforms["Example Transforms"]
        CSE["CommonSubexpressionEliminator"]
        CopyProp["CopyPropagator"]
        DeadCode["DeadAssignmentEliminator"]
        ConstProp["ConstantPropagatorAndFolder"]
        Inliner["StaticInliner"]
    end
    
    PackManager --> PackRegistry
    PackRegistry --> JB
    PackRegistry --> JJ
    PackRegistry --> BB
    PackRegistry --> GB
    
    PackRegistry --> WJPP
    PackRegistry --> CG
    PackRegistry --> WJTP
    PackRegistry --> WJOP
    PackRegistry --> WJAP
    
    PackRegistry --> JTP
    PackRegistry --> JOP
    PackRegistry --> JAP
    PackRegistry --> SOP
    PackRegistry --> BOP
    
    JOP --> CSE
    JOP --> CopyProp
    JOP --> DeadCode
    JOP --> ConstProp
    WJOP --> Inliner
    
    CG -.->|enables| WJTP
    CG -.->|enables| WJOP
```

### 3.1 Pack Organization

Transformations are organized into three levels:

**Body Creation Packs** (convert to IR and perform initial cleanup):
- `jb`: Jimple body creation with 17 transforms including `LocalSplitter`, `Aggregator`, `TypeAssigner`, `LocalPacker`
- `jj`: Java source to Jimple conversion
- `bb`: Baf body creation
- `gb`: Grimp body creation

**Whole-Program Packs** (require call graph):
- `wjpp`: Whole Jimple preprocessing
- `cg`: Call graph construction (CHA, Spark)
- `wjtp`: Whole Jimple transformations
- `wjop`: Whole Jimple optimizations (inlining)
- `wjap`: Whole Jimple annotations

**Intraprocedural Packs** (per-method optimizations):
- `jtp`: Jimple transformations
- `jop`: Jimple optimizations (CSE, copy propagation, dead code elimination)
- `jap`: Jimple annotations
- `sop`: Shimple optimizations
- `bop`: Baf optimizations

### 3.2 Transform Execution

Each pack maintains a list of transforms that execute sequentially:

```java
Pack p = new BodyPack("jop");
p.add(new Transform("jop.cse", CommonSubexpressionEliminator.v()));
p.add(new Transform("jop.cp", CopyPropagator.v()));
p.add(new Transform("jop.cpf", ConstantPropagatorAndFolder.v()));
p.add(new Transform("jop.dae", DeadAssignmentEliminator.v()));
```

Transform options are configured via phase options: `-p jop.cse on` or `-p jop enabled:false`

Sources: [src/main/java/soot/PackManager.java:135-339](), [src/main/java/soot/Pack.java:1-100](), [src/main/java/soot/Transform.java:1-80]()

## 4. Data Flow Through Soot

### 4.1 Input Processing

Soot accepts multiple input formats, each processed by a specialized frontend:

**Input Format Processing**

| Input Format | ClassProvider | Key Classes | Process |
|-------------|---------------|-------------|---------|
| `.class` files | `AsmClassProvider` | `AsmMethodSource`, `SootClassBuilder` | Simulates JVM operand stack during conversion |
| `.dex/.apk` files | `DexClassProvider` | `DexBody`, `DexTypeResolver` | Applies 30+ transforms to handle Dalvik register-based bytecode |
| `.java` files | `JimpleClassProvider` via JastAdd | `JimpleBodyBuilder` | Full Java 8+ support including lambdas |
| `.jimple` files | `JimpleClassProvider` | `JimpleAST` parser | Direct parsing of Jimple text format |

All frontends produce `JimpleBody` objects that are attached to `SootMethod` instances.

Sources: [src/main/java/soot/asm/AsmMethodSource.java:1-200](), [src/main/java/soot/dexpler/DexBody.java:1-150](), [src/main/java/soot/SourceLocator.java:265-301]()

### 4.2 Typical Execution Flow

The standard Soot execution follows this sequence:

1. **Configuration**: Parse command-line options via `Options.v().parse(args)`
2. **Scene Initialization**: Set classpath/modulepath, entry points
3. **Class Loading**: Load classes via `Scene.v().loadNecessaryClasses()`
4. **Resolution**: Resolve to desired level (HIERARCHY/SIGNATURES/BODIES)
5. **Whole-Program Analysis** (if enabled): 
   - Run `wjpp` pack
   - Build call graph with `cg` pack
   - Run `wjtp`, `wjop`, `wjap` packs
6. **Body Packs**: Run `jtp`, `jop`, `jap` on each method
7. **Output Generation**: Write results via `PackManager.v().writeOutput()`

Sources: [src/main/java/soot/Main.java:1-200](), [src/main/java/soot/PackManager.java:379-516]()

## 5. Java 9+ Module Support

Soot provides first-class support for Java 9+ modules through parallel implementations of core classes.

**Module System Extensions**

```mermaid
graph TB
    subgraph Detection["Module Mode Detection"]
        Options["Options.v()"]
        ModulePath["soot_modulepath option"]
        ModuleUtil["ModuleUtil.module_mode()"]
    end
    
    subgraph Core["Core Module Classes"]
        ModuleScene["ModuleScene extends Scene"]
        ModulePathSourceLocator["ModulePathSourceLocator"]
        SootModuleResolver["SootModuleResolver"]
        ModuleRefType["ModuleRefType extends RefType"]
    end
    
    subgraph Discovery["Module Discovery"]
        JRTFileSystem["jrt:/ Virtual Filesystem"]
        ModulePath2["Module Path Entries"]
        ModuleInfo["module-info.class"]
        AutomaticModule["Automatic Modules"]
    end
    
    subgraph Resolution["Module-Aware Resolution"]
        SootModuleInfo["SootModuleInfo"]
        ExportsPackages["Exported Packages"]
        RequiresModules["Required Modules"]
        ModuleVisibility["Visibility Rules"]
    end
    
    Options --> ModulePath
    ModulePath --> ModuleUtil
    ModuleUtil --> ModuleScene
    ModuleUtil --> ModulePathSourceLocator
    ModuleUtil --> SootModuleResolver
    
    ModuleScene --> ModuleRefType
    ModulePathSourceLocator --> JRTFileSystem
    ModulePathSourceLocator --> ModulePath2
    
    JRTFileSystem --> ModuleInfo
    ModulePath2 --> ModuleInfo
    ModulePath2 --> AutomaticModule
    
    ModuleInfo --> SootModuleInfo
    AutomaticModule --> SootModuleInfo
    
    SootModuleInfo --> ExportsPackages
    SootModuleInfo --> RequiresModules
    ExportsPackages --> ModuleVisibility
    RequiresModules --> ModuleVisibility
```

Key module features:

**Named Modules**: Parse `module-info.class` using `SootModuleInfoBuilder` to extract:
- Module name
- Exported packages (qualified or unqualified)
- Required modules (static, transitive, etc.)

**Automatic Modules**: JAR files without `module-info.class` are treated as automatic modules:
- Module name derived from JAR filename
- All packages automatically exported
- Can access any other module

**Module Path Scanning**: `ModulePathSourceLocator` discovers modules from:
- `jrt:/` virtual filesystem for JDK modules
- Exploded module directories
- Modular JAR files
- Directory of modules

**Visibility Enforcement**: `ModuleUtil.declaringModule()` determines which module exports a class, respecting:
- Package export declarations
- Module requirements (including transitive)
- Qualified exports (to specific modules)

Sources: [src/main/java/soot/ModulePathSourceLocator.java:61-390](), [src/main/java/soot/ModuleScene.java:44-200](), [src/main/java/soot/ModuleUtil.java:50-220](), [src/main/java/soot/asm/SootModuleInfoBuilder.java:1-100](), [README.md:21-34]()

## Summary

The architecture of Soot is designed around a set of core components that work together to provide a flexible framework for Java bytecode analysis and transformation:

| Component | Purpose |
|-----------|---------|
| Scene     | Central manager for classes and types |
| SootResolver | Resolves classes from various sources |
| SourceLocator | Locates and loads class files |
| PackManager | Manages transformation phases |
| Intermediate Representations | Different code representations (Jimple, Shimple, etc.) |
| Module Support | Extensions for Java 9+ modules |

The flow of execution in Soot typically follows this pattern:
1. Configure options (input, output, analyses, transformations)
2. Load and resolve classes to the desired level
3. Build necessary analyses (call graph, points-to analysis)
4. Apply transformations through packs
5. Output the transformed code in the desired format

This architecture provides a solid foundation for program analysis and bytecode manipulation tasks, with extensibility through custom transformations and analyses.

Sources: [src/main/java/soot/Main.java:1-100](src/main/java/soot/Main.java:1-100), [src/main/java/soot/PackManager.java:423-565](src/main/java/soot/PackManager.java:423-565)

---

# Page: Intermediate Representations

# Intermediate Representations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [background6.gif](background6.gif)
- [credits](credits)
- [eclipse/background6.gif](eclipse/background6.gif)
- [eclipse/different-main.html](eclipse/different-main.html)
- [eclipse/eclipse-plugin-install.html](eclipse/eclipse-plugin-install.html)
- [eclipse/index.html](eclipse/index.html)
- [eclipse/soot-eclipse-plugin-howto.html](eclipse/soot-eclipse-plugin-howto.html)
- [index.html](index.html)
- [soot_download.html](soot_download.html)
- [soot_in_eclipse_howto.html](soot_in_eclipse_howto.html)
- [src/main/java/soot/LambdaMetaFactory.java](src/main/java/soot/LambdaMetaFactory.java)
- [src/main/java/soot/Type.java](src/main/java/soot/Type.java)
- [src/main/java/soot/asm/AsmClassSource.java](src/main/java/soot/asm/AsmClassSource.java)
- [src/main/java/soot/asm/AsmMethodSource.java](src/main/java/soot/asm/AsmMethodSource.java)
- [src/main/java/soot/asm/AsmUtil.java](src/main/java/soot/asm/AsmUtil.java)
- [src/main/java/soot/asm/MethodBuilder.java](src/main/java/soot/asm/MethodBuilder.java)
- [src/main/java/soot/asm/Operand.java](src/main/java/soot/asm/Operand.java)
- [src/main/java/soot/asm/SootClassBuilder.java](src/main/java/soot/asm/SootClassBuilder.java)
- [src/main/java/soot/asm/StackFrame.java](src/main/java/soot/asm/StackFrame.java)
- [src/main/java/soot/dexpler/DalvikThrowAnalysis.java](src/main/java/soot/dexpler/DalvikThrowAnalysis.java)
- [src/main/java/soot/dexpler/DexBody.java](src/main/java/soot/dexpler/DexBody.java)
- [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java](src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java)
- [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java](src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java)
- [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java](src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java](src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java](src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java](src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java)
- [src/main/java/soot/tagkit/ArtificialEntityTag.java](src/main/java/soot/tagkit/ArtificialEntityTag.java)
- [src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java](src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java)
- [src/main/java/soot/toDex/StmtVisitor.java](src/main/java/soot/toDex/StmtVisitor.java)
- [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java)
- [src/main/java/soot/toolkits/exceptions/TrapTightener.java](src/main/java/soot/toolkits/exceptions/TrapTightener.java)
- [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java)
- [src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java](src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java)
- [src/main/java/soot/toolkits/scalar/FastColorer.java](src/main/java/soot/toolkits/scalar/FastColorer.java)
- [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java](src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java)
- [src/main/java/soot/toolkits/scalar/LocalPacker.java](src/main/java/soot/toolkits/scalar/LocalPacker.java)
- [src/main/java/soot/toolkits/scalar/LocalSplitter.java](src/main/java/soot/toolkits/scalar/LocalSplitter.java)
- [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java](src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java)
- [src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java](src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java)
- [src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java](src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java)
- [src/test/java/soot/portedtest/Issue1577Test.java](src/test/java/soot/portedtest/Issue1577Test.java)
- [src/test/java/soot/portedtest/LoadResource.java](src/test/java/soot/portedtest/LoadResource.java)
- [src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java](src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java)
- [src/test/resources/ported/Issue1577/g.class](src/test/resources/ported/Issue1577/g.class)
- [src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar](src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar)
- [tutorial/pldi03/eclipse-attributes.tex](tutorial/pldi03/eclipse-attributes.tex)

</details>



This page describes Soot's intermediate representations (IRs) used for analyzing and transforming Java and Android bytecode. Soot provides four distinct IRs, each optimized for different analysis and transformation tasks. For information about how input files are processed and converted to these IRs, see [Input Processing and IR Generation Pipeline](#5). For details on the transformation pipeline that operates on these IRs, see [PackManager and Transformation Pipeline](#3.5).

## Overview of Intermediate Representations

Soot's architecture is built around multiple intermediate representations that serve different purposes in the analysis and transformation workflow:

```mermaid
graph TB
    subgraph "Input Formats"
        JavaSource["Java Source (.java)"]
        JVMBytecode["JVM Bytecode (.class)"]
        DalvikBytecode["Dalvik Bytecode (.dex)"]
    end
    
    subgraph "Core Intermediate Representations"
        Jimple["Jimple<br/>3-address code, typed<br/>Main analysis IR"]
        Shimple["Shimple<br/>SSA form of Jimple<br/>Static Single Assignment"]
        Baf["Baf<br/>Bytecode-like<br/>Stack-based"]
        Grimp["Grimp<br/>Aggregated expressions<br/>Tree-based"]
    end
    
    subgraph "Output Formats"
        ClassFiles["JVM .class files"]
        DexFiles["Dalvik .dex files"]
        JimpleText["Jimple text"]
    end
    
    JavaSource --> Jimple
    JVMBytecode --> Jimple
    DalvikBytecode --> Jimple
    
    Jimple --> Shimple
    Shimple --> Jimple
    
    Jimple --> Baf
    Jimple --> Grimp
    
    Baf --> ClassFiles
    Jimple --> DexFiles
    Jimple --> JimpleText
    
    style Jimple fill:#ffcc99,stroke:#333,stroke-width:3px
```

**Sources:** [index.html:58-72](), [CHANGES:1-7]()

| IR Name | Form | Primary Use Case | Key Properties |
|---------|------|------------------|----------------|
| **Jimple** | 3-address code | Analysis and optimization | Typed, explicit control flow, at most 3 operands per statement |
| **Shimple** | SSA form | Data flow analysis | Static Single Assignment, Phi nodes |
| **Baf** | Stack-based | Low-level optimization | Bytecode-like, closer to JVM execution model |
| **Grimp** | Tree-based | Decompilation | Aggregated expressions, human-readable |

## Jimple: The Primary Intermediate Representation

Jimple is Soot's main intermediate representation and the target for all input format conversions. It is a typed, 3-address code representation where each statement has at most three operands.

### Jimple Structure

A Jimple representation of a method is contained in a `JimpleBody`, which consists of four main components:

```mermaid
graph TB
    JimpleBody["JimpleBody<br/>Method implementation"]
    
    Units["Units<br/>PatchingChain&lt;Unit&gt;<br/>Ordered statements"]
    Locals["Locals<br/>Chain&lt;Local&gt;<br/>Local variables"]
    Traps["Traps<br/>Collection&lt;Trap&gt;<br/>Exception handlers"]
    Stmts["Individual Statements<br/>IdentityStmt, AssignStmt,<br/>InvokeStmt, IfStmt, etc."]
    
    Values["Values<br/>Expressions and References"]
    Immediates["Immediates<br/>Locals and Constants"]
    Exprs["Expressions<br/>BinopExpr, InvokeExpr,<br/>NewExpr, CastExpr, etc."]
    Refs["References<br/>ArrayRef, FieldRef,<br/>InstanceFieldRef, etc."]
    
    JimpleBody --> Units
    JimpleBody --> Locals
    JimpleBody --> Traps
    Units --> Stmts
    
    Stmts --> Values
    Values --> Immediates
    Values --> Exprs
    Values --> Refs
```

**Sources:** [src/main/java/soot/jimple/JimpleBody.java](), [src/main/java/soot/dexpler/DexBody.java:185-189]()

### Jimple Properties

Jimple enforces several invariants that simplify analysis:

1. **3-Address Code**: Each statement uses at most 3 operands
2. **Explicit Types**: All values have explicit types (handled by type resolver)
3. **Normalized Control Flow**: No complex expressions in branch conditions
4. **Explicit Exception Handling**: Try-catch blocks represented as `Trap` objects

Example Jimple code:
```jimple
r0 := @this: MyClass;
i0 := @parameter0: int;
i1 = i0 + 5;
r1 = new java.lang.Object;
specialinvoke r1.<java.lang.Object: void <init>()>();
if i1 > 10 goto label1;
return i1;
label1:
return 0;
```

**Sources:** [index.html:65-67]()

## Conversion to Jimple

Multiple frontend pipelines convert different input formats to Jimple, each with specialized processing:

```mermaid
graph LR
    subgraph "JVM Bytecode Pipeline"
        ClassFile[".class file"]
        AsmMethodSource["AsmMethodSource<br/>src/main/java/soot/asm/"]
        StackSimulation["Operand Stack<br/>Simulation"]
    end
    
    subgraph "Dalvik Bytecode Pipeline"
        DexFile[".dex file"]
        DexBody["DexBody<br/>src/main/java/soot/dexpler/"]
        DexplerTransforms["30+ Transformations<br/>Type resolution,<br/>Local splitting"]
    end
    
    subgraph "Java Source Pipeline"
        JavaFile[".java file"]
        JastAdd["JastAdd Parser<br/>AST Generation"]
        JimpleBodyBuilder["JimpleBodyBuilder<br/>AST to Jimple"]
    end
    
    subgraph "Jimple Representation"
        JimpleBody["JimpleBody<br/>Units, Locals, Traps"]
        TypeResolver["TypeResolver<br/>Fast type inference"]
    end
    
    ClassFile --> AsmMethodSource
    AsmMethodSource --> StackSimulation
    StackSimulation --> JimpleBody
    
    DexFile --> DexBody
    DexBody --> DexplerTransforms
    DexplerTransforms --> JimpleBody
    
    JavaFile --> JastAdd
    JastAdd --> JimpleBodyBuilder
    JimpleBodyBuilder --> JimpleBody
    
    JimpleBody --> TypeResolver
```

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:303-306](), [src/main/java/soot/dexpler/DexBody.java:1-190]()

### ASM Frontend: JVM Bytecode to Jimple

The ASM frontend converts JVM bytecode to Jimple by simulating the JVM's operand stack during translation.

**Key Classes:**
- `AsmMethodSource`: Main entry point for bytecode conversion [src/main/java/soot/asm/AsmMethodSource.java:307]()
- `StackFrame`: Tracks operand stack state during conversion
- `Operand`: Represents values on the simulated stack

The conversion process:
1. Parse bytecode instructions using ASM library
2. Simulate operand stack for each instruction
3. Generate 3-address Jimple statements from stack operations
4. Create local variables for stack slots
5. Build control flow from jump instructions

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1-350](), [src/main/java/soot/asm/SootClassBuilder.java:1-282]()

### Dexpler: Dalvik Bytecode to Jimple

Dexpler converts Android's register-based Dalvik bytecode to Jimple through an extensive transformation pipeline.

**Pipeline Overview:**

```mermaid
graph TD
    DexInstructions["Dalvik Instructions<br/>Register-based"]
    InitialJimple["Initial Jimple<br/>One-to-one conversion"]
    
    LocalSplitter["Local Splitting<br/>Handle register reuse"]
    TypeResolution["Type Resolution<br/>Fast type inference"]
    
    Transformations["30+ Transformations<br/>DexNullTransformer<br/>DexIfTransformer<br/>DexReturnValuePropagator<br/>etc."]
    
    FinalJimple["Final Jimple<br/>Optimized representation"]
    
    DexInstructions --> InitialJimple
    InitialJimple --> LocalSplitter
    LocalSplitter --> TypeResolution
    TypeResolution --> Transformations
    Transformations --> FinalJimple
```

The Dexpler pipeline includes specialized transformations:
- `DexNumTransformer`: Handle numeric type conversions
- `DexNullTransformer`: Insert null checks
- `DexIfTransformer`: Normalize conditional branches
- `DexArrayInitReducer`: Optimize array initialization patterns
- `DexReturnValuePropagator`: Propagate return values

**Sources:** [src/main/java/soot/dexpler/DexBody.java:184-800](), [CHANGES:3-7]()

### Type Resolution in Jimple

After initial conversion to Jimple, type information must be resolved and refined. Soot uses a fast type inference algorithm that assigns concrete types to all local variables.

**Type Resolution Process:**

```mermaid
graph TB
    UnknownTypes["Initial Jimple<br/>Many locals have<br/>UnknownType"]
    
    ConstraintGeneration["Constraint Generation<br/>From statements and uses"]
    
    TypeInference["Type Inference<br/>Fixed-point iteration"]
    
    CastInsertion["Cast Insertion<br/>Add explicit casts<br/>where needed"]
    
    TypePromotion["Type Promotion<br/>Integer1Type → BooleanType<br/>Integer127Type → ByteType<br/>Integer32767Type → ShortType"]
    
    TypedJimple["Fully Typed Jimple<br/>All locals have<br/>concrete types"]
    
    UnknownTypes --> ConstraintGeneration
    ConstraintGeneration --> TypeInference
    TypeInference --> CastInsertion
    CastInsertion --> TypePromotion
    TypePromotion --> TypedJimple
```

**Key Classes:**
- `TypeResolver`: Main type inference algorithm [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:91]()
- `AugEvalFunction`: Evaluates types of expressions [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:98]()
- `BytecodeHierarchy`: Type hierarchy for inference [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java:47]()
- `UseChecker`: Validates type usage [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java:113]()

The type resolver handles special Soot-specific types used during inference:
- `Integer1Type`: Represents boolean values (0 or 1)
- `Integer127Type`: Represents byte values
- `Integer32767Type`: Represents short values
- `WeakObjectType`: Represents reference types with uncertain class

**Sources:** [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:80-230](), [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:1-200]()

## Shimple: SSA Form

Shimple is Soot's Static Single Assignment (SSA) form of Jimple. In SSA form, each local variable is assigned exactly once, with Phi nodes inserted at control flow merge points.

**Key Properties:**
- Each local has a single static definition
- Phi expressions (`PhiExpr`) at control flow joins
- Facilitates certain optimizations and analyses

**Use Cases:**
- Constant propagation
- Dead code elimination
- Loop optimizations
- Program slicing

**Conversion:**
- Jimple → Shimple: Insert Phi nodes at dominance frontiers
- Shimple → Jimple: Remove Phi nodes, introduce new locals

**Sources:** [index.html:68](), [CHANGES:289-290]()

## Baf: Bytecode-like Representation

Baf is a streamlined, stack-based representation similar to JVM bytecode but easier to manipulate than raw bytecode.

**Key Properties:**
- Stack-based execution model (like JVM bytecode)
- Simplified instruction set
- Closer to bytecode output format
- Useful for low-level optimizations

**Use Cases:**
- Peephole optimizations
- Bytecode-level transformations
- Efficient bytecode generation

**Instructions:**
Baf uses instruction objects like `AddInst`, `LoadInst`, `StoreInst`, `InvokeInst` that directly correspond to JVM operations.

**Conversion:**
- Jimple → Baf: Convert 3-address code to stack operations
- Baf → JVM Bytecode: Direct mapping via Jasmin assembler

**Sources:** [index.html:62-64](), [CHANGES:559-563]()

## Grimp: Aggregated Representation

Grimp is an aggregated version of Jimple where expressions are combined into larger tree structures, making it more readable and closer to source code.

**Key Properties:**
- Tree-based expressions (not 3-address code)
- Aggregates multiple operations into single expressions
- More compact than Jimple
- Human-readable

**Use Cases:**
- Decompilation
- Code inspection
- Generating readable output

**Example Comparison:**

Jimple:
```jimple
$i0 = r0.<MyClass: int x>;
$i1 = $i0 + 5;
$i2 = $i1 * 2;
r0.<MyClass: int y> = $i2;
```

Grimp (conceptual):
```grimp
r0.<MyClass: int y> = (r0.<MyClass: int x> + 5) * 2;
```

**Conversion:**
- Jimple → Grimp: Aggregate operations using expression trees
- Process controlled by `Aggregator` transformations

**Sources:** [index.html:69-71](), [CHANGES:585-590]()

## IR Conversion Pipeline

The following table summarizes the conversion paths between IRs:

| From | To | Mechanism | Key Classes |
|------|----|-----------| ------------|
| .class | Jimple | ASM + stack simulation | `AsmMethodSource`, `SootClassBuilder` |
| .dex | Jimple | Dexpler pipeline | `DexBody`, 30+ transformers |
| .java | Jimple | JastAdd AST | `JimpleBodyBuilder` |
| Jimple | Shimple | SSA conversion | `Shimple` factory |
| Shimple | Jimple | Phi removal | - |
| Jimple | Baf | Stack conversion | Baf packs |
| Jimple | Grimp | Expression aggregation | `Aggregator` |
| Baf | .class | Jasmin assembly | `JasminClass` |
| Jimple | .dex | DEX instruction generation | `StmtVisitor` |

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1-350](), [src/main/java/soot/dexpler/DexBody.java:1-800](), [src/main/java/soot/toDex/StmtVisitor.java:116]()

## Type System Details

Soot's type system supports both primitive types and reference types with special handling for type inference:

**Primitive Types:**
- `BooleanType`, `ByteType`, `CharType`, `ShortType`, `IntType`, `LongType`, `FloatType`, `DoubleType`
- Special inference types: `Integer1Type`, `Integer127Type`, `Integer32767Type`

**Reference Types:**
- `RefType`: Class types
- `ArrayType`: Array types with element type and dimensions
- `NullType`: Type of null constant
- `WeakObjectType`: Uncertain reference type during inference

**Type Inference Algorithm:**

The `TypeResolver` performs constraint-based type inference:

1. **Initialization**: All locals start as `UnknownType`
2. **Constraint Generation**: Extract type constraints from statements
3. **Fixed-Point Iteration**: Propagate types until convergence
4. **Cast Insertion**: Add explicit casts where type conversions are needed
5. **Type Promotion**: Convert special types to concrete JVM types

**Sources:** [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:91-230](), [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:98-200]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)

</details>



## Purpose and Scope

The Configuration System is Soot's infrastructure for managing all command-line options, phase-specific settings, and runtime configuration. It uses an XML-driven code generation approach to maintain consistency across multiple interfaces (command-line, Eclipse plugin, Ant tasks) from a single source of truth. This document covers the architecture, code generation process, option types, and runtime access patterns.

For information about the transformation pipeline that consumes these options, see [PackManager and Transformation Pipeline](#3.5). For details on how options control call graph construction, see [Call Graph Construction](#4.1).

## Architecture Overview

Soot's configuration system is based on a unique design where all option definitions live in a single XML file, and XSLT transformations generate multiple interfaces and documentation from this source. This ensures that command-line parsing, Eclipse GUI, Ant integration, and HTML documentation remain synchronized automatically.

**Configuration System Architecture**

```mermaid
graph TB
    XML["soot_options.xml<br/>Single Source of Truth"]
    XSLT["make-soot-options.xsl<br/>XSLT Processor"]
    
    Options["Options.java<br/>CLI Parser"]
    AntTask["AntTask.java<br/>Ant Integration"]
    PhaseDialog["PhaseOptionsDialog.java<br/>Eclipse GUI"]
    HTMLDoc["soot_options.htm<br/>Documentation"]
    PhaseClasses["Phase-Specific Classes<br/>ShimpleOptions.java<br/>SparkOptions.java<br/>CGOptions.java"]
    
    Singleton["Options.v()<br/>Global Singleton"]
    PhaseOpts["PhaseOptions Map<br/>phase → {opt: val}"]
    
    CLI["Command Line"]
    Eclipse["Eclipse Plugin"]
    Ant["Ant Build"]
    API["Programmatic API"]
    
    Consumers["Consumers<br/>PackManager<br/>Scene<br/>Transformers<br/>CallGraphBuilder"]
    
    XML --> XSLT
    XSLT --> Options
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> HTMLDoc
    XSLT --> PhaseClasses
    
    Options --> Singleton
    AntTask --> Singleton
    PhaseDialog --> Singleton
    
    Singleton --> PhaseOpts
    
    CLI --> Options
    Eclipse --> PhaseDialog
    Ant --> AntTask
    API --> Singleton
    
    Singleton --> Consumers
    PhaseOpts --> Consumers
```

Sources: [src/main/xml/options/soot_options.xml:1-10](), [src/main/generated/options/soot/options/Options.java:25-43](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-33](), [src/main/generated/options/soot/AntTask.java:25-37]()

## XML Schema and Source Structure

The `soot_options.xml` file defines all options using a structured schema with different option types. The XML is organized into sections for different categories of options and a separate section for phase options.

**Option Types in XML**

| Option Type | XML Tag | Description | Example |
|-------------|---------|-------------|---------|
| Boolean | `<boolopt>` | True/false flags | `-validate`, `-app` |
| String | `<stropt>` | Arbitrary string values | `-cp <path>`, `-d <dir>` |
| Multi-value | `<multiopt>` | One of predefined values | `-src-prec class\|jimple\|apk` |
| Integer | `<intopt>` | Integer numeric values | `-android-api-version <num>` |
| List | `<listopt>` | Repeated string values | `-process-dir <dir1> -process-dir <dir2>` |
| Phase | `<phaseopt>` | Phase-specific options | `-p jb enabled:true` |

**XML Structure Example**

```mermaid
graph TB
    Root["&lt;options&gt;"]
    Intro["&lt;intro&gt;<br/>Documentation preamble"]
    
    GeneralSec["&lt;section&gt;<br/>General Options"]
    InputSec["&lt;section&gt;<br/>Input Options"]
    OutputSec["&lt;section&gt;<br/>Output Options"]
    
    HelpOpt["&lt;boolopt&gt;<br/>name: Help<br/>alias: h, help"]
    CPOpt["&lt;stropt&gt;<br/>name: Soot Classpath<br/>alias: cp, soot-classpath"]
    SrcPrecOpt["&lt;multiopt&gt;<br/>name: Source Precedence<br/>values: class, jimple, apk"]
    
    PhaseIntro["&lt;phaseintro&gt;<br/>Phase documentation"]
    JBPack["&lt;pack&gt;<br/>name: jb<br/>Jimple Body Creation"]
    JBPhases["&lt;phase&gt; elements<br/>jb.dtr, jb.ese, etc."]
    
    Root --> Intro
    Root --> GeneralSec
    Root --> InputSec
    Root --> OutputSec
    Root --> PhaseIntro
    Root --> JBPack
    
    GeneralSec --> HelpOpt
    InputSec --> CPOpt
    InputSec --> SrcPrecOpt
    JBPack --> JBPhases
```

Sources: [src/main/xml/options/soot_options.xml:1-118](), [src/main/xml/options/soot_options.xml:221-410]()

Each option definition in the XML includes:
- **Name**: Full descriptive name
- **Aliases**: Short command-line flags
- **Description**: `<short_desc>` and `<long_desc>` for documentation
- **Default value**: For options with defaults
- **Allowed values**: For multi-value options

Sources: [src/main/xml/options/soot_options.xml:223-231](), [src/main/xml/options/soot_options.xml:414-454]()

## Code Generation Process

The XSLT stylesheet `make-soot-options.xsl` transforms the XML into multiple Java classes and HTML documentation. Each generated file has a comment indicating it is auto-generated and should not be manually edited.

**Generated Artifacts**

```mermaid
graph LR
    XML["soot_options.xml"]
    XSLT["XSLT Transform<br/>make-soot-options.xsl"]
    
    Options["Options.java<br/>Command-line parser<br/>Field declarations<br/>parse() method"]
    
    OptionsBase["OptionsBase.java<br/>Field storage<br/>Getters/setters"]
    
    AntTask["AntTask.java<br/>Ant task properties<br/>execute() method"]
    
    PhaseDialog["PhaseOptionsDialog.java<br/>SWT widgets<br/>Dialog layout<br/>Event handlers"]
    
    PhaseClasses["Phase Option Classes<br/>ShimpleOptions.java<br/>SparkOptions.java<br/>CGOptions.java"]
    
    HTMLDoc["soot_options.htm<br/>HTML documentation<br/>Tables and examples"]
    
    XML --> XSLT
    XSLT --> Options
    XSLT --> OptionsBase
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> PhaseClasses
    XSLT --> HTMLDoc
```

Sources: [src/main/generated/options/soot/options/Options.java:25](), [src/main/generated/options/soot/AntTask.java:25](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19]()

### Generated Options.java Structure

The `Options.java` class contains:

1. **Constants for multi-value options**: Integer constants representing each allowed value
   ```java
   public static final int src_prec_class = 1;
   public static final int src_prec_jimple = 3;
   public static final int src_prec_apk = 4;
   ```

2. **Singleton accessor**: Returns the global Options instance
   ```java
   public static Options v() {
       return G.v().soot_options_Options();
   }
   ```

3. **Parse method**: Processes command-line arguments, handling option aliases and validation

Sources: [src/main/generated/options/soot/options/Options.java:36-43](), [src/main/generated/options/soot/options/Options.java:45-122](), [src/main/generated/options/soot/options/Options.java:125-463]()

### Generated PhaseOptionsDialog.java Structure

The Eclipse plugin dialog is generated with:

1. **Widget creation methods**: One method per phase/section creating SWT UI components
2. **Enable group management**: Tracks dependencies between phase options
3. **Radio group initialization**: For mutually exclusive options (e.g., call graph algorithms)
4. **Event handlers**: Selection listeners for checkbox/radio interactions

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:54-171](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:173-201](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:203-647]()

## Option Categories

Soot options are organized into nine main sections, each addressing different aspects of Soot's operation.

**Main Option Sections**

| Section | Purpose | Key Options |
|---------|---------|-------------|
| General Options | Basic operational flags | `-help`, `-verbose`, `-app`, `-whole-program`, `-validate` |
| Input Options | Classpath and source location | `-cp`, `-soot-modulepath`, `-process-dir`, `-src-prec` |
| Output Options | Output format and location | `-d`, `-f`, `-output-format`, `-xml-attributes` |
| Processing Options | Analysis and transformation control | `-optimize`, `-whole-optimize`, `-via-shimple` |
| Application Mode | Application vs library class designation | `-include`, `-exclude`, `-dynamic-class` |
| Input Attribute | Bytecode attribute handling | `-keep-line-number`, `-keep-offset` |
| Output Attribute | Output attribute generation | `-write-local-annotations` |
| Annotation Options | Enable annotation passes | `-annot-purity`, `-annot-nullpointer` |
| Miscellaneous | Timing and debugging | `-time`, `-subtract-gc` |

Sources: [doc/soot_options.htm:446-526](), [doc/soot_options.htm:527-691](), [doc/soot_options.htm:692-1041]()

### Common Options Examples

**Input Options**:
- `-cp <path>`: Set classpath for finding classes
- `-process-dir <dir>`: Process all classes in directory
- `-src-prec class|jimple|apk`: Set source file precedence

**Output Options**:
- `-d <dir>`: Output directory
- `-f jimple|class|dex`: Output format
- `-output-jar`: Package output in JAR

**Mode Options**:
- `-app`: Application mode (analyze all referenced classes)
- `-w`: Whole-program mode (build call graph)
- `-validate`: Enable internal validation

Sources: [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:393-463](), [src/main/generated/options/soot/options/Options.java:527-541]()

## Phase Option System

Phase options provide fine-grained control over individual transformation passes. The syntax is `-p <phase> <option>:<value>`, where multiple option-value pairs can be comma-separated.

**Phase Option Syntax Examples**

```bash
# Enable original names in Jimple body creation
java -jar soot.jar -p jb use-original-names:true MyClass

# Configure Spark points-to analysis
java -jar soot.jar -p cg.spark verbose:true,on-fly-cg:true MyClass

# Multiple phases
java -jar soot.jar -p jb enabled:true -p jop enabled:true MyClass

# Comma-separated options
java -jar soot.jar -p wjop.si enabled:true,max-inlinee-size:5000 MyClass
```

Sources: [doc/soot_options.htm:119-150](), [src/main/xml/options/soot_options.xml:119-180]()

### Hierarchical Phase Structure

Soot's transformation pipeline is organized into packs (phases) and sub-phases. Each pack represents a collection of related transformations executed in sequence.

**Pack and Phase Hierarchy**

```mermaid
graph TB
    subgraph "Body Creation Packs"
        jb["jb<br/>Jimple Body Creation"]
        jb_dtr["jb.dtr<br/>Duplicate Trap Remover"]
        jb_tr["jb.tr<br/>Type Resolver"]
        jb_cp["jb.cp<br/>Copy Propagator"]
        jb_dae["jb.dae<br/>Dead Assignment Eliminator"]
        
        jb --> jb_dtr
        jb --> jb_tr
        jb --> jb_cp
        jb --> jb_dae
    end
    
    subgraph "Whole-Program Packs"
        cg["cg<br/>Call Graph Constructor"]
        cg_cha["cg.cha<br/>Class Hierarchy Analysis"]
        cg_spark["cg.spark<br/>Spark Points-to Analysis"]
        cg_paddle["cg.paddle<br/>Paddle Analysis"]
        
        wjtp["wjtp<br/>Whole Jimple Transform"]
        wjop["wjop<br/>Whole Jimple Optimize"]
        wjop_smb["wjop.smb<br/>Static Method Binder"]
        wjop_si["wjop.si<br/>Static Inliner"]
        
        cg --> cg_cha
        cg --> cg_spark
        cg --> cg_paddle
        
        wjop --> wjop_smb
        wjop --> wjop_si
    end
    
    subgraph "Intraprocedural Packs"
        jop["jop<br/>Jimple Optimization"]
        jop_cse["jop.cse<br/>Common Subexpression Elim"]
        jop_cp["jop.cp<br/>Copy Propagator"]
        jop_dae["jop.dae<br/>Dead Assignment Elim"]
        
        jap["jap<br/>Jimple Annotation"]
        jap_npc["jap.npc<br/>Null Pointer Checker"]
        jap_abc["jap.abc<br/>Array Bounds Checker"]
        
        jop --> jop_cse
        jop --> jop_cp
        jop --> jop_dae
        
        jap --> jap_npc
        jap --> jap_abc
    end
```

Sources: [doc/soot_options.htm:29-66](), [doc/soot_options.htm:105-151](), [doc/soot_options.htm:164-230]()

### Phase-Specific Option Classes

For major phases with complex options (like Spark and Shimple), Soot generates dedicated option classes that provide typed access to phase options.

**SparkOptions.java Example**

The `SparkOptions` class provides typed accessors for Spark's 40+ configuration options:

- `vta()`: Variable Type Analysis mode (boolean)
- `rta()`: Rapid Type Analysis mode (boolean)
- `on_fly_cg()`: Build call graph on-the-fly (boolean)
- `set_impl()`: Points-to set implementation (multi-value: hash, hybrid, array, etc.)
- `propagator()`: Propagation algorithm (multi-value: iter, worklist, cycle, merge, etc.)

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:29-93](), [src/main/generated/options/soot/options/CGGOptions.java:29-53](), [src/main/generated/options/soot/options/AETOptions.java:29-65]()

### Universal Phase Options

Every phase and sub-phase accepts the `enabled` option to control execution:

```bash
# Disable type resolution in Jimple body creation
java -jar soot.jar -p jb.tr enabled:false MyClass

# Explicitly enable a phase (implicitly enabled when any option is set)
java -jar soot.jar -p jop enabled:true MyClass

# Shorthand: "on" and "off" aliases
java -jar soot.jar -p jop on MyClass
java -jar soot.jar -p jb.tr off MyClass
```

Sources: [src/main/xml/options/soot_options.xml:182-188]()

## Runtime Configuration Access

At runtime, all configuration is accessed through the `Options` singleton. The singleton is initialized when Soot starts and populated by parsing command-line arguments or programmatic API calls.

**Runtime Access Pattern**

```mermaid
graph TB
    Input["Configuration Input<br/>CLI args / API calls"]
    
    Parse["Options.parse(String[] argv)<br/>Processes arguments"]
    
    Singleton["Options.v()<br/>G.v().soot_options_Options()"]
    
    Fields["Option Fields<br/>soot_classpath<br/>output_dir<br/>output_format<br/>app, whole_program"]
    
    PhaseMap["Phase Option Storage<br/>Map&lt;String, Map&lt;String, String&gt;&gt;<br/>pack.phase → {opt: val}"]
    
    Consumers["Consumers"]
    Scene["Scene<br/>uses classpath, app mode"]
    PackMgr["PackManager<br/>uses phase options"]
    Transform["Individual Transforms<br/>query phase options"]
    
    Input --> Parse
    Parse --> Singleton
    Singleton --> Fields
    Singleton --> PhaseMap
    
    Fields --> Scene
    PhaseMap --> PackMgr
    PhaseMap --> Transform
    
    Consumers --> Scene
    Consumers --> PackMgr
    Consumers --> Transform
```

Sources: [src/main/generated/options/soot/options/Options.java:36-43](), [src/main/generated/options/soot/options/Options.java:125-131]()

### Accessing Main Options

Main options are stored as fields in `Options` and accessed directly:

```java
// Check if application mode is enabled
if (Options.v().app()) {
    // Process as application class
}

// Get classpath
String classpath = Options.v().soot_classpath();

// Check output format (multi-value option)
int format = Options.v().output_format();
if (format == Options.output_format_jimple) {
    // Output Jimple
}
```

Sources: [src/main/generated/options/soot/options/Options.java:186-189](), [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:543-563]()

### Accessing Phase Options

Phase options are retrieved using `PhaseOptions.getString()` and related methods. Transformations typically receive their options as a `Map<String, String>` parameter:

```java
// In a transformer's internalTransform method
protected void internalTransform(String phaseName, Map<String, String> options) {
    // Boolean option
    boolean enabled = PhaseOptions.getBoolean(options, "enabled");
    
    // String option
    String mode = PhaseOptions.getString(options, "mode");
    
    // Integer option
    int threshold = PhaseOptions.getInt(options, "threshold");
}
```

Type-safe access using generated option classes:

```java
// Access Shimple options type-safely
ShimpleOptions opts = new ShimpleOptions(options);
if (opts.node_elim_opt()) {
    // Apply node elimination optimization
}
boolean useStandardNames = opts.standard_local_names();
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:32-91]()

## Integration Interfaces

The configuration system provides four primary interfaces for setting options, all generated from the same XML source to maintain consistency.

### Command-Line Interface

The `Options.java` class parses command-line arguments in `parse(String[] argv)`. It handles:

1. **Option aliases**: Maps short and long forms (e.g., `-h` and `-help`)
2. **Value extraction**: For options requiring arguments
3. **Validation**: Checks for duplicate values and valid multi-value choices
4. **Class names**: Non-option arguments are treated as target classes

**Command-Line Parsing Flow**

```mermaid
graph TB
    Args["String[] argv"]
    Parse["Options.parse(argv)"]
    
    CheckDash["Starts with '-'?"]
    AddClass["Add to classes list"]
    StripDash["Strip leading '-'"]
    
    MatchOpt["Match against<br/>option aliases"]
    
    BoolOpt["Boolean option<br/>Set field = true"]
    
    HasValue["Has next arg?"]
    GetValue["Extract value"]
    ValidateValue["Validate value<br/>(for multi-value opts)"]
    StoreValue["Store in field"]
    
    PhaseOpt["Phase option '-p'<br/>Extract phase and opts"]
    StorePhase["Add to phaseOptions map"]
    
    Args --> Parse
    Parse --> CheckDash
    CheckDash -->|No| AddClass
    CheckDash -->|Yes| StripDash
    StripDash --> MatchOpt
    
    MatchOpt -->|Boolean| BoolOpt
    MatchOpt -->|String/Multi/Int| HasValue
    MatchOpt -->|Phase '-p'| PhaseOpt
    
    HasValue --> GetValue
    GetValue --> ValidateValue
    ValidateValue --> StoreValue
    
    PhaseOpt --> StorePhase
```

Sources: [src/main/generated/options/soot/options/Options.java:125-147](), [src/main/generated/options/soot/options/Options.java:144-168](), [src/main/generated/options/soot/options/Options.java:226-242](), [src/main/generated/options/soot/options/Options.java:393-463]()

### Eclipse Plugin Interface

The `PhaseOptionsDialog` class creates an interactive GUI dialog in Eclipse with:

1. **Tree navigation**: Hierarchical view of option sections and phases
2. **Widget-based input**: Checkboxes for booleans, text fields for strings, combo boxes for multi-values
3. **Enable groups**: Automatically enable/disable dependent options
4. **Radio groups**: For mutually exclusive choices (e.g., call graph algorithms)

The dialog is generated with hundreds of widget creation methods like:

```java
protected void initializePageContainer() {
    Composite General_OptionsChild = General_OptionsCreate(getPageContainer());
    Composite Input_OptionsChild = Input_OptionsCreate(getPageContainer());
    Composite jbChild = jbCreate(getPageContainer());
    Composite cgChild = cgCreate(getPageContainer());
    // ... many more composites for each section
    
    addOtherPages(getPageContainer());
    initializeRadioGroups();
    initializeEnableGroups();
}
```

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:44-171](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:173-201](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:203-647]()

### Ant Task Interface

The `AntTask` class enables Soot invocation from Ant build scripts. It extends `MatchingTask` and provides:

1. **Setter methods**: One for each option (e.g., `sethelp()`, `setsoot_classpath()`)
2. **Path handling**: For multi-value path options like `process_dir`
3. **Phase option objects**: Nested classes for phase-specific configuration
4. **Execute method**: Converts Ant properties to command-line arguments and invokes `soot.Main`

**Ant Usage Example**:

```xml
<taskdef name="soot" classname="soot.AntTask">
    <classpath>
        <pathelement location="sootclasses.jar"/>
    </classpath>
</taskdef>

<soot verbose="true" 
      app="true"
      soot_classpath="${java.class.path}"
      output_dir="sootOutput">
    <process_dir dir="${build.dir}"/>
</soot>
```

Sources: [src/main/generated/options/soot/AntTask.java:37-113](), [src/main/generated/options/soot/AntTask.java:115-242](), [src/main/generated/options/soot/AntTask.java:684-749]()

### Programmatic API Interface

Options can be set directly via the singleton without parsing command-line arguments:

```java
// Set options programmatically
Options.v().set_soot_classpath(System.getProperty("java.class.path"));
Options.v().set_output_dir("./output");
Options.v().set_output_format(Options.output_format_jimple);
Options.v().set_whole_program(true);
Options.v().set_app(true);

// Set phase options
PhaseOptions.v().setPhaseOption("jb", "use-original-names:true");
PhaseOptions.v().setPhaseOption("cg.spark", "on-fly-cg:true,verbose:true");

// Add classes to process
Options.v().classes().add("com.example.MyClass");

// Run Soot
soot.Main.main(new String[0]);
```

The `OptionsBase` class (base class of `Options`) provides setter methods for all fields, following the naming convention `set_<field_name>()`.

Sources: [src/main/generated/options/soot/options/Options.java:36-43]()

## Option Validation and Error Handling

The configuration system performs several types of validation:

1. **Missing required values**: Options requiring arguments check `hasMoreOptions()` before extracting values
2. **Duplicate values**: String and path options reject duplicate specifications
3. **Invalid multi-values**: Multi-value options validate against allowed choices
4. **Type checking**: Integer options parse and validate numeric strings

**Validation Example from parse() method**:

```java
// Check for missing value
if (!hasMoreOptions()) {
    G.v().out.println("No value given for option -" + option);
    return false;
}

// Check for duplicate
if (!soot_classpath.isEmpty()) {
    G.v().out.println("Duplicate values " + soot_classpath + 
                      " and " + value + " for option -" + option);
    return false;
}

// Validate multi-value choice
if (src_prec != 0 && src_prec != src_prec_class) {
    G.v().out.println("Multiple values given for option " + option);
    return false;
}
```

Sources: [src/main/generated/options/soot/options/Options.java:159-168](), [src/main/generated/options/soot/options/Options.java:230-242](), [src/main/generated/options/soot/options/Options.java:407-420]()

## Summary

Soot's Configuration System achieves maintainability through XML-driven code generation:

- **Single Source**: `soot_options.xml` defines all options once
- **Multiple Interfaces**: CLI, Eclipse, Ant, and API all stay synchronized
- **Type Safety**: Generated constants and classes provide compile-time checking
- **Hierarchical Organization**: Main options and phase-specific options are cleanly separated
- **Runtime Access**: Global singleton pattern with both field-based and map-based retrieval

This architecture ensures that adding new options or modifying existing ones requires changes in only one place, with all interfaces automatically updated through the build process.

---

# Page: Options System Architecture

# Options System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)

</details>



## Purpose and Scope

This document details the Options System Architecture in Soot, which provides a unified, XML-driven code generation system for managing configuration options. The system uses `soot_options.xml` as a single source of truth to automatically generate command-line parsers, Eclipse UI dialogs, Ant tasks, and HTML documentation. For information about specific command-line options and their usage, see [Command-Line Options](#2.2). For details on configuring transformation phases, see [Phase Options](#2.3).

## Overview

The Options System is built around a code generation architecture that transforms a single XML specification into multiple target artifacts. This design ensures consistency across all user-facing interfaces (command-line, Eclipse plugin, Ant tasks) and automatically keeps documentation synchronized with implementation.

**Key Components:**

| Component | Location | Role |
|-----------|----------|------|
| `soot_options.xml` | `src/main/xml/options/soot_options.xml` | Single source of truth defining all options |
| XSLT Transformations | Build-time processing | Generates code from XML |
| `Options.java` | `src/main/generated/options/soot/options/Options.java` | Command-line parser |
| `AntTask.java` | `src/main/generated/options/soot/AntTask.java` | Ant build task interface |
| `PhaseOptionsDialog.java` | `eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java` | Eclipse UI dialogs |
| `soot_options.htm` | `doc/soot_options.htm` | HTML documentation |
| Phase-specific options | `src/main/generated/options/soot/options/*Options.java` | Type-safe option accessors |

Sources: [src/main/xml/options/soot_options.xml:1-10](), [src/main/generated/options/soot/options/Options.java:1-43](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-32]()

## Architecture Diagram: Code Generation Flow

```mermaid
graph TB
    subgraph "Single Source of Truth"
        XML["soot_options.xml<br/>(src/main/xml/options/)"]
    end
    
    subgraph "Build-Time Code Generation"
        XSLT["XSLT Transformations<br/>make-soot-options.xsl"]
    end
    
    subgraph "Generated Artifacts"
        OptionsJava["Options.java<br/>Command-line Parser"]
        AntTask["AntTask.java<br/>Ant Build Task"]
        PhaseDialog["PhaseOptionsDialog.java<br/>Eclipse UI Dialogs"]
        HTMLDoc["soot_options.htm<br/>Documentation"]
        PhaseOptions["Phase-Specific Classes<br/>ShimpleOptions.java<br/>SparkOptions.java<br/>CGOptions.java"]
    end
    
    subgraph "Runtime System"
        Singleton["Options.v()<br/>Global Singleton"]
        PhaseOptsMap["PhaseOptions Map<br/>-p phase opt:val"]
        MainOpts["Main Options<br/>Fields & Methods"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line<br/>java -jar soot.jar"]
        Eclipse["Eclipse Plugin<br/>GUI Dialogs"]
        AntBuild["Ant Build<br/>build.xml"]
        API["Programmatic API<br/>Direct Field Access"]
    end
    
    subgraph "Consumers"
        PackManager["PackManager"]
        Scene["Scene"]
        Transforms["Individual Transforms"]
        CallGraphBuilder["CallGraphBuilder"]
    end
    
    XML --> XSLT
    XSLT --> OptionsJava
    XSLT --> AntTask
    XSLT --> PhaseDialog
    XSLT --> HTMLDoc
    XSLT --> PhaseOptions
    
    OptionsJava --> Singleton
    AntTask --> Singleton
    PhaseDialog --> Singleton
    PhaseOptions --> Singleton
    
    Singleton --> PhaseOptsMap
    Singleton --> MainOpts
    
    CLI --> OptionsJava
    Eclipse --> PhaseDialog
    AntBuild --> AntTask
    API --> Singleton
    
    Singleton --> PackManager
    Singleton --> Scene
    PhaseOptsMap --> Transforms
    MainOpts --> CallGraphBuilder
```

Sources: [src/main/xml/options/soot_options.xml:1-520](), [src/main/generated/options/soot/options/Options.java:25-43](), [src/main/generated/options/soot/AntTask.java:25-37]()

## Single Source of Truth: soot_options.xml

The `soot_options.xml` file defines all Soot options in a structured XML format. This file is the authoritative specification from which all option-related code and documentation is generated.

**XML Structure:**

```mermaid
graph TB
    Root["&lt;options&gt;<br/>Root Element"]
    
    Intro["&lt;intro&gt;<br/>General Documentation"]
    PhaseIntro["&lt;phaseintro&gt;<br/>Phase System Doc"]
    
    Sections["&lt;section&gt;<br/>Option Sections"]
    Phases["&lt;phase&gt;<br/>Transformation Phases"]
    
    GeneralOpts["General Options<br/>-help, -version, -verbose"]
    InputOpts["Input Options<br/>-cp, -src-prec, -process-dir"]
    OutputOpts["Output Options<br/>-d, -f, -output-format"]
    ProcessOpts["Processing Options<br/>-optimize, -whole-optimize"]
    
    JBPhase["jb Pack<br/>Jimple Body Creation"]
    CGPhase["cg Pack<br/>Call Graph Construction"]
    JOPPhase["jop Pack<br/>Jimple Optimization"]
    
    SubPhases["Sub-phases<br/>jb.tr, jb.dae, etc"]
    PhaseOpts["Phase Options<br/>enabled, verbose, etc"]
    
    Root --> Intro
    Root --> PhaseIntro
    Root --> Sections
    Root --> Phases
    
    Sections --> GeneralOpts
    Sections --> InputOpts
    Sections --> OutputOpts
    Sections --> ProcessOpts
    
    Phases --> JBPhase
    Phases --> CGPhase
    Phases --> JOPPhase
    
    JBPhase --> SubPhases
    SubPhases --> PhaseOpts
```

Sources: [src/main/xml/options/soot_options.xml:1-520]()

**Option Types Defined in XML:**

| XML Element | Purpose | Example |
|-------------|---------|---------|
| `<boolopt>` | Boolean options | `-verbose`, `-app`, `-validate` |
| `<stropt>` | String options | `-cp <path>`, `-d <dir>` |
| `<intopt>` | Integer options | `-android-api-version <version>` |
| `<multiopt>` | Multi-valued options | `-src-prec <format>`, `-output-format <format>` |
| `<listopt>` | List-valued options | `-process-dir <dir>`, `-phase-help <phase>` |
| `<phaseopt>` | Phase-specific options | Options within `<phase>` elements |

Each option definition includes:
- **Name**: Full descriptive name
- **Alias(es)**: Short command-line aliases (e.g., `-h` for `--help`)
- **Short Description**: Brief one-line explanation
- **Long Description**: Detailed documentation with examples
- **Default Value**: Default if not specified

Sources: [src/main/xml/options/soot_options.xml:222-411](), [src/main/xml/options/soot_options.xml:414-690]()

## Code Generation Pipeline

The XSLT transformation process converts the XML specification into multiple target artifacts during the build process. The key transformation stylesheet is `make-soot-options.xsl` (not directly visible in provided files but referenced in comments).

**Generation Process:**

```mermaid
graph LR
    subgraph "Build System"
        Maven["Maven Build<br/>Process"]
    end
    
    subgraph "Input"
        XML["soot_options.xml"]
        XSLT["XSLT Stylesheets"]
    end
    
    subgraph "Transformation"
        Parser["XML Parser"]
        Templates["XSLT Templates"]
        Generator["Code Generator"]
    end
    
    subgraph "Output Targets"
        JavaParser["Options.java<br/>Parse method"]
        AntSetters["AntTask.java<br/>Setter methods"]
        EclipseUI["PhaseOptionsDialog.java<br/>UI widgets"]
        HTMLTable["soot_options.htm<br/>HTML tables"]
        PhaseClasses["*Options.java<br/>Type-safe accessors"]
    end
    
    Maven --> XML
    Maven --> XSLT
    
    XML --> Parser
    XSLT --> Templates
    
    Parser --> Generator
    Templates --> Generator
    
    Generator --> JavaParser
    Generator --> AntSetters
    Generator --> EclipseUI
    Generator --> HTMLTable
    Generator --> PhaseClasses
```

Sources: [src/main/generated/options/soot/options/Options.java:25](), [src/main/generated/options/soot/AntTask.java:25](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-32]()

**Auto-Generation Markers:**

All generated files contain warning comments:
```java
/* THIS FILE IS AUTO-GENERATED FROM soot_options.xml. DO NOT MODIFY. */
```

Sources: [src/main/generated/options/soot/options/Options.java:25](), [src/main/generated/options/soot/AntTask.java:25](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-21]()

## Generated Artifacts

### Options.java: Command-Line Parser

The `Options` class extends `OptionsBase` and provides a command-line parser with a `parse(String[] argv)` method. It implements a state machine that processes arguments left-to-right.

**Key Features:**

- **Constants for multi-valued options**: `src_prec_class = 1`, `output_format_jimple = 1`, etc.
- **Public fields**: Direct access to option values (e.g., `verbose`, `soot_classpath`, `output_dir`)
- **Singleton pattern**: Accessed via `Options.v()`
- **Parsing logic**: Token-based argument processing with validation

```mermaid
graph TB
    Parse["parse(String[] argv)"]
    
    subgraph "Parsing State Machine"
        PushOptions["Push options to stack<br/>Reverse order"]
        Loop["while hasMoreOptions()"]
        NextOption["nextOption()"]
        CheckDash["Check leading dashes"]
        Switch["Switch on option name"]
    end
    
    subgraph "Option Handlers"
        BoolHandler["Boolean options<br/>Set field to true"]
        StringHandler["String options<br/>Read next token"]
        MultiHandler["Multi-valued options<br/>Set constant value"]
        ListHandler["List options<br/>Add to collection"]
        ClassHandler["Class names<br/>Add to classes list"]
    end
    
    subgraph "Validation"
        HasMore["Check hasMoreOptions()"]
        Validate["Validate value"]
        Error["Print error & return false"]
    end
    
    Parse --> PushOptions
    PushOptions --> Loop
    Loop --> NextOption
    NextOption --> CheckDash
    CheckDash --> Switch
    
    Switch --> BoolHandler
    Switch --> StringHandler
    Switch --> MultiHandler
    Switch --> ListHandler
    Switch --> ClassHandler
    
    StringHandler --> HasMore
    HasMore -->|No value| Error
    HasMore -->|Has value| Validate
    Validate -->|Invalid| Error
    
    BoolHandler --> Loop
    Validate --> Loop
    ClassHandler --> Loop
```

Sources: [src/main/generated/options/soot/options/Options.java:125-463]()

**Example Code Structure:**

The parser uses a while loop with conditional chains:
```java
while(hasMoreOptions()) {
    String option = nextOption();
    // Strip leading dashes
    while(option.charAt(0) == '-') {
        option = option.substring(1);
    }
    
    if (option.equals("h") || option.equals("help"))
        help = true;
    else if (option.equals("cp") || option.equals("soot-classpath")) {
        if (!hasMoreOptions()) {
            G.v().out.println("No value given for option -" + option);
            return false;
        }
        String value = nextOption();
        soot_classpath = value;
    }
    // ... many more options
}
```

Sources: [src/main/generated/options/soot/options/Options.java:125-463]()

### AntTask.java: Ant Build Integration

The `AntTask` class extends `MatchingTask` and provides setter methods for each option that can be called from Ant build files. It accumulates arguments in an `ArrayList` and invokes `soot.Main.main()`.

**Key Methods:**

| Method Pattern | Example | Purpose |
|----------------|---------|---------|
| `set<option>(boolean)` | `setverbose(boolean)` | Set boolean options |
| `set<option>(String)` | `setsoot_classpath(String)` | Set string options |
| `set<option>(Path)` | `setprocess_dir(Path)` | Set path-based options |
| `create<option>()` | `createprocess_dir()` | Create path objects |
| `execute()` | N/A | Execute Soot with collected args |

Sources: [src/main/generated/options/soot/AntTask.java:81-113](), [src/main/generated/options/soot/AntTask.java:117-676]()

### PhaseOptionsDialog.java: Eclipse UI

The Eclipse plugin dialog auto-generates UI widgets for phase options. It creates a tabbed interface with composite widgets for each phase and sub-phase.

**UI Generation Pattern:**

```mermaid
graph TB
    Dialog["PhaseOptionsDialog<br/>extends AbstractOptionsDialog"]
    
    subgraph "Initialization"
        InitContainer["initializePageContainer()"]
        CreatePages["Create page for each section"]
        InitRadio["initializeRadioGroups()"]
        InitEnable["initializeEnableGroups()"]
    end
    
    subgraph "Section Pages"
        GeneralPage["General_OptionsCreate()"]
        JBPage["jbCreate()"]
        CGPage["cgCreate()"]
        JOPPage["jopCreate()"]
    end
    
    subgraph "Widget Creation"
        Composite["Composite widget"]
        BoolWidget["Boolean checkbox"]
        StringWidget["Text field"]
        MultiWidget["Radio buttons"]
    end
    
    subgraph "Enable Groups"
        MakeGroup["makeNewEnableGroup()"]
        AddWidget["addToEnableGroup()"]
        Listener["addSelectionListener()"]
    end
    
    Dialog --> InitContainer
    InitContainer --> CreatePages
    CreatePages --> InitRadio
    CreatePages --> InitEnable
    
    CreatePages --> GeneralPage
    CreatePages --> JBPage
    CreatePages --> CGPage
    CreatePages --> JOPPage
    
    GeneralPage --> Composite
    Composite --> BoolWidget
    Composite --> StringWidget
    Composite --> MultiWidget
    
    InitEnable --> MakeGroup
    MakeGroup --> AddWidget
    AddWidget --> Listener
```

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:44-171](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:203-346]()

**Code Pattern:**

Each phase creates:
1. A composite container
2. Widgets for each option (checkboxes, text fields, dropdowns)
3. Enable groups that control widget sensitivity
4. Selection listeners for interactive updates

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:54-171]()

### Phase-Specific Options Classes

For each transformation phase, a type-safe options accessor class is generated. These classes wrap the phase options map and provide typed getter methods.

**Example: ShimpleOptions.java**

```mermaid
graph TB
    ShimpleOptions["ShimpleOptions<br/>Phase: shimple"]
    
    Map["Map&lt;String, String&gt; options<br/>Key-value pairs"]
    
    subgraph "Accessor Methods"
        Enabled["enabled()<br/>returns boolean"]
        NodeElim["node_elim_opt()<br/>returns boolean"]
        Standard["standard_local_names()<br/>returns boolean"]
        Extended["extended()<br/>returns boolean"]
        Debug["debug()<br/>returns boolean"]
    end
    
    PhaseOptions["PhaseOptions.getBoolean()<br/>Utility method"]
    
    ShimpleOptions --> Map
    Map --> PhaseOptions
    
    Enabled --> PhaseOptions
    NodeElim --> PhaseOptions
    Standard --> PhaseOptions
    Extended --> PhaseOptions
    Debug --> PhaseOptions
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:29-93]()

**Implementation Pattern:**

```java
public boolean enabled() {
    return soot.PhaseOptions.getBoolean(options, "enabled");
}

public boolean node_elim_opt() {
    return soot.PhaseOptions.getBoolean(options, "node-elim-opt");
}
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:42-55]()

### HTML Documentation

The `soot_options.htm` file provides comprehensive HTML documentation with:
- Synopsis of command-line usage
- Description of argument/application/library class concepts
- Detailed option tables organized by section
- Phase options organized hierarchically
- Examples and cross-references

Sources: [doc/soot_options.htm:1-290]()

## Runtime Architecture

### Options Singleton

At runtime, all options are accessed through the `Options.v()` singleton, which is part of Soot's global state management.

```mermaid
graph TB
    subgraph "Global Singleton Pattern"
        G["G.v()<br/>Global Singleton Container"]
        OptionsInstance["Options Instance<br/>Created once per G instance"]
        Factory["Options(Singletons.Global g)<br/>Constructor"]
    end
    
    subgraph "Access Pattern"
        Client["Client Code"]
        GetOptions["Options.v()<br/>Static accessor"]
        GlobalGet["G.v().soot_options_Options()"]
    end
    
    subgraph "Option Storage"
        Fields["Public Fields<br/>verbose, app, etc."]
        PhaseMap["Phase Options Map<br/>Map&lt;String, Map&lt;String, String&gt;&gt;"]
        Classes["List&lt;String&gt; classes<br/>Argument classes"]
    end
    
    Client --> GetOptions
    GetOptions --> GlobalGet
    GlobalGet --> OptionsInstance
    
    G --> Factory
    Factory --> OptionsInstance
    
    OptionsInstance --> Fields
    OptionsInstance --> PhaseMap
    OptionsInstance --> Classes
```

Sources: [src/main/generated/options/soot/options/Options.java:38-43]()

**Singleton Implementation:**

```java
public static Options v() {
    return G.v().soot_options_Options();
}
```

This ensures:
- Single source of configuration state
- Thread-safe access through G singleton
- Easy reset via `G.reset()`

Sources: [src/main/generated/options/soot/options/Options.java:41-43]()

### Option Categories

Options are organized into logical sections that correspond to different aspects of Soot's operation:

| Section | Examples | Purpose |
|---------|----------|---------|
| **General Options** | `-verbose`, `-validate`, `-debug` | Control overall behavior |
| **Input Options** | `-cp`, `-src-prec`, `-process-dir` | Specify input sources |
| **Output Options** | `-d`, `-f`, `-output-format` | Control output generation |
| **Processing Options** | `-optimize`, `-whole-optimize` | Select optimization levels |
| **Application Mode** | `-app`, `-include`, `-exclude` | Define application scope |
| **Phase Options** | `-p jb enabled:true` | Configure transformation phases |

Sources: [src/main/xml/options/soot_options.xml:221-411](), [doc/soot_options.htm:446-690]()

## Phase Options System

The phase options system provides fine-grained control over individual transformation phases using the `-p phase option:value` syntax.

### Phase Options Syntax

```mermaid
graph LR
    CLI["-p jb.tr use-older-type-assigner:true"]
    
    subgraph "Parsing"
        Flag["-p flag"]
        Phase["Phase name<br/>'jb.tr'"]
        OptionPair["option:value<br/>'use-older-type-assigner:true'"]
    end
    
    subgraph "Storage"
        PhaseMap["PhaseOptions Map"]
        InnerMap["Map for 'jb.tr' phase"]
        KeyValue["'use-older-type-assigner' → 'true'"]
    end
    
    subgraph "Access"
        Transform["Transform execution"]
        GetOptions["PhaseOptions.v().getPhaseOptions(phase)"]
        TypedClass["JBTROptions class<br/>use_older_type_assigner()"]
    end
    
    CLI --> Flag
    CLI --> Phase
    CLI --> OptionPair
    
    Flag --> PhaseMap
    Phase --> InnerMap
    OptionPair --> KeyValue
    
    PhaseMap --> InnerMap
    InnerMap --> KeyValue
    
    Transform --> GetOptions
    GetOptions --> InnerMap
    InnerMap --> TypedClass
```

Sources: [src/main/xml/options/soot_options.xml:119-219]()

**Syntax Rules:**

1. **Multiple options**: Separate with commas: `-p jb.tr use-older-type-assigner:true,compare-type-assigners:false`
2. **Boolean shorthand**: Omit `:true` for boolean options: `-p jb.tr use-older-type-assigner`
3. **Pseudo-options**: `on` = `enabled:true`, `off` = `enabled:false`
4. **Auto-enable**: Specifying any option for a phase automatically enables it

Sources: [src/main/xml/options/soot_options.xml:156-188]()

### Hierarchical Phase Structure

Phases are organized hierarchically with packs containing sub-phases:

```mermaid
graph TB
    subgraph "Pack Hierarchy"
        JB["jb Pack<br/>Jimple Body Creation"]
        
        JBDTR["jb.dtr<br/>Duplicate Trap Remover"]
        JBLS["jb.ls<br/>Local Splitter"]
        JBTR["jb.tr<br/>Type Assigner"]
        JBCP["jb.cp<br/>Copy Propagator"]
        JBDAE["jb.dae<br/>Dead Assignment Eliminator"]
        
        CGPack["cg Pack<br/>Call Graph Constructor"]
        
        CGCHA["cg.cha<br/>Class Hierarchy Analysis"]
        CGSpark["cg.spark<br/>Spark Points-to Analysis"]
        CGPaddle["cg.paddle<br/>Paddle Points-to Analysis"]
        
        JOP["jop Pack<br/>Jimple Optimization"]
        
        JOPCSE["jop.cse<br/>Common Subexpression Eliminator"]
        JOPCP["jop.cp<br/>Copy Propagator"]
        JOPDAE["jop.dae<br/>Dead Assignment Eliminator"]
    end
    
    JB --> JBDTR
    JB --> JBLS
    JB --> JBTR
    JB --> JBCP
    JB --> JBDAE
    
    CGPack --> CGCHA
    CGPack --> CGSpark
    CGPack --> CGPaddle
    
    JOP --> JOPCSE
    JOP --> JOPCP
    JOP --> JOPDAE
```

Sources: [doc/soot_options.htm:28-275]()

### Phase Option Access Pattern

Transforms access their options through generated type-safe classes:

```mermaid
graph TB
    subgraph "Transform Execution"
        Pack["Pack.apply()"]
        Transform["Transform.transform()"]
        InternalTransform["internalTransform(...)"]
    end
    
    subgraph "Option Retrieval"
        GetPhaseName["String phaseName"]
        GetPhaseOpts["PhaseOptions.v().getPhaseOptions(phaseName)"]
        OptionsMap["Map&lt;String, String&gt;"]
    end
    
    subgraph "Type-Safe Access"
        Constructor["new JBTROptions(map)"]
        TypedClass["JBTROptions instance"]
        GetterMethods["use_older_type_assigner()<br/>compare_type_assigners()<br/>ignore_nullpointer_dereferences()"]
    end
    
    subgraph "Transform Logic"
        CheckOption["if options.use_older_type_assigner()"]
        Algorithm["Execute algorithm variant"]
    end
    
    Pack --> Transform
    Transform --> InternalTransform
    
    InternalTransform --> GetPhaseName
    GetPhaseName --> GetPhaseOpts
    GetPhaseOpts --> OptionsMap
    
    OptionsMap --> Constructor
    Constructor --> TypedClass
    TypedClass --> GetterMethods
    
    GetterMethods --> CheckOption
    CheckOption --> Algorithm
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:29-37](), [src/main/generated/options/soot/options/AETOptions.java:29-37]()

## Integration Points

### PackManager Integration

The `PackManager` orchestrates the transformation pipeline and queries options to determine:
- Which packs are enabled
- Execution order
- Per-phase configuration

Sources: Inferred from architecture diagrams

### Scene Integration

The `Scene` class uses options during initialization to configure:
- Classpath and modulepath
- Source precedence
- Class loading strategy
- Application mode boundaries

Sources: Inferred from architecture diagrams

### Transform Integration

Individual transforms query phase options directly:

```mermaid
graph LR
    Transform["BodyTransformer<br/>or SceneTransformer"]
    
    GetOptions["PhaseOptions.v()<br/>.getPhaseOptions(phaseName)"]
    
    TypedClass["Phase-specific<br/>Options class"]
    
    Decision["Configuration-based<br/>decision"]
    
    Transform --> GetOptions
    GetOptions --> TypedClass
    TypedClass --> Decision
```

Sources: [src/main/generated/options/soot/options/ShimpleOptions.java:29-93](), [src/main/generated/options/soot/options/CGGOptions.java:29-53]()

### Call Graph Builder Integration

The call graph construction phase (`cg`) has extensive options for algorithm selection:
- Algorithm choice: CHA, Spark, Paddle
- Context sensitivity settings
- Points-to analysis parameters
- Reflection handling

Sources: Inferred from architecture diagrams and [doc/soot_options.htm:105-150]()

## Benefits of the Architecture

The XML-driven code generation approach provides several key benefits:

1. **Single Source of Truth**: All option definitions live in one file, eliminating inconsistencies
2. **Automatic Consistency**: Command-line, Eclipse UI, Ant task, and documentation are always synchronized
3. **Type Safety**: Generated phase-specific classes provide compile-time checking
4. **Maintainability**: Adding a new option requires only XML changes, not manual code updates
5. **Documentation**: HTML documentation is automatically generated with examples
6. **Validation**: Option parsing includes automatic validation against defined constraints

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:19-32](), [src/main/generated/options/soot/options/Options.java:25]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)

</details>



This page documents Soot's command-line interface, including how to invoke Soot, the available command-line options, and how to specify target classes for analysis.

## Invoking Soot from Command Line

Soot is invoked from the command line using the `soot.Main` class:

```
java [javaOptions] soot.Main [sootOptions]* classname*
```

When using the pre-built JAR with dependencies:

```
java -jar sootclasses-trunk-jar-with-dependencies.jar [sootOptions]* classname*
```

Sources: [doc/soot_options.htm:290-296](), [README.md:190-202]()

## Command-Line Option Syntax

Soot command-line options follow these patterns:

- **Boolean flags**: `-option` or `--option` (e.g., `-verbose`, `--app`)
- **Options with values**: `-option value` or `-option=value` (e.g., `-cp path`, `-output-dir directory`)
- **Short and long aliases**: Many options have both short and long forms (e.g., `-v` and `-verbose`)
- **Phase options**: `-p phase option:value[,option:value]*` (see page 2.3 for details)

Multiple leading dashes are normalized - `-option`, `--option`, and `---option` are all equivalent.

Sources: [src/main/generated/options/soot/options/Options.java:124-143]()

## Options Processing Flow

The following diagram shows how command-line options are processed by Soot:

```mermaid
graph TB
    cmdline["Command Line Arguments"]
    cmdline --> main["soot.Main.main()"]
    main --> run["Main.run()"]
    run --> processCmdLine["Main.processCmdLine()"]
    processCmdLine --> parse["Options.v().parse()"]
    
    parse --> pushOptions["Push args to stack<br>(reverse order)"]
    pushOptions --> parseLoop["Parse loop:<br>hasMoreOptions()"]
    parseLoop --> nextOption["nextOption()"]
    
    nextOption --> checkDash{"Starts with '-'?"}
    checkDash -->|No| addClass["Add to classes list"]
    checkDash -->|Yes| stripDash["Strip leading dashes"]
    
    stripDash --> matchOption{"Match option"}
    matchOption --> boolOpt["Boolean option<br>(set flag)"]
    matchOption --> strOpt["String option<br>(read next arg)"]
    matchOption --> listOpt["List option<br>(add to list)"]
    matchOption --> multiOpt["Multi-valued option<br>(validate & set)"]
    
    boolOpt --> parseLoop
    strOpt --> parseLoop
    listOpt --> parseLoop
    multiOpt --> parseLoop
    addClass --> parseLoop
    
    parseLoop --> validate["Validate options"]
    validate --> autoSet["Main.autoSetOptions()"]
    autoSet --> scene["Scene.v().loadNecessaryClasses()"]
```

Sources: [src/main/java/soot/Main.java:81-126](), [src/main/generated/options/soot/options/Options.java:124-464]()

## General Options

General options control Soot's overall behavior and execution mode:

| Option | Aliases | Description |
|--------|---------|-------------|
| `-h`, `-help` | `--help` | Display help message and exit |
| `-version` | | Display version information and exit |
| `-v`, `-verbose` | `--verbose` | Enable verbose output |
| `-pl`, `-phase-list` | `--phase-list` | Print list of available phases and exit |
| `-ph PHASE`, `-phase-help PHASE` | `--phase-help` | Print help for the specified phase and exit |
| `-debug` | | Print debugging information during execution |
| `-debug-resolver` | | Print debugging information from `SootResolver` |
| `-validate` | | Run internal validation on method bodies |
| `-interactive-mode` | | Run in interactive mode with detailed analysis output |
| `-unfriendly-mode` | | Allow Soot to run with no command-line arguments |

Sources: [doc/soot_options.htm:446-525](), [src/main/generated/options/soot/options/Options.java:144-224]()

## Input Options

Input options specify how Soot locates and loads classes:

| Option | Aliases | Description |
|--------|---------|-------------|
| `-cp PATH` | `-soot-class-path`, `-soot-classpath` | Set the classpath for finding classes |
| `-soot-modulepath PATH` | | Set the module path for Java 9+ modules |
| `-pp` | `-prepend-classpath` | Prepend the given classpath to the default classpath |
| `-ice` | `-ignore-classpath-errors` | Ignore invalid entries on the Soot classpath |
| `-process-dir DIR` | `-process-path` | Process all classes in the specified directory/JAR |
| `-process-jar-dir DIR` | | Process all classes in JAR files in the directory |
| `-src-prec FORMAT` | | Set input source precedence: `class`, `only-class`, `jimple`, `java`, `apk`, `dotnet` |
| `-full-resolver` | | Force transitive resolution of all referenced classes |
| `-allow-phantom-refs` | | Allow references to unresolved classes (creates phantom classes) |
| `-no-bodies-for-excluded` | | Don't load method bodies for excluded classes |
| `-android-jars PATH` | | Path to Android platform JARs for APK analysis |
| `-force-android-jar PATH` | | Force use of specific Android JAR |

Sources: [doc/soot_options.htm:527-690](), [src/main/generated/options/soot/options/Options.java:226-375]()

### Source Precedence

The `-src-prec` option controls which input format Soot prefers when multiple formats are available:

- `class` (default): Prefer `.class` files, fall back to others
- `only-class`: Only process `.class` files
- `jimple`: Prefer `.jimple` files
- `apk`: Process Android APK/DEX files
- `dotnet`: Process .NET assemblies

Sources: [src/main/generated/options/soot/options/Options.java:392-463]()

## Output Options

Output options control where and how Soot writes its output:

| Option | Aliases | Description |
|--------|---------|-------------|
| `-d DIR` | `-output-dir` | Directory for output files (default: `./sootOutput`) |
| `-f FORMAT` | `-output-format` | Output format (see table below) |
| `-output-jar` | | Output results as a single JAR file |
| `-hierarchy-dirs` | | Use package hierarchy directories for output |
| `-xml-attributes` | | Save attributes to XML for Jimple output |
| `-print-tags-in-output` | | Print tags in output files |
| `-no-output-source-file-attribute` | | Don't output `SourceFile` attribute |
| `-no-output-inner-classes-attribute` | | Don't output `InnerClasses` attribute |

### Output Formats

| Format | Aliases | Description |
|--------|---------|-------------|
| `jimple` | `J` | Human-readable Jimple 3-address code (full) |
| `jimp` | `j` | Human-readable Jimple (abbreviated) |
| `shimple` | `S` | Jimple in SSA form (full) |
| `shimp` | `s` | Jimple in SSA form (abbreviated) |
| `baf` | `B` | Bytecode-like Baf representation |
| `b` | | Abbreviated Baf |
| `grimple` | `G` | Aggregated Jimple (full) |
| `grimp` | `g` | Aggregated Jimple (abbreviated) |
| `class` | `c` | Java bytecode (`.class` files) |
| `dex` | | Android DEX format |
| `xml` | `X` | XML representation |
| `none` | `n` | No output files |
| `template` | `t` | Template for creating new output formats |
| `asm` | `a` | Output using ASM framework |

Sources: [doc/soot_options.htm:692-853](), [src/main/generated/options/soot/options/Options.java:54-80]()

## Processing Mode Options

These options control Soot's execution mode and which classes are analyzed:

| Option | Aliases | Description |
|--------|---------|-------------|
| `-app` | `--app` | Run in application mode (analyze referenced classes) |
| `-w` | `-whole-program`, `--whole-program` | Enable whole-program mode (required for interprocedural analysis) |
| `-ws` | `-whole-shimple` | Run in whole-shimple mode (SSA form) |
| `-fly` | `-on-the-fly` | On-the-fly mode (lazy class loading) |
| `-validate` | | Validate Jimple bodies after each phase |

### Application vs Library Classes

By default, Soot only analyzes explicitly specified classes (argument classes). The `-app` flag changes this:

- **Without `-app`**: Only argument classes are application classes; referenced classes are library classes
- **With `-app`**: All referenced classes (except JRE classes) become application classes

Sources: [doc/soot_options.htm:446-501](), [src/main/generated/options/soot/options/Options.java:186-207]()

## Specifying Target Classes

Soot can analyze classes specified in three ways:

### 1. Individual Class Names

List class names directly on the command line:

```bash
java soot.Main [options] com.example.MyClass com.example.AnotherClass
```

### 2. Process Directory

Use `-process-dir` to analyze all classes in a directory or JAR:

```bash
java soot.Main -process-dir /path/to/classes [options]
java soot.Main -process-dir application.jar [options]
```

Multiple directories can be specified:

```bash
java soot.Main -process-dir dir1 -process-dir dir2 [options]
```

### 3. Include/Exclude Patterns

Use `-include` and `-exclude` to filter classes by package patterns:

```bash
# Analyze all classes in com.example package
java soot.Main -include com.example. -process-dir app.jar

# Analyze application classes but exclude test classes
java soot.Main -include com.example. -exclude com.example.test. -process-dir app.jar
```

Sources: [doc/soot_options.htm:290-443](), [src/main/generated/options/soot/options/Options.java:294-318]()

## Class Resolution and Phantom References

The following diagram shows how Soot resolves classes and handles missing references:

```mermaid
graph TB
    argClasses["Argument Classes<br>(command line)"]
    argClasses --> scene["Scene.v()"]
    
    scene --> resolver["SootResolver"]
    resolver --> locate["SourceLocator<br>finds class files"]
    
    locate --> found{"Class file<br>found?"}
    found -->|Yes| load["Load class"]
    found -->|No| checkPhantom{"allow-phantom-refs<br>enabled?"}
    
    checkPhantom -->|Yes| phantom["Create phantom class"]
    checkPhantom -->|No| error["Throw exception"]
    
    load --> refs["Scan for<br>referenced classes"]
    phantom --> registry["Class Registry"]
    
    refs --> checkApp{"Application mode<br>(-app)?"}
    checkApp -->|Yes| makeApp["Make referenced classes<br>application classes"]
    checkApp -->|No| makeLib["Make referenced classes<br>library classes"]
    
    makeApp --> resolver
    makeLib --> resolver
    
    registry --> complete["Analysis ready"]
```

Sources: [src/main/java/soot/Main.java:270-293](), [src/main/generated/options/soot/options/Options.java:478-487]()

## Optimization Options

These options control Soot's optimization behavior:

| Option | Description |
|--------|-------------|
| `-O` | Enable intraprocedural optimizations |
| `-W` | Enable whole-program optimizations (requires `-w`) |
| `-via-grimp` | Convert to bytecode via aggregated Grimp IR |
| `-via-shimple` | Convert to bytecode via SSA Shimple IR |

Sources: [doc/soot_options.htm:962-1030]()

## Phase Options

Phase options provide fine-grained control over specific transformation and analysis phases in Soot. Each phase can be enabled or disabled and has specific options that control its behavior.

```mermaid
flowchart LR
    subgraph "Input"
        input["Input Sources"]
        input --> jimpleCreation["Jimple Body Creation (jb)"]
    end
    
    subgraph "Processing Phases"
        jimpleCreation --> wholeProgram["Whole Program Analysis"]
        wholeProgram --> cg["Call Graph Construction (cg)"]
        cg --> wjtp["Whole-Jimple Transformation (wjtp)"]
        wjtp --> wjop["Whole-Jimple Optimization (wjop)"]
        wjop --> wjap["Whole-Jimple Annotation (wjap)"]
        wjap --> jtp["Jimple Transformation (jtp)"]
        jtp --> jop["Jimple Optimization (jop)"]
        jop --> jap["Jimple Annotation (jap)"]
    end
    
    subgraph "Output"
        jap --> output["Output Generation"]
    end
```

Sources: [doc/soot_options.htm:27-287]()

### Specifying Phase Options

Phase options are specified using the `-p` flag followed by the phase name, a space, and then the options:

```
-p phase[.subphase] option:value[,option:value]*
```

For example:
```
-p jb use-original-names:true
-p cg.spark verbose:true,on-fly-cg:true
```

Sources: [src/main/xml/options/soot_options.xml:136-147]()

### Common Phase Options

1. **Jimple Body Creation (jb)**
   - `use-original-names`: Preserve original variable names
   - `preserve-source-annotations`: Preserve annotations from source
   - Options for subphases like local splitting, type assignment, etc.

2. **Call Graph Constructor (cg)**
   - Algorithms: `cg.cha` (Class Hierarchy Analysis), `cg.spark` (Spark points-to analysis), `cg.paddle` (Paddle points-to analysis)
   - Control the precision and performance of call graph construction

3. **Whole-Jimple Transformation Pack (wjtp)**
   - Control whole-program analyses like `wjtp.mhp` (May-Happen-in-Parallel analysis)

4. **Jimple Optimization Pack (jop)**
   - Various intraprocedural optimizations like constant propagation, common subexpression elimination

Sources: [doc/soot_options.htm:28-286](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:64-84]()

## Option Flow Through Soot Processing

The following diagram illustrates how configuration options influence different parts of the Soot processing pipeline:

```mermaid
graph TD
    subgraph "Input Configuration"
        inputOpt["Input Options"]
        inputOpt --> cp["Classpath Settings"]
        inputOpt --> modPath["Module Path Settings"]
        inputOpt --> srcPrec["Source Precedence"]
        inputOpt --> phantom["Phantom References"]
    end
    
    subgraph "Processing Configuration"
        procOpt["Processing Options"]
        procOpt --> appMode["Application Mode"]
        procOpt --> wholeMode["Whole Program Mode"]
        procOpt --> optMode["Optimization Level"]
        procOpt --> throwAnal["Throw Analysis"]
    end
    
    subgraph "Phase Configuration"
        phaseOpt["Phase Options"]
        phaseOpt --> jbOpt["Jimple Body Options"]
        phaseOpt --> cgOpt["Call Graph Options"]
        phaseOpt --> wjtpOpt["Whole-Jimple Transform Options"]
        phaseOpt --> jopOpt["Jimple Optimization Options"]
    end
    
    subgraph "Output Configuration"
        outputOpt["Output Options"]
        outputOpt --> outFormat["Output Format"]
        outputOpt --> outDir["Output Directory"]
        outputOpt --> jarOut["JAR Output"]
        outputOpt --> tagOut["Tag Output"]
    end
    
    inputOpt --> scene["Scene & Class Resolution"]
    procOpt --> scene
    scene --> ir["Intermediate Representations"]
    phaseOpt --> ir
    ir --> transforms["Transformations"]
    transforms --> output["Output Generation"]
    outputOpt --> output
```

Sources: [src/main/generated/options/soot/options/Options.java](), [src/main/xml/options/soot_options.xml]()

## Default Option Values

Most Soot options have sensible default values. For boolean options, the default is typically `false`. For multi-valued options, the default is usually the first value in the list. Default values can be overridden by explicitly setting options.

For instance, the default source precedence is `class`, and the default output format is `class`. The default value for most phase options is usually either `false` for boolean options or a reasonable default for multi-valued options.

Sources: [src/main/xml/options/soot_options.xml:177-179]()

## Eclipse Plugin Configuration

Soot's Eclipse plugin provides a graphical interface for setting options. The `PhaseOptionsDialog` class generates dialogs for configuring different phases and their options. The plugin allows setting all command-line options through a GUI.

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:44-195]()

## Using Options With Ant Tasks

Soot provides integration with Ant, allowing Soot to be used in Ant build scripts. Options can be specified as attributes in Ant task elements.

Example Ant task:
```xml
<target name="optimize">
    <taskdef name="soot" classname="soot.AntTask"/>
    <soot verbose="true" output-format="jimple" whole-program="true">
        <phase name="jb" option="use-original-names:true"/>
        <phase name="cg.spark" option="on-fly-cg:true,verbose:true"/>
        <include value="myapp.*"/>
        <process-dir path="${build.dir}"/>
    </soot>
</target>
```

Sources: [src/main/generated/options/soot/AntTask.java:37-113]()

## Common Configuration Scenarios

### Basic Optimization

```
java soot.Main -cp application.jar -process-dir application.jar -d optimized -f class -optimize MyClass
```

### Whole-Program Analysis

```
java soot.Main -cp application.jar:lib.jar -process-dir application.jar -d output -f jimple -w -app MyClass
```

### Android APK Analysis

```
java soot.Main -android-jars android-platforms -process-dir app.apk -src-prec apk -f jimple -d output
```

### Enabling Specific Phases

```
java soot.Main -cp app.jar -process-dir app.jar -p jb use-original-names:true -p jop enabled:true -p jap.npc enabled:true -d output -f jimple
```

Sources: [doc/soot_options.htm:290-443]()

## Conclusion

Soot's configuration system offers extensive customization of the framework's behavior. While the large number of options may seem overwhelming at first, understanding the major categories and commonly used options allows effective use of Soot for various program analysis and transformation tasks.

For details on specific phase options, you can use the `-ph` or `-phase-help` command-line option followed by the phase name, which will provide detailed information about a specific phase and its options.

For information about Soot's intermediate representations, which several options reference, see [Intermediate Representations](#1.2).

---

# Page: Phase Options

# Phase Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/generated/singletons/soot/Singletons.java](src/main/generated/singletons/soot/Singletons.java)
- [src/main/java/soot/ArrayType.java](src/main/java/soot/ArrayType.java)
- [src/main/java/soot/ArrayTypeCache.java](src/main/java/soot/ArrayTypeCache.java)
- [src/main/java/soot/PackManager.java](src/main/java/soot/PackManager.java)
- [src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java](src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java](src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java)
- [src/main/java/soot/toolkits/graph/DominatorsFinder.java](src/main/java/soot/toolkits/graph/DominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java](src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java](src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java)
- [src/main/xml/options/ant-task.xsl](src/main/xml/options/ant-task.xsl)
- [src/main/xml/options/make-soot-options.xsl](src/main/xml/options/make-soot-options.xsl)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)
- [src/main/xml/singletons/make-singletons.xsl](src/main/xml/singletons/make-singletons.xsl)
- [src/main/xml/singletons/singletons.xml](src/main/xml/singletons/singletons.xml)
- [src/test/java/soot/util/backend/SootASMClassWriterTest.java](src/test/java/soot/util/backend/SootASMClassWriterTest.java)

</details>



## Purpose and Scope

Phase options provide fine-grained control over Soot's transformation pipeline. While general options control overall behavior like input/output formats and classpath settings (see [Command-Line Options](#2.2)), phase options configure individual transformations within the transformation packs. This page explains the phase option syntax, the hierarchical pack/phase structure, and how to query and set phase-specific configuration.

For information about the overall transformation pipeline orchestration, see [PackManager and Transformation Pipeline](#3.5). For details on specific analysis configurations like call graph construction, see [Call Graph Construction](#4.1) and [Points-to Analysis](#4.2).

---

## Phase Option Syntax

Phase options use the `-p` flag followed by a phase identifier and option-value pairs:

```bash
-p <phase> <option>:<value>
```

**Examples:**

```bash
# Enable original names in Jimple body creation
java soot.Main MyClass -p jb use-original-names:true

# Configure Spark call graph builder
java soot.Main MyClass -p cg.spark verbose:true,on-fly-cg:true

# Disable a specific subphase
java soot.Main MyClass -p jb.cp enabled:false
```

**Key Syntax Rules:**
- Multiple option-value pairs are comma-separated within a single `-p` invocation
- Spaces are not allowed within the option specification
- Boolean options can omit the value (defaults to `true`)
- Pseudo-options `on` and `off` are shortcuts for `enabled:true` and `enabled:false`
- Specifying any option for a phase automatically enables that phase

Sources: [src/main/xml/options/soot_options.xml:119-220]()

---

## Pack and Phase Hierarchy

Soot's transformation pipeline is organized hierarchically into **packs** and **phases** (also called **transforms**). A pack is a collection of related transformations that execute sequentially.

### Pack Structure Diagram

```mermaid
graph TB
    subgraph "Body Creation Packs"
        jb["jb<br/>Jimple Body Creation"]
        gb["gb<br/>Grimp Body Creation"]
        bb["bb<br/>Baf Body Creation"]
    end
    
    subgraph "Whole-Program Packs"
        wjpp["wjpp<br/>Whole-Jimple Preprocessing"]
        cg["cg<br/>Call Graph Constructor"]
        wjtp["wjtp<br/>Whole-Jimple Transformation"]
        wjop["wjop<br/>Whole-Jimple Optimization"]
        wjap["wjap<br/>Whole-Jimple Annotation"]
    end
    
    subgraph "Intraprocedural Packs"
        shimple["shimple<br/>Shimple Control"]
        stp["stp<br/>Shimple Transformation"]
        sop["sop<br/>Shimple Optimization"]
        jtp["jtp<br/>Jimple Transformation"]
        jop["jop<br/>Jimple Optimization"]
        jap["jap<br/>Jimple Annotation"]
    end
    
    subgraph "Example: jb Pack Phases"
        jb --> jb_ls["jb.ls<br/>Local Splitter"]
        jb --> jb_a["jb.a<br/>Aggregator"]
        jb --> jb_tr["jb.tr<br/>Type Assigner"]
        jb --> jb_cp["jb.cp<br/>Copy Propagator"]
        jb --> jb_dae["jb.dae<br/>Dead Assignment Eliminator"]
    end
    
    subgraph "Example: cg Pack Phases"
        cg --> cg_cha["cg.cha<br/>CHA Transformer"]
        cg --> cg_spark["cg.spark<br/>Spark"]
        cg --> cg_paddle["cg.paddle<br/>Paddle"]
    end
```

Sources: [src/main/java/soot/PackManager.java:162-338](), [doc/soot_options.htm:28-286]()

### Phase Naming Convention

Phase identifiers follow a dot-separated hierarchy:
- **Pack name**: `jb`, `cg`, `jop`, etc.
- **Phase within pack**: `jb.ls`, `cg.spark`, `jop.cse`, etc.
- **Some phases have sub-options**: For complex phases like `cg.spark`, additional sub-sections organize related options

### Core Packs and Their Purposes

| Pack ID | Name | Purpose | Typical Phases |
|---------|------|---------|----------------|
| `jb` | Jimple Body Creation | Converts bytecode/source to initial Jimple | `jb.ls`, `jb.a`, `jb.tr`, `jb.cp`, `jb.dae` |
| `wjpp` | Whole-Jimple Preprocessing | Preprocessing before call graph | `wjpp.cimbt` (reflection handler) |
| `cg` | Call Graph Constructor | Builds program call graph | `cg.cha`, `cg.spark`, `cg.paddle` |
| `wjtp` | Whole-Jimple Transformation | Whole-program transformations | `wjtp.mhp`, `wjtp.tn`, `wjtp.rdc` |
| `wjop` | Whole-Jimple Optimization | Whole-program optimizations | `wjop.smb`, `wjop.si` (inlining) |
| `wjap` | Whole-Jimple Annotation | Whole-program annotations | `wjap.ra`, `wjap.cgg` |
| `jtp` | Jimple Transformation | Intraprocedural transformations | User-added transforms |
| `jop` | Jimple Optimization | Intraprocedural optimizations | `jop.cse`, `jop.cp`, `jop.dae` |
| `jap` | Jimple Annotation | Intraprocedural annotations | `jap.npc`, `jap.abc` |

Sources: [src/main/java/soot/PackManager.java:162-338](), [doc/soot_options.htm:28-286]()

---

## Option Types and Values

Phase options support five data types, each with specific value formats:

### Boolean Options

Accept `true` or `false`. Omitting the value defaults to `true`.

```bash
# Explicit value
-p jb use-original-names:true

# Implicit true
-p jb use-original-names

# Using pseudo-option
-p jb on
```

### Multi-Valued Options

Accept one value from a predefined set. The allowed values are phase-specific.

```bash
# Spark propagator option
-p cg.spark propagator:worklist  # or 'iter', 'cycle', 'merge', 'alias'

# Spark set implementation
-p cg.spark set-impl:double       # or 'hash', 'hybrid', 'array', 'bit'
```

### Integer Options

Accept numeric values.

```bash
# Geometric analysis passes
-p cg.spark geom-passes:10

# Static inliner max size
-p wjop.si max-inlinee-size:50
```

### Floating Point Options

Accept decimal numbers.

```bash
# Geometric analysis fraction base
-p cg.spark geom-frac-base:40.0
```

### String Options

Accept arbitrary text (quote if contains spaces).

```bash
# Dump file paths
-p cg.spark dump-pag:pag.txt
```

Sources: [src/main/xml/options/soot_options.xml:154-179]()

---

## Universal Phase Options

All phases and subphases support the `enabled` option:

```bash
# Disable the copy propagator in jb pack
-p jb.cp enabled:false

# Enable a normally-disabled phase
-p jop.cse enabled:true

# Using pseudo-option (shorter)
-p jb.cp off
-p jop.cse on
```

**Auto-enabling**: Specifying any option for a phase automatically enables it:

```bash
# This enables cg.spark even without 'enabled:true'
-p cg.spark verbose:true
```

Sources: [src/main/xml/options/soot_options.xml:181-188]()

---

## Discovering Available Options

### Command-Line Help

**List all phases:**
```bash
java soot.Main -pl
```

**Get help for a specific phase:**
```bash
java soot.Main -ph cg.spark
java soot.Main -ph jb
```

The phase help output shows:
- Phase name and description
- All available options with their types
- Default values
- Allowed values for multi-valued options

### Programmatic Discovery

```java
// Check if a phase exists
if (PackManager.v().hasPhase("jb.cp")) {
    Pack jbPack = PackManager.v().getPack("jb");
    HasPhaseOptions phase = PackManager.v().getPhase("jb.cp");
}

// Iterate all packs
for (Pack pack : PackManager.v().allPacks()) {
    System.out.println("Pack: " + pack.getPhaseName());
}
```

Sources: [src/main/java/soot/PackManager.java:349-378](), [src/main/generated/options/soot/options/Options.java:154-168]()

---

## Phase Option Processing Pipeline

```mermaid
graph TD
    CLI["Command Line<br/>-p phase opt:val"]
    XML["soot_options.xml<br/>Option Definitions"]
    XSLT["XSLT Transform<br/>make-soot-options.xsl"]
    
    GenOptions["Generated Options.java<br/>Parser Code"]
    PhaseOpts["PhaseOptions.v()<br/>Global Registry"]
    PackMgr["PackManager<br/>Pack Orchestrator"]
    
    Transform["Transform Instance<br/>(e.g., CopyPropagator)"]
    PhaseSpecific["Phase-Specific Options<br/>(e.g., SparkOptions)"]
    
    CLI --> GenOptions
    XML --> XSLT
    XSLT --> GenOptions
    XSLT --> PhaseSpecific
    
    GenOptions --> PhaseOpts
    PhaseOpts --> PackMgr
    PackMgr --> Transform
    
    Transform --> PhaseSpecific
    PhaseOpts --> PhaseSpecific
    
    subgraph "Code Generation"
        XML
        XSLT
    end
    
    subgraph "Runtime"
        GenOptions
        PhaseOpts
        PackMgr
        Transform
        PhaseSpecific
    end
```

Sources: [src/main/xml/options/soot_options.xml:1-6](), [src/main/xml/options/make-soot-options.xsl:1-15](), [src/main/java/soot/PackManager.java:145-148]()

### Processing Steps

1. **XML Definition**: All options defined in `soot_options.xml`
2. **Code Generation**: XSLT transforms generate parser code and option classes
3. **Command-Line Parsing**: `Options.parse()` processes `-p` arguments
4. **Registry Storage**: `PhaseOptions.v()` stores parsed options
5. **Pack Execution**: `PackManager` applies options when executing transforms
6. **Transform Access**: Individual transforms query their options via typed option classes

---

## Programmatic Configuration

### Setting Phase Options in Code

```java
// Method 1: Using PhaseOptions directly
PhaseOptions.v().setPhaseOption("jb", "use-original-names:true");
PhaseOptions.v().setPhaseOption("cg.spark", "verbose:true,on-fly-cg:true");

// Method 2: Using Options.setPhaseOption() for validation
Options.v().setPhaseOption("jb.cp", "enabled:false");

// Method 3: Accessing phase option maps
Map<String, String> sparkOpts = PhaseOptions.v().getPhaseOptions("cg.spark");
sparkOpts.put("verbose", "true");
```

### Using Generated Option Classes

For complex phases with many options, Soot generates strongly-typed option accessor classes:

```java
// Get the Spark options object
Map<String, String> opts = PhaseOptions.v().getPhaseOptions("cg.spark");
SparkOptions sparkOptions = new SparkOptions(opts);

// Type-safe access to options
boolean verbose = sparkOptions.verbose();
boolean onFlyCg = sparkOptions.on_fly_cg();
String propagator = sparkOptions.propagator();

// For Shimple options
Map<String, String> shimpleOpts = PhaseOptions.v().getPhaseOptions("shimple");
ShimpleOptions shimple = new ShimpleOptions(shimpleOpts);
boolean nodeElimOpt = shimple.node_elim_opt();
```

### Generated Option Classes Structure

```mermaid
graph TB
    PhaseOptions["PhaseOptions<br/>Global Registry"]
    
    subgraph "Generated Classes"
        SparkOptions["SparkOptions<br/>cg.spark options"]
        ShimpleOptions["ShimpleOptions<br/>shimple options"]
        CGOptions["CGOptions<br/>cg options"]
        JBOptions["JBOptions<br/>jb options"]
    end
    
    Transform["Transform.internalTransform()"]
    
    PhaseOptions -->|"getPhaseOptions('cg.spark')"| SparkOptions
    PhaseOptions -->|"getPhaseOptions('shimple')"| ShimpleOptions
    PhaseOptions -->|"getPhaseOptions('cg')"| CGOptions
    PhaseOptions -->|"getPhaseOptions('jb')"| JBOptions
    
    Transform --> SparkOptions
    Transform --> ShimpleOptions
```

Sources: [src/main/generated/options/soot/options/SparkOptions.java:1-30](), [src/main/generated/options/soot/options/ShimpleOptions.java:30-67]()

### Common Option Accessor Pattern

All generated option classes follow this pattern:

```java
public class SparkOptions {
    private Map<String, String> options;
    
    public SparkOptions(Map<String, String> options) {
        this.options = options;
    }
    
    // Boolean option
    public boolean verbose() {
        return soot.PhaseOptions.getBoolean(options, "verbose");
    }
    
    // Multi-valued option
    public int propagator() {
        return soot.PhaseOptions.getInt(options, "propagator");
    }
    
    // String option
    public String dump_pag() {
        return soot.PhaseOptions.getString(options, "dump-pag");
    }
}
```

Sources: [src/main/generated/options/soot/options/SparkOptions.java:32-600]()

---

## Eclipse Plugin Integration

The Eclipse plugin provides a GUI for configuring phase options through the `PhaseOptionsDialog` class.

### Dialog Structure

```mermaid
graph TB
    Dialog["PhaseOptionsDialog<br/>Main Dialog Window"]
    
    subgraph "UI Hierarchy"
        PageContainer["Page Container<br/>Stack Layout"]
        
        GeneralPage["General Options Page"]
        JBPage["jb Pack Page"]
        CGPage["cg Pack Page"]
        CGSparkPage["cg.spark Page"]
        JOPPage["jop Pack Page"]
        
        PageContainer --> GeneralPage
        PageContainer --> JBPage
        PageContainer --> CGPage
        PageContainer --> CGSparkPage
        PageContainer --> JOPPage
    end
    
    subgraph "Widget Types"
        BoolWidget["Boolean Widget<br/>Checkbox"]
        MultiWidget["Multi-Value Widget<br/>Dropdown"]
        IntWidget["Integer Widget<br/>Text Field"]
        StrWidget["String Widget<br/>Text Field"]
    end
    
    Dialog --> PageContainer
    JBPage --> BoolWidget
    CGSparkPage --> MultiWidget
    CGSparkPage --> IntWidget
    JOPPage --> BoolWidget
    
    PhaseOpts["PhaseOptions.v()"]
    Dialog -.->|"reads/writes"| PhaseOpts
```

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:54-171]()

### UI Components

**Page Initialization (lines 54-166):**
- Each pack and major phase gets its own page in a stack layout
- Pages are created by generated `*Create()` methods
- Widget types map to option types (boolean → checkbox, multi-valued → dropdown)

**Radio Groups (lines 173-201):**
- Mutually exclusive options grouped together
- Used for call graph builder selection (`cg.cha`, `cg.spark`, `cg.paddle`)

**Enable Groups (lines 203-627):**
- Parent/child enable relationships
- Disabling a pack disables all its phases
- Example: Disabling `jb` disables `jb.ls`, `jb.cp`, etc.

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:173-627]()

---

## Example: Common Phase Configurations

### Minimal Jimple Generation

```bash
# Fast body creation with minimal cleanup
java soot.Main MyClass \
    -p jb.dae off \
    -p jb.cp off \
    -p jb.uce off
```

### Aggressive Optimization

```bash
# Enable whole-program optimization with inlining
java soot.Main MyClass -w \
    -p wjop.si enabled:true \
    -p wjop.si expansion-factor:3 \
    -p wjop.si max-inlinee-size:100 \
    -p jop enabled:true
```

### Precise Call Graph Analysis

```bash
# Spark with context sensitivity
java soot.Main MyClass -w \
    -p cg.spark enabled:true \
    -p cg.spark verbose:true \
    -p cg.spark on-fly-cg:true \
    -p cg.spark cs-demand:true
```

### Debug Mode for Specific Phase

```bash
# Enable verbose output for Spark
java soot.Main MyClass -w \
    -p cg.spark verbose:true \
    -p cg.spark dump-pag:spark_pag.txt \
    -p cg.spark dump-solution:spark_solution.txt
```

Sources: [doc/soot_options.htm:290-450]()

---

## PhaseOptions Class Reference

The `PhaseOptions` singleton manages all phase option storage and retrieval.

### Core API

```java
// Singleton access
PhaseOptions po = PhaseOptions.v();

// Set phase option (string parsing)
po.setPhaseOption("jb.cp", "enabled:false");
po.setPhaseOption("cg.spark", "verbose:true,on-fly-cg:true");

// Get phase options as map
Map<String, String> sparkOpts = po.getPhaseOptions("cg.spark");

// Helper methods for typed access
public static boolean getBoolean(Map<String, String> opts, String name);
public static int getInt(Map<String, String> opts, String name);
public static float getFloat(Map<String, String> opts, String name);
public static String getString(Map<String, String> opts, String name);
```

### Integration with PackManager

```java
// PhaseOptions is linked to PackManager
PhaseOptions.v().setPackManager(PackManager.v());

// When a pack executes, it queries phase options
public void apply() {
    Map<String, String> opts = PhaseOptions.v().getPhaseOptions(getPhaseName());
    for (Transform t : this) {
        if (isEnabled(t, opts)) {
            t.apply(opts);
        }
    }
}
```

Sources: [src/main/java/soot/PackManager.java:145-148](), [src/main/generated/singletons/soot/Singletons.java:37-49]()

---

## Generated Documentation

Soot automatically generates comprehensive documentation for all phase options:

### HTML Documentation

The `soot_options.htm` file provides complete phase option reference:
- Organized by pack hierarchy
- Each phase lists all options with descriptions
- Default values and allowed values shown
- Includes examples

Generated from: [src/main/xml/options/soot_options.xml:1-6]() via [src/main/xml/options/make-soot-options.xsl:1-15]()

### Option Generation Pipeline

```mermaid
graph LR
    XML["soot_options.xml<br/>Single Source of Truth"]
    
    XSLT1["make-soot-options.xsl"]
    XSLT2["eclipse-plugin.xsl"]
    XSLT3["ant-task.xsl"]
    
    Options["Options.java<br/>CLI Parser"]
    PhaseDialog["PhaseOptionsDialog.java<br/>Eclipse UI"]
    AntTask["AntTask.java<br/>Ant Integration"]
    HTML["soot_options.htm<br/>Documentation"]
    PhaseClasses["SparkOptions.java<br/>ShimpleOptions.java<br/>etc."]
    
    XML --> XSLT1
    XML --> XSLT2
    XML --> XSLT3
    
    XSLT1 --> Options
    XSLT1 --> HTML
    XSLT1 --> PhaseClasses
    XSLT2 --> PhaseDialog
    XSLT3 --> AntTask
```

Sources: [src/main/xml/options/soot_options.xml:1-6](), [src/main/xml/options/make-soot-options.xsl:1-135](), [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java:1-33]()

---

## Best Practices

### When to Use Phase Options

1. **Performance Tuning**: Disable expensive analyses not needed for your use case
2. **Debugging**: Enable verbose output for specific phases
3. **Precision vs. Speed**: Configure call graph analysis precision
4. **Output Control**: Control what information gets dumped to files

### Common Pitfalls

1. **Automatic Enabling**: Remember that specifying any option enables the phase
2. **Pack vs. Phase**: Use correct identifier (e.g., `cg.spark` not just `spark`)
3. **Dependency Chains**: Some phases require others (e.g., whole-program packs need call graph)
4. **Type Safety**: Use generated option classes for complex configurations

### Performance Tips

```bash
# Fast compilation: disable most optimizations
-p jb.dae off -p jb.cp off -p jb.uce off -p jop off

# Precise analysis: enable thorough call graph
-p cg.spark on-fly-cg:true,verbose:false

# Memory constrained: use simpler analyses
-p cg.cha enabled:true -p cg.spark enabled:false
```

Sources: [src/main/xml/options/soot_options.xml:119-220]()

---

# Page: Build and Deployment

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.classpath](.classpath)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.project](.project)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)

</details>



This document describes Soot's Maven-based build system, continuous integration pipeline, and deployment process. It covers how Soot is built from source, tested, packaged, and published to Maven Central, as well as how to integrate Soot as a dependency in your projects.

For information about configuring Soot's options system, see [Options System Architecture](#2.1). For details about the testing framework, see [Testing Framework](#6.2).

---

## Maven Build System

Soot uses Maven as its primary build tool with a complex multi-phase build process that includes code generation, compilation, testing, and packaging.

### Project Coordinates

The project is configured in [pom.xml:1-78]() with the following Maven coordinates:

| Property | Value |
|----------|-------|
| GroupId | `org.soot-oss` |
| ArtifactId | `soot` |
| Version | `4.7.0-SNAPSHOT` |
| Java Version | 11 (source and target) |
| License | LGPL 2.1 |

The final artifact name is `sootclasses-trunk` as specified in [pom.xml:79]().

### Build Lifecycle Overview

```mermaid
graph TB
    subgraph "Code Generation Phase"
        XML_Transform["xml-maven-plugin<br/>XSLT Transformations"]
        Singletons["Generate Singletons.java<br/>from singletons.xml"]
        Options["Generate Options.java<br/>from soot_options.xml"]
        AntTask["Generate AntTask.java"]
        PhaseDialog["Generate PhaseOptionsDialog.java<br/>for Eclipse"]
        HTMLDoc["Generate soot_options.html<br/>Documentation"]
    end
    
    subgraph "Source Addition Phase"
        BuildHelper["build-helper-maven-plugin<br/>Add Generated Sources"]
        GenSingletons["src/main/generated/singletons"]
        GenOptions["src/main/generated/options"]
        GenSableCC["src/main/generated/sablecc"]
        GenProtobuf["src/main/generated/protobuf"]
    end
    
    subgraph "Compilation Phase"
        MainCompile["maven-compiler-plugin<br/>Compile Main Sources"]
        TestTargets["Compile System Test Targets<br/>→ systemTest-target-classes"]
        TestCompile["Compile System Tests<br/>→ systemTest-classes"]
    end
    
    subgraph "Testing Phase"
        Surefire["maven-surefire-plugin<br/>Run Tests"]
        UnitTests["Unit Tests<br/>src/test/java"]
        SystemTests["System Tests<br/>src/systemTest/java"]
    end
    
    subgraph "Validation Phase"
        Checkstyle["maven-checkstyle-plugin<br/>Code Style Check"]
        License["license-maven-plugin<br/>License Header Check"]
    end
    
    subgraph "Packaging Phase"
        JAR["maven-jar-plugin<br/>Create soot.jar<br/>Main-Class: soot.Main"]
        Assembly["maven-assembly-plugin<br/>jar-with-dependencies"]
        Sources["maven-source-plugin<br/>Source JAR"]
        Javadoc["maven-javadoc-plugin<br/>Javadoc JAR"]
    end
    
    XML_Transform --> Singletons
    XML_Transform --> Options
    XML_Transform --> AntTask
    XML_Transform --> PhaseDialog
    XML_Transform --> HTMLDoc
    
    Singletons --> GenSingletons
    Options --> GenOptions
    GenSingletons --> BuildHelper
    GenOptions --> BuildHelper
    GenSableCC --> BuildHelper
    GenProtobuf --> BuildHelper
    
    BuildHelper --> MainCompile
    MainCompile --> TestTargets
    TestTargets --> TestCompile
    TestCompile --> Surefire
    Surefire --> UnitTests
    Surefire --> SystemTests
    
    SystemTests --> Checkstyle
    Checkstyle --> License
    License --> JAR
    JAR --> Assembly
    Assembly --> Sources
    Sources --> Javadoc
```

**Maven Build Phase Flow**: The build starts with XML transformations to generate code, adds generated sources to the compilation path, compiles main and test code separately, runs tests, validates style and licenses, and finally packages the artifacts.

Sources: [pom.xml:78-441]()

### Code Generation

Soot uses XSLT transformations to generate Java code from XML definitions. The `xml-maven-plugin` ([pom.xml:81-175]()) performs the following transformations:

#### Singletons Generation
- **Input**: [src/main/xml/singletons/singletons.xml]()
- **Stylesheet**: [src/main/xml/singletons/make-singletons.xsl]()
- **Output**: [src/main/generated/singletons/soot/Singletons.java]()

#### Options System Generation
Multiple files are generated from the single source of truth:

| Output File | Stylesheet | Purpose |
|-------------|------------|---------|
| `Options.java` | `make-soot-options.xsl` | Command-line parser |
| `AntTask.java` | `ant-task.xsl` | Ant build task integration |
| `PhaseOptionsDialog.java` | `phase_options_dialog.xsl` | Eclipse plugin UI |
| `soot_options.html` | `soot_options.xsl` | HTML documentation |

All are generated from [src/main/xml/options/soot_options.xml]() as shown in [pom.xml:110-165]().

The `build-helper-maven-plugin` ([pom.xml:231-252]()) adds these generated directories to the source path:
- `src/main/generated/singletons`
- `src/main/generated/sablecc`
- `src/main/generated/options`
- `src/main/generated/protobuf`

Sources: [pom.xml:81-175](), [pom.xml:231-252]()

### Compilation Configuration

The `maven-compiler-plugin` is configured with Java 11 source and target ([pom.xml:253-291]()):

```mermaid
graph LR
    subgraph "Main Compilation"
        MainSrc["src/main/java"]
        GeneratedSrc["Generated Sources"]
        MainOut["target/classes"]
    end
    
    subgraph "Test Target Compilation"
        TestTargets["src/systemTest/targets"]
        TestTargetOut["target/systemTest-target-classes"]
    end
    
    subgraph "System Test Compilation"
        SystemTest["src/systemTest/java"]
        SystemTestOut["target/systemTest-classes"]
    end
    
    MainSrc --> MainOut
    GeneratedSrc --> MainOut
    TestTargets --> TestTargetOut
    SystemTest --> SystemTestOut
    
    TestTargetOut -.->|"used by"| SystemTestOut
```

**Compilation Structure**: Main sources and generated code compile to `target/classes`. System test targets (Java code to be analyzed by Soot) compile separately to `systemTest-target-classes`, which are then used by system tests in `systemTest-classes`.

The system test targets are compiled first ([pom.xml:262-275]()), followed by the actual system tests ([pom.xml:276-289]()). This separation allows Soot to analyze the pre-compiled test target classes.

Sources: [pom.xml:253-291]()

### Testing Framework

The `maven-surefire-plugin` ([pom.xml:292-339]()) executes two types of tests:

**Test Configuration**:
- **Fork Mode**: `reuseForks=false`, `forkCount=1` - Each test runs in a fresh JVM
- **Java Module Arguments**: Required for Java 11+ compatibility ([pom.xml:307-314]())
  ```
  --add-opens=java.base/java.lang=ALL-UNNAMED
  --add-opens=java.base/java.util=ALL-UNNAMED
  --add-opens=java.base/java.util.regex=ALL-UNNAMED
  --add-opens=java.base/java.util.stream=ALL-UNNAMED
  --add-opens=java.base/java.io=ALL-UNNAMED
  --add-opens=java.base/java.net=ALL-UNNAMED
  ```
- **Test Exclusion**: Controlled by `testcase.groups.excluded` property ([pom.xml:75]())

**Test Executions**:
1. **System Tests** ([pom.xml:317-330]()): Tests from `src/systemTest/java` that verify end-to-end Soot functionality
2. **Unit Tests** ([pom.xml:331-337]()): Standard JUnit tests from `src/test/java`

Sources: [pom.xml:292-339](), [pom.xml:75]()

### Validation and Quality Checks

#### Checkstyle Validation

The `maven-checkstyle-plugin` ([pom.xml:353-381]()) enforces code style guidelines:

- **Configuration**: [codingstyle/soot_checkstyle_checks.xml]()
- **Version**: Checkstyle 8.18
- **Phase**: `verify`
- **Behavior**: Fails build on violations if `checkstyle.failOnViolation=true` ([pom.xml:73]())

#### License Header Validation

The `license-maven-plugin` ([pom.xml:382-410]()) validates LGPL 2.1 license headers:

- **License**: `lgpl_v2_1`
- **Inception Year**: 1997
- **Organization**: Raja Vallée-Rai and others
- **Checked Directories**: `src/main/java`, `src/test/java`, `src/systemTest/java`, `src/systemTest/targets`
- **Phase**: `verify`
- **Behavior**: Fails build on missing headers if `licence-check.failOnMissingHeader=true` ([pom.xml:74]())

Sources: [pom.xml:353-410](), [pom.xml:69-74]()

### Packaging Artifacts

#### Standard JAR

The `maven-jar-plugin` ([pom.xml:340-352]()) creates the main JAR with manifest:
- **Main-Class**: `soot.Main` ([pom.xml:348]())
- **Output**: `sootclasses-trunk.jar`

#### Fat JAR with Dependencies

The `maven-assembly-plugin` ([pom.xml:411-426]()) creates an uber-JAR:
- **Descriptor**: `jar-with-dependencies`
- **Output**: `sootclasses-trunk-jar-with-dependencies.jar`
- **Purpose**: All-in-one JAR including all dependencies

#### Source and Javadoc JARs

Generated by `maven-source-plugin` ([pom.xml:427-431]()) and `maven-javadoc-plugin` ([pom.xml:432-439]()) when the `deploy` profile is active.

Sources: [pom.xml:340-439]()

### Dependencies

```mermaid
graph TB
    subgraph "Core Dependencies"
        CommonsIO["commons-io:2.17.0"]
        Dexlib["org.smali:dexlib2:2.5.2<br/>DEX Processing"]
        ASM["org.ow2.asm:asm:9.8<br/>Bytecode Reading"]
        AXML["de.upb.cs.swt:axml:2.1.3<br/>Android XML"]
        Heros["de.upb.cs.swt:heros:1.2.3<br/>IFDS Framework"]
    end
    
    subgraph "Utility Dependencies"
        Javassist["org.javassist:javassist:3.30.2-GA<br/>provided"]
        XMLPull["xmlpull:xmlpull:1.1.3.4d_b4_min"]
        Ant["org.apache.ant:ant:1.10.15<br/>provided"]
    end
    
    subgraph "Java 11+ Support"
        JakartaAnnotation["jakarta.annotation-api:3.0.0"]
        JakartaXML["jakarta.xml.bind-api:4.0.2"]
        JAXBRuntime["jaxb-runtime:4.0.5"]
    end
    
    subgraph "Logging"
        SLF4JAPI["slf4j-api:2.0.16"]
        SLF4JSimple["slf4j-simple:2.0.16<br/>test"]
    end
    
    subgraph "Testing"
        JUnit["junit:4.13.2<br/>test"]
        Hamcrest["hamcrest-all:1.3<br/>test"]
        Mockito["mockito-core:3.6.0<br/>test"]
        PowerMock["powermock:2.0.9<br/>test"]
    end
    
    subgraph ".NET Support"
        Protobuf["protobuf-java:3.25.5"]
        ProtobufUtil["protobuf-java-util:3.25.5"]
    end
```

**.NET Support Dependencies**: Soot uses Protocol Buffers for .NET assembly processing. The ASM library handles JVM bytecode, while Dexlib2 processes Android DEX files.

Key dependency versions are declared in properties ([pom.xml:54-77]()):
- `asm.version`: 9.8
- `maven.compiler.source/target`: 11

Sources: [pom.xml:442-581]()

---

## CI/CD Pipeline

Soot uses GitHub Actions for continuous integration and deployment. The workflow is defined in [.github/workflows/ci.yml:1-98]().

### Pipeline Architecture

```mermaid
graph TB
    subgraph "Triggers"
        Push["Push to any branch"]
        PR["Pull Request"]
    end
    
    subgraph "Job 1: StyleAndLicense"
        Checkout1["Checkout Code"]
        Java8["Setup Java 8"]
        StyleCheck["mvn checkstyle:check"]
        LicenseCheck["mvn license:check-file-header"]
    end
    
    subgraph "Job 2: BuildAndTest"
        Checkout2["Checkout Code"]
        JavaMatrix["Setup Java<br/>Matrix: 11, 17, 21"]
        Build["mvn clean test"]
        Profile["Profile: Java11/Java17/Java21"]
    end
    
    subgraph "Job 3: DeployArtifacts"
        Condition["Branch: master, develop, umbrella"]
        Checkout3["Checkout Code"]
        Java11Setup["Setup Java 11<br/>+ GPG Keys"]
        Deploy["mvn deploy -P deploy"]
        Version["Extract Version"]
        DocOrganize["Organize JavaDoc & Options HTML"]
        GHPages["Deploy to GitHub Pages"]
    end
    
    Push --> Checkout1
    PR --> Checkout1
    Push --> Checkout2
    PR --> Checkout2
    
    Checkout1 --> Java8
    Java8 --> StyleCheck
    StyleCheck --> LicenseCheck
    
    Checkout2 --> JavaMatrix
    JavaMatrix --> Build
    Build --> Profile
    
    Profile --> Condition
    Condition --> Checkout3
    Checkout3 --> Java11Setup
    Java11Setup --> Deploy
    Deploy --> Version
    Version --> DocOrganize
    DocOrganize --> GHPages
```

**CI/CD Pipeline Flow**: Style checks run first on Java 8. Then tests run in parallel on Java 11, 17, and 21. If on a deployment branch, artifacts are signed and published to Maven Central, and documentation is deployed to GitHub Pages.

Sources: [.github/workflows/ci.yml:1-98]()

### Job 1: Style and License Conformity

**Job Configuration**: [.github/workflows/ci.yml:10-27]()

This job runs on `ubuntu-latest` with Java 8 and performs two checks:

1. **Style Check**:
   ```bash
   mvn -B --no-transfer-progress clean checkstyle:check -Dcheckstyle.failOnViolation=true
   ```

2. **License Check**:
   ```bash
   mvn -B --no-transfer-progress clean license:check-file-header -Dlicence-check.failOnMissingHeader=true
   ```

Both checks use the `if: always()` condition to ensure both run even if one fails ([.github/workflows/ci.yml:21](), [.github/workflows/ci.yml:25]()).

Sources: [.github/workflows/ci.yml:10-27]()

### Job 2: Build and Test

**Job Configuration**: [.github/workflows/ci.yml:29-46]()

This job uses a matrix strategy to test Soot on multiple Java versions:

| Java Version | Test Profile | Excluded Test Groups |
|--------------|--------------|----------------------|
| 11 | `Java11` | None |
| 17 | `Java11` | None |
| 21 | `Java11` | None |

The matrix is defined in [.github/workflows/ci.yml:33-34]():
```yaml
matrix:
  java_version: [ '11', '17', '21' ]
```

Each variant executes:
```bash
mvn -B --no-transfer-progress clean test -PJava${{ matrix.java_version }}
```

The Java version profiles are defined in [pom.xml:595-613]() and control which test groups are excluded via the `testcase.groups.excluded` property.

Sources: [.github/workflows/ci.yml:29-46](), [pom.xml:595-613]()

### Job 3: Deploy Artifacts

**Job Configuration**: [.github/workflows/ci.yml:48-98]()

This job only runs on specific branches:
```yaml
if: github.ref == 'refs/heads/master' || github.ref == 'refs/heads/develop' || github.ref == 'refs/heads/umbrella'
```

**Deployment Steps**:

1. **Setup Java with Security**:
   - Java 11, Adopt distribution
   - Configure GPG signing ([.github/workflows/ci.yml:56-66]())
   - Set Maven Central credentials via environment variables

2. **Deploy to Maven Central** ([.github/workflows/ci.yml:67-72]()):
   ```bash
   mvn -B -U clean deploy -P deploy -DskipTests -Dcheckstyle.failOnViolation=true
   ```
   Environment variables:
   - `MAVEN_USERNAME`: Nexus username (secret)
   - `MAVEN_CENTRAL_TOKEN`: Nexus token (secret)
   - `MAVEN_GPG_PASSPHRASE`: GPG key passphrase (secret)

3. **Extract Version** ([.github/workflows/ci.yml:74-76]()):
   ```bash
   echo ::set-output name=version::$(mvn help:evaluate -Dexpression=project.version -q -DforceStdout)
   ```

4. **Organize Documentation** ([.github/workflows/ci.yml:78-89]()):
   - Unzip JavaDoc JAR to `build/docs/$VERSION/jdoc/`
   - Copy `soot_options.html` and `soot_options.css` to `build/docs/$VERSION/options/`
   - Copy `index.html` to `build/docs/`

5. **Deploy to GitHub Pages** ([.github/workflows/ci.yml:92-97]()):
   - Action: `JamesIves/github-pages-deploy-action@4.1.5`
   - Branch: `gh-pages`
   - Folder: `build/`
   - Clean: `false` (preserve existing files)

Sources: [.github/workflows/ci.yml:48-98]()

---

## Deployment to Maven Central

Soot uses the Maven Central Publisher API for deployment via the `central-publishing-maven-plugin`. The deployment profile is activated with `-P deploy` or by setting the `deploy` property ([pom.xml:614-696]()).

### Deploy Profile Configuration

```mermaid
graph TB
    subgraph "Deploy Profile Activation"
        Property["Property: deploy=true"]
        ProfileActive["Profile 'deploy' activated"]
    end
    
    subgraph "Artifact Signing"
        GPGPlugin["maven-gpg-plugin:3.2.6"]
        SignPhase["Phase: verify"]
        GPGArgs["--batch<br/>--pinentry-mode loopback"]
        Signature["Create .asc signatures"]
    end
    
    subgraph "Additional Artifacts"
        SourcePlugin["maven-source-plugin<br/>Attach sources"]
        JavadocPlugin["maven-javadoc-plugin<br/>Attach javadocs"]
        AssemblyPlugin["maven-assembly-plugin<br/>jar-with-dependencies"]
    end
    
    subgraph "Publishing"
        CentralPlugin["central-publishing-maven-plugin:0.8.0"]
        ServerID["serverId: central"]
        WaitPublished["waitUntil: published"]
        AutoPublish["autoPublish: true"]
        MavenCentral["Maven Central Repository"]
    end
    
    Property --> ProfileActive
    ProfileActive --> GPGPlugin
    ProfileActive --> SourcePlugin
    ProfileActive --> JavadocPlugin
    ProfileActive --> AssemblyPlugin
    
    GPGPlugin --> SignPhase
    SignPhase --> GPGArgs
    GPGArgs --> Signature
    
    SourcePlugin --> CentralPlugin
    JavadocPlugin --> CentralPlugin
    AssemblyPlugin --> CentralPlugin
    Signature --> CentralPlugin
    
    CentralPlugin --> ServerID
    ServerID --> WaitPublished
    WaitPublished --> AutoPublish
    AutoPublish --> MavenCentral
```

**Deployment Flow**: The deploy profile activates additional plugins to generate sources, javadocs, and fat JAR. All artifacts are signed with GPG, then published to Maven Central using the central-publishing-maven-plugin, which waits for publication to complete.

Sources: [pom.xml:614-696]()

### GPG Signing

The `maven-gpg-plugin` ([pom.xml:635-656]()) signs all artifacts during the `verify` phase:

**Configuration**:
- **Version**: 3.2.6
- **Execution**: `sign-artifacts`
- **GPG Arguments** ([pom.xml:647-652]()):
  - `--batch`: Non-interactive mode
  - `--pinentry-mode loopback`: Allow passphrase via environment variable
- **Passphrase Source**: `MAVEN_GPG_PASSPHRASE` environment variable

### Central Publishing Configuration

The `central-publishing-maven-plugin` ([pom.xml:624-634]()) handles the upload:

| Property | Value | Purpose |
|----------|-------|---------|
| `publishingServerId` | `central` | Matches server ID in settings |
| `waitUntil` | `published` | Wait for publication to complete |
| `autoPublish` | `true` | Automatically release after validation |

**Credentials**: Configured via Maven settings.xml:
- `MAVEN_USERNAME`: Central Publisher username
- `MAVEN_CENTRAL_TOKEN`: Central Publisher token

Sources: [pom.xml:624-656]()

### Deployment Artifacts

When the deploy profile is active, the following artifacts are generated and published:

1. **Main JAR**: `sootclasses-trunk.jar`
2. **Fat JAR**: `sootclasses-trunk-jar-with-dependencies.jar`
3. **Sources JAR**: `sootclasses-trunk-sources.jar` ([pom.xml:657-668]())
4. **Javadoc JAR**: `sootclasses-trunk-javadoc.jar` ([pom.xml:669-680]())
5. **POM**: `pom.xml`
6. **Signatures**: `.asc` files for all artifacts

All artifacts are signed with GPG and uploaded to Maven Central.

Sources: [pom.xml:657-693]()

---

## Using Soot as a Dependency

Soot artifacts are available from Maven Central (releases) and Sonatype Snapshots (development builds).

### Repository Configuration

```mermaid
graph LR
    subgraph "Release Builds"
        Master["master branch commits"]
        MavenCentral["Maven Central<br/>org.soot-oss:soot:4.6.0"]
    end
    
    subgraph "Development Builds"
        Develop["develop branch commits"]
        SonatypeSnapshots["Sonatype Snapshots<br/>org.soot-oss:soot:4.7.0-SNAPSHOT"]
    end
    
    Master --> MavenCentral
    Develop --> SonatypeSnapshots
```

**Release vs Snapshot**: Release builds from the master branch are deployed to Maven Central with stable version numbers. Development builds from the develop branch are deployed to Sonatype Snapshots with -SNAPSHOT suffix.

Sources: [README.md:54-93]()

### Maven Integration

#### Release Version

To use a stable release ([README.md:58-66]()):

```xml
<dependencies>
  <dependency>
    <groupId>org.soot-oss</groupId>
    <artifactId>soot</artifactId>
    <version>4.6.0</version>
  </dependency>
</dependencies>
```

#### Snapshot Version

To use the latest development build ([README.md:74-91]()):

```xml
<dependencies>
  <dependency>
    <groupId>org.soot-oss</groupId>
    <artifactId>soot</artifactId>
    <version>4.7.0-SNAPSHOT</version>
  </dependency>
</dependencies>

<repositories>
  <repository>
      <id>sonatype-snapshots</id>
      <url>https://oss.sonatype.org/content/repositories/snapshots</url>
      <releases>
          <enabled>false</enabled>
      </releases>
  </repository>
</repositories>
```

The snapshot repository is already configured in Soot's POM ([pom.xml:583-594]()) for internal use.

Sources: [README.md:58-93](), [pom.xml:583-594]()

### Gradle Integration

For Gradle projects, use the following syntax:

**Release Version**:
```groovy
repositories {
    mavenCentral()
}

dependencies {
    implementation 'org.soot-oss:soot:4.6.0'
}
```

**Snapshot Version**:
```groovy
repositories {
    maven { 
        url 'https://oss.sonatype.org/content/repositories/snapshots'
    }
}

dependencies {
    implementation 'org.soot-oss:soot:4.7.0-SNAPSHOT'
}
```

### Direct JAR Download

For projects not using a build system, pre-built JARs can be downloaded directly ([README.md:95-103]()):

**Release Builds**:
- Maven Central: https://repo1.maven.org/maven2/org/soot-oss/soot/

**Snapshot Builds**:
- Sonatype Snapshots: https://oss.sonatype.org/content/repositories/snapshots/org/soot-oss/soot/

Two JAR types are available:
1. `soot-<VERSION>.jar` - Soot only, manual dependency management required
2. `soot-<VERSION>-jar-with-dependencies.jar` - All-in-one JAR with dependencies included

Sources: [README.md:95-103]()

---

## Building Soot from Source

### Prerequisites

- **JDK 11 or higher**: Required for compilation ([pom.xml:55-56]())
- **Maven 3.x**: Build tool
- **Git**: For cloning the repository

### Clone Repository

```bash
git clone https://github.com/soot-oss/soot.git
cd soot
```

Soot follows the git-flow branching model ([README.md:110-111]()):
- **master**: Stable releases and hotfixes
- **develop**: Active development, updated daily

### Build Commands

#### Standard Build

```bash
mvn clean install
```

This executes:
1. XML transformations to generate code
2. Compilation of main sources
3. Compilation of test targets and tests
4. Test execution
5. Style and license validation
6. JAR packaging

#### Build with Specific Java Version Profile

```bash
mvn clean install -PJava11
```

Available profiles ([pom.xml:595-613]()):
- `Java8`: Excludes Java 9 and Java 11 tests
- `Java9`: Excludes Java 11 tests  
- `Java11`: Runs all tests

#### Skip Tests

```bash
mvn clean install -DskipTests
```

#### Create Fat JAR

```bash
mvn clean package assembly:single
```

Creates `target/sootclasses-trunk-jar-with-dependencies.jar`

#### Verify Code Quality

```bash
mvn clean verify
```

This runs the full build plus:
- Checkstyle validation ([pom.xml:365-371]())
- License header validation ([pom.xml:402-408]())

**Important**: Pull requests must pass `mvn clean verify` ([CONTRIBUTING.md:29]()).

Sources: [README.md:104-106](), [pom.xml:595-613](), [CONTRIBUTING.md:29]()

### Generated Source Directories

After the build, the following directories contain generated code:

| Directory | Contents | Generator |
|-----------|----------|-----------|
| `src/main/generated/singletons/` | `Singletons.java` | XSLT from `singletons.xml` |
| `src/main/generated/options/` | `Options.java`, `AntTask.java` | XSLT from `soot_options.xml` |
| `src/main/generated/sablecc/` | SableCC parser classes | SableCC compiler |
| `src/main/generated/protobuf/` | Protocol buffer classes | Protocol buffer compiler |

These directories are added to the source path by the `build-helper-maven-plugin` ([pom.xml:243-248]()).

### Eclipse Integration

Soot includes Eclipse project files:
- [.project:1-24]() - Eclipse project configuration
- [.classpath:1-69]() - Eclipse classpath configuration

The classpath includes all generated source directories ([.classpath:23-40]()):
- `src/main/generated/options`
- `src/main/generated/sablecc`
- `src/main/generated/singletons`
- `src/main/generated/protobuf`

To import into Eclipse:
1. File → Import → Existing Maven Projects
2. Select the soot directory
3. Eclipse will use the Maven configuration from `pom.xml`

The project is configured with:
- **Java SE 11** ([.classpath:46-50]())
- **Maven nature** ([.project:21]())
- **Maven 2 classpath container** ([.classpath:51-55]())

Sources: [.project:1-24](), [.classpath:1-69](), [pom.xml:243-248]()

### Testing the Build

After building, run Soot to verify the installation:

```bash
java -jar target/sootclasses-trunk.jar --version
```

Expected output:
```
Soot version 4.7.0-SNAPSHOT
Copyright (C) 1997-2010 Raja Vallee-Rai and others.
...
```

The version string is extracted from the JAR manifest's Implementation-Version ([src/main/java/soot/Main.java:54-55]()), which is set during packaging.

Sources: [src/main/java/soot/Main.java:54-79]()

---

## Build Profiles

Maven profiles control test execution based on Java version compatibility.

### Java Version Profiles

Three profiles are defined in [pom.xml:595-613]():

```mermaid
graph TB
    subgraph "Java8 Profile"
        J8["Profile: Java8"]
        J8Exclude["Exclude: Java9Test, Java11Test"]
    end
    
    subgraph "Java9 Profile"
        J9["Profile: Java9"]
        J9Exclude["Exclude: Java11Test"]
    end
    
    subgraph "Java11 Profile"
        J11["Profile: Java11"]
        J11Exclude["Exclude: none"]
    end
    
    J8 --> J8Exclude
    J9 --> J9Exclude
    J11 --> J11Exclude
```

**Profile Test Exclusion**: Each profile excludes specific test categories based on Java language features. Java 8 excludes all module-related tests, Java 9 excludes only Java 11-specific tests, and Java 11 runs all tests.

| Profile | Property Value | Tests Run |
|---------|----------------|-----------|
| Default | `categories.Java9Test,categories.Java11Test` | Java 8 compatible tests only |
| `Java8` | `categories.Java9Test,categories.Java11Test` | Java 8 compatible tests only |
| `Java9` | `categories.Java11Test` | Java 8 and 9 compatible tests |
| `Java11` | *(empty)* | All tests including Java 11 features |

Activate a profile with:
```bash
mvn clean test -PJava11
```

The `testcase.groups.excluded` property is used by Surefire's `excludedGroups` configuration ([pom.xml:306]()).

Sources: [pom.xml:595-613](), [pom.xml:306]()

### Deploy Profile

The deploy profile ([pom.xml:614-696]()) is activated when deploying to Maven Central. It adds:

1. **central-publishing-maven-plugin**: Maven Central Publisher API
2. **maven-gpg-plugin**: Artifact signing
3. **maven-source-plugin**: Source JAR generation
4. **maven-javadoc-plugin**: Javadoc JAR generation
5. **maven-assembly-plugin**: Fat JAR with dependencies

Activation:
```bash
mvn clean deploy -P deploy
```

Or via property:
```bash
mvn clean deploy -Ddeploy=true
```

Sources: [pom.xml:614-696]()

---

## Troubleshooting

### Build Failures

**Checkstyle Violations**:
```bash
mvn checkstyle:check
```
Fix style issues according to [codingstyle/soot_checkstyle_checks.xml]() or see [CONTRIBUTING.md:14-23]() for formatting guides.

**License Header Issues**:
```bash
mvn license:check-file-header
```
Add LGPL 2.1 headers to files. See [CONTRIBUTING.md:25-27]() for requirements.

**Out of Memory**:
Increase Maven memory:
```bash
export MAVEN_OPTS="-Xmx2g -Xss2m"
mvn clean install
```

Referenced in [src/main/java/soot/Main.java:145-153]() for runtime errors.

### Test Failures

**Java Version Mismatch**:
Use the appropriate profile:
```bash
mvn clean test -PJava11
```

**Module Access Issues**:
The build includes module access flags for Java 11+ ([pom.xml:307-314]()). If you see module access errors, ensure these arguments are present in your test execution.

Sources: [CONTRIBUTING.md:14-30](), [src/main/java/soot/Main.java:145-153](), [pom.xml:307-314]()

---

# Page: Core Systems

# Core Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootClass.java](src/main/java/soot/SootClass.java)
- [src/main/java/soot/SootField.java](src/main/java/soot/SootField.java)
- [src/main/java/soot/SootMethod.java](src/main/java/soot/SootMethod.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/jbco/util/BodyBuilder.java](src/main/java/soot/jbco/util/BodyBuilder.java)
- [src/main/java/soot/jimple/paddle/PaddleField.java](src/main/java/soot/jimple/paddle/PaddleField.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java](src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java)
- [src/main/java/soot/jimple/spark/pag/ArrayElement.java](src/main/java/soot/jimple/spark/pag/ArrayElement.java)
- [src/main/java/soot/jimple/spark/pag/Parm.java](src/main/java/soot/jimple/spark/pag/Parm.java)
- [src/main/java/soot/jimple/spark/pag/SparkField.java](src/main/java/soot/jimple/spark/pag/SparkField.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/main/java/soot/util/annotations/AnnotationElemSwitch.java](src/main/java/soot/util/annotations/AnnotationElemSwitch.java)
- [src/main/java/soot/util/annotations/AnnotationInstanceCreator.java](src/main/java/soot/util/annotations/AnnotationInstanceCreator.java)
- [src/main/java/soot/util/annotations/ClassLoaderUtils.java](src/main/java/soot/util/annotations/ClassLoaderUtils.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)

</details>



This page provides an overview of Soot's fundamental systems for program representation, class management, and type analysis. These core systems form the foundation upon which all analysis and transformation capabilities are built.

For information about the transformation pipeline and individual optimization passes, see [PackManager and Transformation Pipeline](#3.5). For call graph construction and points-to analysis, see [Analysis Infrastructure](#4). For bytecode processing details, see [Bytecode Processing](#5).

---

## Overview

Soot's core systems provide the essential infrastructure for loading, representing, and managing Java programs. The architecture centers around several key components:

- **Scene**: The global program state manager that maintains all classes, types, and configuration
- **Class Loading System**: Components for locating and loading classes from various sources
- **Program Representation**: Data structures (`SootClass`, `SootMethod`, `SootField`) that model Java programs
- **Resolution System**: Incremental loading of class information through resolution levels
- **Type System**: Efficient type representation and hierarchy management

These systems work together to provide a unified interface for accessing and manipulating program elements.

Sources: [src/main/java/soot/Scene.java:85-89](), [src/main/java/soot/SootClass.java:65-69](), [src/main/java/soot/SourceLocator.java:70-72]()

---

## System Architecture

The following diagram shows the relationships between core systems and their primary responsibilities:

**Core Systems Architecture**

```mermaid
graph TB
    subgraph "Global State Management"
        Scene["Scene<br/>(soot.Scene)<br/>Global singleton<br/>program state"]
        ModuleScene["ModuleScene<br/>(soot.ModuleScene)<br/>Java 9+ module support"]
    end
    
    subgraph "Class Loading Infrastructure"
        SourceLocator["SourceLocator<br/>(soot.SourceLocator)<br/>File discovery & caching"]
        ModulePathSourceLocator["ModulePathSourceLocator<br/>(soot.ModulePathSourceLocator)<br/>Module path handling"]
        SootResolver["SootResolver<br/>(soot.SootResolver)<br/>Incremental resolution"]
        SootModuleResolver["SootModuleResolver<br/>(soot.SootModuleResolver)<br/>Module-aware resolution"]
    end
    
    subgraph "Program Representation"
        SootClass["SootClass<br/>(soot.SootClass)<br/>Class metadata"]
        SootMethod["SootMethod<br/>(soot.SootMethod)<br/>Method metadata"]
        SootField["SootField<br/>(soot.SootField)<br/>Field metadata"]
        RefType["RefType<br/>(soot.RefType)<br/>Reference types"]
        ModuleRefType["ModuleRefType<br/>(soot.ModuleRefType)<br/>Module-qualified types"]
    end
    
    subgraph "Type System"
        TypeNumberer["TypeNumberer<br/>(Scene.typeNumberer)<br/>Type indexing"]
        SubSigNumberer["SubSigNumberer<br/>(Scene.subSigNumberer)<br/>Method signature indexing"]
    end
    
    subgraph "Resolution Levels"
        DANGLING["DANGLING<br/>Class reference only"]
        HIERARCHY["HIERARCHY<br/>Superclass & interfaces"]
        SIGNATURES["SIGNATURES<br/>Method & field signatures"]
        BODIES["BODIES<br/>Method implementations"]
    end
    
    Scene -->|"uses"| SourceLocator
    Scene -->|"uses"| SootResolver
    Scene -->|"manages"| SootClass
    Scene -->|"maintains"| TypeNumberer
    Scene -->|"maintains"| SubSigNumberer
    
    ModuleScene -->|"extends"| Scene
    ModuleScene -->|"uses"| ModulePathSourceLocator
    ModuleScene -->|"uses"| SootModuleResolver
    
    SourceLocator -->|"locates classes"| SootResolver
    SootResolver -->|"creates"| SootClass
    SootResolver -->|"progresses through"| DANGLING
    
    SootClass -->|"contains"| SootMethod
    SootClass -->|"contains"| SootField
    SootClass -->|"has type"| RefType
    SootClass -->|"resolution level"| HIERARCHY
    
    RefType -->|"module variant"| ModuleRefType
    
    DANGLING --> HIERARCHY
    HIERARCHY --> SIGNATURES
    SIGNATURES --> BODIES
```

Sources: [src/main/java/soot/Scene.java:88-130](), [src/main/java/soot/SootClass.java:73-98](), [src/main/java/soot/SootResolver.java:40-68](), [src/main/java/soot/ModuleScene.java:49-76]()

---

## Resolution Levels

Soot uses an incremental resolution strategy where classes are loaded through four distinct levels. Each level provides progressively more information about a class:

| Resolution Level | Constant | Description | Information Available |
|-----------------|----------|-------------|----------------------|
| **DANGLING** | `SootClass.DANGLING` (0) | Class reference exists but nothing loaded | Class name only |
| **HIERARCHY** | `SootClass.HIERARCHY` (1) | Type hierarchy information loaded | Superclass, interfaces, outer class |
| **SIGNATURES** | `SootClass.SIGNATURES` (2) | Member signatures loaded | Method/field names, types, modifiers |
| **BODIES** | `SootClass.BODIES` (3) | Method bodies loaded | Full method implementations |

The resolution system (`SootResolver`) maintains worklists for each level and processes them incrementally. Classes can request specific resolution levels, and dependencies are automatically resolved to appropriate levels.

```mermaid
graph LR
    DANGLING["DANGLING<br/>nameToClass map entry"]
    HIERARCHY["HIERARCHY<br/>extends/implements known"]
    SIGNATURES["SIGNATURES<br/>methods/fields known"]
    BODIES["BODIES<br/>implementations loaded"]
    
    DANGLING -->|"bringToHierarchy()"| HIERARCHY
    HIERARCHY -->|"bringToSignatures()"| SIGNATURES
    SIGNATURES -->|"bringToBodies()"| BODIES
    
    HIERARCHY -.->|"requires"| SuperHier["Superclass at HIERARCHY"]
    SIGNATURES -.->|"requires"| TypeSig["Field/param types at HIERARCHY"]
    BODIES -.->|"requires"| RefTypes["Referenced types at SIGNATURES"]
```

Sources: [src/main/java/soot/SootClass.java:73-77](), [src/main/java/soot/SootClass.java:159-172](), [src/main/java/soot/SootResolver.java:126-168](), [src/main/java/soot/SootResolver.java:192-341]()

---

## Scene: The Central Program State Manager

The `Scene` class serves as Soot's global singleton that manages all program state. It maintains registries for classes, types, and provides access to analysis results.

### Key Responsibilities

**Class Registry**: The `Scene` maintains several chains of classes organized by their status:
- `classes` - All classes in the scene
- `applicationClasses` - Classes being analyzed (user code)
- `libraryClasses` - Referenced library classes
- `phantomClasses` - Classes without available implementations

**Type Management**: The `nameToClass` map provides O(1) lookup of `RefType` objects by class name. The `typeNumberer` assigns unique integer IDs to types for efficient storage and comparison.

**Classpath Management**: The `Scene` manages the classpath/modulepath through `getSootClassPath()` and coordinates with `SourceLocator` for file discovery.

**Singleton Access**: `Scene.v()` returns the appropriate singleton - either `Scene` or `ModuleScene` depending on whether module mode is enabled.

```mermaid
graph TB
    SceneV["Scene.v()<br/>(static method)"]
    G["G.v()<br/>(global singleton holder)"]
    ModuleUtil["ModuleUtil.isInModuleMode()"]
    
    SceneV --> G
    G --> ModuleUtil
    ModuleUtil -->|"false"| Scene["Scene<br/>(soot.Scene)"]
    ModuleUtil -->|"true"| ModuleScene["ModuleScene<br/>(soot.ModuleScene)"]
    
    Scene -->|"manages"| Classes["Chain&lt;SootClass&gt; classes"]
    Scene -->|"manages"| NameToClass["Map&lt;String, RefType&gt;<br/>nameToClass"]
    Scene -->|"manages"| TypeNumberer["IterableNumberer&lt;Type&gt;<br/>typeNumberer"]
    Scene -->|"manages"| SubSigNumberer["StringNumberer<br/>subSigNumberer"]
    
    Scene -->|"uses"| SourceLocatorInst["SourceLocator.v()"]
    Scene -->|"uses"| SootResolverInst["SootResolver.v()"]
```

For detailed information about class loading mechanisms, see [Scene and Class Loading](#3.1). For module system support, see [Java 9 Module System Support](#3.2).

Sources: [src/main/java/soot/Scene.java:88-173](), [src/main/java/soot/Scene.java:174-181](), [src/main/java/soot/Scene.java:94-113](), [src/main/java/soot/ModuleScene.java:49-76]()

---

## Class Loading and Source Location

Soot's class loading system abstracts away the complexities of locating and reading classes from various sources (filesystems, JARs, DEX files, module paths).

### SourceLocator Architecture

The `SourceLocator` provides a unified interface for finding classes:

**Path Type Detection**: The `pathToSourceType` cache identifies whether a path is a directory, JAR, ZIP, DEX, APK, or .NET assembly using file extensions and magic number detection.

**Archive Caching**: The `archivePathToZip` cache maintains `SharedCloseable<ZipFile>` references with automatic cleanup, allowing efficient reading of multiple classes from the same archive.

**Class Providers**: Based on `Options.v().src_prec()`, different `ClassProvider` implementations are selected:
- `AsmClassProvider` - Bytecode (.class) files via ASM library
- `DexClassProvider` - Android DEX files
- `JimpleClassProvider` - Jimple IR files (.jimple)
- `DotnetClassProvider` - .NET assemblies (.dll, .exe)

**Module Path Support**: `ModulePathSourceLocator` extends `SourceLocator` to handle Java 9+ module paths, including the virtual `jrt:/` filesystem for JDK modules.

### Class Resolution Process

When a class is requested:

1. `Scene.loadClass(className, level)` is called
2. `SootResolver.resolveClass()` creates or retrieves the `SootClass`
3. `SourceLocator.getClassSource(className)` locates the file
4. `ClassProvider.find()` returns a `ClassSource` (e.g., `AsmClassSource`)
5. `ClassSource.resolve()` reads the file and populates the `SootClass`
6. Dependencies are added to resolution worklists
7. The worklist is processed until all classes reach the required level

Sources: [src/main/java/soot/SourceLocator.java:73-176](), [src/main/java/soot/SourceLocator.java:221-259](), [src/main/java/soot/SourceLocator.java:265-301](), [src/main/java/soot/SootResolver.java:108-168](), [src/main/java/soot/ModulePathSourceLocator.java:61-116]()

---

## Program Representation Data Structures

Soot represents Java programs using three primary data structures that model classes, methods, and fields.

### SootClass

`SootClass` represents a Java class and contains:

**Identity Fields**:
- `name` - Full qualified class name (e.g., "java.lang.String")
- `moduleName` - Java 9 module name (null for non-modular)
- `refType` - Associated `RefType` object

**Hierarchy Information**:
- `superClass` - Direct superclass reference
- `interfaces` - Chain of directly implemented interfaces
- `outerClass` - Enclosing class for inner classes

**Members**:
- `fields` - Chain of `SootField` objects
- `subSigToMethods` - Map from subsignature to `SootMethod` (fast lookup)
- `methodList` - List of methods (consistent ordering)

**Resolution State**:
- `resolvingLevel` - Current resolution level (DANGLING through BODIES)
- `isPhantom` - Whether the class implementation is unavailable

**Key Methods**:
- `getMethod(String subsig)` / `getField(String subsig)` - Member lookup
- `checkLevel(int level)` - Validates resolution level before access
- `declaresMethod()` / `declaresField()` - Member existence checks

Sources: [src/main/java/soot/SootClass.java:69-109](), [src/main/java/soot/SootClass.java:114-173](), [src/main/java/soot/SootClass.java:229-284](), [src/main/java/soot/SootClass.java:384-442]()

### SootMethod

`SootMethod` represents a method and contains:

**Signature Components**:
- `name` - Method name (e.g., "main", "<init>")
- `parameterTypes` - Array of parameter types
- `returnType` - Return type
- `subsignature` - Cached `NumberedString` for fast comparison

**Metadata**:
- `modifiers` - Access flags (public, static, final, etc.)
- `declaringClass` - Containing class
- `exceptions` - List of declared exception types

**Body Management**:
- `activeBody` - Currently active method implementation
- `ms` (MethodSource) - Lazy loader for method body

**Key Methods**:
- `getSignature()` - Full signature: "<ClassName: ReturnType name(ParamTypes)>"
- `getSubSignature()` - Signature without class: "ReturnType name(ParamTypes)"
- `retrieveActiveBody()` - Loads body if not present
- `isConcrete()` - Whether method can have a body (not phantom/abstract/native)

Sources: [src/main/java/soot/SootMethod.java:48-141](), [src/main/java/soot/SootMethod.java:327-339](), [src/main/java/soot/SootMethod.java:344-466](), [src/main/java/soot/SootMethod.java:678-717]()

### SootField

`SootField` represents a field and contains:

**Core Properties**:
- `name` - Field name
- `type` - Field type
- `modifiers` - Access flags
- `declaringClass` - Containing class

**Key Methods**:
- `getSignature()` - Full signature: "<ClassName: Type name>"
- `getSubSignature()` - Signature without class: "Type name"
- `makeRef()` - Creates a `SootFieldRef` for use in IR

For more details on program representation, see [Program Representation](#3.3).

Sources: [src/main/java/soot/SootField.java:34-61](), [src/main/java/soot/SootField.java:67-104](), [src/main/java/soot/SootField.java:240-242]()

---

## Type System

Soot's type system provides efficient representation and querying of Java types.

### RefType and Type Hierarchy

`RefType` represents reference types (classes and interfaces). Each `RefType` is parameterized by a class name and provides:

**Type Identity**: Two `RefType` objects are equal if they have the same class name. The `Scene` maintains a single `RefType` instance per class in the `nameToClass` map.

**SootClass Association**: Each `RefType` holds a reference to its `SootClass` via the `sootClass` field. The association is lazy - the class is resolved via `SootResolver.makeClassRef()` when first accessed.

**Module-Aware Types**: `ModuleRefType` extends `RefType` to support Java 9 modules by adding a `moduleName` field. The `ModuleUtil.declaringModule()` method determines which module exports a class to another module.

### Type Numbering

The `Scene` maintains two numbering systems for efficient lookup:

**Type Numbering** (`typeNumberer`): Assigns unique integers to `Type` objects for use in data structures that need compact type representation. Basic types are pre-registered in the constructor.

**Subsignature Numbering** (`subSigNumberer`): Assigns unique integers to method subsignatures stored as `NumberedString` objects, enabling fast method lookup in the `SootClass.subSigToMethods` map.

For information about `FastHierarchy` and type hierarchy queries, see [Type Hierarchy and Method Resolution](#3.4).

Sources: [src/main/java/soot/RefType.java:38-103](), [src/main/java/soot/RefType.java:119-143](), [src/main/java/soot/ModuleRefType.java:41-73](), [src/main/java/soot/Scene.java:105-157]()

---

## Java 9 Module System Support

Soot provides comprehensive support for Java 9's module system through specialized variants of core components.

### Module-Aware Core Classes

**ModuleScene**: Extends `Scene` with module path support. The `nameToClass` map becomes `Map<String, Map<String, RefType>>` where the inner map keys are module names, allowing the same class name to exist in multiple modules.

**ModuleRefType**: Extends `RefType` with a `moduleName` field. The `v()` factory method uses `ModuleUtil.declaringModule()` to determine which module exports a class.

**ModulePathSourceLocator**: Extends `SourceLocator` to locate classes in module paths, including the `jrt:/` virtual filesystem for JDK modules. Handles automatic module creation from regular JARs.

**SootModuleResolver**: Extends `SootResolver` to resolve classes with module qualification. The `makeClassRef()` method accepts `Optional<String> moduleName`.

### Module Information

`SootModuleInfo` represents a `module-info.class` file and extends `SootClass` with module-specific data:

**Module Dependencies**: The `requiredModules` map stores required modules with their modifiers (`REQUIRES_TRANSITIVE`, `REQUIRES_STATIC`).

**Package Exports**: The `exportedPackages` map tracks which packages are exported to which modules (or all modules).

**Automatic Modules**: Support for automatic modules created from regular JARs on the module path. Module names are derived from JAR filenames following JDK conventions.

### Module Resolution

`ModuleUtil.declaringModule(className, fromModule)` determines which module exports a class to another module by:

1. Checking if the class is in the requesting module
2. Checking direct exports from required modules
3. Following `requires transitive` chains
4. Handling automatic modules (which export all packages)

For detailed module system documentation, see [Java 9 Module System Support](#3.2).

Sources: [src/main/java/soot/ModuleScene.java:49-223](), [src/main/java/soot/ModuleRefType.java:41-90](), [src/main/java/soot/ModulePathSourceLocator.java:61-234](), [src/main/java/soot/ModuleUtil.java:50-206](), [src/main/java/soot/SootModuleInfo.java:36-144]()

---

## Class Status and Hierarchy Management

Soot categorizes classes into different status levels and maintains hierarchy information for analysis.

### Class Categories

The `Scene` maintains separate chains for different class categories:

**Application Classes** (`applicationClasses`): Classes being analyzed, typically user code. Set via `setApplicationClass()` or by specifying classes in `Options.v().process_dir()`.

**Library Classes** (`libraryClasses`): Referenced classes that are loaded but not analyzed. Automatically categorized during resolution based on classpath location and exclusion rules.

**Phantom Classes** (`phantomClasses`): Classes referenced but not available on the classpath. Created when `Scene.allowsPhantomRefs()` is true. Phantom classes have minimal information and serve as placeholders.

### Hierarchy Invalidation

When classes are added or removed, or when methods/fields are modified, the hierarchy must be invalidated:

**Scene.modifyHierarchy()**: Increments `stateCount` and clears cached hierarchy objects:
- `activeHierarchy` - General hierarchy queries
- `activeFastHierarchy` - Optimized subtype checking
- `activeSideEffectAnalysis` - Side effect information
- `activePointsToAnalysis` - Points-to results

This ensures that analyses recompute when the program structure changes.

Sources: [src/main/java/soot/Scene.java:100-103](), [src/main/java/soot/Scene.java:820-826](), [src/main/java/soot/Scene.java:835-892](), [src/main/java/soot/SootClass.java:744-751]()

---

## Caching and Performance Optimization

The core systems employ several caching strategies for performance:

### SourceLocator Caches

**Path Type Cache** (`pathToSourceType`): LoadingCache that determines whether a path is a directory, JAR, ZIP, APK, DEX, or .NET assembly. Capacity: 100,000 entries. Thread-safe with configurable concurrency level.

**Archive Entry Cache** (`archivePathToEntriesCache`): Caches the set of entry names in ZIP/JAR files. Uses soft references so entries can be GC'd under memory pressure.

**Archive File Cache** (`archivePathToZip`): Maintains `SharedCloseable<ZipFile>` references with reference counting. Maximum 5 open archives with LRU eviction. Individual class requests obtain short-lived references.

### Scene Caches

**Type Cache** (`nameToClass`): ConcurrentHashMap providing O(1) lookup of `RefType` by class name. In module mode, this becomes a two-level map.

**Subsignature Numbering**: The `subSigNumberer` assigns integer IDs to method subsignatures, enabling `SmallNumberedMap` in `SootClass` for fast method lookup with minimal memory overhead.

### Module Caches

**Module Package Cache** (`ModuleUtil.modulePackageCache`): Caches results of `declaringModule()` queries to avoid repeated module graph traversals. Key format: `"moduleName/packageName"`.

**Wrapper Cache** (`ModuleUtil.wrapperCache`): Caches `ModuleClassNameWrapper` objects that parse class names with optional module prefixes (e.g., "java.base:java.lang.String").

Sources: [src/main/java/soot/SourceLocator.java:99-158](), [src/main/java/soot/Scene.java:94-107](), [src/main/java/soot/ModuleUtil.java:65-90](), [src/main/java/soot/SootClass.java:81-84]()

---

## Integration with Other Systems

The core systems provide the foundation for all other Soot components:

**PackManager and Transformations**: Operates on `SootClass` and `SootMethod` objects retrieved from the `Scene`. Each transformation pack processes classes at specific resolution levels. See [PackManager and Transformation Pipeline](#3.5).

**Call Graph Construction**: Requires classes at BODIES level. The `Scene` provides `getEntryPoints()` and manages the `activeCallGraph`. Call graph builders query type hierarchy through `FastHierarchy`. See [Call Graph Construction](#4.1).

**Points-to Analysis**: Builds on the class hierarchy and method resolution. Results are stored in `Scene.activePointsToAnalysis`. See [Points-to Analysis](#4.2).

**Bytecode Processing**: Class providers (`AsmClassProvider`, `DexClassProvider`) create `ClassSource` objects that populate `SootClass` data structures during resolution. See [Bytecode Processing](#5).

Sources: [src/main/java/soot/Scene.java:108-117]()

---

# Page: Scene and Class Loading

# Scene and Class Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootClass.java](src/main/java/soot/SootClass.java)
- [src/main/java/soot/SootField.java](src/main/java/soot/SootField.java)
- [src/main/java/soot/SootMethod.java](src/main/java/soot/SootMethod.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/jbco/util/BodyBuilder.java](src/main/java/soot/jbco/util/BodyBuilder.java)
- [src/main/java/soot/jimple/paddle/PaddleField.java](src/main/java/soot/jimple/paddle/PaddleField.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java](src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java)
- [src/main/java/soot/jimple/spark/pag/ArrayElement.java](src/main/java/soot/jimple/spark/pag/ArrayElement.java)
- [src/main/java/soot/jimple/spark/pag/Parm.java](src/main/java/soot/jimple/spark/pag/Parm.java)
- [src/main/java/soot/jimple/spark/pag/SparkField.java](src/main/java/soot/jimple/spark/pag/SparkField.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/main/java/soot/util/annotations/AnnotationElemSwitch.java](src/main/java/soot/util/annotations/AnnotationElemSwitch.java)
- [src/main/java/soot/util/annotations/AnnotationInstanceCreator.java](src/main/java/soot/util/annotations/AnnotationInstanceCreator.java)
- [src/main/java/soot/util/annotations/ClassLoaderUtils.java](src/main/java/soot/util/annotations/ClassLoaderUtils.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)

</details>



This page describes Soot's class loading infrastructure, which is responsible for discovering, loading, and resolving Java classes into Soot's internal representation. This includes the `Scene` (central program state manager), `SourceLocator` (file discovery), `SootResolver` (incremental class resolution), and support for multiple input formats including Java 9+ modules.

For information about transforming classes after they are loaded, see [PackManager and Transformation Pipeline](#3.5). For details on the actual bytecode-to-IR conversion, see [Bytecode Processing](#5). For module-specific features, see [Java 9 Module System Support](#3.2).

## Overview

The class loading system operates through a pipeline of cooperating components:

```mermaid
graph TB
    User["User Code"]
    Scene["Scene.v()
    Global Singleton"]
    SourceLocator["SourceLocator
    File Discovery"]
    SootResolver["SootResolver
    Incremental Resolution"]
    ClassProvider["ClassProvider
    Format-Specific"]
    ClassSource["ClassSource
    File Reader"]
    SootClass["SootClass
    Loaded Class"]
    
    User -->|"getSootClass(name)"| Scene
    Scene -->|"getClassSource(name)"| SourceLocator
    SourceLocator -->|"find(name)"| ClassProvider
    ClassProvider -->|"creates"| ClassSource
    Scene -->|"resolveClass(name, level)"| SootResolver
    SootResolver -->|"resolve(class)"| ClassSource
    ClassSource -->|"populates"| SootClass
    SootClass -->|"registered in"| Scene
    
    style Scene fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SootResolver fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SourceLocator fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/main/java/soot/Scene.java:85-180](), [src/main/java/soot/SourceLocator.java:70-176](), [src/main/java/soot/SootResolver.java:40-68]()

## Scene: The Central Program State Manager

The `Scene` class is Soot's global singleton that manages all program state, including loaded classes, type registry, method bodies, and analysis results. It serves as the primary interface for accessing and manipulating the program representation.

### Core Responsibilities

```mermaid
graph TB
    subgraph "Scene Singleton"
        ClassRegistry["nameToClass
        Map&lt;String, RefType&gt;"]
        ClassChains["classes: Chain&lt;SootClass&gt;
        applicationClasses
        libraryClasses
        phantomClasses"]
        TypeSystem["typeNumberer
        subSigNumberer"]
        Hierarchy["activeHierarchy
        activeFastHierarchy"]
        Analysis["activePointsToAnalysis
        activeCallGraph
        reachableMethods"]
    end
    
    ClassRegistry -.->|"manages"| ClassChains
    ClassChains -.->|"builds"| Hierarchy
    Hierarchy -.->|"supports"| Analysis
    TypeSystem -.->|"indexes"| ClassRegistry
    
    style Scene fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key Data Structures:**

| Field | Type | Purpose |
|-------|------|---------|
| `nameToClass` | `Map<String, RefType>` | Maps class names to their `RefType` instances |
| `classes` | `Chain<SootClass>` | All classes in the scene |
| `applicationClasses` | `Chain<SootClass>` | Classes being analyzed |
| `libraryClasses` | `Chain<SootClass>` | Library/framework classes |
| `phantomClasses` | `Chain<SootClass>` | Phantom references (missing classes) |
| `typeNumberer` | `IterableNumberer<Type>` | Assigns numbers to types |
| `subSigNumberer` | `StringNumberer` | Numbers method subsignatures |
| `activeHierarchy` | `Hierarchy` | Current class hierarchy |
| `activeFastHierarchy` | `FastHierarchy` | Fast type queries |

**Sources:** [src/main/java/soot/Scene.java:94-116]()

### Scene Access and Configuration

The `Scene` is accessed through a global singleton pattern, with special handling for Java 9 module mode:

```mermaid
graph LR
    UserCode["User Code"]
    SceneV["Scene.v()"]
    GV["G.v()"]
    ModuleUtil["ModuleUtil.isInModuleMode()"]
    RegularScene["G.soot_Scene()"]
    ModuleScene["G.soot_ModuleScene()"]
    
    UserCode -->|"calls"| SceneV
    SceneV --> GV
    GV --> ModuleUtil
    ModuleUtil -->|"false"| RegularScene
    ModuleUtil -->|"true"| ModuleScene
    
    style SceneV fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/main/java/soot/Scene.java:174-181]()

The scene manages two critical configuration options:

- **Soot Class Path**: Directories and JAR files to search for classes [src/main/java/soot/Scene.java:322-383]()
- **Phantom References**: Whether to allow unresolved class references [src/main/java/soot/Scene.java:121]()

### Class Management Operations

The `Scene` provides operations for managing classes throughout their lifecycle:

| Operation | Method | Description |
|-----------|--------|-------------|
| Check Existence | `containsClass(String)` | Returns true if class is loaded |
| Retrieve Class | `getSootClass(String)` | Gets a loaded class (throws if not found) |
| Load Class | `loadClass(String, int)` | Loads class at specified resolution level |
| Try Load | `tryLoadClass(String, int)` | Attempts to load class, returns null on failure |
| Add Class | `addClass(SootClass)` | Adds class to scene as library class |
| Remove Class | `removeClass(SootClass)` | Removes class from scene |

**Sources:** [src/main/java/soot/Scene.java:894-901](), [src/main/java/soot/Scene.java:981-1030]()

## Class Loading Process

Class loading in Soot is a multi-stage process involving file discovery, format-specific parsing, and incremental resolution:

```mermaid
graph TB
    Start["User requests class
    Scene.v().loadClass(className, level)"]
    
    CheckExists{"Class already
    in Scene?"}
    
    SetPhantom["Scene.setPhantomRefs(true)"]
    
    LocateFile["SourceLocator.v().getClassSource(className)"]
    
    CheckFound{"ClassSource
    found?"}
    
    CreateRef["SootResolver.makeClassRef(className)"]
    
    Resolve["SootResolver.resolveClass(className, level)"]
    
    ProcessWorklist["SootResolver.processResolveWorklist()"]
    
    ResolveLevel{"Current level
    &lt; desired level?"}
    
    BringToHierarchy["bringToHierarchy(class)
    Load superclass/interfaces"]
    
    BringToSignatures["bringToSignatures(class)
    Load method/field signatures"]
    
    BringToBodies["bringToBodies(class)
    Load method bodies"]
    
    UnsetPhantom["Scene.setPhantomRefs(false)"]
    
    Return["Return SootClass"]
    
    Start --> CheckExists
    CheckExists -->|"Yes"| Return
    CheckExists -->|"No"| SetPhantom
    SetPhantom --> LocateFile
    LocateFile --> CheckFound
    CheckFound -->|"No, but phantoms allowed"| CreateRef
    CheckFound -->|"Yes"| CreateRef
    CreateRef --> Resolve
    Resolve --> ProcessWorklist
    ProcessWorklist --> ResolveLevel
    ResolveLevel -->|"DANGLING → HIERARCHY"| BringToHierarchy
    BringToHierarchy --> ResolveLevel
    ResolveLevel -->|"HIERARCHY → SIGNATURES"| BringToSignatures
    BringToSignatures --> ResolveLevel
    ResolveLevel -->|"SIGNATURES → BODIES"| BringToBodies
    BringToBodies --> ResolveLevel
    ResolveLevel -->|"Done"| UnsetPhantom
    UnsetPhantom --> Return
```

**Sources:** [src/main/java/soot/Scene.java:1016-1030](), [src/main/java/soot/SootResolver.java:108-123](), [src/main/java/soot/SootResolver.java:126-168]()

## SourceLocator: File Discovery

The `SourceLocator` is responsible for locating class files on the classpath or module path. It maintains caches for efficient lookup and supports multiple file formats.

### Architecture

```mermaid
graph TB
    subgraph "SourceLocator Core"
        ClassPath["classPath: List&lt;String&gt;
        Exploded classpath entries"]
        Providers["classProviders: List&lt;ClassProvider&gt;
        Format-specific providers"]
    end
    
    subgraph "Caching Layer"
        PathTypeCache["pathToSourceType
        LoadingCache&lt;String, ClassSourceType&gt;"]
        ArchiveCache["archivePathToZip
        SharedZipFileCacheWrapper"]
        EntriesCache["archivePathToEntriesCache
        LoadingCache&lt;String, Set&lt;String&gt;&gt;"]
    end
    
    subgraph "Class Providers"
        AsmProvider["AsmClassProvider
        .class files"]
        DexProvider["DexClassProvider
        .dex/.apk files"]
        JimpleProvider["JimpleClassProvider
        .jimple files"]
        DotNetProvider["DotnetClassProvider
        .dll/.exe files"]
    end
    
    ClassPath -.->|"indexed by"| PathTypeCache
    PathTypeCache -.->|"caches"| ArchiveCache
    ArchiveCache -.->|"caches entries"| EntriesCache
    Providers --> AsmProvider
    Providers --> DexProvider
    Providers --> JimpleProvider
    Providers --> DotNetProvider
```

**Sources:** [src/main/java/soot/SourceLocator.java:76-158]()

### Classpath Handling

The classpath is processed through several stages:

1. **Retrieval**: Get classpath from options or defaults [src/main/java/soot/Scene.java:340-383]()
2. **Explosion**: Split on path separator, handle escaping [src/main/java/soot/SourceLocator.java:197-217]()
3. **Type Detection**: Determine if each entry is directory/JAR/APK/DEX [src/main/java/soot/SourceLocator.java:105-138]()
4. **Caching**: Cache path types and archive contents [src/main/java/soot/SourceLocator.java:101-158]()

**ClassSourceType Enum:**

| Type | Description | Detected By |
|------|-------------|-------------|
| `directory` | Filesystem directory | `File.isDirectory()` |
| `jar` | Java JAR archive | Extension `.jar` |
| `zip` | ZIP archive | Extension `.zip` |
| `apk` | Android APK | Magic bytes + `classes.dex` entry |
| `dex` | Dalvik DEX file | Extension `.dex` |
| `dll` | .NET assembly | Extension `.dll` |
| `exe` | .NET executable | Extension `.exe` |

**Sources:** [src/main/java/soot/SourceLocator.java:331-337]()

### Class Discovery Algorithm

When searching for a class, `SourceLocator` follows this algorithm:

```mermaid
graph TB
    Start["getClassSource(className)"]
    
    SetupPath{"classPath
    initialized?"}
    
    ExplodePath["classPath = explodeClassPath()"]
    
    SetupProviders{"classProviders
    initialized?"}
    
    CreateProviders["setupClassProviders()
    based on Options.src_prec()"]
    
    IterateProviders["For each ClassProvider"]
    
    TryFind["provider.find(className)"]
    
    Found{"ClassSource
    returned?"}
    
    CheckAdditional["Check additionalClassLoaders"]
    
    CheckTamiflex["Check soot.rtlib.tamiflex.*"]
    
    Return["Return ClassSource or null"]
    
    Start --> SetupPath
    SetupPath -->|"No"| ExplodePath
    SetupPath -->|"Yes"| SetupProviders
    ExplodePath --> SetupProviders
    SetupProviders -->|"No"| CreateProviders
    SetupProviders -->|"Yes"| IterateProviders
    CreateProviders --> IterateProviders
    IterateProviders --> TryFind
    TryFind --> Found
    Found -->|"Yes"| Return
    Found -->|"No, try next"| IterateProviders
    IterateProviders -->|"All tried"| CheckAdditional
    CheckAdditional --> CheckTamiflex
    CheckTamiflex --> Return
```

**Sources:** [src/main/java/soot/SourceLocator.java:222-259]()

### ClassProvider Setup

The `ClassProvider` list is configured based on the source precedence option:

| Source Precedence | Providers (in order) |
|-------------------|---------------------|
| `src_prec_class` | `AsmClassProvider`, `JimpleClassProvider` |
| `src_prec_only_class` | `AsmClassProvider` only |
| `src_prec_jimple` | `JimpleClassProvider`, `AsmClassProvider` |
| `src_prec_apk` | `DexClassProvider`, `AsmClassProvider`, `JimpleClassProvider` |
| `src_prec_dotnet` | `DotnetClassProvider`, `JimpleClassProvider` |

Additionally, `AsmJava9ClassProvider` is added if Java 9 mode is detected.

**Sources:** [src/main/java/soot/SourceLocator.java:265-301]()

## SootResolver: Incremental Resolution

The `SootResolver` manages the incremental loading of class information through a worklist-based algorithm. Classes are resolved to different levels based on what information is needed.

### Resolution Levels

```mermaid
graph LR
    DANGLING["DANGLING (0)
    Just created,
    no information"]
    
    HIERARCHY["HIERARCHY (1)
    Superclass, interfaces,
    outer class known"]
    
    SIGNATURES["SIGNATURES (2)
    Method/field signatures
    known"]
    
    BODIES["BODIES (3)
    Method bodies
    loaded"]
    
    DANGLING -->|"bringToHierarchy()"| HIERARCHY
    HIERARCHY -->|"bringToSignatures()"| SIGNATURES
    SIGNATURES -->|"bringToBodies()"| BODIES
    
    style DANGLING fill:#f9f9f9,stroke:#333,stroke-width:2px
    style HIERARCHY fill:#f9f9f9,stroke:#333,stroke-width:2px
    style SIGNATURES fill:#f9f9f9,stroke:#333,stroke-width:2px
    style BODIES fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Sources:** [src/main/java/soot/SootClass.java:73-76](), [src/main/java/soot/SootClass.java:159-172]()

### Resolution Algorithm

The resolver uses separate worklists for each resolution level to ensure dependencies are resolved in the correct order:

```mermaid
graph TB
    subgraph "Worklist Structure"
        WorklistH["worklist[HIERARCHY]
        Deque&lt;SootClass&gt;"]
        WorklistS["worklist[SIGNATURES]
        Deque&lt;SootClass&gt;"]
        WorklistB["worklist[BODIES]
        Deque&lt;SootClass&gt;"]
    end
    
    subgraph "Processing Loop"
        Process["processResolveWorklist()"]
        CheckMode{"resolveEverything()
        whole-program mode?"}
        ProcessBodies["Process BODIES worklist"]
        ProcessSigs["Process SIGNATURES worklist"]
        ProcessHier["Process HIERARCHY worklist"]
    end
    
    Process --> CheckMode
    CheckMode -->|"Yes"| ProcessBodies
    CheckMode -->|"No"| ProcessBodies
    ProcessBodies --> ProcessSigs
    ProcessSigs --> ProcessHier
    
    WorklistB -.->|"processed by"| ProcessBodies
    WorklistS -.->|"processed by"| ProcessSigs
    WorklistH -.->|"processed by"| ProcessHier
```

**Sources:** [src/main/java/soot/SootResolver.java:51-68](), [src/main/java/soot/SootResolver.java:126-168]()

### Dependency Management

During resolution, the resolver tracks dependencies to ensure transitively required classes are loaded:

**Hierarchy Dependencies:**
- Superclass requires `HIERARCHY` level
- Interfaces require `HIERARCHY` level
- Outer class requires `HIERARCHY` level

**Signature Dependencies:**
- Field types require `HIERARCHY` level
- Method parameter types require `HIERARCHY` level
- Method return types require `HIERARCHY` level
- Exception types require `HIERARCHY` level

**Body Dependencies:**
- Types in `classToTypesHierarchy` require `HIERARCHY` level
- Types in `classToTypesSignature` require `SIGNATURES` level

**Sources:** [src/main/java/soot/SootResolver.java:44-48](), [src/main/java/soot/SootResolver.java:192-261](), [src/main/java/soot/SootResolver.java:267-299](), [src/main/java/soot/SootResolver.java:307-341]()

## ClassProvider and ClassSource

The class loading system uses a provider pattern to support multiple input formats. Each format has a corresponding `ClassProvider` that creates `ClassSource` instances.

### ClassProvider Interface

```mermaid
graph TB
    ClassProvider["&lt;&lt;interface&gt;&gt;
    ClassProvider"]
    
    AsmCP["AsmClassProvider
    JVM bytecode"]
    
    DexCP["DexClassProvider
    Dalvik bytecode"]
    
    JimpleCP["JimpleClassProvider
    Jimple IR files"]
    
    DotNetCP["DotnetClassProvider
    .NET assemblies"]
    
    Java9CP["AsmJava9ClassProvider
    Java 9 modules"]
    
    ModuleCP["AsmModuleClassProvider
    module-info.class"]
    
    ClassProvider -->|"implements"| AsmCP
    ClassProvider -->|"implements"| DexCP
    ClassProvider -->|"implements"| JimpleCP
    ClassProvider -->|"implements"| DotNetCP
    ClassProvider -->|"implements"| Java9CP
    ClassProvider -->|"implements"| ModuleCP
    
    AsmCP -.->|"creates"| AsmCS["AsmClassSource"]
    DexCP -.->|"creates"| DexCS["DexClassSource"]
    JimpleCP -.->|"creates"| JimpleCS["JimpleClassSource"]
```

**Sources:** [src/main/java/soot/asm/AsmClassProvider.java:1-35](), [src/main/java/soot/asm/AsmJava9ClassProvider.java:1-69]()

### ClassSource Resolution Flow

Each `ClassSource` is responsible for resolving a class from its specific format:

```mermaid
graph TB
    ClassSource["ClassSource"]
    
    Resolve["resolve(SootClass)
    returns Dependencies"]
    
    Dependencies["Dependencies
    {
      typesToHierarchy,
      typesToSignature
    }"]
    
    FormatReader["Format-Specific Reader
    (ASM, Dexpler, etc.)"]
    
    Populate["Populate SootClass:
    - Modifiers
    - Superclass/Interfaces
    - Fields
    - Methods"]
    
    Deps["Collect type references:
    - Superclass/interface types
    - Field types
    - Parameter/return types
    - Types in bodies"]
    
    ClassSource --> Resolve
    Resolve --> FormatReader
    FormatReader --> Populate
    Populate --> Deps
    Deps --> Dependencies
```

**Sources:** [src/main/java/soot/SootResolver.java:232-239]()

### FoundFile Abstraction

The `FoundFile` class provides a unified interface for reading class data from different sources:

| Source Type | File Field | Entry Field | Zip Field |
|-------------|-----------|-------------|-----------|
| File system | `File` object | `null` | `null` |
| ZIP/JAR entry | Archive `File` | Entry name | `ZipFile` reference |
| Module path | `null` | `null` | `Path` object |

The `inputStream()` method returns a `BufferedInputStream` for reading, with special handling for ZIP entries including a JDK bug workaround.

**Sources:** [src/main/java/soot/FoundFile.java:46-222]()

## Java 9 Module System Support

Soot extends its class loading infrastructure to support Java 9 modules through specialized components.

### Module-Aware Components

```mermaid
graph TB
    subgraph "Regular Mode"
        Scene["Scene"]
        SourceLocator["SourceLocator"]
        SootResolver["SootResolver"]
        RefType["RefType"]
    end
    
    subgraph "Module Mode"
        ModuleScene["ModuleScene"]
        ModulePathSourceLocator["ModulePathSourceLocator"]
        SootModuleResolver["SootModuleResolver"]
        ModuleRefType["ModuleRefType"]
    end
    
    Scene -.->|"extends"| ModuleScene
    SourceLocator -.->|"extends"| ModulePathSourceLocator
    SootResolver -.->|"extends"| SootModuleResolver
    RefType -.->|"extends"| ModuleRefType
    
    ModuleUtil["ModuleUtil.isInModuleMode()"]
    
    ModuleUtil -.->|"controls selection"| ModuleScene
    ModuleUtil -.->|"controls selection"| ModulePathSourceLocator
```

**Sources:** [src/main/java/soot/Scene.java:174-181](), [src/main/java/soot/SourceLocator.java:169-176]()

### Module Name Resolution

Module mode extends class names with module qualifiers using the format `moduleName:className`. The `ModuleUtil` class provides module resolution:

```mermaid
graph TB
    Request["Request class
    'java.lang.String'
    from module 'my.app'"]
    
    Wrapper["ModuleUtil.makeWrapper()
    Check if in java.base"]
    
    PackageCheck{"Package in
    java.base?"}
    
    Qualify["Qualify as
    'java.base:java.lang.String'"]
    
    DeclaringModule["ModuleUtil.declaringModule()
    Find exporting module"]
    
    CheckExports["Check module-info
    exports declarations"]
    
    CheckTransitive["Follow 'requires transitive'
    chain"]
    
    Return["Return qualified name"]
    
    Request --> Wrapper
    Wrapper --> PackageCheck
    PackageCheck -->|"Yes"| Qualify
    PackageCheck -->|"No"| DeclaringModule
    Qualify --> DeclaringModule
    DeclaringModule --> CheckExports
    CheckExports --> CheckTransitive
    CheckTransitive --> Return
```

**Sources:** [src/main/java/soot/ModuleUtil.java:84-90](), [src/main/java/soot/ModuleUtil.java:119-176]()

### Module Path Discovery

The `ModulePathSourceLocator` discovers modules from several sources:

1. **JRT Filesystem**: Java 9+ runtime modules via `jrt:/` URI
2. **Modular JARs**: JARs containing `module-info.class`
3. **Automatic Modules**: Regular JARs on module path (synthetic module names)
4. **Exploded Modules**: Directory containing `module-info.class`

**Sources:** [src/main/java/soot/ModulePathSourceLocator.java:190-234]()

### SootModuleInfo

The `SootModuleInfo` class extends `SootClass` to represent module descriptors:

| Field | Type | Purpose |
|-------|------|---------|
| `modulePackages` | `Set<String>` | Packages in this module |
| `requiredModules` | `Map<SootModuleInfo, Integer>` | Module dependencies with modifiers |
| `exportedPackages` | `Map<String, List<String>>` | Exported packages and targets |
| `openedPackages` | `Map<String, List<String>>` | Opened packages for reflection |

**Sources:** [src/main/java/soot/SootModuleInfo.java:41-56]()

## Configuration and Options

The class loading system is configured through various options:

### Critical Options

| Option | Type | Purpose |
|--------|------|---------|
| `-cp` / `-soot-classpath` | Path list | Directories/JARs to search |
| `-pp` / `-prepend-classpath` | Boolean | Prepend default classpath |
| `-process-dir` | Path list | Application class directories |
| `-src-prec` | Enum | Source precedence (class/jimple/apk/dotnet) |
| `-allow-phantom-refs` | Boolean | Allow unresolved references |
| `-soot-modulepath` | Path list | Java 9 module path |
| `-whole-program` | Boolean | Resolve all classes transitively |

**Sources:** [src/main/java/soot/Scene.java:340-383]()

### Default Classpaths

The system provides intelligent defaults based on the JVM:

**Java ≤ 8**: Uses `rt.jar` and `jce.jar` from JRE installation
**Java ≥ 9**: Uses virtual `jrt:/` filesystem with dummy classpath marker

For Android: Uses `android.jar` from SDK with version detection via `AndroidManifest.xml`

**Sources:** [src/main/java/soot/Scene.java:765-814](), [src/main/java/soot/Scene.java:632-704]()

## Performance Considerations

The class loading system employs several optimization strategies:

### Caching Mechanisms

1. **Path Type Cache**: Caches whether paths are directories, JARs, etc. [src/main/java/soot/SourceLocator.java:105-138]()
2. **Archive Entry Cache**: Caches ZIP/JAR entry lists with soft references [src/main/java/soot/SourceLocator.java:145-158]()
3. **Shared ZIP Files**: Pools `ZipFile` instances across threads [src/main/java/soot/SourceLocator.java:101]()
4. **Type Numbering**: Assigns unique numbers to types for fast comparisons [src/main/java/soot/Scene.java:105-106]()
5. **Subsignature Numbering**: Interns method subsignatures [src/main/java/soot/Scene.java:106]()

### Lazy Loading

- Classes are only loaded to the resolution level actually needed
- Method bodies can be loaded on demand via `MethodSource`
- Phantom classes avoid full resolution for missing dependencies

**Sources:** [src/main/java/soot/SootClass.java:183-208](), [src/main/java/soot/SootMethod.java:98-103]()

## Error Handling

The class loading system handles various error conditions:

### Missing Classes

When a class cannot be found:
- If `allowsPhantomRefs()` is true: Creates phantom class [src/main/java/soot/SootResolver.java:214-230]()
- Otherwise: Throws `SootClassNotFoundException` with helpful message

### Resolution Errors

Classes track their resolution level and throw exceptions if accessed before adequate resolution:

```java
// From SootClass
public void checkLevel(int level) {
    if (resolvingLevel() < level && Scene.v().doneResolving()) {
        throw new RuntimeException(
            "This operation requires resolving level " + levelToString(level) 
            + " but " + name + " is at resolving level " 
            + levelToString(resolvingLevel()));
    }
}
```

**Sources:** [src/main/java/soot/SootClass.java:183-208]()

### Circular Dependencies

The worklist-based resolution algorithm naturally handles circular dependencies by processing classes level-by-level, ensuring dependencies at each level are resolved before proceeding to the next level.

**Sources:** [src/main/java/soot/SootResolver.java:126-168]()

---

# Page: Java 9 Module System Support

# Java 9 Module System Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)

</details>



This document describes Soot's support for Java 9+ module system (JPMS - Java Platform Module System). It covers how Soot detects module mode, locates and loads classes from modules, resolves module dependencies, and maintains backward compatibility with pre-Java 9 code.

For general class loading and scene management without modules, see [Scene and Class Loading](#3.1). For the overall program representation system, see [Program Representation](#3.3).

## Overview

Java 9 introduced a module system that organizes classes into named modules with explicit dependencies and exports. Soot provides transparent support for analyzing modular Java applications while maintaining backward compatibility with pre-Java 9 classpath-based programs.

Key differences from classpath-based loading:
- **Module paths** instead of classpaths
- **Module descriptors** (`module-info.class`) define exports and dependencies
- **jrt:/ virtual filesystem** for accessing JDK modules
- **Module-qualified types** distinguish same-named classes in different modules
- **Visibility rules** based on module exports rather than just access modifiers

Sources: [src/main/java/soot/Scene.java:1-200](), [src/main/java/soot/ModuleScene.java:1-100]()

## Module Mode Detection and Activation

### Activation Flow

```mermaid
graph TD
    Start["User Program Initialization"]
    CheckMP{"soot_modulepath<br/>option set?"}
    SetModule["ModuleUtil.isInModuleMode()<br/>returns true"]
    UseModuleScene["Scene.v() returns<br/>ModuleScene instance"]
    UseStandardScene["Scene.v() returns<br/>standard Scene instance"]
    
    Start --> CheckMP
    CheckMP -->|"Options.v().soot_modulepath()<br/>not empty"| SetModule
    CheckMP -->|"empty"| UseStandardScene
    SetModule --> UseModuleScene
    
    UseModuleScene --> ModuleLocator["SourceLocator.v() returns<br/>ModulePathSourceLocator"]
    UseModuleScene --> ModuleResolver["SootResolver.v() returns<br/>SootModuleResolver"]
    UseModuleScene --> ModuleRefType["RefType.v() returns<br/>ModuleRefType instances"]
    
    UseStandardScene --> StandardLocator["SourceLocator.v() returns<br/>standard SourceLocator"]
    UseStandardScene --> StandardResolver["SootResolver.v() returns<br/>standard SootResolver"]
    
    style SetModule fill:#f9f9f9
    style UseModuleScene fill:#f9f9f9
```

**Diagram 1: Module Mode Detection and Activation**

The module mode is determined by the presence of the `-soot-modulepath` option. When set, Soot uses module-aware variants of core components.

Sources: [src/main/java/soot/ModuleUtil.java:106-108](), [src/main/java/soot/Scene.java:174-181](), [src/main/java/soot/SourceLocator.java:169-176](), [src/main/java/soot/SootResolver.java:61-68]()

### Java Version Detection

```mermaid
graph LR
    CheckVersion["Scene.isJavaGEQ9(version)"]
    ParseVersion["Parse version string"]
    CompareDigits{"First digit >= 9<br/>OR 1.9.x format?"}
    UseJRT["Use jrt:/ filesystem<br/>ModulePathSourceLocator.DUMMY_CLASSPATH_JDK9_FS"]
    UseRTJar["Use rt.jar<br/>from JAVA_HOME/lib"]
    
    CheckVersion --> ParseVersion
    ParseVersion --> CompareDigits
    CompareDigits -->|"Yes"| UseJRT
    CompareDigits -->|"No"| UseRTJar
    
    UseJRT --> AddBasicClass["Add java.lang.invoke.StringConcatFactory<br/>to basic classes"]
```

**Diagram 2: Java 9+ Detection for Default Classpath**

Sources: [src/main/java/soot/Scene.java:735-758](), [src/main/java/soot/Scene.java:783-814]()

## Core Components

### ModuleScene Architecture

```mermaid
graph TB
    subgraph "Standard Scene (Java 8-)"
        Scene["Scene"]
        NameToClass["nameToClass:<br/>Map&lt;String, RefType&gt;"]
        ClassPath["sootClassPath: String"]
        Scene --> NameToClass
        Scene --> ClassPath
    end
    
    subgraph "Module Scene (Java 9+)"
        ModuleScene["ModuleScene<br/>extends Scene"]
        NameToClassMap["nameToClass:<br/>Map&lt;String, Map&lt;String, RefType&gt;&gt;<br/>(classname -> modulename -> type)"]
        ModulePath["modulePath: String"]
        ModuleScene --> NameToClassMap
        ModuleScene --> ModulePath
    end
    
    GetClass["getSootClass(className)"]
    GetClassModule["getSootClass(className,<br/>Optional&lt;String&gt; moduleName)"]
    
    Scene --> GetClass
    ModuleScene --> GetClassModule
    ModuleScene -.->|"wraps calls"| GetClass
    
    style ModuleScene fill:#f9f9f9
    style NameToClassMap fill:#f9f9f9
```

**Diagram 3: Scene vs ModuleScene Type Storage**

The key difference is that `ModuleScene` maintains a two-level map to handle multiple modules containing classes with the same name. The outer map key is the class name, the inner map key is the module name.

Sources: [src/main/java/soot/ModuleScene.java:49-62](), [src/main/java/soot/ModuleScene.java:163-190](), [src/main/java/soot/ModuleScene.java:199-216]()

### ModulePathSourceLocator

```mermaid
graph TB
    MPSL["ModulePathSourceLocator<br/>extends SourceLocator"]
    
    ModuleNameToPath["moduleNameToPath:<br/>HashMap&lt;String, Path&gt;"]
    ModulePath["modulePath:<br/>List&lt;String&gt;"]
    
    MPSL --> ModuleNameToPath
    MPSL --> ModulePath
    
    GetClassSource["getClassSource(className,<br/>Optional&lt;String&gt; moduleName)"]
    GetClassesUnder["getClassUnderModulePath(path):<br/>Map&lt;String, List&lt;String&gt;&gt;"]
    DiscoverModules["discoverModulesIn(path)"]
    BuildModuleForJar["buildModuleForJar(jarPath)"]
    BuildModuleForExploded["buildModuleForExplodedModule(dir)"]
    LookupInModulePath["lookUpInModulePath(fileName)"]
    
    MPSL --> GetClassSource
    MPSL --> GetClassesUnder
    MPSL --> DiscoverModules
    MPSL --> BuildModuleForJar
    MPSL --> BuildModuleForExploded
    MPSL --> LookupInModulePath
    
    GetClassesUnder --> DiscoverModules
    DiscoverModules --> BuildModuleForJar
    DiscoverModules --> BuildModuleForExploded
    
    GetJRTRoot["getRootModulesPathOfJDK():<br/>Path to jrt:/modules"]
    LookupVFS["lookUpInVirtualFileSystem(path,<br/>fileName)"]
    
    MPSL --> GetJRTRoot
    MPSL --> LookupVFS
    
    style MPSL fill:#f9f9f9
```

**Diagram 4: ModulePathSourceLocator Structure**

This class extends `SourceLocator` to handle module paths. It discovers modules from directories, JAR files, and the `jrt:/` virtual filesystem, maintaining a mapping from module names to their file system locations.

Sources: [src/main/java/soot/ModulePathSourceLocator.java:61-78](), [src/main/java/soot/ModulePathSourceLocator.java:85-116](), [src/main/java/soot/ModulePathSourceLocator.java:190-234]()

## Module Discovery and Loading

### Module Path Scanning

```mermaid
graph TD
    Start["getClassUnderModulePath(aPath)"]
    CheckType{"getClassSourceType(aPath)"}
    
    JRT["ClassSourceType.jrt"]
    Directory["ClassSourceType.directory"]
    JarZip["ClassSourceType.jar/zip"]
    
    CheckType --> JRT
    CheckType --> Directory
    CheckType --> JarZip
    
    JRT --> GetJRTPath["getRootModulesPathOfJDK()<br/>returns jrt:/modules"]
    GetJRTPath --> WalkJRT["Walk directory stream<br/>Each subdir is a module"]
    
    Directory --> CheckModuleInfo{"Has module-info.class<br/>in directory?"}
    CheckModuleInfo -->|"Yes"| BuildExploded["buildModuleForExplodedModule(path)"]
    CheckModuleInfo -->|"No"| DiscoverSubdirs["discoverModulesIn(path)<br/>Scan one level deep"]
    
    JarZip --> CheckJarModuleInfo{"ZIP contains<br/>module-info.class?"}
    CheckJarModuleInfo -->|"Yes"| BuildModularJar["buildModuleForJar(path)<br/>Read module descriptor"]
    CheckJarModuleInfo -->|"No"| BuildAutomatic["Create automatic module<br/>name from JAR filename"]
    
    DiscoverSubdirs --> BuildExploded
    DiscoverSubdirs --> BuildModularJar
    
    BuildExploded --> Result["Map&lt;moduleName,<br/>List&lt;className&gt;&gt;"]
    BuildModularJar --> Result
    BuildAutomatic --> Result
    WalkJRT --> Result
    
    style Result fill:#f9f9f9
```

**Diagram 5: Module Path Scanning Algorithm**

The locator handles three types of module path entries:
1. **jrt:/ filesystem**: JDK modules accessed via `jrt:/modules/{moduleName}`
2. **Exploded modules**: Directories containing `module-info.class`
3. **Modular JARs**: JAR files with `module-info.class` in root
4. **Automatic modules**: Plain JARs without descriptors (name derived from filename)

Sources: [src/main/java/soot/ModulePathSourceLocator.java:190-234](), [src/main/java/soot/ModulePathSourceLocator.java:253-278](), [src/main/java/soot/ModulePathSourceLocator.java:287-347](), [src/main/java/soot/ModulePathSourceLocator.java:399-422]()

### Automatic Module Naming

```mermaid
graph LR
    JarFile["example-lib-1.2.3.jar"]
    
    StripExt["Strip .jar extension:<br/>'example-lib-1.2.3'"]
    StripVersion["Patterns.VERSION.matcher<br/>Remove -1.2.3:<br/>'example-lib'"]
    ReplaceNonAlpha["Patterns.ALPHA_NUM<br/>Replace non-alphanumeric<br/>with dots"]
    RemoveRepeating["Patterns.REPEATING_DOTS<br/>Collapse multiple dots"]
    RemoveLeading["Patterns.LEADING_DOTS<br/>Remove leading dots"]
    RemoveTrailing["Patterns.TRAILING_DOTS<br/>Remove trailing dots"]
    
    Result["Module name:<br/>'example.lib'"]
    
    JarFile --> StripExt
    StripExt --> StripVersion
    StripVersion --> ReplaceNonAlpha
    ReplaceNonAlpha --> RemoveRepeating
    RemoveRepeating --> RemoveLeading
    RemoveLeading --> RemoveTrailing
    RemoveTrailing --> Result
    
    style Result fill:#f9f9f9
```

**Diagram 6: Automatic Module Name Generation**

For JARs without `module-info.class`, Soot generates a module name following the Java 9 specification algorithm. This ensures compatibility with legacy JAR files.

Sources: [src/main/java/soot/ModulePathSourceLocator.java:357-390](), [src/main/java/soot/ModulePathSourceLocator.java:657-663]()

## Module Resolution

### Package to Module Resolution

```mermaid
graph TB
    Start["declaringModule(className,<br/>toModuleName)"]
    
    GetPackage["Extract package name<br/>from className"]
    GetModuleInfo["Get SootModuleInfo<br/>for toModuleName"]
    
    CheckCache{"modulePackageCache<br/>has entry?"}
    
    Start --> GetPackage
    GetPackage --> GetModuleInfo
    GetModuleInfo --> CheckCache
    
    CheckCache -->|"Yes"| ReturnCached["Return cached<br/>module name"]
    CheckCache -->|"No"| CheckSelf["exportsPackage(package,<br/>toModuleName)?"]
    
    CheckSelf -->|"Yes"| ReturnSelf["Return toModuleName"]
    CheckSelf -->|"No"| CheckAutomatic{"isAutomaticModule()?"}
    
    CheckAutomatic -->|"Yes"| SearchAll["Search all modules<br/>for class"]
    CheckAutomatic -->|"No"| CheckRequired["Iterate required modules"]
    
    CheckRequired --> CheckExports["module.exportsPackage(package,<br/>toModuleName)?"]
    CheckExports -->|"Yes"| ReturnModule["Return module name"]
    CheckExports -->|"No"| CheckTransitive["checkTransitiveChain(module,<br/>package, toModuleName)"]
    
    CheckTransitive -->|"Found"| ReturnModule
    CheckTransitive -->|"Not found"| CheckRequired
    
    SearchAll --> ReturnModule
    ReturnModule --> CacheResult["Cache in<br/>modulePackageCache"]
    ReturnSelf --> CacheResult
    
    style CacheResult fill:#f9f9f9
```

**Diagram 7: Module Resolution Algorithm**

The resolution algorithm determines which module provides a given class to a requesting module. It checks:
1. The module's own packages
2. Automatic module rules (reads all modules)
3. Direct required modules
4. Transitive dependencies (`requires transitive`)

Sources: [src/main/java/soot/ModuleUtil.java:119-176](), [src/main/java/soot/ModuleUtil.java:189-206]()

### Class Loading with Modules

```mermaid
graph TB
    LoadClass["ModuleScene.loadClass(className,<br/>desiredLevel, moduleName)"]
    
    WrapClass["ModuleUtil.makeWrapper(className)"]
    ExtractModule["Extract module from<br/>className if present<br/>(format: module:className)"]
    
    LoadClass --> WrapClass
    WrapClass --> ExtractModule
    
    ResolveClass["SootModuleResolver.resolveClass(className,<br/>desiredLevel, moduleName)"]
    MakeClassRef["makeClassRef(className,<br/>moduleName)"]
    
    ExtractModule --> ResolveClass
    ResolveClass --> MakeClassRef
    
    DeclareModule["ModuleUtil.declaringModule(className,<br/>moduleName)"]
    ContainsClass{"ModuleScene.containsClass(className,<br/>declaredModule)?"}
    
    MakeClassRef --> DeclareModule
    DeclareModule --> ContainsClass
    
    ContainsClass -->|"Yes"| ReturnExisting["Return existing<br/>SootClass"]
    ContainsClass -->|"No"| CreateNew["Create new SootClass<br/>with moduleName"]
    
    CreateNew --> AddToScene["ModuleScene.addClass(sootClass)"]
    AddToScene --> UpdateMap["Update nameToClass map:<br/>className -> moduleName -> RefType"]
    
    ReturnExisting --> ProcessWorklist["processResolveWorklist()"]
    UpdateMap --> ProcessWorklist
    
    ProcessWorklist --> GetClassSource["ModulePathSourceLocator.getClassSource(className,<br/>moduleName)"]
    GetClassSource --> LookupModule["Lookup module in<br/>moduleNameToPath"]
    LookupModule --> LoadFromPath["Load .class file<br/>from module path"]
    
    style CreateNew fill:#f9f9f9
    style UpdateMap fill:#f9f9f9
```

**Diagram 8: Module-Aware Class Loading Flow**

Class loading in module mode involves:
1. Parsing module-qualified class names (`module:className`)
2. Resolving the declaring module
3. Looking up the module's file system location
4. Loading the class file from the module

Sources: [src/main/java/soot/ModuleScene.java:268-279](), [src/main/java/soot/SootModuleResolver.java:42-67](), [src/main/java/soot/SootModuleResolver.java:79-94](), [src/main/java/soot/ModulePathSourceLocator.java:85-116]()

## Module-info.class Processing

### SootModuleInfo Structure

```mermaid
graph TB
    SMI["SootModuleInfo<br/>extends SootClass"]
    
    ModuleName["moduleName: String"]
    ModulePackages["modulePackages:<br/>HashSet&lt;String&gt;"]
    RequiredModules["requiredModules:<br/>Map&lt;SootModuleInfo, Integer&gt;<br/>(module -> access flags)"]
    ExportedPackages["exportedPackages:<br/>Map&lt;String, List&lt;String&gt;&gt;<br/>(package -> target modules)"]
    OpenedPackages["openedPackages:<br/>Map&lt;String, List&lt;String&gt;&gt;<br/>(package -> target modules)"]
    IsAutomatic["isAutomaticModule: boolean"]
    
    SMI --> ModuleName
    SMI --> ModulePackages
    SMI --> RequiredModules
    SMI --> ExportedPackages
    SMI --> OpenedPackages
    SMI --> IsAutomatic
    
    ExportsPackage["exportsPackage(package,<br/>toModule): boolean"]
    OpensPackage["opensPackage(package,<br/>toModule): boolean"]
    GetRequiredPublic["getRequiredPublicModules():<br/>Set&lt;SootModuleInfo&gt;"]
    
    SMI --> ExportsPackage
    SMI --> OpensPackage
    SMI --> GetRequiredPublic
    
    style SMI fill:#f9f9f9
```

**Diagram 9: SootModuleInfo Data Structure**

`SootModuleInfo` represents a `module-info.class` file. It stores:
- **Required modules** with flags (`requires`, `requires transitive`, `requires static`)
- **Exported packages** with optional qualified exports to specific modules
- **Opened packages** for reflection access
- **Automatic module** flag for plain JARs

Sources: [src/main/java/soot/SootModuleInfo.java:41-80](), [src/main/java/soot/SootModuleInfo.java:109-131](), [src/main/java/soot/SootModuleInfo.java:207-227]()

### Module Descriptor Parsing

```mermaid
graph LR
    ModuleInfoClass["module-info.class"]
    
    AsmModuleClassProvider["AsmModuleClassProvider.find()"]
    GetModuleName["getModuleName(foundFile)"]
    
    ClassReader["ASM ClassReader"]
    ClassVisitor["ClassVisitor"]
    VisitModule["visitModule(name,<br/>access, version)"]
    
    ModuleVisitor["SootModuleInfoBuilder<br/>extends ModuleVisitor"]
    VisitRequire["visitRequire(module,<br/>access, version)"]
    VisitExport["visitExport(package,<br/>access, modules)"]
    VisitOpen["visitOpen(package,<br/>access, modules)"]
    
    UpdateInfo["Update SootModuleInfo:<br/>- requiredModules<br/>- exportedPackages<br/>- openedPackages"]
    
    ModuleInfoClass --> AsmModuleClassProvider
    AsmModuleClassProvider --> GetModuleName
    GetModuleName --> ClassReader
    ClassReader --> ClassVisitor
    ClassVisitor --> VisitModule
    VisitModule --> ModuleVisitor
    
    ModuleVisitor --> VisitRequire
    ModuleVisitor --> VisitExport
    ModuleVisitor --> VisitOpen
    
    VisitRequire --> UpdateInfo
    VisitExport --> UpdateInfo
    VisitOpen --> UpdateInfo
    
    style UpdateInfo fill:#f9f9f9
```

**Diagram 10: Module Descriptor Parsing with ASM**

Soot uses ASM's `ModuleVisitor` API to parse `module-info.class` files and extract:
- Module name
- Required modules with access flags
- Exported packages (qualified or unqualified)
- Opened packages for reflection

Sources: [src/main/java/soot/asm/AsmModuleClassProvider.java:49-76](), [src/main/java/soot/asm/SootModuleInfoBuilder.java:40-73]()

## Module-Qualified Types

### ModuleRefType

```mermaid
graph TB
    RefType["RefType"]
    ModuleRefType["ModuleRefType<br/>extends RefType"]
    
    ClassName["className: String"]
    ModuleName["moduleName: String"]
    
    RefType --> ClassName
    ModuleRefType --> ClassName
    ModuleRefType --> ModuleName
    
    FactoryV["v(className): RefType"]
    FactoryVModule["v(className,<br/>Optional&lt;String&gt; moduleName):<br/>RefType"]
    
    RefType --> FactoryV
    ModuleRefType --> FactoryVModule
    
    GetSootClass["getSootClass(): SootClass"]
    MakeClassRef["SootModuleResolver.makeClassRef(className,<br/>moduleName)"]
    
    ModuleRefType --> GetSootClass
    GetSootClass --> MakeClassRef
    
    DeclareModule["ModuleUtil.declaringModule(className,<br/>moduleName)"]
    MakeClassRef --> DeclareModule
    
    GetFromScene["ModuleScene.getRefTypeUnsafe(className,<br/>resolvedModule)"]
    DeclareModule --> GetFromScene
    
    style ModuleRefType fill:#f9f9f9
    style ModuleName fill:#f9f9f9
```

**Diagram 11: ModuleRefType Inheritance**

`ModuleRefType` extends `RefType` to include module information. When obtaining a `SootClass`, it uses the module name to resolve the correct class instance when multiple modules contain classes with the same name.

Sources: [src/main/java/soot/ModuleRefType.java:41-90](), [src/main/java/soot/RefType.java:82-103]()

## Backward Compatibility

### ModuleClassNameWrapper

```mermaid
graph TB
    LegacyCode["Legacy Soot Code:<br/>RefType.v(&quot;java.lang.String&quot;)"]
    
    MakeWrapper["ModuleUtil.makeWrapper(className)"]
    ParseClassName["Parse className string"]
    
    LegacyCode --> MakeWrapper
    MakeWrapper --> ParseClassName
    
    CheckFormat{"Contains ':'?"}
    ParseClassName --> CheckFormat
    
    CheckFormat -->|"Yes: 'module:class'"| SplitParts["Split on ':'"]
    CheckFormat -->|"No"| CheckFQN["Check if fully qualified<br/>class name"]
    
    SplitParts --> ValidateModule{"Valid module name<br/>and class name?"}
    ValidateModule -->|"Yes"| SetBoth["Set moduleName and className"]
    ValidateModule -->|"No"| SetClassOnly["Set className only"]
    
    CheckFQN --> CheckJavaBase{"Package in<br/>javabase.txt?"}
    CheckJavaBase -->|"Yes"| SetJavaBase["Set moduleName = 'java.base'<br/>className unchanged"]
    CheckJavaBase -->|"No"| SetClassOnly
    
    SetBoth --> CreateWrapper["ModuleClassNameWrapper<br/>(className, moduleName)"]
    SetJavaBase --> CreateWrapper
    SetClassOnly --> CreateWrapper
    
    CreateWrapper --> CacheWrapper["Cache in wrapperCache"]
    
    GetModule["getModuleName():<br/>String or null"]
    GetClass["getClassName():<br/>String"]
    
    CacheWrapper --> GetModule
    CacheWrapper --> GetClass
    
    style CreateWrapper fill:#f9f9f9
    style CacheWrapper fill:#f9f9f9
```

**Diagram 12: Backward Compatibility via ModuleClassNameWrapper**

The `ModuleClassNameWrapper` provides backward compatibility by:
1. Accepting both plain class names and `module:className` format
2. Automatically inferring `java.base` module for common JDK classes
3. Caching parsed wrappers for performance
4. Allowing legacy code to work without modification

Sources: [src/main/java/soot/ModuleUtil.java:84-90](), [src/main/java/soot/ModuleUtil.java:242-284]()

### java.base Package Inference

A special file `javabase.txt` contains package names from the `java.base` module. When legacy code references classes in these packages without specifying a module, Soot automatically qualifies them with `java.base`.

| Common java.base Packages |
|---------------------------|
| java.lang |
| java.util |
| java.io |
| java.nio |
| java.math |
| java.security |
| java.time |

Sources: [src/main/java/soot/ModuleUtil.java:62-63](), [src/main/java/soot/ModuleUtil.java:220-233](), [src/main/java/soot/ModuleUtil.java:276-279]()

## Class Provider Hierarchy

```mermaid
graph TB
    ClassProvider["&lt;&lt;interface&gt;&gt;<br/>ClassProvider"]
    FindMethod["find(className): ClassSource"]
    
    ClassProvider --> FindMethod
    
    AsmClassProvider["AsmClassProvider"]
    AsmModuleClassProvider["AsmModuleClassProvider"]
    AsmJava9ClassProvider["AsmJava9ClassProvider"]
    JimpleClassProvider["JimpleClassProvider"]
    
    ClassProvider --> AsmClassProvider
    ClassProvider --> AsmModuleClassProvider
    ClassProvider --> AsmJava9ClassProvider
    ClassProvider --> JimpleClassProvider
    
    ACP_Find["find(className):<br/>className.replace('.', '/') + '.class'<br/>lookupInClassPath()"]
    
    AMCP_Find["find(cls):<br/>Split 'module:className'<br/>lookupInModulePath()"]
    
    AJ9CP_Find["find(cls):<br/>Walk jrt:/modules<br/>for className in each module"]
    
    JCP_Find["find(className):<br/>className + '.jimple'<br/>lookupInClassPath()"]
    
    AsmClassProvider --> ACP_Find
    AsmModuleClassProvider --> AMCP_Find
    AsmJava9ClassProvider --> AJ9CP_Find
    JimpleClassProvider --> JCP_Find
    
    SetupCP["SourceLocator.setupClassProviders()"]
    ModuleMode{"ModuleUtil.module_mode()?"}
    
    SetupCP --> ModuleMode
    ModuleMode -->|"Yes"| AddAMCP["Add AsmModuleClassProvider"]
    ModuleMode -->|"No, but java9Mode"| AddAJ9CP["Add AsmJava9ClassProvider"]
    ModuleMode -->|"No"| AddACP["Add AsmClassProvider"]
    
    style AsmModuleClassProvider fill:#f9f9f9
    style AsmJava9ClassProvider fill:#f9f9f9
```

**Diagram 13: Class Provider Selection**

Soot uses different `ClassProvider` implementations based on mode:
- **Module mode**: `AsmModuleClassProvider` for module:class lookup
- **Classpath mode with Java 9+**: `AsmJava9ClassProvider` for jrt:/ access
- **Classpath mode pre-Java 9**: `AsmClassProvider` for traditional lookup

Sources: [src/main/java/soot/asm/AsmClassProvider.java:35-43](), [src/main/java/soot/asm/AsmModuleClassProvider.java:46-55](), [src/main/java/soot/asm/AsmJava9ClassProvider.java:43-67](), [src/main/java/soot/SourceLocator.java:265-301](), [src/main/java/soot/ModulePathSourceLocator.java:592-596]()

## Integration Points

### Key Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `-soot-modulepath` | Module path entries (like classpath but for modules) | Empty (uses jrt:/ only) |
| `-prepend-classpath` | Prepend default module path to specified paths | `false` |
| `-process-dir` | Directories to scan for application classes | Empty |

When `-soot-modulepath` is set to a non-empty value, Soot automatically switches to module mode.

Sources: [src/main/java/soot/options/Options.java]() (referenced), [src/main/java/soot/ModuleUtil.java:106-108](), [src/main/java/soot/ModuleScene.java:114-142]()

### Scene Factory Methods

All major entry points respect module mode:

```
Scene.v()                    -> ModuleScene or Scene
SourceLocator.v()            -> ModulePathSourceLocator or SourceLocator  
SootResolver.v()             -> SootModuleResolver or SootResolver
RefType.v(className)         -> ModuleRefType or RefType
```

The selection is based on `ModuleUtil.module_mode()` which checks if `-soot-modulepath` is set.

Sources: [src/main/java/soot/Scene.java:174-181](), [src/main/java/soot/SourceLocator.java:169-176](), [src/main/java/soot/SootResolver.java:61-68](), [src/main/java/soot/RefType.java:82-88]()

### Virtual Filesystem Access

Java 9+ uses a virtual filesystem at `jrt:/modules/` to access built-in JDK modules. Soot accesses this through:

1. **URI creation**: `URI.create("jrt:/")` to get filesystem root
2. **Path resolution**: Navigate to `jrt:/modules/{moduleName}/{packagePath}/{className}.class`
3. **NIO Files API**: Use `Files.walkFileTree()` to enumerate classes in modules

The `ModulePathSourceLocator.getRootModulesPathOfJDK()` method handles JDK version differences in the jrt:/ structure.

Sources: [src/main/java/soot/ModulePathSourceLocator.java:236-244](), [src/main/java/soot/ModulePathSourceLocator.java:464-478](), [src/main/java/soot/ModulePathSourceLocator.java:581-589](), [src/main/java/soot/ModulePathSourceLocator.java:605-652]()

## Testing

The test suite validates module functionality:

| Test | Purpose |
|------|---------|
| `ModuleUtilTest.ownPackage` | Module exports its own packages |
| `ModuleUtilTest.simpleExport` | Direct module dependency resolution |
| `ModuleUtilTest.simpleRequiresTransitiveExport` | Transitive dependency resolution |
| `LoadingTest.testLoadingJava9Class` | Load specific module:class |
| `LoadingTest.testLoadingJava9ClassFromCI` | Load via command-line interface |

Sources: [src/test/java/soot/ModuleUtilTest.java:32-152](), [src/test/java/soot/java9/LoadingTest.java:48-83]()

---

# Page: Program Representation

# Program Representation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootClass.java](src/main/java/soot/SootClass.java)
- [src/main/java/soot/SootField.java](src/main/java/soot/SootField.java)
- [src/main/java/soot/SootMethod.java](src/main/java/soot/SootMethod.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/jbco/util/BodyBuilder.java](src/main/java/soot/jbco/util/BodyBuilder.java)
- [src/main/java/soot/jimple/paddle/PaddleField.java](src/main/java/soot/jimple/paddle/PaddleField.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java](src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java)
- [src/main/java/soot/jimple/spark/pag/ArrayElement.java](src/main/java/soot/jimple/spark/pag/ArrayElement.java)
- [src/main/java/soot/jimple/spark/pag/Parm.java](src/main/java/soot/jimple/spark/pag/Parm.java)
- [src/main/java/soot/jimple/spark/pag/SparkField.java](src/main/java/soot/jimple/spark/pag/SparkField.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/main/java/soot/util/annotations/AnnotationElemSwitch.java](src/main/java/soot/util/annotations/AnnotationElemSwitch.java)
- [src/main/java/soot/util/annotations/AnnotationInstanceCreator.java](src/main/java/soot/util/annotations/AnnotationInstanceCreator.java)
- [src/main/java/soot/util/annotations/ClassLoaderUtils.java](src/main/java/soot/util/annotations/ClassLoaderUtils.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)

</details>



This page documents Soot's core data structures for representing Java programs: `SootClass`, `SootMethod`, and `SootField`. These classes form the foundation of Soot's intermediate representation and provide a structured way to access and manipulate program metadata, including class hierarchies, method signatures, field declarations, and resolution levels.

For information about how these classes are loaded and managed by the Scene, see [Scene and Class Loading](#3.1). For information about Java 9 module support in program representation, see [Java 9 Module System Support](#3.2).

---

## Core Data Structures Overview

Soot represents Java programs through three primary classes that mirror the structure of Java source code:

```mermaid
graph TB
    Scene["Scene<br/>Program State Manager"]
    
    SootClass["SootClass<br/>Class Representation"]
    SootMethod["SootMethod<br/>Method Representation"]
    SootField["SootField<br/>Field Representation"]
    
    RefType["RefType<br/>Reference Type"]
    Type["Type<br/>Type System"]
    Body["Body<br/>Method Implementation"]
    MethodSource["MethodSource<br/>Body Provider"]
    
    Scene -->|"manages"| SootClass
    SootClass -->|"declares"| SootMethod
    SootClass -->|"declares"| SootField
    SootClass -->|"has superclass"| SootClass
    SootClass -->|"implements"| SootClass
    
    RefType -->|"points to"| SootClass
    SootMethod -->|"has return type"| Type
    SootMethod -->|"has parameter types"| Type
    SootField -->|"has type"| Type
    
    SootMethod -->|"has active body"| Body
    SootMethod -->|"loads body from"| MethodSource
    
    Body -->|"belongs to"| SootMethod
```

**Sources:** [src/main/java/soot/Scene.java:88-123](), [src/main/java/soot/SootClass.java:69-98](), [src/main/java/soot/SootMethod.java:48-108](), [src/main/java/soot/SootField.java:34-43]()

---

## SootClass: Class Representation

`SootClass` represents a Java class and stores all class-level metadata including modifiers, superclass relationships, interfaces, methods, and fields.

### Class Structure

```mermaid
graph LR
    subgraph "SootClass Core Fields"
        Name["name: String<br/>Class name"]
        Modifiers["modifiers: int<br/>Access flags"]
        Level["resolvingLevel: int<br/>Current resolution state"]
    end
    
    subgraph "Class Relationships"
        Super["superClass: SootClass<br/>Parent class"]
        Outer["outerClass: SootClass<br/>Enclosing class"]
        Interfaces["interfaces: Chain&lt;SootClass&gt;<br/>Implemented interfaces"]
    end
    
    subgraph "Members"
        Fields["fields: Chain&lt;SootField&gt;<br/>Field declarations"]
        Methods["methodList: List&lt;SootMethod&gt;<br/>Method declarations"]
        MethodMap["subSigToMethods: Map<br/>Subsignature lookup"]
    end
    
    subgraph "Scene Integration"
        InScene["isInScene: boolean<br/>Managed by Scene"]
        RefType["refType: RefType<br/>Type reference"]
        Module["moduleName: String<br/>Java 9 module"]
    end
```

**Sources:** [src/main/java/soot/SootClass.java:78-98]()

### Resolution Levels

Soot uses a four-level resolution system to lazily load class information:

| Level | Constant | Value | Description |
|-------|----------|-------|-------------|
| **DANGLING** | `SootClass.DANGLING` | 0 | Class reference created but not yet resolved |
| **HIERARCHY** | `SootClass.HIERARCHY` | 1 | Superclass, outer class, and interfaces loaded |
| **SIGNATURES** | `SootClass.SIGNATURES` | 2 | Method and field signatures loaded |
| **BODIES** | `SootClass.BODIES` | 3 | Method bodies loaded |

```mermaid
stateDiagram-v2
    [*] --> DANGLING: Class reference created
    DANGLING --> HIERARCHY: Load hierarchy info
    HIERARCHY --> SIGNATURES: Load method/field signatures
    SIGNATURES --> BODIES: Load method bodies
    
    note right of DANGLING
        Class exists but no info loaded
        Created by makeClassRef()
    end note
    
    note right of HIERARCHY
        Superclass relationships known
        Interface implementations known
    end note
    
    note right of SIGNATURES
        All method signatures available
        All field signatures available
        Types resolved to HIERARCHY
    end note
    
    note right of BODIES
        Method bodies loaded
        Ready for analysis
    end note
```

**Sources:** [src/main/java/soot/SootClass.java:73-76](), [src/main/java/soot/SootClass.java:159-172]()

The `checkLevel()` method enforces that operations only occur when sufficient information is available:

**Sources:** [src/main/java/soot/SootClass.java:183-208]()

### Member Management

#### Field Access

```mermaid
graph LR
    Client["Client Code"]
    
    Client -->|"getFields()"| FieldChain["Chain&lt;SootField&gt;"]
    Client -->|"getField(name, type)"| FieldLookup["Field Lookup"]
    Client -->|"getFieldByName(name)"| FieldLookup
    Client -->|"addField(field)"| FieldAdd["Add Field"]
    Client -->|"removeField(field)"| FieldRemove["Remove Field"]
    
    FieldLookup -->|"checkLevel(SIGNATURES)"| Check["Verify Resolution"]
    FieldAdd -->|"checkLevel(SIGNATURES)"| Check
    FieldRemove -->|"checkLevel(SIGNATURES)"| Check
```

**Sources:** [src/main/java/soot/SootClass.java:232-284]()

Key methods for field management:
- `getFieldCount()`: Returns number of fields [src/main/java/soot/SootClass.java:232-235]()
- `getFields()`: Returns a `Chain<SootField>` of all fields [src/main/java/soot/SootClass.java:240-243]()
- `getField(String name, Type type)`: Retrieves specific field [src/main/java/soot/SootClass.java:289-295]()
- `addField(SootField f)`: Adds a field to the class [src/main/java/soot/SootClass.java:252-268]()

#### Method Access

Methods are stored both in a `List<SootMethod>` for ordered iteration and a `SmallNumberedMap` for fast subsignature lookup:

```mermaid
graph TB
    subgraph "Method Storage"
        MethodList["methodList: List&lt;SootMethod&gt;<br/>Ordered list of methods"]
        SubSigMap["subSigToMethods: SmallNumberedMap<br/>NumberedString → SootMethod"]
    end
    
    subgraph "Access Patterns"
        BySubSig["getMethod(NumberedString)<br/>O(1) lookup"]
        ByName["getMethodByName(String)<br/>O(n) search"]
        BySignature["getMethod(name, params, return)<br/>O(n) search"]
        Iterator["methodIterator()<br/>Ordered traversal"]
    end
    
    BySubSig -->|"query"| SubSigMap
    ByName -->|"search"| MethodList
    BySignature -->|"search"| MethodList
    Iterator -->|"traverse"| MethodList
```

**Sources:** [src/main/java/soot/SootClass.java:81-84](), [src/main/java/soot/SootClass.java:476-654]()

Key methods for method management:
- `getMethodCount()`: Returns number of methods [src/main/java/soot/SootClass.java:477-480]()
- `getMethod(NumberedString subsignature)`: Fast subsignature lookup [src/main/java/soot/SootClass.java:385-393]()
- `addMethod(SootMethod m)`: Adds a method [src/main/java/soot/SootClass.java:663-687]()
- `removeMethod(SootMethod m)`: Removes a method [src/main/java/soot/SootClass.java:734-751]()

---

## SootMethod: Method Representation

`SootMethod` represents a method declaration, including its signature, parameters, return type, exceptions, and implementation body.

### Method Structure

```mermaid
graph TB
    subgraph "Method Identity"
        Name["name: String<br/>Method name"]
        Params["parameterTypes: Type[]<br/>Parameter types"]
        Return["returnType: Type<br/>Return type"]
        SubSig["subsignature: NumberedString<br/>Cached subsignature"]
    end
    
    subgraph "Method Metadata"
        Modifiers["modifiers: int<br/>Access flags"]
        Exceptions["exceptions: List&lt;SootClass&gt;<br/>Thrown exceptions"]
        Declared["isDeclared: boolean<br/>Declared in class"]
        Phantom["isPhantom: boolean<br/>Phantom method"]
    end
    
    subgraph "Method Body"
        ActiveBody["activeBody: Body<br/>Current implementation"]
        MS["ms: MethodSource<br/>Body provider"]
    end
    
    subgraph "Ownership"
        DeclaringClass["declaringClass: SootClass<br/>Declaring class"]
    end
    
    Name --> SubSig
    Params --> SubSig
    Return --> SubSig
    MS --> ActiveBody
```

**Sources:** [src/main/java/soot/SootMethod.java:48-108]()

### Method Signatures

Soot uses two types of signatures for methods:

1. **Subsignature**: Identifies a method within its class (return type, name, and parameters)
2. **Signature**: Fully qualified signature including declaring class

```mermaid
graph LR
    Method["SootMethod"]
    
    Method -->|"getSubSignature()"| SubSig["returnType name(paramTypes)<br/>Example: void foo(int,java.lang.String)"]
    Method -->|"getSignature()"| Sig["&lt;className: subsignature&gt;<br/>Example: &lt;MyClass: void foo(int,java.lang.String)&gt;"]
    
    SubSig -->|"Scene.getSubSigNumberer()"| Numbered["NumberedString<br/>Interned for fast comparison"]
```

**Sources:** [src/main/java/soot/SootMethod.java:709-748]()

The subsignature format is generated by `getSubSignatureImpl()`:
- Returns type in quoted string format
- Followed by space and method name
- Followed by parameter types in parentheses

**Sources:** [src/main/java/soot/SootMethod.java:726-748]()

### Method Bodies and Lazy Loading

Methods use a `MethodSource` for lazy body loading:

```mermaid
sequenceDiagram
    participant Client
    participant SootMethod
    participant MethodSource
    participant Body
    
    Client->>SootMethod: retrieveActiveBody()
    
    alt Body exists
        SootMethod-->>Client: Return cached body
    else Body not loaded
        SootMethod->>MethodSource: getBody(method, "jb")
        MethodSource->>Body: Create JimpleBody
        MethodSource-->>SootMethod: Return body
        SootMethod->>SootMethod: setActiveBody(body)
        opt Drop bodies after load
            SootMethod->>SootMethod: ms = null
        end
        SootMethod-->>Client: Return body
    end
```

**Sources:** [src/main/java/soot/SootMethod.java:406-466]()

Key methods for body management:
- `getActiveBody()`: Returns active body or throws exception [src/main/java/soot/SootMethod.java:345-376]()
- `retrieveActiveBody()`: Returns active body, loading if necessary [src/main/java/soot/SootMethod.java:406-466]()
- `setActiveBody(Body body)`: Sets the active body [src/main/java/soot/SootMethod.java:381-398]()
- `hasActiveBody()`: Checks if body is loaded [src/main/java/soot/SootMethod.java:471-473]()

### Method Convenience Checks

`SootMethod` provides convenience methods for checking modifiers:

| Method | Checks | Sources |
|--------|--------|---------|
| `isStatic()` | `Modifier.isStatic(modifiers)` | [src/main/java/soot/SootMethod.java:548-550]() |
| `isPrivate()` | `Modifier.isPrivate(modifiers)` | [src/main/java/soot/SootMethod.java:556-558]() |
| `isPublic()` | `Modifier.isPublic(modifiers)` | [src/main/java/soot/SootMethod.java:564-566]() |
| `isProtected()` | `Modifier.isProtected(modifiers)` | [src/main/java/soot/SootMethod.java:572-574]() |
| `isAbstract()` | `Modifier.isAbstract(modifiers)` | [src/main/java/soot/SootMethod.java:579-581]() |
| `isFinal()` | `Modifier.isFinal(modifiers)` | [src/main/java/soot/SootMethod.java:586-588]() |
| `isNative()` | `Modifier.isNative(modifiers)` | [src/main/java/soot/SootMethod.java:593-595]() |
| `isSynchronized()` | `Modifier.isSynchronized(modifiers)` | [src/main/java/soot/SootMethod.java:600-602]() |
| `isMain()` | Public, static, signature matches main | [src/main/java/soot/SootMethod.java:608-614]() |
| `isConstructor()` | Name equals `"<init>"` | [src/main/java/soot/SootMethod.java:621-623]() |
| `isStaticInitializer()` | Name equals `"<clinit>"` | [src/main/java/soot/SootMethod.java:629-631]() |

**Sources:** [src/main/java/soot/SootMethod.java:52-53](), [src/main/java/soot/SootMethod.java:548-631]()

---

## SootField: Field Representation

`SootField` represents a field declaration in a class, including its name, type, and modifiers.

### Field Structure

```mermaid
graph LR
    subgraph "Field Identity"
        Name["name: String<br/>Field name"]
        Type["type: Type<br/>Field type"]
    end
    
    subgraph "Field Metadata"
        Modifiers["modifiers: int<br/>Access flags"]
        Declared["isDeclared: boolean<br/>Declared in class"]
        Phantom["isPhantom: boolean<br/>Phantom field"]
    end
    
    subgraph "Field Signature"
        SubSig["subSig: String<br/>Cached subsignature"]
        Sig["sig: String<br/>Cached signature"]
    end
    
    subgraph "Ownership"
        DeclaringClass["declaringClass: SootClass<br/>Declaring class"]
    end
    
    Name --> SubSig
    Type --> SubSig
    SubSig --> Sig
    DeclaringClass --> Sig
```

**Sources:** [src/main/java/soot/SootField.java:35-43]()

### Field Signatures

Similar to methods, fields have subsignatures and signatures:

```mermaid
graph LR
    Field["SootField"]
    
    Field -->|"getSubSignature()"| SubSig["type name<br/>Example: int x"]
    Field -->|"getSignature()"| Sig["&lt;className: subsignature&gt;<br/>Example: &lt;MyClass: int x&gt;"]
    
    SubSig -->|"Cached on first access"| Cache["Lazy initialization<br/>synchronized"]
    Sig -->|"Cached on first access"| Cache
```

**Sources:** [src/main/java/soot/SootField.java:67-104]()

The field subsignature is created by `getSubSignature()`:
- Type in quoted string format
- Space
- Field name (quoted if reserved)

Format: `type.toQuotedString() + ' ' + Scene.v().quotedNameOf(name)`

**Sources:** [src/main/java/soot/SootField.java:89-104]()

### Field Convenience Checks

| Method | Checks | Sources |
|--------|--------|---------|
| `isPublic()` | `Modifier.isPublic(modifiers)` | [src/main/java/soot/SootField.java:176-178]() |
| `isProtected()` | `Modifier.isProtected(modifiers)` | [src/main/java/soot/SootField.java:184-186]() |
| `isPrivate()` | `Modifier.isPrivate(modifiers)` | [src/main/java/soot/SootField.java:192-194]() |
| `isStatic()` | `Modifier.isStatic(modifiers)` | [src/main/java/soot/SootField.java:200-202]() |
| `isFinal()` | `Modifier.isFinal(modifiers)` | [src/main/java/soot/SootField.java:207-209]() |

**Sources:** [src/main/java/soot/SootField.java:173-209]()

---

## Type System Integration

### RefType: Reference Types

`RefType` represents reference types (classes and interfaces) in Soot's type system. It acts as a bridge between type references and `SootClass` instances.

```mermaid
graph TB
    RefType["RefType<br/>Reference Type"]
    SootClass["SootClass<br/>Class Definition"]
    Scene["Scene<br/>Type Registry"]
    
    RefType -->|"className: String"| ClassName["Class name"]
    RefType -->|"sootClass: SootClass"| SootClass
    RefType -->|"cached in"| Scene
    
    Client["Client Code"]
    Client -->|"RefType.v(className)"| Scene
    Scene -->|"returns cached or new"| RefType
    RefType -->|"getSootClass()"| Resolve["SootResolver.v().makeClassRef()"]
    Resolve -->|"creates/returns"| SootClass
```

**Sources:** [src/main/java/soot/RefType.java:38-45](), [src/main/java/soot/RefType.java:76-103](), [src/main/java/soot/RefType.java:119-125]()

Key characteristics of `RefType`:
- **Parameterized by class name**: Two `RefType` instances are equal if they have the same class name
- **Lazy SootClass resolution**: `getSootClass()` creates a class reference if needed
- **Cached in Scene**: The Scene maintains a registry of RefTypes to avoid duplicates

**Sources:** [src/main/java/soot/RefType.java:51-64](), [src/main/java/soot/RefType.java:105-133]()

### ModuleRefType: Java 9 Module Support

For Java 9 modules, `ModuleRefType` extends `RefType` with module-aware type resolution:

```mermaid
graph LR
    ModuleRefType["ModuleRefType"]
    RefType["RefType"]
    
    ModuleRefType --|"extends"| RefType
    ModuleRefType -->|"moduleName: String"| Module["Module name"]
    ModuleRefType -->|"v(className, moduleName)"| Factory["Static factory"]
    Factory -->|"declaringModule()"| ModuleUtil["ModuleUtil<br/>Module resolution"]
```

**Sources:** [src/main/java/soot/ModuleRefType.java:41-73]()

---

## Resolution Workflow

The resolution process follows a strict dependency order:

```mermaid
graph TD
    Dangling["DANGLING<br/>Class reference exists"]
    Hierarchy["HIERARCHY<br/>Load class hierarchy"]
    Signatures["SIGNATURES<br/>Load method/field signatures"]
    Bodies["BODIES<br/>Load method bodies"]
    
    Dangling -->|"bringToHierarchy()"| Hierarchy
    Hierarchy -->|"bringToSignatures()"| Signatures
    Signatures -->|"bringToBodies()"| Bodies
    
    Hierarchy -.->|"requires HIERARCHY for"| HierarchyDeps["Superclass<br/>Outer class<br/>Interfaces"]
    Signatures -.->|"requires HIERARCHY for"| SignatureDeps["Field types<br/>Parameter types<br/>Return types<br/>Exception types"]
    Bodies -.->|"requires SIGNATURES for"| BodyDeps["Method receivers<br/>Field containers"]
    Bodies -.->|"requires HIERARCHY for"| BodyRefs["Other class references"]
```

**Sources:** [src/main/java/soot/SootResolver.java:192-341]()

The `SootResolver` manages this process:
1. **HIERARCHY level**: Loads superclass, outer class, and interfaces [src/main/java/soot/SootResolver.java:192-261]()
2. **SIGNATURES level**: Loads all method and field signatures [src/main/java/soot/SootResolver.java:267-299]()
3. **BODIES level**: Loads method implementations [src/main/java/soot/SootResolver.java:307-341]()

---

## Phantom Classes and Members

Soot supports "phantom" classes and members - references that exist but have no concrete definition. This is useful for analyzing incomplete programs.

```mermaid
graph TB
    Scene["Scene.v()"]
    Options["Options.v()"]
    
    Scene -->|"allowsPhantomRefs()"| Check{"Phantoms allowed?"}
    Options -->|"allow_phantom_elms()"| Check
    
    Check -->|"Yes"| PhantomClass["SootClass<br/>isPhantom = true"]
    Check -->|"No"| Error["RuntimeException"]
    
    PhantomClass -->|"setPhantomClass()"| Methods["SootMethods<br/>setPhantom(true)"]
    PhantomClass -->|"setPhantomClass()"| Fields["SootFields<br/>setPhantom(true)"]
```

**Sources:** [src/main/java/soot/SootMethod.java:227-238](), [src/main/java/soot/SootField.java:126-136](), [src/main/java/soot/SootResolver.java:214-230]()

Phantom members are created when:
- A class cannot be found in the classpath
- Scene allows phantom references (`Scene.v().allowsPhantomRefs()`)
- The resolver encounters a missing class during resolution

**Sources:** [src/main/java/soot/SootResolver.java:214-244]()

---

## Class Member Synchronization

When modifying method or field signatures, Soot maintains consistency with the declaring class:

```mermaid
sequenceDiagram
    participant Client
    participant SootMethod
    participant SootClass
    
    Client->>SootMethod: setName(newName)
    
    alt Method is declared
        SootMethod->>SootClass: removeMethod(this)
        SootMethod->>SootMethod: Update name, clear caches
        SootMethod->>Scene: Update subsignature numberer
        SootMethod->>SootClass: addMethod(this)
    else Method not declared
        SootMethod->>SootMethod: Update name, clear caches
    end
    
    SootMethod-->>Client: Return
```

**Sources:** [src/main/java/soot/SootMethod.java:161-174](), [src/main/java/soot/SootMethod.java:271-284](), [src/main/java/soot/SootMethod.java:312-325]()

Similar synchronization occurs for:
- `setName()`: Updates method/field name
- `setReturnType()`: Updates method return type
- `setParameterTypes()`: Updates method parameter types
- `setType()`: Updates field type

All these operations clear cached signatures and re-register with the declaring class if needed.

---

# Page: Type Hierarchy and Method Resolution

# Type Hierarchy and Method Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FastHierarchy.java](src/main/java/soot/FastHierarchy.java)
- [src/main/java/soot/SootClass.java](src/main/java/soot/SootClass.java)
- [src/main/java/soot/SootField.java](src/main/java/soot/SootField.java)
- [src/main/java/soot/SootMethod.java](src/main/java/soot/SootMethod.java)
- [src/main/java/soot/SootMethodInterface.java](src/main/java/soot/SootMethodInterface.java)
- [src/main/java/soot/SootMethodRef.java](src/main/java/soot/SootMethodRef.java)
- [src/main/java/soot/SootMethodRefImpl.java](src/main/java/soot/SootMethodRefImpl.java)
- [src/main/java/soot/jbco/util/BodyBuilder.java](src/main/java/soot/jbco/util/BodyBuilder.java)
- [src/main/java/soot/jimple/paddle/PaddleField.java](src/main/java/soot/jimple/paddle/PaddleField.java)
- [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java)
- [src/main/java/soot/jimple/spark/internal/TypeManager.java](src/main/java/soot/jimple/spark/internal/TypeManager.java)
- [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java](src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java](src/main/java/soot/jimple/spark/ondemand/pautil/OTFMethodSCCManager.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java](src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java)
- [src/main/java/soot/jimple/spark/pag/ArrayElement.java](src/main/java/soot/jimple/spark/pag/ArrayElement.java)
- [src/main/java/soot/jimple/spark/pag/Parm.java](src/main/java/soot/jimple/spark/pag/Parm.java)
- [src/main/java/soot/jimple/spark/pag/SparkField.java](src/main/java/soot/jimple/spark/pag/SparkField.java)
- [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java)
- [src/main/java/soot/jimple/spark/sets/P2SetFactory.java](src/main/java/soot/jimple/spark/sets/P2SetFactory.java)
- [src/main/java/soot/jimple/spark/solver/PropAlias.java](src/main/java/soot/jimple/spark/solver/PropAlias.java)
- [src/main/java/soot/jimple/spark/solver/PropCycle.java](src/main/java/soot/jimple/spark/solver/PropCycle.java)
- [src/main/java/soot/jimple/spark/solver/PropIter.java](src/main/java/soot/jimple/spark/solver/PropIter.java)
- [src/main/java/soot/jimple/spark/solver/PropMerge.java](src/main/java/soot/jimple/spark/solver/PropMerge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java)
- [src/main/java/soot/util/annotations/AnnotationElemSwitch.java](src/main/java/soot/util/annotations/AnnotationElemSwitch.java)
- [src/main/java/soot/util/annotations/AnnotationInstanceCreator.java](src/main/java/soot/util/annotations/AnnotationInstanceCreator.java)
- [src/main/java/soot/util/annotations/ClassLoaderUtils.java](src/main/java/soot/util/annotations/ClassLoaderUtils.java)

</details>



## Purpose and Scope

This page documents Soot's type hierarchy representation and method resolution mechanisms, primarily implemented in the `FastHierarchy` class. This system provides efficient subtype checking, virtual method dispatch resolution, and interface method resolution for program analysis.

For information about how classes are loaded and resolved, see [Program Representation](#3.3). For details on call graph construction that uses these resolution mechanisms, see [Call Graph Construction](#4.1).

## Overview

`FastHierarchy` is Soot's optimized type hierarchy manager that maintains inverse mappings of the class hierarchy and provides O(1) subtype checking through interval-based encoding. It is the central component for resolving virtual method calls, checking type compatibility, and supporting whole-program analyses.

**Key Responsibilities:**
- Maintain inverse class hierarchy relationships
- Provide fast subtype checking using interval encoding
- Resolve virtual and interface method dispatch
- Cache resolved method dispatch results
- Support Java 8+ default interface methods

**Sources:** [src/main/java/soot/FastHierarchy.java:47-57]()

## Type Hierarchy Data Structures

### Inverse Hierarchy Maps

`FastHierarchy` maintains three primary inverse relationship maps to efficiently navigate the type hierarchy:

| Map | Type | Purpose |
|-----|------|---------|
| `classToSubclasses` | `MultiMap<SootClass, SootClass>` | Maps each class to its direct subclasses |
| `interfaceToSubinterfaces` | `MultiMap<SootClass, SootClass>` | Maps each interface to its direct sub-interfaces |
| `interfaceToImplementers` | `MultiMap<SootClass, SootClass>` | Maps each interface to classes that directly implement it (not sub-interfaces) |

Two additional cached maps provide transitive closure information:

| Map | Type | Purpose |
|-----|------|---------|
| `interfaceToAllSubinterfaces` | `MultiMap<SootClass, SootClass>` | Transitive closure of sub-interfaces (includes self) |
| `interfaceToAllImplementers` | `MultiMap<SootClass, SootClass>` | All concrete classes implementing an interface and its sub-interfaces |

**Sources:** [src/main/java/soot/FastHierarchy.java:64-93]()

### Building the Inverse Maps

```mermaid
graph TB
    Scene["Scene.getClasses()"]
    BuildInverse["buildInverseMaps()"]
    
    CheckLevel{"resolvingLevel >= HIERARCHY?"}
    
    IsInterface{"isInterface()?"}
    
    AddSuperclass["classToSubclasses.put(superClass, cl)"]
    AddSubinterface["interfaceToSubinterfaces.put(supercl, cl)"]
    AddImplementer["interfaceToImplementers.put(supercl, cl)"]
    
    Scene --> BuildInverse
    BuildInverse --> CheckLevel
    CheckLevel -->|Yes| IsInterface
    
    IsInterface -->|No| AddSuperclass
    IsInterface -->|Yes| AddSubinterface
    IsInterface -->|No| AddImplementer
    
    AddSuperclass --> AddImplementer
```

**Sources:** [src/main/java/soot/FastHierarchy.java:201-220]()

## Interval-Based Subtype Checking

### The Interval Encoding

`FastHierarchy` assigns each non-interface class an interval `[lower, upper]` representing its position in a depth-first traversal of the class hierarchy. A class C1 is a subclass of C2 if and only if C2's interval contains C1's interval.

```mermaid
graph TB
    subgraph "Interval Assignment via DFS"
        Object["java.lang.Object<br/>[0, 7]"]
        A["ClassA<br/>[1, 4]"]
        B["ClassB<br/>[2, 3]"]
        C["ClassC<br/>[5, 6]"]
        
        Object --> A
        A --> B
        Object --> C
    end
    
    subgraph "Subtype Check Algorithm"
        Check["isSubclass(child, parent)"]
        GetIntervals["parentInterval = classToInterval.get(parent)<br/>childInterval = classToInterval.get(child)"]
        Compare["parentInterval.isSubrange(childInterval)"]
        Return["return lower <= child.lower AND<br/>upper >= child.upper"]
        
        Check --> GetIntervals
        GetIntervals --> Compare
        Compare --> Return
    end
```

The `Interval` class provides O(1) subtype checking:

**Sources:** [src/main/java/soot/FastHierarchy.java:112-133](), [src/main/java/soot/FastHierarchy.java:135-155](), [src/main/java/soot/FastHierarchy.java:226-233]()

### Subtype Checking Methods

#### Class-Level Checks

| Method | Signature | Purpose |
|--------|-----------|---------|
| `isSubclass` | `(SootClass child, SootClass parent)` | Returns true if child is a subclass of parent (neither can be interface) |
| `canStoreClass` | `(SootClass child, SootClass parent)` | Returns true if object of type child can be stored in variable of type parent |

**Implementation Strategy:**
- Uses interval encoding for class-to-class checks
- Falls back to traversal-based approach when implementers exceed threshold (100 classes)
- Special handling for interfaces: checks `getAllSubinterfaces` or `getAllImplementersOfInterface`

**Sources:** [src/main/java/soot/FastHierarchy.java:226-233](), [src/main/java/soot/FastHierarchy.java:406-442](), [src/main/java/soot/FastHierarchy.java:463-484]()

#### Type-Level Checks

The `canStoreType(Type child, Type parent)` method handles all Java types:

```mermaid
graph TD
    Start["canStoreType(child, parent)"]
    
    Same{"child == parent?"}
    NullCheck{"child is NullType?"}
    RefTypeCheck{"child is RefType?"}
    AnySubTypeCheck{"child is AnySubType?"}
    ArrayCheck{"child is ArrayType?"}
    PrimCheck{"child is PrimType<br/>AND .NET mode?"}
    
    ReturnTrue["return true"]
    ReturnFalse["return false"]
    
    CanStoreClass["return canStoreClass(...)"]
    ArrayLogic["Handle array covariance<br/>and base type checks"]
    AnySubLogic["Check all known<br/>subclasses"]
    
    Start --> Same
    Same -->|Yes| ReturnTrue
    Same -->|No| NullCheck
    
    NullCheck -->|Yes| ReturnTrue
    NullCheck -->|No| RefTypeCheck
    
    RefTypeCheck -->|Yes| CanStoreClass
    RefTypeCheck -->|No| AnySubTypeCheck
    
    AnySubTypeCheck -->|Yes| AnySubLogic
    AnySubTypeCheck -->|No| ArrayCheck
    
    ArrayCheck -->|Yes| ArrayLogic
    ArrayCheck -->|No| PrimCheck
    
    PrimCheck -->|Yes| ReturnTrue
    PrimCheck -->|No| ReturnFalse
```

**Special Cases:**
1. **Arrays:** Arrays of reference types are covariant; `Object[]`, `Serializable[]`, and `Cloneable[]` are supertypes of all array types
2. **AnySubType:** Represents all subtypes of a base type; requires checking all known concrete subclasses
3. **NullType:** Can be stored in any reference type
4. **.NET primitives:** Primitive structs implement certain interfaces (`IComparable`, `IConvertible`, etc.)

**Sources:** [src/main/java/soot/FastHierarchy.java:298-399]()

## Method Resolution

### Overview of Resolution Process

```mermaid
graph TB
    subgraph "Entry Points"
        ConcreteDispatch["resolveConcreteDispatch<br/>(baseType, method)"]
        AbstractDispatch["resolveAbstractDispatch<br/>(baseType, method)"]
        MethodRef["SootMethodRef.resolve()"]
    end
    
    subgraph "Core Resolution Algorithm"
        ResolveMethod["resolveMethod<br/>(baseType, declaringClass,<br/>name, params, returnType)"]
        
        SearchClass["Search class hierarchy<br/>(upward from baseType)"]
        CheckCache{"typeToVtbl cache<br/>hit?"}
        GetMethod["getSignaturePolymorphicMethod<br/>(class, name, params)"]
        CheckVisible{"isVisible?"}
        CheckAbstract{"isAbstract?"}
        
        SearchInterfaces["Search interface hierarchy<br/>(for default methods)"]
        FindMostSpecific["Find most specific<br/>default method"]
        
        CacheResult["typeToVtbl.put<br/>(baseType, sig, method)"]
        ReturnMethod["return SootMethod"]
    end
    
    ConcreteDispatch --> ResolveMethod
    AbstractDispatch --> ResolveMethod
    MethodRef --> ResolveMethod
    
    ResolveMethod --> SearchClass
    SearchClass --> CheckCache
    CheckCache -->|Hit| ReturnMethod
    CheckCache -->|Miss| GetMethod
    
    GetMethod --> CheckVisible
    CheckVisible -->|Visible| CheckAbstract
    CheckAbstract -->|Concrete| CacheResult
    CacheResult --> ReturnMethod
    
    CheckAbstract -->|Abstract| SearchInterfaces
    CheckVisible -->|Not Visible| SearchClass
    SearchClass --> SearchInterfaces
    SearchInterfaces --> FindMostSpecific
    FindMostSpecific --> ReturnMethod
```

**Sources:** [src/main/java/soot/FastHierarchy.java:724-747](), [src/main/java/soot/FastHierarchy.java:661-722](), [src/main/java/soot/FastHierarchy.java:884-976]()

### Concrete Dispatch Resolution

**Purpose:** Given an object of actual type `C`, determine which method will be invoked for a virtual call.

**Key Method:** `resolveConcreteDispatch(SootClass baseType, SootMethodRef m)`

**Algorithm:**
1. Start from the concrete `baseType` (must not be abstract or interface)
2. Search up the superclass hierarchy for a matching method
3. Check visibility constraints
4. For Java 8+: also search interface hierarchy for default methods
5. Cache the result in `typeToVtbl` for future lookups

**Sources:** [src/main/java/soot/FastHierarchy.java:730-747]()

### Abstract Dispatch Resolution

**Purpose:** Given a declared type (which may be abstract or an interface), find all possible concrete methods that could be invoked.

**Key Method:** `resolveAbstractDispatch(SootClass baseType, SootMethodRef m)`

**Algorithm:**
```mermaid
graph TD
    Start["resolveAbstractDispatch(baseType, m)"]
    
    Worklist["Initialize worklist<br/>with baseType"]
    
    LoopCheck{"Worklist<br/>empty?"}
    
    PopType["Pop concreteType<br/>from worklist"]
    
    IsInterface{"concreteType<br/>is interface?"}
    
    AddImplementers["worklist.addAll<br/>(getAllImplementersOfInterface)"]
    
    AddSubclasses["worklist.addAll<br/>(subclasses)"]
    
    ResolveForType["resolveMethod<br/>(concreteType, m)"]
    
    AddToResult["ret.add(resolvedMethod)"]
    
    ReturnSet["return Set<SootMethod>"]
    
    Start --> Worklist
    Worklist --> LoopCheck
    
    LoopCheck -->|No| PopType
    LoopCheck -->|Yes| ReturnSet
    
    PopType --> IsInterface
    
    IsInterface -->|Yes| AddImplementers
    IsInterface -->|No| AddSubclasses
    
    AddImplementers --> ResolveForType
    AddSubclasses --> ResolveForType
    
    ResolveForType --> AddToResult
    AddToResult --> LoopCheck
```

**Use Case:** This is used in call graph construction to find all possible targets for a virtual call site.

**Sources:** [src/main/java/soot/FastHierarchy.java:671-722]()

### Method Search Algorithm Details

The core `resolveMethod` implementation follows the Java Virtual Machine Specification for method resolution:

**Phase 1: Superclass Hierarchy Search**
1. Start from `baseType`, iterate up via `getSuperclassUnsafe()`
2. Check `typeToVtbl` cache for previously resolved method
3. Call `getSignaturePolymorphicMethod()` to find matching method by signature
4. Verify visibility using `isVisible()`
5. If found and concrete (or abstract allowed), cache and return

**Phase 2: Interface Hierarchy Search (Java 8+)**
- Only executed if `isHandleDefaultMethods()` returns true
- Search all interfaces implemented by each class in hierarchy
- Iterate upward through interface hierarchy
- Find the "most specific" default method using `canStoreClass` to compare specificity
- Handle abstract methods based on `allowAbstract` parameter

**Visibility Check:** The `isVisible` method handles:
- Public: always visible
- Private: only within declaring class
- Protected: visible to subclasses
- Package: visible within same package
- Special case: nested classes can access private methods of outer classes

**Sources:** [src/main/java/soot/FastHierarchy.java:884-990](), [src/main/java/soot/FastHierarchy.java:621-653]()

### Virtual Table Cache

The `typeToVtbl` cache maps `(SootClass, NumberedString subsignature)` pairs to resolved methods:

```java
Table<SootClass, NumberedString, SootMethod> typeToVtbl
```

**Cache Strategy:**
- Cache entries are created after successfully resolving a method
- Only concrete (non-abstract) methods are cached
- Cache lookups occur before expensive hierarchy traversal
- If cached method's declaring class is an interface, continue searching for more specific implementations

**Performance Impact:** The cache is critical for performance in whole-program analyses that repeatedly query the same method resolutions.

**Sources:** [src/main/java/soot/FastHierarchy.java:62](), [src/main/java/soot/FastHierarchy.java:899-912](), [src/main/java/soot/FastHierarchy.java:923-924]()

### Special Invoke Resolution

Special invokes (invokespecial bytecode) have unique resolution semantics:

**Method:** `VirtualCalls.resolveSpecial(SootMethodRef calleeRef, SootMethod container)`

**Rules (per JVM Specification):**
1. If callee is a constructor or static initializer: resolve directly to callee
2. If callee is an interface default method: resolve directly (no virtual dispatch)
3. If container class can store callee's declaring class AND container ≠ callee's class: invoke parent's version via `resolveNonSpecial(container.getSuperclass(), calleeRef)`
4. Otherwise: resolve directly to callee

**Sources:** [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:72-94]()

## Integration with Analysis Systems

### Call Graph Construction

`VirtualCalls` delegates method resolution to `FastHierarchy`:

```mermaid
graph TB
    subgraph "VirtualCalls"
        ResolveSpecial["resolveSpecial()"]
        ResolveNonSpecial["resolveNonSpecial()"]
        ResolveVirtual["resolve(...types...)"]
    end
    
    subgraph "FastHierarchy"
        CanStoreClass["canStoreClass()"]
        CanStoreType["canStoreType()"]
        ResolveConcreteDispatch["resolveConcreteDispatch()"]
        ResolveAbstractDispatch["resolveAbstractDispatch()"]
    end
    
    subgraph "OnFlyCallGraphBuilder"
        ProcessVirtualCall["processVirtualCall()"]
        AddEdge["addEdge()"]
    end
    
    ProcessVirtualCall --> ResolveVirtual
    ResolveVirtual --> CanStoreType
    ResolveVirtual --> ResolveConcreteDispatch
    ResolveVirtual --> ResolveAbstractDispatch
    
    ResolveNonSpecial --> ResolveConcreteDispatch
    ResolveSpecial --> CanStoreType
    
    ResolveAbstractDispatch --> AddEdge
    ResolveConcreteDispatch --> AddEdge
```

**Key Integration Points:**
1. **Type filtering:** `VirtualCalls.resolve()` uses `canStoreType()` to filter out impossible receiver types
2. **Target resolution:** For each possible receiver type, calls `resolveNonSpecial()` or uses abstract dispatch
3. **Context sensitivity:** Can resolve with specific context information for more precise call graphs

**Sources:** [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:96-176]()

### Method Reference Resolution

`SootMethodRefImpl` uses `FastHierarchy` for method resolution:

```mermaid
graph TB
    subgraph "SootMethodRef Resolution"
        Resolve["resolve()"]
        TryResolve["tryResolve()"]
        CheckCache{"resolveCache<br/>valid?"}
    end
    
    subgraph "FastHierarchy Delegation"
        CallResolve["scene.getOrMakeFastHierarchy()<br/>.resolveMethod(...)"]
        AllowAbstract["allowAbstract = true"]
    end
    
    subgraph "Fallback Strategies"
        PhantomCheck{"allowsPhantomRefs?"}
        SearchPhantom["Search for phantom<br/>superclass"]
        CreatePhantom["Create phantom method"]
        CreateError["Create error-throwing<br/>method body"]
    end
    
    Resolve --> CheckCache
    CheckCache -->|Invalid| TryResolve
    CheckCache -->|Valid| ReturnCached["return cached"]
    
    TryResolve --> CallResolve
    CallResolve --> AllowAbstract
    
    AllowAbstract --> PhantomCheck
    PhantomCheck -->|Yes| SearchPhantom
    SearchPhantom --> CreatePhantom
    
    PhantomCheck -->|No| CreateError
```

**Resolution Strategy:**
1. Check if cached resolution is still valid (`isValidResolve()`)
2. Call `FastHierarchy.resolveMethod()` with `allowAbstract = true`
3. If method not found and phantom refs allowed: create phantom method or search phantom superclasses
4. If method not found and phantom refs not allowed: create method that throws `NoSuchMethodError`

**Sources:** [src/main/java/soot/SootMethodRefImpl.java:203-273](), [src/main/java/soot/SootMethodRefImpl.java:311-355]()

### Points-to Analysis Type Filtering

`TypeManager` uses `FastHierarchy` for type filtering in points-to set operations:

```mermaid
graph LR
    subgraph "TypeManager"
        CastNeverFails["castNeverFails(src, dst)"]
        MakeTypeMask["makeTypeMask()"]
        GetMask["get(Type)"]
    end
    
    subgraph "FastHierarchy"
        CanStoreType2["canStoreType()"]
    end
    
    subgraph "Usage"
        AddAlloc["HybridPointsToSet.add()"]
        FilterPTS["Filter points-to sets<br/>by type"]
    end
    
    AddAlloc --> CastNeverFails
    CastNeverFails --> CanStoreType2
    
    FilterPTS --> GetMask
    GetMask --> CastNeverFails
```

**Type Mask Construction:**
- `TypeManager` builds bit vectors representing which allocation nodes can be cast to each type
- Uses `FastHierarchy.canStoreType()` to determine type compatibility
- Optimizes points-to set operations by pre-computing type compatibility

**Sources:** [src/main/java/soot/jimple/spark/internal/TypeManager.java:230-252](), [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java:127-133]()

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|------------|-------|
| `isSubclass(child, parent)` | O(1) | Interval comparison only |
| `canStoreClass(child, parent)` | O(1) to O(n) | O(1) for class-to-class via intervals; O(n) when traversing implementers |
| `getAllSubinterfaces(interface)` | O(1) amortized | Cached after first computation |
| `getAllImplementersOfInterface(interface)` | O(1) amortized | Cached after first computation |
| `resolveMethod(...)` | O(h + i) | h = class hierarchy depth, i = number of interfaces |
| Cache lookup (`typeToVtbl`) | O(1) | Hash table lookup |

### Space Complexity

**Per-class storage:**
- One `Interval` (2 integers) for non-interface classes
- Multiple map entries in inverse hierarchy maps
- Virtual table cache entries grow dynamically

**Optimization Threshold:** The constant `USE_INTERVALS_BOUNDARY = 100` determines when to switch from interval-based checking to classic traversal for interface implementer checks.

**Sources:** [src/main/java/soot/FastHierarchy.java:59](), [src/main/java/soot/FastHierarchy.java:422-442]()

## Java 8+ Default Interface Methods

`FastHierarchy` handles default interface methods introduced in Java 8:

**Detection:** `isHandleDefaultMethods()` checks if source level supports default methods

**Resolution Strategy:**
1. Search class hierarchy first (class methods override interface defaults)
2. If not found or abstract, search interface hierarchy
3. Find "most specific" interface with default implementation
4. Use `canStoreClass()` to determine which interface is more specific

**Example Scenario:**
```
interface I { default void m() {...} }
interface J extends I { default void m() {...} }
class C implements J { }
```
For `C.m()`, resolve to `J.m()` because J is more specific than I.

**Sources:** [src/main/java/soot/FastHierarchy.java:935-962]()

---

**Related Pages:**
- [Scene and Class Loading](#3.1) - How classes are loaded before hierarchy construction
- [Program Representation](#3.3) - SootClass, SootMethod, and SootField structures
- [Call Graph Construction](#4.1) - How method resolution drives call graph building
- [Points-to Analysis](#4.2) - How type checking filters points-to sets

---

# Page: PackManager and Transformation Pipeline

# Pack Manager and Transformation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/soot_options.htm](doc/soot_options.htm)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/ui/PhaseOptionsDialog.java)
- [src/main/generated/options/soot/AntTask.java](src/main/generated/options/soot/AntTask.java)
- [src/main/generated/options/soot/options/AETOptions.java](src/main/generated/options/soot/options/AETOptions.java)
- [src/main/generated/options/soot/options/CGGOptions.java](src/main/generated/options/soot/options/CGGOptions.java)
- [src/main/generated/options/soot/options/Options.java](src/main/generated/options/soot/options/Options.java)
- [src/main/generated/options/soot/options/ShimpleOptions.java](src/main/generated/options/soot/options/ShimpleOptions.java)
- [src/main/generated/singletons/soot/Singletons.java](src/main/generated/singletons/soot/Singletons.java)
- [src/main/java/soot/ArrayType.java](src/main/java/soot/ArrayType.java)
- [src/main/java/soot/ArrayTypeCache.java](src/main/java/soot/ArrayTypeCache.java)
- [src/main/java/soot/PackManager.java](src/main/java/soot/PackManager.java)
- [src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java](src/main/java/soot/jimple/toolkits/base/ArrayWriteAggregator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java](src/main/java/soot/jimple/toolkits/typing/fast/BottomType.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer127Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer1Type.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java](src/main/java/soot/jimple/toolkits/typing/fast/Integer32767Type.java)
- [src/main/java/soot/toolkits/graph/DominatorsFinder.java](src/main/java/soot/toolkits/graph/DominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java](src/main/java/soot/toolkits/graph/MHGDominatorsFinder.java)
- [src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java](src/main/java/soot/toolkits/graph/SimpleDominatorsFinder.java)
- [src/main/xml/options/ant-task.xsl](src/main/xml/options/ant-task.xsl)
- [src/main/xml/options/make-soot-options.xsl](src/main/xml/options/make-soot-options.xsl)
- [src/main/xml/options/soot_options.xml](src/main/xml/options/soot_options.xml)
- [src/main/xml/singletons/make-singletons.xsl](src/main/xml/singletons/make-singletons.xsl)
- [src/main/xml/singletons/singletons.xml](src/main/xml/singletons/singletons.xml)
- [src/test/java/soot/util/backend/SootASMClassWriterTest.java](src/test/java/soot/util/backend/SootASMClassWriterTest.java)

</details>



The Pack Manager and Transformation Framework is a core subsystem of Soot that manages, organizes, and executes code transformations. It provides a structured approach to applying multiple analyses and transformations on Jimple, Shimple, Grimp, and Baf representations. This page explains the architecture of this framework, the different types of packs, and how transformations are applied to code bodies.

For information about specific analyses like Call Graph Construction, see [Call Graph Construction](#4.1).

## 1. Framework Architecture

The Pack Manager and Transformation Framework is built around several key components defined in `PackManager`:

```mermaid
classDiagram
    class PackManager {
        -Map~String,Pack~ packNameToPack
        -List~Pack~ packList
        -JarOutputStream jarFile
        -DexPrinter dexPrinter
        +v() PackManager
        +addPack(Pack p)
        +runPacks()
        +runBodyPacks()
        +runPacksNormally()
        +runPacksForOneClassAtATime()
        +getPack(String phaseName) Pack
        +getPhase(String phaseName) HasPhaseOptions
        +writeOutput()
    }
    
    class Pack {
        -String name
        -List~Transform~ transforms
        +add(Transform t)
        +apply()
        +get(String phaseName) Transform
    }
    
    class BodyPack {
        +apply()
    }
    
    class ScenePack {
        +apply()
    }
    
    class JimpleBodyPack {
        +apply()
    }
    
    class CallGraphPack {
        +apply()
    }
    
    class Transform {
        -String phaseName
        -Transformer transformer
        +apply()
    }
    
    class BodyTransformer {
        +internalTransform(Body b, String phase, Map options)
    }
    
    class SceneTransformer {
        +internalTransform(String phase, Map options)
    }
    
    PackManager "1" --> "*" Pack : manages
    Pack <|-- BodyPack
    Pack <|-- ScenePack
    Pack <|-- JimpleBodyPack
    Pack <|-- CallGraphPack
    Pack "1" --> "*" Transform : contains
    Transform --> BodyTransformer : uses
    Transform --> SceneTransformer : uses
    
    class HasPhaseOptions {
        +getDeclaredOptions()
        +getDefaultOptions()
    }
    
    Pack ..|> HasPhaseOptions
    Transform ..|> HasPhaseOptions
```

The framework is built around these main components:

1. **PackManager** ([src/main/java/soot/PackManager.java:135]()): Central singleton coordinator that maintains and executes all transformation packs. Accessed via `PackManager.v()`.
2. **Pack**: Abstract container of related transformations. Concrete implementations include `BodyPack`, `ScenePack`, `JimpleBodyPack`, and `CallGraphPack`.
3. **Transform**: Wrapper for a specific transformation algorithm, identified by a phase name (e.g., "jb.tr" for type assigner).
4. **BodyTransformer/SceneTransformer**: Base classes for transformations operating on individual method bodies or the entire Scene.

Sources: [src/main/java/soot/PackManager.java:135-161]()

## 2. Pack Types and Organization

Soot organizes transformations into packs, initialized during `PackManager` construction ([src/main/java/soot/PackManager.java:162-339]()):

```mermaid
graph TD
    PM["PackManager.v()"]
    
    subgraph "Body Packs - BodyPack"
        jb["jb - JimpleBodyPack"]
        jtp["jtp - Jimple Transformation Pack"]
        jop["jop - Jimple Optimization Pack"]
        jap["jap - Jimple Annotation Pack"]
        gb["gb - Grimp Body Creation"]
        gop["gop - Grimp Optimization"]
        bb["bb - Baf Body Creation"]
        bop["bop - Baf Optimization"]
        db["db - Dava Body (Decompiler)"]
    end
    
    subgraph "Scene Packs - ScenePack"
        wjpp["wjpp - Whole Jimple Pre-processing"]
        wspp["wspp - Whole Shimple Pre-processing"]
        cg["cg - CallGraphPack"]
        wstp["wstp - Whole Shimple Transformation"]
        wsop["wsop - Whole Shimple Optimization"]
        wjtp["wjtp - Whole Jimple Transformation"]
        wjop["wjop - Whole Jimple Optimization"]
        wjap["wjap - Whole Jimple Annotation"]
    end
    
    subgraph "Special Body Packs"
        shimple["shimple - Shimple Control"]
        stp["stp - Shimple Transformation"]
        sop["sop - Shimple Optimization"]
    end
    
    PM --> jb
    PM --> wjpp
    PM --> wspp
    PM --> cg
    PM --> wstp
    PM --> wsop
    PM --> wjtp
    PM --> wjop
    PM --> wjap
    PM --> shimple
    PM --> stp
    PM --> sop
    PM --> jtp
    PM --> jop
    PM --> jap
    PM --> gb
    PM --> gop
    PM --> bb
    PM --> bop
    PM --> db
```

### Pack Naming Conventions

Packs follow consistent naming conventions:
- **w-** prefix: Whole-program transformations (scene-wide, uses `ScenePack`)
- **-j-** infix: Operates on Jimple representation
- **-s-** infix: Operates on Shimple (SSA) representation
- **-g-** infix: Operates on Grimp representation
- **-b-** infix: Operates on Baf representation
- **-pp** suffix: Pre-processing
- **-tp** suffix: Transformation Pack
- **-op** suffix: Optimization Pack
- **-ap** suffix: Annotation Pack

Sources: [src/main/java/soot/PackManager.java:162-339]()

## 3. Standard Transformation Packs

The PackManager automatically initializes standard packs during construction. Each pack contains specific `Transform` objects:

| Pack | Type | Purpose | Key Transforms (with phase names) |
|------|------|---------|-----------------------------------|
| jb   | JimpleBodyPack | Jimple body creation and cleanup | jb.dtr (DuplicateCatchAllTrapRemover), jb.ls (LocalSplitter), jb.tr (TypeAssigner), jb.cp (CopyPropagator), jb.dae (DeadAssignmentEliminator), jb.ule (UnusedLocalEliminator) |
| wjpp | ScenePack | Whole-Jimple pre-processing | wjpp.cimbt (ConstantInvokeMethodBaseTransformer) |
| wspp | ScenePack | Whole-Shimple pre-processing | (Empty by default) |
| cg   | CallGraphPack | Call graph construction | cg.cha (CHATransformer), cg.spark (SparkTransformer), cg.paddle (PaddleHook) |
| wstp | ScenePack | Whole-Shimple transformation | (Empty by default) |
| wsop | ScenePack | Whole-Shimple optimization | (Empty by default) |
| wjtp | ScenePack | Whole-Jimple transformations | wjtp.mhp (MhpTransformer), wjtp.tn (LockAllocator), wjtp.rdc (RenameDuplicatedClasses) |
| wjop | ScenePack | Whole-Jimple optimizations | wjop.smb (StaticMethodBinder), wjop.si (StaticInliner) |
| wjap | ScenePack | Whole-Jimple annotations | wjap.ra (RectangularArrayFinder), wjap.umt (UnreachableMethodsTagger), wjap.purity (PurityAnalysis) |
| shimple | BodyPack | Shimple control | (Empty by default) |
| stp  | BodyPack | Shimple transformation | (Empty by default) |
| sop  | BodyPack | Shimple optimization | sop.cpf (SConstantPropagatorAndFolder) |
| jtp  | BodyPack | Jimple transformations | (User-extensible) |
| jop  | BodyPack | Jimple optimizations | jop.cse (CommonSubexpressionEliminator), jop.bcm (BusyCodeMotion), jop.lcm (LazyCodeMotion), jop.cp (CopyPropagator), jop.dae (DeadAssignmentEliminator), jop.ule (UnusedLocalEliminator) |
| jap  | BodyPack | Jimple annotations | jap.npc (NullPointerChecker), jap.abc (ArrayBoundsChecker), jap.profiling (ProfilingGenerator), jap.sea (SideEffectTagger) |
| gb   | BodyPack | Grimp body creation | gb.a1 (Aggregator), gb.cf (ConstructorFolder), gb.a2 (Aggregator), gb.ule (UnusedLocalEliminator) |
| gop  | BodyPack | Grimp optimization | (Empty by default) |
| bb   | BodyPack | Baf body creation | bb.lso (LoadStoreOptimizer), bb.pho (PeepholeOptimizer), bb.ule (UnusedLocalEliminator), bb.lp (LocalPacker) |
| bop  | BodyPack | Baf optimization | (Empty by default) |
| db   | BodyPack | Dava decompiler | db.transformations, db.renamer, db.deobfuscate, db.force-recompile |

Each `Transform` is registered with a unique phase name (e.g., "jb.tr" for the Type Assigner in the Jimple Body pack) and wraps a `BodyTransformer` or `SceneTransformer` implementation.

Sources: [src/main/java/soot/PackManager.java:162-337]()

## 4. Transformation Execution Flow

The PackManager executes packs through the `runPacks()` method ([src/main/java/soot/PackManager.java:379-385]()), which dispatches to one of two execution modes:

```mermaid
sequenceDiagram
    participant Client
    participant PM as PackManager
    participant Options
    participant Scene
    participant Pack
    participant Transform
    participant Body
    
    Client->>PM: runPacks()
    PM->>Options: oaat()?
    
    alt One-at-a-time Mode (oaat=true)
        PM->>PM: runPacksForOneClassAtATime()
        PM->>PM: setupJAR()
        loop For each class in process_dir
            PM->>Scene: forceResolve(cl, SIGNATURES)
            PM->>Scene: forceResolve(cl, BODIES)
            PM->>PM: runBodyPacks(clazz)
            loop For each method in class
                PM->>Pack: getPack("jb").apply()
                PM->>Pack: getPack("jtp").apply()
                PM->>Pack: getPack("jop").apply()
                PM->>Pack: getPack("jap").apply()
            end
            PM->>PM: writeClass(clazz)
            PM->>PM: releaseBodies(clazz)
        end
        PM->>PM: tearDownJAR()
    else Normal Mode (oaat=false)
        PM->>PM: runPacksNormally()
        
        alt Whole Program Mode
            PM->>PM: runWholeProgramPacks()
            PM->>Pack: getPack("wjpp").apply()
            PM->>Pack: getPack("cg").apply()
            PM->>Pack: getPack("wjtp").apply()
            PM->>Pack: getPack("wjop").apply()
            PM->>Pack: getPack("wjap").apply()
        end
        
        PM->>PM: retrieveAllBodies()
        PM->>PM: runBodyPacks()
        loop For each SootClass (parallel)
            PM->>PM: runBodyPacks(SootClass)
            loop For each method body
                PM->>Pack: Body creation pack (jb/gb/bb)
                PM->>Pack: Transformation pack (jtp/stp)
                PM->>Pack: Optimization pack (jop/sop/gop/bop)
                PM->>Pack: Annotation pack (jap)
            end
        end
    end
```

### Execution Modes

**Normal Mode** ([src/main/java/soot/PackManager.java:452-483]()):
1. If whole-program mode is enabled, runs whole-program packs (`wjpp`, `cg`, `wjtp`, `wjop`, `wjap`)
2. Retrieves all bodies for application classes via `retrieveAllBodies()`
3. Runs body packs on all classes, potentially in parallel using `CountingThreadPoolExecutor`

**One-at-a-time Mode** ([src/main/java/soot/PackManager.java:387-450]()):
1. Resolves each class individually to `SIGNATURES` level
2. Then resolves to `BODIES` level one at a time
3. Runs body packs for that class only
4. Writes output and releases bodies immediately to conserve memory
5. Suitable for processing large codebases with limited memory

### Parallel Execution

Body transformations can execute in parallel using a thread pool ([src/main/java/soot/PackManager.java:555-586]()):
- Thread count defaults to `Runtime.getRuntime().availableProcessors()`
- Configurable via `Options.v().num_threads()`
- Uses `CountingThreadPoolExecutor` to wait for completion
- Each thread processes a different `SootClass`

Sources: [src/main/java/soot/PackManager.java:379-586]()

## 5. Implementation Details

### 5.1 PackManager Singleton

The `PackManager` is implemented as a Soot singleton ([src/main/java/soot/PackManager.java:145-152]()):

```java
public PackManager(Singletons.Global g) {
    PhaseOptions.v().setPackManager(this);
    init();
}

public static PackManager v() {
    return G.v().soot_PackManager();
}
```

It maintains two key data structures:
- `Map<String, Pack> packNameToPack`: Maps pack names to `Pack` objects ([src/main/java/soot/PackManager.java:139]())
- `List<Pack> packList`: Maintains packs in registration order ([src/main/java/soot/PackManager.java:140]())

Key methods:

| Method | Line | Purpose |
|--------|------|---------|
| `addPack(Pack p)` | 341-347 | Registers a new pack, throws exception for duplicates |
| `getPack(String phaseName)` | 353-356 | Retrieves a pack by name |
| `getPhase(String phaseName)` | 362-369 | Gets a phase (pack or transform) using "pack.transform" notation |
| `runPacks()` | 379-385 | Main entry point, delegates to normal or oaat mode |
| `runBodyPacks()` | 485-487 | Applies body transformations to reachable classes |
| `writeOutput()` | 493-516 | Coordinates output generation for all formats |

### 5.2 Pack Registration and Initialization

During construction, `PackManager.init()` ([src/main/java/soot/PackManager.java:162]()) registers all standard packs:

```mermaid
graph LR
    init["init()"] --> addJB["addPack(JimpleBodyPack)"]
    init --> addWJPP["addPack(ScenePack wjpp)"]
    init --> addCG["addPack(CallGraphPack cg)"]
    init --> addWJTP["addPack(ScenePack wjtp)"]
    init --> addWJOP["addPack(ScenePack wjop)"]
    init --> addJOP["addPack(BodyPack jop)"]
    
    addJB --> jb_transforms["Add 17 transforms:<br/>jb.dtr, jb.ese, jb.ls,<br/>jb.tr, jb.cp, jb.dae, etc."]
    addCG --> cg_transforms["Add 3 transforms:<br/>cg.cha, cg.spark, cg.paddle"]
    addJOP --> jop_transforms["Add 13 transforms:<br/>jop.cse, jop.bcm, jop.cp,<br/>jop.dae, jop.ule, etc."]
```

Each `addPack()` call adds transforms using `p.add(new Transform(name, transformer))` ([src/main/java/soot/PackManager.java:168-337]()).

### 5.3 Body Pack Execution Pipeline

The `runBodyPacks(SootClass c)` method ([src/main/java/soot/PackManager.java:648-850]()) determines which packs to apply based on the output format:

```mermaid
graph TD
    start["runBodyPacks(SootClass c)"] --> checkFormat["Check Options.v().output_format()"]
    
    checkFormat -->|"jimple/template/dex"| produceJimple["produceJimple = true"]
    checkFormat -->|"shimple/shimp"| produceShimple["produceShimple = true<br/>produceJimple = false"]
    checkFormat -->|"grimp/grimple"| produceGrimp["produceGrimp = true"]
    checkFormat -->|"baf/b"| produceBaf["produceBaf = true"]
    checkFormat -->|"class/asm"| checkViaGrimp["via_grimp()?"]
    
    checkViaGrimp -->|"true"| produceGrimp
    checkViaGrimp -->|"false"| produceBaf
    
    produceJimple --> forEachMethod["For each SootMethod"]
    produceShimple --> forEachMethod
    produceGrimp --> forEachMethod
    produceBaf --> forEachMethod
    
    forEachMethod --> getBody["Get/Create Body"]
    getBody --> applyJB["Apply jb pack"]
    applyJB -->|"if shimple"| applyShimple["Convert to Shimple<br/>Apply shimple, stp, sop"]
    applyJB -->|"if jimple"| applyJTP["Apply jtp, jop, jap"]
    applyJB -->|"if grimp"| applyGrimp["Convert to Grimp<br/>Apply gb, gop"]
    applyJB -->|"if baf"| applyBaf["Convert to Baf<br/>Apply bb, bop"]
    
    applyShimple --> done["Method complete"]
    applyJTP --> done
    applyGrimp --> done
    applyBaf --> done
```

### 5.4 Multithreaded Execution

The PackManager uses `CountingThreadPoolExecutor` for parallel body transformation ([src/main/java/soot/PackManager.java:555-586]()):

```java
int threadNum = Options.v().num_threads();
if (threadNum < 1) {
    threadNum = Runtime.getRuntime().availableProcessors();
}
CountingThreadPoolExecutor executor = 
    new CountingThreadPoolExecutor(threadNum, threadNum, 30, 
                                  TimeUnit.SECONDS, 
                                  new LinkedBlockingQueue<Runnable>());

while (classes.hasNext()) {
    final SootClass c = classes.next();
    executor.execute(() -> runBodyPacks(c));
}

executor.awaitCompletion();
```

This enables parallel processing of different classes while maintaining thread-safe execution.

Sources: [src/main/java/soot/PackManager.java:135-850]()

## 6. Extending the Framework

The Pack Manager and Transformation Framework is designed for extensibility. Custom transformations can be added programmatically:

### 6.1 Adding a Body Transformation

```java
// Create a custom body transformer
class MyBodyTransformer extends BodyTransformer {
    @Override
    protected void internalTransform(Body body, String phaseName, 
                                    Map<String, String> options) {
        // Access method body components
        Chain<Unit> units = body.getUnits();
        Chain<Local> locals = body.getLocals();
        
        // Implement transformation logic
        for (Unit u : units) {
            // Transform each statement
        }
    }
}

// Register the transform in a body pack
Transform myTransform = new Transform("jtp.mytransform", new MyBodyTransformer());
PackManager.v().getPack("jtp").add(myTransform);
```

### 6.2 Adding a Whole-Program Transformation

```java
// Create a scene transformer for whole-program analysis
class MySceneTransformer extends SceneTransformer {
    @Override
    protected void internalTransform(String phaseName, 
                                    Map<String, String> options) {
        // Access the entire program
        Scene scene = Scene.v();
        CallGraph cg = scene.getCallGraph();
        
        // Iterate over all application classes
        for (SootClass sc : scene.getApplicationClasses()) {
            // Perform whole-program analysis
        }
    }
}

// Register in a whole-program pack
Transform myTransform = new Transform("wjtp.myanalysis", new MySceneTransformer());
PackManager.v().getPack("wjtp").add(myTransform);
```

### 6.3 Pack Extension Points

User-extensible packs include:
- `jtp`: Jimple transformation pack (runs before optimizations)
- `wjtp`: Whole-Jimple transformation pack (runs after call graph)
- `wjop`: Whole-Jimple optimization pack (runs with `-W` flag)

The `onlyStandardPacks` flag ([src/main/java/soot/PackManager.java:141]()) tracks whether custom packs have been added via `notifyAddPack()` ([src/main/java/soot/PackManager.java:158-160]()).

Sources: [src/main/java/soot/PackManager.java:162-337](), [src/main/java/soot/PackManager.java:341-347]()

## 7. Integration with Soot's IR Representations

The transformation framework is closely integrated with Soot's intermediate representations:

```mermaid
graph TD
    subgraph "PackManager"
        PM["PackManager"]
    end
    
    subgraph "Input Processing"
        JP["Java Parser"]
        JCP["Java Class Parser"]
        DCP["Dex Class Parser"]
    end
    
    subgraph "Intermediate Representations"
        JI["Jimple IR"]
        SI["Shimple IR (SSA)"]
        GI["Grimp IR"]
        BI["Baf IR"]
    end
    
    subgraph "Transformation Packs"
        JB["jb - Jimple Body Creation"]
        JTP["jtp - Jimple Transformations"]
        JOP["jop - Jimple Optimizations"]
        STP["stp - Shimple Transformations"]
        SOP["sop - Shimple Optimizations"]
        GB["gb - Grimp Body Creation"]
        GOP["gop - Grimp Optimizations"]
        BB["bb - Baf Body Creation"]
        BOP["bop - Baf Optimizations"]
    end
    
    JP -->|"produces"| JI
    JCP -->|"produces"| JI
    DCP -->|"produces"| JI
    
    PM -->|"manages"| JB
    PM -->|"manages"| JTP
    PM -->|"manages"| JOP
    PM -->|"manages"| STP
    PM -->|"manages"| SOP
    PM -->|"manages"| GB
    PM -->|"manages"| GOP
    PM -->|"manages"| BB
    PM -->|"manages"| BOP
    
    JI -->|"transformed by"| JB
    JI -->|"transformed by"| JTP
    JI -->|"transformed by"| JOP
    JI -->|"converted to"| SI
    JI -->|"converted to"| GI
    JI -->|"converted to"| BI
    
    SI -->|"transformed by"| STP
    SI -->|"transformed by"| SOP
    
    GI -->|"transformed by"| GB
    GI -->|"transformed by"| GOP
    
    BI -->|"transformed by"| BB
    BI -->|"transformed by"| BOP
```

Each IR representation has specific transformation packs:
- **Jimple**: The core IR with the most transformations (`jb`, `jtp`, `jop`, `jap`)
- **Shimple**: SSA form of Jimple, with specialized transformations (`shimple`, `stp`, `sop`)
- **Grimp**: Aggregated Jimple with transformations (`gb`, `gop`)
- **Baf**: Stack-based IR with transformations (`bb`, `bop`)

The `runBodyPacks` method handles the conversion between different representations and applies the appropriate transformations based on the desired output format.

Sources: [src/main/java/soot/PackManager.java:858-1021]() - Method showing IR-specific transformations

## 8. Phase Options and Configuration

Transformations and packs can be configured through phase options, managed by the `PhaseOptions` class:

### Phase Option System

```mermaid
graph TD
    CLI["Command Line: -p phase opt:val"] --> Options["Options.parse()"]
    XML["soot_options.xml"] --> XSLT["XSLT Generation"]
    XSLT --> OptionsClass["Options.java"]
    
    Options --> PhaseOptions["PhaseOptions.v()"]
    OptionsClass --> PhaseOptions
    
    PhaseOptions --> PackManager["PackManager"]
    PhaseOptions --> Pack["Pack.apply()"]
    PhaseOptions --> Transform["Transform.internalTransform()"]
    
    Pack -.->|"implements"| HPO["HasPhaseOptions"]
    Transform -.->|"implements"| HPO
    
    HPO --> getDeclared["getDeclaredOptions()"]
    HPO --> getDefault["getDefaultOptions()"]
```

### Setting Phase Options

Phase options are specified using the `-p` flag:

```bash
# Enable a phase
soot -p jb enabled:true MyClass

# Set multiple options for a phase
soot -p jop.cse enabled:true,naive-side-effect:false MyClass

# Configure call graph construction
soot -p cg.spark enabled:true,verbose:true,on-fly-cg:true MyClass
```

### Programmatic Configuration

```java
// Set options programmatically
Map<String, String> opts = new HashMap<>();
opts.put("enabled", "true");
opts.put("naive-side-effect", "false");
PhaseOptions.v().setPhaseOption("jop.cse", opts);

// Or directly
PhaseOptions.v().setPhaseOption("jop.cse", "enabled:true");
```

### Available Options

Each pack and transform defines its available options through the `HasPhaseOptions` interface. Common options include:
- `enabled`: Boolean to enable/disable the phase
- `verbose`: Enable verbose output
- Transform-specific options (e.g., `naive-side-effect` for CSE, `on-fly-cg` for Spark)

The complete list is defined in [src/main/xml/options/soot_options.xml]() and documented in [doc/soot_options.htm]().

Sources: [src/main/java/soot/PackManager.java:145-147](), [src/main/xml/options/soot_options.xml:119-220](), [doc/soot_options.htm:28-288]()

## Conclusion

The Pack Manager and Transformation Framework forms the backbone of Soot's analysis and transformation capabilities. It provides a structured approach to applying multiple analyses and transformations on various intermediate representations. By organizing transformations into packs and phases, it enables a modular and configurable approach to program analysis and transformation.

For more information on specific types of analyses, refer to:
- [Call Graph Construction](#4.1)
- [Points-to Analysis](#4.2)
- [Exception Analysis](#4.3)

---

# Page: Analysis Infrastructure

# Analysis Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/DecimalConstant.java](src/main/java/soot/DecimalConstant.java)
- [src/main/java/soot/FastHierarchy.java](src/main/java/soot/FastHierarchy.java)
- [src/main/java/soot/MethodToContexts.java](src/main/java/soot/MethodToContexts.java)
- [src/main/java/soot/SootMethodInterface.java](src/main/java/soot/SootMethodInterface.java)
- [src/main/java/soot/SootMethodRef.java](src/main/java/soot/SootMethodRef.java)
- [src/main/java/soot/SootMethodRefImpl.java](src/main/java/soot/SootMethodRefImpl.java)
- [src/main/java/soot/dexpler/tags/DexplerTag.java](src/main/java/soot/dexpler/tags/DexplerTag.java)
- [src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java](src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java)
- [src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java](src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java)
- [src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java](src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java)
- [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java)
- [src/main/java/soot/jimple/spark/internal/TypeManager.java](src/main/java/soot/jimple/spark/internal/TypeManager.java)
- [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java](src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java](src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java)
- [src/main/java/soot/jimple/spark/pag/PAG.java](src/main/java/soot/jimple/spark/pag/PAG.java)
- [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java)
- [src/main/java/soot/jimple/spark/sets/P2SetFactory.java](src/main/java/soot/jimple/spark/sets/P2SetFactory.java)
- [src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java](src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java)
- [src/main/java/soot/jimple/spark/solver/PropAlias.java](src/main/java/soot/jimple/spark/solver/PropAlias.java)
- [src/main/java/soot/jimple/spark/solver/PropCycle.java](src/main/java/soot/jimple/spark/solver/PropCycle.java)
- [src/main/java/soot/jimple/spark/solver/PropIter.java](src/main/java/soot/jimple/spark/solver/PropIter.java)
- [src/main/java/soot/jimple/spark/solver/PropMerge.java](src/main/java/soot/jimple/spark/solver/PropMerge.java)
- [src/main/java/soot/jimple/spark/solver/PropWorklist.java](src/main/java/soot/jimple/spark/solver/PropWorklist.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java](src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java](src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java](src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Edge.java](src/main/java/soot/jimple/toolkits/callgraph/Edge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Filter.java](src/main/java/soot/jimple/toolkits/callgraph/Filter.java)
- [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java](src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java)
- [src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java)
- [src/main/java/soot/tagkit/DecimalConstantValueTag.java](src/main/java/soot/tagkit/DecimalConstantValueTag.java)
- [src/main/java/soot/tagkit/ExpectedTypeTag.java](src/main/java/soot/tagkit/ExpectedTypeTag.java)
- [src/main/java/soot/util/queue/ChunkedQueue.java](src/main/java/soot/util/queue/ChunkedQueue.java)
- [src/main/java/soot/util/queue/QueueReader.java](src/main/java/soot/util/queue/QueueReader.java)
- [src/main/resources/virtualedges.xml](src/main/resources/virtualedges.xml)
- [src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java](src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java)
- [src/systemTest/targets/android/os/AsyncTask.java](src/systemTest/targets/android/os/AsyncTask.java)
- [src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java](src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java)
- [src/test/java/soot/util/queue/ChunkedQueueTest.java](src/test/java/soot/util/queue/ChunkedQueueTest.java)

</details>



This page provides an overview of Soot's analysis frameworks that enable various program analyses built on top of Soot's core systems. While Soot's intermediate representations provide a foundation for code manipulation and analysis, the analysis frameworks provide specialized capabilities for understanding program behavior, call relationships, and data flow.

For information about Soot's intermediate representations, see [Intermediate Representations](#1.2).
For the pack manager and transformation framework that execute analyses, see [Pack Manager and Transformation Framework](#3.2).

## Analysis Framework Architecture

Soot provides several key analysis frameworks that work together to enable sophisticated program analysis:

```mermaid
flowchart TB
    subgraph "Analysis Frameworks"
        classHierarchy["Class Hierarchy Analysis"]
        callgraph["Call Graph Analysis"]
        pointsToAnalysis["Points-to Analysis"]
        
        classHierarchy --> callgraph
        pointsToAnalysis --> callgraph
        classHierarchy --> pointsToAnalysis
    end
    
    subgraph "Core Data Structures"
        scene["Scene"]
        jimple["Jimple IR"]
    end
    
    scene --> classHierarchy
    jimple --> pointsToAnalysis
    
    subgraph "Client Analyses"
        exceptionAnalysis["Exception Analysis"]
        dataflowAnalysis["Dataflow Analysis"]
        securityAnalysis["Security Analysis"]
    end
    
    callgraph --> exceptionAnalysis
    callgraph --> dataflowAnalysis
    callgraph --> securityAnalysis
    pointsToAnalysis --> dataflowAnalysis
```

Sources: [src/main/java/soot/FastHierarchy.java](), [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](). [src/main/java/soot/jimple/spark/pag/PAG.java]()

## Class Hierarchy Analysis

The class hierarchy analysis provides information about inheritance relationships between classes and interfaces. This is fundamental to many other analyses, including call graph construction and virtual method resolution.

### FastHierarchy

The `FastHierarchy` class is the primary implementation that maintains information about class-subclass and interface-implementation relationships. It builds an efficient representation of the inheritance hierarchy and provides methods to query relationships between types.

Key capabilities include:
- Determining if one type is a subtype of another
- Resolving method dispatch (virtual, interface, special)
- Identifying all implementers of an interface
- Handling array type relationships

```mermaid
classDiagram
    class FastHierarchy {
        -Map classToSubclasses
        -Map interfaceToSubinterfaces
        -Map interfaceToImplementers
        -Map classToInterval
        +boolean isSubclass(SootClass child, SootClass parent)
        +Set~SootClass~ getAllImplementersOfInterface(SootClass parent)
        +boolean canStoreType(Type child, Type parent)
        +SootMethod resolveMethod(SootClass baseType, SootMethodRef m, boolean allowAbstract)
    }
    
    class Scene {
        +FastHierarchy getFastHierarchy()
    }
    
    Scene --> FastHierarchy : provides
```

Sources: [src/main/java/soot/FastHierarchy.java:57-955]()

### Type Relationships

The `FastHierarchy` class implements an interval-based approach to efficiently check subtype relationships for classes. Each class is assigned an interval (lower and upper bounds) in a way that enables constant-time subtype checking. For interfaces, a different approach is used since Java supports multiple interface inheritance.

Key methods for checking type relationships:
- `isSubclass(SootClass child, SootClass parent)`: Checks class/subclass relationships
- `canStoreType(Type child, Type parent)`: More general method that handles all type relationships
- `getAllSubinterfaces(SootClass parent)`: Gets all subinterfaces of an interface
- `getAllImplementersOfInterface(SootClass parent)`: Gets all classes implementing an interface

Sources: [src/main/java/soot/FastHierarchy.java:112-133](), [src/main/java/soot/FastHierarchy.java:215-430]()

## Call Graph Analysis

Call graph analysis constructs a representation of all possible calling relationships between methods in a program. This is essential for inter-procedural analyses.

### Call Graph Construction

Soot builds call graphs primarily through the `OnFlyCallGraphBuilder` class, which constructs call graphs "on the fly" by working together with points-to analysis. This approach leads to more precise call graphs than purely signature-based approaches.

Key call graph types that can be constructed:
- Class Hierarchy Analysis (CHA) based graphs
- Rapid Type Analysis (RTA) based graphs
- Points-to analysis based graphs (most precise)

```mermaid
classDiagram
    class CallGraph {
        +Edge findEdge(MethodOrMethodContext src, Unit srcUnit, SootMethod tgt)
        +Iterator~Edge~ edgesOutOf(MethodOrMethodContext m)
        +Iterator~Edge~ edgesInto(SootMethod m)
    }
    
    class OnFlyCallGraphBuilder {
        -CallGraph cicg
        -ReachableMethods rm
        -VirtualEdgesSummaries virtualEdgeSummaries
        +void processReachables()
        +void addBaseType(Local base, Type ty)
        +void addType(Local receiver, Type type)
    }
    
    class Edge {
        -Kind kind
        -SootMethod tgt
        -MethodOrMethodContext src
        -Unit srcUnit
    }
    
    OnFlyCallGraphBuilder --> CallGraph : builds
    CallGraph --> Edge : contains
```

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:123-295]()

### Virtual Method Resolution

Virtual method resolution is a critical part of call graph construction, determining which method implementations might be invoked at virtual call sites.

The resolution process involves:
1. Determining the possible runtime types of the receiver object
2. Finding the appropriate method implementation for each possible type
3. Creating edges to these target methods in the call graph

Soot implements this through:
- `VirtualCalls` class for resolving virtual, interface, and special invokes
- `FastHierarchy` methods for method resolution
- Specializations for Java-specific features like reflection

Source: [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:58-176](), [src/main/java/soot/FastHierarchy.java:650-710]()

### Virtual Edge Summaries

The `VirtualEdgesSummaries` class models library callbacks and other implicit edges in the call graph. This is particularly important for frameworks like Java's Thread API, ExecutorService, and Android components.

```mermaid
classDiagram
    class VirtualEdgesSummaries {
        -Map instanceinvokeEdges
        -Map staticinvokeEdges
        +void loadSummaries(InputStream in)
        +VirtualEdge getVirtualEdgesMatchingSubSig(MethodSubSignature subsig)
    }
    
    class VirtualEdge {
        -Kind edgeType
        -VirtualEdgeSource source
        -Set~VirtualEdgeTarget~ targets
    }
    
    class VirtualEdgeSource {
    }
    
    class InstanceinvokeSource {
        -MethodSubSignature subSignature
        -RefType declaringType
    }
    
    class StaticinvokeSource {
        -String signature
    }
    
    VirtualEdgeSource <|-- InstanceinvokeSource
    VirtualEdgeSource <|-- StaticinvokeSource
    VirtualEdgesSummaries --> VirtualEdge : contains
    VirtualEdge --> VirtualEdgeSource : has
```

The XML-based virtual edge definitions in `virtualedges.xml` specify various implicit callback relationships, such as:
- Thread.start() → Thread.run()
- Executor.execute(Runnable) → Runnable.run()
- Android handlers and callbacks

Sources: [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java:75-155](), [src/main/resources/virtualedges.xml:1-40]()

## Points-to Analysis

Points-to analysis determines what heap objects each variable might point to during execution. Soot provides several implementations with different precision and performance tradeoffs.

### Points-to Analysis Graph (PAG)

The Points-to Analysis Graph (PAG) models the relationships between variables and heap allocations. It represents different types of statements that affect points-to relationships:

- Allocation (new) statements
- Assignment statements
- Field load/store statements
- Method calls and returns

```mermaid
classDiagram
    class PAG {
        -P2SetFactory setFactory
        -TypeManager typeManager
        -Map simple
        -Map alloc
        -Map load
        -Map store
        +PointsToSet reachingObjects(Local l)
        +PointsToSet reachingObjects(PointsToSet s, SootField f)
    }
    
    class Node {
        +PointsToSetInternal getP2Set()
        +Node getReplacement()
    }
    
    class VarNode {
        -Local local
    }
    
    class AllocNode {
        -Object newExpr
    }
    
    class FieldRefNode {
        -VarNode base
        -SparkField field
    }
    
    Node <|-- VarNode
    Node <|-- AllocNode
    Node <|-- FieldRefNode
    PAG --> Node : contains
```

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:110-203]()

### Points-to Set Representations

Soot provides several implementations of points-to sets with different performance characteristics:

| Implementation | Description | Best for |
|----------------|-------------|----------|
| `HashPointsToSet` | Uses a hash set to store points-to facts | Small to medium sets |
| `BitPointsToSet` | Uses bit vectors to represent points-to facts | Large sets with dense numbering |
| `HybridPointsToSet` | Switches between array and bit vector representations | General use |
| `DoublePointsToSet` | Uses two different set implementations | Specialized algorithms |

Soot's configurable approach allows choosing the most efficient representation for a particular analysis.

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:132-202](), [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java:38-58]()

### On-the-fly Call Graph and Points-to Analysis

Soot's `OnFlyCallGraphBuilder` integrates call graph construction with points-to analysis, improving precision by resolving virtual calls based on the current state of the points-to analysis.

The process works as follows:
1. Start with entry points and initial reachable methods
2. Analyze each method to find new call edges
3. Update points-to sets based on assignments and allocations
4. Discover new call targets based on updated points-to information
5. Iterate until fixpoint

This approach provides much more precise call graphs than class hierarchy analysis alone.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:275-297](), [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:581-605]()

## Exception Analysis

Exception analysis in Soot determines the possible exceptions that can be thrown at each program point and how they propagate through the program. This is essential for building accurate exceptional control flow.

### Exception Hierarchy

The exception analysis relies on the class hierarchy to determine exception relationships. Soot's `FastHierarchy` provides methods for checking subtype relationships between exception types.

Key methods include:
- `isSubclass(SootClass child, SootClass parent)`: Used to check if one exception is a subtype of another
- `canStoreType(Type child, Type parent)`: Used for more general type compatibility checks

Sources: [src/main/java/soot/FastHierarchy.java:215-247]()

### Exception Analysis Clients

Several analyses in Soot use exception information:
- Constructing accurate control flow graphs with exceptional edges
- Determining unreachable code due to guaranteed exceptions
- Optimizing try-catch blocks by removing unreachable handlers
- Inter-procedural analyses that account for exceptional control flow

## Analysis Integration

Soot's analysis frameworks are designed to work together and can be used by client analyses to answer various questions about program behavior.

```mermaid
graph TB
    subgraph "Foundational Analyses"
        classHierarchy["Class Hierarchy Analysis\n(FastHierarchy)"]
        pointsTo["Points-to Analysis\n(PAG)"]
        callGraph["Call Graph Analysis\n(OnFlyCallGraphBuilder)"]
    end
    
    subgraph "Clients"
        dataflow["Dataflow Analysis"]
        security["Security Analysis"]
        optimization["Optimization"]
        verification["Verification"]
    end
    
    classHierarchy --> pointsTo
    classHierarchy --> callGraph
    pointsTo --> callGraph
    
    callGraph --> dataflow
    callGraph --> security
    callGraph --> optimization
    callGraph --> verification
    
    pointsTo --> dataflow
    pointsTo --> security
    pointsTo --> optimization
    pointsTo --> verification
    
    classHierarchy --> verification
```

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:219-243](), [src/main/java/soot/jimple/spark/pag/PAG.java:207-237](), [src/main/java/soot/FastHierarchy.java:57-82]()

## Example: Analysis Query APIs

Soot provides APIs to query the results of various analyses:

```java
// Class hierarchy queries
FastHierarchy hierarchy = Scene.v().getOrMakeFastHierarchy();
boolean isSubclass = hierarchy.canStoreType(childType, parentType);

// Call graph queries
CallGraph callGraph = Scene.v().getCallGraph();
Iterator<Edge> outEdges = callGraph.edgesOutOf(method);

// Points-to queries
PointsToAnalysis pta = Scene.v().getPointsToAnalysis();
PointsToSet pts = pta.reachingObjects(local);
```

This unified API design allows client analyses to easily leverage the results of Soot's core analysis frameworks.

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java:206-253](), [src/main/java/soot/FastHierarchy.java:280-388]()

---

# Page: Call Graph Construction

# Call Graph Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/DecimalConstant.java](src/main/java/soot/DecimalConstant.java)
- [src/main/java/soot/FastHierarchy.java](src/main/java/soot/FastHierarchy.java)
- [src/main/java/soot/MethodToContexts.java](src/main/java/soot/MethodToContexts.java)
- [src/main/java/soot/SootMethodInterface.java](src/main/java/soot/SootMethodInterface.java)
- [src/main/java/soot/SootMethodRef.java](src/main/java/soot/SootMethodRef.java)
- [src/main/java/soot/SootMethodRefImpl.java](src/main/java/soot/SootMethodRefImpl.java)
- [src/main/java/soot/dexpler/tags/DexplerTag.java](src/main/java/soot/dexpler/tags/DexplerTag.java)
- [src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java](src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java)
- [src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java](src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java)
- [src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java](src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java)
- [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java)
- [src/main/java/soot/jimple/spark/internal/TypeManager.java](src/main/java/soot/jimple/spark/internal/TypeManager.java)
- [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java](src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java](src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java)
- [src/main/java/soot/jimple/spark/pag/PAG.java](src/main/java/soot/jimple/spark/pag/PAG.java)
- [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java)
- [src/main/java/soot/jimple/spark/sets/P2SetFactory.java](src/main/java/soot/jimple/spark/sets/P2SetFactory.java)
- [src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java](src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java)
- [src/main/java/soot/jimple/spark/solver/PropAlias.java](src/main/java/soot/jimple/spark/solver/PropAlias.java)
- [src/main/java/soot/jimple/spark/solver/PropCycle.java](src/main/java/soot/jimple/spark/solver/PropCycle.java)
- [src/main/java/soot/jimple/spark/solver/PropIter.java](src/main/java/soot/jimple/spark/solver/PropIter.java)
- [src/main/java/soot/jimple/spark/solver/PropMerge.java](src/main/java/soot/jimple/spark/solver/PropMerge.java)
- [src/main/java/soot/jimple/spark/solver/PropWorklist.java](src/main/java/soot/jimple/spark/solver/PropWorklist.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java](src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java](src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java](src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Edge.java](src/main/java/soot/jimple/toolkits/callgraph/Edge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Filter.java](src/main/java/soot/jimple/toolkits/callgraph/Filter.java)
- [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java](src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java)
- [src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java)
- [src/main/java/soot/tagkit/DecimalConstantValueTag.java](src/main/java/soot/tagkit/DecimalConstantValueTag.java)
- [src/main/java/soot/tagkit/ExpectedTypeTag.java](src/main/java/soot/tagkit/ExpectedTypeTag.java)
- [src/main/java/soot/util/queue/ChunkedQueue.java](src/main/java/soot/util/queue/ChunkedQueue.java)
- [src/main/java/soot/util/queue/QueueReader.java](src/main/java/soot/util/queue/QueueReader.java)
- [src/main/resources/virtualedges.xml](src/main/resources/virtualedges.xml)
- [src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java](src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java)
- [src/systemTest/targets/android/os/AsyncTask.java](src/systemTest/targets/android/os/AsyncTask.java)
- [src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java](src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java)
- [src/test/java/soot/util/queue/ChunkedQueueTest.java](src/test/java/soot/util/queue/ChunkedQueueTest.java)

</details>



This document explains how Soot constructs call graphs, which are essential for many program analyses, including inter-procedural data flow analysis, reachability analysis, and code optimization. A call graph is a directed graph where nodes represent methods and edges represent method invocations.

For information about points-to analysis, which is closely integrated with call graph construction, see [Points-to Analysis](#4.2).

## Overview

Call graph construction in Soot is primarily handled by the `OnFlyCallGraphBuilder` class, which builds the call graph on-the-fly as it analyzes the program. The call graph represents all possible method invocations in the analyzed program, including:

- Static method calls (direct)
- Virtual method calls (resolved based on receiver type)
- Interface method calls
- Special invocations (e.g., constructors)
- Callback relationships (e.g., Thread.start() → Thread.run())
- Reflective method calls

The precision of the call graph depends on the analysis options chosen, particularly whether points-to analysis is enabled.

```mermaid
graph TD
    subgraph "Call Graph Construction Components"
        cg["CallGraph"] <-- "Adds edges" --> ofcg["OnFlyCallGraphBuilder"]
        ofcg <-- "Uses" --> pag["Points-to Analysis Graph (PAG)"]
        ofcg --> edge["Edge (source → target)"]
        ofcg <-- "Uses" --> virt["VirtualEdgesSummaries"]
        virt <-- "Loads" --> xml["virtualedges.xml"]
        rm["ReachableMethods"] <-- "Tracks" --> ofcg
    end
    
    subgraph "Call Resolution"
        staticCall["Static Calls"] --> directResolve["Direct Resolution"] 
        virtCall["Virtual Calls"] --> typeBasedResolve["Type-based Resolution"]
        typeBasedResolve <-- "Uses" --> pag
        reflectCall["Reflective Calls"] --> reflectionModel["Reflection Model"]
    end
```

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:123-143](), [src/main/java/soot/jimple/spark/pag/PAG.java:110-120]()

## Key Components

### CallGraph

The `CallGraph` class represents the actual graph structure that stores edges between methods. Each edge in the call graph is represented by an `Edge` object that contains:

- Source method (caller)
- Source statement (call site)
- Target method (callee)
- Edge kind (e.g., VIRTUAL, STATIC, THREAD)

### OnFlyCallGraphBuilder

The `OnFlyCallGraphBuilder` is the main class responsible for constructing the call graph. It works by:

1. Starting with entry points (e.g., main method)
2. Analyzing reachable methods to find method calls
3. Resolving targets of these calls
4. Adding corresponding edges to the call graph
5. Iteratively processing newly discovered methods

### VirtualEdgesSummaries

The `VirtualEdgesSummaries` class manages special calling relationships such as callbacks in libraries. It loads definitions from the `virtualedges.xml` file, which specifies relationships like:

- Thread.start() → Thread.run()
- Executor.execute(runnable) → runnable.run()
- AsyncTask.execute() → AsyncTask lifecycle methods

### Integration with Points-to Analysis

The call graph construction is tightly integrated with points-to analysis through the `PAG` (Points-to Assignment Graph) class. This integration is crucial for resolving virtual method calls accurately.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:164-195](). [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java:75-108]()

## Call Graph Construction Process

The call graph construction process follows these steps:

```mermaid
graph TD
    entry["Entry Points"] --> worklist["Worklist of Methods"]
    worklist --> processMethod["Process Method"]
    processMethod --> findCalls["Find Method Calls"]
    findCalls --> resolveCall["Resolve Call Target"]
    
    resolveCall --> isStatic{"Static Call?"}
    isStatic -- "Yes" --> directTarget["Get Direct Target"]
    isStatic -- "No" --> isVirtual{"Virtual Call?"}
    
    isVirtual -- "Yes" --> getReceiver["Get Receiver Variable"]
    getReceiver --> pointsTo["Query Points-to Set"]
    pointsTo --> receiverTypes["Possible Receiver Types"]
    receiverTypes --> dispatchVirtual["Dispatch to Matching Methods"]
    
    isVirtual -- "No" --> isSpecial{"Special Call?"}
    isSpecial -- "Yes" --> resolveSpecial["Resolve Based on Class Hierarchy"]
    
    directTarget --> addEdge["Add Edge to Call Graph"]
    dispatchVirtual --> addEdge
    resolveSpecial --> addEdge
    
    addEdge --> newMethod{"New Reachable Method?"}
    newMethod -- "Yes" --> addToWorklist["Add to Worklist"]
    addToWorklist --> worklist
    newMethod -- "No" --> processMethod
```

### Processing Reachable Methods

The core of the call graph construction is in the `processReachables` method of `OnFlyCallGraphBuilder`, which iteratively processes methods from a worklist:

```java
public void processReachables() {
    while (true) {
        if (!worklist.hasNext()) {
            rm.update();
            if (!worklist.hasNext()) {
                break;
            }
        }
        MethodOrMethodContext momc = worklist.next();
        // Process the method...
        if (analyzedMethods.add(m)) {
            processNewMethod(m);
        }
        processNewMethodContext(momc);
    }
}
```

For each method, it analyzes the statements to find method calls and resolves their targets.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:274-296](). [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:794-861]()

## Virtual Call Resolution

The most complex part of call graph construction is resolving virtual method calls. Since the actual target of a virtual call depends on the runtime type of the receiver object, Soot uses points-to analysis to determine possible receiver types.

### Resolution Process

1. For each virtual call site, the receiver variable is identified
2. The points-to analysis determines possible types for the receiver
3. For each possible type, the target method is resolved using the method signature
4. Edges are added to all possible target methods

This is implemented in the `addType` method of `OnFlyCallGraphBuilder`:

```java
public void addType(Local receiver, Context srcContext, Type type, Context typeContext) {
    final List<VirtualCallSite> rcvrToCallSites = receiverToSites.get(receiver);
    if (rcvrToCallSites != null) {
        // For each call site using this receiver
        for (final VirtualCallSite site : rcvrToCallSites) {
            // Resolve the target based on the type
            // And add edges to the call graph
            // ...
        }
    }
}
```

### Class Hierarchy Analysis

When full points-to analysis is disabled, Soot falls back to Class Hierarchy Analysis (CHA), which is less precise but faster. CHA assumes that a virtual call can target any compatible method in any subclass of the declared type of the receiver.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:581-642](). [src/main/java/soot/jimple/toolkits/callgraph/VirtualCallSite.java:36-76]()

## Virtual Edge Summaries

Virtual edge summaries handle special cases where method calls are not directly visible in the code, such as callbacks and framework-specific patterns.

```mermaid
graph TD
    subgraph "Virtual Edge Summaries System"
        xml["virtualedges.xml"] --> parser["XML Parser"]
        parser --> ves["VirtualEdgesSummaries"]
        ves --> edgeTypes["Edge Types"]
        edgeTypes --> thread["THREAD"]
        edgeTypes --> executor["EXECUTOR"]
        edgeTypes --> asyncTask["ASYNCTASK"]
        edgeTypes --> handler["HANDLER"]
        edgeTypes --> privileged["PRIVILEGED"]
        
        ves --> targets["Target Types"]
        targets --> direct["Direct Target"]
        targets --> indirect["Indirect Target"]
        targets --> deferred["Deferred Target"]
    end
    
    ofcg["OnFlyCallGraphBuilder"] --> findEdge["Find Matching Edge"]
    findEdge --> ves
    ves --> addEdge["Add Edge to Call Graph"]
    addEdge --> ofcg
```

### Virtual Edge Definition

Virtual edges are defined in the `virtualedges.xml` file. Here's an example for `Thread.start()`:

```xml
<edge type="THREAD">
    <source declaringclass="java.lang.Thread" invoketype="instance"
        subsignature="void start()" />
    <targets>
        <direct subsignature="void run()" target-position="base" />
        <indirect
            subsignature="void &lt;init&gt;(java.lang.Runnable)"
            target-position="base">
            <direct subsignature="void run()" target-position="argument"
                index="0" />
        </indirect>
    </targets>
</edge>
```

This definition specifies that when `Thread.start()` is called:
1. There should be an edge to the `run()` method of the Thread object
2. If the Thread was constructed with a Runnable, there should also be an edge to the `run()` method of that Runnable

### Target Types

Virtual edge summaries support three types of targets:

1. **Direct Target**: Immediately resolved to a method
2. **Indirect Target**: Involves a chain of method calls
3. **Deferred Target**: For cases where a callback is registered but invoked later

Sources: [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java:75-108](). [src/main/resources/virtualedges.xml:1-40]()

## Handling Special Cases

### Reflection

Soot offers three reflection handling models:

1. **Default**: Basic handling with limited precision
2. **Type-based**: Uses points-to analysis for more precise resolution of reflective calls
3. **Trace-based**: Uses runtime traces to precisely resolve reflective calls

The model is selected via the `reflection_log` and `types_for_invoke` options.

### Android Components

Soot includes special handling for Android components:

- **AsyncTask**: When `execute()` is called, edges to the lifecycle methods (`doInBackground()`, `onPreExecute()`, etc.) are added
- **Thread**: Edges from `start()` to `run()`
- **Executor**: Edges from `execute(runnable)` to `runnable.run()`
- **Handler**: Various Android Handler mechanisms

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:232-244](). [src/main/resources/virtualedges.xml:192-208](), [src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java:40-76]()

## Configuration Options

Soot's call graph construction can be configured through various options:

| Option | Description |
|--------|-------------|
| `cg.spark` | Enables SPARK points-to analysis for more precise call graphs |
| `cg.cha` | Uses Class Hierarchy Analysis (less precise but faster) |
| `cg.library` | Controls whether library methods are included |
| `cg.reflection_log` | Specifies a reflection log for precise reflection handling |
| `cg.types_for_invoke` | Enables type-based resolution for reflective calls |
| `cg.safe-forname` | Handles Class.forName() conservatively |
| `cg.jdkver` | Specifies JDK version for library modeling |

These options affect the precision and performance of the call graph construction.

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java:189-238]()

## Common Usage Patterns

### Building a Call Graph

```java
// Configure call graph options
Options.v().set_whole_program(true);
Options.v().setPhaseOption("cg.spark", "on");

// Load classes and build the call graph
Scene.v().loadNecessaryClasses();
PackManager.v().runPacks();

// Access the call graph
CallGraph cg = Scene.v().getCallGraph();
```

### Querying the Call Graph

```java
// Get callees of a method
SootMethod method = Scene.v().getMainMethod();
Iterator<Edge> outEdges = cg.edgesOutOf(method);
while (outEdges.hasNext()) {
    Edge edge = outEdges.next();
    System.out.println("Call to: " + edge.tgt());
}

// Get callers of a method
SootMethod target = Scene.v().getSootClass("MyClass").getMethod("void foo()");
Iterator<Edge> inEdges = cg.edgesInto(target);
while (inEdges.hasNext()) {
    Edge edge = inEdges.next();
    System.out.println("Called by: " + edge.src());
}
```

## Summary

Call graph construction in Soot is a powerful and flexible system that handles various types of method calls, including virtual calls, reflection, and callbacks. It integrates with points-to analysis for precise resolution of virtual calls and provides mechanisms like virtual edge summaries for handling special cases.

The key components are:
- **OnFlyCallGraphBuilder**: Manages the construction process
- **CallGraph**: Stores the resulting edges
- **VirtualEdgesSummaries**: Handles special cases like callbacks
- **PAG**: Provides type information for virtual call resolution

Sources: [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](), [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java](), [src/main/resources/virtualedges.xml]()

---

# Page: Points-to Analysis

# Points-to Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/DecimalConstant.java](src/main/java/soot/DecimalConstant.java)
- [src/main/java/soot/FastHierarchy.java](src/main/java/soot/FastHierarchy.java)
- [src/main/java/soot/MethodToContexts.java](src/main/java/soot/MethodToContexts.java)
- [src/main/java/soot/SootMethodInterface.java](src/main/java/soot/SootMethodInterface.java)
- [src/main/java/soot/SootMethodRef.java](src/main/java/soot/SootMethodRef.java)
- [src/main/java/soot/SootMethodRefImpl.java](src/main/java/soot/SootMethodRefImpl.java)
- [src/main/java/soot/dexpler/tags/DexplerTag.java](src/main/java/soot/dexpler/tags/DexplerTag.java)
- [src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java](src/main/java/soot/dotnet/members/ByReferenceWrapperGenerator.java)
- [src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java](src/main/java/soot/jimple/spark/builder/ContextInsensitiveBuilder.java)
- [src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java](src/main/java/soot/jimple/spark/builder/MethodNodeFactory.java)
- [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java)
- [src/main/java/soot/jimple/spark/internal/TypeManager.java](src/main/java/soot/jimple/spark/internal/TypeManager.java)
- [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java](src/main/java/soot/jimple/spark/ondemand/pautil/AllocationSiteHandler.java)
- [src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java](src/main/java/soot/jimple/spark/ondemand/pautil/SootUtil.java)
- [src/main/java/soot/jimple/spark/pag/PAG.java](src/main/java/soot/jimple/spark/pag/PAG.java)
- [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java)
- [src/main/java/soot/jimple/spark/sets/P2SetFactory.java](src/main/java/soot/jimple/spark/sets/P2SetFactory.java)
- [src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java](src/main/java/soot/jimple/spark/solver/OnFlyCallGraph.java)
- [src/main/java/soot/jimple/spark/solver/PropAlias.java](src/main/java/soot/jimple/spark/solver/PropAlias.java)
- [src/main/java/soot/jimple/spark/solver/PropCycle.java](src/main/java/soot/jimple/spark/solver/PropCycle.java)
- [src/main/java/soot/jimple/spark/solver/PropIter.java](src/main/java/soot/jimple/spark/solver/PropIter.java)
- [src/main/java/soot/jimple/spark/solver/PropMerge.java](src/main/java/soot/jimple/spark/solver/PropMerge.java)
- [src/main/java/soot/jimple/spark/solver/PropWorklist.java](src/main/java/soot/jimple/spark/solver/PropWorklist.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java](src/main/java/soot/jimple/toolkits/callgraph/CHATransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/CallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java](src/main/java/soot/jimple/toolkits/callgraph/ClinitElimTransformer.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java](src/main/java/soot/jimple/toolkits/callgraph/ContextInsensitiveContextManager.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java](src/main/java/soot/jimple/toolkits/callgraph/ContextSensitiveEdge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Edge.java](src/main/java/soot/jimple/toolkits/callgraph/Edge.java)
- [src/main/java/soot/jimple/toolkits/callgraph/Filter.java](src/main/java/soot/jimple/toolkits/callgraph/Filter.java)
- [src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java](src/main/java/soot/jimple/toolkits/callgraph/OnFlyCallGraphBuilder.java)
- [src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java](src/main/java/soot/jimple/toolkits/callgraph/ReachableMethods.java)
- [src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java](src/main/java/soot/jimple/toolkits/callgraph/SlowCallGraph.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java)
- [src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java](src/main/java/soot/jimple/toolkits/callgraph/VirtualEdgesSummaries.java)
- [src/main/java/soot/tagkit/DecimalConstantValueTag.java](src/main/java/soot/tagkit/DecimalConstantValueTag.java)
- [src/main/java/soot/tagkit/ExpectedTypeTag.java](src/main/java/soot/tagkit/ExpectedTypeTag.java)
- [src/main/java/soot/util/queue/ChunkedQueue.java](src/main/java/soot/util/queue/ChunkedQueue.java)
- [src/main/java/soot/util/queue/QueueReader.java](src/main/java/soot/util/queue/QueueReader.java)
- [src/main/resources/virtualedges.xml](src/main/resources/virtualedges.xml)
- [src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java](src/systemTest/java/soot/jimple/toolkit/callgraph/AndroidCallGraphVirtualEdgesTest.java)
- [src/systemTest/targets/android/os/AsyncTask.java](src/systemTest/targets/android/os/AsyncTask.java)
- [src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java](src/systemTest/targets/soot/jimple/toolkit/callgraph/AsyncTaskTestMainSample.java)
- [src/test/java/soot/util/queue/ChunkedQueueTest.java](src/test/java/soot/util/queue/ChunkedQueueTest.java)

</details>



Points-to analysis is a static analysis technique in Soot that determines which objects a reference variable (pointer) may point to during program execution. This information is fundamental for various other analyses like call graph construction, alias analysis, and escape analysis. This page documents Soot's points-to analysis subsystem, its implementations, and integration with the rest of the framework.

For call graph construction that leverages points-to analysis, see [Call Graph Construction](#4.1).

## 1. Overview of Points-to Analysis in Soot

Points-to analysis in Soot determines the set of possible objects (allocation sites) that a reference variable might point to at runtime. Soot offers several points-to analysis implementations with different precision-performance tradeoffs:

1. **Spark (Soot Pointer Analysis Research Kit)** - The primary points-to analysis framework, offering various configuration options
2. **Geometric Points-to Analysis** - A more precise analysis using geometric encoding of contexts
3. **Demand-driven Context-sensitive Analysis** - Computes points-to information only as needed

All these implementations build upon Soot's common infrastructure, including class hierarchy information, method and field references, and points-to set representations.

```mermaid
graph TD
    subgraph "Points-to Analysis Components"
        pag["PAG (Points-to Analysis Graph)"]
        typeManager["TypeManager"]
        pointsToSet["Points-to Sets"]
        
        spark["Spark Analysis"]
        geom["Geometric Analysis"]
        demand["Demand-driven Analysis"]
        
        pag --> pointsToSet
        pag --> typeManager
        
        spark --> pag
        geom --> pag
        demand --> pag
    end
    
    subgraph "Clients & Integration"
        callGraph["Call Graph Analysis"]
        hierarchy["Class Hierarchy (FastHierarchy)"]
        virtualCalls["Virtual Call Resolution"]
        
        hierarchy --> typeManager
        pointsToSet --> virtualCalls
        virtualCalls --> callGraph
    end
```

Sources: [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](), [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java](), [src/main/java/soot/FastHierarchy.java](), [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java]()

## 2. Core Data Structures

Points-to analysis in Soot is built on several key data structures that represent the points-to relationships and sets of objects.

### 2.1 Points-to Sets

Points-to sets represent collections of objects (allocation sites) that a reference variable might point to. Soot provides several implementations for points-to sets, optimized for different scenarios:

```mermaid
classDiagram
    class PointsToSetInternal {
        <<interface>>
        +isEmpty(): boolean
        +addAll(other: PointsToSetInternal): boolean
        +forall(visitor: P2SetVisitor): boolean
        +add(node: Node): boolean
        +contains(node: Node): boolean
    }

    class HybridPointsToSet {
        -nodes: Node[]
        -bits: BitVector
        -pag: PAG
        +isEmpty(): boolean
        +addAll(other: PointsToSetInternal): boolean
        +forall(visitor: P2SetVisitor): boolean
        +add(node: Node): boolean
        +contains(node: Node): boolean
        -convertToBits(): void
        +fastAdd(node: Node): boolean
    }

    class P2SetFactory~T extends PointsToSetInternal~ {
        <<abstract>>
        +newSet(type: Type, pag: PAG): T
    }

    PointsToSetInternal <|.. HybridPointsToSet
```

HybridPointsToSet is a key implementation that uses an array for small sets and a BitVector for larger sets, optimizing memory usage and performance based on the set size.

Sources: [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java](), [src/main/java/soot/jimple/spark/sets/P2SetFactory.java]()

### 2.2 Points-to Analysis Graph (PAG)

The Points-to Analysis Graph (PAG) is the central data structure that represents the pointer assignments in the program. It consists of nodes representing variables and objects, and edges representing assignments between them.

```mermaid
graph TD
    subgraph "PAG (Points-to Analysis Graph)"
        VarNode["VarNode (Variables)"]
        AllocNode["AllocNode (Objects)"]
        FieldRefNode["FieldRefNode (Field References)"]
        
        SimpleEdge["Simple Assignment Edges (a = b)"]
        LoadEdge["Load Edges (a = b.f)"]
        StoreEdge["Store Edges (a.f = b)"]
        
        VarNode -- "Points to" --> AllocNode
        VarNode -- "Simple Edge" --> VarNode
        VarNode -- "Store Edge" --> FieldRefNode
        FieldRefNode -- "Load Edge" --> VarNode
    end
```

Sources: [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](), [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java]()

## 3. Points-to Analysis Algorithms

Soot provides multiple points-to analysis algorithms, each with different precision and performance characteristics.

### 3.1 Spark (Soot Pointer Analysis Research Kit)

Spark is Soot's primary points-to analysis framework. It implements an Andersen-style inclusion-based analysis with various configuration options for context-sensitivity, field-sensitivity, and on-the-fly call graph construction.

Key features of Spark include:
- On-the-fly call graph construction
- Field-sensitivity options
- Different points-to set implementations
- Various propagation algorithms

Sources: [src/main/java/soot/jimple/spark/pag/PAG.java](), [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java]()

### 3.2 Geometric Points-to Analysis

Geometric points-to analysis (GeomPTA) is a more precise analysis that uses geometric encoding to represent points-to relationships more accurately, especially in the presence of context-sensitivity.

```mermaid
graph TD
    subgraph "Geometric Points-to Analysis"
        prepare["Prepare Containers"]
        preprocess["Preprocess Program Facts"]
        encoding["Geometric Encoding"]
        solve["Points-to Set Computation"]
        refine["Call Graph Refinement"]
        
        prepare --> preprocess
        preprocess --> encoding
        encoding --> solve
        solve --> refine
    end
```

The GeomPointsTo class extends PAG and implements a geometric encoding of points-to relations:

```
GeomPointsTo extends PAG
```

Key features include:
- Multiple encoding schemes (Geom, HeapIns, PtIns)
- Context-sensitive analysis
- Call graph refinement

Sources: [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java]()

### 3.3 Demand-driven Context-sensitive Analysis

The demand-driven context-sensitive points-to analysis computes points-to information only for specific variables as needed, rather than computing complete points-to information for all variables.

Key components include:
- Context-sensitive queries with calling contexts
- Refinement-based approach
- Method and context representation
- Cache for reusing previously computed results

```mermaid
graph TD
    subgraph "Demand-driven Analysis"
        query["Points-to Query"]
        refine["Refinement Loop"]
        resolve["Method Resolution"]
        prop["Points-to Propagation"]
        cache["Results Cache"]
        
        query --> cache
        cache -- "Cache Miss" --> refine
        refine --> resolve
        resolve --> prop
        prop -- "New Information" --> refine
        refine -- "Fixed Point" --> cache
    end
```

Sources: [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java]()

## 4. Integration with Type System

Points-to analysis in Soot is closely integrated with the type system through the FastHierarchy class, which provides efficient type relationship queries.

### 4.1 Type Checking in Points-to Analysis

The points-to analysis uses type information to:
1. Filter out impossible points-to relationships based on type compatibility
2. Determine if an object of one type can be stored in a variable of another type
3. Resolve virtual method calls based on the actual types of receiver objects

The core method in FastHierarchy for this purpose is `canStoreType`:

```
boolean canStoreType(Type child, Type parent)
```

This method checks if an object of type `child` can be stored in a variable of type `parent`, considering inheritance relationships, interfaces, and array types.

Sources: [src/main/java/soot/FastHierarchy.java:287-388]()

## 5. Virtual Method Resolution

Points-to analysis results are crucial for resolving virtual method calls. The VirtualCalls class uses points-to information to determine the possible target methods for a virtual call based on the possible runtime types of the receiver object.

### 5.1 Method Resolution Process

When resolving a virtual method call, Soot considers:
1. The declared type of the receiver
2. The possible runtime types from points-to analysis
3. Class hierarchy information

```mermaid
sequenceDiagram
    participant Client
    participant VirtualCalls
    participant FastHierarchy
    participant PointsToSet
    
    Client->>VirtualCalls: resolve(receiverType, methodRef)
    VirtualCalls->>FastHierarchy: canStoreType(actualType, declaredType)
    FastHierarchy-->>VirtualCalls: typeCompatible
    
    VirtualCalls->>PointsToSet: getTypes()
    PointsToSet-->>VirtualCalls: possibleTypes
    
    loop For each possible type
        VirtualCalls->>FastHierarchy: resolveConcreteDispatch(type, method)
        FastHierarchy-->>VirtualCalls: targetMethod
    end
    
    VirtualCalls-->>Client: resolvedMethods
```

Key methods in this process include:
- `VirtualCalls.resolve()` - Resolves virtual calls
- `FastHierarchy.resolveConcreteDispatch()` - Finds concrete methods
- `FastHierarchy.resolveAbstractDispatch()` - Finds possible methods for abstract types

Sources: [src/main/java/soot/jimple/toolkits/callgraph/VirtualCalls.java:111-176](), [src/main/java/soot/FastHierarchy.java:650-710]()

## 6. API and Usage

Points-to analysis results can be queried and used by other analyses in Soot.

### 6.1 Querying Points-to Information

To query points-to information for a local variable:

```java
PointsToAnalysis pta = Scene.v().getPointsToAnalysis();
PointsToSet pts = pta.reachingObjects(local);
```

For field access, you can use:

```java
// For instance field: local.field
PointsToSet pts = pta.reachingObjects(local, field);

// For static field: class.field
PointsToSet pts = pta.reachingObjects(field);
```

Sources: [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java:295-337]()

### 6.2 Using Points-to Sets

Points-to sets provide several operations:

```java
// Check if points-to set is empty
boolean isEmpty = pts.isEmpty();

// Check if a specific allocation node is in the set
boolean contains = pts.hasNonEmptyIntersection(allocNode);

// Iterate over all allocation nodes in the set
pts.forall(new P2SetVisitor() {
    public void visit(Node n) {
        // Process allocation node n
    }
});
```

Sources: [src/main/java/soot/jimple/spark/sets/HybridPointsToSet.java:55-125]()

## 7. Configuration Options

Soot provides various configuration options for points-to analysis through the SparkOptions class:

| Option | Description | Default |
|--------|-------------|---------|
| on-fly-cg | Build call graph on-the-fly during points-to analysis | true |
| field-based | Use field-based (less precise) rather than field-sensitive analysis | false |
| types-for-sites | Represent allocation sites by their type rather than allocation statement | false |
| merge-stringbuffer | Merge all StringBuffer objects into one | true |
| string-constants | Propagate string constants | false |
| simulate-natives | Simulate effects of native methods | true |
| geom-encoding | Encoding methodology for geometric points-to analysis | GEOM |

Sources: [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java:182-342]()

## 8. Performance Considerations

The various points-to analysis implementations offer different trade-offs between precision and performance:

1. **Spark** - The standard points-to analysis with good balance between precision and performance
2. **Geometric Analysis** - More precise but more expensive analysis
3. **Demand-driven Analysis** - Computes points-to information only as needed, useful for client analyses that need specific information

In general, more precise results require more computation time and memory. For large programs, consider:
- Using field-based analysis instead of field-sensitive
- Limiting context-sensitivity
- Using demand-driven analysis if only specific points-to information is needed

Sources: [src/main/java/soot/jimple/spark/geom/geomPA/GeomPointsTo.java](), [src/main/java/soot/jimple/spark/ondemand/DemandCSPointsTo.java]()

---

# Page: Exception Analysis

# Exception Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/LambdaMetaFactory.java](src/main/java/soot/LambdaMetaFactory.java)
- [src/main/java/soot/Type.java](src/main/java/soot/Type.java)
- [src/main/java/soot/asm/AsmClassSource.java](src/main/java/soot/asm/AsmClassSource.java)
- [src/main/java/soot/asm/AsmMethodSource.java](src/main/java/soot/asm/AsmMethodSource.java)
- [src/main/java/soot/asm/AsmUtil.java](src/main/java/soot/asm/AsmUtil.java)
- [src/main/java/soot/asm/MethodBuilder.java](src/main/java/soot/asm/MethodBuilder.java)
- [src/main/java/soot/asm/Operand.java](src/main/java/soot/asm/Operand.java)
- [src/main/java/soot/asm/SootClassBuilder.java](src/main/java/soot/asm/SootClassBuilder.java)
- [src/main/java/soot/asm/StackFrame.java](src/main/java/soot/asm/StackFrame.java)
- [src/main/java/soot/dexpler/DalvikThrowAnalysis.java](src/main/java/soot/dexpler/DalvikThrowAnalysis.java)
- [src/main/java/soot/dexpler/DexBody.java](src/main/java/soot/dexpler/DexBody.java)
- [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java](src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java)
- [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java](src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java)
- [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java](src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java](src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java](src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java](src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java)
- [src/main/java/soot/tagkit/ArtificialEntityTag.java](src/main/java/soot/tagkit/ArtificialEntityTag.java)
- [src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java](src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java)
- [src/main/java/soot/toDex/StmtVisitor.java](src/main/java/soot/toDex/StmtVisitor.java)
- [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java)
- [src/main/java/soot/toolkits/exceptions/TrapTightener.java](src/main/java/soot/toolkits/exceptions/TrapTightener.java)
- [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java)
- [src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java](src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java)
- [src/main/java/soot/toolkits/scalar/FastColorer.java](src/main/java/soot/toolkits/scalar/FastColorer.java)
- [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java](src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java)
- [src/main/java/soot/toolkits/scalar/LocalPacker.java](src/main/java/soot/toolkits/scalar/LocalPacker.java)
- [src/main/java/soot/toolkits/scalar/LocalSplitter.java](src/main/java/soot/toolkits/scalar/LocalSplitter.java)
- [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java](src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java)
- [src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java](src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java)
- [src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java](src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java)
- [src/test/java/soot/portedtest/Issue1577Test.java](src/test/java/soot/portedtest/Issue1577Test.java)
- [src/test/java/soot/portedtest/LoadResource.java](src/test/java/soot/portedtest/LoadResource.java)
- [src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java](src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java)
- [src/test/resources/ported/Issue1577/g.class](src/test/resources/ported/Issue1577/g.class)
- [src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar](src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar)

</details>



## Purpose and Scope

The Exception Analysis system in Soot provides comprehensive analysis of the exceptions that may be thrown during program execution. This system is responsible for determining both explicit exceptions (through throw statements) and implicit exceptions (like NullPointerException, ArrayIndexOutOfBoundsException, etc.) that might occur at runtime. The analysis results are crucial for constructing accurate exceptional control flow and ensuring that optimizations do not violate exception handling semantics.

This page covers the core components and functionality of Soot's exception analysis framework. For information about Call Graph Construction that uses exception analysis, see [Call Graph Construction](#4.1).

## Architecture Overview

The exception analysis system consists of several key components working together to provide comprehensive exception information.

```mermaid
graph TD
    TA["ThrowAnalysis<br>(Interface)"] --> AbstractTA["AbstractThrowAnalysis<br>(Partial Implementation)"]
    AbstractTA --> UTA["UnitThrowAnalysis<br>(Default Implementation)"]
    UTA --> DTA["DalvikThrowAnalysis<br>(Android-specific)"]
    
    Unit["Application Unit<br>(instruction)"] --> |"analyzed by"| TA
    TA --> |"produces"| TS["ThrowableSet<br>(Exception Representation)"]
    
    TS --> |"used by"| EUG["ExceptionalUnitGraph"]
    EUG --> |"used in"| Opt["Optimizations"]
    EUG --> |"used in"| CG["Call Graph Analysis"]
    
    subgraph "Key Operations"
        TS1["ThrowableSet"] --> |"add()"| TS2["ThrowableSet"]
        TS1 --> |"whichCatchableAs()"| Pair["Pair<ThrowableSet,<br>ThrowableSet>"]
    end
```

Sources: [src/main/java/soot/toolkits/exceptions/ThrowableSet.java:1-963](), [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java:1-200](), [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java:1-108](), [src/main/java/soot/dexpler/DalvikThrowAnalysis.java:1-100]()

## Core Components

### ThrowableSet

`ThrowableSet` is the fundamental data structure used to represent sets of exception types. It is designed as an immutable class that supports various set operations for handling exception types.

```mermaid
classDiagram
    class ThrowableSet {
        -Set~RefLikeType~ exceptionsIncluded
        -Set~AnySubType~ exceptionsExcluded
        -Map memoizedAdds
        +add(RefType) ThrowableSet
        +add(AnySubType) ThrowableSet
        +add(ThrowableSet) ThrowableSet
        +remove(ThrowableSet) ThrowableSet
        +whichCatchableAs(RefType) Pair
        +catchableAs(RefType) boolean
    }
    
    class Pair {
        -ThrowableSet caught
        -ThrowableSet uncaught
        +getCaught() ThrowableSet
        +getUncaught() ThrowableSet
    }
    
    ThrowableSet --> Pair : returns
```

Key characteristics of `ThrowableSet`:

- **Immutability**: All operations return new `ThrowableSet` instances rather than modifying existing ones
- **Efficient representation**: Uses inclusion and exclusion sets to represent complex exception hierarchies
- **Memoization**: Caches results of operations to improve performance
- **Exception hierarchies**: Properly handles Java's exception hierarchy using Soot's `FastHierarchy`

Important operations:

1. **add(RefType)**: Adds a specific exception type to the set
2. **add(AnySubType)**: Adds an exception type and all its subtypes to the set
3. **add(ThrowableSet)**: Performs set union
4. **whichCatchableAs(RefType)**: Partitions exceptions into those catchable by a handler and those that aren't
5. **catchableAs(RefType)**: Tests if the set contains exceptions catchable by a handler

Sources: [src/main/java/soot/toolkits/exceptions/ThrowableSet.java:47-944]()

### ThrowAnalysis Interface

`ThrowAnalysis` is the core interface that defines how units (instructions) are analyzed to determine their potential exceptions. The interface defines methods for analyzing both explicit and implicit exceptions.

Key methods:

- **mightThrow(Unit)**: Returns all exceptions a unit might throw
- **mightThrowExplicitly(ThrowStmt)**: Returns exceptions from explicit throw statements
- **mightThrowImplicitly(ThrowStmt)**: Returns exceptions that might occur during throw statement evaluation

Sources: [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java:43-107]()

### AbstractThrowAnalysis

This abstract class provides partial implementation of the `ThrowAnalysis` interface, particularly handling of explicit exceptions through throw statements. It leaves the implementation of implicit exception analysis to subclasses.

Sources: [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java:49-108]()

### UnitThrowAnalysis

The default implementation of the `ThrowAnalysis` interface, `UnitThrowAnalysis` analyzes both explicit and implicit exceptions for all types of Jimple and Baf instructions. It provides a comprehensive analysis based on the Java Virtual Machine specification.

```mermaid
graph TD
    Unit["Unit (instruction)"] --> UnitSwitch["UnitSwitch"]
    ValueExp["Value (expression)"] --> ValueSwitch["ValueSwitch"]
    
    UnitSwitch --> |"processes instructions"| Result["ThrowableSet results"]
    ValueSwitch --> |"processes expressions"| Result
    
    subgraph "Analyzed Exceptions"
        NullPointer["NullPointerException"]
        ArrayBounds["ArrayIndexOutOfBoundsException"]
        ClassCast["ClassCastException"]
        Arithmetic["ArithmeticException"]
        ClassNotFound["ClassNotFoundException"]
        Others["Other exceptions..."]
    end
```

UnitThrowAnalysis handles many types of exceptions including:

- Null pointer dereferences
- Array index bounds violations
- Division by zero
- Class cast failures
- Class loading errors
- Monitor state violations
- and many others

The analysis is performed by visitor pattern implementations (`UnitSwitch` and `ValueSwitch`) that analyze different types of instructions and expressions, accumulating the potential exceptions.

Sources: [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java:209-1307]()

### DalvikThrowAnalysis

A specialized implementation for analyzing exceptions in Android's Dalvik bytecode. It extends `UnitThrowAnalysis` but overrides some behavior to match Dalvik's exception semantics, which differ slightly from standard Java bytecode.

Key differences in Dalvik exception handling:
- Return instructions don't throw `IllegalMonitorStateException`
- Different behavior for class constants and string constants
- Different handling of cast expressions

Sources: [src/main/java/soot/dexpler/DalvikThrowAnalysis.java:156-328]()

## Exception Analysis Process

```mermaid
sequenceDiagram
    participant Client
    participant ThrowAnalysis
    participant UnitSwitch
    participant ValueSwitch
    participant ThrowableSet
    
    Client->>ThrowAnalysis: mightThrow(unit)
    ThrowAnalysis->>UnitSwitch: apply(unit)
    
    alt If unit contains expressions
        UnitSwitch->>ValueSwitch: analyze expressions
        ValueSwitch-->>UnitSwitch: exception types
    end
    
    UnitSwitch-->>ThrowAnalysis: exception types
    ThrowAnalysis->>ThrowableSet: create/update
    ThrowableSet-->>ThrowAnalysis: result set
    ThrowAnalysis-->>Client: ThrowableSet
```

The general process for analyzing exceptions follows these steps:

1. A client calls `mightThrow(Unit)` on a `ThrowAnalysis` instance
2. The analysis applies a `UnitSwitch` to the unit to determine its behavior
3. For expressions within the unit, a `ValueSwitch` analyzes potential exceptions
4. The switches accumulate exception types that might be thrown
5. A `ThrowableSet` is constructed representing all possible exceptions
6. The result is returned to the client for use in control flow or optimization

Interprocedural analysis can also be used to determine exceptions thrown by method calls by analyzing the method body.

Sources: [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java:280-305](), [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java:423-455]()

## Partitioning Exception Sets

A crucial operation provided by `ThrowableSet` is the ability to partition exceptions based on catch blocks using the `whichCatchableAs` method:

```mermaid
graph TD
    TS["ThrowableSet<br>(All exceptions)"] --> |"whichCatchableAs(NPE)"| Pair
    Pair --> Caught["ThrowableSet<br>(NullPointerException)"]
    Pair --> Uncaught["ThrowableSet<br>(Other exceptions)"]
    
    subgraph "Control Flow Graph"
        TryBlock["Try Block"] --> |"May throw exceptions"| Handler["Exception Handler<br>(Catches NPE)"]
        TryBlock --> |"Other exceptions<br>propagate"| OutsideHandler["Code after try-catch"]
    end
```

The `whichCatchableAs` method:
1. Takes a handler's catch type as input
2. Returns a pair containing two `ThrowableSet` instances:
   - Caught: exceptions that would be caught by the handler
   - Uncaught: exceptions that would bypass the handler
3. Properly handles exception subtyping using Soot's type hierarchy

This functionality is essential for building accurate exceptional control flow graphs and determining which exceptions might escape from a method.

Sources: [src/main/java/soot/toolkits/exceptions/ThrowableSet.java:710-804]()

## Integration with Control Flow Analysis

Exception analysis plays a crucial role in building accurate control flow graphs in Soot through the `ExceptionalUnitGraph` class.

```mermaid
graph TD
    TAnalysis["ThrowAnalysis"] --> |"provides exception info"| ExUnitGraph["ExceptionalUnitGraph"]
    ExUnitGraph --> |"used by"| DataFlowAnalyses["Data Flow Analyses"]
    ExUnitGraph --> |"used by"| Optimizations["Optimizations"]
    
    subgraph "Exception-aware CFG"
        N1["Statement 1"] --> |"normal flow"| N2["Statement 2"]
        N1 --> |"exceptional flow<br>(NPE)"| H1["Handler 1"]
        N1 --> |"exceptional flow<br>(IOE)"| H2["Handler 2"]
        N1 --> |"unhandled exceptions"| Exit["Exit"]
    end
```

The integration process works as follows:

1. The `ExceptionalUnitGraph` constructor receives a `ThrowAnalysis` instance
2. For each unit in the method body:
   - The analysis determines potential exceptions
   - Each exception is checked against catch blocks
   - Appropriate exception edges are added to the graph
3. The resulting graph captures both normal and exceptional control flow

This comprehensive control flow representation ensures that optimizations don't violate exception handling semantics and that data flow analyses account for all possible execution paths.

Sources: [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java:124-125](), [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java:140-141]()

## Usage in Optimizations

Exception analysis is critical for many Soot optimizations to ensure they preserve program semantics with respect to exception handling.

### Constant Propagation

```mermaid
graph TD
    TA["ThrowAnalysis"] --> EUG["ExceptionalUnitGraph"]
    EUG --> CP["FlowSensitiveConstantPropagator"]
    CP --> |"transforms"| Body["Method Body"]
    
    subgraph "Before Optimization"
        div1["x = 1 / y"] --> |"may throw ArithmeticException"| handler1["catch block"]
    end
    
    subgraph "After Optimization"
        div2["x = 1 / 2"] --> |"cannot throw exception"| next["next statement"]
    end
```

In constant propagation, exception analysis helps determine:

1. Whether replacing a variable with a constant might change exception behavior
2. If a potentially excepting instruction can be simplified or eliminated
3. How to update the control flow after optimization

For example, `ConstantPropagatorUtils` uses exception analysis to determine if a constant propagation is safe with respect to exception handling.

Sources: [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java:52-97](), [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java:87-179]()

### Copy Propagation

The `CopyPropagator` class also relies on exception analysis to build an `ExceptionalUnitGraph` that accurately represents control flow, including exception edges.

Sources: [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java:140-142]()

## Best Practices and Limitations

When working with Soot's exception analysis, keep these points in mind:

1. **Initialization**: Always provide a `ThrowAnalysis` instance when creating an `ExceptionalUnitGraph`, or the default will be used.

2. **Conservative Analysis**: The analysis is generally conservative, potentially reporting exceptions that cannot actually occur at runtime.

3. **Platform Differences**: Different Java versions and platforms may have different exception behavior. `DalvikThrowAnalysis` handles Android-specific differences.

4. **Performance**: The analysis uses memoization to improve performance, but analyzing large methods with many potential exceptions can be expensive.

5. **Interprocedural Analysis**: Use `UnitThrowAnalysis.interproc()` for interprocedural analysis that analyzes called methods to determine their exceptions.

Sources: [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java:252-266](), [src/main/java/soot/dexpler/DalvikThrowAnalysis.java:184-188]()

---

# Page: Bytecode Processing

# Bytecode Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/LambdaMetaFactory.java](src/main/java/soot/LambdaMetaFactory.java)
- [src/main/java/soot/Type.java](src/main/java/soot/Type.java)
- [src/main/java/soot/asm/AsmClassSource.java](src/main/java/soot/asm/AsmClassSource.java)
- [src/main/java/soot/asm/AsmMethodSource.java](src/main/java/soot/asm/AsmMethodSource.java)
- [src/main/java/soot/asm/AsmUtil.java](src/main/java/soot/asm/AsmUtil.java)
- [src/main/java/soot/asm/MethodBuilder.java](src/main/java/soot/asm/MethodBuilder.java)
- [src/main/java/soot/asm/Operand.java](src/main/java/soot/asm/Operand.java)
- [src/main/java/soot/asm/SootClassBuilder.java](src/main/java/soot/asm/SootClassBuilder.java)
- [src/main/java/soot/asm/StackFrame.java](src/main/java/soot/asm/StackFrame.java)
- [src/main/java/soot/dexpler/DalvikThrowAnalysis.java](src/main/java/soot/dexpler/DalvikThrowAnalysis.java)
- [src/main/java/soot/dexpler/DexBody.java](src/main/java/soot/dexpler/DexBody.java)
- [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java](src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java)
- [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java](src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java)
- [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java](src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java](src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java](src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java](src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java)
- [src/main/java/soot/tagkit/ArtificialEntityTag.java](src/main/java/soot/tagkit/ArtificialEntityTag.java)
- [src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java](src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java)
- [src/main/java/soot/toDex/StmtVisitor.java](src/main/java/soot/toDex/StmtVisitor.java)
- [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java)
- [src/main/java/soot/toolkits/exceptions/TrapTightener.java](src/main/java/soot/toolkits/exceptions/TrapTightener.java)
- [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java)
- [src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java](src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java)
- [src/main/java/soot/toolkits/scalar/FastColorer.java](src/main/java/soot/toolkits/scalar/FastColorer.java)
- [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java](src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java)
- [src/main/java/soot/toolkits/scalar/LocalPacker.java](src/main/java/soot/toolkits/scalar/LocalPacker.java)
- [src/main/java/soot/toolkits/scalar/LocalSplitter.java](src/main/java/soot/toolkits/scalar/LocalSplitter.java)
- [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java](src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java)
- [src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java](src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java)
- [src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java](src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java)
- [src/test/java/soot/portedtest/Issue1577Test.java](src/test/java/soot/portedtest/Issue1577Test.java)
- [src/test/java/soot/portedtest/LoadResource.java](src/test/java/soot/portedtest/LoadResource.java)
- [src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java](src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java)
- [src/test/resources/ported/Issue1577/g.class](src/test/resources/ported/Issue1577/g.class)
- [src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar](src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar)

</details>



## Purpose and Scope

This document provides an overview of Soot's bytecode processing capabilities, covering how Soot reads various bytecode formats, converts them to Jimple intermediate representation, performs type inference, and optionally generates bytecode output. 

For detailed information about specific conversion processes, see:
- [ASM Bytecode to Jimple](#5.1) - JVM bytecode processing
- [Java Source to Jimple](#5.2) - Source-level processing  
- [Lambda Expression Processing](#5.3) - Java 8+ lambda handling
- [Dex to Jimple Conversion](#5.4) - Android bytecode processing
- [Jimple to Dex Conversion](#5.5) - Dex output generation

## Overview

Soot processes multiple bytecode formats to enable program analysis and transformation. The core challenge in bytecode processing is that bytecode representations are lower-level than Jimple, requiring reconstruction of type information, control flow, and high-level constructs like exception handling.

### Supported Input Formats

| Format | Front-End | Key Classes |
|--------|-----------|-------------|
| JVM Bytecode (.class) | ASM Framework | `AsmClassSource`, `AsmMethodSource`, `SootClassBuilder` |
| Dalvik Bytecode (.dex) | Dexpler | `DexBody`, `DexClassProvider` |
| Java Source (.java) | JastAdd | `JimpleBodyBuilder` |
| Jimple IR (.jimple) | Direct | `JimpleClassProvider` |

### Supported Output Formats

| Format | Back-End | Key Classes |
|--------|----------|-------------|
| JVM Bytecode | Jasmin | `JasminClass` |
| Dalvik Bytecode | StmtVisitor | `StmtVisitor`, `RegisterAllocator` |
| Jimple IR | Text Output | `Printer` |

Sources: [src/main/java/soot/asm/AsmClassSource.java:1-100](), [src/main/java/soot/dexpler/DexBody.java:1-100]()

## Bytecode Processing Pipeline

```mermaid
graph TB
    subgraph "Input Layer"
        ClassFile[".class Files"]
        DexFile[".dex Files"]
        JavaSource[".java Files"]
    end
    
    subgraph "Front-End Processing"
        AsmReader["AsmClassSource<br/>ASM Framework Reader"]
        DexReader["DexClassProvider<br/>Dexlib2 Reader"]
        JastAddReader["JastAdd Parser"]
    end
    
    subgraph "Class Structure Building"
        SootClassBuilder["SootClassBuilder<br/>ClassVisitor"]
        MethodBuilder["MethodBuilder<br/>MethodVisitor"]
        DexClassBuilder["DexClassBuilder"]
    end
    
    subgraph "Method Body Generation"
        AsmMethodSource["AsmMethodSource<br/>Stack Simulation"]
        DexBody["DexBody<br/>Register Processing"]
        JimpleBodyBuilder["JimpleBodyBuilder"]
        LambdaMetaFactory["LambdaMetaFactory<br/>invokedynamic Handler"]
    end
    
    subgraph "Type Resolution"
        TypeResolver["TypeResolver<br/>Fast Type Inference"]
        UseChecker["UseChecker<br/>Type Validation"]
        BytecodeHierarchy["BytecodeHierarchy<br/>Type System"]
    end
    
    subgraph "Jimple IR"
        JimpleBody["JimpleBody<br/>3-Address Code"]
        Locals["Local Variables"]
        Units["Statement Units"]
        Traps["Exception Handlers"]
    end
    
    subgraph "Output Generation"
        StmtVisitor["StmtVisitor<br/>Jimple to Dex"]
        Jasmin["Jasmin<br/>Jimple to Class"]
    end
    
    ClassFile --> AsmReader
    DexFile --> DexReader
    JavaSource --> JastAddReader
    
    AsmReader --> SootClassBuilder
    SootClassBuilder --> MethodBuilder
    MethodBuilder --> AsmMethodSource
    
    DexReader --> DexClassBuilder
    DexClassBuilder --> DexBody
    
    JastAddReader --> JimpleBodyBuilder
    
    AsmMethodSource --> LambdaMetaFactory
    LambdaMetaFactory --> JimpleBody
    AsmMethodSource --> JimpleBody
    DexBody --> JimpleBody
    JimpleBodyBuilder --> JimpleBody
    
    JimpleBody --> TypeResolver
    TypeResolver --> UseChecker
    UseChecker --> BytecodeHierarchy
    
    JimpleBody --> Locals
    JimpleBody --> Units
    JimpleBody --> Traps
    
    JimpleBody --> StmtVisitor
    JimpleBody --> Jasmin
```

**Bytecode Processing Pipeline Architecture**

This diagram shows the complete flow from input bytecode formats through Soot's processing stages to output generation. All input paths converge to `JimpleBody`, where type resolution occurs before final output.

Sources: [src/main/java/soot/asm/AsmMethodSource.java:307-330](), [src/main/java/soot/dexpler/DexBody.java:184-240](), [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:91-110]()

## JVM Bytecode Processing Architecture

The ASM framework provides the foundation for reading JVM bytecode. Soot uses a visitor pattern to traverse class files and construct Soot's internal representation.

```mermaid
graph TB
    subgraph "ASM Reading Layer"
        ClassReader["ClassReader<br/>ASM Library"]
        ClassNode["ClassNode<br/>ASM Tree API"]
    end
    
    subgraph "Soot Class Building"
        AsmClassSource["AsmClassSource<br/>Entry Point"]
        SootClassBuilder["SootClassBuilder<br/>extends ClassVisitor"]
        FieldBuilder["FieldBuilder<br/>Field Processing"]
        MethodBuilder["MethodBuilder<br/>extends JSRInlinerAdapter"]
    end
    
    subgraph "Method Body Construction"
        AsmMethodSource["AsmMethodSource<br/>implements MethodSource"]
        InsnList["InsnList<br/>ASM Instructions"]
        LocalVars["LocalVariableNode[]<br/>Debug Info"]
        TryCatchBlocks["TryCatchBlockNode[]<br/>Exception Handlers"]
    end
    
    subgraph "Stack Simulation"
        StackFrame["StackFrame<br/>Per-Instruction State"]
        Operand["Operand<br/>Stack Value Tracking"]
        LocalMap["locals: Map<Integer,Local>"]
        OperandStack["stack: ArrayList<Operand>"]
    end
    
    subgraph "Jimple Generation"
        JimpleStmts["Jimple Statements"]
        LocalGenerator["Local Variables"]
        UnitMap["units: Map<AbstractInsnNode,Unit>"]
        LabelMap["labels: Multimap<LabelNode,UnitBox>"]
    end
    
    ClassReader --> ClassNode
    ClassNode --> AsmClassSource
    AsmClassSource --> SootClassBuilder
    SootClassBuilder --> FieldBuilder
    SootClassBuilder --> MethodBuilder
    
    MethodBuilder --> AsmMethodSource
    AsmMethodSource --> InsnList
    AsmMethodSource --> LocalVars
    AsmMethodSource --> TryCatchBlocks
    
    InsnList --> StackFrame
    StackFrame --> Operand
    StackFrame --> LocalMap
    StackFrame --> OperandStack
    
    StackFrame --> JimpleStmts
    LocalMap --> LocalGenerator
    JimpleStmts --> UnitMap
    JimpleStmts --> LabelMap
```

**ASM Bytecode Processing Components**

This diagram illustrates the key classes involved in reading JVM bytecode. The `AsmMethodSource` performs stack simulation to track operand types and generate appropriate Jimple statements.

Sources: [src/main/java/soot/asm/AsmClassSource.java:1-100](), [src/main/java/soot/asm/SootClassBuilder.java:70-98](), [src/main/java/soot/asm/MethodBuilder.java:61-79](), [src/main/java/soot/asm/AsmMethodSource.java:330-360]()

### Stack Simulation in AsmMethodSource

JVM bytecode is stack-based, but Jimple uses 3-address code with explicit locals. `AsmMethodSource` bridges this gap by simulating the operand stack during bytecode traversal:

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `stack` | `ArrayList<Operand>` | Simulates JVM operand stack |
| `locals` | `Map<Integer,Local>` | Maps bytecode local indices to Jimple `Local` objects |
| `frames` | `Map<AbstractInsnNode,StackFrame>` | Tracks stack/local state at each instruction |
| `units` | `Map<AbstractInsnNode,Unit>` | Maps bytecode instructions to Jimple units |

**Stack Operations:**

- `push(Operand)` / `pop()` - Single-word operations
- `pushDual(Operand)` / `popDual()` - Double-word operations (long/double)
- `popLocal(Operand)` - Ensures operand is in a local variable
- `popImmediate(Operand)` - Ensures operand is a local or constant

Sources: [src/main/java/soot/asm/AsmMethodSource.java:330-460](), [src/main/java/soot/asm/Operand.java:1-100](), [src/main/java/soot/asm/StackFrame.java:1-100]()

### Instruction Conversion Examples

The `AsmMethodSource` class contains conversion methods for each bytecode instruction family:

**Field Access Instructions:**
- `convertGetFieldInsn()` - GETFIELD/GETSTATIC → FieldRef
- `convertPutFieldInsn()` - PUTFIELD/PUTSTATIC → AssignStmt with FieldRef

**Arithmetic Instructions:**
- Stack operands popped, operation performed, result pushed
- Example: IADD pops two operands, generates `AddExpr`, pushes result

**Control Flow Instructions:**
- `convertIfInsn()` - IF* instructions → IfStmt with ConditionExpr
- `convertGotoInsn()` - GOTO → GotoStmt
- `convertSwitchInsn()` - TABLESWITCH/LOOKUPSWITCH → SwitchStmt

**Method Invocation:**
- `convertInvokeInsn()` - INVOKE* → InvokeExpr
- Special handling for invokedynamic via `LambdaMetaFactory`

Sources: [src/main/java/soot/asm/AsmMethodSource.java:619-713](), [src/main/java/soot/asm/AsmMethodSource.java:1400-1600]()

## Dalvik Bytecode Processing Architecture

Dalvik bytecode differs fundamentally from JVM bytecode—it uses registers instead of a stack and has a different type system. The `DexBody` class orchestrates the conversion.

```mermaid
graph TB
    subgraph "Dex Input"
        DexFile["DexFile<br/>dexlib2"]
        Method["Method<br/>Method Metadata"]
        MethodImpl["MethodImplementation<br/>Code + Debug Info"]
        Instructions["Instruction[]<br/>Dex Instructions"]
    end
    
    subgraph "DexBody Processing"
        DexBody["DexBody<br/>Main Conversion Class"]
        InstructionFactory["InstructionFactory<br/>Dex → DexlibAbstractInstruction"]
        RegisterLocals["registerLocals: Local[]<br/>Register Mapping"]
        InstructionList["instructions: List<DexlibAbstractInstruction>"]
    end
    
    subgraph "Jimplification"
        DexlibAbstractInstruction["DexlibAbstractInstruction<br/>jimplify() method"]
        DeferableInstruction["DeferableInstruction<br/>Multi-pass Instructions"]
        RetypeableInstruction["RetypeableInstruction<br/>Type-dependent Instructions"]
    end
    
    subgraph "Transform Pipeline"
        LocalSplitter["LocalSplitter<br/>Register Reuse Handling"]
        TypeResolver["DexTypeResolver<br/>Fast Type Inference"]
        DexTransforms["30+ DexTransformers<br/>Specialized Cleanup"]
    end
    
    subgraph "Jimple Output"
        JimpleBody["JimpleBody"]
        Locals["Local Variables"]
        Units["Jimple Statements"]
        Traps["Exception Handlers"]
    end
    
    DexFile --> Method
    Method --> MethodImpl
    MethodImpl --> Instructions
    
    Instructions --> InstructionFactory
    InstructionFactory --> InstructionList
    DexBody --> RegisterLocals
    DexBody --> InstructionList
    
    InstructionList --> DexlibAbstractInstruction
    DexlibAbstractInstruction --> DeferableInstruction
    DexlibAbstractInstruction --> RetypeableInstruction
    
    DexBody --> LocalSplitter
    LocalSplitter --> TypeResolver
    TypeResolver --> DexTransforms
    
    DexTransforms --> JimpleBody
    JimpleBody --> Locals
    JimpleBody --> Units
    JimpleBody --> Traps
```

**Dalvik Bytecode Processing Flow**

The `DexBody` class manages the complex process of converting register-based Dalvik bytecode to Jimple. This involves register mapping, deferred instruction processing, and extensive cleanup transformations.

Sources: [src/main/java/soot/dexpler/DexBody.java:190-240](), [src/main/java/soot/dexpler/DexBody.java:538-700]()

### Register to Local Mapping

Dalvik uses a fixed number of registers per method, which must be mapped to Jimple locals:

**Register Allocation Strategy:**
```
Total Registers = numRegisters
Parameter Registers = numParameterRegisters
Local Registers = numRegisters - numParameterRegisters - (isStatic ? 0 : 1)
```

**Register Assignment:**
1. Parameters occupy high-numbered registers: `[numRegisters - numParameterRegisters, numRegisters)`
2. Non-static methods: `this` in `registerLocals[numRegisters - numParameterRegisters - 1]`
3. Local registers occupy low-numbered registers: `[0, numRegisters - numParameterRegisters)`

**Implementation:**
- `registerLocals: Local[]` - Array mapping register number to Jimple `Local`
- `storeResultLocal: Local` - Temporary for method results
- `getRegisterLocal(int)` - Retrieves local for register number

Sources: [src/main/java/soot/dexpler/DexBody.java:195-210](), [src/main/java/soot/dexpler/DexBody.java:468-490](), [src/main/java/soot/dexpler/DexBody.java:563-651]()

### Dex Transformation Pipeline

The `DexBody.jimplify()` method applies 30+ specialized transformations to handle Dalvik-specific constructs:

**Key Transformations (in order):**

| Transform | Purpose |
|-----------|---------|
| `DexTrapStackFixer` | Fixes traps that don't catch exceptions |
| `DexJumpChainShortener` | Eliminates jump chains |
| `DexReturnInliner` | Handles overlapping return uses |
| `SharedInitializationLocalSplitter` | Splits locals with shared constant initialization |
| `LocalSplitter` | Splits locals used with incompatible types |
| `UnreachableCodeEliminator` | Removes dead code |
| `DexNumTransformer` | Handles numeric type coercion |
| `DexNullTransformer` | Inserts null checks |
| `DexIfTransformer` | Simplifies conditional branches |
| `DexArrayInitReducer` | Optimizes array initialization |
| `LocalPacker` | Reduces number of locals |
| `TrapTightener` | Minimizes exception handler ranges |

Sources: [src/main/java/soot/dexpler/DexBody.java:730-1042]()

## Type Resolution System

Both JVM and Dalvik bytecode processing require extensive type inference because:
1. **Untyped Locals**: Bytecode reuses locals/registers for different types
2. **Missing Type Information**: Some instructions don't carry complete type info
3. **Type Hierarchy**: Need to find common supertypes for merged control flow

```mermaid
graph TB
    subgraph "Input State"
        UnknownTyped["Locals with UnknownType"]
        IntegerTyped["Locals with IntegerType variants"]
        WeakTyped["Locals with WeakObjectType"]
    end
    
    subgraph "Type Resolution Core"
        TypeResolver["TypeResolver<br/>Main Algorithm"]
        ITyping["ITyping<br/>Local → Type Mapping"]
        AugEvalFunction["AugEvalFunction<br/>Expression Type Evaluation"]
        BytecodeHierarchy["BytecodeHierarchy<br/>Type System"]
    end
    
    subgraph "Constraint System"
        Assignments["Assignment Constraints<br/>l = r → type(l) ⊇ type(r)"]
        Uses["Use Constraints<br/>invoke(l) → type(l) compatible"]
        Hierarchy["Hierarchy Constraints<br/>LCA computation"]
    end
    
    subgraph "Type Checking"
        UseChecker["UseChecker<br/>Validates Type Usage"]
        CastInsertion["CastInsertionUseVisitor<br/>Inserts Required Casts"]
        TypePromotion["TypePromotionUseVisitor<br/>Promotes Integer Types"]
    end
    
    subgraph "Output State"
        ConcreteTypes["All Locals Fully Typed"]
        InsertedCasts["Casts Inserted"]
        ValidCode["Type-Safe Jimple"]
    end
    
    UnknownTyped --> TypeResolver
    IntegerTyped --> TypeResolver
    WeakTyped --> TypeResolver
    
    TypeResolver --> ITyping
    TypeResolver --> AugEvalFunction
    TypeResolver --> BytecodeHierarchy
    
    ITyping --> Assignments
    AugEvalFunction --> Uses
    BytecodeHierarchy --> Hierarchy
    
    Assignments --> UseChecker
    Uses --> UseChecker
    Hierarchy --> UseChecker
    
    UseChecker --> CastInsertion
    UseChecker --> TypePromotion
    
    CastInsertion --> ConcreteTypes
    TypePromotion --> InsertedCasts
    ConcreteTypes --> ValidCode
    InsertedCasts --> ValidCode
```

**Type Resolution Architecture**

The type resolution system uses constraint-based inference to determine precise types for all locals, then inserts casts as needed to ensure type safety.

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:91-243](), [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:98-104](), [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java:47-90]()

### TypeResolver Algorithm

The `TypeResolver` class implements a fast, constraint-based type inference algorithm:

**Algorithm Overview:**

1. **Initialization** (`initAssignments()`)
   - Build dependency graph between locals
   - Identify single-assignment locals (optimization)
   - Create assignment list with indices

2. **Constraint Application** (`applyAssignmentConstraints()`)
   - For each assignment `l = r`:
     - Evaluate type(r) using `AugEvalFunction`
     - Compute LCA(type(l), type(r)) using `BytecodeHierarchy`
     - Generate multiple typing candidates
   - Use worklist algorithm to handle dependencies

3. **Cast Minimization** (`minCasts()`)
   - Count casts needed for each typing candidate
   - Select typing with minimum cast count
   - Parallelize for large methods (>100k candidates)

4. **Type Promotion** (`typePromotion()`)
   - Convert `Integer1Type` → `BooleanType`
   - Convert `Integer127Type` → `ByteType`
   - Convert `Integer32767Type` → `ShortType`
   - Convert `WeakObjectType` → `RefType`

5. **Cast Insertion** (`insertCasts()`)
   - Insert casts where type(use) ≠ type(def)
   - Use `CastInsertionUseVisitor` to walk all uses

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:111-230](), [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:625-780]()

### AugEvalFunction - Expression Type Evaluation

The `AugEvalFunction` class determines the type of any Jimple expression:

**Type Evaluation Rules:**

| Expression | Type Rule |
|------------|-----------|
| `ThisRef` | Declaring class type |
| `ParameterRef` | Parameter type from signature |
| `Local` | Look up in current typing |
| `BinopExpr` (arithmetic) | `IntType` if operands are `IntegerType`, else preserve |
| `BinopExpr` (comparison) | `BooleanType` |
| `BinopExpr` (shift) | `IntType` for integer operands |
| `CaughtExceptionRef` | LCSC of all possible exception types in trap |
| `ArrayRef` | Element type of array base |
| `FieldRef` | Field type from signature |
| `InvokeExpr` | Return type from method signature |
| `NewExpr` | Allocated class type |
| `NewArrayExpr` | Array type with element type |
| `CastExpr` | Target type of cast |
| `InstanceOfExpr` | `BooleanType` |
| `LengthExpr` | `IntType` |

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:106-230]()

### BytecodeHierarchy - Type System

The `BytecodeHierarchy` class implements type hierarchy operations:

**Key Operations:**

- **`lcas(Type a, Type b)`** - Least Common Ancestors
  - Returns set of all minimal common supertypes
  - Handles primitive types, arrays, references
  - Special handling for `Integer1Type`, `Integer127Type`, `Integer32767Type`

- **`ancestor(Type a, Type b)`** - Subtype Check
  - Returns true if `a` is a subtype of `b`
  - Handles primitive widening conversions

**Algorithm for Reference Types:**

1. Build ancestry tree from each type to `java.lang.Object`
2. Find all paths from type to Object through different interfaces
3. Compute least common nodes across paths
4. Return minimal set of common ancestors

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java:47-154]()

## Lambda and InvokeDynamic Processing

Java 8+ uses `invokedynamic` instructions for lambdas. Soot's `LambdaMetaFactory` generates synthetic classes to represent lambda expressions.

```mermaid
graph TB
    subgraph "Bytecode Input"
        InvokeDynamic["invokedynamic instruction"]
        Bootstrap["Bootstrap Method<br/>LambdaMetafactory.metafactory"]
        BootstrapArgs["Bootstrap Arguments<br/>samMethodType, implMethod, instantiatedMethodType"]
    end
    
    subgraph "LambdaMetaFactory Processing"
        LambdaMetaFactory["LambdaMetaFactory<br/>makeLambdaHelper()"]
        SyntheticClass["Generate Synthetic Class<br/>ClassName: enclosingClass$lambda$N"]
        Interfaces["implements FunctionalInterface"]
        CaptureFields["Capture Fields<br/>cap0, cap1, ..."]
    end
    
    subgraph "Generated Methods"
        Bootstrap_Method["bootstrap$ method<br/>static factory"]
        Constructor["<init> method<br/>captures → fields"]
        Dispatch["Dispatch method<br/>implements SAM"]
        Bridges["Bridge methods<br/>for type adaptation"]
    end
    
    subgraph "Method Bodies"
        BootstrapBody["new SyntheticClass(captures)<br/>return instance"]
        CtorBody["this.capN = paramN<br/>initialize fields"]
        DispatchBody["invoke implMethod<br/>with fields + params"]
        BridgeBody["adapt types<br/>call dispatch"]
    end
    
    subgraph "Integration"
        InvokeExpr["Replace invokedynamic<br/>with bootstrap$ call"]
        CallSite["CallSite returns<br/>functional interface instance"]
    end
    
    InvokeDynamic --> Bootstrap
    Bootstrap --> BootstrapArgs
    BootstrapArgs --> LambdaMetaFactory
    
    LambdaMetaFactory --> SyntheticClass
    SyntheticClass --> Interfaces
    SyntheticClass --> CaptureFields
    
    SyntheticClass --> Bootstrap_Method
    SyntheticClass --> Constructor
    SyntheticClass --> Dispatch
    SyntheticClass --> Bridges
    
    Bootstrap_Method --> BootstrapBody
    Constructor --> CtorBody
    Dispatch --> DispatchBody
    Bridges --> BridgeBody
    
    BootstrapBody --> InvokeExpr
    InvokeExpr --> CallSite
```

**Lambda Expression Processing Flow**

When Soot encounters an `invokedynamic` instruction for a lambda, `LambdaMetaFactory` generates a synthetic class that implements the functional interface, capturing variables in fields.

Sources: [src/main/java/soot/LambdaMetaFactory.java:53-243](), [src/main/java/soot/asm/AsmMethodSource.java:1920-2050]()

### Synthetic Class Structure

For a lambda like `(x) -> x + captured`, `LambdaMetaFactory` generates:

**Class Declaration:**
```
class EnclosingClass$lambda$42 implements FunctionalInterface {
    private final Type0 cap0;  // captured variable
    // ... more capture fields
}
```

**Bootstrap Method (Factory):**
- Name: `bootstrap$`
- Parameters: Types of captured variables
- Returns: Instance of functional interface
- Body: `new SyntheticClass(captures)`

**Constructor:**
- Parameters: Types of captured variables
- Body: Assigns parameters to capture fields

**Dispatch Method:**
- Name: Interface SAM method name
- Parameters: As declared in `samMethodType`
- Body: Invokes `implMethod` with fields + parameters
- Type adaptation for primitive widening

**Bridge Methods (if needed):**
- Handle type erasure or specialization
- Delegate to main dispatch method

Sources: [src/main/java/soot/LambdaMetaFactory.java:153-243](), [src/main/java/soot/LambdaMetaFactory.java:329-541]()

## Jimple to Dex Conversion

The `StmtVisitor` class converts Jimple statements back to Dalvik bytecode for Android code generation.

### Conversion Architecture

**Key Classes:**

| Class | Purpose |
|-------|---------|
| `StmtVisitor` | Implements `StmtSwitch` to visit Jimple statements |
| `ExprVisitor` | Converts Jimple expressions to Dex instructions |
| `ConstantVisitor` | Handles constant loading |
| `RegisterAllocator` | Assigns Dalvik registers to locals |
| `Insn` | Intermediate representation of Dex instruction |
| `AbstractPayload` | Switch/array data payloads |

**Conversion Process:**

1. **Register Allocation**
   - `RegisterAllocator` assigns register numbers to locals
   - Compatible types share registers
   - Parameters allocated first (high registers)

2. **Statement Conversion**
   - `StmtVisitor` visits each Jimple statement
   - Generates intermediate `Insn` objects
   - Tracks mappings: `Stmt → Insn`, `Insn → Instruction`

3. **Expression Handling**
   - `ExprVisitor` converts right-hand side expressions
   - Emits appropriate Dex opcodes (e.g., `IADD`, `INVOKE-VIRTUAL`)
   - Handles type-specific variants (e.g., `IGET` vs `IGET-WIDE`)

4. **Finalization**
   - Insert payloads for switches and array initialization
   - Compute instruction offsets
   - Generate final `BuilderInstruction` objects

Sources: [src/main/java/soot/toDex/StmtVisitor.java:116-228](), [src/main/java/soot/toDex/StmtVisitor.java:387-520]()

### Type-Specific Opcode Selection

Dex uses different opcodes for different types. The conversion logic selects appropriate opcodes:

**Array Access:**
```
Base Opcode + Offset:
AGET      + 0 = AGET       (int)
AGET      + 1 = AGET_WIDE  (long/double)
AGET      + 2 = AGET_OBJECT (reference)
AGET      + 3 = AGET_BOOLEAN
AGET      + 4 = AGET_BYTE
AGET      + 5 = AGET_CHAR
AGET      + 6 = AGET_SHORT
```

**Field Access:**
```
IGET/SGET variants follow same pattern
```

Sources: [src/main/java/soot/toDex/StmtVisitor.java:146-160](), [src/main/java/soot/toDex/StmtVisitor.java:642-741]()

## Common Challenges and Solutions

### Challenge 1: Register/Local Reuse

**Problem:** Bytecode reuses registers/locals for different types across control flow paths.

**Solution:** 
- `LocalSplitter` splits locals at type boundaries
- `SharedInitializationLocalSplitter` handles constant initialization conflicts
- Each use site gets appropriately typed local

Sources: [src/main/java/soot/toolkits/scalar/LocalSplitter.java:1-100](), [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java:62-165]()

### Challenge 2: Integer Type Ambiguity

**Problem:** Bytecode doesn't distinguish boolean/byte/char/short - all use `int`.

**Solution:**
- Use specialized integer types: `Integer1Type`, `Integer127Type`, `Integer32767Type`
- Type inference determines correct type from context
- Type promotion converts to concrete types (`BooleanType`, `ByteType`, etc.)

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:381-423](), [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java:39-85]()

### Challenge 3: Exception Handler Types

**Problem:** `CaughtExceptionRef` type must cover all possible thrown exceptions.

**Solution:**
- `AugEvalFunction.eval_()` computes LCSC of all trap exception types
- Handles phantom classes by defaulting to `Throwable`
- Special handling for multiple catch blocks

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:160-180]()

### Challenge 4: Array Type Inference

**Problem:** Operations like `a[i] = x` require knowing array element type, but base may be typed as `Object`.

**Solution:**
- `UseChecker` traces definitions back to `NewArrayExpr`
- Falls back to using type of assigned value
- Creates appropriate `ArrayType` wrapper

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java:244-310]()

### Challenge 5: Dalvik Type Coercion

**Problem:** Dalvik implicitly coerces between int/float and long/double in ways Java doesn't allow.

**Solution:**
- Special type promotion rules in `TypePromotionUseVisitor`
- Allow `IntegerType ↔ FloatType` conversions
- Allow `LongType ↔ DoubleType` conversions
- Cast insertion uses `DISCOURAGED_TARGET_TYPE` to minimize casts

Sources: [src/main/java/soot/dexpler/DexBody.java:813-998]()

## Performance Considerations

### Parallel Type Resolution

For large methods with many typing candidates, `TypeResolver.minCasts()` uses parallel execution:

```
if (sigma.size() > SINGLE_THREAD_LIMIT) {
    ExecutorService executionService = Executors.newFixedThreadPool(NUM_CORES);
    // Parallel cast counting
}
```

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:479-543]()

### Caching

- `UseChecker.UseCheckerCache` caches `LocalDefs` and `LocalUses` analyses
- `TypeResolver` reuses constraint system across iterations
- `AsmMethodSource` caches stack frames per instruction

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java:122-155](), [src/main/java/soot/asm/AsmMethodSource.java:352-359]()

### Optimization Passes

Both Dex and ASM processing apply optimization transforms:
- Dead assignment elimination
- Copy propagation  
- Constant folding
- Unreachable code elimination
- Local packing (register reduction)

These reduce the complexity of type inference and improve output quality.

Sources: [src/main/java/soot/dexpler/DexBody.java:730-1042](), [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java:1-100](), [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java:1-100]()

---

# Page: ASM Bytecode to Jimple

# ASM Bytecode to Jimple

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/FoundFile.java](src/main/java/soot/FoundFile.java)
- [src/main/java/soot/IFoundFile.java](src/main/java/soot/IFoundFile.java)
- [src/main/java/soot/JimpleClassProvider.java](src/main/java/soot/JimpleClassProvider.java)
- [src/main/java/soot/JimpleClassSource.java](src/main/java/soot/JimpleClassSource.java)
- [src/main/java/soot/LambdaMetaFactory.java](src/main/java/soot/LambdaMetaFactory.java)
- [src/main/java/soot/ModulePathSourceLocator.java](src/main/java/soot/ModulePathSourceLocator.java)
- [src/main/java/soot/ModuleRefType.java](src/main/java/soot/ModuleRefType.java)
- [src/main/java/soot/ModuleScene.java](src/main/java/soot/ModuleScene.java)
- [src/main/java/soot/ModuleUtil.java](src/main/java/soot/ModuleUtil.java)
- [src/main/java/soot/RefType.java](src/main/java/soot/RefType.java)
- [src/main/java/soot/Scene.java](src/main/java/soot/Scene.java)
- [src/main/java/soot/SootModuleInfo.java](src/main/java/soot/SootModuleInfo.java)
- [src/main/java/soot/SootModuleResolver.java](src/main/java/soot/SootModuleResolver.java)
- [src/main/java/soot/SootResolver.java](src/main/java/soot/SootResolver.java)
- [src/main/java/soot/SourceLocator.java](src/main/java/soot/SourceLocator.java)
- [src/main/java/soot/asm/AsmClassProvider.java](src/main/java/soot/asm/AsmClassProvider.java)
- [src/main/java/soot/asm/AsmClassSource.java](src/main/java/soot/asm/AsmClassSource.java)
- [src/main/java/soot/asm/AsmJava9ClassProvider.java](src/main/java/soot/asm/AsmJava9ClassProvider.java)
- [src/main/java/soot/asm/AsmMethodSource.java](src/main/java/soot/asm/AsmMethodSource.java)
- [src/main/java/soot/asm/AsmModuleClassProvider.java](src/main/java/soot/asm/AsmModuleClassProvider.java)
- [src/main/java/soot/asm/AsmUtil.java](src/main/java/soot/asm/AsmUtil.java)
- [src/main/java/soot/asm/MethodBuilder.java](src/main/java/soot/asm/MethodBuilder.java)
- [src/main/java/soot/asm/Operand.java](src/main/java/soot/asm/Operand.java)
- [src/main/java/soot/asm/SootClassBuilder.java](src/main/java/soot/asm/SootClassBuilder.java)
- [src/main/java/soot/asm/SootModuleInfoBuilder.java](src/main/java/soot/asm/SootModuleInfoBuilder.java)
- [src/main/java/soot/asm/StackFrame.java](src/main/java/soot/asm/StackFrame.java)
- [src/main/java/soot/dexpler/DalvikThrowAnalysis.java](src/main/java/soot/dexpler/DalvikThrowAnalysis.java)
- [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java](src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java)
- [src/main/java/soot/tagkit/ArtificialEntityTag.java](src/main/java/soot/tagkit/ArtificialEntityTag.java)
- [src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java](src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java)
- [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java)
- [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java)
- [src/main/java/soot/util/SharedCloseable.java](src/main/java/soot/util/SharedCloseable.java)
- [src/test/java/soot/ModuleUtilTest.java](src/test/java/soot/ModuleUtilTest.java)
- [src/test/java/soot/java9/LoadingTest.java](src/test/java/soot/java9/LoadingTest.java)
- [src/test/java/soot/portedtest/Issue1577Test.java](src/test/java/soot/portedtest/Issue1577Test.java)
- [src/test/java/soot/portedtest/LoadResource.java](src/test/java/soot/portedtest/LoadResource.java)
- [src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java](src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java)
- [src/test/resources/ported/Issue1577/g.class](src/test/resources/ported/Issue1577/g.class)
- [src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar](src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar)

</details>



## Purpose and Scope

This page documents how Soot converts Java bytecode (`.class` files) to Jimple intermediate representation using the ASM library. The conversion process involves reading bytecode instructions, simulating the JVM operand stack, and generating three-address code Jimple statements.

For information about converting Java source code to Jimple, see [Java Source to Jimple](#5.2). For Dex bytecode conversion, see [Dex to Jimple Conversion](#5.4).

## Overview

The ASM bytecode-to-Jimple conversion is a multi-stage pipeline that transforms stack-based JVM bytecode into register-based Jimple IR. The conversion uses the Visitor pattern from the ASM library to traverse class structures and simulate operand stack behavior during instruction processing.

### Conversion Pipeline

```mermaid
graph TD
    ClassFile[".class file"]
    AsmClassProvider["AsmClassProvider"]
    AsmClassSource["AsmClassSource"]
    ClassReader["ClassReader<br/>(ASM)"]
    SootClassBuilder["SootClassBuilder<br/>extends ClassVisitor"]
    MethodBuilder["MethodBuilder<br/>extends JSRInlinerAdapter"]
    SootClass["SootClass"]
    SootMethod["SootMethod"]
    AsmMethodSource["AsmMethodSource<br/>implements MethodSource"]
    JimpleBody["JimpleBody"]
    
    ClassFile --> AsmClassProvider
    AsmClassProvider --> AsmClassSource
    AsmClassSource --> ClassReader
    ClassReader --> SootClassBuilder
    SootClassBuilder --> SootClass
    SootClassBuilder --> MethodBuilder
    MethodBuilder --> SootMethod
    MethodBuilder --> AsmMethodSource
    AsmMethodSource -.->|"lazy: getBody()"| JimpleBody
    
    style AsmMethodSource fill:#ffcc99
    style SootClassBuilder fill:#99ccff
    style AsmClassSource fill:#99ff99
```

**Sources:** [src/main/java/soot/asm/AsmClassProvider.java](), [src/main/java/soot/asm/AsmClassSource.java](), [src/main/java/soot/asm/SootClassBuilder.java:70-282](), [src/main/java/soot/asm/MethodBuilder.java:61-73](), [src/main/java/soot/asm/AsmMethodSource.java:307-350]()

## Class Loading and Resolution

### AsmClassProvider

The `AsmClassProvider` locates and provides bytecode class files. It searches the classpath for `.class` files and returns an `AsmClassSource` when found.

| Component | Purpose |
|-----------|---------|
| `AsmClassProvider` | Searches classpath for class files |
| `AsmClassSource` | Wraps found class file, initiates resolution |
| `ClassReader` | ASM's bytecode reader |
| `SootClassBuilder` | Visitor that constructs `SootClass` |

**Sources:** [src/main/java/soot/SourceLocator.java:265-301](), [src/main/java/soot/asm/AsmClassSource.java]()

### SootClassBuilder Visitor

`SootClassBuilder` extends ASM's `ClassVisitor` to construct the `SootClass` structure. It visits class metadata, fields, methods, and annotations.

```mermaid
graph LR
    ClassReader["ClassReader"]
    SootClassBuilder["SootClassBuilder"]
    
    subgraph "Visitor Methods"
        visit["visit()<br/>class metadata"]
        visitField["visitField()<br/>field definitions"]
        visitMethod["visitMethod()<br/>method signatures"]
        visitAnnotation["visitAnnotation()<br/>annotations"]
        visitInnerClass["visitInnerClass()<br/>inner classes"]
    end
    
    subgraph "Created Objects"
        SootClass["SootClass"]
        SootField["SootField"]
        SootMethod["SootMethod"]
        MethodBuilder["MethodBuilder"]
    end
    
    ClassReader --> SootClassBuilder
    SootClassBuilder --> visit
    SootClassBuilder --> visitField
    SootClassBuilder --> visitMethod
    SootClassBuilder --> visitAnnotation
    SootClassBuilder --> visitInnerClass
    
    visit --> SootClass
    visitField --> SootField
    visitMethod --> SootMethod
    visitMethod --> MethodBuilder
```

**Key Methods:**

- `visit()`: Sets class name, modifiers, superclass, interfaces [src/main/java/soot/asm/SootClassBuilder.java:115-152]()
- `visitField()`: Creates `SootField` with type and constant values [src/main/java/soot/asm/SootClassBuilder.java:162-187]()
- `visitMethod()`: Creates `SootMethod` and `MethodBuilder` [src/main/java/soot/asm/SootClassBuilder.java:194-217]()
- `visitInnerClass()`: Records inner class relationships [src/main/java/soot/asm/SootClassBuilder.java:231-239]()

**Sources:** [src/main/java/soot/asm/SootClassBuilder.java:70-282]()

### Dependency Tracking

During class construction, `SootClassBuilder` tracks type dependencies in the `deps` set. This ensures referenced classes are resolved to at least `HIERARCHY` level.

**Sources:** [src/main/java/soot/asm/SootClassBuilder.java:100-112](), [src/main/java/soot/asm/AsmClassSource.java:47-90]()

## Method Body Conversion

### MethodBuilder

`MethodBuilder` extends `JSRInlinerAdapter` (which handles deprecated JSR/RET instructions) to visit method bytecode and metadata. It creates an `AsmMethodSource` but does not immediately convert the body.

| Field | Purpose |
|-------|---------|
| `method` | Target `SootMethod` |
| `parameterNames` | Array of parameter names from debug info |
| `slotToParameter` | Maps local variable slots to parameter indices |
| `visibleParamAnnotations` | Runtime-visible parameter annotations |

**Sources:** [src/main/java/soot/asm/MethodBuilder.java:61-93]()

### AsmMethodSource - Core Conversion Engine

`AsmMethodSource` implements `MethodSource` and performs the actual bytecode-to-Jimple conversion when `getBody()` is called. This lazy loading allows Soot to load class signatures without immediately processing method bodies.

```mermaid
graph TB
    subgraph "Input State"
        InsnList["InsnList<br/>ASM instruction list"]
        LocalVars["LocalVariableNode list<br/>debug info"]
        TryCatchBlocks["TryCatchBlockNode list<br/>exception handlers"]
        maxLocals["maxLocals<br/>local variable count"]
    end
    
    subgraph "Conversion State"
        stack["ArrayList&lt;Operand&gt; stack<br/>simulated operand stack"]
        frames["Map&lt;Insn, StackFrame&gt;<br/>stack state at each instruction"]
        locals["Map&lt;Integer, Local&gt;<br/>Jimple locals"]
        units["Map&lt;Insn, Unit&gt;<br/>generated Jimple units"]
        edges["Table&lt;Insn, Insn, Edge&gt;<br/>control flow edges"]
    end
    
    subgraph "Output"
        JimpleBody["JimpleBody"]
        Units["PatchingChain&lt;Unit&gt;"]
        Locals["Chain&lt;Local&gt;"]
        Traps["Chain&lt;Trap&gt;"]
    end
    
    InsnList --> stack
    InsnList --> frames
    maxLocals --> locals
    TryCatchBlocks --> Traps
    
    stack --> units
    frames --> units
    locals --> Locals
    
    units --> Units
    Units --> JimpleBody
    Locals --> JimpleBody
    Traps --> JimpleBody
```

**Key Fields:**

- `maxLocals`: Number of local variable slots
- `instructions`: ASM's `InsnList` containing bytecode
- `stack`: Simulated operand stack during conversion
- `frames`: Map storing `StackFrame` at each instruction
- `units`: Map from bytecode instruction to generated Jimple `Unit`
- `locals`: Map from local slot index to Jimple `Local`

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:320-350]()

## Operand Stack Simulation

### Operand Class

The `Operand` class represents a value on the simulated stack, tracking both the Jimple value and an optional stack-allocated local.

```mermaid
graph LR
    Operand["Operand"]
    
    subgraph "Fields"
        insn["AbstractInsnNode insn<br/>source instruction"]
        value["Value value<br/>Jimple value"]
        stack["Local stack<br/>stack-allocated local"]
        stackOrValue["stackOrValue()<br/>returns stack or value"]
    end
    
    Operand --> insn
    Operand --> value
    Operand --> stack
    Operand --> stackOrValue
```

**Stack Management:**

When a value needs to be materialized (e.g., used multiple times or accessed after other stack operations), a temporary local is created:

```java
Local l = newStackLocal();  // Creates $stack0, $stack1, etc.
AssignStmt as = Jimple.v().newAssignStmt(l, operand.value);
```

**Sources:** [src/main/java/soot/asm/Operand.java](), [src/main/java/soot/asm/AsmMethodSource.java:473-495]()

### Stack Operations

`AsmMethodSource` provides methods to manipulate the operand stack:

| Method | Purpose |
|--------|---------|
| `push(Operand)` | Push single-word value |
| `pushDual(Operand)` | Push double-word value (long/double) |
| `pop()` | Pop single-word value |
| `popDual()` | Pop double-word value |
| `popLocal()` | Pop and materialize to local if needed |
| `popImmediate()` | Pop and materialize if not local/constant |

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:423-533]()

### StackFrame

`StackFrame` captures the operand stack and local variable state at a specific instruction. It's used for tracking types through control flow and merging states at branch targets.

```mermaid
graph TB
    StackFrame["StackFrame"]
    
    subgraph "State"
        in["Operand[] in<br/>input operands"]
        out["Operand[] out<br/>output operands"]
        boxes["ValueBox[] boxes<br/>use boxes"]
    end
    
    subgraph "Methods"
        mergeIn["mergeIn()<br/>merge operand at branch"]
        in_method["in()<br/>set input operands"]
        out_method["out()<br/>set output operands"]
    end
    
    StackFrame --> in
    StackFrame --> out
    StackFrame --> boxes
    StackFrame --> mergeIn
    StackFrame --> in_method
    StackFrame --> out_method
```

**Sources:** [src/main/java/soot/asm/StackFrame.java](), [src/main/java/soot/asm/AsmMethodSource.java:352-359]()

## Instruction Conversion

### Conversion Process

The conversion iterates through bytecode instructions, simulating stack behavior and generating Jimple statements. Instructions are processed using a worklist algorithm to handle control flow.

```mermaid
graph TD
    Start["Start Conversion"]
    InitWorklist["Initialize worklist<br/>with first instruction"]
    PopWorklist["Pop instruction<br/>from worklist"]
    GetFrame["Get/create StackFrame<br/>for instruction"]
    ConvertInsn["Convert instruction<br/>based on opcode"]
    UpdateStack["Update operand stack"]
    GenUnit["Generate Jimple Unit"]
    AddSuccessors["Add successor<br/>instructions to worklist"]
    Done["Build JimpleBody"]
    
    Start --> InitWorklist
    InitWorklist --> PopWorklist
    PopWorklist --> GetFrame
    GetFrame --> ConvertInsn
    ConvertInsn --> UpdateStack
    UpdateStack --> GenUnit
    GenUnit --> AddSuccessors
    AddSuccessors --> PopWorklist
    PopWorklist --> Done
```

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1300-1500]()

### Field Instructions

Field access instructions (`GETFIELD`, `GETSTATIC`, `PUTFIELD`, `PUTSTATIC`) are converted to Jimple field references.

**Example: GETFIELD conversion**

```
// Bytecode: GETFIELD java/lang/System.out:Ljava/io/PrintStream;
// Stack: [objectref] -> [value]
// Jimple: $stack0 = base.<java.io.PrintStream: java.io.PrintStream out>
```

**Process:**
1. Pop base object (for instance fields)
2. Create `InstanceFieldRef` or `StaticFieldRef`
3. Wrap in `Operand` and push to stack

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:619-713]()

### Method Invocation

Method calls are converted based on invoke type:

| Bytecode | Jimple Expression |
|----------|-------------------|
| `INVOKEVIRTUAL` | `VirtualInvokeExpr` |
| `INVOKESPECIAL` | `SpecialInvokeExpr` |
| `INVOKESTATIC` | `StaticInvokeExpr` |
| `INVOKEINTERFACE` | `InterfaceInvokeExpr` |
| `INVOKEDYNAMIC` | `DynamicInvokeExpr` |

**Example conversion:**

```
// Bytecode: INVOKEVIRTUAL println:(Ljava/lang/String;)V
// Stack: [objectref, arg1] -> []
// Jimple: virtualinvoke r0.<java.io.PrintStream: void println(java.lang.String)>(r1)
```

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1800-2000]()

### Arithmetic and Logic Instructions

Binary operations pop two operands, create a `BinopExpr`, and push the result.

**Example: IADD**

```
// Bytecode: IADD
// Stack: [value1, value2] -> [result]
// Jimple: $stack0 = value1 + value2
```

Conversion process:
1. Pop two operands
2. Create appropriate `BinopExpr` (AddExpr, SubExpr, MulExpr, etc.)
3. Wrap in `Operand` and push

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:2100-2300]()

### Array Operations

Array access instructions manage array base and index operands:

**AALOAD (array load):**
```
// Bytecode: AALOAD
// Stack: [arrayref, index] -> [value]
// Jimple: $stack0 = arrayref[index]
```

**AASTORE (array store):**
```
// Bytecode: AASTORE
// Stack: [arrayref, index, value] -> []
// Jimple: arrayref[index] = value
```

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:768-823]()

### Constant Instructions

Constant push instructions (`ICONST_0`, `LDC`, etc.) create `Constant` values:

| Bytecode Pattern | Jimple Constant |
|-----------------|-----------------|
| `ICONST_0` to `ICONST_5` | `IntConstant.v(0)` to `IntConstant.v(5)` |
| `LCONST_0`, `LCONST_1` | `LongConstant.v(0)`, `LongConstant.v(1)` |
| `ACONST_NULL` | `NullConstant.v()` |
| `LDC` | `IntConstant`, `StringConstant`, `ClassConstant`, etc. |

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:724-754](), [src/main/java/soot/asm/AsmMethodSource.java:2500-2700]()

## Control Flow

### Branch Instructions

Conditional and unconditional branches are converted to Jimple control flow statements.

```mermaid
graph LR
    subgraph "Bytecode Branches"
        GOTO["GOTO"]
        IF_ICMPEQ["IF_ICMPEQ"]
        IFNULL["IFNULL"]
        TABLESWITCH["TABLESWITCH"]
        LOOKUPSWITCH["LOOKUPSWITCH"]
    end
    
    subgraph "Jimple Statements"
        GotoStmt["GotoStmt"]
        IfStmt["IfStmt"]
        TableSwitchStmt["TableSwitchStmt"]
        LookupSwitchStmt["LookupSwitchStmt"]
    end
    
    GOTO --> GotoStmt
    IF_ICMPEQ --> IfStmt
    IFNULL --> IfStmt
    TABLESWITCH --> TableSwitchStmt
    LOOKUPSWITCH --> LookupSwitchStmt
```

**Conditional branches:**
- Pop operands from stack
- Create `ConditionExpr` (EqExpr, LtExpr, etc.)
- Create `IfStmt` with target label
- Add target instruction to worklist

**Switch statements:**
- Pop switch value
- Create case-to-target mapping
- Generate `TableSwitchStmt` or `LookupSwitchStmt`

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:2900-3100]()

### Label Management

The conversion maintains a mapping from ASM `LabelNode` to Jimple `UnitBox` for branch targets:

```java
Map<LabelNode, Collection<UnitBox>> labels
```

When a branch targets a label:
1. Create `UnitBox` for the target
2. Add to `labels` multimap
3. Later, when target instruction is converted, patch all referring `UnitBox`es

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1550-1600]()

## Exception Handling

### Try-Catch Block Conversion

ASM's `TryCatchBlockNode` list is converted to Jimple `Trap` objects. Each trap specifies:
- `beginUnit`: First protected unit
- `endUnit`: First unprotected unit (exclusive)
- `handlerUnit`: Exception handler entry
- `exception`: Caught exception type

```mermaid
graph TD
    TryCatchBlocks["List&lt;TryCatchBlockNode&gt;"]
    
    subgraph "Trap Creation"
        beginLabel["begin LabelNode"]
        endLabel["end LabelNode"]
        handlerLabel["handler LabelNode"]
        exceptionType["exception type"]
    end
    
    subgraph "Jimple Traps"
        Trap["Trap"]
        beginUnit["beginUnit"]
        endUnit["endUnit"]
        handlerUnit["handlerUnit"]
        CaughtExceptionRef["CaughtExceptionRef"]
    end
    
    TryCatchBlocks --> beginLabel
    TryCatchBlocks --> endLabel
    TryCatchBlocks --> handlerLabel
    TryCatchBlocks --> exceptionType
    
    beginLabel --> beginUnit
    endLabel --> endUnit
    handlerLabel --> handlerUnit
    exceptionType --> Trap
    
    beginUnit --> Trap
    endUnit --> Trap
    handlerUnit --> Trap
    
    handlerUnit --> CaughtExceptionRef
```

**Trap handler entry:**

The first statement in an exception handler is typically:
```
l0 := @caughtexception
```

Where `l0` is a local of the caught exception type.

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:1650-1750](), [src/main/java/soot/asm/AsmMethodSource.java:325-326]()

### Inline Exception Handlers

Some exception scenarios are handled inline without explicit try-catch blocks. These are tracked separately in `inlineExceptionLabels` and `inlineExceptionHandlers`.

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:326-328]()

## Type Resolution

### Type Conversion

ASM type descriptors are converted to Soot types using `AsmUtil`:

| ASM Descriptor | Soot Type |
|----------------|-----------|
| `I` | `IntType.v()` |
| `J` | `LongType.v()` |
| `F` | `FloatType.v()` |
| `D` | `DoubleType.v()` |
| `Z` | `BooleanType.v()` |
| `Ljava/lang/String;` | `RefType.v("java.lang.String")` |
| `[I` | `ArrayType.v(IntType.v(), 1)` |

**Method descriptors:**

Method descriptor strings like `(Ljava/lang/String;I)V` are parsed into parameter type list and return type.

**Sources:** [src/main/java/soot/asm/AsmUtil.java:94-134](), [src/main/java/soot/asm/AsmUtil.java:280-340]()

### Module-Aware Types

For Java 9+ modules, `RefType` creation may use `ModuleRefType` when module information is available:

```java
if (ModuleUtil.module_mode()) {
    return ModuleRefType.v(className, moduleName);
}
return RefType.v(className);
```

**Sources:** [src/main/java/soot/asm/AsmUtil.java:69-74](), [src/main/java/soot/ModuleRefType.java]()

## Lambda and InvokeDynamic

### InvokeDynamic Handling

`INVOKEDYNAMIC` instructions for lambda expressions and method references are handled specially. When the bootstrap method is `LambdaMetafactory.metafactory`, Soot generates synthetic classes.

**Process:**
1. Parse bootstrap method arguments
2. Identify functional interface and implementation method
3. Call `LambdaMetaFactory.makeLambdaHelper()` to generate thunk class
4. Convert `INVOKEDYNAMIC` to static invocation of bootstrap method

**Generated thunk class contains:**
- Constructor storing captured variables
- Method implementing functional interface
- Static bootstrap method returning instance

**Sources:** [src/main/java/soot/asm/AsmMethodSource.java:312-319](), [src/main/java/soot/asm/AsmMethodSource.java:2300-2500](), [src/main/java/soot/LambdaMetaFactory.java:77-243]()

## Summary of Key Classes

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `AsmClassProvider` | Locates class files on classpath | `find()` |
| `AsmClassSource` | Initiates class resolution | `resolve()` |
| `SootClassBuilder` | Builds `SootClass` structure via visitor pattern | `visit()`, `visitMethod()`, `visitField()` |
| `MethodBuilder` | Visits method metadata and bytecode | `visitLocalVariable()`, `visitAnnotation()` |
| `AsmMethodSource` | Converts bytecode to Jimple | `getBody()`, `convertInsn()` |
| `Operand` | Represents stack operand | `stackOrValue()` |
| `StackFrame` | Tracks stack state at instruction | `mergeIn()`, `in()`, `out()` |
| `AsmUtil` | Type conversion utilities | `toJimpleType()`, `toJimpleDesc()` |

**Sources:** [src/main/java/soot/asm/AsmClassProvider.java](), [src/main/java/soot/asm/AsmClassSource.java](), [src/main/java/soot/asm/SootClassBuilder.java](), [src/main/java/soot/asm/MethodBuilder.java](), [src/main/java/soot/asm/AsmMethodSource.java](), [src/main/java/soot/asm/Operand.java](), [src/main/java/soot/asm/StackFrame.java](), [src/main/java/soot/asm/AsmUtil.java]()

---

# Page: Java Source to Jimple

# Java Source to Jimple

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGES](CHANGES)
- [background6.gif](background6.gif)
- [credits](credits)
- [eclipse/background6.gif](eclipse/background6.gif)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java)
- [eclipse/different-main.html](eclipse/different-main.html)
- [eclipse/eclipse-plugin-install.html](eclipse/eclipse-plugin-install.html)
- [eclipse/index.html](eclipse/index.html)
- [eclipse/soot-eclipse-plugin-howto.html](eclipse/soot-eclipse-plugin-howto.html)
- [index.html](index.html)
- [soot_download.html](soot_download.html)
- [soot_in_eclipse_howto.html](soot_in_eclipse_howto.html)
- [tutorial/pldi03/eclipse-attributes.tex](tutorial/pldi03/eclipse-attributes.tex)

</details>



## Purpose and Scope

This document describes how Soot converts Java source code (`.java` files) into Jimple intermediate representation. The conversion uses a JastAdd-based frontend to parse Java source into an Abstract Syntax Tree (AST), which is then transformed into Jimple's three-address code format.

For bytecode-to-Jimple conversion (`.class` files), see [ASM Bytecode to Jimple](#5.1). For Android DEX conversion, see [Dex to Jimple Conversion](#5.4).

Sources: [CHANGES:122-126](), [index.html:32]()

---

## JastAdd Frontend Architecture

Soot uses the **JastAdd** attribute grammar system as its primary Java source frontend. JastAdd was integrated into Soot starting with version 2.3.0, replacing the older Polyglot-based frontend. The JastAdd frontend provides full support for Java 5+ language features including generics, annotations, enhanced for loops, varargs, and enums.

```mermaid
graph TB
    subgraph "Input"
        JavaFiles[".java Source Files"]
    end
    
    subgraph "JastAdd Frontend"
        Parser["JastAdd Parser<br/>(soot.javaToJimple)"]
        AST["Abstract Syntax Tree<br/>(Java AST Nodes)"]
        Attributes["Attribute Evaluation<br/>(Type Resolution, Name Analysis)"]
    end
    
    subgraph "Jimple Generation"
        JimpleBodyBuilder["JimpleBodyBuilder<br/>(AST → Jimple)"]
        InitialResolver["InitialResolver<br/>(Dependency Analysis)"]
    end
    
    subgraph "Output"
        JimpleBody["JimpleBody<br/>(3-address IR)"]
    end
    
    JavaFiles --> Parser
    Parser --> AST
    AST --> Attributes
    Attributes --> JimpleBodyBuilder
    JimpleBodyBuilder --> InitialResolver
    InitialResolver --> JimpleBody
```

**Diagram: Java Source to Jimple Pipeline**

The JastAdd system uses an attribute grammar approach where semantic information (types, bindings, etc.) is computed through attributes defined on AST nodes. This enables clean separation between parsing and semantic analysis.

Sources: [CHANGES:122-126](), [credits:39-41]()

---

## AST Generation and Parsing

The JastAdd parser processes Java source files and constructs a complete Abstract Syntax Tree representing the program structure. The AST includes nodes for all Java constructs: classes, methods, statements, expressions, and declarations.

| Component | Location | Responsibility |
|-----------|----------|----------------|
| **JastAdd Parser** | `soot.javaToJimple` | Lexical and syntactic analysis of Java source |
| **AST Nodes** | JastAdd-generated classes | Represent program structure (classes, methods, statements) |
| **Attribute System** | JastAdd attributes | Type checking, name resolution, control flow |

The parser handles the full Java language specification, including:
- **Java 5 Features**: Generics with type erasure, annotations, enhanced for loops, autoboxing, varargs, enums, static imports
- **Java 7 Features**: Diamond operator, multi-catch, try-with-resources, binary literals, underscores in numeric literals
- **Java 8 Features**: Lambda expressions (see [Lambda Expression Processing](#5.3)), method references, default methods, type annotations

Sources: [CHANGES:32](), [CHANGES:122-126](), [index.html:135-136]()

---

## JimpleBodyBuilder: AST to Jimple Conversion

The `JimpleBodyBuilder` class is responsible for traversing the JastAdd AST and generating corresponding Jimple code. This conversion transforms Java's complex expression trees and control flow into Jimple's simpler three-address code format.

```mermaid
graph LR
    subgraph "Java AST Constructs"
        MethodDecl["Method Declaration"]
        Statements["Statements<br/>(if, while, for, try)"]
        Expressions["Expressions<br/>(a + b * c)"]
        Variables["Variable Declarations"]
    end
    
    subgraph "Conversion Process"
        BodyBuilder["JimpleBodyBuilder"]
        TempGen["Temporary Variable<br/>Generation"]
        Linearize["Expression<br/>Linearization"]
        CFG["Control Flow<br/>Construction"]
    end
    
    subgraph "Jimple Output"
        Units["Jimple Units<br/>(Statements)"]
        Locals["Local Variables<br/>(Typed)"]
        Traps["Exception Handlers<br/>(Traps)"]
    end
    
    MethodDecl --> BodyBuilder
    Statements --> BodyBuilder
    Expressions --> BodyBuilder
    Variables --> BodyBuilder
    
    BodyBuilder --> TempGen
    BodyBuilder --> Linearize
    BodyBuilder --> CFG
    
    TempGen --> Locals
    Linearize --> Units
    CFG --> Traps
```

**Diagram: AST to Jimple Transformation**

### Key Transformation Steps

1. **Expression Decomposition**: Complex nested expressions are broken into sequences of three-address statements
   - Input: `x = (a + b) * (c - d);`
   - Output: Three Jimple statements with temporary variables

2. **Control Flow Lowering**: High-level control structures are converted to conditional and unconditional branches
   - `for` loops → initialization, condition checks, goto statements
   - `try-catch-finally` → trap tables and explicit control flow

3. **Type Information Preservation**: All Jimple variables are explicitly typed based on AST type information

4. **Local Variable Management**: Java local variables and introduced temporaries are managed in Jimple's local variable table

Sources: [CHANGES:122-126]()

---

## InitialResolver: Dependency Analysis

The `InitialResolver` component handles dependency analysis during source-to-Jimple conversion. It identifies which classes are referenced by the source code being processed and ensures they are available for type resolution.

### Resolution Process

| Phase | Action |
|-------|--------|
| **Reference Collection** | Scan AST for class/interface references |
| **Dependency Loading** | Resolve and load referenced classes |
| **Type Validation** | Ensure all types are available and well-formed |
| **Symbol Table Update** | Register resolved types in Scene |

The resolver integrates with Soot's `Scene` class loading infrastructure to ensure that all required classes are loaded before Jimple generation completes. This is necessary because Jimple includes explicit type information that must be validated.

Sources: Diagram 2 in architecture overview

---

## Java Language Feature Support

### Supported Java Versions

The JastAdd frontend supports Java versions from 5 through 8+, with different feature sets:

```mermaid
graph TB
    Java5["Java 5<br/>Generics, Annotations,<br/>Enhanced For, Varargs, Enums"]
    Java7["Java 7<br/>Diamond Operator,<br/>Multi-catch,<br/>Try-with-resources"]
    Java8["Java 8<br/>Lambdas,<br/>Method References,<br/>Default Methods"]
    
    Java5 --> Java7
    Java7 --> Java8
    
    Jimple["Jimple IR<br/>(Unified Representation)"]
    
    Java5 --> Jimple
    Java7 --> Jimple
    Java8 --> Jimple
```

**Diagram: Java Version Support**

### Special Feature Handling

**Generics**: Type parameters are erased during conversion to Jimple, following Java's type erasure semantics. Type bounds and wildcard information is not preserved in Jimple.

**Annotations**: Both runtime-visible and source-level annotations are processed. Runtime annotations are preserved if the `-p jb preserve-source-annotations` option is set (see [Configuration System](#2)).

**Lambda Expressions**: Lambdas are converted to synthetic classes via `LambdaMetaFactory` (see [Lambda Expression Processing](#5.3)). The JastAdd frontend identifies lambda expressions and delegates their processing to the lambda handling infrastructure.

**Enhanced For Loops**: Converted to explicit iterator-based loops or array index loops in Jimple.

Sources: [CHANGES:122-126](), [CHANGES:32](), [CHANGES:136-141]()

---

## Integration with Soot Pipeline

The Java source frontend integrates into Soot's standard processing pipeline through the `jj` (Java to Jimple) pack:

### Pack Integration

| Pack | Phase | Purpose |
|------|-------|---------|
| **jj** | Body Creation | Invokes JastAdd parser and JimpleBodyBuilder |
| **jb** | Jimple Body Creation | Applies initial cleanup and type resolution |
| **jtp** | Jimple Transformation | Runs optimizations on generated Jimple |

```mermaid
graph LR
    SourceFiles[".java Files"]
    
    JJPack["jj Pack<br/>(Java to Jimple)"]
    JBPack["jb Pack<br/>(Body Creation)"]
    JTPPack["jtp Pack<br/>(Transformation)"]
    
    Output["Optimized Jimple"]
    
    SourceFiles --> JJPack
    JJPack --> JBPack
    JBPack --> JTPPack
    JTPPack --> Output
```

**Diagram: Pipeline Integration**

### Activation

The Java source frontend is automatically activated when:
- Input files have `.java` extension
- The `-src-prec java` option is specified to prioritize Java source over class files

To explicitly request the older Polyglot frontend (Java 1.4 only), use the `-polyglot` command-line option.

Sources: [CHANGES:122-126](), [index.html:43-44]()

---

## Comparison with Other Frontends

### JastAdd vs Polyglot

| Feature | JastAdd Frontend | Polyglot Frontend (deprecated) |
|---------|------------------|--------------------------------|
| Java Version | Java 5, 7, 8+ | Java 1.4 only |
| Generics Support | Full support | None |
| Annotations | Full support | None |
| Status | Primary frontend | Legacy (`-polyglot` option) |

### Java Source vs Bytecode Processing

| Aspect | Java Source (JastAdd) | Bytecode (ASM) |
|--------|----------------------|----------------|
| Input Format | `.java` files | `.class` files |
| Type Information | From source declarations | From bytecode descriptors |
| Local Variable Names | Preserved from source | From debug info if available |
| Processing Speed | Slower (requires parsing) | Faster (direct bytecode read) |
| Use Case | Source code analysis, development | Production analysis, obfuscated code |

Most analysis workflows use bytecode processing (see [ASM Bytecode to Jimple](#5.1)) because:
- Java source is not always available
- Bytecode is the actual executed form
- Processing is faster

Java source processing is valuable when:
- Analyzing open-source projects with available source
- Preserving original variable names and structure
- Developing source-level tools
- Teaching and demonstration purposes

Sources: [CHANGES:122-126](), [CHANGES:53-54]()

---

## Configuration Options

The Java source frontend can be configured through Soot's options system:

| Option | Effect |
|--------|--------|
| `-src-prec java` | Prefer `.java` files over `.class` files |
| `-polyglot` | Use legacy Polyglot frontend (Java 1.4 only) |
| `-p jb preserve-source-annotations` | Preserve SOURCE-level annotations |
| `-keep-line-number` | Preserve line number information (default: true) |

For detailed option configuration, see [Command-Line Options](#2.2) and [Phase Options](#2.3).

Sources: [CHANGES:136-141](), [CHANGES:65-67](), [index.html:130-131]()

---

# Page: Lambda Expression Processing

# Lambda Expression Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/LambdaMetaFactory.java](src/main/java/soot/LambdaMetaFactory.java)
- [src/main/java/soot/asm/AsmClassSource.java](src/main/java/soot/asm/AsmClassSource.java)
- [src/main/java/soot/asm/AsmMethodSource.java](src/main/java/soot/asm/AsmMethodSource.java)
- [src/main/java/soot/asm/AsmUtil.java](src/main/java/soot/asm/AsmUtil.java)
- [src/main/java/soot/asm/MethodBuilder.java](src/main/java/soot/asm/MethodBuilder.java)
- [src/main/java/soot/asm/Operand.java](src/main/java/soot/asm/Operand.java)
- [src/main/java/soot/asm/SootClassBuilder.java](src/main/java/soot/asm/SootClassBuilder.java)
- [src/main/java/soot/asm/StackFrame.java](src/main/java/soot/asm/StackFrame.java)
- [src/main/java/soot/dexpler/DalvikThrowAnalysis.java](src/main/java/soot/dexpler/DalvikThrowAnalysis.java)
- [src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java](src/main/java/soot/jimple/toolkits/scalar/ConstantPropagatorUtils.java)
- [src/main/java/soot/tagkit/ArtificialEntityTag.java](src/main/java/soot/tagkit/ArtificialEntityTag.java)
- [src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java](src/main/java/soot/tagkit/VisibilityLocalVariableAnnotationTag.java)
- [src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/AbstractThrowAnalysis.java)
- [src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java](src/main/java/soot/toolkits/exceptions/UnitThrowAnalysis.java)
- [src/test/java/soot/portedtest/Issue1577Test.java](src/test/java/soot/portedtest/Issue1577Test.java)
- [src/test/java/soot/portedtest/LoadResource.java](src/test/java/soot/portedtest/LoadResource.java)
- [src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java](src/test/java/soot/toolkits/exceptions/ExceptionTestUtility.java)
- [src/test/resources/ported/Issue1577/g.class](src/test/resources/ported/Issue1577/g.class)
- [src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar](src/test/resources/ported/Issue1580/jpush-android_v3.0.5.jar)

</details>



## Purpose and Scope

This document describes how Soot processes Java lambda expressions and method references during bytecode-to-Jimple conversion. Lambda expressions in Java bytecode are represented using `invokedynamic` instructions with bootstrap methods from `java.lang.invoke.LambdaMetaFactory`. Soot transforms these into synthetic classes that implement functional interfaces. This processing is part of the ASM bytecode conversion pipeline.

For information about general bytecode-to-Jimple conversion, see [ASM Bytecode to Jimple](#5.1). For Java source-level lambda handling, see [Java Source to Jimple](#5.2).

---

## Lambda Processing Architecture

When the JVM compiler encounters a lambda expression or method reference, it generates an `invokedynamic` instruction with a bootstrap method pointing to `LambdaMetaFactory.metafactory` or `LambdaMetaFactory.altMetafactory`. Soot intercepts these instructions during bytecode reading and generates synthetic "thunk" classes that implement the functional interface.

```mermaid
graph TB
    subgraph "Bytecode Input"
        Invokedynamic["invokedynamic instruction<br/>BSM: LambdaMetaFactory::metafactory"]
        BootstrapArgs["Bootstrap Arguments:<br/>- samMethodType (MethodType)<br/>- implMethod (MethodHandle)<br/>- instantiatedMethodType (MethodType)<br/>- flags (IntConstant)"]
    end
    
    subgraph "Detection - AsmMethodSource"
        Visit["visitInvokeDynamicInsn()"]
        CheckSig["Check bootstrap method signature<br/>METAFACTORY_SIGNATURE or<br/>ALT_METAFACTORY_SIGNATURE"]
    end
    
    subgraph "Generation - LambdaMetaFactory"
        MakeLambda["makeLambdaHelper()"]
        CreateClass["Create synthetic class<br/>e.g., EnclosingClass$$lambda$$0"]
        AddFields["Add capture fields<br/>(cap0, cap1, ...)"]
        AddMethods["Add methods:<br/>- constructor<br/>- bootstrap$<br/>- dispatch method(s)"]
    end
    
    subgraph "Output"
        SyntheticClass["SootClass with<br/>ArtificialEntityTag"]
        JimpleBodies["Jimple method bodies<br/>via ThunkMethodSource"]
    end
    
    Invokedynamic --> Visit
    BootstrapArgs --> Visit
    Visit --> CheckSig
    CheckSig --> MakeLambda
    MakeLambda --> CreateClass
    CreateClass --> AddFields
    AddFields --> AddMethods
    AddMethods --> SyntheticClass
    SyntheticClass --> JimpleBodies
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:1-771](), [src/main/java/soot/asm/AsmMethodSource.java:312-318](), [src/main/java/soot/asm/MethodBuilder.java:328-343]()

---

## Invokedynamic Detection

The ASM frontend encounters `invokedynamic` instructions during method body processing. The `MethodBuilder` class receives these via the `visitInvokeDynamicInsn` callback, which stores the instruction for later conversion.

```mermaid
graph LR
    subgraph "ASM ClassReader"
        ClassRead["ClassReader.accept()"]
    end
    
    subgraph "MethodBuilder"
        VisitInvoke["visitInvokeDynamicInsn()<br/>(name, descriptor,<br/>bootstrapMethodHandle,<br/>bootstrapMethodArguments)"]
        StoreInsn["Store in InsnList"]
    end
    
    subgraph "AsmMethodSource"
        ConvertDyn["convertInvokeDynamicInsn()"]
        CheckBSM["Check if bootstrap method is<br/>LambdaMetaFactory::metafactory<br/>or altMetafactory"]
        CallFactory["Call LambdaMetaFactory.v()<br/>.makeLambdaHelper()"]
    end
    
    ClassRead --> VisitInvoke
    VisitInvoke --> StoreInsn
    StoreInsn --> ConvertDyn
    ConvertDyn --> CheckBSM
    CheckBSM -->|"Match"| CallFactory
```

The bootstrap method signatures checked are:

| Signature Type | Method Reference |
|----------------|------------------|
| Standard | `<java.lang.invoke.LambdaMetafactory: java.lang.invoke.CallSite metafactory(...)>` |
| Alternate | `<java.lang.invoke.LambdaMetafactory: java.lang.invoke.CallSite altMetafactory(...)>` |

Sources: [src/main/java/soot/asm/MethodBuilder.java:328-343](), [src/main/java/soot/asm/AsmMethodSource.java:312-318](), [src/main/java/soot/asm/AsmMethodSource.java:1598-1668]()

---

## Synthetic Class Structure

`LambdaMetaFactory.makeLambdaHelper()` creates a synthetic class that implements the functional interface. The class name follows the pattern `EnclosingClass$implMethodName__N` where N is a unique counter.

```mermaid
graph TB
    subgraph "Generated Synthetic Class"
        ClassName["Class Name:<br/>EnclosingClass$$implMethod__uniqN"]
        Modifiers["Modifiers: PUBLIC | FINAL"]
        Superclass["Superclass: java.lang.Object"]
        Interface["Implements: Functional Interface"]
        Tag["Tagged: ArtificialEntityTag"]
        
        subgraph "Fields"
            CapFields["Captured variables:<br/>cap0: Type0<br/>cap1: Type1<br/>..."]
        end
        
        subgraph "Methods"
            Constructor["&lt;init&gt;(Type0, Type1, ...)<br/>Constructor: copies captures to fields"]
            Bootstrap["bootstrap$(Type0, Type1, ...)<br/>Static factory method"]
            Dispatch["samMethodName(...)<br/>Dispatch method(s)"]
        end
    end
    
    ClassName --> Modifiers
    ClassName --> Superclass
    ClassName --> Interface
    ClassName --> Tag
    ClassName --> CapFields
    ClassName --> Constructor
    ClassName --> Bootstrap
    ClassName --> Dispatch
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:159-190](), [src/main/java/soot/LambdaMetaFactory.java:193-198](), [src/main/java/soot/LambdaMetaFactory.java:213-229]()

---

## Method Body Generation

Each method in the synthetic class uses `ThunkMethodSource` to generate its Jimple body on demand. The `ThunkMethodSource` inner class implements `MethodSource` and generates different bodies depending on the method name.

### Constructor Body Generation

The constructor initializes captured variable fields from parameters:

```mermaid
graph TB
    GetInitBody["getInitBody()"]
    
    subgraph "Generated Jimple Statements"
        This["@this := @this: ThunkClass"]
        Params["@parameter0 := @parameter0: Type0<br/>@parameter1 := @parameter1: Type1<br/>..."]
        SuperCall["specialinvoke @this.&lt;java.lang.Object: void &lt;init&gt;()&gt;()"]
        Assigns["@this.cap0 = @parameter0<br/>@this.cap1 = @parameter1<br/>..."]
        Return["return"]
    end
    
    GetInitBody --> This
    This --> Params
    Params --> SuperCall
    SuperCall --> Assigns
    Assigns --> Return
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:386-418]()

### Bootstrap Method Body Generation

The static `bootstrap$` method creates a new instance of the thunk class:

```mermaid
graph TB
    GetBootstrap["getBootstrapBody()"]
    
    subgraph "Generated Jimple Statements"
        Params["@parameter0 := @parameter0: Type0<br/>..."]
        NewInstance["$temp = new ThunkClass"]
        CallConstructor["specialinvoke $temp.&lt;init&gt;(...)"]
        Return["return $temp"]
    end
    
    GetBootstrap --> Params
    Params --> NewInstance
    NewInstance --> CallConstructor
    CallConstructor --> Return
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:420-440]()

### Dispatch Method Body Generation

The dispatch method implements the functional interface by invoking the target implementation method:

```mermaid
graph TB
    GetInvoke["getInvokeBody()"]
    
    subgraph "Parameter Processing"
        Identity["@this := @this: ThunkClass<br/>@parameterN := @parameterN: ParamType"]
        NarrowCast["Narrowing casts to<br/>instantiatedMethodType"]
    end
    
    subgraph "Argument Preparation"
        LoadCaptures["Load captured fields:<br/>$cap0 = @this.cap0<br/>$cap1 = @this.cap1"]
        AdaptArgs["Adapt arguments via:<br/>- boxing/unboxing<br/>- widening conversions<br/>- reference casts"]
    end
    
    subgraph "Invocation"
        DetermineKind["Determine invocation kind<br/>from MethodHandle.Kind"]
        InvokeImpl["Invoke implementation:<br/>- REF_INVOKE_STATIC<br/>- REF_INVOKE_VIRTUAL<br/>- REF_INVOKE_INTERFACE<br/>- REF_INVOKE_SPECIAL<br/>- REF_INVOKE_CONSTRUCTOR"]
    end
    
    subgraph "Return Handling"
        AdaptReturn["Adapt return value"]
        ReturnStmt["return adapted value"]
    end
    
    GetInvoke --> Identity
    Identity --> NarrowCast
    NarrowCast --> LoadCaptures
    LoadCaptures --> AdaptArgs
    AdaptArgs --> DetermineKind
    DetermineKind --> InvokeImpl
    InvokeImpl --> AdaptReturn
    AdaptReturn --> ReturnStmt
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:448-514](), [src/main/java/soot/LambdaMetaFactory.java:677-701](), [src/main/java/soot/LambdaMetaFactory.java:703-759]()

---

## Type Adaptation

Lambda expressions may require type conversions between the functional interface method signature (`samMethodType`), the instantiated method type (`instantiatedMethodType`), and the implementation method signature (`implMethod.getMethodRef()`). The `adapt()` method handles these conversions following JLS 5.3 (Method Invocation Context).

### Supported Conversions

| Conversion Type | Implementation |
|-----------------|----------------|
| Identity conversion | No-op if types are equal |
| Widening reference conversion | Return local unchanged (implicit upcast) |
| Narrowing reference conversion | Insert `CastExpr` |
| Widening primitive conversion | Insert `CastExpr` |
| Boxing conversion | Call `WrapperType.valueOf(primitive)` |
| Unboxing conversion | Call `wrapper.primitiveValue()` |
| Boxing + widening reference | Box then upcast |
| Unboxing + widening primitive | Unbox then cast |

```mermaid
graph TB
    Adapt["adapt(fromLocal, toType)"]
    
    CheckIdentity{"from.equals(to)?"}
    CheckRefTypes{"Both RefType<br/>or ArrayType?"}
    CheckFromPrim{"from instanceof<br/>PrimType?"}
    CheckToPrim{"to instanceof<br/>PrimType?"}
    
    Identity["Return fromLocal"]
    WidenRef["wideningReferenceConversion()"]
    WidenPrim["wideningPrimitiveConversion()<br/>(insert CastExpr)"]
    Box["box()<br/>(call valueOf)"]
    BoxAndWiden["box() then<br/>wideningReferenceConversion()"]
    UnboxAndWiden["unbox() then<br/>wideningPrimitiveConversion()"]
    
    Adapt --> CheckIdentity
    CheckIdentity -->|Yes| Identity
    CheckIdentity -->|No| CheckRefTypes
    CheckRefTypes -->|Yes| WidenRef
    CheckRefTypes -->|No| CheckFromPrim
    CheckFromPrim -->|Yes| CheckToPrim
    CheckToPrim -->|Yes| WidenPrim
    CheckToPrim -->|No| BoxAndWiden
    CheckFromPrim -->|No| UnboxAndWiden
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:516-573](), [src/main/java/soot/LambdaMetaFactory.java:584-596](), [src/main/java/soot/LambdaMetaFactory.java:607-615](), [src/main/java/soot/LambdaMetaFactory.java:617-621](), [src/main/java/soot/LambdaMetaFactory.java:632-645](), [src/main/java/soot/LambdaMetaFactory.java:656-668]()

---

## Invocation Kind Handling

The `MethodHandle` bootstrap argument specifies how to invoke the implementation method. The dispatch method must use the appropriate Jimple invoke expression based on this kind.

### Invocation Types

```mermaid
graph TB
    InvokeImpl["_invokeImplMethod()"]
    SwitchKind["Switch on<br/>MethodHandle.Kind"]
    
    Static["REF_INVOKE_STATIC:<br/>StaticInvokeExpr"]
    Interface["REF_INVOKE_INTERFACE:<br/>InterfaceInvokeExpr"]
    Virtual["REF_INVOKE_VIRTUAL:<br/>VirtualInvokeExpr"]
    Special["REF_INVOKE_SPECIAL:<br/>SpecialInvokeExpr or<br/>VirtualInvokeExpr"]
    Constructor["REF_INVOKE_CONSTRUCTOR:<br/>NewExpr + SpecialInvokeExpr"]
    
    InvokeImpl --> SwitchKind
    SwitchKind --> Static
    SwitchKind --> Interface
    SwitchKind --> Virtual
    SwitchKind --> Special
    SwitchKind --> Constructor
    
    SpecialCheck{"Current class ==<br/>or subclass of<br/>called class?"}
    Special --> SpecialCheck
    SpecialCheck -->|Yes| UseSpecial["Use SpecialInvokeExpr"]
    SpecialCheck -->|No| UseVirtual["Use VirtualInvokeExpr<br/>(ensure method is public)"]
```

**Special Case Handling:**
- For `REF_INVOKE_SPECIAL`, if the method is not in the same class or a superclass, Soot falls back to virtual invocation and ensures the method is public [src/main/java/soot/LambdaMetaFactory.java:718-741]()
- For `REF_INVOKE_CONSTRUCTOR`, Soot generates a `NewExpr` followed by a special invocation of the constructor [src/main/java/soot/LambdaMetaFactory.java:742-751]()
- If the implementation method is `REF_INVOKE_STATIC` and in the enclosing class with private access, Soot changes it to public [src/main/java/soot/LambdaMetaFactory.java:202-208]()

Sources: [src/main/java/soot/LambdaMetaFactory.java:703-759]()

---

## Alternate Metafactory Support

`LambdaMetaFactory.altMetafactory` supports additional features beyond the standard metafactory:

| Feature | Flag | Implementation |
|---------|------|----------------|
| Serializable lambdas | `FLAGS_SERIALIZABLE` (0x01) | Add `java.io.Serializable` interface |
| Marker interfaces | `FLAG_MARKERS` (0x02) | Add additional interfaces from bootstrap args |
| Bridge methods | `FLAG_BRIDGES` (0x04) | Generate additional dispatch methods with alternate signatures |

```mermaid
graph TB
    ParseFlags["Parse flags from<br/>bootstrapArgs"]
    
    CheckSerial{"flags & 0x01?"}
    AddSerial["Add Serializable interface"]
    
    CheckMarkers{"flags & 0x02?"}
    ParseMarkers["Parse marker interface count<br/>Add ClassConstant interfaces"]
    
    CheckBridges{"flags & 0x04?"}
    ParseBridges["Parse bridge method count<br/>Generate dispatch for each<br/>bridge MethodType"]
    
    ParseFlags --> CheckSerial
    CheckSerial -->|Yes| AddSerial
    CheckSerial -->|No| CheckMarkers
    AddSerial --> CheckMarkers
    CheckMarkers -->|Yes| ParseMarkers
    CheckMarkers -->|No| CheckBridges
    ParseMarkers --> CheckBridges
    CheckBridges -->|Yes| ParseBridges
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:98-146](), [src/main/java/soot/LambdaMetaFactory.java:180-190](), [src/main/java/soot/LambdaMetaFactory.java:226-229]()

---

## Integration with Scene and Hierarchy

After generating the synthetic class, `LambdaMetaFactory` adds it to the Scene and invalidates the class hierarchy:

**Scene Integration Steps:**
1. Create `SootClass` with name `EnclosingClass$implMethod__N`
2. Set modifiers to `PUBLIC | FINAL`
3. Set superclass to `java.lang.Object`
4. Add functional interface to interfaces list
5. Add `ArtificialEntityTag` to mark as Soot-generated
6. Retrieve active bodies for all methods (constructor, bootstrap, dispatch)
7. Call `Scene.v().addClass(tclass)`
8. Call `Scene.v().releaseFastHierarchy()` to invalidate hierarchy cache

The hierarchy invalidation is critical because call graph construction depends on `FastHierarchy.canStoreClass()`, which uses interval-based subtype checking. Without invalidation, the synthetic class would have no interval assigned and could not be recognized as implementing the functional interface, leading to missing call graph edges.

Sources: [src/main/java/soot/LambdaMetaFactory.java:231-242](), [src/main/java/soot/LambdaMetaFactory.java:250-259]()

---

## Thread Safety and Type Resolution

Lambda generation occurs during body creation, which happens in parallel when multiple threads are processing methods. `LambdaMetaFactory` must ensure all types referenced in the implementation method signature are resolved before use.

The `resolveHandle()` method is synchronized and resolves:
- The declaring class of the implementation method
- The return type
- All parameter types

This prevents race conditions in the `SootResolver` when multiple lambda-processing threads try to resolve the same class concurrently.

Sources: [src/main/java/soot/LambdaMetaFactory.java:267-276]()

---

## Example Lambda Processing

Consider this Java lambda expression:
```java
list.stream().filter(x -> x > 5).collect(Collectors.toList())
```

The compiler generates bytecode equivalent to:
```
invokedynamic test()Ljava/util/function/Predicate; [
  MethodHandle(REF_invokeStatic java/lang/invoke/LambdaMetaFactory.metafactory),
  (Ljava/lang/Object;)Z,  // samMethodType
  MethodHandle(REF_invokeStatic MyClass.lambda$main$0(Ljava/lang/Integer;)Z),  // implMethod
  (Ljava/lang/Integer;)Z  // instantiatedMethodType
]
```

Soot transforms this into a synthetic class:
```
class MyClass$lambda$main$0__0 implements java.util.function.Predicate {
    public static java.util.function.Predicate bootstrap$() {
        MyClass$lambda$main$0__0 $temp = new MyClass$lambda$main$0__0();
        specialinvoke $temp.<init>();
        return $temp;
    }
    
    public boolean test(Object param) {
        Integer $adapted = (Integer) param;  // narrowing cast
        boolean $result = staticinvoke MyClass.lambda$main$0($adapted);
        return $result;
    }
}
```

Sources: [src/main/java/soot/LambdaMetaFactory.java:77-243]()

---

## Key Classes and Methods

| Class | Method | Purpose |
|-------|--------|---------|
| `LambdaMetaFactory` | `makeLambdaHelper()` | Main entry point for lambda processing |
| `LambdaMetaFactory` | `uniqSupply()` | Generates unique counter for synthetic class names |
| `LambdaMetaFactory.ThunkMethodSource` | `getBody()` | Generates Jimple bodies for synthetic methods |
| `LambdaMetaFactory.ThunkMethodSource` | `getInitBody()` | Generates constructor body |
| `LambdaMetaFactory.ThunkMethodSource` | `getBootstrapBody()` | Generates factory method body |
| `LambdaMetaFactory.ThunkMethodSource` | `getInvokeBody()` | Generates dispatch method body |
| `LambdaMetaFactory.ThunkMethodSource` | `adapt()` | Performs type conversions between parameters |
| `LambdaMetaFactory.ThunkMethodSource` | `invokeImplMethod()` | Generates invocation of implementation method |
| `LambdaMetaFactory.Wrapper` | N/A | Provides mapping between primitive and wrapper types |
| `AsmMethodSource` | `convertInvokeDynamicInsn()` | Detects and converts invokedynamic instructions |
| `MethodBuilder` | `visitInvokeDynamicInsn()` | ASM callback for invokedynamic instructions |

Sources: [src/main/java/soot/LambdaMetaFactory.java:1-771](), [src/main/java/soot/asm/AsmMethodSource.java:1598-1668](), [src/main/java/soot/asm/MethodBuilder.java:328-343]()

---

# Page: Dex to Jimple Conversion

# Dex to Jimple Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/Type.java](src/main/java/soot/Type.java)
- [src/main/java/soot/dexpler/DexBody.java](src/main/java/soot/dexpler/DexBody.java)
- [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java](src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java)
- [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java](src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java](src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java](src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java](src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java)
- [src/main/java/soot/toDex/StmtVisitor.java](src/main/java/soot/toDex/StmtVisitor.java)
- [src/main/java/soot/toolkits/exceptions/TrapTightener.java](src/main/java/soot/toolkits/exceptions/TrapTightener.java)
- [src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java](src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java)
- [src/main/java/soot/toolkits/scalar/FastColorer.java](src/main/java/soot/toolkits/scalar/FastColorer.java)
- [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java](src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java)
- [src/main/java/soot/toolkits/scalar/LocalPacker.java](src/main/java/soot/toolkits/scalar/LocalPacker.java)
- [src/main/java/soot/toolkits/scalar/LocalSplitter.java](src/main/java/soot/toolkits/scalar/LocalSplitter.java)
- [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java](src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java)
- [src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java](src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java)
- [src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java](src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java)

</details>



## Purpose and Scope

This document explains how the Soot framework converts Android's Dalvik bytecode (DEX) to Jimple, Soot's primary intermediate representation. Understanding this conversion process is essential for analyzing and transforming Android applications with Soot. For information about the reverse conversion (Jimple to Dex), see [Jimple to Dex Conversion](#5.3).

## Overview of Conversion

The conversion from Dex to Jimple is a multi-stage process that translates Dalvik instructions into Jimple code while handling register mapping, type inference, and various optimizations. This process is crucial for enabling Soot's analysis capabilities on Android applications.

```mermaid
graph TD
    DexFile["DEX File"] --> ClassResolution["Class Resolution"]
    ClassResolution --> MethodResolution["Method Resolution"]
    MethodResolution --> DexBodyCreation["DexBody Creation"]
    DexBodyCreation --> RegisterMapping["Register Mapping"]
    RegisterMapping --> InstructionConversion["Instruction Conversion"]
    InstructionConversion --> TypeInference["Type Inference"]
    TypeInference --> Optimizations["Optimizations & Transformations"]
    Optimizations --> JimpleBody["Jimple Body"]
```

The `DexBody` class serves as the central component in this conversion process, handling the transformation of Dalvik instructions to Jimple while managing registers, types, and optimizations.

Sources: [src/main/java/soot/dexpler/DexBody.java:185-255]()

## Core Components

### DexBody

The `DexBody` class wraps the code of a Dex method and handles the conversion to Jimple. It maintains the mapping between Dalvik registers and Jimple locals, processes instructions, and applies transformations.

```mermaid
classDiagram
    class DexBody {
        -List~DexlibAbstractInstruction~ instructions
        -Local[] registerLocals
        -TreeMap~Integer, DexlibAbstractInstruction~ instructionAtAddress
        -JimpleBody jBody
        -List~TryBlock~ tries
        -RefType declaringClassType
        +DexBody(dexFile, method, declaringClassType)
        +extractDexInstructions(code)
        +jimplify(Body b, SootMethod m)
        +getRegisterLocal(int num)
        +instructionAtAddress(int address)
        +add(Unit u)
    }

    class DexlibAbstractInstruction {
        +jimplify(DexBody body)
    }

    class JimpleBody {
        +getLocals()
        +getUnits()
    }

    DexBody --> DexlibAbstractInstruction : contains
    DexBody --> JimpleBody : creates
```

Sources: [src/main/java/soot/dexpler/DexBody.java:191-465]()

## Conversion Process

### Initialization

When converting a Dex method to Jimple, the process begins with initializing a `DexBody` instance:

```mermaid
graph TD
    subgraph "DexBody Creation"
        Init["Create DexBody"] --> ExtractInstructions["Extract Instructions"]
        ExtractInstructions --> BuildInstrMap["Build Instruction Address Map"]
        BuildInstrMap --> InitRegisters["Initialize Register Locals"]
    end
```

The DEX bytecode's register-based nature requires mapping to Jimple's stack-based model. The `DexBody` constructor initializes:
- Register arrays and mapping structures
- Method parameter information
- Instruction lists and address mappings
- Debug information for variables

Sources: [src/main/java/soot/dexpler/DexBody.java:292-384](), [src/main/java/soot/dexpler/DexBody.java:392-400]()

### Register Handling

Dalvik uses a register-based VM while Jimple uses named locals. The conversion maps Dalvik registers to Jimple locals:

```mermaid
graph LR
    subgraph "Dalvik"
        DalvikReg["Registers v0-vN"]
    end
    
    subgraph "Jimple"
        JimpleLocals["Named Locals"]
    end
    
    DalvikReg -- "Register Mapping" --> JimpleLocals
```

During `jimplify()`, the method:
1. Creates Jimple locals for parameters, constructing proper identity statements
2. Creates locals for all registers used in the method
3. Maps Dalvik registers to these locals for use during instruction conversion

Sources: [src/main/java/soot/dexpler/DexBody.java:539-662]()

### Instruction Conversion

The core of the conversion happens in the `jimplify()` method:

```mermaid
graph TD
    Start["Start jimplify()"] --> SetupLocals["Setup Jimple Locals"]
    SetupLocals --> ProcessParams["Process Method Parameters"]
    ProcessParams --> ProcessInstructions["Process Instructions"]
    ProcessInstructions --> ConvertEachInstr["Convert Each Instruction"]
    ConvertEachInstr --> AddTraps["Add Exception Handlers"]
    AddTraps --> ApplyTransforms["Apply Transformations"]
    ApplyTransforms --> TypeResolve["Resolve Types"]
    TypeResolve --> Return["Return Jimple Body"]
```

Each Dex instruction is converted into one or more Jimple statements through:

1. Iterating through all Dex instructions
2. For each instruction, calling its `jimplify()` method to generate Jimple statements
3. Adding the generated statements to the Jimple body
4. Processing deferred instructions (those requiring additional context)
5. Adding exception handlers (traps)

Sources: [src/main/java/soot/dexpler/DexBody.java:539-708]()

### Type Resolution

Type resolution is one of the most challenging aspects of Dex to Jimple conversion:

```mermaid
graph TD
    TypeResolution["Type Resolution"] --> LocalSplitting["Local Splitting"]
    LocalSplitting --> TypeInference["Type Inference"]
    TypeInference --> ConstraintSolving["Constraint Solving"]
    ConstraintSolving --> CastInsertion["Cast Insertion"]
    CastInsertion --> TypeFinalization["Type Finalization"]
```

The process uses `TypeResolver` to:
1. Infer types for all locals based on their uses
2. Apply typing constraints to determine the most specific valid types
3. Insert casts where necessary
4. Handle Dalvik-specific type challenges, especially for numeric types

Dalvik bytecode has limited type information, requiring sophisticated inference to determine proper Jimple types, especially for numeric values.

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:89-263](), [src/main/java/soot/dexpler/DexBody.java:737-813]()

### Post-Processing and Optimizations

After the initial conversion, several transformations are applied:

```mermaid
graph TD
    Conversions["Initial Jimple"] --> SplitLocals["Split Shared Locals"]
    SplitLocals --> DeadCode["Remove Dead Code"]
    DeadCode --> TrapOpt["Optimize Exception Traps"]
    TrapOpt --> JumpChain["Shorten Jump Chains"]
    JumpChain --> ReturnInline["Inline Returns"]
    ReturnInline --> TypeOpt["Type Optimizations"]
    TypeOpt --> FinalJimple["Optimized Jimple"]
```

Key transformations include:
- `SharedInitializationLocalSplitter` - Handles shared local initialization
- `DexTrapStackFixer` - Fixes exception handling issues
- `DexJumpChainShortener` - Optimizes control flow
- `DexReturnInliner` - Handles inline returns
- Type-related transformations to ensure type correctness

These optimizations clean up and improve the generated Jimple code, making it more suitable for subsequent analysis.

Sources: [src/main/java/soot/dexpler/DexBody.java:738-834](), [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java:82-292]()

## Type Inference Challenges

### Register Type Ambiguity

Dalvik registers can hold values of different types during execution, creating challenges for static typing in Jimple:

```mermaid
graph TD
    DalvikReg["Dalvik Register v0"] --> IntUse["Used as Integer"]
    DalvikReg --> ObjUse["Used as Object Reference"]
    DalvikReg --> BoolUse["Used as Boolean"]
    
    IntUse --> TypeConflict["Type Conflict!"]
    ObjUse --> TypeConflict
    BoolUse --> TypeConflict
    
    TypeConflict --> LocalSplit["Split into Multiple Locals"]
```

The `TypeResolver` must handle register type conflicts by:
1. Identifying register usage contexts
2. Determining appropriate types for each usage
3. Splitting locals when necessary to resolve type conflicts
4. Inserting appropriate casts to ensure type safety

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java:187-227](), [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java:98-262]()

### Numeric Type Handling

Dalvik bytecode often lacks explicit type information for numeric values, requiring special handling:

```mermaid
graph TD
    NumericLiteral["Numeric Literal (e.g., 0)"] --> IntType["Integer Type?"]
    NumericLiteral --> BoolType["Boolean Type?"]
    NumericLiteral --> ByteType["Byte Type?"]
    
    IntType --> Context["Determine from Context"]
    BoolType --> Context
    ByteType --> Context
    
    Context --> TypePromotion["Type Promotion"]
    TypePromotion --> FinalType["Final Type Assignment"]
```

The system uses:
- `Integer1Type`, `Integer127Type`, and `Integer32767Type` as temporary types
- Context-based analysis to infer the most appropriate types
- Type promotion to convert temporary types to standard Java types

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java:39-134](), [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java:38-83]()

## Array and Object Handling

Arrays in Dalvik bytecode present additional challenges:

```mermaid
graph TD
    ArrayRef["Array Reference"] --> ElementAccess["Element Access"]
    ElementAccess --> ElementType["Element Type?"]
    ElementType --> ArrayUsage["Analyze Array Usage"]
    ArrayUsage --> InferType["Infer Element Type"]
    InferType --> BuildArrayType["Build Array Type"]
```

The system handles arrays by:
1. Analyzing array element access patterns
2. Inferring element types from usage context
3. Creating proper array types in Jimple
4. Inserting casts when type ambiguity exists

Special handling is required for array initialization and multi-dimensional arrays.

Sources: [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java:252-299](), [src/main/java/soot/dexpler/DexBody.java:519-641]()

## Exception Handling

Converting exception handling from DEX to Jimple requires:

```mermaid
graph TD
    DexTry["Dex Try Blocks"] --> JimpleTrap["Jimple Traps"]
    DexHandler["Dex Exception Handlers"] --> HandlerUnit["Handler Units"]
    HandlerUnit --> CaughtRef["Caught Exception References"]
    JimpleTrap --> TrapRange["Trap Range"]
    TrapRange --> TrapException["Exception Type"]
    TrapException --> TrapHandler["Handler Unit"]
```

The process includes:
1. Converting Dex try blocks to Jimple traps
2. Creating appropriate exception handler units
3. Setting up caught exception references
4. Fixing trap stack issues through `DexTrapStackFixer`

Sources: [src/main/java/soot/dexpler/DexBody.java:706-708]()

## Summary

The Dex to Jimple conversion in Soot is a complex process that transforms register-based Dalvik bytecode to Jimple's typed local-based representation. The process handles:

1. Mapping registers to locals
2. Converting instructions
3. Inferring types
4. Resolving type conflicts
5. Optimizing the resulting Jimple code

This conversion enables powerful program analysis and transformation capabilities for Android applications within the Soot framework.

---

# Page: Jimple to Dex Conversion

# Jimple to Dex Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/soot/Type.java](src/main/java/soot/Type.java)
- [src/main/java/soot/dexpler/DexBody.java](src/main/java/soot/dexpler/DexBody.java)
- [src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java](src/main/java/soot/jimple/toolkits/scalar/CopyPropagator.java)
- [src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java](src/main/java/soot/jimple/toolkits/scalar/DeadAssignmentEliminator.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java](src/main/java/soot/jimple/toolkits/typing/fast/AugEvalFunction.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/AugHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/BytecodeHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java](src/main/java/soot/jimple/toolkits/typing/fast/IHierarchy.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/IUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/IntUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java](src/main/java/soot/jimple/toolkits/typing/fast/TypePromotionUseVisitor.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeResolver.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java](src/main/java/soot/jimple/toolkits/typing/fast/TypeUtils.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java](src/main/java/soot/jimple/toolkits/typing/fast/UseChecker.java)
- [src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java](src/main/java/soot/jimple/toolkits/typing/fast/WeakObjectType.java)
- [src/main/java/soot/toDex/StmtVisitor.java](src/main/java/soot/toDex/StmtVisitor.java)
- [src/main/java/soot/toolkits/exceptions/TrapTightener.java](src/main/java/soot/toolkits/exceptions/TrapTightener.java)
- [src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java](src/main/java/soot/toolkits/graph/ExceptionalUnitGraph.java)
- [src/main/java/soot/toolkits/scalar/FastColorer.java](src/main/java/soot/toolkits/scalar/FastColorer.java)
- [src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java](src/main/java/soot/toolkits/scalar/FlowSensitiveConstantPropagator.java)
- [src/main/java/soot/toolkits/scalar/LocalPacker.java](src/main/java/soot/toolkits/scalar/LocalPacker.java)
- [src/main/java/soot/toolkits/scalar/LocalSplitter.java](src/main/java/soot/toolkits/scalar/LocalSplitter.java)
- [src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java](src/main/java/soot/toolkits/scalar/SharedInitializationLocalSplitter.java)
- [src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java](src/systemTest/java/soot/toolkits/scalar/LocalPackerTest.java)
- [src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java](src/systemTest/targets/soot/toolkits/scalar/LocalPackerTestInput.java)

</details>



This document describes how Soot converts Jimple intermediate representation back to Android Dalvik Executable (DEX) bytecode. This process is the inverse of the Dex to Jimple conversion covered in [Dex to Jimple Conversion](#5.4). The conversion involves translating Jimple's stack-based three-address code into DEX's register-based bytecode, allocating registers, and generating appropriate DEX instruction formats.

**Related Pages:**
- For Jimple to JVM bytecode conversion, see [Bytecode Processing](#5)
- For the inverse transformation, see [Dex to Jimple Conversion](#5.4)

## Conversion Pipeline Overview

The Jimple to Dex conversion occurs in three main phases: instruction generation, register allocation, and finalization. The `StmtVisitor` class orchestrates this process by visiting each Jimple statement and generating corresponding DEX instructions.

```mermaid
graph TB
    subgraph "Input - Jimple IR"
        JimpleBody["JimpleBody<br/>Method Body"]
        JimpleStmts["Jimple Statements<br/>AssignStmt, InvokeStmt, etc."]
        JimpleLocals["Local Variables<br/>Stack-based"]
    end
    
    subgraph "Phase 1: Instruction Generation"
        StmtVisitor["StmtVisitor<br/>Statement Visitor"]
        ExprVisitor["ExprVisitor<br/>Expression Handler"]
        ConstantVisitor["ConstantVisitor<br/>Constant Handler"]
        
        InsnList["List&lt;Insn&gt;<br/>Intermediate Instructions"]
    end
    
    subgraph "Phase 2: Register Allocation"
        RegisterAllocator["RegisterAllocator<br/>Register Management"]
        RegisterAssigner["RegisterAssigner<br/>Format Fitting"]
        
        RegMapping["Register Mapping<br/>Local → Register"]
    end
    
    subgraph "Phase 3: Finalization"
        AddPayloads["Add Payloads<br/>Switch Tables"]
        ReduceInsns["Reduce Instructions<br/>Optimization"]
        LabelAssigner["LabelAssigner<br/>Branch Targets"]
        
        FinalInsns["List&lt;BuilderInstruction&gt;<br/>DEX Instructions"]
    end
    
    subgraph "Output - DEX Bytecode"
        DexMethod["DexBackedMethod<br/>Method Implementation"]
        DexInstructions["DEX Instructions<br/>Register-based"]
    end
    
    JimpleBody --> JimpleStmts
    JimpleBody --> JimpleLocals
    
    JimpleStmts --> StmtVisitor
    StmtVisitor --> ExprVisitor
    StmtVisitor --> ConstantVisitor
    StmtVisitor --> InsnList
    
    JimpleLocals --> RegisterAllocator
    InsnList --> RegisterAllocator
    RegisterAllocator --> RegMapping
    RegMapping --> RegisterAssigner
    RegisterAssigner --> InsnList
    
    InsnList --> AddPayloads
    AddPayloads --> ReduceInsns
    ReduceInsns --> LabelAssigner
    LabelAssigner --> FinalInsns
    
    FinalInsns --> DexMethod
    DexMethod --> DexInstructions
    
    style StmtVisitor fill:#ffcccc
    style RegisterAllocator fill:#ccccff
    style LabelAssigner fill:#ccffcc
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:1-169]()

## Core Classes and Responsibilities

The conversion system is built around several key classes that handle different aspects of the transformation.

```mermaid
graph TB
    subgraph "Visitor Pattern"
        StmtVisitor["StmtVisitor<br/>implements StmtSwitch<br/>Main orchestrator"]
        ExprVisitor["ExprVisitor<br/>Expression conversion"]
        ConstantVisitor["ConstantVisitor<br/>Constant handling"]
    end
    
    subgraph "Register Management"
        RegisterAllocator["RegisterAllocator<br/>Tracks register usage"]
        RegisterAssigner["RegisterAssigner<br/>Fits registers to formats"]
        Register["Register<br/>Represents DEX register"]
    end
    
    subgraph "Instruction Representation"
        Insn["Insn<br/>Abstract base"]
        Insn10x["Insn10x<br/>No-arg format"]
        Insn11x["Insn11x<br/>One register"]
        Insn12x["Insn12x<br/>Two registers (4-bit)"]
        Insn21c["Insn21c<br/>Register + constant"]
        Insn22c["Insn22c<br/>Two regs + constant"]
        Insn22x["Insn22x<br/>Two registers (16-bit)"]
        Insn23x["Insn23x<br/>Three registers"]
        Insn31t["Insn31t<br/>Register + target"]
        Insn32x["Insn32x<br/>Two registers (16-bit)"]
        AddressInsn["AddressInsn<br/>Pseudo-instruction marker"]
    end
    
    subgraph "Payload Types"
        AbstractPayload["AbstractPayload<br/>Base for data"]
        PackedSwitchPayload["PackedSwitchPayload<br/>Dense switch table"]
        SparseSwitchPayload["SparseSwitchPayload<br/>Sparse switch table"]
        ArrayDataPayload["ArrayDataPayload<br/>Array initialization"]
    end
    
    subgraph "Supporting Classes"
        DexArrayInitDetector["DexArrayInitDetector<br/>Detects array patterns"]
        LabelAssigner["LabelAssigner<br/>Resolves branch targets"]
        LocalRegisterAssignmentInformation["LocalRegisterAssignmentInformation<br/>Debug info"]
    end
    
    StmtVisitor --> ExprVisitor
    StmtVisitor --> ConstantVisitor
    StmtVisitor --> RegisterAllocator
    StmtVisitor --> DexArrayInitDetector
    
    StmtVisitor --> Insn
    Insn --> Insn10x
    Insn --> Insn11x
    Insn --> Insn12x
    Insn --> Insn21c
    Insn --> Insn22c
    Insn --> Insn22x
    Insn --> Insn23x
    Insn --> Insn31t
    Insn --> Insn32x
    Insn --> AddressInsn
    
    RegisterAllocator --> Register
    RegisterAssigner --> Register
    
    StmtVisitor --> AbstractPayload
    AbstractPayload --> PackedSwitchPayload
    AbstractPayload --> SparseSwitchPayload
    AbstractPayload --> ArrayDataPayload
    
    StmtVisitor --> LabelAssigner
    StmtVisitor --> LocalRegisterAssignmentInformation
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:116-169]()

## Statement Visitor Pattern

The `StmtVisitor` class implements the visitor pattern to handle different types of Jimple statements. Each statement type has a corresponding `case` method that generates appropriate DEX instructions.

### Key Statement Handlers

| Jimple Statement | Handler Method | DEX Opcode(s) |
|-----------------|----------------|---------------|
| `AssignStmt` | `caseAssignStmt` | `MOVE`, `CONST`, `*GET*`, `*PUT*` |
| `InvokeStmt` | `caseInvokeStmt` | `INVOKE_*` |
| `IfStmt` | Handled by `ExprVisitor` | `IF_*` |
| `GotoStmt` | Handled by `ExprVisitor` | `GOTO`, `GOTO_16`, `GOTO_32` |
| `ThrowStmt` | `caseThrowStmt` | `THROW` |
| `ReturnStmt` | Handled by `ExprVisitor` | `RETURN`, `RETURN_OBJECT`, `RETURN_WIDE` |
| `MonitorStmt` | `caseEnterMonitorStmt`, `caseExitMonitorStmt` | `MONITOR_ENTER`, `MONITOR_EXIT` |
| `NopStmt` | `caseNopStmt` | `NOP` |
| `SwitchStmt` | Handled by `ExprVisitor` | `PACKED_SWITCH`, `SPARSE_SWITCH` |

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:366-397](), [src/main/java/soot/toDex/StmtVisitor.java:426-432]()

### Assignment Statement Processing

The `caseAssignStmt` method handles the most complex statement type, dealing with various assignment patterns.

```mermaid
graph TB
    Start["caseAssignStmt"]
    
    CheckArrayInit["Check array<br/>initialization pattern"]
    
    CheckLHS{"Left-hand side type?"}
    LocalLHS["Local variable"]
    RefLHS["ConcreteRef<br/>(field/array)"]
    
    CheckRHS{"Right-hand side type?"}
    LocalRHS["Local<br/>→ MOVE"]
    ConstRHS["Constant<br/>→ CONST"]
    RefRHS["ConcreteRef<br/>→ *GET*"]
    ExprRHS["Expression<br/>→ Various opcodes"]
    InvokeRHS["InvokeExpr<br/>→ INVOKE + MOVE_RESULT"]
    
    BuildPut["buildPutInsn<br/>→ *PUT*"]
    BuildMove["buildMoveInsn"]
    BuildGet["buildGetInsn"]
    
    AddInsn["addInsn"]
    
    Start --> CheckArrayInit
    CheckArrayInit -->|"Array init"| BuildFillArray["buildArrayFillInsn<br/>→ FILL_ARRAY_DATA"]
    CheckArrayInit -->|"Normal"| CheckLHS
    
    CheckLHS -->|"Local"| LocalLHS
    CheckLHS -->|"Field/Array"| RefLHS
    
    RefLHS --> BuildPut
    BuildPut --> AddInsn
    
    LocalLHS --> CheckRHS
    
    CheckRHS --> LocalRHS
    CheckRHS --> ConstRHS
    CheckRHS --> RefRHS
    CheckRHS --> ExprRHS
    CheckRHS --> InvokeRHS
    
    LocalRHS --> BuildMove
    ConstRHS --> ConstVisitor["ConstantVisitor.visit"]
    RefRHS --> BuildGet
    ExprRHS --> ExprVisitor["ExprVisitor.visit"]
    InvokeRHS --> InvokeAndMoveResult["INVOKE + MOVE_RESULT"]
    
    BuildMove --> AddInsn
    ConstVisitor --> AddInsn
    BuildGet --> AddInsn
    ExprVisitor --> AddInsn
    InvokeAndMoveResult --> AddInsn
    BuildFillArray --> AddInsn
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:435-503]()

## Register Allocation

DEX bytecode uses register-based instructions rather than stack-based operations. The `RegisterAllocator` manages the mapping from Jimple locals to DEX registers.

### Register Types and Constraints

```mermaid
graph LR
    subgraph "Register Categories"
        WideReg["Wide Registers<br/>long, double<br/>2 register slots"]
        ObjectReg["Object Registers<br/>Reference types"]
        PrimReg["Primitive Registers<br/>int, float, etc.<br/>1 register slot"]
    end
    
    subgraph "Register Ranges"
        Byte4bit["4-bit range<br/>v0-v15"]
        Byte8bit["8-bit range<br/>v0-v255"]
        Short16bit["16-bit range<br/>v0-v65535"]
    end
    
    subgraph "Instruction Format Selection"
        Format12x["12x format<br/>Two 4-bit registers"]
        Format22x["22x format<br/>4-bit + 16-bit"]
        Format32x["32x format<br/>Two 16-bit registers"]
    end
    
    WideReg -.->|"Requires"| ConsecutivePair["Consecutive<br/>register pair"]
    
    Byte4bit --> Format12x
    Byte8bit --> Format22x
    Short16bit --> Format32x
    
    Format12x -->|"Upgrade if needed"| Format22x
    Format22x -->|"Upgrade if needed"| Format32x
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:529-561]()

### Register Allocation Strategy

The `RegisterAllocator` provides several methods for obtaining registers:

| Method | Purpose | When Used |
|--------|---------|-----------|
| `asLocal(Local)` | Get register for a local variable | Accessing existing locals |
| `asImmediate(Value, ConstantVisitor)` | Get immediate register for a value | Temporary values, constants |
| `resetImmediateConstantsPool()` | Reset temporary register pool | At statement boundaries |
| `lockRegister(Register)` | Prevent register reuse | Monitor operations, multi-statement patterns |
| `getRegCount()` | Total register count | Method metadata |

The allocator distinguishes between:
1. **Local registers**: Persistent across statements, mapped from Jimple locals
2. **Immediate registers**: Temporary registers for intermediate values
3. **Locked registers**: Reserved for specific purposes (e.g., monitor locks)

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:409-424]()

## Instruction Format Selection

DEX instructions have different formats based on register operands and immediate values. The `buildMoveInsn` method demonstrates format selection logic.

```mermaid
graph TB
    Start["buildMoveInsn<br/>(destinationReg, sourceReg)"]
    
    CheckDest{"Destination<br/>fits short?"}
    CheckDestByte{"Destination<br/>fits byte?"}
    CheckSourceByte{"Source<br/>fits byte?"}
    
    CheckType{"Register type?"}
    
    Move12x["MOVE / MOVE_OBJECT /<br/>MOVE_WIDE<br/>(12x format)"]
    Move22x["MOVE_FROM16 /<br/>MOVE_OBJECT_FROM16 /<br/>MOVE_WIDE_FROM16<br/>(22x format)"]
    Move32x["MOVE_16 /<br/>MOVE_OBJECT_16 /<br/>MOVE_WIDE_16<br/>(32x format)"]
    
    Start --> CheckDest
    
    CheckDest -->|"No (>= 65536)"| CheckType
    CheckDest -->|"Yes"| CheckDestByte
    
    CheckDestByte -->|"No"| Move22x
    CheckDestByte -->|"Yes"| CheckSourceByte
    
    CheckSourceByte -->|"No"| Move22x
    CheckSourceByte -->|"Yes"| Move12x
    
    CheckType -->|"Object"| Move32xObj["Insn32x<br/>MOVE_OBJECT_16"]
    CheckType -->|"Wide"| Move32xWide["Insn32x<br/>MOVE_WIDE_16"]
    CheckType -->|"Primitive"| Move32xPrim["Insn32x<br/>MOVE_16"]
    
    Move32xObj --> Move32x
    Move32xWide --> Move32x
    Move32xPrim --> Move32x
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:529-561]()

### Opcode Selection with Type Suffixes

Many DEX opcodes have type-specific variants. The `getPutGetOpcodeWithTypeSuffix` method selects appropriate opcodes:

| Base Opcode | Type Suffix | Final Opcode | Type Handled |
|-------------|-------------|--------------|--------------|
| `AGET` | (none) | `AGET` | `int` |
| `AGET` | `_WIDE` | `AGET_WIDE` | `long`, `double` |
| `AGET` | `_OBJECT` | `AGET_OBJECT` | Reference types |
| `AGET` | `_BOOLEAN` | `AGET_BOOLEAN` | `boolean` |
| `AGET` | `_BYTE` | `AGET_BYTE` | `byte` |
| `AGET` | `_CHAR` | `AGET_CHAR` | `char` |
| `AGET` | `_SHORT` | `AGET_SHORT` | `short` |

The same pattern applies to `APUT`, `IGET`, `IPUT`, `SGET`, and `SPUT` opcodes.

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:145-160]()

## Field and Array Access Translation

Field and array operations in Jimple are translated to specific DEX instruction patterns.

### Field Access Patterns

```mermaid
graph TB
    subgraph "Static Field Access"
        StaticGet["StaticFieldRef (RHS)<br/>x = ClassName.field"]
        StaticPut["StaticFieldRef (LHS)<br/>ClassName.field = x"]
        
        SGET["SGET / SGET_WIDE /<br/>SGET_OBJECT / etc."]
        SPUT["SPUT / SPUT_WIDE /<br/>SPUT_OBJECT / etc."]
        
        StaticGet --> SGET
        StaticPut --> SPUT
    end
    
    subgraph "Instance Field Access"
        InstanceGet["InstanceFieldRef (RHS)<br/>x = obj.field"]
        InstancePut["InstanceFieldRef (LHS)<br/>obj.field = x"]
        
        IGET["IGET / IGET_WIDE /<br/>IGET_OBJECT / etc."]
        IPUT["IPUT / IPUT_WIDE /<br/>IPUT_OBJECT / etc."]
        
        InstanceGet --> IGET
        InstancePut --> IPUT
    end
    
    subgraph "Array Access"
        ArrayGet["ArrayRef (RHS)<br/>x = array[index]"]
        ArrayPut["ArrayRef (LHS)<br/>array[index] = x"]
        
        AGET["AGET / AGET_WIDE /<br/>AGET_OBJECT / etc."]
        APUT["APUT / APUT_WIDE /<br/>APUT_OBJECT / etc."]
        
        ArrayGet --> AGET
        ArrayPut --> APUT
    end
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:505-527](), [src/main/java/soot/toDex/StmtVisitor.java:563-587]()

### Array Initialization Optimization

The `DexArrayInitDetector` identifies array initialization patterns and converts them to efficient `FILL_ARRAY_DATA` instructions.

**Pattern Recognition:**
```
array = new int[5]
array[0] = 10
array[1] = 20
array[2] = 30
array[3] = 40
array[4] = 50
```

**Converted to:**
```
array = new int[5]
fill-array-data array, :payload
...
:payload
.array-data 4
  10 20 30 40 50
.end array-data
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:435-448](), [src/main/java/soot/toDex/StmtVisitor.java:590-622]()

## Instruction Finalization Process

After initial instruction generation, the `finalizeInstructions` method performs several post-processing steps.

```mermaid
graph TB
    Start["finalizeInstructions"]
    
    AddPayloads["addPayloads<br/>Append switch tables<br/>and array data"]
    
    FinishRegs["finishRegs<br/>RegisterAssigner.finishRegs"]
    
    ReduceInsns["reduceInstructions<br/>Optimization pass"]
    
    GetRealInsns["getRealInsns<br/>Convert to BuilderInstruction"]
    
    subgraph "Register Assignment Details"
        CheckFit["Check if registers<br/>fit instruction format"]
        UpgradeFormat["Upgrade instruction<br/>format if needed"]
        InsertMoves["Insert additional<br/>MOVE instructions"]
    end
    
    subgraph "Reduction Optimizations"
        FindPattern["Find redundant<br/>MOVE patterns"]
        CheckJumpTarget["Check if target<br/>of jumps/traps"]
        RemoveRedundant["Remove redundant<br/>instruction"]
    end
    
    Start --> AddPayloads
    AddPayloads --> FinishRegs
    FinishRegs --> CheckFit
    CheckFit --> UpgradeFormat
    UpgradeFormat --> InsertMoves
    
    FinishRegs --> ReduceInsns
    ReduceInsns --> FindPattern
    FindPattern --> CheckJumpTarget
    CheckJumpTarget --> RemoveRedundant
    
    ReduceInsns --> GetRealInsns
    
    GetRealInsns --> BuilderInstructions["List&lt;BuilderInstruction&gt;"]
```

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:223-227](), [src/main/java/soot/toDex/StmtVisitor.java:356-360]()

### Instruction Reduction

The `reduceInstructions` method removes unnecessary instruction pairs that can arise during translation.

**Redundant Pattern Detected:**
```
MOVE v0, v1
MOVE v1, v0
```

The second instruction is removed if:
1. It is not the target of any jump instructions
2. It is not referenced by exception handlers (traps)
3. There is a successor instruction to remap the statement mapping

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:234-299]()

## Monitor Operations and Register Reuse

Monitor operations (`synchronized` blocks) require special handling to satisfy Android's bytecode verifier requirements.

### Monitor Register Management

```mermaid
graph TB
    MonitorStmt["Monitor Statement<br/>synchronized(obj)"]
    
    CheckConstant{"Is lock object<br/>a constant?"}
    
    CheckExisting{"Existing register<br/>for this constant?"}
    
    AllocNew["Allocate new register<br/>asImmediate()"]
    ReuseReg["Reuse existing register<br/>monitorRegs.get()"]
    
    LockRegister["Lock register<br/>to prevent reuse"]
    
    GenerateInsn["Generate MONITOR_ENTER<br/>or MONITOR_EXIT"]
    
    MonitorStmt --> CheckConstant
    
    CheckConstant -->|"Yes (e.g., class constant)"| CheckExisting
    CheckConstant -->|"No (local variable)"| AllocNew
    
    CheckExisting -->|"Found"| ReuseReg
    CheckExisting -->|"Not found"| AllocNew
    
    AllocNew --> LockRegister
    ReuseReg --> GenerateInsn
    LockRegister --> GenerateInsn
```

**Rationale:** When entering and exiting a monitor, the same register must be used. If a class constant is assigned to a new register between `MONITOR_ENTER` and `MONITOR_EXIT`, the verifier may assume the constant assignment can throw an exception, creating an apparent "dangling monitor" situation.

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:400-424]()

## Debug Information Mapping

The conversion maintains mappings between Jimple and DEX for debugging and analysis purposes.

### Maintained Mappings

| Map Name | Key | Value | Purpose |
|----------|-----|-------|---------|
| `insnStmtMap` | `Insn` | `Stmt` | Link intermediate instruction to source Jimple statement |
| `instructionInsnMap` | `Instruction` | `Insn` | Link final DEX instruction to intermediate instruction |
| `instructionRegisterMap` | `Instruction` | `LocalRegisterAssignmentInformation` | Track register assignments for debugging |
| `instructionPayloadMap` | `Instruction` | `AbstractPayload` | Link instructions to their payload data |
| `parameterInstructionsList` | — | List of register assignments | Parameter register information |

These mappings enable:
- Source-level debugging of DEX code
- Analysis of register usage patterns
- Mapping exceptions back to source locations
- Understanding the transformation process

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:133-140](), [src/main/java/soot/toDex/StmtVisitor.java:179-201]()

## Type-Based Instruction Selection

DEX uses different instruction variants based on operand types. The system maintains opcode tables for efficient selection.

### Opcode Offset Table

```mermaid
graph LR
    subgraph "Base Opcodes"
        AGET[AGET]
        APUT[APUT]
        IGET[IGET]
        IPUT[IPUT]
        SGET[SGET]
        SPUT[SPUT]
    end
    
    subgraph "Type Offsets"
        Normal["Base + 0<br/>int, float"]
        Wide["Base + 1<br/>long, double"]
        Object["Base + 2<br/>References"]
        Boolean["Base + 3<br/>boolean"]
        Byte["Base + 4<br/>byte"]
        Char["Base + 5<br/>char"]
        Short["Base + 6<br/>short"]
    end
    
    AGET --> Normal
    AGET --> Wide
    AGET --> Object
    AGET --> Boolean
    AGET --> Byte
    AGET --> Char
    AGET --> Short
```

**Example:** For an array access of type `long`:
1. Base opcode: `AGET` (ordinal value from `Opcode` enum)
2. Type offset: `WIDE_OFFSET` (1)
3. Final opcode: `Opcode.values()[AGET.ordinal() + 1]` = `AGET_WIDE`

**Sources:** [src/main/java/soot/toDex/StmtVisitor.java:143-160]()

## Integration with Type System

Before Jimple to Dex conversion, several type-related transformations ensure the code is properly typed for DEX requirements.

### Pre-Conversion Type Adjustments

The DexBody's jimplification process (which prepares code for potential re-conversion) includes:

1. **Type Resolution** (`TypeResolver`): Infers concrete types for locals
2. **Local Splitting** (`LocalSplitter`, `SharedInitializationLocalSplitter`): Separates independent uses of variables
3. **Constant Propagation**: Replaces variables with known constant values
4. **Cast Insertion**: Adds necessary type casts for type safety

These transformations from [Dex to Jimple Conversion](#5.4) ensure that when converting back to DEX, all types are concrete and instruction selection is unambiguous.

**Sources:** [src/main/java/soot/dexpler/DexBody.java:813-998]()

---

# Page: Development Tools

# Development Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.classpath](.classpath)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.project](.project)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)

</details>



This document describes the development tools and infrastructure available for working with and contributing to Soot. It covers the build system, testing framework, IDE integration, code quality tools, and continuous integration pipeline.

## Overview

Soot provides a comprehensive set of development tools to facilitate building, testing, and maintaining the framework. The toolchain includes Maven for build automation, a multi-layered testing framework, Eclipse integration for interactive development, automated code quality checks, and a CI/CD pipeline for continuous validation.

**Development Tool Architecture**

```mermaid
graph TB
    subgraph "Build System"
        Maven["Maven (pom.xml)"]
        XMLGen["XML-to-Code Generation"]
        Profiles["Build Profiles"]
    end
    
    subgraph "Testing"
        UnitTests["Unit Tests<br/>(src/test/java)"]
        SystemTests["System Tests<br/>(src/systemTest)"]
        TestTargets["Test Targets<br/>(src/systemTest/targets)"]
    end
    
    subgraph "Code Quality"
        Checkstyle["Checkstyle Plugin"]
        LicenseCheck["License Check"]
        StyleGuide["Google Style Guide"]
    end
    
    subgraph "IDE Integration"
        EclipsePlugin["Eclipse Plugin"]
        ProjectFiles[".project/.classpath"]
    end
    
    subgraph "CI/CD"
        GHActions["GitHub Actions"]
        StyleJob["Style Check Job"]
        BuildJob["Build & Test Job"]
        DeployJob["Deploy Job"]
    end
    
    Maven --> XMLGen
    Maven --> Profiles
    Maven --> UnitTests
    Maven --> SystemTests
    Maven --> Checkstyle
    Maven --> LicenseCheck
    
    TestTargets --> SystemTests
    
    Checkstyle --> StyleGuide
    
    ProjectFiles --> EclipsePlugin
    
    GHActions --> StyleJob
    GHActions --> BuildJob
    GHActions --> DeployJob
    
    StyleJob --> Checkstyle
    StyleJob --> LicenseCheck
    BuildJob --> Maven
    DeployJob --> Maven
```

Sources: [pom.xml:1-698](), [.github/workflows/ci.yml:1-98](), [README.md:104-107]()

## Build System

Soot uses Maven as its build system with extensive code generation and multi-profile support.

### Maven Configuration

The Maven build is configured in [pom.xml:1-698](). Key aspects include:

| Component | Description |
|-----------|-------------|
| Compiler Target | Java 11 ([pom.xml:55-56]()) |
| Artifact ID | `org.soot-oss:soot` |
| Build Output | `sootclasses-trunk.jar` ([pom.xml:79]()) |
| Generated Sources | 4 directories: singletons, sablecc, options, protobuf ([pom.xml:244-248]()) |

### Code Generation

Soot uses XSLT transformations to generate code from XML specifications:

**Code Generation Pipeline**

```mermaid
graph LR
    subgraph "Source XML"
        SootOpts["soot_options.xml"]
        Singletons["singletons.xml"]
    end
    
    subgraph "XSLT Transformations"
        OptXSL["make-soot-options.xsl"]
        AntXSL["ant-task.xsl"]
        PhaseXSL["phase_options_dialog.xsl"]
        DocXSL["soot_options.xsl"]
        SingleXSL["make-singletons.xsl"]
    end
    
    subgraph "Generated Code"
        OptJava["Options.java"]
        AntJava["AntTask.java"]
        PhaseJava["PhaseOptionsDialog.java"]
        OptHTML["soot_options.html"]
        SingleJava["Singletons.java"]
    end
    
    SootOpts --> OptXSL
    SootOpts --> AntXSL
    SootOpts --> PhaseXSL
    SootOpts --> DocXSL
    Singletons --> SingleXSL
    
    OptXSL --> OptJava
    AntXSL --> AntJava
    PhaseXSL --> PhaseJava
    DocXSL --> OptHTML
    SingleXSL --> SingleJava
```

The XML Maven plugin ([pom.xml:81-175]()) performs these transformations during the build:

1. **Options Generation** - Creates `Options.java` from `soot_options.xml` ([pom.xml:110-123]())
2. **Ant Task Generation** - Creates `AntTask.java` for Ant integration ([pom.xml:124-137]())
3. **Eclipse Dialog Generation** - Creates `PhaseOptionsDialog.java` for Eclipse UI ([pom.xml:138-151]())
4. **Documentation Generation** - Creates HTML documentation ([pom.xml:152-165]())
5. **Singleton Generation** - Creates `Singletons.java` from `singletons.xml` ([pom.xml:94-108]())

Sources: [pom.xml:81-175]()

### Build Profiles

Maven profiles control test execution based on Java version:

| Profile | Java Version | Excluded Tests |
|---------|--------------|----------------|
| Java8 | 8 | Java9Test, Java11Test |
| Java9 | 9+ | Java11Test |
| Java11 | 11+ | None |

The active profile is selected via Maven property ([pom.xml:596-613]()):

```
mvn test -PJava11
```

Sources: [pom.xml:596-613](), [.github/workflows/ci.yml:34-45]()

### Deployment Profile

The `deploy` profile ([pom.xml:614-696]()) is activated for releases and includes:

- **Central Publishing Plugin** - Publishes to Maven Central ([pom.xml:625-633]())
- **GPG Signing** - Signs artifacts with GPG ([pom.xml:636-656]())
- **Source/Javadoc Generation** - Attaches sources and Javadoc ([pom.xml:658-680]())
- **Assembly Plugin** - Creates jar-with-dependencies ([pom.xml:681-693]())

Sources: [pom.xml:614-696]()

## Testing Framework

Soot has two distinct test suites with different purposes and structures.

### Test Organization

**Test Structure**

```mermaid
graph TB
    subgraph "Unit Tests"
        UT["src/test/java"]
        UTR["src/test/resources"]
    end
    
    subgraph "System Tests"
        ST["src/systemTest/java"]
        STT["src/systemTest/targets"]
        STR["src/systemTest/resources"]
        STTR["src/systemTest/targets-resources"]
    end
    
    subgraph "Build Outputs"
        TC["target/test-classes"]
        STC["target/systemTest-classes"]
        STTC["target/systemTest-target-classes"]
    end
    
    UT --> TC
    UTR --> TC
    ST --> STC
    STR --> STC
    STT --> STTC
    STTR --> STTC
    
    TC --> Surefire["maven-surefire-plugin"]
    STC --> Surefire
    STTC --> Surefire
```

Sources: [pom.xml:253-339](), [.classpath:9-45]()

### Unit Tests

Located in `src/test/java`, these tests validate individual components:

- Fast execution
- Mock dependencies using PowerMock/Mockito ([pom.xml:530-546]())
- Use Hamcrest matchers ([pom.xml:523-528]())
- Run in the `default-test` phase

Example test structure from [src/test/java/soot/asm/backend/InstanceOfCastsTest.java:37-94]():

```java
public class InstanceOfCastsTest extends AbstractASMBackendTest {
  @Override
  protected void generate(TraceClassVisitor cw) {
    // Generate bytecode for testing
  }
  
  @Override
  protected String getTargetClass() {
    return "soot.asm.backend.targets.InstanceOfCasts";
  }
}
```

Sources: [src/test/java/soot/asm/backend/InstanceOfCastsTest.java:1-94](), [pom.xml:516-546]()

### System Tests

Located in `src/systemTest/java`, these tests validate end-to-end functionality by running Soot on actual Java programs.

**System Test Workflow**

```mermaid
graph LR
    subgraph "Test Targets"
        JavaSrc["Java Source<br/>(src/systemTest/targets)"]
        Resources["Resources<br/>(targets-resources)"]
    end
    
    subgraph "Compilation"
        Compile["maven-compiler-plugin"]
        TargetClasses["target/systemTest-target-classes"]
    end
    
    subgraph "Test Execution"
        TestCode["Test Code<br/>(src/systemTest/java)"]
        Framework["AbstractTestingFramework"]
        Soot["Soot Analysis"]
    end
    
    subgraph "Validation"
        Assert["Assertions"]
        Results["Test Results"]
    end
    
    JavaSrc --> Compile
    Resources --> TargetClasses
    Compile --> TargetClasses
    
    TargetClasses --> TestCode
    TestCode --> Framework
    Framework --> Soot
    
    Soot --> Assert
    Assert --> Results
```

The build process ([pom.xml:261-289]()):

1. Compiles test target Java files to `target/systemTest-target-classes`
2. Copies test target resources ([pom.xml:200-213]())
3. Compiles test code to `target/systemTest-classes`
4. Executes tests via Surefire ([pom.xml:316-330]())

Example system test from [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java:37-58]():

```java
@PowerMockIgnore({"com.sun.org.apache.xerces.*", "javax.xml.*", "org.xml.*", "org.w3c.*"})
public class Issue1146Test extends AbstractTestingFramework {
  @Test
  public void getVertragTest() {
    String testClass = "soot.lambdaMetaFactory.Issue1146";
    final SootMethod target = prepareTarget(
        methodSigFromComponents(testClass, "soot.lambdaMetaFactory.Issue1146$Vertrag", 
                                "getVertrag", "java.lang.String"),
        testClass, "java.util.function.Function");
    // if no exception is thrown, everything is working as intended
  }
}
```

The corresponding test target is in [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java:34-56]():

```java
public class Issue1146 {
  public Vertrag getVertrag(String vsnr) {
    List<String> myList = Arrays.asList("element1", "element2", "element3");
    myList.forEach(element -> System.out.println(element));
    return new Vertrag();
  }
  
  private class Vertrag { }
}
```

Sources: [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java:1-59](), [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java:1-57](), [pom.xml:261-330]()

### Test Execution

The Surefire plugin ([pom.xml:292-339]()) is configured with:

- **Fork Settings** - No fork reuse, single fork count ([pom.xml:304-305]())
- **Excluded Groups** - Controlled by profile ([pom.xml:306]())
- **JVM Arguments** - Opens Java modules for testing ([pom.xml:307-314]())
- **Two Executions** - Separate for system tests and unit tests ([pom.xml:316-338]())

Run tests with:
```
mvn test                    # All tests
mvn test -PJava11          # With Java 11 profile
mvn test -Dtest=Issue1146Test  # Specific test
```

Sources: [pom.xml:292-339](), [README.md:104-106]()

## Code Quality Tools

Soot enforces code quality through automated checks integrated into the build process.

### Checkstyle

The Checkstyle plugin ([pom.xml:355-381]()) validates code style compliance:

**Checkstyle Configuration**

| Property | Value |
|----------|-------|
| Configuration | `codingstyle/soot_checkstyle_checks.xml` ([pom.xml:72]()) |
| Checkstyle Version | 8.18 ([pom.xml:70]()) |
| Fail on Violation | true ([pom.xml:73]()) |
| Phase | verify ([pom.xml:367]()) |

The style is based on the Google Java Style Guide with some relaxations ([CONTRIBUTING.md:14-16]()):

```
mvn checkstyle:check
```

Sources: [pom.xml:355-381](), [CONTRIBUTING.md:14-23]()

### License Header Checking

The license-maven-plugin ([pom.xml:382-410]()) ensures all source files have correct LGPL headers:

| Setting | Value |
|---------|-------|
| License | LGPL v2.1 ([pom.xml:391]()) |
| Inception Year | 1997 ([pom.xml:389]()) |
| Organization | Raja Vallée-Rai and others ([pom.xml:392]()) |
| Checked Directories | src/main/java, src/test/java, src/systemTest ([pom.xml:393-399]()) |
| Phase | verify ([pom.xml:407]()) |

The license header must appear after the package declaration ([CONTRIBUTING.md:25-27]()).

Run license check:
```
mvn license:check-file-header
```

Sources: [pom.xml:382-410](), [CONTRIBUTING.md:25-27]()

### Pre-Commit Validation

Before committing or creating pull requests, run:
```
mvn clean verify
```

This executes:
1. Code generation (XSLT transforms)
2. Compilation
3. Unit tests
4. System tests
5. Checkstyle validation
6. License header checking

Sources: [CONTRIBUTING.md:29](), [pom.xml:1-441]()

## Eclipse Integration

The Soot Eclipse Plugin integrates Soot's analysis and transformation capabilities with the Eclipse IDE.

### Plugin Architecture

**Eclipse Plugin Architecture**

```mermaid
graph TD
    subgraph "Eclipse Platform"
        EP["Eclipse Plugin System"]
        EUI["Eclipse UI Extensions"]
        EJE["Java Editor"]
        ER["Eclipse Resources"]
    end
    
    subgraph "Soot Eclipse Plugin"
        SP["SootPlugin"]
        CFGEd["CFG Editor"]
        JimEd["Jimple Editor"]
        OptDlg["Options Dialog"]
        SRunner["Soot Runner"]
        AttrH["Attribute Handler"]
    end
    
    subgraph "Soot Framework"
        SM["soot.Main"]
        SO["soot.Options"]
        SJ["soot.jimple"]
        SCFG["soot.toolkits.graph"]
        SA["soot.tagkit"]
    end
    
    EP --> SP
    EUI --> CFGEd
    EUI --> JimEd
    EUI --> OptDlg
    EJE --> AttrH
    ER --> SRunner
    
    SP --> SRunner
    SRunner --> SM
    OptDlg --> SO
    JimEd --> SJ
    CFGEd --> SCFG
    AttrH --> SA
```

Sources: [.project:1-24](), [.classpath:1-68]()

### Installation

The Soot Eclipse Plugin can be installed through Eclipse's update mechanism:

1. In Eclipse, go to **Help → Install New Software**
2. Enter the update site URL: `http://www.sable.mcgill.ca/soot/eclipse/updates/`
3. Select the Soot plugin and follow the installation instructions
4. Restart Eclipse after installation

The plugin is compatible with Eclipse 3.1 and later versions. It works with Java 1.5 or later, which is also required for Soot itself.

Sources: [index.html:92-107](), [eclipse/updates/index.html](), [soot_download.html:118-134]()

### Features

The Soot Eclipse Plugin provides several key capabilities:

| Feature | Description |
|---------|-------------|
| Optimization | Apply Soot's optimizations to class files directly within Eclipse |
| Decompilation | Import and decompile class files using the Dava decompiler |
| Jimple Editing | Edit Jimple code with syntax highlighting |
| Attribute Visualization | View attribute information at both source and IR levels |
| Interactive CFG | Develop and debug analyses with an interactive control flow graph |

### Workflow

**Typical Plugin Usage Workflow**

```mermaid
graph LR
    subgraph "Input"
        JF["Java Source/Class Files"]
    end
    
    subgraph "Actions"
        SC["Configure Soot Options"]
        RS["Run Soot"]
        CJ["Create Jimple"]
        DD["Dava Decompile"]
    end
    
    subgraph "Output Views"
        JV["Jimple View"]
        DV["Decompiled Code"]
        AV["Attribute View"]
        CV["CFG Analysis"]
    end
    
    JF --> SC
    SC --> RS
    JF --> CJ
    JF --> DD
    JF --> RS
    
    RS --> JV
    RS --> AV
    RS --> CV
    CJ --> JV
    DD --> DV
    AV --> JF
```

### Usage

#### Setting Up

After installing the plugin, you need to enable its menus:

1. Select **Window → Customize Perspective**
2. Expand the "Other" option in the tree
3. Click on "Soot" then "OK"

This adds Soot menu items under the Project menu. You should also switch to the Java Perspective by selecting **Window → Open Perspective → Java**.

#### Running Soot

You can run Soot on different targets:

**On Projects**
1. Select any Java file in the project
2. Choose **Project → Soot** and select one of the options:
   - **Create Jimple for Project** - generates Jimple files
   - **Dava Decompile Project** - decompiles class files
   - **Run Soot...** - opens a dialog with all Soot options
   - **Manage Configurations...** - opens a dialog to manage saved configurations

**On Files or Folders**
1. Select the file or folder in the Package Explorer
2. Right-click and select **Soot** followed by the desired action

#### Working with Attributes

Soot can generate code attributes that appear as annotations in the source code. To enable this:

1. Select **Output Options → Output Format → Jimple File**
2. Under **Jimple Annotations Pack**, enable the desired checks
   - Null Pointer Check Options
   - Array Bounds Check Options

After running Soot, markers will appear in the generated Jimple files and original Java source files. Hovering over these markers displays attribute tooltips.

#### Attribute Visualization

The Eclipse plugin supports three ways to visualize Soot attributes:

1. **Text tooltips** - display information when hovering over code
2. **Color highlighting** - highlights code sections with background colors
3. **Pop-up links** - links to other parts of the code

The attribute types are:

| Attribute Type | Class | Description |
|----------------|-------|-------------|
| String Tags | `StringTag` | Shows text information in tooltips |
| Color Tags | `ColorTag` | Highlights code with background colors |
| Link Tags | `LinkTag` | Creates clickable links to other code locations |

#### Interactive CFG

The Control Flow Graph viewer provides interactive features for analysis development:

1. Step through execution paths
2. Visualize flow information
3. Track analysis states

The CFG viewer includes controls for:
- Stepping forward/backward
- Completing method analysis
- Moving to the next method
- Stopping interaction

#### Using Custom Main Classes

For advanced users who extend Soot with custom implementations, the plugin supports running custom Main classes:

1. Put your compiled classes in the Eclipse plugin directory
2. Edit the plugin.xml file to include your classes path
3. In the Soot Options Dialog, specify your custom main class

#### Memory Considerations

For memory-intensive Soot configurations, it may be necessary to increase Eclipse's memory allocation:

```
eclipse -vmargs -Xmx300M
```

This provides more heap space for complex analyses and transformations.

Sources: [eclipse/soot-eclipse-plugin-howto.html:127-130]()

## Development History

The Soot Eclipse Plugin was developed by Jennifer Lhotak and has evolved with Soot over multiple versions. It has gone through several improvements since its initial inclusion in Soot 2.0:

- Version 2.0 (2003): First release of the Eclipse plugin
- Version 2.2.1 (2005): Updated to work with Eclipse 3.x
- Later versions: Improved visual attributes, attribute management, and interactive CFGs

Sources: [CHANGES:227-243](), [credits:80-82]()

---

# Page: Eclipse Plugin

# Eclipse Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.classpath](.classpath)
- [.project](.project)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java)
- [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java](eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java)

</details>



## Purpose and Scope

This document describes Soot's Eclipse IDE integration, which provides a graphical user interface for configuring and running Soot analyses within the Eclipse development environment. The plugin enables developers to interactively visualize control flow graphs (CFGs), configure analysis options through dialogs, and view analysis results with tags directly in the IDE.

For information about command-line configuration, see [Command-Line Options](#2.2). For details on the underlying options system that the Eclipse UI wraps, see [Options System Architecture](#2.1).

---

## Plugin Architecture

The Eclipse plugin is structured as a standard Eclipse plugin project located under the `eclipse/ca.mcgill.sable.soot/` directory. It integrates with Eclipse's Graphical Editing Framework (GEF) to provide rich visualization capabilities for Soot's intermediate representations and analysis results.

```mermaid
graph TB
    subgraph "Eclipse IDE"
        Workbench["Eclipse Workbench"]
        EditorPart["IEditorPart"]
        ActionBar["ActionBarContributor"]
    end
    
    subgraph "Soot Eclipse Plugin<br/>eclipse/ca.mcgill.sable.soot/"
        CFGEditor["CFG Editor<br/>Graph Visualization"]
        OptionsDialog["PhaseOptionsDialog<br/>Generated from XML"]
        ActionContributor["CFGActionBarContributor"]
        Actions["Interactive Actions<br/>StepForward/Backward/etc"]
    end
    
    subgraph "Soot Core"
        Options["Options.v()<br/>Configuration Singleton"]
        InteractionHandler["InteractionHandler<br/>soot.toolkits.graph.interaction"]
        PackManager["PackManager<br/>Analysis Pipeline"]
        Scene["Scene<br/>Program State"]
    end
    
    Workbench --> EditorPart
    EditorPart --> CFGEditor
    ActionBar --> ActionContributor
    ActionContributor --> Actions
    Actions --> InteractionHandler
    
    CFGEditor --> Scene
    OptionsDialog --> Options
    Options --> PackManager
    
    InteractionHandler --> PackManager
```

**Diagram: Eclipse Plugin Integration Architecture**

The plugin consists of:
- **CFG Editors**: Visualize control flow graphs using Eclipse GEF
- **Options Dialogs**: UI for configuring phase options (generated from `soot_options.xml`)
- **Action Contributions**: Toolbar and menu items for interactive analysis
- **Integration Layer**: Bridges Eclipse UI events to Soot's core components

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:1-112]()

---

## Eclipse Project Configuration

The Soot project includes Eclipse metadata files that configure the plugin for development within Eclipse IDE.

### Project Structure

The `.project` file defines the Eclipse project nature and build commands:

| Element | Value | Description |
|---------|-------|-------------|
| Project Name | `soot` | Eclipse project identifier |
| Build Command | `org.eclipse.jdt.core.javabuilder` | Java compiler |
| Build Command | `org.eclipse.m2e.core.maven2Builder` | Maven integration |
| Nature | `org.eclipse.jdt.core.javanature` | Java project nature |
| Nature | `org.eclipse.m2e.core.maven2Nature` | Maven nature |

Sources: [.project:1-24]()

### Classpath Configuration

The `.classpath` file defines source folders and dependencies:

```mermaid
graph LR
    subgraph "Source Folders"
        MainJava["src/main/java"]
        MainGenOptions["src/main/generated/options<br/>PhaseOptionsDialog.java"]
        MainGenSablecc["src/main/generated/sablecc"]
        MainGenProtobuf["src/main/generated/protobuf"]
        MainGenSingletons["src/main/generated/singletons"]
        MainResources["src/main/resources"]
    end
    
    subgraph "Test Sources"
        TestJava["src/test/java"]
        SystemTestJava["src/systemTest/java"]
        SystemTestTargets["src/systemTest/targets"]
        TestResources["src/test/resources"]
    end
    
    subgraph "Dependencies"
        JRE["JavaSE-11<br/>JRE Container"]
        Maven["M2E Maven Dependencies"]
    end
    
    subgraph "Output"
        ClassesOut["target/classes"]
        TestClassesOut["target/test-classes"]
        SystemTestOut["target/systemTest-target-classes"]
    end
    
    MainJava --> ClassesOut
    MainGenOptions --> ClassesOut
    MainGenSablecc --> ClassesOut
    MainGenProtobuf --> ClassesOut
    MainGenSingletons --> ClassesOut
    MainResources --> ClassesOut
    
    TestJava --> TestClassesOut
    SystemTestJava --> TestClassesOut
    TestResources --> TestClassesOut
    
    SystemTestTargets --> SystemTestOut
    
    JRE --> ClassesOut
    Maven --> ClassesOut
```

**Diagram: Eclipse Classpath Structure**

Key classpath entries:
- **Generated Options**: `src/main/generated/options` contains `PhaseOptionsDialog.java` and other option UI classes generated from `soot_options.xml`
- **System Test Targets**: `src/systemTest/targets` compiled separately to `target/systemTest-target-classes`
- **Maven Integration**: Dependencies managed through `org.eclipse.m2e.MAVEN2_CLASSPATH_CONTAINER`

Sources: [.classpath:1-69]()

---

## CFG Visualization and Interactive Analysis

The Eclipse plugin provides interactive visualization of Soot's control flow graphs through GEF-based editors. This enables developers to step through analysis passes and observe how data flows through programs.

### Action Bar Contributor

The `CFGActionBarContributor` class extends Eclipse GEF's `ActionBarContributor` to add Soot-specific actions to the toolbar and menu:

```mermaid
graph TB
    ActionBarContributor["CFGActionBarContributor<br/>eclipse/.../cfg/actions/"]
    
    subgraph "Built Actions"
        StepForward["StepForwardAction<br/>Step to next FlowSet"]
        StepBackward["StepBackwardAction<br/>Step to previous FlowSet"]
        FinishMethod["FinishMethodAction<br/>Complete method analysis"]
        NextMethod["NextMethodAction<br/>Move to next method"]
        FlowSelect["FlowSelectAction<br/>Select flow element"]
        StopInteraction["StopInteractionAction<br/>Halt interactive mode"]
    end
    
    subgraph "GEF Actions"
        ZoomIn["ZoomInRetargetAction"]
        ZoomOut["ZoomOutRetargetAction"]
    end
    
    subgraph "Eclipse UI"
        Toolbar["IToolBarManager"]
        Menu["IMenuManager"]
        Editor["IEditorPart"]
    end
    
    ActionBarContributor --> StepForward
    ActionBarContributor --> StepBackward
    ActionBarContributor --> FinishMethod
    ActionBarContributor --> NextMethod
    ActionBarContributor --> FlowSelect
    ActionBarContributor --> StopInteraction
    ActionBarContributor --> ZoomIn
    ActionBarContributor --> ZoomOut
    
    ActionBarContributor --> Toolbar
    ActionBarContributor --> Menu
    
    Editor --> StepForward
    Editor --> StepBackward
    Editor --> FinishMethod
    Editor --> NextMethod
    Editor --> FlowSelect
    Editor --> StopInteraction
```

**Diagram: CFG Action Bar Architecture**

The contributor creates and manages six interactive actions:

| Action | ID | Purpose |
|--------|-----|---------|
| `StepForwardAction` | `STEP_FORWARD` | Advance to next FlowSet in analysis |
| `StepBackwardAction` | `STEP_BACKWARD` | Return to previous FlowSet |
| `FinishMethodAction` | `FINISH_METHOD` | Complete analysis of current method |
| `NextMethodAction` | `NEXT_METHOD` | Move to next method in sequence |
| `FlowSelectAction` | N/A | Select flow elements in CFG |
| `StopInteractionAction` | `STOP_INTERACTION` | Terminate interactive analysis mode |

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:31-112]()

### Interactive Analysis Actions

Each action extends Eclipse GEF's `EditorPartAction` and communicates with Soot's `InteractionHandler`:

```mermaid
graph LR
    subgraph "Eclipse Plugin Action"
        StopAction["StopInteractionAction"]
        RunMethod["run()"]
        ImageDesc["ImageDescriptor<br/>stop_icon.gif"]
    end
    
    subgraph "Soot Core"
        InteractionHandler["InteractionHandler.v()<br/>soot.toolkits.graph.interaction"]
        StopMethod["stopInteraction(boolean)"]
        SetCon["setInteractionCon()"]
    end
    
    StopAction --> RunMethod
    StopAction --> ImageDesc
    RunMethod --> StopMethod
    RunMethod --> SetCon
    StopMethod --> InteractionHandler
    SetCon --> InteractionHandler
```

**Diagram: StopInteractionAction Flow**

The `StopInteractionAction` demonstrates the plugin's integration pattern:

1. **Action Creation**: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java:36-40]()
   - Sets icon from `SootPlugin.getImageDescriptor("stop_icon.gif")`
   - Defines tooltip text

2. **Execution**: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java:56-59]()
   - Calls `InteractionHandler.v().stopInteraction(true)`
   - Calls `InteractionHandler.v().setInteractionCon()`

3. **Editor Binding**: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java:61-63]()
   - Associates action with `IEditorPart` for context

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/StopInteractionAction.java:1-70]()

---

## Toolbar and Menu Contributions

The plugin extends Eclipse's toolbar and menu system to provide quick access to Soot analysis operations.

### Toolbar Layout

The `contributeToToolBar` method adds actions in sequence:

```mermaid
graph LR
    Separator1["Separator"]
    StepBack["Step Backward<br/>Button"]
    StepFwd["Step Forward<br/>Button"]
    Finish["Finish Method<br/>Button"]
    Next["Next Method<br/>Button"]
    Stop["Stop Interaction<br/>Button"]
    
    Separator1 --> StepBack
    StepBack --> StepFwd
    StepFwd --> Finish
    Finish --> Next
    Next --> Stop
```

**Diagram: Eclipse Toolbar Button Order**

Implementation: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:79-90]()

### Menu Structure

The `contributeToMenu` method creates a "View" menu with zoom controls:

```
Menu Bar
├── Edit (standard)
├── View (inserted after Edit)
│   ├── Zoom In
│   └── Zoom Out
└── ...
```

Implementation: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:92-100]()

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:79-100]()

---

## Editor Lifecycle Management

The plugin manages action state through the editor lifecycle:

### Active Editor Update

The `setActiveEditor` method synchronizes all actions with the current editor:

```mermaid
graph TB
    EditorChange["IEditorPart<br/>Editor Activated"]
    SetActive["setActiveEditor(IEditorPart)"]
    
    subgraph "Action Updates"
        UpdateStepFwd["stepForward.setEditorPart(editor)"]
        UpdateStepBack["stepBackward.setEditorPart(editor)"]
        UpdateFinish["finishMethod.setEditorPart(editor)"]
        UpdateNext["nextMethod.setEditorPart(editor)"]
        UpdateSelect["flowSelect.setEditorPart(editor)"]
        UpdateStop["stopInteraction.setEditorPart(editor)"]
    end
    
    EditorChange --> SetActive
    SetActive --> UpdateStepFwd
    SetActive --> UpdateStepBack
    SetActive --> UpdateFinish
    SetActive --> UpdateNext
    SetActive --> UpdateSelect
    SetActive --> UpdateStop
```

**Diagram: Editor Part Binding Flow**

When the active editor changes, all actions are rebound to maintain proper context for their operations. This ensures that interactive analysis actions operate on the correct CFG editor instance.

Implementation: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:102-110]()

Sources: [eclipse/ca.mcgill.sable.soot/src/ca/mcgill/sable/soot/cfg/actions/CFGActionBarContributor.java:102-110]()

---

## Integration with Soot Configuration System

The Eclipse plugin integrates with Soot's XML-driven configuration system described in [Options System Architecture](#2.1). The `PhaseOptionsDialog.java` class is generated from `soot_options.xml` using XSLT transformations, ensuring consistency between the command-line interface and Eclipse UI.

### Configuration Flow

```mermaid
graph TB
    XML["soot_options.xml<br/>Single Source of Truth"]
    XSLT["XSLT Transform<br/>make-soot-options.xsl"]
    Generated["PhaseOptionsDialog.java<br/>src/main/generated/options"]
    
    Classpath[".classpath Entry<br/>Line 23-28"]
    
    EclipseUI["Eclipse Plugin UI<br/>Dialog Widgets"]
    OptionsSingleton["Options.v()<br/>Runtime Configuration"]
    PackManager["PackManager<br/>Analysis Execution"]
    
    XML --> XSLT
    XSLT --> Generated
    Generated --> Classpath
    Classpath --> EclipseUI
    EclipseUI --> OptionsSingleton
    OptionsSingleton --> PackManager
```

**Diagram: Eclipse Configuration Integration**

The generated dialog classes provide:
- **Phase Options**: UI widgets for each transform's configurable parameters
- **Validation**: Type-safe option value constraints
- **Documentation**: Inline help text from XML descriptions
- **Synchronization**: Bidirectional binding with `Options.v()` singleton

Sources: [.classpath:23-28](), architecture diagrams

---

## Summary

The Eclipse plugin provides a rich IDE integration for Soot through:

| Component | Purpose | Key Classes |
|-----------|---------|-------------|
| CFG Visualization | Interactive graph display | CFG Editor (GEF-based) |
| Action Contributions | Toolbar/menu analysis controls | `CFGActionBarContributor`, action classes |
| Options Dialogs | GUI configuration interface | `PhaseOptionsDialog` (generated) |
| Interaction Handler | Step-through analysis | `InteractionHandler` bridge |

The plugin leverages Eclipse's extension points and GEF framework while maintaining tight integration with Soot's core configuration and analysis systems through the `Options` singleton and `InteractionHandler`.

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.classpath](.classpath)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.project](.project)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [pom.xml](pom.xml)
- [soot.psf](soot.psf)
- [src/main/java/soot/Main.java](src/main/java/soot/Main.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1146Test.java)
- [src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java](src/systemTest/java/soot/lambdaMetaFactory/Issue1292Test.java)
- [src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java](src/systemTest/targets-resources/soot/lambdaMetaFactory/Issue1292.java)
- [src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java](src/systemTest/targets/soot/lambdaMetaFactory/Issue1146.java)
- [src/test/java/soot/asm/backend/InstanceOfCastsTest.java](src/test/java/soot/asm/backend/InstanceOfCastsTest.java)

</details>



This document describes Soot's testing infrastructure and how to write tests for the framework. Soot employs a comprehensive testing system that enables both unit and system testing of its various components. The testing framework provides utilities for setting up the Soot environment, preparing analysis targets, and validating analysis results.

## 1. Overview of the Testing Framework

Soot's testing framework is centered around the `AbstractTestingFramework` class, which provides a foundation for creating tests that analyze Java, Jimple, or Dex code. The framework enables developers to test various aspects of Soot, including:

- Core functionality (transformations, analyses)
- Bytecode processing (Java, Dex)
- Call graph construction
- Points-to analysis
- Lambda handling
- Polymorphic method resolution

```mermaid
graph TD
    subgraph "Soot Testing Architecture"
        ATF["AbstractTestingFramework"]
        UnitTests["Unit Tests"]
        SystemTests["SystemTests"]
        TestTargets["Test Target Classes"]
        Resources["Test Resources"]
        
        PowerMock["PowerMock Integration"]
        JUnit["JUnit Framework"]
        Maven["Maven Test Configuration"]
        
        ATF --> |"extends"| UnitTests
        ATF --> |"extends"| SystemTests
        SystemTests --> |"analyzes"| TestTargets
        SystemTests --> |"uses"| Resources
        
        ATF --> |"uses"| PowerMock
        ATF --> |"runs with"| JUnit
        Maven --> |"configures"| UnitTests
        Maven --> |"configures"| SystemTests
    end
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:1-361](), [pom.xml:293-340]()

## 2. Core Components

### 2.1 AbstractTestingFramework

The `AbstractTestingFramework` class is the heart of Soot's testing infrastructure. It provides methods to set up the Soot environment, prepare analysis targets, and validate analysis results.

```mermaid
classDiagram
    class AbstractTestingFramework {
        +SYSTEMTEST_TARGET_CLASSES_DIR: String
        +methodSigFromComponents(String, String): String
        +methodSigFromComponents(String, String, String, String...): String
        +validateAllBodies(SootClass...): void
        #prepareTarget(String, String...): SootMethod
        #prepareTarget(String, Collection~String~): SootMethod
        #mockStatics(): void
        #runSoot(): void
        #setupSoot(): void
        #getExcludes(): List~String~
        +generateClass(SootClass): Class
        +generateBytecode(SootClass): byte[]
        +convertBodyToBaf(SootMethod): void
        +getOrResolveSootClass(Scene, String, int): SootClass
    }
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:66-361]()

Key methods provided by the framework include:

- **prepareTarget**: Sets up the Soot Scene by analyzing classes and generating a call graph for a given target method.
- **setupSoot**: Configures Soot options for testing.
- **mockStatics**: Hook for mocking static members with PowerMock if needed.
- **runSoot**: Runs Soot's analysis packs.
- **getExcludes**: Defines classes/packages to exclude from analysis.
- **validateAllBodies**: Validates all method bodies in given classes.
- **generateClass/generateBytecode**: Converts Soot classes to JVM bytecode.

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:104-135](), [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:144-192]()

### 2.2 Test Types

Soot's testing framework supports two main types of tests:

1. **Unit Tests**: Focus on testing individual components and methods.
2. **System Tests**: Test the integration of multiple components and end-to-end functionality.

```mermaid
graph TD
    subgraph "Test Types"
        UnitTests["Unit Tests"]
        SystemTests["System Tests"]
        
        UnitTests --> |"Mock dependencies"| SmallScope["Test in isolation"]
        SystemTests --> |"Use real dependencies"| LargeScope["Test integration"]
        
        subgraph "Unit Test Focus"
            UTClasses["Individual classes"]
            UTMethods["Individual methods"]
            UTAlgorithms["Algorithms"]
        end
        
        subgraph "System Test Focus"
            STAnalysis["Analysis pipelines"]
            STTransformation["Transformation chains"]
            STIntegration["Component integration"]
            STEndToEnd["End-to-end functionality"]
        end
        
        UnitTests --> UTClasses
        UnitTests --> UTMethods
        UnitTests --> UTAlgorithms
        
        SystemTests --> STAnalysis
        SystemTests --> STTransformation
        SystemTests --> STIntegration
        SystemTests --> STEndToEnd
    end
```

Sources: [pom.xml:254-292](), [pom.xml:317-339]()

## 3. Setting Up Tests

### 3.1 Creating a Basic Test

To create a test using the framework:

1. Create a class that extends `AbstractTestingFramework`
2. Add the necessary JUnit and PowerMock annotations
3. Implement test methods that use the framework methods

Example of a basic test:

```java
@RunWith(PowerMockRunner.class)
@PowerMockIgnore({ "com.sun.org.apache.xerces.*", "javax.xml.*", "org.xml.*", "org.w3c.*" })
public class MyTest extends AbstractTestingFramework {

    private static final String TEST_TARGET_CLASS = "my.package.TestTarget";

    @Test
    public void testSomeFeature() {
        // Prepare the target method for analysis
        SootMethod method = prepareTarget(
            "<" + TEST_TARGET_CLASS + ": void targetMethod()>", 
            TEST_TARGET_CLASS
        );
        
        // Perform assertions on the analysis results
        Assert.assertNotNull(method);
        Assert.assertTrue(method.isConcrete());
        // More assertions...
    }
}
```

Sources: [src/systemTest/java/soot/testing/framework/HelloTestingFrameworkTest.java:1-47]()

### 3.2 Test Configuration

The framework offers several configuration options through method overrides:

```mermaid
flowchart TD
    subgraph "Test Configuration Flow"
        TestClass["Test Class extends\nAbstractTestingFramework"]
        PrepareTarget["prepareTarget(targetMethodSignature, classesToAnalyze)"]
        SetupSoot["setupSoot()"]
        RunSoot["runSoot()"]
        MockStatics["mockStatics()"]
        GetExcludes["getExcludes()"]
        
        TestClass --> |"1. calls"| PrepareTarget
        PrepareTarget --> |"2. calls"| SetupSoot
        SetupSoot --> |"3. loads classes"| Scene["Scene.v().loadNecessaryClasses()"]
        Scene --> |"4. optionally calls"| MockStatics
        MockStatics --> |"5. creates target"| CreateTest["createTestTarget()"]
        CreateTest --> |"6. calls"| RunSoot
    end
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:104-146]()

#### Override `setupSoot()`

Override this method to customize Soot options for your test:

```java
@Override
protected void setupSoot() {
    super.setupSoot(); // Don't forget this call
    Options.v().set_whole_program(true);
    Options.v().set_allow_phantom_refs(true);
    PhaseOptions.v().setPhaseOption("cg.spark", "on");
    // Additional configuration...
}
```

Sources: [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:46-54](), [src/systemTest/java/soot/dexpler/instructions/DexByteCodeInstrutionsTest.java:59-75]()

#### Override `runSoot()`

Override this method to control how Soot runs:

```java
@Override
protected void runSoot() {
    // Default is PackManager.v().runPacks();
    // You can customize the execution here
    PackManager.v().runBodyPacks(); // Run only body packs, for example
}
```

Sources: [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:56-59](), [src/systemTest/java/soot/dexpler/instructions/DexByteCodeInstrutionsTest.java:77-80]()

#### Override `getExcludes()`

Override this method to specify which packages/classes to exclude from analysis:

```java
@Override
protected List<String> getExcludes() {
    List<String> excludeList = super.getExcludes();
    excludeList.add("some.package.*");
    return excludeList;
}
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:182-192]()

## 4. Testing Features and Use Cases

### 4.1 Testing Method Analysis

The framework makes it easy to test method analysis. Here's a typical pattern:

1. Prepare target method using `prepareTarget`
2. Retrieve and analyze its body
3. Make assertions about the analysis results

Example:

```java
@Test
public void testMethodAnalysis() {
    // Prepare target method
    SootMethod method = prepareTarget(
        methodSigFromComponents("test.Class", "void", "method", "java.lang.String"),
        "test.Class"
    );
    
    // Retrieve and validate body
    Body body = method.retrieveActiveBody();
    body.validate();
    
    // Make assertions about the method body
    for (Unit unit : body.getUnits()) {
        if (unit instanceof AssignStmt) {
            // Test specific aspects of the statements
        }
    }
}
```

Sources: [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:61-85]()

### 4.2 Testing Call Graphs

The framework allows testing call graph construction:

```java
@Test
public void testCallGraph() {
    // Prepare target that will build a call graph
    SootMethod method = prepareTarget(targetMethodSignature, classesToAnalyze);
    
    // Get the call graph
    CallGraph cg = Scene.v().getCallGraph();
    
    // Test edges in the call graph
    boolean found = false;
    for (Edge edge : cg.edgesOutOf(method)) {
        if (edge.getTgt().method().toString().equals(expectedTarget)) {
            found = true;
            break;
        }
    }
    
    Assert.assertTrue("Expected edge not found", found);
}
```

Sources: [src/systemTest/java/soot/lambdaMetaFactory/AbstractLambdaMetaFactoryCGTest.java:56-95]()

### 4.3 Testing Bytecode Processing

For testing Dex/Android bytecode processing:

```java
@Override
protected void setupSoot() {
    super.setupSoot();
    Options.v().set_src_prec(Options.src_prec_apk);
    Options.v().set_process_dir(Arrays.asList(dexFilePath, rtJarPath));
    Options.v().set_force_android_jar(androidJarPath);
    Options.v().set_android_api_version(apiVersion);
}
```

Sources: [src/systemTest/java/soot/dexpler/instructions/DexByteCodeInstrutionsTest.java:59-75]()

### 4.4 Using Mocking in Tests

The framework integrates with PowerMock to allow mocking:

```java
@Override
protected void mockStatics() {
    // Mock static methods or fields
    PowerMockito.mockStatic(SomeClass.class);
    when(SomeClass.staticMethod(anyString())).thenReturn("mocked result");
}
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:141-142](), [src/test/java/soot/baf/ASMBackendMockingTest.java:62-73]()

## 5. System Tests

System tests in Soot are located in the `src/systemTest/java` directory, with target classes in `src/systemTest/targets` and resources in `src/systemTest/resources`.

```mermaid
graph LR
    subgraph "System Test Organization"
        SystemTestJava["src/systemTest/java"]
        SystemTestTargets["src/systemTest/targets"]
        SystemTestResources["src/systemTest/resources"]
        
        SystemTestJava --> |"contains"| TestClasses["Test Classes"]
        SystemTestTargets --> |"contains"| TargetClasses["Target Classes for Analysis"]
        SystemTestResources --> |"contains"| TestResources["Test Resources (e.g. Dex files)"]
        
        TestClasses --> |"analyze"| TargetClasses
        TestClasses --> |"use"| TestResources
    end
```

Sources: [pom.xml:254-292]()

### 5.1 Maven Configuration

The Maven build system is configured to:

1. Compile the system test targets to the `target/systemTest-target-classes` directory
2. Copy system test resources to `target/systemTest-classes`
3. Run the system tests using the Surefire plugin

These configurations are defined in the `pom.xml` file.

Sources: [pom.xml:199-228](), [pom.xml:262-291](), [pom.xml:318-331]()

### 5.2 Example System Tests

Soot includes several example system tests that can be used as templates:

| Test Class | Purpose |
|------------|---------|
| `HelloTestingFrameworkTest` | Basic test to verify the framework |
| `DexByteCodeInstrutionsTest` | Test Dex bytecode processing |
| `PolymorphicDispatchTest` | Test polymorphic method dispatch |
| `AbstractLambdaMetaFactoryCGTest` | Test lambda metafactory handling |
| `LambdaMetaFactoryAdaptTest` | Test lambda adaptation |

Sources: [src/systemTest/java/soot/testing/framework/HelloTestingFrameworkTest.java:34-47](), [src/systemTest/java/soot/dexpler/instructions/DexByteCodeInstrutionsTest.java:52-136](), [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:42-112]()

## 6. Best Practices

### 6.1 Target Preparation

Always prepare your test target with the necessary classes to analyze:

```java
SootMethod target = prepareTarget(
    "<package.Class: returnType methodName(paramTypes)>",
    "package.Class", "other.required.Class", "yet.another.Class"
);
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:104-106]()

### 6.2 Body Validation

Always validate method bodies to ensure correctness:

```java
Body body = method.retrieveActiveBody();
body.validate();
```

Or validate all bodies in a class:

```java
validateAllBodies(targetClass, otherClass);
```

Sources: [src/systemTest/java/soot/testing/framework/AbstractTestingFramework.java:81-87](), [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:70]()

### 6.3 Consistent Test Structure

Follow a consistent structure in your tests:

1. Override setup methods if needed (`setupSoot`, `runSoot`, etc.)
2. Prepare the target method
3. Perform the analysis or transformation being tested
4. Make assertions about the results

Sources: [src/systemTest/java/soot/jimple/PolymorphicDispatchTest.java:61-85]()

## 7. Conclusion

Soot's testing framework provides a robust foundation for testing various aspects of the framework. By extending `AbstractTestingFramework`, developers can easily create tests that analyze Java, Jimple, or Dex code, and validate the results of analyses and transformations.

The framework integrates with JUnit and PowerMock, and supports both unit and system testing. It provides methods to set up the Soot environment, prepare analysis targets, and validate analysis results.

For more information on Soot's analysis capabilities, see the [Analysis Frameworks](#4) section of the wiki.