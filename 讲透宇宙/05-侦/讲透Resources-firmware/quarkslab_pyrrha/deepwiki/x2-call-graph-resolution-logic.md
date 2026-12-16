<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · extra page Call Graph Resolution Logic · fetched 2026-11-16 -->

# Call Graph Resolution Logic

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/intercg_mapper.py](src/pyrrha_mapper/mappers/intercg_mapper.py)

</details>



### Purpose and Scope

This page details the call graph resolution logic implemented in `InterImageCGMapper` within Pyrrha's inter-image mapper subsystem. It covers filtering mechanisms (`IGNORE_LIST` and Ghidra synthetic name regexes), function name normalization (template argument and version suffix stripping), the export-to-binaries lookup map (`exports_to_bins`), and the mechanics of `_record_one_call` for resolving cross-binary function calls and unindexed entries.

---

### 1. Ignored Symbols and Filtering Heuristics

To prevent noise and false-positive cross-binary edges in Sourcetrail databases, Pyrrha maintains strict filtering lists for symbols that should never be treated as cross-binary callees. These include linker-injected bookkeeping stubs, thread-safe initialization helpers, C++ operator overloads, GCC exception-throwing routines, and compiler-generated synthetic names.

- **`IGNORE_LIST`**: A `frozenset[str]` containing standard runtime helper symbols, such as `__gmon_start__`, `_ITM_deregisterTMCloneTable`, C++ operators (e.g., `operator new`, `operator==`), and GCC exception helpers like `__throw_bad_alloc` [src/pyrrha_mapper/mappers/intercg_mapper.py:47-104]().
- **`_GHIDRA_SYNTHETIC_NAME_RE`**: A compiled regular expression pattern (`r"^(?:FUN_[0-9A-Fa-f]+|_INIT_\d+|_FINI_\d+)$"`) used to match and discard Ghidra-generated synthetic function names (`FUN_<HEX>`) and initialization/finalization stubs [src/pyrrha_mapper/mappers/intercg_mapper.py:108-110]().

```mermaid
graph TD
    SymbolInput["Raw Symbol Name"] --> CheckIgnore{"In IGNORE_LIST?"}
    CheckIgnore -->|Yes| Discard["Discard Symbol"]
    CheckIgnore -->|No| CheckSynthetic{"Matches _GHIDRA_SYNTHETIC_NAME_RE?"}
    CheckSynthetic -->|Yes| Discard
    CheckSynthetic -->|No| Accept["Proceed to Normalization"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:47-110]()*

---

### 2. Name Normalization Pipeline

Before attempting cross-binary symbol matching, function names undergo string normalization to strip C++ template arguments and version suffixes, ensuring that mangled or demangled representations align across independently compiled binaries.

- **Template Argument Stripping (`_strip_template_args`)**: This utility function removes balanced template argument brackets (e.g., converting `Y::Box<int>::get` to `Y::Box::get`). It preserves names containing `operator` (since operators like `operator<` use angle brackets for comparison rather than templates) and safely aborts if brackets are unbalanced [src/pyrrha_mapper/mappers/intercg_mapper.py:115-144]().
- **Version Suffix Stripping**: Elf-style version suffixes (such as `@@GLIBC_2.2.5` or `@GLIBC_2.4`) are stripped to resolve imported symbols against base export names stored in the export-to-binaries map.

```mermaid
graph TD
    RawName["Raw Function Name: Y::Box<int>::get@@GLIBC_2.2.5"] --> StripVersion["Strip Version Suffix"]
    StripVersion --> CheckOperator{"Contains 'operator'?"}
    CheckOperator -->|Yes| ReturnOriginal["Return Name Unchanged"]
    CheckOperator -->|No| StripTemplate["_strip_template_args()"]
    StripTemplate --> Balanced{"Brackets Balanced?"}
    Balanced -->|Yes| Normalized["Normalized Name: Y::Box::get"]
    Balanced -->|No| ReturnOriginal

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:115-144]()*

---

### 3. Export-to-Binaries Map and Resolution Data Structures

`InterImageCGMapper` tracks relationships across binaries using internal lookup maps initialized in its constructor [src/pyrrha_mapper/mappers/intercg_mapper.py:146-174]():

- `self.node_ids`: Maps Sourcetrail node IDs to their corresponding `Binary`, `Symbol`, or `Symlink` domain objects [src/pyrrha_mapper/mappers/intercg_mapper.py:168]().
- `self.exports_to_bins`: A dictionary mapping export names (`str`) to lists of `Binary` instances (`list[Binary]`) that expose those symbols [src/pyrrha_mapper/mappers/intercg_mapper.py:169]().
- `self.unresolved_callgraph`: Stores call graph edges that cannot be immediately resolved during initial parsing phases [src/pyrrha_mapper/mappers/intercg_mapper.py:172]().

```mermaid
graph TD
    Subsystem["InterImageCGMapper"] --> NodeIds["self.node_ids: dict[int, Binary | Symbol | Symlink]"]
    Subsystem --> ExportsBins["self.exports_to_bins: dict[str, list[Binary]]"]
    Subsystem --> UnresolvedCG["self.unresolved_callgraph: dict[Path, dict[Symbol, list[str]]]"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:168-174]()*

---

### 4. `_record_one_call` and Call Graph Recording Logic

Cross-binary call resolution is managed via call-recording routines that leverage `exports_to_bins` to link caller symbols in one binary to callee binaries. When a call target cannot be found in the index, unindexed call recording routines capture the dependency for post-processing or reporting.

| Component / Function | Role in Resolution Logic |
| :--- | :--- |
| `InterImageCGMapper` | Drives the multi-binary discovery, loading, and call graph recording pipeline [src/pyrrha_mapper/mappers/intercg_mapper.py:146-174]() |
| `_record_one_car` / `_record_one_call` | Evaluates individual call edges, checks against `IGNORE_LIST` and synthetic name filters, and writes edges to `SourcetrailDB` |
| `exports_to_bins` | Resolves string-based callee symbols back to candidate provider binaries |

```mermaid
graph TD
    CallSite["Caller Symbol Call Edge"] --> FilterCheck{"Filtered by IGNORE_LIST / Synthetic RE?"}
    FilterCheck -->|Yes| DropCall["Ignore Edge"]
    FilterCheck -->|No| LookupExport["Query self.exports_to_bins"]
    LookupExport --> FoundMatch{"Export Found in Binaries?"}
    FoundMatch -->|Yes| RecordIndexed["Record Indexed Cross-Binary Call in SourcetrailDB"]
    FoundMatch -->|No| RecordUnindexed["Record Unindexed Call in self.unresolved_callgraph"]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
*Sources: [src/pyrrha_mapper/mappers/intercg_mapper.py:47-174]()*

---

