<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 1 Introduction to Zydis · fetched 2026-11-16 -->

# Introduction to Zydis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/doc.yml](.github/workflows/doc.yml)
- [.gitignore](.gitignore)
- [CMakeLists.txt](CMakeLists.txt)
- [Doxyfile](Doxyfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [assets/amalgamate.py](assets/amalgamate.py)
- [assets/img/logo-dark.svg](assets/img/logo-dark.svg)
- [assets/img/logo-light.svg](assets/img/logo-light.svg)
- [files.dox](files.dox)
- [include/Zydis/Zydis.h](include/Zydis/Zydis.h)
- [src/Zydis.c](src/Zydis.c)

</details>



Zydis is a fast and lightweight x86/x86-64 disassembler and code generation library designed for high performance, minimal overhead, and cross-platform compatibility. This document provides an overview of Zydis, its core features, architecture, and basic usage patterns. For detailed information about specific components, refer to their respective wiki pages.

## What is Zydis?

Zydis is a C library that provides functionality to:

1. **Decode** machine code instructions (x86/x86-64) into structured data representations
2. **Encode** instructions from structured definitions back into machine code
3. **Format** decoded instructions into human-readable assembly language

These capabilities enable a wide range of applications including debuggers, profilers, binary analysis tools, JIT compilers, and emulators.

Sources: [README.md:18-18](), [include/Zydis/Zydis.h:32-65]()

## Core Features

Zydis offers several distinctive features that set it apart from other disassembly libraries:

- **Complete Instruction Support**: Covers all x86 and x86-64 (AMD64) instructions and extensions
- **High Performance**: Optimized for speed with minimal overhead
- **No Dynamic Memory Allocation**: Doesn't use `malloc` or similar functions
- **Thread Safety**: Designed to be used safely in multi-threaded environments
- **Small Footprint**: Minimal file-size overhead compared to alternatives
- **Zero Dependencies**: No third-party dependencies, not even the C standard library
- **Cross-Platform**: Works on Windows, macOS, FreeBSD, Linux, and UEFI (both user and kernel mode)

Sources: [README.md:20-32]()

## System Architecture

Zydis is organized into several interconnected components, each with a specific responsibility in the instruction processing pipeline.

### Key Components

**Component Relationship Diagram**

```mermaid
graph TD
    subgraph "Core Components"
        Decoder["Decoder\nTranslates machine code to instruction data"]
        Encoder["Encoder\nTranslates instruction data to machine code"]
        Formatter["Formatter\nConverts instruction data to text"]
        Disassembler["Disassembler\nCombines decoder and formatter"]
    end
    
    subgraph "Support Components"
        Zycore["Zycore\nUtility library"]
        Register["Register\nRegister information"]
        Utils["Utils\nAddress calculations, etc."]
    end
    
    subgraph "Data Definitions"
        InstrDefs["Instruction Definitions"]
        DecoderTables["Decoder Tables"]
        EncoderTables["Encoder Tables"]
    end
    
    Decoder --> InstrDefs
    Decoder --> DecoderTables
    Encoder --> InstrDefs
    Encoder --> EncoderTables
    
    Disassembler --> Decoder
    Disassembler --> Formatter
    
    Decoder --> Register
    Decoder --> Utils
    Encoder --> Register
    Encoder --> Utils
    Formatter --> Register
    
    Zycore -.-> Decoder
    Zycore -.-> Encoder
    Zycore -.-> Formatter
```

Sources: [CMakeLists.txt:209-262](), [include/Zydis/Zydis.h:32-65]()

### Instruction Processing Flow

**Processing Flow Diagram**

```mermaid
flowchart LR
    MachineCode["Machine Code\n(Raw bytes)"] --> Decoder["ZydisDecoderDecodeFull()"]
    Decoder --> DecodedInstr["DecodedInstruction\n(Structured data)"]
    
    DecodedInstr --> Formatter["ZydisFormatterFormatInstruction()"]
    Formatter --> Assembly["Assembly Text\n(Human-readable)"]
    
    InstrDef["Instruction Definition"] --> Encoder["ZydisEncoderEncodeInstruction()"]
    Encoder --> EncodedBytes["Encoded Bytes\n(Machine code)"]
    
    DecodedInstr --> ReEncoder["ZydisEncoderDecodedInstructionToEncoderRequest()"]
    ReEncoder --> InstrDef
```

Sources: [include/Zydis/Decoder.h](), [include/Zydis/Encoder.h](), [include/Zydis/Formatter.h]()

## Feature Configuration

Zydis employs a modular design where certain components can be enabled or disabled at compile time to optimize for size, performance, or specific use cases.

**Configurable Components Table**

| Component | CMake Option | Default | Description |
|-----------|--------------|---------|-------------|
| Decoder | `ZYDIS_FEATURE_DECODER` | ON | Enables instruction decoding functionality |
| Encoder | `ZYDIS_FEATURE_ENCODER` | ON | Enables instruction encoding functionality |
| Formatter | `ZYDIS_FEATURE_FORMATTER` | ON | Enables human-readable formatting |
| AVX-512 Support | `ZYDIS_FEATURE_AVX512` | ON | Enables support for AVX-512 instructions |
| KNC Support | `ZYDIS_FEATURE_KNC` | ON | Enables support for Knight's Corner instructions |
| Segment API | `ZYDIS_FEATURE_SEGMENT` | ON | Enables the instruction segment API |
| Minimal Mode | `ZYDIS_MINIMAL_MODE` | OFF | Enables a minimal decoder with reduced functionality |

Sources: [CMakeLists.txt:24-45](), [CMakeLists.txt:188-208]()

**Build Configuration Table**

| Option | CMake Flag | Default | Description |
|--------|------------|---------|-------------|
| Shared Library | `ZYDIS_BUILD_SHARED_LIB` | OFF | Build as shared (dynamic) library instead of static |
| Examples | `ZYDIS_BUILD_EXAMPLES` | ON* | Build example applications |
| Tools | `ZYDIS_BUILD_TOOLS` | ON* | Build utility tools like ZydisInfo |
| Documentation | `ZYDIS_BUILD_DOXYGEN` | ON* | Build API documentation |
| Tests | `ZYDIS_BUILD_TESTS` | ON* | Build test suite |

\* Default is ON when built as a standalone project, OFF when used as a subproject

Sources: [CMakeLists.txt:47-70]()

## Getting Started

### Basic Usage Example: Disassembling Code

The following example shows how to use Zydis to disassemble a code snippet:

```c
// Initialize decoder context
ZydisDecoder decoder;
ZydisDecoderInit(&decoder, ZYDIS_MACHINE_MODE_LONG_64, ZYDIS_STACK_WIDTH_64);

// Initialize formatter
ZydisFormatter formatter;
ZydisFormatterInit(&formatter, ZYDIS_FORMATTER_STYLE_INTEL);

// Example code to disassemble
uint8_t code[] = { 0x51, 0x8D, 0x45, 0xFF, 0x50, 0xFF, 0x75, 0x0C, 0xFF, 0x75, 
                    0x08, 0xFF, 0x15, 0xB1, 0xA5, 0x88, 0x07, 0x85, 0xC0, 0x0F, 
                    0x88, 0x14, 0xDB, 0x42, 0x00 };

// Iterate over the instructions in our buffer
ZyanU64 runtime_address = 0x007FFFFFFF400000;
ZyanUSize offset = 0;
ZydisDecodedInstruction instruction;
char buffer[256];

while (ZYAN_SUCCESS(ZydisDecoderDecodeBuffer(&decoder, code + offset, sizeof(code) - offset, 
                                           &instruction))) {
    // Format & print
    ZydisFormatterFormatInstruction(&formatter, &instruction, buffer, sizeof(buffer),
                                   runtime_address);
    printf("%016" PRIX64 "  %s\n", runtime_address, buffer);
    
    offset += instruction.length;
    runtime_address += instruction.length;
}
```

Sources: [README.md:38-57]()

### Additional Usage Examples

For more detailed usage examples, refer to:

- Simple Disassembly - [examples/DisassembleSimple.c]()
- Custom Formatting - [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c]()
- Instruction Encoding - [examples/EncodeMov.c](), [examples/EncodeFromScratch.c]()
- Code Rewriting - [examples/RewriteCode.c]()

See the complete examples page for more detailed information: [Example Code](#5.2)

Sources: [CMakeLists.txt:328-347]()

## Integration Options

Zydis provides multiple ways to integrate it into your projects:

**Integration Methods Diagram**

```mermaid
graph TD
    subgraph "Integration Methods"
        CMake["CMake Build\nFor most platforms"]
        VS["Visual Studio Project\nFor Windows"]
        Amalgamated["Amalgamated Distribution\nSingle header/source"]
        Package["Package Managers\nvcpkg, apt, etc."]
    end
    
    subgraph "Build Outputs"
        Static["Static Library\n.lib/.a files"]
        Shared["Shared Library\n.dll/.so files"]
        Headers["Header Files\nAPI includes"]
    end
    
    CMake --> Static
    CMake --> Shared
    CMake --> Headers
    
    VS --> Static
    VS --> Shared
    VS --> Headers
    
    Amalgamated --> SingleH["Single Header\nZydis.h"]
    Amalgamated --> SingleC["Single Source\nZydis.c"]
    
    Package --> Binary["Pre-built Binaries"]
```

Sources: [README.md:73-135](), [assets/amalgamate.py:1-176]()

### Amalgamated Distribution

For the simplest integration, Zydis provides an amalgamated distribution - a single header and source file that contains everything needed to use the library. This is generated using the `amalgamate.py` script and makes it extremely easy to add Zydis to any project.

Sources: [README.md:103-112](), [assets/amalgamate.py:1-176]()

### CMake Integration

For projects using CMake, you can integrate Zydis as a submodule:

```cmake
# Add Zydis as a subdirectory
add_subdirectory(path/to/zydis)

# Link your target against Zydis
target_link_libraries(your_target PRIVATE Zydis)
```

Sources: [README.md:136-138]()

## Tools

Zydis includes several tools that showcase its capabilities and can be useful for development and testing:

1. **ZydisInfo** - Displays detailed information about instructions
2. **ZydisDisasm** - Disassembles binary files
3. **ZydisFuzzDecoder** - Fuzzing tool for the decoder
4. **ZydisFuzzEncoder** - Fuzzing tool for the encoder
5. **ZydisFuzzReEncoding** - Tests decode->encode->decode roundtrips

For more information about these tools, see [Command-line Tools](#5.1).

Sources: [CMakeLists.txt:354-449]()

## Further Reading

Explore the following wiki pages for more detailed information about specific aspects of Zydis:

- [Architecture Overview](#2) - Detailed explanation of Zydis architecture
- [Decoder](#2.1) - In-depth coverage of the instruction decoder
- [Encoder](#2.2) - Details about the instruction encoder
- [Formatter](#2.3) - Information about formatting options and customization
- [Build System and Integration](#4) - Comprehensive guide to building and integrating Zydis

---

