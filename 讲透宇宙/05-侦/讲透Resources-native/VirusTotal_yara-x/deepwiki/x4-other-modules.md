<!-- source: DeepWiki mcp.deepwiki.com · repo VirusTotal/yara-x · extra page Other Modules · fetched 2026-11-16 -->

# Other Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/fuzz/fuzz_targets/dex_parser.rs](lib/fuzz/fuzz_targets/dex_parser.rs)
- [lib/src/modules/crx/mod.rs](lib/src/modules/crx/mod.rs)
- [lib/src/modules/cuckoo/mod.rs](lib/src/modules/cuckoo/mod.rs)
- [lib/src/modules/cuckoo/schema.rs](lib/src/modules/cuckoo/schema.rs)
- [lib/src/modules/cuckoo/tests/mod.rs](lib/src/modules/cuckoo/tests/mod.rs)
- [lib/src/modules/cuckoo/tests/testdata/1.json](lib/src/modules/cuckoo/tests/testdata/1.json)
- [lib/src/modules/cuckoo/tests/testdata/1.out](lib/src/modules/cuckoo/tests/testdata/1.out)
- [lib/src/modules/cuckoo/tests/testdata/1.yar](lib/src/modules/cuckoo/tests/testdata/1.yar)
- [lib/src/modules/cuckoo/tests/testdata/2.json](lib/src/modules/cuckoo/tests/testdata/2.json)
- [lib/src/modules/cuckoo/tests/testdata/2.out](lib/src/modules/cuckoo/tests/testdata/2.out)
- [lib/src/modules/cuckoo/tests/testdata/2.yar](lib/src/modules/cuckoo/tests/testdata/2.yar)
- [lib/src/modules/dex/mod.rs](lib/src/modules/dex/mod.rs)
- [lib/src/modules/dex/parser.rs](lib/src/modules/dex/parser.rs)
- [lib/src/modules/dex/tests/mod.rs](lib/src/modules/dex/tests/mod.rs)
- [lib/src/modules/dex/tests/testdata/2c96859a5adbb5ab72ac279a57594b86cbcbbd277e9bafea672c51201737d6a3.out](lib/src/modules/dex/tests/testdata/2c96859a5adbb5ab72ac279a57594b86cbcbbd277e9bafea672c51201737d6a3.out)
- [lib/src/modules/dex/tests/testdata/b22108c4e0283e073bddac530bc1286515e078441d92a41e826578e0163d6faf.out](lib/src/modules/dex/tests/testdata/b22108c4e0283e073bddac530bc1286515e078441d92a41e826578e0163d6faf.out)
- [lib/src/modules/dex/tests/testdata/c14c75d58399825287e0ee0fcfede6ec06f93489fb52f70bca2736fae5fceab2.out](lib/src/modules/dex/tests/testdata/c14c75d58399825287e0ee0fcfede6ec06f93489fb52f70bca2736fae5fceab2.out)
- [lib/src/modules/elf/parser.rs](lib/src/modules/elf/parser.rs)
- [lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.in.zip](lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.in.zip)
- [lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.out](lib/src/modules/elf/tests/testdata/0a0a8ae4ef6ddd1fbb707b0822bda1ecdac6e38287f0fd9652be51390047558b.out)
- [lib/src/modules/elf/tests/testdata/71adb87ee8ee76f32f54c70584ef14f67a4bc6f55df3f847c344726405927a1e.in.zip](lib/src/modules/elf/tests/testdata/71adb87ee8ee76f32f54c70584ef14f67a4bc6f55df3f847c344726405927a1e.in.zip)
- [lib/src/modules/elf/tlsh/error.rs](lib/src/modules/elf/tlsh/error.rs)
- [lib/src/modules/elf/tlsh/helper.rs](lib/src/modules/elf/tlsh/helper.rs)
- [lib/src/modules/elf/tlsh/mod.rs](lib/src/modules/elf/tlsh/mod.rs)
- [lib/src/modules/elf/tlsh/tests.rs](lib/src/modules/elf/tlsh/tests.rs)
- [lib/src/modules/lnk/parser.rs](lib/src/modules/lnk/parser.rs)
- [lib/src/modules/vt/typos.rs](lib/src/modules/vt/typos.rs)
- [lib/src/wasm/string.rs](lib/src/wasm/string.rs)

