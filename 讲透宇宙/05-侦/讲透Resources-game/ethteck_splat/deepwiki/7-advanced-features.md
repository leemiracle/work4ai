<!-- source: DeepWiki mcp.deepwiki.com · repo ethteck/splat · page 7 Advanced Features · fetched 2026-11-16 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish_docs_to_wiki.yml](.github/workflows/publish_docs_to_wiki.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [docs/Advanced.md](docs/Advanced.md)
- [docs/Examples.md](docs/Examples.md)
- [docs/General-Workflow.md](docs/General-Workflow.md)
- [docs/Home.md](docs/Home.md)
- [pyproject.toml](pyproject.toml)

</details>



This page documents advanced features and customization options available in splat that go beyond basic functionality. These features provide more control over the disassembly process, memory management, symbol handling, and linker script generation. This document assumes you're already familiar with the basic operation of splat as described in [Core Concepts](#2) and have at least a basic configuration working.

## Disassembly Configuration

Splat provides several advanced options to control how disassembly is performed, allowing you to fine-tune the output for specific needs.

### Advanced Disassembly Options

```yaml
# Example of advanced disassembly options
disassemble_all: true
make_full_disasm_for_code: true
allow_data_addends: false
detect_redundant_function_end: true
disasm_unknown: false
named_regs_for_c_funcs: true
```

- `disassemble_all`: When enabled, already matched functions and migrated data will still be disassembled to files. This can be useful for debugging or when you need assembly versions of matched functions.
- `make_full_disasm_for_code`: Generates a full `.s` file for each `c`/`cpp` segment besides the individual function files in `nonmatchings`. This is useful for generating "target" or "expected" objects for assembly diffing.
- `allow_data_addends`: Controls whether to use addends on `.data` symbols. Can be overridden on a per-symbol basis with `allow_addend` and `dont_allow_addend`.
- `detect_redundant_function_end`: Tries to detect redundant and unreferenced function endings and merges them. Only applies to IDO compiler.
- `disasm_unknown`: Attempts to disassemble functions with unknown instructions rather than falling back to data disassembly.
- `named_regs_for_c_funcs`: Controls whether C functions' disassembled functions contain named registers or numeric registers.

Sources: [CHANGELOG.md:10-19](), [CHANGELOG.md:430-440](), [CHANGELOG.md:557-607](), [CHANGELOG.md:567-571](), [CHANGELOG.md:617-621](), [CHANGELOG.md:428-431]()

### String Handling Configuration

```yaml
# String handling configuration
data_string_encoding: "ASCII"
rodata_string_guesser_level: 1
data_string_guesser_level: 2
```

- `data_string_encoding`: Specifies the encoding to use when guessing and disassembling strings in the data section.
- `rodata_string_guesser_level`: Controls how aggressively splat guesses strings in rodata (0-4, higher is more aggressive).
- `data_string_guesser_level`: Similar to `rodata_string_guesser_level` but for the data section.

The string guesser levels determine how aggressively splat tries to identify strings:

| Level | Behavior |
|-------|----------|
| 0 | Disables string guessing completely |
| 1 | Conservative: respect user-provided types, require single reference, no empty strings |
| 2 | Level 1 + allow multiple references (for deduplicated strings) |
| 3 | Level 2 + allow empty strings |
| 4 | Level 3 + guess strings for symbols with autodetected type info |

Sources: [CHANGELOG.md:595-607]()

## Symbol Management and Migration

### RODATA Migration

Splat can automatically migrate read-only data to the functions that reference them, which helps with organizing code during the decompilation process.

```mermaid
flowchart TD
    A["Function Analysis"] --> B["RODATA Reference Detection"]
    B --> C["Migration Decision"]
    C -->|"Can migrate"| D["Migrate to Function"]
    C -->|"Cannot migrate"| E["Keep in RODATA Section"]
    D --> F["Include in Function Assembly"]
    E --> G["Generate Separate RODATA File"]
    
    subgraph "Migration Factors"
    H["Symbol Type"]
    I["Reference Count"]
    J["User Configuration"]
    end
    
    H --> C
    I --> C
    J --> C
```

To enable RODATA migration, use the `migrate_rodata_to_functions` option in your configuration. You can also control migration on a per-symbol basis with the `force_migration` and `force_not_migration` symbol attributes.

```yaml
# Enable RODATA migration globally
migrate_rodata_to_functions: true

# In symbol_addrs.txt
# Force migration for a specific symbol
D_800AE500 = 0x800AE500; .rodata; force_migration

# Prevent migration for a specific symbol
D_800AE600 = 0x800AE600; .rodata; force_not_migration
```

For symbols that should be migrated to a specific function regardless of the automatic detection, you can use the `function_owner` attribute:

```
# In symbol_addrs.txt
D_800AE700 = 0x800AE700; .rodata; function_owner:func_80070C60
```

Sources: [CHANGELOG.md:31-33](), [CHANGELOG.md:100-104](), [CHANGELOG.md:431-432](), [CHANGELOG.md:666-670](), [docs/General-Workflow.md:229-231]()

### Symbol Attributes and References

Advanced symbol attributes allow fine-grained control over how symbols interact with each other:

```
# In symbol_addrs.txt
# Control reference behavior
D_800AE800 = 0x800AE800; .data; can_reference:false
D_800AE900 = 0x800AE900; .data; can_be_referenced:false

# Allow duplicated symbols
D_800AEA00 = 0x800AEA00; .data; allow_duplicated
```

- `can_reference`: Controls whether a symbol is allowed to reference other symbols
- `can_be_referenced`: Controls whether a symbol can be referenced by other symbols
- `allow_duplicated`: Lifts the restriction on duplicate symbols, allowing specific symbols to have shared VRAM or names

Sources: [CHANGELOG.md:100-104](), [CHANGELOG.md:287-289]()

## Linker Script Generation

Splat generates linker scripts that define how segments are organized in memory. This process can be customized in several ways.

### Linker Script Options

```mermaid
flowchart TD
    A["Segment Definitions"] --> B["LinkerScript Generator"]
    C["Global Options"] --> B
    D["Per-Segment Options"] --> B
    
    B --> E["Main Linker Script"]
    B -->|"If partial linking enabled"| F["Partial Linker Scripts"]
    
    E --> G["Final Binary"]
    F --> H["Segment Objects"]
    H --> G
    
    subgraph "Linker Script Options"
    I["ld_section_order"]
    J["ld_section_labels"]
    K["ld_fill_value"]
    L["ld_align_*"]
    M["ld_discard_section"]
    end
    
    I --> B
    J --> B
    K --> B
    L --> B
    M --> B
```

Key linker script options include:

- `ld_script_path`: Path where the linker script will be generated
- `ld_sections_allowlist`/`ld_sections_denylist`: Control which sections are preserved during linking
- `ld_fill_value`: Specifies the value for FILL statements in the linker script (or null to disable)
- `ld_align_segment_vram_end`: Aligns the *_VRAM_END symbols to configured alignment
- `ld_align_section_vram_end`: Aligns section end symbols to configured alignment
- `ld_wildcard_sections`: Adds wildcards for section linking (helpful for modern GCC)
- `ld_legacy_generation`: Falls back to older linker script generation method
- `ld_partial_linking`: Enables incremental/partial linking for faster build times

Sources: [CHANGELOG.md:492-504](), [CHANGELOG.md:446-451](), [CHANGELOG.md:406-414](), [CHANGELOG.md:660-662]()

### Section Alignment and Memory Control

You can control memory alignment at both the global and segment level:

```yaml
# Global alignment options
subalign: 16
ld_align_segment_start: 16
segment_end_before_align: false

# Per-segment options
- name: main
  type: code
  start: 0x1000
  vram: 0x80070000
  subalign: 32  # Override global subalign
  ld_fill_value: 0xFF  # Override global fill value
```

The `subalign` option affects both the assembly output and the linker script, ensuring that sections are properly aligned in memory.

Sources: [CHANGELOG.md:96-98](), [CHANGELOG.md:114-122](), [CHANGELOG.md:124-130](), [CHANGELOG.md:446-451]()

## Advanced Segment Features

### Full Disassembly for Code Segments

The `make_full_disasm_for_code` option, introduced in version 0.33.0, allows you to generate a complete assembly file for each `c`/`cpp` segment:

```yaml
make_full_disasm_for_code: true
```

This feature outputs a full `.s` file containing all sections for the translation unit, not just the `.text` section. It's useful for:

1. Generating "target" or "expected" objects for assembly diffing
2. Debugging compilation issues by examining the complete assembly output
3. Creating references for understanding compiler behavior

This can also be enabled via the command line with `--make-full-disasm-for-code`.

Sources: [CHANGELOG.md:10-19]()

### Assembly Translation Units (ASMTU)

The `asmtu` segment type writes the disassembly of every section for a given object into the same assembly file:

```yaml
- [0x1000, asmtu, my_file]
```

This is particularly useful for dealing with symbols that have local visibility, as it keeps all related assembly in a single file.

Sources: [CHANGELOG.md:52-56]()

### Custom Section Names and Order

For segments with special naming requirements or unusual section ordering:

```yaml
- name: custom_segment
  type: code
  start: 0x2000
  vram: 0x80072000
  linker_section: .start  # Custom section name
  linker_section_order: [.text, .data, .rodata]  # Custom order
```

- `linker_section`: Overrides the `.section` directive used in disassembly
- `linker_section_order`: Overrides the section order used for linker script generation

Sources: [CHANGELOG.md:466-468]()

## VRAM Management

### VRAM Classes

The `vram_classes` feature allows defining common VRAM locations that can be applied to multiple segments:

```yaml
vram_classes:
  - name: main
    vram: 0x80070000
  - name: overlay
    vram: 0x80090000
    follows_classes: [main]

segments:
  - name: segment1
    type: code
    vram_class: main
  - name: segment2
    type: code
    vram_class: overlay
```

This feature helps manage complex memory layouts, especially for projects with multiple overlays or shared memory regions.

Sources: [CHANGELOG.md:436-443]()

### RAM Exclusivity

The `exclusive_ram_id` attribute prevents segments with the same ID from overlapping in RAM with segments that don't share that ID. This is useful for ensuring that certain segments don't interfere with others in memory:

```yaml
- name: special_segment
  type: code
  start: 0x3000
  vram: 0x80073000
  exclusive_ram_id: overlay1
```

Sources: [CHANGELOG.md:727-728]()

## Platform-Specific Advanced Features

Different platforms supported by splat have specialized features:

### N64-Specific Features

```mermaid
flowchart TD
    A["N64 ROM"] --> B["splat"]
    
    B --> C["Platform Detection"]
    C --> D["N64 Platform Handler"]
    
    D --> E["IPL3 Segment"]
    D --> F["RSP Segment"]
    D --> G["Image Segments"]
    
    G --> H["CI/Palette Linking"]
    G --> I["Image Extraction"]
    
    subgraph "N64 Specific Options"
    J["image_type_in_extension"]
    K["add_set_gp_64"]
    L["ique_symbols"]
    end
    
    J --> G
    K --> D
    L --> D
```

- **IPL3 Segment**: Sets the correct VRAM address for the IPL3 bootloader without affecting global segment detection
- **RSP Segment**: Disassembles using the RSP instruction set instead of the default MIPS
- **Image Handling**: Advanced palette and CI image linking with `global_id` for cross-segment references
- **iQue Support**: The `ique_symbols` option automatically fills libultra symbols exclusive to iQue

Sources: [CHANGELOG.md:718-722](), [CHANGELOG.md:255-260](), [CHANGELOG.md:501-503]()

### PlayStation-Specific Features

- **PS2 Specific Segments**: Special segment types like `lit4`, `lit8` (for floats/doubles), `ctor` (C++ initialization), and `vtables` (C++ vtables)
- **PSP Support**: Specialized instruction set handling for PSP binaries
- **PS1 EXE Header**: Support for PS-X EXE headers with .text/.data VRAM addresses

Sources: [CHANGELOG.md:235-239](), [CHANGELOG.md:201-203](), [CHANGELOG.md:167-169]()

## Extension Mechanisms

Splat is designed to be extended with custom segment types for specific project needs.

### Creating Custom Segment Types

You can create custom segment types by writing Python modules that extend splat's built-in segment classes:

```python
# Example of a custom segment (simplified)
from splat.segtypes.common.segment import Segment
from splat.segtypes.common.data import CommonSegData

class N64SegMyCustomType(CommonSegData):
    def __init__(self, rom_start, rom_end, type, name, vram_start, args, yaml_args):
        super().__init__(rom_start, rom_end, type, name, vram_start, args, yaml_args)
        # Custom initialization

    def split(self, rom_bytes):
        # Custom split implementation
        pass
```

Custom segment types can be stored in a project's `tools/splat_ext` directory and referenced in the splat configuration.

Sources: [docs/Advanced.md:1-7]()

### Segment Inheritance Hierarchy

When creating custom segments, it's important to understand the inheritance hierarchy:

```mermaid
classDiagram
    Segment <|-- CommonSegment
    CommonSegment <|-- CommonSegGroup
    CommonSegment <|-- CommonSegCodeSubsegment
    CommonSegGroup <|-- CommonSegCode
    CommonSegCodeSubsegment <|-- CommonSegData
    CommonSegData <|-- CommonSegRodata
    CommonSegData <|-- CommonSegBss
    CommonSegCodeSubsegment <|-- CommonSegC
    CommonSegC <|-- CommonSegAsmtu
    
    class Segment {
        +split(rom_bytes)
        +get_linker_entries()
        +get_section_flags()
    }
    
    class CommonSegData {
        +disassemble_data()
        +get_linker_section()
    }
    
    class CommonSegRodata {
        +get_section_flags()
    }
```

This hierarchy determines the behavior of different segment types and how they process binary data.

Sources: [CHANGELOG.md:332-368]()

## Performance Optimization

### Caching

Splat uses caching to improve performance during repeated runs. The cache is stored in a `.splat` directory relative to the base path. You can control caching behavior with command-line flags and configuration options.

### Partial Linking

The `ld_partial_linking` option enables incremental linking of segments, which can significantly improve build times when making changes to files:

```yaml
ld_partial_linking: true
ld_partial_scripts_path: "linker_scripts/partial"
ld_partial_build_segments_path: "build/segments"
```

This approach links each segment separately, then combines them in the final linking step. While this speeds up incremental builds, it has two drawbacks:
1. Slower initial (clean) builds
2. Loss of file path information in the mapfile

Sources: [CHANGELOG.md:492-500]()

## Compiler-Specific Options

Splat supports various compiler-specific optimizations and adjustments:

```yaml
compiler: "IDO"  # Other options: GCC, EGCS, KMC, PSYQ, MWCCPS2, EEGCC
use_legacy_include_asm: false
include_macro_inc: false
asm_emit_size_directive: false
```

Different compiler options enable specialized handling of the disassembly process to match the quirks and behaviors of specific compilers. This improves the accuracy of the generated assembly and makes it more likely to reassemble correctly.

Sources: [CHANGELOG.md:57-62](), [CHANGELOG.md:157-160](), [CHANGELOG.md:580-582]()

## Conclusion

The advanced features in splat provide powerful tools for customizing and extending the binary splitting process. By leveraging these features, you can adapt splat to handle complex binaries, optimize performance, and integrate with various build systems and toolchains.

For platform-specific information, see [Platform Support](#6), and for development information on extending splat with custom segments, see [Development](#8).

---

