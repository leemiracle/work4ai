<!-- source: DeepWiki mcp.deepwiki.com · repo vtil-project/VTIL-Core · page 8 Advanced Topics · fetched 2026-11-16 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VTIL-Common/VTIL-Common.vcxproj](VTIL-Common/VTIL-Common.vcxproj)
- [VTIL-Common/VTIL-Common.vcxproj.filters](VTIL-Common/VTIL-Common.vcxproj.filters)
- [VTIL-Common/formats/image_descriptor.hpp](VTIL-Common/formats/image_descriptor.hpp)
- [VTIL-Common/formats/winpe.cpp](VTIL-Common/formats/winpe.cpp)
- [VTIL-Common/formats/winpe.hpp](VTIL-Common/formats/winpe.hpp)
- [VTIL-Common/includes/vtil/formats](VTIL-Common/includes/vtil/formats)
- [VTIL-Common/includes/vtil/utility](VTIL-Common/includes/vtil/utility)

</details>



This page covers advanced features and specialized components in VTIL-Core that are primarily used by power users, contributors, and developers extending the framework. These components provide low-level infrastructure for binary format handling and cross-architecture support.

For core VTIL intermediate representation concepts, see [Core Architecture](#3). For basic utilities and foundation libraries, see [Foundation Libraries](#7).

## Image Format Support

VTIL-Core provides a comprehensive binary format abstraction system that enables analysis and manipulation of executable files. The system centers around a generic image interface with concrete implementations for specific formats like PE (Portable Executable).

### Image Descriptor Interface

The image format system is built around the `image_descriptor` abstract interface which provides a uniform API for working with different binary formats. This interface defines operations for section enumeration, relocation handling, and binary modification.

```mermaid
classDiagram
    class image_descriptor {
        <<interface>>
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc)
        +next_free_rva() uintptr_t
        +add_section(in_out, data, size)
        +enum_relocations(fn)
        +get_image_base() uint64_t
        +get_image_size() size_t
        +get_entry_point() optional~uint64_t~
        +has_relocations() bool
        +is_valid() bool
        +rva_to_ptr(rva) T*
        +rva_to_section(rva) section_descriptor
    }
    
    class section_descriptor {
        +string_view name
        +bool valid
        +bool read
        +bool write  
        +bool execute
        +uint64_t virtual_address
        +size_t virtual_size
        +uint64_t physical_address
        +size_t physical_size
        +contains(rva, n) bool
        +translate(rva) optional~uint64_t~
    }
    
    class relocation_descriptor {
        +uint64_t rva
        +size_t length
        +relocator function_ptr
    }
    
    class section_iterator {
        +image_descriptor* image
        +size_t at
        +operator++()
        +operator--()
        +operator*() section_descriptor
    }
    
    image_descriptor --> section_descriptor : "provides"
    image_descriptor --> relocation_descriptor : "enumerates"
    image_descriptor --> section_iterator : "creates"
```

Sources: [VTIL-Common/formats/image_descriptor.hpp:40-265]()

### PE Image Implementation

The `pe_image` class provides a complete implementation of the image descriptor interface for Microsoft Portable Executable files, supporting both PE32 and PE32+ (64-bit) formats.

```mermaid
classDiagram
    class pe_image {
        +vector~uint8_t~ raw_bytes
        +pe_image(raw_bytes)
        +is_pe64() bool
        +get_alignment_mask() uintptr_t
        +get_section_count() size_t
        +get_section(index) section_descriptor
        +modify_section(index, desc)
        +add_section(in_out, data, size)
        +enum_relocations(fn)
        +get_image_base() uint64_t
        +get_image_size() size_t
        +has_relocations() bool
        +get_entry_point() optional~uint64_t~
        +is_valid() bool
    }
    
    class dos_header_t {
        +uint16_t e_magic
        +uint32_t e_lfanew
        +get_nt_headers() nt_headers_t*
    }
    
    class nt_headers_t {
        +uint32_t signature
        +file_header_t file_header
        +optional_header_t optional_header
        +get_sections() section_header_t*
        +get_section(n) section_header_t*
    }
    
    class section_header_t {
        +char name[8]
        +uint32_t virtual_size
        +uint32_t virtual_address
        +uint32_t size_raw_data
        +uint32_t ptr_raw_data
        +section_characteristics_t characteristics
    }
    
    class reloc_block_t {
        +uint32_t base_rva
        +uint32_t size_block
        +reloc_entry_t entries[]
        +get_next() reloc_block_t*
        +num_entries() size_t
    }
    
    pe_image --|> image_descriptor
    pe_image --> dos_header_t : "contains"
    dos_header_t --> nt_headers_t : "points to"
    nt_headers_t --> section_header_t : "contains array"
    pe_image --> reloc_block_t : "enumerates"
```

The PE implementation handles:

| Feature | Description | Key Functions |
|---------|-------------|---------------|
| **Format Detection** | Automatic PE32/PE32+ detection | `is_pe64()`, `is_valid()` |
| **Section Management** | Read, modify, and add sections | `get_section()`, `modify_section()`, `add_section()` |
| **Relocation Processing** | Parse and enumerate relocations | `enum_relocations()`, `has_relocations()` |
| **Memory Layout** | Virtual/physical address translation | `rva_to_ptr()`, `next_free_rva()` |

Sources: [VTIL-Common/formats/winpe.hpp:34-72](), [VTIL-Common/formats/winpe.cpp:33-794]()

### Binary Format Operations

The image format system supports comprehensive binary manipulation operations:

```mermaid
flowchart TD
    A["Binary File Input"] --> B["pe_image::pe_image(raw_bytes)"]
    B --> C["Format Validation"]
    C --> D{"is_valid()"}
    D -->|Valid| E["Section Enumeration"]
    D -->|Invalid| F["Error Handling"]
    
    E --> G["get_section_count()"]
    G --> H["section_iterator"]
    H --> I["section_descriptor"]
    
    E --> J["Relocation Analysis"]
    J --> K["enum_relocations()"]
    K --> L["relocation_descriptor"]
    
    E --> M["Binary Modification"]
    M --> N["modify_section()"]
    M --> O["add_section()"]
    
    I --> P["Memory Translation"]
    L --> P
    P --> Q["rva_to_ptr()"]
    Q --> R["Virtual Memory Access"]
```

Sources: [VTIL-Common/formats/winpe.cpp:657-695](), [VTIL-Common/formats/winpe.cpp:697-732]()

## Architecture Support

VTIL-Core provides multi-architecture support through a comprehensive system of assemblers, disassemblers, and register mapping. This enables the framework to work with binaries from different CPU architectures while maintaining a unified intermediate representation.

### Supported Architectures

The framework currently supports three major architectures, each with dedicated assembler and disassembler implementations:

| Architecture | Assembler | Disassembler | Register Details |
|--------------|-----------|--------------|------------------|
| **x86 (32-bit)** | `x86_assembler` | `x86_disassembler` | `x86_register_details` |
| **AMD64 (x86-64)** | `amd64_assembler` | `amd64_disassembler` | `amd64_register_details` |
| **ARM64 (AArch64)** | `arm64_assembler` | `arm64_disassembler` | `arm64_register_details` |

```mermaid
classDiagram
    class x86_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class x86_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class x86_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class amd64_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class amd64_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class amd64_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class arm64_assembler {
        +assemble(instruction) bytes
        +get_architecture() arch_id
    }
    
    class arm64_disassembler {
        +disassemble(bytes) instruction
        +get_architecture() arch_id
    }
    
    class arm64_register_details {
        +get_register_info(reg) register_desc
        +map_register(arch_reg) vtil_reg
    }
    
    class register_mapping {
        +map_to_vtil(arch, reg) register_desc
        +map_from_vtil(arch, reg) arch_reg
    }
    
    register_mapping --> x86_register_details
    register_mapping --> amd64_register_details  
    register_mapping --> arm64_register_details
```

Sources: [VTIL-Common/VTIL-Common.vcxproj:228-240](), [VTIL-Common/VTIL-Common.vcxproj.filters:208-220]()

### Assembly and Disassembly Pipeline

The architecture support system provides bidirectional translation between native machine code and VTIL's intermediate representation:

```mermaid
flowchart LR
    subgraph "Native Code"
        A["Machine Code Bytes"]
    end
    
    subgraph "Disassembly"
        B["x86_disassembler"]
        C["amd64_disassembler"] 
        D["arm64_disassembler"]
    end
    
    subgraph "VTIL IR"
        E["instruction"]
        F["register_desc"]
        G["basic_block"]
    end
    
    subgraph "Assembly"
        H["x86_assembler"]
        I["amd64_assembler"]
        J["arm64_assembler"]
    end
    
    subgraph "Register Mapping"
        K["register_mapping"]
        L["arch_size"]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> E
    C --> E
    D --> E
    
    E --> F
    F --> K
    K --> L
    
    E --> H
    E --> I
    E --> J
    
    H --> A
    I --> A
    J --> A
    
    E --> G
```

Sources: [VTIL-Common/arch/x86/x86_assembler.cpp](), [VTIL-Common/arch/amd64/amd64_assembler.cpp](), [VTIL-Common/arch/arm64/arm64_assembler.cpp]()

### External Dependencies

The architecture support system integrates with industry-standard disassembly and assembly engines:

| Dependency | Purpose | Integration |
|------------|---------|-------------|
| **Capstone Engine** | Disassembly | Multi-architecture disassembler backend |
| **Keystone Engine** | Assembly | Multi-architecture assembler backend |

```mermaid
graph TD
    subgraph "External Libraries"
        A["Capstone Engine"]
        B["Keystone Engine"]
    end
    
    subgraph "VTIL Architecture Layer"
        C["x86_disassembler"]
        D["amd64_disassembler"]
        E["arm64_disassembler"]
        F["x86_assembler"]
        G["amd64_assembler"]
        H["arm64_assembler"]
    end
    
    subgraph "VTIL Core"
        I["instruction"]
        J["register_desc"]
        K["basic_block"]
    end
    
    A --> C
    A --> D
    A --> E
    
    B --> F
    B --> G
    B --> H
    
    C --> I
    D --> I
    E --> I
    
    F --> I
    G --> I
    H --> I
    
    I --> J
    I --> K
```

The build system automatically links these dependencies through the project configuration.

Sources: [VTIL-Common/VTIL-Common.vcxproj:79-80](), [VTIL-Common/VTIL-Common.vcxproj:128-129]()

---

