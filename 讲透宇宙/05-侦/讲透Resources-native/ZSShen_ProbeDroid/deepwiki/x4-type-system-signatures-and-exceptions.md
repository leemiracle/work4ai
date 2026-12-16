<!-- source: DeepWiki mcp.deepwiki.com · repo ZSShen/ProbeDroid · extra page Type System, Signatures and Exceptions · fetched 2026-11-16 -->

# Type System, Signatures and Exceptions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [engine/jni/java_type.cc](engine/jni/java_type.cc)
- [engine/jni/java_type.h](engine/jni/java_type.h)
- [engine/jni/jni_except-inl.h](engine/jni/jni_except-inl.h)
- [engine/jni/jni_except.h](engine/jni/jni_except.h)
- [engine/jni/signature.cc](engine/jni/signature.cc)
- [engine/jni/signature.h](engine/jni/signature.h)

</details>



## Purpose and Scope
This section details ProbeDroid's native type system representation, method signature parsing, primitive wrapper caching mechanisms, and JNI exception handling routines. These components provide the infrastructure required by the `MarshallingYard` and gadget composition pipelines to translate between Java objects/primitives and native C++ representations, parse JNI method descriptors, and safely intercept or propagate runtime exceptions across the JNI boundary.

---

## 1. Method Signature Parsing (`signature.h` and `signature.cc`)

ProbeDroid defines a compact internal type representation to classify Java method signatures and parameters. The type system converts JNI signature strings (e.g., `(Ljava/lang/String;I)V`) into internal integer-based type identifiers (`kTypeBoolean`, `kTypeInt`, `kTypeObject`, etc.) and data widths (`kWidthDword`, `kWidthQword`).

`signature.h` [engine/jni/signature.h:30-113]() caches standard class names (`kNormClassLoader`, `kNormObject`), signature descriptors (`kSigBoolean`, `kSigObject`), and internal type constants (`kTypeVoid` through `kTypeObject`).

```
[MethodDescriptorString] 
       │
       ▼
[MethodSignatureParser::Parse] ──(Iterate characters)──► [inputs_ vector of kType*]
       │                                                      │
       └─────────────────────(Parse return type)──────────────▼
                                                          [output_ type ID]
```

`MethodSignatureParser::Parse()` [engine/jni/signature.cc:36-122]() parses input parameters enclosed within parentheses and the return type suffix, mapping JNI type characters (`Z`, `B`, `C`, `S`, `I`, `J`, `F`, `D`, `L`, `[`) to ProbeDroid's internal type identifiers (`kTypeBoolean` through `kTypeObject`).

Sources: `engine/jni/signature.h` [engine/jni/signature.h:1-144](), `engine/jni/signature.cc` [engine/jni/signature.cc:1-122]()

---

## 2. Primitive Wrapper Caches and Class Caching (`java_type.h` and `java_type.cc`)

To box and unbox primitive types during argument marshalling, ProbeDroid caches references to Java primitive wrapper classes (`Boolean`, `Byte`, `Character`, `Short`, `Integer`, `Long`, `Float`, `Double`), their constructors, and their value accessors (`intValue()`, `booleanValue()`, etc.).

```mermaid
graph TD
    sub5[""PrimitiveTypeWrapper Map""]
    sub5 -->|Lookup by char key| node6[""g_map_primitive_wrapper""]
    node6 --> node7[""PrimitiveTypeWrapper""]
    node7 --> node8[""clazz_ (jclass)""]
    node7 --> node9[""meth_ctor_ (jmethodID)""]
    node7 --> node10[""meth_access_ (jmethodID)""]

    sub6[""Class Cache Map""]
    sub6 -->|Lookup by string key| node11[""g_map_class_cache""]
    node11 --> node12[""ClassCache""]
    node12 --> node13[""clazz_ (jclass)""]
    node12 --> node14[""map_meth_ (unordered_map<string, jmethodID>)""]
```
*Figure 1: Primitive Wrapper and Class Caching Architecture.*

Sources: `engine/jni/java_type.h` [engine/jni/java_type.h:1-115](), `engine/jni/java_type.cc` [engine/jni/java_type.cc:1-171]()

---

## 3. JNI Exception Handling and Detouring (`jni_except.h` and `jni_except-inl.h`)

JNI calls performed within native gadgets can trigger Java exceptions. Unchecked exceptions abort execution or corrupt the JVM state. ProbeDroid provides exception-checking macros (`CHK_EXCP`, `CHK_EXCP_AND_RET`, `CHK_EXCP_AND_RET_FAIL`) [engine/jni/jni_except.h:37-67]() that query `env->ExceptionOccurred()` [engine/jni/jni_except.h:40](), clear the pending exception [engine/jni/jni_except.h:41](), and invoke logging routines.

```
[JNI Call/Gadget Execution]
          │
          ▼
   Exception Occurred?
          │
   ┌──────┴──────┐
  Yes            No
   │             │
   ▼             ▼
[env->ExceptionOccurred()] ──► [env->ExceptionClear()] ──► [LogException / ThrowException]
```

`LogException` and `ThrowException` (`jni_except-inl.h`) retrieve `java/lang/Object.toString()` via cached method IDs to format exception error messages, logging them via the `CAT(ERROR)` log stream [engine/jni/jni_except-inl.h:34-78]().

Sources: `engine/jni/jni_except.h` [engine/jni/jni_except.h:1-79](), `engine/jni/jni_except-inl.h` [engine/jni/jni_except-inl.h:1-79]()

---

