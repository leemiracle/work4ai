<!-- source: DeepWiki mcp.deepwiki.com · repo eliben/pyelftools · page 3 Command Line Tools · fetched 2026-11-16 -->

# Command Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [elftools/dwarf/callframe.py](elftools/dwarf/callframe.py)
- [elftools/dwarf/constants.py](elftools/dwarf/constants.py)
- [elftools/dwarf/datatype_cpp.py](elftools/dwarf/datatype_cpp.py)
- [elftools/dwarf/descriptions.py](elftools/dwarf/descriptions.py)
- [elftools/dwarf/typeunit.py](elftools/dwarf/typeunit.py)
- [scripts/dwarfdump.py](scripts/dwarfdump.py)
- [scripts/readelf.py](scripts/readelf.py)
- [test/all_tests.py](test/all_tests.py)
- [test/run_dwarfdump_tests.py](test/run_dwarfdump_tests.py)
- [test/run_readelf_tests.py](test/run_readelf_tests.py)
- [test/utils.py](test/utils.py)

</details>



This page covers the command line utilities provided with pyelftools for ELF and DWARF file inspection. These tools offer GNU `readelf` and LLVM `llvm-dwarfdump` compatible interfaces built on top of the pyelftools library.

For details about the underlying ELF processing architecture, see [ELF File Processing](#2.1). For DWARF processing details, see [DWARF Debug Information](#2.2).

## Overview

pyelftools provides two main command line utilities that serve as practical tools for binary analysis and debugging:

| Tool | Purpose | Compatibility Target |
|------|---------|---------------------|
| `scripts/readelf.py` | ELF file inspection and analysis | GNU `readelf` |
| `scripts/dwarfdump.py` | DWARF debug information dumping | LLVM `llvm-dwarfdump` |

Both tools are designed to produce output that closely matches their respective reference implementations, enabling them to serve as drop-in replacements in many scenarios.

## Command Line Tool Architecture

The command line tools are built as thin wrappers around the core pyelftools library, providing user-friendly interfaces for common inspection tasks.

```mermaid
graph TB
    subgraph "Command Line Interface Layer"
        readelf_script["`scripts/readelf.py`<br/>ReadElf class<br/>CLI argument parsing"]
        dwarfdump_script["`scripts/dwarfdump.py`<br/>ReadElf class<br/>CLI argument parsing"]
    end
    
    subgraph "Core Library Integration"
        elffile["`ELFFile`<br/>Main ELF parser"]
        dwarfinfo["`DWARFInfo`<br/>DWARF context"]
        descriptions["`elftools.elf.descriptions`<br/>Human-readable output"]
        dwarf_descriptions["`elftools.dwarf.descriptions`<br/>DWARF formatting"]
    end
    
    subgraph "Output Formatting"
        elf_display["ELF Display Methods<br/>`display_file_header()`<br/>`display_program_headers()`<br/>`display_sections()`"]
        dwarf_display["DWARF Display Methods<br/>`dump_info()`<br/>`dump_loc()`<br/>`dump_ranges()`"]
    end
    
    readelf_script --> elffile
    readelf_script --> dwarfinfo
    readelf_script --> descriptions
    readelf_script --> elf_display
    
    dwarfdump_script --> dwarfinfo
    dwarfdump_script --> dwarf_descriptions
    dwarfdump_script --> dwarf_display
    
    elffile --> elf_display
    dwarfinfo --> dwarf_display
```

**Sources:** [scripts/readelf.py:98-117](), [scripts/dwarfdump.py:341-359](), [scripts/readelf.py:22-61](), [scripts/dwarfdump.py:25-36]()

## readelf.py Implementation

The `scripts/readelf.py` tool provides comprehensive ELF file analysis capabilities through the `ReadElf` class.

### Core Architecture

```mermaid
graph LR
    subgraph "ReadElf Class Methods"
        init["`__init__()`<br/>Initialize ELFFile<br/>Setup output stream"]
        file_header["`display_file_header()`<br/>ELF header information"]
        program_headers["`display_program_headers()`<br/>Program header table"]
        section_headers["`display_section_headers()`<br/>Section header table"]
        symbols["`display_symbol_tables()`<br/>Symbol table entries"]
        dynamic["`display_dynamic_tags()`<br/>Dynamic linking info"]
        relocations["`display_relocations()`<br/>Relocation entries"]
        notes["`display_notes()`<br/>Note sections"]
        version_info["`display_version_info()`<br/>Version information"]
        dwarf_debug["`display_debug_dump()`<br/>DWARF debug sections"]
    end
    
    subgraph "Supporting Infrastructure"
        format_hex["`_format_hex()`<br/>Hex formatting"]
        emit_methods["`_emit()` / `_emitline()`<br/>Output handling"]
        version_handling["`_init_versioninfo()`<br/>Version processing"]
    end
    
    init --> file_header
    init --> program_headers
    init --> section_headers
    file_header --> format_hex
    program_headers --> emit_methods
    symbols --> version_handling
```

**Sources:** [scripts/readelf.py:98-117](), [scripts/readelf.py:118-175](), [scripts/readelf.py:276-364](), [scripts/readelf.py:365-427]()

### Key Features

The `ReadElf` class supports all major `readelf` functionality:

- **ELF Header Analysis**: Machine type, entry point, program/section header information
- **Program Header Inspection**: Segment types, virtual addresses, file mappings  
- **Section Analysis**: Section types, flags, addresses, and contents
- **Symbol Table Processing**: Symbol names, values, types, and version information
- **Dynamic Linking Information**: Dynamic tags, shared library dependencies
- **Relocation Processing**: Relocation entries and symbol resolution
- **DWARF Debug Information**: Integration with DWARF processing for debug dumps

**Sources:** [scripts/readelf.py:118-175](), [scripts/readelf.py:428-501](), [scripts/readelf.py:502-558](), [scripts/readelf.py:573-658]()

## dwarfdump.py Implementation

The `scripts/dwarfdump.py` tool focuses specifically on DWARF debug information, providing `llvm-dwarfdump` compatible output.

### DWARF Processing Pipeline

```mermaid
graph TB
    subgraph "dwarfdump.py ReadElf Class"
        init_dwarf["`__init__()`<br/>Initialize DWARFInfo<br/>Set architecture context"]
        dump_info["`dump_info()`<br/>Debug info sections<br/>DIE tree traversal"]
        dump_loc["`dump_loc()`<br/>Location lists"]
        dump_ranges["`dump_ranges()`<br/>Address ranges"]
        dump_rnglists["`dump_rnglists()`<br/>DWARFv5 range lists"]
    end
    
    subgraph "Attribute Formatting"
        attr_descriptions["`ATTR_DESCRIPTIONS`<br/>Attribute-specific formatters"]
        form_descriptions["`FORM_DESCRIPTIONS`<br/>Form-specific formatters"]
        desc_expression["`_desc_expression()`<br/>DWARF expression parsing"]
        desc_locations["`_desc_locations()`<br/>Location list formatting"]
    end
    
    subgraph "DWARF Core Integration"
        dwarfinfo_iter["`DWARFInfo.iter_CUs()`<br/>Compilation unit iteration"]
        die_iteration["`CompileUnit.iter_DIEs()`<br/>DIE tree traversal"]
        expr_parser["`DWARFExprParser`<br/>Expression parsing"]
        location_parser["`LocationParser`<br/>Location list parsing"]
    end
    
    dump_info --> dwarfinfo_iter
    dump_info --> die_iteration
    attr_descriptions --> desc_expression
    desc_expression --> expr_parser
    desc_locations --> location_parser
```

**Sources:** [scripts/dwarfdump.py:345-359](), [scripts/dwarfdump.py:370-410](), [scripts/dwarfdump.py:108-132](), [scripts/dwarfdump.py:320-339]()

### Specialized DWARF Formatting

The tool includes extensive formatting logic for DWARF-specific constructs:

- **DIE Attribute Formatting**: Type-aware display of attribute values
- **DWARF Expression Decoding**: Human-readable DWARF expression interpretation  
- **Location List Processing**: Address range and location expression formatting
- **Cross-Reference Resolution**: DIE reference resolution with offset display

**Sources:** [scripts/dwarfdump.py:411-421](), [scripts/dwarfdump.py:279-294](), [scripts/dwarfdump.py:165-187](), [scripts/dwarfdump.py:188-216]()

## Integration with Core Library

Both command line tools serve as practical demonstrations of the pyelftools library capabilities while providing essential debugging utilities.

### Library Usage Patterns

```mermaid
graph TB
    subgraph "scripts/readelf.py Integration"
        readelf_elffile["`ELFFile(file)`<br/>Core ELF parsing"]
        readelf_sections["`elffile.iter_sections()`<br/>Section iteration"]
        readelf_segments["`elffile.iter_segments()`<br/>Segment iteration"]
        readelf_dwarf["`elffile.get_dwarf_info()`<br/>DWARF context"]
    end
    
    subgraph "scripts/dwarfdump.py Integration"
        dwarfdump_dwarf["`DWARFInfo`<br/>DWARF processing context"]
        dwarfdump_cu["`dwarfinfo.iter_CUs()`<br/>Compilation units"]
        dwarfdump_dies["`cu.iter_DIEs()`<br/>Debug information entries"]
        dwarfdump_expr["`DWARFExprParser`<br/>Expression evaluation"]
    end
    
    subgraph "Shared Components"
        descriptions_elf["`elftools.elf.descriptions`<br/>ELF formatting utilities"]
        descriptions_dwarf["`elftools.dwarf.descriptions`<br/>DWARF formatting utilities"]
        utils["`elftools.common.utils`<br/>Common utilities"]
    end
    
    readelf_elffile --> descriptions_elf
    readelf_dwarf --> descriptions_dwarf
    dwarfdump_dwarf --> descriptions_dwarf
    dwarfdump_expr --> utils
```

**Sources:** [scripts/readelf.py:25-61](), [scripts/dwarfdump.py:25-36](), [scripts/readelf.py:108-117](), [scripts/dwarfdump.py:352-359]()

## Testing Infrastructure

The command line tools are validated through comprehensive comparison testing against reference implementations.

### Testing Architecture

| Test Component | Reference Tool | Test Files | Validation Method |
|----------------|----------------|------------|-------------------|
| `test/run_readelf_tests.py` | GNU `readelf` | `test/testfiles_for_readelf/` | Output comparison |
| `test/run_dwarfdump_tests.py` | LLVM `llvm-dwarfdump` | `test/testfiles_for_dwarfdump/` | Output comparison |

Both test suites use parallel execution and comprehensive option coverage to ensure compatibility with their respective reference tools.

**Testing Options Coverage:**
- **readelf**: `-e`, `-d`, `-s`, `-n`, `-r`, `-x`, `-p`, `-V`, various `--debug-dump` options
- **dwarfdump**: `--debug-info`, `--verbose` with comprehensive DWARF section coverage

**Sources:** [test/run_readelf_tests.py:53-84](), [test/run_dwarfdump_tests.py:48-63](), [test/run_readelf_tests.py:145-257](), [test/run_dwarfdump_tests.py:98-133]()

---

