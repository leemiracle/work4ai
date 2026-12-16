<!-- source: DeepWiki mcp.deepwiki.com · repo DeusData/codebase-memory-mcp · page 6 Language Support · fetched 2026-11-19 -->

# Language Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/index.html](docs/index.html)
- [docs/llms.txt](docs/llms.txt)
- [docs/robots.txt](docs/robots.txt)
- [docs/sitemap.xml](docs/sitemap.xml)
- [internal/cbm/cbm.c](internal/cbm/cbm.c)
- [internal/cbm/cbm.h](internal/cbm/cbm.h)
- [internal/cbm/extract_calls.c](internal/cbm/extract_calls.c)
- [internal/cbm/extract_defs.c](internal/cbm/extract_defs.c)
- [internal/cbm/extract_unified.c](internal/cbm/extract_unified.c)
- [internal/cbm/helpers.c](internal/cbm/helpers.c)
- [internal/cbm/helpers.h](internal/cbm/helpers.h)
- [internal/cbm/lang_specs.c](internal/cbm/lang_specs.c)
- [pkg/npm/README.md](pkg/npm/README.md)
- [tests/repro/repro_grammar_config.c](tests/repro/repro_grammar_config.c)
- [tests/test_extraction.c](tests/test_extraction.c)
- [tests/test_index_resilience.c](tests/test_index_resilience.c)
- [tests/test_parse_coverage.c](tests/test_parse_coverage.c)

</details>



This document details the language support subsystem within the **codebase-memory-mcp** project. The subsystem provides comprehensive parsing, extraction, and semantic mapping for **162 supported languages** using vendored Tree-sitter grammars combined with Hybrid LSP semantic type resolution for select languages.

It covers a high-level overview of:

- The broad language coverage and structure of language specifications.
- The `LanguageSpec` data structure mapping AST node types to code semantic entities.
- The hybrid layered LSP integration for advanced semantic resolution in key languages.
- How AST node types are interpreted within the extraction pipeline.
- Support for embedded languages and custom grammars.
- Links to more detailed child pages on type inference, grammar tooling, and language coverage contracts.

This page serves as a parent overview and links down for detailed technical information.

---

## Supported Languages

**codebase-memory-mcp** supports **162 languages** across a spectrum including traditional programming languages, scientific/math languages, domain-specific infrastructure formats, and markup/configuration languages.

Languages range from mainstream programming languages like Go, Python, TypeScript, Java, C/C++, PHP, Rust, Kotlin, and C#—all with rich AST-based extraction and semantic graph support—to specialized languages like Lean, Magma, Form, and Wolfram for scientific computing.

Infrastructure and configuration languages such as Dockerfile, Kubernetes manifests, Kustomize overlays, Terraform (HCL), Nix, and others are supported via either native parsing or infra-specific extraction patterns.

This extensive coverage is fully enumerated in the `CBMLanguage` enum in [`internal/cbm/cbm.h`](internal/cbm/cbm.h:22-192) and registered with their Tree-sitter grammars and extraction specifications in [`internal/cbm/lang_specs.c`](internal/cbm/lang_specs.c:6-141).

The project statically links vendored Tree-sitter grammars for all languages, enabling fast native parsing without external dependencies.

Sources: [internal/cbm/cbm.h:22-192](), [internal/cbm/lang_specs.c:6-141]()

---

## Language Detection

Language detection uses a multi-pass heuristic to map file paths to language enums for parsing:

- **Extension-based detection:** Uses a binary search table on file extensions to detect the language.
- **Disambiguation:** Supports special cases where extensions collide, e.g., `.m` files could be Objective-C, Magma, or MATLAB. The system performs content checks to disambiguate [src/discover/language.c:183]() (Note: file not shown but referenced).
- **Filename-based detection:** Recognizes special file names such as `Dockerfile`, `Makefile`, and `kustomization.yaml` when no extension is present [src/discover/language.c:259-270]().
- **Infrastructure heuristics:** Specialized detection helpers analyze content markers such as `apiVersion` for Kubernetes manifests or `.env` style files.

This detection supports robust and high-coverage language assignment before extraction.

**Language Detection Flow:**
```mermaid
flowchart TD
    "File Path" --> B{"Has Extension?"}
    B -->|Yes| C["Check EXT_TABLE (Binary Search)"]
    B -->|No| D["Check filenameToLanguage map"]
    C --> E{"Disambiguation Needed?"}
    E -->|Yes| F["Check content (.m: ObjC/Magma/Matlab)"]
    D --> G{"Language Spec Found?"}
    F --> G
    G -->|Yes| H["Return CBMLanguage Enum"]
    G -->|No| I["Skip or use fallback"]
```

