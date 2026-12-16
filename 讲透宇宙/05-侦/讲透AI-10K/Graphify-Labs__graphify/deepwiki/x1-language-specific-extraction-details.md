<!-- source: DeepWiki mcp.deepwiki.com · repo Graphify-Labs/graphify · extra page Language-Specific Extraction Details · fetched 2026-11-19 -->

# Language-Specific Extraction Details

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphify/extractors/apex.py](graphify/extractors/apex.py)
- [graphify/extractors/bash.py](graphify/extractors/bash.py)
- [graphify/extractors/blade.py](graphify/extractors/blade.py)
- [graphify/extractors/cobol.py](graphify/extractors/cobol.py)
- [graphify/extractors/csharp.py](graphify/extractors/csharp.py)
- [graphify/extractors/dart.py](graphify/extractors/dart.py)
- [graphify/extractors/dm.py](graphify/extractors/dm.py)
- [graphify/extractors/elixir.py](graphify/extractors/elixir.py)
- [graphify/extractors/fortran.py](graphify/extractors/fortran.py)
- [graphify/extractors/go.py](graphify/extractors/go.py)
- [graphify/extractors/julia.py](graphify/extractors/julia.py)
- [graphify/extractors/markdown.py](graphify/extractors/markdown.py)
- [graphify/extractors/objc.py](graphify/extractors/objc.py)
- [graphify/extractors/ocaml.py](graphify/extractors/ocaml.py)
- [graphify/extractors/pascal.py](graphify/extractors/pascal.py)
- [graphify/extractors/pascal_forms.py](graphify/extractors/pascal_forms.py)
- [graphify/extractors/powershell.py](graphify/extractors/powershell.py)
- [graphify/extractors/r.py](graphify/extractors/r.py)
- [graphify/extractors/razor.py](graphify/extractors/razor.py)
- [graphify/extractors/rust.py](graphify/extractors/rust.py)
- [graphify/extractors/sln.py](graphify/extractors/sln.py)
- [graphify/extractors/solidity.py](graphify/extractors/solidity.py)
- [graphify/extractors/sql.py](graphify/extractors/sql.py)
- [graphify/extractors/vbnet.py](graphify/extractors/vbnet.py)
- [graphify/extractors/zig.py](graphify/extractors/zig.py)
- [graphify/go_dispatch.py](graphify/go_dispatch.py)
- [graphify/markdown_resolution.py](graphify/markdown_resolution.py)
- [graphify/symbol_resolution.py](graphify/symbol_resolution.py)
- [tests/fixtures/new_languages/sample.cob](tests/fixtures/new_languages/sample.cob)
- [tests/fixtures/new_languages/sample.r](tests/fixtures/new_languages/sample.r)
- [tests/fixtures/new_languages/sample.vb](tests/fixtures/new_languages/sample.vb)
- [tests/fixtures/sample.ex](tests/fixtures/sample.ex)
- [tests/fixtures/sample.sv](tests/fixtures/sample.sv)
- [tests/fixtures/sample_inherited.dfm](tests/fixtures/sample_inherited.dfm)
- [tests/fixtures/sample_inherited.lfm](tests/fixtures/sample_inherited.lfm)
- [tests/fixtures/sample_transaction.sql](tests/fixtures/sample_transaction.sql)
- [tests/test_blade_extractor.py](tests/test_blade_extractor.py)
- [tests/test_c_include_resolution.py](tests/test_c_include_resolution.py)
- [tests/test_cobol_extractor.py](tests/test_cobol_extractor.py)
- [tests/test_confidence.py](tests/test_confidence.py)
- [tests/test_cpp_preprocess.py](tests/test_cpp_preprocess.py)
- [tests/test_csharp_enum_members.py](tests/test_csharp_enum_members.py)
- [tests/test_csharp_extension_keyword_types.py](tests/test_csharp_extension_keyword_types.py)
- [tests/test_csharp_member_nodes.py](tests/test_csharp_member_nodes.py)
- [tests/test_csharp_overloads.py](tests/test_csharp_overloads.py)
- [tests/test_csharp_partial_classes.py](tests/test_csharp_partial_classes.py)
- [tests/test_csharp_type_resolution.py](tests/test_csharp_type_resolution.py)
- [tests/test_dart.py](tests/test_dart.py)
- [tests/test_dart_typedef.py](tests/test_dart_typedef.py)
- [tests/test_dart_underscore_ids.py](tests/test_dart_underscore_ids.py)
- [tests/test_dotnet.py](tests/test_dotnet.py)
- [tests/test_elixir_defdelegate.py](tests/test_elixir_defdelegate.py)
- [tests/test_elixir_keyword_def_calls.py](tests/test_elixir_keyword_def_calls.py)
- [tests/test_elixir_qualified_calls.py](tests/test_elixir_qualified_calls.py)
- [tests/test_elixir_unqualified_call_scope.py](tests/test_elixir_unqualified_call_scope.py)
- [tests/test_extractor_scan_root_context.py](tests/test_extractor_scan_root_context.py)
- [tests/test_file_id_collision_4854.py](tests/test_file_id_collision_4854.py)
- [tests/test_file_node_id_spec.py](tests/test_file_node_id_spec.py)
- [tests/test_frontmatter_and_ssrf_hardening.py](tests/test_frontmatter_and_ssrf_hardening.py)
- [tests/test_go_interface_dispatch.py](tests/test_go_interface_dispatch.py)
- [tests/test_go_interface_methods.py](tests/test_go_interface_methods.py)
- [tests/test_go_method_value_indirect_calls.py](tests/test_go_method_value_indirect_calls.py)
- [tests/test_go_qualified_resolution.py](tests/test_go_qualified_resolution.py)
- [tests/test_go_receiver_member_calls.py](tests/test_go_receiver_member_calls.py)
- [tests/test_go_same_file_receiver_calls.py](tests/test_go_same_file_receiver_calls.py)
- [tests/test_incremental.py](tests/test_incremental.py)
- [tests/test_java_nested_type_identity.py](tests/test_java_nested_type_identity.py)
- [tests/test_kotlin_java_call_edges_4935.py](tests/test_kotlin_java_call_edges_4935.py)
- [tests/test_markdown_code_spans.py](tests/test_markdown_code_spans.py)
- [tests/test_multilang.py](tests/test_multilang.py)
- [tests/test_node_id_canonical.py](tests/test_node_id_canonical.py)
- [tests/test_objc_callable_markers.py](tests/test_objc_callable_markers.py)
- [tests/test_objc_category_interfaces.py](tests/test_objc_category_interfaces.py)
- [tests/test_objc_enum_declarations.py](tests/test_objc_enum_declarations.py)
- [tests/test_objc_member_calls.py](tests/test_objc_member_calls.py)
- [tests/test_objc_property_ivar_receivers.py](tests/test_objc_property_ivar_receivers.py)
- [tests/test_ocaml.py](tests/test_ocaml.py)
- [tests/test_office_limits.py](tests/test_office_limits.py)
- [tests/test_ollama.py](tests/test_ollama.py)
- [tests/test_ollama_native_chat.py](tests/test_ollama_native_chat.py)
- [tests/test_ollama_retry_cap.py](tests/test_ollama_retry_cap.py)
- [tests/test_pascal.py](tests/test_pascal.py)
- [tests/test_paths.py](tests/test_paths.py)
- [tests/test_r_extractor.py](tests/test_r_extractor.py)
- [tests/test_rust_case_collisions.py](tests/test_rust_case_collisions.py)
- [tests/test_rust_macro_argument_calls.py](tests/test_rust_macro_argument_calls.py)
- [tests/test_rust_scoped_call_resolution.py](tests/test_rust_scoped_call_resolution.py)
- [tests/test_rust_self_member_calls.py](tests/test_rust_self_member_calls.py)
- [tests/test_rust_type_alias_union.py](tests/test_rust_type_alias_union.py)
- [tests/test_rust_use_trees.py](tests/test_rust_use_trees.py)
- [tests/test_solidity_extractor.py](tests/test_solidity_extractor.py)
- [tests/test_solidity_inherited_calls.py](tests/test_solidity_inherited_calls.py)
- [tests/test_source_file_encoding.py](tests/test_source_file_encoding.py)
- [tests/test_sql_comma_joins_and_dblink.py](tests/test_sql_comma_joins_and_dblink.py)
- [tests/test_sql_oracle_editionable.py](tests/test_sql_oracle_editionable.py)
- [tests/test_sql_oracle_packages.py](tests/test_sql_oracle_packages.py)
- [tests/test_sql_tsql_procedures.py](tests/test_sql_tsql_procedures.py)
- [tests/test_symbol_resolution.py](tests/test_symbol_resolution.py)
- [tests/test_variadic_param_refs.py](tests/test_variadic_param_refs.py)
- [tests/test_vbnet_extractor.py](tests/test_vbnet_extractor.py)

