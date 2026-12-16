<!-- source: DeepWiki mcp.deepwiki.com · repo revng/revng · page 2 Model System · fetched 2026-11-16 -->

# Model System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/CMakeLists.txt](include/CMakeLists.txt)
- [include/revng/Model/Binary.h](include/revng/Model/Binary.h)
- [include/revng/Model/PrimitiveType.h](include/revng/Model/PrimitiveType.h)
- [include/revng/Model/Type.h](include/revng/Model/Type.h)
- [include/revng/Support/Callgrind.h](include/revng/Support/Callgrind.h)
- [include/revng/Support/ClassSentinel.h](include/revng/Support/ClassSentinel.h)
- [lib/Model/Binary.cpp](lib/Model/Binary.cpp)
- [lib/Model/CMakeLists.txt](lib/Model/CMakeLists.txt)
- [lib/Model/Type.cpp](lib/Model/Type.cpp)
- [tests/unit/CliftType.cpp](tests/unit/CliftType.cpp)
- [tests/unit/ModelType.cpp](tests/unit/ModelType.cpp)
- [tests/unit/ModelType.inc](tests/unit/ModelType.inc)

</details>



The Model System serves as the central data representation framework in `revng`, capturing the complete structure of a binary program, including segments, functions, architecture specifications, and an expressive type system [include/revng/Model/Binary.h:44-46](). It acts as the shared state flowing through the entire decompilation pipeline, being enriched by importers, lifting passes, and analysis components.

This is a parent page providing a high-level overview of the model system. For deep technical details, refer to the child pages:
- [Binary Model and Type System](#2.1)
- [Data Structures and Containers](#2.2)
- [TupleTree Framework](#2.3)
- [Model Verification, Naming and Passes](#2.4)

---

## 2.1. Binary Model and Type System

The core of the model system is `model::Binary`, which inherits from generated tuple-tree classes [include/revng/Model/Binary.h:44]() and organizes binary attributes, memory segments (`Segment`), functions (`Function`, `DynamicFunction`), and type definitions (`UpcastableTypeDefinition`) [include/revng/Model/Binary.h:14-36](). The type system features a rich hierarchy separating concrete type references (`model::Type`, including `PrimitiveType`, `ArrayType`, `PointerType`, and `DefinedType`) from type definitions (`model::TypeDefinition`, including `StructDefinition`, `UnionDefinition`, `EnumDefinition`, `TypedefDefinition`, and function definitions) [include/revng/Model/Binary.h:17-25](), [include/revng/Model/Type.h:14-15]().

For details on the `model::Binary` structure, type hierarchy, size computations, navigation helpers like `skipToDefinition()`, and type operations, see [Binary Model and Type System](#2.1).

Sources: [include/revng/Model/Binary.h:14-36](), [include/revng/Model/Type.h:14-15](), [lib/Model/Type.cpp:12-41]()

---

## 2.2. Data Structures and Containers

Underpinning the model and analysis infrastructure are specialized abstract data types (ADTs) and containers designed for performance and safety. These include `SortedVector<T>` and `MutableSet<T>` for ordered keyed collections, `TrackingContainer<T>` for monitoring element access patterns [include/revng/Model/Binary.h:10-11](), `GenericGraph` for representing complex relations and dependency graphs, and `RecursiveCoroutine<T>` for safe, stack-independent recursion over cyclic type definitions [include/revng/Model/Type.h:7-8]().

For details on these container types, their memory layouts, concepts (`KeyedObjectContainer`), and graph algorithms, see [Data Structures and Containers](#2.2).

Sources: [include/revng/Model/Binary.h:9-12](), [include/revng/Model/Type.h:7-11]()

---

## 2.3. TupleTree Framework

The entire model hierarchy is managed through the TupleTree framework (`TupleTree<T>`), which provides declarative schema definition, zero-overhead tree navigation via paths, serialization/deserialization into formats like YAML, and automated diffing capabilities [include/revng/Model/Binary.h:32-33](). CMake integration via `target_tuple_tree_generator` automatically compiles schema files (`model-schema.yml`) into C++ accessors, Python mixins, and TypeScript bindings [lib/Model/CMakeLists.txt:26-60]().

For details on the TupleTree architecture, serialization mechanics, code generators, and schema definitions, see [TupleTree Framework](#2.3).

Sources: [include/revng/Model/Binary.h:32-33](), [lib/Model/CMakeLists.txt:26-60]()

---

## 2.4. Model Verification, Naming and Passes

To maintain model integrity across transformations, the framework provides comprehensive verification infrastructure (`VerifyHelper`, `Verification.cpp`) that checks for structural invariants, overlapping struct fields, and circular references [include/revng/Model/Type.h:23-25](), [lib/Model/Type.cpp:12-22](). Additionally, `NameBuilder` handles symbol and identifier naming configurations, while pipeline passes such as `FixModel`, deduplication (`dedup`), and purging (`purge`) clean up and normalize the model state.

For details on model verification passes, naming rules, and sanitization algorithms, see [Model Verification, Naming and Passes](#2.4).

Sources: [include/revng/Model/Type.h:23-25](), [lib/Model/Type.cpp:12-22](), [lib/Model/CMakeLists.txt:5-22]()

---