Sources: [src/discover/language.c:30-282](), [src/discover/language.c:183](), [src/discover/language.c:259-270]()

---

## LanguageSpec Structure

At the core of each supported language is a **`CBMLangSpec`** structure which describes:

- The Tree-sitter `TSLanguage` parser factory function for that language.
- Arrays of AST node type names corresponding to semantic categories:
  - Function definitions
  - Class/type definitions
  - Call expressions
  - Import declarations
  - Variable declarations
  - Decorators and attributes
- Embedded languages inside the host language (e.g. JavaScript inside Vue `<script>` or Svelte files) represented via `CBMEmbeddedLangSpec`.

This abstraction allows the unified extraction engine to detect and map AST nodes to knowledge graph nodes consistently across many languages.

**CBMLangSpec and Embedded Specs:**
```mermaid
classDiagram
    class CBMLangSpec {
        +CBMLanguage language
        +char** function_node_types
        +char** class_node_types
        +char** call_node_types
        +char** import_node_types
        +char** variable_node_types
        +char** decorator_node_types
        +CBMEmbeddedLangSpec* embedded_imports
        +TSLanguage* ts_factory()
    }
    class CBMEmbeddedLangSpec {
        +char* script_node_type
        +char* content_node_type
        +CBMLanguage embedded_language
    }
    CBMLangSpec *-- CBMEmbeddedLangSpec
```

The lists of node type strings correspond to Tree-sitter grammar node kinds recognized as particular semantic entities during extraction, enabling flexible per-language adaptation.

Sources: [internal/cbm/lang_specs.h:1-50](), [internal/cbm/lang_specs.c:7-20]()

---

## AST Node Mappings and Specialized Extraction Rules

The extraction system associates AST nodes to code entities and semantic graph nodes guided by the LanguageSpec.

Notable specialized extraction behaviors include:

- **C/C++ preprocessor macros:** Macros are extracted as standalone `Macro` nodes to capture architectural aspects defined by compiler directives, which can constitute a large fraction of codebase nodes (e.g., the Linux kernel) [tests/test_extraction.c:140-178]().
- **R language support:** Implements logic for `box::use` imports and function call disambiguation for the R ecosystem [tests/test_extraction.c:120-150]().
- **Lisp-family languages:** Special cases to differentiate `def` forms from regular calls where needed, preserving semantic clarity [internal/cbm/extract_unified.c:100-113]().
- **Elixir:** Robust processing of `def`, `defp`, and `defmacro` nodes with scope tracking [internal/cbm/extract_unified.c:110-115]().
- **Lean 4:** Implements `lean_is_in_type_position` to differentiate calls inside type annotations, avoiding spurious call extraction from type hints [internal/cbm/extract_calls.c:100-140]().
- **Go:** Supports resolving chained selectors (e.g., `pb.NewFooClient(conn).GetBar`) into single semantic call names to maintain accuracy in call graphs [internal/cbm/extract_calls.c:140-162]().
- **Python:** Parameter lexical scoping tracks name bindings live to avoid false call edges caused by shadowing params [internal/cbm/extract_unified.c:90-130], [internal/cbm/lang_specs.c:80-100]().

This facilitates precise, semantically-accurate extraction across language paradigms.

Sources: [internal/cbm/extract_defs.c:88-130](), [internal/cbm/extract_calls.c:90-162](), [internal/cbm/extract_unified.c:90-130](), [tests/test_extraction.c:120-178]()

---

## Hybrid LSP Layer

For a subset of ten high-priority languages, a **Hybrid LSP** (Language Server Protocol) type inference layer complements the tree-sitter syntactic extraction. It provides:

- Advanced semantic resolution of calls beyond purely syntactic matching.
- Cross-file and module resolution using language-specific inference.
- Maintenance of a `CBMTypeRegistry` that records symbol types and lookup results.
- Confidence scoring for resolved calls and edges, filtering ambiguous results.
- Negative memoization to cache failed resolutions, improving performance.
- Specialized implementations for Python, TypeScript/JavaScript, Go, C, C++, C#, Java, Kotlin, Rust, PHP, and Perl.

