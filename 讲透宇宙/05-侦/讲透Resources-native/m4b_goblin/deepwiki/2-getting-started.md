<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 2 Getting Started · fetched 2026-11-16 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [src/lib.rs](src/lib.rs)

</details>



This page guides you through adding goblin to your project, selecting the appropriate feature flags for your use case, and performing your first binary parse. It covers the basic installation process, the feature flag system, and the unified `Object::parse` entry point for format detection and parsing.

For detailed information about the core architecture and abstractions, see [Core Architecture](#3). For format-specific parsing details, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7).

## Installation

Add goblin to your `Cargo.toml` dependencies section:

```toml
[dependencies]
goblin = "0.10"
```

The library requires Rust 1.85.0 or later (Rust 2024 edition).

**Sources:** [Cargo.toml:1-30](), [README.md:23-30]()

## Understanding Feature Flags

Goblin uses a sophisticated feature flag system to enable compilation for dramatically different environments. The library has three capability layers and multiple format-specific flags that can be independently selected.

### Capability Layers

| Layer | Description | Enables |
|-------|-------------|---------|
| Base (no features) | `no_std` compatible | `#[repr(C)]` struct definitions, constants only |
| `alloc` | Heap allocation support | Collections, parsing functions, `Vec`/`String` types |
| `std` | Standard library support | File I/O, `Error` trait, convenience APIs |

### Format-Specific Features

| Feature | Description | Dependencies |
|---------|-------------|--------------|
| `elf32` | 32-bit ELF parsing | None (works with base layer) |
| `elf64` | 64-bit ELF parsing | None (works with base layer) |
| `mach32` | 32-bit Mach-O parsing | `alloc`, `endian_fd`, `archive` |
| `mach64` | 64-bit Mach-O parsing | `alloc`, `endian_fd`, `archive` |
| `pe32` | 32-bit PE parsing | `alloc`, `endian_fd` |
| `pe64` | 64-bit PE parsing | `alloc`, `endian_fd` |
| `te` | Terse Executable (TE) parsing | `alloc`, `endian_fd` |
| `archive` | Unix archive parsing | `alloc` |
| `endian_fd` | Foreign endianness support | `alloc` |

### Default Features

The default feature set includes all formats and capabilities:

```toml
default = ["std", "elf32", "elf64", "mach32", "mach64", 
           "pe32", "pe64", "te", "archive", "endian_fd"]
```

**Sources:** [Cargo.toml:35-59](), [README.md:90-104]()

### Common Feature Configurations

```mermaid
graph TB
    subgraph "Kernel Build"
        K1["no default features"]
        K2["elf64 only"]
        K3["no_std compatible"]
        K1 --> K2
        K2 --> K3
    end
    
    subgraph "Embedded Bootloader"
        E1["no default features"]
        E2["alloc + pe32"]
        E3["Heap but no I/O"]
        E1 --> E2
        E2 --> E3
    end
    
    subgraph "Analysis Tool"
        A1["default features"]
        A2["All formats"]
        A3["std + endian_fd"]
        A1 --> A2
        A2 --> A3
    end
    
    subgraph "Cross-Platform Tool"
        C1["std + endian_fd"]
        C2["elf32 + elf64"]
        C3["pe32 + pe64"]
        C1 --> C2
        C2 --> C3
    end
```

**Diagram: Common Feature Flag Combinations for Different Use Cases**

To disable default features and select only what you need:

```toml
[dependencies]
goblin = { version = "0.10", default-features = false, features = ["elf64"] }
```

**Sources:** [Cargo.toml:35-59](), [README.md:48-73](), [src/lib.rs:63-80]()

## Your First Parse

Goblin provides a unified entry point through `Object::parse()` that automatically detects the binary format and returns the appropriate parsed structure.

### Basic Parsing Example

```rust
use goblin::{Object, error};
use std::fs;

fn main() -> error::Result<()> {
    let buffer = fs::read("/bin/ls")?;
    
    match Object::parse(&buffer)? {
        Object::Elf(elf) => {
            println!("ELF binary with {} sections", elf.section_headers.len());
        },
        Object::PE(pe) => {
            println!("PE binary with {} sections", pe.sections.len());
        },
        Object::Mach(mach) => {
            println!("Mach-O binary");
        },
        Object::Archive(archive) => {
            println!("Archive with {} members", archive.len());
        },
        Object::COFF(coff) => {
            println!("COFF object file");
        },
        Object::TE(te) => {
            println!("TE (Terse Executable)");
        },
        Object::Unknown(magic) => {
            println!("Unknown format with magic: 0x{:x}", magic);
        },
    }
    
    Ok(())
}
```

**Sources:** [src/lib.rs:27-61](), [README.md:48-73]()

### Parsing Pipeline

```mermaid
flowchart LR
    Input["bytes: &[u8]"]
    Parse["Object::parse()"]
    Hint["peek_bytes()"]
    Magic["Read magic bytes<br/>(first 16 bytes)"]
    
    ElfParse["elf::Elf::parse()"]
    PEParse["pe::PE::parse()"]
    MachParse["mach::Mach::parse()"]
    ArchParse["archive::Archive::parse()"]
    COFFParse["pe::Coff::parse()"]
    TEParse["pe::TE::parse()"]
    
    ObjElf["Object::Elf"]
    ObjPE["Object::PE"]
    ObjMach["Object::Mach"]
    ObjArch["Object::Archive"]
    ObjCOFF["Object::COFF"]
    ObjTE["Object::TE"]
    ObjUnk["Object::Unknown"]
    
    Input --> Parse
    Parse --> Hint
    Hint --> Magic
    
    Magic -->|"0x7f 'ELF'"| ElfParse
    Magic -->|"'MZ'"| PEParse
    Magic -->|"'VZ'"| TEParse
    Magic -->|"Machine type"| COFFParse
    Magic -->|"0xfeedface<br/>0xfeedfacf<br/>0xcafebabe"| MachParse
    Magic -->|"'!<arch>'"| ArchParse
    Magic -->|"Other"| ObjUnk
    
    ElfParse --> ObjElf
    PEParse --> ObjPE
    MachParse --> ObjMach
    ArchParse --> ObjArch
    COFFParse --> ObjCOFF
    TEParse --> ObjTE
```

**Diagram: Object::parse() Format Detection and Dispatch Flow**

The parsing process involves:

1. **Format Detection**: `peek_bytes()` examines the first 16 bytes to identify the magic number
2. **Format Dispatch**: Based on the detected format, the appropriate parser is invoked
3. **Object Creation**: The parsed structure is wrapped in the corresponding `Object` enum variant

**Sources:** [src/lib.rs:245-284](), [src/lib.rs:307-324]()

## Understanding Object Variants

The `Object` enum provides a unified interface for all supported binary formats. Each variant contains a format-specific parsed structure.

### Object Enum Variants

```mermaid
graph TB
    Object["Object<'a>"]
    
    ElfVar["Object::Elf(elf::Elf<'a>)"]
    PEVar["Object::PE(pe::PE<'a>)"]
    TEVar["Object::TE(pe::TE<'a>)"]
    COFFVar["Object::COFF(pe::Coff<'a>)"]
    MachVar["Object::Mach(mach::Mach<'a>)"]
    ArchVar["Object::Archive(archive::Archive<'a>)"]
    UnkVar["Object::Unknown(u64)"]
    
    Object --> ElfVar
    Object --> PEVar
    Object --> TEVar
    Object --> COFFVar
    Object --> MachVar
    Object --> ArchVar
    Object --> UnkVar
    
    ElfVar --> ElfDesc["Unix/Linux executables<br/>ELF32/ELF64<br/>Shared libraries, cores"]
    PEVar --> PEDesc["Windows executables<br/>PE32/PE32+<br/>DLLs, EXEs"]
    TEVar --> TEDesc["UEFI firmware<br/>Terse Executable<br/>Compact PE variant"]
    COFFVar --> COFFDesc["Object files<br/>COFF format<br/>Unlinked code"]
    MachVar --> MachDesc["macOS/iOS binaries<br/>Mach-O 32/64<br/>Fat binaries"]
    ArchVar --> ArchDesc["Static libraries<br/>.a archives<br/>Multiple objects"]
    UnkVar --> UnkDesc["Unrecognized format<br/>Magic number value<br/>Raw u64"]
```

**Diagram: Object Enum Variants and Their Formats**

### Variant Details

| Variant | Type | Format | Common Extensions |
|---------|------|--------|-------------------|
| `Object::Elf` | `elf::Elf<'a>` | ELF32/ELF64 | `.so`, `.o`, (none) |
| `Object::PE` | `pe::PE<'a>` | PE32/PE32+ | `.exe`, `.dll`, `.sys` |
| `Object::TE` | `pe::TE<'a>` | Terse Executable | `.efi` |
| `Object::COFF` | `pe::Coff<'a>` | COFF object | `.obj`, `.o` |
| `Object::Mach` | `mach::Mach<'a>` | Mach-O 32/64/Fat | `.dylib`, `.bundle`, (none) |
| `Object::Archive` | `archive::Archive<'a>` | Unix archive | `.a`, `.lib` |
| `Object::Unknown` | `u64` | Unrecognized | N/A |

### Magic Number Detection

```mermaid
graph LR
    Bytes["First 16 bytes"]
    
    Check1{"bytes[0..4]<br/>== 0x7f 'ELF'?"}
    Check2{"bytes[0..8]<br/>== '!<arch>\n'?"}
    Check3{"bytes[0..2]<br/>== 'MZ'?"}
    Check4{"bytes[0..2]<br/>== 'VZ'?"}
    Check5{"bytes[0..4]<br/>Mach magic?"}
    Check6{"bytes[0..2]<br/>COFF machine?"}
    
    HintElf["Hint::Elf"]
    HintArch["Hint::Archive"]
    HintPE["Hint::PE"]
    HintTE["Hint::TE"]
    HintMach["Hint::Mach or<br/>Hint::MachFat"]
    HintCOFF["Hint::COFF"]
    HintUnk["Hint::Unknown"]
    
    Bytes --> Check1
    Check1 -->|Yes| HintElf
    Check1 -->|No| Check2
    Check2 -->|Yes| HintArch
    Check2 -->|No| Check3
    Check3 -->|Yes| HintPE
    Check3 -->|No| Check4
    Check4 -->|Yes| HintTE
    Check4 -->|No| Check5
    Check5 -->|Yes| HintMach
    Check5 -->|No| Check6
    Check6 -->|Yes| HintCOFF
    Check6 -->|No| HintUnk
```

**Diagram: Magic Number Detection Logic in peek_bytes()**

**Sources:** [src/lib.rs:286-324](), [src/lib.rs:245-273]()

## Accessing Parsed Data

Once you have an `Object` variant, you can access format-specific fields and methods.

### Common Access Patterns

```mermaid
graph TB
    subgraph "ELF Access"
        E1["Object::Elf(elf)"]
        E2["elf.header<br/>(file header)"]
        E3["elf.section_headers<br/>(sections)"]
        E4["elf.program_headers<br/>(segments)"]
        E5["elf.syms<br/>(symbols)"]
        E6["elf.dynstrtab<br/>(string table)"]
        E1 --> E2
        E1 --> E3
        E1 --> E4
        E1 --> E5
        E1 --> E6
    end
    
    subgraph "PE Access"
        P1["Object::PE(pe)"]
        P2["pe.header<br/>(headers)"]
        P3["pe.sections<br/>(section table)"]
        P4["pe.imports<br/>(import table)"]
        P5["pe.exports<br/>(export table)"]
        P1 --> P2
        P1 --> P3
        P1 --> P4
        P1 --> P5
    end
    
    subgraph "Mach-O Access"
        M1["Object::Mach(mach)"]
        M2["mach enum:<br/>Fat or Binary"]
        M3["Binary.header<br/>(mach header)"]
        M4["Binary.load_commands<br/>(LC_*)"]
        M5["Binary.segments<br/>(segments)"]
        M1 --> M2
        M2 --> M3
        M2 --> M4
        M2 --> M5
    end
    
    subgraph "Archive Access"
        A1["Object::Archive(archive)"]
        A2["archive.members()<br/>(iterator)"]
        A3["archive.get(name)<br/>(by name)"]
        A4["archive.len()<br/>(member count)"]
        A1 --> A2
        A1 --> A3
        A1 --> A4
    end
```

**Diagram: Common Field Access Patterns for Each Object Variant**

**Sources:** [src/lib.rs:27-61]()

## Error Handling

Goblin uses a `Result` type with a custom `Error` enum for error handling.

```rust
use goblin::error;

fn parse_binary(bytes: &[u8]) -> error::Result<()> {
    let obj = goblin::Object::parse(bytes)?;
    // ... work with obj
    Ok(())
}
```

Common error conditions include:
- Malformed binary structures
- Truncated or incomplete data
- Invalid magic numbers
- Out-of-bounds accesses

For more details on error handling modes (strict vs. permissive), see [Error Handling and Parse Modes](#8).

**Sources:** [src/lib.rs:27-61](), [src/error.rs]() (referenced indirectly)

## Minimal Examples

### Example 1: Detect Binary Format

```rust
use goblin::Object;

fn detect_format(bytes: &[u8]) -> &'static str {
    match Object::parse(bytes) {
        Ok(Object::Elf(_)) => "ELF",
        Ok(Object::PE(_)) => "PE",
        Ok(Object::Mach(_)) => "Mach-O",
        Ok(Object::Archive(_)) => "Archive",
        Ok(Object::COFF(_)) => "COFF",
        Ok(Object::TE(_)) => "TE",
        Ok(Object::Unknown(_)) => "Unknown",
        Err(_) => "Parse Error",
    }
}
```

### Example 2: List ELF Sections

```rust
use goblin::{Object, elf};

fn list_elf_sections(bytes: &[u8]) -> Result<Vec<String>, Box<dyn std::error::Error>> {
    if let Object::Elf(elf) = Object::parse(bytes)? {
        let mut sections = Vec::new();
        for section in &elf.section_headers {
            if let Some(name) = elf.shdr_strtab.get_at(section.sh_name) {
                sections.push(name.to_string());
            }
        }
        Ok(sections)
    } else {
        Err("Not an ELF file".into())
    }
}
```

**Sources:** [src/lib.rs:27-61](), [README.md:48-73]()

## Next Steps

After completing this guide, you should be able to:
- Add goblin to your project with appropriate features
- Parse binary files using `Object::parse()`
- Match on `Object` variants to access format-specific data

To learn more:

- **Core Architecture**: See [Core Architecture](#3) for details on `Container`, `Ctx`, and the scroll integration
- **Format-Specific Parsing**: See [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), or [Archive Format Support](#7)
- **Advanced Configuration**: See [Feature Flags and no_std Support](#9.1) for embedded/kernel use cases
- **Cross-Platform Analysis**: See [Cross-Platform Binary Analysis](#9.2) for foreign endianness handling
- **Practical Examples**: See [Examples and Usage Patterns](#10) for complete example programs

**Sources:** [README.md:1-336](), [src/lib.rs:1-397](), [Cargo.toml:1-67]()

---

