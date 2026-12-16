<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/pyrrha · extra page Binary Parsers and LIEF Merging (intercg_bin_loader) · fetched 2026-11-16 -->

# Binary Parsers and LIEF Merging (intercg_bin_loader)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/pyrrha_mapper/mappers/intercg_bin_loader.py](src/pyrrha_mapper/mappers/intercg_bin_loader.py)
- [tests/test_intercg_bin_loader.py](tests/test_intercg_bin_loader.py)
- [tests/test_intercg_mapper.py](tests/test_intercg_mapper.py)

</details>



## Purpose and Scope
This page documents the internal architecture and implementation of binary parsing and export merging within `src/pyrrha_mapper/mappers/intercg_bin_loader.py`. It details the `BinaryParser` abstract base class, how parser-space addresses are mapped against LIEF binary representations, how parser outputs are combined with LIEF export metadata, how `ET_REL` (relocatable) files are handled, and how thunk/trampoline chains are flattened for cross-binary call graph resolution.

Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:16-168]()`

---

## 1. Data Structures and Parser-space vs. LIEF Addresses

The binary parser subsystem bridges static disassembler backends (IDA and Ghidra) with structural static analysis metadata extracted via LIEF. Because LIEF and disassemblers represent image layouts differently (virtual addresses versus section-relative offsets or modified image bases), addresses must be explicitly translated.

The `FuncData` `NamedTuple` stores function attributes collected during parsing in the disassembler's native coordinate system:

```python
class FuncData(NamedTuple):
    symbol: Symbol
    type: FuncType
    calls: list[int]
    callers: list[int]
```

Key accessors on `FuncData` provide proxied attributes to the underlying `Symbol`:
- `name`: Returns the mangled function name `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:43-46]()`.
- `demangled_name`: Returns the demangled name `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:48-52]()`.
- `addr`: Asserts and returns the integer address in the binary `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:53-58]()`.

### Address Space Alignment
`BinaryParser` initializes by generating a LIEF binary instance and calculating the image base `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:101-110]`. LIEF export addresses are remapped from LIEF virtual space into parser space using the image base offset:

```python
parser_exports: dict[int, list[Symbol]] = {
    lief_addr - image_base: symbols
    for lief_addr, symbols in self._binary.exported_funcs_by_addr.items()
}
```
`[src/pyrrha_mapper/mappers/intercg_bin_loader.py:113-116]()`

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
    A["LIEF Virtual Address Space"] --> B["Parser Address Space"]
    end
    subgraph "CodeEntitySpace"
    C["BinaryParser"] --> D["_binary.exported_funcs_by_addr"]
    D --> E["parser_exports"]
    end
    A -.-> C
    B -.-> E
```
Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:31-116](), [tests/test_intercg_bin_loader.py:98-111]()`

---

## 2. BinaryParser Initialization and Export Merging Pipeline

The `BinaryParser` class execution flows through a multi-step pipeline during its `__init__` constructor:

1. **Step 1 — Program Analysis and LIEF Export Combination**: Combines disassembler functions with LIEF export metadata via `_combine_program_analysis_binary()` `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:118-119]()`.
2. **Step 2 — Undiscovered Export Injection**: Iterates through `parser_exports` to identify exported functions missed by the disassembler. For relocatable files (`ET_REL`), this step is skipped because LIEF section-relative addresses are incompatible with parser address space. ARM Thumb addresses (where the LSB is set) are checked via `is_func_start(parser_addr - 1)` `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:121-144]`.
3. **Step 3 — Call Graph Building & Trampoline Flattening**: Resolves thunk trampolines and constructs the final call graph `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:145-168]`.

```mermaid
graph TD
    Start["BinaryParser.__init__"] --> Step1["Step 1: _combine_program_analysis_binary"]
    Step1 --> CheckReloc{"Is Relocatable ET_REL?"}
    CheckReloc -- Yes --> Step3["Step 3: Build Call Graph & Thunks"]
    CheckReloc -- No --> Step2["Step 2: Inject Undiscovered Exports"]
    Step2 --> Step3
    Step3 --> End["Initialized BinaryParser"]
```
Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:101-168]()`

---

## 3. Helpers and Validation Rules

Several module-level utilities support import matching, name sanitization, and trampoline evaluation:

| Helper Function / Regex | File & Line Range | Description |
| :--- | :--- | :--- |
| `_imported_name_set()` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:60-77]()` | Collects imported symbol names with and without ELF version suffixes (e.g., `X509_free@@OPENSSL_1_1_0`). |
| `_count_leading_underscores()` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:80-82]()` | Counts leading underscores and dots in symbol names. |
| `_SYNTHETIC_FUNC_NAME_RE` | `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:88-90]()` | Regex matching tool-generated fallback names (`FUN_<HEX>`, `sub_<HEX>`, `_INIT_<N>`, `_FINI_<N>`). |

Sources: `[src/pyrrha_mapper/mappers/intercg_bin_loader.py:60-90](), [tests/test_intercg_bin_loader.py:118-147]()`

---

