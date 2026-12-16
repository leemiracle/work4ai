<!-- source: DeepWiki mcp.deepwiki.com · repo skylot/jadx · page 8 Data Structures and Core Utilities · fetched 2026-11-16 -->

# Data Structures and Core Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-core/src/main/java/jadx/core/Consts.java](jadx-core/src/main/java/jadx/core/Consts.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/Region.java](jadx-core/src/main/java/jadx/core/dex/regions/Region.java)
- [jadx-core/src/main/java/jadx/core/dex/regions/SwitchRegion.java](jadx-core/src/main/java/jadx/core/dex/regions/SwitchRegion.java)
- [jadx-core/src/main/java/jadx/core/dex/trycatch/ExceptionHandler.java](jadx-core/src/main/java/jadx/core/dex/trycatch/ExceptionHandler.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/ProcessAnonymous.java](jadx-core/src/main/java/jadx/core/dex/visitors/ProcessAnonymous.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/CleanRegions.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/CleanRegions.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/IRegionPartialVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/IRegionPartialVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/ReturnVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/ReturnVisitor.java)
- [jadx-core/src/main/java/jadx/core/dex/visitors/regions/TracedRegionVisitor.java](jadx-core/src/main/java/jadx/core/dex/visitors/regions/TracedRegionVisitor.java)
- [jadx-core/src/main/java/jadx/core/utils/ListUtils.java](jadx-core/src/main/java/jadx/core/utils/ListUtils.java)
- [jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass20.java](jadx-core/src/test/java/jadx/tests/integration/inner/TestAnonymousClass20.java)
- [jadx-core/src/test/java/jadx/tests/integration/synchronize/TestSynchronized7.java](jadx-core/src/test/java/jadx/tests/integration/synchronize/TestSynchronized7.java)

</details>



This page documents the fundamental data structures and utility classes used throughout the JADX decompiler engine (`jadx-core`). These structures form the foundation of the intermediate representation (IR), control flow structures, attribute metadata systems, caching tiers, and core collection utilities.

