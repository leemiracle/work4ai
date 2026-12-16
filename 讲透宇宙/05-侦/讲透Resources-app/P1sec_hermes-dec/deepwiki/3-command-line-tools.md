<!-- source: DeepWiki mcp.deepwiki.com · repo P1sec/hermes-dec · page 3 Command-Line Tools · fetched 2026-11-16 -->

# Command-Line Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [hbc-decompiler](hbc-decompiler)
- [hbc-disassembler](hbc-disassembler)
- [hbc-file-parser](hbc-file-parser)
- [pyproject.toml](pyproject.toml)
- [snapcraft.yaml](snapcraft.yaml)

</details>



This page provides an overview of the three primary command-line utilities provided by `hermes-dec` for analyzing Hermes bytecode files. These tools offer progressive levels of inspection, from basic header parsing to full decompilation. For detailed documentation of each tool's options and capabilities, see the individual tool pages ([hbc-file-parser](#3.1), [hbc-disassembler](#3.2), [hbc-decompiler](#3.3)).

For information about the underlying parsing system that powers these tools, see [Parsing System Architecture](#4). For details on the decompilation pipeline specifically, see [Decompilation Pipeline](#5).

## Tool Comparison

The three command-line tools serve different analysis purposes and produce different outputs:

| Tool | Purpose | Output Format | Primary Use Case | Complexity |
|------|---------|---------------|------------------|------------|
| `hbc-file-parser` | Inspect file structure and metadata | Human-readable text | Quick file identification and header inspection | Low |
| `hbc-disassembler` | Convert bytecode to assembly | `.hasm` file (assembly listing) | Understanding low-level bytecode operations | Medium |
| `hbc-decompiler` | Reconstruct pseudo-code | `.js` or `.hdec` file | Recovering high-level program logic | High |

**Sources:** [README.md:76-90](), [pyproject.toml:41-43]()

## Command-Line Entry Points

The following diagram maps the command-line scripts to their internal entry points and core logic classes.

```mermaid
graph TB
    subgraph "CLI Scripts"
        FP_S["hbc-file-parser"]
        DIS_S["hbc-disassembler"]
        DEC_S["hbc-decompiler"]
    end
    
    subgraph "Main Entry Points"
        FP_M["hermes_dec.parsers.hbc_file_parser:main"]
        DIS_M["hermes_dec.disassembly.hbc_disassembler:main"]
        DEC_M["hermes_dec.decompilation.hbc_decompiler:main"]
    end
    
    subgraph "Core Logic Entities"
        HBCREADER["class HBCReader<br/>(hbc_file_parser.py)"]
        DIS_FUNC["disassemble_function()<br/>(hbc_disassembler.py)"]
        DEC_STATE["class HermesDecompiler<br/>(defs.py)"]
    end
    
    FP_S --> FP_M
    DIS_S --> DIS_M
    DEC_S --> DEC_M
    
    FP_M --> HBCREADER
    DIS_M --> HBCREADER
    DIS_M --> DIS_FUNC
    DEC_M --> HBCREADER
    DEC_M --> DEC_STATE
```

**Sources:** [pyproject.toml:41-43](), [hbc-file-parser:99-100](), [hbc-disassembler:23-25](), [hbc-decompiler:126-126]()

## Tool Workflow and Data Flow

The workflow typically begins with an extracted Hermes bundle from an APK.

```mermaid
graph LR
    subgraph "Input Source"
        HBC["HBC File<br/>(index.android.bundle)"]
    end
    
    subgraph "hbc-file-parser"
        FP_READ["HBCReader.read_whole_file()"]
        FP_OUT["pretty_print_structure()"]
    end
    
    subgraph "hbc-disassembler"
        DIS_PARSE["parse_hbc_bytecode()"]
        DIS_OUT["repr(ParsedInstruction)"]
    end
    
    subgraph "hbc-decompiler"
        DEC_PASSES["Pass 1-4 Transformations"]
        DEC_OUT["DecompiledFunctionBody.output_code()"]
    end
    
    HBC --> FP_READ
    FP_READ --> FP_OUT
    
    HBC --> DIS_PARSE
    DIS_PARSE --> DIS_OUT
    
    HBC --> DEC_PASSES
    DEC_PASSES --> DEC_OUT
```

**Sources:** [hbc-file-parser:39-40](), [hbc-disassembler:72-73](), [hbc-decompiler:65-78]()

## Basic Usage Examples

### File Parser

The file parser provides quick inspection of HBC file structure without full disassembly. It is the primary tool for verifying if a file is a valid Hermes bundle and checking its version.

```bash
hbc-file-parser assets/index.android.bundle
```

This command outputs header information directly to stdout, including:
- Magic number verification (`0x1F1903C103BC1FC6`) [hbc-file-parser:69-71]()
- Bytecode version [hbc-file-parser:154-154]()
- Function, string, and RegExp counts [hbc-file-parser:164-197]()
- Debug information offsets [hbc-file-parser:135-142]()

**Sources:** [README.md:76-78](), [hbc-file-parser:152-222]()

### Disassembler

The disassembler converts bytecode instructions into a human-readable assembly format, listing every instruction within every function defined in the bundle.

```bash
# Output to file
hbc-disassembler assets/index.android.bundle /tmp/output.hasm

# Output to stdout (omit second parameter)
hbc-disassembler assets/index.android.bundle
```

The output contains:
- Function headers with metadata (params, frame size, offset) [hbc-disassembler:48-67]()
- Sequential instruction listings using `parse_hbc_bytecode` [hbc-disassembler:72-73]()
- Exception handler target addresses [hbc-disassembler:29-36]()

**Sources:** [README.md:82-84](), [hbc-disassembler:125-149]()

### Decompiler

The decompiler performs multi-pass analysis to reconstruct pseudo-code. It is the most advanced tool in the suite, attempting to recover high-level logic.

```bash
hbc-decompiler assets/index.android.bundle /tmp/output.js
```

The decompiler runs through several passes defined in `hbc-decompiler.py`:
1. `pass1_set_metadata`: Control flow and block identification. [hbc-decompiler:66-66]()
2. `pass2_transform_code`: Conversion to `TokenString`. [hbc-decompiler:69-69]()
3. `pass3_parse_forin_loops`: Structural loop recovery. [hbc-decompiler:72-72]()
4. `pass4_name_closure_vars`: Variable naming and scoping. [hbc-decompiler:75-75]()

**Sources:** [README.md:88-90](), [hbc-decompiler:64-79]()

## Progressive Analysis Workflow

These tools support a progressive workflow where each level provides deeper insight:

```mermaid
graph TB
    START["Obtain HBC file from APK"]
    
    STEP1["Step 1: Verify file type<br/>'file' command or hbc-file-parser"]
    CHECK1{Valid HBC?}
    
    STEP2["Step 2: Inspect headers<br/>hbc-file-parser"]
    REVIEW1["Review metadata:<br/>Version, FunctionCount"]
    
    STEP3["Step 3: Disassemble<br/>hbc-disassembler"]
    REVIEW2["Review .hasm:<br/>Opcodes, Operands"]
    
    STEP4["Step 4: Decompile<br/>hbc-decompiler"]
    REVIEW3["Review .js:<br/>Logic, Control Flow"]
    
    START --> STEP1
    STEP1 --> CHECK1
    CHECK1 -->|Yes| STEP2
    CHECK1 -->|No| START
    STEP2 --> REVIEW1
    REVIEW1 --> STEP3
    STEP3 --> REVIEW2
    REVIEW2 --> STEP4
    STEP4 --> REVIEW3
```

**Sources:** [README.md:59-90]()

## Version Compatibility

All tools rely on `HBCReader` to detect the bytecode version from the file header [hbc-file-parser:154-154](). The system then uses `get_parser()` to select the appropriate version-specific module (e.g., `hbc84.py`) [hbc-file-parser:32-32]().

Supported bytecode versions mentioned in the codebase include:
- Version 59 (Hermes v0.1.0) [README.md:7-7]()
- Version 84 (Common in React Native 0.70+) [README.md:21-21]()
- Version 99 (Latest supported) [hbc-file-parser:73-73]()

**Sources:** [README.md:7-22](), [hbc-file-parser:73-73]()

## Documentation Resources

| Resource | Purpose | Location |
|----------|---------|----------|
| `opcodes_table.html` | Instruction reference with cross-version comparison | [README.md:94-94]() |
| Individual tool pages | Detailed command-line options and examples | Sections [hbc-file-parser](#3.1), [hbc-disassembler](#3.2), [hbc-decompiler](#3.3) |
| `pyproject.toml` | Script entry point definitions | [pyproject.toml:40-47]() |

**Sources:** [README.md:94-97](), [pyproject.toml:40-47]()

---

