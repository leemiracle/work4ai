<!-- source: DeepWiki mcp.deepwiki.com · repo maddiestone/IDAPythonEmbeddedToolkit · page 6 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Android/README.md](Android/README.md)
- [Android/jni_translate.py](Android/jni_translate.py)
- [README.md](README.md)
- [define_code_functions.py](define_code_functions.py)
- [identify_operand_locations.py](identify_operand_locations.py)

</details>



## Purpose and Scope
This page defines key terms, IDA Pro API concepts, IDAPython constructs, and embedded reverse engineering terminology used throughout the IDAPython Embedded Toolkit. Each entry references the underlying codebase implementation pointers to assist developers and reverse engineers in mapping conceptual workflows to concrete code entities.

---

## Core Toolkit Terminology & Definitions

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Processor Name (`procName`)** | The string identifier returned by IDA Pro to specify the target architecture of the loaded binary (e.g., `'8051'`, `'AVR'`, `'m32r'`). Used to branch and select appropriate regular expression rule sets. | [README.md:66-66](), [define_code_functions.py:35-35]() |
| **Smart Prologue/Epilogue (`smart_prolog` / `smart_epilog`)** | Architecture-specific regular expression patterns designed to match function entry (prologue) or exit (epilogue) instructions to aid automatic function boundary delineation. | [README.md:90-91](), [define_code_functions.py:40-41]() |
| **Unexplored Bytes (`FindUnexplored`)** | Raw binary data within an IDA database that has not yet been typed as code or data. The triage scripts search for these ranges to convert them into executable instructions. | [define_code_functions.py:84-84]() |
| **JNIEnv Pointer** | In Android native binaries, a pointer to a table of function pointers (`JNIEnv*`) passed as the first argument to JNI functions. The toolkit tracks its register offsets to identify invoked Java Native Interface methods. | [Android/README.md:7-9](), [Android/jni_translate.py:25-26]() |
| **Operand Location Scanning (`regex_operand`)** | A linear sweep mechanism across instruction heads in an address range to locate references to specific target operands (such as stack offsets or register combinations). | [identify_operand_locations.py:31-47]() |

---

## Architectural Mapping: Natural Language to Code Entities

The following diagrams bridge high-level reverse engineering concepts (Natural Language Space) to the actual functions, variables, and modules implemented in the toolkit (Code Entity Space).

### Diagram 1: Processor Detection and Rule Selection

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Firmware Architecture Identification"]
        B["Function Boundary Heuristics"]
    end

    subgraph "Code Entity Space"
        C["idaapi.get_inf_structure().procName"] -->|Selects| D["processor_name"]
        D -->|Evaluates| E["define_code_functions.py"]
        E -->|Matches| F["smart_prolog / smart_epilog"]
    end

    A --> C
    B --> F
```
Sources: [README.md:66-66](), [define_code_functions.py:35-41]()

---

### Diagram 2: JNIEnv Method Resolution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
        G["JNI Pointer Loading"]
        H["Offset Calculation"]
        I["Comment Injection"]
    end

    subgraph "Code Entity Space"
        J["Android/jni_translate.py"] -->|Matches| K["REGEX_LDR_JNIE"]
        K -->|Tracks State| L["regs_offsets / regs_loads"]
        L -->|Identifies Method| M["match_ldr_mtd1_and_4"]
    end

    G --> K
    H --> L
    I --> M
```
Sources: [Android/jni_translate.py:25-46](), [Android/jni_translate.py:177-206]()