</details>



This page provides a deep dive into the language-specific nuances of the `graphify` extraction pipeline across the `graphify/extractors/` plugin package and fixture-based test coverage. While the core engine uses a generic tree-sitter approach via `extract.py` and the `extractors/` plugin package, high-fidelity graph construction requires handling language-specific patterns such as TypeScript/JSX advanced handling, C++/Objective-C header pairing, C#/.NET type resolution (`graphify/extractors/csharp.py`), Ruby mixin-aware member call resolution (`graphify/ruby_resolution.py`), Rust prelude filtering (`graphify/extractors/rust.py`), Go predeclared handling (`graphify/extractors/go.py`), Solidity contract/free function parsing (`graphify/extractors/solidity.py`), and specialized plugin extractors for SQL (`graphify/extractors/sql.py`), Bash (`graphify/extractors/bash.py`), Terraform, Elixir (`graphify/extractors/elixir.py`), and others.

---

## TypeScript, JSX & Svelte

TypeScript extraction handles modern frontend patterns, complex module resolution, and closure-scoped binding analysis. This includes support for `.ts`, `.tsx`, and `.svelte` files with layered extension resolution:

- **Import Resolution**: Extensionless imports and directory `index.ts` files are resolved by attempting known extension order (`.ts`, `.tsx`, `.js`, `.jsx`, `.svelte.ts`, `.svelte.js`). The latter extensions are relevant for Svelte framework 5 'rune' files [tests/test_multilang.py:47-97]().
- **Callback Body Extraction**: The extractor tracks the topmost closure node in initializers to capture function calls inside callback bodies passed to module-level wrappers such as `wrapper(async () => { ... })`. This is key to capturing call relations inside async callbacks or event handlers wrapped by higher-order functions [tests/test_js_callback_calls.py:1-114]().
- **Dynamic Imports**: It supports detecting dynamic `await import('...')` usage even inside nested named functions, avoiding missing these important dependencies critical for understanding module boundaries and dynamic loading behaviors. To handle cases where dynamic imports cannot attach call edges structurally, a rescue pass at the file level emits `dynamic_import` edges [tests/test_js_dynamic_imports.py:38-140]().

