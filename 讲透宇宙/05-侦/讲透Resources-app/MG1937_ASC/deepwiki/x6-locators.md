<!-- source: DeepWiki mcp.deepwiki.com · repo MG1937/ASC · extra page Locators · fetched 2026-11-16 -->

# Locators

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/asc_core/findrefs/locator/base_locator.py](src/asc_core/findrefs/locator/base_locator.py)
- [src/asc_core/findrefs/locator/field_locator.py](src/asc_core/findrefs/locator/field_locator.py)
- [src/asc_core/findrefs/locator/method_locator.py](src/asc_core/findrefs/locator/method_locator.py)
- [src/asc_core/findrefs/locator/string_locator.py](src/asc_core/findrefs/locator/string_locator.py)
- [src/asc_core/findrefs/locator/type_locator.py](src/asc_core/findrefs/locator/type_locator.py)

</details>



## Purpose and Scope

The Locators subsystem (`src/asc_core/findrefs/locator/`) forms the index-resolution backbone of the ASC core engine. Its primary responsibility is translating query expressions—ranging from raw substrings and type descriptors to complex class-member combinations—into precise numeric indices (`string_idx`, `type_idx`, `method_idx`, and `field_idx`) within a minimal DEX container. By leveraging memory-mapped byte buffers, efficient lookup structures (`defaultdict(set)`), and binary search algorithms, locators achieve high-performance resolution without requiring heavyweight third-party parsing libraries.

Sources: `[src/asc_core/findrefs/locator/base_locator.py:1-27]`, `[src/asc_core/findrefs/locator/string_locator.py:11-64]`, `[src/asc_core/findrefs/locator/type_locator.py:9-48]`, `[src/asc_core/findrefs/locator/method_locator.py:10-146]`, `[src/asc_core/findrefs/locator/field_locator.py:10-147]`

---

## 1. BaseLocator Architecture

`BaseLocator` serves as the abstract parent class for all query locators in the subsystem. It standardizes access to the underlying DEX buffer, header fields, map offsets, and debugging infrastructure.

* Initialization binds the locator instance to a `DEX` object (`src/asc_core/findrefs/locator/base_locator.py:7-13`), extracting memory views (`self.buf`) and header properties (`self.header`).
* Diagnostic logging is supported via `_debug_log`, which computes microsecond-precision execution timings when debug mode is enabled (`src/asc_core/findrefs/locator/base_locator.py:14-24`).
* The virtual `locate(obj)` method acts as the entry point overridden by concrete subclasses (`src/asc_core/findrefs/locator/base_locator.py:26-27`).

```mermaid
graph TD
    BaseLocator["BaseLocator"] --> StringLocator["StringLocator"]
    BaseLocator --> TypeLocator["TypeLocator"]
    BaseLocator --> MethodLocator["MethodLocator"]
    BaseLocator --> FieldLocator["FieldLocator"]

    sub:BaseLocator["src/asc_core/findrefs/locator/base_locator.py"] --> sub:StringLocator["src/asc_core/findrefs/locator/string_locator.py"]
    sub:BaseLocator --> sub:TypeLocator["src/asc_core/findrefs/locator/type_locator.py"]
    sub:BaseLocator --> sub:MethodLocator["src/asc_core/findrefs/locator/method_locator.py"]
    sub:BaseLocator --> sub:FieldLocator["src/asc_core/findrefs/locator/field_locator.py"]
```

Sources: `[src/asc_core/findrefs/locator/base_locator.py:1-27]`

---

## 2. StringLocator: Binary Byte Scanning and MUTF-8

`StringLocator` resolves string queries by searching the raw byte payload of the DEX string data section rather than decoding every string into Python objects upfront.

* **Map Building**: `_build_map()` parses the `string_ids` section, recording data offsets and mapping them back to string indices (`stridx_map`) (`[src/asc_core/findrefs/locator/string_locator.py:19-35]`).
* **Byte Pattern Matching**: `_match_string_offset()` encodes query strings to `utf-8` and executes regular expression searches (`re.finditer`) directly on the memory-mapped segment (`submem`) (`[src/asc_core/findrefs/locator/string_locator.py:36-52]`). It accounts for R8 MUTF-8 encoding variations by scanning for null-terminator offsets (`b'\x00'`).
* **Index Resolution**: `locate(string)` returns a set of integer string indices matching the criteria for O(1) downstream lookup (`[src/asc_core/findrefs/locator/string_locator.py:54-64]`).

Sources: `[src/asc_core/findrefs/locator/string_locator.py:1-64]`

---

## 3. TypeLocator: Type Index Resolution

`TypeLocator` bridges string indices to DEX type identifiers (`type_idx`).

* **Map Building**: `_build_map()` iterates through the `type_ids` table, unpacking 32-bit string identifiers and building a `type_maps` index (`defaultdict(set)`) mapping `str_idx` to sets of `type_idx` (`[src/asc_core/findrefs/locator/type_locator.py:19-33]`).
* **Dependency Injection**: It relies on an attached `StringLocator` instance via `set_str_locator()` to resolve raw type descriptor strings into string indices (`[src/asc_core/findrefs/locator/type_locator.py:16-18]`).
* **Location**: `locate(type_str)` queries the string locator, retrieves associated `str_idx` values, and aggregates all matching type indices into a return set (`[src/asc_core/findrefs/locator/type_locator.py:34-48]`).

