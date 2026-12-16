<!-- source: DeepWiki mcp.deepwiki.com · repo soyersoyer/basefind2 · page 2 Algorithm and Implementation · fetched 2026-11-16 -->

# Algorithm and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [basefind2.py](basefind2.py)

</details>



This page provides an overview of the detection pipeline implemented in `basefind2.py`, which is designed to discover the base address of flat 32-bit binaries. The core mechanism correlates differences between string offsets and pointer offsets using fast pattern matching, bypassing the need to exhaustively brute-force all possible base addresses. 

For full technical details on each phase of the pipeline, refer to the following child pages:
- [Extraction: Pointers and Strings](#2.1)
- [Difference Arrays and Pattern Matching](#2.2)
- [Candidate Validation and Scoring](#2.3)
- [Tuning and Performance](#2.4)

---

### Pipeline Overview

The `basefind2.py` script executes a sequential workflow that transforms raw binary data into structured difference sequences, matches delta windows, and scores candidate base addresses.

```mermaid
graph TD
    subgraph "Raw Binary Input"
        A["File Read [basefind2.py:58-59]"]
    end

    subgraph "Extraction Phase"
        A --> B["get_pointers() [basefind2.py:4-11]"]
        A --> C["get_strings() [basefind2.py:13-20]"]
    end

    subgraph "Difference Calculation"
        B --> D["get_differences() [basefind2.py:22-28]"]
        C --> E["get_differences() [basefind2.py:22-28]"]
    end

    subgraph "Pattern Matching & Derivation"
        D --> F["ptr_diffs.tobytes() [basefind2.py:75]"]
        E --> G["str_diffs slice [basefind2.py:83]"]
        G --> H["fastsearch find() [basefind2.py:84]"]
        H --> I["Offset Calculation [basefind2.py:90]"]
    end

    subgraph "Validation"
        I --> J["count_str() [basefind2.py:32-41]"]
    end
```

Sources: [basefind2.py:4-98]()

---

### 2.1 Extraction: Pointers and Strings

The pipeline begins by parsing the raw binary contents to locate candidate 32-bit little-endian pointers and printable ASCII strings. Pointers are extracted by scanning every 4-byte aligned offset, unpacking them via `struct.unpack("<L", ...)`, deduplicating, and sorting the results [basefind2.py:4-11]. Strings are identified using a regular expression that matches sequences of printable characters meeting a configurable minimum length (`str_len`) [basefind2.py:13-20].

For detailed implementation and parsing mechanics, see [Extraction: Pointers and Strings](#2.1).

Sources: [basefind2.py:4-20]()

---

### 2.2 Difference Arrays and Pattern Matching

Once pointers and strings are isolated, `basefind2.py` computes sequential delta (difference) arrays for both sets using `get_differences()` [basefind2.py:22-28]. By converting the pointer differences into a raw byte array (`ptr_diffs_b`), the algorithm leverages Python's optimized `stringlib` `find` routine (a hybrid Boyer-Moore and Horspool implementation) to rapidly locate string difference windows (`str_diffs`) within the pointer differences [basefind2.py:72-84]. Matches yield candidate base offsets [basefind2.py:90].

For an in-depth breakdown of delta array generation and pattern matching, see [Difference Arrays and Pattern Matching](#2.2).

Sources: [basefind2.py:22-28](), [basefind2.py:72-90]()

---

### 2.3 Candidate Validation and Scoring

To filter out false positives among the derived offset candidates, `basefind2.py` invokes `count_str()` [basefind2.py:32-41]. This validation routine samples the identified pointer array at a configurable interval (`samplerate`) to verify how many expected string pointers actually exist at the calculated base offset [basefind2.py:35-41]. The final score is expressed as a confidence percentage relative to the total number of extracted strings [basefind2.py:96].

For details on sampling tradeoffs and confidence metrics, see [Candidate Validation and Scoring](#2.3).

Sources: [basefind2.py:32-41](), [basefind2.py:96-97]()

---

### 2.4 Tuning and Performance

The performance and accuracy of `basefind2.py` depend heavily on command-line arguments: minimum string length (`-sl`), difference window length (`-dl`), and validation sample rate (`-s`) [basefind2.py:48-50]. Lower sample rates increase accuracy at the cost of execution time, while difference window lengths dictate pattern uniqueness and memory overhead during `tobytes()` conversion [basefind2.py:74-75].

For a complete analysis of parameter tuning, runtime complexity, and memory considerations, see [Tuning and Performance](#2.4).

Sources: [basefind2.py:43-56](), [basefind2.py:74-75]()

---

