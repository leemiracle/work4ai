<!-- source: DeepWiki mcp.deepwiki.com · repo LaurieWired/JADXecute · extra page Code Output, Caching and Metadata · fetched 2026-11-16 -->

# Code Output, Caching and Metadata

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java)
- [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java](jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java)

</details>



## Purpose and Scope
This section covers the core public decompilation API components responsible for code generation output, caching strategies, and structural metadata tracking in JADX and JADXecute. Specifically, it details `ICodeWriter`, `ICodeInfo`, `ICodeCache`, and their respective implementations (`AnnotatedCodeWriter`, `SimpleCodeWriter`, `InMemoryCodeCache`, `NoOpCodeCache`, `DelegateCodeCache`), as well as code annotation interfaces (`ICodeAnnotation`, `ICodeMetadata`) used for linking rendered text back to decompiled AST nodes.

---

## 1. Code Generation with ICodeWriter
The `ICodeWriter` interface defines the contract for emitting decompiled code strings, managing indentation, handling line numbers, and attaching positional metadata [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java:10-72]().

There are two main implementations of `ICodeWriter`:
- **`SimpleCodeWriter`**: A lightweight string-builder-based writer that does not track metadata or annotations, used when performance or simplicity is prioritized [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java:16-260]().
- **`AnnotatedCodeWriter`**: An advanced writer that records character offsets, line maps, node declarations, and variable references during code generation [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java:17-194]().

### Diagram: Code Generation and Output Flow
```mermaid
graph TD
    JadxDecompiler["JadxDecompiler"] -->|creates| AnnotatedCodeWriter["AnnotatedCodeWriter"]
    JadxDecompiler -->|creates| SimpleCodeWriter["SimpleCodeWriter"]
    AnnotatedCodeWriter -->|calls finish()| AnnotatedCodeInfo["AnnotatedCodeInfo"]
    SimpleCodeWriter -->|calls finish()| SimpleCodeInfo["SimpleCodeInfo"]
    AnnotatedCodeInfo -->|contains| CodeMetadataStorage["CodeMetadataStorage"]
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeWriter.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java`

---

## 2. Code Information Containers (ICodeInfo)
`ICodeInfo` wraps the generated code string together with its optional structural metadata [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java:1-15]().

- **`SimpleCodeInfo`**: Holds only the raw string representation of the decompiled code, returning `ICodeMetadata.EMPTY` for metadata queries [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java:1-33]().
- **`AnnotatedCodeInfo`**: Holds both the code string and a fully populated `ICodeMetadata` instance built from line mappings and annotations collected by `AnnotatedCodeWriter` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java:10-39]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/SimpleCodeInfo.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/AnnotatedCodeInfo.java`

---

## 3. Code Caching Subsystem (ICodeCache)
The `ICodeCache` interface defines operations for storing, retrieving, and invalidating decompiled `ICodeInfo` objects by class full name [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java:1-21]().

### Implementations
- **`InMemoryCodeCache`**: Uses a concurrent hash map (`ConcurrentHashMap`) to store `ICodeInfo` instances in memory during the decompilation session [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java:13-60]().
- **`NoOpCodeCache`**: A stub implementation that ignores add requests and returns empty code info objects, used when caching is disabled [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java:9-48]().
- **`DelegateCodeCache`**: An abstract base class for building decorators that forward cache operations to an underlying backing cache [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java:11-49]().

### Diagram: Code Cache Entity and Delegation Model
```mermaid
graph TD
    ICodeCache["ICodeCache"] --> InMemoryCodeCache["InMemoryCodeCache"]
    ICodeCache --> NoOpCodeCache["NoOpCodeCache"]
    ICodeCache --> DelegateCodeCache["DelegateCodeCache"]
    DelegateCodeCache -->|wraps| BackingCache["ICodeCache backCache"]
```
Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/ICodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/InMemoryCodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/NoOpCodeCache.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/impl/DelegateCodeCache.java`

---

## 4. Metadata and Annotations
`ICodeAnnotation` and `ICodeMetadata` provide the underlying mechanism for UI interactivity (such as jumping to definitions, finding usages, and tooltips).

- **`ICodeAnnotation`**: Represents a marker attached to character offsets in the generated code. Its `AnnType` enumeration distinguishes between `CLASS`, `FIELD`, `METHOD`, `VAR`, `VAR_REF`, `DECLARATION`, `OFFSET`, and `END` [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java:1-17]().
- **`ICodeMetadata`**: Provides query methods to inspect annotations at specific character positions, search upwards or downwards in the buffer, retrieve node declarations (`getNodeAt`, `getNodeBelow`), and obtain line mappings [jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java:1-59]().

Sources: `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeAnnotation.java`, `jadx-with-jadxecute/jadx-core/src/main/java/jadx/api/metadata/ICodeMetadata.java`

---

