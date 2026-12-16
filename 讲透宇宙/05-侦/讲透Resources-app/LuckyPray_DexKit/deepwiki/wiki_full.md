# Page: DexKit Overview

# DexKit Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)

</details>



This document provides a high-level introduction to DexKit, explaining its purpose, architecture, and core capabilities. For detailed usage instructions, see [Getting Started](#5). For comprehensive API documentation, see [Java/Kotlin API](#3) and [Query Reference](#6).

## What is DexKit

DexKit is a high-performance runtime DEX (Dalvik Executable) parsing library designed to find obfuscated classes, methods, and fields in Android applications. It combines a C++ core engine for speed with a Kotlin/Java fluent API for ease of use, enabling developers to locate code elements using multi-condition queries even when names change across app versions.

**Primary use cases:**
- **Xposed module development**: Finding hook targets in obfuscated apps where class/method names change with each release
- **Code analysis and security research**: Locating specific code patterns across large codebases
- **Reverse engineering assistance**: Identifying functionality based on string usage, call graphs, or bytecode patterns

**Sources:** [README.md:1-14](), [README_zh.md:1-13]()

## Architecture Overview

DexKit employs a three-layer architecture that separates user-facing APIs from high-performance native code:

```mermaid
graph TB
    subgraph "Layer 1: Java/Kotlin API"
        Bridge["DexKitBridge<br/>(Entry Point)"]
        QueryBuilders["Query Builders<br/>FindClass, FindMethod, FindField<br/>BatchFindClassUsingStrings, etc."]
        Matchers["Matcher DSL<br/>ClassMatcher, MethodMatcher<br/>FieldMatcher, AnnotationMatcher"]
        Results["Result Types<br/>ClassData, MethodData, FieldData<br/>ClassDataList, MethodDataList"]
    end
    
    subgraph "Layer 2: Serialization Boundary"
        FBS["FlatBuffers Schema<br/>schema/*.fbs"]
        JNI["JNI Bridge<br/>native-bridge.cpp"]
    end
    
    subgraph "Layer 3: C++ Native Engine"
        DexKitCpp["DexKit<br/>Query orchestrator<br/>dexkit.cpp"]
        DexItems["DexItem Pool<br/>Per-DEX processor<br/>dex_item.cpp"]
        SlicerLib["slicer<br/>DEX parser library"]
        ThreadPoolLib["ThreadPool<br/>Parallel execution"]
        Caches["Cache System<br/>Base + Optional caches<br/>Lazy initialization"]
    end
    
    subgraph "Input"
        APK["APK/DEX Files"]
        ClassLoader["Android ClassLoader"]
        ByteArrays["ByteArray[]"]
    end
    
    Bridge --> QueryBuilders
    QueryBuilders --> Matchers
    Matchers --> FBS
    FBS --> JNI
    JNI --> DexKitCpp
    DexKitCpp --> DexItems
    DexItems --> SlicerLib
    DexItems --> Caches
    DexItems --> ThreadPoolLib
    
    APK --> Bridge
    ClassLoader --> Bridge
    ByteArrays --> Bridge
    
    DexKitCpp --> FBS
    FBS --> Results
    Results --> Bridge
    
    style Bridge fill:#e1f5ff
    style DexKitCpp fill:#ffe1e1
    style FBS fill:#fff4e1
```

**Layer responsibilities:**

1. **Java/Kotlin API Layer**: Provides the fluent DSL interface via `DexKitBridge`, query builders, and matcher classes. Located in [dexkit/src/main/java/org/luckypray/dexkit/]().

2. **Serialization Boundary**: Uses FlatBuffers for efficient cross-language data transfer with zero-copy deserialization. Defined in [schema/]() directory, generated code used by both Java and C++.

3. **C++ Native Engine**: Handles actual DEX parsing, caching, and query execution. The `DexKit` class orchestrates queries across multiple `DexItem` instances (one per DEX file), leveraging parallel execution via `ThreadPool`.

**Sources:** [README.md:1-60](), [Core/dexkit/include/dexkit.h:1-113](), [Core/dexkit/dexkit.cpp:1-650](), [Core/dexkit/include/dex_item.h:1-299]()

## Key Components

### DexKitBridge

The main entry point for users, providing initialization and lifecycle management. Located at [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.java]() (or .kt), it wraps the native pointer and exposes query methods.

**Initialization methods:**
- `DexKitBridge.create(String apkPath)` - Load from APK/DEX file path
- `DexKitBridge.create(ClassLoader)` - Extract from Android ClassLoader (Android only)
- `DexKitBridge.create(ByteArray[])` - Load from byte arrays

**Critical requirement:** Must call `bridge.close()` when done to prevent memory leaks. Native resources are not automatically freed by garbage collection.

**Sources:** [dexkit/src/main/cpp/native-bridge.cpp:232-278](), [README.md:160-168]()

### DexKit Engine

The C++ orchestrator class that coordinates query execution across multiple DEX files. Key responsibilities:

- Manages a collection of `DexItem` instances (one per logical DEX file)
- Distributes query work across worker threads via `ThreadPool`
- Maintains `class_declare_dex_map` for fast class lookup: maps class descriptors to declaring DEX
- Coordinates lazy cache initialization based on query analysis

**Sources:** [Core/dexkit/include/dexkit.h:41-111](), [Core/dexkit/dexkit.cpp:36-174]()

### DexItem

Per-DEX file processor that performs the actual searching and matching. Each `DexItem` maintains:

**Base cache** (always initialized):
- `strings` - String constant pool
- `type_names` - Type descriptors
- `class_field_ids` - Fields indexed by declaring class
- `class_method_ids` - Methods indexed by declaring class

**Optional caches** (lazily initialized):
- `method_opcode_seq` - Bytecode sequences
- `method_using_string_ids` - String usage per method
- `method_invoking_ids` - Method invocations
- `method_caller_ids` - Caller methods (may include cross-DEX callers)
- `field_get_method_ids` / `field_put_method_ids` - Field read/write methods
- `class_annotations`, `method_annotations`, `field_annotations` - Annotation metadata

**Sources:** [Core/dexkit/include/dex_item.h:48-297](), [Core/dexkit/dex_item.cpp:31-243]()

### Matcher System

Hierarchical query builders that compose to form complex search criteria:

```mermaid
graph TB
    FindClass["FindClass"]
    FindMethod["FindMethod"]
    FindField["FindField"]
    
    ClassMatcher["ClassMatcher"]
    MethodMatcher["MethodMatcher"]
    FieldMatcher["FieldMatcher"]
    
    FieldsMatcher["FieldsMatcher<br/>(collection)"]
    MethodsMatcher["MethodsMatcher<br/>(collection)"]
    AnnotationsMatcher["AnnotationsMatcher<br/>(collection)"]
    ParamsMatcher["ParametersMatcher<br/>(collection)"]
    
    AnnotationMatcher["AnnotationMatcher"]
    StringMatcher["StringMatcher"]
    AccessFlagsMatcher["AccessFlagsMatcher"]
    OpCodesMatcher["OpCodesMatcher"]
    
    FindClass --> ClassMatcher
    FindMethod --> MethodMatcher
    FindField --> FieldMatcher
    
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> AnnotationsMatcher
    
    MethodMatcher --> ClassMatcher
    MethodMatcher --> ParamsMatcher
    MethodMatcher --> MethodsMatcher
    MethodMatcher --> OpCodesMatcher
    
    FieldMatcher --> ClassMatcher
    FieldMatcher --> MethodsMatcher
    
    FieldsMatcher --> FieldMatcher
    MethodsMatcher --> MethodMatcher
    AnnotationsMatcher --> AnnotationMatcher
    
    AnnotationMatcher --> StringMatcher
    MethodMatcher --> StringMatcher
    ClassMatcher --> AccessFlagsMatcher
```

**Matcher composition patterns:**
- **Recursive references**: `ClassMatcher` can reference itself via `superClass` or `interfaces`
- **Cross-type references**: `MethodMatcher` can specify `declaringClass` as `ClassMatcher`
- **Collection constraints**: Matchers like `FieldsMatcher` wrap multiple `FieldMatcher` instances with count constraints
- **String pattern matching**: `StringMatcher` supports `Equal`, `Contains`, `StartWith`, `EndWith`, `SimilarRegex`

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/](), [Core/dexkit/dex_item_matcher.cpp:1-1000]()

## Key Capabilities

### Multi-Condition Search

Find classes, methods, or fields using combinations of:
- Name patterns (exact, prefix, suffix, contains, regex)
- Access modifiers (public, private, static, final, etc.)
- Type information (return types, parameter types, field types)
- Annotations (type, retention policy, element values)
- String usage within methods
- Numeric constants (byte, short, int, long, float, double)
- Method invocations and caller relationships
- Field read/write patterns
- Bytecode opcode sequences

**Example query structure:**
```
FindMethod {
  matcher: MethodMatcher {
    name: "onCreate"
    modifiers: PROTECTED
    paramTypes: ["android.os.Bundle"]
    usingStrings: ["onCreate", "MyActivity"]
    invokeMethods: MethodsMatcher {
      add: MethodMatcher { name: "setContentView" }
    }
  }
}
```

**Sources:** [README.md:170-256](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt]()

### Batch String-Based Search

Optimized batch operations for finding multiple classes or methods based on string usage, using Aho-Corasick algorithm for efficient multi-pattern matching:

- `BatchFindClassUsingStrings` - Find classes using strings
- `BatchFindMethodUsingStrings` - Find methods using strings

**Performance advantage:** Adding more query groups does not cause linear time increase. A single scan identifies all matching strings for all groups simultaneously.

**Sources:** [README.md:31-36](), [Core/dexkit/dexkit.cpp:443-510](), [third_party/aho_corasick/]()

### Query Analysis and Cache Optimization

Before execution, DexKit analyzes queries to determine required caches via the `Analyze` function:

```mermaid
graph LR
    Query["Query<br/>(FlatBuffer)"]
    Analyzer["Analyze Function<br/>analyze.cpp"]
    CacheFlags["Cache Flags<br/>kUsingString<br/>kMethodInvoking<br/>kCallerMethod<br/>kOpSequence<br/>etc."]
    InitCache["InitCache<br/>Lazy initialization"]
    Execute["Execute Query"]
    
    Query --> Analyzer
    Analyzer --> CacheFlags
    CacheFlags --> InitCache
    InitCache --> Execute
```

**Cache flag types** (defined in [Core/dexkit/include/constant.h]()):
- `kUsingString` - Method string usage
- `kMethodInvoking` - Method invocations
- `kCallerMethod` - Caller methods (requires cross-DEX resolution)
- `kOpSequence` - Bytecode opcode sequences
- `kRwFieldMethod` - Field read/write methods
- `kClassAnnotation`, `kMethodAnnotation`, `kFieldAnnotation`, `kParamAnnotation`

Only caches required by the query are initialized, avoiding unnecessary computation.

**Sources:** [Core/dexkit/analyze.cpp](), [Core/dexkit/dex_item.cpp:245-462]()

## Multi-DEX Support

Modern Android apps often contain multiple DEX files (`classes.dex`, `classes2.dex`, etc.). DexKit handles this transparently:

### Class Declaration Tracking

The `DexKit` engine maintains `class_declare_dex_map` mapping class descriptors to their declaring DEX file:

```mermaid
graph TB
    subgraph "APK Structure"
        Classes1["classes.dex"]
        Classes2["classes2.dex"]
        Classes3["classes3.dex"]
    end
    
    subgraph "DexKit Engine"
        DeclareMap["class_declare_dex_map<br/>Map: class_name → (dex_id, type_idx)"]
    end
    
    subgraph "DexItem Pool"
        Item1["DexItem 0"]
        Item2["DexItem 1"]
        Item3["DexItem 2"]
    end
    
    Classes1 --> Item1
    Classes2 --> Item2
    Classes3 --> Item3
    
    Item1 --> DeclareMap
    Item2 --> DeclareMap
    Item3 --> DeclareMap
    
    style DeclareMap fill:#fff4e1
```

**Fast class lookup:** When a query specifies an exact class name, DexKit uses `class_declare_dex_map` to immediately locate the declaring DEX, avoiding a full scan.

**Sources:** [Core/dexkit/dexkit.cpp:227-238](), [Core/dexkit/dex_item.cpp:236-242]()

### Cross-DEX Reference Resolution

Methods in one DEX often call methods or access fields declared in another DEX. DexKit aggregates these relationships via `PutCrossRef`:

**Process:**
1. Each `DexItem` initially collects references within its own DEX
2. For classes not declared in current DEX, lookup declaring DEX via `class_declare_dex_map`
3. Aggregate caller/usage information back to declaring DEX using `method_cross_info` and `field_cross_info`

**Example:** If `classes.dex` contains a method that calls a method declared in `classes2.dex`, the caller information is recorded in both DEX items, with cross-references tracked via `(dex_id, method_idx)` pairs.

**Sources:** [Core/dexkit/dex_item.cpp:464-539](), [Core/dexkit/include/dex_item.h:286-296]()

## Query Execution Pipeline

```mermaid
sequenceDiagram
    participant User
    participant Bridge as DexKitBridge
    participant Matcher as Matcher DSL
    participant FlatBuffers
    participant JNI as native-bridge
    participant DexKit as DexKit Engine
    participant Analysis as Query Analysis
    participant DexItems as DexItem Pool
    participant ThreadPool
    
    User->>Bridge: findMethod { ... }
    Bridge->>Matcher: Build query
    Matcher->>Matcher: Configure criteria
    Matcher->>FlatBuffers: Serialize to bytes
    Bridge->>JNI: nativeFindMethod(bytes)
    JNI->>DexKit: Execute query
    
    DexKit->>Analysis: Analyze query
    Analysis-->>DexKit: Required cache flags
    
    DexKit->>DexItems: InitCache(flags)
    
    DexKit->>ThreadPool: Enqueue parallel tasks
    loop For each DexItem
        ThreadPool->>DexItems: FindMethod(start, end)
        DexItems->>DexItems: Apply filters
        DexItems->>DexItems: Match criteria
        DexItems-->>ThreadPool: Results
    end
    ThreadPool-->>DexKit: Aggregated results
    
    DexKit->>FlatBuffers: Serialize results
    FlatBuffers-->>JNI: Binary result
    JNI-->>Bridge: ByteArray
    Bridge->>Bridge: Deserialize
    Bridge-->>User: MethodDataList
```

**Key stages:**
1. **Query building**: User constructs query via fluent DSL
2. **Serialization**: Query serialized to FlatBuffers binary format
3. **Analysis**: Determine required caches
4. **Cache initialization**: Lazy initialization across all DexItems
5. **Parallel execution**: ThreadPool distributes work slices
6. **Aggregation**: Results collected and deduplicated
7. **Deserialization**: Convert back to Java/Kotlin objects

**Sources:** [Core/dexkit/dexkit.cpp:209-358](), [Core/dexkit/dex_item.cpp:245-462](), [dexkit/src/main/cpp/native-bridge.cpp:343-440]()

## Memory and Lifecycle Management

**Critical requirement:** DexKit allocates substantial native memory that is **not** managed by the JVM garbage collector. Failure to release resources causes memory leaks.

### Proper Lifecycle Management

**Using try-with-resources (Java):**
```java
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // Use bridge for queries
    ClassData result = bridge.findClass(...);
}
// bridge.close() called automatically
```

**Using use function (Kotlin):**
```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Use bridge for queries
    val result = bridge.findClass { ... }
}
// bridge.close() called automatically
```

**Manual cleanup:**
```java
DexKitBridge bridge = DexKitBridge.create(apkPath);
try {
    // Use bridge
} finally {
    bridge.close();
}
```

### What Gets Released

Calling `close()` frees:
- All native C++ `DexItem` objects
- DEX file memory maps
- All cached metadata (strings, opcodes, annotations, etc.)
- ThreadPool worker threads

### Initialization Cost

Creating a `DexKitBridge` instance is expensive as it:
1. Parses all DEX files in the APK
2. Initializes base caches for each DEX
3. Builds class declaration map

**Recommendation:** Create once, reuse for multiple queries, then close.

**Sources:** [README.md:160-168](), [README_zh.md:155-162](), [dexkit/src/main/cpp/native-bridge.cpp:316-324]()

## Performance Characteristics

- **Multi-threaded execution**: Queries automatically parallelized across available CPU cores
- **Zero-copy deserialization**: FlatBuffers used for efficient data transfer
- **Lazy cache initialization**: Only required metadata computed based on query analysis
- **Optimized string matching**: Aho-Corasick trie for batch string searches
- **Memory mapped DEX files**: Efficient file access without full load into memory

**Tunable parameters:**
- Thread count: `bridge.setThreadNum(n)` (defaults to CPU core count)
- Full cache preloading: `bridge.initFullCache()` for multiple complex queries

**Sources:** [Core/dexkit/dexkit.cpp:45-47](), [Core/dexkit/dexkit.cpp:49-52](), [third_party/aho_corasick/](), [third_party/ThreadPool/]()

---

**Next steps:**
- [System Architecture](#1.1) - Detailed architecture breakdown
- [Getting Started](#5) - Integration and basic usage
- [Query Reference](#6) - Comprehensive matcher documentation

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)
- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



## Purpose and Scope

This document describes the overall architecture of DexKit, a high-performance DEX file parsing and query library. It explains the three-layer system design, cross-language communication mechanisms, and data flow patterns. 

For specific implementation details of the native core components, see [Native Core Engine](#2). For details about the Java/Kotlin API usage, see [Java/Kotlin API](#3). For build system configuration, see [Build System](#4).

---

## Architectural Overview

DexKit employs a **three-layer architecture** that separates user-facing concerns from high-performance native processing:

| Layer | Language | Primary Components | Responsibility |
|-------|----------|-------------------|----------------|
| **API Layer** | Kotlin/Java | `DexKitBridge`, query builders, result types | Fluent DSL for constructing queries and accessing results |
| **Serialization Layer** | FlatBuffers Schema | `.fbs` definitions, generated code | Efficient zero-copy cross-language data transfer |
| **Core Engine** | C++20 | `DexKit`, `DexItem`, matchers, caches | DEX parsing, parallel query execution, metadata extraction |

This architecture enables type-safe, high-performance queries while maintaining a developer-friendly API surface.

**Sources**: [Core/dexkit/dexkit.cpp:1-113](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:1-50](), [dexkit/src/main/cpp/native-bridge.cpp:1-80]()

---

## Layer 1: Kotlin/Java API Layer

### DexKitBridge Entry Point

The `DexKitBridge` class serves as the primary entry point for all DEX queries. It manages the lifecycle of native resources and provides a fluent DSL for query construction.

```mermaid
graph TB
    subgraph "DexKitBridge Lifecycle"
        Create["DexKitBridge.create(path)<br/>or create(ClassLoader)"]
        Init["nativeInitDexKit()<br/>Returns token (Long)"]
        Query["Query Methods:<br/>- findClass()<br/>- findMethod()<br/>- findField()<br/>- batchFindClassUsingStrings()<br/>- batchFindMethodUsingStrings()"]
        Results["Result Types:<br/>- ClassDataList<br/>- MethodDataList<br/>- FieldDataList"]
        Close["close() or use-block<br/>nativeRelease(token)"]
        
        Create --> Init
        Init --> Query
        Query --> Results
        Results --> Close
    end
    
    style Create fill:#e1f5ff
    style Close fill:#ffe1e1
```

The `token` field ([dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:52-60]()) is a `Long` that holds a pointer to the native `DexKit` instance. All operations validate that `token != 0L` before delegating to native methods.

**Key initialization paths:**
- **APK Path**: `nativeInitDexKit(apkPath)` - Parses all `classes*.dex` files from a ZIP archive
- **ClassLoader**: `nativeInitDexKitByClassLoader(classLoader, useMemoryDexFile)` - Extracts DEX from Android runtime (Android only)
- **ByteArray**: `nativeInitDexKitByBytesArray(dexBytesArray)` - Direct DEX bytes

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:50-127](), [dexkit/src/main/cpp/native-bridge.cpp:232-278]()

### Query Builder Pattern

Query builders use Kotlin DSL syntax to construct complex multi-criteria searches:

```mermaid
graph LR
    FindMethod["FindMethod"]
    MethodMatcher["MethodMatcher"]
    ClassMatcher["ClassMatcher"]
    ParamsMatcher["ParametersMatcher"]
    StringMatcher["StringMatcher"]
    
    FindMethod --> MethodMatcher
    MethodMatcher --> ClassMatcher
    MethodMatcher --> ParamsMatcher
    MethodMatcher --> StringMatcher
    
    ClassMatcher -.->|recursive| ClassMatcher
```

Builders serialize to FlatBuffers via `innerBuild(fbb)` methods, enabling type-safe parameter passing to the native layer without reflection overhead.

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:309-350]()

### Result Data Types

Result types (`ClassData`, `MethodData`, `FieldData`) are immutable data holders that lazily load related metadata:

| Property | Type | Loading Strategy | Example |
|----------|------|------------------|---------|
| `descriptor` | String | Eager (constructor) | `Lcom/example/MyClass;->method()V` |
| `modifiers` | Int | Eager (constructor) | `0x0001` (public) |
| `declaredClass` | ClassData? | Lazy (JNI call) | Resolved on first access |
| `annotations` | List<AnnotationData> | Lazy (JNI call) | Retrieved via `getMethodAnnotations()` |
| `callers` | MethodDataList | Lazy (JNI call) | Methods that invoke this method |

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-73](), [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-73](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-54]()

---

## Layer 2: Serialization Boundary

### FlatBuffers Schema

All query parameters and results are serialized using **FlatBuffers**, enabling efficient cross-language communication without parsing overhead. Schema files define the binary format:

```mermaid
graph TB
    subgraph "Schema Definitions (.fbs)"
        Queries["schema/querys.fbs<br/>- FindClass<br/>- FindMethod<br/>- FindField<br/>- BatchFindClassUsingStrings"]
        Results["schema/results.fbs<br/>- ClassMeta<br/>- MethodMeta<br/>- FieldMeta<br/>- AnnotationMeta"]
    end
    
    subgraph "Generated Code"
        JavaGen["Java/Kotlin Classes<br/>(InnerClassMeta, etc.)"]
        CppGen["C++ Headers<br/>(schema::FindClass, etc.)"]
    end
    
    Queries --> JavaGen
    Queries --> CppGen
    Results --> JavaGen
    Results --> CppGen
```

### Serialization Flow

Query execution follows this pattern:

1. **Kotlin DSL → FlatBufferBuilder**: Query builder calls `innerBuild(fbb)` to serialize parameters
2. **ByteArray Transfer**: `fbb.sizedByteArray()` passed via JNI to C++
3. **Native Deserialization**: `flatbuffers::GetRoot<schema::FindMethod>(bytes)` for zero-copy access
4. **Result Serialization**: C++ builds result buffer, returns `ByteArray`
5. **Kotlin Deserialization**: `InnerMethodMetaArrayHolder.getRootAsMethodMetaArrayHolder(ByteBuffer.wrap(res))`

**Key benefit**: No object allocation during serialization/deserialization; pointers directly access binary data.

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:356-423](), [dexkit/src/main/cpp/native-bridge.cpp:404-455]()

---

## Layer 3: Native Core Engine

### DexKit Orchestrator

The `DexKit` class ([Core/dexkit/include/dexkit.h:41-111]()) orchestrates all query operations across multiple DEX files:

```mermaid
graph TB
    DexKit["DexKit<br/>(Orchestrator)"]
    DexItem1["DexItem 0<br/>(classes.dex)"]
    DexItem2["DexItem 1<br/>(classes2.dex)"]
    DexItemN["DexItem N<br/>(classesN.dex)"]
    
    ThreadPool["ThreadPool<br/>(Parallel Execution)"]
    ClassMap["class_declare_dex_map<br/>Map<class_name, (dex_id, type_idx)>"]
    
    DexKit --> DexItem1
    DexKit --> DexItem2
    DexKit --> DexItemN
    DexKit --> ThreadPool
    DexKit --> ClassMap
    
    ThreadPool -.-> DexItem1
    ThreadPool -.-> DexItem2
    ThreadPool -.-> DexItemN
```

**Core responsibilities:**
- **DEX Management**: Stores `std::vector<std::unique_ptr<DexItem>> dex_items` ([Core/dexkit/include/dexkit.h:93]())
- **Cross-DEX Lookup**: Maintains `class_declare_dex_map` to locate which DEX file declares each class ([Core/dexkit/include/dexkit.h:94]())
- **Cache Coordination**: Calls `InitDexCache(flags)` to lazily initialize metadata across all DexItems ([Core/dexkit/dexkit.cpp:96-97]())
- **Result Aggregation**: Collects results from parallel searches and deduplicates by descriptor ([Core/dexkit/dexkit.cpp:346-357]())

**Sources**: [Core/dexkit/dexkit.cpp:36-203](), [Core/dexkit/include/dexkit.h:41-111]()

### DexItem Per-DEX Processor

Each `DexItem` encapsulates a single DEX file and provides query operations over its contents:

```mermaid
graph TB
    subgraph "DexItem Internal Structure"
        Reader["dex::Reader<br/>(slicer library)"]
        BaseCache["Base Cache (Always Loaded):<br/>- strings (string pool)<br/>- type_names (class descriptors)<br/>- class_method_ids (method lists per class)<br/>- class_field_ids (field lists per class)<br/>- method_access_flags<br/>- field_access_flags"]
        OptCache["Optional Caches (Lazy Init):<br/>- method_opcode_seq (bytecode)<br/>- method_using_string_ids<br/>- method_invoking_ids (call graph)<br/>- method_caller_ids (reverse call graph)<br/>- field_get_method_ids (readers)<br/>- field_put_method_ids (writers)<br/>- class/method/field annotations"]
        
        Reader --> BaseCache
        BaseCache -.->|InitCache| OptCache
    end
```

**Initialization**: The constructor calls `InitBaseCache()` ([Core/dexkit/dex_item.cpp:31-243]()) which:
1. Reads the string pool into `std::vector<std::string_view> strings`
2. Builds `type_names` from type IDs
3. Iterates class definitions to populate `class_method_ids` and `class_field_ids`
4. Registers declared classes in `DexKit::class_declare_dex_map`

**Lazy Cache Initialization**: `InitCache(uint32_t flags)` ([Core/dexkit/dex_item.cpp:249-462]()) checks `dex_flag` to determine which caches are already initialized. Flags include:
- `kOpSequence`: Extract bytecode opcodes
- `kUsingString`: Map methods to string constants they reference
- `kMethodInvoking`: Build forward call graph
- `kCallerMethod`: Build reverse call graph (requires cross-DEX resolution)
- `kRwFieldMethod`: Track field read/write methods

**Sources**: [Core/dexkit/dex_item.cpp:31-462](), [Core/dexkit/include/dex_item.h:48-298]()

---

## Cross-Language Data Flow

### Query Execution Pipeline

The following diagram traces a `findMethod` call from Kotlin through to C++ and back:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Bridge as "DexKitBridge"
    participant FBB as "FlatBufferBuilder"
    participant JNI as "native-bridge.cpp"
    participant Engine as "DexKit"
    participant Items as "DexItem[N]"
    participant Pool as "ThreadPool"
    
    App->>Bridge: findMethod { matcher { ... } }
    Bridge->>FBB: MethodMatcher.innerBuild(fbb)
    FBB->>FBB: Serialize to byte[]
    Bridge->>JNI: nativeFindMethod(token, bytes)
    
    JNI->>Engine: FindMethod(schema::FindMethod*)
    Engine->>Engine: Analyze(matcher) → need_flags
    Engine->>Items: InitCache(need_flags)
    
    Engine->>Pool: Enqueue parallel tasks
    loop For each DexItem
        Pool->>Items: FindMethod(start, end)
        Items->>Items: Filter by package
        Items->>Items: Match criteria
        Items-->>Pool: vector<MethodBean>
    end
    Pool-->>Engine: Aggregated results
    
    Engine->>FBB: Serialize MethodMeta[]
    FBB-->>JNI: byte[]
    JNI-->>Bridge: ByteArray
    Bridge->>Bridge: Deserialize to MethodDataList
    Bridge-->>App: MethodDataList
```

**Performance optimizations:**
- **Parallel Search**: DexKit splits each DexItem's type range into `BATCH_SIZE` chunks (5000 types) and processes them concurrently ([Core/dexkit/dexkit.cpp:325-340]())
- **Early Exit**: If `findFirst = true`, the ThreadPool skips unexecuted tasks after first result ([Core/dexkit/dexkit.cpp:336-340]())
- **Fast Path**: If query specifies exact class name, DexKit uses `class_declare_dex_map` to search only the declaring DEX ([Core/dexkit/dexkit.cpp:301-315]())

**Sources**: [Core/dexkit/dexkit.cpp:277-358](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:410-423](), [dexkit/src/main/cpp/native-bridge.cpp:404-420]()

---

## Multi-DEX Architecture

### Cross-DEX Reference Resolution

Modern Android apps split bytecode across multiple DEX files (e.g., `classes.dex`, `classes2.dex`). Methods in one DEX can reference classes/methods/fields declared in another DEX.

**Problem**: A method in `classes2.dex` might call a method declared in `classes.dex`. When building caller graphs, we must aggregate callers from all DEX files.

**Solution**: The `PutCrossRef` mechanism ([Core/dexkit/dex_item.cpp:469-539]()):

```mermaid
graph TB
    subgraph "DEX 1 (classes.dex)"
        C1["Class A<br/>(Declared Here)"]
        M1["Method A.foo()"]
    end
    
    subgraph "DEX 2 (classes2.dex)"
        C2["Class A Reference<br/>(type_def_flag=false)"]
        M2["Method B.bar()<br/>Calls A.foo()"]
    end
    
    DeclareMap["class_declare_dex_map<br/>'LA;' → (dex_id=0, type_idx=5)"]
    CrossInfo["method_cross_info[idx]<br/>→ (origin_dex=0, origin_method=3)"]
    
    M2 -->|"Invokes A.foo()"| M1
    C2 -.->|"Lookup origin"| DeclareMap
    DeclareMap -.->|"Points to"| C1
    M2 -.->|"Stores mapping"| CrossInfo
    CrossInfo -.->|"Links to"| M1
    
    M2 -->|"PutCrossRef aggregates callers"| M1
```

**Algorithm** ([Core/dexkit/dex_item.cpp:469-539]()):
1. For each non-declared class in current DEX (where `type_def_flag[idx] == false`)
2. Look up declaring DEX via `dexkit->GetClassDeclaredPair(type_name)`
3. Match methods/fields by descriptor between current and origin DEX
4. Store mapping in `method_cross_info` / `field_cross_info`
5. Append current DEX's caller/usage lists to origin DEX's lists

**Thread Safety**: Uses per-type-index mutexes (`type_def_mutexes`) to prevent race conditions when multiple threads write to the same origin class ([Core/dexkit/dex_item.cpp:487-488]())

**Sources**: [Core/dexkit/dex_item.cpp:469-543](), [Core/dexkit/include/dex_item.h:286-297]()

### Class Declaration Map

The `class_declare_dex_map` is populated during `InitBaseCache()`:

```cpp
// Core/dexkit/dex_item.cpp:236-242
static std::mutex put_declare_class_mutex;
std::lock_guard<std::mutex> lock(put_declare_class_mutex);
for (auto &class_def: reader.ClassDefs()) {
    dexkit->PutDeclaredClass(type_names[class_def.class_idx], dex_id, class_def.class_idx);
}
```

This map enables:
- **Fast Lookup**: O(1) resolution of class declarations during cross-DEX linking
- **Query Optimization**: Direct targeting of specific DEX files when class name is known exactly ([Core/dexkit/dexkit.cpp:228-238]())

**Sources**: [Core/dexkit/dex_item.cpp:236-242](), [Core/dexkit/include/dexkit.h:83-85]()

---

## Memory Management

### Lifecycle Patterns

```mermaid
stateDiagram-v2
    [*] --> Uninitialized
    Uninitialized --> Native_Allocated: nativeInitDexKit()
    
    state Native_Allocated {
        [*] --> Idle
        Idle --> Querying: findClass/findMethod/findField
        Querying --> Idle: return results
        
        note right of Querying
            Native memory grows with cache initialization
        end note
    }
    
    Native_Allocated --> Released: close() or finalize()
    Released --> [*]
    
    state "⚠️ Memory Leak" as Leak
    Native_Allocated --> Leak: Missing close()
    Leak --> Leak: Native heap not freed
```

**Critical**: `DexKitBridge` implements `Closeable` ([dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:50]()). **Always** use try-with-resources or Kotlin's `use` block:

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Query operations
} // Automatically calls nativeRelease(token)
```

Failure to call `close()` leaks:
- Memory-mapped DEX files
- Parsed metadata caches (can be 100+ MB for large apps)
- Thread pool resources

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:86-96](), [dexkit/src/main/cpp/native-bridge.cpp:317-324]()

### Native Resource Allocation

Memory allocation breakdown:
- **DEX Images**: `std::shared_ptr<MemMap>` wrapping mmap'd or heap-allocated DEX data ([Core/dexkit/include/dexkit.h:92]())
- **Base Caches**: Always allocated during construction (~10-50 MB per DEX)
- **Optional Caches**: Lazily allocated based on query needs (~50-200 MB additional per DEX)

**Sources**: [Core/dexkit/include/dexkit.h:92-94](), [Core/dexkit/dex_item.cpp:31-243]()

---

# Page: Key Components

# Key Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



## Purpose and Scope

This page provides an overview of the primary architectural components that comprise DexKit. It describes the responsibilities of each major subsystem and how they interact to enable high-performance DEX file parsing and querying. For detailed information about the native implementation internals, see [Native Core Engine](#2). For user-facing API documentation, see [Java/Kotlin API](#3).

---

## Component Architecture

The following diagram illustrates the key components and their relationships in the DexKit system:

```mermaid
graph TB
    subgraph "Java/Kotlin Layer"
        Bridge["DexKitBridge<br/>(org.luckypray.dexkit)"]
        FindClass["FindClass"]
        FindMethod["FindMethod"]
        FindField["FindField"]
        BatchClass["BatchFindClassUsingStrings"]
        BatchMethod["BatchFindMethodUsingStrings"]
        
        CM["ClassMatcher"]
        MM["MethodMatcher"]
        FM["FieldMatcher"]
        
        ClassData["ClassData"]
        MethodData["MethodData"]
        FieldData["FieldData"]
    end
    
    subgraph "JNI Boundary"
        NativeBridge["native-bridge.cpp<br/>JNI Functions"]
        FBSer["FlatBuffers<br/>Serialization/Deserialization"]
    end
    
    subgraph "C++ Core"
        DexKit["DexKit<br/>(dexkit.h/cpp)"]
        DexItem["DexItem<br/>(dex_item.h/cpp)"]
        Beans["Bean Structures<br/>ClassBean, MethodBean, FieldBean"]
        Reader["dex::Reader<br/>(slicer library)"]
    end
    
    Bridge --> FindClass
    Bridge --> FindMethod
    Bridge --> FindField
    Bridge --> BatchClass
    Bridge --> BatchMethod
    
    FindClass --> CM
    FindMethod --> MM
    FindField --> FM
    
    FindClass --> NativeBridge
    FindMethod --> NativeBridge
    FindField --> NativeBridge
    
    NativeBridge --> FBSer
    FBSer --> DexKit
    
    DexKit --> DexItem
    DexItem --> Reader
    DexItem --> Beans
    
    Beans --> FBSer
    FBSer --> ClassData
    FBSer --> MethodData
    FBSer --> FieldData
    
    ClassData --> Bridge
    MethodData --> Bridge
    FieldData --> Bridge
```

**Sources**: [Core/dexkit/include/dexkit.h:41-113](), [Core/dexkit/include/dex_item.h:48-297](), [dexkit/src/main/cpp/native-bridge.cpp:1-550]()

---

## DexKitBridge

`DexKitBridge` is the primary user-facing entry point in the Java/Kotlin layer. It manages the lifecycle of the native DexKit instance and provides methods for executing queries.

### Initialization Methods

| Method | Description |
|--------|-------------|
| `create(String apkPath)` | Initialize from APK/DEX file path |
| `create(ClassLoader classLoader)` | Initialize from Android ClassLoader (Android only) |
| `create(ByteArray... dexBytes)` | Initialize from raw DEX byte arrays |

### Query Execution Methods

| Method | Return Type | Description |
|--------|-------------|-------------|
| `findClass(FindClass)` | `ClassDataList` | Search for classes matching criteria |
| `findMethod(FindMethod)` | `MethodDataList` | Search for methods matching criteria |
| `findField(FindField)` | `FieldDataList` | Search for fields matching criteria |
| `batchFindClassUsingStrings(BatchFindClassUsingStrings)` | `Map<String, ClassDataList>` | Batch search classes by string usage |
| `batchFindMethodUsingStrings(BatchFindMethodUsingStrings)` | `Map<String, MethodDataList>` | Batch search methods by string usage |

### Memory Management

The bridge implements `Closeable` and must be explicitly closed to free native resources:

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Perform queries
}
```

**Sources**: [dexkit/src/main/cpp/native-bridge.cpp:232-324](), [Core/dexkit/include/dexkit.h:44-82]()

---

## DexKit Engine

The `DexKit` class (C++) is the core orchestrator that manages multiple `DexItem` instances and coordinates query execution across all loaded DEX files.

### Responsibilities

```mermaid
graph LR
    DexKit["DexKit Engine"]
    
    DexKit --> Load["Load & Parse<br/>DEX Files"]
    DexKit --> Cache["Initialize<br/>Caches"]
    DexKit --> Dispatch["Dispatch Queries<br/>to DexItems"]
    DexKit --> Aggregate["Aggregate<br/>Results"]
    DexKit --> CrossRef["Resolve Cross-DEX<br/>References"]
```

### Key Data Structures

| Member | Type | Purpose |
|--------|------|---------|
| `dex_items` | `vector<unique_ptr<DexItem>>` | One DexItem per logical DEX file |
| `class_declare_dex_map` | `flat_hash_map<string_view, pair<uint16_t, uint32_t>>` | Maps class name to declaring DEX ID and type index |
| `images` | `vector<shared_ptr<MemMap>>` | Memory-mapped DEX file data |
| `_thread_num` | `atomic<uint32_t>` | Thread pool size for parallel processing |

### Query Processing Flow

1. Parse query from FlatBuffers
2. Analyze query to determine required cache flags
3. Initialize caches across all DexItems (if needed)
4. Dispatch parallel search tasks to DexItems via ThreadPool
5. Aggregate results from all DexItems
6. Serialize results back to FlatBuffers

**Sources**: [Core/dexkit/include/dexkit.h:41-113](), [Core/dexkit/dexkit.cpp:36-586]()

---

## DexItem

Each `DexItem` instance processes a single logical DEX file and maintains metadata caches for efficient querying.

### Architecture Diagram

```mermaid
graph TB
    subgraph "DexItem Instance"
        Reader["dex::Reader<br/>(slicer)"]
        BaseCache["Base Cache<br/>Always Initialized"]
        OptCache["Optional Caches<br/>Lazy Initialization"]
        
        subgraph "Base Cache Contents"
            Strings["strings"]
            TypeNames["type_names"]
            ClassMethods["class_method_ids"]
            ClassFields["class_field_ids"]
            AccessFlags["access_flags"]
        end
        
        subgraph "Optional Cache Contents"
            OpSeq["method_opcode_seq"]
            UsingStr["method_using_string_ids"]
            Invoking["method_invoking_ids"]
            Callers["method_caller_ids"]
            UsingFields["method_using_field_ids"]
            FieldRW["field_get/put_method_ids"]
            Annotations["class/method/field_annotations"]
        end
    end
    
    Reader --> BaseCache
    BaseCache --> OptCache
```

### Cache Initialization Strategy

DexItem uses a two-tier lazy cache system controlled by flags:

| Flag | Cache | Initialized When |
|------|-------|------------------|
| `kOpSequence` | `method_opcode_seq` | Query uses opcode matching |
| `kUsingString` | `method_using_string_ids` | Query uses string matching |
| `kMethodInvoking` | `method_invoking_ids` | Query uses invoke matching |
| `kCallerMethod` | `method_caller_ids` | Query uses caller matching |
| `kMethodUsingField` | `method_using_field_ids` | Query uses field usage matching |
| `kRwFieldMethod` | `field_get/put_method_ids` | Query uses field read/write matching |
| `kClassAnnotation` | `class_annotations` | Query uses class annotation matching |
| `kMethodAnnotation` | `method_annotations` | Query uses method annotation matching |
| `kFieldAnnotation` | `field_annotations` | Query uses field annotation matching |

### Cross-DEX Reference Resolution

When a DexItem encounters a reference to a class declared in another DEX file, it uses `method_cross_info` and `field_cross_info` to track these relationships. The `PutCrossRef` mechanism aggregates caller and usage information back to the declaring DexItem.

**Sources**: [Core/dexkit/include/dex_item.h:48-297](), [Core/dexkit/dex_item.cpp:31-539]()

---

## Matcher System

The matcher system provides a fluent DSL for constructing queries. Matchers are hierarchical and composable.

### Matcher Class Hierarchy

```mermaid
graph TB
    subgraph "Primary Matchers"
        ClassMatcher["ClassMatcher<br/>(ClassMatcher.kt)"]
        MethodMatcher["MethodMatcher<br/>(MethodMatcher.kt)"]
        FieldMatcher["FieldMatcher<br/>(FieldMatcher.kt)"]
    end
    
    subgraph "Collection Matchers"
        FieldsMatcher["FieldsMatcher"]
        MethodsMatcher["MethodsMatcher"]
        InterfacesMatcher["InterfacesMatcher"]
        ParametersMatcher["ParametersMatcher"]
        AnnotationsMatcher["AnnotationsMatcher"]
    end
    
    subgraph "Element Matchers"
        ParameterMatcher["ParameterMatcher"]
        AnnotationMatcher["AnnotationMatcher"]
        UsingFieldMatcher["UsingFieldMatcher"]
        StringMatcher["StringMatcher"]
        AccessFlagsMatcher["AccessFlagsMatcher"]
        OpCodesMatcher["OpCodesMatcher"]
    end
    
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> InterfacesMatcher
    ClassMatcher --> AnnotationsMatcher
    ClassMatcher -.->|recursive| ClassMatcher
    
    MethodMatcher --> ClassMatcher
    MethodMatcher --> ParametersMatcher
    MethodMatcher --> MethodsMatcher
    MethodMatcher --> AnnotationsMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> UsingFieldMatcher
    
    FieldMatcher --> ClassMatcher
    FieldMatcher --> AnnotationsMatcher
    FieldMatcher --> MethodsMatcher
    
    FieldsMatcher --> FieldMatcher
    MethodsMatcher --> MethodMatcher
    InterfacesMatcher --> ClassMatcher
    ParametersMatcher --> ParameterMatcher
    AnnotationsMatcher --> AnnotationMatcher
    
    ParameterMatcher --> ClassMatcher
    ParameterMatcher --> AnnotationsMatcher
```

### Key Matcher Properties

#### ClassMatcher
- `classNameMatcher: StringMatcher` - Match class name
- `modifiersMatcher: AccessFlagsMatcher` - Match access flags
- `superClassMatcher: ClassMatcher` - Match superclass (recursive)
- `interfacesMatcher: InterfacesMatcher` - Match implemented interfaces
- `fieldsMatcher: FieldsMatcher` - Match declared fields
- `methodsMatcher: MethodsMatcher` - Match declared methods
- `usingStringsMatcher: List<StringMatcher>` - Match string usage in class

#### MethodMatcher
- `nameMatcher: StringMatcher` - Match method name
- `modifiersMatcher: AccessFlagsMatcher` - Match access flags
- `classMatcher: ClassMatcher` - Match declaring class
- `returnTypeMatcher: ClassMatcher` - Match return type
- `paramsMatcher: ParametersMatcher` - Match parameters
- `usingStringsMatcher: List<StringMatcher>` - Match string usage in method
- `invokeMethodsMatcher: MethodsMatcher` - Match called methods
- `callerMethodsMatcher: MethodsMatcher` - Match calling methods
- `opCodesMatcher: OpCodesMatcher` - Match bytecode sequence

#### FieldMatcher
- `nameMatcher: StringMatcher` - Match field name
- `modifiersMatcher: AccessFlagsMatcher` - Match access flags
- `classMatcher: ClassMatcher` - Match declaring class
- `typeMatcher: ClassMatcher` - Match field type
- `getMethodsMatcher: MethodsMatcher` - Match getter methods
- `putMethodsMatcher: MethodsMatcher` - Match setter methods

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-57](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-73](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-53]()

---

## Result Types

Query results are returned as strongly-typed data structures with lazy-loaded relationships.

### Result Type Mapping

```mermaid
graph LR
    subgraph "Java/Kotlin Results"
        ClassData["ClassData"]
        MethodData["MethodData"]
        FieldData["FieldData"]
        
        ClassDataList["ClassDataList"]
        MethodDataList["MethodDataList"]
        FieldDataList["FieldDataList"]
    end
    
    subgraph "C++ Beans"
        ClassBean["ClassBean"]
        MethodBean["MethodBean"]
        FieldBean["FieldBean"]
    end
    
    subgraph "FlatBuffers Schema"
        ClassMeta["ClassMeta"]
        MethodMeta["MethodMeta"]
        FieldMeta["FieldMeta"]
    end
    
    ClassBean --> ClassMeta
    MethodBean --> MethodMeta
    FieldBean --> FieldMeta
    
    ClassMeta --> ClassData
    MethodMeta --> MethodData
    FieldMeta --> FieldData
    
    ClassData --> ClassDataList
    MethodData --> MethodDataList
    FieldData --> FieldDataList
```

### ClassData Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Fully qualified class name |
| `descriptor` | `String` | DEX class descriptor |
| `modifiers` | `Int` | Access flags bitmask |
| `superClass` | `ClassData?` | Superclass (lazy-loaded) |
| `interfaces` | `List<ClassData>` | Implemented interfaces (lazy-loaded) |
| `fields` | `List<FieldData>` | Declared fields (lazy-loaded) |
| `methods` | `List<MethodData>` | Declared methods (lazy-loaded) |
| `annotations` | `List<AnnotationData>` | Class annotations (lazy-loaded) |

### MethodData Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Method name |
| `descriptor` | `String` | DEX method descriptor |
| `modifiers` | `Int` | Access flags bitmask |
| `className` | `String` | Declaring class name |
| `declaredClass` | `ClassData` | Declaring class (lazy-loaded) |
| `returnType` | `String` | Return type name |
| `paramTypes` | `List<String>` | Parameter type names |
| `annotations` | `List<AnnotationData>` | Method annotations (lazy-loaded) |
| `callerMethods` | `List<MethodData>` | Methods that call this method (lazy-loaded) |
| `invokeMethods` | `List<MethodData>` | Methods called by this method (lazy-loaded) |
| `usingStrings` | `List<String>` | String constants used (lazy-loaded) |

### FieldData Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Field name |
| `descriptor` | `String` | DEX field descriptor |
| `modifiers` | `Int` | Access flags bitmask |
| `className` | `String` | Declaring class name |
| `declaredClass` | `ClassData` | Declaring class (lazy-loaded) |
| `typeName` | `String` | Field type name |
| `annotations` | `List<AnnotationData>` | Field annotations (lazy-loaded) |
| `getMethods` | `List<MethodData>` | Getter methods (lazy-loaded) |
| `putMethods` | `List<MethodData>` | Setter methods (lazy-loaded) |

**Sources**: [Core/dexkit/include/beans.h:1-150](), [Core/dexkit/dex_item.cpp:546-614]()

---

## Bean Structures (Internal)

Bean structures are internal C++ data types used to transfer data between DexItem and the serialization layer.

### Bean Class Definitions

| Bean | Purpose | Key Fields |
|------|---------|-----------|
| `ClassBean` | Class metadata | `dex_id`, `id`, `dex_descriptor`, `access_flags`, `super_class_id`, `interface_ids`, `field_ids`, `method_ids` |
| `MethodBean` | Method metadata | `dex_id`, `id`, `class_id`, `dex_descriptor`, `access_flags`, `return_type`, `parameter_types` |
| `FieldBean` | Field metadata | `dex_id`, `id`, `class_id`, `dex_descriptor`, `access_flags`, `type_id` |
| `AnnotationBean` | Annotation metadata | `dex_id`, `type_id`, `type_descriptor`, `visibility`, `elements` |
| `UsingFieldBean` | Field usage info | `field`, `is_getting` (boolean flag) |

### Serialization Flow

```mermaid
sequenceDiagram
    participant DexItem
    participant Bean
    participant FBB as FlatBufferBuilder
    participant Schema as FlatBuffers Schema
    participant Result as Java Result Object
    
    DexItem->>DexItem: FindMethod(query)
    DexItem->>Bean: GetMethodBean(method_idx)
    Bean->>Bean: Populate fields
    Bean->>FBB: CreateMethodMeta(builder)
    FBB->>Schema: Serialize to binary
    Schema-->>Result: Deserialize
    Result-->>DexItem: MethodData
```

**Sources**: [Core/dexkit/include/beans.h:1-150](), [Core/dexkit/dex_item.cpp:546-708]()

---

## Summary

The key components of DexKit work together in a layered architecture:

1. **DexKitBridge** - Java/Kotlin entry point with lifecycle management
2. **DexKit Engine** - C++ orchestrator coordinating multiple DexItems
3. **DexItem** - Per-DEX processor with two-tier lazy caching
4. **Matcher System** - Fluent DSL for building complex queries
5. **Result Types** - Strongly-typed results with lazy-loaded relationships
6. **Bean Structures** - Internal serialization format bridging C++ and Java

This architecture enables high-performance DEX parsing by:
- Parallel processing across multiple DEX files
- Lazy initialization of caches based on query requirements
- Efficient cross-DEX reference resolution
- Zero-copy serialization via FlatBuffers

For implementation details of the native core, see [Native Core Engine](#2). For API usage examples, see [Basic Usage Examples](#5.2).

---

# Page: Native Core Engine

# Native Core Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_batch_find.cpp](Core/dexkit/dex_item_batch_find.cpp)
- [Core/dexkit/dex_item_find.cpp](Core/dexkit/dex_item_find.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/common.h](Core/dexkit/include/common.h)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [Core/third_party/thread_helper/ThreadPool.h](Core/third_party/thread_helper/ThreadPool.h)
- [Core/third_party/thread_helper/ThreadVariable.h](Core/third_party/thread_helper/ThreadVariable.h)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)

</details>



The Native Core Engine is the high-performance C++ implementation at the heart of DexKit. It provides DEX file parsing, multi-level caching, parallel search execution, and advanced matcher evaluation. This engine operates independently of the Java/Kotlin API layer and communicates via FlatBuffers serialization.

For information about the Java/Kotlin API that wraps this engine, see [Java/Kotlin API](#3). For details on the FlatBuffers schema system, see [FlatBuffers Schema and Serialization](#2.5).

## Architecture Overview

The Native Core Engine consists of two primary classes: `DexKit` (the orchestrator) and `DexItem` (per-DEX instance). The `DexKit` class manages multiple `DexItem` instances, coordinates parallel search execution, and maintains a global class declaration map for cross-DEX reference resolution.

**Native Core Architecture**

```mermaid
graph TB
    DexKit["dexkit::DexKit"]
    
    subgraph "DexKit Members"
        _mutex["_mutex: std::mutex"]
        _put_class_mutex["_put_class_mutex: std::shared_mutex"]
        dex_cnt["dex_cnt: std::atomic&lt;uint32_t&gt;"]
        _thread_num["_thread_num: uint32_t"]
        images["images: vector&lt;shared_ptr&lt;MemMap&gt;&gt;"]
        dex_items["dex_items: vector&lt;unique_ptr&lt;DexItem&gt;&gt;"]
        class_declare_dex_map["class_declare_dex_map<br/>phmap::flat_hash_map&lt;string_view,<br/>pair&lt;dex_id, type_idx&gt;&gt;"]
    end
    
    DI0["dexkit::DexItem[0]"]
    DI1["dexkit::DexItem[1]"]
    DIN["dexkit::DexItem[N]"]
    
    subgraph "DexItem Members"
        dexkit_ptr["dexkit: DexKit*"]
        _image["_image: shared_ptr&lt;MemMap&gt;"]
        reader["reader: dex::Reader"]
        dex_id["dex_id: uint32_t"]
        dex_flag["dex_flag: uint32_t"]
        dex_cross_flag["dex_cross_flag: uint32_t"]
        strings["strings: vector&lt;string_view&gt;"]
        type_names["type_names: vector&lt;string_view&gt;"]
        type_ids_map["type_ids_map: flat_hash_map"]
        class_method_ids["class_method_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
        class_field_ids["class_field_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
        method_codes["method_codes: vector&lt;const dex::Code*&gt;"]
    end
    
    slicer_reader["dex::Reader<br/>(slicer library)"]
    slicer_header["dex::Header<br/>(slicer library)"]
    
    DexKit --> _mutex
    DexKit --> _put_class_mutex
    DexKit --> dex_cnt
    DexKit --> _thread_num
    DexKit --> images
    DexKit --> dex_items
    DexKit --> class_declare_dex_map
    
    dex_items --> DI0
    dex_items --> DI1
    dex_items --> DIN
    
    DI0 --> dexkit_ptr
    DI0 --> _image
    DI0 --> reader
    DI0 --> dex_id
    DI0 --> dex_flag
    DI0 --> dex_cross_flag
    DI0 --> strings
    DI0 --> type_names
    DI0 --> type_ids_map
    DI0 --> class_method_ids
    DI0 --> class_field_ids
    DI0 --> method_codes
    
    dexkit_ptr -.->DexKit
    images -.memory.-> _image
    reader --> slicer_reader
    slicer_reader --> slicer_header
```

**Sources:** [Core/dexkit/include/dexkit.h:41-112](), [Core/dexkit/include/dex_item.h:48-297](), [Core/dexkit/dexkit.cpp:36-43]()

### Initialization and DEX Loading

The `DexKit` constructor accepts an APK path and optional thread count. During initialization, DEX files are extracted from the APK using the `ZipArchive` utility, memory-mapped via `MemMap`, and each logical DEX file creates a `DexItem` instance. Multi-threaded unzipping improves initialization performance for large APKs.

```mermaid
sequenceDiagram
    participant User
    participant DexKit
    participant ZipArchive
    participant MemMap
    participant DexItem
    participant Reader as dex::Reader
    
    User->>DexKit: new DexKit(apk_path, thread_num)
    DexKit->>DexKit: AddZipPath(apk_path)
    DexKit->>MemMap: MemMap(apk_path)
    DexKit->>ZipArchive: Open(map)
    
    loop For each classes*.dex
        ZipArchive->>ZipArchive: Find("classes{N}.dex")
        ZipArchive->>ThreadPool: Unzip Entry
        ThreadPool->>MemMap: GetUncompressData()
        MemMap-->>DexKit: image
    end
    
    DexKit->>DexKit: ParseLogicalDexOffsets(images)
    
    loop For each logical DEX offset
        DexKit->>ThreadPool: Create DexItem
        ThreadPool->>DexItem: new DexItem(dex_id, image, offset)
        DexItem->>Reader: dex::Reader(data, size)
        DexItem->>DexItem: InitBaseCache()
        DexItem->>DexItem: Parse strings, types, classes
        DexItem->>DexKit: PutDeclaredClass(type_name, dex_id, type_idx)
        DexKit->>class_declare_dex_map: Insert mapping
    end
    
    DexKit-->>User: dexkit instance
```

**Sources:** [Core/dexkit/dexkit.cpp:36-43](), [Core/dexkit/dexkit.cpp:121-173](), [Core/dexkit/dex_item.cpp:31-41](), [Core/dexkit/dex_item.cpp:43-243]()

**Key Functions:**
- `DexKit::AddZipPath()` - Extracts and loads DEX files from APK
- `DexItem::DexItem()` - Constructs a DexItem from memory-mapped DEX data
- `DexItem::InitBaseCache()` - Parses base structures (strings, types, classes, methods, fields)
- `DexKit::PutDeclaredClass()` - Registers class declarations for cross-DEX resolution

The `ParseLogicalDexOffsets()` function handles container DEX files that may contain multiple logical DEX sections by parsing headers sequentially.

**Sources:** [Core/dexkit/dexkit.cpp:54-71]()

## DexKit and DexItem Classes

### DexKit Orchestrator

The `DexKit` class manages the entire DEX parsing and search infrastructure. Its primary responsibilities include:

| Responsibility | Implementation | Key Members |
|---------------|----------------|-------------|
| **Multi-DEX Management** | Maintains vector of `DexItem` instances | `dex_items` |
| **Class Declaration Map** | Maps class descriptors to declaring DEX | `class_declare_dex_map` |
| **Cache Coordination** | Analyzes queries and initializes caches | `InitDexCache()` |
| **Thread Management** | Configures parallel execution | `_thread_num` |
| **Query Execution** | Coordinates search across all DEX files | `FindClass()`, `FindMethod()`, `FindField()` |

**Sources:** [Core/dexkit/include/dexkit.h:41-112](), [Core/dexkit/dexkit.cpp:36-586]()

#### Class Declaration Map

The `class_declare_dex_map` is critical for cross-DEX operations. When a class is declared in `DexItem A` but referenced in `DexItem B`, this map enables instant lookup of the declaring DEX.

```cpp
// Type: phmap::flat_hash_map<std::string_view, std::pair<uint16_t, uint32_t>>
// Maps: class_descriptor -> (dex_id, type_idx)
```

The map is populated during `InitBaseCache()` when each `DexItem` calls `PutDeclaredClass()` for its declared types.

**Sources:** [Core/dexkit/include/dexkit.h:94](), [Core/dexkit/dex_item.cpp:236-242]()

### DexItem Instance

Each `DexItem` represents a single logical DEX file. It encapsulates:

```mermaid
graph TB
    subgraph "DexItem Structure"
        DexItem["DexItem Instance"]
        
        subgraph "Base Data (Always Initialized)"
            dex_id["dex_id: uint32_t"]
            reader["reader: dex::Reader"]
            strings["strings: vector&lt;string_view&gt;"]
            type_names["type_names: vector&lt;string_view&gt;"]
            type_ids_map["type_ids_map: flat_hash_map"]
            class_method_ids["class_method_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
            class_field_ids["class_field_ids: vector&lt;vector&lt;uint32_t&gt;&gt;"]
            method_access_flags["method_access_flags: vector&lt;uint32_t&gt;"]
            method_codes["method_codes: vector&lt;const dex::Code*&gt;"]
        end
        
        subgraph "Lazy Cache (Flag-Controlled)"
            method_opcode_seq["method_opcode_seq<br/>kOpSequence"]
            method_using_string_ids["method_using_string_ids<br/>kUsingString"]
            method_using_field_ids["method_using_field_ids<br/>kMethodUsingField"]
            method_invoking_ids["method_invoking_ids<br/>kMethodInvoking"]
            method_caller_ids["method_caller_ids<br/>kCallerMethod"]
            field_get_method_ids["field_get_method_ids<br/>kRwFieldMethod"]
            class_annotations["class_annotations<br/>kClassAnnotation"]
        end
        
        subgraph "Cross-DEX Data"
            method_cross_info["method_cross_info<br/>optional&lt;pair&lt;dex_id, method_idx&gt;&gt;"]
            field_cross_info["field_cross_info<br/>optional&lt;pair&lt;dex_id, field_idx&gt;&gt;"]
        end
        
        DexItem --> dex_id
        DexItem --> reader
        DexItem --> strings
        DexItem --> type_names
        DexItem --> type_ids_map
        DexItem --> class_method_ids
        DexItem --> class_field_ids
        DexItem --> method_access_flags
        DexItem --> method_codes
        
        DexItem --> method_opcode_seq
        DexItem --> method_using_string_ids
        DexItem --> method_using_field_ids
        DexItem --> method_invoking_ids
        DexItem --> method_caller_ids
        DexItem --> field_get_method_ids
        DexItem --> class_annotations
        
        DexItem --> method_cross_info
        DexItem --> field_cross_info
    end
```

**Sources:** [Core/dexkit/include/dex_item.h:241-297]()

#### Base Cache Initialization

The `InitBaseCache()` method parses fundamental DEX structures immediately upon `DexItem` construction. This includes:

1. **String Pool** - Extract all string constants
2. **Type Descriptors** - Parse type names and array counts
3. **Class Definitions** - Read class access flags, interfaces, source files
4. **Method/Field Tables** - Build method and field ID mappings
5. **Access Flags** - Cache access modifiers for methods and fields
6. **Code Pointers** - Store pointers to method bytecode

**Sources:** [Core/dexkit/dex_item.cpp:43-243]()

**Key Data Structures:**

| Structure | Type | Purpose |
|-----------|------|---------|
| `strings` | `vector<string_view>` | All string constants from DEX |
| `type_names` | `vector<string_view>` | Type descriptors (e.g., "Ljava/lang/String;") |
| `type_ids_map` | `flat_hash_map<string_view, uint32_t>` | Type name → type index |
| `class_method_ids` | `vector<vector<uint32_t>>` | Class → method IDs mapping |
| `method_codes` | `vector<const dex::Code*>` | Method → bytecode pointer |
| `proto_type_list` | `vector<const dex::TypeList*>` | Proto → parameter types |

**Sources:** [Core/dexkit/include/dex_item.h:260-279]()

## Cache System

The cache system uses lazy initialization controlled by bitflags. Caches are only populated when required by a query, minimizing memory usage and initialization time.

### Cache Flags

```cpp
// Core/dexkit/include/constant.h
const uint32_t kOpSequence       = 1 << 0;  // method_opcode_seq
const uint32_t kUsingString      = 1 << 1;  // method_using_string_ids
const uint32_t kMethodUsingField = 1 << 2;  // method_using_field_ids
const uint32_t kMethodInvoking   = 1 << 3;  // method_invoking_ids
const uint32_t kCallerMethod     = 1 << 4;  // method_caller_ids
const uint32_t kRwFieldMethod    = 1 << 5;  // field_get_method_ids, field_put_method_ids
const uint32_t kClassAnnotation  = 1 << 6;  // class_annotations
const uint32_t kFieldAnnotation  = 1 << 7;  // field_annotations
const uint32_t kMethodAnnotation = 1 << 8;  // method_annotations
const uint32_t kParamAnnotation  = 1 << 9;  // method_parameter_annotations
const uint32_t kUsingNumber      = 1 << 10; // method_using_numbers
```

**Sources:** [Core/dexkit/dex_item.cpp:249-296]()

### Cache Initialization Flow

**Query Analysis and Cache Initialization**

```mermaid
sequenceDiagram
    participant DK as dexkit::DexKit
    participant Analyze as Analyze()
    participant IDC as InitDexCache()
    participant DI as dexkit::DexItem
    participant IC as DexItem::InitCache()
    
    DK->>Analyze: Analyze(query->matcher(), 1)
    Analyze->>Analyze: Traverse matcher recursively
    Analyze->>Analyze: Set need_flags based on matcher types
    Analyze-->>DK: AnalyzeResult{need_flags, declare_class}
    
    DK->>IDC: InitDexCache(need_flags)
    
    loop For each dex_items[i]
        IDC->>DI: NeedInitCache(need_flags)
        DI->>DI: Check (dex_flag & need_flags) != need_flags
        DI-->>IDC: true/false
        
        alt Cache not initialized
            IDC->>IC: InitCache(need_flags)
            
            IC->>IC: need_op_seq = need_flags & kOpSequence
            IC->>IC: need_method_using_string = need_flags & kUsingString
            IC->>IC: need_method_invoking = need_flags & kMethodInvoking
            IC->>IC: need_method_caller = need_flags & kCallerMethod
            
            alt need_op_seq
                IC->>IC: method_opcode_seq.resize(MethodIds().size())
            end
            
            alt need_method_using_string
                IC->>IC: method_using_string_ids.resize(MethodIds().size())
            end
            
            IC->>IC: need_foreach_method = any cache needed
            
            alt need_foreach_method
                loop For each ClassDef
                    loop For each method_id in class_method_ids[class_idx]
                        IC->>IC: Get method_codes[method_id]
                        
                        loop Parse bytecode (p < end_p)
                            IC->>IC: op = (uint8_t)*p
                            
                            alt need_op_seq
                                IC->>IC: method_opcode_seq[method_id].push_back(op)
                            end
                            
                            alt need_method_using_string && op in [0x1a, 0x1b]
                                IC->>IC: method_using_string_ids[method_id].push_back(index)
                            end
                            
                            alt need_method_invoking && op in [0x6e-0x72, 0x74-0x78]
                                IC->>IC: method_invoking_ids[method_id].push_back(index)
                            end
                            
                            IC->>IC: p += GetBytecodeWidth(p)
                        end
                    end
                end
            end
            
            alt need_method_caller
                loop For each method's invocations
                    IC->>IC: method_caller_ids[invoke_id].push_back({dex_id, method_id})
                end
            end
            
            IC->>IC: dex_flag |= init_flags
        end
    end
    
    loop For each dex_items[i]
        alt Need cross-DEX caller resolution
            IDC->>DI: NeedPutCrossRef(kCallerMethod)
            DI-->>IDC: true if not yet done
            IDC->>DI: PutCrossRef(kCallerMethod)
            DI->>DI: Merge caller info to declaring DexItem
        end
    end
```

**Sources:** [Core/dexkit/dexkit.cpp:209-275](), [Core/dexkit/dex_item.cpp:249-462]()

### Lazy Cache Implementation

The `DexItem::InitCache()` method implements lazy initialization using bitwise flags:

1. **Check Flags** - Use `(dex_flag & need_flag) != need_flag` to determine what to initialize
2. **Allocate Vectors** - Resize cache vectors only for needed data structures
3. **Single-Pass Parsing** - Iterate through method bytecode once, populating multiple caches simultaneously
4. **Update Flags** - Mark caches as initialized via `dex_flag |= init_flags`

**Key Cache Data Structures:**

| Cache Vector | Flag | Stores | Populated When |
|--------------|------|--------|----------------|
| `method_opcode_seq` | `kOpSequence` | Opcode sequences | Bytecode iteration |
| `method_using_string_ids` | `kUsingString` | String constant indices | Bytecode has const-string opcodes |
| `method_using_field_ids` | `kMethodUsingField` | Field access (get/put) | Bytecode has iget/sget/iput/sput |
| `method_invoking_ids` | `kMethodInvoking` | Invoked method indices | Bytecode has invoke-* opcodes |
| `method_caller_ids` | `kCallerMethod` | Caller method locations | After method_invoking_ids built |
| `field_get_method_ids` | `kRwFieldMethod` | Methods reading field | After method_using_field_ids built |
| `field_put_method_ids` | `kRwFieldMethod` | Methods writing field | After method_using_field_ids built |
| `method_using_numbers` | `kUsingNumber` | Numeric literals | Bytecode has const-* number opcodes |

**Example: String Usage Cache**

```cpp
// Check if kUsingString cache needed (line 255-258)
bool need_method_using_string = init_flags & kUsingString && (dex_flag & kUsingString) == 0;

if (need_method_using_string) {
    method_using_string_ids.resize(reader.MethodIds().size());
    need_foreach_method = true;
}

// During bytecode parsing (line 340-348)
if (need_method_using_string) {
    if (op == 0x1a) { // const-string
        auto index = ReadShort(ptr);
        method_using_string_ptr->emplace_back(index);
    } else if (op == 0x1b) { // const-string-jumbo
        auto index = ReadInt(ptr);
        method_using_string_ptr->emplace_back(index);
    }
}
```

**Sources:** [Core/dexkit/dex_item.cpp:249-462]()

## Search Implementation

Search operations are implemented through parallel execution, specialized string matching, and recursive matcher evaluation.

### Query Execution Pipeline

**DexKit::FindMethod() Execution Flow**

```mermaid
graph TB
    Start["schema::FindMethod* query<br/>(FlatBuffers deserialized)"]
    
    Analyze["Analyze(query->matcher(), 1)"]
    InitCache["DexKit::InitDexCache(need_flags)"]
    
    BuildTrie["trie::PackageTrie packageTrie<br/>BuildPackagesMatchTrie()"]
    
    FastCheck{"query->matcher()->declaring_class()<br/>->class_name() == Equal?"}
    
    FastPath["GetClassDeclaredPair(class_name)"]
    FastSearch["DexItem::FindMethod(query, packageTrie, type_idx)"]
    
    ParallelPath["ThreadPool pool(_thread_num)"]
    
    Loop["Loop: for each dex_items[i]"]
    CheckTypes["CheckAllTypeNamesDeclared(declare_class)"]
    
    EnqueueTasks["DexItem::FindMethod(query, class_set,<br/>method_set, packageTrie, pool,<br/>BATCH_SIZE, find_first_flag)"]
    
    Slice1["pool.enqueue:<br/>FindMethod(0, 5000, ...)"]
    Slice2["pool.enqueue:<br/>FindMethod(5000, 10000, ...)"]
    SliceN["pool.enqueue:<br/>FindMethod(N*5000, ..., ...)"]
    
    Worker1["Worker Thread 1<br/>IsMethodMatched() loop"]
    Worker2["Worker Thread 2<br/>IsMethodMatched() loop"]
    WorkerN["Worker Thread N<br/>IsMethodMatched() loop"]
    
    Futures["vector&lt;future&lt;vector&lt;MethodBean&gt;&gt;&gt;<br/>futures"]
    
    Aggregate["for (auto &f : futures)<br/>result.insert(f.get())"]
    
    Dedupe["Deduplicate by dex_descriptor<br/>using declared_set"]
    
    Serialize["for (auto &bean : result)<br/>bean.CreateMethodMeta(*builder)"]
    
    FlatBuffer["CreateMethodMetaArrayHolder<br/>builder->Finish()"]
    
    Return["unique_ptr&lt;FlatBufferBuilder&gt;"]
    
    Start --> Analyze
    Analyze --> InitCache
    InitCache --> BuildTrie
    BuildTrie --> FastCheck
    
    FastCheck -->|"Yes"| FastPath
    FastCheck -->|"No"| ParallelPath
    
    FastPath --> FastSearch
    FastSearch --> Aggregate
    
    ParallelPath --> Loop
    Loop --> CheckTypes
    CheckTypes --> EnqueueTasks
    
    EnqueueTasks --> Slice1
    EnqueueTasks --> Slice2
    EnqueueTasks --> SliceN
    
    Slice1 --> Worker1
    Slice2 --> Worker2
    SliceN --> WorkerN
    
    Worker1 --> Futures
    Worker2 --> Futures
    WorkerN --> Futures
    
    Futures --> Aggregate
    Aggregate --> Dedupe
    Dedupe --> Serialize
    Serialize --> FlatBuffer
    FlatBuffer --> Return
```

**Sources:** [Core/dexkit/dexkit.cpp:277-357](), [Core/dexkit/dex_item_find.cpp:53-108](), [Core/dexkit/dex_item_find.cpp:149-188]()

### Fast Search Optimization

When a query specifies an exact class name match (Equal matcher, case-sensitive), DexKit uses the `class_declare_dex_map` to locate the declaring `DexItem` directly, avoiding parallel iteration across all DEX files.

**Sources:** [Core/dexkit/dexkit.cpp:300-315]()

### Parallel Search with ThreadPool

For general searches, work is distributed across threads using the `ThreadPool` utility. Each `DexItem` divides its search space into slices (default `BATCH_SIZE = 5000` from `dexkit.h:35`) and enqueues tasks.

**Work Slicing in DexItem::FindMethod()**

```mermaid
graph TB
    Entry["DexItem::FindMethod(query, in_class_set,<br/>in_method_set, packageTrie, pool,<br/>slice_size, find_first_flag)"]
    
    CalcSplit["split_count = (MethodIds().size() + slice_size - 1) / slice_size"]
    Reserve["futures.reserve(split_count)"]
    
    Loop["Loop i from 0 to split_count"]
    
    Enqueue["pool.enqueue([this, query, &in_class_set,<br/>&in_method_set, &packageTrie, i,<br/>slice_size, &find_first_flag] {...})"]
    
    Lambda["Lambda calls:<br/>FindMethod(query, in_class_set, in_method_set,<br/>packageTrie, i * slice_size,<br/>min((i+1) * slice_size, MethodIds().size()),<br/>find_first_flag)"]
    
    WorkerExec["Worker thread executes lambda"]
    
    MethodLoop["for (method_idx = start; method_idx < end; ++method_idx)"]
    
    CheckDef["if (!type_def_flag[method_def.class_idx]) continue"]
    CheckInClasses["if (in_classes && !in_class_set.contains()) continue"]
    CheckPackages["packageTrie.search() - check include/exclude"]
    CheckInMethods["if (in_methods && !in_method_set.contains()) continue"]
    
    MatchMethod["IsMethodMatched(method_idx, query->matcher())"]
    
    AddResult["find_result.emplace_back(method_idx)"]
    
    CheckFirst{"query->find_first()"}
    SetFlag["find_first_flag = true<br/>break"]
    
    BuildBeans["for (auto idx : find_result)<br/>result.emplace_back(GetMethodBean(idx))"]
    
    Future["return future&lt;vector&lt;MethodBean&gt;&gt;"]
    
    Entry --> CalcSplit
    CalcSplit --> Reserve
    Reserve --> Loop
    Loop --> Enqueue
    Enqueue --> Lambda
    Lambda --> WorkerExec
    WorkerExec --> MethodLoop
    MethodLoop --> CheckDef
    CheckDef --> CheckInClasses
    CheckInClasses --> CheckPackages
    CheckPackages --> CheckInMethods
    CheckInMethods --> MatchMethod
    MatchMethod -->|"matched"| AddResult
    AddResult --> CheckFirst
    CheckFirst -->|"true"| SetFlag
    CheckFirst -->|"false"| MethodLoop
    SetFlag --> BuildBeans
    MethodLoop -->|"done"| BuildBeans
    BuildBeans --> Future
```

**Sources:** [Core/dexkit/dex_item_find.cpp:53-79](), [Core/dexkit/dex_item_find.cpp:149-188](), [Core/dexkit/include/dexkit.h:35]()

### String Matching with Aho-Corasick

For batch operations and `usingStrings` matchers, DexKit uses the Aho-Corasick Double Array Trie (ACDAT) for efficient multi-pattern string matching.

**Implementation:**
1. Build keyword set from matchers
2. Construct ACDAT from keywords
3. Parse method strings using `acTrie.ParseText(str)`
4. Verify match positions based on `StringMatchType` (StartsWith, EndsWith, Equal, Contains)

**Sources:** [Core/dexkit/dex_item_matcher.cpp:264-332](), [Core/dexkit/dexkit.cpp:456-461]()

### Hungarian Algorithm for Bipartite Matching

Collection matchers (e.g., `FieldsMatcher`, `MethodsMatcher`, `AnnotationsMatcher`) use the Hungarian algorithm to find maximum bipartite matching between target entities and matcher specifications. This ensures each matcher matches a distinct entity.

**Hungarian Algorithm Implementation:**

```cpp
template<typename T, typename U>
class Hungarian {
private:
    std::vector<U> left;   // Matchers
    std::vector<T> right;  // Target entities
    std::vector<std::vector<int8_t>> map;  // Match results cache
    std::vector<int> p;  // Matched pairs
    std::vector<bool> vis;  // Visited in DFS
    std::function<bool(T&, U&)> judge;  // Match function
    
public:
    Hungarian(const std::vector<T> &targets, const std::vector<U> &matchers, 
              std::function<bool(T&, U&)> match);
    
    bool dfs(int i);  // DFS for augmenting path
    int solve();  // Returns number of matched pairs
};
```

**Use Case Example:**

A class has methods `[methodA, methodB, methodC, methodD]` and the query specifies `MethodsMatcher` with matchers `[matcher1, matcher2]`:

1. Hungarian constructs bipartite graph: matchers (left) ↔ methods (right)
2. For each matcher, try to find an augmenting path using DFS
3. Cache match results in `map[i][j]` to avoid redundant evaluations
4. Return match count - must equal matcher count for success

If `matcher1` matches `[methodA, methodB]` and `matcher2` matches `[methodA, methodC]`, the Hungarian algorithm finds the assignment `matcher1→methodA, matcher2→methodC` (or `matcher1→methodB, matcher2→methodA/C`).

**Usage in IsFieldsMatched:**

```cpp
bool DexItem::IsFieldsMatched(uint32_t type_idx, const schema::FieldsMatcher *matcher) {
    // ... count checks ...
    
    if (matcher->fields()) {
        auto IsFieldMatched = [this](uint32_t field_idx, const schema::FieldMatcher *matcher) {
            return this->IsFieldMatched(field_idx, matcher);
        };
        
        auto &field_ids = class_field_ids[type_idx];
        std::vector<const schema::FieldMatcher *> field_matchers = /* from matcher->fields() */;
        
        Hungarian<uint32_t, const schema::FieldMatcher *> hungarian(
            field_ids, field_matchers, IsFieldMatched
        );
        
        int count = hungarian.solve();
        if (count != field_matchers.size()) return false;
        
        if (matcher->match_type() == schema::MatchType::Equal) {
            if (count != field_ids.size()) return false;
        }
    }
    
    return true;
}
```

**Sources:** [Core/dexkit/dex_item_matcher.cpp:27-84](), [Core/dexkit/dex_item_matcher.cpp:577-617]()

### Matcher Evaluation Engine

The matcher engine implements recursive evaluation through a hierarchy of `Is*Matched()` functions in `DexItem`:

**Matcher Function Call Graph**

```mermaid
graph TB
    IsClassMatched["DexItem::IsClassMatched<br/>(type_idx, ClassMatcher*)"]
    
    IsTypeNameMatched["IsTypeNameMatched<br/>(type_idx, StringMatcher*)"]
    IsAccessFlagsMatched["IsAccessFlagsMatched<br/>(access_flags, AccessFlagsMatcher*)"]
    IsClassSmaliSourceMatched["IsClassSmaliSourceMatched<br/>(type_idx, StringMatcher*)"]
    IsSuperClassMatched["IsSuperClassMatched<br/>(type_idx, ClassMatcher*)"]
    IsInterfacesMatched["IsInterfacesMatched<br/>(type_idx, InterfacesMatcher*)"]
    IsFieldsMatched["IsFieldsMatched<br/>(type_idx, FieldsMatcher*)"]
    IsMethodsMatched["IsMethodsMatched<br/>(type_idx, MethodsMatcher*)"]
    IsClassAnnotationMatched["IsClassAnnotationMatched<br/>(type_idx, AnnotationsMatcher*)"]
    IsClassUsingStringsMatched["IsClassUsingStringsMatched<br/>(type_idx, ClassMatcher*)"]
    
    IsMethodMatched["IsMethodMatched<br/>(method_idx, MethodMatcher*)"]
    IsFieldMatched["IsFieldMatched<br/>(field_idx, FieldMatcher*)"]
    IsAnnotationMatched["IsAnnotationMatched<br/>(ir::Annotation*, AnnotationMatcher*)"]
    IsAnnotationsMatched["IsAnnotationsMatched<br/>(ir::AnnotationSet*, AnnotationsMatcher*)"]
    IsStringMatched["IsStringMatched<br/>(string_view, StringMatcher*)"]
    IsParametersMatched["IsParametersMatched<br/>(method_idx, ParametersMatcher*)"]
    IsOpCodesMatched["IsOpCodesMatched<br/>(method_idx, OpCodesMatcher*)"]
    IsInvokingMethodsMatched["IsInvokingMethodsMatched<br/>(method_idx, MethodsMatcher*)"]
    IsCallMethodsMatched["IsCallMethodsMatched<br/>(method_idx, MethodsMatcher*)"]
    
    Hungarian["Hungarian&lt;T, U&gt;<br/>Bipartite Matching"]
    
    IsClassMatched --> IsTypeNameMatched
    IsClassMatched --> IsAccessFlagsMatched
    IsClassMatched --> IsClassSmaliSourceMatched
    IsClassMatched --> IsSuperClassMatched
    IsClassMatched --> IsInterfacesMatched
    IsClassMatched --> IsFieldsMatched
    IsClassMatched --> IsMethodsMatched
    IsClassMatched --> IsClassAnnotationMatched
    IsClassMatched --> IsClassUsingStringsMatched
    
    IsSuperClassMatched -.recursive.-> IsClassMatched
    IsInterfacesMatched -.uses.-> Hungarian
    IsInterfacesMatched --> IsClassMatched
    IsFieldsMatched -.uses.-> Hungarian
    IsFieldsMatched --> IsFieldMatched
    IsMethodsMatched -.uses.-> Hungarian
    IsMethodsMatched --> IsMethodMatched
    IsClassAnnotationMatched --> IsAnnotationsMatched
    IsAnnotationsMatched -.uses.-> Hungarian
    IsAnnotationsMatched --> IsAnnotationMatched
    
    IsMethodMatched --> IsStringMatched
    IsMethodMatched --> IsClassMatched
    IsMethodMatched --> IsAccessFlagsMatched
    IsMethodMatched --> IsParametersMatched
    IsMethodMatched --> IsOpCodesMatched
    IsMethodMatched --> IsAnnotationsMatched
    IsMethodMatched --> IsInvokingMethodsMatched
    IsMethodMatched --> IsCallMethodsMatched
    
    IsInvokingMethodsMatched --> IsMethodMatched
    IsCallMethodsMatched --> IsMethodMatched
    
    IsFieldMatched --> IsStringMatched
    IsFieldMatched --> IsClassMatched
    IsFieldMatched --> IsAccessFlagsMatched
    IsFieldMatched --> IsAnnotationsMatched
    
    IsAnnotationMatched --> IsClassMatched
    IsAnnotationMatched --> IsStringMatched
```

**Matcher Function Pattern:**

Each `Is*Matched()` function follows this pattern (short-circuit evaluation):

```cpp
bool DexItem::IsMethodMatched(uint32_t method_idx, const schema::MethodMatcher *matcher) {
    if (matcher == nullptr) return true;  // No constraint
    
    // Get method metadata
    auto &method_def = reader.MethodIds()[method_idx];
    auto method_name = strings[method_def.name_idx];
    
    // Short-circuit evaluation - return false on first failure
    if (!IsStringMatched(method_name, matcher->method_name())) return false;
    if (!IsClassMatched(method_def.class_idx, matcher->declaring_class())) return false;
    if (!IsAccessFlagsMatched(method_access_flags[method_idx], matcher->access_flags())) return false;
    if (!IsParametersMatched(method_idx, matcher->parameters())) return false;
    if (!IsOpCodesMatched(method_idx, matcher->op_codes())) return false;
    if (!IsMethodUsingStringsMatched(method_idx, matcher)) return false;
    if (!IsInvokingMethodsMatched(method_idx, matcher->invoke_methods())) return false;
    if (!IsCallMethodsMatched(method_idx, matcher->caller_methods())) return false;
    // ... more checks
    
    return true;  // All constraints passed
}
```

**Sources:** [Core/dexkit/dex_item_matcher.cpp:535-855](), [Core/dexkit/include/dex_item.h:213-239]()

## Thread Pool and Concurrency

### ThreadPool Implementation

DexKit uses a custom `ThreadPool` class for parallel execution. The pool maintains a queue of tasks and a fixed number of worker threads.

**Key Features:**
- Task enqueueing returns `std::future<T>` for result retrieval
- `skip_unexec_tasks()` for early termination (used with `find_first` flag)
- Automatic thread count detection via `std::thread::hardware_concurrency()`

**Sources:** [Core/include/ThreadPool.h:1-150]()

### ThreadVariable for Thread-Local Storage

DexKit implements `ThreadVariable` to cache expensive computations per-thread. This avoids recomputing derived data structures (like ACDAT tries) for each matcher evaluation within the same thread.

**Usage Example:**
```cpp
auto ptr = ThreadVariable::GetThreadVariable<AcTrie>(matcher_pointer);
if (ptr == nullptr) {
    auto trie = std::make_shared<AcTrie>();
    // ... build trie
    ptr = ThreadVariable::SetThreadVariable<AcTrie>(matcher_pointer, trie);
}
// Use cached trie
```

**Sources:** [Core/include/ThreadVariable.h:1-100](), [Core/dexkit/dex_item_matcher.cpp:276-291]()

### Concurrency Safety

The engine employs several concurrency mechanisms:

| Mechanism | Purpose | Location |
|-----------|---------|----------|
| `std::mutex` | Protects shared structures during initialization | `DexKit::_mutex`, `DexKit::_put_class_mutex` |
| `std::shared_mutex` | Allows concurrent reads for class map | `DexKit::_put_class_mutex` |
| `std::lock_guard` | RAII lock acquisition | Throughout codebase |
| Mutex Pool | Reduces contention for type definitions | `DexItem::type_def_mutexes` (32 mutexes) |

**Sources:** [Core/dexkit/include/dexkit.h:88-89](), [Core/dexkit/include/dex_item.h:257](), [Core/dexkit/dex_item.cpp:541-543]()

### Cross-DEX Reference Resolution

When `DexItem A` references a class/method/field declared in `DexItem B`, the `PutCrossRef()` method merges caller/usage data into the declaring DexItem. This is necessary because Android apps often have multiple DEX files where classes in one DEX call methods in another.

**Cross-DEX Resolution Process**

```mermaid
sequenceDiagram
    participant DK as dexkit::DexKit
    participant DIA as DexItem A<br/>(referencing)
    participant Map as class_declare_dex_map
    participant DIB as DexItem B<br/>(declaring)
    participant Mutex as GetTypeDefMutex()
    
    Note over DK: After InitCache(kCallerMethod)
    
    DK->>DIA: NeedPutCrossRef(kCallerMethod)
    DIA->>DIA: Check (dex_cross_flag & kCallerMethod) != kCallerMethod
    DIA-->>DK: true
    
    DK->>DIA: PutCrossRef(kCallerMethod)
    
    loop For type_idx in type_names
        alt !type_def_flag[type_idx] && type_names[type_idx][0] != '['
            DIA->>DIA: type_name = type_names[type_idx]
            DIA->>DK: GetClassDeclaredPair(type_name)
            DK->>Map: class_declare_dex_map[type_name]
            Map-->>DK: {origin_dex_id, origin_type_idx}
            DK-->>DIA: {origin_dex, origin_type_idx}
            
            alt origin_dex == nullptr
                Note over DIA: Skip - not declared in any DEX
            else origin_dex != nullptr
                DIA->>DIB: GetTypeDefMutex(origin_type_idx)
                DIB->>DIB: return type_def_mutexes[origin_type_idx % 32]
                DIB-->>DIA: mutex&
                
                DIA->>Mutex: lock_guard
                
                DIA->>DIA: Swap class_method_ids[type_idx] to local vector
                
                loop For each origin_method_idx in origin_method_ids
                    loop For each curr_method_idx in local method_ids
                        DIA->>DIB: GetMethodDescriptor(origin_method_idx)
                        DIA->>DIA: GetMethodDescriptor(curr_method_idx)
                        
                        alt Descriptors match
                            DIA->>DIA: method_cross_info[curr_method_idx] = {origin_dex_id, origin_method_idx}
                            DIA->>DIA: Get curr_caller_ids for curr_method_idx
                            DIA->>DIB: Append to origin_dex->method_caller_ids[origin_method_idx]
                            Note over DIB: Now origin method has complete caller list
                        end
                    end
                end
                
                DIA->>Mutex: unlock (RAII)
            end
        end
    end
    
    DIA->>DIA: dex_cross_flag |= kCallerMethod
```

**Mutex Pool Design:**

The `type_def_mutexes` is an array of 32 mutexes to reduce lock contention:

```cpp
// Core/dexkit/include/dex_item.h:257
std::unique_ptr<std::array<std::mutex, 32>> type_def_mutexes = std::make_unique<std::array<std::mutex, 32>>();

// Core/dexkit/dex_item.cpp:541-543
std::mutex &DexItem::GetTypeDefMutex(uint32_t type_idx) {
    return (*type_def_mutexes)[type_idx % 32];
}
```

This balances memory usage (32 mutexes vs. one per type) with concurrency (avoids single global lock).

**Sources:** [Core/dexkit/dex_item.cpp:464-539](), [Core/dexkit/dex_item.cpp:541-543](), [Core/dexkit/include/dex_item.h:257]()

## FlatBuffers Schema and Serialization

FlatBuffers provides zero-copy serialization between C++ and Kotlin/Java. The schema defines the contract for all queries and results.

### Schema Structure

```mermaid
graph TB
    subgraph "Query Schemas (schema/fbs/)"
        matchers_fbs["matchers.fbs<br/>InnerClassMatcher<br/>InnerMethodMatcher<br/>InnerFieldMatcher"]
        querys_fbs["querys.fbs<br/>FindClass<br/>FindMethod<br/>FindField"]
        enums_fbs["enums.fbs<br/>StringMatchType<br/>MatchType"]
    end
    
    subgraph "Result Schemas"
        results_fbs["results.fbs<br/>ClassMeta<br/>MethodMeta<br/>FieldMeta"]
    end
    
    subgraph "Generated C++ (Core/dexkit/include/schema/)"
        matchers_h["matchers_generated.h"]
        querys_h["querys_generated.h"]
        results_h["results_generated.h"]
        enums_h["enums_generated.h"]
    end
    
    subgraph "Generated Kotlin (dexkit/src/.../schema/)"
        matchers_kt["MethodMatcher.kt"]
        results_kt["MethodMeta.kt"]
    end
    
    matchers_fbs -->|flatc --cpp| matchers_h
    querys_fbs -->|flatc --cpp| querys_h
    results_fbs -->|flatc --cpp| results_h
    enums_fbs -->|flatc --cpp| enums_h
    
    matchers_fbs -->|flatc --kotlin| matchers_kt
    results_fbs -->|flatc --kotlin| results_kt
    
    matchers_h -.used by.-> CPPImpl["C++ Matcher Engine"]
    results_h -.used by.-> CPPImpl
    
    matchers_kt -.used by.-> KotlinAPI["Kotlin Query Builders"]
    results_kt -.used by.-> KotlinAPI
```

**Sources:** [Core/dexkit/schema/fbs/matchers.fbs:1-500](), [Core/dexkit/schema/fbs/results.fbs:1-300]()

### Bean to Meta Conversion

Internal `Bean` classes store search results in C++. The `Create*Meta()` methods serialize these to FlatBuffers format.

**Bean Classes:**
- `ClassBean` - Internal representation of a class
- `MethodBean` - Internal representation of a method
- `FieldBean` - Internal representation of a field
- `AnnotationBean` - Internal representation of an annotation

**Sources:** [Core/dexkit/include/beans.h:1-150]()

**Conversion Process:**

```mermaid
sequenceDiagram
    participant Search as Search Algorithm
    participant Bean as MethodBean
    participant FBB as FlatBufferBuilder
    participant Meta as MethodMeta
    
    Search->>Bean: Create MethodBean
    Bean->>Bean: Store {dex_id, method_idx, descriptor, etc.}
    
    Search->>Bean: CreateMethodMeta(fbb)
    
    Bean->>FBB: CreateString(dex_descriptor)
    Bean->>FBB: CreateVector(parameter_types)
    
    Bean->>Meta: CreateMethodMeta(fbb, ...)
    Meta->>FBB: Allocate table
    Meta->>FBB: Add fields
    
    FBB-->>Bean: Offset<MethodMeta>
    Bean-->>Search: Offset<MethodMeta>
    
    Search->>FBB: CreateVector(offsets)
    Search->>FBB: CreateMethodMetaArrayHolder(...)
    Search->>FBB: Finish(array_holder)
    Search->>FBB: GetBufferPointer()
```

**Sources:** [Core/dexkit/beans.cpp:1-500]()

### Serialization in JNI Bridge

The `native-bridge.cpp` file handles serialization/deserialization across the JNI boundary:

**Query Flow (Kotlin → C++):**
1. Kotlin `FindMethod` object serialized to FlatBuffers
2. Byte array passed via JNI
3. C++ deserializes using `GetRoot<FindMethod>(bytes)`
4. Execute search
5. Serialize results to FlatBuffers
6. Return byte array via JNI
7. Kotlin deserializes to `MethodDataList`

**Sources:** [dexkit/src/main/cpp/native-bridge.cpp:403-419]()

**Helper Function:**
```cpp
template<typename T>
const T *From(const void *buf) {
    return ::flatbuffers::GetRoot<T>(buf);
}
```

**Sources:** [dexkit/src/main/cpp/native-bridge.cpp:51-54]()

## Summary

The Native Core Engine provides:

- **DexKit Orchestrator** - Manages multiple DexItems, coordinates searches, maintains class declaration map
- **DexItem Instances** - Per-DEX parsing, caching, and search execution using slicer library
- **Multi-Level Cache** - Lazy initialization controlled by bitflags minimizes memory usage
- **Parallel Search** - ThreadPool divides work into batches for CPU utilization
- **Advanced Algorithms** - Aho-Corasick for string matching, Hungarian for bipartite matching
- **Matcher Engine** - Recursive evaluation of arbitrarily complex query specifications
- **Cross-DEX Resolution** - Unified view of classes/methods/fields across multiple DEX files
- **FlatBuffers Integration** - Zero-copy serialization for efficient JNI communication

**Sources:** [Core/dexkit/dexkit.cpp:1-900](), [Core/dexkit/dex_item.cpp:1-1500](), [Core/dexkit/dex_item_matcher.cpp:1-1500]()

---

# Page: DexKit and DexItem Classes

# DexKit and DexItem Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)

</details>



This document details the core native C++ engine classes that perform DEX file parsing and query execution. The `DexKit` class serves as the orchestrator managing multiple DEX files, while `DexItem` processes individual DEX files and executes queries against them. For information about the Java/Kotlin API layer, see [DexKitBridge](#3.1). For cache implementation details, see [Cache System](#2.2).

---

## Overview

The native core consists of two primary classes working together:

| Class | Purpose | Cardinality |
|-------|---------|-------------|
| `DexKit` | Orchestrates multi-DEX queries, manages thread pool, resolves cross-DEX references | One instance per bridge |
| `DexItem` | Parses and queries a single DEX file, maintains caches | One instance per logical DEX file |

Modern Android APKs contain multiple DEX files (classes.dex, classes2.dex, etc.) due to the 65,536 method reference limit. DexKit handles this by creating a `DexItem` for each DEX file while maintaining a global view through the `DexKit` orchestrator.

**Sources:** [Core/dexkit/include/dexkit.h:41-113](), [Core/dexkit/include/dex_item.h:48-298]()

---

## DexKit Orchestrator Class

The `DexKit` class provides the top-level API for DEX analysis and coordinates operations across multiple DEX files.

### Initialization and DEX Loading

`DexKit` supports multiple initialization paths for loading DEX files:

```mermaid
graph TB
    Constructor["DexKit Constructor"]
    AddZipPath["AddZipPath()"]
    AddImage["AddImage()"]
    AddDex["AddDex()"]
    
    ZipArchive["ZipArchive::Open()"]
    ThreadPool1["ThreadPool (unzip)"]
    MemMap["MemMap instances"]
    ParseOffsets["ParseLogicalDexOffsets()"]
    CreateItems["Create DexItem instances"]
    ThreadPool2["ThreadPool (parse)"]
    InitBase["InitBaseCache() per DexItem"]
    RegisterClasses["PutDeclaredClass()"]
    
    Constructor --> AddZipPath
    AddZipPath --> ZipArchive
    ZipArchive --> ThreadPool1
    ThreadPool1 --> MemMap
    
    AddImage --> MemMap
    AddDex --> MemMap
    
    MemMap --> ParseOffsets
    ParseOffsets --> CreateItems
    CreateItems --> ThreadPool2
    ThreadPool2 --> InitBase
    InitBase --> RegisterClasses
```

**Sources:** [Core/dexkit/dexkit.cpp:36-174](), [Core/dexkit/dexkit.cpp:54-71]()

The initialization process:

1. **APK/ZIP Loading** ([Core/dexkit/dexkit.cpp:121-174]()):
   - Opens ZIP archive using `ZipArchive::Open()`
   - Searches for `classes.dex`, `classes2.dex`, etc.
   - Unzips DEX files in parallel using `ThreadPool`
   - Creates `MemMap` instances for each DEX file

2. **Logical DEX Parsing** ([Core/dexkit/dexkit.cpp:54-71]()):
   - `ParseLogicalDexOffsets()` handles container DEX files
   - A single file may contain multiple logical DEX files (concatenated headers)
   - Returns offsets for each logical DEX within the mapped memory

3. **DexItem Creation** ([Core/dexkit/dexkit.cpp:163-170]()):
   - Creates `DexItem` instances in parallel
   - Each `DexItem` receives: `dex_id`, `MemMap`, `header_offset`, `DexKit*` pointer
   - Constructor invokes `InitBaseCache()` immediately

4. **Class Registration** ([Core/dexkit/dex_item.cpp:236-242]()):
   - Each `DexItem` registers its declared classes via `PutDeclaredClass()`
   - Populates the global `class_declare_dex_map`

**Sources:** [Core/dexkit/dexkit.cpp:36-174](), [Core/dexkit/dex_item.cpp:31-243]()

### Class Declaration Map

The `class_declare_dex_map` is a critical data structure for cross-DEX resolution:

```cpp
// Core/dexkit/include/dexkit.h:94
phmap::flat_hash_map<std::string_view, 
                     std::pair<uint16_t /*dex_id*/, uint32_t /*type_idx*/>> 
    class_declare_dex_map;
```

This map tracks which DEX file declares each class type. When a class is referenced in DEX file A but declared in DEX file B, this map enables the system to find the declaring DEX file.

**Key Methods:**

| Method | Purpose | Location |
|--------|---------|----------|
| `PutDeclaredClass()` | Registers a class declaration | [Core/dexkit/dexkit.cpp:852-860]() |
| `GetClassDeclaredPair()` | Looks up declaring DEX and type index | [Core/dexkit/dexkit.cpp:862-874]() |
| `GetDexItem()` | Retrieves DexItem by ID | [Core/dexkit/dexkit.cpp:876-878]() |

**Sources:** [Core/dexkit/include/dexkit.h:83-85](), [Core/dexkit/dexkit.cpp:852-878]()

### Query Execution Flow

When a query is executed (e.g., `FindMethod()`), the following orchestration occurs:

```mermaid
sequenceDiagram
    participant API as "Java API"
    participant DK as "DexKit"
    participant Analyzer as "Analyze()"
    participant Cache as "InitDexCache()"
    participant TP as "ThreadPool"
    participant DI as "DexItem[i]"
    
    API->>DK: FindMethod(query)
    DK->>Analyzer: Analyze(matcher, depth)
    Analyzer-->>DK: AnalyzeResult<br/>(need_flags, declare_class)
    DK->>Cache: InitDexCache(need_flags)
    Cache->>DI: InitCache(need_flags)
    DI-->>Cache: Caches ready
    
    DK->>TP: Create thread pool
    loop For each DexItem
        DK->>DI: CheckAllTypeNamesDeclared()
        alt All types declared
            DK->>DI: FindMethod(query, ...)
            DI->>TP: Enqueue parallel tasks
            TP->>DI: Execute search(start, end)
            DI-->>TP: vector<MethodBean>
        end
    end
    
    TP-->>DK: Collect futures
    DK->>DK: Aggregate results
    DK->>API: FlatBufferBuilder
```

**Execution Steps:**

1. **Query Analysis** ([Core/dexkit/dexkit.cpp:291]()): 
   - `Analyze(query->matcher(), 1)` determines required cache flags
   - Returns `AnalyzeResult` with `need_flags` and `declare_class` list

2. **Cache Initialization** ([Core/dexkit/dexkit.cpp:292]()): 
   - `InitDexCache(need_flags)` ensures all DexItems have required caches
   - Only initializes what's needed for the specific query

3. **Package Filter Setup** ([Core/dexkit/dexkit.cpp:296]()): 
   - `BuildPackagesMatchTrie()` creates efficient package name filter

4. **Fast Path Optimization** ([Core/dexkit/dexkit.cpp:301-315]()): 
   - If query has exact class name match, directly query declaring DEX
   - Skips other DEX files entirely

5. **Parallel Execution** ([Core/dexkit/dexkit.cpp:317-340]()): 
   - Each `DexItem` enqueues tasks to `ThreadPool`
   - Work is split into chunks (`BATCH_SIZE = 5000`)
   - `find_first` flag enables early termination

6. **Result Aggregation** ([Core/dexkit/dexkit.cpp:332-357]()): 
   - Collects futures from all DexItems
   - Deduplicates by descriptor
   - Serializes to FlatBuffers

**Sources:** [Core/dexkit/dexkit.cpp:278-358](), [Core/dexkit/include/analyze.h]()

---

## DexItem Per-DEX Processor

Each `DexItem` instance processes a single logical DEX file, maintaining its own caches and performing actual query matching.

### DEX Parsing with Slicer

`DexItem` uses the `slicer` library (Google's DEX manipulation library) for parsing:

```mermaid
graph LR
    MemMap["MemMap<br/>(memory-mapped DEX)"]
    Reader["dex::Reader<br/>(slicer library)"]
    StringIds["reader.StringIds()"]
    TypeIds["reader.TypeIds()"]
    ProtoIds["reader.ProtoIds()"]
    FieldIds["reader.FieldIds()"]
    MethodIds["reader.MethodIds()"]
    ClassDefs["reader.ClassDefs()"]
    
    MemMap --> Reader
    Reader --> StringIds
    Reader --> TypeIds
    Reader --> ProtoIds
    Reader --> FieldIds
    Reader --> MethodIds
    Reader --> ClassDefs
```

**Key Components:**

| Component | Purpose | Storage |
|-----------|---------|---------|
| `_image` | Shared pointer to memory-mapped DEX data | [Core/dexkit/include/dex_item.h:243]() |
| `reader` | Slicer's DEX reader for parsing structures | [Core/dexkit/include/dex_item.h:244]() |
| `dex_id` | Unique identifier for this DEX file | [Core/dexkit/include/dex_item.h:248]() |
| `dex_flag` | Bitmask of initialized optional caches | [Core/dexkit/include/dex_item.h:247]() |
| `dex_cross_flag` | Bitmask of completed cross-DEX aggregations | [Core/dexkit/include/dex_item.h:246]() |

**Sources:** [Core/dexkit/include/dex_item.h:243-248](), [Core/dexkit/dex_item.cpp:31-41]()

### Cache Architecture

`DexItem` employs a two-tier cache system:

#### Base Cache (Always Initialized)

Initialized in constructor via `InitBaseCache()`:

```mermaid
graph TB
    subgraph "Base Cache - Always Loaded"
        strings["strings<br/>vector<string_view>"]
        type_names["type_names<br/>vector<string_view>"]
        type_ids_map["type_ids_map<br/>map<string_view, uint32_t>"]
        proto_type_list["proto_type_list<br/>vector<TypeList*>"]
        class_field_ids["class_field_ids<br/>vector<vector<uint32_t>>"]
        class_method_ids["class_method_ids<br/>vector<vector<uint32_t>>"]
        method_codes["method_codes<br/>vector<Code*>"]
        type_def_flag["type_def_flag<br/>vector<bool>"]
        access_flags["class/method/field<br/>access_flags"]
    end
    
    strings --> type_names
    type_names --> type_ids_map
```

**Base Cache Contents** ([Core/dexkit/dex_item.cpp:43-243]()):

- **String Pool** ([lines 44-53]()): All string constants from DEX
- **Type Names** ([lines 55-65]()): Type descriptors and array counts
- **Type IDs Map** ([line 64]()): Fast lookup from type name to index
- **Proto Type Lists** ([lines 87-95]()): Method parameter type lists
- **Field/Method IDs per Class** ([lines 97-235]()): Class membership data
- **Access Flags** ([lines 140-147]()): Visibility and modifiers
- **Method Code Pointers** ([lines 145-225]()): References to bytecode

**Sources:** [Core/dexkit/dex_item.cpp:43-243](), [Core/dexkit/include/dex_item.h:259-279]()

#### Optional Caches (Lazy Initialization)

Initialized on-demand by `InitCache()` based on query requirements:

| Cache Flag | Data Structure | Purpose | Lines |
|------------|----------------|---------|-------|
| `kOpSequence` | `method_opcode_seq` | Opcode sequences for pattern matching | [Core/dexkit/include/dex_item.h:280]() |
| `kUsingString` | `method_using_string_ids` | String constants used in methods | [Core/dexkit/include/dex_item.h:290]() |
| `kMethodInvoking` | `method_invoking_ids` | Methods called by each method | [Core/dexkit/include/dex_item.h:291]() |
| `kCallerMethod` | `method_caller_ids` | Methods that call each method | [Core/dexkit/include/dex_item.h:294]() |
| `kMethodUsingField` | `method_using_field_ids` | Fields accessed in methods | [Core/dexkit/include/dex_item.h:292]() |
| `kRwFieldMethod` | `field_get_method_ids`, `field_put_method_ids` | Methods reading/writing fields | [Core/dexkit/include/dex_item.h:295-296]() |
| `kClassAnnotation` | `class_annotations` | Class annotations | [Core/dexkit/include/dex_item.h:281]() |
| `kMethodAnnotation` | `method_annotations` | Method annotations | [Core/dexkit/include/dex_item.h:282]() |
| `kFieldAnnotation` | `field_annotations` | Field annotations | [Core/dexkit/include/dex_item.h:283]() |
| `kParamAnnotation` | `method_parameter_annotations` | Parameter annotations | [Core/dexkit/include/dex_item.h:284]() |

**Cache Initialization Logic** ([Core/dexkit/dex_item.cpp:249-462]()):

1. Check `NeedInitCache(need_flag)` to see if already initialized
2. Resize cache vectors based on required capacity
3. Iterate through method bytecode to extract runtime data
4. For caller/field access caches, perform reverse lookup
5. Set corresponding bits in `dex_flag`

**Sources:** [Core/dexkit/dex_item.cpp:249-462](), [Core/dexkit/include/dex_item.h:280-296]()

### Bean Extraction Methods

`DexItem` provides methods to extract structured data as "Bean" objects:

```mermaid
graph LR
    subgraph "Bean Creation Methods"
        GetClassBean["GetClassBean(type_idx)"]
        GetMethodBean["GetMethodBean(method_idx)"]
        GetFieldBean["GetFieldBean(field_idx)"]
        GetAnnotationBean["GetAnnotationBean(annotation)"]
    end
    
    subgraph "Bean Types"
        ClassBean["ClassBean<br/>id, dex_descriptor,<br/>access_flags, fields,<br/>methods, interfaces"]
        MethodBean["MethodBean<br/>id, dex_descriptor,<br/>access_flags,<br/>return_type, params"]
        FieldBean["FieldBean<br/>id, dex_descriptor,<br/>access_flags, type"]
        AnnotationBean["AnnotationBean<br/>type, visibility,<br/>elements"]
    end
    
    GetClassBean --> ClassBean
    GetMethodBean --> MethodBean
    GetFieldBean --> FieldBean
    GetAnnotationBean --> AnnotationBean
```

**Bean Structure Details:**

**ClassBean** ([Core/dexkit/dex_item.cpp:546-567]()):
- Contains class metadata: descriptor, access flags, source file
- Lists of field IDs and method IDs
- Superclass and interface type IDs
- For non-declared classes, delegates to declaring DEX

**MethodBean** ([Core/dexkit/dex_item.cpp:570-595]()):
- Method descriptor in format: `Lcom/example/Class;->method(Params)ReturnType`
- Access flags with synchronized flag normalization
- Parameter type IDs from proto type list
- Cross-DEX redirection via `method_cross_info`

**FieldBean** ([Core/dexkit/dex_item.cpp:598-614]()):
- Field descriptor: `Lcom/example/Class;->field:Type`
- Access flags and field type ID
- Cross-DEX redirection via `field_cross_info`

**AnnotationBean** ([Core/dexkit/dex_item.cpp:637-649]()):
- Annotation type descriptor and visibility
- Annotation elements (name-value pairs)
- Recursive structure for nested annotations

**Sources:** [Core/dexkit/dex_item.cpp:546-807](), [Core/dexkit/include/beans.h]()

---

## Cross-DEX Reference Resolution

Modern Android apps split classes across multiple DEX files, but methods in one DEX may call methods in another DEX. DexKit handles this through cross-DEX reference resolution.

### The Problem

Consider this scenario:

```mermaid
graph LR
    subgraph "classes.dex (DexItem 0)"
        ClassA["ClassA<br/>Method m1()"]
    end
    
    subgraph "classes2.dex (DexItem 1)"
        ClassB["ClassB<br/>Method m2()"]
    end
    
    ClassA -->|"calls"| ClassB
    
    Query["Query: Find all callers<br/>of ClassB.m2()"]
    Query -.->|"Should find"| ClassA
```

Without cross-DEX resolution, querying for callers of `ClassB.m2()` in `classes2.dex` would miss `ClassA.m1()` in `classes.dex`.

**Sources:** [Core/dexkit/dex_item.cpp:469-539]()

### Cross-DEX Information Structures

Each `DexItem` maintains cross-reference tracking:

```cpp
// Core/dexkit/include/dex_item.h:286-287
std::vector<std::optional<std::pair<uint16_t, uint32_t>>> method_cross_info;
std::vector<std::optional<std::pair<uint16_t, uint32_t>>> field_cross_info;
```

These vectors store, for each non-declared method/field reference, the `(dex_id, idx)` pair of the declaring DEX.

**Sources:** [Core/dexkit/include/dex_item.h:286-287]()

### PutCrossRef Process

The `PutCrossRef()` method aggregates cross-DEX references:

```mermaid
sequenceDiagram
    participant DK as "DexKit"
    participant DI1 as "DexItem 1<br/>(has reference)"
    participant DI0 as "DexItem 0<br/>(declares class)"
    participant Map as "class_declare_dex_map"
    
    DK->>DI1: PutCrossRef(kCallerMethod)
    loop For each non-declared type
        DI1->>Map: GetClassDeclaredPair(type_name)
        Map-->>DI1: (origin_dex, origin_type_idx)
        DI1->>DI0: Lock type_def_mutex
        
        alt Method Callers
            DI1->>DI1: Get local method_caller_ids
            DI1->>DI0: Append to origin method_caller_ids
            DI1->>DI1: Store cross_info(origin_dex_id, origin_idx)
        end
        
        alt Field Access
            DI1->>DI1: Get local field_get/put_method_ids
            DI1->>DI0: Append to origin field_get/put_method_ids
            DI1->>DI1: Store field_cross_info
        end
        
        DI1->>DI0: Unlock mutex
    end
    DI1->>DI1: Set dex_cross_flag
```

**Key Steps** ([Core/dexkit/dex_item.cpp:469-539]()):

1. **Iterate Non-Declared Types** ([lines 477-487]()): 
   - For each type referenced but not declared in this DEX
   - Look up declaring DEX via `dexkit->GetClassDeclaredPair()`
   - Acquire mutex for thread-safe aggregation

2. **Match Methods/Fields** ([lines 490-508]()): 
   - Compare method/field descriptors between referencing and declaring DEX
   - Descriptors must match exactly for aggregation

3. **Aggregate Caller Information** ([lines 503-506]()): 
   - Append local `method_caller_ids` to origin DEX's list
   - Store `method_cross_info` for future redirection

4. **Aggregate Field Access** ([lines 524-532]()): 
   - Append `field_get_method_ids` and `field_put_method_ids`
   - Store `field_cross_info` for redirection

5. **Thread Safety** ([lines 487-488]()): 
   - Uses `GetTypeDefMutex(origin_type_idx)` for fine-grained locking
   - Hash-based mutex pool with 32 mutexes

**Sources:** [Core/dexkit/dex_item.cpp:469-539](), [Core/dexkit/dex_item.cpp:541-543]()

### Bean Redirection

When extracting beans for non-declared members, DexItem redirects to the declaring DEX:

**Method Bean Redirection** ([Core/dexkit/dex_item.cpp:570-577]()):
```cpp
MethodBean DexItem::GetMethodBean(uint32_t method_idx) {
    auto &method_def = this->reader.MethodIds()[method_idx];
    if (!this->type_def_flag[method_def.class_idx]) {
        auto cross_info = this->method_cross_info[method_idx];
        if (cross_info.has_value()) {
            return this->dexkit->GetDexItem(cross_info->first)
                       ->GetMethodBean(cross_info->second);
        }
    }
    // ... normal bean creation
}
```

**Field Bean Redirection** ([Core/dexkit/dex_item.cpp:598-605]()):
Similar pattern using `field_cross_info`.

This ensures that callers/accessors are always attributed to the declaring DEX's member, providing consistent results regardless of where the query starts.

**Sources:** [Core/dexkit/dex_item.cpp:570-614]()

---

## Class Relationships

```mermaid
classDiagram
    class DexKit {
        -vector~unique_ptr~DexItem~~ dex_items
        -phmap~string_view, pair~dex_id,type_idx~~ class_declare_dex_map
        -int thread_num
        -mutex _mutex
        -shared_mutex _put_class_mutex
        +DexKit(apk_path)
        +AddZipPath(path)
        +AddImage(dex_images)
        +FindClass(query)
        +FindMethod(query)
        +FindField(query)
        +GetClassDeclaredPair(class_name)
        +PutDeclaredClass(class_name, dex_id, type_idx)
        +GetDexItem(dex_id)
        -InitDexCache(flags)
    }
    
    class DexItem {
        -shared_ptr~MemMap~ _image
        -dex::Reader reader
        -uint32_t dex_id
        -uint32_t dex_flag
        -uint32_t dex_cross_flag
        -DexKit* dexkit
        +DexItem(id, mmap, offset, dexkit)
        +FindClass(query, start, end)
        +FindMethod(query, start, end)
        +FindField(query, start, end)
        +GetClassBean(type_idx)
        +GetMethodBean(method_idx)
        +GetFieldBean(field_idx)
        +InitCache(flags)
        +PutCrossRef(flags)
        -InitBaseCache()
    }
    
    class MemMap {
        -uint8_t* data_
        -size_t len_
        +data()
        +len()
        +ok()
    }
    
    class Reader {
        +StringIds()
        +TypeIds()
        +MethodIds()
        +FieldIds()
        +ClassDefs()
        +dataPtr()
    }
    
    class ThreadPool {
        +enqueue(task)
        +skip_unexec_tasks()
    }
    
    DexKit "1" *-- "n" DexItem : manages
    DexKit "1" ..> "1" ThreadPool : uses
    DexItem "1" *-- "1" MemMap : owns
    DexItem "1" *-- "1" Reader : contains
    DexItem "n" --> "1" DexKit : references
```

**Sources:** [Core/dexkit/include/dexkit.h:41-113](), [Core/dexkit/include/dex_item.h:48-298]()

---

# Page: Cache System

# Cache System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)

</details>



This document describes DexKit's multi-level lazy cache system, which is the core performance optimization mechanism in the C++ engine. The cache system stores parsed DEX metadata in memory to avoid redundant parsing operations during queries. This includes cache flags, initialization strategies, cross-DEX reference resolution, and the various cache data structures.

For information about how queries trigger cache initialization, see [Search Implementation](#2.3). For details on the DexItem class that owns these caches, see [DexKit and DexItem Classes](#2.1).

---

## Cache Architecture Overview

DexKit employs a two-tier caching strategy within each `DexItem` instance:

1. **Base Cache**: Initialized immediately upon DEX loading, containing fundamental metadata required for all operations
2. **Lazy Caches**: Initialized on-demand based on query requirements, containing expensive-to-compute derived data

Each `DexItem` maintains independent caches indexed by DEX element IDs (type indices, method indices, field indices). The `DexKit` orchestrator coordinates cache initialization across all loaded DEX files.

**Cache Initialization Flow**

```mermaid
graph TB
    subgraph "Query Execution"
        Q[Query Received]
        A[Analyze Query]
        D[Determine Cache Flags]
    end
    
    subgraph "DexKit Orchestrator"
        IC[InitDexCache]
        NI{NeedInitCache?}
    end
    
    subgraph "DexItem Instance"
        IC_DI[InitCache]
        BASE{Base Cache?}
        LAZY[Lazy Cache Init]
        CROSS{Cross-DEX?}
        PCR[PutCrossRef]
    end
    
    subgraph "Cache Data"
        STRINGS[method_using_string_ids]
        OPCODES[method_opcode_seq]
        INVOKE[method_invoking_ids]
        CALLER[method_caller_ids]
        FIELDS[method_using_field_ids]
        ANNOT[class_annotations<br/>method_annotations<br/>field_annotations]
    end
    
    Q --> A
    A --> D
    D --> IC
    IC --> NI
    NI -->|Yes| IC_DI
    NI -->|No| CROSS
    
    IC_DI --> BASE
    BASE -->|Already Init| LAZY
    BASE -->|Not Init| LAZY
    
    LAZY --> CROSS
    CROSS -->|kCallerMethod<br/>kRwFieldMethod| PCR
    CROSS -->|No| D
    
    LAZY -.->|kUsingString| STRINGS
    LAZY -.->|kOpSequence| OPCODES
    LAZY -.->|kMethodInvoking| INVOKE
    LAZY -.->|kCallerMethod| CALLER
    LAZY -.->|kMethodUsingField| FIELDS
    LAZY -.->|kClassAnnotation<br/>kMethodAnnotation<br/>kFieldAnnotation| ANNOT
```

**Sources:**
- [Core/dexkit/dex_item.cpp:249-462]() (InitCache implementation)
- [Core/dexkit/dex_item.cpp:245-247]() (NeedInitCache check)
- [Core/dexkit/include/dex_item.h:246-248]() (cache flag fields)

---

## Base Cache

The base cache is initialized immediately when a `DexItem` is constructed via `InitBaseCache()`. It parses fundamental DEX structures that are needed for nearly all operations.

**Base Cache Contents**

| Cache Field | Type | Purpose |
|-------------|------|---------|
| `strings` | `std::vector<std::string_view>` | String constant pool from DEX `string_ids` |
| `type_names` | `std::vector<std::string_view>` | Type descriptors from DEX `type_ids` |
| `type_ids_map` | `phmap::flat_hash_map<std::string_view, uint32_t>` | Type name → type index mapping |
| `type_def_flag` | `std::vector<bool>` | Flags indicating which types are declared in this DEX |
| `type_def_idx` | `std::vector<uint32_t>` | Type index → class definition index |
| `class_source_files` | `std::vector<std::string_view>` | Source file names (e.g., "MainActivity.java") |
| `class_access_flags` | `std::vector<uint32_t>` | Class access flags (public, final, etc.) |
| `class_interface_ids` | `std::vector<std::vector<uint32_t>>` | Interfaces implemented by each class |
| `class_method_ids` | `std::vector<std::vector<uint32_t>>` | Methods declared/referenced by each class |
| `class_field_ids` | `std::vector<std::vector<uint32_t>>` | Fields declared/referenced by each class |
| `method_access_flags` | `std::vector<uint32_t>` | Method access flags |
| `method_codes` | `std::vector<const dex::Code*>` | Pointers to method bytecode |
| `field_access_flags` | `std::vector<uint32_t>` | Field access flags |
| `proto_type_list` | `std::vector<const dex::TypeList*>` | Method parameter type lists |

After base cache initialization, the `DexItem` reports its declared classes to the `DexKit` orchestrator's `class_declare_dex_map` via `PutDeclaredClass()` for cross-DEX lookups.

**Sources:**
- [Core/dexkit/dex_item.cpp:43-243]() (InitBaseCache implementation)
- [Core/dexkit/dex_item.cpp:236-242]() (class declaration registry)
- [Core/dexkit/include/dex_item.h:260-279]() (base cache field declarations)

---

## Cache Flags

Cache initialization is controlled by bitflags. Each flag corresponds to a specific cache or set of caches. Flags are combined using bitwise OR to represent multiple requirements.

**Cache Flag Definitions**

```mermaid
graph LR
    subgraph "Cache Flags (uint32_t bitflags)"
        F1[kOpSequence<br/>Opcode sequences]
        F2[kUsingString<br/>String usage]
        F3[kMethodUsingField<br/>Field access]
        F4[kMethodInvoking<br/>Method invocations]
        F5[kCallerMethod<br/>Caller tracking]
        F6[kRwFieldMethod<br/>Field read/write]
        F7[kClassAnnotation<br/>Class annotations]
        F8[kMethodAnnotation<br/>Method annotations]
        F9[kFieldAnnotation<br/>Field annotations]
        F10[kParamAnnotation<br/>Parameter annotations]
        F11[kUsingNumber<br/>Number constants]
    end
    
    subgraph "Cache Data Structures"
        D1[method_opcode_seq]
        D2[method_using_string_ids]
        D3[method_using_field_ids]
        D4[method_invoking_ids]
        D5[method_caller_ids]
        D6[field_get_method_ids<br/>field_put_method_ids]
        D7[class_annotations]
        D8[method_annotations]
        D9[field_annotations]
        D10[method_parameter_annotations]
        D11[method_using_numbers]
    end
    
    F1 -.->|initializes| D1
    F2 -.->|initializes| D2
    F3 -.->|initializes| D3
    F4 -.->|initializes| D4
    F5 -.->|initializes| D5
    F6 -.->|initializes| D6
    F7 -.->|initializes| D7
    F8 -.->|initializes| D8
    F9 -.->|initializes| D9
    F10 -.->|initializes| D10
    F11 -.->|initializes| D11
```

**Flag Tracking**

Each `DexItem` maintains two flag variables:
- `dex_flag`: Tracks which lazy caches have been initialized
- `dex_cross_flag`: Tracks which cross-DEX references have been merged (only `kCallerMethod` and `kRwFieldMethod`)

**Sources:**
- [Core/dexkit/include/dex_item.h:246-248]() (dex_flag and dex_cross_flag declarations)
- [Core/dexkit/dex_item.cpp:245-247]() (NeedInitCache implementation)
- [Core/dexkit/dex_item.cpp:464-467]() (NeedPutCrossRef implementation)
- [Core/dexkit/include/constant.h]() (cache flag constant definitions - referenced in code)

---

## Lazy Cache Initialization

Lazy caches are initialized by `DexItem::InitCache(uint32_t init_flags)` when required by a query. The method checks `dex_flag` to avoid redundant work.

**Initialization Process**

1. **Check Necessity**: `NeedInitCache(need_flag)` returns `true` if any requested flag is not yet set
2. **Determine Work**: Analyze `init_flags` to determine which caches need initialization
3. **Parse Method Code**: For caches requiring bytecode analysis, iterate through all methods with code
4. **Extract Data**: Parse opcodes, extract string references, method invocations, field accesses, etc.
5. **Build Derived Caches**: For `kCallerMethod` and `kRwFieldMethod`, invert relationships to build lookup maps
6. **Parse Annotations**: For annotation flags, extract annotation metadata from DEX annotation structures
7. **Update Flag**: Set `dex_flag |= init_flags` to record completion

**Bytecode Parsing Loop**

```mermaid
graph TB
    START[Start InitCache]
    CHECK{Check init_flags}
    RESIZE[Resize cache vectors]
    FOREACH[For each ClassDef]
    METHOD[For each method in class]
    CODE{Has code?}
    OPLOOP[Parse bytecode]
    EXTRACT[Extract data by opcode]
    NEXT[Next method]
    INVERT[Build inverted indices]
    ANNOT[Parse annotations]
    DONE[Set dex_flag]
    
    START --> CHECK
    CHECK -->|kOpSequence| RESIZE
    CHECK -->|kUsingString| RESIZE
    CHECK -->|kMethodInvoking| RESIZE
    CHECK -->|kMethodUsingField| RESIZE
    CHECK -->|kUsingNumber| RESIZE
    
    RESIZE --> FOREACH
    FOREACH --> METHOD
    METHOD --> CODE
    CODE -->|Yes| OPLOOP
    CODE -->|No| NEXT
    
    OPLOOP --> EXTRACT
    EXTRACT -.->|0x1a const-string| STRING[method_using_string_ids]
    EXTRACT -.->|0x52-0x6d iget/sget| FIELD[method_using_field_ids]
    EXTRACT -.->|0x6e-0x78 invoke-*| INVOKE[method_invoking_ids]
    EXTRACT -.->|const opcodes| NUMBER[method_using_numbers]
    
    EXTRACT --> NEXT
    NEXT -->|More methods| METHOD
    NEXT -->|Done| INVERT
    
    INVERT -->|kCallerMethod| CALLER[method_caller_ids]
    INVERT -->|kRwFieldMethod| RWFIELD[field_get/put_method_ids]
    
    INVERT --> ANNOT
    ANNOT -->|kClassAnnotation| CANNOT[class_annotations]
    ANNOT -->|kMethodAnnotation| MANNOT[method_annotations]
    ANNOT -->|kFieldAnnotation| FANNOT[field_annotations]
    ANNOT -->|kParamAnnotation| PANNOT[method_parameter_annotations]
    
    ANNOT --> DONE
```

**Example: Parsing String Usage**

When `kUsingString` flag is requested, the initialization loop parses bytecode for `const-string` (0x1a) and `const-string/jumbo` (0x1b) opcodes. The parsed string indices are stored in `method_using_string_ids[method_id]` for each method.

**Sources:**
- [Core/dexkit/dex_item.cpp:249-462]()
- [Core/dexkit/dex_item.cpp:298-379]() (bytecode parsing loop)
- [Core/dexkit/dex_item.cpp:381-405]() (inverted index construction)
- [Core/dexkit/dex_item.cpp:407-460]() (annotation parsing)

---

## Cross-DEX Reference Resolution

Modern Android apps split classes across multiple DEX files (`classes.dex`, `classes2.dex`, etc.). When a method in DEX A invokes a method declared in DEX B, DexKit must unify the caller data so queries can find all callers regardless of which DEX they're in.

**Cross-Reference Architecture**

```mermaid
graph TB
    subgraph "DexKit Orchestrator"
        CDM["class_declare_dex_map<br/>HashMap&lt;string_view, pair&lt;dex_id, type_idx&gt;&gt;"]
    end
    
    subgraph "DexItem A (classes.dex)"
        A_METHOD["Method: foo()<br/>Invokes Bar.baz()"]
        A_TYPE["References: Bar<br/>(not declared in A)"]
        A_CROSS["method_cross_info[foo_idx]<br/>→ {dex_id:1, method_idx:X}"]
        A_INVOKE["method_invoking_ids[foo_idx]<br/>→ [baz_local_idx]"]
    end
    
    subgraph "DexItem B (classes2.dex)"
        B_CLASS["Class: Bar<br/>(declared here)"]
        B_METHOD["Method: Bar.baz()"]
        B_CALLER["method_caller_ids[baz_idx]<br/>→ merged callers from A"]
        B_MUTEX["type_def_mutexes<br/>Thread-safe merging"]
    end
    
    CDM -->|PutDeclaredClass| B_CLASS
    A_TYPE -->|Lookup| CDM
    CDM -->|Returns| B_CLASS
    
    A_METHOD -->|NeedPutCrossRef?| A_CROSS
    A_INVOKE -->|Local reference| A_METHOD
    
    A_CROSS -->|GetTypeDefMutex| B_MUTEX
    B_MUTEX -->|Lock| B_CALLER
    A_INVOKE -->|Merge| B_CALLER
```

**Cross-Reference Process**

1. **Declaration Registry**: During `InitBaseCache()`, each `DexItem` registers its declared classes in `DexKit::class_declare_dex_map` by calling `dexkit->PutDeclaredClass(type_names[class_idx], dex_id, class_idx)` [dex_item.cpp:236-242]()

2. **Cross-Reference Detection**: During `InitCache()`, when a method references a type not declared locally (`type_def_flag[type_idx] == false`), it's marked for cross-reference resolution

3. **Cross-Reference Merging**: `PutCrossRef(put_cross_flag)` is called to merge caller/field-access data [dex_item.cpp:469-539]():
   - Looks up the declaring `DexItem` via `dexkit->GetClassDeclaredPair(type_names[type_idx])`
   - Acquires a mutex for thread-safe merging via `GetTypeDefMutex(origin_type_idx)`
   - Matches methods/fields by descriptor comparison between DexItems
   - Merges local caller/field data into the declaring `DexItem`'s caches
   - Records the cross-reference mapping in `method_cross_info[curr_method_idx]` or `field_cross_info[curr_field_idx]`

4. **Query Resolution**: When querying for callers of `Bar.baz()`, the system automatically looks in the declaring `DexItem` where all callers (including those from other DexItems) have been merged

**Thread Safety**

Cross-DEX merging uses a hash-pool of 32 mutexes (`type_def_mutexes`) to minimize lock contention [dex_item.h:257](). The mutex index is computed as `type_idx % 32` by `GetTypeDefMutex(type_idx)` [dex_item.cpp:541-543]().

**Cross-DEX Caller Merging Logic**

The `PutCrossRef()` method performs descriptor-based matching to merge caller information across DEX boundaries [dex_item.cpp:490-508](). For each method referenced but not declared locally:
- Extract local method IDs for the referenced class
- Match them with origin DEX methods by comparing descriptors
- Store cross-reference mapping: `method_cross_info[curr_idx] = {origin_dex_id, origin_idx}`
- Merge caller lists: append `curr_caller_id` to `origin_caller_id`

**Sources:**
- [Core/dexkit/dex_item.cpp:469-539]()
- [Core/dexkit/dex_item.cpp:236-242]() (class declaration registry)
- [Core/dexkit/include/dex_item.h:257]() (type_def_mutexes)
- [Core/dexkit/include/dexkit.h:94]() (class_declare_dex_map)

---

## Cache Data Structures

This section catalogs all cache data structures maintained by `DexItem`, organized by initialization requirement.

### Base Cache Structures

These are initialized immediately during `DexItem` construction:

| Field | Type | Content |
|-------|------|---------|
| `strings` | `vector<string_view>` | String constant pool (indexed by string_id) |
| `type_names` | `vector<string_view>` | Type descriptors like `"Ljava/lang/String;"` |
| `type_name_array_count` | `vector<uint8_t>` | Array dimension count for each type |
| `type_ids_map` | `flat_hash_map<string_view, uint32_t>` | Type name → type_id reverse lookup |
| `type_def_flag` | `vector<bool>` | True if type is declared in this DEX |
| `type_def_idx` | `vector<uint32_t>` | Type_id → class_def_idx mapping |
| `class_source_files` | `vector<string_view>` | Source file names (e.g., `"Main.java"`) |
| `class_access_flags` | `vector<uint32_t>` | Access flags (public, abstract, etc.) |
| `class_interface_ids` | `vector<vector<uint32_t>>` | Interface type IDs per class |
| `class_method_ids` | `vector<vector<uint32_t>>` | Method IDs per class |
| `class_field_ids` | `vector<vector<uint32_t>>` | Field IDs per class |
| `method_access_flags` | `vector<uint32_t>` | Method access flags |
| `method_codes` | `vector<const dex::Code*>` | Bytecode pointers (nullptr if native/abstract) |
| `field_access_flags` | `vector<uint32_t>` | Field access flags |
| `proto_type_list` | `vector<const dex::TypeList*>` | Parameter type lists |

### Lazy Cache Structures

These are initialized on-demand based on cache flags:

**Opcode Sequences** (flag: `kOpSequence`)
- `method_opcode_seq`: `vector<optional<vector<uint8_t>>>` - Opcode sequence for each method

**String Usage** (flag: `kUsingString`)
- `method_using_string_ids`: `vector<vector<uint32_t>>` - String IDs used by each method

**Field Usage** (flag: `kMethodUsingField`)
- `method_using_field_ids`: `vector<vector<pair<uint32_t, bool>>>` - Field accesses (field_id, is_getter)

**Method Invocations** (flag: `kMethodInvoking`)
- `method_invoking_ids`: `vector<vector<uint32_t>>` - Methods invoked by each method

**Caller Tracking** (flag: `kCallerMethod`)
- `method_caller_ids`: `vector<vector<pair<uint16_t, uint32_t>>>` - Callers of each method (dex_id, method_id)

**Field Read/Write** (flag: `kRwFieldMethod`)
- `field_get_method_ids`: `vector<vector<pair<uint16_t, uint32_t>>>` - Getters per field
- `field_put_method_ids`: `vector<vector<pair<uint16_t, uint32_t>>>` - Setters per field

**Annotations** (flags: `kClassAnnotation`, `kMethodAnnotation`, `kFieldAnnotation`, `kParamAnnotation`)
- `class_annotations`: `vector<ir::AnnotationSet*>` - Annotations per class
- `method_annotations`: `vector<ir::AnnotationSet*>` - Annotations per method
- `field_annotations`: `vector<ir::AnnotationSet*>` - Annotations per field
- `method_parameter_annotations`: `vector<vector<ir::AnnotationSet*>>` - Annotations per parameter

**Number Constants** (flag: `kUsingNumber`)
- `method_using_numbers`: `vector<vector<EncodeNumber>>` - Numeric constants used by each method

### Cross-DEX Reference Structures

These track references across DEX boundaries:

- `method_cross_info`: `vector<optional<pair<uint16_t, uint32_t>>>` - Maps local method_id to (origin_dex_id, origin_method_id)
- `field_cross_info`: `vector<optional<pair<uint16_t, uint32_t>>>` - Maps local field_id to (origin_dex_id, origin_field_id)

**Sources:**
- [Core/dexkit/include/dex_item.h:260-296]() (all cache field declarations)
- [Core/dexkit/dex_item.cpp:43-243]() (base cache initialization in InitBaseCache)
- [Core/dexkit/dex_item.cpp:268-296]() (lazy cache vector allocation in InitCache)
- [Core/dexkit/dex_item.cpp:286-288]() (method_cross_info and field_cross_info sizing)

---

## Query-Driven Cache Analysis

Before executing a query, DexKit analyzes the query matchers to determine which cache flags are required. This analysis determines the minimal set of caches needed to execute the query efficiently.

**Analysis Process**

```mermaid
graph TB
    QUERY["Query Matcher<br/>(e.g., MethodMatcher)"]
    ANALYZE["Analyze()"]
    
    subgraph "Matcher Field Inspection"
        US{"using_strings?"}
        INV{"invoke_methods?"}
        CALL{"caller_methods?"}
        UF{"using_fields?"}
        OPC{"op_codes?"}
        ANN{"annotations?"}
        DC{"declaring_class?"}
    end
    
    subgraph "Flag Accumulation"
        FLAGS["need_flags = 0"]
        F1["need_flags |= kUsingString"]
        F2["need_flags |= kMethodInvoking"]
        F3["need_flags |= kCallerMethod"]
        F4["need_flags |= kMethodUsingField"]
        F5["need_flags |= kOpSequence"]
        F6["need_flags |= kMethodAnnotation"]
        F7["need_flags |= kClassAnnotation"]
    end
    
    RESULT["AnalyzeResult<br/>{need_flags, declare_class}"]
    INIT["DexKit::InitDexCache(need_flags)"]
    
    QUERY --> ANALYZE
    ANALYZE --> US
    ANALYZE --> INV
    ANALYZE --> CALL
    ANALYZE --> UF
    ANALYZE --> OPC
    ANALYZE --> ANN
    ANALYZE --> DC
    
    US -->|"set"| F1
    INV -->|"set"| F2
    CALL -->|"set"| F3
    UF -->|"set"| F4
    OPC -->|"set"| F5
    ANN -->|"set"| F6
    DC -->|"set & recursive"| ANALYZE
    
    F1 --> FLAGS
    F2 --> FLAGS
    F3 --> FLAGS
    F4 --> FLAGS
    F5 --> FLAGS
    F6 --> FLAGS
    F7 --> FLAGS
    
    FLAGS --> RESULT
    RESULT --> INIT
```

The query analysis traverses matcher structures, accumulating required cache flags. For example:
- `MethodMatcher::using_strings` set → add `kUsingString`
- `MethodMatcher::invoke_methods` set → add `kMethodInvoking`  
- `MethodMatcher::caller_methods` set → add `kCallerMethod`
- Nested matchers (e.g., `declaring_class`) are recursively analyzed

After analysis, `DexKit::InitDexCache(need_flags)` calls `DexItem::InitCache(init_flags)` on each DexItem instance to initialize required caches [dexkit.cpp:96-118]().

**Sources:**
- [Core/dexkit/dexkit.cpp:217-218]() (FindClass: Analyze + InitDexCache)
- [Core/dexkit/dexkit.cpp:291-292]() (FindMethod: Analyze + InitDexCache)
- [Core/dexkit/dexkit.cpp:374-375]() (FindField: Analyze + InitDexCache)
- [Core/dexkit/include/analyze.h]() (AnalyzeResult structure - referenced but not shown)

---

## Performance Characteristics

**Memory Usage**

Base cache memory is proportional to DEX file size (typically 2-3x the raw DEX size). Lazy caches add additional overhead:
- `kOpSequence`: ~1 byte per opcode per method
- `kUsingString`: ~4 bytes per string reference
- `kMethodInvoking`: ~4 bytes per method invocation
- `kCallerMethod`: ~8 bytes per caller (includes dex_id)
- Annotations: Variable, depends on annotation density

**Initialization Cost**

| Cache Type | Cost | Notes |
|------------|------|-------|
| Base Cache | O(DEX size) | Linear scan of all DEX structures |
| `kOpSequence` | O(total bytecode size) | Parse all method bytecode |
| `kUsingString` | O(total bytecode size) | Parse bytecode for const-string |
| `kMethodInvoking` | O(total bytecode size) | Parse bytecode for invoke-* |
| `kCallerMethod` | O(M) where M = total methods | Invert method_invoking_ids |
| `kRwFieldMethod` | O(M) | Invert method_using_field_ids |
| Annotations | O(A) where A = annotation count | Parse annotation structures |

**Concurrency**

Cache initialization is parallelized across DEX files but sequential within each `DexItem`. Cross-DEX merging uses fine-grained locking (32-mutex hash pool) to minimize contention.

**Sources:**
- [Core/dexkit/dex_item.cpp:298-379]() (bytecode parsing complexity)
- [Core/dexkit/dex_item.cpp:381-405]() (inverted index construction)
- [Core/dexkit/include/dex_item.h:257]() (mutex pool size)

---

# Page: Search Implementation

# Search Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item.cpp](Core/dexkit/dex_item.cpp)
- [Core/dexkit/dex_item_batch_find.cpp](Core/dexkit/dex_item_batch_find.cpp)
- [Core/dexkit/dex_item_find.cpp](Core/dexkit/dex_item_find.cpp)
- [Core/dexkit/dex_item_matcher.cpp](Core/dexkit/dex_item_matcher.cpp)
- [Core/dexkit/dexkit.cpp](Core/dexkit/dexkit.cpp)
- [Core/dexkit/include/common.h](Core/dexkit/include/common.h)
- [Core/dexkit/include/dex_item.h](Core/dexkit/include/dex_item.h)
- [Core/dexkit/include/dexkit.h](Core/dexkit/include/dexkit.h)
- [Core/main.cpp](Core/main.cpp)
- [Core/third_party/thread_helper/ThreadPool.h](Core/third_party/thread_helper/ThreadPool.h)
- [Core/third_party/thread_helper/ThreadVariable.h](Core/third_party/thread_helper/ThreadVariable.h)
- [dexkit/src/main/cpp/native-bridge.cpp](dexkit/src/main/cpp/native-bridge.cpp)

</details>



This page documents the search algorithms and execution strategies used in DexKit's C++ core engine. This includes parallel query execution, advanced pattern matching algorithms (Aho-Corasick, Hungarian), and the recursive matcher evaluation engine.

For information about the cache system that supports these searches, see [Cache System](#2.2). For details on the query DSL and matchers, see [Matcher System](#3.3).

---

## Overview

DexKit's search implementation provides high-performance querying of DEX files through three key strategies:

1. **Parallel Execution**: Work is distributed across multiple threads using a ThreadPool, with each thread processing a slice of the search space
2. **Advanced Pattern Matching**: Aho-Corasick tries for multi-pattern string search and Hungarian algorithm for bipartite matching
3. **Recursive Matcher Evaluation**: Deep matcher evaluation with cross-DEX reference resolution and lazy cache utilization

The search entry points are in the `DexKit` orchestrator class ([Core/dexkit/dexkit.cpp]()), which delegates work to individual `DexItem` instances ([Core/dexkit/dex_item_find.cpp](), [Core/dexkit/dex_item_matcher.cpp]()).

---

## Parallel Search Execution

### Work Slicing Strategy

All search operations (`FindClass`, `FindMethod`, `FindField`) use a work-slicing strategy to parallelize execution. The search space is divided into fixed-size slices, and each slice is processed by a worker thread from the ThreadPool.

```mermaid
graph TB
    subgraph "DexKit Orchestrator"
        QUERY["FindMethod Query"]
        ANALYZE["Analyze Query<br/>Compute Required Caches"]
        INIT_CACHE["InitDexCache<br/>Initialize All DexItems"]
    end
    
    subgraph "DexItem 0"
        DI0_SPLIT["Split Methods into Slices<br/>slice_size = BATCH_SIZE = 5000"]
        DI0_SLICE1["Slice 1<br/>methods[0:5000]"]
        DI0_SLICE2["Slice 2<br/>methods[5000:10000]"]
        DI0_SLICEN["Slice N<br/>methods[...]"]
    end
    
    subgraph "DexItem 1"
        DI1_SPLIT["Split Methods into Slices"]
        DI1_SLICE1["Slice 1"]
        DI1_SLICE2["Slice 2"]
    end
    
    subgraph "ThreadPool"
        WORKER1["Worker Thread 1"]
        WORKER2["Worker Thread 2"]
        WORKER3["Worker Thread 3"]
        WORKERN["Worker Thread N"]
    end
    
    QUERY --> ANALYZE
    ANALYZE --> INIT_CACHE
    INIT_CACHE --> DI0_SPLIT
    INIT_CACHE --> DI1_SPLIT
    
    DI0_SPLIT --> DI0_SLICE1
    DI0_SPLIT --> DI0_SLICE2
    DI0_SPLIT --> DI0_SLICEN
    
    DI1_SPLIT --> DI1_SLICE1
    DI1_SPLIT --> DI1_SLICE2
    
    DI0_SLICE1 --> WORKER1
    DI0_SLICE2 --> WORKER2
    DI0_SLICEN --> WORKER3
    DI1_SLICE1 --> WORKERN
    DI1_SLICE2 --> WORKER1
    
    WORKER1 --> RESULTS["Aggregate Results"]
    WORKER2 --> RESULTS
    WORKER3 --> RESULTS
    WORKERN --> RESULTS
```

**Sources**: [Core/dexkit/dexkit.cpp:317-341](), [Core/dexkit/dex_item_find.cpp:53-79](), [Core/dexkit/include/dexkit.h:35]()

### FindMethod Slice Distribution

The `FindMethod` implementation in `DexItem` creates futures for parallel execution:

| Step | Component | Description |
|------|-----------|-------------|
| 1 | `DexKit::FindMethod` | Analyzes query, initializes caches, loops over all `DexItem` instances |
| 2 | `DexItem::FindMethod` (pool version) | Computes `split_count = (MethodIds.size() + BATCH_SIZE - 1) / BATCH_SIZE` |
| 3 | ThreadPool enqueue | For each slice `i`, enqueues lambda that calls `FindMethod(start=i*BATCH_SIZE, end=(i+1)*BATCH_SIZE)` |
| 4 | Worker threads | Execute slices in parallel, each calling `IsMethodMatched` for methods in their range |
| 5 | Result aggregation | Main thread collects futures, aggregates results, handles `find_first` early termination |

**Sources**: [Core/dexkit/dex_item_find.cpp:53-79](), [Core/dexkit/dex_item_find.cpp:149-188]()

### Find-First Optimization

When `query->find_first()` is true, DexKit uses a shared atomic flag to signal early termination:

```mermaid
graph LR
    THREAD1["Worker Thread 1<br/>Processing Slice 1"]
    THREAD2["Worker Thread 2<br/>Processing Slice 2"]
    THREAD3["Worker Thread 3<br/>Processing Slice 3"]
    
    FLAG["find_fist_flag<br/>(shared bool reference)"]
    
    THREAD1 -->|"Finds match<br/>Sets flag = true"| FLAG
    FLAG -->|"Checks flag<br/>before each item"| THREAD2
    FLAG -->|"Checks flag<br/>Skips remaining"| THREAD3
    
    THREAD2 -->|"Sees flag = true<br/>Returns early"| RESULTS["Early Return"]
    THREAD3 -->|"Sees flag = true<br/>Returns early"| RESULTS
```

The implementation checks `find_fist_flag` at the beginning of each loop iteration:

```cpp
// Core/dexkit/dex_item_find.cpp:161-163
for (auto method_idx = start; method_idx < end; ++method_idx) {
    if (query->find_first() && find_fist_flag) break;
    // ... continue matching
}
```

After finding results, the orchestrator calls `pool.skip_unexec_tasks()` to discard queued work:

```cpp
// Core/dexkit/dexkit.cpp:336-339
if (query->find_first()) {
    pool.skip_unexec_tasks();
    break;
}
```

**Sources**: [Core/dexkit/dex_item_find.cpp:149-188](), [Core/dexkit/dexkit.cpp:317-341](), [Core/third_party/thread_helper/ThreadPool.h:43-46]()

---

## String Matching with Aho-Corasick

### AhoCorasickDoubleArrayTrie

DexKit uses the Aho-Corasick algorithm for efficient multi-pattern string matching, particularly in batch operations (`BatchFindClassUsingStrings`, `BatchFindMethodUsingStrings`). This allows searching for multiple keywords simultaneously with `O(n + m)` complexity where `n` is the text length and `m` is the total pattern length.

```mermaid
graph TB
    subgraph "Keyword Preparation"
        MATCHERS["BatchUsingStringsMatcher[]<br/>union_key, using_strings"]
        BUILD_MAP["BuildBatchFindKeywordsMap"]
        KEYWORDS["keywords: vector&lt;string_view, bool&gt;<br/>ignore_case flag"]
        MATCH_TYPE["match_type_map<br/>string_view → StringMatchType"]
        KEYWORDS_MAP["keywords_map<br/>union_key → set&lt;keywords&gt;"]
    end
    
    subgraph "Trie Construction"
        AC_BUILDER["acdat::Builder"]
        AC_TRIE["AhoCorasickDoubleArrayTrie"]
    end
    
    subgraph "String Scanning"
        METHOD_STRINGS["method_using_string_ids<br/>String indices used by method"]
        STRING_LOOKUP["strings[idx]<br/>Actual string values"]
        PARSE_TEXT["acTrie.ParseText<br/>Returns Hit[]"]
    end
    
    subgraph "Match Verification"
        HIT["Hit: {begin, end, value}"]
        VERIFY_TYPE["Verify StringMatchType<br/>StartWith: begin==0<br/>EndWith: end==str.size<br/>Equal: both<br/>Contains: always"]
        SEARCH_SET["search_set<br/>Successfully matched keywords"]
    end
    
    subgraph "Result Collection"
        INTERSECTION["set_intersection<br/>search_set ∩ keywords_map[key]"]
        MATCH_CHECK["Match if intersection size<br/>== keywords_map[key].size"]
        RESULT["Add to find_result[union_key]"]
    end
    
    MATCHERS --> BUILD_MAP
    BUILD_MAP --> KEYWORDS
    BUILD_MAP --> MATCH_TYPE
    BUILD_MAP --> KEYWORDS_MAP
    
    KEYWORDS --> AC_BUILDER
    AC_BUILDER --> AC_TRIE
    
    METHOD_STRINGS --> STRING_LOOKUP
    STRING_LOOKUP --> PARSE_TEXT
    AC_TRIE --> PARSE_TEXT
    
    PARSE_TEXT --> HIT
    HIT --> VERIFY_TYPE
    MATCH_TYPE --> VERIFY_TYPE
    VERIFY_TYPE --> SEARCH_SET
    
    SEARCH_SET --> INTERSECTION
    KEYWORDS_MAP --> INTERSECTION
    INTERSECTION --> MATCH_CHECK
    MATCH_CHECK --> RESULT
```

**Sources**: [Core/dexkit/dexkit.cpp:456-461](), [Core/dexkit/dex_item_batch_find.cpp:24-99]()

### Match Type Verification

The Aho-Corasick trie finds all occurrences of keywords within a string, but the user may have specified more precise match types. After the trie reports a hit, DexKit verifies the match type:

```cpp
// Core/dexkit/dex_item_batch_find.cpp:52-63
auto match_type = match_type_map[hit.value];
bool match;
switch (match_type) {
    case schema::StringMatchType::Contains: match = true; break;
    case schema::StringMatchType::StartWith: match = (hit.begin == 0); break;
    case schema::StringMatchType::EndWith: match = (hit.end == str.size()); break;
    case schema::StringMatchType::Equal: match = (hit.begin == 0 && hit.end == str.size()); break;
    case schema::StringMatchType::SimilarRegex: abort();
}
```

| Match Type | Verification Logic | Example: Pattern "abc" in "xabcy" |
|------------|-------------------|-----------------------------------|
| `Contains` | Always true after hit | ✓ Match (found at position 1) |
| `StartWith` | `hit.begin == 0` | ✗ No match (begins at position 1, not 0) |
| `EndWith` | `hit.end == str.size()` | ✗ No match (ends at position 4, not 5) |
| `Equal` | Both conditions | ✗ No match |

**Sources**: [Core/dexkit/dex_item_batch_find.cpp:24-99](), [Core/dexkit/dex_item_matcher.cpp:128-149]()

### Empty String Handling

Empty strings are handled specially because they cannot be inserted into the Aho-Corasick trie:

```cpp
// Core/dexkit/dex_item_batch_find.cpp:67-72
if (match_type_map.contains("")) {
    DEXKIT_CHECK(match_type_map[""] == schema::StringMatchType::Equal);
    if (using_empty_string_count) {
        search_set.emplace("");
    }
}
```

**Sources**: [Core/dexkit/dex_item_batch_find.cpp:67-72]()

---

## Hungarian Algorithm for Bipartite Matching

### Purpose and Use Cases

The Hungarian algorithm is used when a matcher specifies a collection constraint (e.g., `FieldsMatcher`, `MethodsMatcher`, `ParametersMatcher`, `AnnotationsMatcher`). The algorithm solves the bipartite matching problem: given a set of target entities and a set of matchers, find a perfect matching where each matcher is satisfied by exactly one entity.

**Use cases**:
- `ClassMatcher.fields`: Match a class that has fields satisfying all field matchers
- `ClassMatcher.methods`: Match a class that has methods satisfying all method matchers
- `MethodMatcher.parameters`: Match a method whose parameters satisfy all parameter matchers
- `AnnotationsMatcher`: Match annotations satisfying all annotation matchers

```mermaid
graph LR
    subgraph "Target Entities<br/>(right side)"
        TARGET1["Field: age<br/>type: int"]
        TARGET2["Field: name<br/>type: String"]
        TARGET3["Field: score<br/>type: float"]
        TARGET4["Field: active<br/>type: boolean"]
    end
    
    subgraph "Matchers<br/>(left side)"
        MATCHER1["FieldMatcher<br/>name contains 'name'"]
        MATCHER2["FieldMatcher<br/>type = int"]
        MATCHER3["FieldMatcher<br/>type = boolean"]
    end
    
    MATCHER1 -->|"Matches"| TARGET2
    MATCHER2 -->|"Matches"| TARGET1
    MATCHER3 -->|"Matches"| TARGET4
    
    TARGET3 -.->|"Not matched<br/>(OK if MatchType::Contains)"| UNMATCHED["Unmatched Entity"]
```

The Hungarian algorithm ensures that:
1. Each matcher is satisfied by at least one entity
2. No entity is matched by more than one matcher (one-to-one mapping)
3. For `MatchType::Equal`, the number of matched entities equals the number of total entities (no unmatched entities)
4. For `MatchType::Contains`, unmatched entities are allowed

**Sources**: [Core/dexkit/dex_item_matcher.cpp:26-84](), [Core/dexkit/dex_item_matcher.cpp:346-376]()

### Implementation Details

The `Hungarian` template class is implemented in [Core/dexkit/dex_item_matcher.cpp:26-84]():

```cpp
template<typename T, typename U>
class Hungarian {
private:
    std::vector<U> left;      // Matchers
    std::vector<T> right;     // Target entities
    std::vector<std::vector<int8_t>> map;  // Cached match results
    std::vector<int> p;       // Matching array
    std::vector<bool> vis;    // Visited flag for DFS
    std::function<bool(T&, U&)> judge;  // Match function
    
public:
    bool dfs(int i);  // Augmenting path search
    int solve();      // Returns number of successful matches
};
```

**Matching Process**:

| Step | Description | Code Reference |
|------|-------------|----------------|
| 1. Initialize | Check if `matchers.size() > targets.size()` → fast fail | [Line 38-41]() |
| 2. Build match matrix | Lazily evaluate `judge(target, matcher)` and cache in `map[i][j]` | [Line 57]() |
| 3. Find augmenting paths | For each matcher, call `dfs(i)` to find an augmenting path | [Line 74-79]() |
| 4. Verify result | If `count != matchers.size()`, matching fails | [Line 76-78]() |
| 5. Check MatchType | If `Equal`, verify `count == targets.size()` | [Line 369-372]() |

**Example Usage** (from `IsAnnotationsMatched`):

```cpp
// Core/dexkit/dex_item_matcher.cpp:346-368
auto IsAnnotationMatched = [this](ir::Annotation *annotation, const schema::AnnotationMatcher *matcher) {
    return this->IsAnnotationMatched(annotation, matcher);
};

Hungarian<ir::Annotation *, const schema::AnnotationMatcher *> 
    hungarian(annotationSet->annotations, annotation_matches, IsAnnotationMatched);

auto count = hungarian.solve();
if (count != annotation_matches.size()) {
    return false;  // Some matchers not satisfied
}
if (matcher->match_type() == schema::MatchType::Equal) {
    if (count != annotation_set_size) {
        return false;  // Some annotations not matched
    }
}
```

**Sources**: [Core/dexkit/dex_item_matcher.cpp:26-84](), [Core/dexkit/dex_item_matcher.cpp:346-376](), [Core/dexkit/dex_item_matcher.cpp:494-532]()

---

## Matcher Evaluation Engine

### Recursive Matcher Hierarchy

The matcher evaluation engine implements a recursive descent pattern where high-level matchers delegate to lower-level matchers:

```mermaid
graph TB
    IS_CLASS["IsClassMatched<br/>type_idx, ClassMatcher"]
    
    IS_TYPE_NAME["IsTypeNameMatched<br/>StringMatcher"]
    IS_ACCESS["IsClassAccessFlagsMatched<br/>AccessFlagsMatcher"]
    IS_SOURCE["IsClassSmaliSourceMatched<br/>StringMatcher"]
    IS_SUPER["IsSuperClassMatched<br/>ClassMatcher (recursive)"]
    IS_INTERFACES["IsInterfacesMatched<br/>InterfacesMatcher"]
    IS_CLASS_ANNOT["IsClassAnnotationMatched<br/>AnnotationsMatcher"]
    IS_FIELDS["IsFieldsMatched<br/>FieldsMatcher"]
    IS_METHODS["IsMethodsMatched<br/>MethodsMatcher"]
    IS_USING_STR["IsClassUsingStringsMatched<br/>StringMatcher[]"]
    
    IS_CLASS --> IS_TYPE_NAME
    IS_CLASS --> IS_ACCESS
    IS_CLASS --> IS_SOURCE
    IS_CLASS --> IS_SUPER
    IS_CLASS --> IS_INTERFACES
    IS_CLASS --> IS_CLASS_ANNOT
    IS_CLASS --> IS_FIELDS
    IS_CLASS --> IS_METHODS
    IS_CLASS --> IS_USING_STR
    
    IS_SUPER -.->|"Recursive call"| IS_CLASS
    
    IS_FIELDS --> IS_FIELD["IsFieldMatched<br/>FieldMatcher"]
    IS_METHODS --> IS_METHOD["IsMethodMatched<br/>MethodMatcher"]
    
    IS_FIELD --> IS_FIELD_TYPE["Type: ClassMatcher (recursive)"]
    IS_FIELD --> IS_FIELD_ANNOT["AnnotationsMatcher"]
    
    IS_METHOD --> IS_DECL_CLASS["declaring_class: ClassMatcher"]
    IS_METHOD --> IS_RETURN_TYPE["return_type: ClassMatcher"]
    IS_METHOD --> IS_PARAMS["ParametersMatcher"]
    IS_METHOD --> IS_OPCODES["OpCodesMatcher"]
    IS_METHOD --> IS_INVOKE["InvokingMethodsMatched<br/>MethodsMatcher (recursive)"]
    IS_METHOD --> IS_CALLER["CallMethodsMatched<br/>MethodsMatcher (recursive)"]
    
    IS_FIELD_TYPE -.-> IS_CLASS
    IS_DECL_CLASS -.-> IS_CLASS
    IS_RETURN_TYPE -.-> IS_CLASS
    IS_INVOKE -.-> IS_METHOD
    IS_CALLER -.-> IS_METHOD
```

**Sources**: [Core/dexkit/dex_item_matcher.cpp:534-693](), [Core/dexkit/dex_item_matcher.cpp:695-891](), [Core/dexkit/dex_item_matcher.cpp:893-973]()

### Cross-DEX Reference Resolution

When matching a class, method, or field that is referenced but not declared in the current `DexItem`, the matcher engine redirects to the declaring `DexItem`:

```cpp
// Core/dexkit/dex_item_matcher.cpp:539-545
bool DexItem::IsClassMatched(uint32_t type_idx, const schema::ClassMatcher *matcher) {
    if (matcher == nullptr) {
        return true;
    }
    if (!type_def_flag[type_idx]) {
        auto declared_info = dexkit->GetClassDeclaredPair(type_names[type_idx]);
        if (declared_info.first) {
            return declared_info.first->IsClassMatched(declared_info.second, matcher);
        }
    }
    // ... continue with local matching
}
```

**Cross-DEX Resolution Flow**:

```mermaid
sequenceDiagram
    participant DI1 as DexItem 1<br/>(classes.dex)
    participant MAP as class_declare_dex_map
    participant DI2 as DexItem 2<br/>(classes2.dex)
    
    Note over DI1: Method references<br/>type "com.foo.Bar"
    DI1->>DI1: IsMethodMatched<br/>declaring_class matcher
    DI1->>DI1: Check type_def_flag[Bar]<br/>Result: false (not declared here)
    DI1->>MAP: GetClassDeclaredPair("com.foo.Bar")
    MAP-->>DI1: {DexItem 2, type_idx: 42}
    DI1->>DI2: IsClassMatched(42, matcher)
    DI2->>DI2: Check type_def_flag[42]<br/>Result: true (declared here)
    DI2->>DI2: Evaluate matcher locally
    DI2-->>DI1: Match result
    DI1-->>DI1: Continue with result
```

**Sources**: [Core/dexkit/dex_item_matcher.cpp:539-545](), [Core/dexkit/dex_item_matcher.cpp:705-711](), [Core/dexkit/dex_item_matcher.cpp:913-919]()

### Matcher Short-Circuiting

Each `Is*Matched` function returns immediately on the first failure, implementing logical AND semantics. If any sub-matcher fails, the entire match fails without evaluating remaining sub-matchers:

```cpp
// Example from IsClassMatched (Core/dexkit/dex_item_matcher.cpp:546-580)
if (!IsTypeNameMatched(type_idx, matcher->class_name())) {
    return false;
}
if (!IsClassAccessFlagsMatched(type_idx, matcher->access_flags())) {
    return false;
}
if (!IsClassSmaliSourceMatched(type_idx, matcher->source_file())) {
    return false;
}
// ... continues for all sub-matchers
```

**Sources**: [Core/dexkit/dex_item_matcher.cpp:534-580]()

### ThreadVariable Caching

The matcher engine uses `ThreadVariable` to cache parsed matcher structures per thread, avoiding redundant processing:

```cpp
// Core/dexkit/dex_item_matcher.cpp:351-358
typedef std::vector<const schema::AnnotationMatcher *> AnnotationMatcher;
auto ptr = ThreadVariable::GetThreadVariable<AnnotationMatcher>(POINT_CASE(matcher->annotations()));
if (ptr == nullptr) {
    auto vec = AnnotationMatcher();
    for (auto annotation : *matcher->annotations()) {
        vec.push_back(annotation);
    }
    ptr = ThreadVariable::SetThreadVariable<AnnotationMatcher>(POINT_CASE(matcher->annotations()), vec);
}
```

The pointer address of the FlatBuffers object (`matcher->annotations()`) serves as a unique key. This cache is thread-local and avoids locking overhead.

**Sources**: [Core/dexkit/dex_item_matcher.cpp:351-358](), [Core/third_party/thread_helper/ThreadVariable.h:34-51]()

---

## Package Filtering with PackageTrie

### Trie Construction

The `PackageTrie` enables efficient prefix-based package filtering. It stores package prefixes in a trie structure where each node represents a package component:

```mermaid
graph TB
    ROOT["Root"]
    
    COM["com"]
    ORG["org"]
    
    EXAMPLE["example"]
    ANDROID["android"]
    
    APP1["app"]
    APP2["app"]
    
    ROOT --> COM
    ROOT --> ORG
    
    COM --> EXAMPLE
    COM --> ANDROID
    
    EXAMPLE --> APP1
    ANDROID --> APP2
    
    APP1 -.->|"search_flag = 1<<1"| SEARCH_MARK1["Search Match"]
    APP2 -.->|"exclude_flag = 1<<0"| EXCLUDE_MARK1["Exclude Match"]
```

**Trie Node Structure**:
- Each node stores a map of child component → child node
- Leaf nodes are marked with flags: `search_flag` (bit 1) or `exclude_flag` (bit 0)
- Search returns bitwise OR of matched flags

**Sources**: [Core/dexkit/dexkit.cpp:807-834]()

### Package Matching Logic

For each class, DexKit queries the trie with the class's package name:

```cpp
// Core/dexkit/dex_item_find.cpp:126-130
if (query->search_packages() || query->exclude_packages()) {
    auto hit = packageTrie.search(this->type_names[class_def.class_idx], query->ignore_packages_case());
    if (query->exclude_packages() && (hit & 1)) continue;
    if (query->search_packages() && !(hit >> 1)) continue;
}
```

| Condition | Bit Check | Action |
|-----------|-----------|--------|
| Exclude packages specified | `hit & 1` (bit 0 set) | Skip this class |
| Search packages specified | `!(hit >> 1)` (bit 1 not set) | Skip this class |
| Neither specified | No check | Include this class |

**Example**:
- Search packages: `["com.example"]`
- Exclude packages: `["com.android"]`
- Class: `"com.example.app.MainActivity"` → `hit = 0b10` (search match) → Included
- Class: `"com.android.internal.Foo"` → `hit = 0b01` (exclude match) → Excluded
- Class: `"org.other.Bar"` → `hit = 0b00` (no match) → Excluded (search packages specified but no match)

**Sources**: [Core/dexkit/dex_item_find.cpp:126-130](), [Core/dexkit/dexkit.cpp:807-834]()

---

## Fast Path Optimization

### Direct Class Lookup

When a query specifies an exact class name match (e.g., `ClassMatcher.class_name` with `StringMatchType::Equal` and `ignore_case = false`), DexKit bypasses the parallel search and performs a direct lookup:

```mermaid
graph TB
    QUERY["FindMethod Query"]
    
    CHECK_EXACT["Check matcher:<br/>declaring_class.class_name<br/>match_type == Equal?<br/>ignore_case == false?"]
    
    FAST_PATH["Fast Path:<br/>GetClassDeclaredPair<br/>O(1) hash lookup"]
    SLOW_PATH["Slow Path:<br/>Parallel search<br/>across all DexItems"]
    
    DI["DexItem containing class"]
    SINGLE_CLASS["FindMethod<br/>(single class_idx)"]
    
    RESULT["Results"]
    
    QUERY --> CHECK_EXACT
    CHECK_EXACT -->|"Yes"| FAST_PATH
    CHECK_EXACT -->|"No"| SLOW_PATH
    
    FAST_PATH --> DI
    DI --> SINGLE_CLASS
    SINGLE_CLASS --> RESULT
    
    SLOW_PATH --> RESULT
```

**Code Path**:

```cpp
// Core/dexkit/dexkit.cpp:303-315
DexItem *fast_search_dex = nullptr;
if (query->matcher()) {
    auto declaring_class = query->matcher()->declaring_class();
    if (declaring_class) {
        auto class_name = declaring_class->class_name();
        if (class_name && class_name->match_type() == schema::StringMatchType::Equal && !class_name->ignore_case()) {
            auto [dex, type_idx] = GetClassDeclaredPair(class_name->value()->string_view());
            if (dex) {
                fast_search_dex = dex;
                auto res = dex->FindMethod(query, packageTrie, type_idx);
                result.insert(result.end(), res.begin(), res.end());
            }
        }
    }
}
```

This optimization avoids scanning millions of methods when the user already knows the exact class name.

**Sources**: [Core/dexkit/dexkit.cpp:226-238](), [Core/dexkit/dexkit.cpp:301-315](), [Core/dexkit/dexkit.cpp:385-397]()

---

## Performance Characteristics

### Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| **FindClass** (parallel) | `O(n/p)` | `n` = class count, `p` = thread count |
| **FindMethod** (parallel) | `O(m/p)` | `m` = method count |
| **FindField** (parallel) | `O(f/p)` | `f` = field count |
| **Aho-Corasick string search** | `O(n + m + z)` | `n` = text length, `m` = pattern length, `z` = matches |
| **Hungarian algorithm** | `O(V * E)` | `V` = matchers, `E` = entities (with caching: much faster) |
| **PackageTrie search** | `O(k)` | `k` = package depth (typically < 10) |
| **Fast path class lookup** | `O(1)` | Hash table lookup in `class_declare_dex_map` |

**Sources**: [Core/dexkit/dex_item_find.cpp](), [Core/dexkit/dex_item_matcher.cpp](), [Core/dexkit/dex_item_batch_find.cpp]()

### Memory Usage

| Component | Memory | Notes |
|-----------|--------|-------|
| **ThreadPool** | `O(p)` | Fixed overhead per worker thread |
| **Work slices** | `O(n/s)` | Slice size `s` = 5000 (BATCH_SIZE) |
| **ThreadVariable cache** | `O(p * u)` | `u` = unique matchers per thread |
| **Aho-Corasick trie** | `O(m)` | `m` = total pattern characters |
| **Hungarian match matrix** | `O(V * E)` | Lazily populated, cached as `int8_t` |
| **Results buffer** | `O(r)` | `r` = result count |

**Sources**: [Core/dexkit/include/dexkit.h:35](), [Core/third_party/thread_helper/ThreadPool.h](), [Core/third_party/thread_helper/ThreadVariable.h]()

---

## Summary

The search implementation combines multiple advanced techniques:

1. **Parallel Execution**: ThreadPool with work slicing distributes load across CPU cores
2. **Aho-Corasick**: Multi-pattern string matching accelerates batch operations
3. **Hungarian Algorithm**: Ensures collection matchers are satisfied via bipartite matching
4. **Recursive Matchers**: Deep evaluation with cross-DEX reference resolution
5. **Fast Paths**: Direct class lookup bypasses full scans when possible
6. **ThreadVariable**: Thread-local caching eliminates redundant matcher parsing

These strategies enable DexKit to search through multi-DEX APKs with millions of methods in seconds.

**Sources**: [Core/dexkit/dexkit.cpp](), [Core/dexkit/dex_item.cpp](), [Core/dexkit/dex_item_find.cpp](), [Core/dexkit/dex_item_matcher.cpp](), [Core/dexkit/dex_item_batch_find.cpp](), [Core/third_party/thread_helper/ThreadPool.h](), [Core/third_party/thread_helper/ThreadVariable.h]()

---

# Page: Thread Pool and Concurrency

# Thread Pool and Concurrency

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/dex_item_batch_find.cpp](Core/dexkit/dex_item_batch_find.cpp)
- [Core/dexkit/dex_item_find.cpp](Core/dexkit/dex_item_find.cpp)
- [Core/dexkit/include/common.h](Core/dexkit/include/common.h)
- [Core/third_party/thread_helper/ThreadPool.h](Core/third_party/thread_helper/ThreadPool.h)
- [Core/third_party/thread_helper/ThreadVariable.h](Core/third_party/thread_helper/ThreadVariable.h)

</details>



The native C++ core engine implements a sophisticated parallel processing architecture using a custom thread pool and thread-local storage system. This enables efficient utilization of multiple CPU cores for DEX file analysis, search operations, and cache initialization. The thread pool coordinates with the `DexKit` orchestrator and individual `DexItem` parsers to distribute work across available hardware threads.

## Thread Pool Architecture

DexKit's thread pool implementation is based on a worker-thread model where a fixed number of threads process tasks from a shared queue. The `ThreadPool` class is located in [Core/third_party/thread_helper/ThreadPool.h]() and uses `std::queue<std::function<void()>>` to store pending tasks, with `std::condition_variable` for efficient worker signaling.

```mermaid
classDiagram
    class ThreadPool {
        -vector~thread~ workers
        -queue~function_void~ tasks
        -mutex queue_mutex
        -condition_variable condition
        -bool stop
        -bool _skip_unexec_tasks
        -vector~thread_id~ _thread_ids
        -atomic~int~ ready_tasks
        +ThreadPool(size_t threads)
        +enqueue(F f, Args args) future
        +skip_unexec_tasks()
        +~ThreadPool()
    }
    
    class ThreadVariable {
        +SetSharedVariable(key, arg)
        +GetSharedVariable(key)
        +SetThreadVariable(key, arg)
        +GetThreadVariable(key)
        +InitThreadVariableMap()
        +ClearThreadVariables(thread_ids)
    }
    
    ThreadPool ..> ThreadVariable : initializes per thread
    ThreadPool ..> ThreadVariable : clears on destruction
```

**Diagram: ThreadPool and ThreadVariable Integration**

Sources: [Core/third_party/thread_helper/ThreadPool.h:35-142]()

The `ThreadPool` class manages worker threads and task execution with the following key members:

- **`std::vector<std::thread> workers`**: Fixed pool of worker threads created at construction
- **`std::queue<std::function<void()>> tasks`**: Task queue holding packaged functions
- **`std::mutex queue_mutex`**: Protects access to the `tasks` queue and `stop` flag
- **`std::condition_variable condition`**: Signals workers when new tasks are available
- **`bool _skip_unexec_tasks`**: Flag to abort pending tasks during early termination
- **`std::atomic<int> ready_tasks`**: Counter for initialization synchronization barrier
- **`std::vector<std::thread::id> _thread_ids`**: Tracks thread IDs for ThreadVariable cleanup

Core interface methods:

- **`ThreadPool(size_t threads)`**: Constructs pool with specified thread count, initializes `ThreadVariable::InitThreadVariableMap()` for each worker
- **`enqueue(F&& f, Args&&... args) -> std::future<return_type>`**: Wraps callable in `std::packaged_task`, enqueues, notifies one worker, returns future
- **`skip_unexec_tasks()`**: Sets `_skip_unexec_tasks = true` to make pending tasks return default values immediately
- **`~ThreadPool()`**: Sets `stop = true`, notifies all workers, joins threads, calls `ThreadVariable::ClearThreadVariables(_thread_ids)`

Sources: [Core/third_party/thread_helper/ThreadPool.h:35-142]()

### Worker Thread Lifecycle

Worker threads in the thread pool follow a specific lifecycle with atomic synchronization to ensure all threads are initialized before processing begins:

```mermaid
stateDiagram-v2
    [*] --> ThreadCreated
    ThreadCreated --> RegisterThreadID : lock(thread_ids_mutex)
    RegisterThreadID --> InitThreadVariable : ThreadVariable::InitThreadVariableMap()
    InitThreadVariable --> IncrementReadyTasks : ready_tasks++
    IncrementReadyTasks --> SpinWait : while(ready_tasks != threads)
    SpinWait --> WaitForTask : condition.wait()
    WaitForTask --> ExecuteTask : !tasks.empty()
    ExecuteTask --> WaitForTask : task completed
    WaitForTask --> [*] : stop && tasks.empty()
```

**Diagram: Worker Thread Lifecycle**

Sources: [Core/third_party/thread_helper/ThreadPool.h:66-96]()

The initialization sequence ensures deterministic startup:

1. **Thread registration**: Acquire `thread_ids_mutex`, append `std::this_thread::get_id()` to `_thread_ids` vector
2. **ThreadVariable setup**: Call `ThreadVariable::InitThreadVariableMap()` to initialize per-thread hash map
3. **Atomic increment**: Increment `ready_tasks` (atomic counter) to signal readiness
4. **Busy-wait barrier**: Spin via `std::this_thread::yield()` until `ready_tasks == threads` (all threads ready)
5. **Main loop**: Wait on `condition` variable, pop task from `tasks` queue under `queue_mutex`, execute task
6. **Termination**: Exit when `stop == true` and `tasks.empty()`

### Task Queue and Synchronization

The task queue uses mutex protection and condition variables for synchronization:

```mermaid
sequenceDiagram
    participant Client
    participant ThreadPool
    participant queue_mutex
    participant condition
    participant WorkerThread

    Client->>ThreadPool: enqueue(task)
    ThreadPool->>queue_mutex: unique_lock
    ThreadPool->>ThreadPool: tasks.emplace(packaged_task)
    ThreadPool->>queue_mutex: unlock
    ThreadPool->>condition: notify_one()
    condition-->>WorkerThread: Wake up
    WorkerThread->>queue_mutex: unique_lock
    WorkerThread->>WorkerThread: condition.wait() until !tasks.empty()
    WorkerThread->>ThreadPool: task = move(tasks.front())
    WorkerThread->>ThreadPool: tasks.pop()
    WorkerThread->>queue_mutex: unlock
    WorkerThread->>WorkerThread: task() executes packaged_task
```

**Diagram: Task Queue Synchronization**

Sources: [Core/third_party/thread_helper/ThreadPool.h:99-129](), [Core/third_party/thread_helper/ThreadPool.h:80-93]()

The `enqueue` method wraps the user function and arguments in a `std::packaged_task`, stores it in the `tasks` queue (a `std::queue<std::function<void()>>`), and returns the associated `std::future`. The `_skip_unexec_tasks` flag allows early termination—when set, enqueued tasks immediately return default values without executing.

## Thread-Local Storage System

DexKit implements a thread-local storage system via the `ThreadVariable` class in [Core/third_party/thread_helper/ThreadVariable.h](), which provides two storage scopes:

1. **Thread-local variables**: Isolated per worker thread, stored in `_thread_variables[std::thread::id]`
2. **Shared variables**: Global across all threads, stored in `_shared_variables`

```mermaid
classDiagram
    class ThreadVariable {
        +SetSharedVariable~T~(key, arg) shared_ptr~T~
        +GetSharedVariable~T~(key) shared_ptr~T~
        +SetThreadVariable~T~(key, arg) shared_ptr~T~
        +GetThreadVariable~T~(key) shared_ptr~T~
        +InitThreadVariableMap()
        +ClearThreadVariables(thread_ids)
    }
    
    class Storage {
        <<static>>
        -mutex _lock
        -mutex _shared_lock
        -flat_hash_map~thread_id_MapT~ _thread_variables
        -MapT _shared_variables
    }
    
    class MapT {
        <<typedef>>
        flat_hash_map~uint32_shared_ptr_void~
    }
    
    ThreadVariable --> Storage : uses
    Storage --> MapT : contains
```

**Diagram: ThreadVariable Storage Architecture**

Sources: [Core/third_party/thread_helper/ThreadVariable.h:14-83]()

This system caches compiled matchers, Aho-Corasick tries, and temporary processing data. The implementation supports configurable hash map types via `THREAD_VARIABLE_MAP_TYPE` macro:

| `THREAD_VARIABLE_MAP_TYPE` | Map Type | Implementation |
|----------------------------|----------|----------------|
| 1 | `phmap::parallel_flat_hash_map` | Lock-free parallel map with 4 internal shards, uses `std::shared_mutex` |
| 2 | `phmap::flat_hash_map` | **Default** - Open-addressing hash map with quadratic probing |
| 3 | `phmap::node_hash_map` | Separate chaining hash map with stable pointers to elements |

Sources: [Core/third_party/thread_helper/ThreadVariable.h:9-80]()

### Storage Architecture Details

The internal storage structure uses type-erased `std::shared_ptr<void>` with safe type casting:

```cpp
// Thread-local storage: thread_id -> (key -> value)
inline static phmap::flat_hash_map<std::thread::id, MapT> _thread_variables;

// Shared storage: key -> value
inline static MapT _shared_variables;
```

| Storage Type | Data Structure | Access Pattern | Synchronization |
|-------------|----------------|----------------|-----------------|
| **Thread Variables** | `_thread_variables[std::thread::id][uint32_t key]` | Write once per thread, read many | `std::mutex _lock` guards map modifications |
| **Shared Variables** | `_shared_variables[uint32_t key]` | Write once, read from all threads | `std::mutex _shared_lock` guards all access |

Type safety mechanism:
- **Storage**: Values stored as `std::shared_ptr<void>` for type erasure
- **Retrieval**: `GetSharedVariable<T>()` performs `reinterpret_cast<std::shared_ptr<T>*>(&shared_ptr)` dereference
- **Safety**: Caller responsible for using correct type `T` matching original `SetSharedVariable<T>()`

Sources: [Core/third_party/thread_helper/ThreadVariable.h:66-83](), [Core/third_party/thread_helper/ThreadVariable.h:17-32](), [Core/third_party/thread_helper/ThreadVariable.h:34-51]()

### ThreadVariable Lifecycle

Worker threads follow this lifecycle for thread-local storage:

1. **Initialization** (in worker lambda): `ThreadVariable::InitThreadVariableMap()` called at [Core/third_party/thread_helper/ThreadPool.h:75]()
   - Acquires `_lock`, inserts `_thread_variables[std::this_thread::get_id()] = {}`
   
2. **Usage** (during task execution): `SetThreadVariable<T>()` / `GetThreadVariable<T>()`
   - Stores/retrieves data specific to current thread
   
3. **Cleanup** (in destructor): `ThreadVariable::ClearThreadVariables(_thread_ids)` called at [Core/third_party/thread_helper/ThreadPool.h:140]()
   - Acquires `_lock`, iterates `_thread_ids` vector, calls `.clear()` on each thread's map

Sources: [Core/third_party/thread_helper/ThreadVariable.h:53-64](), [Core/third_party/thread_helper/ThreadPool.h:75](), [Core/third_party/thread_helper/ThreadPool.h:140]()

## DexKit Concurrency Implementation

DexKit uses the thread pool for several key operations, particularly when searching DEX files. The concurrency model follows a "divide and conquer" approach, where large tasks are divided into smaller chunks for parallel processing.

```mermaid
graph TD
    subgraph "Concurrency Model"
        A["DexKit::FindClass/Method/Field"] --> B["Split work into chunks"]
        B --> C["Process chunks in parallel using thread pool"]
        C --> D["Collect and merge results"]
        
        E["DexItem::InitCache"] --> F["Parallel initialization of cache"]
        
        G["DexKit::AddImage"] --> H["Parallel DEX processing"]
    end
```

**Diagram: DexKit Concurrency Model**

Sources: [Core/dexkit/dexkit.cpp:156-211](), [Core/dexkit/dex_item_find.cpp:25-50]()

### Parallel Search Implementation

The search operations (`FindClass`, `FindMethod`, `FindField`) use `ThreadPool` to process multiple DEX segments in parallel. Each `DexItem` divides its data into slices and enqueues tasks that process index ranges:

```mermaid
sequenceDiagram
    participant Client
    participant DexKit
    participant DexItem
    participant ThreadPool
    participant Worker1
    participant Worker2

    Client->>DexKit: FindClass(query)
    DexKit->>DexKit: InitDexCache(flags)
    
    DexKit->>DexItem: FindClass(query, pool, slice_size, find_first_flag)
    DexItem->>DexItem: split_count = (reader.ClassDefs().size() + slice_size - 1) / slice_size
    DexItem->>DexItem: futures.reserve(split_count)
    
    loop i = 0 to split_count-1
        DexItem->>ThreadPool: futures.emplace_back(pool.enqueue([this, query, &in_class_set, &packageTrie, i, slice_size, &find_first_flag]))
        ThreadPool->>Worker1: Lambda executes: FindClass(query, in_class_set, packageTrie, 0, slice_size, find_first_flag)
        ThreadPool->>Worker2: Lambda executes: FindClass(query, in_class_set, packageTrie, slice_size, 2*slice_size, find_first_flag)
    end
    
    Worker1->>Worker1: for (i = start; i < end; ++i) check class_def[i]
    Worker2->>Worker2: for (i = start; i < end; ++i) check class_def[i]
    
    Worker1-->>DexItem: return vector<ClassBean>
    Worker2-->>DexItem: return vector<ClassBean>
    
    DexItem->>DexItem: return futures (vector of future objects)
    
    DexKit->>DexKit: for each future: results.push_back(future.get())
    DexKit->>DexKit: Aggregate all DexItem results
    DexKit-->>Client: vector<ClassMeta>
```

**Diagram: Parallel Search Work Distribution in DexItem::FindClass**

Sources: [Core/dexkit/dex_item_find.cpp:25-51](), [Core/dexkit/dex_item_find.cpp:111-147]()

The parallel search pattern follows these steps:

1. **Task Creation**: `DexItem::FindClass(ThreadPool& pool, uint32_t slice_size)` creates lambda tasks capturing `[this, query, &in_class_set, &packageTrie, i, slice_size, &find_first_flag]`
2. **Enqueue**: Each task is submitted via `pool.enqueue()`, returning `std::future<std::vector<ClassBean>>`
3. **Return Type**: Method returns `std::vector<std::future<std::vector<ClassBean>>>` containing all futures
4. **Worker Execution**: Lambda calls `FindClass(query, in_class_set, packageTrie, start, end, find_first_flag)` with specific index range
5. **Range Processing**: Worker iterates `for (auto i = start; i < end; ++i)` over `reader.ClassDefs()[i]`
6. **Result Collection**: Main thread calls `future.get()` on each element to retrieve `std::vector<ClassBean>`
7. **Aggregation**: Results from all futures are merged into single result set

The same pattern applies to `FindMethod` (processing `MethodIds()`) and `FindField` (processing `FieldIds()`), with corresponding Bean types (`MethodBean`, `FieldBean`).

Sources: [Core/dexkit/dex_item_find.cpp:25-51](), [Core/dexkit/dex_item_find.cpp:53-80](), [Core/dexkit/dex_item_find.cpp:82-109](), [Core/dexkit/dex_item_find.cpp:111-147]()

### Work Distribution Strategy

DexKit implements work slicing to distribute search operations across the thread pool. Each `DexItem::FindClass/FindMethod/FindField` method calculates `split_count` and divides its data into slices for parallel processing:

| Operation Type | Data Source | Division Formula | Worker Task | Implementation |
|----------------|-------------|------------------|-------------|----------------|
| Class Search | `reader.ClassDefs()` | `split_count = (ClassDefs().size() + slice_size - 1) / slice_size` | `FindClass(query, in_class_set, packageTrie, i*slice_size, min((i+1)*slice_size, size), find_first_flag)` | [Core/dexkit/dex_item_find.cpp:25-51]() |
| Method Search | `reader.MethodIds()` | `split_count = (MethodIds().size() + slice_size - 1) / slice_size` | `FindMethod(query, in_class_set, in_method_set, packageTrie, i*slice_size, min((i+1)*slice_size, size), find_first_flag)` | [Core/dexkit/dex_item_find.cpp:53-80]() |
| Field Search | `reader.FieldIds()` | `split_count = (FieldIds().size() + slice_size - 1) / slice_size` | `FindField(query, in_class_set, in_field_set, packageTrie, i*slice_size, min((i+1)*slice_size, size), find_first_flag)` | [Core/dexkit/dex_item_find.cpp:82-109]() |
| Batch Find Class | `type_names` vector | One task per `DexItem` | `BatchFindClassUsingStrings(query, acTrie, keywords_map, match_type_map, in_class_set, packageTrie)` | [Core/dexkit/dex_item_batch_find.cpp:24-99]() |
| Batch Find Method | `class_method_ids` map | One task per `DexItem` | `BatchFindMethodUsingStrings(query, acTrie, keywords_map, match_type_map, in_class_set, in_method_set, packageTrie)` | [Core/dexkit/dex_item_batch_find.cpp:101-180]() |

Sources: [Core/dexkit/dex_item_find.cpp:25-109](), [Core/dexkit/dex_item_batch_find.cpp:24-180]()

#### Work Slicing Parameters

The work slicing strategy is controlled by two key parameters:

- **`slice_size`** (uint32_t): Maximum number of items processed per worker task
  - If `slice_size > 0`: Array is divided into `(array_size + slice_size - 1) / slice_size` chunks
  - If `slice_size == 0`: Entire array processed in single task (`split_count = 1`)
  - Each worker processes range `[i * slice_size, min((i+1) * slice_size, array_size))`
  
- **`_thread_num`**: Number of worker threads in `ThreadPool` (set at `DexKit` initialization)
  - Controls maximum parallel tasks that can execute simultaneously
  - Default construction uses `std::thread::hardware_concurrency()` to match CPU cores

The slicing formula `(size + slice_size - 1) / slice_size` implements ceiling division, ensuring all items are covered even when `size % slice_size != 0`.

Sources: [Core/dexkit/dex_item_find.cpp:36-41](), [Core/dexkit/dex_item_find.cpp:64-70](), [Core/dexkit/dex_item_find.cpp:93-99]()

### Early Termination Optimization

When `query->find_first() == true`, DexKit uses a shared boolean flag passed by reference to all worker tasks for early termination:

```mermaid
sequenceDiagram
    participant DexKit
    participant DexItem
    participant ThreadPool
    participant Worker1
    participant Worker2
    
    DexKit->>DexKit: bool find_first_flag = false
    DexKit->>DexItem: FindClass(query, pool, slice_size, find_first_flag)
    
    loop i = 0 to split_count-1
        DexItem->>ThreadPool: enqueue([&find_first_flag] lambda)
    end
    
    ThreadPool->>Worker1: Execute task 0
    ThreadPool->>Worker2: Execute task 1
    
    Worker1->>Worker1: for (i=start; i<end; ++i)
    Worker1->>Worker1: if (query->find_first() && find_first_flag) break
    Worker1->>Worker1: IsClassMatched(class_def[i])
    Worker1->>Worker1: Match found! find_first_flag = true; break
    
    Worker2->>Worker2: for (i=start; i<end; ++i)
    Worker2->>Worker2: if (query->find_first() && find_first_flag) break
    Worker2->>Worker2: Reads find_first_flag == true
    Worker2->>Worker2: Break early, partial results
    
    DexKit->>ThreadPool: skip_unexec_tasks()
    ThreadPool->>ThreadPool: _skip_unexec_tasks = true
    
    Note over ThreadPool: Pending tasks return default values
```

**Diagram: Early Termination with find_first_flag Synchronization**

Sources: [Core/dexkit/dex_item_find.cpp:118-139](), [Core/dexkit/dex_item_find.cpp:162-178]()

The early termination mechanism operates as follows:

1. **Shared Flag Creation**: `bool& find_first_flag` declared in calling scope, captured by reference `[&find_first_flag]` in all worker lambdas
   
2. **Loop Guard Check**: Each iteration checks `if (query->find_first() && find_first_flag) break` at [Core/dexkit/dex_item_find.cpp:123](), [Core/dexkit/dex_item_find.cpp:162](), [Core/dexkit/dex_item_find.cpp:203]()
   
3. **Flag Set on Match**: When `IsClassMatched(class_def.class_idx, query->matcher())` returns true, worker sets `find_first_flag = true` and breaks at [Core/dexkit/dex_item_find.cpp:135]()
   
4. **Propagation**: Other executing workers read `find_first_flag == true` on next loop iteration and break early
   
5. **Abort Pending Tasks**: Main thread calls `pool.skip_unexec_tasks()` to set `ThreadPool::_skip_unexec_tasks = true`
   
6. **Early Return**: Unstarted tasks check `if (this->_skip_unexec_tasks)` in packaged_task wrapper and return default-constructed `return_type()` at [Core/third_party/thread_helper/ThreadPool.h:106-109]()

**Non-Atomic Behavior**: The `find_first_flag` is a plain `bool`, not `std::atomic<bool>`. This allows race conditions where multiple workers may find matches before reading the flag, potentially returning 1-2 results instead of exactly 1. This is acceptable for performance—the goal is "find quickly" rather than "find exactly one".

Sources: [Core/dexkit/dex_item_find.cpp:123-138](), [Core/dexkit/dex_item_find.cpp:162-178](), [Core/dexkit/dex_item_find.cpp:203-219](), [Core/third_party/thread_helper/ThreadPool.h:106-109]()

## Synchronization and Thread Safety

DexKit uses multiple synchronization mechanisms to ensure thread safety during parallel execution:

### Mutex Protection Strategy

DexKit employs a hierarchical mutex strategy to protect shared resources:

| Mutex | Scope | Protected Resource | Locking Points |
|-------|-------|-------------------|----------------|
| `DexKit::_mutex` | DexKit instance | `dex_items` vector during modification | Locked when adding DEX files via `AddImage()` |
| `DexKit::_put_class_mutex` | DexKit instance | `class_declare_dex_map` during writes | Locked in `PutDeclaredClass()` for cross-DEX class tracking |
| `DexItem::type_def_mutexes[32]` | DexItem instance | Cross-DEX method/field reference updates | Locked via `GetTypeDefMutex(type_idx % 32)` in `PutCrossRef()` |
| `ThreadPool::queue_mutex` | ThreadPool instance | `tasks` queue, `stop` flag | Locked in `enqueue()` and worker `condition.wait()` |
| `ThreadPool::thread_ids_mutex` | ThreadPool instance | `_thread_ids` vector | Locked when workers append `std::this_thread::get_id()` |
| `ThreadVariable::_lock` | Static (global) | `_thread_variables` map | Locked in `InitThreadVariableMap()`, `SetThreadVariable()`, `ClearThreadVariables()` |
| `ThreadVariable::_shared_lock` | Static (global) | `_shared_variables` map | Locked in `SetSharedVariable()`, `GetSharedVariable()` |

Sources: [Core/third_party/thread_helper/ThreadPool.h:50-62](), [Core/third_party/thread_helper/ThreadVariable.h:67-68]()

#### Distributed Locking for Cross-DEX References

The `DexItem::type_def_mutexes[32]` array implements distributed locking to reduce contention:

```mermaid
graph TB
    subgraph "DexItem Mutex Array"
        M0["mutex[0]"]
        M1["mutex[1]"]
        M2["mutex[2]"]
        MDOT["..."]
        M31["mutex[31]"]
    end
    
    subgraph "Type Index Mapping"
        T0["type_idx % 32 == 0"] --> M0
        T1["type_idx % 32 == 1"] --> M1
        T2["type_idx % 32 == 2"] --> M2
        T31["type_idx % 32 == 31"] --> M31
    end
    
    subgraph "Worker Threads"
        W1["Worker 1: PutCrossRef(type_idx=100)"]
        W2["Worker 2: PutCrossRef(type_idx=200)"]
        W3["Worker 3: PutCrossRef(type_idx=101)"]
    end
    
    W1 --> T0
    W2 --> T2
    W3 --> T1
```

**Diagram: Distributed Locking via type_def_mutexes Array**

The modulo hashing `GetTypeDefMutex(type_idx % 32)` distributes lock contention across 32 mutexes. Workers updating different type indices likely acquire different mutexes, enabling parallel cross-DEX reference updates.

Sources: [Core/dexkit/include/dex_item.h:257]()

### Cross-Reference Synchronization

`DexItem` manages cross-references between DEX files using `PutCrossRef()` with distributed mutex protection:

```mermaid
sequenceDiagram
    participant Worker1
    participant Worker2
    participant TypeDefMutex
    participant OriginDex
    participant CurrentDex

    Worker1->>TypeDefMutex: GetTypeDefMutex(method.class_idx % 32)
    Worker1->>TypeDefMutex: lock()
    Worker1->>CurrentDex: method_cross_info[method_idx] = {origin_dex_id, origin_method_idx}
    Worker1->>OriginDex: Append current method's callers to origin method's caller_ids
    Worker1->>TypeDefMutex: unlock()
    
    Worker2->>TypeDefMutex: GetTypeDefMutex(different_class_idx % 32)
    Worker2->>TypeDefMutex: lock() (different mutex, parallel execution)
    Worker2->>Worker2: Process different type concurrently
    Worker2->>TypeDefMutex: unlock()
```

**Diagram: Cross-Reference Update Synchronization**

The `PutCrossRef()` mechanism:
1. **Mutex Selection**: `GetTypeDefMutex(method_def.class_idx % 32)` determines which mutex to lock
2. **Cross-Info Storage**: `method_cross_info[method_idx] = {dex_id, origin_method_idx}` records that method is declared in different DEX
3. **Caller Aggregation**: Merges method caller relationships from current DEX into origin DEX's `method_caller_ids`
4. **Field Cross-Refs**: Similar pattern for `field_cross_info` and `field_get_ids`/`field_put_ids`

Sources: [Core/dexkit/dex_item.cpp:466-545]()

## Thread Pool Usage in Core Operations

The thread pool is used throughout DexKit for various parallel operations:

### Cross-Reference Management

`DexItem` manages cross-references between multiple DEX files using distributed locking:

```mermaid
sequenceDiagram
    participant Thread1
    participant Thread2  
    participant TypeDefMutex
    participant OriginDex
    participant CurrentDex

    Thread1->>TypeDefMutex: GetTypeDefMutex(type_idx % 32)
    Thread1->>TypeDefMutex: lock()
    Thread1->>CurrentDex: method_cross_info[method_idx] = {origin_dex_id, origin_method_idx}
    Thread1->>OriginDex: Merge caller_ids from current to origin
    Thread1->>TypeDefMutex: unlock()
    
    Thread2->>TypeDefMutex: GetTypeDefMutex(different_type % 32)  
    Thread2->>TypeDefMutex: lock() (different mutex, no contention)
    Thread2->>Thread2: Process different type concurrently
    Thread2->>TypeDefMutex: unlock()
```

**Diagram: Cross-Reference Synchronization**

Key mechanisms:
- **`PutCrossRef()`**: Updates method/field cross-references with distributed mutex protection  
- **`GetTypeDefMutex()`**: Maps `type_idx % 32` to specific mutex in the array
- **Cross-info tracking**: `method_cross_info` and `field_cross_info` vectors store cross-DEX mappings
- **Caller merging**: Aggregates method caller relationships across DEX boundaries

Sources: [Core/dexkit/dex_item.cpp:472-542](), [Core/dexkit/dex_item.cpp:544-546]()

The thread pool system is central to DexKit's performance, allowing it to utilize all available CPU cores for DEX file analysis and search operations.

Sources: [Core/dexkit/dexkit.cpp:73-81](), [Core/dexkit/dexkit.cpp:189-196](), [Core/dexkit/dexkit.cpp:267-276](), [Core/dexkit/dexkit.cpp:350-359](), [Core/dexkit/dexkit.cpp:422-429]()

---

# Page: FlatBuffers Schema and Serialization

# FlatBuffers Schema and Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/dexkit/beans.cpp](Core/dexkit/beans.cpp)
- [Core/dexkit/include/beans.h](Core/dexkit/include/beans.h)
- [Core/dexkit/include/schema/matchers_generated.h](Core/dexkit/include/schema/matchers_generated.h)
- [Core/dexkit/include/schema/results_generated.h](Core/dexkit/include/schema/results_generated.h)
- [dexkit/src/main/java/org/luckypray/dexkit/schema/AnnotationElementsMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/schema/AnnotationElementsMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/schema/AnnotationMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/schema/AnnotationMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/schema/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/schema/MethodMatcher.kt)
- [schema/fbs/matchers.fbs](schema/fbs/matchers.fbs)
- [schema/fbs/results.fbs](schema/fbs/results.fbs)

</details>



This document covers DexKit's use of FlatBuffers for efficient binary serialization between the Java/Kotlin API layer and the C++ native engine. The FlatBuffers schema defines the structured data formats for query matchers (input) and result metadata (output), enabling zero-copy deserialization and cross-language compatibility.

For information about the Java/Kotlin API that consumes these serialized structures, see [Java/Kotlin API](#3). For details about the C++ engine that produces the serialized results, see [Native Core Engine](#2).

## Schema Architecture Overview

DexKit's FlatBuffers implementation consists of two primary schema categories that facilitate bidirectional communication between language boundaries:

**Schema Architecture**
```mermaid
graph TB
    subgraph "Java/Kotlin Layer"
        JavaAPI["DexKitBridge API"]
        JavaMatchers["Matcher Objects<br/>ClassMatcher, MethodMatcher, etc"]
        JavaResults["Result Objects<br/>ClassData, MethodData, etc"]
    end
    
    subgraph "FlatBuffers Serialization"
        MatcherSchema["Matcher Schema<br/>matchers.fbs"]
        ResultSchema["Result Schema<br/>results.fbs"]
        FBSerialization["FlatBufferBuilder<br/>Binary Serialization"]
        FBDeserialization["FlatBuffer Tables<br/>Zero-copy Access"]
    end
    
    subgraph "C++ Native Layer"
        NativeEngine["DexKit Engine"]
        CppBeans["Bean Classes<br/>ClassBean, MethodBean, etc"]
        CppGenerated["Generated Headers<br/>*_generated.h"]
    end
    
    JavaAPI --> JavaMatchers
    JavaMatchers --> FBSerialization
    FBSerialization --> MatcherSchema
    MatcherSchema --> CppGenerated
    CppGenerated --> NativeEngine
    
    NativeEngine --> CppBeans
    CppBeans --> ResultSchema
    ResultSchema --> FBDeserialization
    FBDeserialization --> JavaResults
    JavaResults --> JavaAPI
    
    style MatcherSchema fill:#e1f5fe
    style ResultSchema fill:#f3e5f5
    style FBSerialization fill:#fff3e0
```

Sources: [schema/fbs/matchers.fbs:1-164](), [schema/fbs/results.fbs:1-125](), [Core/dexkit/include/beans.h:21-167]()

## Matcher Schema Structure

The matcher schema defines query input structures used to specify search criteria for DEX analysis. The schema supports complex nested queries with polymorphic union types.

**Matcher Schema Hierarchy**
```mermaid
graph TB
    subgraph "Core Matchers"
        StringMatcher["StringMatcher<br/>value, match_type, ignore_case"]
        AccessFlagsMatcher["AccessFlagsMatcher<br/>flags, match_type"]
        OpCodesMatcher["OpCodesMatcher<br/>op_codes, match_type, count"]
    end
    
    subgraph "Entity Matchers"
        ClassMatcher["ClassMatcher<br/>name, access_flags, super_class"]
        MethodMatcher["MethodMatcher<br/>name, declaring_class, return_type"]
        FieldMatcher["FieldMatcher<br/>name, declaring_class, type_class"]
    end
    
    subgraph "Collection Matchers"
        MethodsMatcher["MethodsMatcher<br/>methods[], match_type, count"]
        FieldsMatcher["FieldsMatcher<br/>fields[], match_type, count"]
        InterfacesMatcher["InterfacesMatcher<br/>interfaces[], match_type"]
    end
    
    subgraph "Annotation Matchers"
        AnnotationMatcher["AnnotationMatcher<br/>type, elements, policy"]
        AnnotationElementMatcher["AnnotationElementMatcher<br/>name, value"]
        AnnotationEncodeArrayMatcher["AnnotationEncodeArrayMatcher<br/>values[], match_type"]
    end
    
    subgraph "Union Types"
        AnnotationEncodeValueMatcher["AnnotationEncodeValueMatcher<br/>union of 16 value types"]
        Number["Number<br/>union of numeric types"]
    end
    
    ClassMatcher --> StringMatcher
    ClassMatcher --> AccessFlagsMatcher
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> InterfacesMatcher
    
    MethodMatcher --> StringMatcher
    MethodMatcher --> ClassMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> MethodsMatcher
    
    FieldMatcher --> StringMatcher
    FieldMatcher --> ClassMatcher
    FieldMatcher --> MethodsMatcher
    
    AnnotationMatcher --> ClassMatcher
    AnnotationMatcher --> AnnotationElementMatcher
    AnnotationElementMatcher --> AnnotationEncodeValueMatcher
    AnnotationEncodeArrayMatcher --> AnnotationEncodeValueMatcher
    
    AnnotationEncodeValueMatcher --> StringMatcher
    AnnotationEncodeValueMatcher --> ClassMatcher
    AnnotationEncodeValueMatcher --> MethodMatcher
    AnnotationEncodeValueMatcher --> FieldMatcher
```

Sources: [schema/fbs/matchers.fbs:7-164](), [Core/dexkit/include/schema/matchers_generated.h:23-97]()

### Key Matcher Types

| Matcher Type | Purpose | Key Fields |
|--------------|---------|------------|
| `StringMatcher` | Text pattern matching | `value`, `match_type`, `ignore_case` |
| `ClassMatcher` | Class-level criteria | `class_name`, `super_class`, `interfaces`, `methods`, `fields` |
| `MethodMatcher` | Method-level criteria | `method_name`, `declaring_class`, `parameters`, `op_codes` |
| `FieldMatcher` | Field-level criteria | `field_name`, `declaring_class`, `type_class` |
| `AnnotationMatcher` | Annotation-based matching | `type`, `elements`, `policy`, `target_element_types` |

Sources: [schema/fbs/matchers.fbs:7-164]()

## Result Schema Structure

The result schema defines output data structures that contain metadata extracted from DEX files. These structures maintain referential relationships through ID-based linkage.

**Result Schema Hierarchy**
```mermaid
graph TB
    subgraph "Core Metadata"
        ClassMeta["ClassMeta<br/>id, dex_id, descriptor, access_flags"]
        MethodMeta["MethodMeta<br/>id, class_id, descriptor, return_type"]
        FieldMeta["FieldMeta<br/>id, class_id, descriptor, type_id"]
    end
    
    subgraph "Annotation Metadata"
        AnnotationMeta["AnnotationMeta<br/>type_id, visibility, elements[]"]
        AnnotationElementMeta["AnnotationElementMeta<br/>name, value"]
        AnnotationEncodeValueMeta["AnnotationEncodeValueMeta<br/>type, value"]
        AnnotationEncodeArray["AnnotationEncodeArray<br/>values[]"]
    end
    
    subgraph "Collection Containers"
        ClassMetaArrayHolder["ClassMetaArrayHolder<br/>classes[]"]
        MethodMetaArrayHolder["MethodMetaArrayHolder<br/>methods[]"]
        FieldMetaArrayHolder["FieldMetaArrayHolder<br/>fields[]"]
    end
    
    subgraph "Batch Results"
        BatchClassMeta["BatchClassMeta<br/>union_key, classes[]"]
        BatchMethodMeta["BatchMethodMeta<br/>union_key, methods[]"]
        UsingFieldMeta["UsingFieldMeta<br/>field, using_type"]
    end
    
    subgraph "Union Types"
        AnnotationEncodeValue["AnnotationEncodeValue<br/>union of 16 value types"]
    end
    
    ClassMeta --> MethodMeta
    ClassMeta --> FieldMeta
    
    AnnotationMeta --> AnnotationElementMeta
    AnnotationElementMeta --> AnnotationEncodeValueMeta
    AnnotationEncodeValueMeta --> AnnotationEncodeValue
    AnnotationEncodeArray --> AnnotationEncodeValueMeta
    
    ClassMetaArrayHolder --> ClassMeta
    MethodMetaArrayHolder --> MethodMeta
    FieldMetaArrayHolder --> FieldMeta
    
    BatchClassMeta --> ClassMeta
    BatchMethodMeta --> MethodMeta
    UsingFieldMeta --> FieldMeta
    
    AnnotationEncodeValue --> ClassMeta
    AnnotationEncodeValue --> MethodMeta
    AnnotationEncodeValue --> FieldMeta
```

Sources: [schema/fbs/results.fbs:6-125](), [Core/dexkit/include/schema/results_generated.h:22-75]()

## Serialization Flow

The serialization process involves converting high-level API objects to FlatBuffers binary format for efficient cross-language communication:

**Query Serialization Flow**
```mermaid
sequenceDiagram
    participant JavaAPI as "Java/Kotlin API"
    participant FBBuilder as "FlatBufferBuilder"
    participant NativeJNI as "JNI Bridge"
    participant CppEngine as "C++ Engine"
    
    JavaAPI->>FBBuilder: Create matcher objects
    Note over FBBuilder: Build nested FlatBuffer tables
    FBBuilder->>FBBuilder: Serialize to binary buffer
    FBBuilder->>NativeJNI: Pass binary data
    NativeJNI->>CppEngine: Deserialize FlatBuffer tables
    Note over CppEngine: Zero-copy access to query data
    CppEngine->>CppEngine: Execute DEX analysis
    Note over CppEngine: Create result Bean objects
    CppEngine->>FBBuilder: Serialize results to FlatBuffers
    FBBuilder->>NativeJNI: Return binary result buffer
    NativeJNI->>JavaAPI: Deserialize to result objects
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/schema/MethodMatcher.kt:191-207](), [Core/dexkit/beans.cpp:25-191]()

### C++ Bean Serialization

The C++ layer uses Bean classes that implement FlatBuffers serialization methods:

```cpp
// Example from ClassBean::CreateClassMeta
flatbuffers::Offset<schema::ClassMeta>
ClassBean::CreateClassMeta(flatbuffers::FlatBufferBuilder &fbb) const {
    auto class_meta = schema::CreateClassMeta(
            fbb,
            this->id,
            this->dex_id,
            fbb.CreateString(this->source_file),
            this->access_flags,
            fbb.CreateString(this->dex_descriptor),
            this->super_class_id,
            fbb.CreateVector(std::vector<int32_t>(this->interface_ids.begin(), this->interface_ids.end())),
            fbb.CreateVector(std::vector<int32_t>(this->method_ids.begin(), this->method_ids.end())),
            fbb.CreateVector(std::vector<int32_t>(this->field_ids.begin(), this->field_ids.end()))
    );
    return class_meta;
}
```

Sources: [Core/dexkit/beans.cpp:25-41](), [Core/dexkit/include/beans.h:30-45]()

## Union Type Handling

FlatBuffers unions enable polymorphic serialization for annotation values and numeric types:

**Union Type Structure**
```mermaid
graph TB
    subgraph "AnnotationEncodeValueMatcher Union"
        AEVM_Base["AnnotationEncodeValueMatcher"]
        AEVM_Primitives["Primitive Types<br/>Byte, Short, Int, Long, Float, Double"]
        AEVM_Objects["Object Types<br/>String, Class, Method, Field"]
        AEVM_Complex["Complex Types<br/>Array, Annotation, Null, Boolean"]
    end
    
    subgraph "Number Union" 
        Num_Base["Number"]
        Num_Types["Numeric Types<br/>Byte, Short, Int, Long, Float, Double"]
    end
    
    subgraph "AnnotationEncodeValue Union"
        AEV_Base["AnnotationEncodeValue"]  
        AEV_Primitives["Primitive Values<br/>EncodeValueByte, EncodeValueInt, etc"]
        AEV_Meta["Metadata Types<br/>ClassMeta, MethodMeta, FieldMeta"]
        AEV_Nested["Nested Types<br/>AnnotationEncodeArray, AnnotationMeta"]
    end
    
    AEVM_Base --> AEVM_Primitives
    AEVM_Base --> AEVM_Objects  
    AEVM_Base --> AEVM_Complex
    
    Num_Base --> Num_Types
    
    AEV_Base --> AEV_Primitives
    AEV_Base --> AEV_Meta
    AEV_Base --> AEV_Nested
```

Sources: [schema/fbs/matchers.fbs:23-40](), [schema/fbs/matchers.fbs:96-103](), [schema/fbs/results.fbs:51-68]()

## Code Generation Process

FlatBuffers automatically generates language-specific bindings from `.fbs` schema files:

| Generated Files | Purpose | Key Classes |
|----------------|---------|-------------|
| `matchers_generated.h` | C++ matcher bindings | `StringMatcher`, `ClassMatcher`, `MethodMatcher` |
| `results_generated.h` | C++ result bindings | `ClassMeta`, `MethodMeta`, `FieldMeta` |
| `*.kt` schema classes | Kotlin API bindings | `-StringMatcher`, `-ClassMatcher`, `-MethodMatcher` |

The generated C++ classes provide both Table access and Builder patterns:

```cpp
// Generated table access
struct StringMatcher FLATBUFFERS_FINAL_CLASS : private ::flatbuffers::Table {
    const ::flatbuffers::String *value() const;
    dexkit::schema::StringMatchType match_type() const;
    bool ignore_case() const;
};

// Generated builder pattern  
struct StringMatcherBuilder {
    void add_value(::flatbuffers::Offset<::flatbuffers::String> value);
    void add_match_type(dexkit::schema::StringMatchType match_type);
    void add_ignore_case(bool ignore_case);
    ::flatbuffers::Offset<StringMatcher> Finish();
};
```

Sources: [Core/dexkit/include/schema/matchers_generated.h:291-370](), [Core/dexkit/include/schema/results_generated.h:213-372]()

---

# Page: Java/Kotlin API

# Java/Kotlin API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



## Purpose and Scope

The Java/Kotlin API provides the public-facing interface for DexKit, enabling developers to search and analyze DEX files at runtime. This layer abstracts the complexity of the underlying C++ engine behind a fluent, type-safe Kotlin DSL. The API handles query construction, FlatBuffers serialization, JNI communication, and result deserialization transparently.

This document provides an overview of the API layer architecture and core concepts. For detailed documentation on specific components:
- **DexKitBridge lifecycle and search methods**: See [DexKitBridge](#3.1)
- **Query construction with FindClass, FindMethod, FindField**: See [Query Builders](#3.2)
- **Matcher DSL for specifying search criteria**: See [Matcher System](#3.3)
- **ClassData, MethodData, FieldData result types**: See [Result Data Types](#3.4)
- **DexClass, DexMethod, DexField wrappers**: See [Wrapper Classes and Utilities](#3.5)

For practical usage examples, see [Getting Started](#5).

---

## API Layer Architecture

The Java/Kotlin API layer sits between user code and the native C++ engine, providing a clean abstraction boundary with automatic serialization/deserialization.

```mermaid
graph TB
    subgraph "User Application"
        APP["Application Code"]
    end
    
    subgraph "API Layer - Entry Point"
        BRIDGE["DexKitBridge<br/>(DexKitBridge.kt)"]
    end
    
    subgraph "API Layer - Query Construction"
        FINDCLASS["FindClass"]
        FINDMETHOD["FindMethod"]
        FINDFIELD["FindField"]
        BATCHCLASS["BatchFindClassUsingStrings"]
        BATCHMETHOD["BatchFindMethodUsingStrings"]
    end
    
    subgraph "API Layer - Matcher DSL"
        CLASSMATCHER["ClassMatcher"]
        METHODMATCHER["MethodMatcher"]
        FIELDMATCHER["FieldMatcher"]
        ANNOTATIONMATCHER["AnnotationMatcher"]
        COLLECTIONMATCHERS["FieldsMatcher<br/>MethodsMatcher<br/>ParametersMatcher"]
    end
    
    subgraph "API Layer - Results"
        CLASSDATA["ClassData"]
        METHODDATA["MethodData"]
        FIELDDATA["FieldData"]
        ANNOTATIONDATA["AnnotationData"]
        DATALISTS["ClassDataList<br/>MethodDataList<br/>FieldDataList"]
    end
    
    subgraph "API Layer - Utilities"
        DEXCLASS["DexClass"]
        DEXMETHOD["DexMethod"]
        DEXFIELD["DexField"]
        DEXSIGNUTIL["DexSignUtil"]
        INSTANCEUTIL["InstanceUtil"]
    end
    
    subgraph "Serialization Boundary"
        FBB["FlatBufferBuilder"]
        NATIVE["JNI Native Methods"]
    end
    
    APP -->|"create()"| BRIDGE
    APP -->|"findClass()"| FINDCLASS
    APP -->|"findMethod()"| FINDMETHOD
    APP -->|"findField()"| FINDFIELD
    
    FINDCLASS -->|"matcher { }"| CLASSMATCHER
    FINDMETHOD -->|"matcher { }"| METHODMATCHER
    FINDFIELD -->|"matcher { }"| FIELDMATCHER
    
    CLASSMATCHER -->|"fields/methods/annotations"| COLLECTIONMATCHERS
    METHODMATCHER -->|"parameters/annotations"| COLLECTIONMATCHERS
    CLASSMATCHER -->|"annotated by"| ANNOTATIONMATCHER
    
    FINDCLASS -->|"build(fbb)"| FBB
    FINDMETHOD -->|"build(fbb)"| FBB
    FINDFIELD -->|"build(fbb)"| FBB
    
    FBB -->|"byte[]"| NATIVE
    NATIVE -->|"byte[]"| FBB
    
    FBB -->|"deserialize"| CLASSDATA
    FBB -->|"deserialize"| METHODDATA
    FBB -->|"deserialize"| FIELDDATA
    
    CLASSDATA -->|"wrapped in"| DATALISTS
    METHODDATA -->|"wrapped in"| DATALISTS
    FIELDDATA -->|"wrapped in"| DATALISTS
    
    CLASSDATA -->|"toDexType()"| DEXCLASS
    METHODDATA -->|"toDexMethod()"| DEXMETHOD
    FIELDDATA -->|"toDexField()"| DEXFIELD
    
    CLASSDATA -->|"getInstance()"| INSTANCEUTIL
    METHODDATA -->|"getMethodInstance()"| INSTANCEUTIL
    
    DATALISTS -->|"return to"| APP
```

**Architecture Diagram: Java/Kotlin API Layer Components and Data Flow**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:1-735](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:1-344](), [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:1-286]()

---

## Core Components Overview

### DexKitBridge

`DexKitBridge` is the primary entry point and orchestrator for all DexKit operations. It manages the lifecycle of the native C++ engine instance, exposes search methods, and handles serialization/deserialization across the JNI boundary.

| Responsibility | Methods |
|---------------|---------|
| Initialization | `create(apkPath)`, `create(dexBytesArray)`, `create(classLoader, useMemory)` |
| Search Operations | `findClass()`, `findMethod()`, `findField()`, `batchFindClassUsingStrings()`, `batchFindMethodUsingStrings()` |
| Direct Lookups | `getClassData(identifier)`, `getMethodData(descriptor)`, `getFieldData(descriptor)` |
| Resource Management | `close()`, `isValid` |
| Configuration | `setThreadNum()`, `initFullCache()`, `getDexNum()`, `exportDexFile()` |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:50-734]()

### Query Builders

Query builders provide a fluent API for constructing search queries. Each builder corresponds to a specific search operation and uses the matcher DSL to specify criteria.

| Builder Class | Purpose | Primary Matcher |
|--------------|---------|-----------------|
| `FindClass` | Multi-condition class search | `ClassMatcher` |
| `FindMethod` | Multi-condition method search | `MethodMatcher` |
| `FindField` | Multi-condition field search | `FieldMatcher` |
| `BatchFindClassUsingStrings` | Batch string-based class search | `StringMatchersGroup` |
| `BatchFindMethodUsingStrings` | Batch string-based method search | `StringMatchersGroup` |

Query builders implement a `build(FlatBufferBuilder)` method that serializes the query into FlatBuffers format for transmission to the native layer.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:177-209]()

### Matcher System

Matchers define the search criteria using a composable DSL. They support nested matching, allowing complex queries like "find methods that invoke methods in classes annotated with a specific annotation."

**Core Matcher Types:**
- `ClassMatcher` - Match classes by name, modifiers, fields, methods, annotations, interfaces, superclass
- `MethodMatcher` - Match methods by name, parameters, return type, opcodes, invoked methods, caller methods, using strings/numbers/fields
- `FieldMatcher` - Match fields by name, type, modifiers, annotations, reader/writer methods
- `AnnotationMatcher` - Match annotations by type and element values
- Collection matchers (`FieldsMatcher`, `MethodsMatcher`, etc.) - Match collections with count constraints and match types (Contains, Full, Equal)

Sources: Inferred from diagram analysis

### Result Data Types

Result classes encapsulate search results with lazy-loaded properties and reflection integration. They provide both DEX-level metadata and the ability to load actual Java reflection objects.

| Result Class | Represents | Key Properties |
|-------------|------------|----------------|
| `ClassData` | A DEX class | `name`, `descriptor`, `modifiers`, `superClass`, `interfaces`, `methods`, `fields`, `annotations` |
| `MethodData` | A DEX method | `methodName`, `descriptor`, `modifiers`, `className`, `paramTypeNames`, `returnTypeName`, `callers`, `invokes`, `usingStrings`, `opCodes` |
| `FieldData` | A DEX field | `fieldName`, `descriptor`, `modifiers`, `className`, `typeName`, `readers`, `writers`, `annotations` |
| `AnnotationData` | A DEX annotation | `typeName`, `elements` |

All result types extend `BaseData` which provides common functionality for tracking DEX IDs and encoding identifiers.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-286](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-344](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-216]()

### Wrapper Classes and Utilities

Wrapper classes enable serialization and conversion between DexKit's internal representation and Java reflection objects.

| Class | Purpose |
|-------|---------|
| `DexClass` | Parse and represent class descriptors; convert to `Class<?>` |
| `DexMethod` | Parse and represent method descriptors; convert to `Method` or `Constructor<?>` |
| `DexField` | Parse and represent field descriptors; convert to `Field` |
| `DexSignUtil` | Convert between Java types, descriptors, and type signatures |
| `InstanceUtil` | Load classes and resolve reflection objects from `ClassLoader` |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:30-385]()

---

## Initialization and Lifecycle

`DexKitBridge` instances must be explicitly created and closed to manage native resources properly. The class implements `Closeable` to support try-with-resources patterns.

```mermaid
stateDiagram-v2
    [*] --> Created: DexKitBridge.create()
    Created --> Valid: token != 0
    Valid --> Searching: findClass/findMethod/findField
    Searching --> Valid: return results
    Valid --> Configuring: setThreadNum/initFullCache
    Configuring --> Valid: configuration applied
    Valid --> Closed: close()
    Closed --> [*]
    
    note right of Created
        nativeInitDexKit() returns token
        Multiple creation methods available
    end note
    
    note right of Valid
        isValid == true
        All search operations available
    end note
    
    note right of Closed
        isValid == false
        Native resources released
        token = 0
    end note
```

**State Diagram: DexKitBridge Lifecycle**

### Creation Methods

The `DexKitBridge` class provides three static factory methods for initialization:

1. **From APK path** - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:604-606]()
   ```kotlin
   DexKitBridge.create(apkPath: String)
   ```
   Parses DEX files from an APK archive.

2. **From byte arrays** - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:617-619]()
   ```kotlin
   DexKitBridge.create(dexBytesArray: Array<ByteArray>)
   ```
   Directly loads DEX content from memory.

3. **From ClassLoader** - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:633-635]()
   ```kotlin
   DexKitBridge.create(loader: ClassLoader, useMemoryDexFile: Boolean)
   ```
   Extracts DEX files from a ClassLoader's cookie or fallback to APK path.

### Resource Management

The `close()` method releases native resources [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:87-92](). Typical usage:

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Perform searches
    val results = bridge.findMethod { ... }
} // Automatically closed
```

The `isValid` property [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:67]() checks if the bridge is still operational (token != 0). Operations on invalid bridges throw `IllegalStateException`.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:50-96](), [main/src/main/java/Main.kt:33-44]()

---

## Query Execution Flow

Queries follow a consistent execution pattern: construction → serialization → JNI transmission → native execution → deserialization → result wrapping.

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant FindMethod as "FindMethod"
    participant MethodMatcher as "MethodMatcher"
    participant FBB as "FlatBufferBuilder"
    participant Bridge as "DexKitBridge"
    participant Native as "native-bridge.cpp"
    participant Meta as "InnerMethodMeta"
    participant MethodData as "MethodData"
    
    User->>FindMethod: Create query
    User->>MethodMatcher: Configure matcher DSL
    MethodMatcher-->>FindMethod: Matcher configured
    User->>Bridge: findMethod(query)
    
    Bridge->>FBB: new FlatBufferBuilder()
    Bridge->>FindMethod: build(fbb)
    FindMethod->>MethodMatcher: innerBuild(fbb)
    MethodMatcher->>FBB: Create matcher table
    FBB-->>Bridge: byte[]
    
    Bridge->>Native: nativeFindMethod(token, bytes)
    Note over Native: Parse FlatBuffers<br/>Execute search<br/>Build results
    Native-->>Bridge: byte[] results
    
    Bridge->>Meta: getRootAsMethodMetaArrayHolder()
    loop For each result
        Meta->>MethodData: MethodData.from(bridge, meta)
        MethodData-->>Bridge: MethodData instance
    end
    
    Bridge->>Bridge: Wrap in MethodDataList
    Bridge->>Bridge: Sort by descriptor
    Bridge-->>User: MethodDataList
```

**Sequence Diagram: Query Execution from User Code to Native and Back**

### Query Construction Phase

Query builders expose a fluent DSL for specifying search criteria. The matcher pattern allows nested composition:

```kotlin
bridge.findMethod {
    matcher {
        // MethodMatcher DSL
        declaredClass {
            // ClassMatcher DSL
            annotations {
                // AnnotationsMatcher DSL
                add { typeName = "com.example.MyAnnotation" }
            }
        }
        paramTypes = listOf("java.lang.String", "int")
        returnType = "boolean"
    }
}
```

### Serialization Phase

The `build(FlatBufferBuilder)` method on query builders serializes the query to FlatBuffers:

1. Create a `FlatBufferBuilder` instance
2. Call `query.build(fbb)` which recursively calls `innerBuild(fbb)` on all matchers
3. Matchers use FlatBuffers generated code to create binary tables
4. `fbb.sizedByteArray()` returns the final serialized query

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:177-195]()

### Native Execution Phase

The serialized byte array is passed to native methods via JNI:
- `nativeFindClass(token, bytes)` - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:671]()
- `nativeFindMethod(token, bytes)` - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:674]()
- `nativeFindField(token, bytes)` - [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:677]()

The native layer deserializes the query, executes the search in parallel, and serializes results back to FlatBuffers.

### Deserialization Phase

Results are deserialized using FlatBuffers generated code:

1. Wrap native byte array in `ByteBuffer`
2. Call `InnerMethodMetaArrayHolder.getRootAsMethodMetaArrayHolder(buffer)` to get typed accessor
3. Iterate through results: `for (i in 0 until holder.methodsLength) { holder.methods(i) }`
4. Convert each `InnerMethodMeta` to `MethodData` via `MethodData.from(bridge, meta)`
5. Wrap in typed collection (`MethodDataList`) and sort

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:414-423]()

---

## Result Handling

Result data types provide a rich API for accessing DEX metadata and loading reflection objects.

### Lazy Property Loading

Most properties on result classes are lazily initialized to avoid unnecessary JNI calls. For example, `MethodData.callers` is only computed when first accessed:

```kotlin
val callers by lazy {
    bridge.getCallMethods(getEncodeId(dexId, id))
}
```

This pattern is used for:
- `ClassData`: `superClass`, `interfaces`, `methods`, `fields`, `annotations` - [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:104-165]()
- `MethodData`: `declaredClass`, `returnType`, `paramTypes`, `annotations`, `callers`, `invokes`, `usingStrings`, `usingFields`, `opCodes` - [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:160-259]()
- `FieldData`: `declaredClass`, `type`, `annotations`, `readers`, `writers` - [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:105-143]()

### Descriptor-Based Identity

All result types use descriptors for equality and hashing:

```kotlin
override fun equals(other: Any?): Boolean {
    if (this === other) return true
    return other is MethodData && other.descriptor == descriptor
}

override fun hashCode(): Int {
    return descriptor.hashCode()
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:336-343]()

### Reflection Integration

Result classes provide methods to load Java reflection objects from a `ClassLoader`:

| Result Type | Reflection Methods |
|------------|-------------------|
| `ClassData` | `getInstance(classLoader): Class<*>` |
| `MethodData` | `getMethodInstance(classLoader): Method`<br/>`getConstructorInstance(classLoader): Constructor<*>` |
| `FieldData` | `getFieldInstance(classLoader): Field` |

These methods use `InstanceUtil` to resolve classes and `DexSignUtil` to parse descriptors:

```kotlin
fun getMethodInstance(classLoader: ClassLoader) = 
    dexMethod.getMethodInstance(classLoader)
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:269-308](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:56-385]()

### Conversion to Wrapper Types

Result types can be converted to serializable wrapper types:

```kotlin
val classData: ClassData = ...
val dexClass: DexClass = classData.toDexType()

val methodData: MethodData = ...
val dexMethod: DexMethod = methodData.toDexMethod()

val fieldData: FieldData = ...
val dexField: DexField = fieldData.toDexField()
```

Wrapper types are lightweight and contain only the descriptor string, making them suitable for serialization or caching.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:211-213](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:316-318](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:191-193]()

---

## Usage Patterns

### Basic Search Example

```kotlin
// Initialize bridge
DexKitBridge.create(apkPath).use { bridge ->
    // Find all Activity classes
    val activities = bridge.findClass {
        matcher {
            superClass = "android.app.Activity"
        }
    }
    
    // Load first result as Class object
    val activityClass = activities.firstOrNull()?.getInstance(classLoader)
}
```

Sources: [main/src/main/java/Main.kt:33-48]()

### DSL Syntax Patterns

The API supports both object-passing and inline DSL syntax:

```kotlin
// Object-passing syntax
val query = FindMethod().apply {
    matcher {
        declaredClass {
            name = "com.example.MyClass"
        }
        returnType = "void"
    }
}
val results = bridge.findMethod(query)

// Inline DSL syntax (preferred)
val results = bridge.findMethod {
    matcher {
        declaredClass {
            name = "com.example.MyClass"
        }
        returnType = "void"
    }
}
```

The inline syntax uses Kotlin's inline functions with trailing lambda [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:338-341]().

### Nested Matcher Composition

Matchers can be nested arbitrarily deep to express complex relationships:

```kotlin
bridge.findMethod {
    matcher {
        // Find methods that invoke other methods
        invokeMethods {
            add {
                // Where those invoked methods are in classes
                declaredClass {
                    // That are annotated with a specific annotation
                    annotations {
                        add {
                            typeName = "com.example.MyAnnotation"
                        }
                    }
                }
            }
        }
    }
}
```

This compositional approach allows expressing queries like "find all methods that call methods in classes annotated with @MyAnnotation."

### Batch Operations

Batch operations optimize searches for multiple string patterns:

```kotlin
val results = bridge.batchFindMethodUsingStrings {
    // Define multiple search groups
    addMatchers {
        groupName = "network_methods"
        addMatchers("http://", "https://", "api.example.com")
    }
    addMatchers {
        groupName = "logging_methods"
        addMatchers("Log.d", "Log.e", "Logger")
    }
}

// Results are grouped by groupName
val networkMethods = results["network_methods"]
val loggingMethods = results["logging_methods"]
```

Batch operations use optimized Aho-Corasick string matching in the native layer to search for multiple patterns simultaneously.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:149-167]()

### Direct Lookup by Descriptor

For known descriptors, direct lookup bypasses search:

```kotlin
// Lookup by class name or descriptor
val classData = bridge.getClassData("java.lang.String")
val classData2 = bridge.getClassData("Ljava/lang/String;")

// Lookup by method descriptor
val methodData = bridge.getMethodData("Ljava/lang/String;->length()I")

// Lookup by field descriptor
val fieldData = bridge.getFieldData("Ljava/lang/String;->value:[C")
```

Direct lookups return `null` if the entity doesn't exist in the parsed DEX files.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:219-307]()

---

## API Design Principles

### Type Safety

The API uses Kotlin's type system to prevent invalid queries at compile time. Matchers are strongly typed, and results are wrapped in type-safe collections (`ClassDataList`, `MethodDataList`, `FieldDataList`).

### Fluent DSL

Matcher configuration uses a fluent DSL with Kotlin's apply/init patterns, enabling readable, self-documenting queries without sacrificing flexibility.

### Zero-Cost Abstractions

The Kotlin API layer adds minimal overhead:
- Inline functions eliminate function call overhead for DSL construction
- FlatBuffers provides zero-copy serialization
- Lazy properties defer expensive JNI calls until needed
- Result lists are sorted only once after deserialization

### Resource Safety

`DexKitBridge` implements `Closeable` and provides a `finalize()` method to prevent native memory leaks. The `isValid` property enables defensive checks.

### Progressive Enhancement

Basic functionality is simple to use, while advanced features like batch operations, annotation matching, and opcode filtering are available when needed. The API doesn't force complexity on simple use cases.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:314-349]()

---

# Page: DexKitBridge

# DexKitBridge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



`DexKitBridge` is the primary public API entry point for DexKit. It provides a Java/Kotlin interface for initializing the DEX parsing engine, executing queries to find classes/methods/fields, retrieving metadata about DEX elements, and managing native resources. This class acts as the bridge between the Java/Kotlin application layer and the underlying C++ core engine via JNI.

**Critical Memory Management Requirement:** `DexKitBridge` must be explicitly closed after use via `close()` or automatic resource management (`use` block in Kotlin, try-with-resources in Java) to prevent memory leaks. The bridge allocates substantial native memory for DEX parsing and caches.

For information about constructing queries, see [Query Builders](#3.2). For information about working with search results, see [Result Data Types](#3.4). For advanced query patterns, see [Advanced Query Techniques](#5.3).

---

## Initialization and Lifecycle

### Factory Methods

**Initialization Flow from User Code to Native Engine**

```mermaid
graph TB
    subgraph "DexKitBridge.Companion"
        CREATE_APK["create(apkPath: String)"]
        CREATE_BYTES["create(dexBytesArray: Array&lt;ByteArray&gt;)"]
        CREATE_LOADER["create(loader: ClassLoader,<br/>useMemoryDexFile: Boolean)"]
    end
    
    subgraph "DexKitBridge Constructor"
        CTOR_APK["DexKitBridge(apkPath)<br/>private constructor"]
        CTOR_BYTES["DexKitBridge(dexBytesArray)<br/>private constructor"]
        CTOR_LOADER["DexKitBridge(classLoader,<br/>useMemoryDexFile)<br/>private constructor"]
    end
    
    subgraph "JNI Layer - native-bridge.cpp"
        NATIVE_APK["nativeInitDexKit<br/>JNI function"]
        NATIVE_BYTES["nativeInitDexKitByBytesArray<br/>JNI function"]
        NATIVE_LOADER["nativeInitDexKitByClassLoader<br/>JNI function"]
    end
    
    subgraph "C++ Core - DexKit"
        DEXKIT_NEW["new DexKit(...)<br/>C++ constructor"]
        TOKEN["Returns: token (Long)<br/>Native pointer to DexKit*"]
    end
    
    CREATE_APK --> CTOR_APK
    CREATE_BYTES --> CTOR_BYTES
    CREATE_LOADER --> CTOR_LOADER
    
    CTOR_APK --> NATIVE_APK
    CTOR_BYTES --> NATIVE_BYTES
    CTOR_LOADER --> NATIVE_LOADER
    
    NATIVE_APK --> DEXKIT_NEW
    NATIVE_BYTES --> DEXKIT_NEW
    NATIVE_LOADER --> DEXKIT_NEW
    
    DEXKIT_NEW --> TOKEN
    TOKEN --> CTOR_APK
    TOKEN --> CTOR_BYTES
    TOKEN --> CTOR_LOADER
```

`DexKitBridge` provides three static factory methods in its companion object for initialization, each accepting different input sources for DEX files.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:603-635]()

#### APK Path Initialization

The most common initialization method accepts a file system path to an APK or DEX file:

| Method | Parameter | Description |
|--------|-----------|-------------|
| `create(apkPath: String)` | `apkPath` | Absolute or relative path to APK/DEX file |

This method calls the native function `nativeInitDexKit(apkPath)` which creates a C++ `DexKit` instance, parses all DEX files within the APK, and returns a token (native pointer cast to `Long`).

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:604-606](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:69-71](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:638]()

#### DEX Bytes Array Initialization

For in-memory DEX files, this method accepts an array of byte arrays:

| Method | Parameter | Description |
|--------|-----------|-------------|
| `create(dexBytesArray: Array<ByteArray>)` | `dexBytesArray` | Array where each element is a DEX file as bytes |

This calls `nativeInitDexKitByBytesArray(dexBytesArray)` to initialize the C++ engine with in-memory DEX data.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:617-619](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:73-75](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:641]()

#### ClassLoader Initialization

For runtime analysis on Android, this method extracts DEX files from a `ClassLoader`:

| Method | Parameter | Description |
|--------|-----------|-------------|
| `create(classLoader: ClassLoader, useMemoryDexFile: Boolean)` | `classLoader` | ClassLoader containing target classes |
| | `useMemoryDexFile` | If `true`, attempts to extract memory DEX via cookies; falls back to APK path if OatDex cannot be parsed |

This calls `nativeInitDexKitByClassLoader(loader, useMemoryDexFile)` which uses reflection to access the ClassLoader's internal cookie field to obtain memory-mapped DEX files.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:633-635](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:77-79](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:644-647]()

### Token-Based Resource Management

**DexKitBridge Token Validation System**

```mermaid
graph LR
    subgraph "DexKitBridge Fields"
        BRIDGE["DexKitBridge instance"]
        TOKEN["private var token: Long = 0L"]
        SAFE_TOKEN["private val safeToken: Long<br/>getter"]
        IS_VALID["val isValid: Boolean<br/>get() = token != 0L"]
    end
    
    subgraph "Validation Logic"
        CHECK{"token == 0L?"}
        THROW["throw IllegalStateException<br/>'DexKitBridge is not valid'"]
        RETURN["return token"]
    end
    
    subgraph "Native Resource"
        CPP_DEXKIT["DexKit* pointer in C++<br/>heap memory"]
    end
    
    BRIDGE --> TOKEN
    TOKEN --> IS_VALID
    TOKEN --> SAFE_TOKEN
    SAFE_TOKEN --> CHECK
    CHECK -->|"Yes - closed/invalid"| THROW
    CHECK -->|"No - valid"| RETURN
    RETURN --> CPP_DEXKIT
```

The `DexKitBridge` uses a token system to manage native C++ resources:

| Field/Property | Type | Description |
|----------------|------|-------------|
| `token` | `Long` | Native pointer to C++ `DexKit` instance, cast to `Long`. Initially `0L` (invalid). |
| `isValid` | `Boolean` | Returns `true` if `token != 0L`, indicating the bridge is ready for use. |
| `safeToken` | `Long` (private getter) | Throws `IllegalStateException` if `token == 0L`, otherwise returns `token`. Used internally by all methods. |

All public methods access `safeToken` instead of `token` directly, ensuring that operations on a closed or uninitialized bridge fail fast with a clear error message.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:52-60](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:67]()

### Resource Cleanup

**DexKitBridge.close() Execution Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Bridge as "DexKitBridge"
    participant Native as "nativeRelease(Long)"
    participant JNI as "native-bridge.cpp<br/>JNI function"
    participant CPP as "DexKit* instance<br/>C++ heap"
    
    User->>Bridge: close()
    Bridge->>Bridge: @Synchronized check isValid
    alt token != 0L (valid)
        Bridge->>Native: nativeRelease(token)
        Native->>JNI: JNI call
        JNI->>CPP: delete (DexKit*)token
        Note over CPP: Frees:<br/>- DexItem instances<br/>- Base caches<br/>- Optional caches<br/>- ThreadPool<br/>- Parsed DEX memory
        CPP-->>JNI: destructor complete
        JNI-->>Native: return
        Native-->>Bridge: return
        Bridge->>Bridge: token = 0L
    else token == 0L (already closed)
        Note over Bridge: No action taken
    end
    Bridge-->>User: return
    
    Note over User,Bridge: All subsequent API calls throw<br/>IllegalStateException
```

`DexKitBridge` implements `Closeable` and provides resource cleanup through:

| Method | Synchronized | Description |
|--------|--------------|-------------|
| `close()` | Yes | If `isValid`, calls `nativeRelease(token)` to destroy the C++ `DexKit` instance, then sets `token = 0L`. |
| `finalize()` | No | Protected finalizer that calls `close()` as a safety net if the user forgets to close manually. |

**Critical:** Always use `DexKitBridge` with automatic resource management to prevent memory leaks. Failing to call `close()` will leak native memory (potentially hundreds of MB for large APKs).

**Kotlin usage (recommended):**
```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // perform searches
}
```

**Java usage (try-with-resources):**
```java
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // perform searches
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:86-96](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:659](), [README.md:163-168]()

---

## Search Methods

`DexKitBridge` provides five primary search methods for finding classes, methods, and fields in DEX files. Each method accepts a query builder object and returns a collection of results.

### Query Execution Architecture

**DexKitBridge.findMethod() Call Flow**

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Bridge as "DexKitBridge"
    participant FindMethod as "FindMethod<br/>query object"
    participant FBB as "FlatBufferBuilder"
    participant Native as "nativeFindMethod<br/>(Long, ByteArray)"
    participant JNI as "native-bridge.cpp"
    participant DexKit as "DexKit::FindMethod"
    participant Results as "MethodDataList"
    
    User->>FindMethod: create query + configure matchers
    User->>Bridge: findMethod(FindMethod)
    Bridge->>FBB: new FlatBufferBuilder()
    Bridge->>FindMethod: build(fbb)
    FindMethod->>FBB: serialize MethodMatcher tree to FlatBuffers
    FBB-->>Bridge: fbb.sizedByteArray()
    
    Bridge->>Native: nativeFindMethod(safeToken, bytes)
    Native->>JNI: JNI call
    JNI->>DexKit: FindMethod(query_bytes)
    Note over DexKit: Parallel search across<br/>DexItem instances
    DexKit-->>JNI: vector&lt;MethodBean&gt;
    JNI->>JNI: serialize to FlatBuffers
    JNI-->>Native: result ByteArray
    Native-->>Bridge: result ByteArray
    
    Bridge->>Bridge: InnerMethodMetaArrayHolder.getRootAsMethodMetaArrayHolder
    Bridge->>Results: new MethodDataList()
    loop for i in 0 until holder.methodsLength
        Bridge->>Results: add MethodData.from(this, holder.methods(i))
    end
    Bridge->>Results: sortBy { it.descriptor }
    Bridge-->>User: MethodDataList
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:191-195](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:414-423]()

### Individual Search Methods

| Method | Query Type | Return Type | Native Function |
|--------|-----------|-------------|-----------------|
| `findClass(findClass: FindClass)` | `FindClass` | `ClassDataList` | `nativeFindClass()` |
| `findMethod(findMethod: FindMethod)` | `FindMethod` | `MethodDataList` | `nativeFindMethod()` |
| `findField(findField: FindField)` | `FindField` | `FieldDataList` | `nativeFindField()` |

Each method:
1. Creates a `FlatBufferBuilder`
2. Calls `query.build(fbb)` to serialize the query into FlatBuffers format
3. Calls the corresponding native function with `safeToken` and serialized bytes
4. Deserializes the result bytes into a collection of data objects
5. Sorts results by descriptor and returns

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:177-209](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:399-438]()

### DSL Extension Methods

For Kotlin users, `DexKitBridge` provides inline DSL extension methods that enable a more fluent syntax:

```kotlin
// Instead of:
bridge.findMethod(FindMethod().apply {
    matcher { ... }
})

// You can write:
bridge.findMethod {
    matcher { ... }
}
```

These methods are marked `@kotlin.internal.InlineOnly` and simply call the corresponding query object version:

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:327-349]()

### Batch Search Methods

**Batch Search Data Flow**

```mermaid
graph TB
    subgraph "User Query Configuration"
        KEYS["Map keys: String<br/>(e.g. 'login', 'network')"]
        GROUPS["StringMatchersGroup<br/>per key"]
    end
    
    subgraph "DexKitBridge API"
        BATCH_CLASS["batchFindClassUsingStrings<br/>(BatchFindClassUsingStrings)"]
        BATCH_METHOD["batchFindMethodUsingStrings<br/>(BatchFindMethodUsingStrings)"]
    end
    
    subgraph "Native Core"
        NATIVE_BATCH_CLASS["nativeBatchFindClassUsingStrings<br/>(Long, ByteArray)"]
        NATIVE_BATCH_METHOD["nativeBatchFindMethodUsingStrings<br/>(Long, ByteArray)"]
        DEXKIT["DexKit::BatchFindClassUsingStrings<br/>or BatchFindMethodUsingStrings"]
    end
    
    subgraph "Result Processing"
        HOLDER_CLASS["InnerBatchClassMetaArrayHolder<br/>FlatBuffers deserialization"]
        HOLDER_METHOD["InnerBatchMethodMetaArrayHolder<br/>FlatBuffers deserialization"]
    end
    
    subgraph "Output"
        MAP_CLASS["Map&lt;String, ClassDataList&gt;<br/>sorted by descriptor"]
        MAP_METHOD["Map&lt;String, MethodDataList&gt;<br/>sorted by descriptor"]
    end
    
    KEYS --> GROUPS
    GROUPS --> BATCH_CLASS
    GROUPS --> BATCH_METHOD
    
    BATCH_CLASS --> NATIVE_BATCH_CLASS
    BATCH_METHOD --> NATIVE_BATCH_METHOD
    
    NATIVE_BATCH_CLASS --> DEXKIT
    NATIVE_BATCH_METHOD --> DEXKIT
    
    DEXKIT --> HOLDER_CLASS
    DEXKIT --> HOLDER_METHOD
    
    HOLDER_CLASS --> MAP_CLASS
    HOLDER_METHOD --> MAP_METHOD
```

Batch methods allow searching for multiple targets in a single pass, which is more efficient than executing individual queries:

| Method | Query Type | Return Type |
|--------|-----------|-------------|
| `batchFindClassUsingStrings(batchFind: BatchFindClassUsingStrings)` | `BatchFindClassUsingStrings` | `Map<String, ClassDataList>` |
| `batchFindMethodUsingStrings(batchFind: BatchFindMethodUsingStrings)` | `BatchFindMethodUsingStrings` | `Map<String, MethodDataList>` |

Each batch query defines multiple search groups, each with a unique string key. The result is a map where:
- **Key**: The user-provided string key
- **Value**: A list of classes/methods matching that group's criteria

The internal deserialization process:
1. Deserializes `InnerBatchClassMetaArrayHolder` or `InnerBatchMethodMetaArrayHolder`
2. Iterates through items, extracting the `unionKey` (string key) and corresponding results
3. Converts native metadata to `ClassData`/`MethodData` objects
4. Sorts each result list by descriptor
5. Returns the map

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:149-167](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:357-393]()

---

## Data Retrieval Methods

`DexKitBridge` provides direct data retrieval methods for obtaining metadata about specific classes, methods, or fields when you already know their descriptors.

### Descriptor-Based Lookup

**Reflection to DexKit Data Conversion Path**

```mermaid
graph LR
    subgraph "Java Reflection Types"
        CLASS["Class&lt;*&gt;<br/>(e.g. String.class)"]
        METHOD["Method<br/>(e.g. length())"]
        CONSTRUCTOR["Constructor&lt;*&gt;<br/>(e.g. &lt;init&gt;)"]
        FIELD["Field<br/>(e.g. value)"]
        DESCRIPTOR["String<br/>(descriptor format)"]
    end
    
    subgraph "DexSignUtil Conversion"
        UTIL["DexSignUtil.getDescriptor()"]
        DESC_OUT["Descriptor String<br/>e.g. 'Ljava/lang/String;-&gt;length()I'"]
    end
    
    subgraph "DexKitBridge Lookup Methods"
        GET_CLASS["getClassData(Class&lt;*&gt;)<br/>or getClassData(String)"]
        GET_METHOD["getMethodData(Method)<br/>or getMethodData(Constructor)<br/>or getMethodData(String)"]
        GET_FIELD["getFieldData(Field)<br/>or getFieldData(String)"]
    end
    
    subgraph "Native Lookup"
        NATIVE_GET_CLASS["nativeGetClassData<br/>(Long, String)"]
        NATIVE_GET_METHOD["nativeGetMethodData<br/>(Long, String)"]
        NATIVE_GET_FIELD["nativeGetFieldData<br/>(Long, String)"]
    end
    
    subgraph "Result Types"
        CLASS_DATA["ClassData?<br/>(null if not found)"]
        METHOD_DATA["MethodData?<br/>(null if not found)"]
        FIELD_DATA["FieldData?<br/>(null if not found)"]
    end
    
    CLASS --> UTIL
    METHOD --> UTIL
    CONSTRUCTOR --> UTIL
    FIELD --> UTIL
    UTIL --> DESC_OUT
    DESCRIPTOR --> DESC_OUT
    
    DESC_OUT --> GET_CLASS
    DESC_OUT --> GET_METHOD
    DESC_OUT --> GET_FIELD
    
    GET_CLASS --> NATIVE_GET_CLASS
    GET_METHOD --> NATIVE_GET_METHOD
    GET_FIELD --> NATIVE_GET_FIELD
    
    NATIVE_GET_CLASS --> CLASS_DATA
    NATIVE_GET_METHOD --> METHOD_DATA
    NATIVE_GET_FIELD --> FIELD_DATA
```

### Method Signatures

| Method | Parameter Types | Return Type | Description |
|--------|----------------|-------------|-------------|
| `getClassData(clazz: Class<*>)` | Java reflection class | `ClassData?` | Converts class to descriptor, then retrieves metadata |
| `getClassData(identifier: String)` | Class name or descriptor | `ClassData?` | Accepts "java.lang.String" or "Ljava/lang/String;" |
| `getMethodData(method: Method)` | Java reflection method | `MethodData?` | Converts method to descriptor, then retrieves metadata |
| `getMethodData(constructor: Constructor<*>)` | Java reflection constructor | `MethodData?` | Converts constructor to descriptor, then retrieves metadata |
| `getMethodData(descriptor: String)` | Method descriptor | `MethodData?` | Direct lookup by descriptor |
| `getFieldData(field: Field)` | Java reflection field | `FieldData?` | Converts field to descriptor, then retrieves metadata |
| `getFieldData(descriptor: String)` | Field descriptor | `FieldData?` | Direct lookup by descriptor |

All methods return `null` if the specified element is not found in the parsed DEX files.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:219-307]()

### Class Descriptor Format Handling

The `getClassData(identifier: String)` method accepts both formats:
- **Dotted format**: `"java.lang.String"`
- **Descriptor format**: `"Ljava/lang/String;"`

The method normalizes the input by checking if it starts with `'L'` and ends with `';'`. If not, it converts the dotted format to descriptor format before calling the native function.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:231-241]()

### Descriptor Conversion

Reflection objects are converted to descriptors using `DexSignUtil`:
- `DexSignUtil.getDescriptor(Class<*>)` → `"Ljava/lang/String;"`
- `DexSignUtil.getDescriptor(Method)` → `"Ljava/lang/String;->length()I"`
- `DexSignUtil.getDescriptor(Constructor<*>)` → `"Ljava/lang/String;-><init>()V"`
- `DexSignUtil.getDescriptor(Field)` → `"Ljava/lang/String;->value:[B"`

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:260-384]()

---

## Internal Data Retrieval Methods

`DexKitBridge` contains several internal (package-private) methods used by result data objects to lazily load related data. These methods are marked `@kotlin.internal.InlineOnly` and are not part of the public API.

### ID-Based Batch Retrieval

**Lazy Property Resolution via Internal Methods**

```mermaid
graph TB
    subgraph "Result Data Lazy Properties"
        CLASS_SUPER["ClassData.superClass<br/>lazy property"]
        CLASS_INTERFACES["ClassData.interfaces<br/>lazy property"]
        METHOD_RETURN["MethodData.returnType<br/>lazy property"]
        METHOD_PARAMS["MethodData.paramTypes<br/>lazy property"]
        METHOD_DECLARED["MethodData.declaredClass<br/>lazy property"]
        FIELD_DECLARED["FieldData.declaredClass<br/>lazy property"]
        FIELD_TYPE["FieldData.type<br/>lazy property"]
    end
    
    subgraph "DexKitBridge Internal Methods"
        GET_TYPE["getTypeByIds<br/>(encodeIdArray: LongArray)"]
        GET_METHOD["getMethodByIds<br/>(encodeIdArray: LongArray)"]
        GET_FIELD["getFieldByIds<br/>(encodeIdArray: LongArray)"]
    end
    
    subgraph "Native Functions"
        NATIVE_GET_TYPE["nativeGetClassByIds<br/>(Long, LongArray)"]
        NATIVE_GET_METHOD["nativeGetMethodByIds<br/>(Long, LongArray)"]
        NATIVE_GET_FIELD["nativeGetFieldByIds<br/>(Long, LongArray)"]
    end
    
    subgraph "Returned Collections"
        CLASS_LIST["ClassDataList"]
        METHOD_LIST["MethodDataList"]
        FIELD_LIST["FieldDataList"]
    end
    
    CLASS_SUPER --> GET_TYPE
    CLASS_INTERFACES --> GET_TYPE
    METHOD_RETURN --> GET_TYPE
    METHOD_PARAMS --> GET_TYPE
    METHOD_DECLARED --> GET_TYPE
    FIELD_DECLARED --> GET_TYPE
    FIELD_TYPE --> GET_TYPE
    
    GET_TYPE --> NATIVE_GET_TYPE
    GET_METHOD --> NATIVE_GET_METHOD
    GET_FIELD --> NATIVE_GET_FIELD
    
    NATIVE_GET_TYPE --> CLASS_LIST
    NATIVE_GET_METHOD --> METHOD_LIST
    NATIVE_GET_FIELD --> FIELD_LIST
```

These methods accept arrays of encoded IDs (combining `dexId` and local ID) and return collections:

| Internal Method | Native Function | Return Type |
|-----------------|-----------------|-------------|
| `getTypeByIds(encodeIdArray: LongArray)` | `nativeGetClassByIds()` | `ClassDataList` |
| `getMethodByIds(encodeIdArray: LongArray)` | `nativeGetMethodByIds()` | `MethodDataList` |
| `getFieldByIds(encodeIdArray: LongArray)` | `nativeGetFieldByIds()` | `FieldDataList` |

Encoded IDs are created using `BaseData.getEncodeId(dexId: Int, id: Int)`: `(dexId.toLong() shl 32) or (id.toLong() and 0xFFFFFFFFL)`.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:441-471]()

### Annotation Retrieval

| Internal Method | Native Function | Return Type | Used By |
|-----------------|-----------------|-------------|---------|
| `getClassAnnotations(classId: Long)` | `nativeGetClassAnnotations()` | `List<AnnotationData>` | `ClassData.annotations` |
| `getFieldAnnotations(fieldId: Long)` | `nativeGetFieldAnnotations()` | `List<AnnotationData>` | `FieldData.annotations` |
| `getMethodAnnotations(methodId: Long)` | `nativeGetMethodAnnotations()` | `List<AnnotationData>` | `MethodData.annotations` |
| `getParameterAnnotations(methodId: Long)` | `nativeGetParameterAnnotations()` | `List<List<AnnotationData>>` | `MethodData.paramAnnotations` |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:474-525]()

### Method Analysis Data

| Internal Method | Native Function | Return Type | Used By |
|-----------------|-----------------|-------------|---------|
| `getCallMethods(encodeId: Long)` | `nativeGetCallMethods()` | `MethodDataList` | `MethodData.callers` |
| `getInvokeMethods(encodeId: Long)` | `nativeGetInvokeMethods()` | `MethodDataList` | `MethodData.invokes` |
| `getMethodUsingStrings(encodeId: Long)` | `nativeGetMethodUsingStrings()` | `List<String>` | `MethodData.usingStrings` |
| `getMethodUsingFields(encodeId: Long)` | `nativeGetMethodUsingFields()` | `List<UsingFieldData>` | `MethodData.usingFields` |
| `getMethodOpCodes(encodeId: Long)` | `nativeGetMethodOpCodes()` | `List<Int>` | `MethodData.opCodes` |
| `getParameterNames(encodeId: Long)` | `nativeGetParameterNames()` | `List<String?>?` | `MethodData.paramNames` |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:507-590]()

### Field Analysis Data

| Internal Method | Native Function | Return Type | Used By |
|-----------------|-----------------|-------------|---------|
| `readFieldMethods(encodeId: Long)` | `nativeFieldGetMethods()` | `MethodDataList` | `FieldData.readers` |
| `writeFieldMethods(encodeId: Long)` | `nativeFieldPutMethods()` | `MethodDataList` | `FieldData.writers` |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:566-585]()

---

## Configuration Methods

`DexKitBridge` provides several configuration and utility methods for controlling engine behavior and exporting data.

### Thread Pool Configuration

**DexKitBridge.setThreadNum() Effect on Native ThreadPool**

```mermaid
graph LR
    USER["User Code<br/>bridge.setThreadNum(4)"] -->|"calls"| BRIDGE["DexKitBridge.setThreadNum(Int)"]
    BRIDGE -->|"calls"| NATIVE["nativeSetThreadNum<br/>(safeToken, num)"]
    NATIVE -->|"JNI call"| JNI["native-bridge.cpp"]
    JNI -->|"modifies"| DEXKIT["DexKit::thread_num<br/>field"]
    DEXKIT -->|"affects"| THREADPOOL["ThreadPool instance<br/>worker thread count"]
    
    THREADPOOL --> WORKER1["Worker Thread 1"]
    THREADPOOL --> WORKER2["Worker Thread 2"]
    THREADPOOL --> WORKER3["Worker Thread 3"]
    THREADPOOL --> WORKER4["Worker Thread 4"]
```

| Method | Parameter | Description |
|--------|-----------|-------------|
| `setThreadNum(num: Int)` | `num` | Sets the number of worker threads used by the internal `ThreadPool` for parallel search operations. |

The default thread count is determined by the C++ engine based on available CPU cores. This method allows users to override the default for specific performance characteristics or resource constraints.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:115-117](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:650]()

### Full Cache Initialization

| Method | Warning | Description |
|--------|---------|-------------|
| `initFullCache()` | **High Memory Usage** | Forces initialization of all cache levels across all `DexItem` instances. Only recommended for performance testing. |

By default, DexKit uses lazy cache initialization—caches are populated on-demand based on query requirements. This method eagerly initializes all caches, including:
- OpCode sequences
- Method invocations
- Caller methods
- Using strings
- Using fields
- Annotations
- Cross-DEX references

**Warning:** This can consume significant memory (hundreds of MB for large APKs) and initialization time (several seconds).

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:104-106](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:653]()

### DEX File Inspection and Export

| Method | Return/Parameter | Description |
|--------|------------------|-------------|
| `getDexNum(): Int` | Returns count | Returns the total number of DEX files parsed (e.g., `classes.dex`, `classes2.dex`, etc.) |
| `exportDexFile(outPath: String)` | `outPath` | Writes all parsed DEX files to the specified directory path. Files are named `classes.dex`, `classes2.dex`, etc. |

These methods are useful for debugging and verifying which DEX files were successfully loaded.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:124-139](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:656](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:662]()

---

## JNI Architecture

### Native Method Declarations

**JNI Method Binding Architecture**

```mermaid
graph TB
    subgraph "DexKitBridge.Companion - Kotlin"
        N_INIT_APK["@JvmStatic private external<br/>nativeInitDexKit(String): Long"]
        N_INIT_BYTES["@JvmStatic private external<br/>nativeInitDexKitByBytesArray(Array&lt;ByteArray&gt;): Long"]
        N_RELEASE["@JvmStatic private external<br/>nativeRelease(Long)"]
        N_FIND_CLASS["@JvmStatic private external<br/>nativeFindClass(Long, ByteArray): ByteArray"]
        N_FIND_METHOD["@JvmStatic private external<br/>nativeFindMethod(Long, ByteArray): ByteArray"]
        N_FIND_FIELD["@JvmStatic private external<br/>nativeFindField(Long, ByteArray): ByteArray"]
        N_GET_CLASS["@JvmStatic private external<br/>nativeGetClassData(Long, String): ByteArray?"]
    end
    
    subgraph "native-bridge.cpp - JNI Implementation"
        JNI_FIND_METHOD["JNICALL Java_org_luckypray_dexkit_DexKitBridge_00024Companion_nativeFindMethod<br/>(JNIEnv*, jclass, jlong, jbyteArray)"]
        JNI_FIND_CLASS["JNICALL Java_org_luckypray_dexkit_DexKitBridge_00024Companion_nativeFindClass<br/>(JNIEnv*, jclass, jlong, jbyteArray)"]
        JNI_GET_CLASS["JNICALL Java_org_luckypray_dexkit_DexKitBridge_00024Companion_nativeGetClassData<br/>(JNIEnv*, jclass, jlong, jstring)"]
    end
    
    subgraph "DexKit C++ Core"
        DEXKIT["DexKit* instance<br/>(cast from jlong token)"]
        FIND_METHOD["DexKit::FindMethod()"]
        FIND_CLASS["DexKit::FindClass()"]
        GET_CLASS["DexKit::GetClassData()"]
    end
    
    N_FIND_METHOD -.->|"JNI binding"| JNI_FIND_METHOD
    N_FIND_CLASS -.->|"JNI binding"| JNI_FIND_CLASS
    N_GET_CLASS -.->|"JNI binding"| JNI_GET_CLASS
    
    JNI_FIND_METHOD --> DEXKIT
    JNI_FIND_CLASS --> DEXKIT
    JNI_GET_CLASS --> DEXKIT
    
    DEXKIT --> FIND_METHOD
    DEXKIT --> FIND_CLASS
    DEXKIT --> GET_CLASS
```

All native methods are marked `@JvmStatic` and `private external`, ensuring they can only be accessed through the public API which performs token validation.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:637-732]()

### Native Method Categories

| Category | Methods | Purpose |
|----------|---------|---------|
| **Initialization** | `nativeInitDexKit`, `nativeInitDexKitByBytesArray`, `nativeInitDexKitByClassLoader` | Create C++ `DexKit` instance |
| **Configuration** | `nativeSetThreadNum`, `nativeInitFullCache` | Configure engine behavior |
| **Search** | `nativeFindClass`, `nativeFindMethod`, `nativeFindField`, `nativeBatchFindClassUsingStrings`, `nativeBatchFindMethodUsingStrings` | Execute queries |
| **Direct Lookup** | `nativeGetClassData`, `nativeGetMethodData`, `nativeGetFieldData` | Retrieve by descriptor |
| **Batch Lookup** | `nativeGetClassByIds`, `nativeGetMethodByIds`, `nativeGetFieldByIds` | Retrieve by encoded IDs |
| **Annotation** | `nativeGetClassAnnotations`, `nativeGetFieldAnnotations`, `nativeGetMethodAnnotations`, `nativeGetParameterAnnotations` | Retrieve annotations |
| **Method Analysis** | `nativeGetMethodOpCodes`, `nativeGetCallMethods`, `nativeGetInvokeMethods`, `nativeGetMethodUsingStrings`, `nativeGetMethodUsingFields`, `nativeGetParameterNames` | Analyze method internals |
| **Field Analysis** | `nativeFieldGetMethods`, `nativeFieldPutMethods` | Analyze field usage |
| **Lifecycle** | `nativeRelease` | Destroy C++ instance |
| **Utility** | `nativeGetDexNum`, `nativeExportDexFile` | Inspect/export DEX files |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:637-732]()

---

## Usage Example

```kotlin
// Initialize from APK
DexKitBridge.create("/path/to/app.apk").use { bridge ->
    
    // Configure thread pool
    bridge.setThreadNum(4)
    
    // Find classes by name pattern
    val classes = bridge.findClass {
        searchPackages("com.example.app")
        matcher {
            className(".*Activity$")
        }
    }
    
    // Find methods with string usage
    val methods = bridge.findMethod {
        matcher {
            usingStrings("password", "login")
        }
    }
    
    // Batch find multiple method groups
    val batchResults = bridge.batchFindMethodUsingStrings {
        queryMap = mapOf(
            "login" to listOf("username", "password"),
            "network" to listOf("https://", "http://")
        )
    }
    
    // Direct lookup by reflection
    val myClass = Class.forName("com.example.MyClass")
    val classData = bridge.getClassData(myClass)
    
    // Export DEX files for inspection
    bridge.exportDexFile("/tmp/dex_output")
}
// Bridge automatically closed, native resources freed
```

**Sources:** [main/src/main/java/Main.kt:33-48]()

---

# Page: Query Builders

# Query Builders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)

</details>



Query builders provide the primary Java/Kotlin API for constructing search queries in DexKit. These classes implement a fluent builder pattern that allows developers to specify search criteria through method chaining. Query builders serialize their configuration into FlatBuffers format before transmission to the native C++ engine for execution.

For information about the matcher objects used within query builders to define matching criteria, see [Matcher System](#3.3). For details about the results returned from query execution, see [Result Data Types](#3.4).

---

## Query Builder Class Hierarchy

DexKit provides five query builder classes that inherit from `BaseQuery` and implement distinct search patterns:

```mermaid
graph TB
    BaseQuery["BaseQuery<br/>(abstract base class)"]
    
    FindClass["FindClass<br/>Single class search"]
    FindMethod["FindMethod<br/>Single method search"]
    FindField["FindField<br/>Single field search"]
    BatchClass["BatchFindClassUsingStrings<br/>Multi-class keyword search"]
    BatchMethod["BatchFindMethodUsingStrings<br/>Multi-method keyword search"]
    
    BaseQuery --> FindClass
    BaseQuery --> FindMethod
    BaseQuery --> FindField
    BaseQuery --> BatchClass
    BaseQuery --> BatchMethod
    
    FindClass -.uses.-> ClassMatcher["ClassMatcher<br/>(defines matching criteria)"]
    FindMethod -.uses.-> MethodMatcher["MethodMatcher<br/>(defines matching criteria)"]
    FindField -.uses.-> FieldMatcher["FieldMatcher<br/>(defines matching criteria)"]
    BatchClass -.uses.-> StringMatchersGroup["StringMatchersGroup<br/>(keyword groups)"]
    BatchMethod -.uses.-> StringMatchersGroup
    
    FindClass -->|"innerBuild()"| InnerFindClass["InnerFindClass<br/>(FlatBuffers schema)"]
    FindMethod -->|"innerBuild()"| InnerFindMethod["InnerFindMethod<br/>(FlatBuffers schema)"]
    FindField -->|"innerBuild()"| InnerFindField["InnerFindField<br/>(FlatBuffers schema)"]
    BatchClass -->|"innerBuild()"| InnerBatchFindClass["InnerBatchFindClassUsingStrings<br/>(FlatBuffers schema)"]
    BatchMethod -->|"innerBuild()"| InnerBatchFindMethod["InnerBatchFindMethodUsingStrings<br/>(FlatBuffers schema)"]
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:32](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:33](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:33](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:34](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:35]()

---

## Common Query Parameters

All query builders share a common set of package filtering and search scope parameters:

| Property | Type | Purpose | Available In |
|----------|------|---------|-------------|
| `searchPackages` | `Collection<String>` | Limit search to specified package prefixes | All query builders |
| `excludePackages` | `Collection<String>` | Exclude specified package prefixes from search | All query builders |
| `ignorePackagesCase` | `Boolean` | Case-insensitive package matching | All query builders |
| `searchClasses` | `Collection<ClassData>` | Restrict search to specified classes | All query builders |
| `searchMethods` | `Collection<MethodData>` | Restrict search to specified methods | FindMethod, BatchFindMethodUsingStrings |
| `searchFields` | `Collection<FieldData>` | Restrict search to specified fields | FindField |
| `findFirst` | `Boolean` | Stop after finding first match | FindClass, FindMethod, FindField |

These parameters are serialized in the `innerBuild()` method of each query builder using FlatBuffers. For example, in [FindClass:187-201]():

```kotlin
val root = InnerFindClass.createFindClass(
    fbb,
    searchPackages?.map { fbb.createString(it) }?.toIntArray()
        ?.let { fbb.createVectorOfTables(it) } ?: 0,
    excludePackages?.map { fbb.createString(it) }?.toIntArray()
        ?.let { fbb.createVectorOfTables(it) } ?: 0,
    ignorePackagesCase,
    searchClasses?.map { it.getEncodeId() }?.toLongArray()
        ?.let { InnerFindClass.createInClassesVector(fbb, it) } ?: 0,
    findFirst,
    matcher?.build(fbb) ?: 0
)
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:34-71](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:34-80](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:34-80]()

---

## Single-Target Query Builders

Single-target query builders (`FindClass`, `FindMethod`, `FindField`) search for entities matching complex criteria defined by matcher objects. Each builder provides a `matcher()` method that accepts the corresponding matcher type.

### Query Building and Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "FindMethod.create()"
    participant Matcher as "MethodMatcher"
    participant FBB as "FlatBufferBuilder"
    participant Bridge as "DexKitBridge"
    participant Native as "Native Engine"
    
    User->>Builder: create()
    User->>Builder: searchPackages("com.example")
    User->>Builder: matcher {...}
    Builder->>Matcher: new MethodMatcher()
    User->>Matcher: declaredClass("Activity")
    User->>Matcher: returnType("void")
    User->>Bridge: findMethod(builder)
    
    Bridge->>Builder: build(fbb)
    Builder->>FBB: createFindMethod(...)
    Builder->>Matcher: build(fbb)
    Matcher->>FBB: createMethodMatcher(...)
    FBB-->>Bridge: byte[]
    
    Bridge->>Native: nativeFindMethod(bytes)
    Native-->>Bridge: byte[] (results)
    Bridge-->>User: MethodDataList
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:176-198](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:207-224]()

### FindClass

`FindClass` searches for classes matching a `ClassMatcher` specification. It provides the `matcher()` method to configure matching criteria and supports both programmatic and DSL-style configuration.

**Factory Method:**
```kotlin
FindClass.create()
```

**Key Methods:**
- `matcher(ClassMatcher)` - Sets the class matching criteria ([FindClass:166-168]())
- `matcher { ... }` - DSL-style matcher configuration ([FindClass:176-178]())
- `searchIn(Collection<ClassData>)` - Limits search to specific classes ([FindClass:152-154]())

**Example Usage Pattern:**
```kotlin
val query = FindClass.create()
    .searchPackages("com.example.app")
    .excludePackages("com.example.app.test")
    .matcher {
        superClass = "android.app.Activity"
        methods {
            add {
                name = "onCreate"
            }
        }
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:32-203]()

### FindMethod

`FindMethod` searches for methods matching a `MethodMatcher` specification. It extends the common search scope with `searchMethods` to enable narrowing the search to a pre-filtered method list.

**Factory Method:**
```kotlin
FindMethod.create()
```

**Key Methods:**
- `matcher(MethodMatcher)` - Sets the method matching criteria ([FindMethod:186-188]())
- `matcher { ... }` - DSL-style matcher configuration ([FindMethod:196-198]())
- `searchInClass(Collection<ClassData>)` - Limits search to methods in specific classes ([FindMethod:160-162]())
- `searchInMethod(Collection<MethodData>)` - Limits search to specific methods ([FindMethod:172-174]())

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:33-226]()

### FindField

`FindField` searches for fields matching a `FieldMatcher` specification. It provides similar scope control as `FindMethod` but targets field entities.

**Factory Method:**
```kotlin
FindField.create()
```

**Key Methods:**
- `matcher(FieldMatcher)` - Sets the field matching criteria ([FindField:187-189]())
- `matcher { ... }` - DSL-style matcher configuration ([FindField:197-199]())
- `searchInClass(Collection<ClassData>)` - Limits search to fields in specific classes ([FindField:161-163]())
- `searchInField(Collection<FieldData>)` - Limits search to specific fields ([FindField:173-175]())

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:33-227]()

---

## Batch Query Builders

Batch query builders perform efficient multi-group searches based on string usage patterns. They use the Aho-Corasick algorithm in the native engine to simultaneously search for multiple string groups.

### Batch Query Architecture

```mermaid
graph TB
    subgraph "User Configuration"
        GroupMap["keywordsMap<br/>Map&lt;String, Collection&lt;String&gt;&gt;<br/>{'Activity' → ['onCreate', 'onResume']<br/>'Service' → ['onBind', 'onStartCommand']}"]
    end
    
    subgraph "BatchFindMethodUsingStrings"
        Groups["searchGroups<br/>List&lt;StringMatchersGroup&gt;"]
        Group1["StringMatchersGroup<br/>groupName: 'Activity'"]
        Group2["StringMatchersGroup<br/>groupName: 'Service'"]
        
        Groups --> Group1
        Groups --> Group2
    end
    
    subgraph "StringMatchersGroup Components"
        Matchers1["stringMatchers<br/>[StringMatcher('onCreate', Contains),<br/>StringMatcher('onResume', Contains)]"]
        Matchers2["stringMatchers<br/>[StringMatcher('onBind', Contains),<br/>StringMatcher('onStartCommand', Contains)]"]
        
        Group1 --> Matchers1
        Group2 --> Matchers2
    end
    
    subgraph "FlatBuffers Serialization"
        FBB["InnerBatchFindMethodUsingStrings"]
        GroupVec["groups vector"]
        
        Groups --> FBB
        FBB --> GroupVec
    end
    
    subgraph "Native Engine Processing"
        AhoCorasick["AhoCorasickDoubleArrayTrie<br/>Multi-pattern string matching"]
        Results["Map&lt;String, List&lt;MethodData&gt;&gt;<br/>{'Activity' → [methods...],<br/>'Service' → [methods...]}"]
        
        GroupVec --> AhoCorasick
        AhoCorasick --> Results
    end
    
    GroupMap -.converted by.-> Groups
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:199-207](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:33-184]()

### BatchFindClassUsingStrings

`BatchFindClassUsingStrings` finds multiple groups of classes based on string usage. Each group is identified by a unique `groupName` and contains a set of string matchers.

**Factory Method:**
```kotlin
BatchFindClassUsingStrings.create()
```

**Key Methods:**
- `groups(Map<String, Collection<String>>)` - Bulk configure search groups from map ([BatchFindClassUsingStrings:178-186]())
- `groups(Collection<StringMatchersGroup>)` - Set search groups directly ([BatchFindClassUsingStrings:157-159]())
- `addSearchGroup(String, Collection<String>)` - Add individual search group ([BatchFindClassUsingStrings:213-220]())
- `addSearchGroup(StringMatchersGroup)` - Add configured group object ([BatchFindClassUsingStrings:196-199]())
- `searchIn(Collection<ClassData>)` - Limit search to specific classes ([BatchFindClassUsingStrings:145-147]())

**Validation:**
Group names must be unique within a single query. The `innerBuild()` method enforces this constraint ([BatchFindClassUsingStrings:250-253]()):

```kotlin
searchGroups ?: throw IllegalAccessException("searchGroups not be empty")
if (searchGroups!!.map { it.groupName }.toSet().size < searchGroups!!.size) {
    throw IllegalAccessException("groupName must be unique")
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:34-268]()

### BatchFindMethodUsingStrings

`BatchFindMethodUsingStrings` finds multiple groups of methods based on string usage. It provides the same API as `BatchFindClassUsingStrings` but targets method entities and supports additional scope restrictions.

**Factory Method:**
```kotlin
BatchFindMethodUsingStrings.create()
```

**Key Methods:**
- `groups(Map<String, Collection<String>>)` - Bulk configure search groups from map ([BatchFindMethodUsingStrings:199-207]())
- `groups(Collection<StringMatchersGroup>)` - Set search groups directly ([BatchFindMethodUsingStrings:178-180]())
- `addSearchGroup(String, Collection<String>)` - Add individual search group ([BatchFindMethodUsingStrings:234-241]())
- `searchInClasses(Collection<ClassData>)` - Limit search to methods in specific classes ([BatchFindMethodUsingStrings:154-156]())
- `searchInMethods(Collection<MethodData>)` - Limit search to specific methods ([BatchFindMethodUsingStrings:166-168]())

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:35-291]()

---

## StringMatchersGroup

`StringMatchersGroup` encapsulates a named group of string matchers used in batch queries. Each group associates a `groupName` (used as the result key) with a collection of `StringMatcher` objects.

**Configuration Methods:**

| Method | Parameters | Purpose |
|--------|------------|---------|
| `groupName(String)` | name | Sets the group identifier ([StringMatchersGroup:67-69]()) |
| `usingStrings(Collection<String>)` | strings, matchType, ignoreCase | Bulk add strings with uniform match type ([StringMatchersGroup:98-104]()) |
| `usingStrings(vararg String)` | strings | Add strings with default Contains match ([StringMatchersGroup:118-120]()) |
| `add(StringMatcher)` | matcher | Add individual configured matcher ([StringMatchersGroup:132-134]()) |
| `add(String)` | string, matchType, ignoreCase | Add single string with match config ([StringMatchersGroup:147-153]()) |

**Example Configuration:**
```kotlin
val group = StringMatchersGroup()
    .groupName("ActivityMethods")
    .usingStrings(
        listOf("onCreate", "onResume", "onPause"),
        StringMatchType.Contains,
        ignoreCase = false
    )
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:33-184]()

---

## Builder Pattern Implementation

All query builders implement a fluent builder pattern where each configuration method returns `this` (using Kotlin's `also` scope function). This enables method chaining for readable query construction.

### Fluent API Pattern

```mermaid
graph LR
    Create["FindMethod.create()"] --> Method1["searchPackages(...)"]
    Method1 --> Method2["excludePackages(...)"]
    Method2 --> Method3["matcher {...}"]
    Method3 --> Execute["bridge.findMethod(query)"]
    
    Method1 -.returns.-> Method1Obj["FindMethod instance"]
    Method2 -.returns.-> Method2Obj["Same FindMethod instance"]
    Method3 -.returns.-> Method3Obj["Same FindMethod instance"]
    
    Method1Obj -.is.-> Method2Obj
    Method2Obj -.is.-> Method3Obj
```

**Implementation Pattern:**

Every configuration method uses `also` to return the builder instance ([FindMethod:94-96]()):

```kotlin
fun searchPackages(vararg searchPackages: String) = also {
    this.searchPackages = searchPackages.toList()
}
```

This pattern is consistent across all query builders and enables the chaining syntax.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:94-150](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:86-142]()

### DSL Support

Query builders provide Kotlin DSL overloads for matcher configuration using inline extension functions. The DSL methods use `@kotlin.internal.InlineOnly` and accept lambda receivers ([FindMethod:196-198]()):

```kotlin
@kotlin.internal.InlineOnly
inline fun matcher(init: MethodMatcher.() -> Unit) = also {
    matcher(MethodMatcher().apply(init))
}
```

This enables both programmatic and declarative configuration styles:

**Programmatic Style:**
```kotlin
val matcher = MethodMatcher.create()
    .declaredClass("Activity")
    .returnType("void")

FindMethod.create().matcher(matcher)
```

**DSL Style:**
```kotlin
FindMethod.create().matcher {
    declaredClass = "Activity"
    returnType = "void"
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:190-200](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:170-180]()

---

## Query Serialization Process

Query builders implement the `innerBuild(fbb: FlatBufferBuilder): Int` method defined in `BaseQuery`. This method serializes the query configuration into FlatBuffers binary format for transmission to the native engine.

### Serialization Flow

```mermaid
graph TB
    subgraph "Kotlin Query Builder"
        QueryObj["FindMethod instance<br/>searchPackages: ['com.example']<br/>matcher: MethodMatcher"]
        BuildMethod["innerBuild(fbb)"]
    end
    
    subgraph "FlatBuffers Operations"
        CreateStrings["fbb.createString() for each package"]
        CreateVectors["fbb.createVectorOfTables()"]
        BuildMatcher["matcher.build(fbb)"]
        CreateQuery["InnerFindMethod.createFindMethod(...)"]
        Finish["fbb.finish(root)"]
    end
    
    subgraph "Binary Output"
        ByteArray["byte[] (FlatBuffers binary)"]
    end
    
    QueryObj --> BuildMethod
    BuildMethod --> CreateStrings
    CreateStrings --> CreateVectors
    CreateVectors --> BuildMatcher
    BuildMatcher --> CreateQuery
    CreateQuery --> Finish
    Finish --> ByteArray
    
    ByteArray -.transmitted to.-> NativeEngine["Native C++ Engine"]
```

**FindMethod Serialization Implementation ([FindMethod:207-224]()):**

```kotlin
override fun innerBuild(fbb: FlatBufferBuilder): Int {
    val root = InnerFindMethod.createFindMethod(
        fbb,
        searchPackages?.map { fbb.createString(it) }?.toIntArray()
            ?.let { fbb.createVectorOfTables(it) } ?: 0,
        excludePackages?.map { fbb.createString(it) }?.toIntArray()
            ?.let { fbb.createVectorOfTables(it) } ?: 0,
        ignorePackagesCase,
        searchClasses?.map { it.getEncodeId() }?.toLongArray()
            ?.let { InnerFindMethod.createInClassesVector(fbb, it) } ?: 0,
        searchMethods?.map { it.getEncodeId() }?.toLongArray()
            ?.let { InnerFindMethod.createInMethodsVector(fbb, it) } ?: 0,
        findFirst,
        matcher?.build(fbb) ?: 0
    )
    fbb.finish(root)
    return root
}
```

**Key Steps:**
1. String fields are converted using `fbb.createString()`
2. Collections are serialized as FlatBuffers vectors using `createVectorOfTables()`
3. Nested objects (ClassData, MethodData) are encoded using `getEncodeId()`
4. Matcher objects recursively call their own `build(fbb)` method
5. The root table is created using the generated `InnerFindMethod.createFindMethod()` function
6. `fbb.finish(root)` finalizes the buffer

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:207-225](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:270-290]()

---

## Query Builder Comparison

| Feature | FindClass | FindMethod | FindField | BatchFindClassUsingStrings | BatchFindMethodUsingStrings |
|---------|-----------|------------|-----------|---------------------------|----------------------------|
| **Search Target** | Single class | Single method | Single field | Multiple class groups | Multiple method groups |
| **Matcher Type** | ClassMatcher | MethodMatcher | FieldMatcher | StringMatchersGroup | StringMatchersGroup |
| **Search Scope** | Classes | Methods | Fields | Classes | Methods |
| **Result Type** | ClassDataList | MethodDataList | FieldDataList | Map<String, ClassDataList> | Map<String, MethodDataList> |
| **findFirst Support** | Yes | Yes | Yes | No | No |
| **searchIn Variants** | searchIn(classes) | searchInClass, searchInMethod | searchInClass, searchInField | searchIn(classes) | searchInClasses, searchInMethods |
| **Primary Use Case** | Complex class matching | Complex method matching | Complex field matching | Keyword-based class batching | Keyword-based method batching |
| **Native Algorithm** | Recursive matcher evaluation | Recursive matcher evaluation | Recursive matcher evaluation | Aho-Corasick string search | Aho-Corasick string search |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:32-203](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:33-226](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:33-227](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:34-268](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:35-291]()

---

# Page: Matcher System

# Matcher System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationEncodeArrayMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationEncodeArrayMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



The Matcher System provides a composable, type-safe framework for specifying search criteria to find classes, methods, and fields within DEX bytecode. Matchers are the core building blocks used by query builders (see [Query Builders](#3.2)) to define what to search for. They support recursive composition, enabling arbitrarily complex matching logic that executes efficiently in the native engine.

For information about query builders that use these matchers, see [Query Builders](#3.2). For details about how matchers are evaluated in the native engine, see [Search Implementation](#2.3).

## Architecture Overview

**Title:** Matcher System Hierarchy and Composition

```mermaid
graph TB
    subgraph "Core Entity Matchers"
        ClassMatcher["ClassMatcher<br/>dexkit/query/matchers/ClassMatcher.kt"]
        MethodMatcher["MethodMatcher<br/>dexkit/query/matchers/MethodMatcher.kt"]
        FieldMatcher["FieldMatcher<br/>dexkit/query/matchers/FieldMatcher.kt"]
    end
    
    subgraph "Collection Matchers"
        FieldsMatcher["FieldsMatcher<br/>Collection of FieldMatcher"]
        MethodsMatcher["MethodsMatcher<br/>Collection of MethodMatcher"]
        ParametersMatcher["ParametersMatcher<br/>Collection of ParameterMatcher"]
        AnnotationsMatcher["AnnotationsMatcher<br/>Collection of AnnotationMatcher"]
        InterfacesMatcher["InterfacesMatcher<br/>Collection of ClassMatcher"]
    end
    
    subgraph "Specialized Matchers"
        AnnotationMatcher["AnnotationMatcher<br/>Annotation criteria"]
        ParameterMatcher["ParameterMatcher<br/>Parameter criteria"]
        UsingFieldMatcher["UsingFieldMatcher<br/>Field usage criteria"]
        AnnotationElementMatcher["AnnotationElementMatcher<br/>Annotation element criteria"]
    end
    
    subgraph "Base Type Matchers"
        StringMatcher["StringMatcher<br/>String pattern matching"]
        AccessFlagsMatcher["AccessFlagsMatcher<br/>Modifier flags"]
        OpCodesMatcher["OpCodesMatcher<br/>Bytecode sequences"]
        NumberEncodeValueMatcher["NumberEncodeValueMatcher<br/>Numeric constants"]
        IntRange["IntRange<br/>Numeric ranges"]
    end
    
    subgraph "Serialization"
        BaseQuery["BaseQuery<br/>FlatBuffers base class"]
        IAnnotationEncodeValue["IAnnotationEncodeValue<br/>Annotation value types"]
    end
    
    ClassMatcher --> StringMatcher
    ClassMatcher --> AccessFlagsMatcher
    ClassMatcher --> ClassMatcher
    ClassMatcher --> InterfacesMatcher
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> AnnotationsMatcher
    
    MethodMatcher --> StringMatcher
    MethodMatcher --> AccessFlagsMatcher
    MethodMatcher --> ClassMatcher
    MethodMatcher --> ParametersMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> MethodsMatcher
    MethodMatcher --> NumberEncodeValueMatcher
    MethodMatcher --> UsingFieldMatcher
    
    FieldMatcher --> StringMatcher
    FieldMatcher --> AccessFlagsMatcher
    FieldMatcher --> ClassMatcher
    FieldMatcher --> AnnotationsMatcher
    FieldMatcher --> MethodsMatcher
    
    FieldsMatcher --> FieldMatcher
    MethodsMatcher --> MethodMatcher
    ParametersMatcher --> ParameterMatcher
    AnnotationsMatcher --> AnnotationMatcher
    InterfacesMatcher --> ClassMatcher
    
    ParameterMatcher --> ClassMatcher
    ParameterMatcher --> AnnotationsMatcher
    UsingFieldMatcher --> FieldMatcher
    AnnotationMatcher --> ClassMatcher
    AnnotationMatcher --> AnnotationElementMatcher
    
    ClassMatcher --> BaseQuery
    MethodMatcher --> BaseQuery
    FieldMatcher --> BaseQuery
    AnnotationMatcher --> IAnnotationEncodeValue
    MethodMatcher --> IAnnotationEncodeValue
    FieldMatcher --> IAnnotationEncodeValue
    ClassMatcher --> IAnnotationEncodeValue
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-57](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-73](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-53](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:33-45](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:32-44]()

## Core Entity Matchers

The three core matcher classes correspond to the primary DEX entities: classes, methods, and fields. Each provides comprehensive matching capabilities for its respective entity type.

### ClassMatcher

`ClassMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-57]() matches classes based on:

| Property | Type | Purpose |
|----------|------|---------|
| `sourceMatcher` | `StringMatcher` | Match source file name |
| `classNameMatcher` | `StringMatcher` | Match class name |
| `modifiersMatcher` | `AccessFlagsMatcher` | Match access flags |
| `superClassMatcher` | `ClassMatcher` | Match superclass (recursive) |
| `interfacesMatcher` | `InterfacesMatcher` | Match implemented interfaces |
| `annotationsMatcher` | `AnnotationsMatcher` | Match class annotations |
| `fieldsMatcher` | `FieldsMatcher` | Match declared fields |
| `methodsMatcher` | `MethodsMatcher` | Match declared methods |
| `usingStringsMatcher` | `List<StringMatcher>` | Match strings used in class |

### MethodMatcher

`MethodMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-73]() matches methods based on:

| Property | Type | Purpose |
|----------|------|---------|
| `nameMatcher` | `StringMatcher` | Match method name |
| `modifiersMatcher` | `AccessFlagsMatcher` | Match access flags |
| `classMatcher` | `ClassMatcher` | Match declaring class |
| `protoShortyMatcher` | `String` | Match method signature shorty |
| `returnTypeMatcher` | `ClassMatcher` | Match return type |
| `paramsMatcher` | `ParametersMatcher` | Match parameters |
| `annotationsMatcher` | `AnnotationsMatcher` | Match method annotations |
| `opCodesMatcher` | `OpCodesMatcher` | Match bytecode sequences |
| `usingStringsMatcher` | `List<StringMatcher>` | Match string literals used |
| `usingFieldsMatcher` | `List<UsingFieldMatcher>` | Match fields accessed |
| `usingNumbersMatcher` | `List<NumberEncodeValueMatcher>` | Match numeric constants |
| `invokeMethodsMatcher` | `MethodsMatcher` | Match methods called |
| `callerMethodsMatcher` | `MethodsMatcher` | Match methods that call this |

### FieldMatcher

`FieldMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-53]() matches fields based on:

| Property | Type | Purpose |
|----------|------|---------|
| `nameMatcher` | `StringMatcher` | Match field name |
| `modifiersMatcher` | `AccessFlagsMatcher` | Match access flags |
| `classMatcher` | `ClassMatcher` | Match declaring class |
| `typeMatcher` | `ClassMatcher` | Match field type |
| `annotationsMatcher` | `AnnotationsMatcher` | Match field annotations |
| `getMethodsMatcher` | `MethodsMatcher` | Match methods that read field |
| `putMethodsMatcher` | `MethodsMatcher` | Match methods that write field |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:40-57](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:48-73](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:40-53]()

## Collection Matchers

Collection matchers aggregate multiple individual matchers and specify how they should be evaluated together. All collection matchers share common properties:

**Title:** Collection Matcher Common Structure

```mermaid
graph LR
    CollectionMatcher["Collection Matcher"]
    Items["items: List of matchers"]
    MatchType["matchType: MatchType enum"]
    CountRange["rangeMatcher: IntRange"]
    
    CollectionMatcher --> Items
    CollectionMatcher --> MatchType
    CollectionMatcher --> CountRange
    
    MatchType --> Contains["Contains: items ⊆ target"]
    MatchType --> Equals["Equals: items = target"]
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:33-45](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:32-44](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:32-44]()

### FieldsMatcher

`FieldsMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:33-45]() matches collections of fields with:
- `fieldsMatcher`: List of `FieldMatcher` instances to match
- `matchType`: How to evaluate the list (Contains/Equals)
- `rangeMatcher`: Count constraints on matching fields

### MethodsMatcher

`MethodsMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:32-44]() matches collections of methods with:
- `methodsMatcher`: List of `MethodMatcher` instances to match
- `matchType`: How to evaluate the list (Contains/Equals)
- `rangeMatcher`: Count constraints on matching methods

### ParametersMatcher

`ParametersMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:32-36]() matches method parameter lists with:
- `paramsMatcher`: List of `ParameterMatcher` instances (null elements match any type)
- `rangeMatcher`: Parameter count constraints

### AnnotationsMatcher

`AnnotationsMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:32-44]() matches annotation collections with:
- `annotationsMatcher`: List of `AnnotationMatcher` instances
- `matchType`: How to evaluate the list (Contains/Equals)
- `rangeMatcher`: Count constraints on annotations

### InterfacesMatcher

`InterfacesMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt:33-45]() matches implemented interfaces with:
- `interfacesMatcher`: List of `ClassMatcher` instances for interface types
- `matchType`: How to evaluate the list (Contains/Equals)
- `rangeMatcher`: Count constraints on interfaces

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:33-45](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:32-44](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:32-36](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:32-44](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt:33-45]()

## Specialized Matchers

### AnnotationMatcher

`AnnotationMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:39-55]() matches annotation instances based on:

| Property | Type | Purpose |
|----------|------|---------|
| `typeMatcher` | `ClassMatcher` | Match annotation type class |
| `targetElementTypesMatcher` | `TargetElementTypesMatcher` | Match `@Target` declaration |
| `policy` | `RetentionPolicyType` | Match `@Retention` policy |
| `elementsMatcher` | `AnnotationElementsMatcher` | Match annotation elements |
| `usingStringsMatcher` | `List<StringMatcher>` | Match strings in annotation values |

### AnnotationElementMatcher

`AnnotationElementMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:33-37]() matches individual annotation elements with:
- `nameMatcher`: Element name (e.g., "value", "name")
- `valueMatcher`: Element value using `AnnotationEncodeValueMatcher`

### ParameterMatcher

`ParameterMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:32-36]() matches method parameters with:
- `typeMatcher`: Parameter type via `ClassMatcher`
- `annotationsMatcher`: Parameter annotations via `AnnotationsMatcher`

### UsingFieldMatcher

`UsingFieldMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt:38-46]() matches field usage in methods with:
- `matcher`: The field to match via `FieldMatcher`
- `usingType`: Usage type enum (Any/Get/Put)

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:39-55](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:33-37](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:32-36](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt:38-46]()

## Base Type Matchers

Base matchers handle primitive matching operations and are used as building blocks by higher-level matchers.

### StringMatcher

`StringMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/StringMatcher.kt:1-100]() matches string patterns with:
- `value`: The string pattern to match
- `matchType`: Match strategy (Equals/Contains/StartsWith/EndsWith)
- `ignoreCase`: Case sensitivity flag

### AccessFlagsMatcher

`AccessFlagsMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AccessFlagsMatcher.kt:1-100]() matches Java modifier flags with:
- `flags`: Bitwise OR of `java.lang.reflect.Modifier` constants
- `matchType`: How to evaluate (Contains/Equals)

### OpCodesMatcher

`OpCodesMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt:32-46]() matches bytecode instruction sequences with:
- `opCodes`: List of opcode integers or instruction names
- `matchType`: Sequence matching strategy (Contains/StartsWith/EndsWith/Equals)
- `rangeMatcher`: Constraints on total instruction count

### NumberEncodeValueMatcher

`NumberEncodeValueMatcher` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt:35-60]() matches numeric constants with:
- `value`: The numeric value (supports Byte/Short/Int/Long/Float/Double)
- `type`: The numeric type enum

Floating-point comparisons use epsilon tolerance (abs(value - realValue) < 1e-6) to handle precision issues.

### IntRange

`IntRange` [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/IntRange.kt:1-100]() specifies integer ranges for count constraints with:
- `min`: Minimum value (inclusive)
- `max`: Maximum value (inclusive)

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/StringMatcher.kt:1-100](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AccessFlagsMatcher.kt:1-100](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt:32-46](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt:35-60]()

## Matcher Composition Patterns

The matcher system achieves flexibility through recursive composition where matchers reference other matchers to build complex criteria.

**Title:** Matcher Composition and Cross-Referencing

```mermaid
graph TB
    MethodMatcher["MethodMatcher"]
    
    DeclaredClass["declaredClass<br/>ClassMatcher"]
    ReturnType["returnType<br/>ClassMatcher"]
    Params["params<br/>ParametersMatcher"]
    InvokeMethods["invokeMethods<br/>MethodsMatcher"]
    
    ParametersMatcher["ParametersMatcher"]
    ParameterMatcher["ParameterMatcher"]
    ParamType["type<br/>ClassMatcher"]
    
    MethodsMatcher["MethodsMatcher"]
    InnerMethodMatcher["MethodMatcher<br/>(recursive)"]
    
    ClassMatcher["ClassMatcher"]
    SuperClass["superClass<br/>ClassMatcher<br/>(recursive)"]
    Fields["fields<br/>FieldsMatcher"]
    Methods["methods<br/>MethodsMatcher"]
    
    MethodMatcher --> DeclaredClass
    MethodMatcher --> ReturnType
    MethodMatcher --> Params
    MethodMatcher --> InvokeMethods
    
    Params --> ParametersMatcher
    ParametersMatcher --> ParameterMatcher
    ParameterMatcher --> ParamType
    
    InvokeMethods --> MethodsMatcher
    MethodsMatcher --> InnerMethodMatcher
    InnerMethodMatcher --> MethodMatcher
    
    DeclaredClass --> ClassMatcher
    ReturnType --> ClassMatcher
    ParamType --> ClassMatcher
    
    ClassMatcher --> SuperClass
    ClassMatcher --> Fields
    ClassMatcher --> Methods
    SuperClass --> ClassMatcher
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:52-73](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:46-54](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:33-36]()

### Cross-Entity References

Matchers frequently reference other entity matchers to express relationships:

- **MethodMatcher.declaredClass**: References `ClassMatcher` to specify the containing class
- **MethodMatcher.returnType**: References `ClassMatcher` to specify return type
- **FieldMatcher.type**: References `ClassMatcher` to specify field type
- **ParameterMatcher.type**: References `ClassMatcher` to specify parameter type

### Recursive Self-References

Some matchers support recursive self-references:

- **ClassMatcher.superClass**: References another `ClassMatcher` to match inheritance chains
- **MethodsMatcher**: Contains `MethodMatcher` which can itself have `invokeMethodsMatcher` creating arbitrarily deep method call chains

### Collection Nesting

Collection matchers contain lists of entity matchers:

- **ClassMatcher.methods** uses `MethodsMatcher` containing multiple `MethodMatcher` instances
- **ClassMatcher.fields** uses `FieldsMatcher` containing multiple `FieldMatcher` instances
- **MethodMatcher.params** uses `ParametersMatcher` containing multiple `ParameterMatcher` instances

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:52-58](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:46-54](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:44-46]()

## DSL Builder Patterns

All matcher classes provide a fluent, type-safe DSL that supports multiple usage styles to accommodate different preferences and use cases.

### Fluent Method Chaining

Every matcher method returns `this` (via Kotlin's `also` scope function) to enable method chaining [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:311-333]():

```kotlin
// Each method returns 'this' for chaining
fun name(name: StringMatcher) = also {
    this.nameMatcher = name
}

fun name(
    name: String,
    matchType: StringMatchType = StringMatchType.Equals,
    ignoreCase: Boolean = false
) = also {
    this.nameMatcher = StringMatcher(name, matchType, ignoreCase)
}
```

This enables chained construction:

```kotlin
MethodMatcher()
    .name("onCreate")
    .modifiers(Modifier.PROTECTED)
    .paramCount(1)
    .returnType("void")
```

### Method Overloading for Type Safety

Matchers provide multiple overloaded methods accepting different parameter types [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:281-324]():

```kotlin
// Accept matcher object
fun type(type: ClassMatcher) = also { ... }

// Accept Java Class object
fun type(clazz: Class<*>) = also { ... }

// Accept string with matching options
fun type(
    typeName: String,
    matchType: StringMatchType = StringMatchType.Equals,
    ignoreCase: Boolean = false
) = also { ... }
```

### Property-Style Setters

For simple value assignment, matchers expose Kotlin properties with custom setters [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:110-117]():

```kotlin
var name: String
    @JvmSynthetic
    @Deprecated("Property can only be written.", level = DeprecationLevel.ERROR)
    get() = throw NotImplementedError()
    @JvmSynthetic
    set(value) {
        name(value)
    }
```

This enables property-style syntax:

```kotlin
MethodMatcher().apply {
    name = "onCreate"
    returnType = "void"
    paramCount = 1
}
```

### Lambda-Based DSL

For nested matcher construction, inline extension functions provide lambda-based DSL [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:882-954]():

```kotlin
@kotlin.internal.InlineOnly
inline fun methods(init: MethodsMatcher.() -> Unit) = also {
    methods(MethodsMatcher().apply(init))
}

@kotlin.internal.InlineOnly
inline fun addMethod(init: MethodMatcher.() -> Unit) = also {
    addMethod(MethodMatcher().apply(init))
}
```

This enables nested construction with lambda syntax:

```kotlin
ClassMatcher().apply {
    methods {
        add {
            name = "onCreate"
            paramCount = 1
        }
        add {
            name = "onDestroy"
            paramCount = 0
        }
    }
}
```

### Descriptor Convenience Constructors

Core matchers provide constructors accepting Java reflection objects or DEX descriptors [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:77-87]():

```kotlin
constructor(method: Method) {
    descriptor(DexSignUtil.getDescriptor(method))
}

constructor(descriptor: String) {
    descriptor(descriptor)
}
```

The `descriptor()` methods parse complete DEX descriptors and populate multiple fields [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:293-299]():

```kotlin
fun descriptor(descriptor: String) = also {
    val dexMethod = DexMethod(descriptor)
    name(dexMethod.name)
    declaredClass(dexMethod.className)
    returnType(dexMethod.returnTypeName)
    paramTypes(dexMethod.paramTypeNames)
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:311-333](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:110-117](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:882-954](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:77-87](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:293-299]()

## Matcher Collection Utilities

The system provides specialized collection classes in [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:35-307]() to simplify building lists of matchers with type-safe APIs.

### StringMatcherList

`StringMatcherList` [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:35-60]() extends `ArrayList<StringMatcher>` with convenience methods:

```kotlin
fun add(
    usingString: String,
    matchType: StringMatchType = StringMatchType.Contains,
    ignoreCase: Boolean = false
)
```

### FieldMatcherList

`FieldMatcherList` [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:62-130]() extends `ArrayList<FieldMatcher>` with type-focused methods:

```kotlin
fun addForType(typeName: String, matchType: StringMatchType, ignoreCase: Boolean)
fun addForType(clazz: Class<*>)
fun addForName(name: String, matchType: StringMatchType, ignoreCase: Boolean)
```

### NumberEncodeValueMatcherList

`NumberEncodeValueMatcherList` [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:148-253]() provides type-specific numeric matcher creation:

```kotlin
fun add(number: Number)  // Automatically dispatches to correct type
fun addByte(value: Byte)
fun addShort(value: Short)
fun addInt(value: Int)
fun addLong(value: Long)
fun addFloat(value: Float)
fun addDouble(value: Double)
```

### UsingFieldMatcherList

`UsingFieldMatcherList` [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:132-146]() extends `ArrayList<UsingFieldMatcher>` with lambda-based construction:

```kotlin
inline fun add(init: UsingFieldMatcher.() -> Unit)
```

### StringMatchersGroupList

`StringMatchersGroupList` [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:255-307]() organizes string patterns into named groups for batch operations:

```kotlin
fun add(
    groupName: String,
    usingStrings: Collection<String>,
    matchType: StringMatchType = StringMatchType.Contains,
    ignoreCase: Boolean = false
)

inline fun add(
    groupName: String,
    init: StringMatcherList.() -> Unit
)
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:35-60](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:62-130](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:148-253](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:132-146](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:255-307]()

## Serialization Pipeline

### FlatBuffers Integration

All query classes extend `BaseQuery` which provides FlatBuffers serialization through the `innerBuild()` method. The serialization process in [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:207-224]() follows this pattern:

1. **Validation**: Check required fields are set
2. **Recursive serialization**: Serialize nested matchers first  
3. **Vector creation**: Build FlatBuffers vectors for collections
4. **Root object creation**: Create the final query object
5. **Buffer finalization**: Complete the binary serialization

### Descriptor Integration

The system integrates with `DexSignUtil` in [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:30-384]() to handle Java reflection objects and convert them to DEX descriptors. This enables queries to accept both string descriptors and reflection objects:

```kotlin
constructor(method: Method) {
    descriptor(DexSignUtil.getDescriptor(method))
}

constructor(descriptor: String) {
    descriptor(descriptor)  
}
```

The `descriptor()` methods parse full DEX descriptors and automatically populate individual matcher fields like class name, method name, and parameter types.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:77-87](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:293-299](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:280-297]()

## Usage Patterns

### Package-Based Filtering

All primary query classes support package-based filtering to improve performance by limiting search scope:

```kotlin
// Search only in specific packages
searchPackages("com.example.app", "com.example.lib")

// Exclude system packages  
excludePackages("java.", "android.", "androidx.")

// Case-insensitive package matching
ignorePackagesCase(true)
```

### Incremental Query Refinement

Queries support scoped searching where results from one query can be used to narrow subsequent queries:

```kotlin
// First find candidate classes
val candidateClasses = bridge.findClass { /* criteria */ }

// Then search only within those classes  
val specificMethods = bridge.findMethod {
    searchInClass(candidateClasses)
    matcher { /* specific criteria */ }
}
```

### Batch Operations for Performance

For string-based searches across many targets, batch operations provide significant performance improvements:

```kotlin
val keywordGroups = mapOf(
    "Login" to listOf("username", "password", "authenticate"),
    "Network" to listOf("http", "request", "response"),
    "Cache" to listOf("cache", "expire", "invalidate")
)

bridge.batchFindMethodUsingStrings {
    groups(keywordGroups, StringMatchType.Contains, false)
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:86-142](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:198-207]()

---

# Page: Result Data Types

# Result Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



This document provides comprehensive reference documentation for the core result data types returned by DexKit queries. These data types represent parsed DEX entities (classes, methods, fields) with rich metadata and cross-reference capabilities. For information about result collections and data manipulation, see [Data Collections](#7.2).

## Core Result Data Types

DexKit returns three primary result data types from queries, all extending a common `BaseData` foundation that provides unique identification and bridge connectivity.

### Result Type Hierarchy

```mermaid
graph TB
    BaseData["BaseData"]
    ClassData["ClassData"]
    MethodData["MethodData"]
    FieldData["FieldData"]
    AnnotationData["AnnotationData"]
    AnnotationElementData["AnnotationElementData"]
    AnnotationEncodeValue["AnnotationEncodeValue"]
    AnnotationEncodeArrayData["AnnotationEncodeArrayData"]
    
    BaseData --> ClassData
    BaseData --> MethodData  
    BaseData --> FieldData
    BaseData --> AnnotationData
    BaseData --> AnnotationElementData
    BaseData --> AnnotationEncodeArrayData
    
    AnnotationData --> AnnotationElementData
    AnnotationElementData --> AnnotationEncodeValue
    AnnotationEncodeValue --> AnnotationEncodeArrayData
    
    ClassData --> AnnotationData
    MethodData --> AnnotationData
    FieldData --> AnnotationData
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/base/BaseData.kt](), [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-46](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-45](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-42]()

### BaseData Foundation

All result data types inherit from `BaseData`, which provides:

| Property | Type | Description |
|----------|------|-------------|
| `bridge` | `DexKitBridge` | Reference to the source bridge instance |
| `id` | `Int` | Unique identifier within the DEX file |
| `dexId` | `Int` | DEX file identifier for multi-DEX scenarios |

The `BaseData` class provides the `getEncodeId()` method for internal bridge operations and ensures all result types maintain connectivity to their source context.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/base/BaseData.kt]()

### ClassData

`ClassData` represents parsed class information with comprehensive metadata and relationship navigation capabilities.

#### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Full class name (e.g., `java.lang.String`) |
| `simpleName` | `String` | Simple class name (e.g., `String`) |
| `descriptor` | `String` | DEX descriptor format |
| `modifiers` | `Int` | Access flags and modifiers |
| `sourceFile` | `String` | Source file name if available |
| `isArray` | `Boolean` | Whether this represents an array type |

#### Relationship Navigation

```mermaid
graph LR
    ClassData["ClassData"]
    SuperClass["superClass: ClassData?"]
    Interfaces["interfaces: ClassDataList"]
    Methods["methods: MethodDataList"] 
    Fields["fields: FieldDataList"]
    Annotations["annotations: List<AnnotationData>"]
    
    ClassData --> SuperClass
    ClassData --> Interfaces
    ClassData --> Methods
    ClassData --> Fields
    ClassData --> Annotations
```

#### Reflection Integration

`ClassData` provides seamless integration with Java reflection:

- `getInstance(classLoader: ClassLoader): Class<*>` - Load the actual class
- `getSuperClassInstance(classLoader: ClassLoader): Class<*>?` - Load superclass
- `getInterfaceInstances(classLoader: ClassLoader): List<Class<*>>` - Load interfaces

#### Query Capabilities

`ClassData` supports nested searches within the class scope:
- `findMethod(init: FindMethod.() -> Unit): MethodDataList`
- `findField(init: FindField.() -> Unit): FieldDataList`

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-286]()

### MethodData

`MethodData` provides detailed method information including bytecode analysis and call relationships.

#### Method Identification

| Property | Type | Description |
|----------|------|-------------|
| `methodSign` | `String` | Complete method signature |
| `className` | `String` | Declaring class name |
| `methodName` / `name` | `String` | Method name |
| `descriptor` | `String` | Method descriptor |
| `modifiers` | `Int` | Access flags including custom `ACC_DECLARED_SYNCHRONIZED` |

#### Method Type Classification

```mermaid
graph TB
    MethodData["MethodData"]
    IsConstructor["isConstructor: Boolean"]
    IsStaticInitializer["isStaticInitializer: Boolean"] 
    IsMethod["isMethod: Boolean"]
    
    MethodData --> IsConstructor
    MethodData --> IsStaticInitializer
    MethodData --> IsMethod
    
    IsConstructor -->|"name == '<init>'"| Constructor["Constructor Method"]
    IsStaticInitializer -->|"name == '<clinit>'"| StaticInit["Static Initializer"]
    IsMethod -->|"normal method"| NormalMethod["Regular Method"]
```

#### Parameter and Return Type Information

| Property | Type | Description |
|----------|------|-------------|
| `paramTypeNames` | `List<String>` | Parameter type names |
| `paramCount` | `Int` | Number of parameters |
| `returnTypeName` | `String` | Return type name |
| `paramTypes` | `ClassDataList` | Parameter type `ClassData` objects |
| `returnType` | `ClassData?` | Return type `ClassData` |
| `paramNames` | `List<String?>?` | Parameter names if available |

#### Bytecode and Usage Analysis

`MethodData` provides rich bytecode analysis capabilities:

| Property | Type | Description |
|----------|------|-------------|
| `opCodes` | `List<Int>` | Raw opcodes (0-255 range) |
| `opNames` | `List<String>` | Smali instruction names |
| `callers` | `MethodDataList` | Methods that call this method |
| `invokes` | `MethodDataList` | Methods called by this method |
| `usingStrings` | `List<String>` | String literals used in method |
| `usingFields` | `List<UsingFieldData>` | Fields accessed by method |

#### Annotation Support

Methods support both direct annotations and parameter annotations:
- `annotations: List<AnnotationData>` - Method-level annotations
- `paramAnnotations: List<List<AnnotationData>>` - Per-parameter annotations

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-344]()

### FieldData

`FieldData` represents field metadata with access pattern analysis.

#### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `fieldName` / `name` | `String` | Field name |
| `className` | `String` | Declaring class name |
| `typeName` | `String` | Field type name |
| `typeSign` | `String` | Type signature |
| `descriptor` | `String` | Field descriptor |
| `modifiers` | `Int` | Access flags |

#### Relationships and Usage

```mermaid
graph TB
    FieldData["FieldData"]
    DeclaredClass["declaredClass: ClassData"]
    Type["type: ClassData"]
    Readers["readers: MethodDataList"]
    Writers["writers: MethodDataList"]
    Annotations["annotations: List<AnnotationData>"]
    
    FieldData --> DeclaredClass
    FieldData --> Type
    FieldData --> Readers
    FieldData --> Writers
    FieldData --> Annotations
    
    Readers --> ReadAccess["iget-*, sget-* instructions"]
    Writers --> WriteAccess["iput-*, sput-* instructions"]
```

The `readers` and `writers` properties provide valuable insight into field usage patterns by tracking which methods access the field through specific bytecode instructions.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-216]()

## Annotation Data Types

DexKit provides comprehensive annotation parsing with support for complex nested structures and all annotation value types.

### Annotation Structure Hierarchy

```mermaid
graph TB
    AnnotationData["AnnotationData"]
    AnnotationElementData["AnnotationElementData"]
    AnnotationEncodeValue["AnnotationEncodeValue"]
    AnnotationEncodeArrayData["AnnotationEncodeArrayData"]
    
    AnnotationData -->|"elements: List"| AnnotationElementData
    AnnotationElementData -->|"value"| AnnotationEncodeValue
    AnnotationEncodeValue -->|"ArrayValue type"| AnnotationEncodeArrayData
    AnnotationEncodeArrayData -->|"values: List"| AnnotationEncodeValue
    
    AnnotationEncodeValue -->|"TypeValue"| ClassData
    AnnotationEncodeValue -->|"MethodValue"| MethodData
    AnnotationEncodeValue -->|"EnumValue"| FieldData
    AnnotationEncodeValue -->|"AnnotationValue"| AnnotationData
```

### AnnotationData

`AnnotationData` represents a complete annotation instance:

| Property | Type | Description |
|----------|------|-------------|
| `typeDescriptor` | `String` | Annotation type descriptor |
| `typeName` | `String` | Annotation type name |
| `visibility` | `AnnotationVisibilityType?` | Visibility scope |
| `elements` | `List<AnnotationElementData>` | Annotation elements |

### AnnotationEncodeValue

`AnnotationEncodeValue` handles the complex type system of annotation values, supporting all possible annotation value types:

#### Supported Value Types

| Type | Accessor Method | Description |
|------|----------------|-------------|
| `ByteValue` | `byteValue()` | Byte primitive |
| `ShortValue` | `shortValue()` | Short primitive |
| `CharValue` | `charValue()` | Character primitive |
| `IntValue` | `intValue()` | Integer primitive |
| `LongValue` | `longValue()` | Long primitive |
| `FloatValue` | `floatValue()` | Float primitive |
| `DoubleValue` | `doubleValue()` | Double primitive |
| `BoolValue` | `boolValue()` | Boolean primitive |
| `StringValue` | `stringValue()` | String literal |
| `TypeValue` | `typeValue()` | Class reference |
| `MethodValue` | `methodValue()` | Method reference |
| `EnumValue` | `enumValue()` | Enum constant |
| `ArrayValue` | `arrayValue()` | Array of values |
| `AnnotationValue` | `annotationValue()` | Nested annotation |
| `NullValue` | `isNullValue()` | Null value |

The class provides a generic `numberValue()` method for numeric types and proper type checking before value extraction.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationData.kt:33-79](), [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationEncodeValue.kt:45-209](), [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationElementData.kt:31-58]()

## Data Relationships and Bridge Integration

Result data types maintain strong connectivity through the `DexKitBridge`, enabling efficient cross-reference navigation and lazy-loaded relationships.

### Bridge Integration Pattern

```mermaid
sequenceDiagram
    participant Query as "Query Object"
    participant Bridge as "DexKitBridge" 
    participant Native as "Native Engine"
    participant Result as "Result Data"
    
    Query->>Bridge: "findMethod/findClass/findField"
    Bridge->>Native: "FlatBuffer serialized query"
    Native->>Bridge: "FlatBuffer serialized results"
    Bridge->>Result: "MethodData.from(bridge, meta)"
    Result->>Bridge: "Lazy property access"
    Bridge->>Native: "Additional metadata requests"
    Native->>Result: "Related data (annotations, etc.)"
```

### Cross-Reference Navigation

All result types support efficient navigation through relationships:

- **ClassData** → methods, fields, superclass, interfaces
- **MethodData** → declaring class, parameter types, return type, callers, invokes
- **FieldData** → declaring class, type, readers, writers

These relationships are implemented as lazy properties that query the bridge on first access, providing efficient memory usage while maintaining comprehensive navigation capabilities.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:440-590]()

---

# Page: Wrapper Classes and Utilities

# Wrapper Classes and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit-android/proguard-rules.pro](dexkit-android/proguard-rules.pro)
- [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt](dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt](dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt)

</details>



This document covers the wrapper classes and utility components that provide Java/Kotlin-friendly interfaces to DexKit's native analysis results. These classes bridge the gap between DexKit's high-performance C++ core and Java reflection, while providing essential utilities for data conversion, caching, and opcode handling.

For information about the primary query and result system, see [Query System](#3.2) and [Result System](#3.3). For details about the native core implementation, see [Native Core Engine](#2).

## Wrapper Class Architecture

The wrapper classes provide lightweight representations of DEX entities that can be easily serialized, compared, and converted to actual Java reflection objects. All wrapper classes implement the `ISerializable` interface for consistent serialization behavior.

```mermaid
graph TD
    subgraph "Wrapper Classes"
        ISerializable["ISerializable<br/>Interface"]
        DexClass["DexClass<br/>typeName"]
        DexMethod["DexMethod<br/>className, name<br/>paramTypeNames, returnTypeName"]
        DexField["DexField<br/>className, name, typeName"]
    end
    
    subgraph "Input Sources"
        Descriptor1["Class Descriptor<br/>Ljava/lang/String;"]
        Descriptor2["Method Descriptor<br/>Ljava/lang/String;->toString()Ljava/lang/String;"]
        Descriptor3["Field Descriptor<br/>Ljava/lang/String;->value:[C"]
        ReflectionClass["Class<?>"]
        ReflectionMethod["Method"]
        ReflectionField["Field"]
        Constructor["Constructor<?>"]
    end
    
    subgraph "Output Targets"
        ClassInstance["Class<?> getInstance()"]
        MethodInstance["Method getMethodInstance()"]
        FieldInstance["Field getFieldInstance()"]
        ConstructorInstance["Constructor<?> getConstructorInstance()"]
    end
    
    ISerializable --> DexClass
    ISerializable --> DexMethod
    ISerializable --> DexField
    
    Descriptor1 --> DexClass
    ReflectionClass --> DexClass
    DexClass --> ClassInstance
    
    Descriptor2 --> DexMethod
    ReflectionMethod --> DexMethod
    Constructor --> DexMethod
    DexMethod --> MethodInstance
    DexMethod --> ConstructorInstance
    
    Descriptor3 --> DexField
    ReflectionField --> DexField
    DexField --> FieldInstance
```

**Wrapper Class Data Flow**
Sources: [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt:25-49](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:30-93](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:33-183](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt:31-125]()

## Core Wrapper Classes

### DexClass

The `DexClass` wrapper represents a class or interface with its type information:

| Property | Type | Description |
|----------|------|-------------|
| `typeName` | `String` | Fully qualified class name (e.g., "java.lang.String") |
| `className` | `String` | Alias for `typeName` |
| `simpleName` | `String` | Class name without package (e.g., "String") |
| `isArray` | `Boolean` | Whether this represents an array type |

The class supports construction from descriptor strings [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:53-55]() or existing `Class<?>` objects [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:64-66](). It can be converted back to a `Class<?>` instance using `getInstance(ClassLoader)` [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:76-78]().

### DexMethod

The `DexMethod` wrapper represents methods and constructors with complete signature information:

| Property | Type | Description |
|----------|------|-------------|
| `className` | `String` | Declaring class name |
| `name` | `String` | Method name (`<init>` for constructors, `<clinit>` for static initializers) |
| `paramTypeNames` | `List<String>` | Parameter type names in order |
| `returnTypeName` | `String` | Return type name |
| `methodSign` | `String` | Method signature in DEX format (lazy) |

The class provides convenience properties for method type detection [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:69-83]():

- `isConstructor`: Returns `true` if `name == "<init>"`
- `isStaticInitializer`: Returns `true` if `name == "<clinit>"`  
- `isMethod`: Returns `true` for regular methods

### DexField

The `DexField` wrapper represents field declarations:

| Property | Type | Description |
|----------|------|-------------|
| `className` | `String` | Declaring class name |
| `name` | `String` | Field name |
| `typeName` | `String` | Field type name |
| `typeSign` | `String` | Field type signature in DEX format (lazy) |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:38-44](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:41-84](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt:39-56]()

## Serialization Interface

The `ISerializable` interface provides a unified serialization mechanism for all wrapper classes:

```mermaid
graph LR
    subgraph "Serialization Flow"
        Descriptor["Descriptor String<br/>Various formats"]
        Deserialize["ISerializable.deserialize()"]
        AutoDetect["Auto-detect Type<br/>Based on format"]
        WrapperInstance["DexClass/DexMethod/DexField"]
        Serialize["serialize()"]
        ToStringResult["toString() result"]
    end
    
    Descriptor --> Deserialize
    Deserialize --> AutoDetect
    AutoDetect --> WrapperInstance
    WrapperInstance --> Serialize
    Serialize --> ToStringResult
    ToStringResult --> Descriptor
```

**Serialization Type Detection**

The `deserialize()` method automatically detects the wrapper type based on descriptor format [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt:36-43]():

- No `->`: Class descriptor → `DexClass`
- Contains `->` but no `:` after: Method descriptor → `DexMethod`  
- Contains both `->` and `:`: Field descriptor → `DexField`

Sources: [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt:25-49]()

## Reflection Integration

### InstanceUtil

The `InstanceUtil` object handles conversion from wrapper classes back to Java reflection objects, with comprehensive caching for performance optimization:

```mermaid
graph TB
    subgraph "Cache Layer"
        ConstructorCache["constructorCache<br/>WeakCache<Class<?>, Constructor<?>[]>"]
        FieldsCache["fieldsCache<br/>WeakCache<Class<?>, Field[]>"]
        MethodsCache["methodsCache<br/>WeakCache<Class<?>, Method[]>"]
        SignCache["signCache<br/>WeakCache<Any, String>"]
    end
    
    subgraph "Conversion Methods"
        GetClassInstance["getClassInstance()<br/>ClassLoader + DexClass → Class<?>"]
        GetFieldInstance["getFieldInstance()<br/>ClassLoader + DexField → Field"]
        GetMethodInstance["getMethodInstance()<br/>ClassLoader + DexMethod → Method"]
        GetConstructorInstance["getConstructorInstance()<br/>ClassLoader + DexMethod → Constructor<?>"]
    end
    
    subgraph "Class Loading"
        ClassLoader["ClassLoader"]
        PrimitiveTypes["Primitive Type Mapping<br/>boolean, byte, char, etc."]
        ArrayTypes["Array Type Handling<br/>Recursive construction"]
        RegularClasses["Regular Class Loading<br/>classLoader.loadClass()"]
    end
    
    GetClassInstance --> ConstructorCache
    GetFieldInstance --> FieldsCache
    GetMethodInstance --> MethodsCache
    GetConstructorInstance --> ConstructorCache
    
    GetClassInstance --> PrimitiveTypes
    GetClassInstance --> ArrayTypes
    GetClassInstance --> RegularClasses
    
    ClassLoader --> GetClassInstance
    ClassLoader --> GetFieldInstance
    ClassLoader --> GetMethodInstance
    ClassLoader --> GetConstructorInstance
```

**Reflection Resolution Process**

The `InstanceUtil` implements sophisticated lookup algorithms that search through class hierarchies [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:68-86]():

1. Load the declaring class using `ClassLoader`
2. Cache and retrieve declared members (fields/methods/constructors)
3. Match by name and signature using cached type signatures
4. Traverse superclass hierarchy if not found in current class
5. Set `isAccessible = true` on found members
6. Throw appropriate exceptions if not found

Sources: [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:36-133]()

## Utility Classes

### OpCodeUtil

The `OpCodeUtil` provides bidirectional conversion between numeric DEX opcodes and their smali instruction names:

| Method | Parameters | Returns | Description |
|--------|------------|---------|-------------|
| `getOpFormat()` | `opcode: Int` | `String` | Convert opcode to smali format |
| `getOpCode()` | `opFormat: String` | `Int` | Convert smali format to opcode |

The utility maintains a comprehensive mapping of 284 opcodes [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt:27-284](), including standard DEX instructions like `invoke-virtual`, `iget-object`, arithmetic operations, and newer instructions like `invoke-polymorphic`.

### WeakCache

The `WeakCache` class provides thread-safe caching with automatic memory management:

```mermaid
graph LR
    subgraph "WeakCache Architecture"
        WeakHashMap["WeakHashMap<K, V><br/>Automatic cleanup"]
        ReadWriteLock["ReentrantReadWriteLock<br/>Thread safety"]
        GetMethod["get(key, block)<br/>Lazy computation"]
        SynchronizedBlock["synchronized(key)<br/>Double-checked locking"]
    end
    
    subgraph "Usage Pattern"
        CheckCache["Check cache"]
        ComputeValue["Compute value<br/>if not found"]
        StoreResult["Store in cache"]
        ReturnValue["Return value"]
    end
    
    GetMethod --> CheckCache
    CheckCache --> ComputeValue
    ComputeValue --> StoreResult
    StoreResult --> ReturnValue
    
    WeakHashMap --> GetMethod
    ReadWriteLock --> GetMethod
    SynchronizedBlock --> ComputeValue
```

**Cache Safety Model**

The cache is designed for singleton object keys with double-checked locking [dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt:43-51]():

1. Read lock for cache lookup
2. If miss, synchronize on the key object
3. Double-check after acquiring lock
4. Compute value and store with write lock
5. Weak references allow automatic cleanup

Sources: [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt:25-320](), [dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt:29-75]()

## Integration with Query Results

The wrapper classes integrate seamlessly with DexKit's query system, where native search results are converted to wrapper objects for easy manipulation:

```mermaid
graph TD
    subgraph "Native Results"
        ClassData["ClassData<br/>from C++ engine"]
        MethodData["MethodData<br/>from C++ engine"]
        FieldData["FieldData<br/>from C++ engine"]
    end
    
    subgraph "Wrapper Conversion"
        ClassDataToDexClass["ClassData.toDexClass()"]
        MethodDataToDexMethod["MethodData.toDexMethod()"]
        FieldDataToDexField["FieldData.toDexField()"]
    end
    
    subgraph "Wrapper Objects"
        DexClassInstance["DexClass instances"]
        DexMethodInstance["DexMethod instances"]
        DexFieldInstance["DexField instances"]
    end
    
    subgraph "Reflection Conversion"
        WrapperToReflection["InstanceUtil conversion"]
        ReflectionObjects["Class<?>, Method, Field<br/>Constructor<?> objects"]
    end
    
    ClassData --> ClassDataToDexClass
    MethodData --> MethodDataToDexMethod
    FieldData --> FieldDataToDexField
    
    ClassDataToDexClass --> DexClassInstance
    MethodDataToDexMethod --> DexMethodInstance
    FieldDataToDexField --> DexFieldInstance
    
    DexClassInstance --> WrapperToReflection
    DexMethodInstance --> WrapperToReflection
    DexFieldInstance --> WrapperToReflection
    
    WrapperToReflection --> ReflectionObjects
```

**Wrapper Integration Flow**

This integration allows for smooth data flow from high-performance native search through type-safe wrapper objects to usable Java reflection instances, with caching optimizations throughout the pipeline.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:44-46](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:141-157](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt:97-100](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:75-78]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CMakeLists.txt](Core/CMakeLists.txt)
- [build.gradle](build.gradle)
- [demo/build.gradle](demo/build.gradle)
- [dexkit-android/build.gradle](dexkit-android/build.gradle)
- [dexkit/build.gradle](dexkit/build.gradle)
- [dexkit/src/main/cpp/CMakeLists.txt](dexkit/src/main/cpp/CMakeLists.txt)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [settings.gradle](settings.gradle)

</details>



This document describes the Gradle-based build system for DexKit, including the multi-module project structure, dual-platform native compilation strategy (Android and host machine), and the publishing/documentation pipeline. For information on using the published artifacts, see [Installation and Setup](#5.1). For details on the native C++ code being compiled, see [Native Core Engine](#2).

## Module Structure

DexKit is organized as a multi-module Gradle project with five modules, each serving a distinct purpose in the build and distribution pipeline.

```mermaid
graph TB
    subgraph "Published Modules"
        ANDROID["dexkit-android<br/>Android Library<br/>AAR artifact"]
        HOST["dexkit<br/>Java Library<br/>JAR + native libs"]
    end
    
    subgraph "Internal Modules"
        DEMO["demo<br/>Android Application<br/>Test fixture APK"]
        MAIN["main<br/>CLI Application<br/>Command-line tool"]
        LINT["lint-rules<br/>Custom Lint Rules<br/>DexKitCreateDetector"]
    end
    
    subgraph "Shared Resources"
        JAVASRC["Java/Kotlin Sources<br/>dexkit/src/main/java"]
        CORESRC["C++ Core Library<br/>Core/dexkit"]
        SCHEMAS["FlatBuffers Schemas<br/>Core/dexkit/schema"]
    end
    
    ANDROID -->|"source sets"| JAVASRC
    HOST -->|"source sets"| JAVASRC
    ANDROID -->|"CMake externalNativeBuild"| CORESRC
    HOST -->|"gradle-cmake plugin"| CORESRC
    CORESRC -->|"includes"| SCHEMAS
    
    ANDROID -->|"lintPublish"| LINT
    MAIN -->|"depends on"| HOST
    DEMO -->|"compileOnly"| HOST
    DEMO -->|"implementation"| ANDROID
    HOST -->|"evaluationDependsOn"| DEMO
    HOST -->|"uses APK for tests"| DEMO
    
    ANDROID -->|"publishes to Maven Central"| MAVEN[Maven Central Repository]
```

**Module Descriptions:**

| Module | Type | Purpose | Output |
|--------|------|---------|--------|
| `:dexkit-android` | Android Library | Runtime library for Android devices | AAR with native libraries for Android ABIs |
| `:dexkit` | Java Library | Library for host machine (testing, CLI) | JAR with native libraries for host OS |
| `:demo` | Android Application | Example app and test fixture | Obfuscated APK used in test suite |
| `:main` | Java Application | Command-line interface tool | Executable JAR |
| `:lint-rules` | Java Library | Custom lint checks for API usage | Lint rule JAR |

**Sources:** [settings.gradle:17-21](), [build.gradle:1-35]()

## Dual-Platform Compilation Strategy

DexKit employs a dual-compilation approach where the same Kotlin/Java source code and C++ core library are compiled for two different target platforms. This strategy enables both runtime usage on Android devices and local development/testing on developer machines.

```mermaid
graph LR
    subgraph "Shared Source Code"
        KOTLIN["Kotlin/Java API<br/>DexKitBridge<br/>Query Builders<br/>Result Classes"]
        CPP["C++ Core<br/>dexkit.cpp<br/>dex_item.cpp<br/>native-bridge.cpp"]
    end
    
    subgraph "Android Target"
        AGP["Android Gradle Plugin<br/>com.android.library"]
        NDK["Android NDK 26.1<br/>Clang/LLVM"]
        CMAKE_ANDROID["CMakeLists.txt<br/>dexkit-android/"]
        AAR["dexkit-2.0.7.aar<br/>arm64-v8a, armeabi-v7a<br/>x86, x86_64"]
    end
    
    subgraph "Host Target"
        JGP["Java Gradle Plugin<br/>java-library"]
        HOST_COMPILER["Host Compiler<br/>GCC/Clang/MSVC"]
        CMAKE_HOST["CMakeLists.txt<br/>dexkit/src/main/cpp/"]
        JAR["dexkit.jar + libdexkit.so/.dll/.dylib<br/>Host machine architecture"]
    end
    
    KOTLIN -->|"source sets main"| AGP
    KOTLIN -->|"source sets main"| JGP
    CPP -->|"externalNativeBuild"| CMAKE_ANDROID
    CPP -->|"gradle-cmake"| CMAKE_HOST
    
    AGP --> NDK
    NDK --> CMAKE_ANDROID
    CMAKE_ANDROID --> AAR
    
    JGP --> HOST_COMPILER
    HOST_COMPILER --> CMAKE_HOST
    CMAKE_HOST --> JAR
```

**Source Code Sharing:**

The `:dexkit-android` module references the Java/Kotlin sources from the `:dexkit` module using source sets configuration:

[dexkit-android/build.gradle:87-92]()
```
sourceSets {
    main {
        manifest.srcFile("AndroidManifest.xml")
        java.setSrcDirs(["${project(':dexkit').projectDir}/src/main/java"])
    }
}
```

This ensures both modules compile identical API surface code, differing only in their native library compilation targets.

**Sources:** [dexkit-android/build.gradle:87-92](), [dexkit/build.gradle:1-93]()

## Android Library Module Configuration

The `:dexkit-android` module produces an Android AAR library containing native libraries for multiple Android ABIs. It uses the Android Gradle Plugin with external CMake build support.

### Build Configuration

```mermaid
graph TB
    BUILD_GRADLE["build.gradle<br/>Android Library Plugin"]
    
    subgraph "Build Configuration"
        CONFIG["compileSdk: 34<br/>minSdk: 21<br/>targetSdk: 34<br/>ndkVersion: 26.1.10909125"]
        NAMESPACE["namespace:<br/>org.luckypray.dexkit"]
    end
    
    subgraph "CMake Configuration"
        CMAKE_PATH["externalNativeBuild<br/>path: CMakeLists.txt<br/>version: 3.18.1"]
        CMAKE_ARGS["arguments:<br/>-DANDROID_STL=none"]
        COMPILER_FLAGS["cppFlags: -std=c++20<br/>cFlags: -std=c18<br/>Common flags:<br/>-fno-rtti -fno-exceptions<br/>-fvisibility=hidden"]
    end
    
    subgraph "Build Variants"
        RELEASE["Release<br/>-Oz -DNDEBUG<br/>-flto=full<br/>-Wl,--gc-sections<br/>-Wl,--strip-all"]
        DEBUG["Debug<br/>-Og optimization"]
    end
    
    BUILD_GRADLE --> CONFIG
    BUILD_GRADLE --> CMAKE_PATH
    CMAKE_PATH --> CMAKE_ARGS
    CMAKE_PATH --> COMPILER_FLAGS
    BUILD_GRADLE --> RELEASE
    BUILD_GRADLE --> DEBUG
```

### CMake Arguments and Compiler Flags

[dexkit-android/build.gradle:26-44]()

**Base Flags (Debug and Release):**
- `-std=c++20`: C++20 standard for core library features
- `-std=c18`: C18 standard for C code
- `-funwind-tables`, `-fasynchronous-unwind-tables`: Stack unwinding for crash reporting
- `-fno-rtti`, `-fno-exceptions`: Disable runtime type information and exceptions (reduces binary size)
- `-fvisibility=hidden`, `-fvisibility-inlines-hidden`: Hide symbols by default (reduces exported symbol count)
- `-DANDROID_STL=none`: No STL linking (uses libc++ from NDK implicitly)

**Release-Specific Optimizations** [dexkit-android/build.gradle:47-74]():
- `-Oz`: Optimize for size (more aggressive than `-Os`)
- `-DNDEBUG`: Disable assertions
- `-flto=full`: Full link-time optimization
- `-ffunction-sections`, `-fdata-sections`: Place functions/data in separate sections
- `-Wl,--gc-sections`: Remove unused sections at link time
- `-Wl,--exclude-libs,ALL`: Hide symbols from static libraries
- `-Wl,--strip-all`: Strip all symbols from binary
- `-Wl,-z,max-page-size=16384`: Set page size for Android

**Debug-Specific Flags** [dexkit-android/build.gradle:77-83]():
- `-Og`: Optimize for debugging experience

### Dependencies

[dexkit-android/build.gradle:115-126]()

| Dependency | Version | Purpose |
|------------|---------|---------|
| `com.google.flatbuffers:flatbuffers-java` | 23.5.26 | FlatBuffers serialization runtime |
| `dev.rikka.ndk.thirdparty:cxx` | 1.2.0 | libc++ for Android (no STL mode) |
| `org.jetbrains.kotlin:kotlin-stdlib` | ≥1.5.0 | Kotlin standard library |
| `:lint-rules` (lintPublish) | N/A | Custom lint checks for API misuse |

**Sources:** [dexkit-android/build.gradle:15-126]()

## Host Library Module Configuration

The `:dexkit` module produces a JAR file and native library for the host machine (Linux, macOS, Windows). It uses the `io.github.tomtzook.gradle-cmake` plugin to integrate CMake builds into Gradle.

```mermaid
graph TB
    BUILD_GRADLE["build.gradle<br/>Java Library Plugin"]
    
    subgraph "CMake Plugin Configuration"
        CMAKE_PLUGIN["io.github.tomtzook.gradle-cmake<br/>version 1.2.2"]
        CMAKE_TARGET["target: main<br/>cmakeLists:<br/>src/main/cpp/CMakeLists.txt<br/>targetMachines: host<br/>generator: ninja"]
        CMAKE_FLAGS["BUILD_TYPE: Release<br/>CXX_FLAGS: -O3 -DNDEBUG<br/>C_FLAGS: -O3 -DNDEBUG"]
    end
    
    subgraph "Custom Build Tasks"
        CMAKE_BUILD["cmakeBuild<br/>Compiles native library"]
        COPY_LIB["copyLibrary<br/>Extracts .so/.dll/.dylib<br/>to build/library/"]
        COPY_DEMO["copyReleaseDemo<br/>Copies demo-release.apk<br/>to dexkit/apk/demo.apk"]
        JAR_TASK["jar<br/>Packages Java classes<br/>and native library"]
    end
    
    subgraph "Test Configuration"
        TEST_TASK["test<br/>Runs unit tests"]
        TEST_PROPS["systemProperty:<br/>java.library.path<br/>apk.path"]
    end
    
    BUILD_GRADLE --> CMAKE_PLUGIN
    CMAKE_PLUGIN --> CMAKE_TARGET
    CMAKE_TARGET --> CMAKE_FLAGS
    
    CMAKE_BUILD --> COPY_LIB
    COPY_LIB --> JAR_TASK
    
    COPY_DEMO --> TEST_TASK
    COPY_LIB --> TEST_TASK
    TEST_PROPS --> TEST_TASK
```

### CMake Plugin Configuration

[dexkit/build.gradle:9-27]()

The plugin configuration specifies:
- **CMakeLists location**: `src/main/cpp/CMakeLists.txt`
- **Target machine**: `machines.host` (detects current OS/architecture)
- **Generator**: `ninja` (fast parallel build system)
- **Build type**: `Release` with `-O3 -DNDEBUG` optimization flags

### Custom Build Tasks

**`copyLibrary` Task** [dexkit/build.gradle:54-68]():

Extracts the compiled native library from the CMake output directory and flattens it into `build/library/`:
- Input: `build/cmake/**/*.{so,dll,dylib}`
- Output: `build/library/libdexkit.{so,dll,dylib}`
- Depends on: `cmakeBuild`
- Depended by: `jar`, `testClasses`

**`copyReleaseDemo` Task** [dexkit/build.gradle:71-88]():

Copies the obfuscated demo APK for use in unit tests:
- Input: `demo/build/outputs/apk/release/*.apk`
- Output: `dexkit/apk/demo.apk`
- Depends on: `demo:assembleRelease`
- Depended by: `testClasses`

### Test Configuration

[dexkit/build.gradle:43-46]()

Unit tests require access to the native library and demo APK:
- `java.library.path`: Points to `build/library/` for JNI library loading
- `apk.path`: Points to `dexkit/apk/` for test fixture APK access

The `:dexkit` module uses `evaluationDependsOn(":demo")` [dexkit/build.gradle:93]() to ensure the demo module is evaluated before test tasks run.

**Sources:** [dexkit/build.gradle:1-93]()

## Native Build Configuration

Both the Android and host modules compile the same C++ core library using CMake, but with different toolchains and configuration files.

### CMakeLists.txt Structure

**Host CMakeLists.txt** [dexkit/src/main/cpp/CMakeLists.txt:1-26]():

```mermaid
graph TB
    CMAKE_PROJECT["cmake_minimum_required: 3.4.1...3.27<br/>project: dexkit<br/>C++ standard: 20"]
    
    subgraph "Core Library Integration"
        CORE_SUBDIR["add_subdirectory:<br/>../../../../Core<br/>binary_dir: Core"]
        CORE_TARGET["dexkit_static<br/>Static library from Core/"]
    end
    
    subgraph "JNI Integration"
        JNI_FIND["find_package(JNI REQUIRED)"]
        JNI_INCLUDE["include_directories:<br/>JAVA_INCLUDE_PATH<br/>JAVA_INCLUDE_PATH2"]
    end
    
    subgraph "Build Targets"
        SHARED_LIB["add_library:<br/>dexkit SHARED<br/>native-bridge.cpp"]
        LINK["target_link_libraries:<br/>dexkit_static"]
    end
    
    CMAKE_PROJECT --> CORE_SUBDIR
    CORE_SUBDIR --> CORE_TARGET
    CMAKE_PROJECT --> JNI_FIND
    JNI_FIND --> JNI_INCLUDE
    CMAKE_PROJECT --> SHARED_LIB
    SHARED_LIB --> LINK
    CORE_TARGET --> LINK
```

### Key CMake Configuration

**C++ Standard**: C++20 is required for features used in the core library (e.g., concepts, ranges, coroutines).

**Core Library Linking**: The `Core/` directory is added as a subdirectory, which builds the static library `dexkit_static`. This library contains:
- `dexkit.cpp`, `dex_item.cpp` (orchestrator and parser)
- Matcher implementations
- Bean classes
- Third-party dependencies (slicer, parallel-hashmap, ThreadPool, AhoCorasick)

**JNI Integration**: The `find_package(JNI)` command locates the Java Native Interface headers. The variables `JAVA_INCLUDE_PATH` and `JAVA_INCLUDE_PATH2` are added to the include search path for compiling `native-bridge.cpp`.

**Shared Library Output**: The final target is a shared library (`libdexkit.so` on Linux, `libdexkit.dll` on Windows, `libdexkit.dylib` on macOS) that exports JNI functions.

**Optional Logging Control** [dexkit/src/main/cpp/CMakeLists.txt:15-19]():

The `DISABLE_DEXKIT_LOG` CMake option can be enabled to define `-DNDEXKIT_LOG`, which disables native logging macros in the C++ code.

**Sources:** [dexkit/src/main/cpp/CMakeLists.txt:1-26]()

### Android CMakeLists.txt Differences

While not shown in the provided files, the Android module's `CMakeLists.txt` (at `dexkit-android/CMakeLists.txt`) follows a similar structure but uses Android NDK toolchains configured via the Android Gradle Plugin's `externalNativeBuild` block. The key difference is that Android builds compile for multiple ABIs (arm64-v8a, armeabi-v7a, x86, x86_64) while host builds target only the current machine architecture.

## Build Task Dependencies and Execution Order

The build system defines custom tasks with specific dependency relationships to ensure correct build ordering, especially for cross-module dependencies and test preparation.

```mermaid
graph TB
    subgraph "Demo Module Tasks"
        DEMO_ASSEMBLE["demo:assembleRelease<br/>Builds obfuscated APK"]
    end
    
    subgraph "Host Module Native Build"
        CMAKE_BUILD["dexkit:cmakeBuild<br/>Compiles C++ core"]
        COPY_LIBRARY["dexkit:copyLibrary<br/>Extracts native libs<br/>dependsOn: cmakeBuild"]
    end
    
    subgraph "Host Module Packaging"
        JAR["dexkit:jar<br/>Packages JAR<br/>dependsOn: copyLibrary"]
        COPY_DEMO["dexkit:copyReleaseDemo<br/>Copies demo APK<br/>dependsOn: demo:assembleRelease"]
    end
    
    subgraph "Host Module Testing"
        TEST_CLASSES["dexkit:testClasses<br/>Compiles test code<br/>dependsOn: copyLibrary<br/>dependsOn: copyReleaseDemo"]
        TEST["dexkit:test<br/>Runs unit tests<br/>dependsOn: testClasses"]
    end
    
    subgraph "Android Module Packaging"
        ANDROID_ASSEMBLE["dexkit-android:assemble<br/>Builds AAR with natives"]
    end
    
    subgraph "Documentation"
        DOKKA["dexkit-android:dokkaHtml<br/>Generates KDoc HTML"]
        UPDATE_KDOC["dexkit-android:updateKDoc<br/>Deploys to GitHub Pages<br/>dependsOn: dokkaHtml"]
    end
    
    CMAKE_BUILD --> COPY_LIBRARY
    COPY_LIBRARY --> JAR
    COPY_LIBRARY --> TEST_CLASSES
    
    DEMO_ASSEMBLE --> COPY_DEMO
    COPY_DEMO --> TEST_CLASSES
    TEST_CLASSES --> TEST
    
    DOKKA --> UPDATE_KDOC
```

### Evaluation Dependencies

[dexkit/build.gradle:93]()

The `:dexkit` module uses `evaluationDependsOn(":demo")` to ensure the `:demo` module's configuration is evaluated first. This is necessary because:
1. The `:dexkit` module's `copyReleaseDemo` task depends on `demo:assembleRelease`
2. Without evaluation dependency, Gradle might not configure the `:demo` module before attempting to reference its tasks

### Task Execution Flow

**For building the host library:**
```
cmakeBuild → copyLibrary → jar
```

**For running tests:**
```
demo:assembleRelease → copyReleaseDemo → testClasses → test
                      ↑
cmakeBuild → copyLibrary → testClasses
```

**For publishing Android library:**
```
dexkit-android:externalNativeBuild → dexkit-android:assemble → publish
```

**Sources:** [dexkit/build.gradle:53-91](), [dexkit/build.gradle:93]()

## Publishing Configuration

The `:dexkit-android` module is published to Maven Central using the `com.vanniktech.maven.publish` plugin. The `:dexkit` host module is not published as it is intended for local development and testing only.

### Maven Publishing Configuration

[dexkit-android/build.gradle:128-162]()

```mermaid
graph TB
    subgraph "Publishing Configuration"
        PLUGIN["com.vanniktech.maven.publish<br/>version 0.34.0"]
        COORDS["coordinates:<br/>org.luckypray:dexkit:2.0.7"]
    end
    
    subgraph "POM Metadata"
        POM_NAME["name: dexkit"]
        POM_DESC["description: High-performance<br/>runtime parsing library"]
        POM_URL["url: github.com/LuckyPray/DexKit"]
        LICENSES["licenses:<br/>LGPL-3.0 for Core/<br/>Apache-2.0 for other code"]
        DEVS["developers:<br/>luckypray"]
        SCM["scm: Git connection info"]
    end
    
    subgraph "Signing and Repository"
        SIGN["signAllPublications()<br/>GPG signing"]
        CENTRAL["publishToMavenCentral(true)<br/>OSSRH repository"]
    end
    
    PLUGIN --> COORDS
    COORDS --> POM_NAME
    COORDS --> POM_DESC
    COORDS --> POM_URL
    COORDS --> LICENSES
    COORDS --> DEVS
    COORDS --> SCM
    POM_URL --> SIGN
    SIGN --> CENTRAL
```

### Dual License Declaration

[dexkit-android/build.gradle:134-147]()

The POM file declares two licenses:
- **LGPL-3.0**: Applies to the `Core/` directory (C++ core library)
- **Apache-2.0**: Applies to all other code (Kotlin/Java API, JNI bridge)

This dual licensing reflects that the C++ core uses LGPL-licensed dependencies (e.g., parts of slicer), while the API layer is Apache-licensed for maximum flexibility.

### Signing Configuration

[dexkit-android/build.gradle:161]()

All publications are GPG-signed using the `signing` plugin. Credentials are expected to be configured via `~/.gradle/gradle.properties` or environment variables (following Gradle's standard signing conventions).

**Sources:** [dexkit-android/build.gradle:128-162]()

## Documentation Generation

DexKit uses Dokka to generate KDoc documentation from the Kotlin/Java sources, then deploys it to GitHub Pages for public access.

### Dokka Configuration

[dexkit-android/build.gradle:164-172]()

```mermaid
graph LR
    subgraph "Dokka Plugin"
        DOKKA_PLUGIN["org.jetbrains.dokka<br/>version 1.9.10"]
        DOKKA_TASK["dokkaHtml task<br/>Generates HTML docs"]
    end
    
    subgraph "Configuration"
        NO_LINKS["noAndroidSdkLink: true<br/>noStdlibLink: true<br/>noJdkLink: true"]
    end
    
    subgraph "Output"
        OUTPUT["build/dokka/html/<br/>Static HTML files"]
    end
    
    DOKKA_PLUGIN --> DOKKA_TASK
    DOKKA_TASK --> NO_LINKS
    DOKKA_TASK --> OUTPUT
```

**Link Suppression**: The Dokka configuration disables external documentation links for Android SDK, Kotlin stdlib, and JDK. This prevents broken links and keeps the documentation self-contained.

### GitHub Pages Deployment

[dexkit-android/build.gradle:174-200]()

The custom `updateKDoc` task automates deployment to the `LuckyPray/DexKit-Doc` repository:

```mermaid
graph TB
    UPDATE_KDOC["updateKDoc task"]
    
    subgraph "Execution Steps"
        CHECK["Check if build/dokka/html exists"]
        GIT_INIT["git init -b master"]
        GIT_CONFIG["git config user.name/email<br/>from GITHUB_ACTOR env var"]
        GIT_ADD["git add ."]
        GIT_COMMIT["git commit -m 'Auto deploy KDoc'"]
        GIT_PUSH["git push -f to main branch<br/>using ACCESS_TOKEN"]
    end
    
    UPDATE_KDOC --> CHECK
    CHECK --> GIT_INIT
    GIT_INIT --> GIT_CONFIG
    GIT_CONFIG --> GIT_ADD
    GIT_ADD --> GIT_COMMIT
    GIT_COMMIT --> GIT_PUSH
```

**Environment Variables Required:**
- `ACCESS_TOKEN`: GitHub personal access token with repo write permissions
- `GITHUB_ACTOR`: GitHub username for Git commit author

**Deployment Process:**
1. Initializes a fresh Git repository in `build/dokka/html`
2. Configures Git author using GitHub Actions environment variables
3. Commits all generated HTML files
4. Force-pushes to the `main` branch of `LuckyPray/DexKit-Doc`
5. GitHub Pages serves the documentation from that repository

**Sources:** [dexkit-android/build.gradle:164-200]()

## Version Management and Build Metadata

Build versions and plugin versions are centrally managed in the root `build.gradle` file using Gradle's `ext` properties.

### Version Configuration

[build.gradle:3-12]()

| Property | Version | Purpose |
|----------|---------|---------|
| `kotlin_version` | 1.9.20 | Kotlin compiler and Gradle plugin version |
| `kotlin_require_version` | 1.5.0 | Minimum required Kotlin stdlib version (ensures API compatibility) |
| `dokka_version` | 1.9.10 | Dokka documentation generator version |
| `lint_version` | 31.2.0 | Android Lint API version for custom lint rules |
| `android_gradle_plugin` | 8.2.0 | Android Gradle Plugin version |

### Library Version

[dexkit-android/build.gradle:13]()

The published library version is defined locally in the `:dexkit-android` module:
```
def libVersion = "2.0.7"
```

This version is used in the Maven coordinates and should be updated when releasing new versions.

### Gradle Wrapper

[gradle/wrapper/gradle-wrapper.properties:3]()

The project uses Gradle 8.5:
```
distributionUrl=https\://services.gradle.org/distributions/gradle-8.5-bin.zip
```

**Sources:** [build.gradle:3-12](), [dexkit-android/build.gradle:13](), [gradle/wrapper/gradle-wrapper.properties:1-7]()

---

# Page: Gradle Configuration

# Gradle Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [demo/build.gradle](demo/build.gradle)
- [dexkit-android/build.gradle](dexkit-android/build.gradle)
- [dexkit/build.gradle](dexkit/build.gradle)
- [dexkit/src/main/cpp/CMakeLists.txt](dexkit/src/main/cpp/CMakeLists.txt)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [settings.gradle](settings.gradle)

</details>



This document describes the Gradle build configuration for the DexKit project, including the multi-module structure, plugin usage, and inter-module dependencies. For information about native code compilation via CMake, see [CMake and Native Build](#4.2). For details about publishing artifacts and documentation generation, see [Publishing and Documentation](#4.3).

## Overview

DexKit uses a multi-module Gradle project structure with five modules that serve different purposes. The project is configured to build both an Android library (AAR) for runtime use and a JVM library (JAR) for testing and CLI tools. Both modules share the same Kotlin/Java source code but target different platforms for their native components.

The root project uses Gradle 8.5 [gradle/wrapper/gradle-wrapper.properties:3]() and configures common build script dependencies including Kotlin 1.9.20, Dokka 1.9.10 for documentation, and Android Gradle Plugin 8.2.0 [build.gradle:5-11]().

Sources: [gradle/wrapper/gradle-wrapper.properties](), [build.gradle:1-35](), [settings.gradle:1-22]()

## Module Structure

### Module Definitions

The project consists of five Gradle modules defined in [settings.gradle:17-21]():

| Module | Type | Purpose |
|--------|------|---------|
| `:dexkit` | Java Library | JVM-compatible JAR with host-machine native library for testing and CLI |
| `:dexkit-android` | Android Library | AAR artifact for Android runtime use, published to Maven Central |
| `:demo` | Android Application | Obfuscated test application used as a test fixture |
| `:main` | JVM Application | Command-line tool for standalone DexKit usage |
| `:lint-rules` | Android Lint | Custom lint rules for DexKit API usage |

Sources: [settings.gradle:17-21]()

### Module Dependencies

```mermaid
graph TB
    subgraph "Published Artifacts"
        MAVEN["Maven Central<br/>org.luckypray:dexkit:2.0.7"]
    end
    
    subgraph "Primary Modules"
        ANDROID["dexkit-android<br/>Android Library Plugin<br/>com.android.library"]
        DEXKIT["dexkit<br/>Java Library Plugin<br/>java-library"]
    end
    
    subgraph "Supporting Modules"
        DEMO["demo<br/>Android Application Plugin<br/>com.android.application"]
        MAIN["main<br/>JVM Application"]
        LINT["lint-rules<br/>Lint Rules"]
    end
    
    subgraph "Shared Resources"
        SOURCES["Shared Kotlin/Java Sources<br/>dexkit/src/main/java"]
        CORE["Core C++ Library<br/>Core/"]
    end
    
    ANDROID -->|"sourceSets.main.java.setSrcDirs"| SOURCES
    ANDROID -->|"externalNativeBuild (NDK)"| CORE
    DEXKIT -->|"src/main/java"| SOURCES
    DEXKIT -->|"cmake (host machine)"| CORE
    
    DEMO -->|"compileOnly"| DEXKIT
    DEMO -->|"implementation"| ANDROID
    MAIN -.->|"depends on"| DEXKIT
    
    ANDROID -->|"lintPublish"| LINT
    
    DEXKIT -->|"evaluationDependsOn"| DEMO
    DEXKIT -->|"testClasses.dependsOn<br/>copyReleaseDemo"| DEMO
    
    ANDROID -->|"publish"| MAVEN
    
    style ANDROID fill:#90EE90
    style MAVEN fill:#87CEEB
```

**Module Dependency and Build Flow Diagram**: This diagram shows the relationships between Gradle modules. The `:dexkit-android` and `:dexkit` modules share the same Kotlin/Java source files but compile native code for different targets. The `:demo` module serves dual purposes: it's both an example application and a test fixture for the `:dexkit` module. The `:dexkit-android` module publishes to Maven Central and includes custom lint rules from `:lint-rules`.

Sources: [settings.gradle:17-21](), [dexkit-android/build.gradle:87-92](), [dexkit/build.gradle:93](), [demo/build.gradle:49-50]()

## dexkit-android Module

### Plugin Configuration

The `:dexkit-android` module applies five Gradle plugins [dexkit-android/build.gradle:3-9]():

```mermaid
graph LR
    MODULE["dexkit-android module"]
    
    P1["com.android.library"]
    P2["com.vanniktech.maven.publish<br/>v0.34.0"]
    P3["org.jetbrains.kotlin.android"]
    P4["org.jetbrains.dokka"]
    P5["signing"]
    
    MODULE --> P1
    MODULE --> P2
    MODULE --> P3
    MODULE --> P4
    MODULE --> P5
    
    P1 -.->|"enables"| BUILD["Android Library Build<br/>AAR Output"]
    P2 -.->|"enables"| PUB["Maven Central Publishing"]
    P3 -.->|"enables"| KOTLIN["Kotlin Android Support"]
    P4 -.->|"enables"| DOCS["KDoc Generation"]
    P5 -.->|"enables"| SIGN["Artifact Signing"]
```

**Plugin Stack for dexkit-android**: The module uses the Android library plugin for AAR generation, the Vanniktech Maven publish plugin for simplified publishing, Kotlin support for Android, Dokka for documentation, and signing for secure artifact publishing.

Sources: [dexkit-android/build.gradle:3-9]()

### Android Configuration

The Android configuration specifies compilation targets and NDK settings:

| Property | Value | Purpose |
|----------|-------|---------|
| `namespace` | `org.luckypray.dexkit` | Android namespace [dexkit-android/build.gradle:16]() |
| `compileSdk` | `34` | Target Android SDK [dexkit-android/build.gradle:17]() |
| `ndkVersion` | `26.1.10909125` | NDK version for native builds [dexkit-android/build.gradle:18]() |
| `minSdk` | `21` | Minimum supported Android version [dexkit-android/build.gradle:21]() |
| `targetSdk` | `34` | Target Android version [dexkit-android/build.gradle:22]() |

The module configures CMake external native build with specific compiler flags [dexkit-android/build.gradle:26-44]():

**Common flags** applied to both debug and release:
- `-DANDROID_STL=none` - Disables Android STL linkage [dexkit-android/build.gradle:28]()
- `-std=c++20` and `-std=c18` - Language standards [dexkit-android/build.gradle:41-42]()
- `-fno-rtti` and `-fno-exceptions` - Disables C++ features for size reduction [dexkit-android/build.gradle:33-34]()
- `-fvisibility=hidden` - Hides symbols by default [dexkit-android/build.gradle:35]()

**Release-specific flags** [dexkit-android/build.gradle:52-64]():
- `-Oz` - Optimize for size
- `-flto=full` - Full link-time optimization
- `-Wl,--gc-sections` - Remove unused sections
- `-Wl,--strip-all` - Strip all symbols

Sources: [dexkit-android/build.gradle:15-84]()

### Source Set Configuration

The module shares source files with `:dexkit` via source set redirection:

```mermaid
graph LR
    ANDROID_MODULE["dexkit-android module"]
    DEXKIT_MODULE["dexkit module"]
    
    ANDROID_SRC["dexkit-android/src<br/>(does not exist)"]
    DEXKIT_SRC["dexkit/src/main/java<br/>(actual source location)"]
    
    MANIFEST["dexkit-android/<br/>AndroidManifest.xml"]
    
    ANDROID_MODULE -->|"sourceSets.main.java.setSrcDirs"| DEXKIT_SRC
    ANDROID_MODULE -->|"sourceSets.main.manifest"| MANIFEST
    
    DEXKIT_MODULE -->|"src/main/java"| DEXKIT_SRC
    
    ANDROID_SRC -.->|"redirected to"| DEXKIT_SRC
```

**Source Sharing Mechanism**: The `:dexkit-android` module does not contain its own Java/Kotlin sources. Instead, it configures `sourceSets.main.java.setSrcDirs` to point to the `:dexkit` module's source directory [dexkit-android/build.gradle:90](). This ensures both modules compile the same API code while targeting different platforms for native compilation.

Sources: [dexkit-android/build.gradle:87-92]()

### Dependencies

The module declares three runtime dependencies and one lint rule [dexkit-android/build.gradle:115-126]():

| Configuration | Artifact | Version | Purpose |
|---------------|----------|---------|---------|
| `implementation` | `com.google.flatbuffers:flatbuffers-java` | `23.5.26` | FlatBuffers runtime for serialization |
| `implementation` | `dev.rikka.ndk.thirdparty:cxx` | `1.2.0` | C++ standard library for Android |
| `implementation` | `org.jetbrains.kotlin:kotlin-stdlib` | `>= 1.5.0` | Kotlin standard library |
| `lintPublish` | `project(":lint-rules")` | N/A | Custom lint rules for API usage |

The Kotlin stdlib dependency uses a version constraint to require at least 1.5.0 [dexkit-android/build.gradle:119-123]().

Sources: [dexkit-android/build.gradle:115-126]()

## dexkit Module

### Plugin Configuration

The `:dexkit` module applies three plugins [dexkit/build.gradle:3-7]():

| Plugin | Version | Purpose |
|--------|---------|---------|
| `java-library` | N/A | Enables Java library project with JAR output |
| `org.jetbrains.kotlin.jvm` | `1.9.20` | Kotlin support for JVM |
| `io.github.tomtzook.gradle-cmake` | `1.2.2` | CMake integration for host-machine builds |

The gradle-cmake plugin enables building native libraries for the host machine (Linux, macOS, Windows) rather than Android targets [dexkit/build.gradle:6]().

Sources: [dexkit/build.gradle:3-7]()

### CMake Configuration

The module configures CMake to build native libraries for the host machine [dexkit/build.gradle:9-27]():

```mermaid
graph TB
    CMAKE_PLUGIN["gradle-cmake plugin"]
    
    TARGETS["cmake.targets.main"]
    CMAKELISTS["cmakeLists.set<br/>src/main/cpp/CMakeLists.txt"]
    MACHINES["targetMachines.add<br/>machines.host"]
    GENERATOR["generator.set<br/>generators.ninja"]
    
    ARGS1["cmakeArgs.add<br/>-DCMAKE_BUILD_TYPE=Release"]
    ARGS2["cmakeArgs.add<br/>-DCMAKE_CXX_FLAGS_RELEASE=-O3 -DNDEBUG"]
    ARGS3["cmakeArgs.add<br/>-DCMAKE_C_FLAGS_RELEASE=-O3 -DNDEBUG"]
    
    CMAKE_PLUGIN --> TARGETS
    TARGETS --> CMAKELISTS
    TARGETS --> MACHINES
    TARGETS --> GENERATOR
    TARGETS --> ARGS1
    TARGETS --> ARGS2
    TARGETS --> ARGS3
    
    MACHINES -.->|"builds for"| HOST["Host Machine<br/>Linux/macOS/Windows"]
    GENERATOR -.->|"uses"| NINJA["Ninja Build System"]
```

**CMake Target Configuration for Host Builds**: The `:dexkit` module configures CMake to target the host machine (developer's workstation) rather than Android. It uses the Ninja generator for fast builds and applies `-O3` optimization flags for release builds.

Key configuration points:
- `cmakeLists.set(file("src/main/cpp/CMakeLists.txt"))` - Points to CMakeLists.txt at [dexkit/src/main/cpp/CMakeLists.txt:1-26]()
- `targetMachines.add(machines.host)` - Builds for developer's machine [dexkit/build.gradle:13]()
- `generator.set(generators.ninja)` - Uses Ninja instead of Unix Makefiles [dexkit/build.gradle:15]()
- Optional: `-DDISABLE_DEXKIT_LOG=ON` can disable JNI logging [dexkit/build.gradle:17]()

Sources: [dexkit/build.gradle:9-27]()

### Test Configuration

The module configures JUnit tests with two system properties [dexkit/build.gradle:43-46]():

```groovy
test {
    systemProperty("java.library.path", "${layout.buildDirectory.file("library").get().asFile.absolutePath}")
    systemProperty("apk.path", "${layout.projectDirectory.file("apk").asFile.absolutePath}")
}
```

These properties enable tests to:
1. Load the native library from `build/library/`
2. Access the demo APK from `apk/demo.apk`

Sources: [dexkit/build.gradle:43-46]()

### Dependencies

The module has minimal dependencies [dexkit/build.gradle:48-51]():

| Configuration | Artifact | Version | Purpose |
|---------------|----------|---------|---------|
| `implementation` | `com.google.flatbuffers:flatbuffers-java` | `23.5.26` | FlatBuffers runtime |
| `testImplementation` | `junit:junit` | `4.13.2` | Unit testing framework |

Sources: [dexkit/build.gradle:48-51]()

## demo Module

The `:demo` module is an Android application that serves as both an example and a test fixture [demo/build.gradle:1-52]().

### Configuration

| Property | Value | Notes |
|----------|-------|-------|
| Plugin | `com.android.application` | Android app plugin [demo/build.gradle:2]() |
| Application ID | `org.luckypray.dexkit.demo` | Package identifier [demo/build.gradle:11]() |
| Min/Target SDK | `21` / `34` | Compatibility range [demo/build.gradle:12-13]() |
| ProGuard | Enabled in release | Obfuscates code for testing [demo/build.gradle:22-24]() |

### Dependencies

The module depends on both DexKit modules [demo/build.gradle:45-50]():

```groovy
compileOnly("de.robv.android.xposed:api:82")
implementation("androidx.appcompat:appcompat:1.6.1")
implementation("com.google.android.material:material:1.10.0")
compileOnly(project(":dexkit"))
implementation(project(":dexkit-android"))
```

It uses `compileOnly` for `:dexkit` (not needed at runtime) and `implementation` for `:dexkit-android` (required at runtime).

Sources: [demo/build.gradle:1-52]()

## Build Task Dependencies

### Task Dependency Graph

```mermaid
graph TB
    subgraph "dexkit Module Tasks"
        CMAKE_BUILD["cmakeBuild<br/>(gradle-cmake plugin)"]
        COPY_LIB["copyLibrary<br/>(custom task)"]
        COPY_DEMO["copyReleaseDemo<br/>(custom task)"]
        JAR["jar"]
        TEST_CLASSES["testClasses"]
    end
    
    subgraph "demo Module Tasks"
        ASSEMBLE_RELEASE["assembleRelease"]
        DEMO_APK["build/outputs/apk/release/<br/>demo-release.apk"]
    end
    
    subgraph "Outputs"
        LIBRARY_DIR["build/library/<br/>*.so, *.dll, *.dylib"]
        APK_DIR["apk/demo.apk"]
        JAR_OUTPUT["build/libs/<br/>dexkit.jar"]
    end
    
    CMAKE_BUILD -->|"dependsOn"| COPY_LIB
    COPY_LIB -->|"copies to"| LIBRARY_DIR
    
    JAR -->|"dependsOn"| COPY_LIB
    
    ASSEMBLE_RELEASE -->|"dependsOn"| COPY_DEMO
    COPY_DEMO -->|"copies to"| APK_DIR
    
    TEST_CLASSES -->|"dependsOn"| COPY_DEMO
    TEST_CLASSES -->|"dependsOn"| COPY_LIB
    
    COPY_LIB -->|"from"| CMAKE_BUILD
    COPY_DEMO -->|"from"| DEMO_APK
    
    LIBRARY_DIR -.->|"used by"| JAR_OUTPUT
    APK_DIR -.->|"used by"| TEST_CLASSES
```

**Build Task Execution Flow**: This diagram shows the custom task dependencies created in the `:dexkit` module. The `copyLibrary` task depends on CMake build completion and copies native libraries to a flattened directory. The `copyReleaseDemo` task depends on the `:demo` module's release build and copies the obfuscated APK for testing. Both are dependencies of `testClasses`.

Sources: [dexkit/build.gradle:53-91]()

### Custom Tasks

The `:dexkit` module defines two custom tasks after project evaluation [dexkit/build.gradle:53-91]():

#### copyLibrary Task

```groovy
tasks.register("copyLibrary") {
    def build = tasks.cmakeBuild
    dependsOn(build)
    doLast {
        copy {
            from layout.buildDirectory.file("cmake").get()
            into layout.buildDirectory.file("library").get()
            include("**/*.so", "**/*.dll", "**/*.dylib")
            eachFile {
                path = name
            }
            includeEmptyDirs = false
        }
    }
}
tasks.jar.dependsOn(tasks.copyLibrary)
```

This task [dexkit/build.gradle:54-69]():
1. Depends on `cmakeBuild` task from gradle-cmake plugin
2. Copies all native libraries (`*.so`, `*.dll`, `*.dylib`) from `build/cmake/` to `build/library/`
3. Flattens the directory structure (moves all files to root via `path = name`)
4. Is a dependency of the `jar` task

#### copyReleaseDemo Task

```groovy
tasks.register("copyReleaseDemo") {
    def assemble = project(":demo").tasks.assembleRelease
    dependsOn(assemble)
    doLast {
        copy {
            from project(":demo").layout.buildDirectory.file("outputs/apk/release").get()
            into "$projectDir/apk"
            include("**/*.apk")
            eachFile {
                path = name
            }
            rename { String fileName ->
                fileName.replaceAll(".*\\.apk", "demo.apk")
            }
            includeEmptyDirs = false
        }
    }
}
tasks.testClasses.dependsOn(tasks.copyReleaseDemo)
```

This task [dexkit/build.gradle:71-88]():
1. Depends on `:demo` module's `assembleRelease` task
2. Copies the release APK from `demo/build/outputs/apk/release/`
3. Renames it to `demo.apk` in `dexkit/apk/` directory
4. Is a dependency of `testClasses`, ensuring tests have access to the obfuscated APK

The `evaluationDependsOn(":demo")` statement [dexkit/build.gradle:93]() ensures the `:demo` module is evaluated before `:dexkit`, making its tasks available.

Sources: [dexkit/build.gradle:53-93]()

## Java and Kotlin Configuration

Both `:dexkit` and `:dexkit-android` modules configure Java 11 compatibility:

### Java Toolchain Configuration

**:dexkit-android** [dexkit-android/build.gradle:106-108]():
```groovy
java {
    toolchain.languageVersion.set(JavaLanguageVersion.of(11))
}
```

**:dexkit** [dexkit/build.gradle:29-33]():
```groovy
java {
    sourceCompatibility JavaVersion.VERSION_11
    targetCompatibility = JavaVersion.VERSION_11
    toolchain.languageVersion.set(JavaLanguageVersion.of(11))
}
```

### Kotlin Compiler Options

Both modules configure Kotlin compiler options [dexkit-android/build.gradle:110-113](), [dexkit/build.gradle:35-41]():

| Option | Value | Purpose |
|--------|-------|---------|
| `jvmTarget` | `JavaVersion.VERSION_11` | Target JVM version |
| `languageVersion` | `"1.5"` | Kotlin language version for compatibility |
| `freeCompilerArgs` | `["-opt-in=kotlin.RequiresOptIn"]` | (`:dexkit` only) Enables opt-in requirements |

The language version is set to 1.5 to ensure compatibility with older Kotlin versions, as the minimum required Kotlin stdlib version is 1.5.0 [build.gradle:6]().

Sources: [dexkit-android/build.gradle:106-113](), [dexkit/build.gradle:29-41](), [build.gradle:6]()

## Repository Configuration

The project configures repositories at two levels:

### Plugin Management

Plugin repositories are configured in [settings.gradle:1-7]():
```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        google()
        mavenCentral()
    }
}
```

### Dependency Resolution

Dependency repositories use strict mode [settings.gradle:8-15]():
```groovy
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        mavenCentral()
        maven { url = "https://api.xposed.info/" }
    }
}
```

The `FAIL_ON_PROJECT_REPOS` mode ensures all repositories are declared centrally in `settings.gradle`, preventing individual modules from declaring their own repositories.

The Xposed API repository (`https://api.xposed.info/`) is included for the `:demo` module's dependency on `de.robv.android.xposed:api` [demo/build.gradle:45]().

Sources: [settings.gradle:1-15](), [demo/build.gradle:45]()

---

# Page: CMake and Native Build

# CMake and Native Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Core/CMakeLists.txt](Core/CMakeLists.txt)
- [build.gradle](build.gradle)
- [demo/build.gradle](demo/build.gradle)
- [dexkit-android/build.gradle](dexkit-android/build.gradle)
- [dexkit/build.gradle](dexkit/build.gradle)
- [dexkit/src/main/cpp/CMakeLists.txt](dexkit/src/main/cpp/CMakeLists.txt)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [settings.gradle](settings.gradle)

</details>



## Purpose and Scope

This document describes the CMake build configuration and native code compilation strategy for DexKit's C++ core engine. It covers both the Android NDK build (for runtime use on Android devices) and the host machine build (for CLI and testing). For Gradle module structure and dependencies, see [Gradle Configuration](#4.1). For Maven publishing configuration, see [Publishing and Documentation](#4.3).

DexKit employs a dual-compilation strategy: the `:dexkit-android` module produces an Android AAR with native libraries for ARM/x86 architectures, while the `:dexkit` module produces a JAR with native libraries for the host development machine (Windows, Linux, macOS). Both builds compile the same C++ core located in `Core/` but target different platforms.

## Dual Build Strategy Overview

**Dual Compilation Pipeline**
```mermaid
graph TB
    CORE["Core/ Directory<br/>C++ Source Files<br/>dexkit.cpp, dex_item.cpp<br/>native-bridge.cpp"]
    
    subgraph Android["Android Build Path [:dexkit-android]"]
        ANDROID_GRADLE["build.gradle<br/>Android Library Plugin"]
        ANDROID_CMAKE["CMakeLists.txt<br/>(Referenced but in project root)"]
        ANDROID_NDK["Android NDK 26.1.10909125<br/>CMake 3.18.1"]
        ANDROID_ABIS["Target ABIs:<br/>arm64-v8a<br/>armeabi-v7a<br/>x86<br/>x86_64"]
        ANDROID_OUTPUT["AAR Output:<br/>libdexkit.so per ABI<br/>Java/Kotlin classes"]
    end
    
    subgraph Host["Host Build Path [:dexkit]"]
        HOST_GRADLE["build.gradle<br/>Java Library Plugin<br/>gradle-cmake plugin"]
        HOST_CMAKE["src/main/cpp/CMakeLists.txt"]
        HOST_NINJA["Ninja Generator<br/>CMake Build"]
        HOST_MACHINE["Target: Host Machine<br/>Windows/Linux/macOS"]
        HOST_OUTPUT["JAR Output:<br/>libdexkit.so/.dll/.dylib<br/>Java/Kotlin classes"]
    end
    
    CORE --> ANDROID_CMAKE
    CORE --> HOST_CMAKE
    
    ANDROID_GRADLE --> ANDROID_NDK
    ANDROID_CMAKE --> ANDROID_NDK
    ANDROID_NDK --> ANDROID_ABIS
    ANDROID_ABIS --> ANDROID_OUTPUT
    
    HOST_GRADLE --> HOST_NINJA
    HOST_CMAKE --> HOST_NINJA
    HOST_NINJA --> HOST_MACHINE
    HOST_MACHINE --> HOST_OUTPUT
```

**Sources:** [dexkit-android/build.gradle](), [dexkit/build.gradle](), [dexkit/src/main/cpp/CMakeLists.txt]()

## Android NDK Build Configuration

The `:dexkit-android` module uses the Android Gradle Plugin's built-in CMake support to compile native code for multiple Android ABIs. The configuration is specified in `dexkit-android/build.gradle`.

### NDK Version and SDK Levels

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `ndkVersion` | `26.1.10909125` | Fixed NDK version for reproducible builds |
| `compileSdk` | `34` | Android SDK API level for compilation |
| `minSdk` | `21` | Minimum Android 5.0 (Lollipop) support |
| `targetSdk` | `34` | Target Android 14 API level |
| CMake Version | `3.18.1` | Required CMake version |

**Sources:** [dexkit-android/build.gradle:18](), [dexkit-android/build.gradle:17](), [dexkit-android/build.gradle:21-22](), [dexkit-android/build.gradle:97]()

### CMake Arguments and Configuration

The Android build configures CMake through the `externalNativeBuild` block:

**Android CMake Configuration**
```mermaid
graph LR
    GRADLE["build.gradle<br/>externalNativeBuild"]
    CMAKE_ARGS["CMake Arguments"]
    CPP_FLAGS["C++ Flags"]
    C_FLAGS["C Flags"]
    BUILD_TYPE["Build Type<br/>Release/Debug"]
    
    GRADLE --> CMAKE_ARGS
    CMAKE_ARGS --> CPP_FLAGS
    CMAKE_ARGS --> C_FLAGS
    CMAKE_ARGS --> BUILD_TYPE
    
    CMAKE_ARGS -.->|"-DANDROID_STL=none"| STL["No STL Linking<br/>Uses system libc++"]
    BUILD_TYPE -.->|Release| RELEASE_OPTS["Oz optimization<br/>NDEBUG define<br/>LTO enabled"]
    BUILD_TYPE -.->|Debug| DEBUG_OPTS["Og optimization<br/>Debug symbols"]
```

Key CMake arguments:
- `-DANDROID_STL=none` - Disables automatic STL linking (relies on system libc++)

**Sources:** [dexkit-android/build.gradle:26-44](), [dexkit-android/build.gradle:94-99]()

### Compiler Flags

#### Common Flags (All Build Types)

| Flag | Purpose |
|------|---------|
| `-std=c++20` | Enable C++20 language standard |
| `-std=c18` | Enable C18 language standard for C code |
| `-funwind-tables` | Generate unwind tables for exception handling |
| `-fasynchronous-unwind-tables` | Generate async-safe unwind tables |
| `-Qunused-arguments` | Suppress warnings about unused compiler arguments |
| `-fno-rtti` | Disable runtime type information (reduces binary size) |
| `-fno-exceptions` | Disable C++ exception handling |
| `-fvisibility=hidden` | Hide symbols by default (requires explicit exports) |
| `-fvisibility-inlines-hidden` | Hide inline function symbols |
| `-Wno-unused-value` | Suppress unused value warnings |
| `-Wno-unused-variable` | Suppress unused variable warnings |
| `-Wno-unused-command-line-argument` | Suppress unused command-line argument warnings |

**Sources:** [dexkit-android/build.gradle:29-42]()

#### Release-Specific Flags

| Flag | Purpose |
|------|---------|
| `-Oz` | Optimize for size (smaller binary than `-O3`) |
| `-DNDEBUG` | Disable debug assertions |
| `-ffunction-sections` | Place each function in separate section |
| `-fdata-sections` | Place each data item in separate section |
| `-Wl,--gc-sections` | Enable linker garbage collection of unused sections |
| `-Wl,--exclude-libs,ALL` | Exclude all static library symbols from export |
| `-Wl,--strip-all` | Strip all symbols from binary |
| `-Wl,-z,max-page-size=16384` | Set page size for alignment optimization |
| `-flto=full` | Enable full Link-Time Optimization |

**Sources:** [dexkit-android/build.gradle:47-74]()

#### Debug-Specific Flags

| Flag | Purpose |
|------|---------|
| `-Og` | Optimize for debugging experience (better than `-O0`, preserves debuggability) |

**Sources:** [dexkit-android/build.gradle:77-83]()

### Build Type Configuration

**Build Type Compiler Flags Flow**
```mermaid
graph TB
    DEFAULT["defaultConfig<br/>externalNativeBuild"]
    COMMON["Common Flags<br/>-std=c++20, -fno-rtti, etc."]
    
    RELEASE["buildTypes.release"]
    RELEASE_FLAGS["Release Flags<br/>-Oz, -flto=full, etc."]
    RELEASE_CMAKE["CMAKE_BUILD_TYPE=Release<br/>CMAKE_CXX_FLAGS_RELEASE"]
    
    DEBUG["buildTypes.debug"]
    DEBUG_FLAGS["Debug Flags<br/>-Og"]
    DEBUG_CMAKE["CMAKE_CXX_FLAGS_DEBUG"]
    
    DEFAULT --> COMMON
    
    RELEASE --> RELEASE_FLAGS
    COMMON --> RELEASE_FLAGS
    RELEASE_FLAGS --> RELEASE_CMAKE
    
    DEBUG --> DEBUG_FLAGS
    COMMON --> DEBUG_FLAGS
    DEBUG_FLAGS --> DEBUG_CMAKE
```

**Sources:** [dexkit-android/build.gradle:26-83]()

## Host Build Configuration

The `:dexkit` module uses the `io.github.tomtzook.gradle-cmake` plugin to build native code for the host development machine. This enables running DexKit CLI tools and unit tests on the developer's computer.

### CMake Plugin Configuration

```mermaid
graph TB
    PLUGIN["gradle-cmake Plugin<br/>Version 1.2.2"]
    CMAKE_BLOCK["cmake { } Configuration Block"]
    TARGET["targets.main"]
    
    CMAKELISTS["src/main/cpp/CMakeLists.txt"]
    MACHINE["targetMachines.host"]
    GENERATOR["generators.ninja"]
    
    CMAKE_ARGS["cmakeArgs<br/>Build Configuration"]
    BUILD_TYPE["CMAKE_BUILD_TYPE=Release"]
    FLAGS["CMAKE_CXX_FLAGS_RELEASE<br/>CMAKE_C_FLAGS_RELEASE"]
    
    PLUGIN --> CMAKE_BLOCK
    CMAKE_BLOCK --> TARGET
    
    TARGET --> CMAKELISTS
    TARGET --> MACHINE
    TARGET --> GENERATOR
    TARGET --> CMAKE_ARGS
    
    CMAKE_ARGS --> BUILD_TYPE
    CMAKE_ARGS --> FLAGS
```

**Sources:** [dexkit/build.gradle:6](), [dexkit/build.gradle:9-27]()

### Build Configuration Details

| Configuration | Value | Purpose |
|--------------|-------|---------|
| `cmakeLists` | `src/main/cpp/CMakeLists.txt` | Path to CMakeLists.txt |
| `targetMachines` | `machines.host` | Build for current development machine |
| `generator` | `generators.ninja` | Use Ninja build system (faster than Make) |
| `CMAKE_BUILD_TYPE` | `Release` | Release build configuration |
| `CMAKE_CXX_FLAGS_RELEASE` | `-O3 -DNDEBUG` | Optimize for speed, disable assertions |
| `CMAKE_C_FLAGS_RELEASE` | `-O3 -DNDEBUG` | Same for C code |

Optional arguments:
- `-DDISABLE_DEXKIT_LOG=ON` - Disables JNI logging (commented out by default)

**Sources:** [dexkit/build.gradle:10-26]()

### Generator Selection

The build system uses Ninja instead of Unix Makefiles for faster incremental builds:

```mermaid
graph LR
    GRADLE["Gradle CMake Plugin"]
    NINJA["Ninja Generator"]
    CMAKE["CMake Configuration"]
    BUILD["Parallel Build"]
    OUTPUT["libdexkit.so/.dll/.dylib"]
    
    GRADLE -->|"generator.set"| NINJA
    NINJA --> CMAKE
    CMAKE --> BUILD
    BUILD --> OUTPUT
```

Ninja provides:
- Faster dependency checking than Make
- Better parallelization of build tasks
- More readable build output

**Sources:** [dexkit/build.gradle:15]()

## Core C++ Library Integration

Both build paths compile and link against the shared C++ core library located in `Core/`. The CMakeLists.txt in `dexkit/src/main/cpp/` demonstrates this integration.

**Core Library Linkage**
```mermaid
graph TB
    HOST_CMAKE["dexkit/src/main/cpp/CMakeLists.txt<br/>project(dexkit)"]
    
    subgraph Core["Core/ Directory (add_subdirectory)"]
        CORE_CMAKE["Core/CMakeLists.txt<br/>project(dexkit)"]
        SLICER["SLICER_SOURCES<br/>third_party/slicer/*.cc"]
        DEXKIT_CPP["DEXKIT_SRC_FILES<br/>dexkit/*.cpp"]
        DEXKIT_STATIC["dexkit_static<br/>STATIC library"]
    end
    
    subgraph JNI["JNI Bridge Layer"]
        NATIVE_BRIDGE["native-bridge.cpp<br/>JNI_OnLoad, nativeInitDexKit, etc."]
        SHARED_LIB["dexkit<br/>SHARED library<br/>libdexkit.so/.dll/.dylib"]
    end
    
    JNI_FIND["find_package(JNI REQUIRED)<br/>JAVA_INCLUDE_PATH<br/>JAVA_INCLUDE_PATH2"]
    
    HOST_CMAKE -->|"add_subdirectory(../../../../Core Core)"| CORE_CMAKE
    HOST_CMAKE -->|"find_package"| JNI_FIND
    
    SLICER --> DEXKIT_STATIC
    DEXKIT_CPP --> DEXKIT_STATIC
    CORE_CMAKE --> DEXKIT_STATIC
    
    HOST_CMAKE -->|"add_library(dexkit SHARED)"| NATIVE_BRIDGE
    NATIVE_BRIDGE --> SHARED_LIB
    
    JNI_FIND -->|"include_directories"| NATIVE_BRIDGE
    DEXKIT_STATIC -->|"target_link_libraries(dexkit)"| SHARED_LIB
```

**Sources:** [dexkit/src/main/cpp/CMakeLists.txt](), [Core/CMakeLists.txt]()

### Host Build CMakeLists.txt Structure

The host build CMakeLists.txt (`dexkit/src/main/cpp/CMakeLists.txt`) is minimal, delegating most work to the Core library:

**Key Directives:**

| Directive | Details |
|-----------|---------|
| `cmake_minimum_required(VERSION 3.4.1...3.27)` | Minimum CMake 3.4.1, tested up to 3.27 |
| `project(dexkit)` | Project name (same as Core project) |
| `set(CMAKE_CXX_STANDARD 20)` | Enable C++20 standard |
| `add_subdirectory(../../../../Core Core)` | Include Core/ as subdirectory, creates `dexkit_static` target |
| `find_package(JNI REQUIRED)` | Locate JNI headers; sets `JAVA_INCLUDE_PATH` and `JAVA_INCLUDE_PATH2` |
| `include_directories(${JAVA_INCLUDE_PATH})` | Add JNI header paths to include search |
| `add_library(${PROJECT_NAME} SHARED native-bridge.cpp)` | Create shared library from JNI bridge code |
| `target_link_libraries(${PROJECT_NAME} dexkit_static)` | Link against static core library |

**Sources:** [dexkit/src/main/cpp/CMakeLists.txt:1-26]()

### Core CMakeLists.txt Structure

The Core library CMakeLists.txt (`Core/CMakeLists.txt`) builds the static library containing all DexKit logic:

**Core Library Build Configuration**
```mermaid
graph TB
    CORE_CMAKE["Core/CMakeLists.txt<br/>project(dexkit)"]
    
    CCACHE["find_program(CCACHE ccache)<br/>CMAKE_CXX_COMPILER_LAUNCHER<br/>CMAKE_C_COMPILER_LAUNCHER"]
    
    GLOB_SLICER["file(GLOB_RECURSE SLICER_SRC_FILES<br/>third_party/slicer/*.cc)"]
    GLOB_DEXKIT["file(GLOB_RECURSE DEXKIT_SRC_FILES<br/>dexkit/*.cpp)"]
    
    COMPILE_FLAGS["COMPILE_FLAGS<br/>-Wno-empty-body<br/>-Wno-unused-private-field<br/>-pthread"]
    
    ADD_LIB["add_library(dexkit_static STATIC)"]
    STATIC_TARGET["dexkit_static<br/>SLICER_SOURCES<br/>DEXKIT_SRC_FILES"]
    
    INCLUDES["target_include_directories<br/>dexkit/include<br/>third_party/slicer/export<br/>third_party/thread_helper<br/>third_party/aho_corasick_trie<br/>third_party/parallel_hashmap<br/>third_party/flatbuffers/include"]
    
    LINK["target_link_libraries<br/>z (zlib)"]
    
    CORE_CMAKE --> CCACHE
    CORE_CMAKE --> GLOB_SLICER
    CORE_CMAKE --> GLOB_DEXKIT
    CORE_CMAKE --> COMPILE_FLAGS
    
    GLOB_SLICER --> ADD_LIB
    GLOB_DEXKIT --> ADD_LIB
    ADD_LIB --> STATIC_TARGET
    
    STATIC_TARGET --> INCLUDES
    STATIC_TARGET --> LINK
```

**Key Components:**

| Component | Purpose |
|-----------|---------|
| `SLICER_SOURCES` | DEX parsing library from AOSP (Android Open Source Project) |
| `DEXKIT_SRC_FILES` | Core DexKit engine (`dexkit.cpp`, `dex_item.cpp`, etc.) |
| `dexkit_static` | Static library target combining slicer and DexKit code |
| ccache support | Optional compiler cache for faster rebuilds |
| `-pthread` flag | Enable POSIX threads support |
| `z` library | zlib for DEX compression handling |

**Include Directories:**

| Directory | Contents |
|-----------|----------|
| `dexkit/include` | Public DexKit headers |
| `third_party/slicer/export` | DEX parsing API from slicer |
| `third_party/thread_helper` | ThreadPool and ThreadVariable utilities |
| `third_party/aho_corasick_trie` | Aho-Corasick string matching algorithm |
| `third_party/parallel_hashmap` | High-performance hash maps |
| `third_party/flatbuffers/include` | FlatBuffers serialization headers |

**Sources:** [Core/CMakeLists.txt:1-51]()

### Optional Logging Control

The build supports disabling DexKit logging via CMake definition:

**Logging Control Flow**
```mermaid
graph LR
    CMAKE_ARG["CMake Argument<br/>-DDISABLE_DEXKIT_LOG=ON"]
    IF_CHECK["if (DISABLE_DEXKIT_LOG)"]
    CXX_FLAG["CMAKE_CXX_FLAGS += -DNDEXKIT_LOG"]
    C_FLAG["CMAKE_C_FLAGS += -DNDEXKIT_LOG"]
    CODE["C++ Code<br/>#ifndef NDEXKIT_LOG<br/>DEXKIT_LOG(...)"]
    
    CMAKE_ARG --> IF_CHECK
    IF_CHECK -->|"true"| CXX_FLAG
    IF_CHECK -->|"true"| C_FLAG
    CXX_FLAG --> CODE
    C_FLAG --> CODE
```

When `-DDISABLE_DEXKIT_LOG=ON` is passed to CMake, the compiler defines `-DNDEXKIT_LOG`, which suppresses JNI log output (specifically `DEXKIT_LOG` macro calls in native-bridge.cpp). This is commented out in the default host configuration but can be enabled for production builds where logging overhead is undesirable.

**Configuration Locations:**
- Host build (commented): [dexkit/build.gradle:17]() - `cmakeArgs.add("-DDISABLE_DEXKIT_LOG=ON")`
- CMake processing: [dexkit/src/main/cpp/CMakeLists.txt:15-19]() - Conditional flag addition

**Sources:** [dexkit/src/main/cpp/CMakeLists.txt:15-19](), [dexkit/build.gradle:16-17]()

## Build Artifacts and Post-Processing

### Android Build Artifacts

The Android build produces an AAR (Android Archive) containing:
- `libdexkit.so` compiled for each ABI:
  - `arm64-v8a/libdexkit.so`
  - `armeabi-v7a/libdexkit.so`
  - `x86/libdexkit.so`
  - `x86_64/libdexkit.so`
- Java/Kotlin compiled classes
- AndroidManifest.xml
- ProGuard rules (`proguard-rules.pro`)

The AAR is published to Maven Central as `org.luckypray:dexkit:2.0.7`.

**Sources:** [dexkit-android/build.gradle:15-104](), [dexkit-android/build.gradle:128-129]()

### Host Build Artifacts

**Host Build Output Processing**
```mermaid
graph TB
    CMAKE_BUILD["cmakeBuild Task<br/>Invokes Ninja generator"]
    CMAKE_DIR["build/cmake/<br/>Platform subdirectory"]
    SO["Platform-Specific Library<br/>libdexkit.so (Linux)<br/>libdexkit.dll (Windows)<br/>libdexkit.dylib (macOS)"]
    
    COPY_TASK["copyLibrary Task<br/>(afterEvaluate)"]
    COPY_ACTION["copy {<br/>  from build/cmake<br/>  into build/library<br/>  include **.so, **.dll, **.dylib<br/>  eachFile { path = name }<br/>}"]
    LIB_DIR["build/library/<br/>Flattened structure"]
    
    JAR_TASK["jar Task"]
    JAR["dexkit.jar<br/>Java/Kotlin classes<br/>No native libs embedded"]
    
    TEST["test Task"]
    SYS_PROP["systemProperty<br/>java.library.path=<br/>build/library/"]
    
    CMAKE_BUILD --> CMAKE_DIR
    CMAKE_DIR --> SO
    SO --> COPY_TASK
    COPY_TASK --> COPY_ACTION
    COPY_ACTION --> LIB_DIR
    
    LIB_DIR --> TEST
    TEST --> SYS_PROP
    
    COPY_TASK -->|"tasks.jar.dependsOn"| JAR_TASK
    JAR_TASK --> JAR
```

The host build post-processes artifacts through custom Gradle tasks:

**Task Definitions:**

| Task | Purpose | Implementation |
|------|---------|----------------|
| `cmakeBuild` | Compile C++ via CMake/Ninja | Provided by gradle-cmake plugin |
| `copyLibrary` | Flatten native library structure | `copy` from `build/cmake` to `build/library`, include only `.so/.dll/.dylib` |
| `jar` | Package Java/Kotlin classes | Standard Gradle task, depends on `copyLibrary` |
| `test` | Run unit tests | Sets `java.library.path` system property to `build/library` |

**Copy Task Details:**

The `copyLibrary` task (registered in `afterEvaluate` block) performs:
1. Copies from `layout.buildDirectory.file("cmake").get()` (CMake output directory)
2. Filters: `include("**/*.so", "**/*.dll", "**/*.dylib")`
3. Flattens structure: `eachFile { path = name }` removes subdirectories
4. Outputs to `layout.buildDirectory.file("library").get()`

This ensures the test runtime can locate the native library via `System.loadLibrary("dexkit")` when `java.library.path` points to `build/library/`.

**Sources:** [dexkit/build.gradle:53-70](), [dexkit/build.gradle:43-46]()

### Demo APK for Testing

The `:dexkit` module depends on the `:demo` module's release APK for testing:

**Demo APK Integration**
```mermaid
graph TB
    DEMO_BUILD["demo/build.gradle<br/>minifyEnabled = true<br/>shrinkResources = true"]
    ASSEMBLE["project(':demo')<br/>.tasks.assembleRelease"]
    BUILD_OUTPUT["demo/build/outputs/<br/>apk/release/<br/>demo-release.apk"]
    
    COPY_TASK["copyReleaseDemo Task<br/>(afterEvaluate)"]
    COPY_ACTION["copy {<br/>  from demo/build/outputs/apk/release<br/>  into dexkit/apk<br/>  rename *.apk to demo.apk<br/>}"]
    FINAL_APK["dexkit/apk/demo.apk<br/>ProGuard obfuscated"]
    
    TEST_CLASSES["testClasses Task"]
    SYS_PROP["systemProperty<br/>apk.path=<br/>projectDir/apk"]
    TEST["test Task<br/>Unit tests read<br/>demo.apk"]
    
    DEMO_BUILD --> ASSEMBLE
    ASSEMBLE --> BUILD_OUTPUT
    
    BUILD_OUTPUT --> COPY_TASK
    COPY_TASK --> COPY_ACTION
    COPY_ACTION --> FINAL_APK
    
    COPY_TASK -->|"testClasses.dependsOn"| TEST_CLASSES
    TEST_CLASSES --> TEST
    TEST --> SYS_PROP
    FINAL_APK -.->|"loaded via"| SYS_PROP
```

**Task Configuration:**

| Task | Configuration | Purpose |
|------|---------------|---------|
| `copyReleaseDemo` | Depends on `project(':demo').tasks.assembleRelease` | Build ProGuard-minified demo APK |
| | `from layout.buildDirectory.file("outputs/apk/release")` | Source directory |
| | `into "$projectDir/apk"` | Destination: `dexkit/apk/` |
| | `rename { fileName -> fileName.replaceAll(".*\\.apk", "demo.apk") }` | Normalize to `demo.apk` |
| `testClasses` | `dependsOn(tasks.copyReleaseDemo)` | Ensure APK available before tests compile |
| `test` | `systemProperty("apk.path", "${projectDir}/apk")` | Point tests to APK directory |

**Demo Build Configuration:**

The demo module uses aggressive minification to simulate real-world obfuscated APKs:
- `minifyEnabled = true` - Enable ProGuard/R8 optimization
- `shrinkResources = true` - Remove unused resources
- `proguardFiles "proguard-rules.pro"` - Custom ProGuard rules

This creates a realistic test environment for DexKit's ability to parse obfuscated DEX files with shortened class/method names.

**Sources:** [dexkit/build.gradle:71-93](), [demo/build.gradle:20-26](), [dexkit/build.gradle:43-46]()

## Optimization Strategies Summary

### Size vs Speed Trade-offs

| Build Target | Optimization | Strategy | Rationale |
|--------------|-------------|----------|-----------|
| Android Release | `-Oz` | Size-optimized | Android APK size matters; runtime performance less critical than download size |
| Host Release | `-O3` | Speed-optimized | Desktop has more resources; faster compilation/test cycles benefit development |
| Android Release | `-flto=full` | Full Link-Time Optimization | Aggressive cross-module inlining and dead code elimination; reduces size ~15% |
| Android Debug | `-Og` | Debug-friendly optimization | Better than `-O0`; preserves debuggability while removing obvious inefficiencies |
| All Builds | `-fno-rtti -fno-exceptions` | Disable C++ features | Reduces binary size ~20-30%; DexKit doesn't use RTTI or exceptions |
| All Builds | `-fvisibility=hidden` | Hide symbols by default | Reduces exported symbols ~90%; prevents symbol collisions in multi-library environments |

**Build-Specific Flags:**

**Android Release (`-DCMAKE_BUILD_TYPE=Release`):**
```
CMAKE_CXX_FLAGS_RELEASE = "-Oz -DNDEBUG"
cppFlags += ["-ffunction-sections", "-fdata-sections"]
ldFlags += ["-Wl,--gc-sections", "-Wl,--strip-all", "-flto=full"]
```

**Host Release (`-DCMAKE_BUILD_TYPE=Release`):**
```
CMAKE_CXX_FLAGS_RELEASE = "-O3 -DNDEBUG"
```

**Android Debug (`-DCMAKE_CXX_FLAGS_DEBUG`):**
```
CMAKE_CXX_FLAGS_DEBUG = "-Og"
```

**Sources:** [dexkit-android/build.gradle:52-74](), [dexkit/build.gradle:18-24](), [dexkit-android/build.gradle:77-83]()

### Symbol Visibility

Both builds use `-fvisibility=hidden` to hide all symbols by default, requiring explicit exports via JNI `extern "C"` declarations. This:
- Reduces exported symbol count by ~90%
- Prevents symbol collisions when multiple native libraries are loaded
- Improves link-time optimization opportunities

**Sources:** [dexkit-android/build.gradle:35-36]()

### Link-Time Optimizations

Android release build employs aggressive linker flags:
- `--gc-sections` - Removes unused code sections
- `--exclude-libs,ALL` - Prevents accidental symbol exports from static libraries
- `--strip-all` - Strips all debugging and symbol information
- `-z,max-page-size=16384` - Optimizes page alignment (Android-specific)

**Sources:** [dexkit-android/build.gradle:52-59]()

---

# Page: Publishing and Documentation

# Publishing and Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build.gradle](build.gradle)
- [demo/build.gradle](demo/build.gradle)
- [dexkit-android/build.gradle](dexkit-android/build.gradle)
- [dexkit/build.gradle](dexkit/build.gradle)
- [dexkit/src/main/cpp/CMakeLists.txt](dexkit/src/main/cpp/CMakeLists.txt)
- [gradle/wrapper/gradle-wrapper.properties](gradle/wrapper/gradle-wrapper.properties)
- [settings.gradle](settings.gradle)

</details>



This document describes the systems for publishing DexKit artifacts to Maven Central and generating API documentation. It covers the Gradle plugin configuration, Maven POM metadata, Dokka documentation generation, and the automated deployment of KDoc to GitHub Pages.

For information about the overall build system architecture and module structure, see [4.1](#4.1). For native build configuration, see [4.2](#4.2).

---

## Overview

DexKit uses a multi-component publishing and documentation system:

- **Maven Central Publishing**: The `:dexkit-android` module publishes AAR artifacts using the Vanniktech Maven Publish plugin
- **Dokka Documentation**: KDoc API documentation is generated from Kotlin sources as HTML
- **GitHub Pages Deployment**: A custom `updateKDoc` task automatically deploys generated documentation to a separate GitHub repository

The publishing process is configured exclusively in the `:dexkit-android` module, as this produces the primary artifact that end users consume. The `:dexkit` host library is used internally for testing and CLI tools but is not published.

Sources: [dexkit-android/build.gradle:1-200]()

---

## Maven Central Publishing Configuration

### Plugin and Coordinates

The `:dexkit-android` module uses the `com.vanniktech.maven.publish` plugin version 0.34.0 to handle Maven Central publishing. The artifact coordinates are defined as:

| Property | Value |
|----------|-------|
| Group ID | `org.luckypray` |
| Artifact ID | `dexkit` |
| Version | `2.0.7` |

The version number is stored in the `libVersion` variable at [dexkit-android/build.gradle:13]().

Sources: [dexkit-android/build.gradle:5-13](), [dexkit-android/build.gradle:128-129]()

### POM Metadata Configuration

The POM (Project Object Model) configuration defines metadata for the published artifact:

```
mavenPublishing {
    coordinates("org.luckypray", "dexkit", libVersion)
    pom {
        name = "dexkit"
        description = "A high-performance runtime parsing library for dex implemented in C++."
        url = "https://github.com/LuckyPray/DexKit"
        licenses { ... }
        developers { ... }
        scm { ... }
    }
}
```

**Dual License Configuration**: DexKit uses two licenses to reflect its modular architecture:

| License | Scope | URL |
|---------|-------|-----|
| LGPL-3.0 | `Core/` directory only | https://www.gnu.org/licenses/lgpl-3.0.html |
| Apache 2.0 | All code except `Core/` | https://www.apache.org/licenses/LICENSE-2.0.txt |

This dual licensing acknowledges that the C++ core engine (`Core/`) uses LGPL-licensed dependencies, while the Java/Kotlin API layer is Apache 2.0 licensed.

**Developer and SCM Information**: The POM includes developer information (`luckypray`) and Git repository connection strings for Maven Central requirements.

Sources: [dexkit-android/build.gradle:128-159]()

### Publishing and Signing

The publishing configuration enables automatic upload to Maven Central and signing of all publications:

```gradle
publishToMavenCentral(true)
signAllPublications()
```

The `signAllPublications()` call requires signing credentials (typically GPG keys) to be configured in the Gradle environment. This ensures artifact integrity and is required by Maven Central.

Sources: [dexkit-android/build.gradle:160-162]()

---

## Dokka Documentation Generation

### Plugin Configuration

The `:dexkit-android` module uses the `org.jetbrains.dokka` plugin to generate KDoc (Kotlin Documentation) from source code. The root `build.gradle` specifies Dokka version 1.9.10:

```gradle
dokka_version = "1.9.10"
```

Sources: [build.gradle:8](), [dexkit-android/build.gradle:7]()

### Dokka Source Sets Configuration

The `dokkaHtml` task is configured to disable external linking for better self-contained documentation:

```gradle
dokkaHtml.configure {
    dokkaSourceSets {
        named("main") {
            noAndroidSdkLink.set(true)
            noStdlibLink.set(true)
            noJdkLink.set(true)
        }
    }
}
```

This configuration prevents Dokka from generating links to:
- Android SDK documentation (`noAndroidSdkLink`)
- Kotlin standard library documentation (`noStdlibLink`)
- Java JDK documentation (`noJdkLink`)

Disabling these links ensures the generated documentation is self-contained and doesn't rely on external sites that may change URLs or become unavailable.

Sources: [dexkit-android/build.gradle:164-172]()

### Source Directory Sharing

The `:dexkit-android` module generates documentation from sources located in the `:dexkit` module:

```gradle
sourceSets {
    main {
        java.setSrcDirs(["${project(':dexkit').projectDir}/src/main/java"])
    }
}
```

Both modules share the same Kotlin/Java sources but target different platforms (Android vs. host machine). This means documentation generated from `:dexkit-android` covers the API available to all users.

Sources: [dexkit-android/build.gradle:87-92]()

---

## GitHub Pages Deployment

### updateKDoc Task Overview

The custom `updateKDoc` task automates deployment of generated documentation to GitHub Pages. It takes the Dokka HTML output and pushes it to a separate documentation repository.

```mermaid
graph TB
    subgraph "Local Build"
        DOKKA["dokkaHtml task"]
        OUTPUT["build/dokka/html"]
    end
    
    subgraph "updateKDoc Task"
        INIT["Initialize git repo"]
        CONFIG["Configure git user"]
        ADD["Add all files"]
        COMMIT["Commit with message"]
        PUSH["Force push to remote"]
    end
    
    subgraph "Remote Repository"
        REPO["LuckyPray/DexKit-Doc"]
        BRANCH["main branch"]
        PAGES["GitHub Pages"]
    end
    
    DOKKA --> OUTPUT
    OUTPUT --> INIT
    INIT --> CONFIG
    CONFIG --> ADD
    ADD --> COMMIT
    COMMIT --> PUSH
    PUSH --> BRANCH
    BRANCH --> PAGES
    
    style OUTPUT fill:#f9f9f9
    style PUSH fill:#f9f9f9
    style PAGES fill:#f9f9f9
```

**Deployment Process**: The task executes a shell script that performs git operations on the Dokka output directory.

Sources: [dexkit-android/build.gradle:174-199]()

### Repository Configuration

The documentation deployment target is configured as:

```gradle
def KDockRepoName = "LuckyPray/DexKit-Doc"
```

This separate repository (DexKit-Doc) serves the documentation via GitHub Pages. Keeping documentation in a separate repository prevents the main repository from becoming bloated with generated HTML files.

Sources: [dexkit-android/build.gradle:11]()

### Task Implementation

The `updateKDoc` task performs the following operations:

```gradle
tasks.register("updateKDoc") {
    doLast {
        def dokkaHtmlDir = layout.buildDirectory.file("dokka/html").get().asFile
        if (dokkaHtmlDir.exists()) {
            exec {
                workingDir dokkaHtmlDir.absolutePath
                def deployRepo = "https://username:${System.getenv("ACCESS_TOKEN")}@github.com/${KDockRepoName}.git"
                def userName = System.getenv("GITHUB_ACTOR")
                def userEmail = "${userName}@users.noreply.github.com"
                // ... platform-specific command line setup ...
                def gitCommand = "git init -b master " +
                        "&& git config user.name ${userName} " +
                        "&& git config user.email ${userEmail} " +
                        "&& git add . " +
                        "&& git commit -m 'Auto deploy KDoc' " +
                        "&& git push -f ${deployRepo} master:main"
                commandLine += [gitCommand]
            }
        }
    }
}
```

**Key Mechanisms**:

1. **Working Directory**: The task changes to `build/dokka/html` where Dokka generates output
2. **Environment Variables**: Uses `ACCESS_TOKEN` and `GITHUB_ACTOR` from environment (typically GitHub Actions)
3. **Git Operations**: Initializes a fresh git repo, commits all documentation files, and force-pushes to the remote
4. **Cross-Platform Support**: Detects Windows vs. Unix-like systems to select appropriate shell (`cmd /c` vs. `sh -c`)

Sources: [dexkit-android/build.gradle:174-199]()

### Authentication and Environment Variables

The task requires two environment variables for GitHub authentication:

| Variable | Purpose |
|----------|---------|
| `ACCESS_TOKEN` | GitHub personal access token with repository write permissions |
| `GITHUB_ACTOR` | GitHub username for git commit attribution |

The repository URL is constructed as: `https://username:${ACCESS_TOKEN}@github.com/${KDockRepoName}.git`

This authentication pattern is designed for GitHub Actions workflows where these variables are automatically provided as secrets.

Sources: [dexkit-android/build.gradle:181-183]()

---

## Publishing and Documentation Pipeline

The following diagram illustrates the complete pipeline from source code to published artifacts and documentation:

```mermaid
graph TB
    subgraph "Source Code"
        KOTLIN["Kotlin/Java Sources<br/>dexkit/src/main/java"]
        CPP["C++ Core<br/>Core/"]
        SCHEMAS["FlatBuffers Schemas<br/>Core/schema/fbs"]
    end
    
    subgraph "Build Artifacts"
        AAR["dexkit-android.aar<br/>Android Library"]
        JAR["dexkit.jar<br/>Host Library"]
        NATIVE_SO["libdexkit.so<br/>Native Libraries"]
    end
    
    subgraph "Publishing Tasks"
        PUBLISH["publishToMavenCentral"]
        SIGN["signAllPublications"]
    end
    
    subgraph "Maven Central"
        MAVEN["org.luckypray:dexkit:2.0.7"]
    end
    
    subgraph "Documentation Tasks"
        DOKKA_TASK["dokkaHtml"]
        HTML["build/dokka/html"]
        UPDATE["updateKDoc"]
    end
    
    subgraph "GitHub Pages"
        DOC_REPO["LuckyPray/DexKit-Doc<br/>main branch"]
        PAGES["https://luckypray.github.io/DexKit-Doc"]
    end
    
    KOTLIN --> AAR
    CPP --> NATIVE_SO
    NATIVE_SO --> AAR
    AAR --> PUBLISH
    PUBLISH --> SIGN
    SIGN --> MAVEN
    
    KOTLIN --> DOKKA_TASK
    DOKKA_TASK --> HTML
    HTML --> UPDATE
    UPDATE --> DOC_REPO
    DOC_REPO --> PAGES
    
    JAR -.->|"not published"| JAR
```

**Pipeline Stages**:

1. **Build Stage**: Kotlin/Java sources and C++ core are compiled into AAR (for `:dexkit-android`) and JAR (for `:dexkit`)
2. **Publishing Stage**: Only the `:dexkit-android` AAR is published to Maven Central with signing
3. **Documentation Stage**: Dokka generates HTML from Kotlin sources
4. **Deployment Stage**: `updateKDoc` deploys documentation to a separate GitHub repository serving GitHub Pages

Sources: [dexkit-android/build.gradle:1-200](), [dexkit/build.gradle:1-93]()

---

## Dependency Configuration for Publishing

### FlatBuffers Dependency

Both published artifact and documentation depend on FlatBuffers Java library:

```gradle
dependencies {
    implementation("com.google.flatbuffers:flatbuffers-java:23.5.26")
}
```

This dependency is included in the published AAR, ensuring consumers can deserialize FlatBuffers-encoded query results without additional setup.

Sources: [dexkit-android/build.gradle:116]()

### Kotlin Version Constraints

The build enforces a minimum Kotlin standard library version:

```gradle
implementation("org.jetbrains.kotlin:kotlin-stdlib") {
    version {
        require "$kotlin_require_version"
    }
}
```

Where `kotlin_require_version = "1.5.0"` is defined in the root build file. This ensures compatibility with Kotlin 1.5+ features used in the API.

Sources: [dexkit-android/build.gradle:119-123](), [build.gradle:6]()

### Lint Rules Publishing

The `:dexkit-android` module publishes custom lint rules from the `:lint-rules` module:

```gradle
lintPublish(project(":lint-rules"))
```

This includes the `DexKitCreateDetector` custom lint rule in the published AAR, allowing consumer projects to receive lint warnings about improper DexKit usage.

Sources: [dexkit-android/build.gradle:125]()

---

## Task Dependency Graph

The following diagram shows the Gradle task dependencies for the publishing and documentation workflow:

```mermaid
graph TB
    subgraph "Native Build Tasks"
        CMAKE["externalNativeBuildRelease"]
    end
    
    subgraph "Android Library Tasks"
        ASSEMBLE["assembleRelease"]
        BUNDLE["bundleReleaseAar"]
    end
    
    subgraph "Publishing Tasks"
        PUBLISH_MAVEN["publishToMavenCentral"]
        SIGN_PUB["signAllPublications"]
    end
    
    subgraph "Documentation Tasks"
        DOKKA["dokkaHtml"]
        UPDATE_KDOC["updateKDoc"]
    end
    
    CMAKE --> ASSEMBLE
    ASSEMBLE --> BUNDLE
    BUNDLE --> PUBLISH_MAVEN
    PUBLISH_MAVEN --> SIGN_PUB
    
    ASSEMBLE -.->|"generates sources"| DOKKA
    DOKKA --> UPDATE_KDOC
```

**Key Dependencies**:

- `externalNativeBuildRelease` must complete before `assembleRelease` to compile native libraries
- `bundleReleaseAar` depends on `assembleRelease` to create the AAR artifact
- `publishToMavenCentral` triggers `signAllPublications` as configured
- `dokkaHtml` can run independently but requires compiled sources
- `updateKDoc` depends on `dokkaHtml` completing successfully

Sources: [dexkit-android/build.gradle:1-200]()

---

## ProGuard Configuration for Published Library

The `:dexkit-android` release build includes ProGuard consumer rules:

```gradle
buildTypes {
    release {
        minifyEnabled false
        consumerProguardFiles "proguard-rules.pro"
    }
}
```

Setting `minifyEnabled false` means the library itself is not obfuscated, but `consumerProguardFiles` ensures that consumer applications applying ProGuard/R8 will preserve DexKit's public API correctly.

The consumer ProGuard rules are packaged in the AAR and automatically applied when consumer apps enable code shrinking.

Sources: [dexkit-android/build.gradle:47-75]()

---

## Version Management Strategy

DexKit uses a simple version string defined in the build file:

```gradle
def libVersion = "2.0.7"
```

**Version Format**: Follows semantic versioning (MAJOR.MINOR.PATCH):
- MAJOR: Incompatible API changes
- MINOR: Backward-compatible functionality additions
- PATCH: Backward-compatible bug fixes

To publish a new version, the `libVersion` variable must be updated and the build re-executed with publishing tasks.

Sources: [dexkit-android/build.gradle:13]()

---

## Summary

The publishing and documentation system for DexKit consists of:

1. **Maven Central Publishing**: Automated via Vanniktech plugin, publishes signed AAR artifacts with dual licensing (LGPL-3.0 for Core/, Apache 2.0 for API layer)
2. **Dokka Documentation**: Generates self-contained HTML documentation from Kotlin sources with external links disabled
3. **GitHub Pages Deployment**: Custom `updateKDoc` task pushes documentation to a separate repository for hosting
4. **Dependency Management**: FlatBuffers and Kotlin stdlib are included as dependencies in the published artifact
5. **Lint Integration**: Custom lint rules are published with the library to aid consumer applications

This architecture separates concerns: the build system handles compilation, the publishing system handles artifact distribution, and the documentation system maintains up-to-date API references accessible via GitHub Pages.

Sources: [dexkit-android/build.gradle:1-200](), [build.gradle:1-35]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/example.md](doc-source/src/en/guide/example.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/en/index.md](doc-source/src/en/index.md)
- [doc-source/src/zh-cn/guide/example.md](doc-source/src/zh-cn/guide/example.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)
- [doc-source/src/zh-cn/index.md](doc-source/src/zh-cn/index.md)

</details>



This page provides practical guidance for integrating DexKit into Android projects and performing DEX file analysis. It covers installation, basic query patterns, and advanced techniques for finding obfuscated classes, methods, and fields in compiled APK files.

DexKit is a high-performance runtime DEX parsing library used primarily for Xposed module development and dynamic code analysis. The workflow involves initializing the native engine via `DexKitBridge`, constructing queries with matcher DSL syntax, and converting results to Java reflection objects.

## Overview: DexKit Query Pipeline

DexKit operates by loading DEX files into memory, building internal caches, and executing matcher-based searches using the native C++ engine. Results are returned as metadata objects that can be converted to Java reflection instances.

**DexKit Query Pipeline**

```mermaid
graph LR
    APK["APK/DEX File"] --> Create["DexKitBridge.create(apkPath)"]
    Create --> Bridge["DexKitBridge Instance"]
    Bridge --> FindClass["bridge.findClass{}"]
    Bridge --> FindMethod["bridge.findMethod{}"]
    Bridge --> FindField["bridge.findField{}"]
    
    FindClass --> ClassMatcher["ClassMatcher DSL"]
    FindMethod --> MethodMatcher["MethodMatcher DSL"]
    FindField --> FieldMatcher["FieldMatcher DSL"]
    
    ClassMatcher --> NativeSearch["Native C++ Search Engine"]
    MethodMatcher --> NativeSearch
    FieldMatcher --> NativeSearch
    
    NativeSearch --> ClassData["ClassData"]
    NativeSearch --> MethodData["MethodData"]
    NativeSearch --> FieldData["FieldData"]
    
    ClassData --> GetInstance["getInstance(classLoader)"]
    MethodData --> GetInstance
    FieldData --> GetInstance
    
    GetInstance --> JavaClass["Class<?>"]
    GetInstance --> JavaMethod["Method"]
    GetInstance --> JavaField["Field"]
    
    Bridge --> Close["bridge.close()"]
```

Sources: [README.md:143-168](), [doc-source/src/en/index.md:56-93](), [DexKitBridge.kt]()

**Core API Classes**

| Component | Type | Purpose | Key Methods/Properties |
|-----------|------|---------|----------------------|
| `DexKitBridge` | Entry Point | Main API interface | `create()`, `findClass()`, `findMethod()`, `findField()`, `close()` |
| `FindClass` | Query Builder | Class search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `FindMethod` | Query Builder | Method search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `FindField` | Query Builder | Field search configuration | `searchPackages()`, `excludePackages()`, `matcher()` |
| `ClassMatcher` | Matcher DSL | Class matching criteria | `className`, `fields`, `methods`, `annotations`, `superClass` |
| `MethodMatcher` | Matcher DSL | Method matching criteria | `name`, `returnType`, `paramTypes`, `usingStrings`, `invokeMethods` |
| `FieldMatcher` | Matcher DSL | Field matching criteria | `name`, `type`, `modifiers` |
| `ClassData` | Result Object | Found class metadata | `name`, `descriptor`, `getInstance()`, `toDexClass()` |
| `MethodData` | Result Object | Found method metadata | `name`, `descriptor`, `getMethodInstance()`, `toDexMethod()` |
| `FieldData` | Result Object | Found field metadata | `name`, `descriptor`, `getFieldInstance()`, `toDexField()` |

Sources: [DexKitBridge.kt](), [README.md:170-251]()

## Installation and Setup

This section covers environment requirements, dependency configuration, native library loading, and `DexKitBridge` initialization.

### Environment Requirements

DexKit requires the following development environment:

- **JDK**: Version 11 or higher
- **Kotlin**: Version 1.5 or higher  
- **Android Gradle Plugin (AGP)**: Version 4.2 or higher
- **minSdkVersion**: 21 or higher (23+ recommended)

**minSdkVersion < 23 Compatibility Issue**: Projects targeting API levels below 23 may encounter `UnsatisfiedLinkError` when loading `libdexkit.so` in Xposed modules. This occurs because the Android build system compresses native libraries by default, preventing `System.loadLibrary()` from locating them. Solutions:

1. Disable library compression in `app/build.gradle`:
```groovy
android {
    packagingOptions {
        jniLibs {
            useLegacyPackaging = true
        }
    }
}
```

2. Manually extract and load the library:
```kotlin
System.load("/data/local/tmp/libdexkit.so")
```

Sources: [doc-source/src/en/guide/quick-start.md:5-31]()

### Adding Dependency

Add the DexKit dependency to your project's `build.gradle` or `build.gradle.kts` file:

**Gradle (Groovy)**:
```groovy
repositories {
    mavenCentral()
}
dependencies {
    implementation 'org.luckypray:dexkit:2.0.7'
}
```

**Gradle Kotlin DSL**:
```kotlin
repositories {
    mavenCentral()
}
dependencies {
    implementation("org.luckypray:dexkit:2.0.7")
}
```

The artifact ID changed from `DexKit` to `dexkit` starting with version 2.0. Check Maven Central for the latest version: [![Maven Central](https://img.shields.io/maven-central/v/org.luckypray/dexkit.svg?label=Maven%20Central)](https://central.sonatype.com/search?q=dexkit&namespace=org.luckypray)

Sources: [README.md:44-59](), [doc-source/src/en/guide/quick-start.md:33-60]()

### Loading Native Library

DexKit's native engine is implemented in C++ and distributed as `libdexkit.so`. Load it once per process before creating a `DexKitBridge` instance:

**Kotlin**:
```kotlin
companion object {
    init {
        System.loadLibrary("dexkit")
    }
}
```

**Java**:
```java
static {
    System.loadLibrary("dexkit");
}
```

Sources: [README.md:146-148](), [doc-source/src/en/index.md:59-60]()

### Creating DexKitBridge Instance

`DexKitBridge` is the primary API entry point. Create it with the path to the target APK or DEX file. The constructor is expensive (parses entire DEX files), so create only one instance and reuse it for multiple queries.

**Automatic Resource Management** (recommended):

**Kotlin** - use `use` extension:
```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Perform all queries here
    val classData = bridge.findClass { /* ... */ }
    val methodData = bridge.findMethod { /* ... */ }
} // bridge.close() automatically called
```

**Java** - use try-with-resources:
```java
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // Perform all queries here
    ClassData classData = bridge.findClass(/* ... */);
    MethodData methodData = bridge.findMethod(/* ... */);
} // bridge.close() automatically called
```

**Manual Management** (not recommended):
```kotlin
val bridge = DexKitBridge.create(apkPath)
try {
    // Queries
} finally {
    bridge.close() // Required to prevent memory leaks
}
```

`DexKitBridge.create()` loads all DEX files from the APK, initializes the native `DexKit` orchestrator, and returns a handle. Always call `close()` when finished to release native resources.

Sources: [README.md:160-168](), [doc-source/src/en/index.md:67-75](), [doc-source/src/en/index.md:107-114]()

## Basic Usage Examples

This section demonstrates simple queries for finding classes, methods, and fields using basic matcher criteria.

### Finding Methods by String Usage

A common pattern for locating obfuscated methods is searching for unique string constants they use. Consider this obfuscated method:

```java
// Obfuscated method in target app:
public class abc {
    public boolean xyz() {
        Log.d("VipCheckUtil", "userInfo: xxxx");
        return false;
    }
}
```

Find it using `usingStrings()`:

**Kotlin**:
```kotlin
val methodData = bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC
        returnType = "boolean"
        paramCount = 0
        usingStrings("VipCheckUtil", "userInfo:")
    }
}.single()

// Convert to Java Method for Xposed hooking
val method: Method = methodData.getMethodInstance(hostClassLoader)
XposedBridge.hookMethod(method, XC_MethodReplacement.returnConstant(true))
```

**Java**:
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .modifiers(Modifier.PUBLIC)
        .returnType("boolean")
        .paramCount(0)
        .usingStrings("VipCheckUtil", "userInfo:")
    )
).single();

Method method = methodData.getMethodInstance(hostClassLoader);
XposedBridge.hookMethod(method, XC_MethodReplacement.returnConstant(true));
```

The `usingStrings()` matcher searches method bytecode for string constant references. Multiple strings can be provided; by default, methods must use **all** specified strings.

Sources: [doc-source/src/en/index.md:23-89](), [README.md:70-132]()

### Finding Classes by Field Types

Locate classes by matching their field declarations. Example target class:

```java
public class PlayActivity extends AppCompatActivity {
    private static final String TAG = "PlayActivity";
    private TextView textView;
    private Handler handler;
}
```

Find it using `FieldsMatcher`:

**Kotlin**:
```kotlin
val classData = bridge.findClass {
    searchPackages("org.luckypray.dexkit.demo")
    matcher {
        fields {
            add {
                modifiers = Modifier.PRIVATE or Modifier.STATIC or Modifier.FINAL
                type = "java.lang.String"
                name = "TAG"
            }
            addForType("android.widget.TextView")
            addForType("android.os.Handler")
            count = 3
        }
    }
}.single()

println(classData.name) // org.luckypray.dexkit.demo.PlayActivity
val clazz: Class<*> = classData.getInstance(hostClassLoader)
```

**Java**:
```java
ClassData classData = bridge.findClass(FindClass.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .matcher(ClassMatcher.create()
        .fields(FieldsMatcher.create()
            .add(FieldMatcher.create()
                .modifiers(Modifier.PRIVATE | Modifier.STATIC | Modifier.FINAL)
                .type("java.lang.String")
                .name("TAG")
            )
            .addForType("android.widget.TextView")
            .addForType("android.os.Handler")
            .count(3)
        )
    )
).single();

System.out.println(classData.getName());
Class<?> clazz = classData.getInstance(hostClassLoader);
```

- `searchPackages()` limits the search scope for performance
- `addForType()` matches fields by type without specifying names
- `count` ensures the class has exactly 3 fields

Sources: [README.md:170-251](), [doc-source/src/zh-cn/guide/example.md:86-170]()

### Finding Fields by Type and Modifiers

Locate specific fields within a known class:

**Kotlin**:
```kotlin
val fieldData = bridge.findField {
    searchPackages("org.luckypray.dexkit.demo")
    matcher {
        declaredClass = "org.luckypray.dexkit.demo.PlayActivity"
        type = "android.widget.TextView"
        modifiers = Modifier.PRIVATE
    }
}.single()

val field: Field = fieldData.getFieldInstance(hostClassLoader)
val textView = field.get(activityInstance) as TextView
```

**Java**:
```java
FieldData fieldData = bridge.findField(FindField.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .matcher(FieldMatcher.create()
        .declaredClass("org.luckypray.dexkit.demo.PlayActivity")
        .type("android.widget.TextView")
        .modifiers(Modifier.PRIVATE)
    )
).single();

Field field = fieldData.getFieldInstance(hostClassLoader);
TextView textView = (TextView) field.get(activityInstance);
```

Sources: [README.md:170-195]()

### Converting Results to Java Instances

Query results are metadata objects (`ClassData`, `MethodData`, `FieldData`) that must be converted to Java reflection objects for use:

| Result Type | Conversion Method | Java Type |
|-------------|------------------|-----------|
| `ClassData` | `getInstance(classLoader)` | `Class<?>` |
| `MethodData` | `getMethodInstance(classLoader)` | `Method` |
| `FieldData` | `getFieldInstance(classLoader)` | `Field` |

**Example**:
```kotlin
val classData: ClassData = bridge.findClass { /* ... */ }.single()
val clazz: Class<*> = classData.getInstance(hostClassLoader)

val methodData: MethodData = bridge.findMethod { /* ... */ }.single()
val method: Method = methodData.getMethodInstance(hostClassLoader)
method.isAccessible = true
method.invoke(instance, args)
```

The `classLoader` parameter should be the target application's `ClassLoader` (e.g., from `LoadPackageParam.classLoader` in Xposed).

Sources: [README.md:255-256](), [doc-source/src/en/guide/example.md:275-285]()

### Handling Multiple Results

Query methods return `List<T>` where `T` is the result type. Use standard collection operations to extract results:

```kotlin
// Get single result (throws if 0 or >1 results)
val single: ClassData = bridge.findClass { /* ... */ }.single()

// Get single or null (returns null if 0 results, throws if >1)
val singleOrNull: ClassData? = bridge.findClass { /* ... */ }.singleOrNull()

// Get all results
val all: List<ClassData> = bridge.findClass { /* ... */ }
all.forEach { classData ->
    println(classData.name)
}

// Filter results
val filtered = bridge.findMethod { /* ... */ }
    .filter { it.name.startsWith("on") }
    .map { it.getMethodInstance(hostClassLoader) }
```

Sources: [doc-source/src/en/guide/example.md:171-178](), [README.md:251-253]()

## Advanced Query Techniques

This section covers complex matcher patterns for handling difficult obfuscation scenarios.

### Nested Matchers: Matching Superclass Hierarchy

DexKit supports recursive matcher nesting to traverse inheritance hierarchies. Useful when immediate parent classes are obfuscated but distant ancestors are known.

**Example**: Find all Activity subclasses by traversing through obfuscated parent classes:

```kotlin
bridge.findClass {
    matcher {
        // Target: androidx.appcompat.app.AppCompatActivity
        superClass {
            // Parent: androidx.fragment.app.FragmentActivity
            superClass {
                // Grandparent: androidx.activity.ComponentActivity
                superClass {
                    // Great-grandparent: androidx.core.app.ComponentActivity
                    superClass {
                        // Known ancestor: android.app.Activity
                        superClass = "android.app.Activity"
                    }
                }
            }
        }
    }
}.forEach { classData ->
    println(classData.name)
    // Output: org.luckypray.dexkit.demo.MainActivity
    //         org.luckypray.dexkit.demo.PlayActivity
}
```

Each `superClass { }` block creates a nested `ClassMatcher`. This pattern allows matching classes based on deep inheritance chains without knowing intermediate class names.

Sources: [doc-source/src/en/guide/example.md:181-218]()

### Method Invocation Patterns

Match methods by the methods they call. Useful for finding event handlers that invoke specific utility methods.

**Example**: Find methods that call a static utility method using specific strings:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("boolean")
        invokeMethods {
            add {
                modifiers = Modifier.PUBLIC or Modifier.STATIC
                returnType = "int"
                usingStrings(listOf("getRandomDice: "), StringMatchType.Equals)
            }
            // Only require containing the above method call
            matchType = MatchType.Contains
        }
    }
}
```

Target code:
```java
public void e(boolean z) {
    int i = RandomUtil.a(); // Static method call
    // RandomUtil.a() uses string "getRandomDice: "
}
```

- `invokeMethods` matches methods based on what they call
- Nested `MethodMatcher` defines criteria for called methods
- `matchType = MatchType.Contains` requires at least one match (vs. `MatchType.Full` requiring all)

Sources: [README.md:211-228](), [doc-source/src/zh-cn/guide/example.md:132-145]()

### Annotation Matching

Find classes, methods, or fields by their annotations and annotation element values.

**Example**: Find classes with custom `@Router` annotation:

```kotlin
bridge.findClass {
    matcher {
        annotations {
            add {
                type = "org.luckypray.dexkit.demo.annotations.Router"
                addElement {
                    name = "path"
                    stringValue("/play")
                }
            }
        }
    }
}
```

Target class:
```java
@Router(path = "/play")
public class PlayActivity extends AppCompatActivity {
    // ...
}
```

- `annotations` accepts an `AnnotationsMatcher`
- `type` specifies the annotation class
- `addElement` matches annotation elements by name and value
- Supports `stringValue`, `intValue`, `booleanValue`, etc.

Sources: [README.md:233-247](), [doc-source/src/zh-cn/guide/example.md:149-163]()

### Fuzzy Parameter Matching

When parameter types are unknown or obfuscated, use `null` as a wildcard to match any type:

```kotlin
bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC or Modifier.STATIC
        returnType = "void"
        // Second parameter type unknown - use null
        paramTypes("android.view.View", null)
        // paramCount implicitly set to 2
        usingStrings("onClick")
    }
}.single()
```

This matches methods like:
```java
public static void onClick(View view, SomeObfuscatedClass obj)
public static void onClick(View view, int flags)
```

`null` in `paramTypes()` matches any single parameter type. The array length still determines parameter count.

Sources: [doc-source/src/en/guide/example.md:223-243]()

### Batch Queries: Finding Methods by String Groups

`BatchFindMethodUsingStrings` enables efficient multi-query searches. Instead of multiple `findMethod()` calls, define multiple string groups and execute a single batch query.

**Example**:
```kotlin
val results: Map<String, List<MethodData>> = bridge.batchFindMethodsUsingStrings {
    searchPackages("com.example.app")
    
    addGroup("loginMethods") {
        addStrings("username", "password")
        addStrings("login_success")
        matchType = MatchType.Contains
    }
    
    addGroup("paymentMethods") {
        addStrings("payment_amount")
        addStrings("transaction_id")
        matchType = MatchType.Contains
    }
}

val loginMethods = results["loginMethods"] ?: emptyList()
val paymentMethods = results["paymentMethods"] ?: emptyList()
```

**Performance Optimization**: Batch queries use Aho-Corasick multi-pattern string search, scanning DEX files once for all groups. Adding more groups does not linearly increase execution time.

Sources: [README.md:30-36]()

### Using Numbers for Matching

Match methods by numeric constants (integers, floats, doubles) used in bytecode:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("android.view.View")
        // Match methods using these specific numbers
        usingNumbers(0.01, -1, 0.987, 0, 114514)
    }
}
```

Target method:
```java
public void d(View view) {
    float nextFloat = new Random().nextFloat();
    if (nextFloat < 0.01d) {
        handler.sendEmptyMessage(-1);
    } else if (nextFloat < 0.987f) {
        handler.sendEmptyMessage(0);
    } else {
        handler.sendEmptyMessage(114514);
    }
}
```

`usingNumbers()` matches Byte, Short, Int, Long, Float, or Double constants in method bytecode. Useful for magic numbers or threshold values.

Sources: [README.md:213-214](), [doc-source/src/zh-cn/guide/example.md:128-131]()

### Matching Methods by Parameter Count and Modifiers

Combine multiple simple criteria for precise matching:

```kotlin
bridge.findMethod {
    matcher {
        modifiers = Modifier.PROTECTED
        name = "onCreate"
        returnType = "void"
        paramCount = 1 // Or implicitly via paramTypes("android.os.Bundle")
        usingStrings("onCreate")
    }
}
```

**Modifier Flags**:
- `Modifier.PUBLIC`, `Modifier.PRIVATE`, `Modifier.PROTECTED`
- `Modifier.STATIC`, `Modifier.FINAL`, `Modifier.ABSTRACT`
- Combine with bitwise OR: `Modifier.PUBLIC or Modifier.STATIC`

Sources: [README.md:196-210](), [doc-source/src/zh-cn/guide/example.md:114-126]()

### Result Serialization and Caching

Query results can be serialized for caching between app sessions, avoiding repeated expensive searches.

**Serialization**:
```kotlin
val methodData = bridge.findMethod { /* ... */ }.single()
val dexMethod: DexMethod = methodData.toDexMethod()
val serialized: String = dexMethod.serialize()

// Save to SharedPreferences
val sp = getSharedPreferences("dexkit_cache", Context.MODE_PRIVATE)
sp.edit().putString("target_method", serialized).apply()
```

**Deserialization**:
```kotlin
val sp = getSharedPreferences("dexkit_cache", Context.MODE_PRIVATE)
val serialized = sp.getString("target_method", null)

if (serialized != null) {
    val dexMethod = DexMethod(serialized)
    // Or: DexMethod.deserialize(serialized)
    // Or: ISerializable.deserializeAs<DexMethod>(serialized)
    
    val method: Method = dexMethod.getMethodInstance(hostClassLoader)
    // Use method directly without re-querying
}
```

`DexClass`, `DexMethod`, and `DexField` wrapper classes implement `ISerializable`, enabling string-based serialization of DEX descriptors. The serialized format contains class names, signatures, and descriptors but not bytecode.

Sources: [doc-source/src/en/guide/example.md:245-286]()

## Result Processing and Lifecycle Management

Query results are returned as data objects containing metadata about found elements. These must be converted to Java reflection objects for actual usage:

### Result Data Flow

```mermaid
graph LR
    NativeResult["Native Search Results"] --> DataObject["ClassData/MethodData/FieldData"]
    DataObject --> Metadata["name, modifiers, descriptor"]
    DataObject --> Instance["getInstance(classLoader)"]
    Instance --> JavaObject["Class<?>/Method/Field"]
    JavaObject --> Usage["Reflection/Hooking"]
    
    DataObject --> Wrapper["toDexClass/Method/Field()"]
    Wrapper --> Serialization["serialize()"]
    Serialization --> Storage["SharedPreferences/Cache"]
```

**Result Processing Pipeline**

### Resource Management

DexKit creates native resources that require explicit cleanup. Always use try-with-resources or Kotlin's `use` extension:

```kotlin
// Kotlin (recommended)
DexKitBridge.create(apkPath).use { bridge ->
    // All operations
} // Automatically calls bridge.close()

// Java alternative  
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // All operations
} // Automatically calls bridge.close()

// Manual management (not recommended)
val bridge = DexKitBridge.create(apkPath)
try {
    // Operations
} finally {
    bridge.close() // Required to prevent memory leaks
}
```

Sources: [README.md:160-167](), [doc-source/src/en/index.md:47-51]()

## Performance Considerations

DexKit is optimized for batch operations and repeated queries. Key performance patterns include:

- **Single Bridge Instance**: Create one `DexKitBridge` per APK and reuse for multiple queries
- **Batch Queries**: Combine related searches in single session rather than multiple bridge creations  
- **Package Filtering**: Use `searchPackages()` and `excludePackages()` to limit search scope
- **Result Caching**: Serialize and cache results using `toDexMethod().serialize()` for subsequent app launches

The native engine uses multi-threading and optimized algorithms, making complex queries complete in minimal time even on large APK files.

Sources: [README.md:35-36](), [doc-source/src/en/index.md:14-16]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [README_zh.md](README_zh.md)
- [doc-source/src/en/about/about.md](doc-source/src/en/about/about.md)
- [doc-source/src/en/about/contacts.md](doc-source/src/en/about/contacts.md)
- [doc-source/src/en/guide/quick-start.md](doc-source/src/en/guide/quick-start.md)
- [doc-source/src/zh-cn/guide/quick-start.md](doc-source/src/zh-cn/guide/quick-start.md)

</details>



This page provides instructions for adding DexKit to your Android or JVM project, loading the native library, and creating a `DexKitBridge` instance. It covers dependency configuration, environment requirements, initialization patterns, and lifecycle management best practices.

For usage examples after initialization, see [Basic Usage Examples](#5.2). For detailed API reference, see [DexKitBridge](#3.1).

---

## Prerequisites

DexKit has specific environment requirements that must be satisfied before integration:

| Requirement | Minimum Version | Recommended Version |
|-------------|----------------|---------------------|
| JDK | 11 | 11 or higher |
| Kotlin | 1.5 | 1.5 or higher |
| Android Gradle Plugin (AGP) | 4.2 | 4.2 or higher |
| Android minSdkVersion | 21 | 23 or higher |

**Important Note for minSdkVersion < 23**: If your project's `minSdkVersion` is less than 23, the native library may fail to load when using `System.loadLibrary("dexkit")` in Xposed modules. This occurs because Android automatically compresses `.so` files in the APK's `lib/` directory, preventing the system from loading them via `System.loadLibrary()`. Two solutions are available:

1. **Configure legacy packaging** (Recommended):
   ```groovy
   android {
       packagingOptions {
           jniLibs {
               useLegacyPackaging true
           }
       }
   }
   ```

2. **Manual extraction and loading**:
   Extract `libdexkit.so` from the APK's `lib/` directory to a readable/writable location, then use `System.load("/path/to/libdexkit.so")`.

Sources: [doc-source/src/en/guide/quick-start.md:14-31](), [doc-source/src/zh-cn/guide/quick-start.md:14-30]()

---

## Adding DexKit Dependency

DexKit is distributed via Maven Central under the coordinate `org.luckypray:dexkit`. Add the dependency to your module's `build.gradle` or `build.gradle.kts`:

**Groovy (build.gradle):**
```groovy
repositories {
    mavenCentral()
}
dependencies {
    // Replace <version> with the desired version, e.g., '2.0.7'
    implementation 'org.luckypray:dexkit:<version>'
}
```

**Kotlin DSL (build.gradle.kts):**
```kotlin
repositories {
    mavenCentral()
}
dependencies {
    // Replace <version> with the desired version, e.g., '2.0.7'
    implementation("org.luckypray:dexkit:<version>")
}
```

**Artifact ID Change**: Starting with DexKit 2.0, the artifact ID changed from `DexKit` to `dexkit` (lowercase). Ensure you use the correct artifact ID for version 2.0 and later.

**Current Version**: Check the latest version at [Maven Central](https://central.sonatype.com/search?name=dexkit&namespace=org.luckypray).

Sources: [README.md:44-59](), [doc-source/src/en/guide/quick-start.md:33-63](), [doc-source/src/zh-cn/guide/quick-start.md:33-62]()

---

## Loading the Native Library

DexKit's core engine is implemented in C++ and distributed as a native library (`libdexkit.so`). The native library must be loaded before creating any `DexKitBridge` instances.

### Standard Loading Pattern

Load the library in a static initializer block:

**Java:**
```java
public class MainHook implements IXposedHookLoadPackage {
    
    static {
        System.loadLibrary("dexkit");
    }
    
    // ...
}
```

**Kotlin:**
```kotlin
class MainHook : IXposedHookLoadPackage {
    
    companion object {
        init {
            System.loadLibrary("dexkit")
        }
    }
    
    // ...
}
```

The `System.loadLibrary("dexkit")` call locates `libdexkit.so` in the APK's native library directories based on the device's ABI (e.g., `lib/arm64-v8a/libdexkit.so`).

### Alternative: Manual Loading

For environments where `System.loadLibrary()` fails (e.g., minSdkVersion < 23 without legacy packaging), manually extract and load the library:

```kotlin
val nativeLibDir = File(context.applicationInfo.nativeLibraryDir)
val libPath = File(nativeLibDir, "libdexkit.so").absolutePath
System.load(libPath)
```

Sources: [README.md:146-148](), [README.md:268-271](), [doc-source/src/en/index.md:59-60](), [doc-source/src/zh-cn/index.md:56-57]()

---

## Creating a DexKitBridge Instance

The `DexKitBridge` class is the primary entry point for DexKit operations. It initializes the native core engine, parses DEX files, and provides query methods for finding classes, methods, and fields.

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as User Code
    participant Bridge as DexKitBridge
    participant Native as native-bridge.cpp
    participant DexKit as DexKit (C++)
    participant DexItem as DexItem[N]
    participant Slicer as dex::Reader
    
    User->>Bridge: DexKitBridge.create(apkPath)
    Bridge->>Native: nativeInitDexKit(token, apkPath)
    Native->>DexKit: new DexKit(apkPath)
    
    alt APK Path
        DexKit->>DexKit: Extract DEX files from APK
    end
    
    loop For each DEX file
        DexKit->>DexItem: Create DexItem instance
        DexItem->>Slicer: dex::Reader(dex_data)
        Slicer->>DexItem: Parse DEX structure
        DexItem->>DexItem: InitBaseCache()
    end
    
    DexKit-->>Native: Bridge token (handle)
    Native-->>Bridge: token
    Bridge-->>User: DexKitBridge instance
    
    User->>User: Perform queries...
    
    User->>Bridge: .close()
    Bridge->>Native: nativeRelease(token)
    Native->>DexKit: delete DexKit instance
```

**DexKitBridge Initialization Process**

Sources: System architecture diagrams (provided context), [README.md:164-168](), [README.md:287-291]()

### Creation from APK Path

The most common initialization pattern uses the APK file path:

**Java:**
```java
public class MainHook implements IXposedHookLoadPackage {
    
    static {
        System.loadLibrary("dexkit");
    }
    
    @Override
    public void handleLoadPackage(XC_LoadPackage.LoadPackageParam loadPackageParam) {
        String apkPath = loadPackageParam.appInfo.sourceDir;
        
        // Try-with-resources automatically closes the bridge
        try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
            // Perform queries
            findTargetClass(bridge);
        }
    }
}
```

**Kotlin:**
```kotlin
class MainHook : IXposedHookLoadPackage {
    
    companion object {
        init {
            System.loadLibrary("dexkit")
        }
    }
    
    override fun handleLoadPackage(loadPackageParam: XC_LoadPackage.LoadPackageParam) {
        val apkPath = loadPackageParam.appInfo.sourceDir
        
        // .use {} automatically closes the bridge
        DexKitBridge.create(apkPath).use { bridge ->
            // Perform queries
            findTargetClass(bridge)
        }
    }
}
```

The `create(apkPath)` method:
1. Opens the APK file
2. Extracts all DEX files (classes.dex, classes2.dex, etc.)
3. Creates a `DexItem` instance for each DEX file
4. Initializes base caches (strings, types, class declarations)
5. Returns a `DexKitBridge` instance with a native handle

Sources: [README.md:144-168](), [README.md:266-291](), [doc-source/src/en/index.md:45-93](), [doc-source/src/zh-cn/index.md:44-89]()

### Creation from DEX Paths

For non-APK scenarios (e.g., testing with extracted DEX files), create from a list of DEX file paths:

**Java:**
```java
List<String> dexPaths = Arrays.asList(
    "/path/to/classes.dex",
    "/path/to/classes2.dex"
);

try (DexKitBridge bridge = DexKitBridge.create(dexPaths)) {
    // Perform queries
}
```

**Kotlin:**
```kotlin
val dexPaths = listOf(
    "/path/to/classes.dex",
    "/path/to/classes2.dex"
)

DexKitBridge.create(dexPaths).use { bridge ->
    // Perform queries
}
```

This overload is useful for:
- Testing on host machines (Windows, Linux, macOS)
- Processing pre-extracted DEX files
- Working with split APKs or modular applications

Sources: System architecture diagrams, module dependency diagram

### Creation Options Diagram

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Creation Methods"
        CreateAPK["DexKitBridge.create(apkPath)"]
        CreateDEX["DexKitBridge.create(dexPaths)"]
    end
    
    subgraph "Native Initialization"
        NativeInit["nativeInitDexKit"]
        DexKitCtor["DexKit Constructor"]
    end
    
    subgraph "DEX Processing"
        ExtractAPK["Extract DEX from APK"]
        LoadDEX["Load DEX files"]
        CreateItems["Create DexItem instances"]
    end
    
    subgraph "Result"
        BridgeInstance["DexKitBridge instance<br/>with native token"]
    end
    
    User-->CreateAPK
    User-->CreateDEX
    
    CreateAPK-->NativeInit
    CreateDEX-->NativeInit
    
    NativeInit-->DexKitCtor
    
    DexKitCtor-->ExtractAPK
    DexKitCtor-->LoadDEX
    
    ExtractAPK-->CreateItems
    LoadDEX-->CreateItems
    
    CreateItems-->BridgeInstance
    BridgeInstance-->User
```

**DexKitBridge Creation Pathways**

Sources: [README.md:164](), [README.md:287]()

---

## Lifecycle Management

`DexKitBridge` maintains native memory resources (DEX file mappings, caches, thread pools) that must be explicitly released to prevent memory leaks. Proper lifecycle management is critical.

### Memory Resources

Each `DexKitBridge` instance holds:
- Memory-mapped DEX files
- Multi-level caches (strings, opcodes, method invocations, cross-references)
- Thread pool for parallel queries
- Class declaration maps across DEX files

Failing to release these resources causes native memory leaks that are not managed by Java's garbage collector.

### Automatic Closure Patterns

**Java (try-with-resources):**

`DexKitBridge` implements `AutoCloseable`, allowing automatic resource management:

```java
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // Perform all queries here
    ClassData classData = bridge.findClass(...);
    MethodData methodData = bridge.findMethod(...);
} // bridge.close() called automatically
```

**Kotlin (.use extension):**

Kotlin's `.use` extension function provides equivalent functionality:

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    // Perform all queries here
    val classData = bridge.findClass { ... }
    val methodData = bridge.findMethod { ... }
} // bridge.close() called automatically
```

### Manual Lifecycle Management

For global or long-lived instances, manage the lifecycle manually:

**Java:**
```java
public class GlobalDexKit {
    private static DexKitBridge bridge = null;
    
    public static void initialize(String apkPath) {
        if (bridge != null) {
            throw new IllegalStateException("Already initialized");
        }
        bridge = DexKitBridge.create(apkPath);
    }
    
    public static DexKitBridge getBridge() {
        if (bridge == null) {
            throw new IllegalStateException("Not initialized");
        }
        return bridge;
    }
    
    public static void shutdown() {
        if (bridge != null) {
            bridge.close();
            bridge = null;
        }
    }
}
```

**Kotlin:**
```kotlin
object GlobalDexKit {
    private var bridge: DexKitBridge? = null
    
    fun initialize(apkPath: String) {
        check(bridge == null) { "Already initialized" }
        bridge = DexKitBridge.create(apkPath)
    }
    
    fun getBridge(): DexKitBridge {
        return checkNotNull(bridge) { "Not initialized" }
    }
    
    fun shutdown() {
        bridge?.close()
        bridge = null
    }
}
```

**Critical Rules:**
1. Create `DexKitBridge` only once per APK/DEX set
2. Reuse the same instance for all queries
3. Call `.close()` when no longer needed
4. Do not create multiple instances for the same APK

### Lifecycle Pattern Comparison

| Pattern | Use Case | Pros | Cons |
|---------|----------|------|------|
| `try-with-resources` (Java) | One-time batch queries | Automatic cleanup, no leaks | Limited scope, creates overhead if recreating |
| `.use {}` (Kotlin) | One-time batch queries | Automatic cleanup, idiomatic Kotlin | Limited scope, creates overhead if recreating |
| Manual management | Global state, long-lived | Reusable across app lifecycle | Requires careful cleanup, risk of leaks |

Sources: [README.md:160-168](), [README.md:277-291](), [doc-source/src/en/index.md:47-52](), [doc-source/src/zh-cn/index.md:46-49]()

---

## Complete Setup Example

The following example demonstrates a complete setup in an Xposed module:

**Java Example:**
```java
package com.example.xposedmodule;

import org.luckypray.dexkit.DexKitBridge;
import org.luckypray.dexkit.query.FindClass;
import org.luckypray.dexkit.query.matchers.ClassMatcher;
import org.luckypray.dexkit.result.ClassData;
import de.robv.android.xposed.IXposedHookLoadPackage;
import de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam;

public class MainHook implements IXposedHookLoadPackage {
    
    // Load native library in static initializer
    static {
        System.loadLibrary("dexkit");
    }
    
    @Override
    public void handleLoadPackage(LoadPackageParam lpparam) {
        if (!lpparam.packageName.equals("com.example.targetapp")) {
            return;
        }
        
        String apkPath = lpparam.appInfo.sourceDir;
        
        // Use try-with-resources for automatic cleanup
        try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
            // Perform queries
            ClassData classData = bridge.findClass(FindClass.create()
                .searchPackages("com.example.targetapp")
                .matcher(ClassMatcher.create()
                    .usingStrings("TargetString")
                )
            ).singleOrNull();
            
            if (classData != null) {
                Class<?> targetClass = classData.getInstance(lpparam.classLoader);
                // Hook methods, fields, etc.
            }
        }
    }
}
```

**Kotlin Example:**
```kotlin
package com.example.xposedmodule

import de.robv.android.xposed.IXposedHookLoadPackage
import de.robv.android.xposed.callbacks.XC_LoadPackage.LoadPackageParam
import org.luckypray.dexkit.DexKitBridge

class MainHook : IXposedHookLoadPackage {
    
    companion object {
        init {
            System.loadLibrary("dexkit")
        }
    }
    
    override fun handleLoadPackage(lpparam: LoadPackageParam) {
        if (lpparam.packageName != "com.example.targetapp") {
            return
        }
        
        val apkPath = lpparam.appInfo.sourceDir
        
        // Use .use for automatic cleanup
        DexKitBridge.create(apkPath).use { bridge ->
            // Perform queries
            val classData = bridge.findClass {
                searchPackages("com.example.targetapp")
                matcher {
                    usingStrings("TargetString")
                }
            }.singleOrNull()
            
            classData?.let {
                val targetClass = it.getInstance(lpparam.classLoader)
                // Hook methods, fields, etc.
            }
        }
    }
}
```

Sources: [README.md:139-168](), [README.md:260-291](), [doc-source/src/en/index.md:56-93](), [doc-source/src/zh-cn/index.md:54-89]()

---

## Summary

To use DexKit in your project:

1. **Add dependency**: Include `org.luckypray:dexkit:<version>` from Maven Central
2. **Check prerequisites**: Ensure JDK 11+, Kotlin 1.5+, AGP 4.2+, minSdkVersion 21+
3. **Configure packaging**: Enable `useLegacyPackaging` for minSdkVersion < 23
4. **Load native library**: Call `System.loadLibrary("dexkit")` in static initializer
5. **Create bridge instance**: Use `DexKitBridge.create(apkPath)` or `DexKitBridge.create(dexPaths)`
6. **Manage lifecycle**: Use try-with-resources/`.use`, or manually call `.close()`

After initialization, proceed to [Basic Usage Examples](#5.2) to learn how to construct queries and retrieve results.

---

# Page: Basic Usage Examples

# Basic Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/test/java/org/luckypray/dexkit/JavaReadMeTest.java](dexkit/src/test/java/org/luckypray/dexkit/JavaReadMeTest.java)
- [dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt](dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt)
- [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt](dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt)
- [doc-source/src/en/guide/example.md](doc-source/src/en/guide/example.md)
- [doc-source/src/en/index.md](doc-source/src/en/index.md)
- [doc-source/src/zh-cn/guide/example.md](doc-source/src/zh-cn/guide/example.md)
- [doc-source/src/zh-cn/index.md](doc-source/src/zh-cn/index.md)

</details>



This page provides simple, practical examples of using DexKit to find classes, methods, and fields in Android DEX files. These examples demonstrate the core query capabilities using basic matchers and straightforward criteria.

For installation instructions and DexKitBridge initialization, see [Installation and Setup](#5.1). For complex queries with nested matchers, method invocation patterns, and batch operations, see [Advanced Query Techniques](#5.3).

## Overview of Basic Query Workflow

The typical workflow for using DexKit involves three steps: creating a `DexKitBridge` instance, constructing a query with matchers, and processing the results.

```mermaid
sequenceDiagram
    participant App as "Your Code"
    participant Bridge as "DexKitBridge"
    participant Query as "Query Builder"
    participant Result as "Result Data"
    
    App->>Bridge: create(apkPath)
    Note over Bridge: Loads and parses DEX files
    
    App->>Query: findClass/findMethod/findField
    App->>Query: Configure matchers
    Query->>Query: searchPackages, matcher, etc.
    
    App->>Bridge: Execute query
    Bridge->>Bridge: Search DEX files
    Bridge->>Result: Return matching items
    
    Result->>App: ClassData/MethodData/FieldData
    App->>Result: getName(), getInstance(), etc.
```

**Sources:** [README.md:143-168](), [doc-source/src/en/index.md:45-89]()

## Creating a DexKitBridge Instance

Before performing any queries, you must create a `DexKitBridge` instance and load the native library. This is a time-consuming operation and should only be done once.

**Kotlin Example:**
```kotlin
companion object {
    init {
        System.loadLibrary("dexkit")
    }
}

val apkPath = loadPackageParam.appInfo.sourceDir
DexKitBridge.create(apkPath).use { bridge ->
    // Perform queries here
}
```

**Java Example:**
```java
static {
    System.loadLibrary("dexkit");
}

String apkPath = loadPackageParam.appInfo.sourceDir;
try (DexKitBridge bridge = DexKitBridge.create(apkPath)) {
    // Perform queries here
}
```

The `use` block (Kotlin) or `try-with-resources` (Java) automatically calls `bridge.close()` when finished, preventing memory leaks. For details on lifecycle management, see [Installation and Setup](#5.1).

**Sources:** [README.md:146-168](), [doc-source/src/en/index.md:56-75]()

## Finding Classes

### Basic Class Query Structure

Class queries use the `findClass` method with a `ClassMatcher` to specify search criteria. The matcher system allows you to filter classes by name, package, fields, methods, and other attributes.

```mermaid
graph TB
    FindClass["findClass()"]
    SearchPkg["searchPackages()"]
    ExcludePkg["excludePackages()"]
    Matcher["matcher { }"]
    ClassName["className"]
    Fields["fields { }"]
    Methods["methods { }"]
    Strings["usingStrings()"]
    Results["ClassData / ClassDataList"]
    
    FindClass --> SearchPkg
    FindClass --> ExcludePkg
    FindClass --> Matcher
    Matcher --> ClassName
    Matcher --> Fields
    Matcher --> Methods
    Matcher --> Strings
    FindClass --> Results
```

**Sources:** [doc-source/src/en/guide/example.md:89-172]()

### Finding a Class by Name

The simplest query finds a class by its exact name. This is useful when you know the class name but need to access it via reflection.

**Kotlin:**
```kotlin
val classData = bridge.findClass {
    matcher {
        className = "org.luckypray.dexkit.demo.PlayActivity"
    }
}.singleOrNull()

println(classData?.name) // org.luckypray.dexkit.demo.PlayActivity
```

**Java:**
```java
ClassData classData = bridge.findClass(FindClass.create()
    .matcher(ClassMatcher.create()
        .className("org.luckypray.dexkit.demo.PlayActivity")
    )
).singleOrNull();

System.out.println(classData.getName());
```

**Sources:** [README.md:171-178](), [doc-source/src/en/guide/example.md:89-96]()

### Finding Classes by Package Name

You can search within specific packages or exclude certain packages to narrow the search scope.

**Kotlin:**
```kotlin
val classes = bridge.findClass {
    searchPackages("org.luckypray.dexkit.demo")
    excludePackages("org.luckypray.dexkit.demo.annotations")
    matcher {
        // Additional criteria...
    }
}
```

**Java:**
```java
ClassDataList classes = bridge.findClass(FindClass.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .excludePackages("org.luckypray.dexkit.demo.annotations")
    .matcher(ClassMatcher.create()
        // Additional criteria...
    )
);
```

The `searchPackages` method limits the search to specified packages, while `excludePackages` excludes unwanted packages. Both methods improve performance by reducing the search space.

**Sources:** [README.md:173-175](), [doc-source/src/en/guide/example.md:92-95]()

### Finding Classes by Field Types

Classes can be identified by the types of fields they contain. This is useful when class names are obfuscated but field types remain stable.

**Kotlin:**
```kotlin
val classData = bridge.findClass {
    matcher {
        fields {
            addForType("android.widget.TextView")
            addForType("android.os.Handler")
            count = 2
        }
    }
}.singleOrNull()
```

**Java:**
```java
ClassData classData = bridge.findClass(FindClass.create()
    .matcher(ClassMatcher.create()
        .fields(FieldsMatcher.create()
            .addForType("android.widget.TextView")
            .addForType("android.os.Handler")
            .count(2)
        )
    )
).singleOrNull();
```

The `addForType` method adds a matcher for fields of a specific type, and `count` ensures the class has exactly that many fields matching the criteria.

**Sources:** [README.md:180-195](), [doc-source/src/en/guide/example.md:99-114]()

### Finding Classes by String Usage

Classes can be found based on strings used in their methods. This is particularly useful for obfuscated code where unique strings remain.

**Kotlin:**
```kotlin
val classData = bridge.findClass {
    matcher {
        usingStrings("PlayActivity", "onCreate", "onClick")
    }
}.singleOrNull()
```

**Java:**
```java
ClassData classData = bridge.findClass(FindClass.create()
    .matcher(ClassMatcher.create()
        .usingStrings("PlayActivity", "onCreate", "onClick")
    )
).singleOrNull();
```

The `usingStrings` method finds classes where methods use all specified strings. This is a fast way to identify classes with distinctive logging or constant strings.

**Sources:** [README.md:249](), [doc-source/src/en/guide/example.md:168]()

## Finding Methods

### Basic Method Query Structure

Method queries use the `findMethod` method with a `MethodMatcher` to specify criteria such as modifiers, return type, parameter types, and strings used within the method body.

```mermaid
graph TB
    FindMethod["findMethod()"]
    SearchPkg["searchPackages()"]
    Matcher["matcher { }"]
    MethodName["name"]
    Modifiers["modifiers"]
    ReturnType["returnType"]
    ParamTypes["paramTypes()"]
    ParamCount["paramCount"]
    UsingStrings["usingStrings()"]
    UsingNumbers["usingNumbers()"]
    Results["MethodData / MethodDataList"]
    
    FindMethod --> SearchPkg
    FindMethod --> Matcher
    Matcher --> MethodName
    Matcher --> Modifiers
    Matcher --> ReturnType
    Matcher --> ParamTypes
    Matcher --> ParamCount
    Matcher --> UsingStrings
    Matcher --> UsingNumbers
    FindMethod --> Results
```

**Sources:** [doc-source/src/en/index.md:77-89](), [README.md:196-230]()

### Finding a Method by Name and Signature

When you know the method name and signature, you can find it directly.

**Kotlin:**
```kotlin
val methodData = bridge.findMethod {
    matcher {
        modifiers = Modifier.PROTECTED
        name = "onCreate"
        returnType = "void"
        paramTypes("android.os.Bundle")
    }
}.singleOrNull()
```

**Java:**
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .modifiers(Modifier.PROTECTED)
        .name("onCreate")
        .returnType("void")
        .paramTypes("android.os.Bundle")
    )
).singleOrNull();
```

The `modifiers` field uses flags from `java.lang.reflect.Modifier`, such as `PUBLIC`, `PRIVATE`, `STATIC`, and `FINAL`. Multiple modifiers are combined with bitwise OR (`|` in Java, `or` in Kotlin).

**Sources:** [README.md:200-210](), [doc-source/src/en/guide/example.md:118-130]()

### Finding Methods by Strings Used

Methods can be identified by unique strings they contain, such as log tags or error messages.

**Kotlin:**
```kotlin
val methodData = bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC
        returnType = "boolean"
        paramCount = 0
        usingStrings("VipCheckUtil", "userInfo:")
    }
}.single()
```

**Java:**
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .modifiers(Modifier.PUBLIC)
        .returnType("boolean")
        .paramCount(0)
        .usingStrings("VipCheckUtil", "userInfo:")
    )
).single();
```

This is one of DexKit's most powerful features for handling obfuscated code. The method above could be identified even if its name changes across app versions.

**Sources:** [doc-source/src/en/index.md:77-89](), [README.md:118-127]()

### Finding Methods by Numbers Used

Methods can also be identified by numeric constants they use.

**Kotlin:**
```kotlin
val methodData = bridge.findMethod {
    matcher {
        paramTypes("android.view.View")
        usingNumbers(0.01, -1, 0.987, 0, 114514)
    }
}.singleOrNull()
```

**Java:**
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .paramTypes("android.view.View")
        .usingNumbers(0.01, -1, 0.987, 0, 114514)
    )
).singleOrNull();
```

The `usingNumbers` method accepts values of type `Byte`, `Short`, `Int`, `Long`, `Float`, or `Double`. Methods must use all specified numbers to match.

**Sources:** [README.md:212-214](), [doc-source/src/en/guide/example.md:131-135]()

### Finding Methods with Fuzzy Parameter Matching

When parameter types are obfuscated or unknown, use `null` to match any type.

**Kotlin:**
```kotlin
val methodData = bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC or Modifier.STATIC
        returnType = "void"
        paramTypes("android.view.View", null)  // Second parameter is any type
        usingStrings("onClick")
    }
}.singleOrNull()
```

**Java:**
```java
MethodData methodData = bridge.findMethod(FindMethod.create()
    .matcher(MethodMatcher.create()
        .modifiers(Modifier.PUBLIC | Modifier.STATIC)
        .returnType("void")
        .paramTypes("android.view.View", null)  // Second parameter is any type
        .usingStrings("onClick")
    )
).singleOrNull();
```

Using `paramTypes` with `null` values implicitly sets the parameter count. The above example will only match methods with exactly 2 parameters.

**Sources:** [doc-source/src/en/guide/example.md:223-242]()

## Finding Fields

### Basic Field Query Structure

Field queries use the `findField` method with a `FieldMatcher` to specify criteria such as modifiers, type, and name.

```mermaid
graph TB
    FindField["findField()"]
    SearchPkg["searchPackages()"]
    Matcher["matcher { }"]
    FieldName["name"]
    Modifiers["modifiers"]
    FieldType["type"]
    Results["FieldData / FieldDataList"]
    
    FindField --> SearchPkg
    FindField --> Matcher
    Matcher --> FieldName
    Matcher --> Modifiers
    Matcher --> FieldType
    FindField --> Results
```

**Sources:** [README.md:180-195]()

### Finding a Field by Name and Type

**Kotlin:**
```kotlin
val fieldData = bridge.findField {
    matcher {
        modifiers = Modifier.PRIVATE or Modifier.STATIC or Modifier.FINAL
        type = "java.lang.String"
        name = "TAG"
    }
}.singleOrNull()
```

**Java:**
```java
FieldData fieldData = bridge.findField(FindField.create()
    .matcher(FieldMatcher.create()
        .modifiers(Modifier.PRIVATE | Modifier.STATIC | Modifier.FINAL)
        .type("java.lang.String")
        .name("TAG")
    )
).singleOrNull();
```

This example finds a private static final String field named "TAG", a common pattern for logging tags in Android.

**Sources:** [README.md:180-189](), [doc-source/src/en/guide/example.md:100-108]()

### Finding Fields by Type Only

When the field name is obfuscated but the type is stable:

**Kotlin:**
```kotlin
val fields = bridge.findField {
    searchPackages("org.luckypray.dexkit.demo")
    matcher {
        type = "android.widget.TextView"
    }
}
```

**Java:**
```java
FieldDataList fields = bridge.findField(FindField.create()
    .searchPackages("org.luckypray.dexkit.demo")
    .matcher(FieldMatcher.create()
        .type("android.widget.TextView")
    )
);
```

This finds all TextView fields in the specified package, regardless of their names.

**Sources:** [README.md:191-192]()

## Working with Results

### Result Data Types

DexKit queries return result objects that wrap the found DEX elements:

| Query Type | Result Type | Collection Type |
|------------|-------------|-----------------|
| `findClass` | `ClassData` | `ClassDataList` |
| `findMethod` | `MethodData` | `MethodDataList` |
| `findField` | `FieldData` | `FieldDataList` |

All result types provide methods to access metadata and convert to Java reflection objects.

**Sources:** [README.md:252-256]()

### Accessing Result Properties

**Kotlin:**
```kotlin
val classData = bridge.findClass { /* ... */ }.singleOrNull()

classData?.let {
    println("Name: ${it.name}")
    println("Descriptor: ${it.descriptor}")
    println("Source File: ${it.sourceFile}")
    println("Is Interface: ${it.isInterface}")
    println("Is Abstract: ${it.isAbstract}")
}
```

**Java:**
```java
ClassData classData = bridge.findClass(/* ... */).singleOrNull();

if (classData != null) {
    System.out.println("Name: " + classData.getName());
    System.out.println("Descriptor: " + classData.getDescriptor());
    System.out.println("Source File: " + classData.getSourceFile());
    System.out.println("Is Interface: " + classData.isInterface());
    System.out.println("Is Abstract: " + classData.isAbstract());
}
```

**Sources:** [README.md:252-256]()

### Converting to Reflection Objects

Results can be converted to Java reflection objects for use with hooking frameworks or direct invocation.

**Kotlin:**
```kotlin
val methodData = bridge.findMethod { /* ... */ }.single()
val method: Method = methodData.getMethodInstance(hostClassLoader)

// Use with Xposed
XposedBridge.hookMethod(method, object : XC_MethodHook() {
    override fun beforeHookedMethod(param: MethodHookParam) {
        // Hook logic
    }
})
```

**Java:**
```java
MethodData methodData = bridge.findMethod(/* ... */).single();
Method method = methodData.getMethodInstance(hostClassLoader);

// Use with Xposed
XposedBridge.hookMethod(method, new XC_MethodHook() {
    @Override
    protected void beforeHookedMethod(MethodHookParam param) {
        // Hook logic
    }
});
```

Similarly, `ClassData.getInstance(classLoader)` returns a `Class<?>` object, and `FieldData.getFieldInstance(classLoader)` returns a `Field` object.

**Sources:** [README.md:255-256](), [doc-source/src/en/index.md:87-88]()

### Handling Multiple Results

Query methods return list types that support various operations:

**Kotlin:**
```kotlin
val methods = bridge.findMethod { /* ... */ }

// Get single result (throws if not exactly one)
val single = methods.single()

// Get single result or null
val singleOrNull = methods.singleOrNull()

// Get first result
val first = methods.first()

// Iterate all results
methods.forEach { methodData ->
    println(methodData.name)
}

// Filter results
val publicMethods = methods.filter { it.isPublic }
```

**Java:**
```java
MethodDataList methods = bridge.findMethod(/* ... */);

// Get single result (throws if not exactly one)
MethodData single = methods.single();

// Get single result or null
MethodData singleOrNull = methods.singleOrNull();

// Get first result
MethodData first = methods.first();

// Iterate all results
for (MethodData methodData : methods) {
    System.out.println(methodData.getName());
}
```

**Sources:** [README.md:251](), [doc-source/src/en/guide/example.md:170]()

## Query Result Serialization

DexKit provides wrapper classes (`DexClass`, `DexMethod`, `DexField`) for serializing query results to strings. This allows caching results across app launches.

```mermaid
graph LR
    QueryResult["Query Result<br/>(ClassData/MethodData/FieldData)"]
    Wrapper["Wrapper Class<br/>(DexClass/DexMethod/DexField)"]
    String["Serialized String"]
    Storage["SharedPreferences<br/>or File Storage"]
    Reflection["Reflection Object<br/>(Class/Method/Field)"]
    
    QueryResult -->|"toDexClass()<br/>toDexMethod()<br/>toDexField()"| Wrapper
    Wrapper -->|"serialize()"| String
    String --> Storage
    Storage --> String
    String -->|"deserialize()"| Wrapper
    Wrapper -->|"getInstance(classLoader)"| Reflection
```

**Kotlin Example:**
```kotlin
// Save query result
val methodData = bridge.findMethod { /* ... */ }.single()
val dexMethod = methodData.toDexMethod()
val serialized = dexMethod.serialize()
sharedPreferences.edit().putString("method_key", serialized).apply()

// Load and use later
val descriptor = sharedPreferences.getString("method_key", null)
if (descriptor != null) {
    val dexMethod = DexMethod(descriptor)
    val method = dexMethod.getMethodInstance(hostClassLoader)
    // Use method...
}
```

**Java Example:**
```java
// Save query result
MethodData methodData = bridge.findMethod(/* ... */).single();
DexMethod dexMethod = methodData.toDexMethod();
String serialized = dexMethod.serialize();
sharedPreferences.edit().putString("method_key", serialized).apply();

// Load and use later
String descriptor = sharedPreferences.getString("method_key", null);
if (descriptor != null) {
    DexMethod dexMethod = new DexMethod(descriptor);
    Method method = dexMethod.getMethodInstance(hostClassLoader);
    // Use method...
}
```

This pattern is useful for Xposed modules that want to avoid re-running expensive queries on every app launch when the target app hasn't updated.

**Sources:** [doc-source/src/en/guide/example.md:245-286]()

## Summary of Basic Query Patterns

| Query Goal | Key Matchers | Example |
|------------|--------------|---------|
| Find class by name | `className` | `className = "com.example.MyClass"` |
| Find class by package | `searchPackages` | `searchPackages("com.example")` |
| Find class by fields | `fields { addForType(...) }` | `addForType("android.widget.TextView")` |
| Find class by strings | `usingStrings(...)` | `usingStrings("TAG", "onCreate")` |
| Find method by signature | `name`, `returnType`, `paramTypes` | `name = "onCreate"; paramTypes("Bundle")` |
| Find method by strings | `usingStrings(...)` | `usingStrings("VipCheck", "userInfo:")` |
| Find method by numbers | `usingNumbers(...)` | `usingNumbers(114514, 0.01)` |
| Find field by type | `type` | `type = "java.lang.String"` |
| Find field by name | `name` | `name = "TAG"` |

For more complex scenarios involving nested matchers, method invocation patterns, caller/callee analysis, and batch operations, see [Advanced Query Techniques](#5.3).

**Sources:** [README.md:61-382](), [doc-source/src/en/guide/example.md:1-286]()

---

# Page: Advanced Query Techniques

# Advanced Query Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/test/java/org/luckypray/dexkit/JavaReadMeTest.java](dexkit/src/test/java/org/luckypray/dexkit/JavaReadMeTest.java)
- [dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt](dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt)
- [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt](dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt)
- [doc-source/src/en/guide/example.md](doc-source/src/en/guide/example.md)
- [doc-source/src/en/index.md](doc-source/src/en/index.md)
- [doc-source/src/zh-cn/guide/example.md](doc-source/src/zh-cn/guide/example.md)
- [doc-source/src/zh-cn/index.md](doc-source/src/zh-cn/index.md)

</details>



This page covers advanced query patterns and techniques for building complex searches in DexKit. These techniques enable precise targeting of obfuscated code through nested matchers, call graph analysis, bytecode pattern matching, and multi-condition constraints.

For basic query syntax and simple examples, see [Basic Usage Examples](#5.2). For comprehensive matcher API documentation, see [Query Reference](#6).

## Nested Matcher Composition

DexKit matchers support recursive composition, allowing queries to traverse class hierarchies and method invocation chains. This is particularly useful when target classes or methods are identified by their relationships rather than direct properties.

### Superclass Chain Traversal

When a target class's only stable characteristic is its inheritance hierarchy, you can nest `ClassMatcher` instances through the `superClass` property to traverse the chain:

```kotlin
bridge.findClass {
    matcher { // ClassMatcher
        superClass { // ClassMatcher
            superClass { // ClassMatcher
                superClass { // ClassMatcher
                    superClass { // ClassMatcher
                        superClass = "android.app.Activity"
                    }
                }
            }
        }
    }
}
```

This pattern matches any class that is exactly 5 levels of inheritance from `android.app.Activity`. Each nested `ClassMatcher` applies its own filters at that inheritance level.

**Diagram: Nested ClassMatcher Composition**

```mermaid
graph TB
    Query["findClass { }"]
    M1["ClassMatcher (Target)"]
    M2["superClass { ClassMatcher }"]
    M3["superClass { ClassMatcher }"]
    M4["superClass { ClassMatcher }"]
    M5["superClass { ClassMatcher }"]
    Base["superClass = 'android.app.Activity'"]
    
    Query --> M1
    M1 --> M2
    M2 --> M3
    M3 --> M4
    M4 --> M5
    M5 --> Base
    
    Result["Results: Classes matching<br/>the full chain"]
    M1 --> Result
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:178-214](), [doc-source/src/en/guide/example.md:182-218]()

### Method Invocation Chain Analysis

The `invokeMethods` property of `MethodMatcher` accepts a `MethodsMatcher`, which itself contains `MethodMatcher` instances. This enables finding methods based on what they call:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("boolean")
        invokeMethods {
            add {
                modifiers = Modifier.PUBLIC or Modifier.STATIC
                returnType = "int"
                usingStrings(listOf("getRandomDice: "), StringMatchType.Equals)
            }
            matchType = MatchType.Contains
        }
    }
}
```

This finds methods with a `boolean` parameter that call at least one `public static` method returning `int` and using the string `"getRandomDice: "`.

**Diagram: Method Invocation Matcher Flow**

```mermaid
graph LR
    Target["MethodMatcher<br/>(Target Method)"]
    InvokeMethods["invokeMethods { MethodsMatcher }"]
    CalledMethod["MethodMatcher<br/>(Called Method)"]
    Criteria["modifiers, returnType,<br/>usingStrings criteria"]
    MatchType["matchType = MatchType.Contains"]
    
    Target --> InvokeMethods
    InvokeMethods --> CalledMethod
    InvokeMethods --> MatchType
    CalledMethod --> Criteria
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:133-145](), [dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt:75-88]()

## Fuzzy Matching Strategies

### Null Parameter Types

When a method's parameter types are obfuscated or unknown, use `null` in the `paramTypes` list to match any type at that position:

```kotlin
bridge.findMethod {
    matcher {
        modifiers = Modifier.PUBLIC or Modifier.STATIC
        returnType = "void"
        paramTypes("android.view.View", null)  // Second param matches any type
        usingStrings("onClick")
    }
}
```

The `null` acts as a wildcard while still enforcing parameter count (2 parameters in this example).

**Sources:** [doc-source/src/zh-cn/guide/example.md:220-237](), [doc-source/src/en/guide/example.md:223-243]()

### String Match Types

String matchers support multiple matching strategies through the `StringMatchType` enum:

| Match Type | Behavior | Use Case |
|------------|----------|----------|
| `Equals` | Exact match | Known unobfuscated strings |
| `Contains` | Substring match | Partial string patterns |
| `StartsWith` | Prefix match | Known prefixes with variable suffixes |
| `EndsWith` | Suffix match | Known suffixes with variable prefixes |

Each matcher accepting strings (e.g., `name`, `type`, `usingStrings`) supports an optional `StringMatchType` parameter:

```kotlin
bridge.findClass {
    matcher {
        annotations {
            add {
                type("Router", StringMatchType.EndsWith)
            }
        }
    }
}
```

**Sources:** [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:50-68]()

### Case-Insensitive Matching

Most string matchers accept an `ignoreCase` boolean parameter:

```kotlin
bridge.findClass {
    matcher {
        superClass("appcompatactivity", StringMatchType.EndsWith, ignoreCase = true)
        interfaces {
            add("android.view.View\$OnClicklistener", StringMatchType.Equals, ignoreCase = true)
        }
    }
}
```

**Sources:** [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:169-183]()

## Multi-Condition Class Queries

Complex class searches combine field matchers, method matchers, and annotation matchers to create highly specific filters.

**Diagram: Multi-Condition ClassMatcher Structure**

```mermaid
graph TB
    FindClass["bridge.findClass { }"]
    Packages["searchPackages()<br/>excludePackages()"]
    ClassMatcher["matcher { ClassMatcher }"]
    
    Fields["fields { FieldsMatcher }"]
    Methods["methods { MethodsMatcher }"]
    Annotations["annotations { AnnotationsMatcher }"]
    UsingStrings["usingStrings()"]
    
    FieldMatchers["add { FieldMatcher }<br/>addForType()"]
    MethodMatchers["add { MethodMatcher }<br/>count()"]
    AnnotationMatchers["add { AnnotationMatcher }"]
    
    FieldProps["modifiers, type, name"]
    MethodProps["modifiers, returnType,<br/>paramTypes, usingStrings,<br/>usingNumbers, invokeMethods"]
    AnnotationProps["type, elements"]
    
    FindClass --> Packages
    FindClass --> ClassMatcher
    ClassMatcher --> Fields
    ClassMatcher --> Methods
    ClassMatcher --> Annotations
    ClassMatcher --> UsingStrings
    
    Fields --> FieldMatchers
    Methods --> MethodMatchers
    Annotations --> AnnotationMatchers
    
    FieldMatchers --> FieldProps
    MethodMatchers --> MethodProps
    AnnotationMatchers --> AnnotationProps
```

### Field Collection Matching

The `fields` property accepts a `FieldsMatcher` that can specify multiple field requirements and count constraints:

```kotlin
bridge.findClass {
    matcher {
        fields {
            add {
                modifiers = Modifier.PRIVATE or Modifier.STATIC or Modifier.FINAL
                type = "java.lang.String"
                name = "TAG"
            }
            addForType("android.widget.TextView")
            addForType("android.os.Handler")
            count = 3  // Exactly 3 fields total
        }
    }
}
```

The `addForType` convenience method creates a `FieldMatcher` matching only the specified type.

**Sources:** [doc-source/src/zh-cn/guide/example.md:95-111](), [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:94-110]()

### Method Collection Matching

The `methods` property accepts a `MethodsMatcher` that aggregates multiple method criteria:

```kotlin
bridge.findClass {
    matcher {
        methods {
            add {
                modifiers = Modifier.PROTECTED
                name = "onCreate"
                returnType = "void"
                paramTypes("android.os.Bundle")
                usingStrings("onCreate")
            }
            add {
                paramTypes("android.view.View")
                usingNumbers(0.01, -1, 0.987, 0, 114514)
            }
            count(1..10)  // Between 1 and 10 methods
        }
    }
}
```

The `count` method accepts either a single value, a range, or min/max parameters.

**Sources:** [doc-source/src/zh-cn/guide/example.md:112-148](), [dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt:54-90]()

### Complete Multi-Condition Example

Combining all matcher types creates precise queries for complex obfuscated code:

```kotlin
val classData = bridge.findClass {
    searchPackages("org.luckypray.dexkit.demo")
    excludePackages("org.luckypray.dexkit.demo.annotations")
    matcher {
        fields {
            add { /* field criteria */ }
            count = 3
        }
        methods {
            add { /* method criteria 1 */ }
            add { /* method criteria 2 */ }
            count(1..10)
        }
        annotations {
            add { /* annotation criteria */ }
        }
        usingStrings("PlayActivity", "onClick", "onCreate")
    }
}.single()
```

This query intersects all conditions: classes must match field requirements AND method requirements AND annotation requirements AND use all specified strings across their methods.

**Sources:** [doc-source/src/zh-cn/guide/example.md:86-169](), [dexkit/src/test/java/org/luckypray/dexkit/KtReadMeTest.kt:28-114]()

## Annotation-Based Queries

### Basic Annotation Type Matching

The `annotations` property accepts an `AnnotationsMatcher`:

```kotlin
bridge.findClass {
    matcher {
        annotations {
            add {
                type("Router", StringMatchType.EndsWith)
            }
        }
    }
}
```

This finds classes annotated with any annotation type ending in "Router".

**Sources:** [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:50-68]()

### Annotation Element Matching

The `addElement` method on `AnnotationMatcher` matches annotation parameter values:

```kotlin
bridge.findClass {
    matcher {
        addAnnotation {
            type("Router", StringMatchType.EndsWith)
            addElement {
                name = "path"
                value {
                    stringValue("/main", StringMatchType.Equals)
                }
            }
        }
    }
}
```

This finds classes with a `@Router` annotation where the `path` element equals `"/main"`.

**Diagram: AnnotationMatcher Element Matching**

```mermaid
graph TB
    ClassMatcher["matcher { ClassMatcher }"]
    Annotations["annotations { AnnotationsMatcher }"]
    AnnotationMatcher["add { AnnotationMatcher }"]
    Type["type('Router', EndsWith)"]
    Elements["addElement { AnnotationElementMatcher }"]
    
    ElementName["name = 'path'"]
    ElementValue["value { }"]
    StringValue["stringValue('/main', Equals)"]
    
    ClassMatcher --> Annotations
    Annotations --> AnnotationMatcher
    AnnotationMatcher --> Type
    AnnotationMatcher --> Elements
    
    Elements --> ElementName
    Elements --> ElementValue
    ElementValue --> StringValue
```

**Sources:** [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:71-91](), [doc-source/src/zh-cn/guide/example.md:149-163]()

## Call Graph Analysis

### Finding Methods by Invocation Targets

The `invokeMethods` property enables finding methods based on their call graph:

```kotlin
bridge.findMethod {
    matcher {
        paramTypes("boolean")
        invokeMethods {
            add {
                modifiers = Modifier.PUBLIC or Modifier.STATIC
                returnType = "int"
                usingStrings(listOf("getRandomDice: "), StringMatchType.Equals)
            }
            matchType = MatchType.Contains
        }
    }
}
```

The `matchType` property controls how the collection is matched:
- `MatchType.Contains`: Target method must call at least all specified methods
- `MatchType.Equals`: Target method must call exactly the specified methods

**Sources:** [doc-source/src/zh-cn/guide/example.md:133-145]()

### Reverse Call Graph (Caller Methods)

The `callerMethods` property performs reverse lookup to find methods that call the target:

```kotlin
bridge.findMethod {
    matcher {
        callerMethods {
            add {
                declaredClass("org.luckypray.dexkit.demo.PlayActivity")
                name = "onCreate"
            }
        }
    }
}
```

This finds all methods called by `PlayActivity.onCreate`.

### Cross-DEX Call Resolution

When methods call across DEX file boundaries, DexKit's cross-reference resolution ensures complete results. The native engine tracks method invocations through the `method_cross_info` structure and aggregates callers using `PutCrossRef` (see [Core/dexkit/dex_item.cpp]()).

**Diagram: Cross-DEX Call Graph Analysis**

```mermaid
graph TB
    subgraph "DEX 1"
        Method1["Method A"]
    end
    
    subgraph "DEX 2"
        Method2["Method B<br/>(invokes A)"]
    end
    
    subgraph "DEX 3"
        Method3["Method C<br/>(invokes A)"]
    end
    
    Query["findMethod { matcher {<br/>callerMethods { ... }<br/>} }"]
    CrossInfo["method_cross_info<br/>PutCrossRef aggregation"]
    Results["Complete caller list:<br/>Method B, Method C"]
    
    Method2 -.->|"cross-DEX call"| Method1
    Method3 -.->|"cross-DEX call"| Method1
    
    Query --> CrossInfo
    CrossInfo --> Method1
    CrossInfo --> Results
```

**Sources:** High-level architecture diagrams (Diagram 5)

## Bytecode Pattern Matching

### Number Usage Patterns

The `usingNumbers` method matches numeric constants in method bytecode:

```kotlin
bridge.findMethod {
    matcher {
        usingNumbers(0.01, -1, 0.987, 0, 114514)
    }
}
```

This finds methods using all five specified numbers. Supported types: `Byte`, `Short`, `Int`, `Long`, `Float`, `Double`.

**Sources:** [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:269-277]()

### String Usage Patterns

The `usingStrings` method matches string constants:

```kotlin
bridge.findMethod {
    matcher {
        usingStrings("VipCheckUtil", "userInfo:")
    }
}
```

For more complex string patterns, pass a list with explicit match types:

```kotlin
matcher {
    usingStrings(listOf("getRandomDice: "), StringMatchType.Equals)
}
```

**Sources:** [doc-source/src/en/index.md:79-89](), [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:113-122]()

### OpCode Sequence Matching

The `opCodes` property on `MethodMatcher` accepts an `OpCodesMatcher` for bytecode instruction pattern matching:

```kotlin
bridge.findMethod {
    matcher {
        opCodes {
            // Specify opcodes and matching strategy
            opcodes = listOf(/* opcode values */)
            matchType = MatchType.Contains
        }
    }
}
```

OpCode matching requires the opcode cache to be initialized, which happens automatically when this matcher is used.

**Sources:** Referenced in matcher hierarchy (Diagram 4 from context)

## Collection Constraints and Match Types

### Count Constraints

Collection matchers (`FieldsMatcher`, `MethodsMatcher`, `InterfacesMatcher`, `AnnotationsMatcher`) support count constraints:

```kotlin
// Exact count
fields { count = 3 }

// Range
methods { count(1..10) }

// Min and max
interfaces { count(min = 1, max = 5) }
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:110-148]()

### Match Type Semantics

The `matchType` property controls collection matching behavior:

| Match Type | Semantics |
|------------|-----------|
| `MatchType.Contains` | Target must contain at least all specified elements |
| `MatchType.Equals` | Target must contain exactly the specified elements |

Example for method invocations:

```kotlin
invokeMethods {
    add { /* method 1 */ }
    add { /* method 2 */ }
    matchType = MatchType.Contains  // Must call at least these two
}
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:142-144]()

## Query Result Management

### Serialization with Wrapper Classes

Query results can be converted to serializable wrapper classes:

```kotlin
val methodData = bridge.findMethod { /* ... */ }.single()
val dexMethod = methodData.toDexMethod()
val serialized = dexMethod.serialize()
```

Wrapper classes `DexClass`, `DexMethod`, and `DexField` implement the `ISerializable` interface.

**Sources:** [doc-source/src/zh-cn/guide/example.md:240-278](), [doc-source/src/en/guide/example.md:245-286]()

### Deserialization and Instance Retrieval

Deserialize saved results and retrieve runtime instances:

```kotlin
val descriptor = sp.getString("onClickMethod", null)
val dexMethod = DexMethod(descriptor)
// Alternative deserialization methods:
// val dexMethod = DexMethod.deserialize(descriptor)
// val dexMethod = ISerializable.deserialize(descriptor) as DexMethod
// val dexMethod = ISerializable.deserializeAs<DexMethod>(descriptor)

val method = dexMethod.getMethodInstance(hostClassLoader)
```

**Diagram: Result Serialization Flow**

```mermaid
graph LR
    Query["bridge.findMethod { }"]
    MethodData["MethodData result"]
    Wrapper["methodData.toDexMethod()"]
    DexMethod["DexMethod"]
    Serialize["dexMethod.serialize()"]
    String["String descriptor"]
    
    Storage["SharedPreferences"]
    Retrieve["sp.getString()"]
    Deserialize["DexMethod(descriptor)"]
    Instance["dexMethod.getMethodInstance()"]
    RuntimeMethod["java.lang.reflect.Method"]
    
    Query --> MethodData
    MethodData --> Wrapper
    Wrapper --> DexMethod
    DexMethod --> Serialize
    Serialize --> String
    String --> Storage
    
    Storage --> Retrieve
    Retrieve --> Deserialize
    Deserialize --> DexMethod
    DexMethod --> Instance
    Instance --> RuntimeMethod
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:249-278](), [doc-source/src/en/guide/example.md:256-286]()

### Persistence Strategies

Serialized descriptors are compact strings suitable for `SharedPreferences`, databases, or configuration files. This enables:

1. **Cache query results** to avoid re-parsing DEX files
2. **Version-specific mappings** stored per app version
3. **Fallback chains** where cached results are tried before expensive queries

The descriptor format encodes the full class/method/field signature in a parseable format compatible with the JVM descriptor syntax.

**Sources:** [doc-source/src/zh-cn/guide/example.md:240-278]()

## Performance Considerations

### Package Filtering

Always use `searchPackages` and `excludePackages` to limit search scope:

```kotlin
bridge.findClass {
    searchPackages("org.luckypray.dexkit.demo")
    excludePackages("org.luckypray.dexkit.demo.annotations")
    matcher { /* ... */ }
}
```

This reduces the candidate set before matcher evaluation, significantly improving performance.

**Sources:** [doc-source/src/zh-cn/guide/example.md:89-92](), [dexkit/src/test/java/org/luckypray/dexkit/UnitTest.kt:28-35]()

### Lazy Cache Initialization

Expensive caches (opcode sequences, string usage, call graphs) are initialized only when required by the query. Structure queries to avoid unnecessary cache builds by ordering matchers from cheapest to most expensive.

**Sources:** High-level architecture diagrams (Diagram 2, Diagram 6)

### Query Result Caching

Store serialized results after first query to avoid repeated DEX parsing:

```kotlin
val cachedDescriptor = sp.getString("targetMethod", null)
val method = if (cachedDescriptor != null) {
    DexMethod(cachedDescriptor).getMethodInstance(classLoader)
} else {
    val result = bridge.findMethod { /* expensive query */ }.single()
    sp.edit().putString("targetMethod", result.toDexMethod().serialize()).apply()
    result.getMethodInstance(classLoader)
}
```

**Sources:** [doc-source/src/zh-cn/guide/example.md:265-277]()

---

# Page: Query Reference

# Query Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



This document provides a comprehensive reference for constructing queries in DexKit to find classes, methods, and fields within DEX files. The query system uses a fluent API with matcher objects to specify search criteria ranging from simple name matches to complex bytecode pattern analysis.

For information about executing queries and processing results, see [Data Reference](#7). For practical examples and usage patterns, see [Getting Started](#5).

## Query System Architecture

DexKit's query system is built around composable matcher objects that define search criteria. The system supports both simple property-based matching and complex pattern analysis including bytecode opcodes, string usage, and cross-references.

```mermaid
graph TB
    subgraph "Query Construction Layer"
        FindClass["FindClass"]
        FindMethod["FindMethod"] 
        FindField["FindField"]
        BatchFind["BatchFindXxx"]
    end
    
    subgraph "Core Matcher Types"
        ClassMatcher["ClassMatcher"]
        MethodMatcher["MethodMatcher"]
        FieldMatcher["FieldMatcher"]
        ParameterMatcher["ParameterMatcher"]
    end
    
    subgraph "Specialized Matchers"
        AnnotationsMatcher["AnnotationsMatcher"]
        StringMatcher["StringMatcher"]
        OpCodesMatcher["OpCodesMatcher"]
        AccessFlagsMatcher["AccessFlagsMatcher"]
    end
    
    subgraph "Collection Matchers"
        MethodsMatcher["MethodsMatcher"]
        FieldsMatcher["FieldsMatcher"]
        InterfacesMatcher["InterfacesMatcher"]
        ParametersMatcher["ParametersMatcher"]
    end
    
    FindClass --> ClassMatcher
    FindMethod --> MethodMatcher
    FindField --> FieldMatcher
    BatchFind --> ClassMatcher
    BatchFind --> MethodMatcher
    BatchFind --> FieldMatcher
    
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> InterfacesMatcher
    ClassMatcher --> AnnotationsMatcher
    
    MethodMatcher --> ParametersMatcher
    MethodMatcher --> AnnotationsMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> MethodsMatcher
    
    FieldMatcher --> AnnotationsMatcher
    FieldMatcher --> MethodsMatcher
    
    ParametersMatcher --> ParameterMatcher
    MethodsMatcher --> MethodMatcher
    FieldsMatcher --> FieldMatcher
    
    AnnotationsMatcher --> StringMatcher
    ClassMatcher --> StringMatcher
    MethodMatcher --> StringMatcher
    FieldMatcher --> StringMatcher
    ParameterMatcher --> StringMatcher
    
    MethodMatcher --> AccessFlagsMatcher
    ClassMatcher --> AccessFlagsMatcher
    FieldMatcher --> AccessFlagsMatcher
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-58](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-74](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-54]()

## Matcher Composition Patterns

The query system supports deep composition where matchers can contain other matchers to create complex search criteria. This enables queries like "find methods that invoke other methods with specific signatures" or "find classes that implement interfaces with certain annotations."

```mermaid
graph TD
    subgraph "Method Search Example"
        MethodQuery["MethodMatcher"]
        MethodQuery --> DeclaredClass["declaredClass(ClassMatcher)"]
        MethodQuery --> ReturnType["returnType(ClassMatcher)"] 
        MethodQuery --> Parameters["params(ParametersMatcher)"]
        MethodQuery --> InvokeMethods["invokeMethods(MethodsMatcher)"]
        MethodQuery --> UsingStrings["usingStrings(StringMatcher[])"]
        MethodQuery --> OpCodes["opCodes(OpCodesMatcher)"]
        
        DeclaredClass --> ClassNameMatcher["className(StringMatcher)"]
        DeclaredClass --> SuperClassMatcher["superClass(ClassMatcher)"]
        
        Parameters --> ParamMatcher["ParameterMatcher[]"]
        ParamMatcher --> ParamType["type(ClassMatcher)"]
        ParamMatcher --> ParamAnnotations["annotations(AnnotationsMatcher)"]
        
        InvokeMethods --> InvokedMethod["MethodMatcher"]
        InvokedMethod --> InvokedMethodName["name(StringMatcher)"]
        InvokedMethod --> InvokedMethodClass["declaredClass(ClassMatcher)"]
    end
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:369-413](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:507-530](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:1095-1121]()

## Core Matcher Classes

### ClassMatcher

`ClassMatcher` is used to find classes based on various criteria including name patterns, inheritance relationships, annotations, and contained members.

**Key Properties:**
- `classNameMatcher: StringMatcher?` - Class name pattern matching
- `modifiersMatcher: AccessFlagsMatcher?` - Access flags (public, private, static, etc.)
- `superClassMatcher: ClassMatcher?` - Parent class criteria
- `interfacesMatcher: InterfacesMatcher?` - Implemented interfaces
- `annotationsMatcher: AnnotationsMatcher?` - Class annotations
- `fieldsMatcher: FieldsMatcher?` - Required fields
- `methodsMatcher: MethodsMatcher?` - Required methods
- `usingStringsMatcher: MutableList<StringMatcher>?` - String literals used in class

**Example Usage:**
```kotlin
ClassMatcher()
    .className("MainActivity", StringMatchType.Contains)
    .superClass("androidx.appcompat.app.AppCompatActivity")
    .addAnnotation(AnnotationMatcher().type("Router"))
    .usingStrings("onCreate", "findViewById")
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-58](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:109-116](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:247-254]()

### MethodMatcher

`MethodMatcher` provides the most comprehensive search capabilities for finding methods based on signatures, bytecode patterns, string usage, and method invocations.

**Key Properties:**
- `nameMatcher: StringMatcher?` - Method name pattern
- `modifiersMatcher: AccessFlagsMatcher?` - Method modifiers
- `classMatcher: ClassMatcher?` - Declaring class criteria
- `returnTypeMatcher: ClassMatcher?` - Return type criteria
- `paramsMatcher: ParametersMatcher?` - Parameter list criteria
- `annotationsMatcher: AnnotationsMatcher?` - Method annotations
- `opCodesMatcher: OpCodesMatcher?` - Bytecode instruction patterns
- `usingStringsMatcher: MutableList<StringMatcher>?` - String literals used
- `usingFieldsMatcher: MutableList<UsingFieldMatcher>?` - Field accesses
- `usingNumbersMatcher: MutableList<NumberEncodeValueMatcher>?` - Number literals
- `invokeMethodsMatcher: MethodsMatcher?` - Methods called by this method
- `callerMethodsMatcher: MethodsMatcher?` - Methods that call this method

**Prototype Shorty Matching:**
The `protoShorty` feature provides compact method signature matching using single characters:
- 'V': void, 'Z': boolean, 'B': byte, 'S': short, 'C': char
- 'I': int, 'J': long, 'F': float, 'D': double, 'L': Object/Object[]

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-74](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:415-447](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:793-816]()

### FieldMatcher

`FieldMatcher` is used to find fields based on name, type, modifiers, and usage patterns.

**Key Properties:**
- `nameMatcher: StringMatcher?` - Field name pattern
- `modifiersMatcher: AccessFlagsMatcher?` - Field modifiers
- `classMatcher: ClassMatcher?` - Declaring class criteria
- `typeMatcher: ClassMatcher?` - Field type criteria
- `annotationsMatcher: AnnotationsMatcher?` - Field annotations
- `getMethodsMatcher: MethodsMatcher?` - Methods that read the field
- `putMethodsMatcher: MethodsMatcher?` - Methods that write the field

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-54](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:415-427](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:459-471]()

### ParameterMatcher

`ParameterMatcher` is used within `ParametersMatcher` to specify criteria for individual method parameters.

**Key Properties:**
- `typeMatcher: ClassMatcher?` - Parameter type criteria
- `annotationsMatcher: AnnotationsMatcher?` - Parameter annotations

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:32-37](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt:62-100]()

## String Matching Patterns

All text-based criteria in DexKit use `StringMatcher` objects that support multiple matching strategies:

| Match Type | Description | Example |
|------------|-------------|---------|
| `StringMatchType.Equals` | Exact string match | `"onCreate"` matches only `"onCreate"` |
| `StringMatchType.Contains` | Substring match | `"Create"` matches `"onCreate"`, `"createView"` |
| `StringMatchType.StartsWith` | Prefix match | `"on"` matches `"onCreate"`, `"onResume"` |
| `StringMatchType.EndsWith` | Suffix match | `"View"` matches `"createView"`, `"findViewById"` |
| `StringMatchType.Regex` | Regular expression | `"on.*"` matches any string starting with "on" |

**Case Sensitivity:**
All string matchers support case-insensitive matching via the `ignoreCase` parameter.

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/enums/StringMatchType.kt](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/StringMatcher.kt]()

## Descriptor Format Reference

DexKit uses standard DEX descriptor formats for precise type and member identification. The `DexSignUtil` class provides conversion utilities between Java reflection types and DEX descriptors.

### Type Descriptors

| Java Type | Descriptor | Example |
|-----------|------------|---------|
| `boolean` | `Z` | Method returning boolean |
| `int` | `I` | Integer field or parameter |
| `String` | `Ljava/lang/String;` | String field or parameter |
| `int[]` | `[I` | Integer array |
| `String[][]` | `[[Ljava/lang/String;` | 2D String array |

### Method Descriptors

Method descriptors combine class, method name, and signature:
```
Ljava/lang/String;->length()I
Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V
```

### Field Descriptors

Field descriptors specify class, field name, and type:
```
Ljava/lang/String;->CASE_INSENSITIVE_ORDER:Ljava/util/Comparator;
Landroid/widget/TextView;->mText:Ljava/lang/CharSequence;
```

**Utility Methods:**
- `DexSignUtil.getDescriptor(Method)` - Convert reflection Method to descriptor
- `DexSignUtil.getDescriptor(Field)` - Convert reflection Field to descriptor
- `DexSignUtil.getTypeName(String)` - Convert descriptor to readable type name

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:75-87](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:280-298](), [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:350-369]()

## Collection Matchers

Collection matchers manage lists of related matchers and provide count-based criteria.

### Common Collection Types

| Collection Class | Purpose | Count Methods |
|------------------|---------|---------------|
| `MethodsMatcher` | Multiple method criteria | `count(int)`, `count(IntRange)` |
| `FieldsMatcher` | Multiple field criteria | `count(int)`, `count(IntRange)` |
| `ParametersMatcher` | Method parameter list | `count(int)`, `count(IntRange)` |
| `AnnotationsMatcher` | Multiple annotations | `count(int)`, `count(IntRange)` |
| `InterfacesMatcher` | Implemented interfaces | `count(int)`, `count(IntRange)` |

### Specialized Collection Types

- `StringMatcherList` - String pattern collections with convenient add methods
- `UsingFieldMatcherList` - Field usage patterns in methods
- `NumberEncodeValueMatcherList` - Numeric literal matching
- `StringMatchersGroupList` - Grouped string patterns for batch operations

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:35-60](), [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:148-253]()

## DSL Syntax and Builder Patterns

DexKit provides both traditional builder methods and Kotlin DSL syntax for constructing queries.

### Traditional Builder Syntax
```kotlin
ClassMatcher()
    .className("MainActivity")
    .superClass(ClassMatcher().className("AppCompatActivity"))
    .addMethod(MethodMatcher().name("onCreate"))
```

### Kotlin DSL Syntax
```kotlin
ClassMatcher().apply {
    className("MainActivity")
    superClass {
        className("AppCompatActivity")
    }
    addMethod {
        name("onCreate")
        paramCount(1)
    }
}
```

### Property Assignment Syntax
```kotlin
MethodMatcher().apply {
    name = "onCreate"
    modifiers = Modifier.PROTECTED
    paramCount = 1
    usingStrings = listOf("setContentView", "findViewById")
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:883-964](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:110-117](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:274-281]()

---

# Page: Class Queries

# Class Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



This document provides a comprehensive reference for class-related query operations in DexKit, specifically focusing on the `ClassMatcher` system and how to construct queries to find classes based on various criteria. For method-specific queries, see [Method Queries](#6.2). For field-specific queries, see [Field Queries](#6.3).

## ClassMatcher Architecture

The `ClassMatcher` serves as the primary interface for defining class search criteria in DexKit. It supports recursive composition, allowing complex nested queries that can match classes based on their structure, relationships, and content.

```mermaid
graph TD
    ClassMatcher["ClassMatcher<br/>(Primary Query Interface)"]
    
    subgraph "Basic Identification"
        SourceMatcher["sourceMatcher<br/>StringMatcher"]
        ClassNameMatcher["classNameMatcher<br/>StringMatcher"] 
        ModifiersMatcher["modifiersMatcher<br/>AccessFlagsMatcher"]
    end
    
    subgraph "Inheritance Relationships"
        SuperClassMatcher["superClassMatcher<br/>ClassMatcher"]
        InterfacesMatcher["interfacesMatcher<br/>InterfacesMatcher"]
    end
    
    subgraph "Member Analysis"
        FieldsMatcher["fieldsMatcher<br/>FieldsMatcher"]
        MethodsMatcher["methodsMatcher<br/>MethodsMatcher"]
        AnnotationsMatcher["annotationsMatcher<br/>AnnotationsMatcher"]
    end
    
    subgraph "Content Analysis"
        UsingStringsMatcher["usingStringsMatcher<br/>List<StringMatcher>"]
    end
    
    ClassMatcher --> SourceMatcher
    ClassMatcher --> ClassNameMatcher
    ClassMatcher --> ModifiersMatcher
    ClassMatcher --> SuperClassMatcher
    ClassMatcher --> InterfacesMatcher
    ClassMatcher --> FieldsMatcher
    ClassMatcher --> MethodsMatcher
    ClassMatcher --> AnnotationsMatcher
    ClassMatcher --> UsingStringsMatcher
    
    SuperClassMatcher --> ClassMatcher
    InterfacesMatcher --> ClassMatcher
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:39-58]()

## Query Construction Flow

The following diagram illustrates how natural language requirements are translated into concrete `ClassMatcher` configurations:

```mermaid
graph LR
    subgraph "Natural Language Requirements"
        Req1["Find classes extending<br/>AppCompatActivity"]
        Req2["Classes with specific<br/>annotation patterns"]
        Req3["Classes using certain<br/>string constants"]
        Req4["Classes with field<br/>signatures"]
    end
    
    subgraph "ClassMatcher Configuration"
        SuperClass["superClass()<br/>ClassMatcher"]
        Annotations["annotations()<br/>AnnotationsMatcher"] 
        UsingStrings["usingStrings()<br/>StringMatcher"]
        Fields["fields()<br/>FieldsMatcher"]
    end
    
    subgraph "Code Entities"
        SuperClassMethod["superClass(\"androidx.appcompat.app.AppCompatActivity\")"]
        AnnotationMethod["addAnnotation(AnnotationMatcher().type(\"Router\"))"]
        StringMethod["usingStrings(\"TAG\", \"DEBUG\")"]
        FieldMethod["addField(FieldMatcher().name(\"mText\"))"]
    end
    
    Req1 --> SuperClass
    Req2 --> Annotations
    Req3 --> UsingStrings
    Req4 --> Fields
    
    SuperClass --> SuperClassMethod
    Annotations --> AnnotationMethod
    UsingStrings --> StringMethod
    Fields --> FieldMethod
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:289-323](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:436-523]()

## Core Matching Criteria

### Class Identification

| Property | Type | Description | Example Usage |
|----------|------|-------------|---------------|
| `descriptor` | String | Unique class identifier | `ClassMatcher("Lorg/example/MainActivity;")` |
| `source` | StringMatcher | Source file name from smali | `source("MainActivity.java")` |
| `className` | StringMatcher | Fully qualified class name | `className("org.example.MainActivity")` |
| `modifiers` | AccessFlagsMatcher | Class access flags | `modifiers(Modifier.PUBLIC)` |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:69-83](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:174-187]()

### Inheritance Relationships

| Method | Purpose | Recursive Capability |
|--------|---------|---------------------|
| `superClass(ClassMatcher)` | Match parent class | Yes - allows nested ClassMatcher |
| `addInterface(ClassMatcher)` | Match implemented interfaces | Yes - each interface can have ClassMatcher |
| `interfaceCount(Int)` | Constrain interface count | No - simple count validation |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:289-323](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:324-434]()

### Member-Based Matching

The `ClassMatcher` supports sophisticated member-based queries through dedicated matcher objects:

| Matcher Type | Collection Support | Count Constraints |
|--------------|-------------------|-------------------|
| `FieldsMatcher` | `Collection<FieldMatcher>` | `IntRange` count validation |
| `MethodsMatcher` | `Collection<MethodMatcher>` | `IntRange` count validation | 
| `AnnotationsMatcher` | `Collection<AnnotationMatcher>` | `IntRange` count validation |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:525-756]()

## String Usage Analysis

Classes can be matched based on string constants they reference. This is particularly useful for finding obfuscated classes that use specific string literals:

```mermaid
graph TD
    UsingStrings["usingStrings()"]
    
    subgraph "String Matcher Types"
        ContainsMatch["StringMatchType.Contains<br/>(Default)"]
        EqualsMatch["StringMatchType.Equals"]
        RegexMatch["StringMatchType.Regex"]
    end
    
    subgraph "String Matcher Methods"
        AddString["addUsingString()"]
        AddEqString["addEqString()"]
        UsingEqStrings["usingEqStrings()"]
    end
    
    UsingStrings --> ContainsMatch
    UsingStrings --> EqualsMatch  
    UsingStrings --> RegexMatch
    
    UsingStrings --> AddString
    UsingStrings --> AddEqString
    UsingStrings --> UsingEqStrings
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:758-880]()

## DSL Support and Fluent API

The `ClassMatcher` provides both traditional method chaining and Kotlin DSL support for improved readability:

| DSL Method | Equivalent Builder | Purpose |
|------------|-------------------|---------|
| `superClass { }` | `superClass(ClassMatcher())` | Inline superclass configuration |
| `interfaces { }` | `interfaces(InterfacesMatcher())` | Inline interface configuration |
| `addInterface { }` | `addInterface(ClassMatcher())` | Add single interface with DSL |
| `annotations { }` | `annotations(AnnotationsMatcher())` | Inline annotation configuration |
| `fields { }` | `fields(FieldsMatcher())` | Inline field configuration |
| `methods { }` | `methods(MethodsMatcher())` | Inline method configuration |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:883-964]()

## Type Descriptor Integration

DexKit integrates with Java reflection through the `DexSignUtil` utility, enabling seamless conversion between Java types and Dalvik descriptors:

| Conversion Type | Method | Input Example | Output Example |
|----------------|--------|---------------|----------------|
| Class to Descriptor | `getClassDescriptor()` | `String.class` | `"Ljava/lang/String;"` |
| Type Name to Sign | `getTypeSign()` | `"java.lang.String"` | `"Ljava/lang/String;"` |
| Type Sign to Name | `getTypeName()` | `"Ljava/lang/String;"` | `"java.lang.String"` |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt:250-278]()

## Query Structure Integration

The `ClassMatcher` integrates into the broader DexKit query system through the `FindClass` operation:

| FindClass Property | Type | Purpose |
|-------------------|------|---------|
| `searchPackages` | `Collection<String>` | Limit search scope to specific packages |
| `excludePackages` | `Collection<String>` | Exclude specific packages from search |
| `searchIn` | `Collection<ClassData>` | Search within specific class set |
| `findFirst` | `Boolean` | Return immediately on first match |
| `matcher` | `ClassMatcher` | Primary matching criteria |

**Sources:** Based on documentation structure from [doc-source/src/zh-cn/guide/structural-zoom-table.md:7-17]()

---

# Page: Method Queries

# Method Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



This document provides a comprehensive reference for method query operations in DexKit, which allow you to search for and identify methods in Android applications based on various criteria. Method queries are built using the `MethodMatcher` class and executed through `FindMethod` operations.

## Overview

Method queries in DexKit use the `MethodMatcher` class to define search criteria for finding methods in DEX files. This is particularly useful when working with obfuscated Android applications where method names and signatures may change across different versions.

**Method Query Architecture**
```mermaid
graph TD
    subgraph "Method Query System"
        FindMethod["FindMethod"]
        MethodMatcher["MethodMatcher"]
        
        subgraph "Matcher Properties"
            nameMatcher["nameMatcher: StringMatcher?"]
            modifiersMatcher["modifiersMatcher: AccessFlagsMatcher?"]
            classMatcher["classMatcher: ClassMatcher?"]
            returnTypeMatcher["returnTypeMatcher: ClassMatcher?"]
            paramsMatcher["paramsMatcher: ParametersMatcher?"]
            annotationsMatcher["annotationsMatcher: AnnotationsMatcher?"]
            opCodesMatcher["opCodesMatcher: OpCodesMatcher?"]
            usingStringsMatcher["usingStringsMatcher: MutableList<StringMatcher>?"]
            usingFieldsMatcher["usingFieldsMatcher: MutableList<UsingFieldMatcher>?"]
            usingNumbersMatcher["usingNumbersMatcher: MutableList<NumberEncodeValueMatcher>?"]
            invokeMethodsMatcher["invokeMethodsMatcher: MethodsMatcher?"]
            callerMethodsMatcher["callerMethodsMatcher: MethodsMatcher?"]
        end
        
        FindMethod --> MethodMatcher
        MethodMatcher --> nameMatcher
        MethodMatcher --> modifiersMatcher
        MethodMatcher --> classMatcher
        MethodMatcher --> returnTypeMatcher
        MethodMatcher --> paramsMatcher
        MethodMatcher --> annotationsMatcher
        MethodMatcher --> opCodesMatcher
        MethodMatcher --> usingStringsMatcher
        MethodMatcher --> usingFieldsMatcher
        MethodMatcher --> usingNumbersMatcher
        MethodMatcher --> invokeMethodsMatcher
        MethodMatcher --> callerMethodsMatcher
    end
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-73]()

## Method Query Execution Flow

Method queries in DexKit follow a specific execution pattern through the API layers:

**Method Query Execution Sequence**
```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Bridge as "DexKitBridge"
    participant FindMethod as "FindMethod"
    participant MethodMatcher as "MethodMatcher"
    participant FlatBuffers as "FlatBuffers Serialization"
    participant Native as "Native DexKit Engine"
    participant Results as "MethodDataList"
    
    App->>Bridge: "bridge.findMethod { ... }"
    App->>FindMethod: "FindMethod()"
    App->>MethodMatcher: "MethodMatcher().name(...).paramTypes(...)"
    App->>FindMethod: "matcher(methodMatcher)"
    App->>Bridge: "findMethod(findMethod)"
    Bridge->>FlatBuffers: "serialize query"
    Bridge->>Native: "nativeFindMethod(buffer)"
    Native-->>Bridge: "serialized results"
    Bridge->>FlatBuffers: "deserialize results"
    Bridge-->>App: "MethodDataList"
    App->>Results: "process MethodData objects"
```

**Core Method Query Components**
```mermaid
graph LR
    subgraph "API Layer"
        DexKitBridge["DexKitBridge"]
        FindMethod["FindMethod"]
        MethodMatcher["MethodMatcher"]
    end
    
    subgraph "Query Processing"
        BaseQuery["BaseQuery.innerBuild()"]
        FlatBufferBuilder["FlatBufferBuilder"]
        InnerMethodMatcher["InnerMethodMatcher.createMethodMatcher()"]
    end
    
    subgraph "Results"
        MethodDataList["MethodDataList"]
        MethodData["MethodData"]
    end
    
    DexKitBridge --> FindMethod
    FindMethod --> MethodMatcher
    MethodMatcher --> BaseQuery
    BaseQuery --> FlatBufferBuilder
    BaseQuery --> InnerMethodMatcher
    DexKitBridge --> MethodDataList
    MethodDataList --> MethodData
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47](), [dexkit/src/main/java/org/luckypray/dexkit/query/base/BaseQuery.kt]()

## MethodMatcher Properties

The `MethodMatcher` class provides a comprehensive set of properties for defining method search criteria:

| Property | Type | Description | Configuration Methods |
|----------|------|-------------|----------------------|
| `nameMatcher` | `StringMatcher?` | Method name matching | `name()`, `name(String)`, `name(StringMatcher)` |
| `modifiersMatcher` | `AccessFlagsMatcher?` | Method access modifiers | `modifiers(Int)`, `modifiers(AccessFlagsMatcher)` |
| `classMatcher` | `ClassMatcher?` | Declaring class | `declaredClass(String)`, `declaredClass(ClassMatcher)` |
| `protoShortyMatcher` | `String?` | Method prototype shorthand | `protoShorty(String)` |
| `returnTypeMatcher` | `ClassMatcher?` | Return type | `returnType(String)`, `returnType(ClassMatcher)` |
| `paramsMatcher` | `ParametersMatcher?` | Parameter types and count | `paramTypes()`, `paramCount()`, `params()` |
| `annotationsMatcher` | `AnnotationsMatcher?` | Method annotations | `annotations()`, `addAnnotation()` |
| `opCodesMatcher` | `OpCodesMatcher?` | Bytecode instructions | `opCodes()`, `opNames()` |
| `usingStringsMatcher` | `MutableList<StringMatcher>?` | String literals used | `usingStrings()`, `addUsingString()` |
| `usingFieldsMatcher` | `MutableList<UsingFieldMatcher>?` | Fields accessed | `addUsingField()` |
| `usingNumbersMatcher` | `MutableList<NumberEncodeValueMatcher>?` | Numeric constants used | `usingNumbers()`, `addUsingNumber()` |
| `invokeMethodsMatcher` | `MethodsMatcher?` | Methods called | `invokeMethods()`, `addInvoke()` |
| `callerMethodsMatcher` | `MethodsMatcher?` | Methods that call this | `callerMethods()`, `addCaller()` |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:48-73]()

## MethodMatcher Construction

The `MethodMatcher` class provides multiple construction approaches for different use cases:

### Constructor Options

```kotlin
// Default constructor - empty matcher
val matcher1 = MethodMatcher()

// From reflection Method object
val matcher2 = MethodMatcher(method: Method)

// From reflection Constructor object  
val matcher3 = MethodMatcher(constructor: Constructor<*>)

// From method descriptor string
val matcher4 = MethodMatcher("Ljava/lang/String;->length()I")
```

### Method Descriptor Configuration

The `descriptor()` method parses a complete method descriptor to configure multiple properties:

```kotlin
// Sets name, declaredClass, returnType, and paramTypes from descriptor
methodMatcher.descriptor("Ljava/lang/String;->length()I")
```

**Descriptor Parsing Flow**
```mermaid
graph LR
    subgraph "Descriptor Parsing"
        descriptor["descriptor(String)"]
        DexMethod["DexMethod(descriptor)"]
        
        subgraph "Extracted Properties"
            name["name()"]
            declaredClass["declaredClass()"]
            returnType["returnType()"]
            paramTypes["paramTypes()"]
        end
    end
    
    descriptor --> DexMethod
    DexMethod --> name
    DexMethod --> declaredClass
    DexMethod --> returnType
    DexMethod --> paramTypes
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:75-87](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:293-299]()

## Method Name Matching

Method names can be matched using `StringMatcher` with various matching strategies:

### Basic Name Matching

```kotlin
// Exact name match (default)
methodMatcher.name("onClick")

// Name matching with options
methodMatcher.name("onClick", StringMatchType.Equals, ignoreCase = false)

// Using StringMatcher directly
methodMatcher.name(StringMatcher("onClick", StringMatchType.Contains, true))
```

### StringMatchType Options

| Match Type | Behavior | Use Case |
|------------|----------|----------|
| `Equals` | Exact string match | Known method names |
| `Contains` | Substring match | Partial method names |
| `StartsWith` | Prefix match | Method naming patterns |
| `EndsWith` | Suffix match | Method naming conventions |
| `Regex` | Regular expression | Complex patterns |

### Property-Based Name Configuration

```kotlin
// Property syntax (Kotlin)
methodMatcher.name = "onClick"  // Sets name with default StringMatchType.Equals
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:110-117](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:327-334]()

## Method Modifiers Matching

Method access modifiers are matched using `java.lang.reflect.Modifier` constants:

### Basic Modifier Matching

```kotlin
// Default: MatchType.Contains - method must have at least these modifiers
methodMatcher.modifiers(Modifier.PUBLIC or Modifier.STATIC)

// Exact match - method must have exactly these modifiers
methodMatcher.modifiers(Modifier.PUBLIC or Modifier.STATIC, MatchType.Equals)

// Using AccessFlagsMatcher directly
methodMatcher.modifiers(AccessFlagsMatcher(Modifier.PUBLIC, MatchType.Contains))
```

### Property-Based Modifier Configuration

```kotlin
// Property syntax - uses MatchType.Contains by default
methodMatcher.modifiers = Modifier.PUBLIC or Modifier.STATIC
```

### Common Modifier Combinations

| Modifier Pattern | Usage | Example |
|-----------------|--------|---------|
| `Modifier.PUBLIC` | Public methods | Event handlers, API methods |
| `Modifier.PRIVATE` | Private methods | Internal implementation |
| `Modifier.STATIC` | Static methods | Utility functions |
| `Modifier.FINAL` | Final methods | Non-overridable methods |
| `Modifier.SYNCHRONIZED` | Synchronized methods | Thread-safe methods |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:129-136](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:360-366]()

## Return Type Matching

Method return types are matched using `ClassMatcher` for flexible type specification:

### Return Type Configuration Methods

```kotlin
// String-based return type (converted to ClassMatcher internally)
methodMatcher.returnType("void")
methodMatcher.returnType("java.lang.String", StringMatchType.Equals, false)

// Class-based return type  
methodMatcher.returnType(Void.TYPE)
methodMatcher.returnType(String::class.java)

// Direct ClassMatcher usage
methodMatcher.returnType(ClassMatcher().className("void"))
```

### Property-Based Return Type Configuration

```kotlin
// Property syntax
methodMatcher.returnType = "int"  // Sets return type with default matching
```

### Common Return Type Patterns

| Return Type | Description | Usage |
|-------------|-------------|--------|
| `"void"` | No return value | Event handlers, setters |
| `"boolean"` | Boolean result | Validation methods |
| `"int"`, `"long"` | Numeric results | Calculations, counts |
| `"java.lang.String"` | String results | Getters, formatters |
| `"android.view.View"` | UI components | View creation methods |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:181-188](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:489-496]()

## Parameter Type Matching

Method parameters are matched using `ParametersMatcher` which supports type specification and count constraints:

### Parameter Type Configuration

```kotlin
// Exact parameter types (vararg)
methodMatcher.paramTypes("android.view.View", "int")

// Collection-based parameter types
methodMatcher.paramTypes(listOf("android.view.View", null, "java.lang.String"))

// Class-based parameter types
methodMatcher.paramTypes(View::class.java, Int::class.java)

// Empty parameters (no arguments)
methodMatcher.paramTypes()
```

### Parameter Count Matching

```kotlin
// Exact parameter count
methodMatcher.paramCount(2)

// Parameter count range  
methodMatcher.paramCount(1, 3)
methodMatcher.paramCount(IntRange(1, 3))
methodMatcher.paramCount(1..3)  // Kotlin range
```

### Advanced Parameter Matching

```kotlin
// Using ParametersMatcher directly
methodMatcher.params(ParametersMatcher().apply {
    count(2)
    add(ParameterMatcher().type("android.view.View"))
    add(null)  // Wildcard parameter
})

// Adding individual parameter types
methodMatcher.addParamType("java.lang.String")
methodMatcher.addParamType(String::class.java)
methodMatcher.addParamType(ClassMatcher().className("android.content.Context"))
```

### Parameter Wildcard Matching

| Pattern | Behavior | Use Case |
|---------|----------|----------|
| `null` parameter | Matches any type | Flexible parameter matching |
| Specific type | Exact type match | Known parameter types |
| `paramCount()` only | Any parameters with count | Count-based filtering |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:198-205](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:523-635]()

## Method Annotation Matching

Method annotations are matched using `AnnotationsMatcher` for comprehensive annotation-based filtering:

### Basic Annotation Matching

```kotlin
// Add specific annotation by type name
methodMatcher.addAnnotation(AnnotationMatcher().type("org.luckypray.dexkit.demo.annotations.Router"))

// Multiple annotation matchers
methodMatcher.annotations(AnnotationsMatcher().apply {
    add(AnnotationMatcher().type("javax.annotation.Nullable"))
    add(AnnotationMatcher().type("android.annotation.TargetApi"))
    matchType = MatchType.Contains
})
```

### Annotation Count Constraints

```kotlin
// Exact annotation count
methodMatcher.annotationCount(1)

// Annotation count range
methodMatcher.annotationCount(1, 3)
methodMatcher.annotationCount(IntRange(0, 2))
methodMatcher.annotationCount(1..3)  // Kotlin range
```

### DSL-Based Annotation Configuration

```kotlin
// Using DSL syntax for complex annotation matching
methodMatcher.annotations {
    add {
        type("org.junit.Test")
    }
    add {
        type("android.annotation.SuppressLint")
        elements {
            add {
                name = "value"
                value = AnnotationEncodeValueMatcher().stringValue("NewApi")
            }
        }
    }
    matchType = MatchType.Contains
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:705-781]()

## Bytecode OpCode Matching

Methods can be matched based on their bytecode instruction patterns using `OpCodesMatcher`:

### OpCode Sequence Matching

```kotlin
// Match specific opcode sequences
methodMatcher.opCodes(listOf(0x12, 0x13, 0x14), OpCodeMatchType.Contains)

// Match opcodes at method start
methodMatcher.opCodes(listOf(0x12, 0x13), OpCodeMatchType.StartsWith)

// Match opcodes at method end  
methodMatcher.opCodes(listOf(0x0e), OpCodeMatchType.EndsWith)
```

### Smali Instruction Name Matching

```kotlin
// Match by smali instruction names
methodMatcher.opNames(listOf("const-string", "const-string/jumbo"), OpCodeMatchType.Contains)

// Match instruction patterns
methodMatcher.opNames(listOf("invoke-virtual", "move-result"), OpCodeMatchType.StartsWith)
```

### Advanced OpCode Matching

```kotlin
// Using OpCodesMatcher with size constraints
methodMatcher.opCodes(OpCodesMatcher().apply {
    opCodes(listOf(0x12, 0x13, 0x14))
    matchType = OpCodeMatchType.Contains
    size = IntRange(10, 50)  // Method must have 10-50 total instructions
})

// Property-based opcode configuration
methodMatcher.opCodes = listOf(0x12, 0x13, 0x14)  // Uses default OpCodeMatchType.Contains
methodMatcher.opNames = listOf("const-string", "return-void")
```

### OpCodeMatchType Options

| Match Type | Behavior | Use Case |
|------------|----------|----------|
| `Contains` | Sequence appears anywhere | General pattern matching |
| `StartsWith` | Sequence at method beginning | Method initialization patterns |
| `EndsWith` | Sequence at method end | Method cleanup patterns |
| `Equals` | Exact instruction sequence | Precise method identification |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:227-249](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:809-837]()

## String Literal Matching

Methods can be matched based on string literals they contain using various string matching strategies:

### Basic String Matching

```kotlin
// Match methods containing these strings (default: Contains matching)
methodMatcher.usingStrings("Hello", "World")

// Collection-based string matching
methodMatcher.usingStrings(listOf("TAG", "Activity"), StringMatchType.Contains, false)

// Exact string matching
methodMatcher.usingEqStrings("Hello", "World")
methodMatcher.usingEqStrings(listOf("ERROR", "DEBUG"))
```

### Individual String Matcher Configuration

```kotlin
// Add individual string matchers with specific options
methodMatcher.addUsingString("Hello", StringMatchType.StartsWith, ignoreCase = true)
methodMatcher.addUsingString("Error", StringMatchType.Contains, ignoreCase = false)

// Add exact string matcher
methodMatcher.addEqString("CONSTANT_VALUE")

// Using StringMatcher directly
methodMatcher.addUsingString(StringMatcher("Pattern.*", StringMatchType.Regex, false))
```

### Advanced String Matching

```kotlin
// Using StringMatcherList for complex configurations
methodMatcher.usingStrings(StringMatcherList().apply {
    add("onCreate", StringMatchType.Equals, false)
    add("Activity", StringMatchType.Contains, true)
    add(".*Bundle.*", StringMatchType.Regex, false)
})
```

### Property-Based String Configuration

```kotlin
// Property syntax - uses default StringMatchType.Contains
methodMatcher.usingStrings = listOf("TAG", "Debug", "Error")
```

### Common String Matching Patterns

| Pattern | Use Case | Example |
|---------|----------|---------|
| Log tags | Debug/logging methods | `"TAG"`, `"DEBUG"` |
| Error messages | Error handling | `"Error"`, `"Exception"` |
| UI strings | User interface methods | `"onClick"`, `"Button"` |
| Constants | Configuration values | `"API_KEY"`, `"BASE_URL"` |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:274-281](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:865-962]()

## Field Access Matching

Methods can be matched based on the fields they access (read or write) using `UsingFieldMatcher`:

### Basic Field Access Matching

```kotlin
// Match methods accessing specific field by descriptor
methodMatcher.addUsingField("Landroid/widget/TextView;->mText:Ljava/lang/CharSequence;")

// Match with specific usage type
methodMatcher.addUsingField("Landroid/widget/TextView;->mText:Ljava/lang/CharSequence;", UsingType.Get)
methodMatcher.addUsingField("Lcom/example/Model;->isEnabled:Z", UsingType.Put)
```

### Field Matcher-Based Access Matching

```kotlin
// Using FieldMatcher for flexible field specification
methodMatcher.addUsingField(FieldMatcher().name("mText"), UsingType.Any)
methodMatcher.addUsingField(FieldMatcher().type("java.lang.String"), UsingType.Get)

// Complex field matching
methodMatcher.addUsingField(FieldMatcher().apply {
    declaredClass("android.widget.TextView")
    type("java.lang.CharSequence")
    modifiers(Modifier.PRIVATE)
}, UsingType.Put)
```

### Collection-Based Field Matching

```kotlin
// Multiple field access patterns
methodMatcher.usingFields(listOf(
    UsingFieldMatcher().apply {
        field(FieldMatcher().name("mContext"))
        usingType(UsingType.Get)
    },
    UsingFieldMatcher().apply {
        field(FieldMatcher().type("android.os.Handler"))
        usingType(UsingType.Any)
    }
))
```

### UsingType Options

| UsingType | Behavior | Use Case |
|-----------|----------|----------|
| `Get` | Field read operations | Getter methods, field access |
| `Put` | Field write operations | Setter methods, field assignment |
| `Any` | Any field access | General field usage |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:974-1032]()

## Numeric Constant Matching

Methods can be matched based on numeric constants they contain using `NumberEncodeValueMatcher`:

### Basic Numeric Matching

```kotlin
// Match methods using these numeric values (auto-detects types)
methodMatcher.usingNumbers(0.01, -1, 0.987, 0, 114514)

// Collection-based numeric matching
methodMatcher.usingNumbers(listOf(42, 3.14159, -1L))

// Add individual numeric values
methodMatcher.addUsingNumber(114514)
methodMatcher.addUsingNumber(3.14159)
```

### Type-Specific Numeric Matching

```kotlin
// Using NumberEncodeValueMatcherList for precise type control
methodMatcher.usingNumbers(NumberEncodeValueMatcherList().apply {
    addInt(0)
    addInt(100)
    addFloat(0.01f)
    addDouble(0.987)
    addLong(-1L)
    addByte(0xFF.toByte())
})

// Direct NumberEncodeValueMatcher usage
methodMatcher.usingNumbers(listOf(
    NumberEncodeValueMatcher.createInt(42),
    NumberEncodeValueMatcher.createFloat(3.14f),
    NumberEncodeValueMatcher.createDouble(2.718281828)
))
```

### Property-Based Numeric Configuration

```kotlin
// Property syntax - auto-detects number types
methodMatcher.usingNumbers = listOf(0, 1, 42, 100, 1000)
```

### Common Numeric Patterns

| Numeric Pattern | Use Case | Examples |
|-----------------|----------|----------|
| `0`, `1`, `-1` | Basic constants | Array indices, boolean flags |
| `100`, `1000` | Percentages, timeouts | Progress values, delays |
| `0.0`, `1.0` | Floating point | Mathematical calculations |
| Large integers | IDs, codes | Resource IDs, error codes |

**Floating Point Precision Note**: Numbers are considered equal when the value error is less than 1e-6 to handle floating point precision issues.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:259-265](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:1059-1092]()

## Method Invocation Matching

Methods can be matched based on their call relationships - what methods they invoke or what methods call them:

### Methods Invoked (Callees)

```kotlin
// Match methods that call specific methods
methodMatcher.invokeMethods(MethodsMatcher().add(MethodMatcher().name("setText")))

// Add individual invoke targets
methodMatcher.addInvoke(MethodMatcher().name("findViewById"))
methodMatcher.addInvoke("Landroid/widget/TextView;->setText(Ljava/lang/CharSequence;)V")

// Complex invoke patterns
methodMatcher.invokeMethods(MethodsMatcher().apply {
    add(MethodMatcher().apply {
        declaredClass("android.util.Log")
        name("d", StringMatchType.Equals)
    })
    add(MethodMatcher().apply {
        returnType("void")
        paramCount(1)
    })
    matchType = MatchType.Contains
})
```

### Methods That Call This (Callers)

```kotlin
// Match methods called by specific methods
methodMatcher.callerMethods(MethodsMatcher().add(MethodMatcher().name("onCreate")))

// Add individual caller constraints
methodMatcher.addCaller(MethodMatcher().apply {
    declaredClass("android.app.Activity")
    modifiers(Modifier.PROTECTED)
})

methodMatcher.addCaller("Landroid/app/Activity;->onCreate(Landroid/os/Bundle;)V")
```

### DSL-Based Invocation Matching

```kotlin
// Using DSL for complex call relationship patterns
methodMatcher.invokeMethods {
    add {
        name("setText")
        paramCount(1)
        declaredClass {
            className("android.widget.TextView")
        }
    }
    add {
        name("findViewById")
        returnType("android.view.View")
    }
    matchType = MatchType.Contains
    count(IntRange(1, 5))  // Must invoke 1-5 of these methods
}
```

**Method Invocation Relationship Diagram**
```mermaid
graph TB
    subgraph "Method Call Analysis"
        TargetMethod["Target Method<br/>(being searched)"]
        
        subgraph "Invoke Analysis"
            InvokeMethodsMatcher["invokeMethodsMatcher"]
            InvokedMethods["Methods called BY target"]
        end
        
        subgraph "Caller Analysis"  
            CallerMethodsMatcher["callerMethodsMatcher"]
            CallerMethods["Methods that CALL target"]
        end
    end
    
    CallerMethods -->|"calls"| TargetMethod
    TargetMethod -->|"calls"| InvokedMethods
    
    CallerMethodsMatcher -.->|"constrains"| CallerMethods
    InvokeMethodsMatcher -.->|"constrains"| InvokedMethods
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:1094-1162]()

## Working with Method Matcher Results

After running a search with `MethodMatcher`, you'll receive a `MethodDataList` containing `MethodData` objects for each matching method:

```mermaid
classDiagram
    class MethodData {
        +int id
        +int dexId
        +int classId
        +int modifiers
        +String descriptor
        +int returnTypeId
        +List~int~ paramTypeIds
        +String methodSign
        +String className
        +String declaredClassName
        +String methodName
        +String name
        +List~String~ paramTypeNames
        +int paramCount
        +String returnTypeName
        +boolean isConstructor
        +boolean isStaticInitializer
        +boolean isMethod
        +ClassData declaredClass
        +ClassData returnType
        +ClassDataList paramTypes
        +List~String~ paramNames
        +List~AnnotationData~ annotations
        +List~List~AnnotationData~~ paramAnnotations
        +List~int~ opCodes
        +List~String~ opNames
        +MethodDataList callers
        +MethodDataList invokes
        +List~String~ usingStrings
        +List~UsingFieldData~ usingFields
        +getClassInstance(ClassLoader)
        +getReturnTypeInstance(ClassLoader)
        +getConstructorInstance(ClassLoader)
        +getMethodInstance(ClassLoader)
        +toDexMethod()
    }
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-344]()

## Complete Method Query Example

Here's a comprehensive example demonstrating method query construction and result processing:

### Finding Methods with Complex Criteria

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    val methodData = bridge.findMethod {
        // Search scope configuration
        searchPackages("com.example.app")
        excludePackages("com.example.app.test")
        
        matcher {
            // Basic method properties
            modifiers = Modifier.PUBLIC
            paramTypes("android.view.View")
            returnType = "void"
            
            // String and numeric pattern matching
            usingNumbers(0.01, -1, 0.987, 0, 114514)
            usingStrings("PlayActivity", "onClick", "rollButton")
            
            // Method invocation constraints
            invokeMethods {
                add {
                    name("findViewById")
                    returnType("android.view.View")
                }
                add {
                    declaredClass("android.util.Log")
                    name("d")
                    paramCount(2)
                }
                matchType = MatchType.Contains
            }
            
            // Annotation requirements
            annotations {
                add {
                    type("android.annotation.SuppressLint")
                }
                count(IntRange(0, 2))
            }
        }
    }.singleOrNull() ?: error("Method not found or not unique")

    // Process results
    println("Found method: ${methodData.descriptor}")
    println("Declared in: ${methodData.declaredClassName}")
    println("Method signature: ${methodData.methodSign}")
    
    // Analyze method relationships
    println("\nMethods called by this method:")
    methodData.invokes.forEach { 
        println(" - ${it.descriptor}")
    }
    
    println("\nMethods that call this method:")
    methodData.callers.forEach {
        println(" - ${it.descriptor}")
    }
    
    println("\nStrings used in this method:")
    methodData.usingStrings.forEach {
        println(" - \"$it\"")
    }
    
    println("\nFields accessed by this method:")
    methodData.usingFields.forEach { fieldUsage ->
        println(" - ${fieldUsage.field.descriptor} (${fieldUsage.usingType})")
    }

    // Get reflection instances
    val method = methodData.getMethodInstance(classLoader)
    val declaringClass = methodData.getClassInstance(classLoader)
    
    println("\nReflection info:")
    println("Method: ${method.name}")
    println("Declaring class: ${declaringClass.name}")
}
```

### Batch Method Finding

```kotlin
// Find multiple methods with different patterns
val allClickHandlers = bridge.findMethod {
    searchPackages("com.example.app")
    
    matcher {
        name(".*click.*", StringMatchType.Regex, true)  // Case-insensitive click pattern
        modifiers = Modifier.PUBLIC
        paramTypes("android.view.View")
        returnType = "void"
    }
}

allClickHandlers.forEach { method ->
    println("Click handler: ${method.descriptor}")
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt]()

## Method Query Integration Architecture

Method queries integrate deeply with DexKit's multi-layered architecture, bridging high-level API calls to native performance:

**Method Query Processing Pipeline**
```mermaid
graph TB
    subgraph "Application Layer"
        UserCode["User Application Code"]
        DSL["Kotlin DSL Syntax"]
    end
    
    subgraph "API Layer"
        DexKitBridge["DexKitBridge"]
        FindMethod["FindMethod"]
        MethodMatcher["MethodMatcher"]
    end
    
    subgraph "Serialization Layer"
        BaseQuery["BaseQuery.innerBuild()"]
        FlatBufferBuilder["FlatBufferBuilder"]
        InnerMethodMatcher["InnerMethodMatcher.createMethodMatcher()"]
    end
    
    subgraph "Native Engine"
        NativeBridge["native-bridge.cpp"]
        DexKit["DexKit C++ Engine"]
        DexItem["DexItem Parsers"]
        ThreadPool["ThreadPool Processing"]
    end
    
    subgraph "Results Processing"
        MethodDataList["MethodDataList"]
        MethodData["MethodData Objects"]
        ReflectionWrappers["Method Instance Wrappers"]
    end
    
    UserCode --> DSL
    DSL --> DexKitBridge
    DexKitBridge --> FindMethod
    FindMethod --> MethodMatcher
    
    MethodMatcher --> BaseQuery
    BaseQuery --> FlatBufferBuilder
    BaseQuery --> InnerMethodMatcher
    
    DexKitBridge --> NativeBridge
    NativeBridge --> DexKit
    DexKit --> DexItem
    DexKit --> ThreadPool
    
    ThreadPool --> NativeBridge
    NativeBridge --> DexKitBridge
    DexKitBridge --> MethodDataList
    MethodDataList --> MethodData
    MethodData --> ReflectionWrappers
```

**MethodMatcher Component Dependencies**
```mermaid
graph LR
    subgraph "Core Matchers"
        MethodMatcher["MethodMatcher"]
        StringMatcher["StringMatcher"]
        ClassMatcher["ClassMatcher"]
        AccessFlagsMatcher["AccessFlagsMatcher"]
    end
    
    subgraph "Specialized Matchers"
        ParametersMatcher["ParametersMatcher"]
        AnnotationsMatcher["AnnotationsMatcher"]
        OpCodesMatcher["OpCodesMatcher"]
        UsingFieldMatcher["UsingFieldMatcher"]
        NumberEncodeValueMatcher["NumberEncodeValueMatcher"]
        MethodsMatcher["MethodsMatcher"]
    end
    
    subgraph "Collection Types"
        StringMatcherList["MutableList<StringMatcher>"]
        UsingFieldMatcherList["MutableList<UsingFieldMatcher>"]
        NumberMatcherList["MutableList<NumberEncodeValueMatcher>"]
    end
    
    MethodMatcher --> StringMatcher
    MethodMatcher --> ClassMatcher
    MethodMatcher --> AccessFlagsMatcher
    MethodMatcher --> ParametersMatcher
    MethodMatcher --> AnnotationsMatcher
    MethodMatcher --> OpCodesMatcher
    MethodMatcher --> UsingFieldMatcher
    MethodMatcher --> NumberEncodeValueMatcher
    MethodMatcher --> MethodsMatcher
    
    MethodMatcher --> StringMatcherList
    MethodMatcher --> UsingFieldMatcherList
    MethodMatcher --> NumberMatcherList
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:47-73](), [dexkit/src/main/java/org/luckypray/dexkit/query/base/BaseQuery.kt]()

## Best Practices for Method Queries

When designing method queries, follow these practices for robust and maintainable code:

### Query Design Principles

1. **Layer Multiple Criteria**: Combine several matching strategies to create unique method signatures:
```kotlin
methodMatcher {
    // Structural constraints (stable across obfuscation)
    paramTypes("android.view.View")
    returnType = "void"
    modifiers = Modifier.PUBLIC
    
    // Behavioral constraints (implementation details)
    usingStrings("onClick", "button")
    usingNumbers(42, 100)
    
    // Relationship constraints (call patterns)
    invokeMethods {
        add { name("findViewById") }
    }
}
```

2. **Prioritize Obfuscation-Resistant Criteria**: Focus on attributes that typically survive code obfuscation:
   - Parameter types and counts
   - Return types  
   - Access modifiers
   - String literals
   - Numeric constants
   - Method invocation patterns

3. **Handle Multiple Match Scenarios**:
```kotlin
val methods = bridge.findMethod { ... }
when (methods.size) {
    0 -> error("No methods found - query too restrictive")
    1 -> methods.single() // Perfect match
    else -> {
        // Multiple matches - refine query or handle ambiguity
        methods.firstOrNull { it.paramCount == 1 } 
            ?: error("Ambiguous method match")
    }
}
```

### Performance Optimization

1. **Use Package Filtering**: Narrow search scope to relevant packages:
```kotlin
bridge.findMethod {
    searchPackages("com.example.target")
    excludePackages("com.example.target.test", "androidx")
    // ... matcher configuration
}
```

2. **Leverage `findFirst` for Unique Matches**:
```kotlin
bridge.findMethod {
    findFirst = true  // Stop after finding first match
    matcher { /* unique criteria */ }
}
```

3. **Order Criteria by Selectivity**: Place most selective criteria first to reduce search space early.

### Error Handling and Validation

```kotlin
try {
    val method = bridge.findMethod {
        matcher {
            name("onClick")
            paramTypes("android.view.View")
        }
    }.singleOrNull() ?: throw MethodNotFoundException("onClick handler not found")
    
    // Validate method meets expected contract
    require(method.paramCount == 1) { "Expected exactly 1 parameter" }
    require(method.returnTypeName == "void") { "Expected void return type" }
    
    val reflectionMethod = method.getMethodInstance(classLoader)
    // Use reflection method...
    
} catch (e: Exception) {
    // Handle search failures gracefully
    fallbackToAlternativeMethod()
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](), [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt]()

## Kotlin DSL Support

DexKit provides comprehensive DSL support for method queries in Kotlin, enabling fluent and readable query construction:

### Basic DSL Usage

```kotlin
val methodData = bridge.findMethod {
    matcher {
        name("onClick")
        modifiers = Modifier.PUBLIC
        paramTypes("android.view.View")
        returnType = "void"
        
        usingStrings("PlayActivity", "Button")
        usingNumbers(0.01, -1, 114514)
    }
}
```

### Nested DSL Patterns

```kotlin
val complexMethodQuery = bridge.findMethod {
    searchPackages("com.example.app")
    excludePackages("com.example.app.test")
    findFirst = false
    
    matcher {
        modifiers = Modifier.PUBLIC
        
        // Nested ClassMatcher DSL
        declaredClass {
            className("MainActivity", StringMatchType.Contains)
            superClass {
                className("android.app.Activity")
            }
        }
        
        // Nested ParametersMatcher DSL
        params {
            count(2)
            add {
                type("android.view.View")
            }
            add {
                type("android.os.Bundle") 
                annotations {
                    add {
                        type("androidx.annotation.Nullable")
                    }
                }
            }
        }
        
        // Nested invocation analysis
        invokeMethods {
            add {
                name("findViewById")
                returnType("android.view.View")
            }
            add {
                declaredClass("android.util.Log")
                name("d")
            }
            matchType = MatchType.Contains
        }
    }
}
```

### Property vs Method Syntax

```kotlin
methodMatcher.apply {
    // Property syntax (concise)
    name = "onClick"
    modifiers = Modifier.PUBLIC
    returnType = "void"
    
    // Method syntax (more control)
    name("onClick", StringMatchType.Equals, false)
    modifiers(Modifier.PUBLIC, MatchType.Contains)
    returnType("void", StringMatchType.Equals, false)
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:1164-1335]()

## Troubleshooting Method Queries

Common method query issues and their resolution strategies:

### No Results Found

**Problem**: Query returns empty `MethodDataList`

**Solutions**:
```kotlin
// 1. Verify package scope includes target classes
bridge.findMethod {
    searchPackages("com.target.app")  // Ensure correct package
    // Don't exclude too broadly
    excludePackages("com.target.app.unused")
    
    matcher {
        // Start with minimal criteria
        name("targetMethod")
    }
}

// 2. Use incremental constraint addition
val baseResults = bridge.findMethod {
    matcher { name("onClick") }
}
println("Base results: ${baseResults.size}")

val refinedResults = bridge.findMethod {
    matcher { 
        name("onClick")
        paramTypes("android.view.View")  // Add constraint incrementally
    }
}
println("Refined results: ${refinedResults.size}")

// 3. Try alternative matching strategies
if (nameBasedSearch.isEmpty()) {
    // Fall back to behavioral matching
    val behaviorBasedSearch = bridge.findMethod {
        matcher {
            usingStrings("specific_string_in_method")
            paramCount(1)
        }
    }
}
```

### Too Many Results

**Problem**: Query returns excessive matches

**Solutions**:
```kotlin
// Add more discriminating criteria
bridge.findMethod {
    matcher {
        name("onClick")
        
        // Add class context
        declaredClass {
            className("MainActivity", StringMatchType.Contains)
        }
        
        // Add implementation details
        usingStrings("button_click")
        usingNumbers(R.id.button_id)
        
        // Add invocation patterns
        invokeMethods {
            add {
                name("findViewById")
            }
        }
    }
}
```

### Performance Issues

**Problem**: Slow query execution

**Solutions**:
```kotlin
// 1. Optimize thread configuration
bridge.setThreadNum(4)  // Adjust based on device capabilities

// 2. Narrow search scope
bridge.findMethod {
    searchPackages("com.specific.package")  // Avoid searching entire APK
    findFirst = true  // Stop after first match for unique queries
    
    matcher {
        // Use selective criteria early
        declaredClass("com.specific.TargetClass")
        name("specificMethod")
    }
}

// 3. Use caching for repeated queries
val queryCache = mutableMapOf<String, MethodDataList>()
fun cachedFindMethod(queryKey: String, queryBlock: FindMethod.() -> Unit): MethodDataList {
    return queryCache.getOrPut(queryKey) {
        bridge.findMethod(queryBlock)
    }
}
```

### Obfuscation Adaptation Issues

**Problem**: Method queries break after app updates due to obfuscation

**Solutions**:
```kotlin
// Create resilient queries with fallback strategies
fun findClickHandler(): MethodData? {
    // Strategy 1: Method name (may be obfuscated)
    val nameBasedResult = bridge.findMethod {
        matcher { name("onClick") }
    }.singleOrNull()
    
    if (nameBasedResult != null) return nameBasedResult
    
    // Strategy 2: Behavioral pattern
    val behaviorBasedResult = bridge.findMethod {
        matcher {
            paramTypes("android.view.View")
            returnType = "void"
            modifiers = Modifier.PUBLIC
            usingStrings("button", "click")
        }
    }.singleOrNull()
    
    if (behaviorBasedResult != null) return behaviorBasedResult
    
    // Strategy 3: Call pattern
    return bridge.findMethod {
        matcher {
            paramTypes("android.view.View")
            invokeMethods {
                add {
                    name("findViewById")
                    returnType("android.view.View")
                }
            }
        }
    }.singleOrNull()
}
```

### Validation and Debugging

```kotlin
// Add comprehensive result validation
fun validateMethodResult(method: MethodData): Boolean {
    return try {
        // Verify basic properties
        require(method.paramCount >= 0) { "Invalid parameter count" }
        require(method.descriptor.isNotBlank()) { "Empty descriptor" }
        
        // Verify reflection instantiation
        val reflectionMethod = method.getMethodInstance(classLoader)
        require(reflectionMethod.name.isNotBlank()) { "Invalid reflection method" }
        
        // Verify expected behavior patterns
        require(method.usingStrings.any { it.contains("expected_pattern") }) {
            "Method missing expected string patterns"
        }
        
        true
    } catch (e: Exception) {
        println("Method validation failed: ${e.message}")
        false
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt]()

## Conclusion

Method Matchers provide a powerful and flexible way to locate methods in DEX files, particularly useful when dealing with obfuscated Android applications. By combining different matching criteria, you can create robust matchers that can withstand changes across different versions of an application.

Remember to create matchers that are specific enough to uniquely identify the method you're looking for, but flexible enough to handle minor implementation changes.

---

# Page: Field Queries

# Field Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt](dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParameterMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/DexSignUtil.kt)

</details>



This page documents the **FindField** query builder and **FieldMatcher** system for locating fields in DEX files. Field queries enable searching for class fields (member variables) based on their properties, type, annotations, declaring class, and the methods that read or write them.

For method-based queries, see [Method Queries](#6.2). For class-based queries, see [Class Queries](#6.1). For batch string-based searches, see [Batch Queries](#6.5).

## Overview

Field queries in DexKit consist of two primary components:

| Component | Purpose | File |
|-----------|---------|------|
| `FindField` | Top-level query builder that specifies search scope and parameters | [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt]() |
| `FieldMatcher` | Defines matching criteria for individual field properties | [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt]() |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:1-227](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:1-599]()

## FindField Query Builder

### FindField Architecture

```mermaid
graph TB
    subgraph "FindField Query Builder"
        FF["FindField"]
        SCOPE["Search Scope"]
        MATCHER["FieldMatcher"]
        FLAGS["Query Flags"]
    end
    
    subgraph "Scope Properties"
        SP["searchPackages"]
        EP["excludePackages"]
        IPC["ignorePackagesCase"]
        SC["searchClasses"]
        SF["searchFields"]
    end
    
    subgraph "Matcher Properties"
        NM["nameMatcher"]
        MM["modifiersMatcher"]
        CM["classMatcher (declaring class)"]
        TM["typeMatcher (field type)"]
        AM["annotationsMatcher"]
        GM["getMethodsMatcher (read methods)"]
        PM["putMethodsMatcher (write methods)"]
    end
    
    subgraph "Query Flags"
        FFG["findFirst"]
    end
    
    FF --> SCOPE
    FF --> MATCHER
    FF --> FLAGS
    
    SCOPE --> SP
    SCOPE --> EP
    SCOPE --> IPC
    SCOPE --> SC
    SCOPE --> SF
    
    MATCHER --> NM
    MATCHER --> MM
    MATCHER --> CM
    MATCHER --> TM
    MATCHER --> AM
    MATCHER --> GM
    MATCHER --> PM
    
    FLAGS --> FFG
```

**FindField Query Execution Flow**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:33-226]()

### Search Scope Configuration

`FindField` provides several methods to constrain the search space:

| Method | Property | Description |
|--------|----------|-------------|
| `searchPackages()` | `searchPackages` | Limit search to specified package names |
| `excludePackages()` | `excludePackages` | Exclude fields from specified packages |
| `ignorePackagesCase()` | `ignorePackagesCase` | Case-insensitive package matching |
| `searchInClass()` | `searchClasses` | Search only within specified `ClassData` instances |
| `searchInField()` | `searchFields` | Refine search within specified `FieldData` instances |

The `findFirst` flag terminates search after finding the first matching field, improving performance when only one result is needed.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:34-80](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:86-175]()

### FindField Serialization

```mermaid
graph LR
    subgraph "Kotlin Query Object"
        FFO["FindField"]
        SPO["searchPackages: Collection&lt;String&gt;"]
        SCO["searchClasses: Collection&lt;ClassData&gt;"]
        SFO["searchFields: Collection&lt;FieldData&gt;"]
        FMO["matcher: FieldMatcher"]
    end
    
    subgraph "FlatBuffers Serialization"
        FBB["FlatBufferBuilder"]
        IFF["InnerFindField"]
    end
    
    subgraph "C++ Deserialization"
        FFD["FindFieldQuery struct"]
        PACKAGES["package_names vector"]
        CLASSES["in_classes vector&lt;encode_id&gt;"]
        FIELDS["in_fields vector&lt;encode_id&gt;"]
        MATCHER["field_matcher"]
    end
    
    FFO --> FBB
    SPO --> FBB
    SCO --> FBB
    SFO --> FBB
    FMO --> FBB
    
    FBB --> IFF
    
    IFF --> FFD
    IFF --> PACKAGES
    IFF --> CLASSES
    IFF --> FIELDS
    IFF --> MATCHER
```

**FindField to FlatBuffers Conversion**

The `innerBuild()` method serializes the query to FlatBuffers format for JNI transmission.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:208-225]()

## FieldMatcher

`FieldMatcher` defines the criteria for matching individual fields. It supports matching on field properties, relationships, and usage patterns.

### FieldMatcher Properties

```mermaid
graph TB
    subgraph "FieldMatcher Core Properties"
        FM["FieldMatcher"]
        
        subgraph "Identity Matching"
            DESC["descriptor"]
            NAME["nameMatcher: StringMatcher"]
        end
        
        subgraph "Declaration Context"
            CLASS["classMatcher: ClassMatcher"]
            TYPE["typeMatcher: ClassMatcher"]
            MOD["modifiersMatcher: AccessFlagsMatcher"]
        end
        
        subgraph "Metadata Matching"
            ANN["annotationsMatcher: AnnotationsMatcher"]
        end
        
        subgraph "Usage Analysis"
            GET["getMethodsMatcher: MethodsMatcher"]
            PUT["putMethodsMatcher: MethodsMatcher"]
        end
    end
    
    FM --> DESC
    FM --> NAME
    FM --> CLASS
    FM --> TYPE
    FM --> MOD
    FM --> ANN
    FM --> GET
    FM --> PUT
    
    GET -.->|"Methods that read field"| USAGE["Field Usage Pattern"]
    PUT -.->|"Methods that write field"| USAGE
```

**FieldMatcher Property Structure**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:39-53]()

### Field Descriptor Syntax

Field descriptors uniquely identify fields using the format:

```
Lpackage/name/ClassName;->fieldName:Lpackage/name/TypeName;
```

Example:
```
Lorg/luckypray/dexkit/demo/MainActivity;->mText:Ljava/lang/String;
```

The `descriptor()` method parses this format and populates `nameMatcher`, `classMatcher`, and `typeMatcher` automatically.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:65-79](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:147-161]()

### Name Matching

The `nameMatcher` property accepts a `StringMatcher` for flexible name matching:

| Method | Parameters | Description |
|--------|------------|-------------|
| `name(StringMatcher)` | Custom matcher | Full control over matching logic |
| `name(String)` | name, matchType, ignoreCase | Convenience method with defaults |

Default match type is `StringMatchType.Equals` (exact match).

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:163-196]()

### Modifiers Matching

Field modifiers are matched using `java.lang.reflect.Modifier` constants:

```mermaid
graph LR
    subgraph "Modifier Matching"
        INPUT["Modifier Flags"]
        AFM["AccessFlagsMatcher"]
        MT["MatchType"]
    end
    
    subgraph "Match Types"
        CONTAINS["Contains: flags & matcher != 0"]
        EQUALS["Equals: flags == matcher"]
    end
    
    INPUT --> AFM
    MT --> AFM
    AFM --> CONTAINS
    AFM --> EQUALS
```

**AccessFlagsMatcher Logic**

Example:
- `Modifier.PUBLIC | Modifier.STATIC` with `MatchType.Contains` matches any field that is both public AND static
- `MatchType.Equals` requires exact match of all modifiers

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:95-112](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:198-229]()

### Class and Type Matching

Two `ClassMatcher` properties define class relationships:

| Property | Purpose | Example |
|----------|---------|---------|
| `classMatcher` | Field's declaring class | `declaredClass("org.example.MainActivity")` |
| `typeMatcher` | Field's type | `type("java.lang.String")` |

Both support full `ClassMatcher` capabilities, enabling nested queries like "fields of type X where X extends Y".

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:231-325]()

### Annotation Matching

`AnnotationsMatcher` supports:
- Matching specific annotation types
- Count constraints (exact, range)
- Annotation element value matching

Common use cases:
- Finding fields marked with `@Inject`, `@Autowired`, etc.
- Locating serialization metadata annotations
- Filtering by retention policy

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:327-413]()

### Read/Write Methods Matching

**Field Usage Pattern Analysis**

```mermaid
graph TB
    subgraph "Field Usage Analysis"
        FIELD["Target Field"]
        
        subgraph "Read Operations (getMethodsMatcher)"
            IGET["iget* instructions"]
            SGET["sget* instructions"]
            GETTER["Getter methods"]
        end
        
        subgraph "Write Operations (putMethodsMatcher)"
            IPUT["iput* instructions"]
            SPUT["sput* instructions"]
            SETTER["Setter methods"]
        end
    end
    
    FIELD --> IGET
    FIELD --> SGET
    FIELD --> IPUT
    FIELD --> SPUT
    
    IGET --> GETTER
    SGET --> GETTER
    IPUT --> SETTER
    SPUT --> SETTER
```

**Field Access Pattern Matching**

The `getMethodsMatcher` and `putMethodsMatcher` properties enable finding fields based on how they are accessed:

| Property | Purpose | DEX Instructions |
|----------|---------|------------------|
| `getMethodsMatcher` | Methods that read the field | `iget`, `iget-wide`, `iget-object`, `sget`, `sget-wide`, `sget-object` |
| `putMethodsMatcher` | Methods that write the field | `iput`, `iput-wide`, `iput-object`, `sput`, `sput-wide`, `sput-object` |

Each accepts a `MethodsMatcher` with full method matching capabilities.

**Example use case**: Find fields that are only read by methods named `get*` and only written by methods named `set*` (enforcing getter/setter patterns).

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:415-501]()

## Field Matcher Collections

`FieldsMatcher` aggregates multiple `FieldMatcher` instances with count constraints, used in:
- `ClassMatcher.fieldsMatcher` - match classes by their declared fields
- Batch operations requiring field set matching

```mermaid
graph LR
    subgraph "FieldsMatcher Collection"
        FMS["FieldsMatcher"]
        COUNT["count: IntRange"]
        MT["matchType: MatchType"]
        
        subgraph "Field Matchers"
            FM1["FieldMatcher 1"]
            FM2["FieldMatcher 2"]
            FMN["FieldMatcher N"]
        end
    end
    
    FMS --> COUNT
    FMS --> MT
    FMS --> FM1
    FMS --> FM2
    FMS --> FMN
    
    COUNT -.->|"Controls cardinality"| MATCH["Match Logic"]
    MT -.->|"Contains/Equals"| MATCH
```

**FieldsMatcher Structure**

The `MatchType` determines how individual matchers combine:
- `Contains`: At least one matcher must match
- `Equals`: All matchers must match (set equality)

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/MatcherCollections.kt:62-130]()

## Query Execution Examples

### Basic Field Query

```kotlin
// Find all static final String fields
val fields = bridge.findField {
    matcher {
        modifiers(Modifier.PUBLIC or Modifier.STATIC or Modifier.FINAL)
        type("java.lang.String")
    }
}
```

### Field by Descriptor

```kotlin
// Find specific field by descriptor
val field = bridge.findField {
    findFirst = true
    matcher {
        descriptor("Landroid/app/Activity;->mIntent:Landroid/content/Intent;")
    }
}
```

### Fields with Read/Write Methods

```kotlin
// Find fields with getter/setter pattern
val managedFields = bridge.findField {
    matcher {
        type("java.lang.String")
        addReadMethod {
            name("get", StringMatchType.StartsWith)
            modifiers(Modifier.PUBLIC)
        }
        addWriteMethod {
            name("set", StringMatchType.StartsWith)
            modifiers(Modifier.PUBLIC)
        }
    }
}
```

### Annotated Fields

```kotlin
// Find fields with @Inject annotation
val injectedFields = bridge.findField {
    searchPackages("com.example.app")
    matcher {
        addAnnotation {
            type("javax.inject.Inject")
        }
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:177-199](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:505-568]()

## Integration with Other Query Types

### Field References in MethodMatcher

`MethodMatcher` can specify fields used by a method via `UsingFieldMatcher`:

```mermaid
graph TB
    subgraph "Cross-Entity Field References"
        MM["MethodMatcher"]
        UFM["usingFieldsMatcher"]
        
        subgraph "UsingFieldMatcher"
            FM["field: FieldMatcher"]
            UT["usingType: UsingType"]
        end
    end
    
    subgraph "UsingType Values"
        ANY["Any: Read or Write"]
        GET["Get: Read only"]
        PUT["Put: Write only"]
    end
    
    MM --> UFM
    UFM --> FM
    UFM --> UT
    
    UT --> ANY
    UT --> GET
    UT --> PUT
```

**Field Usage in Method Queries**

Example: Find methods that write to a specific field:
```kotlin
val methods = bridge.findMethod {
    matcher {
        addUsingField(
            FieldMatcher().name("mDebugEnabled"),
            UsingType.Put
        )
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodMatcher.kt:964-1032]()

### Field Lists in ClassMatcher

`ClassMatcher.fieldsMatcher` specifies field requirements for matching classes:

```kotlin
// Find classes with at least 3 String fields
val classes = bridge.findClass {
    matcher {
        fieldCount(3..Int.MAX_VALUE)
        addField {
            type("java.lang.String")
        }
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ClassMatcher.kt:525-668]()

## FlatBuffers Serialization

### FieldMatcher Serialization

```mermaid
graph LR
    subgraph "Kotlin Objects"
        FM["FieldMatcher"]
        NM["nameMatcher"]
        MM["modifiersMatcher"]
        CM["classMatcher"]
        TM["typeMatcher"]
        AM["annotationsMatcher"]
        GM["getMethodsMatcher"]
        PM["putMethodsMatcher"]
    end
    
    subgraph "FlatBuffers Schema"
        IFM["InnerFieldMatcher"]
        
        subgraph "Generated Fields"
            INMF["name_matcher"]
            IMODF["modifiers"]
            ICLSF["class_matcher"]
            ITYPF["type_matcher"]
            IANNF["annotations"]
            IGETF["get_methods"]
            IPUTF["put_methods"]
        end
    end
    
    FM --> IFM
    NM --> INMF
    MM --> IMODF
    CM --> ICLSF
    TM --> ITYPF
    AM --> IANNF
    GM --> IGETF
    PM --> IPUTF
```

**FieldMatcher to FlatBuffers Conversion**

The `innerBuild()` method creates the FlatBuffers representation:

```kotlin
override fun innerBuild(fbb: FlatBufferBuilder): Int {
    val root = InnerFieldMatcher.createFieldMatcher(
        fbb,
        nameMatcher?.build(fbb) ?: 0,
        modifiersMatcher?.build(fbb) ?: 0,
        classMatcher?.build(fbb) ?: 0,
        typeMatcher?.build(fbb) ?: 0,
        annotationsMatcher?.build(fbb) ?: 0,
        getMethodsMatcher?.build(fbb) ?: 0,
        putMethodsMatcher?.build(fbb) ?: 0
    )
    fbb.finish(root)
    return root
}
```

Each nested matcher is recursively serialized, with null matchers represented as offset 0.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:585-598]()

## DSL Support

Both `FindField` and `FieldMatcher` provide inline DSL methods for cleaner query construction:

```kotlin
// DSL style
val fields = bridge.findField {
    searchPackages("com.example")
    matcher {
        name("TAG")
        type {
            className("java.lang.String")
        }
        declaredClass {
            modifiers(Modifier.PUBLIC)
        }
        annotations {
            add {
                type("kotlin.jvm.JvmField")
            }
        }
    }
}
```

The DSL methods are inline functions that apply lambda initializers to newly created instances.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt:192-199](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldMatcher.kt:503-568]()

---

# Page: Annotation Queries

# Annotation Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationEncodeArrayMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationEncodeArrayMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/NumberEncodeValueMatcher.kt)

</details>



This page provides comprehensive reference documentation for querying and matching Java/Android annotations in DexKit. It covers the `AnnotationMatcher` class and related matchers used to find annotations based on their type, retention policy, target element types, and element values.

For information about using annotations as criteria within class, method, or field queries, see [Class Queries](#6.1), [Method Queries](#6.2), and [Field Queries](#6.3). For collection-level annotation matching, see [Collection Matchers](#6.6).

## Annotation Structure in Android

Android DEX files preserve annotation information including:
- Annotation type (the annotation class itself)
- Retention policy (SOURCE, CLASS, or RUNTIME)
- Target element types (where the annotation can be applied: TYPE, METHOD, FIELD, etc.)
- Annotation elements (name-value pairs within the annotation instance)

Example annotation definition:

```java
@Target(ElementType.TYPE, ElementType.METHOD)
@Retention(RetentionPolicy.RUNTIME)
public @interface Router {
    String value();
    int priority() default 0;
}
```

Example annotation usage:

```java
@Router(value = "/main", priority = 1)
public class MainActivity extends AppCompatActivity {}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:39-214]()

## AnnotationMatcher Class Hierarchy

```mermaid
graph TB
    AM["AnnotationMatcher"]
    CM["ClassMatcher<br/>(annotation type)"]
    TETM["TargetElementTypesMatcher"]
    RPT["RetentionPolicyType<br/>(enum)"]
    AEM["AnnotationElementsMatcher"]
    SM["StringMatcher[]<br/>(using strings)"]
    
    AM --> CM
    AM --> TETM
    AM --> RPT
    AM --> AEM
    AM --> SM
    
    AEM --> AELM["AnnotationElementMatcher[]"]
    AELM --> NSM["StringMatcher<br/>(element name)"]
    AELM --> AEVM["AnnotationEncodeValueMatcher<br/>(element value)"]
    
    AEVM --> PrimVal["Primitive Values<br/>byte, short, int, long,<br/>float, double, bool, char"]
    AEVM --> StrVal["StringMatcher"]
    AEVM --> ClsVal["ClassMatcher"]
    AEVM --> MthVal["MethodMatcher<br/>(dalvik.system only)"]
    AEVM --> EnmVal["FieldMatcher<br/>(enum values)"]
    AEVM --> ArrVal["AnnotationEncodeArrayMatcher"]
    AEVM --> AnnVal["AnnotationMatcher<br/>(nested annotations)"]
    AEVM --> NullVal["EncodeValueNull<br/>(dalvik.system only)"]
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:39-56](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:33-37](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt:45-49]()

## Matching Annotation Types

The `AnnotationMatcher.type()` methods specify which annotation class to match:

| Method | Description |
|--------|-------------|
| `type(ClassMatcher)` | Match using a full ClassMatcher |
| `type(Class<*>)` | Match by exact class reference |
| `type(String, StringMatchType, Boolean)` | Match by annotation type name with match type and case sensitivity |

### Examples

```kotlin
// Exact type name matching
AnnotationMatcher().type("com.example.annotations.Router")

// Fuzzy type name matching
AnnotationMatcher().type("Router", StringMatchType.Contains, true)

// Using ClassMatcher for complex criteria
AnnotationMatcher().type {
    className("annotations.Router", StringMatchType.EndsWith)
    modifiers(Modifier.PUBLIC)
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:90-134]()

## Matching Target Element Types

Target element types specify where an annotation can be applied (TYPE, METHOD, FIELD, etc.). These correspond to the `@Target` annotation in Java.

```mermaid
graph LR
    subgraph "TargetElementType Enum Values"
        TYPE["TYPE<br/>(classes/interfaces)"]
        FIELD["FIELD"]
        METHOD["METHOD"]
        PARAM["PARAMETER"]
        CTOR["CONSTRUCTOR"]
        LOCAL["LOCAL_VARIABLE"]
        ANN["ANNOTATION_TYPE"]
        PKG["PACKAGE"]
        TYPE_PARAM["TYPE_PARAMETER"]
        TYPE_USE["TYPE_USE"]
    end
```

### Matching Target Element Types

```kotlin
// Match annotations that can be applied to TYPE and METHOD
AnnotationMatcher().targetElementTypes(
    listOf(TargetElementType.TYPE, TargetElementType.METHOD),
    MatchType.Contains
)

// Using TargetElementTypesMatcher for more control
AnnotationMatcher().targetElementTypes {
    types(listOf(TargetElementType.METHOD, TargetElementType.FIELD))
    matchType(MatchType.Equals)  // Must match exactly these types
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:137-177]()

## Matching Retention Policies

Retention policies determine when annotation information is available:

| Policy | Description | Availability |
|--------|-------------|--------------|
| `RetentionPolicyType.RUNTIME` | Available at runtime via reflection | Yes |
| `RetentionPolicyType.CLASS` | Stored in DEX but not available at runtime | Yes |
| `RetentionPolicyType.SOURCE` | Discarded during compilation | No |

### Example

```kotlin
// Match annotations with RUNTIME retention
AnnotationMatcher()
    .type("com.example.annotations.Injectable")
    .policy(RetentionPolicyType.RUNTIME)
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:47-53](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:180-195]()

## Matching Annotation Elements

Annotation elements are the name-value pairs within an annotation instance. The `AnnotationElementsMatcher` and `AnnotationElementMatcher` classes handle element matching.

```mermaid
graph TB
    Usage["@Router(value = '/main', priority = 1)"]
    
    subgraph "Element Structure"
        E1["AnnotationElement<br/>name: 'value'<br/>value: '/main'"]
        E2["AnnotationElement<br/>name: 'priority'<br/>value: 1"]
    end
    
    Usage --> E1
    Usage --> E2
    
    subgraph "Matcher Structure"
        AEM["AnnotationElementsMatcher"]
        AE1["AnnotationElementMatcher<br/>name('value')<br/>stringValue('/main')"]
        AE2["AnnotationElementMatcher<br/>name('priority')<br/>intValue(1)"]
    end
    
    AEM --> AE1
    AEM --> AE2
```

### Element Count and Match Type

```kotlin
// Match annotations with exactly 2 elements
AnnotationMatcher()
    .type("Router")
    .elementCount(2)

// Match annotations with 1-3 elements
AnnotationMatcher()
    .type("Router")
    .elementCount(1..3)

// Match annotations containing specific elements (not all elements need to match)
AnnotationMatcher()
    .type("Router")
    .addElement { 
        name("value")
        stringValue("/main")
    }
    .elementMatchType(MatchType.Contains)
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:197-307]()

## Matching Element Values

Element values can be primitives, strings, classes, enums, arrays, or nested annotations. Each type has specific matching methods.

### Primitive Values

```kotlin
// Byte value
AnnotationElementMatcher()
    .name("byteFlag")
    .byteValue(0x01)

// Short value
AnnotationElementMatcher()
    .name("shortValue")
    .shortValue(100)

// Integer value
AnnotationElementMatcher()
    .name("priority")
    .intValue(1)

// Long value
AnnotationElementMatcher()
    .name("timeout")
    .longValue(5000L)

// Float value (precision-aware: abs(value - realValue) < 1e-6)
AnnotationElementMatcher()
    .name("ratio")
    .floatValue(0.5f)

// Double value (precision-aware: abs(value - realValue) < 1e-6)
AnnotationElementMatcher()
    .name("percentage")
    .doubleValue(0.75)

// Boolean value
AnnotationElementMatcher()
    .name("enabled")
    .boolValue(true)
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:115-209]()

### String Values

```kotlin
// Exact string match
AnnotationElementMatcher()
    .name("value")
    .stringValue("/main", StringMatchType.Equals)

// Contains match
AnnotationElementMatcher()
    .name("path")
    .stringValue("activity", StringMatchType.Contains, ignoreCase = true)

// Using StringMatcher for complex matching
AnnotationElementMatcher()
    .name("route")
    .stringValue(StringMatcher("/api", StringMatchType.StartsWith))
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:211-240]()

### Class Values

```kotlin
// Match by class name
AnnotationElementMatcher()
    .name("targetClass")
    .classValue("com.example.MainActivity", StringMatchType.Equals)

// Using ClassMatcher for complex criteria
AnnotationElementMatcher()
    .name("service")
    .classValue {
        className("Service", StringMatchType.EndsWith)
        interfaces(listOf("com.example.IService"))
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:242-273]()

### Enum Values

Enum values are represented as fields, so `FieldMatcher` is used:

```kotlin
// Match enum value by field name
AnnotationElementMatcher()
    .name("level")
    .enumValue {
        name("ERROR")
        declaredClass("com.example.LogLevel")
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:289-299]()

### Array Values

Array element values use `AnnotationEncodeArrayMatcher`:

```mermaid
graph TB
    Annotation["@Permissions(value = {'READ', 'WRITE'})"]
    
    ArrayMatcher["AnnotationEncodeArrayMatcher"]
    Count["count(2)"]
    MatchType["matchType(MatchType.Contains)"]
    Elements["encodeValuesMatcher[]"]
    
    Annotation --> ArrayMatcher
    ArrayMatcher --> Count
    ArrayMatcher --> MatchType
    ArrayMatcher --> Elements
    
    Elements --> E1["AnnotationEncodeValueMatcher<br/>stringValue('READ')"]
    Elements --> E2["AnnotationEncodeValueMatcher<br/>stringValue('WRITE')"]
```

```kotlin
// Match array with specific elements
AnnotationElementMatcher()
    .name("permissions")
    .arrayValue {
        addString("READ")
        addString("WRITE")
        matchType(MatchType.Contains)
    }

// Match array count
AnnotationElementMatcher()
    .name("values")
    .arrayValue {
        count(2..5)  // Array must have 2-5 elements
    }

// Match array with different value types
AnnotationElementMatcher()
    .name("config")
    .arrayValue {
        addInt(100)
        addString("default")
        addClass("com.example.Config")
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:301-311](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationEncodeArrayMatcher.kt:36-160]()

### Nested Annotations

Annotations can contain other annotations as element values:

```kotlin
// Match nested annotation
AnnotationElementMatcher()
    .name("metadata")
    .annotationValue {
        type("com.example.Metadata")
        addElement {
            name("author")
            stringValue("John Doe")
        }
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:313-323]()

### Method Values (dalvik.system only)

Some annotations in `dalvik.system` package contain method references:

```kotlin
// Match method value (rare, dalvik.system specific)
AnnotationElementMatcher()
    .name("method")
    .methodValue {
        name("onCreate")
        declaredClass("android.app.Activity")
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:275-287]()

### Null Values (dalvik.system only)

```kotlin
// Match null value (dalvik.system specific)
AnnotationElementMatcher()
    .name("defaultValue")
    .nullValue()
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementMatcher.kt:325-336]()

## Using Annotations in String Matching

The `usingStrings` property matches annotations that contain specific string values anywhere in their elements:

```kotlin
// Find annotations using specific strings
AnnotationMatcher()
    .type("Router")
    .usingStrings("activity", "main")  // Contains match by default

// Exact string matching
AnnotationMatcher()
    .type("Config")
    .usingEqStrings("/api/v1", "/api/v2")  // Equals match

// Custom match type per string
AnnotationMatcher()
    .type("Route")
    .addUsingString("login", StringMatchType.Contains, ignoreCase = true)
    .addEqString("/auth")
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:309-432]()

## Complete Annotation Query Examples

### Example 1: Find Classes with Router Annotation

```kotlin
bridge.findClass {
    searchPackages("com.example")
    annotations {
        add {
            type("com.example.annotations.Router")
            policy(RetentionPolicyType.RUNTIME)
            addElement {
                name("value")
                stringValue("/main")
            }
        }
    }
}
```

### Example 2: Find Methods with Specific Permission Requirements

```kotlin
bridge.findMethod {
    searchPackages("com.example.api")
    annotations {
        add {
            type("RequiresPermission")
            addElement {
                name("value")
                arrayValue {
                    addString("android.permission.CAMERA")
                    addString("android.permission.RECORD_AUDIO")
                    matchType(MatchType.Contains)
                }
            }
        }
    }
}
```

### Example 3: Find Fields with Custom Injection Annotation

```kotlin
bridge.findField {
    searchPackages("com.example.di")
    annotations {
        add {
            type("Inject", StringMatchType.EndsWith)
            targetElementTypes(
                listOf(TargetElementType.FIELD),
                MatchType.Contains
            )
            elementCount(0..2)  // Optional parameters
        }
    }
}
```

### Example 4: Find Nested Annotation Patterns

```kotlin
bridge.findClass {
    annotations {
        add {
            type("com.example.annotations.Service")
            addElement {
                name("config")
                annotationValue {
                    type("com.example.annotations.Config")
                    addElement {
                        name("timeout")
                        longValue(5000L)
                    }
                }
            }
        }
    }
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:1-488]()

## Integration with Other Matchers

Annotations can be matched on classes, methods, fields, and method parameters:

```mermaid
graph TB
    subgraph "Query Entry Points"
        FC["FindClass"]
        FM["FindMethod"]
        FF["FindField"]
    end
    
    subgraph "Primary Matchers"
        CM["ClassMatcher<br/>.annotations()"]
        MM["MethodMatcher<br/>.annotations()"]
        FMM["FieldMatcher<br/>.annotations()"]
        PM["ParameterMatcher<br/>.annotations()"]
    end
    
    subgraph "Collection Matcher"
        ASM["AnnotationsMatcher<br/>.count()<br/>.matchType()"]
    end
    
    subgraph "Element Matcher"
        AM["AnnotationMatcher<br/>type, policy,<br/>elements, etc."]
    end
    
    FC --> CM
    FM --> MM
    FF --> FMM
    
    CM --> ASM
    MM --> ASM
    FMM --> ASM
    MM --> PM
    PM --> ASM
    
    ASM --> AM
```

### ClassMatcher with Annotations

```kotlin
ClassMatcher()
    .searchPackages("com.example")
    .annotations {
        add {
            type("Entity")
            addElement {
                name("tableName")
                stringValue("users")
            }
        }
        count(1..3)  // 1 to 3 annotations
    }
```

### MethodMatcher with Annotations

```kotlin
MethodMatcher()
    .name("handle", StringMatchType.StartsWith)
    .annotations {
        add {
            type("RequestMapping")
            addElement {
                name("method")
                enumValue {
                    name("POST")
                }
            }
        }
    }
```

### FieldMatcher with Annotations

```kotlin
FieldMatcher()
    .type("java.lang.String")
    .addAnnotation {
        type("Column")
        addElement {
            name("nullable")
            boolValue(false)
        }
    }
```

### ParameterMatcher with Annotations

```kotlin
MethodMatcher()
    .parameters {
        add {
            annotations {
                add {
                    type("NonNull", StringMatchType.EndsWith)
                }
            }
        }
    }
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/UsingFieldMatcher.kt:354-382]()

## AnnotationEncodeValueMatcher Value Type Reference

| Type | Matcher Method | Example | Notes |
|------|---------------|---------|-------|
| `byte` | `byteValue(Byte)` | `byteValue(0x01)` | Exact match |
| `short` | `shortValue(Short)` | `shortValue(100)` | Exact match |
| `char` | `charValue(Char)` | `charValue('A')` | Exact match |
| `int` | `intValue(Int)` | `intValue(42)` | Exact match |
| `long` | `longValue(Long)` | `longValue(5000L)` | Exact match |
| `float` | `floatValue(Float)` | `floatValue(0.5f)` | Precision-aware: `abs(value - realValue) < 1e-6` |
| `double` | `doubleValue(Double)` | `doubleValue(0.75)` | Precision-aware: `abs(value - realValue) < 1e-6` |
| `boolean` | `boolValue(Boolean)` | `boolValue(true)` | Exact match |
| `String` | `stringValue(StringMatcher)` | `stringValue("text", StringMatchType.Contains)` | Supports match types |
| `Class` | `classValue(ClassMatcher)` | `classValue { className("Activity") }` | Full ClassMatcher support |
| `Method` | `methodValue(MethodMatcher)` | `methodValue { name("init") }` | dalvik.system only |
| `Enum` | `enumValue(FieldMatcher)` | `enumValue { name("ERROR") }` | Enums are fields |
| `Array` | `arrayValue(AnnotationEncodeArrayMatcher)` | `arrayValue { addInt(1); addInt(2) }` | Supports nested matchers |
| `Annotation` | `annotationValue(AnnotationMatcher)` | `annotationValue { type("Meta") }` | Nested annotations |
| `null` | `nullValue()` | `nullValue()` | dalvik.system only |

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/AnnotationEncodeValueMatcher.kt:58-295]()

## Common Patterns and Best Practices

### Pattern 1: Match Annotations by String Content

When you know strings that appear in annotation values but don't know the exact structure:

```kotlin
AnnotationMatcher()
    .type("Router", StringMatchType.EndsWith)
    .usingStrings("activity", "main", "splash")
```

### Pattern 2: Match Multiple Alternative Element Values

```kotlin
AnnotationMatcher()
    .type("HttpMethod")
    .addElement {
        name("value")
        stringValue("GET")
    }
    // OR create separate AnnotationMatcher for "POST", etc.
```

### Pattern 3: Verify Annotation Count

```kotlin
ClassMatcher()
    .annotationCount(1)  // Exactly 1 annotation
    .addAnnotation {
        type("Component")
    }
```

### Pattern 4: Combine with Other Query Criteria

```kotlin
bridge.findMethod {
    searchPackages("com.example.api")
    modifiers(Modifier.PUBLIC)
    returnType("com.example.Response")
    annotations {
        add {
            type("PostMapping")
        }
        matchType(MatchType.Contains)
    }
    usingStrings("validate", "request")
}
```

**Sources:** [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationMatcher.kt:1-488]()

---

# Page: Batch Queries

# Batch Queries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt](dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt)

</details>



Batch queries provide a mechanism for performing multiple string-based searches in a single operation, with results grouped by user-defined identifiers. Unlike standard queries ([FindClass](#6.1), [FindMethod](#6.2), [FindField](#6.3)) that use full matcher DSLs, batch queries focus on efficiently finding classes or methods that contain specific string patterns, with each search group identified by a unique name.

For general query construction concepts, see [Query Reference](#6). For information on using the full matcher system with single queries, see [Class Queries](#6.1), [Method Queries](#6.2), and [Field Queries](#6.3).

## Query Types

DexKit provides two batch query builders:

| Query Builder | Purpose | Result Type | Schema Definition |
|---------------|---------|-------------|-------------------|
| `BatchFindClassUsingStrings` | Find classes containing specific strings | Map<String, List<ClassData>> | [schema/fbs/matchers.fbs:InnerBatchFindClassUsingStrings]() |
| `BatchFindMethodUsingStrings` | Find methods containing specific strings | Map<String, List<MethodData>> | [schema/fbs/matchers.fbs:InnerBatchFindMethodUsingStrings]() |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:1-268](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:1-291]()

## Conceptual Architecture

```mermaid
graph TB
    User["User Code"]
    
    subgraph "Batch Query Builder"
        BFMUS["BatchFindMethodUsingStrings"]
        BFCUS["BatchFindClassUsingStrings"]
        Groups["searchGroups: List&lt;StringMatchersGroup&gt;"]
    end
    
    subgraph "StringMatchersGroup Structure"
        Group1["Group: 'LoginMethods'"]
        Group2["Group: 'NetworkHandlers'"]
        Group3["Group: 'DatabaseOperations'"]
        
        Matchers1["StringMatchers:<br/>['login', 'authenticate', 'signin']"]
        Matchers2["StringMatchers:<br/>['http', 'request', 'response']"]
        Matchers3["StringMatchers:<br/>['INSERT', 'UPDATE', 'DELETE']"]
        
        Group1 --> Matchers1
        Group2 --> Matchers2
        Group3 --> Matchers3
    end
    
    subgraph "Search Scope"
        Packages["searchPackages / excludePackages"]
        Classes["searchClasses: Collection&lt;ClassData&gt;"]
        Methods["searchMethods: Collection&lt;MethodData&gt;"]
    end
    
    subgraph "Results"
        ResultMap["Map&lt;String, List&lt;Data&gt;&gt;"]
        R1["'LoginMethods' → [Method1, Method2, ...]"]
        R2["'NetworkHandlers' → [Method3, Method4, ...]"]
        R3["'DatabaseOperations' → [Method5, Method6, ...]"]
        
        ResultMap --> R1
        ResultMap --> R2
        ResultMap --> R3
    end
    
    User --> BFMUS
    User --> BFCUS
    
    BFMUS --> Groups
    BFCUS --> Groups
    
    Groups --> Group1
    Groups --> Group2
    Groups --> Group3
    
    BFMUS --> Packages
    BFMUS --> Classes
    BFMUS --> Methods
    
    BFCUS --> Packages
    BFCUS --> Classes
    
    BFMUS --> ResultMap
    BFCUS --> ResultMap
```

**Diagram: Batch Query Architecture and Data Flow**

This diagram illustrates how batch queries organize multiple search criteria into named groups, each containing string matchers, and return results mapped to those group names.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:75-76](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:66-67](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:33-44]()

## StringMatchersGroup

The `StringMatchersGroup` class is the fundamental building block of batch queries. Each group associates a unique identifier (`groupName`) with a collection of string patterns to match.

### Structure

```mermaid
graph TB
    SMG["StringMatchersGroup"]
    
    GroupName["groupName: String<br/>(required, must be unique)"]
    StringMatchers["stringMatchers: List&lt;StringMatcher&gt;"]
    
    subgraph "StringMatcher Components"
        SM1["StringMatcher"]
        Value["value: String<br/>(the string to match)"]
        MatchType["matchType: StringMatchType<br/>(Contains/Equals/StartsWith/EndsWith)"]
        IgnoreCase["ignoreCase: Boolean"]
        
        SM1 --> Value
        SM1 --> MatchType
        SM1 --> IgnoreCase
    end
    
    SMG --> GroupName
    SMG --> StringMatchers
    StringMatchers --> SM1
```

**Diagram: StringMatchersGroup Component Structure**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:33-44](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/StringMatcher.kt]()

### Key Properties

| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `groupName` | `String` | Yes | Unique identifier for this search group within a single batch query |
| `stringMatchers` | `List<StringMatcher>` | Yes | Collection of string patterns to match against |

### Construction Methods

The `StringMatchersGroup` class provides multiple construction approaches:

**Direct Construction:**
```kotlin
// From code example at line 41-43
StringMatchersGroup(groupName, stringMatchers.toMutableList())
```

**Fluent API:**
- `groupName(String)` - Set the group identifier
- `usingStrings(Collection<String>, StringMatchType, Boolean)` - Add strings with match type and case sensitivity
- `usingStrings(vararg String)` - Add strings with default Contains match type
- `add(StringMatcher)` - Add individual matcher
- `add(String, StringMatchType, Boolean)` - Add string with options

**DSL Syntax:**
- `usingStrings { ... }` - Configure matchers using Kotlin DSL

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:67-154]()

### Validation Rules

At serialization time (`innerBuild`), the following constraints are enforced:

1. `groupName` must not be null ([line 173]())
2. `stringMatchers` must not be empty ([line 174]())
3. Within a single batch query, all `groupName` values must be unique ([BatchFindClassUsingStrings.kt:251-253](), [BatchFindMethodUsingStrings.kt:272-274]())

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:172-183](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:249-267]()

## BatchFindClassUsingStrings

The `BatchFindClassUsingStrings` query builder searches for classes that contain specified string constants, with results organized by group name.

### Class Structure

```mermaid
graph TB
    BFCUS["BatchFindClassUsingStrings"]
    Base["extends BaseQuery"]
    
    subgraph "Scope Configuration"
        SearchPkgs["searchPackages: Collection&lt;String&gt;"]
        ExcludePkgs["excludePackages: Collection&lt;String&gt;"]
        IgnoreCase["ignorePackagesCase: Boolean"]
        SearchClasses["searchClasses: Collection&lt;ClassData&gt;"]
    end
    
    subgraph "Query Definition"
        SearchGroups["searchGroups: List&lt;StringMatchersGroup&gt;"]
    end
    
    subgraph "API Methods"
        SPM["searchPackages(String...)"]
        EPM["excludePackages(String...)"]
        SIM["searchIn(Collection&lt;ClassData&gt;)"]
        GM["groups(Map&lt;String, Collection&lt;String&gt;&gt;)"]
        ASG["addSearchGroup(StringMatchersGroup)"]
    end
    
    subgraph "Serialization"
        IB["innerBuild(FlatBufferBuilder): Int"]
        FBS["InnerBatchFindClassUsingStrings"]
    end
    
    BFCUS --> Base
    BFCUS --> SearchPkgs
    BFCUS --> ExcludePkgs
    BFCUS --> IgnoreCase
    BFCUS --> SearchClasses
    BFCUS --> SearchGroups
    
    BFCUS --> SPM
    BFCUS --> EPM
    BFCUS --> SIM
    BFCUS --> GM
    BFCUS --> ASG
    
    BFCUS --> IB
    IB --> FBS
```

**Diagram: BatchFindClassUsingStrings Class Architecture**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:34-268]()

### Configuration Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `searchPackages` | `Collection<String>` | null | Package prefixes to search within |
| `excludePackages` | `Collection<String>` | null | Package prefixes to exclude from search |
| `ignorePackagesCase` | `Boolean` | false | Case sensitivity for package filtering |
| `searchClasses` | `Collection<ClassData>` | null | Restrict search to specific classes |
| `searchGroups` | `MutableList<StringMatchersGroup>` | null | Named string pattern groups (required) |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:36-67]()

### Usage Pattern

The typical usage follows this pattern:

1. Create query builder instance
2. Configure search scope (packages/classes)
3. Add search groups with unique names
4. Execute via `DexKitBridge.batchFindClassUsingStrings(query)`
5. Receive results as `Map<String, List<ClassData>>`

Example from code comments ([lines 166-170]()):
```
val keywordsMap = mapOf(
    "Class1" to listOf("TAG", "TAG1", "TAG2"),
    "Class2" to listOf("Handler", "Handler1", "Handler2")
)
bridge.matchers(keywordsMap, StringMatchType.Equals, false)
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:149-220]()

### Serialization Process

The `innerBuild` method ([lines 249-267]()) performs validation and serialization:

1. Validates `searchGroups` is not null
2. Ensures all `groupName` values are unique
3. Serializes packages, classes, and groups to FlatBuffers format
4. Creates `InnerBatchFindClassUsingStrings` schema object

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:249-267]()

## BatchFindMethodUsingStrings

The `BatchFindMethodUsingStrings` query builder searches for methods that contain specified string constants. Its structure mirrors `BatchFindClassUsingStrings` with additional method-specific scope options.

### Configuration Properties

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `searchPackages` | `Collection<String>` | null | Package prefixes to search within |
| `excludePackages` | `Collection<String>` | null | Package prefixes to exclude |
| `ignorePackagesCase` | `Boolean` | false | Case sensitivity for package filtering |
| `searchClasses` | `Collection<ClassData>` | null | Restrict search to methods in these classes |
| `searchMethods` | `Collection<MethodData>` | null | Restrict search to specific methods |
| `searchGroups` | `MutableList<StringMatchersGroup>` | null | Named string pattern groups (required) |

The key difference from `BatchFindClassUsingStrings` is the `searchMethods` property, which allows narrowing the search to a pre-filtered set of methods.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:36-76]()

### Method-Specific Scope Control

```mermaid
graph LR
    subgraph "Scope Hierarchy"
        All["All Methods in DEX"]
        Pkg["Filter by Packages"]
        Cls["Filter by Classes"]
        Mth["Filter by Methods"]
        
        All --> Pkg
        Pkg --> Cls
        Cls --> Mth
    end
    
    subgraph "API Methods"
        SPM["searchPackages()"]
        SIC["searchInClasses()"]
        SIM["searchInMethods()"]
        
        SPM -.configures.-> Pkg
        SIC -.configures.-> Cls
        SIM -.configures.-> Mth
    end
```

**Diagram: Hierarchical Scope Filtering for Method Batch Queries**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:88-168]()

### Configuration Methods

**Package Scope:**
- `searchPackages(vararg String)` - Search within packages ([lines 88-90]())
- `searchPackages(Collection<String>)` - Search within package collection ([lines 102-104]())
- `excludePackages(vararg String)` - Exclude packages ([lines 116-118]())
- `excludePackages(Collection<String>)` - Exclude package collection ([lines 130-132]())

**Class Scope:**
- `searchInClasses(Collection<ClassData>)` - Limit to specific classes ([lines 154-156]())

**Method Scope:**
- `searchInMethods(Collection<MethodData>)` - Limit to specific methods ([lines 166-168]())

**Group Management:**
- `groups(Collection<StringMatchersGroup>)` - Set all groups ([lines 178-180]())
- `groups(Map<String, Collection<String>>, StringMatchType, Boolean)` - Create groups from keyword map ([lines 199-207]())
- `addSearchGroup(StringMatchersGroup)` - Add single group ([lines 217-220]())
- `addSearchGroup(String, Collection<String>, StringMatchType, Boolean)` - Add group with parameters ([lines 234-241]())

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:78-262]()

### Serialization Details

The `innerBuild` method ([lines 270-290]()) mirrors the class query serialization but includes the `searchMethods` vector:

```
InnerBatchFindMethodUsingStrings.createBatchFindMethodUsingStrings(
    fbb,
    searchPackagesVector,
    excludePackagesVector,
    ignorePackagesCase,
    inClassesVector,
    inMethodsVector,  // Additional parameter for method filtering
    searchGroupsVector
)
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:270-290]()

## Comparison with Standard Queries

The following table highlights key differences between batch queries and standard single queries:

| Aspect | Standard Queries (FindClass/FindMethod) | Batch Queries |
|--------|----------------------------------------|---------------|
| **Matcher Type** | Full matcher DSL (ClassMatcher, MethodMatcher) | String-based only (StringMatchersGroup) |
| **Result Organization** | Flat list of results | Map keyed by group names |
| **Query Count** | Single query per execution | Multiple grouped queries per execution |
| **Use Case** | Complex structural matching | String pattern-based categorization |
| **Performance** | Optimized for single complex query | Optimized for multiple string searches |
| **Result Type** | `List<ClassData>` or `List<MethodData>` | `Map<String, List<ClassData>>` or `Map<String, List<MethodData>>` |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/FindClass.kt:32-203](), [dexkit/src/main/java/org/luckypray/dexkit/query/FindMethod.kt:33-226](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:34-268]()

## FlatBuffers Schema Integration

Batch queries serialize to FlatBuffers schema structures for JNI transmission:

```mermaid
graph TB
    subgraph "Kotlin Query Objects"
        BFCUS_K["BatchFindClassUsingStrings"]
        BFMUS_K["BatchFindMethodUsingStrings"]
        SMG_K["StringMatchersGroup"]
    end
    
    subgraph "FlatBuffers Schema (matchers.fbs)"
        BFCUS_FBS["table InnerBatchFindClassUsingStrings"]
        BFMUS_FBS["table InnerBatchFindMethodUsingStrings"]
        SMG_FBS["table InnerBatchUsingStringsMatcher"]
    end
    
    subgraph "Schema Fields"
        Fields_Class["search_packages: [string]<br/>exclude_packages: [string]<br/>ignore_packages_case: bool<br/>in_classes: [long]<br/>matchers: [InnerBatchUsingStringsMatcher]"]
        
        Fields_Method["search_packages: [string]<br/>exclude_packages: [string]<br/>ignore_packages_case: bool<br/>in_classes: [long]<br/>in_methods: [long]<br/>matchers: [InnerBatchUsingStringsMatcher]"]
        
        Fields_Group["group_name: string<br/>matchers: [InnerStringMatcher]"]
    end
    
    subgraph "C++ Deserialization"
        CPP_BFCUS["BatchFindClassUsingStrings handler"]
        CPP_BFMUS["BatchFindMethodUsingStrings handler"]
    end
    
    BFCUS_K -->|"innerBuild()"| BFCUS_FBS
    BFMUS_K -->|"innerBuild()"| BFMUS_FBS
    SMG_K -->|"build()"| SMG_FBS
    
    BFCUS_FBS --> Fields_Class
    BFMUS_FBS --> Fields_Method
    SMG_FBS --> Fields_Group
    
    BFCUS_FBS -->|"JNI + FlatBuffers"| CPP_BFCUS
    BFMUS_FBS -->|"JNI + FlatBuffers"| CPP_BFMUS
```

**Diagram: FlatBuffers Serialization Pipeline for Batch Queries**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:254-264](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:275-287](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/StringMatchersGroup.kt:172-183]()

## Execution Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Builder as "BatchFind*UsingStrings"
    participant Groups as "StringMatchersGroup[]"
    participant FBB as "FlatBufferBuilder"
    participant Bridge as "DexKitBridge"
    participant Native as "native-bridge.cpp"
    participant Engine as "DexKit C++ Engine"
    
    User->>Builder: create()
    User->>Builder: searchPackages(...)
    User->>Builder: addSearchGroup("Group1", strings1)
    User->>Groups: create group1
    User->>Builder: addSearchGroup("Group2", strings2)
    User->>Groups: create group2
    
    User->>Bridge: batchFind*UsingStrings(builder)
    Bridge->>Builder: innerBuild(fbb)
    Builder->>Groups: validate unique groupNames
    Builder->>Groups: serialize each group
    Groups->>FBB: build() to FlatBuffers
    Builder->>FBB: create query table
    FBB-->>Bridge: byte array
    
    Bridge->>Native: nativeBatchFind*(token, bytes)
    Native->>Engine: deserialize query
    Native->>Engine: execute batch search
    
    Note over Engine: Parallel string search<br/>across all groups
    
    Engine-->>Native: Map<groupName, results>
    Native->>FBB: serialize results
    FBB-->>Bridge: byte array
    Bridge->>Bridge: deserialize to Map
    Bridge-->>User: Map<String, List<Data>>
```

**Diagram: Batch Query Execution Sequence**

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindClassUsingStrings.kt:249-267](), [dexkit/src/main/java/org/luckypray/dexkit/query/BatchFindMethodUsingStrings.kt:270-290]()

## Performance Characteristics

Batch queries are optimized for scenarios where multiple string-based searches are needed:

1. **Single JNI Call**: All groups are transmitted in one serialized payload, reducing JNI overhead
2. **Shared Cache Initialization**: The C++ engine initializes required caches once for all groups
3. **Parallel Group Processing**: Multiple groups can be processed concurrently using the ThreadPool
4. **Aho-Corasick Optimization**: Multiple string patterns are compiled into a single automaton for efficient multi-pattern matching

For complex structural queries (e.g., matching method signatures, opcode sequences, caller relationships), use standard queries instead ([FindMethod](#6.2), [FindClass](#6.1)).

Sources: Based on architectural knowledge from system diagrams and [Core/dexkit/dex_item.cpp]() search implementation

---

# Page: Collection Matchers

# Collection Matchers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementsMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementsMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/TargetElementTypesMatcher.kt](dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/TargetElementTypesMatcher.kt)

</details>



Collection Matchers are specialized matcher classes in DexKit that enable matching against collections of entities within DEX structures. These matchers provide flexible matching criteria for groups of fields, methods, parameters, annotations, interfaces, and other collection-based elements. They support both count-based constraints and content-based matching using the `MatchType` enumeration.

For information about individual entity matchers (ClassMatcher, MethodMatcher, FieldMatcher), see [Class Queries](#6.1), [Method Queries](#6.2), and [Field Queries](#6.3). For annotation matching, see [Annotation Queries](#6.4).

## Overview of Collection Matcher Types

DexKit provides several collection matcher classes, each targeting a specific type of collection within the DEX structure:

| Collection Matcher | Element Type | Typical Usage Context |
|-------------------|--------------|----------------------|
| `FieldsMatcher` | `FieldMatcher` | Match fields in a class |
| `MethodsMatcher` | `MethodMatcher` | Match methods in a class |
| `ParametersMatcher` | `ParameterMatcher` | Match parameters in a method signature |
| `AnnotationsMatcher` | `AnnotationMatcher` | Match annotations on classes, methods, or fields |
| `AnnotationElementsMatcher` | `AnnotationElementMatcher` | Match elements within an annotation |
| `InterfacesMatcher` | `ClassMatcher` | Match interfaces implemented by a class |
| `OpCodesMatcher` | `Int` (opcode values) | Match bytecode instruction sequences |
| `TargetElementTypesMatcher` | `TargetElementType` | Match annotation target element types |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:1-242](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:1-198](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:1-208]()

## Collection Matcher Architecture

```mermaid
graph TB
    subgraph "Collection Matchers"
        FM["FieldsMatcher"]
        MM["MethodsMatcher"]
        PM["ParametersMatcher"]
        AM["AnnotationsMatcher"]
        AEM["AnnotationElementsMatcher"]
        IM["InterfacesMatcher"]
        OCM["OpCodesMatcher"]
        TETM["TargetElementTypesMatcher"]
    end
    
    subgraph "Element Matchers"
        FME["FieldMatcher"]
        MME["MethodMatcher"]
        PME["ParameterMatcher"]
        AME["AnnotationMatcher"]
        AEME["AnnotationElementMatcher"]
        CME["ClassMatcher"]
        INT["Int (opcode)"]
        TET["TargetElementType"]
    end
    
    subgraph "Common Properties"
        MT["matchType: MatchType"]
        RM["rangeMatcher: IntRange?"]
        LIST["element list"]
    end
    
    FM -->|"contains list of"| FME
    MM -->|"contains list of"| MME
    PM -->|"contains list of"| PME
    AM -->|"contains list of"| AME
    AEM -->|"contains list of"| AEME
    IM -->|"contains list of"| CME
    OCM -->|"contains list of"| INT
    TETM -->|"contains list of"| TET
    
    FM -.->|"has"| MT
    FM -.->|"has"| RM
    MM -.->|"has"| MT
    MM -.->|"has"| RM
    PM -.->|"has"| RM
    AM -.->|"has"| MT
    AM -.->|"has"| RM
    
    MT -->|"default"| CONTAINS["MatchType.Contains"]
    
    style FM fill:#e8f4f8
    style MM fill:#e8f4f8
    style PM fill:#e8f4f8
    style AM fill:#e8f4f8
```

**Collection Matcher Structure**: Each collection matcher contains a list of element matchers, a `matchType` property (for most matchers), and a `rangeMatcher` for count constraints. `ParametersMatcher` is unique in that it lacks `matchType` because parameter order matters.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:33-45](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:32-44](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:32-36]()

## FieldsMatcher

`FieldsMatcher` matches collections of fields within a class. It provides filtering based on field properties and supports count constraints.

### Properties

- `fieldsMatcher: MutableList<FieldMatcher>?` - List of field matchers to apply
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)
- `rangeMatcher: IntRange?` - Count constraint for the number of fields

### Methods

```mermaid
graph LR
    subgraph "FieldsMatcher Methods"
        FIELDS["fields(Collection)"]
        MT["matchType(MatchType)"]
        COUNT["count methods"]
        ADD["add methods"]
    end
    
    subgraph "Count Methods"
        C1["count(Int)"]
        C2["count(IntRange)"]
        C3["count(min, max)"]
        C4["countMin(Int)"]
        C5["countMax(Int)"]
    end
    
    subgraph "Add Methods"
        A1["add(FieldMatcher)"]
        A2["addForName(String)"]
        A3["addForType(String)"]
        A4["addForType(Class)"]
        A5["add(DSL)"]
    end
    
    COUNT --> C1
    COUNT --> C2
    COUNT --> C3
    COUNT --> C4
    COUNT --> C5
    
    ADD --> A1
    ADD --> A2
    ADD --> A3
    ADD --> A4
    ADD --> A5
```

**FieldsMatcher API**: The matcher provides fluent methods for setting fields, match type, and count constraints, along with convenience methods for adding individual field matchers.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:69-223]()

### Example Usage

```kotlin
// Match classes with at least 3 String fields
FieldsMatcher().apply {
    matchType = MatchType.Contains
    countMin(3)
    addForType("java.lang.String")
}

// Match classes with exactly 2 fields: one int and one String
FieldsMatcher().apply {
    count(2)
    matchType = MatchType.Equals
    addForType("int")
    addForType("java.lang.String")
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:69-212]()

## MethodsMatcher

`MethodsMatcher` matches collections of methods within a class, enabling queries based on method characteristics and quantity.

### Properties

- `methodsMatcher: MutableList<MethodMatcher>?` - List of method matchers
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)
- `rangeMatcher: IntRange?` - Count constraint for the number of methods

### Methods

Key methods include:
- `methods(Collection<MethodMatcher>)` - Set the list of method matchers
- `matchType(MatchType)` - Set the match type
- `count(...)` - Various overloads for count constraints (see FieldsMatcher pattern)
- `add(MethodMatcher)` - Add a method matcher
- `add(init: MethodMatcher.() -> Unit)` - DSL-style method matcher addition

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:68-178]()

### Example Usage

```kotlin
// Match classes containing methods that return void
MethodsMatcher().apply {
    countMin(1)
    add {
        returnType("void")
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:165-178]()

## ParametersMatcher

`ParametersMatcher` matches method parameter lists. Unlike other collection matchers, it **does not have a `matchType` property** because parameter order is significant in method signatures.

### Properties

- `paramsMatcher: MutableList<ParameterMatcher?>?` - List of parameter matchers (can include `null` for wildcard parameters)
- `rangeMatcher: IntRange?` - Count constraint for parameter count

**Note**: When using `params()` to specify a parameter list, the list length implicitly defines the expected parameter count.

### Methods

- `params(Collection<ParameterMatcher?>)` - Set parameter matchers (supports `null` for any-type matching)
- `count(...)` - Count constraint methods (same pattern as other matchers)
- `add(ParameterMatcher?)` - Add a parameter matcher
- `add(typeName: String, ...)` - Add parameter by type name
- `add(clazz: Class<*>)` - Add parameter by class
- `add(init: ParameterMatcher.() -> Unit)` - DSL-style addition

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:32-190]()

### Parameter Order Semantics

```mermaid
graph TD
    subgraph "Parameter List Matching"
        INPUT["params(list)"]
        
        subgraph "List with Nulls"
            L1["ParameterMatcher(int)"]
            L2["null (any type)"]
            L3["ParameterMatcher(String)"]
        end
        
        subgraph "Matched Method Signature"
            M1["int param1"]
            M2["<any type> param2"]
            M3["String param3"]
        end
        
        INPUT --> L1
        INPUT --> L2
        INPUT --> L3
        
        L1 -->|"position 0"| M1
        L2 -->|"position 1"| M2
        L3 -->|"position 2"| M3
    end
    
    NOTE["Note: Order matters!\nNo matchType property"]
```

**Parameter Position Matching**: Parameters are matched by their position in the list. Use `null` in the list to match any type at that position.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:53-62](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:145-149]()

### Example Usage

```kotlin
// Match methods with exactly 2 parameters: int and String
ParametersMatcher().apply {
    add("int")
    add("java.lang.String")
}

// Match methods with 3 parameters where first is int, last is String, middle is any
ParametersMatcher().apply {
    params(listOf(
        ParameterMatcher().type("int"),
        null,  // any type
        ParameterMatcher().type("java.lang.String")
    ))
}

// Match methods with at least 2 parameters
ParametersMatcher().apply {
    countMin(2)
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:145-190]()

## AnnotationsMatcher

`AnnotationsMatcher` matches collections of annotations on classes, methods, or fields.

### Properties

- `annotationsMatcher: MutableList<AnnotationMatcher>?` - List of annotation matchers
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)
- `rangeMatcher: IntRange?` - Count constraint for the number of annotations

### Methods

- `annotations(Collection<AnnotationMatcher>)` - Set annotation matchers
- `matchType(MatchType)` - Set match type
- `count(...)` - Count constraint methods
- `add(AnnotationMatcher)` - Add annotation matcher
- `add(init: AnnotationMatcher.() -> Unit)` - DSL-style addition

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:32-178]()

### Example Usage

```kotlin
// Match entities with @Deprecated annotation
AnnotationsMatcher().apply {
    add {
        type("java.lang.Deprecated")
    }
}

// Match entities with exactly 2 specific annotations
AnnotationsMatcher().apply {
    count(2)
    matchType = MatchType.Equals
    add { type("com.example.Annotation1") }
    add { type("com.example.Annotation2") }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:165-178]()

## AnnotationElementsMatcher

`AnnotationElementsMatcher` matches the elements (key-value pairs) within an annotation.

### Properties

- `elementsMatcher: MutableList<AnnotationElementMatcher>?` - List of element matchers
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)
- `rangeMatcher: IntRange?` - Count constraint for element count

### Methods

- `elements(Collection<AnnotationElementMatcher>)` - Set element matchers
- `elements(vararg AnnotationElementMatcher)` - Varargs alternative
- `matchType(MatchType)` - Set match type
- `count(...)` - Count constraint methods
- `add(AnnotationElementMatcher)` - Add element matcher
- `add(name: String, matcher: AnnotationEncodeValueMatcher?)` - Add by name and optional value matcher
- `add(init: AnnotationElementMatcher.() -> Unit)` - DSL-style addition

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementsMatcher.kt:33-208]()

### Example Usage

```kotlin
// Match annotations with a "value" element
AnnotationElementsMatcher().apply {
    add("value")
}

// Match annotations with exactly 2 elements: "name" and "version"
AnnotationElementsMatcher().apply {
    count(2)
    matchType = MatchType.Equals
    add("name")
    add("version")
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationElementsMatcher.kt:178-208]()

## InterfacesMatcher

`InterfacesMatcher` matches interfaces implemented by a class.

### Properties

- `interfacesMatcher: MutableList<ClassMatcher>?` - List of interface class matchers
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)
- `rangeMatcher: IntRange?` - Count constraint for interface count

### Methods

- `interfaces(Collection<ClassMatcher>)` - Set interface matchers
- `matchType(MatchType)` - Set match type
- `count(...)` - Count constraint methods
- `add(ClassMatcher)` - Add interface matcher
- `add(className: String, ...)` - Add by class name with match type
- `add(init: ClassMatcher.() -> Unit)` - DSL-style addition

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt:33-198]()

### Example Usage

```kotlin
// Match classes implementing Serializable
InterfacesMatcher().apply {
    add("java.io.Serializable")
}

// Match classes implementing exactly 2 interfaces
InterfacesMatcher().apply {
    count(2)
    matchType = MatchType.Equals
    add("com.example.Interface1")
    add("com.example.Interface2")
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt:166-198]()

## OpCodesMatcher

`OpCodesMatcher` matches bytecode instruction sequences within method implementations. This matcher is unique in that it operates on integer opcode values rather than complex matcher objects.

### Properties

- `opCodes: Collection<Int>?` - List of opcodes to match
- `matchType: OpCodeMatchType` - Matching strategy (default: `OpCodeMatchType.Contains`)
- `rangeMatcher: IntRange?` - Size constraint for opcode sequence length

**Note**: Uses `OpCodeMatchType` instead of `MatchType`.

### Methods

```mermaid
graph TB
    subgraph "OpCodesMatcher Methods"
        SET["Setting OpCodes"]
        MATCH["Match Type"]
        SIZE["Size Constraints"]
    end
    
    subgraph "OpCode Input Methods"
        OC1["opCodes(Collection<Int>)"]
        OC2["opCodes(Array<Int>)"]
        ON1["opNames(Collection<String>)"]
        ON2["opNames(Array<String>)"]
    end
    
    subgraph "Size Methods"
        S1["size(Int)"]
        S2["size(IntRange)"]
        S3["size(min, max)"]
        S4["sizeMin(Int)"]
        S5["sizeMax(Int)"]
    end
    
    SET --> OC1
    SET --> OC2
    SET --> ON1
    SET --> ON2
    
    SIZE --> S1
    SIZE --> S2
    SIZE --> S3
    SIZE --> S4
    SIZE --> S5
    
    MATCH --> MT["matchType(OpCodeMatchType)"]
```

**OpCodesMatcher API**: Supports both numeric opcodes and smali instruction names. The `OpCodeUtil` converts instruction names to opcodes.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt:32-233]()

### Example Usage

```kotlin
// Match methods containing specific opcodes
OpCodesMatcher().apply {
    opCodes(listOf(0x14, 0x6e, 0x0e))  // const-string, invoke-virtual, return-void
}

// Match using smali instruction names
OpCodesMatcher().apply {
    opNames(listOf("const-string", "invoke-virtual", "return-void"))
}

// Match methods with opcode sequence of specific length
OpCodesMatcher().apply {
    opNames(listOf("iget", "if-nez"))
    matchType = OpCodeMatchType.Contains
    size(10, 50)  // method must have 10-50 instructions
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/OpCodesMatcher.kt:112-232]()

## TargetElementTypesMatcher

`TargetElementTypesMatcher` matches the `@Target` annotation's element types, which specify where an annotation can be applied (e.g., TYPE, METHOD, FIELD).

### Properties

- `types: Collection<TargetElementType>?` - List of target element types
- `matchType: MatchType` - Matching strategy (default: `MatchType.Contains`)

**Note**: This matcher does **not** have a `rangeMatcher` property since the set of `TargetElementType` values is limited and predefined.

### Methods

- `types(Collection<TargetElementType>)` - Set target element types
- `types(vararg TargetElementType)` - Varargs alternative
- `matchType(MatchType)` - Set match type

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/TargetElementTypesMatcher.kt:32-104]()

### Example Usage

```kotlin
// Match annotations that can be applied to methods
TargetElementTypesMatcher().apply {
    types(TargetElementType.METHOD)
}

// Match annotations that can be applied to both types and fields
TargetElementTypesMatcher().apply {
    matchType = MatchType.Contains
    types(TargetElementType.TYPE, TargetElementType.FIELD)
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/base/TargetElementTypesMatcher.kt:77-104]()

## MatchType Enumeration Behavior

The `MatchType` enumeration defines how collection matchers compare the actual collection against the specified matchers. The behavior differs based on the chosen type:

```mermaid
graph TB
    subgraph "MatchType Comparison Logic"
        ACTUAL["Actual Collection:\n[A, B, C, D]"]
        MATCHER["Matcher Collection:\n[A, C]"]
        
        subgraph "MatchType.Contains"
            CON_RES["Result: MATCH\nActual contains all\nspecified elements"]
        end
        
        subgraph "MatchType.Equals"
            EQ_RES["Result: NO MATCH\nActual has extra\nelements B and D"]
        end
        
        subgraph "MatchType.StartsWith"
            START_RES["Result: NO MATCH\nActual does not\nstart with [A, C]"]
        end
        
        subgraph "MatchType.EndsWith"
            END_RES["Result: NO MATCH\nActual does not\nend with [A, C]"]
        end
        
        ACTUAL --> CON_RES
        MATCHER --> CON_RES
        
        ACTUAL --> EQ_RES
        MATCHER --> EQ_RES
        
        ACTUAL --> START_RES
        MATCHER --> START_RES
        
        ACTUAL --> END_RES
        MATCHER --> END_RES
    end
```

**MatchType Behavior**: Different match types enable various collection comparison strategies. `Contains` is the most commonly used default.

| MatchType | Behavior | Example |
|-----------|----------|---------|
| `Contains` | Actual collection must contain all specified matchers (default) | Matcher: `[A, B]`, Actual: `[A, B, C, D]` → MATCH |
| `Equals` | Actual collection must exactly match specified matchers | Matcher: `[A, B]`, Actual: `[A, B]` → MATCH; `[A, B, C]` → NO MATCH |
| `StartsWith` | Actual collection must start with specified matchers in order | Matcher: `[A, B]`, Actual: `[A, B, C, D]` → MATCH |
| `EndsWith` | Actual collection must end with specified matchers in order | Matcher: `[C, D]`, Actual: `[A, B, C, D]` → MATCH |

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:38-43](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:37-42]()

## Count Constraints with IntRange

All collection matchers support count constraints through the `IntRange` class. Count constraints are evaluated **before** element matching, serving as a pre-filter.

```mermaid
graph LR
    subgraph "Count Constraint Methods"
        C1["count(5)"]
        C2["count(IntRange(3, 7))"]
        C3["count(3, 7)"]
        C4["countMin(3)"]
        C5["countMax(7)"]
    end
    
    subgraph "IntRange Representation"
        IR1["IntRange(min=5, max=5)"]
        IR2["IntRange(min=3, max=7)"]
        IR3["IntRange(min=3, max=7)"]
        IR4["IntRange(min=3, max=MAX)"]
        IR5["IntRange(min=0, max=7)"]
    end
    
    C1 --> IR1
    C2 --> IR2
    C3 --> IR3
    C4 --> IR4
    C5 --> IR5
    
    IR1 -->|"filters"| RESULT["Matching Process"]
    IR2 -->|"filters"| RESULT
    IR3 -->|"filters"| RESULT
    IR4 -->|"filters"| RESULT
    IR5 -->|"filters"| RESULT
```

**Count Constraint Mapping**: Various convenience methods all map to `IntRange` instances with different min/max values.

### Count Constraint Evaluation Order

```mermaid
sequenceDiagram
    participant Query as Query Execution
    participant Count as Count Filter
    participant Match as Element Matching
    
    Query->>Count: Check collection size
    
    alt Size not in range
        Count-->>Query: Reject immediately
    else Size in range
        Count->>Match: Proceed to element matching
        Match->>Match: Apply matchType logic
        Match->>Match: Check each element matcher
        Match-->>Query: Return final result
    end
```

**Evaluation Order**: Count constraints are checked first for efficiency. If the count doesn't match, element matching is skipped.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:93-156](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:92-155]()

## FlatBuffers Serialization

All collection matchers implement the `innerBuild(FlatBufferBuilder)` method to serialize to FlatBuffers format for JNI transmission:

```mermaid
graph TB
    subgraph "Kotlin Collection Matcher"
        KM["FieldsMatcher"]
        KL["fieldsMatcher: List"]
        KMT["matchType: MatchType"]
        KR["rangeMatcher: IntRange"]
    end
    
    subgraph "Serialization Process"
        BUILD["innerBuild(fbb)"]
        ELEM["Serialize element list"]
        MT["Serialize matchType"]
        RANGE["Serialize IntRange"]
    end
    
    subgraph "FlatBuffers Schema"
        FB["InnerFieldsMatcher"]
        FBL["fields vector"]
        FBMT["matchType byte"]
        FBR["range_matcher"]
    end
    
    subgraph "C++ Native Code"
        CPP["FieldsMatcher"]
        CPPL["fields vector"]
        CPPMT["match_type"]
        CPPR["range_matcher"]
    end
    
    KM --> BUILD
    KL --> ELEM
    KMT --> MT
    KR --> RANGE
    
    BUILD --> FB
    ELEM --> FBL
    MT --> FBMT
    RANGE --> FBR
    
    FB --> CPP
    FBL --> CPPL
    FBMT --> CPPMT
    FBR --> CPPR
```

**Serialization Flow**: Collection matchers serialize their properties to FlatBuffers, which are then transmitted to C++ code via JNI.

### Serialization Implementation Pattern

Each collection matcher follows this pattern:

```kotlin
override fun innerBuild(fbb: FlatBufferBuilder): Int {
    val root = InnerXxxMatcher.createXxxMatcher(
        fbb,
        elementsMatcher?.map { it.build(fbb) }?.toIntArray()
            ?.let { fbb.createVectorOfTables(it) } ?: 0,
        matchType.value,
        rangeMatcher?.build(fbb) ?: 0
    )
    fbb.finish(root)
    return root
}
```

The pattern includes:
1. Serialize each element in the list by calling `build(fbb)`
2. Create a vector of serialized elements
3. Include `matchType.value` (byte representation)
4. Serialize `rangeMatcher` (if present)
5. Create the final matcher table with all components

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:231-241](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:187-197](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:198-207]()

## Usage Patterns and Best Practices

### Combining Count and Content Matching

```kotlin
// Find classes with exactly 5 fields, all of which are Strings
FieldsMatcher().apply {
    count(5)
    matchType = MatchType.Equals
    repeat(5) {
        addForType("java.lang.String")
    }
}

// Find classes with at least 2 methods that match specific criteria
MethodsMatcher().apply {
    countMin(2)
    matchType = MatchType.Contains
    add { returnType("void") }
    add { name("init", StringMatchType.Contains) }
}
```

### Using Null for Wildcard Parameters

```kotlin
// Match methods: methodName(int, <any>, String)
ParametersMatcher().apply {
    params(listOf(
        ParameterMatcher().type("int"),
        null,  // wildcard - matches any type
        ParameterMatcher().type("java.lang.String")
    ))
}
```

### DSL-Style Builder Pattern

All collection matchers support DSL-style addition of elements:

```kotlin
AnnotationsMatcher().apply {
    add {
        type("com.example.MyAnnotation")
        elements {
            add("value")
            add("name")
        }
    }
}

InterfacesMatcher().apply {
    add {
        className("com.example.MyInterface", StringMatchType.Equals)
        methods {
            countMin(1)
        }
    }
}
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:219-223](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:175-178](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/InterfacesMatcher.kt:195-198]()

## Summary

Collection Matchers provide a powerful and flexible system for matching groups of entities within DEX structures. Key characteristics:

- **Consistent API**: Most matchers share common patterns for setting match type, count constraints, and adding elements
- **Dual Constraints**: Support both count-based (via `IntRange`) and content-based (via element matchers) filtering
- **MatchType Flexibility**: Different comparison strategies (Contains, Equals, StartsWith, EndsWith) for various use cases
- **Position Semantics**: `ParametersMatcher` is unique in preserving parameter order without `matchType`
- **Efficient Serialization**: FlatBuffers encoding enables fast JNI transmission to C++ matching engine

For practical examples combining collection matchers with other query types, see [Basic Usage Examples](#5.2) and [Advanced Query Techniques](#5.3).

Sources: [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/FieldsMatcher.kt:1-242](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/MethodsMatcher.kt:1-198](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/ParametersMatcher.kt:1-208](), [dexkit/src/main/java/org/luckypray/dexkit/query/matchers/AnnotationsMatcher.kt:1-198]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit-android/proguard-rules.pro](dexkit-android/proguard-rules.pro)
- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt](dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt](dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt](dexkit/src/main/java/org/luckypray/dexkit/util/WeakCache.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt](dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



This document provides detailed API documentation for DexKit's data types and utility classes. It covers the result types returned by queries, wrapper classes for DEX elements, utility classes for reflection and type conversion, and collection types for managing results.

For information about executing queries, see [Query Reference](#6). For details on query matchers and search configuration, see [Matcher System](#3.3).

## Overview

The DexKit API consists of several categories of types:

| Category | Purpose | Key Classes |
|----------|---------|-------------|
| Result Data Types | Query results with lazy-loaded metadata | `ClassData`, `MethodData`, `FieldData` |
| Wrapper Classes | Lightweight DEX element descriptors | `DexClass`, `DexMethod`, `DexField` |
| Collection Types | Typed lists of results with utilities | `ClassDataList`, `MethodDataList`, `FieldDataList` |
| Utility Classes | Reflection, type conversion, caching | `InstanceUtil`, `DexSignUtil`, `OpCodeUtil`, `NativeReflect` |
| Annotation Types | Annotation metadata | `AnnotationData`, `UsingFieldData` |

## Type Hierarchy and Relationships

The following diagram shows the core data types and their relationships:

```mermaid
graph TB
    subgraph "Result Data Types"
        BaseData["BaseData<br/>(abstract base)"]
        ClassData["ClassData<br/>Class metadata"]
        MethodData["MethodData<br/>Method metadata"]
        FieldData["FieldData<br/>Field metadata"]
    end
    
    subgraph "Wrapper Classes"
        ISerializable["ISerializable<br/>(interface)"]
        DexClass["DexClass<br/>Class descriptor"]
        DexMethod["DexMethod<br/>Method descriptor"]
        DexField["DexField<br/>Field descriptor"]
    end
    
    subgraph "Collection Types"
        ClassDataList["ClassDataList<br/>List of ClassData"]
        MethodDataList["MethodDataList<br/>List of MethodData"]
        FieldDataList["FieldDataList<br/>List of FieldData"]
    end
    
    subgraph "Supporting Types"
        AnnotationData["AnnotationData<br/>Annotation metadata"]
        UsingFieldData["UsingFieldData<br/>Field usage info"]
    end
    
    BaseData --> ClassData
    BaseData --> MethodData
    BaseData --> FieldData
    
    ISerializable --> DexClass
    ISerializable --> DexMethod
    ISerializable --> DexField
    
    ClassData -.->|"contains"| DexClass
    MethodData -.->|"contains"| DexMethod
    FieldData -.->|"contains"| DexField
    
    ClassDataList -.->|"contains many"| ClassData
    MethodDataList -.->|"contains many"| MethodData
    FieldDataList -.->|"contains many"| FieldData
    
    ClassData -.->|"has"| AnnotationData
    MethodData -.->|"has"| AnnotationData
    FieldData -.->|"has"| AnnotationData
    
    MethodData -.->|"references"| UsingFieldData
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:1-286](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:1-348](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:1-216]()

## Result Data Types Architecture

Result data types (`ClassData`, `MethodData`, `FieldData`) are the primary objects returned by DexKit queries. They extend `BaseData` and provide:

- **Immutable Metadata**: Access flags, descriptors, DEX location
- **Lazy-Loaded Relationships**: Related classes, methods, fields loaded on demand
- **Reflection Integration**: Methods to load Java reflection objects from ClassLoader
- **Descriptor Conversion**: Conversion to/from wrapper types

```mermaid
graph LR
    subgraph "BaseData Properties"
        BD_bridge["DexKitBridge bridge"]
        BD_id["int id"]
        BD_dexId["int dexId"]
    end
    
    subgraph "ClassData"
        CD_modifiers["int modifiers"]
        CD_descriptor["String descriptor"]
        CD_sourceFile["String sourceFile"]
        CD_lazy_super["ClassData? superClass (lazy)"]
        CD_lazy_interfaces["ClassDataList interfaces (lazy)"]
        CD_lazy_methods["MethodDataList methods (lazy)"]
        CD_lazy_fields["FieldDataList fields (lazy)"]
        CD_lazy_annotations["List annotations (lazy)"]
    end
    
    subgraph "MethodData"
        MD_modifiers["int modifiers"]
        MD_descriptor["String descriptor"]
        MD_lazy_declaredClass["ClassData declaredClass (lazy)"]
        MD_lazy_returnType["ClassData returnType (lazy)"]
        MD_lazy_paramTypes["ClassDataList paramTypes (lazy)"]
        MD_lazy_annotations["List annotations (lazy)"]
        MD_lazy_callers["MethodDataList callers (lazy)"]
        MD_lazy_invokes["MethodDataList invokes (lazy)"]
        MD_lazy_opCodes["List opCodes (lazy)"]
        MD_lazy_strings["List usingStrings (lazy)"]
        MD_lazy_fields["List usingFields (lazy)"]
    end
    
    subgraph "FieldData"
        FD_modifiers["int modifiers"]
        FD_descriptor["String descriptor"]
        FD_lazy_declaredClass["ClassData declaredClass (lazy)"]
        FD_lazy_type["ClassData type (lazy)"]
        FD_lazy_annotations["List annotations (lazy)"]
        FD_lazy_readers["MethodDataList readers (lazy)"]
        FD_lazy_writers["MethodDataList writers (lazy)"]
    end
    
    BD_bridge --> CD_modifiers
    BD_bridge --> MD_modifiers
    BD_bridge --> FD_modifiers
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/result/base/BaseData.kt](), [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-73](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-74](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-54]()

### Common Properties Across Result Types

All result data types share common properties and patterns:

| Property/Method | ClassData | MethodData | FieldData | Description |
|-----------------|-----------|------------|-----------|-------------|
| `descriptor` | ✓ | ✓ | ✓ | DEX descriptor string (e.g., `Lcom/example/MyClass;`) |
| `modifiers` | ✓ | ✓ | ✓ | Access flags (public, static, final, etc.) |
| `declaredClass` | N/A | ✓ (lazy) | ✓ (lazy) | Class that declares this member |
| `annotations` | ✓ (lazy) | ✓ (lazy) | ✓ (lazy) | Annotations declared on this element |
| `getInstance()` | ✓ | ✓ | ✓ | Load Java reflection object from ClassLoader |
| `toDex*()` | ✓ | ✓ | ✓ | Convert to wrapper type (DexClass, DexMethod, DexField) |

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:163-165](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:196-198](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:123-125]()

## Wrapper Classes

Wrapper classes (`DexClass`, `DexMethod`, `DexField`) are lightweight, serializable representations of DEX elements. Unlike result data types, they:

- Do not require a `DexKitBridge` instance
- Are constructible from descriptors or reflection objects
- Implement `ISerializable` for easy serialization
- Provide type signature conversion utilities

```mermaid
graph TB
    subgraph "ISerializable Interface"
        IS_serialize["serialize(): String"]
        IS_deserialize["deserialize(String): ISerializable"]
    end
    
    subgraph "DexClass Implementation"
        DC_typeName["String typeName"]
        DC_className["String className"]
        DC_simpleName["String simpleName"]
        DC_isArray["Boolean isArray"]
        DC_getInstance["getInstance(ClassLoader): Class"]
    end
    
    subgraph "DexMethod Implementation"
        DM_className["String className"]
        DM_name["String name"]
        DM_paramTypeNames["List paramTypeNames"]
        DM_returnTypeName["String returnTypeName"]
        DM_methodSign["String methodSign"]
        DM_isConstructor["Boolean isConstructor"]
        DM_isStaticInitializer["Boolean isStaticInitializer"]
        DM_getMethodInstance["getMethodInstance(ClassLoader): Method"]
        DM_getConstructorInstance["getConstructorInstance(ClassLoader): Constructor"]
    end
    
    subgraph "DexField Implementation"
        DF_className["String className"]
        DF_name["String name"]
        DF_typeName["String typeName"]
        DF_typeSign["String typeSign"]
        DF_getFieldInstance["getFieldInstance(ClassLoader): Field"]
    end
    
    IS_serialize --> DC_typeName
    IS_serialize --> DM_className
    IS_serialize --> DF_className
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexClass.kt:1-93](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:1-185](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt:1-126](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/ISerializable.kt:1-49]()

### Descriptor Format Examples

Each wrapper class uses a specific descriptor format:

| Type | Format | Example |
|------|--------|---------|
| **DexClass** | Type descriptor | `Ljava/lang/String;` |
| **DexMethod** | Class→Method(Params)Return | `Ljava/lang/String;->substring(I)Ljava/lang/String;` |
| **DexField** | Class→Field:Type | `Ljava/lang/String;->value:[B` |

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexMethod.kt:92-103](), [dexkit/src/main/java/org/luckypray/dexkit/wrap/DexField.kt:65-74]()

## Utility Classes

### InstanceUtil

`InstanceUtil` provides methods to load Java reflection objects (`Class`, `Method`, `Constructor`, `Field`) from a `ClassLoader` using DexKit's descriptor formats. It handles:

- Primitive type mapping
- Array type resolution
- Superclass traversal for inherited members
- Fallback to native reflection when necessary

```mermaid
graph LR
    subgraph "InstanceUtil Methods"
        getClassInstance["getClassInstance(ClassLoader, String): Class"]
        getMethodInstance["getMethodInstance(ClassLoader, DexMethod): Method"]
        getConstructorInstance["getConstructorInstance(ClassLoader, DexMethod): Constructor"]
        getFieldInstance["getFieldInstance(ClassLoader, DexField): Field"]
    end
    
    subgraph "Internal Helpers"
        resolveParamTypes["resolveParamTypesOrNull()"]
        getDeclaredMethodOrNull["getDeclaredMethodOrNull()"]
        getDeclaredCtorOrNull["getDeclaredCtorOrNull()"]
        getDeclaredFieldOrNull["getDeclaredFieldOrNull()"]
    end
    
    subgraph "Fallback Mechanisms"
        iterate["Iterate declaredMethods/Fields"]
        NativeReflect["NativeReflect lookup"]
    end
    
    getMethodInstance --> resolveParamTypes
    resolveParamTypes --> getDeclaredMethodOrNull
    getDeclaredMethodOrNull -.->|"if fails"| iterate
    iterate -.->|"if fails"| NativeReflect
```

**Key Methods**:

- `getClassInstance(classLoader: ClassLoader, typeName: String): Class<*>` - Load class by type name, handles arrays and primitives [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:56-75]()
- `getMethodInstance(classLoader: ClassLoader, dexMethod: DexMethod, isStatic: Boolean?): Method` - Load method, searches superclass chain [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:209-267]()
- `getFieldInstance(classLoader: ClassLoader, dexField: DexField, isStatic: Boolean?): Field` - Load field, searches superclass chain [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:120-168]()

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/util/InstanceUtil.kt:35-269]()

### OpCodeUtil

`OpCodeUtil` provides bidirectional conversion between DEX opcodes (0-255) and their smali instruction names.

**Key Methods**:

- `getOpFormat(opcode: Int): String` - Convert opcode to smali instruction name (e.g., `0x6E` → `"invoke-virtual"`) [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt:300-306]()
- `getOpCode(opFormat: String): Int` - Convert smali instruction to opcode (e.g., `"invoke-virtual"` → `0x6E`) [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt:316-319]()

**Usage Example**:

```kotlin
val opcodes = methodData.opCodes  // List<Int>
val instructions = opcodes.map { OpCodeUtil.getOpFormat(it) }
// ["const-string", "invoke-virtual", "return-void"]
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/util/OpCodeUtil.kt:25-320]()

### NativeReflect

`NativeReflect` provides native-level reflection capabilities to access members that may be hidden by Java's reflection API restrictions. Used as a fallback when standard reflection fails.

**Key Methods**:

- `getReflectedField(declaringClass: Class<*>, name: String, jniSig: String, isStatic: Boolean?): Field?` - Native field lookup by JNI signature [dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt:25-31]()
- `getReflectedMethod(declaringClass: Class<*>, name: String, jniSig: String, isStatic: Boolean?): Member?` - Native method/constructor lookup [dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt:50-56]()

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/util/NativeReflect.kt:1-57]()

## Data Flow: From Native to User Code

The following diagram illustrates how data flows from native query results to usable objects in user code:

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Bridge as "DexKitBridge"
    participant Native as "Native Layer"
    participant Result as "MethodData"
    participant Util as "InstanceUtil"
    participant CL as "ClassLoader"
    
    User->>Bridge: "findMethod { ... }"
    Bridge->>Native: "nativeFindMethod(query)"
    Native-->>Bridge: "ByteArray (FlatBuffer)"
    Bridge->>Bridge: "Deserialize to InnerMethodMeta"
    Bridge->>Result: "MethodData.from(bridge, meta)"
    Result-->>User: "MethodDataList"
    
    Note over Result: "Lazy properties not loaded yet"
    
    User->>Result: "methodData.declaredClass"
    Result->>Bridge: "bridge.getTypeByIds(encodeId)"
    Bridge->>Native: "nativeGetClassByIds([id])"
    Native-->>Bridge: "ByteArray (FlatBuffer)"
    Bridge-->>Result: "ClassData"
    Result-->>User: "ClassData"
    
    User->>Result: "methodData.getMethodInstance(cl)"
    Result->>Util: "InstanceUtil.getMethodInstance(cl, dexMethod)"
    Util->>CL: "classLoader.loadClass(className)"
    CL-->>Util: "Class"
    Util->>Util: "class.getDeclaredMethod(name, params)"
    Util-->>Result: "Method"
    Result-->>User: "Method (Java reflection)"
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:414-423](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:54-73](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:160-162]()

## Collection Types

DexKit provides specialized collection types for managing query results:

| Type | Element Type | Key Features |
|------|--------------|--------------|
| `ClassDataList` | `ClassData` | Extends `ArrayList<ClassData>` |
| `MethodDataList` | `MethodData` | Extends `ArrayList<MethodData>` |
| `FieldDataList` | `FieldData` | Extends `ArrayList<FieldData>` |

These collections are automatically sorted by descriptor after deserialization from native results [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:406-407]().

For detailed API reference on collection methods and utilities, see [Data Collections](#7.2).

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:399-438]()

## Type Conversion Patterns

DexKit supports multiple type conversion patterns:

```mermaid
graph TB
    subgraph "Java Reflection"
        Class["Class<?>"]
        Method["Method"]
        Constructor["Constructor<?>"]
        Field["Field"]
    end
    
    subgraph "Wrapper Types"
        DexClass_wrap["DexClass"]
        DexMethod_wrap["DexMethod"]
        DexField_wrap["DexField"]
    end
    
    subgraph "Result Types"
        ClassData_res["ClassData"]
        MethodData_res["MethodData"]
        FieldData_res["FieldData"]
    end
    
    subgraph "String Descriptors"
        ClassDesc["'Lcom/example/MyClass;'"]
        MethodDesc["'Lcom/example/MyClass;->method()V'"]
        FieldDesc["'Lcom/example/MyClass;->field:I'"]
    end
    
    Class -->|"DexClass(clazz)"| DexClass_wrap
    Method -->|"DexMethod(method)"| DexMethod_wrap
    Field -->|"DexField(field)"| DexField_wrap
    
    DexClass_wrap -->|"getInstance(cl)"| Class
    DexMethod_wrap -->|"getMethodInstance(cl)"| Method
    DexField_wrap -->|"getFieldInstance(cl)"| Field
    
    ClassData_res -->|"toDexType()"| DexClass_wrap
    MethodData_res -->|"toDexMethod()"| DexMethod_wrap
    FieldData_res -->|"toDexField()"| DexField_wrap
    
    ClassData_res -->|"getInstance(cl)"| Class
    MethodData_res -->|"getMethodInstance(cl)"| Method
    FieldData_res -->|"getFieldInstance(cl)"| Field
    
    ClassDesc -->|"DexClass(desc)"| DexClass_wrap
    MethodDesc -->|"DexMethod(desc)"| DexMethod_wrap
    FieldDesc -->|"DexField(desc)"| DexField_wrap
    
    DexClass_wrap -->|"toString()"| ClassDesc
    DexMethod_wrap -->|"toString()"| MethodDesc
    DexField_wrap -->|"toString()"| FieldDesc
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:205-213](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:314-322](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:185-193]()

## Memory and Lifecycle

Result data types hold references to their parent `DexKitBridge` instance to enable lazy loading. Important considerations:

1. **Bridge Lifecycle**: Result objects remain valid only while their parent `DexKitBridge` is open [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:86-92]()
2. **Lazy Loading**: Accessing lazy properties after bridge closure throws `IllegalStateException` [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:54-60]()
3. **Caching**: Lazy properties are cached within result objects, subsequent access is free
4. **Serialization**: Wrapper types can be serialized/deserialized without bridge dependency

**Best Practice**:

```kotlin
DexKitBridge.create(apkPath).use { bridge ->
    val methods = bridge.findMethod { /* ... */ }
    
    // Pre-load needed relationships before bridge closes
    methods.forEach { method ->
        method.declaredClass  // Loads ClassData
        method.paramTypes     // Loads parameter ClassData
        method.callers        // Loads caller MethodData
    }
    
    // Safe to use after bridge closes, since loaded
} // Bridge auto-closed here

// methods still usable, but can't load new lazy properties
```

**Sources**: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:50-96](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:160-162]()

---

# Page: Result Data Types

# Result Data Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



This document provides comprehensive reference documentation for the core result data types returned by DexKit queries. These data types represent parsed DEX entities (classes, methods, fields) with rich metadata and cross-reference capabilities. For information about result collections and data manipulation, see [Data Collections](#7.2).

## Core Result Data Types

DexKit returns three primary result data types from queries, all extending a common `BaseData` foundation that provides unique identification and bridge connectivity.

### Result Type Hierarchy

```mermaid
graph TB
    BaseData["BaseData"]
    ClassData["ClassData"]
    MethodData["MethodData"]
    FieldData["FieldData"]
    AnnotationData["AnnotationData"]
    AnnotationElementData["AnnotationElementData"]
    AnnotationEncodeValue["AnnotationEncodeValue"]
    AnnotationEncodeArrayData["AnnotationEncodeArrayData"]
    
    BaseData --> ClassData
    BaseData --> MethodData  
    BaseData --> FieldData
    BaseData --> AnnotationData
    BaseData --> AnnotationElementData
    BaseData --> AnnotationEncodeArrayData
    
    AnnotationData --> AnnotationElementData
    AnnotationElementData --> AnnotationEncodeValue
    AnnotationEncodeValue --> AnnotationEncodeArrayData
    
    ClassData --> AnnotationData
    MethodData --> AnnotationData
    FieldData --> AnnotationData
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/base/BaseData.kt](), [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-46](), [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-45](), [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-42]()

### BaseData Foundation

All result data types inherit from `BaseData`, which provides:

| Property | Type | Description |
|----------|------|-------------|
| `bridge` | `DexKitBridge` | Reference to the source bridge instance |
| `id` | `Int` | Unique identifier within the DEX file |
| `dexId` | `Int` | DEX file identifier for multi-DEX scenarios |

The `BaseData` class provides the `getEncodeId()` method for internal bridge operations and ensures all result types maintain connectivity to their source context.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/base/BaseData.kt]()

### ClassData

`ClassData` represents parsed class information with comprehensive metadata and relationship navigation capabilities.

#### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `name` | `String` | Full class name (e.g., `java.lang.String`) |
| `simpleName` | `String` | Simple class name (e.g., `String`) |
| `descriptor` | `String` | DEX descriptor format |
| `modifiers` | `Int` | Access flags and modifiers |
| `sourceFile` | `String` | Source file name if available |
| `isArray` | `Boolean` | Whether this represents an array type |

#### Relationship Navigation

```mermaid
graph LR
    ClassData["ClassData"]
    SuperClass["superClass: ClassData?"]
    Interfaces["interfaces: ClassDataList"]
    Methods["methods: MethodDataList"] 
    Fields["fields: FieldDataList"]
    Annotations["annotations: List<AnnotationData>"]
    
    ClassData --> SuperClass
    ClassData --> Interfaces
    ClassData --> Methods
    ClassData --> Fields
    ClassData --> Annotations
```

#### Reflection Integration

`ClassData` provides seamless integration with Java reflection:

- `getInstance(classLoader: ClassLoader): Class<*>` - Load the actual class
- `getSuperClassInstance(classLoader: ClassLoader): Class<*>?` - Load superclass
- `getInterfaceInstances(classLoader: ClassLoader): List<Class<*>>` - Load interfaces

#### Query Capabilities

`ClassData` supports nested searches within the class scope:
- `findMethod(init: FindMethod.() -> Unit): MethodDataList`
- `findField(init: FindField.() -> Unit): FieldDataList`

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt:35-286]()

### MethodData

`MethodData` provides detailed method information including bytecode analysis and call relationships.

#### Method Identification

| Property | Type | Description |
|----------|------|-------------|
| `methodSign` | `String` | Complete method signature |
| `className` | `String` | Declaring class name |
| `methodName` / `name` | `String` | Method name |
| `descriptor` | `String` | Method descriptor |
| `modifiers` | `Int` | Access flags including custom `ACC_DECLARED_SYNCHRONIZED` |

#### Method Type Classification

```mermaid
graph TB
    MethodData["MethodData"]
    IsConstructor["isConstructor: Boolean"]
    IsStaticInitializer["isStaticInitializer: Boolean"] 
    IsMethod["isMethod: Boolean"]
    
    MethodData --> IsConstructor
    MethodData --> IsStaticInitializer
    MethodData --> IsMethod
    
    IsConstructor -->|"name == '<init>'"| Constructor["Constructor Method"]
    IsStaticInitializer -->|"name == '<clinit>'"| StaticInit["Static Initializer"]
    IsMethod -->|"normal method"| NormalMethod["Regular Method"]
```

#### Parameter and Return Type Information

| Property | Type | Description |
|----------|------|-------------|
| `paramTypeNames` | `List<String>` | Parameter type names |
| `paramCount` | `Int` | Number of parameters |
| `returnTypeName` | `String` | Return type name |
| `paramTypes` | `ClassDataList` | Parameter type `ClassData` objects |
| `returnType` | `ClassData?` | Return type `ClassData` |
| `paramNames` | `List<String?>?` | Parameter names if available |

#### Bytecode and Usage Analysis

`MethodData` provides rich bytecode analysis capabilities:

| Property | Type | Description |
|----------|------|-------------|
| `opCodes` | `List<Int>` | Raw opcodes (0-255 range) |
| `opNames` | `List<String>` | Smali instruction names |
| `callers` | `MethodDataList` | Methods that call this method |
| `invokes` | `MethodDataList` | Methods called by this method |
| `usingStrings` | `List<String>` | String literals used in method |
| `usingFields` | `List<UsingFieldData>` | Fields accessed by method |

#### Annotation Support

Methods support both direct annotations and parameter annotations:
- `annotations: List<AnnotationData>` - Method-level annotations
- `paramAnnotations: List<List<AnnotationData>>` - Per-parameter annotations

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt:36-344]()

### FieldData

`FieldData` represents field metadata with access pattern analysis.

#### Core Properties

| Property | Type | Description |
|----------|------|-------------|
| `fieldName` / `name` | `String` | Field name |
| `className` | `String` | Declaring class name |
| `typeName` | `String` | Field type name |
| `typeSign` | `String` | Type signature |
| `descriptor` | `String` | Field descriptor |
| `modifiers` | `Int` | Access flags |

#### Relationships and Usage

```mermaid
graph TB
    FieldData["FieldData"]
    DeclaredClass["declaredClass: ClassData"]
    Type["type: ClassData"]
    Readers["readers: MethodDataList"]
    Writers["writers: MethodDataList"]
    Annotations["annotations: List<AnnotationData>"]
    
    FieldData --> DeclaredClass
    FieldData --> Type
    FieldData --> Readers
    FieldData --> Writers
    FieldData --> Annotations
    
    Readers --> ReadAccess["iget-*, sget-* instructions"]
    Writers --> WriteAccess["iput-*, sput-* instructions"]
```

The `readers` and `writers` properties provide valuable insight into field usage patterns by tracking which methods access the field through specific bytecode instructions.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt:34-216]()

## Annotation Data Types

DexKit provides comprehensive annotation parsing with support for complex nested structures and all annotation value types.

### Annotation Structure Hierarchy

```mermaid
graph TB
    AnnotationData["AnnotationData"]
    AnnotationElementData["AnnotationElementData"]
    AnnotationEncodeValue["AnnotationEncodeValue"]
    AnnotationEncodeArrayData["AnnotationEncodeArrayData"]
    
    AnnotationData -->|"elements: List"| AnnotationElementData
    AnnotationElementData -->|"value"| AnnotationEncodeValue
    AnnotationEncodeValue -->|"ArrayValue type"| AnnotationEncodeArrayData
    AnnotationEncodeArrayData -->|"values: List"| AnnotationEncodeValue
    
    AnnotationEncodeValue -->|"TypeValue"| ClassData
    AnnotationEncodeValue -->|"MethodValue"| MethodData
    AnnotationEncodeValue -->|"EnumValue"| FieldData
    AnnotationEncodeValue -->|"AnnotationValue"| AnnotationData
```

### AnnotationData

`AnnotationData` represents a complete annotation instance:

| Property | Type | Description |
|----------|------|-------------|
| `typeDescriptor` | `String` | Annotation type descriptor |
| `typeName` | `String` | Annotation type name |
| `visibility` | `AnnotationVisibilityType?` | Visibility scope |
| `elements` | `List<AnnotationElementData>` | Annotation elements |

### AnnotationEncodeValue

`AnnotationEncodeValue` handles the complex type system of annotation values, supporting all possible annotation value types:

#### Supported Value Types

| Type | Accessor Method | Description |
|------|----------------|-------------|
| `ByteValue` | `byteValue()` | Byte primitive |
| `ShortValue` | `shortValue()` | Short primitive |
| `CharValue` | `charValue()` | Character primitive |
| `IntValue` | `intValue()` | Integer primitive |
| `LongValue` | `longValue()` | Long primitive |
| `FloatValue` | `floatValue()` | Float primitive |
| `DoubleValue` | `doubleValue()` | Double primitive |
| `BoolValue` | `boolValue()` | Boolean primitive |
| `StringValue` | `stringValue()` | String literal |
| `TypeValue` | `typeValue()` | Class reference |
| `MethodValue` | `methodValue()` | Method reference |
| `EnumValue` | `enumValue()` | Enum constant |
| `ArrayValue` | `arrayValue()` | Array of values |
| `AnnotationValue` | `annotationValue()` | Nested annotation |
| `NullValue` | `isNullValue()` | Null value |

The class provides a generic `numberValue()` method for numeric types and proper type checking before value extraction.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationData.kt:33-79](), [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationEncodeValue.kt:45-209](), [dexkit/src/main/java/org/luckypray/dexkit/result/AnnotationElementData.kt:31-58]()

## Data Relationships and Bridge Integration

Result data types maintain strong connectivity through the `DexKitBridge`, enabling efficient cross-reference navigation and lazy-loaded relationships.

### Bridge Integration Pattern

```mermaid
sequenceDiagram
    participant Query as "Query Object"
    participant Bridge as "DexKitBridge" 
    participant Native as "Native Engine"
    participant Result as "Result Data"
    
    Query->>Bridge: "findMethod/findClass/findField"
    Bridge->>Native: "FlatBuffer serialized query"
    Native->>Bridge: "FlatBuffer serialized results"
    Bridge->>Result: "MethodData.from(bridge, meta)"
    Result->>Bridge: "Lazy property access"
    Bridge->>Native: "Additional metadata requests"
    Native->>Result: "Related data (annotations, etc.)"
```

### Cross-Reference Navigation

All result types support efficient navigation through relationships:

- **ClassData** → methods, fields, superclass, interfaces
- **MethodData** → declaring class, parameter types, return type, callers, invokes
- **FieldData** → declaring class, type, readers, writers

These relationships are implemented as lazy properties that query the bridge on first access, providing efficient memory usage while maintaining comprehensive navigation capabilities.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt:440-590]()

---

# Page: Data Collections

# Data Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt](dexkit/src/main/java/org/luckypray/dexkit/DexKitBridge.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/ClassData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/FieldData.kt)
- [dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt](dexkit/src/main/java/org/luckypray/dexkit/result/MethodData.kt)
- [main/src/main/java/Main.kt](main/src/main/java/Main.kt)

</details>



This document covers the specialized collection classes used to wrap and manipulate query results in DexKit. These collections extend standard `ArrayList` functionality with query-specific operations, element extraction methods, and query chaining capabilities.

For information about the underlying data types contained in these collections, see [Result Data Types](#7.1). For details about the query system that produces these collections, see [Query System](#3.2).

## Collection Class Hierarchy

DexKit provides three specialized collection types that extend a common base class to handle query results with additional functionality beyond standard lists.

**Collection Class Hierarchy**
```mermaid
classDiagram
    class ArrayList~T~ {
        +add(T) boolean
        +get(int) T
        +size() int
        +isEmpty() boolean
    }
    
    class IQuery {
        <<interface>>
    }
    
    class BaseDataList~T~ {
        <<abstract>>
        +firstOrNull() T?
        +firstOrNull(predicate) T?
        +first() T
        +first(predicate) T
        +firstOrThrow(exceptionSupplier) T
        +singleOrNull() T?
        +singleOrNull(predicate) T?
        +single() T
        +single(predicate) T
        +singleOrThrow(exceptionSupplier) T
    }
    
    class ClassDataList {
        +findClass(FindClass) ClassDataList
        +findClass(init) ClassDataList
        +findMethod(FindMethod) MethodDataList
        +findField(FindField) FieldDataList
    }
    
    class MethodDataList {
        +findMethod(FindMethod) MethodDataList
    }
    
    class FieldDataList {
        +findField(FindField) FieldDataList
    }
    
    ArrayList~T~ <|-- BaseDataList~T~
    IQuery <|.. BaseDataList~T~
    BaseDataList~ClassData~ <|-- ClassDataList
    BaseDataList~MethodData~ <|-- MethodDataList
    BaseDataList~FieldData~ <|-- FieldDataList
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:34-307]()

## Element Extraction Methods

The `BaseDataList` class provides robust element extraction methods that handle common scenarios when working with query results. These methods include safe null-returning variants and strict exception-throwing variants.

| Method Pattern | Safe Variant | Strict Variant | Exception Variant |
|---|---|---|---|
| **First Element** | `firstOrNull()` | `first()` | `firstOrThrow(supplier)` |
| **First Matching** | `firstOrNull(predicate)` | `first(predicate)` | - |
| **Single Element** | `singleOrNull()` | `single()` | `singleOrThrow(supplier)` |
| **Single Matching** | `singleOrNull(predicate)` | `single(predicate)` | - |

**Element Extraction Behavior**
```mermaid
graph TD
    subgraph "First Methods"
        firstOrNull["firstOrNull()"]
        first["first()"]
        firstResult["Returns first element"]
        firstNull["Returns null"]
        firstError["Throws error"]
    end
    
    subgraph "Single Methods"
        singleOrNull["singleOrNull()"]
        single["single()"]
        singleResult["Returns element"]
        singleNull["Returns null"]
        singleNoResult["Throws NoResultException"]
        singleNonUnique["Throws NonUniqueResultException"]
    end
    
    subgraph "List States"
        emptyList["Empty List"]
        singleItem["Single Item"]
        multipleItems["Multiple Items"]
        duplicateItems["Duplicate Items"]
    end
    
    emptyList --> firstOrNull
    emptyList --> first
    emptyList --> singleOrNull
    emptyList --> single
    
    singleItem --> firstOrNull
    singleItem --> first
    singleItem --> singleOrNull
    singleItem --> single
    
    multipleItems --> firstOrNull
    multipleItems --> first
    multipleItems --> singleOrNull
    multipleItems --> single
    
    duplicateItems --> singleOrNull
    duplicateItems --> single
    
    firstOrNull --> firstResult
    first --> firstResult
    singleOrNull --> singleResult
    single --> singleResult
    
    firstOrNull --> firstNull
    first --> firstError
    singleOrNull --> singleNull
    single --> singleNoResult
    
    singleOrNull --> singleNull
    single --> singleNonUnique
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:39-173]()

## Query Chaining Capabilities

Each collection type supports query chaining, allowing developers to perform additional searches within the current result set. This enables powerful filtering and refinement workflows.

**Query Chaining Flow**
```mermaid
graph LR
    subgraph "ClassDataList Operations"
        classDataList["ClassDataList"]
        findClassOp["findClass(FindClass)"]
        findMethodOp["findMethod(FindMethod)"]
        findFieldOp["findField(FindField)"]
        
        classDataList --> findClassOp
        classDataList --> findMethodOp
        classDataList --> findFieldOp
    end
    
    subgraph "MethodDataList Operations"
        methodDataList["MethodDataList"]
        findMethodOp2["findMethod(FindMethod)"]
        
        methodDataList --> findMethodOp2
    end
    
    subgraph "FieldDataList Operations"
        fieldDataList["FieldDataList"]
        findFieldOp2["findField(FindField)"]
        
        fieldDataList --> findFieldOp2
    end
    
    findClassOp --> classDataList
    findMethodOp --> methodDataList
    findFieldOp --> fieldDataList
    findMethodOp2 --> methodDataList
    findFieldOp2 --> fieldDataList
    
    subgraph "Query Objects"
        findClassQuery["FindClass"]
        findMethodQuery["FindMethod"]
        findFieldQuery["FindField"]
    end
    
    findClassOp -.-> findClassQuery
    findMethodOp -.-> findMethodQuery
    findFieldOp -.-> findFieldQuery
    findMethodOp2 -.-> findMethodQuery
    findFieldOp2 -.-> findFieldQuery
```

The chaining mechanism works by:

1. **Setting Search Scope**: Each `find*` method calls the appropriate `searchIn*` method on the query object to limit the search scope to the current collection
2. **Bridge Access**: The first element's `getBridge()` method provides access to the `DexKitBridge` instance
3. **Delegated Execution**: The actual query execution is delegated to the bridge's corresponding `find*` method

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:189-306]()

## Exception Handling

The collection classes integrate with DexKit's exception system to provide clear feedback about query results and element extraction operations.

| Exception Type | Trigger Condition | Example Methods |
|---|---|---|
| `NoResultException` | Empty result set when expecting elements | `single()`, `single(predicate)` |
| `NonUniqueResultException` | Multiple distinct elements when expecting unique result | `single()`, `single(predicate)` |
| Generic `error()` | Empty list when accessing first element | `first()`, `first(predicate)` |

**Exception Handling in Single Methods**
```mermaid
graph TD
    singleCall["single() called"]
    checkSize["Check list size"]
    isEmpty["size == 0"]
    hasOne["size == 1"]
    hasMultiple["size > 1"]
    
    checkDuplicates["Check for duplicates"]
    allSame["All elements equal"]
    hasDifferent["Has different elements"]
    
    returnElement["Return first element"]
    noResultEx["Throw NoResultException"]
    nonUniqueEx["Throw NonUniqueResultException"]
    
    singleCall --> checkSize
    checkSize --> isEmpty
    checkSize --> hasOne
    checkSize --> hasMultiple
    
    isEmpty --> noResultEx
    hasOne --> returnElement
    hasMultiple --> checkDuplicates
    
    checkDuplicates --> allSame
    checkDuplicates --> hasDifferent
    
    allSame --> returnElement
    hasDifferent --> nonUniqueEx
```

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:136-164](), [dexkit/src/main/java/org/luckypray/dexkit/exceptions/NoResultException.kt:1-16](), [dexkit/src/main/java/org/luckypray/dexkit/exceptions/NonUniqueResultException.kt:1-21]()

## Inline Function Support

All collection types provide inline function overloads for query methods, enabling concise DSL-style syntax without the overhead of lambda objects.

```kotlin
// Standard object-based approach
val findClass = FindClass().apply {
    className = "com.example.Target"
}
val results = classDataList.findClass(findClass)

// Inline DSL approach  
val results = classDataList.findClass {
    className = "com.example.Target"
}
```

The inline functions use the `@kotlin.internal.InlineOnly` annotation and follow the pattern of creating a new query object, applying the initialization lambda, and passing it to the main query method.

Sources: [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:199-202](), [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:222-225](), [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:244-247](), [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:274-277](), [dexkit/src/main/java/org/luckypray/dexkit/result/DataCollections.kt:303-306]()