<!-- source: DeepWiki mcp.deepwiki.com · repo leveldown-security/SVD-Loader-Ghidra · page 3 cmsis_svd Library Port · fetched 2026-11-16 -->

# cmsis_svd Library Port

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmsis_svd/__init__.py](cmsis_svd/__init__.py)
- [cmsis_svd/parser.py](cmsis_svd/parser.py)

</details>



## Purpose and Scope

The `cmsis_svd` library port is a bundled Python package (`cmsis_svd/`) responsible for parsing ARM CMSIS-SVD (System View Description) XML files into a structured object hierarchy. Originally created by Paul Osborne [cmsis_svd/__init__.py:2-15] and distributed under the Apache-2.0 license, this library bridges raw hardware description files and the Ghidra loader scripts by transforming XML device layouts into traversable Python models.

As a parent page, this section provides a high-level summary of the parsing subsystem architecture. Detailed technical mechanics for XML parsing and object modeling are documented in the respective child pages:
- For XML parsing logic, element traversal, and data coercion, see [XML Parser (parser.py)](#3.1).
- For the Python class hierarchy, inheritance mechanisms, and serialization, see [Object Model (model.py)](#3.2).

---

## Architecture Overview

The parsing subsystem is split into two primary modules: `parser.py`, which handles XML ingestion and element extraction, and `model.py`, which defines the object-oriented structure of devices, peripherals, registers, and fields.

```mermaid
graph TD
    A["SVD XML File"] -->| "ET.parse(path)" | B["cmsis_svd/parser.py:SVDParser"]
    B -->| "Extracts Tags" | C["cmsis_svd/parser.py:_get_text & _get_int"]
    C -->| "Instantiates Classes" | D["cmsis_svd/model.py:SVDDevice"]
    D -->| "Contains" | E["cmsis_svd/model.py:SVDPeripheral"]
    E -->| "Contains" | F["cmsis_svd/model.py:SVDRegister"]
    F -->| "Contains" | G["cmsis_svd/model.py:SVDField"]
```
*Sources: [cmsis_svd/parser.py:16-166](), [cmsis_svd/__init__.py:1-17]()*

---

## 3.1 XML Parser (`parser.py`)

The `SVDParser` class [cmsis_svd/parser.py:67-73] serves as the primary entry point for reading SVD XML files using Python's standard `ElementTree` library [cmsis_svd/parser.py:16]. It processes hierarchical XML elements, converting raw string attributes into typed Python primitives via robust helper functions such as `_get_text()` [cmsis_svd/parser.py:30-36] and `_get_int()` [cmsis_svd/parser.py:38-65]. 

The parser also handles repeating register arrays and clusters using the `dim` attribute, and normalizes various address and bit-range formats across different vendor SVD implementations.

For deep technical details on element parsing methods, error handling, and dimension expansion, see [XML Parser (parser.py)](#3.1).

*Sources: [cmsis_svd/parser.py:30-166]()*

---

## 3.2 Object Model (`model.py`)

The object model defines a comprehensive hierarchy of Python classes representing microcontroller hardware components. At the root is `SVDDevice`, which contains collections of `SVDPeripheral` instances, which in turn contain `SVDRegister` or `SVDRegisterCluster` objects, down to individual `SVDField` and `SVDEnumeratedValue` elements.

Key features supported by the model layer include `derivedFrom` inheritance for reusing peripheral and register definitions, array expansions, and JSON serialization capabilities for exporting parsed structures.

For details on class definitions, attributes, and serialization logic, see [Object Model (model.py)](#3.2).

*Sources: [cmsis_svd/parser.py:18-26]()*, `[cmsis_svd/model.py]()`

---

## Subsystem Entity Mapping

The following diagram associates natural language architectural concepts with their concrete code entities within the `cmsis_svd` package:

```mermaid
graph LR
    subgraph "Parser Subsystem"
        P1["SVDParser"]
        P2["_get_int"]
        P3["_get_text"]
    end
    subgraph "Model Subsystem"
        M1["SVDDevice"]
        M2["SVDPeripheral"]
        M3["SVDRegister"]
        M4["SVDField"]
    end
    P1 -->| "Instantiates" | M1
    P2 -->| "Converts Values" | M4
    P3 -->| "Extracts Strings" | M2
    M1 -->| "Has Peripherals" | M2
    M2 -->| "Has Registers" | M3
    M3 -->| "Has Fields" | M4
```
*Sources: [cmsis_svd/parser.py:30-73](), [cmsis_svd/parser.py:111-166]()*

---

