<!-- source: DeepWiki mcp.deepwiki.com · repo GrammaTech/ddisasm · page 7 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.flake8](.flake8)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [src/gtirb-decoder/format/ElfLoader.cpp](src/gtirb-decoder/format/ElfLoader.cpp)
- [src/gtirb-decoder/format/ElfLoader.h](src/gtirb-decoder/format/ElfLoader.h)
- [src/gtirb-decoder/target/ElfArm32Loader.h](src/gtirb-decoder/target/ElfArm32Loader.h)
- [src/gtirb-decoder/target/ElfArm64Loader.h](src/gtirb-decoder/target/ElfArm64Loader.h)
- [src/gtirb-decoder/target/ElfX64Loader.h](src/gtirb-decoder/target/ElfX64Loader.h)
- [src/tests/inputs/ar/basic.a](src/tests/inputs/ar/basic.a)
- [src/tests/inputs/ar/bsd.a](src/tests/inputs/ar/bsd.a)
- [src/tests/inputs/ar/empty.a](src/tests/inputs/ar/empty.a)
- [src/tests/inputs/ar/gnu.a](src/tests/inputs/ar/gnu.a)

</details>



This document covers specialized topics in ddisasm that extend beyond basic disassembly operations. These include the sophisticated exception handling analysis system and development environment configuration. For information about the core analysis engine, see [Analysis Engine](#3). For basic usage and getting started, see [Getting Started](#2).

## Exception Handling Analysis

ddisasm provides comprehensive support for exception handling analysis in ELF binaries through DWARF exception handling information and ARM-specific exception tables. This system enables accurate control flow analysis in the presence of exception handling constructs.

### DWARF Exception Handling Support

The exception handling analysis system processes standard DWARF exception handling sections to understand exception-related control flow patterns. The `ElfExceptionDecoder` class serves as the main interface for parsing and loading exception handling information.

```mermaid
flowchart TD
    ELF["ELF Binary"] --> SECTIONS["Exception Sections"]
    
    subgraph SECTIONS["Exception Sections"]
        EHFRAME[".eh_frame<br/>Call Frame Info"]
        EHFRAMEHDR[".eh_frame_hdr<br/>Frame Header"]
        GCCEXCEPT[".gcc_except_table<br/>Language Data"]
        ARMEXIDX[".ARM.exidx<br/>ARM Unwind"]
    end
    
    subgraph DECODER["ElfExceptionDecoder"]
        PARSER["EHFrameParser_t<br/>from libehp"]
        CIEP["CIE Processing"]
        FDEP["FDE Processing"] 
        LSDAP["LSDA Processing"]
    end
    
    subgraph RELATIONS["Souffle Relations"]
        CIER["cie_entry<br/>cie_encoding<br/>cie_personality"]
        FDER["fde_entry<br/>fde_pointer_locations<br/>fde_instruction"]
        LSDAR["lsda<br/>lsda_pointer_locations<br/>lsda_callsite<br/>lsda_type_entry"]
        ARMER["arm_exidx_entry"]
    end
    
    SECTIONS --> DECODER
    DECODER --> PARSER
    PARSER --> CIEP
    PARSER --> FDEP
    PARSER --> LSDAP
    
    CIEP --> CIER
    FDEP --> FDER
    LSDAP --> LSDAR
    ARMEXIDX --> ARMER
```

**Exception Section Processing**

The system identifies and processes multiple exception handling sections:

- **`.eh_frame`**: Contains Call Frame Information (CIE) entries and Frame Description Entries (FDE)
- **`.eh_frame_hdr`**: Provides indexing information for efficient eh_frame access
- **`.gcc_except_table`**: Contains Language Specific Data Areas (LSDA) with exception handling metadata
- **`.ARM.exidx`**: ARM-specific exception index tables for unwind information

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:140-197]()

### Call Frame Information Processing

The `ElfExceptionDecoder` processes Call Frame Information entries to understand stack unwinding and exception propagation patterns.

```mermaid
flowchart LR
    subgraph CIE["CIE Processing"]
        CIEENTRY["getCIEEntry()"]
        CIEENC["getCIEEncoding()"]
        CIEPERS["getCIEPersonality()"]
    end
    
    subgraph FDE["FDE Processing"]  
        FDEENTRY["getFDE()"]
        FDEPTR["getFDEPointerLocations()"]
        FDEINSN["getEHProgramInstruction()"]
    end
    
    subgraph LSDA["LSDA Processing"]
        LSDAENTRY["getLSDA()"]
        LSDAPTR["getLSDAPointerLocations()"]
        CALLSITE["getLSDACallSite()"]
        TYPEENTRY["getLSDATypetableEntry()"]
    end
    
    CIEENTRY --> FDEENTRY
    CIEENC --> FDEPTR
    CIEPERS --> FDEINSN
    
    FDEENTRY --> LSDAENTRY
    FDEPTR --> LSDAPTR
    FDEINSN --> CALLSITE
    CALLSITE --> TYPEENTRY
```

**CIE Entry Processing**

CIE entries contain fundamental exception handling parameters including code alignment factor (CAF) and data alignment factor (DAF). The `getCIEEntry` method extracts these values along with position and length information.

**FDE Entry Processing**  

Frame Description Entries describe how to unwind stack frames for specific address ranges. The `getFDE` method captures the relationship between FDEs and their associated CIEs, along with start/end addresses and LSDA references.

