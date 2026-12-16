<!-- source: DeepWiki mcp.deepwiki.com · repo soot-oss/soot · page 3 Core Systems · fetched 2026-11-16 -->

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