Sources: [tests/test_multilang.py:47-97](), [tests/test_js_callback_calls.py:1-114](), [tests/test_js_dynamic_imports.py:38-140]()

---

## Ruby Type-Aware Resolution

Ruby's dynamic and untyped nature makes naive resolution by globally unique method names brittle. Graphify addresses this by basing resolution on inferred receiver types extracted from local variable assignments [graphify/ruby_resolution.py:1-21]():

- **Member Call Typing**: When a call `p.run` appears, the extractor infers the receiver's type by looking at bindings of the form `p = ClassName.new`. The `receiver_type` is annotated on the extracted `raw_call`, enabling the resolver to map calls precisely to the correct class' method node, even amidst method name collisions [graphify/ruby_resolution.py:1-21](), [tests/test_ruby_resolution.py:128-142]().
- **Mixin Resolution**: For Ruby mixins (`include`, `extend`, `prepend`), the resolver tries to resolve the module reference under each enclosing lexical scope of the including class, moving innermost outward, followed by a top-level lookup, to capture mixin imports realistically [graphify/ruby_resolution.py:77-170]().
- **Constant Receivers**: Constant paths like `Billing::Rounding` are resolved to module or class nodes even when they own no methods themselves, enabling accurate call resolution to constants as receivers [graphify/ruby_resolution.py:55-60]().

