<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · extra page DexIndexMapper: Index Remapping · fetched 2026-11-16 -->

# DexIndexMapper: Index Remapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asc_core/core/dex/dex_remapper.py](src/asc_core/core/dex/dex_remapper.py)

</details>



## Purpose and Scope
`DexIndexMapper` is responsible for restructuring, deduplicating, and re-indexing strings, types, prototypes, fields, and methods when constructing a minimal DEX container for a single class or set of hollowed classes. Because standard libraries like `lief` present limitations or bugs when accessing specific raw fields, `DexIndexMapper` coordinates with `DexOperator` to read raw DEX bytes directly, mapping old indices to a dense, minimal index space.

Sources: `[src/asc_core/core/dex/dex_remapper.py:1-79]()`

---

## 1. `DexOperator` Raw Byte Extraction Layer

Due to library limitations in parsing low-level DEX structures, `DexOperator` directly queries raw byte arrays using header offsets (`type_ids_off`, `proto_ids_off`, `method_ids_off`, `field_ids_off`, `string_ids_off`). This allows the index remapper to extract type descriptor indexes, prototype short indexes, return type indexes, and method prototype linkages directly from the raw DEX buffer (`src/asc_core/core/dex/dex_remapper.py:7-39`()).

```mermaid
graph TD
    sub5[""RawDEXBuffer""] --> sub4[""DexOperator""]
    sub4 -->|"get_type_descidx"| sub3[""TypeDescriptorOffset""]
    sub4 -->|"get_proto_shortidx"| sub2[""ProtoShortIndex""]
    sub4 -->|"get_method_proto_idx"| sub1[""MethodPrototypeLink""]
```
*Figure 1: Natural language to code entity mapping for byte-level DEX extraction.*

Sources: `[src/asc_core/core/dex/dex_remapper.py:7-39]()`

---

## 2. `DexIndexMapper` State and Restructuring Architecture

`DexIndexMapper` maintains separate restructuring arrays and lookup dictionaries for each DEX identifier category: strings, types, prototypes, fields, and methods (`src/asc_core/core/dex/dex_remapper.py:40-70`()). When processing an entity, the mapper checks if the entity already exists in the target index dictionary; if so, it returns the existing mapped index, ensuring maximum deduplication in the minimal DEX.

```mermaid
graph TD
    sub_mapper[""DexIndexMapper""] -->|"_add_str_restruct"| sub_str[""StringRestructMap""]
    sub_mapper -->|"_add_type_restruct"| sub_type[""TypeRestructMap""]
    sub_mapper -->|"_add_proto_restruct"| sub_proto[""ProtoRestructMap""]
    sub_mapper -->|"_add_field_restruct"| sub_field[""FieldRestructMap""]
    sub_mapper -->|"_add_method_restruct"| sub_method[""MethodRestructMap""]
```
*Figure 2: Index restructuring mappings controlled by `DexIndexMapper`.*

Sources: `[src/asc_core/core/dex/dex_remapper.py:40-157]()`

---

## 3. Data Types and Primitive Pre-population

Before processing class members, `DexIndexMapper` executes `_fill_data_types()` to populate essential primitive types (`V`, `Z`, `B`, `S`, `C`, `I`, `J`, `F`, `D`) into the string and type restructuring maps (`src/asc_core/core/dex/dex_remapper.py:80-104`()). This guarantees that all required primitive type descriptors are present at fixed, predictable index locations in the generated minimal DEX.

Sources: `[src/asc_core/core/dex/dex_remapper.py:80-104]()`

---

