<!-- source: DeepWiki mcp.deepwiki.com · repo B2R2-org/B2R2 · page 3 Front-End: Binary Parsing and Lifting · fetched 2026-11-16 -->

# Front-End: Binary Parsing and Lifting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AUTHORS.md](AUTHORS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [Directory.Build.props](Directory.Build.props)
- [README.md](README.md)
- [docs/favicon.ico](docs/favicon.ico)
- [scripts/genOpcode.fsx](scripts/genOpcode.fsx)
- [scripts/intelVEXOpCodes.fsx](scripts/intelVEXOpCodes.fsx)
- [src/FrontEnd/Intel/IntelSupportedOpcodes.txt](src/FrontEnd/Intel/IntelSupportedOpcodes.txt)

</details>



## Purpose and Scope

This page documents B2R2's Front-End layer, which provides the foundation for binary analysis by parsing executable file formats and lifting machine instructions into an intermediate representation. The Front-End is responsible for:

- Parsing binary file formats (ELF, PE, Mach-O, WebAssembly) into structured metadata
- Disassembling machine code from multiple CPU architectures
- Lifting native instructions to BinIR (LowUIR), B2R2's intermediate representation
- Providing unified access to binary contents via the `BinHandle` abstraction

For information about BinIR and the intermediate representation types, see [BinIR: Intermediate Representation](#2.4). For analysis capabilities built on top of the Front-End, see [Middle-End: Analysis Components](#4). For command-line tools that utilize the Front-End, see [Rear-End: Tools and Utilities](#5).

---

## Core Front-End Architecture

The Front-End is organized around three primary abstractions that work together to provide unified access to binaries across different file formats and CPU architectures.

```mermaid
graph TB
    subgraph "User Entry Points"
        BH[BinHandle]
        LU[LiftingUnit]
    end
    
    subgraph "File Format Layer"
        BP[BinFile Parsers]
        ELF[ELFFileInfo]
        PE[PEFileInfo]
        MACHO[MachFileInfo]
        WASM[WasmFileInfo]
        
        BP --> ELF
        BP --> PE
        BP --> MACHO
        BP --> WASM
    end
    
    subgraph "Architecture Layer"
        ISA[ISA Type]
        ARCH[Architecture Enum]
        PARSERS[Instruction Parsers]
        LIFTERS[Instruction Lifters]
        
        ISA --> ARCH
        ISA --> PARSERS
        ISA --> LIFTERS
    end
    
    subgraph "Output"
        INS[Instruction]
        LOWUIR[LowUIR Statements]
    end
    
    BH --> BP
    BH --> ISA
    BH --> LU
    LU --> PARSERS
    LU --> LIFTERS
    PARSERS --> INS
    LIFTERS --> LOWUIR
```

**Sources:** [README.md:50-54](), Diagram 1 from system architecture

### BinHandle: Unified Binary Interface

`BinHandle` serves as the primary entry point for interacting with binaries. It abstracts away differences between file formats and provides consistent APIs for accessing binary contents, metadata, and instruction lifting capabilities.

**Key responsibilities:**
- Loading binary files from disk or byte arrays
- Exposing file format metadata (headers, sections, symbols, relocations)
- Creating `LiftingUnit` instances for instruction parsing/lifting
- Managing ISA (Instruction Set Architecture) information
- Providing address translation and memory access methods

**Sources:** [README.md:258-266](), Diagram 1 from system architecture

### ISA Type: Architecture Specification

The `ISA` type encapsulates all architecture-specific information required for parsing and lifting instructions. It is consumed by all architecture-specific components.

| Property | Type | Description |
|----------|------|-------------|
| Architecture | `Architecture` enum | CPU architecture (Intel, ARM, MIPS, EVM, etc.) |
| Endianness | `Endian` enum | Little or Big endian |
| WordSize | `WordSize` enum | Native word size (8/16/32/64/256 bits) |

The `ISA` type provides active patterns for architecture matching, enabling convenient architecture-specific code paths:

```fsharp
match isa with
| IntelArch -> (* Intel-specific logic *)
| ARMArch -> (* ARM-specific logic *)
| _ -> (* Generic logic *)
```

**Sources:** [README.md:260](), Diagram 5 from system architecture

### LiftingUnit: Instruction Processing Pipeline

`LiftingUnit` provides methods for parsing and lifting individual instructions. It is created by `BinHandle` and configured for the binary's specific ISA.

**Primary methods:**
- `ParseInstruction(addr)`: Parse a single instruction at the given address
- `LiftInstruction(ins)`: Lift an `Instruction` to LowUIR statements
- `ParseAndLift(addr)`: Combined parse and lift operation

**Sources:** [README.md:263-265](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557]()

---

## Binary File Format Support

B2R2 supports four major executable file formats through format-specific parser implementations. Each parser extracts metadata including headers, sections, segments, symbols, and relocations.

```mermaid
graph LR
    subgraph "Format Parsers"
        ELFP["ELFFileInfo<br/>(ELF32/ELF64)"]
        PEP["PEFileInfo<br/>(PE32/PE32+)"]
        MACHOP["MachFileInfo<br/>(Mach-O 32/64)"]
        WASMP["WasmFileInfo"]
    end
    
    subgraph "Metadata Extracted"
        HEADERS["Headers<br/>(Entry point, flags, etc.)"]
        SECTIONS["Sections<br/>(Code, data, BSS, etc.)"]
        SYMBOLS["Symbols<br/>(Functions, globals)"]
        RELOCS["Relocations<br/>(Dynamic linking info)"]
        EXFRAME["Exception Frames<br/>(Unwinding info)"]
    end
    
    ELFP --> HEADERS
    PEP --> HEADERS
    MACHOP --> HEADERS
    WASMP --> HEADERS
    
    ELFP --> SECTIONS
    PEP --> SECTIONS
    MACHOP --> SECTIONS
    WASMP --> SECTIONS
    
    ELFP --> SYMBOLS
    PEP --> SYMBOLS
    MACHOP --> SYMBOLS
    
    ELFP --> RELOCS
    PEP --> RELOCS
    MACHOP --> RELOCS
    
    ELFP --> EXFRAME
```

### ELF (Executable and Linkable Format)

Supports both 32-bit and 64-bit ELF binaries. The parser handles:
- Program headers (segments for loading)
- Section headers (code, data, BSS sections)
- Symbol tables (static and dynamic)
- Relocation entries
- Exception frame information (DWARF CFI)
- PLT/GOT for dynamic linking

**Sources:** [README.md:53-54](), [CHANGELOG.md:88-89]()

### PE (Portable Executable)

Supports Windows PE32 and PE32+ formats. The parser handles:
- DOS and PE headers
- Section headers
- Import/Export tables
- Delayed import directory
- Relocation tables
- Resource sections

**Sources:** [README.md:53-54](), [CHANGELOG.md:149]()

### Mach-O (Mach Object)

Supports macOS/iOS Mach-O 32-bit and 64-bit formats, including fat binaries (universal binaries containing multiple architectures).

**Sources:** [README.md:53-54](), [CHANGELOG.md:196]()

### WebAssembly

Supports WebAssembly binary format (.wasm files).

**Sources:** [README.md:54](), [CHANGELOG.md:83]()

---

## Supported Architectures

B2R2 provides instruction parsing and lifting for 15+ CPU architectures with varying levels of completeness. The table below summarizes support status based on implemented features.

| Architecture | Instruction Parsing | Disassembly | Lifting | CFG Recovery | Assembly |
|-------------|---------------------|-------------|---------|--------------|----------|
| **Intel x86/x64** | Full (1500+ opcodes) | Full | Full | Full | Full |
| **ARM32** | Full | Full | Full | Partial | - |
| **ARM64 (AArch64)** | Full | Full | Full | Partial | - |
| **MIPS32/64** | Full | Full | Full | Partial | - |
| **EVM** | Full | Full | Full | Full (specialized) | - |
| **RISC-V** | Full | Full | Full | Partial | - |
| **SPARC** | Full | Full | Full | Partial | - |
| **PowerPC (PPC32)** | Full | Full | Full | Partial | - |
| **AVR** | Full | Full | Full | Partial | - |
| **TMS320C6000** | Full | Full | - | Partial | - |
| **PA-RISC** | Full | Full | - | Partial | - |
| **SH4** | Full | Full | - | Partial | - |
| **S390/S390x** | Full | Full | - | Partial | - |

**Sources:** [README.md:61-206]()

---

## Instruction Parsing and Lifting Pipeline

The process of converting raw bytes to BinIR involves multiple stages coordinated by `BinHandle` and `LiftingUnit`.

```mermaid
graph TB
    subgraph "Input"
        BYTES["Binary Bytes<br/>(Memory or File)"]
        ADDR["Address"]
    end
    
    subgraph "Stage 1: Parsing"
        PARSER["Architecture Parser<br/>(IntelParser, ARMParser, etc.)"]
        DECODE["Instruction Decode<br/>(Opcode, operands, prefixes)"]
    end
    
    subgraph "Stage 2: Instruction Object"
        INS["Instruction Type<br/>- Address<br/>- Opcode<br/>- Operands<br/>- Length<br/>- Mode flags"]
    end
    
    subgraph "Stage 3: Lifting"
        LIFTER["Architecture Lifter<br/>(IntelLifter, ARMLifter, etc.)"]
        IRGEN["LowUIR Generation<br/>(Expr, Stmt sequences)"]
    end
    
    subgraph "Output"
        LOWUIR["LowUIR Statements<br/>- Put (register writes)<br/>- Store (memory writes)<br/>- Jmp (control flow)<br/>- SideEffect (special ops)"]
    end
    
    BYTES --> PARSER
    ADDR --> PARSER
    PARSER --> DECODE
    DECODE --> INS
    INS --> LIFTER
    LIFTER --> IRGEN
    IRGEN --> LOWUIR
```

### Parsing Stage

The parser reads bytes from the specified address and decodes them into an `Instruction` object. Architecture-specific parsers handle:
- Variable-length instruction decoding (e.g., x86)
- Fixed-length instruction decoding (e.g., ARM, MIPS)
- Prefix handling (e.g., x86 REX, VEX, EVEX prefixes)
- Mode switching (e.g., ARM/Thumb transitions)
- Operand extraction and type identification

**Sources:** [README.md:263-264]()

### Lifting Stage

The lifter translates the parsed `Instruction` into a sequence of LowUIR statements. This process:
- Maps opcode semantics to LowUIR operations
- Converts architecture-specific registers to `RegisterID` values
- Generates intermediate temporary variables as needed
- Handles implicit operations (e.g., flag updates, stack adjustments)
- Produces side effects (e.g., system calls, exceptions)

**Sources:** [README.md:265](), Diagram 3 from system architecture

---

## Intel Architecture: Detailed Implementation

Intel x86/x64 receives the most comprehensive support in B2R2, with full instruction parsing, lifting, and assembly capabilities. The implementation handles over 1500 instructions including legacy, SSE, AVX, and AVX-512 instruction sets.

```mermaid
graph TB
    subgraph "Opcode Organization"
        OPCODES["IntelSupportedOpcodes.txt<br/>(Human-readable list)"]
        SCRIPT["genOpcode.fsx<br/>(Code generator)"]
        ENUM["Opcode Enum<br/>(~1500 values)"]
        
        OPCODES --> SCRIPT
        SCRIPT --> ENUM
    end
    
    subgraph "VEX Prefix Handling"
        VEXSCRIPT["intelVEXOpCodes.fsx<br/>(VEX mapping generator)"]
        VEXTABLES["VEX Opcode Tables<br/>(opNor vs opVex)"]
        
        VEXSCRIPT --> VEXTABLES
    end
    
    subgraph "Parser Components"
        PARSER["IntelParser"]
        PREFIXES["Prefix Decoder<br/>(REX, VEX, EVEX)"]
        MODRM["ModR/M + SIB<br/>Decoder"]
        OPERANDS["Operand Extractor"]
    end
    
    subgraph "Lifter Components"
        LIFTER["IntelLifter"]
        REGEXPRS["IntelRegisterExpressions<br/>(x86/x64 registers)"]
        SEMFUNCS["Semantic Functions<br/>(Per-opcode lifting)"]
    end
    
    ENUM --> PARSER
    VEXTABLES --> PARSER
    PARSER --> PREFIXES
    PREFIXES --> MODRM
    MODRM --> OPERANDS
    
    PARSER --> LIFTER
    REGEXPRS --> LIFTER
    LIFTER --> SEMFUNCS
```

### Opcode Definition System

Intel opcodes are maintained in a human-readable text file and converted to F# enums via code generation:

1. **[src/FrontEnd/Intel/IntelSupportedOpcodes.txt]()**: Contains opcode names and descriptions (1557 lines)
2. **[scripts/genOpcode.fsx]()**: F# script that parses the text file and generates enum definitions
3. **Generated Opcode enum**: Assigns numeric values to each opcode

Example entries from `IntelSupportedOpcodes.txt`:
```
/// ASCII Adjust After Addition.
AAA
/// ASCII Adjust AX Before Division.
AAD
/// Unsigned integer add with carry.
ADCX
```

**Sources:** [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557](), [scripts/genOpcode.fsx:1-51]()

### VEX Prefix Support

VEX (Vector Extensions) and EVEX (Enhanced VEX) prefixes enable extended instruction encodings for SIMD operations. B2R2 handles prefix-based variants through lookup tables:

- **opNor tables**: Non-VEX instruction mappings
- **opVex tables**: VEX-prefixed instruction mappings
- **opEVex tables**: EVEX-prefixed instruction mappings

The [scripts/intelVEXOpCodes.fsx]() script generates these tables as packed 64-bit integers where each 16-bit segment represents an opcode variant for different prefix combinations (None, 66h, F3h, F2h).

Example from VEX opcode mapping:
```fsharp
("opNor0F10", [| Opcode.MOVUPS; Opcode.MOVUPD;
                 Opcode.MOVSS; Opcode.MOVSD |])
("opVex0F10Mem", [| Opcode.VMOVUPS; Opcode.VMOVUPD;
                    Opcode.VMOVSS; Opcode.VMOVSD |])
```

This allows the parser to select the correct opcode based on:
- Presence of VEX/EVEX prefix
- Memory vs. register operands
- Mandatory prefix (66h, F2h, F3h)

**Sources:** [scripts/intelVEXOpCodes.fsx:1-724](), Diagram 6 from system architecture

### Instruction Set Coverage

The Intel lifter supports:
- **x86-32 and x86-64**: All general-purpose, FPU, MMX instructions
- **SSE/SSE2/SSE3/SSSE3/SSE4**: Streaming SIMD extensions
- **AVX/AVX2**: 256-bit vector operations
- **AVX-512**: 512-bit vector operations with opmask registers
- **BMI/BMI2**: Bit manipulation instructions
- **AES-NI**: Hardware AES acceleration
- **SHA**: Hardware SHA acceleration
- **MPX**: Memory protection extensions
- **CET**: Control-flow enforcement technology

**Sources:** [README.md:72-87](), [src/FrontEnd/Intel/IntelSupportedOpcodes.txt:1-1557]()

---

## Architecture-Specific Features

### ARM Mode Switching

ARM architectures support multiple instruction sets that can be switched at runtime:
- **ARM mode**: 32-bit fixed-length instructions
- **Thumb mode**: 16-bit (and some 32-bit) variable-length instructions
- **Thumb-2**: Enhanced Thumb mode with broader instruction support

The parser tracks mode state and selects appropriate decoding logic. Mode switches occur via:
- `BX` (Branch and Exchange) instructions
- `BLX` (Branch with Link and Exchange) instructions
- Exception returns that restore processor mode

**Sources:** Diagram 6 from system architecture, [CHANGELOG.md:176]()

### EVM Specialized Analysis

Ethereum Virtual Machine (EVM) bytecode requires specialized handling due to its unique characteristics:
- Stack-based architecture (no registers)
- Dynamic jump targets computed at runtime
- Shared code regions (library patterns)
- Function entry detection via heuristics

B2R2 provides EVM-specific CFG recovery that uses path-sensitive dataflow analysis to identify function boundaries and resolve computed jumps. See [EVM-Specific Analysis](#4.4) for details.

**Sources:** [README.md:126-132](), Diagram 6 from system architecture

### MIPS Instruction Variants

MIPS supports multiple instruction set variants:
- MIPS32/MIPS64: Base instruction sets
- MIPS16: Compressed 16-bit instructions (similar to ARM Thumb)
- microMIPS: Reduced-size instruction encoding

**Sources:** [README.md:108-123](), [CHANGELOG.md:7]()

### WebAssembly Binary Format

WebAssembly uses a structured binary format rather than linear machine code:
- Module-based organization with sections
- Type signatures for functions
- Linear memory model with explicit bounds
- Structured control flow (blocks, loops, if/else)

The WASM parser handles these structural elements and exposes them through the `BinHandle` interface.

**Sources:** [README.md:54](), [CHANGELOG.md:83]()

---

## Usage Example

The following example demonstrates the complete Front-End workflow from loading a binary to lifting instructions:

```fsharp
open B2R2
open B2R2.FrontEnd

// Create ISA for x86-64
let isa = ISA "amd64"

// Load binary from bytes
let bytes = [| 0x65uy; 0xffuy; 0x15uy; 0x10uy; 0x00uy; 0x00uy; 0x00uy |]
let hdl = BinHandle(bytes, isa)

// Create lifting unit
let lifter = hdl.NewLiftingUnit()

// Parse instruction at address 0
let ins = lifter.ParseInstruction 0UL

// Lift to LowUIR
let stmts = lifter.LiftInstruction ins
printfn "%A" stmts
```

**Sources:** [README.md:254-271]()

---

## Related Components

The Front-End provides the foundation for higher-level analysis:
- **[BinIR: Intermediate Representation](#2.4)**: Details on the LowUIR AST structure
- **[Basic Block Management](#4.2)**: How instructions are grouped into basic blocks
- **[CFG Recovery System](#4.1)**: Control flow graph construction using lifted instructions
- **[BinDump](#5.2)**: Command-line disassembly tool built on the Front-End

---