Sources: `[src/asc_core/findrefs/locator/type_locator.py:1-48]`

---

## 4. MethodLocator: Class- and Name-based Method Resolution

`MethodLocator` handles complex queries targeting methods, supporting combinations of class constraints (precise or fuzzy) and method name patterns.

* **Map Building**: `_build_map()` unpacks the `method_ids` table using the `<HHI` structure format (`class_idx`, `proto_idx`, `name_idx`), populating `clz_maps` (class-to-methods) and `method_maps` (name-to-methods) (`[src/asc_core/findrefs/locator/method_locator.py:25-40]`).
* **Precise Class Search**: `_find_type_idx_precisely()` executes a binary search over the `type_ids` table to find exact Dalvik type descriptors (`[src/asc_core/findrefs/locator/method_locator.py:44-62]`).
* **Query Evaluation**: `locate(find)` parses a dictionary containing `"class"` and `"method"` criteria. Depending on whether the class specification is precise or fuzzy, it intersects class method lists with name-matched method sets (`[src/asc_core/findrefs/locator/method_locator.py:86-146]`).

Sources: `[src/asc_core/findrefs/locator/method_locator.py:1-147]`

---

## 5. FieldLocator: Class- and Name-based Field Resolution

`FieldLocator` mirrors the architecture of `MethodLocator`, specializing in field identifiers (`field_idx`).

* **Map Building**: `_build_map()` parses the `field_ids` table via `<HHI` struct unpacking (`class_idx`, `type_idx`, `name_idx`), populating `clz_maps` and `field_maps` (`[src/asc_core/findrefs/locator/field_locator.py:26-41]`).
* **Precise & Fuzzy Matching**: Uses `_find_type_idx_precisely()` for exact class lookups and `TypeLocator` for fuzzy class matching (`[src/asc_core/findrefs/locator/field_locator.py:45-62]`). Field name filtering is performed via substring matching against field descriptors (`[src/asc_core/findrefs/locator/field_locator.py:73-79]`).
* **Query Evaluation**: `locate(find)` processes compound search dictionaries, returning a unified set of matching field indices (`[src/asc_core/findrefs/locator/field_locator.py:87-147]`).

Sources: `[src/asc_core/findrefs/locator/field_locator.py:1-148]`

---

## Natural Language Space to Code Entity Space

```mermaid
graph TD
    NL_Query[""Natural Language Query: Class/Method/Field Names""] --> FindRefManager[""FindRefManager (Core Engine)""]
    
    FindRefManager --> StringLocator[""StringLocator.locate(string)<br>src/asc_core/findrefs/locator/string_locator.py""]
    FindRefManager --> TypeLocator[""TypeLocator.locate(type_str)<br>src/asc_core/findrefs/locator/type_locator.py""]
    FindRefManager --> MethodLocator[""MethodLocator.locate(find)<br>src/asc_core/findrefs/locator/method_locator.py""]
    FindRefManager --> FieldLocator[""FieldLocator.locate(find)<br>src/asc_core/findrefs/locator/field_locator.py""]

    StringLocator --> DEX_Indices[""DEX Indices: string_idx, type_idx, method_idx, field_idx""]
    TypeLocator --> DEX_Indices
    MethodLocator --> DEX_Indices
    FieldLocator --> DEX_Indices
```

Sources: `[src/asc_core/findrefs/locator/string_locator.py:54-64]`, `[src/asc_core/findrefs/locator/type_locator.py:34-48]`, `[src/asc_core/findrefs/locator/method_locator.py:86-146]`, `[src/asc_core/findrefs/locator/field_locator.py:87-148]`

---

## Locator Data Flow and Resolution Pipeline

```mermaid
graph TD
    Query[""find : dict / str""] --> Base[""BaseLocator.locate(obj)<br>src/asc_core/findrefs/locator/base_locator.py""]
    
    Base --> StrPass[""StringLocator._match_string_offset()<br>src/asc_core/findrefs/locator/string_locator.py""]
    StrPass --> ByteMatch[""re.finditer(submem)<br>src/asc_core/findrefs/locator/string_locator.py""]
    
    Base --> TypPass[""TypeLocator._build_map()<br>src/asc_core/findrefs/locator/type_locator.py""]
    TypPass --> TypeMap[""type_maps[str_idx]<br>src/asc_core/findrefs/locator/type_locator.py""]

    Base --> MethPass[""MethodLocator._build_map()<br>src/asc_core/findrefs/locator/method_locator.py""]
    MethPass --> MethMap[""clz_maps & method_maps<br>src/asc_core/findrefs/locator/method_locator.py""]

    Base --> FldPass[""FieldLocator._build_map()<br>src/asc_core/findrefs/locator/field_locator.py""]
    FldPass --> FldMap[""clz_maps & field_maps<br>src/asc_core/findrefs/locator/field_locator.py""]
```

Sources: `[src/asc_core/findrefs/locator/base_locator.py:26-27]`, `[src/asc_core/findrefs/locator/string_locator.py:19-52]`, `[src/asc_core/findrefs/locator/type_locator.py:19-30]`, `[src/asc_core/findrefs/locator/method_locator.py:25-40]`, `[src/asc_core/findrefs/locator/field_locator.py:26-41]`

---

