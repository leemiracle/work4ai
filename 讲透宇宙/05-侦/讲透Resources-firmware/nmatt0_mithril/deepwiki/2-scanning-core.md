<!-- source: DeepWiki mcp.deepwiki.com · repo nmatt0/mithril · page 2 Scanning Core · fetched 2026-11-16 -->

# Scanning Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/engine.cpp](src/engine.cpp)
- [src/reader.hpp](src/reader.hpp)

</details>



## Purpose and Scope

The Scanning Core provides the foundational primitives and utilities utilized by all analysis passes within `mithril`. At its core, the architecture enforces strict bounds-checked memory access, fast multi-pattern matching via Aho-Corasick automata, and robust text and path evaluation rules. 

Because this is a parent page, it offers a high-level architectural overview of these primitives and how they interact. For deep technical details, implementation specifics, and data structures, please refer to the dedicated child pages:
- [Engine, Reader and Aho-Corasick Matching](#2.1)
- [Rules: Built-in and User-Defined](#2.2)
- [Utility Libraries](#2.3)

---

## Architectural Overview of Scanning Primitives

The scanning subsystem bridges raw byte streams (such as firmware images or extracted filesystem archives) with declarative vulnerability and secret rules. The primary driver of this process is the `Engine` class, which coordinates content analysis, decoding passes (like base64 or UTF-16LE), and path-based evaluations.

All access to underlying byte buffers is routed exclusively through the `Reader` class [src/reader.hpp:1-7]/[src/reader.hpp:41-76] to eliminate out-of-bounds access vulnerabilities when processing untrusted firmware binaries.

Diagram: Scanning Core Component Relationship
```mermaid
graph TD
    Data["Raw Firmware / File Buffer"] --> ReaderObj["ft::Reader [src/reader.hpp:41-76]"]
    ReaderObj --> EngineObj["ft::Engine [src/engine.cpp:69-79]"]
    EngineObj --> AC["Aho-Corasick Automaton ac_ [src/engine.cpp:71-78]"]
    EngineObj --> Rules["ContentRule / PathRule"]
    EngineObj --> Findings["std::vector<Finding> [src/engine.cpp:81-112]"]
    
    subclass EngineObj code_entity;
    subclass ReaderObj code_entity;
```
Sources: [src/reader.hpp:41-76](), [src/engine.cpp:69-112]()

---

## Sub-Topics and Child Pages

### 2.1. Engine, Reader and Aho-Corasick Matching

The scanning engine implements content and path rules using an optimized multi-pattern search strategy. Before executing regex or heavy string matching, the `Engine` samples blocks of data using a text-ish heuristic (`block_textish`) [src/engine.cpp:54-65] to bypass binary-heavy regions or encrypted blocks. 

Key architectural components covered in detail in the child page include:
- **`ft::Reader`**: A bounds-checked buffer reader ensuring safe parsing with `std::optional` return values [src/reader.hpp:1-78].
- **`ft::Engine`**: Manages `ContentRule` and `PathRule` sets, running raw scans, base64 decode-then-scan passes, and UTF-16LE collapse-then-scan passes [src/engine.cpp:69-183].
- **Aho-Corasick Automaton (`ac_`)**: Fast multi-string matching for rule anchors [src/engine.cpp:71-78].
- **Entropy Helpers**: Calculates Shannon entropy to reduce false positives on high-entropy random byte sequences [src/engine.cpp:89].

For details, see [Engine, Reader and Aho-Corasick Matching](#2.1).

Diagram: Content Scanning and Decoding Pipeline
```mermaid
graph TD
    ScanStart["Engine::scan_content [src/engine.cpp:114]"] --> CheckBlock["block_textish [src/engine.cpp:54]"]
    CheckBlock -->|Text-ish Block| RawScan["1. Raw scan_rules [src/engine.cpp:134]"]
    CheckBlock -->|Text-ish Block| B64Scan["2. Base64 Decode-then-scan [src/engine.cpp:137]"]
    CheckBlock -->|Text-ish Block| UTF16Scan["3. UTF-16LE Collapse-then-scan [src/engine.cpp:153]"]
    RawScan --> Dedup["Deduplicate Findings [src/engine.cpp:173]"]
    B64Scan --> Dedup
    UTF16Scan --> Dedup
```
Sources: [src/engine.cpp:54-183]()

### 2.2. Rules: Built-in and User-Defined

Mithril separates its detection logic from the scanning execution engine via declarative rules. Rules specify anchors, regex validation patterns, confidence tiers, and minimum entropy thresholds.

The child page covers:
- **Rule Model**: Structure of `ContentRule` and `PathRule`.
- **Built-in Secret Rules**: Pre-compiled signatures for API keys, private keys, passwords, and tokens.
- **User Rule JSON Loading**: Mechanism for loading custom scanning rules dynamically from user-supplied configuration files.

For details, see [Rules: Built-in and User-Defined](#2.2).

### 2.3. Utility Libraries

A collection of lightweight, dependency-free utility headers supports the scanning core and analysis passes. 

The child page covers:
- **JSON Parser/Emitter**: Lightweight structured data serialization.
- **String and I/O Utilities (`strutil`, `io_util`)**: Text manipulation and stream handling helpers.
- **Cryptographic Hash Functions**: CRC32 and SHA256 implementations.
- **Compression**: DEFLATE inflation helpers (`inflate`).
- **BigInt Bignum**: Arbitrary-precision integer arithmetic for cryptographic public-key analysis passes.

For details, see [Utility Libraries](#2.3).

---