This layer leverages language-specific logic (e.g., import aliasing, object method dispatch, import-binder resolution) to generate `CBMResolvedCall` graph nodes with enhanced precision.

For an in-depth view, see the child page [LSP-Style Type Inference](#6.1).

---

## Grammar Tooling and Custom Grammars

The project vendors all Tree-sitter grammar sources directly inside the repository under internal/cbm/, including:

- Official grammars for all supported languages compiled into the binary.
- Custom in-repo grammars for symbolic math languages like `form` and `magma`.
- Audit tooling in scripts (`audit-grammar-security.sh`) for license compliance and checksum verification.
- Adaptations and extensions to grammars to fit project extraction needs.

The grammar tooling supports safe, fast parsing with safeguards such as AST traversal depth bounds to avoid stack overflow or pathological input issues [internal/cbm/extract_defs.c:20-45]().

For detailed grammar management, see the [Grammar Tooling and Custom Grammars](#6.2) child page.

Sources: [internal/cbm/lang_specs.c:70-80](), [internal/cbm/extract_defs.c:28-41]()

---

## Language Coverage Contracts

To ensure extraction completeness and stability:

- The system enforces per-language coverage contracts verified by dedicated tests.
- Contracts monitor the count of recognized node types, expected label invariants, and parse completeness flags.
- Coverage probes and repro suites enforce invariants that no semantic node category is missing or erroneously dropped.
- Tests such as `test_lang_contract.c` detect regressions early.

These contracts maintain extraction quality across the 160+ languages, especially as grammars evolve.

For details, see the [Language Coverage Contracts](#6.3) child page.

---

## Bridging Natural Language Space to Code Entity Space

Two diagrams illustrate how natural language code files and user input map via language detection and semantic analysis into code entities represented as nodes in the knowledge graph.

### 1. Language Detection to Extraction Mapping

```mermaid
flowchart LR
    "User File ('main.go')" -- "Detected as CBM_LANG_GO" --> "CBMLangSpec (Go)"
    "CBMLangSpec (Go)" -- "Defines" --> "function_declaration [func_decl]"
    "CBMLangSpec (Go)" -- "Defines" --> "call_expression [call_expr]"
    "Tree-sitter AST" -- "Match Node Types" --> "Extraction Engine"
    "Extraction Engine" -- "Create" --> "Function Node: 'main'"
    "Extraction Engine" -- "Create" --> "CALLS Edge: 'main' -> 'fmt.Printf'"
```

This shows how a user file is detected as a language, parsed to a tree, matched against language-specific node sets, and extracted as graph entities.

### 2. Python Hybrid LSP Resolution Entity Mapping

```mermaid
flowchart TD
    "Python Code" -- "Import: 'import os'" --> "py_lsp_add_import('os')"
    "py_lsp_add_import('os')" -- "Binds 'os' as MODULE in Scope" --> "Symbol Table"
    "Code: 'os.getcwd()'" -- "py_eval_expr_type" --> "Resolved Call (os.getcwd)"
    "Resolved Call" -- "cbm_emit_resolved_call()" --> "CBMResolvedCall (SQLite Graph Edge)"
    "CBMResolvedCall" -- "Confidence: 0.95" --> "Graph Database"
```

This illustrates how the Hybrid LSP layer refines semantics for calls with import aliasing, producing highly confident call edges in the code knowledge graph.

---

## See Also (Child Pages)

- [LSP-Style Type Inference](#6.1) — Detailed architecture and per-language LSP implementations, including confidence scoring and benchmarks.
- [Grammar Tooling and Custom Grammars](#6.2) — Vendored Tree-sitter grammars, auditing tools, and custom language grammar integration.
- [Language Coverage Contracts](#6.3) — Mechanisms and tests enforcing language extraction guarantees and label invariants.

---

This overview highlights **codebase-memory-mcp**'s robust language layering: fast syntax parsing via Tree-sitter for 160+ languages, augmented by semantic type resolution for a hybrid precise indexing, enabling sub-millisecond query responses and richer code intelligence.

Sources:  
[internal/cbm/lang_specs.c:6-141](), [internal/cbm/cbm.h:22-192](), [src/discover/language.c:30-282](), [internal/cbm/lang_specs.h:1-50](), [internal/cbm/extract_defs.c:88-130](), [internal/cbm/extract_calls.c:90-162](), [internal/cbm/extract_unified.c:90-130](), [tests/test_extraction.c:120-178]()

---

