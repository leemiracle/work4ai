<!-- source: DeepWiki mcp.deepwiki.com · repo sgayou/rbasefind · page 4 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Cargo.toml](Cargo.toml)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



## Purpose and Scope
This page defines the domain terms and core data structures used across the `rbasefind` codebase. It links high-level reverse-engineering concepts and configuration options to their concrete Rust implementations and struct definitions.

Sources: `[src/lib.rs:24-193]()`, `[README.md:1-82]()`

---

## Domain Terms

### Base Address
The virtual memory address where a binary image is loaded for execution. In `rbasefind`, the base address is unknown for flat binaries and is brute-forced by calculating the intersection between shifted string offsets and 32-bit pointer values.
- **Code Reference:** `[src/lib.rs:170-193]()`, `[README.md:5-7]()`

### Flat Binary
A raw binary image containing machine code and data without standard container headers (such as ELF, PE, or Mach-O). Because metadata is absent, heuristics must be used to determine memory layout.
- **Code Reference:** `[src/lib.rs:40-41]()`, `[README.md:5-5]()`

### Endianness
The byte ordering used when reading 32-bit words from the binary buffer. `rbasefind` supports both little-endian (default) and big-endian modes via `Config::big_endian` and the `byteorder` crate.
- **Code Reference:** `[src/lib.rs:25-25]`, `[src/lib.rs:45-45]`, `[src/lib.rs:156-160]()`

### Offset / Stride
The step size (`Config::offset`) used when iterating through candidate base addresses during the scan phase. Must be a power of two, defaulting to `0x1000` (4 KB pages).
- **Code Reference:** `[src/lib.rs:29-29]`, `[src/lib.rs:49-49]`, `[src/lib.rs:78-81]()`

### Intersection Score
The quantitative metric used to rank base address candidates. It represents the size of the set intersection between string offsets shifted by a candidate base address (`news`) and extracted 32-bit pointer values (`pointers`).
- **Code Reference:** `[src/lib.rs:189-192]`, `[README.md:5-5]()`

### Min String Length
The lower bound (`Config::min_str_len`) for ASCII string extraction. Strings shorter than this threshold are ignored by the regex scanner, reducing noise and search space size.
- **Code Reference:** `[src/lib.rs:27-27]`, `[src/lib.rs:46-46]`, `[src/lib.rs:144-144]()`

### Max Matches
The display limit (`Config::max_matches`) specifying the maximum number of top-scoring base address candidates to output upon completion.
- **Code Reference:** `[src/lib.rs:28-28]`, `[src/lib.rs:47-47]()`

Sources: `[src/lib.rs:24-193]()`, `[README.md:1-80]()`

---

## Code Entities and Structures

### Config
The central configuration struct populated via `clap` command-line argument parsing. It encapsulates runtime parameters including `big_endian`, `filename`, `min_str_len`, `max_matches`, `offset`, `progress`, and `threads`.
- **Code Reference:** `[src/lib.rs:24-98]()`

### Interval
A struct representing a partitioned sub-range of the 32-bit address space (`start_addr` to `end_addr`) assigned to a specific worker thread during parallel scanning.
- **Code Reference:** `[src/lib.rs:100-139]()`

### FnvHashSets
A type alias or instantiation using `fnv::FnvHashSet`, a faster non-cryptographic hash set used to store extracted string offsets (`get_strings`) and pointer values (`get_pointers`).
- **Code Reference:** `[src/lib.rs:10-10]`, `[src/lib.rs:142-142]`, `[src/lib.rs:153-153]()`

### MultiBar
A progress bar management struct imported from the `pbr` crate, used to coordinate concurrent progress output when the `--progress` flag is enabled.
- **Code Reference:** `[src/lib.rs:11-11]`, `[src/lib.rs:175-175]()`

Sources: `[src/lib.rs:10-98]`, `[src/lib.rs:100-175]()`

---

## Architectural Mapping Diagrams

### Diagram 1: Domain Concept to Code Entity Mapping
```mermaid
graph TD
    A["NaturalLanguage:BaseAddressCandidate"] --> B["CodeEntity:current_addr"]
    C["NaturalLanguage:AddressStride"] --> D["CodeEntity:Config.offset"]
    E["NaturalLanguage:AddressPartition"] --> F["CodeEntity:Interval::get_range"]
    G["NaturalLanguage:PointerSet"] --> H["CodeEntity:get_pointers"]
    I["NaturalLanguage:StringOffsetSet"] --> J["CodeEntity:get_strings"]
    K["NaturalLanguage:IntersectionScore"] --> L["CodeEntity:BinaryHeap"]
```
Sources: `[src/lib.rs:24-192]`, `[README.md:5-7]`

### Diagram 2: Configuration and Execution Pipeline Entities
```mermaid
graph TD
    CLI["CLIArguments"] -->|parsed_by| Config["Config struct src/lib.rs:24"]
    Config -->|drives| Strings["get_strings src/lib.rs:141"]
    Config -->|drives| Pointers["get_pointers src/lib.rs:152"]
    Config -->|partitions| Interval["Interval::get_range src/lib.rs:106"]
    Strings -->|iterated_in| FindMatches["find_matches src/lib.rs:170"]
    Pointers -->|intersected_with| FindMatches
    Interval -->|bounds| FindMatches
    FindMatches -->|ranked_in| Heap["BinaryHeap src/lib.rs:179"]
```
Sources: `[src/lib.rs:24-192]`, `[src/lib.rs:106-139]`