<!-- source: DeepWiki mcp.deepwiki.com · repo zyantific/zydis · page 5 Tools and Examples · fetched 2026-11-16 -->

# Tools and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [assets/porting-guide-v3-v4.md](assets/porting-guide-v3-v4.md)
- [examples/Disassemble.c](examples/Disassemble.c)
- [examples/DisassembleSimple.c](examples/DisassembleSimple.c)
- [examples/EncodeFromScratch.c](examples/EncodeFromScratch.c)
- [examples/EncodeMov.c](examples/EncodeMov.c)
- [examples/Formatter01.c](examples/Formatter01.c)
- [examples/Formatter02.c](examples/Formatter02.c)
- [examples/Formatter03.c](examples/Formatter03.c)
- [examples/RewriteCode.c](examples/RewriteCode.c)
- [examples/ZydisWinKernel.c](examples/ZydisWinKernel.c)
- [tools/ZydisFuzzDecoder.c](tools/ZydisFuzzDecoder.c)
- [tools/ZydisFuzzEncoder.c](tools/ZydisFuzzEncoder.c)
- [tools/ZydisFuzzShared.c](tools/ZydisFuzzShared.c)

</details>



This page documents the various tools, examples, and testing infrastructure included with Zydis. The tools provide command-line interfaces to Zydis functionality, while the examples demonstrate how to integrate and use the library in your own projects. The fuzzing infrastructure helps ensure library reliability and robustness.

## Overview

```mermaid
flowchart TB
    subgraph "Zydis Tools and Examples"
        subgraph "Command-line Tools"
            ZydisInfo["ZydisInfo\nInspect instruction details"]
            ZydisDisasm["ZydisDisasm\nDisassembler tool"]
        end
        
        subgraph "Example Programs"
            direction LR
            DisasmExamples["Disassembly Examples\nBasic to advanced usage"]
            EncoderExamples["Encoder Examples\nInstruction encoding"]
            FormatterExamples["Formatter Examples\nCustomized output"]
            IntegrationExamples["Integration Examples\nPlatform-specific usage"]
        end
        
        subgraph "Fuzzing Infrastructure"
            FuzzShared["ZydisFuzzShared\nCommon fuzzing utilities"]
            FuzzDecoder["ZydisFuzzDecoder\nDecoder/formatter fuzzing"]
            FuzzEncoder["ZydisFuzzEncoder\nEncoder fuzzing"]
        end
    end
    
    ZydisAPI["Zydis API"]
    
    ZydisAPI --> ZydisInfo
    ZydisAPI --> ZydisDisasm
    ZydisAPI --> DisasmExamples
    ZydisAPI --> EncoderExamples
    ZydisAPI --> FormatterExamples
    ZydisAPI --> IntegrationExamples
    ZydisAPI --> FuzzShared
    FuzzShared --> FuzzDecoder
    FuzzShared --> FuzzEncoder
```

Sources: [tools/ZydisFuzzShared.c](), [tools/ZydisFuzzDecoder.c](), [tools/ZydisFuzzEncoder.c](), [examples/Disassemble.c](), [examples/DisassembleSimple.c](), [examples/EncodeFromScratch.c](), [examples/EncodeMov.c](), [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c](), [examples/RewriteCode.c](), [examples/ZydisWinKernel.c]()

## Command-line Tools

Zydis includes two primary command-line tools that demonstrate the library's functionality and provide utilities for working with x86/x86-64 machine code.

### ZydisInfo

ZydisInfo is a utility for inspecting detailed information about instructions. It can:

- Decode and display detailed instruction metadata
- Show instruction encoding details
- Display CPU flag information
- List available instruction operands

### ZydisDisasm

ZydisDisasm is a disassembler tool that can:

- Convert machine code binary files to human-readable assembly
- Display instruction bytes alongside disassembly
- Support multiple output formats
- Process both raw binary input and structured formats

## Example Programs

The Zydis repository includes several example programs demonstrating various aspects of the library. These examples serve as both documentation and starting points for your own implementations.

