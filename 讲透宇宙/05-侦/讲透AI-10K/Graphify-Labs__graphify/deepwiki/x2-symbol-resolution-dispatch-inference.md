<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · extra page Symbol Resolution & Dispatch Inference · fetched 2026-11-19 -->

# Symbol Resolution & Dispatch Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/cargo_introspect.py](graphify/cargo_introspect.py)
- [graphify/csharp_dispatch.py](graphify/csharp_dispatch.py)
- [graphify/extractors/models.py](graphify/extractors/models.py)
- [graphify/extractors/resolution.py](graphify/extractors/resolution.py)
- [graphify/interface_dispatch.py](graphify/interface_dispatch.py)
- [graphify/pg_introspect.py](graphify/pg_introspect.py)
- [graphify/ruby_resolution.py](graphify/ruby_resolution.py)
- [graphify/swift_dispatch.py](graphify/swift_dispatch.py)
- [tests/fixtures/sample.cs](tests/fixtures/sample.cs)
- [tests/fixtures/sample.java](tests/fixtures/sample.java)
- [tests/test_cargo_introspect.py](tests/test_cargo_introspect.py)
- [tests/test_csharp_explicit_interface.py](tests/test_csharp_explicit_interface.py)
- [tests/test_csharp_interface_dispatch.py](tests/test_csharp_interface_dispatch.py)
- [tests/test_ejs_extractor.py](tests/test_ejs_extractor.py)
- [tests/test_import_extension_resolution.py](tests/test_import_extension_resolution.py)
- [tests/test_indirect_dispatch.py](tests/test_indirect_dispatch.py)
- [tests/test_js_import_resolution.py](tests/test_js_import_resolution.py)
- [tests/test_pg_introspect.py](tests/test_pg_introspect.py)
- [tests/test_phantom_external_import.py](tests/test_phantom_external_import.py)
- [tests/test_python_import_resolution.py](tests/test_python_import_resolution.py)
- [tests/test_python_imported_call_caller_collision.py](tests/test_python_imported_call_caller_collision.py)
- [tests/test_ruby_resolution.py](tests/test_ruby_resolution.py)
- [tests/test_rust_crate_use_scope.py](tests/test_rust_crate_use_scope.py)
- [tests/test_semantic_fragment_sanitize.py](tests/test_semantic_fragment_sanitize.py)
- [tests/test_src_layout_import_resolution.py](tests/test_src_layout_import_resolution.py)
- [tests/test_swift_protocol_dispatch.py](tests/test_swift_protocol_dispatch.py)
- [tests/test_ts_import_require.py](tests/test_ts_import_require.py)
- [tests/test_type_only_import_cycles.py](tests/test_type_only_import_cycles.py)

</details>



## Purpose and Scope

This page covers the mechanics of cross-file symbol resolution, interface and protocol dispatch inference, namespace isolation, phantom edge prevention, and confidence scoring tiers within `graphify`. When static AST extraction (`graphify/extract.py`) parses individual files in isolation, many relationships remain dangling or ambiguous—such as calls to callback functions passed by name, method calls through injected interfaces (`IReport.Build()`), or external package imports (`tailwindcss/colors`) that risk colliding with local files (`colors.py`). 

Graphify resolves these ambiguities using multi-pass graph rewriting, strict single-owner guards, ref-namespaced stubs, and confidence tiers (`EXTRACTED` vs `INFERRED`).

---

## 1. Cross-File Symbol Resolution & Indirect Dispatch

A function passed by name as a call argument (e.g., `pool.submit(handler)`, `threading.Thread(target=handler)`, or `map(handler, xs)`) represents a real dependency that a pure callee-only call scan misses `[tests/test_indirect_dispatch.py:1-11]()`. Graphify captures these dependencies by emitting a distinct `indirect_call` edge while leaving the precise `calls` relation untouched `[tests/test_indirect_dispatch.py:1-11]()`.

### Soundness Guards and Shadows
To prevent false positives where local variables or parameters share names with module-level functions, graphify implements strict soundness checks during indirect dispatch resolution:
- **Parameter Shadowing**: If `handler` is declared as a function parameter in the enclosing scope, it is treated as a local value rather than the module-level function `[tests/test_indirect_dispatch.py:101-118]()`.
- **Local Variable Binding**: If `handler` is assigned via a local statement (e.g., `handler = make()`), it does not trigger an indirect call edge to the module-level `handler()` `[tests/test_indirect_dispatch.py:119-140]()`.
- **Non-Callable Matching**: Data variables matching function names (e.g., a local dictionary `config = {"k": "v"}` matching `def config()`) are filtered out `[tests/test_indirect_dispatch.py:141-162]()`.

