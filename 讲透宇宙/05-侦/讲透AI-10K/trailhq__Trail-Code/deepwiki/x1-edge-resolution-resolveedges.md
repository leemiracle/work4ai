<!-- source: DeepWiki mcp.deepwiki.com · repo trailhq/Trail-Code · extra page Edge Resolution (resolveEdges) · fetched 2026-11-19 -->

# Edge Resolution (resolveEdges)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/graph/extract.ts](src/graph/extract.ts)
- [src/graph/resolve.ts](src/graph/resolve.ts)
- [src/graph/types.ts](src/graph/types.ts)
- [test/graph-cross-language.test.ts](test/graph-cross-language.test.ts)
- [test/graph-java.test.ts](test/graph-java.test.ts)
- [test/graph-php.test.ts](test/graph-php.test.ts)
- [test/graph-resolve-typed.test.ts](test/graph-resolve-typed.test.ts)

</details>



## Purpose and Scope

The edge resolution subsystem (`resolveEdges`) is responsible for converting raw, unresolved edge intents (`RawEdge`) produced during Tier-1 AST extraction into concrete, validated graph edges (`EdgeV1`) by matching symbol names, specifiers, and types against a comprehensive whole-repository node index [src/graph/resolve.ts:1-14](). 

This page covers the core mechanisms of edge resolution: repository-wide name indexing, language family isolation, owner-qualified method resolution, heritage and inheritance walking, language-specific import resolvers, and ambiguity handling strategies designed to prevent graph hub inflation and false-positive cross-language edges.

Sources: `src/graph/resolve.ts`, `src/graph/extract.ts`

---

## Name Indexes and Data Structures

When `resolveEdges` initializes, it indexes all parsed nodes (`NodeV1[]`) into several specialized lookup structures to support O(1) or O(log N) resolution across different linguistic contexts [src/graph/resolve.ts:101-137]().

| Index Variable | Key Structure | Purpose |
| :--- | :--- | :--- |
| `globalName` | `Map<string, NodeV1[]>` | Maps bare symbol names to all definitions sharing that name across the repo. |
| `perFileName` | `Map<string, Map<string, NodeV1[]>>` | Scopes name lookup to a specific file path, giving same-file matches highest precedence. |
| `ownerMethod` | `Map<string, NodeV1[]>` | Maps `"Owner.method"` to candidate method nodes for typed member calls [src/graph/resolve.ts:109-111](). |
| `goFilesByDir` | `Map<string, string[]>` | Maps Posix directories to their `.go` file node IDs for package-based import resolution [src/graph/resolve.ts:112-113](). |
| `javaFilesBySuffix` | `Map<string, string[]>` | Maps package path suffixes (`com/acme/Foo.java`) to file node IDs for fully-qualified Java imports [src/graph/resolve.ts:114-118](). |
| `cFilesBySuffix` | `Map<string, string[]>` | Maps header path suffixes (`net/socket.h`, `socket.h`) for `#include` resolution [src/graph/resolve.ts:119-122](). |
| `phpFilesBySuffix` | `Map<string, string[]>` | Maps PSR-4 class namespace suffixes (`Models/User.php`) for PHP use statements [src/graph/resolve.ts:127-130](). |

Sources: `src/graph/resolve.ts`

---

## Language Families and Interop Boundaries

Name resolution in large multi-language repositories can lead to severe false-positive couplings if performed language-blindly. For instance, a Go file calling the builtin `make(...)` has no explicit in-repo definition; a naive global search might match a frontend test helper named `make` in a TypeScript file, erroneously pulling the entire backend into the frontend's blast radius [src/graph/resolve.ts:39-54]().

To prevent this, `resolveEdges` enforces **Language Families** (`FAMILIES`), grouping languages that genuinely interoperate on shared classpaths or headers while isolating all others [src/graph/resolve.ts:55-84]().

```mermaid
graph TD
    sub5["NaturalLanguageSpace: Polyglot Go/TS Repository"] -->|Extraction| sub6["CodeEntitySpace: RawEdge Intents"]
    
    sub6 --> check{"familyOf(file) == familyOf(candidatePath)?"}
    
    check -->|Match| allowed["Resolve Edge Confidentially"]
    check -->|Mismatch| dropped["Drop Cross-Family Edge Intent"]
    
    style sub5 stroke:#333,stroke-width:2px
    style sub6 stroke:#333,stroke-width:2px
    style check stroke:#333,stroke-width:2px
    style allowed stroke:#333,stroke-width:2px
    style dropped stroke:#333,stroke-width:2px
```

### Defined Interoperability Families
1. **TypeScript Family**: `["typescript", "tsx"]` (TypeScript, TSX, and JavaScript files import and call each other freely) [src/graph/resolve.ts:56]().
2. **JVM Family**: `["java", "kotlin", "scala", "clojure"]` (Interoperable on a shared JVM classpath) [src/graph/resolve.ts:57]().
3. **C/C++ Family**: `["c", "cpp"]` (Share header files and include directives) [src/graph/resolve.ts:58]().
4. **Isolated Languages**: Python, Go, Swift, PHP, and R stand alone; cross-family calls are systematically dropped [src/graph/resolve.ts:39-61]().