All resolved edges are at `EXTRACTED` confidence (1.0) ensuring high precision. This approach prevents false positives from name collisions or ambiguous calls [graphify/ruby_resolution.py:10-12]().

Sources: [graphify/ruby_resolution.py:1-170](), [tests/test_ruby_resolution.py:1-211]()

---

## C# / .NET Project Resolution

C# presents complex project structures, requiring detailed extraction and resolution strategies via `graphify/extractors/csharp.py`:

- **Partial Class Merging**: Partial classes split across files are unified by indexing canonical nodes by `(assembly, namespace, label)` keys [graphify/extractors/csharp.py:19-84](). This collapses multiple partial declarations into a single node, associating all their members correctly, as verified by tests [tests/test_csharp_type_resolution.py:36-55]().
- **Receiver-Typed Member-Call Resolution**: Calls such as `_server.Save()` resolve by receiver type (field/property/parameter/local variable), not by naive name matching. This avoids misbinding to unrelated types sharing the same method name, e.g., avoids `_server.Save()` resolving to `Cache.Save()` [tests/test_csharp_type_resolution.py:57-88]().
- **Namespace Awareness**: Using directives and namespaces disambiguate types with identical simple names [graphify/extractors/csharp.py:103-176](). For example, if `WeaponData` is defined in `Game.Core` and `Game.UI`, a caller with `using Game.Core;` resolves `WeaponData` to `Game.Core.WeaponData` rather than `Game.UI` [tests/test_csharp_type_resolution.py:70-87]().
- **Project Files Support**: `.sln`, `.slnx`, and `.csproj` files are extracted to capture project dependency graphs and NuGet package references. Solution folders are abstracted as virtual groups with relative path IDs, avoiding leakage of local absolute directory paths [tests/test_dotnet.py:28-74]().
- **XAML & Razor**: The system maps XAML's `x:Class` attributes to code-behind partial classes and extracts embedded C# blocks in Razor `.razor` files to integrate UI-project knowledge [tests/test_dotnet.py:178-186]().

Sources: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_dotnet.py:1-186](), [graphify/extractors/csharp.py:19-197]()

---

## Rust Extraction Nuances

Rust extraction in `graphify/extractors/rust.py` manages prelude types and macro/use-tree structures:

- **Built-in Type Filtering**: Without definition-aware filtering, standard library primitives like `String`, `Vec`, `Result`, and `Option` become top god nodes. The `_RUST_BUILTIN_TYPES` set filters out bare stdlib names unless a file shadows them by defining its own local type (e.g., a local `struct Result<T>`), ensuring user types survive [graphify/extractors/rust.py:28-62]().
- **Type Reference Collection**: `_rust_collect_type_refs` walks Rust type expressions (`type_identifier`, `scoped_type_identifier`, `generic_type`) to extract precise type and generic argument references [graphify/extractors/rust.py:49-108]().
- **Use Trees**: `_rust_use_bindings` processes complex nested use statements (`a::{b, c as d, e::{self}, f::*}`) into individual import specifications [graphify/extractors/rust.py:158-168]().

Sources: [graphify/extractors/rust.py:1-168](), [tests/test_rust_use_trees.py:1-50]()

---

