<!-- source: DeepWiki mcp.deepwiki.com · repo gdabah/distorm · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [disOps/disOps.py](disOps/disOps.py)
- [examples/tests/main.cpp](examples/tests/main.cpp)
- [python/test_distorm3.py](python/test_distorm3.py)
- [src/prefix.h](src/prefix.h)

</details>



## Purpose and Scope

This guide provides essential information for developers who want to contribute to or extend the diStorm3 disassembler library. It covers the development environment setup, codebase organization, development workflow, and common tasks. For more specialized topics, please refer to the following dedicated pages:

- [Instruction Table Generation](#6.1) - Details on generating instruction tables
- [Testing Framework](#6.2) - In-depth information about testing
- [Contributing Guidelines](#6.3) - Guidelines for submitting contributions

For API usage information, see the [API Documentation](#3) section.

## Development Environment Setup

### Prerequisites

To develop for diStorm3, you need:

- C compiler (GCC, Clang, or MSVC)
- Python 3.x
- YASM assembler (for running tests)
  - Set `YASM_PATH` environment variable to its location [python/test_distorm3.py:19-20]()

### Building from Source

**Linux/macOS**:
```
make
```

**Windows**:
```
nmake /f Makefile.win
```

**Python Binding**:
```
cd python
python setup.py install
```

## Codebase Organization

The diStorm3 codebase is organized into several key components:

```mermaid
graph TD
    subgraph "Core Components"
        decoder["Decoder"] --> prefix["Prefix Handler"]
        decoder --> operands["Operand Extractor"]
        decoder --> instructions["Instructions"]
        instructions --> insts["Instruction Tables"]
    end
    
    subgraph "Generation Tools"
        disOps["disOps.py"] --> x86sets["x86sets.py"]
        x86sets --> x86db["x86db.py"]
        x86db --> x86generator["x86generator.py"]
        x86generator --> insts
    end
    
    subgraph "Bindings"
        distorm["Core Library"] --> pyBinding["Python Module"]
        distorm --> javaBinding["Java JNI"]
        distorm --> csBinding["C# Wrapper"]
    end
    
    subgraph "Testing"
        testDistorm["test_distorm3.py"] --> pyBinding
        examples["Example Code"] --> distorm
    end
```

Sources: [disOps/disOps.py:1-218](), [python/test_distorm3.py:1-45]()

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `include/` | Public C header files |
| `src/` | Core C implementation files |
| `python/` | Python binding and tests |
| `examples/` | Example code for various languages |
| `disOps/` | Instruction table generation scripts |

### Key Files

| File | Purpose |
|------|---------|
| `src/decoder.c` | Main disassembly logic |
| `src/prefix.c` | Handles instruction prefixes |
| `src/operands.c` | Extracts and processes operands |
| `src/instructions.c` | Instruction lookup and processing |
| `src/insts.c` | Generated instruction tables |
| `disOps/disOps.py` | Main table generation script |
| `python/test_distorm3.py` | Comprehensive test suite |

Sources: [src/prefix.h:1-80](), [examples/tests/main.cpp:1-44]()

## Development Workflow

The typical workflow for developing diStorm3 follows this pattern:

```mermaid
flowchart LR
    A["Edit Code"] --> B{"Modify Instructions?"}
    B -->|Yes| C["Run disOps.py"]
    B -->|No| D["Run Tests"]
    C --> D
    D --> E["Build Library"]
    E --> F["Submit PR"]
```

Sources: [disOps/disOps.py:45-185]()

### Instruction Table Generation

If you modify the instruction set definitions, you must regenerate the instruction tables:

```bash
cd disOps
python disOps.py
```

This process:
1. Processes instruction definitions in `x86sets.py`
2. Creates a database using `x86db.py`
3. Generates tables with `x86generator.py`
4. Writes updated tables to multiple files:
   - C: `src/insts.c`, `include/mnemonics.h`, `src/mnemonics.c`
   - Python: `python/distorm3/_generated.py`
   - Java: `examples/java/distorm/src/diStorm3/*.java`

Sources: [disOps/disOps.py:186-217]()

### Testing

The comprehensive test framework verifies instruction decoding across all supported CPU modes:

```bash
cd python
python test_distorm3.py
```

The test framework uses YASM to assemble test instructions, which are then decoded by diStorm3 and checked for correctness. It tests instruction mnemonics, operand types, register usage, addressing modes, and many other aspects.

Sources: [python/test_distorm3.py:52-1013]()

## Common Development Tasks

### Adding a New Instruction

1. Define the instruction in `disOps/x86sets.py`
2. Generate updated tables with `disOps.py`
3. Add test cases in `python/test_distorm3.py`
4. Verify with the test suite
5. Build the library

### Debugging Instruction Decoding

1. Create a test case that isolates the problematic instruction
2. Use the Python binding for quick iteration:
   ```python
   import distorm3
   code = bytes.fromhex("your_instruction_hex")
   instructions = distorm3.Decompose(0, code, distorm3.Decode32Bits)
   print(instructions)
   ```
3. Compare with assembly language output from other disassemblers
4. Check the instruction tables in `src/insts.c`

Sources: [python/test_distorm3.py:57-141](), [examples/tests/main.cpp:17-41]()

## Prefix Handling

The prefix handling system is a complex but crucial part of diStorm3. Prefixes alter instruction behavior, and proper handling is essential for correct disassembly.

The `_PrefixState` structure tracks prefix information during decoding:

```c
typedef struct {
    _iflags decodedPrefixes, usedPrefixes;
    unsigned int count;
    uint16_t unusedPrefixesMask;
    uint16_t pfxIndexer[PFXIDX_MAX];
    _PrefixExtType prefixExtType;
    int isOpSizeMandatory;
    unsigned int vexV;
    unsigned int vrex;
    const uint8_t* vexPos;
} _PrefixState;
```

Sources: [src/prefix.h:32-47]()

## Data Structures and Representation

diStorm3 uses various data structures to represent disassembled instructions:

| Structure | Purpose |
|-----------|---------|
| `_DInst` | Represents a decomposed instruction |
| `_DecodedInst` | Represents a formatted (text) instruction |
| `_CodeInfo` | Contains information about the code to disassemble |
| `_PrefixState` | Tracks instruction prefixes during decoding |
| `_InstInfo` | Contains information about an instruction type |

When working with the library's internals, understanding these data structures is essential.

## Known Issues and Special Cases

diStorm3 needs to handle several special cases that are documented in comments at [disOps/disOps.py:10-42]():

1. ARPL/MOVSXD share the same opcode but have different meanings in different modes
2. SSE CMP pseudo-instructions have special handling
3. The WAIT instruction may be coalesced with following instructions
4. EXTRQ instruction requires special handling
5. NOP (0x90) is internally represented as XCHG rAX, rAX
6. PAUSE (0xF3 0x90) instruction requires special handling
7. IO String instructions have special segment overrides
8. Pseudo-compare mnemonics need special handling

Being aware of these special cases is critical when modifying related code.

## Development Tools

### Table Generation Tools

The instruction table generation process is implemented by several Python scripts:

```mermaid
graph TD
    disOps["disOps.py"] --> x86sets["x86sets.py: Instruction Definitions"]
    x86sets --> x86db["x86db.py: Database Builder"]
    x86db --> x86generator["x86generator.py: Code Generator"]
    x86generator --> outputs["Generated Files"]
    outputs --> cFiles["C Files: insts.c, mnemonics.h/c"]
    outputs --> pyFiles["Python: _generated.py"]
    outputs --> javaFiles["Java: OpcodeEnum.java, Opcodes.java"]
```

Sources: [disOps/disOps.py:44-52]()

### Testing Framework

The testing framework provides several helper classes and functions:

```mermaid
graph TD
    Test["Base Test Class"] --> InstBin["InstBin: Test Raw Bytes"]
    Test --> Inst["Inst: Test Assembly"]
    
    InstBin --> checkMethods["Verification Methods: check_mnemonic, check_operands, etc."]
    Inst --> checkMethods
    
    subgraph "Mode-specific Tests"
        TestMode16["TestMode16"]
        TestMode32["TestMode32"]
        TestMode64["TestMode64"]
    end
    
    TestInstTable["TestInstTable: Instruction Table Tests"]
```

Sources: [python/test_distorm3.py:52-141]()

## Summary

This development guide provides an overview of the diStorm3 codebase and development process. For more detailed information on specific topics, please refer to:

- [Instruction Table Generation](#6.1)
- [Testing Framework](#6.2)
- [Contributing Guidelines](#6.3)

When contributing to diStorm3, make sure to:
1. Understand the codebase organization
2. Follow the development workflow
3. Regenerate tables if modifying instruction definitions
4. Test your changes thoroughly
5. Be aware of special cases and issues

Sources: [disOps/disOps.py:1-218](), [python/test_distorm3.py:1-1013](), [src/prefix.h:1-80]()

---

