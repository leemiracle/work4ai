<!-- source: DeepWiki mcp.deepwiki.com · repo zrax/pycdc · page 4 Multi-Version Python Support · fetched 2026-11-16 -->

# Multi-Version Python Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [bytecode_ops.inl](bytecode_ops.inl)
- [bytes/bytecode_map.h](bytes/bytecode_map.h)
- [bytes/python_1_0.cpp](bytes/python_1_0.cpp)
- [bytes/python_1_1.cpp](bytes/python_1_1.cpp)
- [bytes/python_2_0.cpp](bytes/python_2_0.cpp)
- [bytes/python_3_11.cpp](bytes/python_3_11.cpp)
- [bytes/python_3_12.cpp](bytes/python_3_12.cpp)
- [bytes/python_3_13.cpp](bytes/python_3_13.cpp)
- [pyc_code.cpp](pyc_code.cpp)
- [pyc_code.h](pyc_code.h)
- [pyc_module.cpp](pyc_module.cpp)
- [pyc_module.h](pyc_module.h)
- [pyc_object.h](pyc_object.h)
- [pyc_sequence.cpp](pyc_sequence.cpp)
- [pyc_sequence.h](pyc_sequence.h)

</details>



This document explains how pycdc supports decompiling Python bytecode from multiple Python versions (1.0 through 3.13). It covers the version detection mechanism, bytecode mapping system, and operational differences between Python versions that the decompiler accounts for.

## Version Detection System

Python bytecode files (`.pyc`) contain a magic number in their header that identifies the Python version that created the file. The pycdc system uses these magic numbers to determine the appropriate bytecode handling approach.

### Magic Number Mapping

The magic numbers for all supported Python versions are defined as constants in the `PycMagic` enum:

```mermaid
flowchart TD
    subgraph "PycModule::loadFromFile"
        PYC["PYC File"] --> HEADER["Read 32-bit Magic"]
        HEADER --> SET_VER["setVersion(magic)"]
        SET_VER --> SWITCH["Switch(magic)"]
        SWITCH --> V1["MAGIC_1_0...MAGIC_1_5"]
        SWITCH --> V2["MAGIC_1_6...MAGIC_2_7"]
        SWITCH --> V3["MAGIC_3_0...MAGIC_3_13"]
        V1 --> DONE["Set m_maj, m_min"]
        V2 --> UNICODE["Check magic+1 (Unicode Mode)"]
        V3 --> DONE
        UNICODE --> DONE
    end
```

The magic numbers are defined in `pyc_module.h` [pyc_module.h:7-41](). When loading a `.pyc` file via `PycModule::loadFromFile` [pyc_module.cpp:206-213](), the system reads this 32-bit value and dispatches it to `PycModule::setVersion` [pyc_module.cpp:5-190]().

### Header Structure Evolution
The header format has changed significantly over time, which `PycModule` handles during the loading process:
*   **Python < 3.3**: Magic (4 bytes) + Timestamp (4 bytes).
*   **Python 3.3 - 3.6**: Added a 4-byte Size field [pyc_module.cpp:230-231]().
*   **Python 3.7+**: Added PEP 552 support with a 4-byte Flags field. If the lowest bit is set, it uses a 64-bit hash instead of a timestamp/size [pyc_module.cpp:220-232]().

