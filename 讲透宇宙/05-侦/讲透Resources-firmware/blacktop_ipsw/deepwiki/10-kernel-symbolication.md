<!-- source: DeepWiki mcp.deepwiki.com · repo blacktop/ipsw · page 10 Kernel Symbolication · fetched 2026-11-16 -->

# Kernel Symbolication

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/ipsw/cmd/dyld/dyld_objc.go](cmd/ipsw/cmd/dyld/dyld_objc.go)
- [cmd/ipsw/cmd/dyld/dyld_swift.go](cmd/ipsw/cmd/dyld/dyld_swift.go)
- [cmd/ipsw/cmd/kernel/kernel_symbolicate.go](cmd/ipsw/cmd/kernel/kernel_symbolicate.go)
- [cmd/ipsw/cmd/kernel/kernel_symbolicate_test.go](cmd/ipsw/cmd/kernel/kernel_symbolicate_test.go)
- [cmd/ipsw/cmd/kernel/kernel_syscall.go](cmd/ipsw/cmd/kernel/kernel_syscall.go)
- [pkg/signature/signature.go](pkg/signature/signature.go)
- [pkg/signature/symbolicator.go](pkg/signature/symbolicator.go)
- [www/blog/2024-08-12-kernel-symbolication/ida_load.webp](www/blog/2024-08-12-kernel-symbolication/ida_load.webp)
- [www/blog/2024-08-12-kernel-symbolication/index.md](www/blog/2024-08-12-kernel-symbolication/index.md)
- [www/blog/2024-08-12-kernel-symbolication/kernel-symbolication.webp](www/blog/2024-08-12-kernel-symbolication/kernel-symbolication.webp)
- [www/blog/2026-04-12-sandbox-architecture/index.md](www/blog/2026-04-12-sandbox-architecture/index.md)
- [www/blog/authors.yml](www/blog/authors.yml)
- [www/blog/tags.yml](www/blog/tags.yml)

</details>



