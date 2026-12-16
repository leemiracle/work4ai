<!-- source: DeepWiki mcp.deepwiki.com · repo eliben/pyelftools · page 6 Usage Examples · fetched 2026-11-16 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dwarf_decode_address.py](examples/dwarf_decode_address.py)
- [examples/dwarf_die_tree.py](examples/dwarf_die_tree.py)
- [examples/elf_low_high_api.py](examples/elf_low_high_api.py)
- [examples/elf_relocations.py](examples/elf_relocations.py)
- [examples/elf_show_debug_sections.py](examples/elf_show_debug_sections.py)
- [examples/elfclass_address_size.py](examples/elfclass_address_size.py)
- [examples/examine_dwarf_info.py](examples/examine_dwarf_info.py)

</details>



This page provides practical examples demonstrating how to use pyelftools for ELF and DWARF analysis tasks. The examples show common patterns, workflows, and best practices for analyzing binary files using the library's API. For detailed ELF-specific examples, see [Basic ELF Inspection](#6.1). For DWARF debug information analysis, see [DWARF Analysis Examples](#6.2).

## Purpose and Scope

The pyelftools examples directory contains complete, working scripts that demonstrate various aspects of ELF and DWARF file analysis. These examples serve as both learning tools and starting points for custom analysis applications. Each example follows a consistent pattern of opening an ELF file, extracting specific information, and presenting results in a readable format.

## Example Structure and Common Patterns

All pyelftools examples follow a consistent structure that demonstrates the library's core workflow:

```mermaid
graph TD
    FileOpen["Open Binary File"] --> ELFFile["Create ELFFile object"]
    ELFFile --> CheckType{"Check file type"}
    CheckType -->|Has DWARF| DWARFInfo["Get DWARFInfo context"]
    CheckType -->|ELF only| ELFSections["Access ELF sections"]
    DWARFInfo --> ProcessDWARF["Process DWARF data"]
    ELFSections --> ProcessELF["Process ELF data"]
    ProcessDWARF --> Output["Display results"]
    ProcessELF --> Output
```

### File Opening Pattern

Every example uses the same pattern for opening and initializing ELF files:

| Step | Code Pattern | Purpose |
|------|--------------|---------|
| File Opening | `with open(filename, 'rb') as f:` | Open binary file in read-only mode |
| ELF Creation | `elffile = ELFFile(f)` | Create ELFFile parser object |
| Capability Check | `elffile.has_dwarf_info()` | Check for DWARF debug information |
| Context Creation | `dwarfinfo = elffile.get_dwarf_info()` | Get DWARF processing context |

This pattern appears in [examples/dwarf_decode_address.py:23-32](), [examples/examine_dwarf_info.py:21-30](), and [examples/dwarf_die_tree.py:22-31]().

## Core Analysis Workflows

The examples demonstrate three primary analysis workflows based on the type of information being extracted:

```mermaid
graph TB
    subgraph "ELF Structure Analysis"
        ELFWorkflow["ELF File Analysis"]
        ELFWorkflow --> Sections["Section Analysis<br/>get_section_by_name()"]
        ELFWorkflow --> Segments["Segment Analysis<br/>iter_segments()"]
        ELFWorkflow --> Headers["Header Analysis<br/>elffile['e_*']"]
    end
    
    subgraph "DWARF Debug Analysis"  
        DWARFWorkflow["DWARF Info Analysis"]
        DWARFWorkflow --> CompileUnits["Compile Units<br/>iter_CUs()"]
        DWARFWorkflow --> DIETraversal["DIE Traversal<br/>iter_DIEs()"]
        DWARFWorkflow --> LinePrograms["Line Programs<br/>line_program_for_CU()"]
    end
    
    subgraph "Address Resolution"
        AddressWorkflow["Address Decoding"]
        AddressWorkflow --> FunctionName["Function Name<br/>decode_funcname()"]
        AddressWorkflow --> SourceLocation["Source Location<br/>decode_file_line()"]
    end
    
    ELFFile["ELFFile Object"] --> ELFWorkflow
    ELFFile --> DWARFWorkflow  
    DWARFWorkflow --> AddressWorkflow
```

### ELF Structure Analysis Workflow

The `ELFFile` class provides the primary interface for all ELF analysis tasks. Examples demonstrate both high-level and low-level API approaches:

- **High-level API**: Uses convenience methods like `get_section_by_name()` and `iter_sections()`
- **Low-level API**: Direct access to ELF structures using `elffile.structs` and manual parsing

The [examples/elf_low_high_api.py]() demonstrates both approaches for symbol table analysis, showing how the high-level API simplifies common tasks while the low-level API provides more control.

### DWARF Processing Workflow

DWARF analysis follows a hierarchical structure where `DWARFInfo` serves as the entry point:

