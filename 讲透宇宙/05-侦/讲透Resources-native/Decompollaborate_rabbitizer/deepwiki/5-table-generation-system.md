<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 5 Table Generation System · fetched 2026-11-16 -->

# Table Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [cplusplus/include/generated/UniqueId_enum_class.hpp](cplusplus/include/generated/UniqueId_enum_class.hpp)
- [include/generated/InstrDescriptor_Descriptors_array.h](include/generated/InstrDescriptor_Descriptors_array.h)
- [rust/build.rs](rust/build.rs)
- [rust/src/instr_descriptor.rs](rust/src/instr_descriptor.rs)
- [rust/src/opereand_type.rs](rust/src/opereand_type.rs)
- [rust/src/registers_methods.rs](rust/src/registers_methods.rs)
- [rust/src/utils.rs](rust/src/utils.rs)
- [tables/templates/rust/registers_enum.tablers.template](tables/templates/rust/registers_enum.tablers.template)

</details>



The **Table Generation System** is a sophisticated code-generation pipeline designed to maintain consistency across the multiple languages supported by `rabbitizer`. Because the library provides native-feeling APIs for C, C++, Rust, and Python, manual synchronization of instruction metadata (opcodes, operands, register names) would be error-prone. 

Instead, all instruction data is stored in a central set of `.inc` files. The system uses a template-based approach to expand these data tables into source files for each target language.

### System Architecture

The pipeline transforms raw instruction definitions into language-specific artifacts. This ensures that a change to a MIPS instruction's descriptor in the `.inc` files is automatically reflected in the C descriptor arrays, Rust enums, and Python type stubs.

#### Pipeline Flow
The following diagram illustrates how data flows from the static `.inc` tables through the generation scripts into the final codebase.

**Table Generation Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space (Input)"
        INC[".inc Data Tables"]
        TEMPL["Language Templates (.template)"]
    end

    subgraph "Code Entity Space (Pipeline)"
        MAKE["tables/Makefile"]
        CGEN["c_table_gen.sh"]
        RSGEN["rs_table_gen.sh"]
        PYGEN["pyi_table_gen.sh"]
        CPP["C Preprocessor"]
    end

    subgraph "Output Artifacts"
        CHEAD["C Headers/Arrays (.h)"]
        CPPHEAD["C++ Enums (.hpp)"]
        RSSRC["Rust Source (.rs)"]
        PYI["Python Stubs (.pyi)"]
    end

    INC --> CPP
    TEMPL --> CPP
    CPP --> MAKE
    MAKE --> CGEN & RSGEN & PYGEN
    CGEN --> CHEAD
    RSGEN --> RSSRC
    PYGEN --> PYI
    CHEAD --> CPPHEAD
```
**Sources:** [.github/workflows/check_tables.yml:15-20](), [tables/templates/rust/registers_enum.tablers.template:1-5]()

### Generated Components

The system generates several critical components used by the core library and its bindings:

1.  **Instruction Descriptors:** The `RabbitizerInstrDescriptor_Descriptors` array in C, which contains flags for every instruction (e.g., `isJump`, `readsRs`, `accessType`).
2.  **Unique IDs:** Enums that identify every supported instruction across all architectures (CPU, RSP, R3000GTE, etc.).
3.  **Register Metadata:** Names and descriptors for various register sets (GPR, COP0, VFPU, etc.) across different ABIs (O32, N32, N64).
4.  **Language Glue:** Rust `enum` definitions with `num_enum` derive macros and Python `.pyi` files for IDE autocompletion.

#### Entity Mapping
This diagram maps the high-level system components to specific code entities and generated files.

**System to Code Entity Mapping**
```mermaid
graph LR
    subgraph "System Logic"
        GenSys["Table Generation System"]
        TemplEng["Template Engine"]
    end

    subgraph "Code Entities"
        Descriptor["RabbitizerInstrDescriptor_Descriptors[]"]
        UIdEnum["enum class UniqueId"]
        RegNames["RabbitizerRegister_GprO32_Names"]
    end

    subgraph "File Entities"
        H_FILE["include/generated/InstrDescriptor_Descriptors_array.h"]
        HPP_FILE["cplusplus/include/generated/UniqueId_enum_class.hpp"]
        RS_FILE["rust/src/registers_methods.rs"]
    end

    GenSys --> Descriptor & UIdEnum & RegNames
    Descriptor --> H_FILE
    UIdEnum --> HPP_FILE
    RegNames --> RS_FILE
```
**Sources:** [include/generated/InstrDescriptor_Descriptors_array.h:9-43](), [cplusplus/include/generated/UniqueId_enum_class.hpp:9-267](), [rust/src/registers_methods.rs:7-40]()

### Sub-Topic Overview

#### [Template Engine and Build Process](#5.1)
The generation process is orchestrated by a dedicated `Makefile` within the `tables/` directory. It utilizes the C Preprocessor (`cpp`) to resolve macros within `.inc` files before passing the expanded data to shell scripts that populate language-specific templates. The CI pipeline strictly enforces that these tables are kept up-to-date.

For details, see [Template Engine and Build Process](#5.1).

**Sources:** [.github/workflows/check_tables.yml:1-30](), [rust/build.rs:10-17]()

#### [Instruction Tables (.inc files)](#5.2)
The `.inc` files are the "Source of Truth" for the entire project. They define the bit patterns, operand requirements, and functional attributes of instructions for every supported MIPS variant, including specialized ones like the PS2's R5900 and the PSP's R4000ALLEGREX.

For details, see [Instruction Tables (.inc files)](#5.2).

**Sources:** [include/generated/InstrDescriptor_Descriptors_array.h:10-63](), [cplusplus/include/generated/UniqueId_enum_class.hpp:268-398]()

---

