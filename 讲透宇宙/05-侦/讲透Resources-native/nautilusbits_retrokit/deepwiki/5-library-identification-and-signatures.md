<!-- source: DeepWiki mcp.deepwiki.com · repo nautilusbits/retrokit · page 5 Library Identification and Signatures · fetched 2026-11-16 -->

# Library Identification and Signatures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [retrokit/knowledge/libraries.json](retrokit/knowledge/libraries.json)
- [retrokit/libs.py](retrokit/libs.py)
- [retrokit/media.py](retrokit/media.py)
- [retrokit/sigs.py](retrokit/sigs.py)
- [tests/test_media.py](tests/test_media.py)

</details>



Retrokit provides a multi-tiered subsystem for identifying, cataloging, and matching third-party libraries commonly embedded in 32-bit DOS and Win32 games from the 1993–2010 era. Because games frequently link static run-times (such as Open Watcom C/C++ libraries) or bundle proprietary middleware (such as Miles Sound System, Smacker video, and Bink), recognizing these code components is critical for automated de-anonymization and prototype recovery.

The identification subsystem combines static manifest data, exact binary signatures with wildcard support, and instruction-shape fuzzy matching.

---

## 5.1 Library Knowledge Base

The first tier of identification relies on a structured JSON catalog located at `retrokit/knowledge/libraries.json`, which pairs known third-party runtimes and middleware with heuristic evidence. The detection engine is implemented in `retrokit/libs.py`, which scans target binaries and their surrounding directory structures for strings, imported Dynamic Link Libraries (DLLs), import name prefixes, auxiliary files, and magic bytes [retrokit/libs.py:85-135, retrokit/knowledge/libraries.json:1-63].

Detected libraries are mapped to architectural notes and corresponding C header prototypes (such as `watcom_clib.h`, `win32/mss.h`, and `win32/rad.h`) stored within the `retrokit/knowledge/` directory [retrokit/knowledge/libraries.json:20,62,153].

For details, see [Library Knowledge Base](#5.1).

**Sources:**
- `retrokit/knowledge/libraries.json:1-222`
- `retrokit/libs.py:1-171`

---

## 5.2 Signature Format, Building and Learning

When libraries are statically linked into linear executables (LE/LX) or portable executables (PE), string heuristics alone are insufficient to identify individual functions. Retrokit implements a binary signature engine in `retrokit/sigs.py` that utilizes pattern matching with wildcard bytes to locate library functions without requiring Ghidra [retrokit/sigs.py:1-16,35-56].

Signatures are stored in compressed text files (`.sig.gz`) conforming to the `# retrokit-sigs 1` format specification [retrokit/sigs.py:18,34,105]. Users can compile custom signature sets directly from original Open Watcom OMF libraries using `retrokit sigs build`, leveraging `wlink` map files to extract exact linker output bytes [retrokit/sigs.py:8-10,132-179].

For details, see [Signature Format, Building and Learning](#5.2).

**Sources:**
- `retrokit/sigs.py:1-179`

---

## 5.3 Fuzzy Matching Tier

To handle compiler optimizations, minor version shifts, and register allocation differences that break exact byte signatures, retrokit incorporates a fuzzy matching tier implemented in `retrokit/fuzzy.py`. This tier normalizes instruction bytes, extracts instruction shapes, computes 4-gram structural signatures, scores callee cross-references, and applies caching thresholds to propose probable function identities.

For details, see [Fuzzy Matching Tier](#5.3).

**Sources:**
- `retrokit/sigs.py:1-64`

---

## Subsystem Architecture and Code Flow

The following diagrams illustrate how natural-language identification queries and binary inputs map onto concrete code entities within the retrokit library subsystem, and how detection flows from catalog evaluation to signature and fuzzy matching.

```mermaid
graph TD
    subgraph "Natural Language Space"
        L1["Library Catalog Query"]
        L2["Binary Signature Match"]
        L3["Fuzzy Instruction Match"]
    end

    subgraph "Code Entity Space"
        C1["retrokit/libs.py:detect()"]
        C2["retrokit/knowledge/libraries.json"]
        C3["retrokit/sigs.py:Sig"]
        C4["retrokit/sigs.py:read()"]
        C5["retrokit/fuzzy.py"]
    end

    L1 --> C1
    L1 --> C2
    L2 --> C3
    L2 --> C4
    L3 --> C5
```
**Sources:**
- `retrokit/libs.py:85-135`
- `retrokit/knowledge/libraries.json:1-10`
- `retrokit/sigs.py:41-96`

```mermaid
graph TD
    A["TargetGameBinary"] --> B["retrokit/libs.py"]
    A --> C["retrokit/sigs.py"]
    A --> D["retrokit/fuzzy.py"]

    B -->|"Reads"| E["retrokit/knowledge/libraries.json"]
    C -->|"Loads"| F["retrokit/sigs/*.sig.gz"]
    D -->|"Normalizes"| G["Instruction Shapes"]

    B --> H["Detected Library List"]
    C --> I["Exact Symbol Matches"]
    D --> J["Fuzzy Proposals"]

    H --> K["Workspace Notes / Proposals"]
    I --> K
    J --> K
```
**Sources:**
- `retrokit/libs.py:85-135`
- `retrokit/sigs.py:79-96`
- `retrokit/knowledge/libraries.json:1-10`

---

