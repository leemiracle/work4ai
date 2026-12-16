<!-- source: DeepWiki mcp.deepwiki.com · repo danielplohmann/smda · page 4 Data Model: SmdaReport, SmdaFunction, and Related Classes · fetched 2026-11-16 -->

# Data Model: SmdaReport, SmdaFunction, and Related Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/smda/common/SmdaFunction.py](src/smda/common/SmdaFunction.py)
- [src/smda/common/SmdaReport.py](src/smda/common/SmdaReport.py)
- [tests/testCommonModels.py](tests/testCommonModels.py)
- [tests/testSmdaReportBuffer.py](tests/testSmdaReportBuffer.py)

</details>



This page provides a high-level overview of the SMDA data model hierarchy, which represents the final output of the disassembly engine. The model is organized as a hierarchical tree of objects encapsulating the recovered Control Flow Graph (CFG), metadata, and binary characteristics. 

For detailed specifications, field definitions, and low-level methods, see the child pages:
- **[SmdaReport](#4.1)** — SmdaReport fields, methods, IAT population, buffer embedding, and pickling.
- **[SmdaFunction, SmdaBasicBlock, and SmdaInstruction](#4.2)** — SmdaFunction details, hashing, block structures, and instruction-level attributes.

---

## Overview of the Data Hierarchy

The SMDA data model follows a strict parent-child relationship designed to facilitate easy traversal of a binary's structure. At the top level, a single `SmdaReport` represents the entire analyzed artifact, which then contains multiple `SmdaFunction` objects. Each function is further broken down into `SmdaBasicBlock` objects, which finally contain individual `SmdaInstruction` objects.

### Entity Relationship Diagram

The following diagram illustrates how the natural language concepts of a binary report map to specific code entities within the `smda.common` namespace.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["BinaryAnalysisReport"]
        B["Function"]
        C["BasicBlock"]
        D["Instruction"]
    end

    subgraph "CodeEntitySpace"
        A1["SmdaReport"]
        B1["SmdaFunction"]
        C1["SmdaBasicBlock"]
        D1["SmdaInstruction"]
    end

    A -- "represented by" --> A1
    B -- "represented by" --> B1
    C -- "represented by" --> C1
    D -- "represented by" --> D1

    A1 -->|contains many| B1
    B1 -->|contains many| C1
    C1 -->|contains many| D1
```
Sources: [src/smda/common/SmdaReport.py:79-125](), [src/smda/common/SmdaFunction.py:175-180](), [src/smda/common/SmdaInstruction.py:13-33]()

---

## SmdaReport Overview

The `SmdaReport` class is the primary container for all analysis results. It stores global information such as the `base_addr`, `architecture`, `bitness`, and various cryptographic hashes (`sha256`, `pe_header_hash`) [src/smda/common/SmdaReport.py:79-125](). It also manages the `xcfg`, a dictionary mapping function offsets to `SmdaFunction` objects [src/smda/common/SmdaReport.py:114]().

Key capabilities managed at the report level include:
*   **CFG Management:** Methods to retrieve functions by address or iterate through them [tests/testCommonModels.py:70-71]().
*   **Binary Synthesis:** Support for reconstructing a valid binary from the report data.
*   **Buffer Storage:** Options to embed and pack the original binary buffer using base85 and zlib compression for standalone portability [src/smda/common/SmdaReport.py:609-629]().

For detailed field definitions, IAT population logic, buffer packing (`_packBuffer`), and metadata handling, see **[SmdaReport](#4.1)**.

Sources: [src/smda/common/SmdaReport.py:79-125](), [src/smda/common/SmdaReport.py:114](), [src/smda/common/SmdaReport.py:609-629](), [tests/testCommonModels.py:70-71]()

---

## SmdaFunction, SmdaBasicBlock, and SmdaInstruction Overview

The lower levels of the hierarchy focus on code structure and semantics:

*   **SmdaFunction:** Represents a single recovered function, storing graph metrics like `nesting_depth` and strongly connected components (`strongly_connected_components`) [src/smda/common/SmdaFunction.py:175-180](). It also generates specialized hashes like `pic_hash` and `opc_hash` for similarity matching [src/smda/common/SmdaFunction.py:600-601]().
*   **SmdaBasicBlock:** A contiguous sequence of instructions with a single entry and exit point [src/smda/common/SmdaBasicBlock.py:13-33]().
*   **SmdaInstruction:** The smallest unit, containing raw `bytes`, `mnemonic`, and `operands` [src/smda/common/SmdaInstruction.py:13-33](). It can lazily provide detailed Capstone instruction objects via `getDetailed()` [src/smda/common/SmdaInstruction.py:153-157]().

For details on hashing algorithms, block normalization, data references, and exception handling try ranges, see **[SmdaFunction, SmdaBasicBlock, and SmdaInstruction](#4.2)**.

Sources: [src/smda/common/SmdaFunction.py:175-180](), [src/smda/common/SmdaFunction.py:600-601](), [src/smda/common/SmdaBasicBlock.py:13-33](), [src/smda/common/SmdaInstruction.py:13-33](), [src/smda/common/SmdaInstruction.py:153-157]()

---

## Serialization and Persistence

SMDA is designed for interoperability and efficient storage. The data model supports three primary forms of persistence:

1. **Dictionary Serialization (`toDict` / `fromDict`):** All classes implement `toDict()` to export their state into standard Python dictionaries suitable for JSON serialization. `fromDict()` reconstructs the object graph from these dictionaries.
2. **Pickling and Multiprocessing:** The model is compatible with Python's `pickle` module, enabling usage in `multiprocessing` workflows. To support pickling across process boundaries, classes like `SmdaInstruction` exclude non-picklable `ctypes` pointers (such as Capstone instruction details) during state export and recreate them lazily upon access [src/smda/common/SmdaInstruction.py:142-145]().
3. **Lazy Loading with `LazyIntKeyDict`:** To handle large reports efficiently, SMDA uses `LazyIntKeyDict` [src/smda/common/SmdaFunction.py:90-174](). This enables dictionaries with integer keys (common in CFGs) to be stored as strings in JSON formats while converting back to integers transparently upon access [tests/testCommonModels.py:41-45]().

### Serialization Flow Diagram

```mermaid
graph LR
    A["SmdaReportObject"] -- "toDict()" --> B["PythonDict"]
    B -- "json.dump()" --> C["JSONFile"]
    C -- "json.load()" --> D["PythonDict"]
    D -- "fromDict()" --> E["SmdaReportObject"]
    
    A -- "pickle.dumps()" --> F["ByteStream"]
    F -- "pickle.loads()" --> A
```
Sources: [src/smda/common/SmdaInstruction.py:142-145](), [src/smda/common/SmdaFunction.py:90-174](), [tests/testCommonModels.py:41-45]()

---

## Version Compatibility

The SMDA data model includes logic to handle legacy reports. When importing older reports via `fromDict()`, SMDA inspects the `smda_version` string and recomputes fields that may have changed due to algorithm or escaper updates:
* **Hashing:** `pic_hash` is recalculated if the report was generated by an older engine version with different instruction escaping rules. This includes specific version checks for AArch64, Intel, CIL, and Dalvik PIC hashing [src/smda/common/SmdaFunction.py:38-64]().
* **Metrics:** If structural metrics like `nesting_depth` are missing from legacy metadata, they are re-derived during the import process [tests/testCommonModels.py:172-175](). The `_reportVersionKey` and `_isBeforeEscapeVersion` functions are used to determine if a report's version is older than a specific escaper version, triggering recalculation [src/smda/common/SmdaFunction.py:72-81]().

Sources: [src/smda/common/SmdaFunction.py:38-64](), [src/smda/common/SmdaFunction.py:72-81](), [tests/testCommonModels.py:172-175]()

---

