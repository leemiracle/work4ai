<!-- source: DeepWiki mcp.deepwiki.com · repo Perfare/Il2CppDumper · page 3 Executable Format Support · fetched 2026-11-16 -->

# Executable Format Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Il2CppDumper/ExecutableFormats/Elf.cs](Il2CppDumper/ExecutableFormats/Elf.cs)
- [Il2CppDumper/ExecutableFormats/Elf64.cs](Il2CppDumper/ExecutableFormats/Elf64.cs)
- [Il2CppDumper/ExecutableFormats/Macho.cs](Il2CppDumper/ExecutableFormats/Macho.cs)
- [Il2CppDumper/ExecutableFormats/Macho64.cs](Il2CppDumper/ExecutableFormats/Macho64.cs)
- [Il2CppDumper/ExecutableFormats/NSO.cs](Il2CppDumper/ExecutableFormats/NSO.cs)
- [Il2CppDumper/ExecutableFormats/PE.cs](Il2CppDumper/ExecutableFormats/PE.cs)

</details>



This document provides an overview of the various executable formats supported by Il2CppDumper, a tool designed to extract type and metadata information from compiled Unity IL2CPP applications. Il2CppDumper is capable of handling multiple executable formats to support extracting information from games and applications deployed across different platforms.

## Supported Executable Formats

Il2CppDumper supports extracting information from the following executable file formats:

| Format | Platforms | Class Name | Bit Architecture |
|--------|-----------|------------|------------------|
| PE | Windows | `PE` | 32-bit and 64-bit |
| ELF | Linux, Android | `Elf` | 32-bit |
| ELF64 | Linux, Android 64-bit | `Elf64` | 64-bit |
| Macho | iOS, macOS | `Macho` | 32-bit |
| Macho64 | iOS, macOS 64-bit | `Macho64` | 64-bit |
| NSO | Nintendo Switch | `NSO` | 64-bit |

Each executable format has its own specific parser in the codebase that handles the unique characteristics of the format.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:1-139](), [Il2CppDumper/ExecutableFormats/Elf.cs:1-394](), [Il2CppDumper/ExecutableFormats/Elf64.cs:1-338](), [Il2CppDumper/ExecutableFormats/Macho.cs:1-210](), [Il2CppDumper/ExecutableFormats/Macho64.cs:1-289](), [Il2CppDumper/ExecutableFormats/NSO.cs:1-337]()

## Format Detection and Processing Flow

The following diagram illustrates how Il2CppDumper detects and processes different executable formats:

```mermaid
flowchart TD
    A["Program Initialization"] --> B["File Format Detection"]
    B --> C{"Determine Format"}
    C -->|PE Header| D["PE Format Handler"]
    C -->|ELF Header| E["ELF/ELF64 Format Handler"]
    C -->|Mach-O Header| F["Macho/Macho64 Format Handler"]
    C -->|NSO Header| G["NSO Format Handler"]
    
    D --> H["Process PE Format"]
    E --> I["Process ELF Format"]
    F --> J["Process Mach-O Format"]
    G --> K["Process NSO Format"]
    
    H --> L["Create Il2CppExecutor"]
    I --> L
    J --> L
    K --> L
    
    L --> M["Extract Metadata"]
    M --> N["Generate Output"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:12-45](), [Il2CppDumper/ExecutableFormats/Elf.cs:26-54](), [Il2CppDumper/ExecutableFormats/Elf64.cs:18-45](), [Il2CppDumper/ExecutableFormats/Macho.cs:17-67](), [Il2CppDumper/ExecutableFormats/Macho64.cs:17-66](), [Il2CppDumper/ExecutableFormats/NSO.cs:21-111]()

## Format Handlers Inheritance Structure

All executable format handlers in Il2CppDumper inherit from a common base class, which allows for polymorphic handling of different formats:

```mermaid
classDiagram
    Il2Cpp <|-- PE
    Il2Cpp <|-- Macho
    Il2Cpp <|-- Macho64
    Il2Cpp <|-- NSO
    ElfBase <|-- Elf
    ElfBase <|-- Elf64
    Il2Cpp <|-- ElfBase
    
    class Il2Cpp {
        <<abstract>>
        +ulong ImageBase
        +bool Is32Bit
        +ulong MapVATR(ulong addr)
        +ulong MapRTVA(ulong addr)
        +bool Search()
        +bool PlusSearch()
        +bool SymbolSearch()
        +ulong GetRVA(ulong pointer)
        +SectionHelper GetSectionHelper()
    }
    
    class ElfBase {
        <<abstract>>
        +ulong ImageBase
        #bool IsDumped
        #void Load()
        #bool CheckSection()
    }
    
    class PE {
        -SectionHeader[] sections
        +PE(Stream stream)
        +void LoadFromMemory(ulong addr)
    }
    
    class Elf {
        -Elf32_Ehdr elfHeader
        -Elf32_Phdr[] programSegment
        -Elf32_Dyn[] dynamicSection
        -Elf32_Sym[] symbolTable
        +Elf(Stream stream)
    }
    
    class Elf64 {
        -Elf64_Ehdr elfHeader
        -Elf64_Phdr[] programSegment
        -Elf64_Dyn[] dynamicSection
        -Elf64_Sym[] symbolTable
        +Elf64(Stream stream)
    }
    
    class Macho {
        -List~MachoSection~ sections
        -ulong vmaddr
        +Macho(Stream stream)
    }
    
    class Macho64 {
        -List~MachoSection64Bit~ sections
        -ulong vmaddr
        +Macho64(Stream stream)
    }
    
    class NSO {
        -NSOHeader header
        -bool isTextCompressed
        -bool isRoDataCompressed
        -bool isDataCompressed
        +NSO(Stream stream)
        +NSO UnCompress()
    }
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:8-138](), [Il2CppDumper/ExecutableFormats/Elf.cs:9-393](), [Il2CppDumper/ExecutableFormats/Elf64.cs:9-336](), [Il2CppDumper/ExecutableFormats/Macho.cs:10-209](), [Il2CppDumper/ExecutableFormats/Macho64.cs:10-287](), [Il2CppDumper/ExecutableFormats/NSO.cs:9-335]()

