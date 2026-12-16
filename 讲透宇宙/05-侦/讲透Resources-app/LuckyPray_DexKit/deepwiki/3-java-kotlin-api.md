<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 3 Java/Kotlin API · fetched 2026-11-16 -->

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