</details>



This document covers YARA-X modules beyond the primary PE and Mach-O file format parsers. It includes specialized file format parsers for ELF, DEX, LNK, and CRX, as well as utility modules and the VirusTotal (VT) threat intelligence module.

## ELF Module (with TLSH)

The ELF module parses Executable and Linkable Format files. A notable feature is the integration of Trend Micro Locality Sensitive Hashing (TLSH) for fuzzy matching of byte streams.

### ELF Parsing Logic
The `ElfParser` uses the `nom` parser combinator library to extract headers, segments, and section information.

```mermaid
graph TD
    subgraph "ElfParser Lifecycle" [lib/src/modules/elf/parser.rs]
        A["ElfParser::new()"] --> B["parse(data)"]
        B --> C["Verify Magic 0x7f454c46"]
        C --> D["Identify Class (32/64-bit)"]
        D --> E["Determine Endianness"]
        E --> F["parse_ehdr (Executable Header)"]
        F --> G["parse_segments (Program Headers)"]
        G --> H["parse_sections (Section Headers)"]
        H --> I["parse_sym_table (.symtab/.dynsym)"]
    end
    
    subgraph "Data Structures" [lib/src/modules/protos/elf.proto]
        J["elf::ELF (Protobuf)"]
        K["elf::Segment"]
        L["elf::Section"]
    end
    
    B -.-> J
    G -.-> K
    H -.-> L
```

### TLSH Fuzzy Hashing
YARA-X includes a native implementation of TLSH, which allows for similarity comparisons between files.

*   **Implementation**: The `TlshBuilder` processes input data using a sliding window of 5 bytes to populate 256 buckets [lib/src/modules/elf/tlsh/mod.rs:193-220]().
*   **Quartiles**: It computes quartiles (Q1, Q2, Q3) from bucket counts to generate the hash [lib/src/modules/elf/tlsh/helper.rs:91-187]().
*   **Distance**: The `diff` function calculates the distance between two hashes, considering length and quartile ratios [lib/src/modules/elf/tlsh/mod.rs:83-113]().

Sources: [lib/src/modules/elf/parser.rs:24-198](), [lib/src/modules/elf/tlsh/mod.rs:37-235](), [lib/src/modules/elf/tlsh/helper.rs:5-50]()

---

## DEX Module (Android)

The DEX module parses Dalvik Executable files used by the Android runtime. It extracts strings, types, methods, and class definitions.

### DEX Parser Architecture
The parser identifies the DEX version and handles both standard and "reverse" endianness.

```mermaid
graph LR
    subgraph "Dex::parse" [lib/src/modules/dex/parser.rs]
        A["parse_dex_header"] --> B["parse_strings"]
        B --> C["parse_types"]
        C --> D["parse_protos"]
        D --> E["parse_fields"]
        E --> F["parse_methods"]
        F --> G["parse_class_defs"]
    end
    
    subgraph "Exported Functions" [lib/src/modules/dex/mod.rs]
        H["checksum()"]
        I["signature()"]
        J["contains_string()"]
    end
    
    A -- "Header Info" --> H
    A -- "Header Info" --> I
    B -- "String Pool" --> J
```

*   **Header Verification**: Validates magic `dex\n` and version [lib/src/modules/dex/parser.rs:75-85]().
*   **Caching**: The module uses `thread_local!` storage to cache `CHECKSUM_CACHE` and `SIGNATURE_CACHE` during a scan to avoid re-calculating Adler32 and SHA1 values [lib/src/modules/dex/mod.rs:17-21]().

Sources: [lib/src/modules/dex/parser.rs:14-168](), [lib/src/modules/dex/mod.rs:1-160]()

---

## LNK and CRX Modules

### Windows LNK Parser
The `LnkParser` extracts metadata from Windows Shell Link files, including file attributes, timestamps, and path information.
*   **Structure**: Parses `SHELL_LINK_HEADER`, `LINKTARGET_IDLIST`, `LINKINFO`, and `STRING_DATA` [lib/src/modules/lnk/parser.rs:31-175]().
*   **Overlay**: Detects data appended after the terminal block as an overlay [lib/src/modules/lnk/parser.rs:154-172]().