This is a parent page. For deep technical details, see the respective child pages:
- [Instruction Representation](#8.1) — InsnNode base class, InsnArg hierarchy, instruction wrapping, and specialized instruction types.
- [Info Classes, Attributes and Metadata](#8.2) — ClassInfo/MethodInfo/FieldInfo, the attribute system (`AttributeStorage`, `AttrNode`, `AType`/`AFlag`), debug info, and error/comment reporting.
- [Caching System](#8.3) — `ICodeCache`, `InMemoryCodeCache`, `DiskCodeCache`, cache modes, usage info cache, and memory management.
- [ZIP, Security and File Utilities](#8.4) — `jadx-zip` parser, `ZipSecurity`, `IJadxSecurity` API, Gradle export templates, and `FileUtils`.

## Overview

JADX organizes decompilation state into hierarchical nodes and metadata containers defined in `jadx.core.dex.nodes` [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38]():

1. **Node Structures**: Represent hierarchical program elements (`RootNode`, `ClassNode`, `MethodNode`, `FieldNode`, `BlockNode`, `InsnNode`) [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/FieldNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:35](), [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28]().
2. **Instruction Representation**: The low-level IR consisting of operation nodes and argument hierarchies. For details, see [Instruction Representation](#8.1).
3. **Info Classes**: Immutable metadata used for identity and deduplication (`ClassInfo`, `MethodInfo`, `FieldInfo`). For details, see [Info Classes, Attributes and Metadata](#8.2).
4. **Utilities & Caching**: Core services for caching, collection management, file handling, and global constants [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-37]().

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-37]()

## Node Hierarchy and Attributes

The node hierarchy represents the structure of decompiled programs. All structural nodes inherit from base classes that provide common functionality for attributes, dependencies, and processing state.

### Core Decompilation Node Architecture
```mermaid
graph TD
    title "Core Decompilation Node Architecture"
    RootNode["RootNode"] --> ClassNode["ClassNode"]
    ClassNode --> FieldNode["FieldNode"]
    ClassNode --> MethodNode["MethodNode"]
    MethodNode --> BlockNode["BlockNode"]
    BlockNode --> InsnNode["InsnNode"]

    classDef default fill:none,stroke:#000000,stroke-width:1px;
```
Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/RootNode.java:38](), [jadx-core/src/main/java/jadx/core/dex/nodes/ClassNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/MethodNode.java:37](), [jadx-core/src/main/java/jadx/core/dex/nodes/BlockNode.java:35](), [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28]()

### Attribute System

Most structural nodes in JADX extend `AttrNode` or `LineAttrNode`, providing a flexible mechanism for attaching metadata (flags and attributes) without modifying class schemas.

* **`AFlag` (Flags)**: Boolean markers used to signal compilation state or processing flags (e.g., `AFlag.DONT_GENERATE`, `AFlag.RETURN`) [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java]().
* **`AType` (Attributes)**: Complex objects associated with specific nodes (e.g., `AType.ANONYMOUS_CLASS`, `AType.TRY_BLOCK`) [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java]().

For details on attributes and metadata handling, see [Info Classes, Attributes and Metadata](#8.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/attributes/AFlag.java](), [jadx-core/src/main/java/jadx/core/dex/attributes/AType.java]()

## Instruction Representation

Instructions are represented through a hierarchy of `InsnNode` subclasses. Each instruction consists of an `InsnType`, an optional result `RegisterArg`, and a list of `InsnArg` inputs.

### Instruction Argument Hierarchy
```mermaid
graph TD
    title "Instruction Argument Hierarchy"
    InsnArg["InsnArg"] --> RegisterArg["RegisterArg"]
    InsnArg --> LiteralArg["LiteralArg"]
    InsnArg --> InsnWrapArg["InsnWrapArg"]

    classDef default fill:none,stroke:#000000,stroke-width:1px;
```

For a comprehensive breakdown of `InsnNode` and the argument hierarchy, see [Instruction Representation](#8.1).

Sources: [jadx-core/src/main/java/jadx/core/dex/nodes/InsnNode.java:28-46](), [jadx-core/src/main/java/jadx/core/dex/instructions/args/InsnArg.java:23-28]()

## Info Classes and Metadata

Metadata for classes, methods, and fields is stored in immutable "Info" classes (`ClassInfo`, `MethodInfo`, `FieldInfo`). These objects are deduplicated across the project via canonical lookup tables to ensure reference equality checks can be used safely.

For details on the aliasing system and identifier generation, see [Info Classes, Attributes and Metadata](#8.2).

Sources: [jadx-core/src/main/java/jadx/core/dex/info/ClassInfo.java:15](), [jadx-core/src/main/java/jadx/core/dex/info/MethodInfo.java:17](), [jadx-core/src/main/java/jadx/core/dex/info/FieldInfo.java:16]()

## Caching System

JADX uses a multi-tier caching architecture (`ICodeCache`, `InMemoryCodeCache`, `DiskCodeCache`) to balance memory usage and disk performance, handling node unloading and persistent caching of decompiled class code.

For details on cache modes, disk storage, and memory management strategies, see [Caching System](#8.3).

Sources: [jadx-core/src/main/java/jadx/api/ICodeCache.java](), [jadx-core/src/main/java/jadx/core/cache/InMemoryCodeCache.java]()

## Core Utilities and Helpers

JADX includes several specialized utility classes for common tasks, collection manipulations, and global configuration constants:

* **`ListUtils`**: Provides collection manipulation helpers such as `mutableListOf`, `filter`, `safeReplace`, and ordered/unordered collection equivalence tests [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-160]().
* **`Consts`**: Central repository for standard Java class name constants (e.g., `CLASS_OBJECT`, `CLASS_STRING`, `CLASS_STRING_BUILDER`) and global debug flags [jadx-core/src/main/java/jadx/core/Consts.java:3-34]().
* **`DepthRegionTraversal`**: Traversal utilities for control flow region trees [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java:19-54]().

For details on custom ZIP parsing, security checks, and filesystem utilities, see [ZIP, Security and File Utilities](#8.4).

Sources: [jadx-core/src/main/java/jadx/core/utils/ListUtils.java:20-160](), [jadx-core/src/main/java/jadx/core/Consts.java:3-34](), [jadx-core/src/main/java/jadx/core/dex/visitors/regions/DepthRegionTraversal.java:19-54]()

## Detailed Sub-Pages

* [Instruction Representation](#8.1) — Detailed breakdown of `InsnNode` and the argument system.
* [Info Classes, Attributes and Metadata](#8.2) — Deep dive into `ClassInfo`, `MethodInfo`, and attribute storage.
* [Caching System](#8.3) — Technical details of `ICodeCache` implementations and memory management.
* [ZIP, Security and File Utilities](#8.4) — Documentation for `jadx-zip` and core filesystem helpers.

---