```mermaid
classDiagram
    class "Disassembly Examples" {
        Disassemble.c
        DisassembleSimple.c
    }
    
    class "Encoder Examples" {
        EncodeMov.c
        EncodeFromScratch.c
        RewriteCode.c
    }
    
    class "Formatter Examples" {
        Formatter01.c
        Formatter02.c
        Formatter03.c
    }
    
    class "Integration Examples" {
        ZydisWinKernel.c
    }
    
    "Disassembly Examples" --> "ZydisDecoder"
    "Disassembly Examples" --> "ZydisFormatter"
    "Encoder Examples" --> "ZydisEncoder"
    "Encoder Examples" --> "ZydisDecoder"
    "Formatter Examples" --> "ZydisFormatter"
    "Integration Examples" --> "Zydis Library"
```

Sources: [examples/Disassemble.c](), [examples/DisassembleSimple.c](), [examples/EncodeFromScratch.c](), [examples/EncodeMov.c](), [examples/Formatter01.c](), [examples/Formatter02.c](), [examples/Formatter03.c](), [examples/RewriteCode.c](), [examples/ZydisWinKernel.c]()

### Basic Disassembly Examples

#### Simple Disassembly

[examples/DisassembleSimple.c]() demonstrates the most straightforward way to use Zydis for disassembly using the "all-in-one" API:

Key features demonstrated:
- Using `ZydisDisassembleIntel` for one-call disassembly
- Iterating through a buffer of machine code
- Displaying disassembled instructions with runtime addresses

#### Decoder and Formatter API

[examples/Disassemble.c]() shows the more flexible approach using the separate decoder and formatter APIs:

Key features demonstrated:
- Initializing the `ZydisDecoder` and `ZydisFormatter`
- Using `ZydisDecoderDecodeFull` to decode instructions
- Formatting instructions with `ZydisFormatterFormatInstruction`
- Handling runtime addresses for relative operands

### Encoder Examples

#### Basic Encoding

[examples/EncodeMov.c]() demonstrates encoding a simple `mov rax, 0x1337` instruction:

Key features demonstrated:
- Setting up a `ZydisEncoderRequest` structure
- Configuring operands (register and immediate)
- Using `ZydisEncoderEncodeInstruction` to generate machine code

#### Encoding Complete Functions

[examples/EncodeFromScratch.c]() shows how to assemble a complete function that returns `0x1337` in RAX:

Key features demonstrated:
- Building multiple instructions
- Creating executable memory (JIT compilation)
- Executing dynamically generated code

#### Code Rewriting

[examples/RewriteCode.c]() demonstrates decoding, modifying, and re-encoding instructions:

Key features demonstrated:
- Converting decoded instructions to encoder requests
- Modifying instruction properties (mnemonics, operands)
- Re-encoding the modified instructions

### Formatter Examples

Zydis includes three formatter examples that demonstrate different customization options:

#### Symbol Resolution

[examples/Formatter01.c]() shows how to implement custom symbol resolution:

Key features demonstrated:
- Creating formatter hooks
- Implementing a custom symbol resolver
- Integrating with external symbol tables

#### Instruction Aliases

[examples/Formatter02.c]() demonstrates rewriting mnemonics to their corresponding alias forms:

Key features demonstrated:
- Creating multiple formatter hooks
- Manipulating instruction representation
- Conditionally omitting operands

#### Instruction Tokenization

[examples/Formatter03.c]() shows how to tokenize formatted instructions:

Key features demonstrated:
- Using `ZydisFormatterTokenizeInstruction`
- Accessing individual tokens and their types
- Processing tokens programmatically

### Platform-Specific Examples

#### Windows Kernel Integration

[examples/ZydisWinKernel.c]() demonstrates using Zydis in a Windows kernel driver:

Key features demonstrated:
- Initializing Zydis in a kernel-mode environment
- Disassembling the driver's own code
- Accessing PE headers and sections
- Logging disassembly output to kernel debugger

## Fuzzing Infrastructure

Zydis includes a robust fuzzing infrastructure to help ensure the reliability and security of the library. The fuzzing tools can detect crashes, hangs, and other unexpected behaviors across the API surface.