**LSDA Processing**

Language Specific Data Areas contain exception handling tables including call sites and type information. The `getLSDACallSite` method processes individual call site entries that define exception handling behavior for specific instruction ranges.

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:270-369](), [src/gtirb-decoder/format/ElfLoader.h:41-69]()

### ARM Exception Table Support

For ARM32 binaries, ddisasm processes ARM Exception Handling ABI (EHABI) tables found in `.ARM.exidx` sections. These tables provide compact exception handling information specific to ARM architectures.

| Field | Purpose | Processing |
|-------|---------|------------|
| `FnPrel` | Function address (PC-relative) | Decoded using `decodePrel31()` |
| `Data` | Unwind data or table reference | Checked for CANTUNWIND marker |
| `CantUnwind` | Flag indicating no unwinding needed | Extracted as boolean value |

The `ArmUnwindLoader` function processes these entries to identify function boundaries and exception handling capabilities. Each entry is validated and converted into `arm_exidx_entry` relations for Souffle analysis.

```mermaid
flowchart TD
    EXIDX[".ARM.exidx Section"] --> VALIDATE["Validate Entry"]
    VALIDATE --> DECODE["decodePrel31()"]
    DECODE --> EXTRACT["Extract Function Start"]
    EXTRACT --> CHECK["Check CANTUNWIND"]
    CHECK --> RELATION["arm_exidx_entry Relation"]
    
    VALIDATE -->|"Invalid Entry"| PURGE["Purge Relations"]
```

Sources: [src/gtirb-decoder/format/ElfLoader.cpp:452-502](), [src/gtirb-decoder/target/ElfArm32Loader.h:44]()

## Development Environment

ddisasm maintains strict code quality standards through automated tooling and pre-commit hooks. The development environment is configured to enforce consistent formatting, style guidelines, and quality checks across the codebase.

### Pre-commit Hook Configuration

The development workflow uses pre-commit hooks to ensure code quality and consistency before commits are accepted.

```mermaid
flowchart LR
    COMMIT["git commit"] --> HOOKS["Pre-commit Hooks"]
    
    subgraph HOOKS["Pre-commit Hooks"]
        BLACK["black<br/>Python formatter"]
        CLANG["clang-format<br/>C++ formatter"] 
        CMAKE["cmake-format<br/>CMake formatter"]
        FLAKE8["flake8<br/>Python linter"]
        BASIC["Basic checks<br/>EOF, whitespace, conflicts"]
    end
    
    HOOKS --> PASS["All checks pass"]
    HOOKS --> FAIL["Check failures"]
    
    PASS --> ACCEPT["Commit accepted"]
    FAIL --> REJECT["Commit rejected"]
```

**Code Formatting Standards**

| Tool | Language | Configuration | Purpose |
|------|----------|---------------|---------|
| `black` | Python | `--line-length 79` | Automatic Python code formatting |
| `clang-format` | C/C++ | `-i` (in-place) | C++ code formatting and style |
| `cmake-format` | CMake | Default settings | CMake file formatting |
| `flake8` | Python | Custom config | Python code linting and style |

**Quality Enforcement Rules**

The pre-commit configuration enforces several quality standards:

- **End-of-file fixing**: Ensures all files end with proper newlines
- **Trailing whitespace removal**: Eliminates unnecessary whitespace  
- **Merge conflict detection**: Prevents commits with unresolved conflicts
- **Python style compliance**: Enforces PEP 8 standards with black/flake8 compatibility

Sources: [.pre-commit-config.yaml:1-31](), [.flake8:1-9]()

### Repository Organization and Ignored Files

The repository structure is organized to separate build artifacts, generated files, and external dependencies from source code.

```mermaid
flowchart TD
    REPO["Repository Root"] --> SOURCE["Source Files"]
    REPO --> GENERATED["Generated/Build Files"]
    REPO --> EXTERNAL["External Dependencies"]
    
    subgraph SOURCE["Source Files<br/>(Tracked)"]
        CPP["C++ Source<br/>.cpp, .h files"]
        DL["Datalog Rules<br/>.dl files"]  
        PY["Python Scripts<br/>.py files"]
        CMAKE["Build Config<br/>CMakeLists.txt"]
    end
    
    subgraph GENERATED["Generated Files<br/>(Ignored)"]
        BUILD["build/<br/>Build directory"]
        BINARIES["bin/<br/>Compiled executables"]
        EXAMPLES["examples/*<br/>Generated examples"]
        DOCS["doc/src_docs/<br/>Generated docs"]
    end
    
    subgraph EXTERNAL["External Deps<br/>(Ignored)"]
        GTIRB["/gtirb<br/>GTIRB library"]
        PPRINTER["/gtirb-pprinter<br/>Pretty printer"]
        LIBEHP["/libehp<br/>Exception handling"]
    end
```

**Build Artifact Management**

The `.gitignore` configuration excludes several categories of generated files:

- **Compiled objects**: `*.o`, `*.a` files from compilation
- **Executables**: `bin/souffle_disasm*`, `bin/datalog_decoder`  
- **Build directories**: `build/`, `standalone_compilation/`
- **Generated examples**: All files in `examples/**` subdirectories
- **External dependencies**: `/gtirb`, `/gtirb-pprinter`, `/libehp`

This organization ensures that only source files and configuration are tracked in version control, while build artifacts and dependencies are managed separately.

Sources: [.gitignore:1-49]()

---