```mermaid
graph TD
    A["ExtractPython"] --> B["ScanCallArguments"]
    B --> C{"IsLocalBindingOrParam?"}
    C -- Yes --> D["SkipIndirectEdge"]
    C -- No --> E{"ResolvesToSingleCallable?"}
    E -- Yes --> F["EmitIndirectCallEdge"]
    E -- No --> G["DeferToCrossFileResolver"]

    subgraph "Sources"
      S1["tests/test_indirect_dispatch.py:1-179"]
      S2["graphify/extract.py:18-18"]
    end
```
**Figure 1**: Natural Language Space to Code Entity Space mapping for indirect dispatch evaluation in `extract_python` and `test_indirect_dispatch.py`.

Sources: `tests/test_indirect_dispatch.py:1-179`, `graphify/extract.py:18-18`

---

## 2. Interface & Protocol Dispatch Inference

Object-oriented codebases frequently invoke methods through interfaces or protocols (e.g., C# `_report.Build()` where `_report` is typed as `IReport`, or Swift `store.fetch()` where `store` is a `Store` protocol). Direct AST scans link call sites to the interface/protocol requirement node rather than the concrete implementation. Graphify bridges this gap using member-level interface dispatch inference (`graphify/interface_dispatch.py`, `graphify/csharp_dispatch.py` and `graphify/swift_dispatch.py`) `[graphify/interface_dispatch.py:1-38]`, `[tests/test_csharp_interface_dispatch.py:1-13]`, `[tests/test_swift_protocol_dispatch.py:1-14]`.

### The Single-Owner Guard & Confidence Tiers
The resolver links each interface or protocol requirement method to every implementing or conforming class's corresponding method, subject to these rules:
1. **Single-Owner Requirement**: An implementer is linked only if it owns exactly one method of that name (overloads matching parameter counts are paired correctly). Ambiguous implementers are skipped without suppressing clean siblings `[tests/test_csharp_interface_dispatch.py:129-155]()`.
2. **Confidence Degradation**: Confidence scores decrease as the number of competing implementers increases to reflect higher ambiguity, snapped to discrete extraction tiers (`_dispatch_confidence` in `graphify/interface_dispatch.py`) `[graphify/interface_dispatch.py:53-60]()`:
   - 1 Implementer: `0.85` confidence ("strong inference") `[graphify/interface_dispatch.py:49-49]()`.
   - 2 Implementers: `0.75` confidence `[graphify/interface_dispatch.py:49-49]()`.
   - 3+ Implementers: `0.65` confidence (weak inference floor) `[graphify/interface_dispatch.py:50-50]()`.

```mermaid
graph TD
    A["IReport.Build()"] -->|dispatches_to| B["Report.Build()"]
    C["Store.fetch()"] -->|dispatches_to| D["RemoteStore.fetch()"]
    C -->|dispatches_to| E["LocalStore.fetch()"]

    subgraph "Sources"
      S1["graphify/interface_dispatch.py:43-60"]
      S2["graphify/csharp_dispatch.py:1-40"]
      S3["graphify/swift_dispatch.py:1-47"]
    end
```
**Figure 2**: Natural Language Space to Code Entity Space mapping for interface and protocol method dispatch resolution (`resolve_interface_dispatch`, `_dispatch_confidence`).

Sources: `graphify/interface_dispatch.py:43-60`, `graphify/csharp_dispatch.py:1-40`, `graphify/swift_dispatch.py:1-47`

---

## 3. Type-Aware Resolution (Ruby & Dynamic Languages)

Languages lacking static type annotations like Ruby require type inference to prevent false positives and collisions on common method names like `run` or `transform` (`graphify/ruby_resolution.py`) `[graphify/ruby_resolution.py:1-22]`.

### Local Bindings and Receiver Types
- **`ClassName.new` Binding**: Extraction scans local assignments such as `p = Processor.new` and attaches `receiver_type = "Processor"` to the resulting raw call data structure `[graphify/ruby_resolution.py:1-15]()`.
- **Ambiguity Reassignment**: If a variable is reassigned to a different class (`p = Processor.new; p = Worker.new`), the receiver type is cleared to `None` to prevent unsafe dispatch `[tests/test_ruby_resolution.py:144-160]()`.
- **Ancestry Lookup**: The cross-file Ruby resolver (`resolve_ruby_member_calls`) verifies inheritance chains (`class Child < Parent`) to resolve instance methods safely at `EXTRACTED` confidence (`1.0`) when unique `[graphify/ruby_resolution.py:77-102]()`.

```mermaid
graph TD
    A["RubySourceCode"] --> B["ExtractRuby"]
    B --> C["CaptureRawCallReceiver"]
    C --> D{"AssignedOnceFromNew?"}
    D -- Yes --> E["AttachReceiverType"]
    D -- No --> F["ClearReceiverType"]
    E --> G["ResolveMemberCallByAncestorType"]

    subgraph "Sources"
      S1["graphify/ruby_resolution.py:1-22"]
      S2["tests/test_ruby_resolution.py:128-143"]
    end
```
**Figure 3**: Data flow for type-aware receiver resolution in Ruby.

Sources: `graphify/ruby_resolution.py:1-22`, `tests/test_ruby_resolution.py:128-143`

---

## 4. Phantom Edge Prevention & Namespace Guards

A frequent failure mode in multi-language or large monorepos is **phantom edge creation**: an unresolved bare import (e.g., `import colors from "tailwindcss/colors"` in a TypeScript file) shares a name with a local file (`backend/utils/colors.py`). Pre-migration alias indices register local file stems, causing dangling external imports to alias onto unrelated local files `[tests/test_phantom_external_import.py:1-13]`.

### Ref-Namespaced Stubs and TSConfig Resolution
Graphify prevents this by assigning a `ref` prefix to all external, unresolvable import targets (`graphify/extractors/resolution.py`) `[tests/test_phantom_external_import.py:31-40]()`:
- External specifiers (like `tailwindcss/colors` or `fs`) are transformed into stub identifiers starting with `ref` and marked `external = True` `[tests/test_phantom_external_import.py:189]()`.
- TypeScript path aliases are resolved recursively via `_read_tsconfig_aliases`, supporting `extends` chains, project references, and JSONC stripping (`_strip_jsonc`) for configurations generated by frameworks like SvelteKit and Vite `[graphify/extractors/resolution.py:99-155]()`.
- Module path resolution (`_resolve_js_import_path`) handles extensionless imports, directory index files (`index.ts`, `index.js`), and Svelte 5 rune files (`.svelte.ts`) with strict precedence `[graphify/extractors/resolution.py:53-97]()`.

```mermaid
graph TD
    A["ImportSpecifier"] --> B{"IsLocalFileOrDir?"}
    B -- Yes --> C["ResolveModulePathWithExtensions"]
    B -- No --> D{"MatchesTsConfigAlias?"}
    D -- Yes --> E["TranslateAliasPath"]
    D -- No --> F["AssignRefNamespacedStub"]
    F --> G["MarkExternalTrue"]

    subgraph "Sources"
      S1["graphify/extractors/resolution.py:53-155"]
      S2["tests/test_phantom_external_import.py:31-40"]
    end
```
**Figure 4**: Data flow for phantom edge prevention and TSConfig alias resolution.

Sources: `graphify/extractors/resolution.py:53-155`, `tests/test_phantom_external_import.py:31-40`

---

## 5. Crate & Module Scope Resolution (Rust & TypeScript)

In multi-crate Rust workspaces, a `use` statement referencing an external crate or a workspace member must not bind to a same-named local definition in an unrelated crate `[tests/test_rust_crate_use_scope.py:1-12]()`. 

Graphify inspects `Cargo.toml` manifests (`graphify/cargo_introspect.py`) to discover internal workspace dependencies and scope stub resolutions:
- **Workspace Crates**: `use a::Value;` successfully resolves to crate `a` when `a` is a declared path dependency or workspace member `[graphify/cargo_introspect.py:84-142]()`.
- **Crate Renaming**: Honors `package = "..."` dependency table overrides (e.g., `db = { path = "../storage", package = "internal-storage" }`), preventing dropped edges for renamed workspace deps `[graphify/cargo_introspect.py:157-167]()`.
- **External Stubs**: `use serde_json::Value;` remains an unbound, sourceless stub because `serde_json` is outside the scanned workspace crates, preventing false namespace binding to local structs `[tests/test_rust_crate_use_scope.py:65-72]()`.

Sources: `graphify/cargo_introspect.py:1-191`, `tests/test_rust_crate_use_scope.py:1-165`

---