## Address Mapping System

One of the key functions of the executable format handlers is mapping between virtual addresses and file offsets. Each format implements these methods according to its specific memory layout:

```mermaid
flowchart LR
    subgraph "Address Mapping System"
        A["Virtual Address"] -->|"MapVATR()"| B["File Offset"]
        B -->|"MapRTVA()"| A
    end
    
    subgraph "Virtual Memory Space"
        C["Code Section"]
        D["Data Section"]
        E["BSS Section"]
    end
    
    subgraph "File Structure"
        F["File Header"]
        G["Section Table"]
        H["Raw Data"]
    end
    
    A --- C
    A --- D
    A --- E
    B --- F
    B --- G
    B --- H
```

The `MapVATR` method maps a virtual address to a raw file offset, while the `MapRTVA` method performs the reverse operation. These methods are essential for navigating between memory addresses referenced in the binary and their actual location in the file.

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:57-76](), [Il2CppDumper/ExecutableFormats/Elf.cs:80-94](), [Il2CppDumper/ExecutableFormats/Elf64.cs:71-85](), [Il2CppDumper/ExecutableFormats/Macho.cs:77-91](), [Il2CppDumper/ExecutableFormats/Macho64.cs:69-90](), [Il2CppDumper/ExecutableFormats/NSO.cs:203-217]()

## Search Strategies

Il2CppDumper implements multiple search strategies to locate the critical `CodeRegistration` and `MetadataRegistration` structures in each executable format:

| Search Method | Description | Formats |
|---------------|-------------|---------|
| `Search()` | Pattern-based search for specific byte sequences | Macho, Macho64, Elf |
| `PlusSearch()` | Section-based search using heuristics | All formats |
| `SymbolSearch()` | Symbol table lookup for known symbol names | Elf, Elf64 |

### Pattern-Based Search

For formats like Macho and Elf, Il2CppDumper can search for specific byte patterns that indicate the location of the registration structures.

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:93-175](), [Il2CppDumper/ExecutableFormats/Macho64.cs:93-237](), [Il2CppDumper/ExecutableFormats/Elf.cs:96-150]()

### Symbol-Based Search

For ELF formats, Il2CppDumper can locate the registration structures by searching for specific symbols in the symbol table:

```mermaid
flowchart TD
    A["Start Symbol Search"] --> B["Read Dynamic Symbol Table"]
    B --> C["Iterate Through Symbols"]
    C --> D{"Symbol Name?"}
    D -->|"g_CodeRegistration"| E["Store Code Registration Address"]
    D -->|"g_MetadataRegistration"| F["Store Metadata Registration Address"]
    D -->|"Other"| C
    E --> G{"Both Addresses Found?"}
    F --> G
    G -->|"Yes"| H["Initialize with Found Addresses"]
    G -->|"No"| I["Return Failure"]
```

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:160-188](), [Il2CppDumper/ExecutableFormats/Elf64.cs:100-128]()

### Section-Based Search