```mermaid
flowchart TD
    subgraph "Fuzzing Architecture"
        direction LR
        FuzzInput["Fuzz Input Sources\n(LibFuzzer/AFL/stdin)"]
        ZydisFuzzShared["ZydisFuzzShared\nCommon fuzzing utilities"]
        ZydisFuzzTarget["ZydisFuzzTarget\nTarget-specific implementations"]
        
        subgraph "Fuzz Targets"
            FuzzDecoder["ZydisFuzzDecoder\nTests decoder & formatter"]
            FuzzEncoder["ZydisFuzzEncoder\nTests encoder"]
        end
        
        ValidationFunctions["Validation Functions\n- ZydisValidateEnumRanges\n- ZydisValidateInstructionIdentity\n- ZydisReEncodeInstruction"]
    end
    
    FuzzInput --> ZydisFuzzShared
    ZydisFuzzShared --> ZydisFuzzTarget
    ZydisFuzzTarget --> FuzzDecoder
    ZydisFuzzTarget --> FuzzEncoder
    FuzzDecoder --> ValidationFunctions
    FuzzEncoder --> ValidationFunctions
```

Sources: [tools/ZydisFuzzShared.c](), [tools/ZydisFuzzDecoder.c](), [tools/ZydisFuzzEncoder.c]()

### Shared Fuzzing Components

The [tools/ZydisFuzzShared.c]() file provides common functionality used by all fuzz targets:

Key components:
- Stream reading abstractions for different input sources
- Common validation functions
- Instruction printing utilities
- Re-encoding verification functions

Important functions include:
- `ZydisValidateEnumRanges`: Ensures enum values are within expected ranges
- `ZydisValidateInstructionIdentity`: Verifies instruction decoding consistency
- `ZydisReEncodeInstruction`: Tests round-trip encoding and decoding

### Fuzz Targets

Zydis includes specialized fuzz targets for different components:

#### Decoder Fuzzer

[tools/ZydisFuzzDecoder.c]() focuses on testing the decoder and formatter:

Key features:
- Randomized machine modes and decoder settings
- Testing of instruction decoding and operand validation
- Formatter property fuzzing
- Register and address utilities testing

#### Encoder Fuzzer

[tools/ZydisFuzzEncoder.c]() tests the encoder functionality:

Key features:
- Generating random encoder requests
- Sanitizing and validating encoder inputs
- Verifying encoded instructions through round-trip testing
- Comparing request properties with decoded results

### Using the Fuzzing Tools

The fuzzing infrastructure supports several modes:

1. **LibFuzzer mode**: Enabled with the `ZYDIS_LIBFUZZER` definition
2. **AFL mode**: Enabled with `ZYDIS_FUZZ_AFL_FAST`
3. **Standalone mode**: Default mode for manual testing

The fuzzing tools can be built with standard compiler flags for the respective fuzzing engines.

## Example Usage Patterns

This section shows common patterns for using Zydis in applications.

### Basic Disassembly Pattern

```
1. Initialize decoder with machine mode and stack width
2. Optionally initialize formatter for human-readable output
3. Loop through input buffer:
   a. Decode instruction
   b. Format instruction (if needed)
   c. Process or display instruction
   d. Advance to next instruction
```

### Encoder-Decoder Round Trip

```
1. Initialize decoder
2. Decode original instruction
3. Convert to encoder request
4. Modify instruction properties as needed
5. Encode modified instruction
6. Verify by decoding the result
```

### Custom Formatter Implementation

```
1. Initialize formatter with base style
2. Create custom hook functions
3. Register hooks with formatter
4. Use formatter as normal
5. Custom hooks will be called during formatting
```

## Conclusion

The tools and examples provided with Zydis demonstrate the library's functionality and serve as practical guides for integrating Zydis into your own projects. From simple disassembly to advanced code generation and analysis, these examples cover a wide range of use cases and integration patterns.

The fuzzing infrastructure helps ensure the library's reliability and provides additional examples of how to test and validate decoder and encoder implementations.

---

