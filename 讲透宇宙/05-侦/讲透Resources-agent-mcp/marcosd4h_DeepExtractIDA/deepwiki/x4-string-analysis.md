<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · extra page String Analysis · fetched 2026-11-16 -->

# String Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/json_safety.py](deep_extract/json_safety.py)
- [deep_extract/string_analysis.py](deep_extract/string_analysis.py)

</details>



## Purpose and Scope
The String Analysis module (`deep_extract/string_analysis.py`) is responsible for discovering, caching, mapping, and serializing string literals within PE binaries processed by DeepExtract. String literals provide critical semantic context for reverse engineering and AI-driven code analysis, revealing error messages, configuration keys, file paths, and internal diagnostic routines. 

This page details the implementation of global string mapping, per-function string extraction via cross-references, disk-caching optimizations for large binaries, and integration with serialization safety mechanisms to prevent database bloat or corruption.

Sources: `[deep_extract/string_analysis.py:1-166]()`, `[deep_extract/json_safety.py:1-156]()`

---

## Key Functions and Architecture

The module exposes two primary extraction entry points alongside helper routines for JSON-safe serialization and disk caching.

### Global String Mapping (`build_string_map`)
`build_string_map(cache_file: Optional[str] = None, use_cache: bool = True) -> Dict[int, Set[str]]` scans all string literals identified by IDA Pro across the entire binary database, resolving inbound cross-references (`XrefsTo`) to attribute each string to the containing function entry address (`func_ea`) `[deep_extract/string_analysis.py:33-131]`.

* **Caching Mechanism**: To avoid expensive full-binary scans on large binaries, `build_string_map` checks for a cached JSON representation in the system temporary directory (`tempfile.gettempdir()`), naming the file using an MD5 hash of the input file path `[deep_extract/string_analysis.py:49-52]`.
* **Staleness Verification**: The cache is considered valid only if the cache modification time (`cache_mtime`) is strictly greater than the database modification time (`idb_mtime`) `[deep_extract/string_analysis.py:54-59]`.
* **Progress Reporting**: For large binaries exceeding 10,000 strings, progress milestones are logged at 10% increments `[deep_extract/string_analysis.py:103-105]`.

### Per-Function String Extraction (`extract_function_strings`)
`extract_function_strings(function_ea: int) -> List[str]` targets a single function identified by its effective address `[deep_extract/string_analysis.py:133-163]`. 
1. It iterates over all basic blocks/items within the function using `idautils.FuncItems(function_ea)` `[deep_extract/string_analysis.py:145]`.
2. It inspects outbound references (`XrefsFrom`) for each item `[deep_extract/string_analysis.py:146]`.
3. If the target address points to a string literal (`ida_bytes.is_strlit`), it extracts the contents using `ida_bytes.get_strlit_contents` and decodes them safely via `safe_decode` `[deep_extract/string_analysis.py:148-155]`.
4. Strings of length $\le 1$ are filtered out to reduce noise `[deep_extract/string_analysis.py:156]`.

Sources: `[deep_extract/string_analysis.py:21-163]()`

---

## Data Flow and Execution Architecture

The diagram below bridges the natural language concepts of string extraction to the concrete code entities defined in `deep_extract/string_analysis.py` and IDA Pro's Python API bindings.

### String Extraction Execution Flow

```mermaid
graph TD
    A["BinaryIDB"] -->|Calls| B["build_string_map"]
    B -->|Check Cache| C{CacheValid?}
    C -->|Yes| D["LoadCachedStringMap"]
    C -->|No| E["idautils.Strings"]
    E -->|Iterate Strings| F["ida_bytes.get_strlit_contents"]
    F -->|Resolve Xrefs| G["idautils.XrefsTo"]
    G -->|Map func_ea to Strings| H["string_map_dict"]
    H -->|Serialize| I["_serialize_string_map"]
    I -->|Write Cache| J["TempDirCacheFile"]
    
    K["FunctionAnalysisPipeline"] -->|Calls| L["extract_function_strings"]
    L -->|Iterate Items| M["idautils.FuncItems"]
    M -->|Inspect Outbound| N["idautils.XrefsFrom"]
    N -->|Filter & Decode| O["UniqueFunctionStringsList"]

    sub-graph CodeEntitySpace
        B
        D
        E
        F
        G
        H
        I
        L
        M
        N
        O
    end
```
Sources: `[deep_extract/string_analysis.py:33-163]()`

---

## Serialization and Caps

Because string maps can grow exceptionally large in complex binaries, output generation and database storage rely on robust serialization and truncation wrappers.

### Map Serialization Format
String maps maintain integer function addresses as keys and sets of strings as values. JSON serialization requires string keys and sorted lists:

```python
def _serialize_string_map(string_map: Dict[int, Set[str]]) -> str:
    serializable = {str(k): sorted(v) for k, v in string_map.items()}
    return json.dumps(serializable, ensure_ascii=False)
```
*File Reference:* `[deep_extract/string_analysis.py:21-25]()`

### Bounded Storage & Truncation
When strings are stored in SQLite via DeepExtract's persistence layer, they pass through `to_json_safe` (`deep_extract/json_safety.py`). This guarantees compliance with strict size bounds:
* **Max String Length**: Defaults to 100,000 characters per string `[deep_extract/json_safety.py:23]()`.
* **List and Dictionary Limits**: Max list items capped at 10,000; dictionary keys capped at 5,000 `[deep_extract/json_safety.py:21-22]`.
* **Byte Size Enforcements**: If serialized JSON fields exceed 50MB (`DEFAULT_MAX_BYTES`), progressive binary-search truncation strategies are applied while preserving top-level schema types and appending truncation metadata markers `[deep_extract/json_safety.py:20, 106-152]`.

### Data Storage & Serialization Pipeline

```mermaid
graph TD
    A["RawStringLiterals"] -->|extract_function_strings| B["PythonSetOfStrings"]
    B -->|to_json_safe| C["JSONSafetyEnforcer"]
    C -->|Check Size & Bounds| D{ExceedsMaxBytes?}
    D -->|Yes| E["BinarySearchTruncation"]
    D -->|No| F["StandardJSONDump"]
    E -->|Append Metadata| G["TruncatedJSONString"]
    F -->|Valid Payload| H["SQLiteDatabaseStorage"]
    G -->|Valid Payload| H

    sub-graph CodeEntitySpace
        B
        C
        D
        E
        F
        G
        H
    end
```
Sources: `[deep_extract/string_analysis.py:133-163]`, `[deep_extract/json_safety.py:31-156]()`

---

