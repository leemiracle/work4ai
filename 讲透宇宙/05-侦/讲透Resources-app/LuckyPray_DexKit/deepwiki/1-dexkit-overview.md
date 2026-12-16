<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 1 DexKit Overview · fetched 2026-11-16 -->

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