| Component | Access Method | Purpose |
|-----------|---------------|---------|
| `DWARFInfo` | `elffile.get_dwarf_info()` | Main DWARF context |
| `CompileUnit` | `dwarfinfo.iter_CUs()` | Compilation unit iterator |
| `DIE` | `CU.iter_DIEs()` | Debug Information Entry iterator |
| Line Program | `dwarfinfo.line_program_for_CU(CU)` | Line number information |

This hierarchy is demonstrated in [examples/examine_dwarf_info.py:32-47]() and [examples/dwarf_die_tree.py:33-50]().

## Address Resolution Examples

Address-to-source mapping represents one of the most complex DWARF analysis tasks. The `dwarf_decode_address.py` example demonstrates two key functions:

```mermaid
graph LR
    Address["Input Address<br/>0x400503"] --> FuncDecoding["Function Decoding<br/>decode_funcname()"]
    Address --> LineDecoding["Line Decoding<br/>decode_file_line()"]
    
    FuncDecoding --> SubprogramDIE["Search DW_TAG_subprogram<br/>DIEs for address range"]
    LineDecoding --> LineProgram["Process line program<br/>entries for address"]
    
    SubprogramDIE --> FunctionName["Function Name<br/>DW_AT_name attribute"]
    LineProgram --> SourceInfo["Source File + Line<br/>file_entry + line number"]
```

The function decoding process searches through DIEs with `DW_TAG_subprogram` tags, checking address ranges defined by `DW_AT_low_pc` and `DW_AT_high_pc` attributes. The implementation handles DWARF v4 semantics where `DW_AT_high_pc` can be either an absolute address or offset [examples/dwarf_decode_address.py:50-73]().

Line decoding processes line program entries to find the source location corresponding to an address. This requires handling line program state machines and understanding DWARF version differences [examples/dwarf_decode_address.py:76-104]().

## API Abstraction Levels

The library provides multiple levels of abstraction for different use cases:

```mermaid
graph TB
    subgraph "High-Level API"
        HighLevel["Convenience Methods"]
        HighLevel --> GetSection["get_section_by_name()"]
        HighLevel --> IterSections["iter_sections()"]
        HighLevel --> HasDWARF["has_dwarf_info()"]
    end
    
    subgraph "Medium-Level API"
        MediumLevel["Structured Access"]
        MediumLevel --> SectionObjects["Section Objects<br/>RelocationSection, SymbolTableSection"]
        MediumLevel --> DWARFObjects["DWARF Objects<br/>CompileUnit, DIE"]
    end
    
    subgraph "Low-Level API"
        LowLevel["Direct Structure Access"]
        LowLevel --> ELFStructs["elffile.structs<br/>Elf_Shdr, Elf_Phdr"]
        LowLevel --> DWARFStructs["DWARF Structs<br/>Binary format parsing"]
    end
    
    HighLevel --> MediumLevel
    MediumLevel --> LowLevel
```

The [examples/elf_low_high_api.py:29-55]() demonstrates low-level section header parsing using `elffile.structs.Elf_Shdr.parse_stream()`, while [examples/elf_low_high_api.py:57-83]() shows the equivalent high-level approach using `get_section_by_name()`.

## Error Handling and Validation

Examples demonstrate proper error handling patterns for common scenarios:

| Error Type | Detection Method | Example Location |
|------------|------------------|------------------|
| Missing DWARF | `has_dwarf_info()` check | [examples/examine_dwarf_info.py:24-26]() |
| Missing Sections | `isinstance()` type check | [examples/elf_relocations.py:31-32]() |
| Missing Attributes | `try/except KeyError` | [examples/dwarf_decode_address.py:71-72]() |
| File Access | Standard file operations | All examples use `with open()` pattern |

The address decoding example shows robust attribute access using try-except blocks to handle DIEs that may not have required attributes like `DW_AT_low_pc` or `DW_AT_high_pc`.

## Example Categories

The examples fall into distinct categories based on their analysis focus:

| Category | Examples | Key Classes Used |
|----------|----------|------------------|
| Basic ELF | `elf_low_high_api.py`, `elf_show_debug_sections.py` | `ELFFile`, `SymbolTableSection` |
| ELF Sections | `elf_relocations.py` | `RelocationSection` |
| DWARF Structure | `examine_dwarf_info.py`, `dwarf_die_tree.py` | `DWARFInfo`, `CompileUnit`, `DIE` |
| Address Analysis | `dwarf_decode_address.py` | Line programs, DIE traversal |
| File Properties | `elfclass_address_size.py` | ELF header fields, CU headers |

Each category demonstrates specific aspects of the pyelftools API while following the consistent file processing pattern established across all examples.

**Sources:** [examples/dwarf_decode_address.py](), [examples/examine_dwarf_info.py](), [examples/dwarf_die_tree.py](), [examples/elf_relocations.py](), [examples/elf_low_high_api.py](), [examples/elfclass_address_size.py](), [examples/elf_show_debug_sections.py]()

---

