<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · extra page Code Item Scanning · fetched 2026-11-16 -->

# Code Item Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asc_core/findrefs/scan/code_item_scan.py](src/asc_core/findrefs/scan/code_item_scan.py)

</details>



### Purpose and Scope
The code item scanning subsystem provides bytecode-level opcode regex scanning to locate references to strings, types, fields, and methods within Dalvik Executive (`.dex`) code items. Anchored by the `CodeItemScanner` class, this component bridges raw bytecode pattern matching with the index-resolution capabilities of `InsnLocator`, enabling the engine to trace references directly back enclosing method identifiers (`mids`).

Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:1-184]()`

---

### Opcode Classification and Bytecode Pattern Templates
Dalvik bytecode embeds index references immediately following specific opcode prefixes. The scanning module defines binary regex templates and grouped opcode classes to identify instructions that load or invoke target indices.

- **String Index Opcodes**: Includes `CONST_STRING` (`\x1a`, 21c format using a 16-bit index) and `CONST_STRING_JUMBO` (`\x1b`, 31c format using a 32-bit index). Defined in `[src/asc_core/findrefs/scan/code_item_scan.py:18-20]()` and compiled into `STRINGIDX_OPS` at `[src/asc_core/findrefs/scan/code_item_scan.py:95]()`.
- **Type Index Opcodes**: Includes `CONST_CLASS` (`\x1c`), `CHECK_CAST` (`\x1f`), `INSTANCE_OF` (`\x20`), `NEW_INSTANCE` (`\x22`), `NEW_ARRAY` (`\x23`), `FILLED_NEW_ARRAY` (`\x24`), and `FILLED_NEW_ARRAY_RANGE` (`\x25`). Compiled into `TYPEIDX_OPS` at `[src/asc_core/findrefs/scan/code_item_scan.py:97]()`.
- **Field Index Opcodes**: Covers instance fields (`IGET*`, `IPUT*` ranging from `\x52` to `\x5f`) and static fields (`SGET*`, `SPUT*` ranging from `\x60` to `\x6d`). Compiled into `FIELDIDX_OPS` at `[src/asc_core/findrefs/scan/code_item_scan.py:99-103]()`.
- **Method Index Opcodes**: Covers method invocations (`INVOKE_VIRTUAL`, `INVOKE_SUPER`, `INVOKE_DIRECT`, `INVOKE_STATIC`, `INVOKE_INTERFACE`, their `_RANGE` variants, and polymorphic variants ranging from `\x6e` to `\x78`, `\xfa`, and `\xfb`). Compiled into `METHODIDX_OPS` at `[src/asc_core/findrefs/scan/code_item_scan.py:105]()`.

A high-level mapping of these bytecode patterns to system components is illustrated below:

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["StringReferenceSearch"]
      B["TypeReferenceSearch"]
      C["FieldReferenceSearch"]
      D["MethodReferenceSearch"]
    end

    subgraph "CodeEntitySpace"
      E["STRINGIDX_OPS"]
      F["TYPEIDX_OPS"]
      G["FIELDIDX_OPS"]
      H["METHODIDX_OPS"]
      I["CodeItemScanner"]
    end

    A --> E
    B --> F
    C --> G
    D --> H
    E --> I
    F --> I
    G --> I
    H --> I
```
Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:14-119]()`

---

### `CodeItemScanner` Implementation
The `CodeItemScanner` class is instantiated with an `InsnLocator` instance, from which it extracts the bytecode memory buffer and the global code item boundaries.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
      J["InsnLocator"]
      K["CodeItemScanner.__init__"]
      L["CodeItemScanner._scan_code_item"]
      M["CodeItemScanner.scan"]
    end

    J -->|Providesbuf,code_item_start,code_item_end| K
    K -->|Slicesubmem| L
    L -->|Executesregexfinditer&unpacksindex| L
    M -->|Iteratesquerytypes| L
    L -->|Returnsmatchedoffsets| M
    M -->|Callsinsn_locator.locate| J
```
Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:124-184]()`

#### Initialization and Slicing
The `__init__` method binds the `InsnLocator`, extracts the start and end offsets of the code items section, and slices out the relevant memory region (`submem`) to optimize subsequent regex operations.
```python
def __init__(self, insn_locator : InsnLocator):
    self.insn_locator = insn_locator
    self.off_start = self.insn_locator.code_item_start
    self.off_end = self.insn_locator.code_item_end
    self.buf = self.insn_locator.buf
    self.submem = self.buf[self.off_start: self.off_end]
```
Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:124-132]()`

#### Code Item Bytecode Scanning
The internal method `_scan_code_item(self, idx_type : str, idxs : set, mark)` executes regex matching over `submem`. For string lookups, it distinguishes between 16-bit indexes (`\x1a`) and 32-bit jumbo indexes (`\x1b`), performing bounds checking using `_STRUCT_H` and `_STRUCT_I` to prevent out-of-bounds errors. For other entity types, it references `OPCODE_PATTERNS`.
```python
def _scan_code_item(self, idx_type : str, idxs : set, mark):
    ...
```
Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:134-173]()`

#### High-Level `scan` API
The `scan(self, scan : dict, mark = False)` method iterates over requested index categories, triggers `_scan_code_item`, and translates the resulting bytecode instruction offsets into method IDs using `self.insn_locator.locate(insn_offs)`.
```python
def scan(self, scan : dict, mark = False):
    for type_ in scan:
        if not scan[type_]:
            scan[type_] = []
            continue
        insn_offs = self._scan_code_item(type_, scan[type_], mark)
        mids = self.insn_locator.locate(insn_offs)
        scan[type_] = mids
```
Sources: `[src/asc_core/findrefs/scan/code_item_scan.py:177-184]()`

---