## Go Extraction Nuances

Go extraction in `graphify/extractors/go.py` handles predeclared symbols and generic type parameters:

- **Predeclared Functions & Types**: Go predeclared types (`_GO_PREDECLARED_TYPES`) and functions (`_GO_PREDECLARED_FUNCS` like `append`, `len`, `make`) are filtered when they appear as bare identifiers to prevent unexported methods sharing builtin names from absorbing hundreds of phantom `calls` edges [graphify/extractors/go.py:18-51]().
- **Generic Type Parameters**: `_go_type_param_names` collects local parameter bindings from function/type parameter lists and receiver type arguments so signature usages do not mint sourceless stubs [graphify/extractors/go.py:75-112]().
- **Alias Re-exports**: `_go_alias_re_exports` identifies type re-exports (`type A = pkg.A`) to prevent duplicate nodes and maintain correct resolution targets [graphify/extractors/go.py:60-73]().

Sources: [graphify/extractors/go.py:1-157](), [tests/test_multilang.py:98-166]()

---

## Solidity Extraction

Solidity extraction in `graphify/extractors/solidity.py` parses contracts, interfaces, libraries, and free functions:

- **Free Functions**: Supports file-level (free) functions introduced in Solidity 0.7, ensuring they and their internal calls are extracted outside of contracts [tests/test_solidity_extractor.py:73-90]().
- **Using Directives**: Handles both `using Lib for T;` and newer free-function sets `using {f1, f2} for T;` by inspecting `using_alias` nodes [tests/test_solidity_extractor.py:133-136](), [tests/test_solidity_extractor.py:169-190]().
- **Signatures & Overloads**: Constructs callable signatures (`arity:types`) for functions, modifiers, and constructors to keep overloads distinct [graphify/extractors/solidity.py:82-118]().

Sources: [graphify/extractors/solidity.py:1-166](), [tests/test_solidity_extractor.py:1-190]()

---

## Plugin Extractors: SQL, Bash, Terraform, Elixir

Graphify integrates various plugin extractors for languages with special parsing or structural patterns:

- **SQL**: Uses recovery regexes (`_ROUTINE_RECOVERY_RX`, `_TRIGGER_RECOVERY_RX`, `_TABLE_RECOVERY_RX`) to extract `CREATE PROCEDURE`, `CREATE FUNCTION`, `CREATE TRIGGER`, and `CREATE TABLE` statements missed by the grammar, handling delimited identifiers and bracketed T-SQL names [graphify/extractors/sql.py:35-76](). `_scan_sql` blanks comments and single-quoted strings while preserving delimited identifiers [graphify/extractors/sql.py:113-125]().
- **Bash**: Extracts functions and `source` / `.` imports. It tracks variable-built paths via `_bash_source_suffix` and `_bash_assignment_base` (resolving idioms like `"${DIR}/lib/x.sh"` or `$(dirname "${BASH_SOURCE[0]}")`) while enforcing lexical tree bounds (`_within_tree`) to prevent directory traversal vulnerabilities [graphify/extractors/bash.py:16-103]().
- **Terraform**: Parses `.tf` block structures and captures provider, resource, variable, module, and output declarations [tests/test_terraform.py:60-76]().
- **Elixir**: Recognizes `defmodule` nesting, expands multi-alias brace forms (`alias Foo.{Bar, Baz}`), and handles custom scoping rules for keyword arguments [graphify/extractors/elixir.py:71-128]().

Sources: [graphify/extractors/sql.py:35-125](), [graphify/extractors/bash.py:16-103](), [graphify/extractors/elixir.py:71-128](), [tests/test_terraform.py:29-57]()

---

## Fixture-Based Test Coverage

Graphify maintains an extensive fixture framework to verify language-specific extraction and resolution behaviors:

