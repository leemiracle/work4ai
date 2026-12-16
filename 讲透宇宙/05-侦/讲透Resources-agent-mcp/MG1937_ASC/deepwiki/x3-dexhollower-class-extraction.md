<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · extra page DexHollower: Class Extraction · fetched 2026-11-16 -->

# DexHollower: Class Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asc_core/core/dex/dex_constructor.py](src/asc_core/core/dex/dex_constructor.py)

</details>



## Purpose and Scope

The `DexHollower` class, defined in `src/asc_core/core/dex/dex_constructor.py`, is responsible for parsing a specific class definition (`class_def_item`) from a raw DEX binary buffer and extracting its associated structures—including interfaces, class data items, methods, code items, try-catch blocks, annotations, static values, and debug information. It acts as the primary dissection unit within the minimal DEX reconstruction pipeline, identifying which items must be retained and remapped for a targeted, self-contained minimal DEX file.

Sources: `[src/asc_core/core/dex/dex_constructor.py:15-54]()`

---

## Core Initialization and Hollow Lists

When instantiated via `__init__`, `DexHollower` retrieves the target class index from the `DEX` container and calculates the exact file offset of its `class_def_item` (which has a fixed size of 32 bytes or `0x20`) [src/asc_core/core/dex/dex_constructor.py:19-64](). 

It initializes several hollow dictionaries and lists to track references, indices, and raw byte chunks that will later be processed by the index mapper and builder subsystems:

| Hollow Structure | Python Type | Purpose |
|------------------|-------------|---------|
| `self.clz_def_hlw_types` | `dict` | Relative offsets and type indices for class definitions `[src/asc_core/core/dex/dex_constructor.py:32]()`. |
| `self.clz_def_hlw_strs` | `dict` | Relative offsets and string indices for class definitions `[src/asc_core/core/dex/dex_constructor.py:33]()`. |
| `self.ifs_list_hlw_types` | `list` | Interface list size followed by interface type indices `[src/asc_core/core/dex/dex_constructor.py:35]()`. |
| `self.code_item_hlws` | `dict` | Mapping of method index to `(code_item_bytes, try_item_bytes, tries_size)` `[src/asc_core/core/dex/dex_constructor.py:44]()`. |
| `self.code_item_metadata_hlws` | `dict` | Mapping of method index to `(debug_off_pos, encoded_catch_handler_list)` `[src/asc_core/core/dex/dex_constructor.py:45]()`. |

Sources: `[src/asc_core/core/dex/dex_constructor.py:19-72]()`

```mermaid
graph TD
    A["__init__"] --> B["dex.get_clz_str"]
    B --> C["Calculate clz_def_offset"]
    C --> D["Extract clz_raw_byte (0x20)"]
    D --> E["Initialize hlw structures"]

    subgraph "Hollow Lists"
        E --> F["clz_def_hlw_types"]
        E --> G["ifs_list_hlw_types"]
        E --> H["code_item_hlws"]
        E --> I["code_item_metadata_hlws"]
    end
```
*Figure 1: `DexHollower` Initialization and Hollow List Setup.*
Sources: `[src/asc_core/core/dex/dex_constructor.py:19-72]()`

---

## Interface and Class Data Item Extraction

### Interface Parsing
The method `_hollow_interface_bytes(ifs_off)` reads the interface list from the raw DEX buffer if the offset is non-zero [src/asc_core/core/dex/dex_constructor.py:73-77](). It unpacks the interface count using `struct.Struct('<I')`, reads the subsequent 2-byte type indices into an `array.array('H')`, and extends `self.ifs_list_hlw_types` [src/asc_core/core/dex/dex_constructor.py:77-84]().

### Class Data Item Parsing
The method `_hollow_class_data_item_bytes(off)` parses the encoded class data structure, which contains static fields, instance fields, direct methods, and virtual methods [src/asc_core/core/dex/dex_constructor.py:87-96](). 

It reads ULEB128-encoded counts and skips field definitions using `read_uleb128_fast` and `read_uleb128_len` [src/asc_core/core/dex/dex_constructor.py:93-102](). For both direct and virtual methods, it iterates through each method entry, decodes index differentials, access flags, and code offsets [src/asc_core/core/dex/dex_constructor.py:103-154]().

Sources: `[src/asc_core/core/dex/dex_constructor.py:73-154]()`

```mermaid
graph TD
    A["_hollow_class_data_item_bytes"] --> B["Read uleb128 counts: s_f_cnt, i_f_cnt, d_m_cnt, v_m_cnt"]
    B --> C["Skip Fields"]
    C --> D["Iterate Direct Methods"]
    C --> E["Iterate Virtual Methods"]
    D --> F["Extract code_off"]
    E --> F
    F --> G{"val > 0?"}
    G -- "Yes" --> H["Align to 4 bytes: aligned_val = (val + 3) & ~3"]
    H --> I["Unpack code_item_head (16 bytes)"]
    I --> J["Extract debug_val and tries_size"]
    J --> K{"tries_size != 0?"}
    K -- "Yes" --> L["Extract try_item_bytes and catch handler list"]
    L --> M["Store in code_item_hlws & metadata"]
    K -- "No" --> M
    G -- "No" --> N["Skip"]
```
*Figure 2: Class Data Item and Method Hollowing Flow.*
Sources: `[src/asc_core/core/dex/dex_constructor.py:87-154]()`

---

## Code Item Alignment and Exception Handling

When a method contains bytecode (`val > 0`), Dalvik architectural rules require the corresponding `code_item` structure to be 4-byte aligned [src/asc_core/core/dex/dex_constructor.py:115-120](). `DexHollower` enforces this alignment via:

```python
aligned_val = (val + 3) & ~3
code_item_head = data[aligned_val : aligned_val + 16]
```
`[src/asc_core/core/dex/dex_constructor.py:120-121]()`

From the 16-byte header:
* **Tries Size**: Unpacked at offset `6` using `_STRUCT_H` [src/asc_core/core/dex/dex_constructor.py:124]().
* **Debug Info Offset**: Unpacked at offset `8` using `_STRUCT_I` [src/asc_core/core/dex/dex_constructor.py:123]().
* **Instructions Size**: Unpacked at offset `12` using `_STRUCT_H` [src/asc_core/core/dex/dex_constructor.py:128]().

If `tries_size` is non-zero, it calculates the instruction block boundaries, aligns the try-item offset to 4 bytes, slices `try_item_bytes`, and invokes the catch handler list parser [src/asc_core/core/dex/dex_constructor.py:127-133]().

Sources: `[src/asc_core/core/dex/dex_constructor.py:115-135]()`

---

