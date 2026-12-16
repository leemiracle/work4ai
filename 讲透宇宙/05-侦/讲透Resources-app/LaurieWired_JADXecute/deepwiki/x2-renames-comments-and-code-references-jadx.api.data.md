<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · extra page Renames, Comments and Code References (jadx.api.data) · fetched 2026-11-16 -->

# Renames, Comments and Code References (jadx.api.data)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java)

</details>



## Purpose and Scope

The `jadx.api.data` package and its concrete implementation package `jadx.api.data.impl` provide the foundational data models for persisting user-driven edits in JADX and JADXecute. This includes custom renames, inline comments, node references (`IJavaNodeRef`), and fine-grained code sub-references (`IJavaCodeRef`). These models allow projects to serialize user modifications (such as renamed classes, methods, fields, or comments added via the UI or scripting helpers) into JSON project files and reload them across decompilation sessions.

Sources: 
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:1-10`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:1-31`

---

## Core Interfaces (`jadx.api.data`)

The public contracts in `jadx.api.data` define how code modifications and structural references are abstracted from internal decompiler nodes.

### `ICodeData` and Root Edits
`ICodeData` acts as the aggregate container holding all user-defined comments and renames for a decompiler session.
- `getComments()`: Returns a list of `ICodeComment` items [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:5-7]().
- `getRenames()`: Returns a list of `ICodeRename` items [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:8-10]().

### Node References (`IJavaNodeRef`)
`IJavaNodeRef` identifies top-level Java language constructs (classes, fields, methods, packages). It defines an internal `RefType` enum (`CLASS`, `FIELD`, `METHOD`, `PKG`) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:3-7]():
- `getType()`: Returns the `RefType` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:9-9]().
- `getDeclaringClass()`: Returns the raw declaring class name [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:11-11]().
- `getShortId()`: Returns the short identifier signature for methods/fields [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:13-13]().

### Sub-Code References (`IJavaCodeRef` and `CodeRefType`)
While `IJavaNodeRef` points to a declaration, `IJavaCodeRef` targets specific sub-elements within a method or block using `CodeRefType`:
- `CodeRefType` defines: `MTH_ARG` (method argument), `VAR` (local variable), `CATCH` (exception handler), and `INSN` (bytecode instruction offset) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:3-8]().
- `IJavaCodeRef` exposes `getAttachType()` returning `CodeRefType`, and `getIndex()` returning the associated index/offset [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java:5-9]().

### Comments and Renames (`ICodeComment`, `ICodeRename`)
- `ICodeComment`: Links an `IJavaNodeRef` and an optional `IJavaCodeRef` to a comment string via `getComment()` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java:5-13]().
- `ICodeRename`: Links an `IJavaNodeRef` and an optional `IJavaCodeRef` to a replacement name string via `getNewName()` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java:5-13]().

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeData.java:1-10`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaNodeRef.java:1-14`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:1-9`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/IJavaCodeRef.java:1-15`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeComment.java:1-13`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/ICodeRename.java:1-13`

---

## Concrete Implementation Models (`jadx.api.data.impl`)

The `jadx.api.data.impl` package provides concrete serializable beans with default constructors for JSON persistence (such as Gson-based project saving/loading).

### `JadxCodeData`
Implements `ICodeData` with mutable getter/setter lists for comments and renames, defaulting to empty lists [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:10-31]().

### `JadxNodeRef`
Implements `IJavaNodeRef` with factory methods to instantiate node references directly from decompiler API nodes (`JavaClass`, `JavaMethod`, `JavaField`, `JavaNode`) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:15-53](). It also provides a robust `Comparator` ordering by `refType`, `declClass`, and `shortId` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:102-110]().

### `JadxCodeRef`
Implements `IJavaCodeRef` and provides convenient static factory helpers:
- `forInsn(int offset)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-12]()
- `forMthArg(int argIndex)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:14-16]()
- `forVar(int regNum, int ssaVersion)` (bit-packs register number and SSA version into an index) [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:18-20]()
- `forCatch(int handlerOffset)` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:30-32]()

### `JadxCodeComment` and `JadxCodeRename`
Implements `ICodeComment` and `ICodeRename` respectively, providing natural ordering via `compareTo()` that checks node references first, sub-code references second, and comment/name strings last [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java:10-78](), [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java:12-88]().

Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:1-31`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:1-144`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:1-88`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRename.java:1-88`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeComment.java:1-78`

---

## Data Architecture and Mapping

The following diagram illustrates how high-level API nodes and user interactions map into serializable code data models within `jadx.api.data.impl`.

Title: "Data Architecture and Entity Mapping"
```mermaid
graph TD
    JavaClass["JavaClass / JavaMethod / JavaField"] -->|JadxNodeRef.forJavaNode| JadxNodeRef["JadxNodeRef (IJavaNodeRef)"]
    JavaVariable["JavaVariable / VarNode"] -->|JadxCodeRef.forVar| JadxCodeRef["JadxCodeRef (IJavaCodeRef)"]
    BytecodeInsn["Instruction Offset / Handler"] -->|JadxCodeRef.forInsn / forCatch| JadxCodeRef
    
    JadxNodeRef --> JadxCodeComment["JadxCodeComment (ICodeComment)"]
    JadxCodeRef --> JadxCodeComment
    JadxNodeRef --> JadxCodeRename["JadxCodeRename (ICodeRename)"]
    JadxCodeRef --> JadxCodeRename
    
    JadxCodeComment --> JadxCodeData["JadxCodeData (ICodeData)"]
    JadxCodeRename --> JadxCodeData
```
Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxNodeRef.java:18-29`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-32`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeData.java:10-31`

---

## Code Reference Types and Sub-Entity Resolution

When translating between human-readable entity references in scripts or UI panels and internal decompiler structures, `CodeRefType` categorizes the exact attachment point.

Title: "Code Reference Type Resolution Hierarchy"
```mermaid
graph TD
    CodeRefType["CodeRefType"] --> MTH_ARG["MTH_ARG (Method Argument Index)"]
    CodeRefType --> VAR["VAR (Register & SSA Version)"]
    CodeRefType --> CATCH["CATCH (Handler Offset)"]
    CodeRefType --> INSN["INSN (Instruction Offset)"]
    
    MTH_ARG --> JadxCodeRef["JadxCodeRef"]
    VAR --> JadxCodeRef
    CATCH --> JadxCodeRef
    INSN --> JadxCodeRef
    
    JadxCodeRef --> ICodeComment["ICodeComment"]
    JadxCodeRef --> ICodeRename["ICodeRename"]
```
Sources:
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/CodeRefType.java:3-8`
- `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/data/impl/JadxCodeRef.java:10-32`

---