| Language/Feature             | Test File                          | Coverage Highlights                                    |
|-----------------------------|----------------------------------|-------------------------------------------------------|
| C# Type and Resolution      | `tests/test_csharp_type_resolution.py` | Partial classes, namespace `using` disambiguation, cross-file inheritance [36-162]() |
| Java Type Resolution        | `tests/test_java_type_resolution.py` | Cross-file imports, repointing, pruning phantom nodes [19-130]() |
| Java Member Calls           | `tests/test_java_member_calls.py` | Receiver-typed call resolution, `this` qualifier [1-187]() |
| Swift Cross-File Calls      | `tests/test_swift_cross_file_calls.py` | Singleton vars, inferred confidence, ambiguity bail [31-163]() |
| .NET Solution & Project     | `tests/test_dotnet.py`            | `.sln`, `.csproj`, `.xaml` extraction and partial merging [1-186]() |
| Ruby Type Resolution        | `tests/test_ruby_resolution.py`  | Receiver-type inference and mixin lexical resolution [1-211]() |

Sources: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_java_type_resolution.py:19-130](), [tests/test_java_member_calls.py:1-187](), [tests/test_swift_cross_file_calls.py:31-163](), [tests/test_dotnet.py:1-186](), [tests/test_ruby_resolution.py:1-211]()

---

# Diagrams Bridging Natural Language Documents to Code Entity Space

### 1. TypeScript Module Import Resolution

```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        F1["scan.tsx"]
        F2["ScanScreen.tsx"]
    end

    subgraph "Code Entity Space (Nodes)"
        N1["src_components_scanscreen"]
        N2["src_components_scanscreen_scanscreen"]
    end

    F2 -- "defines" --> N2
    F1 -- "imports" --> N2
    F1 -- "contains" --> N1
    
    style N1 stroke-width:2px
    style N2 stroke-width:2px
```

Sources: [tests/test_multilang.py:47-97]()

### 2. Ruby Receiver-Type Resolution

```mermaid
graph TD
    subgraph "Natural Language Space (Files)"
        F_H["helper.rb"]
        F_M["main.rb"]
        F_W["worker.rb"]
    end

    subgraph "Code Entity Space (Nodes)"
        C_Proc["class: Processor"]
        C_Work["class: Worker"]
        M_Run_Proc["Processor#run()"]
        M_Run_Work["Worker#run()"]
        F_call["process_all() call edge"]
    end

    F_H -- "defines" --> C_Proc
    F_H -- "owns" --> M_Run_Proc
    F_W -- "defines" --> C_Work
    F_W -- "owns" --> M_Run_Work
    F_M -- "calls" --> F_call
    F_call -- "resolved to" --> M_Run_Proc

    style C_Proc stroke-width:2px
    style M_Run_Proc stroke-width:2px
    style F_call stroke-dasharray:5
```

Sources: [graphify/ruby_resolution.py:77-170](), [tests/test_ruby_resolution.py:165-200]()

---

# References

All citations are to the following source files and line ranges indicated:

- TypeScript/Multi-language: [tests/test_multilang.py:47-97](), [tests/test_js_callback_calls.py:1-114](), [tests/test_js_dynamic_imports.py:38-140]()
- Ruby: [graphify/ruby_resolution.py:1-170](), [tests/test_ruby_resolution.py:1-211]()
- C#: [tests/test_csharp_type_resolution.py:36-162](), [tests/test_dotnet.py:1-186](), [graphify/extractors/csharp.py:19-197]()
- Rust: [graphify/extractors/rust.py:1-168](), [tests/test_rust_use_trees.py:1-50]()
- Go: [graphify/extractors/go.py:1-157](), [tests/test_multilang.py:98-166]()
- Solidity: [graphify/extractors/solidity.py:1-166](), [tests/test_solidity_extractor.py:1-190]()
- SQL: [graphify/extractors/sql.py:35-125]()
- Bash: [graphify/extractors/bash.py:16-103]()
- Terraform: [tests/test_terraform.py:29-57]()
- Elixir: [graphify/extractors/elixir.py:71-128]()

---

