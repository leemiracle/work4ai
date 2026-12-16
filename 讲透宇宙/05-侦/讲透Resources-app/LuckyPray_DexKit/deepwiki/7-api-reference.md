<!-- source: DeepWiki mcp.deepwiki.com · repo LuckyPray/DexKit · page 7 API Reference · fetched 2026-11-16 -->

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