Kernel symbolication is the process of recovering function names and symbols from stripped iOS and macOS kernelcaches. This page covers the high-level architecture of the multi-stage symbolication pipeline that combines signature-based pattern matching, built-in symbol table extraction, and C++ runtime analysis to build a comprehensive symbol map. For crash log integration, see [Crash Log Symbolication](#9).

---

## Symbolication Architecture

The kernel symbolication system employs several complementary techniques coordinated across multiple packages to recover symbols from stripped kernelcaches.

Title: "Kernel Symbolication Pipeline Architecture"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        InputSystem["Kernelcache and Signature Engines"]
        AnalysisSystem["Disassembly and Pattern Matching"]
        OutputSystem["Persistent Symbol Maps"]
    end
    
    subgraph "CodeEntitySpace"
        KC["pkg/signature/signature.go"]
        SIG["signature.Symbolicator"]
        DIS["disass.MachoDisass"]
        MAP["signature.SymbolMap"]
        CMD["cmd/ipsw/cmd/kernel/kernel_symbolicate.go"]
    end
    
    InputSystem --> KC
    InputSystem --> SIG
    AnalysisSystem --> DIS
    OutputSystem --> MAP
    OutputSystem --> CMD
    
    KC --> DIS
    DIS --> MAP
    MAP --> CMD
```
Sources: [pkg/signature/signature.go:109-229](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:136-164]()

**Symbol Discovery Pipeline**

The system processes a kernelcache through multiple discovery stages. The signature engine uses anchor strings and cross-reference analysis via `NewMachoDisass` [pkg/signature/signature.go:121-125](), while built-in table extraction leverages kernel data structures. The `symbolicateWithStats` method orchestrates the application of signatures to populate a `SymbolMap` [pkg/signature/signature.go:109-229](). Accuracy can be validated against DWARF data from Kernel Development Kits (KDKs) using `matchKernelTestSymbol` [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:146-162]().

Sources: [pkg/signature/signature.go:109-229](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:136-162]()

---

## Symbol Map Management

The `SymbolMap` type is a fundamental data structure mapping virtual memory addresses to symbol names, providing the core interface for accumulating and querying discovered symbols.

Title: "SymbolMap Entity Relationships"
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Storage["Symbol Map Storage"]
        Resolution["Address Resolution"]
    end
    
    subgraph "CodeEntitySpace"
        MAP["signature.SymbolMap"]
        ADD["signature.SymbolMap.Add"]
        NEAR["signature.SymbolMap.Nearest"]
        LOAD["signature.SymbolMap.LoadJSON"]
        STAT["signature.SymbolMap.symbolicateWithStats"]
    end
    
    Storage --> MAP
    MAP --> ADD
    MAP --> NEAR
    MAP --> LOAD
    Resolution --> STAT
    STAT --> ADD
```
Sources: [pkg/signature/signature.go:49-95](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:111-126]()

**SymbolMap Architecture**

The `SymbolMap` enforces address uniqueness while allowing special-case duplicates [pkg/signature/signature.go:67-75](). The `Add()` method validates that addresses do not have conflicting symbols to ensure data integrity during multi-engine analysis [pkg/signature/signature.go:66-75](). For large-scale persistence, symbols can be loaded from and saved to JSON files [pkg/signature/signature.go:55-64](). The `Nearest()` function allows resolving addresses to the closest preceding symbol, providing function offset resolution [pkg/signature/signature.go:88-95]().

Sources: [pkg/signature/signature.go:49-95](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:111-126]()

---

## Discovery Modules

### Signature-Based Symbol Discovery
This module uses JSON definition files containing anchor strings and call graph patterns to identify functions. Each signature specifies unique strings referenced by a target function and optionally its callers in a `Backtrace` [pkg/signature/symbolicator.go:30-31](). It uses a `MachoDisass` engine to perform `Triage()` on the text section [pkg/signature/signature.go:121-132](). 

For details, see [Signature-Based Symbol Discovery](#10.1).

Sources: [pkg/signature/signature.go:121-132](), [pkg/signature/symbolicator.go:17-35]()

### Built-in Symbol Extraction
The kernelcache contains internal symbol tables that can be parsed directly. `ipsw` extracts data from BSD syscall tables, Mach trap tables, and identifies Mach Interface Generator (MIG) subsystems [cmd/ipsw/cmd/kernel/kernel_syscall.go:77-80](). For modern kernels, the system can also build symbol maps by extracting structural components from the kernel binary.

For details, see [Built-in Symbol Extraction](#10.2).

Sources: [cmd/ipsw/cmd/kernel/kernel_syscall.go:77-80]()

### C++ Runtime Symbol Recovery
Modern kernels contain extensive IOKit C++ code. The system recovers class names and virtual table symbols by searching for metaclass and vtable patterns, alongside constructor pattern matching. The signature engine includes specialized logic for processing backtraces of discovered symbols to identify caller functions [pkg/signature/signature.go:167-199](). This also covers `pacx` analysis for PAC cross-reference recovery in vtables.

For details, see [C++ Runtime Symbol Recovery](#10.3).

Sources: [pkg/signature/signature.go:167-199]()

### Kernel Version and Metadata Extraction
The system parses Darwin kernel version strings and LLVM version metadata. It identifies specific kernel structures like KEXT management data, CTF type information, IOKit external method tables, and kalloc type scanning.

For details, see [Kernel Version and Metadata Extraction](#10.4).

Sources: [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:73-87]()

---

## Command-Line Interface

The `ipsw kernel symbolicate` command provides the primary interface for kernel symbol recovery [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:73-83]().

### Basic Usage

```bash
# Symbolicate a kernelcache using signatures and write the map to JSON
❯ ipsw kernel symbolicate --signatures /path/to/sigs --json kernelcache.release.iPhone18,1

# Look up the nearest symbol for an address directly from a kernelcache
❯ ipsw kernel symbolicate --signatures /path/to/sigs --lookup 0xfffffe000aecb258 kernelcache.release.iPhone18,1

# Look up the nearest symbol using a previously generated symbol map
❯ ipsw kernel symbolicate --lookup 0xfffffe000aecb258 kernelcache.release.iPhone18,1.symbols.json
```

Sources: [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:77-84]()

### Output Formats

| Format | Flag | Description | File Extension |
| :--- | :--- | :--- | :--- |
| **JSON** | `--json` | Serializes the `SymbolMap` as a JSON object [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:130-134]() | `.symbols.json` |
| **Flat** | `--flat` | Outputs one symbol per line: `address symbol` [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:49]() | `.syms` |

Sources: [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:49-50](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:130-134]()

---

## Related Systems

- **[Crash Log Symbolication](#9)**: Uses recovered symbols to resolve panic frames and instruction peeking.
- **[Mach-O Binary Analysis](#11)**: Provides the underlying disassembly and Mach-O parsing engines [pkg/signature/signature.go:121-125]().
- **[Extraction and Decryption System](#6)**: Handles initial kernelcache extraction and decompression.
- **Symbol Server Integration**: The `ipswd` daemon can serve these symbols via a REST API, allowing queries against remote symbol databases.

Sources: [pkg/signature/signature.go:121-125](), [cmd/ipsw/cmd/kernel/kernel_symbolicate.go:46-70]()

---

