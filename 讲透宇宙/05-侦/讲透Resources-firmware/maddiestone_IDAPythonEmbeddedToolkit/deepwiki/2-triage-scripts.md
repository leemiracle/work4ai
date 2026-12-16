<!-- source: DeepWiki mcp.deepwiki.com · repo maddiestone/IDAPythonEmbeddedToolkit · page 2 Triage Scripts · fetched 2026-11-16 -->

# Triage Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



## Purpose and Scope

When raw embedded firmware binaries are initially loaded into IDA Pro, the database consists entirely of unstructured, unexplored bytes without defined code boundaries, data types, or string references. The triage scripts in the IDAPython Embedded Toolkit automate the essential first phase of reverse engineering by systematically parsing these raw regions [README.md:18-20]. 

This parent page provides a high-level overview of the bootstrap scripts used to transform a raw database into structured code, typed data, and strings. 

```mermaid
graph TD
    A["RawFirmwareBinary"] --> B["TriagePhaseBootstrap"]
    B --> C["define_code_functions.py"]
    B --> D["define_data_as_types.py"]
    B --> E["make_strings.py"]
    C --> F["InstructionAndFunctionStructures"]
    D --> G["ForcedByteWordDwordDefinitions"]
    E --> H["DeclaredASCIIStrings"]
```
Sources: `README.md:18-24`

---

## Triage Workflow Integration

The triage scripts operate sequentially or selectively on address ranges specified via interactive prompts, querying processor information to apply architecture-agnostic logic [README.md:18-35].

```mermaid
graph TD
    U["UserPromptAskAddr"] -->|StartAndEndAddresses| S["AddressRangeBounds"]
    P["idaapi.get_inf_structure.procName"] -->|ProcessorDetection| R["RegularExpressionProfiles"]
    S --> X["ExecutionLoop"]
    R --> X
    X --> I["IDABaseAPIDefinitions"]
```
Sources: `README.md:64-67`, `identify_operand_locations.py:33-47`

---

## 2.1 define_code_functions.py

The `define_code_functions.py` script converts unexplored bytes into valid instructions and automatically identifies and creates function boundaries [README.md:22]. It utilizes architecture-specific regular expression profiles (`smart_prolog` and `smart_epilog`) to determine where functions begin and end across various processor architectures like 8051, PIC18, M32R, TMS320C28x, and AVR [README.md:80-107].

For details, see [define_code_functions.py](#2.1).

Sources: `README.md:22`, `README.md:80-107`

---

## 2.2 define_data_as_types.py

The `define_data_as_types.py` script enforces data typing over specified address ranges in the IDA database [README.md:23]. Firmware binaries often mix code and data regions, and automatic analysis frequently misinterprets raw lookup tables or constants as code. This script allows analysts to force specific data definitions (bytes, words, dwords) over designated blocks.

For details, see [define_data_as_types.py](#2.2).

Sources: `README.md:23`

---

## 2.3 make_strings.py

The `make_strings.py` script scans targeted memory ranges to detect and declare ASCII strings [README.md:24]. Because embedded firmware relies heavily on configuration strings, logs, and command lists that may use non-standard terminators, this script handles detection for strings terminated by `0xD`, `0xA`, or `0x00`.

For details, see [make_strings.py](#2.3).

Sources: `README.md:24`

---

