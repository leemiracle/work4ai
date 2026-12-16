<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · extra page Extraction Internals (extractFile) · fetched 2026-11-19 -->

# Extraction Internals (extractFile)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)
- [test/utf16-source.test.ts](test/utf16-source.test.ts)

</details>



## Purpose and Scope

This page documents the internal architecture and execution flow of `extractFile`, the core Tier-1 extraction engine for Trail-Code [src/graph/extract.ts:1-8](). Operating deterministically and without external dependencies ($0 cost, no network or LLM calls), `extractFile` parses source files using Tree-Sitter grammars [src/graph/extract.ts:9-17](), discovers symbol definitions [src/graph/extract.ts:4-7](), collects local lexical bindings [src/graph/extract.ts:20](), and emits structured definition nodes (`NodeV1`) alongside unresolved edge intents (`RawEdge`) [src/graph/extract.ts:125-128]().

Sources: [src/graph/extract.ts:1-22](), [src/graph/types.ts:1-12]()

---

## Parser Selection and Extension Mapping

The extraction pipeline begins by determining the target language and corresponding Tree-Sitter grammar for a given file path. The `EXTENSIONS` registry maps file extensions (`.ts`, `.py`, `.go`, `.java`, `.php`, `.swift`, `.kt`, `.r`, etc.) to their respective language parser configurations and human-readable labels [src/graph/extract.ts:40-60]().

The helper `languageOf(path)` resolves a file path to a supported `Language` type, while `languageLabelOf(path)` provides the canonical label used in repo maps and build banners [src/graph/extract.ts:72-84]().

```mermaid
graph TD
    sub5["File_Ingest"] --> sub6["entryFor(path)"]
    sub6 --> sub7["EXTENSIONS_Registry"]
    sub7 --> sub8["languageOf(path)"]
    sub8 --> sub9["TreeSitter_Parser_Selection"]
    sub9 --> sub10["extractFile(path, content)"]

    style sub5 fill:#fff,stroke:#333,stroke-width:1px
    style sub6 fill:#fff,stroke:#333,stroke-width:1px
    style sub7 fill:#fff,stroke:#333,stroke-width:1px
    style sub8 fill:#fff,stroke:#333,stroke-width:1px
    style sub9 fill:#fff,stroke:#333,stroke-width:1px
    style sub10 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 1: Parser resolution flow bridging file path extensions to concrete Tree-Sitter grammar execution.*

Sources: [src/graph/extract.ts:40-84]()

---

## DefDescriptors and Node Minting

Once parsed into a concrete syntax tree (CST), `extractFile` walks the nodes to mint definition records conforming to the `NodeV1` schema [src/graph/types.ts:52-93](). Each node represents a discrete code entity such as a file, class, function, method, interface, type, enum, or struct [src/graph/types.ts:15-32]().

Key properties assigned during node minting include:
- `id`: A path-scoped identifier (e.g., `src/cache.ts#Cache.get`) [src/graph/types.ts:54]().
- `name`: The bare symbol name (e.g., `get`) [src/graph/types.ts:55]().
- `kind`: The narrow LSP symbol kind [src/graph/types.ts:15-32]().
- `span`: Line range span (e.g., `L165-L222`) [src/graph/types.ts:65]().
- `exported`: Boolean visibility flag derived from language modifiers (e.g., `public`, `export`) or naming conventions [test/graph-java.test.ts:142-165]() [test/graph-php.test.ts:109-114]().
- `body_hash`: SHA-256 content hash of the definition text, acting as a trigger for Tier-2 LLM caching [src/graph/types.ts:72]().

Sources: [src/graph/extract.ts:1-8](), [src/graph/types.ts:14-93]()

---

## Local Bindings and Scoping (`bindings.ts`)

To resolve member calls accurately without requiring global type inference, `extractFile` invokes `collectBindings` [src/graph/extract.ts:20](). This helper inspects local variable declarations, parameter lists, receiver objects (such as Go receiver variables via `goReceiverVarOf` [src/graph/extract.ts:20]()), and object types (`resolveRecvType` [src/graph/extract.ts:20]()).

The resulting `FileBindings` structure maps local identifiers to their declared types or receiver contexts. This enables `RawEdge` generation to attach `recvType` metadata to method calls (e.g., linking `store.save(...)` to `Store.save` rather than an ambiguous global function) [test/graph-java.test.ts:170-192]() [test/graph-php.test.ts:189-197]().

```mermaid
graph TD
    sub11["extractFile"] --> sub12["collectBindings"]
    sub12 --> sub13["FileBindings"]
    sub13 --> sub14["goReceiverVarOf"]
    sub13 --> sub15["resolveRecvType"]
    sub15 --> sub16["RawEdge_Metadata_recvType"]

    style sub11 fill:#fff,stroke:#333,stroke-width:1px
    style sub12 fill:#fff,stroke:#333,stroke-width:1px
    style sub13 fill:#fff,stroke:#333,stroke-width:1px
    style sub14 fill:#fff,stroke:#333,stroke-width:1px
    style sub15 fill:#fff,stroke:#333,stroke-width:1px
    style sub16 fill:#fff,stroke:#333,stroke-width:1px
```
*Figure 2: Binding extraction pipeline mapping AST variable scopes to resolved edge receiver types.*

Sources: [src/graph/extract.ts:20](), [test/graph-java.test.ts:170-204](), [test/graph-php.test.ts:175-201]()

---

## Residual Module Text and Sizing Bounds

To support lexical search and contextual retrieval (`ask`), extracted symbols retain normalized body text [src/graph/types.ts:75-78](). To prevent unbounded memory consumption and database growth, extraction enforces strict character limits:
- `MAX_BODY_CHARS`: Caps individual symbol bodies at `5000` characters, ensuring standard definitions are captured in full while clipping extreme outliers [src/graph/extract.ts:130-133]().
- `MAX_FILE_BODY_CHARS`: Caps module-level residual text (imports, constants, module docstrings) at `16000` characters on file nodes [src/graph/extract.ts:136-140]().

Sources: [src/graph/extract.ts:130-140](), [src/graph/types.ts:75-78]()

---

## Per-Language `describe*` Handlers

Language-specific AST walkers inspect syntax nodes and handle language nuances:
- **Java:** Parses class, interface, enum, and record declarations [test/graph-java.test.ts:116-140](). Maps visibility modifiers (`public`, `protected`, `private`) to `exported` flags [test/graph-java.test.ts:142-165](). Handles implicit-`this` method invocations and constructor calls targeting types (`new Point(...)`) [test/graph-java.test.ts:170-204]().
- **PHP:** Extracts classes, methods, interfaces, traits, enums, and top-level functions [test/graph-php.test.ts:97-123](). Resolves trait usage (`use Loggable;`) to implements/extends relationships and handles typed parameter receiver bindings (`act(Base $b)`) [test/graph-php.test.ts:125-201]().
- **Python / Go / TypeScript / Swift / Kotlin / R:** Each implements dedicated grammar handlers mapping idiomatic language constructs (such as Go struct methods or Python class hierarchies) into unified `NodeV1` and `RawEdge` structures [src/graph/extract.ts:9-17]().

Sources: [src/graph/extract.ts:9-23](), [test/graph-java.test.ts:1-205](), [test/graph-php.test.ts:1-205]()

---