### Chrome Extension (CRX) Parser
The CRX module identifies Chrome Browser Extension files and extracts manifest permissions.
*   **Permhash**: Provides a `permhash()` function that returns a SHA-256 hash of the extension's permissions [lib/src/modules/crx/mod.rs:34-67]().

Sources: [lib/src/modules/lnk/parser.rs:19-176](), [lib/src/modules/crx/mod.rs:1-70]()

---

## Cuckoo Module

The Cuckoo module allows YARA rules to match against behavioral reports generated by the Cuckoo Sandbox.

### Behavioral Data Flow
The module receives the Cuckoo JSON report as metadata during the scan.

```mermaid
graph TD
    A["Scan Meta (JSON)"] --> B["serde_json::from_slice"]
    B --> C["schema::CuckooJson"]
    C --> D["LOCAL_DATA (thread_local)"]
    
    subgraph "Query Functions" [lib/src/modules/cuckoo/mod.rs]
        E["network.dns_lookup"]
        F["network.http_request"]
        G["behavior.mutex"]
    end
    
    D --> E
    D --> F
    D --> G
```

*   **Local Storage**: Report data is stored in a `thread_local!` `Rc<CuckooJson>` for efficient access by exported functions [lib/src/modules/cuckoo/mod.rs:11-23]().
*   **Regex Support**: Many functions, such as `network.dns_lookup`, accept a `RegexId` to match against behavioral strings using the YARA-X regex engine [lib/src/modules/cuckoo/mod.rs:49-64]().

Sources: [lib/src/modules/cuckoo/mod.rs:1-146](), [lib/src/modules/cuckoo/schema.rs:7-58]()

---

## VirusTotal Module

The VirusTotal module (`vt`) provides threat intelligence context, focusing on domain permutation detection and IP analysis.

### Domain Permutation Detection
The module identifies visually or structurally similar domains used in phishing or squatting.

| Permutation Type | Description | Algorithm |
| :--- | :--- | :--- |
| **Typo** | Keyboard proximity or common mistakes | `insertion`, `omission`, `replacement`, `doubling`, `swap` |
| **Homoglyph** | Visually similar Unicode characters | `is_homoglyph` character mapping |
| **Bitsquatting** | Single-bit flips in characters | `bitsquatting` logic |
| **Interleaved** | Subdomain or hyphen insertion | `interleaved_subdomain`, `interleaved_hyphen` |

### Typo Detection Logic
The typo algorithms utilize QWERTY keyboard proximity via `qwerty_neighbours` [lib/src/modules/vt/typos.rs:202-246]().

*   **Insertion**: Checks if a character was added near its neighbors [lib/src/modules/vt/typos.rs:11-40]().
*   **Swap**: Detects transposition of two adjacent characters [lib/src/modules/vt/typos.rs:162-194]().
*   **Vowel Swap**: Specifically looks for single vowel substitutions [lib/src/modules/vt/typos.rs:101-120]().

Sources: [lib/src/modules/vt/typos.rs:1-246](), [lib/src/modules/vt/mod.rs:1-235]()

---

## Utility Modules

YARA-X provides several utility modules for common operations:

*   **Hash**: Provides `md5`, `sha1`, `sha256`, and `checksum32` functions.
*   **Math**: Functions for entropy calculation, `mean`, `deviation`, and bitwise operations.
*   **String**: Utilities for string manipulation within rules.
*   **Console**: Allows logging messages to stdout/stderr during rule execution.
*   **Time**: Provides `now()` and timestamp conversion functions.
*   **Magic**: Integration with `libmagic` (if enabled) for file type identification.

### String Runtime Handling
The `RuntimeString` enum handles different string backends in the WASM runtime:
*   `Literal(LiteralId)`: Strings from the rule's literal pool [lib/src/wasm/string.rs:77]().
*   `ScannedDataSlice`: References directly into the file being scanned [lib/src/wasm/string.rs:80]().
*   `Rc(Rc<BString>)`: Dynamically generated strings (e.g., from module functions) [lib/src/wasm/string.rs:87]().

Sources: [lib/src/wasm/string.rs:74-151]()

---