For details, see [Version Detection and Module Loading](#4.1).

Sources: [pyc_module.h:7-41](), [pyc_module.cpp:5-190](), [pyc_module.cpp:206-235]()

## Bytecode Mapping System

Each Python version has its own set of bytecode operations (opcodes) with different numeric values. The system maps these version-specific opcodes to a common internal representation.

### Opcode Mapping Process

The central dispatch mechanism is `ByteToOpcode` in `bytecode.cpp`, which routes to version-specific maps defined in the `bytes/` directory.

```mermaid
flowchart LR
    BC["Bytecode Value (uint8)"] --> BTO["ByteToOpcode(maj, min, val)"]
    BTO --> DISPATCH{"Switch(maj, min)"}
    DISPATCH --> M10["python_1_0_map"]
    DISPATCH --> M313["python_3_13_map"]
    M10 --> INT["Internal Pyc::Opcode Enum"]
    M313 --> INT
```

These maps are generated using macros defined in `bytecode_map.h` [bytes/bytecode_map.h:3-14](). For example, `bytes/python_3_13.cpp` maps opcode `36` to the internal `Pyc::RETURN_VALUE` [bytes/python_3_13.cpp:39]().

For details, see [Version-Specific Opcode Maps](#4.2).

Sources: [bytecode.cpp:71-116](), [bytes/bytecode_map.h:1-15](), [bytes/python_3_13.cpp:1-142]()

## Code Object Evolution

The `PycCode::load` function is the primary site for handling structural changes in Python's `code` object (the internal representation of a compiled function or module).

### Marshal Structure Comparison
The following table illustrates how the `PycCode` object is deserialized based on the version [pyc_code.cpp:5-27]():

| Field | Python 1.0 | Python 2.3 | Python 3.8 | Python 3.11 |
| :--- | :--- | :--- | :--- | :--- |
| `argcount` | N/A | `get32()` | `get32()` | `get32()` |
| `posonlyargc` | N/A | N/A | `get32()` | `get32()` |
| `nlocals` | N/A | `get32()` | `get32()` | N/A (merged) |
| `exceptiontable`| N/A | N/A | N/A | `LoadObject()` |

### Major Structural Shifts
*   **Python 3.6 (Wordcode)**: Instructions shifted from variable-length (1 or 3 bytes) to fixed 2-byte "words" [bytecode.cpp:279-281]().
*   **Python 3.11 (Exception Tables)**: Introduced a dedicated `exceptiontable` [pyc_code.cpp:116-119]() and a variable-length integer parsing utility `_parse_varint` [pyc_code.cpp:132-146]() to decode it.
*   **Python 3.12 (Adaptive Instructions)**: Increased use of `CACHE` opcodes [bytecode_ops.inl:105]() which must be skipped during disassembly.

Sources: [pyc_code.cpp:29-120](), [pyc_code.cpp:132-171](), [pyc_code.h:23-50]()

## Supported Python Versions

The current implementation supports Python versions from 1.0 through 3.13.

| Major Version | Supported Range | Logic Pointer |
| :--- | :--- | :--- |
| **1.x** | 1.0 - 1.6 | [pyc_module.cpp:195-196]() |
| **2.x** | 2.0 - 2.7 | [pyc_module.cpp:197-198]() |
| **3.x** | 3.0 - 3.13 | [pyc_module.cpp:199-200]() |

The `PycModule::isSupportedVersion` function provides a runtime check for these ranges [pyc_module.cpp:192-204]().

Sources: [pyc_module.cpp:192-204](), [CMakeLists.txt:37-64]()

## Opcodes and Their History

The system maintains a comprehensive list of all Python bytecode operations across all versions in `bytecode_ops.inl`. This file uses an X-Macro pattern where `OPCODE(NAME)` is defined by the includer to generate enums, strings, or logic.

```cpp
/* Example from bytecode_ops.inl */
OPCODE(STOP_CODE)                       // Python 1.0 - 3.2
OPCODE(POP_TOP)                         // Python 1.0 ->
OPCODE(BINARY_POWER)                    // Python 1.4 - 3.10
OPCODE(CACHE)                           // Python 3.11 ->
```

Sources: [bytecode_ops.inl:1-125]()

## Adding Support for New Python Versions

To add support for a new Python version (e.g., Python 3.14), the following steps are required:

1.  **Define Magic**: Add the new `MAGIC_X_Y` constant to `PycMagic` [pyc_module.h:7-41]().
2.  **Update Detection**: Add a case to `PycModule::setVersion` [pyc_module.cpp:5-190]().
3.  **Create Map**: Add `bytes/python_X_Y.cpp` and populate it with `MAP_OP` macros [bytes/python_3_13.cpp:1-142]().
4.  **Register Map**: Add the new file to `pycxx` library in `CMakeLists.txt` [CMakeLists.txt:37-64]() and add a dispatch case in `ByteToOpcode` [bytecode.cpp:71-116]().
5.  **Adjust Loading**: If the `code` object structure changed, update `PycCode::load` [pyc_code.cpp:29-120]().

Sources: [pyc_module.h:7-41](), [pyc_module.cpp:5-190](), [bytecode.cpp:71-116](), [CMakeLists.txt:37-64]()

---

