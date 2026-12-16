<!-- source: DeepWiki mcp.deepwiki.com · repo soyersoyer/basefind2 · page 3 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [basefind2.py](basefind2.py)

</details>



This page provides formal technical definitions for core concepts, data structures, and functions used across the `basefind2` codebase. It serves as a reference manual linking high-level reverse engineering terminology to concrete Python implementations and functions.

## Core Terminology and Code Mappings

### Flat Binary
A raw, unformatted memory dump, firmware image, or executable binary lacking complex container headers (like ELF or PE headers) where code and data reside at raw physical offsets corresponding directly or linearly to memory layouts.
* Code Context: Scanned directly via file reading routines [basefind2.py:44-59]().

### Base Address
The target memory address loaded into memory where the binary's image mapping begins. It is calculated by subtracting a discovered string offset from a corresponding pointer value (`offset = ptrs[pi] - strs[si]`) [basefind2.py:90]().

### Pointer
A 32-bit unsigned integer value representing a memory address within the binary. Pointers are extracted by scanning the binary in 4-byte increments, unpacking little-endian formats (`<L`), deduplicating, and sorting [basefind2.py:4-11]().
* Implementation: `get_pointers(file)` [basefind2.py:4-11]().

### Difference Array (`get_differences`)
An array containing the mathematical deltas between consecutive sorted elements (either pointers or string offsets). This transforms absolute positions into relative distance profiles, allowing pattern matching invariant of absolute relocations.
* Implementation: `get_differences(ptrs)` [basefind2.py:22-28]().

### Fastsearch
Python’s internal `stringlib` search implementation (a hybrid of Boyer-Moore and Horspool algorithms) accessed via `.find()` on byte arrays (`ptr_diffs_b.find(str_b)`) [basefind2.py:72-84](). It provides high-performance substring searching over binary difference arrays.

### Samplerate (`SAMPLERATE`)
A performance tuning factor (`-s` / `--s`) that determines validation density during candidate scoring [basefind2.py:32-41,50](). Instead of verifying every string match, `count_str` checks every `samplerate`-th element and scales the final score back up [basefind2.py:35-41]().

Sources: [basefind2.py:4-98](), [README.md:1-50]()

---

## Architectural Mapping Diagrams

The following diagrams bridge natural language engineering concepts to their exact code entity locations in `basefind2.py`.

### Diagram 1: Extraction and Delta Generation Pipeline

```mermaid
graph TD
    "RawFile"["Raw File Stream basefind2.py:58"] --> "GetPtrs"["get_pointers basefind2.py:4"]
    "RawFile"["Raw File Stream basefind2.py:58"] --> "GetStrs"["get_strings basefind2.py:13"]
    "GetPtrs" --> "SortPtrs"["Sorted Pointers array basefind2.py:10"]
    "GetStrs" --> "SortStrs"["Sorted String Offsets basefind2.py:18"]
    "SortPtrs" --> "PtrDiffs"["get_differences ptrs basefind2.py:22"]
    "SortStrs" --> "StrDiffs"["get_differences strs basefind2.py:22"]
```
Sources: [basefind2.py:4-28](), [basefind2.py:58-70]()

### Diagram 2: Search, Candidate Derivation, and Validation Flow

```mermaid
graph TD
    "StrDiffsBytes"["str_diffs slice bytes basefind2.py:83"] --> "FastSearch"["ptr_diffs_b.find str_b basefind2.py:84"]
    "PtrDiffsBytes"["ptr_diffs.tobytes basefind2.py:75"] --> "FastSearch"
    "FastSearch" --> "DeriveOffset"["offset = ptrs[pi] - strs[si] basefind2.py:90"]
    "DeriveOffset" --> "Validate"["count_str ptrs_b, strs, offset, samplerate basefind2.py:32"]
    "Validate" --> "ScoreOutput"["Confidence Percentage basefind2.py:96"]
```
Sources: [basefind2.py:32-41](), [basefind2.py:72-98]()