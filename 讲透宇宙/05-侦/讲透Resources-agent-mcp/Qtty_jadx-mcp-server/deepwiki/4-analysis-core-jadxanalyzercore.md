<!-- source: DeepWiki mcp.deepwiki.com · repo Qtty/jadx-mcp-server · page 4 Analysis Core (JadxAnalyzerCore) · fetched 2026-11-16 -->

# Analysis Core (JadxAnalyzerCore)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java](src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java)
- [src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java](src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java)
- [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java](src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java)

</details>



The UI-less JADX analysis engine is encapsulated within `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-63]()`. It serves as the primary bridge between the REST API and the underlying JADX decompiler library (`jadx.api.*`), bypassing any graphical user interface requirements. It provides programmatic access to APK decompilation, binary XML parsing, metadata queries, and code graph traversals.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language & REST Requests"]
        ReqSearch["searchMethodByName"]
        ReqCallees["getCallees"]
        ReqSinks["findSinkCallSites"]
    end

    subgraph CodeEntitySpace["Code Entity Space (JadxAnalyzerCore)"]
        Core["JadxAnalyzerCore"]
        Decompiler["JadxDecompiler"]
        DexIndex["DexReverseIndex"]
        Graph["ClspGraph"]
    end

    ReqSearch -->|"Query string"| Core
    ReqCallees -->|"Class & Method Name"| Core
    ReqSinks -->|"Security catalogue"| Core
    Core -->|"Load APK & args"| Decompiler
    Core -->|"Build/Query xrefs"| DexIndex
    Core -->|"Type hierarchy"| Graph

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-63]()`

---

## 4.1 APK Loading, Manifest and Components

The lifecycle begins with loading an APK via `loadApk()`, which configures decompilation arguments, deobfuscation settings, and resource parsing. It decodes the `AndroidManifest.xml` to extract exported components, intent filters, deep links, and main activities. 

For detailed mechanics on manifest decoding and component parsing, see [APK Loading, Manifest and Components](#4.1).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:54-62]()`

---

## 4.2 Class, Method and Field Queries

Querying classes, methods, and fields is optimized to read directly from the dex metadata structures rather than triggering full decompilation passes. Methods like `getAllClasses()` and `searchMethodByName()` execute searches over class nodes and method reference pools, avoiding heavy performance hits [src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:14-22]().

For detailed specifications on outline generation, source extraction, and smali output, see [Class, Method and Field Queries](#4.2).

Sources: `[src/test/java/com/example/jadxmcpserver/core/SearchMethodByNameTest.java:14-22]()`

---

## 4.3 Cross-References and the Dex Reverse Index

Because JADX's internal `getUseIn()` references are mutable and transient, the server constructs a robust `DexReverseIndex`. This index maps usages across classes, methods, and fields to compute accurate cross-references (xrefs) while tracking performance costs and ground-truth validation probes.

For detailed algorithms on index compaction and xref tracking, see [Cross-References and the Dex Reverse Index](#4.3).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]()`

---

## 4.4 Call Graph: Callees and Overrides

Call graph resolution via `getCallees()` inspects bytecode instruction streams using raw code readers (`ICodeReader`) to identify internal versus external edges, handle `callsSelf` checks, resolve method overrides, and build type hierarchies using `ClspGraph` `[src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java:15-32]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Request"]
        NLQuery["getCallees(subclass, methodName)"]
    end

    subgraph CodeEntitySpace["Call Graph Analysis"]
        CoreCallees["JadxAnalyzerCore.getCallees"]
        CodeReader["ICodeReader / InsnData"]
        OverrideAttr["MethodOverrideAttr"]
        Hierarchy["ClspGraph"]
    end

    NLQuery -->|"Inspect receiver"| CoreCallees
    CoreCallees -->|"Read bytecode opcodes"| CodeReader
    CoreCallees -->|"Resolve overrides"| OverrideAttr
    CoreCallees -->|"Traverse type tree"| Hierarchy

    classDef default fill:none,stroke:#000,stroke-width:1px;
```

For complete details on override resolution and callee extraction, see [Call Graph: Callees and Overrides](#4.4).

Sources: `[src/test/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:13-21]()`, `[src/test/java/com/example/jadxmcpserver/core/InheritedMethodNameTest.java:15-32]()`

---

## 4.5 Security Sink Sweep

The security analysis engine scans APK bytecode for dangerous API usage patterns via `findSinkCallSites()`. It utilizes a built-in catalog of security sinks, subtype matching rules, `@resolved_in_apk` annotations, and a zero-decompilation guarantee to audit applications efficiently.

For complete coverage of sink catalogues and performance probes, see [Security Sink Sweep](#4.5).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:131-140]()`

---

## 4.6 Name Resolution: Aliases, Pinning and Collisions

To prevent alias drift and handle ambiguous symbols, `JadxAnalyzerCore` implements name pinning (`PinnedMethodNames`, `PinnedFieldNames`), inner-class collision resolution (`makeAliasRawFullName()`), and precise inner-class and enum field spelling lookups.

For details on alias management and collision groups, see [Name Resolution: Aliases, Pinning and Collisions](#4.6).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:7-9]()`

---

## 4.7 Response Budgeting and Markers

To prevent oversized responses and protect client context windows, responses are regulated using soft byte budgets, outline fallbacks, and standardized prefix markers (`@truncated`, `@oversized`, `@ambiguous`, `@rejected`) embedded directly into JSON payloads `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]`.

For specific budgeting limits and marker behavior, see [Response Budgeting and Markers](#4.7).

Sources: `[src/main/java/com/example/jadxmcpserver/core/JadxAnalyzerCore.java:68-145]()`

---

