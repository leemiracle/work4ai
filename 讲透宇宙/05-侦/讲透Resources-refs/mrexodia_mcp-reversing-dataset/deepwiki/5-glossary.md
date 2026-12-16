<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/mcp-reversing-dataset · page 5 Glossary · fetched 2026-11-16 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [VEHMeme/report.md](VEHMeme/report.md)
- [crackme03/report.md](crackme03/report.md)
- [mcp-job-security/report.md](mcp-job-security/report.md)

</details>



## Purpose and Scope

This page provides technical definitions for core concepts, tools, binary structures, file formats, and analysis artifacts used throughout the `mcp-reversing-dataset` repository. It serves as a reference manual for terms encountered in the IDA Pro Model Context Protocol (MCP) experiments, crackme analyses, and automation scripts. Every term is grounded in codebase references and implementation details.

Sources: `README.md:1-3`, `mcp-job-security/report.md:1-15`

---

## Terminology Reference

### MCP and Tooling

*   **MCP (Model Context Protocol)**: An open standard protocol that enables AI models (such as Claude 3.7 Sonnet via Roo extensions) to securely interact with local developer tools and environments, specifically used here to interface with reverse engineering workbenches.
*   **`ida-pro-mcp`**: The specific IDA Pro MCP server integration utilized across all experiments in this repository to expose workspace metadata, function lists, decompilation, and variable modification routines to the AI assistant.
*   **`convert_number`**: An IDA Pro MCP tool action used during analysis to convert raw numeric literals in the decompiled or disassembled listing into alternative bases (e.g., hexadecimal, decimal, character representations) to reveal hidden constants or flags.

Sources: `README.md:3`, `mcp-job-security/report.md:52-68`

---

### IDA Database and Project Artifacts

*   **IDA Database Extensions (`.i64`, `.id0`, `.til`, etc.)**: Binary database files generated and maintained by IDA Pro during analysis sessions. Specifically, `.i64` stores 64-bit database structures, `.id0`/`.id1`/`.id2` store B-tree database node pages, and `.til` stores type library information. These are strictly excluded from version control via `.gitignore`.
*   **`report.md`**: A standardized markdown artifact generated per challenge folder documenting binary metadata, entry points, key function breakdowns (`main`, validation routines), analysis improvements (variable renames, type definitions), and final conclusions/flags.
*   **`task-history.md`**: A chronological record or trace of MCP tool interactions, user prompts, and automated refactoring steps executed during a reverse engineering session.

Sources: `.gitignore:1-12`, `mcp-job-security/report.md:1-74`, `VEHMeme/report.md:1-116`, `crackme03/report.md:1-68`

---

### Binary Analysis and Execution Concepts

*   **Crackme**: A specialized binary program created as a reverse engineering challenge, designed to test an analyst's ability to bypass checks, solve mathematical derivations, or uncover hidden passwords/flags.
*   **CTF Flag**: A specific plaintext string (typically formatted within `CTF{...}`) embedded or dynamically validated by a challenge binary, serving as proof of successful analysis and decryption.
*   **Decompilation**: The process of translating machine code instructions (assembly) back into a high-level pseudo-C representation using IDA Pro's decompiler engine.
*   **Red Herring**: Obfuscation artifacts (such as fake RSA private keys, misleading registry paths, or decoy configuration buffers) placed within a binary to distract analysts from the real validation logic.
*   **PLT (Procedure Linkage Table)**: A section used in ELF binaries to direct function calls to dynamically linked libraries without knowing their runtime addresses prior to execution.

Sources: `mcp-job-security/report.md:5-50`, `VEHMeme/report.md:5-44`, `crackme03/report.md:5-35`

---

### Advanced Windows Reversing Concepts (VEHMeme)

*   **VEH (Vectored Exception Handling)**: An extension to structured exception handling in Windows where an application registers a chain of exception handlers (`AddVectoredExceptionHandler`), utilized in `VEHMeme.exe` to build an exception-based virtual machine for control flow obfuscation.
*   **TLS Callback (Thread Local Storage Callback)**: Functions executed before the main entry point of a PE binary (e.g., `TlsCallback_0`), used in `VEHMeme.exe` to initialize Vectored Exception Handlers and allocate verification state buffers prior to normal execution.
*   **Verification Buffer**: A dynamically allocated memory region (initialized via `VirtualAlloc` or TLS callbacks) that tracks the state of character-by-character checks during flag validation.
*   **`STATUS_*` Exception Codes**: NTSTATUS codes intercepted by a VEH handler to execute custom opcode semantics instead of crashing. Key codes include:
    *   `STATUS_ILLEGAL_INSTRUCTION` (`0xC000001D`)
    *   `STATUS_BREAKPOINT` (`0x80000003`)
    *   `STATUS_SINGLE_STEP` (`0x80000004`)
    *   `STATUS_ACCESS_VIOLATION` (`0x80000005`)
    *   `STATUS_PRIVILEGED_INSTRUCTION` (`0x80000096`)
    *   `STATUS_INTEGER_DIVIDE_BY_ZERO` (`0x80000094`)
*   **`PAGE_EXECUTE_READWRITE`**: A memory protection constant applied to allocated buffers (such as those loaded from PE resources in `VEHMeme.exe`) allowing code to be copied and dynamically executed.

Sources: `VEHMeme/report.md:9-55`

---

## Conceptual Architecture Mapping

The following diagrams bridge natural language reversing concepts to their concrete code entities and file implementations across the dataset repositories.

### Diagram: Natural Language Concepts to Code Entities

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        A["TLS Callback Init"]
        B["VEH Exception Handler"]
        C["Verification Buffer"]
        D["Flag Validator"]
        E["Red Herring Config"]
    end

    subgraph CodeSpace["Code Entity Space"]
        F["TlsCallback_0"]
        G["Handler"]
        H["qword_140005678"]
        I["Validate_Flag"]
        J["Decrypt_Config_Buffer"]
    end

    A -->|"Implemented By"| F
    B -->|"Implemented By"| G
    C -->|"Tracked In"| H
    D -->|"Defined In"| I
    E -->|"Stored In"| J

    style NaturalLanguage fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeSpace fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: `mcp-job-security/report.md:37-50`, `VEHMeme/report.md:9-25`, `VEHMeme/report.md:77`

### Diagram: MCP Tooling and Artifact Flow

```mermaid
graph TD
    subgraph MCPTools["MCP Toolset"]
        T1["get_metadata"]
        T2["decompile_function"]
        T3["rename_local_variable"]
        T4["convert_number"]
    end

    subgraph Artifacts["Repository Artifacts"]
        R1["report.md"]
        R2["task-history.md"]
        DB["IDA Database (.i64/.til)"]
    end

    T1 -->|"Inspects"| DB
    T2 -->|"Analyzes"| DB
    T3 -->|"Refactors"| DB
    T4 -->|"Formats"| DB
    DB -->|"Summarized In"| R1
    DB -->|"Logged In"| R2

    style MCPTools fill:#f9f9f9,stroke:#333,stroke-width:2px
    style Artifacts fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: `.gitignore:1-12`, `README.md:1-3`, `mcp-job-security/report.md:1-74`