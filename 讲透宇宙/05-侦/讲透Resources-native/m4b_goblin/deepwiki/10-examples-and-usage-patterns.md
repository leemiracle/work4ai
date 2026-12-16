<!-- source: DeepWiki mcp.deepwiki.com · repo m4b/goblin · page 10 Examples and Usage Patterns · fetched 2026-11-16 -->

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Cargo.toml](Cargo.toml)
- [LICENSE](LICENSE)
- [Makefile](Makefile)
- [README.md](README.md)
- [examples/dyldinfo.rs](examples/dyldinfo.rs)
- [examples/lipo.rs](examples/lipo.rs)
- [src/lib.rs](src/lib.rs)
- [tests/archive.rs](tests/archive.rs)
- [tests/compare_dyldinfos.rs](tests/compare_dyldinfos.rs)
- [tests/macho.rs](tests/macho.rs)

</details>



This page provides practical examples and common usage patterns for the goblin binary parsing library. It demonstrates how to parse different binary formats, extract metadata, and use the included example programs. For architectural details about the parsing infrastructure, see [Core Architecture](#3). For format-specific parsing capabilities, see [ELF Format Support](#4), [PE Format Support](#5), [Mach-O Format Support](#6), and [Archive Format Support](#7).

## Basic Parsing Patterns

### Unified Format Detection and Parsing

The most common pattern uses `Object::parse` for automatic format detection:

```rust
use goblin::Object;
use std::fs;

fn parse_any_binary(path: &str) -> goblin::error::Result<()> {
    let buffer = fs::read(path)?;
    match Object::parse(&buffer)? {
        Object::Elf(elf) => {
            println!("ELF binary with {} sections", elf.section_headers.len());
        }
        Object::PE(pe) => {
            println!("PE binary with {} sections", pe.sections.len());
        }
        Object::Mach(mach) => {
            println!("Mach-O binary");
        }
        Object::Archive(archive) => {
            println!("Archive with {} members", archive.len());
        }
        Object::COFF(coff) => {
            println!("COFF object file");
        }
        Object::TE(te) => {
            println!("TE binary");
        }
        Object::Unknown(magic) => {
            println!("Unknown format with magic: {:#x}", magic);
        }
    }
    Ok(())
}
```

**Sources:** [src/lib.rs:308-324](), [src/lib.rs:27-61]()

### Parsing Flow Diagram

```mermaid
flowchart TB
    Bytes["Raw Bytes<br/>&[u8]"]
    Peek["peek_bytes()<br/>Examine Magic"]
    Hint["Hint enum<br/>Elf/PE/Mach/Archive"]
    Parse["Object::parse()"]
    
    subgraph "Format Dispatch"
        ElfParse["Elf::parse()"]
        PeParse["PE::parse()"]
        MachParse["Mach::parse()"]
        ArchParse["Archive::parse()"]
    end
    
    subgraph "Parsed Objects"
        ElfObj["Object::Elf"]
        PeObj["Object::PE"]
        MachObj["Object::Mach"]
        ArchObj["Object::Archive"]
    end
    
    Bytes --> Peek
    Peek --> Hint
    Hint --> Parse
    Parse --> ElfParse
    Parse --> PeParse
    Parse --> MachParse
    Parse --> ArchParse
    ElfParse --> ElfObj
    PeParse --> PeObj
    MachParse --> MachObj
    ArchParse --> ArchObj
```

**Sources:** [src/lib.rs:248-273](), [src/lib.rs:308-324]()

### Format-Specific Parsing

For performance-critical code or known formats, parse directly:

```rust
use goblin::elf::Elf;
use goblin::pe::PE;
use goblin::mach::Mach;

// ELF parsing
let elf = Elf::parse(&bytes)?;

// PE parsing
let pe = PE::parse(&bytes)?;

// Mach-O parsing (handles both single and fat binaries)
let mach = Mach::parse(&bytes)?;
```

**Sources:** [src/lib.rs:308-324]()

## ELF Examples

### Symbol Lookup Pattern

```mermaid
flowchart LR
    Elf["elf::Elf struct"]
    Dynsyms["elf.dynsyms<br/>Dynamic Symbols"]
    Syms["elf.syms<br/>Static Symbols"]
    Strtab["elf.strtab<br/>String Table"]
    
    Lookup["Symbol Lookup"]
    Name["Symbol Name"]
    
    Elf --> Dynsyms
    Elf --> Syms
    Elf --> Strtab
    Dynsyms --> Lookup
    Syms --> Lookup
    Strtab --> Name
    Lookup --> Name
```

Practical symbol lookup example:

```rust
use goblin::elf::Elf;

fn find_symbol(bytes: &[u8], name: &str) -> Option<u64> {
    let elf = Elf::parse(bytes).ok()?;
    
    // Search dynamic symbols first
    for sym in &elf.dynsyms {
        if let Some(sym_name) = elf.dynstrtab.get_at(sym.st_name) {
            if sym_name == name {
                return Some(sym.st_value);
            }
        }
    }
    
    // Then search static symbols
    for sym in &elf.syms {
        if let Some(sym_name) = elf.strtab.get_at(sym.st_name) {
            if sym_name == name {
                return Some(sym.st_value);
            }
        }
    }
    
    None
}
```

**Sources:** [src/lib.rs:27-61]()

### Extracting Dynamic Dependencies

```rust
use goblin::elf::Elf;

fn list_dependencies(bytes: &[u8]) -> Vec<String> {
    let elf = Elf::parse(bytes).expect("parse ELF");
    
    // Access the dynamic section's library list
    elf.libraries
        .iter()
        .map(|s| s.to_string())
        .collect()
}
```

The `libraries` field contains parsed `DT_NEEDED` entries from the dynamic section.

**Sources:** [src/lib.rs:27-61]()

### Section Iteration Pattern

```rust
use goblin::elf::Elf;

fn analyze_sections(bytes: &[u8]) {
    let elf = Elf::parse(bytes).expect("parse ELF");
    
    for section in &elf.section_headers {
        if let Some(name) = elf.shdr_strtab.get_at(section.sh_name) {
            println!("Section: {} at offset {:#x}, size {:#x}", 
                     name, section.sh_offset, section.sh_size);
        }
    }
}
```

**Sources:** [src/lib.rs:27-61]()

## PE Examples

### Import Analysis Pattern

```mermaid
flowchart TB
    PE["pe::PE struct"]
    Imports["pe.imports<br/>Vec&lt;Import&gt;"]
    
    subgraph "Import Entry"
        Name["import.name<br/>Symbol Name"]
        Dll["import.dll<br/>Library Name"]
        Offset["import.offset<br/>IAT Offset"]
        RVA["import.rva<br/>Virtual Address"]
    end
    
    PE --> Imports
    Imports --> Name
    Imports --> Dll
    Imports --> Offset
    Imports --> RVA
```

Extracting imports:

```rust
use goblin::pe::PE;

fn list_imports(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    for import in &pe.imports {
        println!("  {} from {}", import.name, import.dll);
    }
}
```

**Sources:** [src/lib.rs:27-61]()

### Export Analysis Pattern

```rust
use goblin::pe::PE;

fn list_exports(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    for export in &pe.exports {
        if let Some(name) = export.name {
            println!("  {} @ {:#x}", name, export.rva);
        } else {
            println!("  Ordinal {} @ {:#x}", export.ordinal, export.rva);
        }
    }
}
```

Export entries may have names or be ordinal-only. Forwarder exports redirect to another DLL.

**Sources:** [src/lib.rs:27-61]()

### Section and Data Directory Access

```rust
use goblin::pe::PE;

fn analyze_pe_structure(bytes: &[u8]) {
    let pe = PE::parse(bytes).expect("parse PE");
    
    // Iterate sections
    for section in &pe.sections {
        let name = String::from_utf8_lossy(&section.name);
        println!("Section: {} size={:#x} rva={:#x}",
                 name, section.size_of_raw_data, section.virtual_address);
    }
    
    // Check if 64-bit
    let is_64 = pe.is_64;
    println!("PE32+ (64-bit): {}", is_64);
}
```

**Sources:** [src/lib.rs:27-61]()

## Mach-O Examples

### Fat Binary Architecture Selection

```mermaid
flowchart TB
    MachParse["Mach::parse()"]
    
    subgraph "Parse Result"
        Fat["Mach::Fat<br/>MultiArch"]
        Binary["Mach::Binary<br/>MachO"]
    end
    
    subgraph "Fat Binary Processing"
        Iterate["iterate arches"]
        Select["select by cputype"]
        Extract["extract bytes"]
    end
    
    MachParse --> Fat
    MachParse --> Binary
    Fat --> Iterate
    Iterate --> Select
    Select --> Extract
```

Handling fat binaries:

```rust
use goblin::mach::{Mach, SingleArch};

fn extract_arch(bytes: &[u8], cputype: u32) -> Option<Vec<u8>> {
    match Mach::parse(bytes).ok()? {
        Mach::Binary(_) => {
            // Already single-arch
            Some(bytes.to_vec())
        }
        Mach::Fat(multi) => {
            // Find matching architecture
            for arch_result in multi.into_iter() {
                if let Ok(SingleArch::MachO(macho)) = arch_result {
                    if macho.header.cputype == cputype {
                        let start = arch_result.offset() as usize;
                        let size = arch_result.size() as usize;
                        return Some(bytes[start..start+size].to_vec());
                    }
                }
            }
            None
        }
    }
}
```

**Sources:** [examples/lipo.rs:42-68]()

### Import and Export Extraction

```rust
use goblin::mach::MachO;

fn analyze_macho_imports(macho: &MachO) {
    if let Ok(imports) = macho.imports() {
        for import in imports {
            println!("  Import: {} from {} @ {:#x}",
                     import.name,
                     import.dylib,
                     import.address);
            
            if import.is_lazy {
                println!("    (lazy bind)");
            }
            if import.is_weak {
                println!("    (weak import)");
            }
        }
    }
}
```

**Sources:** [examples/dyldinfo.rs:36-67](), [examples/dyldinfo.rs:69-98]()

### Library Dependencies

```rust
use goblin::mach::MachO;

fn list_macho_libraries(macho: &MachO) -> Vec<String> {
    macho.libs
        .iter()
        .map(|s| s.to_string())
        .collect()
}
```

The `libs` field contains all `LC_LOAD_DYLIB` and related load commands.

**Sources:** [examples/dyldinfo.rs:28-34]()

## Archive Examples

### Member Extraction Pattern

```mermaid
flowchart LR
    Archive["archive::Archive"]
    Members["archive.members()<br/>Vec&lt;&str&gt;"]
    
    subgraph "Access Methods"
        GetName["get(name)<br/>by name"]
        GetIndex["get_at(index)<br/>by index"]
        Extract["extract(name, bytes)"]
    end
    
    Result["Member<br/>name, offset, size"]
    
    Archive --> Members
    Archive --> GetName
    Archive --> GetIndex
    Archive --> Extract
    GetName --> Result
    GetIndex --> Result
```

Extracting archive members:

```rust
use goblin::archive::Archive;

fn extract_member(bytes: &[u8], member_name: &str) -> Option<Vec<u8>> {
    let archive = Archive::parse(bytes).ok()?;
    
    // Get member metadata
    let member = archive.get(member_name)?;
    
    // Extract the member's bytes
    archive.extract(member_name, bytes).ok()
}
```

**Sources:** [tests/archive.rs:38-55]()

### Symbol Index Lookup

```rust
use goblin::archive::Archive;

fn find_symbol_in_archive(bytes: &[u8], symbol: &str) -> Option<String> {
    let archive = Archive::parse(bytes).ok()?;
    
    // Use the symbol index to find which member defines this symbol
    archive.member_of_symbol(symbol)
        .map(|s| s.to_string())
}
```

The symbol index (if present) maps symbol names to archive member names.

**Sources:** [tests/archive.rs:38-55]()

### Archive Summary

```rust
use goblin::archive::Archive;

fn summarize_archive(bytes: &[u8]) {
    let archive = Archive::parse(bytes).expect("parse archive");
    
    // Get detailed summary with symbols per member
    for (member_name, member_index, symbols) in archive.summarize() {
        println!("Member: {} (index {})", member_name, member_index);
        println!("  Symbols: {}", symbols.len());
        for symbol in symbols {
            println!("    - {}", symbol);
        }
    }
}
```

**Sources:** [tests/archive.rs:68-109]()

## Example Programs

### rdr: Universal Binary Reader

The `rdr` example provides a simple binary information dumper:

```bash
cargo run --example rdr -- /bin/ls
```

This demonstrates the basic `Object::parse` pattern and pretty-printing the resulting structure.

**Sources:** [Makefile:22-23]()

### dyldinfo: Mach-O Import Analyzer

```mermaid
flowchart TB
    Input["Binary File"]
    Parse["Mach::parse()"]
    
    subgraph "Fat Binary Path"
        Fat["Mach::Fat"]
        ArchSelect["-arch flag<br/>select architecture"]
        SingleMach["MachO"]
    end
    
    subgraph "Direct Path"
        Direct["Mach::Binary<br/>MachO"]
    end
    
    subgraph "Analysis"
        Sections["collect sections<br/>sort by address"]
        Imports["macho.imports()"]
        Filter["filter by is_lazy"]
        Display["format output"]
    end
    
    Input --> Parse
    Parse --> Fat
    Parse --> Direct
    Fat --> ArchSelect
    ArchSelect --> SingleMach
    Direct --> Sections
    SingleMach --> Sections
    Sections --> Imports
    Imports --> Filter
    Filter --> Display
```

The `dyldinfo` example mimics Apple's dyldinfo tool:

```bash
cargo run --example dyldinfo -- -bind -lazy_bind /usr/bin/clang
cargo run --example dyldinfo -- -arch x86_64 -bind /path/to/fat/binary
```

Key implementation details:

| Function | Purpose | Location |
|----------|---------|----------|
| `print_binds()` | Format non-lazy bind information | [examples/dyldinfo.rs:36-67]() |
| `print_lazy_binds()` | Format lazy bind information | [examples/dyldinfo.rs:69-98]() |
| `print()` | Main analysis orchestrator | [examples/dyldinfo.rs:100-117]() |
| `print_multi_arch()` | Handle fat binary architecture selection | [examples/dyldinfo.rs:119-158]() |

The program demonstrates:
- Fat binary architecture selection via CPU type matching
- Section-based address resolution for imports
- Filtering imports by lazy binding status
- Matching goblin output to Apple's dyldinfo format

**Sources:** [examples/dyldinfo.rs:1-215](), [tests/compare_dyldinfos.rs:13-52]()

### lipo: Fat Binary Extractor

The `lipo` example extracts architectures from fat binaries:

```bash
cargo run --example lipo -- -m64 /path/to/fat/binary
```

Implementation pattern:

```rust
// From lipo.rs
match mach::Mach::parse(&buffer) {
    Ok(Mach::Fat(fat)) => {
        for (i, arch) in fat.iter_arches().enumerate() {
            let arch = arch.unwrap();
            if arch.is_64() && m64 {
                let bytes = &buffer[arch.offset as usize..][..arch.size as usize];
                // Write extracted binary...
            }
        }
    }
    Ok(Mach::Binary(_)) => {
        println!("Already a single arch binary");
    }
    // ...
}
```

**Sources:** [examples/lipo.rs:16-70]()

## Common Patterns

### Type Punning (32/64-bit Generic Code)

Goblin supports writing code once that works across architectures:

```mermaid
flowchart TB
    Generic["Generic Function"]
    
    subgraph "Architecture Detection"
        Ctx["container::Ctx<br/>Container + Endian"]
        Is64["ctx.is_big()"]
    end
    
    subgraph "Unified Types"
        Sym["elf::Sym<br/>(u64-based)"]
        Reloc["elf::Reloc<br/>(u64-based)"]
        Dyn["elf::Dyn<br/>(u64-based)"]
    end
    
    subgraph "Raw Types"
        Sym32["sym32::Sym<br/>repr(C)"]
        Sym64["sym64::Sym<br/>repr(C)"]
    end
    
    Generic --> Ctx
    Ctx --> Is64
    Is64 --> Sym32
    Is64 --> Sym64
    Sym32 --> Sym
    Sym64 --> Sym
```

The README mentions "Type punning. Define a function once on a type, but have it work on 32 or 64-bit variants."

**Sources:** [README.md:52-53](), [src/lib.rs:336-367]()

### Zero-Copy Parsing with Scroll

Goblin uses the `scroll` crate for zero-copy parsing:

```rust
use scroll::Pread;

// Direct struct reading with zero copies
let header: elf::Header = bytes.pread_with(0, ctx)?;

// Efficient iteration without allocation
for i in 0..count {
    let sym: elf::sym::Sym = bytes.pread_with(offset, ctx)?;
    offset += ctx.size();
    // Process sym...
}
```

This pattern is used throughout goblin for performance-critical parsing.

**Sources:** [README.md:35-36](), [src/lib.rs:116-206]()

### Feature Flag Configurations

```mermaid
flowchart TB
    subgraph "Use Case Examples"
        Kernel["Kernel/Bootloader<br/>no_std + elf64"]
        Embedded["Embedded<br/>no_std + alloc + elf32"]
        Analysis["Binary Analysis<br/>std + all formats + endian_fd"]
    end
    
    subgraph "Feature Layers"
        Base["Base<br/>repr(C) structs + constants"]
        Alloc["+ alloc<br/>parsing functions"]
        Std["+ std<br/>File I/O, Error trait"]
        EndianFD["+ endian_fd<br/>foreign endianness"]
    end
    
    subgraph "Format Features"
        Formats["elf32, elf64<br/>mach32, mach64<br/>pe32, pe64, te<br/>archive"]
    end
    
    Kernel --> Base
    Kernel --> Formats
    Embedded --> Alloc
    Embedded --> Formats
    Analysis --> Std
    Analysis --> EndianFD
    Analysis --> Formats
```

Example configurations from the Makefile:

| Configuration | Features | Use Case |
|--------------|----------|----------|
| Kernel | `--no-default-features --features="elf64"` | OS kernels, bootloaders |
| Embedded | `--no-default-features --features="elf32 alloc"` | Embedded binary loaders |
| Cross-platform | `--features="endian_fd std"` | Binary analysis tools |
| Minimal PE | `--no-default-features --features="pe32 std"` | Windows-only tools |

**Sources:** [Makefile:26-50](), [Cargo.toml:35-59](), [README.md:90-104]()

### Permissive Parsing for Malformed Binaries

For malware analysis or corrupted files, use permissive mode:

```rust
use goblin::pe::{PE, options::ParseOptions};

fn parse_permissive(bytes: &[u8]) -> goblin::error::Result<PE> {
    let opts = ParseOptions {
        parse_attribute_certificates: false,
        // Permissive mode continues on errors
        resolve_rvas: false,
    };
    
    PE::parse_with_opts(bytes, &opts)
}
```

Permissive mode logs warnings but continues parsing when encountering malformed structures.

**Sources:** [CHANGELOG.md:18-20]()

### Error Handling Pattern

```rust
use goblin::error::{Error, Result};

fn safe_parse(bytes: &[u8]) -> Result<()> {
    match Object::parse(bytes) {
        Ok(Object::Elf(elf)) => {
            // Process ELF...
            Ok(())
        }
        Ok(_) => {
            Err(Error::Malformed("Expected ELF binary".to_string()))
        }
        Err(e) => {
            eprintln!("Parse error: {}", e);
            Err(e)
        }
    }
}
```

The `Error` enum provides detailed error information including malformed data, IO errors, and scroll parsing errors.

**Sources:** [src/lib.rs:308-324]()

## Build Configuration Matrix

The test suite validates multiple feature combinations:

```mermaid
flowchart LR
    subgraph "API Test Matrix"
        Test1["no features<br/>no_std base"]
        Test2["alloc only"]
        Test3["std only"]
        Test4["endian_fd"]
        Test5["elf32 + elf64"]
        Test6["mach64"]
        Test7["pe32 + pe64"]
        Test8["archive"]
    end
    
    subgraph "Validation"
        Build["cargo build<br/>--no-default-features"]
        Compile["Compilation Test"]
    end
    
    Test1 --> Build
    Test2 --> Build
    Test3 --> Build
    Test4 --> Build
    Test5 --> Build
    Test6 --> Build
    Test7 --> Build
    Test8 --> Build
    Build --> Compile
```

The `make api` target validates all feature combinations compile correctly:

**Sources:** [Makefile:25-50](), [.github/workflows/main.yml:54-60]()