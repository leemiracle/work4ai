<!-- source: DeepWiki mcp.deepwiki.com · repo marcosd4h/DeepExtractIDA · page 4 Output Generation · fetched 2026-11-16 -->

# Output Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deep_extract/cpp_generator.py](deep_extract/cpp_generator.py)

</details>



The output generation subsystem is responsible for translating the internal SQLite database state and raw binary data into structured, AI-ready artifacts. This includes C++ source files, assembly dumps, function indices, module profiles, and summary documentation. 

For full technical implementation details, refer to the respective child pages:
- C++ generation details: [C++ Generator and Documentation](#4.1)
- Assembly dump generation: [Assembly Generator](#4.2)
- Index and profile schemas: [Function Index and Module Profile](#4.3)

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
    A["C++ Source Files"] --> B["Module Profile"]
    C["Assembly Dumps"] --> D["Function Index"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
    E["CppGenerator"] -->|calls| F["CppGenerator._long_path"]
    E -->|calls| G["CppGenerator._cap_filename_length"]
    E -->|tags| H["CppGenerator._LIBRARY_PATTERNS"]
    I["asm_generator.py"] -->|emits| J["Per-function ASM headers"]
    end

    A -.-> E
    C -.-> I

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [deep_extract/cpp_generator.py:21-95]()

## 4.1 C++ Generator and Documentation

The C++ generation phase converts extracted, decompiled functions into organized C++ source files using `CppGenerator` [deep_extract/cpp_generator.py:21-28]`. It groups functions by class methods or standalone files, applies library tagging (`WIL`, `STL`, `WRL`, `CRT`, `ETW/TraceLogging`) via regex patterns [deep_extract/cpp_generator.py:46-69]`, and manages path lengths via Windows long-path prefixes (`\\?\`) [deep_extract/cpp_generator.py:82-95]`.

For detailed information on grouping logic, library tagging heuristics, long-path handling, and markdown/json summary generation, see [C++ Generator and Documentation](#4.1).

Sources: [deep_extract/cpp_generator.py:21-135]()

## 4.2 Assembly Generator

The assembly generator subsystem (`asm_generator.py`) processes raw disassembly instructions extracted from IDA Pro and serializes them into readable assembly dumps. It applies per-function header metadata, address prefixing, and instruction operand formatting to make the binary context accessible alongside the decompiled C++ output.

For formatting rules, address prefix schemes, and per-function headers, see [Assembly Generator](#4.2).

Sources: [deep_extract/cpp_generator.py:1-135]()

## 4.3 Function Index and Module Profile

DeepExtractIDA emits high-level metadata indices (`function_index.json`) and aggregated module profiles (`module_profile.json`). These artifacts provide downstream AI agents and analysis scripts with structural overviews of the binary, including identity, scale metrics, library dependencies, API usage counts, cyclomatic complexity scores, and security posture evaluations.

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Artifact Schema Space"]
    K["Module Profile JSON"] --> L["Security Posture"]
    K --> M["Library Breakdown"]
    N["Function Index JSON"] --> O["Function Metadata"]
    end

    subgraph CodeEntitySpace["Extraction & Serialization"]
    P["CppGenerator.generate_cpp_files"] -->|writes| Q["file_info.md"]
    P -->|writes| R["function_index.json"]
    end

    K -.-> P
    N -.-> P

    classDef default fill:none,stroke:#333,stroke-width:2px;
```
Sources: [deep_extract/cpp_generator.py:137-158]()

For the complete schema specifications of `function_index.json` and `module_profile.json`, see [Function Index and Module Profile](#4.3).

Sources: [deep_extract/cpp_generator.py:137-158]()

---