All formats implement a `PlusSearch` method that uses the `SectionHelper` to scan through executable sections looking for signatures of the registration structures:

```mermaid
flowchart LR
    A["Start PlusSearch"] --> B["Create SectionHelper"]
    B --> C["Set Executable Sections"]
    C --> D["Set Data Sections"]
    D --> E["Find CodeRegistration"]
    E --> F["Find MetadataRegistration"]
    F --> G["Initialize with Found Addresses"]
```

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:83-89](), [Il2CppDumper/ExecutableFormats/Elf.cs:152-158](), [Il2CppDumper/ExecutableFormats/Elf64.cs:92-98](), [Il2CppDumper/ExecutableFormats/Macho.cs:177-183](), [Il2CppDumper/ExecutableFormats/Macho64.cs:239-245](), [Il2CppDumper/ExecutableFormats/NSO.cs:224-230]()

## Format-Specific Features

### PE Format

The PE format handler supports both 32-bit and 64-bit Windows executables. It includes functionality for:

- Parsing the DOS header, PE header, and optional header
- Working with section tables
- Mapping between virtual addresses and file offsets
- Handling memory-dumped executables

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:1-139]()

### ELF Format

The ELF format handlers (both 32-bit and 64-bit) support Linux and Android executables. They include functionality for:

- Parsing the ELF header, program headers, and section headers
- Working with dynamic sections and symbol tables
- Handling relocations
- Detecting protection mechanisms
- Handling memory-dumped executables

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:1-394](), [Il2CppDumper/ExecutableFormats/Elf64.cs:1-338]()

### Mach-O Format

The Mach-O format handlers (both 32-bit and 64-bit) support macOS and iOS executables. They include functionality for:

- Parsing the Mach-O header and load commands
- Working with segments and sections
- Handling specific ARM architecture features
- Detecting encrypted executables

Sources: [Il2CppDumper/ExecutableFormats/Macho.cs:1-210](), [Il2CppDumper/ExecutableFormats/Macho64.cs:1-289]()

### NSO Format

The NSO format handler supports Nintendo Switch executables. It includes specialized functionality for:

- Parsing the NSO header
- Handling compressed segments (text, rodata, data)
- Decompressing segments using LZ4
- Applying relocations

Sources: [Il2CppDumper/ExecutableFormats/NSO.cs:1-337]()

## Section Helpers

Each format provides a `GetSectionHelper` method that creates a `SectionHelper` object with information about the executable's sections. This helper is used during the search process to locate the registration structures.

```mermaid
flowchart TD
    A["GetSectionHelper()"] --> B["Create SectionHelper Instance"]
    B --> C["Categorize Sections"]
    C -->|"Executable"| D["Set Executive Sections"]
    C -->|"Data"| E["Set Data Sections"]
    C -->|"BSS"| F["Set BSS Sections"]
    D --> G["Return SectionHelper"]
    E --> G
    F --> G
```

The `SectionHelper` divides the executable's sections into three categories:
- Executable sections: Containing code
- Data sections: Containing initialized data
- BSS sections: Containing uninitialized data

Sources: [Il2CppDumper/ExecutableFormats/PE.cs:101-125](), [Il2CppDumper/ExecutableFormats/Elf.cs:361-392](), [Il2CppDumper/ExecutableFormats/Elf64.cs:304-335](), [Il2CppDumper/ExecutableFormats/Macho.cs:195-205](), [Il2CppDumper/ExecutableFormats/Macho64.cs:257-267](), [Il2CppDumper/ExecutableFormats/NSO.cs:325-332]()

## Relocation Processing

Some format handlers include relocation processing to handle memory-mapped executables:

```mermaid
flowchart TD
    A["Start Relocation Processing"] --> B["Read Relocation Tables"]
    B --> C["Iterate Through Relocations"]
    C --> D{"Relocation Type?"}
    D --> E["Apply Appropriate Relocation"]
    E --> C
    C -->|"Done"| F["Finish Relocation Processing"]
```

This is particularly important for formats like ELF and NSO, where symbols might be relocated at runtime.

Sources: [Il2CppDumper/ExecutableFormats/Elf.cs:243-273](), [Il2CppDumper/ExecutableFormats/Elf64.cs:183-216](), [Il2CppDumper/ExecutableFormats/NSO.cs:167-201]()

## Conclusion

Il2CppDumper's executable format support enables it to work with Unity IL2CPP applications across multiple platforms. Each format handler implements the necessary functionality to parse the format-specific structures, map addresses, and locate the critical code and metadata registration information needed for further analysis.

For more information on how Il2CppDumper processes the extracted metadata, see [Metadata Processing](#4).

---