Sources: `src/graph/resolve.ts`, `test/graph-cross-language.test.ts`

---

## Owner-Qualified Method Index and Typed Member Resolution

Member calls (`obj.foo()`) require stricter resolution criteria than bare function calls because a unique bare method name across a repository provides no proof about the receiver's type [src/graph/resolve.ts:5-13](). 

### Resolution Rules for Member Calls
* **Receiver Type Required**: Untyped member calls (where `recvType` is missing or resolves to a generic built-in container like `dict` or `Map`) are dropped rather than guessed via bare-name fallback [test/graph-resolve-typed.test.ts:36-101]().
* **Owner Qualification**: When `viaMember: true` and `recvType` are present, `resolveEdges` queries the `ownerMethod` index using `"Owner.method"` keys [src/graph/resolve.ts:109-111]().
* **Heritage Inheritance**: If an explicit `extends` or `implements` relationship is established for the class, inheritance walking climbs the type hierarchy to locate inherited methods on parent classes [test/graph-resolve-typed.test.ts:43-51]().

```mermaid
graph TD
    sub1["NaturalLanguageSpace: Python FastAPI App"] -->|RawEdge| sub2["CodeEntitySpace: t.py#test_x calls include_router via FastAPI"]
    
    sub2 --> parse["Check viaMember & recvType"]
    parse --> hasRecv{"recvType == 'FastAPI'?"}
    
    hasRecv -->|Yes| query["Query ownerMethod index for 'FastAPI.include_router'"]
    hasRecv -->|No| drop["Drop Un-typed Ambiguous Member Call"]
    
    query --> matchFound{"Unique Match Found?"}
    matchFound -->|Same File| ext["Confidence: extracted"]
    matchFound -->|Cross File| inf["Confidence: inferred"]
    matchFound -->|Ambiguous / Multiple| dropAmb["Drop to Avoid Hub Inflation"]

    style sub1 stroke:#333,stroke-width:2px
    style sub2 stroke:#333,stroke-width:2px
    style parse stroke:#333,stroke-width:2px
    style hasRecv stroke:#333,stroke-width:2px
    style query stroke:#333,stroke-width:2px
    style matchFound stroke:#333,stroke-width:2px
    style ext stroke:#333,stroke-width:2px
    style inf stroke:#333,stroke-width:2px
    style drop stroke:#333,stroke-width:2px
    style dropAmb stroke:#333,stroke-width:2px
```

Sources: `src/graph/resolve.ts`, `test/graph-resolve-typed.test.ts`

---

## Import Resolvers per Language

Language-specific import specifiers are translated into explicit `imports` or `references` edges using contextual path and module mappings:

* **Go Modules**: Uses `goModules` configuration from `go.mod` files to map import package paths (`example.com/app/pkg/util`) to in-repo directories relative to the owning module root [src/graph/resolve.ts:88-99, 131-137]().
* **Java Package Suffixes**: Matches fully-qualified import specifiers against path suffixes (`com/acme/Foo.java`), accommodating project source root conventions (`src/main/java/`) [src/graph/resolve.ts:114-118]().
* **C/C++ Includes**: Resolves `#include` targets through include directories (`-I`) by matching relative header path suffixes [src/graph/resolve.ts:119-122]().
* **PHP PSR-4 Namespaces**: Maps `use App\Models\User` namespace specifiers to corresponding file path suffixes [src/graph/resolve.ts:127-130]().

Sources: `src/graph/resolve.ts`

---

## Ambiguity Handling and Confidence Model

To ensure graph reliability, `resolveEdges` implements a strict provenance and confidence model (`Confidence`) [src/graph/resolve.ts:5-14]():

| Confidence Level | Provenance Description |
| :--- | :--- |
| `extracted` | The target is absolute and unambiguous — a same-file match, an explicit import specifier, or structural containment. |
| `inferred` | A cross-file bare function or typed member call resolved via a unique global name match. |
| `lsp_resolved` / `lsp_dispatch` | Compiler-grade resolutions promoted via optional LSP enrichment passes (`graft build --lsp`) [src/graph/types.ts:34-40](). |

### Ambiguity Policy
* **Drop Over Guessing**: If a cross-file reference matches multiple definitions across different files and no local import or type binding disambiguates it, the edge is **dropped entirely** rather than guessed [src/graph/resolve.ts:10-13]().
* **Preventing Hub Inflation**: Dropping ambiguous cross-file calls prevents central utility names (such as `log`, `set`, or `get`) from generating false incoming edges across unrelated modules, keeping repository maps and blast radiuses precise [test/graph-resolve-typed.test.ts:111-134]().

Sources: `src/graph/resolve.ts`, `src/graph/types.ts`, `test/graph-resolve-typed.test.ts`

---

