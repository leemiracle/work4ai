# Page: XED Overview

# XED Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datafiles/xed-nops.txt](datafiles/xed-nops.txt)
- [docsrc/Doxyfile.build](docsrc/Doxyfile.build)
- [docsrc/xed-build.txt](docsrc/xed-build.txt)
- [docsrc/xed-doc-top.txt](docsrc/xed-doc-top.txt)
- [examples/xed-examples-util.c](examples/xed-examples-util.c)
- [examples/xed-examples-util.h](examples/xed-examples-util.h)
- [examples/xed.c](examples/xed.c)
- [src/common/xed-version.c](src/common/xed-version.c)

</details>



Intel® X86 Encoder Decoder (Intel® XED) is a comprehensive software library for encoding and decoding x86 instructions. It provides a programmatic interface for analyzing, manipulating, and generating x86 machine code across all x86 instruction set extensions, including the latest Intel® AVX, AVX-512, and APX features.

This document provides a high-level introduction to XED's architecture, core components, and primary use cases. For detailed information about building XED, see [Build System](#2), and for API documentation, see [Runtime APIs](#5).

## Purpose and Capabilities

XED serves several key purposes:

1. **Instruction Decoding**: Convert raw binary instruction bytes into a structured representation
2. **Instruction Encoding**: Generate binary instruction bytes from a structured representation
3. **Disassembly**: Convert binary instructions to human-readable assembly text
4. **Instruction Analysis**: Examine instruction properties, operands, and resource usage

XED supports the full x86 instruction set architecture, including:
- Legacy x86 instructions (16/32-bit modes)
- Intel® 64 architecture extensions
- SIMD extensions (MMX, SSE, AVX, AVX-512)
- Advanced Performance Extensions (APX)
- All addressing modes and operand types

Sources: [docsrc/xed-doc-top.txt:30-62](), [README.md:1-9]()

## System Architecture

XED is organized into several major subsystems that work together to provide its functionality:

```mermaid
graph TB
    subgraph "Build & Code Generation Layer"
        BUILD["Build System<br/>Python-based build orchestration"]
        CODEGEN["Code Generation<br/>Converts ISA definitions to C code"]
    end
    
    subgraph "Data Definition Layer"
        ISA["ISA Definitions<br/>Instruction encodings & semantics"]
        FIELDS["Field Definitions<br/>Operand specifications"]
        CHIPS["Chip Models<br/>Processor feature sets"]
    end
    
    subgraph "Generated C Runtime Layer"
        ILD["Instruction Length Decoder<br/>Fast pattern matching"]
        DEC["Decoder Core<br/>Full instruction analysis"]
        ENC["Generic Encoder<br/>Flexible encoding"]
        ENC2["ENC2 Fast Encoder<br/>High-performance encoding"]
    end
    
    subgraph "Public API Layer"
        API["Public APIs<br/>xed_decoded_inst_t, xed_encoder_request_t"]
        UTILS["Utilities<br/>Disassembly, formatting"]
    end
    
    BUILD --> CODEGEN
    CODEGEN --> ISA
    CODEGEN --> FIELDS
    CODEGEN --> CHIPS
    
    ISA --> CODEGEN
    FIELDS --> CODEGEN
    CHIPS --> CODEGEN
    
    CODEGEN --> ILD
    CODEGEN --> DEC
    CODEGEN --> ENC
    CODEGEN --> ENC2
    
    ILD --> API
    DEC --> API
    ENC --> API
    ENC2 --> API
    
    API --> UTILS
```

Sources: [docsrc/xed-doc-top.txt:307-326](), [docsrc/xed-build.txt:34-49]()

## Core Components

### 1. Instruction Database

XED maintains a comprehensive database of x86 instruction definitions, which includes:

- Instruction encodings and formats
- Operand specifications
- Semantic information (e.g., which flags are affected)
- Processor feature requirements
- Instruction categorization

This database is stored in text files that are processed during the build to generate C code.

Sources: [docsrc/xed-doc-top.txt:168-247]()

### 2. Decoder

The decoder converts binary instruction bytes into a structured representation (`xed_decoded_inst_t`). The decoding process involves:

1. Identifying instruction length and boundaries
2. Parsing prefix bytes, opcode, ModRM, SIB, displacement, and immediate fields
3. Determining the instruction class, form, and operands
4. Extracting semantic information about the instruction

```mermaid
graph LR
    subgraph "Decoder Pipeline"
        RAW["Raw Bytes<br/>(1-15 bytes)"] --> ILD["Instruction Length<br/>Decoder"]
        ILD --> DECODE["Full Decoder"]
        DECODE --> XEDD["xed_decoded_inst_t<br/>Complete instruction info"]
    end
    
    subgraph "Decoded Information"
        XEDD --> ICLASS["Instruction Class<br/>(e.g., ADD, MOV)"]
        XEDD --> OPERANDS["Operand Information<br/>(registers, memory, immediates)"]
        XEDD --> ATTRIBUTES["Instruction Attributes<br/>(e.g., reads/writes flags)"]
        XEDD --> DISASM["Disassembly Text"]
    end
```

Sources: [examples/xed-examples-util.c:628-692](), [docsrc/xed-doc-top.txt:307-326]()

### 3. Encoder

XED provides two encoding interfaces:

1. **Generic Encoder**: A flexible interface that can encode any instruction based on a structured representation (`xed_encoder_request_t`)
2. **ENC2 Fast Encoder**: A high-performance interface with specialized functions for each instruction form

The encoding process involves:

1. Setting up an encoder request with instruction class, operands, and attributes
2. Converting the request into the appropriate binary representation
3. Generating the instruction bytes according to x86 encoding rules

Sources: [docsrc/xed-doc-top.txt:45-57](), [examples/xed-examples-util.c:696-784]()

### 4. Disassembly and Formatting

XED includes utilities for converting decoded instructions into human-readable assembly text. It supports multiple syntax formats:

- Intel syntax
- AT&T/SYSV syntax
- XED's internal format (with detailed resource information)

The disassembly process uses the decoded instruction information to generate appropriate text representation, including mnemonic, operands, and prefixes.

Sources: [examples/xed-examples-util.c:539-577](), [examples/xed.c:19-21]()

## Key Data Structures

XED's API is built around several core data structures:

### 1. xed_decoded_inst_t

The central data structure for representing a decoded instruction. It contains:

- Instruction class and category
- Operand information
- Addressing information
- Semantic details (flags affected, etc.)
- Machine mode and addressing width

```mermaid
graph TD
    subgraph "xed_decoded_inst_t"
        OPVALS["xed_operand_values_t<br/>Common operand fields"]
        INST["xed_inst_t<br/>Static instruction info"]
        OPERANDS["Operand array<br/>Ordered operands"]
        LENGTH["Instruction length"]
        IFORM["Instruction form"]
    end
    
    OPVALS --> REG["Register operands"]
    OPVALS --> MEM["Memory operands"]
    OPVALS --> IMM["Immediate values"]
    OPVALS --> DISP["Displacements"]
    
    INST --> ICLASS["Instruction class"]
    INST --> CATEGORY["Instruction category"]
    INST --> EXTENSION["ISA extension"]
    INST --> ATTRIBUTES["Instruction attributes"]
```

Sources: [docsrc/xed-doc-top.txt:312-326](), [examples/xed-examples-util.c:826-827]()

### 2. xed_encoder_request_t

The structure used to specify an instruction for encoding. It includes:

- Instruction class
- Operand specifications
- Machine mode and addressing width
- Explicit and implicit operands

Sources: [docsrc/xed-doc-top.txt:312-326](), [examples/xed-examples-util.c:724-726]()

## Instruction Set Architecture Support

XED supports the full x86 instruction set architecture, including:

| ISA Feature | Description | Support |
|-------------|-------------|---------|
| Legacy x86 | Base 16/32-bit instructions | Full support |
| Intel® 64 | 64-bit extensions | Full support |
| MMX | Multimedia extensions | Full support |
| SSE/SSE2/SSE3/SSSE3/SSE4 | Streaming SIMD Extensions | Full support |
| AVX/AVX2 | Advanced Vector Extensions | Full support |
| AVX-512 | 512-bit vector extensions | Full support |
| APX | Advanced Performance Extensions | Full support |
| MPX | Memory Protection Extensions | Full support |
| CET | Control-flow Enforcement Technology | Full support |
| AMX | Advanced Matrix Extensions | Full support |
| AVX10 | Converged vector ISA | Full support |

Sources: [docsrc/xed-doc-top.txt:291-306](), [docsrc/xed-doc-top.txt:251-290]()

## CPUID Feature Detection

XED provides a mechanism to map instructions to the processor features required to execute them. This is done through:

1. ISA sets that group related instructions
2. CPUID mappings that link ISA sets to specific processor capabilities
3. Chip models that define which features are available on specific processors

```mermaid
graph LR
    subgraph "Feature Detection System"
        INST["Instruction"] --> ISASET["ISA Set<br/>(e.g., AVX512F_512)"]
        ISASET --> CPUIDGROUP["CPUID Group<br/>(e.g., avx10_enabled + avx10_ver1)"]
        CPUIDGROUP --> CPUIDREC["CPUID Records<br/>(register, leaf, subleaf, bit)"]
        CPUIDREC --> CHIP["Chip Support<br/>(e.g., SPR, EMR)"]
    end
```

Sources: [docsrc/xed-doc-top.txt:330-373]()

## Usage Examples

XED can be used in various ways:

1. **As a library**: Integrate XED into your application for instruction analysis, transformation, or generation
2. **Command-line tool**: Use the `xed` command-line tool for disassembly and analysis
3. **Instruction encoder**: Generate machine code programmatically

Basic usage pattern for decoding:

```c
// Initialize XED tables
xed_tables_init();

// Set up machine state (mode, address width)
xed_state_t state;
xed_state_init(&state, XED_MACHINE_MODE_LONG_64, XED_ADDRESS_WIDTH_64b);

// Decode an instruction
xed_decoded_inst_t xedd;
xed_decoded_inst_zero_set_mode(&xedd, &state);
xed_error_enum_t error = xed_decode(&xedd, bytes, length);

// Access instruction information
if (error == XED_ERROR_NONE) {
    xed_iclass_enum_t iclass = xed_decoded_inst_get_iclass(&xedd);
    unsigned int length = xed_decoded_inst_get_length(&xedd);
    // ...
}
```

Basic usage pattern for encoding:

```c
// Initialize XED tables
xed_tables_init();

// Set up encoder request
xed_encoder_request_t req;
xed_encoder_request_zero_set_mode(&req, &state);
xed_encoder_request_set_iclass(&req, XED_ICLASS_ADD);
// Set operands...

// Encode the instruction
unsigned char buffer[XED_MAX_INSTRUCTION_BYTES];
unsigned int olen;
xed_error_enum_t error = xed_encode(&req, buffer, sizeof(buffer), &olen);
```

Sources: [examples/xed.c:45-65](), [examples/xed.c:103-149]()

## Performance Considerations

XED is designed for high performance, with several optimizations:

1. **Fast instruction length decoder**: Quickly determines instruction boundaries
2. **ENC2 specialized encoder**: Provides high-performance encoding for common cases
3. **Efficient data structures**: Minimizes memory usage and access patterns

For performance-critical applications, consider:

- Using the ENC2 encoder instead of the generic encoder
- Pre-allocating and reusing decoder/encoder objects
- Using the instruction length decoder when only length information is needed

Sources: [docsrc/xed-doc-top.txt:45-57](), [examples/xed-examples-util.c:50-64]()

## Thread Safety

XED is designed to be thread-safe. The library initialization (`xed_tables_init()`) must be called before any other XED functions, but it only needs to be called once per process. After initialization, multiple threads can use XED functions concurrently without additional synchronization.

Each thread should use its own `xed_decoded_inst_t` and `xed_encoder_request_t` objects.

Sources: [docsrc/xed-doc-top.txt:59-61]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [examples/xed_examples_mbuild.py](examples/xed_examples_mbuild.py)
- [mfile.py](mfile.py)
- [pysrc/read_xed_db.py](pysrc/read_xed_db.py)
- [scripts/apply_legal_header.py](scripts/apply_legal_header.py)
- [src/dec/xed-ild.c](src/dec/xed-ild.c)
- [tests/bulk-tests/avx512x-bulk-tests.txt](tests/bulk-tests/avx512x-bulk-tests.txt)
- [xed_build_common.py](xed_build_common.py)
- [xed_mbuild.py](xed_mbuild.py)

</details>



XED's build system is a Python-based orchestration framework built on the `mbuild` dependency-driven build system. The primary entry point `mfile.py` coordinates the main build orchestrator `xed_mbuild.py`, which manages code generation from instruction definition files, handles multiple target platforms and compilers, and produces libraries, examples, and documentation.

The build system serves as the critical bridge between the instruction definition data in page [3](#3) and the generated runtime code described in pages [4](#4) and [5](#5). For detailed build process configuration, see page [2.1](#2.1). For CI/CD workflows and packaging, see page [2.2](#2.2).

## Architecture Overview

The build system orchestrates the transformation of instruction definitions into executable libraries through a layered architecture centered around `mbuild`'s dependency-driven framework.

### Core Build System Architecture

```mermaid
graph TB
    subgraph "Entry Layer"
        mfile["mfile.py<br/>find_mbuild_import()<br/>work()"]
        examples_mfile["examples/xed_examples_mbuild.py<br/>mkenv()<br/>examples_work()"]
    end
    
    subgraph "Orchestration Layer"  
        xed_mbuild["xed_mbuild.py<br/>execute()<br/>work()"]
        xed_common["xed_build_common.py<br/>init()<br/>compiler setup"]
        generator_inputs["generator_inputs_t<br/>file concatenation<br/>command generation"]
    end
    
    subgraph "External Framework"
        mbuild["mbuild.env_t<br/>work_queue_t<br/>dag_t"]
    end
    
    subgraph "Code Generation Functions"
        run_decode_gen["run_decode_generator()<br/>generator.py orchestration"]
        run_encode_gen["run_encode_generator()<br/>read-encfile.py orchestration"] 
        run_encode2_gen["run_encode_generator2()<br/>enc2gen.py orchestration"]
        run_gen_prep["run_generator_preparation()<br/>file concatenation"]
    end
    
    mfile --> xed_mbuild
    examples_mfile --> xed_common
    xed_mbuild --> xed_common
    xed_mbuild --> generator_inputs
    xed_mbuild --> mbuild
    xed_mbuild --> run_gen_prep
    run_gen_prep --> run_decode_gen
    run_gen_prep --> run_encode_gen  
    run_gen_prep --> run_encode2_gen
```

Sources: [mfile.py:34-88](), [xed_mbuild.py:596-689](), [xed_mbuild.py:2830-2885](), [xed_mbuild.py:82-150](), [examples/xed_examples_mbuild.py:54-96]()

### Build Coordination Classes

The build system centers around key coordinator classes that manage different aspects of the build process:

| Class/Function | Location | Primary Responsibility |
|----------------|----------|----------------------|
| `generator_inputs_t` | [xed_mbuild.py:82-293]() | Input file management and command generation |
| `mkenv()` | [xed_mbuild.py:596-689]() | Environment creation and default configuration |
| `xed_args()` | [xed_mbuild.py:691-1068]() | Command line argument parsing and validation |
| `work()` | [xed_mbuild.py:2830-2885]() | Main build orchestration and generator coordination |

Sources: [xed_mbuild.py:82-293](), [xed_mbuild.py:596-689](), [xed_mbuild.py:691-1068](), [xed_mbuild.py:2830-2885]()

## Generator Input Management

The `generator_inputs_t` class serves as the central coordinator for managing input files and generating commands for the code generation pipeline.

### Input File Coordination

```mermaid
graph LR
    subgraph "Input File Types"
        dec_spine["'dec-spine'<br/>Decoder backbone"]
        dec_inst["'dec-instructions'<br/>Instruction definitions"]  
        enc_inst["'enc-instructions'<br/>Encoder instruction data"]
        patterns["'dec-patterns'<br/>'enc-patterns'<br/>Encoding patterns"]
        fields["'fields'<br/>Instruction fields"]
        chip_models["'chip-models'<br/>Processor definitions"]
    end
    
    subgraph "generator_inputs_t Methods"
        add_file["add_file(file_type, file_name, priority)"]
        concat_files["concatenate_input_files(env)"]
        decode_cmd["decode_command(xedsrc, extra_args)"]
        encode_cmd["encode_command(env, xedsrc, extra_args)"]
    end
    
    subgraph "Generated Commands"  
        gen_py["generator.py --spine --isa --patterns"]
        read_enc["read-encfile.py --isa --enc-patterns"]
        enc2_gen["enc2gen.py --xeddir --gendir"]
    end
    
    dec_spine --> add_file
    dec_inst --> add_file
    enc_inst --> add_file
    patterns --> add_file
    fields --> add_file
    chip_models --> add_file
    
    add_file --> concat_files
    concat_files --> decode_cmd
    concat_files --> encode_cmd
    
    decode_cmd --> gen_py
    encode_cmd --> read_enc
    encode_cmd --> enc2_gen
```

The `generator_inputs_t` class maintains separate file lists for each input type and supports priority-based file management through the `add_file()` method. Higher priority files replace lower priority ones for the same file type.

Sources: [xed_mbuild.py:82-150](), [xed_mbuild.py:197-203](), [xed_mbuild.py:204-237](), [xed_mbuild.py:239-264]()

## Code Generation Coordination

The build system coordinates three main code generation processes through dedicated runner functions that execute Python-based generators and manage their outputs.

### Generator Execution Functions

```mermaid
graph TD
    subgraph "Preparation Phase"
        run_gen_prep["run_generator_preparation(gc, env)<br/>concatenate_input_files()<br/>create intermediate files"]
    end
    
    subgraph "Generation Phase"
        run_decode["run_decode_generator(gc, env)<br/>execute generator.py<br/>capture output to DEC-OUT.txt"]
        run_encode["run_encode_generator(gc, env)<br/>execute read-encfile.py<br/>capture output to ENC-OUT.txt"]
        run_encode2["run_encode_generator2(args, env)<br/>execute enc2gen.py<br/>capture output to ENC2-OUT.txt"]
    end
    
    subgraph "Validation Phase"
        need_rebuild["need_to_rebuild(fn, sigfile)<br/>file_hashes_are_valid()<br/>dependency checking"]
        hash_files["mbuild.hash_files(list_of_files, hash_file)<br/>output file validation"]
    end
    
    run_gen_prep --> run_decode
    run_gen_prep --> run_encode
    run_gen_prep --> run_encode2
    
    need_rebuild --> run_decode
    need_rebuild --> run_encode
    need_rebuild --> run_encode2
    
    run_decode --> hash_files
    run_encode --> hash_files  
    run_encode2 --> hash_files
```

Each generator function executes its respective Python script with `mbuild.run_command()`, captures both stdout and stderr to build log files, and validates successful completion through return codes and output file hashing.

Sources: [xed_mbuild.py:294-304](), [xed_mbuild.py:312-347](), [xed_mbuild.py:349-373](), [xed_mbuild.py:390-416](), [xed_mbuild.py:418-427]()

## Environment and Configuration Management

The build system manages environment configuration through the `mkenv()` function which creates an `mbuild.env_t` instance with XED-specific defaults, and the `init()` function which configures compiler-specific settings.

### Environment Initialization

```mermaid
graph LR
    subgraph "Environment Creation"
        mkenv["mkenv()<br/>mbuild.env_t()<br/>set XED defaults"]
        xed_args_func["xed_args(env)<br/>add_option() calls<br/>parse_args()"]
    end
    
    subgraph "Compiler Configuration"  
        init_func["init(env)<br/>compiler detection<br/>security configuration"]
        set_gnu["set_env_gnu(env)<br/>C99, warnings, hardening"]
        set_clang["set_env_clang(env)<br/>GNU + clang-specific"]
        set_ms["set_env_ms(env)<br/>MSVC flags, security"]
    end
    
    subgraph "Security Hardening"
        gnu_secured["gnu_secured_build(env)<br/>stack protection<br/>position independent code"]
        security_match["security_level_match(env, level)<br/>conditional feature enabling"]
    end
    
    mkenv --> xed_args_func
    xed_args_func --> init_func
    init_func --> set_gnu
    init_func --> set_clang  
    init_func --> set_ms
    
    set_gnu --> gnu_secured
    gnu_secured --> security_match
```

The `standard_defaults` dictionary in `mkenv()` defines over 80 configuration options including architecture selections (`avx512`, `skl`, `spr`), security levels, and build modes.

Sources: [xed_mbuild.py:596-689](), [xed_mbuild.py:691-1068](), [xed_build_common.py:359-390](), [xed_build_common.py:159-217](), [xed_build_common.py:105-157]()

## mbuild Integration

The build system leverages the `mbuild` framework for dependency-driven compilation and work queue management. The integration points include environment management, dependency tracking, and parallel execution.

### mbuild Framework Integration

```mermaid
graph LR
    subgraph "mbuild Core Classes"
        mbuild_env["mbuild.env_t<br/>environment management<br/>compiler configuration"]
        work_queue["mbuild.work_queue_t<br/>parallel job execution<br/>dependency resolution"]
        dag["mbuild.dag_t<br/>build graph construction<br/>target dependencies"]
    end
    
    subgraph "XED Integration Points"
        find_mbuild["find_mbuild_import()<br/>locate mbuild directory<br/>modify sys.path"]
        hash_validation["mbuild.hash_files()<br/>mbuild.file_hashes_are_valid()<br/>incremental build support"]
        command_execution["mbuild.run_command()<br/>subprocess management<br/>output capture"]
    end
    
    subgraph "Build Outputs"
        generated_files["Generated C files<br/>dependency tracking<br/>timestamp validation"]
        compiled_objects["Compiled objects<br/>linking coordination<br/>library creation"]
    end
    
    find_mbuild --> mbuild_env
    mbuild_env --> work_queue
    work_queue --> dag
    
    hash_validation --> generated_files
    command_execution --> generated_files
    generated_files --> compiled_objects
```

The `find_mbuild_import()` function in `mfile.py` handles automatic mbuild location and Python path setup, making the build system self-contained when mbuild is available as a sibling directory.

Sources: [mfile.py:34-75](), [xed_mbuild.py:418-427](), [xed_mbuild.py:312-347](), [xed_mbuild.py:2830-2885]()

## Installation and Packaging

The build system can create complete installation packages through the install target. These packages include libraries, headers, examples, and documentation in a standardized directory structure.

### Kit Structure

```
xed-kit-name/
├── bin/           # Executables and DLLs
├── doc/           # Documentation
│   └── html/      # Doxygen output
├── examples/      # Example source code
├── include/       # Public header files
├── lib/           # Static/shared libraries
└── misc/          # Additional files
```

The kit creation process involves copying files, setting up proper library paths, and optionally creating compressed archives for distribution.

Sources: [docsrc/xed-build.txt:184-217](), [xed_mbuild.py:492-556](), [xed_build_common.py:440-467]()

## Dependencies and Requirements

The XED build system requires:

- **Python 3.9 or later**: Required for running the build scripts
- **mbuild framework**: Must be available as a sibling directory or in PYTHONPATH
- **Supported compiler**: GCC, Clang, or Visual Studio
- **Optional dependencies**: Doxygen for documentation, libelf/libdwarf for enhanced debugging

The `find_mbuild_import()` function in `mfile.py` automatically locates the mbuild framework, while the build system validates Python version requirements at startup.

Sources: [mfile.py:34-75](), [pysrc/genutil.py]() (referenced in check_python_version calls), [docsrc/xed-build.txt:120-121]()

---

# Page: Build Process and Configuration

# Build Process and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [VERSION](VERSION)
- [examples/xed_examples_mbuild.py](examples/xed_examples_mbuild.py)
- [mfile.py](mfile.py)
- [pysrc/read_xed_db.py](pysrc/read_xed_db.py)
- [scripts/apply_legal_header.py](scripts/apply_legal_header.py)
- [src/dec/xed-ild.c](src/dec/xed-ild.c)
- [tests/bulk-tests/avx512x-bulk-tests.txt](tests/bulk-tests/avx512x-bulk-tests.txt)
- [xed_build_common.py](xed_build_common.py)
- [xed_mbuild.py](xed_mbuild.py)

</details>



This document covers XED's build system architecture, configuration options, and the step-by-step build process. The build system is based on the `mbuild` framework and uses Python to orchestrate code generation, compilation, and packaging.

For information about CI/CD pipelines and automated testing, see page 2.2. For details about the specific code generation systems invoked during builds, see section 4.

## Build System Architecture

XED uses a sophisticated build system built on top of the `mbuild` framework. The system coordinates multiple code generation phases, compilation of generated code, and packaging of final deliverables.

```mermaid
graph TB
    mfile["mfile.py<br/>Entry Point"]
    xed_mbuild["xed_mbuild.py<br/>Main Build Orchestrator"]
    xbc["xed_build_common.py<br/>Build Utilities"]
    
    subgraph "Environment Setup"
        mkenv["mkenv()"]
        xed_args["xed_args()"]
        set_xed_defaults["set_xed_defaults()"]
    end
    
    subgraph "Code Generation"
        generator_inputs["generator_inputs_t"]
        run_decode_gen["run_decode_generator()"]
        run_encode_gen["run_encode_generator()"]
        run_encode2_gen["run_encode_generator2()"]
    end
    
    subgraph "Compilation & Packaging"
        work_queue["mbuild.work_queue_t"]
        dag["mbuild.dag_t"]
        compilation["C/C++ Compilation"]
        packaging["Library Packaging"]
    end
    
    mfile --> xed_mbuild
    xed_mbuild --> mkenv
    xed_mbuild --> xed_args
    xed_mbuild --> generator_inputs
    
    mkenv --> set_xed_defaults
    xed_args --> set_xed_defaults
    
    generator_inputs --> run_decode_gen
    generator_inputs --> run_encode_gen
    generator_inputs --> run_encode2_gen
    
    run_decode_gen --> work_queue
    run_encode_gen --> work_queue
    run_encode2_gen --> work_queue
    
    work_queue --> dag
    dag --> compilation
    compilation --> packaging
    
    xbc --> set_xed_defaults
    xbc --> compilation
```

**Sources:** [mfile.py:76-93](), [xed_mbuild.py:596-692](), [xed_build_common.py:349-384]()

## Main Build Entry Points

The build system provides several entry points depending on the use case:

### Primary Build Interface

The main build interface is through `mfile.py`, which serves as the entry point for all XED builds:

```mermaid
graph LR
    user["User Command"]
    mfile["mfile.py"]
    mbuild_setup["find_mbuild_import()"]
    xed_mbuild_exec["xed_mbuild.execute()"]
    
    user --> mfile
    mfile --> mbuild_setup
    mbuild_setup --> xed_mbuild_exec
    
    subgraph "Environment Detection"
        python_check["genutil.check_python_version()"]
        mbuild_import["import mbuild"]
        path_setup["sys.path setup"]
    end
    
    mbuild_setup --> python_check
    python_check --> mbuild_import
    mbuild_import --> path_setup
```

**Key Functions:**
- `work()` - Main orchestration function in `mfile.py`
- `find_mbuild_import()` - Locates and imports the mbuild framework
- `xed_mbuild.execute()` - Primary build execution function

### Examples Build Interface

For building examples independently, XED provides a separate entry point:

| Interface | File | Primary Function | Purpose |
|-----------|------|------------------|---------|
| Main Build | `mfile.py` | `work()` | Complete XED library build |
| Examples Only | `examples/xed_examples_mbuild.py` | `execute()` | Examples compilation only |

**Sources:** [mfile.py:76-93](), [examples/xed_examples_mbuild.py:494-505]()

## Build Configuration System

XED's configuration system is implemented through the `generator_inputs_t` class and environment variables:

```mermaid
graph TB
    subgraph "Configuration Sources"
        cmdline["Command Line Arguments"]
        defaults["Standard Defaults"]
        env_vars["Environment Variables"]
    end
    
    subgraph "Configuration Processing"
        env_t["mbuild.env_t"]
        xed_defaults["env['xed_defaults']"]
        process_settings["env.process_user_settings()"]
    end
    
    subgraph "Configuration Categories"
        arch_config["Architecture Settings<br/>--host-cpu, --arch"]
        compiler_config["Compiler Settings<br/>--compiler, --opt, --debug"]
        feature_config["ISA Features<br/>--no-avx, --no-avx512, etc."]
        build_config["Build Options<br/>--encoder, --decoder, --shared"]
        security_config["Security Settings<br/>--security-level"]
    end
    
    cmdline --> env_t
    defaults --> xed_defaults
    env_vars --> env_t
    
    env_t --> process_settings
    xed_defaults --> process_settings
    
    process_settings --> arch_config
    process_settings --> compiler_config
    process_settings --> feature_config
    process_settings --> build_config
    process_settings --> security_config
```

### Major Configuration Categories

#### ISA Feature Configuration
XED supports extensive processor feature selection through command-line flags:

| Option | Default | Description |
|--------|---------|-------------|
| `--no-avx` | `avx=True` | Disable AVX instructions |
| `--no-avx512` | `avx512=True` | Disable AVX-512 instructions |
| `--no-mpx` | `mpx=True` | Disable MPX instructions |
| `--no-cet` | `cet=True` | Disable CET instructions |
| `--no-amd` | `amd_enabled=True` | Disable AMD-specific instructions |

#### Build Type Configuration
| Option | Default | Description |
|--------|---------|-------------|
| `--encoder` | `encoder=True` | Enable instruction encoding |
| `--decoder` | `decoder=True` | Enable instruction decoding |
| `--enc2` | `enc2=False` | Enable fast encoder generation |
| `--shared` | `shared=False` | Build shared libraries |

#### Security Configuration
| Option | Default | Description |
|--------|---------|-------------|
| `--security-level` | `security_level=2` | Security build level (1-3) |
| `--use-werror` | `use_werror=True` | Treat warnings as errors |
| `--pedantic` | `pedantic=True` | Enable pedantic compiler flags |

**Sources:** [xed_mbuild.py:602-688](), [xed_mbuild.py:694-988]()

## Build Process Flow

The XED build process follows a well-defined sequence coordinated by `xed_mbuild.py`:

```mermaid
graph TD
    start["Build Start"]
    env_setup["Environment Setup<br/>mkenv() + xed_args()"]
    
    subgraph "Preparation Phase"
        input_setup["generator_inputs_t setup"]
        file_concat["concatenate_input_files()"]
        prep_gen["run_generator_preparation()"]
    end
    
    subgraph "Code Generation Phase"
        decode_check{"Need decode<br/>rebuild?"}
        encode_check{"Need encode<br/>rebuild?"}
        enc2_check{"Need enc2<br/>rebuild?"}
        
        decode_gen["run_decode_generator()"]
        encode_gen["run_encode_generator()"]
        enc2_gen["run_encode_generator2()"]
    end
    
    subgraph "Compilation Phase"  
        lib_compile["Library Compilation"]
        examples_compile["Examples Compilation"] 
        tests_compile["Tests Compilation"]
    end
    
    subgraph "Packaging Phase"
        install_kit["Install Kit Creation"]
        work_kit["Working Kit Creation"]
        docs["Documentation Generation"]
    end
    
    start --> env_setup
    env_setup --> input_setup
    input_setup --> file_concat
    file_concat --> prep_gen
    
    prep_gen --> decode_check
    prep_gen --> encode_check  
    prep_gen --> enc2_check
    
    decode_check -->|Yes| decode_gen
    encode_check -->|Yes| encode_gen
    enc2_check -->|Yes| enc2_gen
    
    decode_gen --> lib_compile
    encode_gen --> lib_compile
    enc2_gen --> lib_compile
    
    lib_compile --> examples_compile
    lib_compile --> tests_compile
    
    examples_compile --> install_kit
    tests_compile --> work_kit
    work_kit --> docs
```

### Phase Details

#### 1. Environment Setup Phase
The build begins with environment configuration through `mkenv()` and `xed_args()`:

- **Python Version Check**: Ensures Python 3.9 or later
- **Mbuild Import**: Locates and imports the mbuild framework  
- **Default Configuration**: Sets up standard build defaults
- **Argument Parsing**: Processes command-line options

#### 2. Code Generation Phase
Three separate generators create the runtime code:

- **Decode Generator**: `run_decode_generator()` - Creates instruction decoding logic
- **Encode Generator**: `run_encode_generator()` - Creates standard encoding logic  
- **Enc2 Generator**: `run_encode_generator2()` - Creates fast encoding functions

Each generator checks for rebuilds using hash files:
```python
def need_to_rebuild(fn, sigfile):
    if not os.path.exists(fn):
        return True
    list_of_files = read_file_list(fn)
    if mbuild.file_hashes_are_valid(list_of_files, sigfile):
        return False
    return True
```

#### 3. Compilation Phase
The build system uses `mbuild.work_queue_t` for parallel compilation:

- **Dependency Analysis**: Creates directed acyclic graph (DAG) of build dependencies
- **Parallel Execution**: Compiles multiple targets concurrently
- **Error Handling**: Configurable error stopping via `die_on_errors`

**Sources:** [xed_mbuild.py:294-416](), [xed_mbuild.py:418-427]()

## Build Targets

XED supports multiple build targets through the `targets` configuration option:

### Primary Targets

| Target | Description | Key Functions |
|--------|-------------|---------------|
| `install` | Create installation kit | `create_install_kit()` |
| `examples` | Build example programs | `build_examples()` |
| `doc` | Generate documentation | `create_doxygen_api_documentation()` |
| `doc-build` | Build manual | `make_doxygen_build()` |
| `apply-header` | Apply legal headers | `legal_header_tagging()` |

### Generator Targets

The build system includes specific targets for code generation debugging:

```mermaid
graph LR
    subgraph "Generator Targets"
        gen_prep["Generator Preparation"]
        dec_gen["Decode Generation"] 
        enc_gen["Encode Generation"]
        enc2_gen["Enc2 Generation"]
    end
    
    subgraph "Output Artifacts"
        dec_files["Decode C Files<br/>xed3-phash.h, etc."]
        enc_files["Encode C Files<br/>Pattern matching"]
        enc2_files["Enc2 C Files<br/>xed_enc_*_functions"]
    end
    
    gen_prep --> dec_gen
    gen_prep --> enc_gen
    gen_prep --> enc2_gen
    
    dec_gen --> dec_files
    enc_gen --> enc_files  
    enc2_gen --> enc2_files
```

### Clean Targets

The build system provides comprehensive cleanup through `xed_remove_files_glob()`:

- **Build Directory Removal**: Removes entire `build_dir` if not `.` or `..`
- **Selective Cleaning**: Individual file pattern cleanup
- **Safety Checks**: Prevents accidental deletion of source directories

**Sources:** [xed_mbuild.py:431-474](), [xed_build_common.py:334-345]()

## Advanced Configuration

### Compiler-Specific Settings

XED provides detailed compiler configuration through `xed_build_common.py`:

```mermaid
graph TB
    subgraph "Compiler Detection"
        compiler_var["env['compiler']"]
        version_check["Version Detection"]
    end
    
    subgraph "GNU/Clang Configuration"
        gnu_flags["set_env_gnu()"]
        security_gnu["gnu_secured_build()"]
        clang_flags["set_env_clang()"]
    end
    
    subgraph "Microsoft Configuration"  
        ms_flags["set_env_ms()"]
        security_ms["MS Security Features"]
    end
    
    subgraph "Security Enhancements"
        level1["Level 1: Basic"]
        level2["Level 2: Enhanced"]
        level3["Level 3: Maximum"]
    end
    
    compiler_var --> gnu_flags
    compiler_var --> ms_flags
    compiler_var --> clang_flags
    
    gnu_flags --> security_gnu
    ms_flags --> security_ms
    
    security_gnu --> level1
    security_gnu --> level2
    security_ms --> level2
    security_ms --> level3
```

### Extension System

XED supports build-time extensions through the `--ext` and `--extf` options:

- **Individual Extensions**: `--ext pattern-name:file-name.txt`
- **Extension Files**: `--extf config-file.txt` 
- **XED Extensions Directory**: `--xedext-dir path/to/extensions`

This allows users to add custom instruction definitions without modifying core XED files.

**Sources:** [xed_build_common.py:159-288](), [xed_mbuild.py:768-796]()

---

# Page: CI/CD and Packaging

# CI/CD and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [datafiles/avx10-2/files.cfg](datafiles/avx10-2/files.cfg)
- [docsrc/Doxyfile.build](docsrc/Doxyfile.build)
- [docsrc/xed-build.txt](docsrc/xed-build.txt)
- [docsrc/xed-doc-top.txt](docsrc/xed-doc-top.txt)
- [misc/ci-branches.txt](misc/ci-branches.txt)
- [scripts/send_sms.py](scripts/send_sms.py)
- [scripts/zmail.py](scripts/zmail.py)
- [tests/tests-avx512/test-00028/cmd](tests/tests-avx512/test-00028/cmd)
- [tests/tests-avx512/test-00028/codes](tests/tests-avx512/test-00028/codes)

</details>



This document covers XED's continuous integration, continuous deployment (CI/CD), and package distribution systems. It explains the automated build processes, testing frameworks, notification systems, and kit generation mechanisms that support XED's development workflow.

For information about the core build process and configuration, see [Build Process and Configuration](#2.1). For details about the testing framework structure and validation systems, see [Testing Framework](#7).

## Build System Integration

XED's CI/CD pipeline is built around the mbuild-based build system, providing automated compilation, testing, and packaging capabilities. The system uses the same `mfile.py` entry point for both local development and automated builds.

```mermaid
graph TD
    subgraph "CI/CD Build Pipeline"
        TRIGGER["Build Trigger<br/>Git push/PR"]
        CHECKOUT["Source Checkout<br/>xed + mbuild repos"]
        BUILD["Build Execution<br/>mfile.py"]
        TEST["Test Execution<br/>mfile.py tests"]
        DOC["Documentation<br/>mfile.py doc"]
        PACKAGE["Kit Generation<br/>mfile.py install"]
        NOTIFY["Build Notifications<br/>send_sms.py, zmail.py"]
    end
    
    subgraph "Build Targets"
        CORE["Core Library<br/>libxed.a/libxed.so"]
        EXAMPLES["Example Programs<br/>obj/examples/"]
        KITS["Distribution Kits<br/>kits/xed-install-*"]
        DOCS["HTML Documentation<br/>doc/html/"]
    end
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> BUILD
    BUILD --> CORE
    BUILD --> TEST
    TEST --> DOC
    DOC --> DOCS
    DOC --> PACKAGE
    PACKAGE --> KITS
    PACKAGE --> EXAMPLES
    TEST --> NOTIFY
    PACKAGE --> NOTIFY
```

**Sources:** [README.md:12-49](), [docsrc/xed-build.txt:123-135]()

## Dependency Management and Branch Tracking

XED maintains explicit dependency tracking for CI/CD through branch configuration files that specify required upstream repositories and their target branches.

```mermaid
graph LR
    subgraph "Repository Dependencies"
        CI_CONFIG["ci-branches.txt<br/>Dependency Specification"]
        XEDEXT["xedext repository<br/>main branch"]
        MBUILD["mbuild repository<br/>main branch"]
        XED["xed repository<br/>current branch"]
    end
    
    CI_CONFIG --> XEDEXT
    CI_CONFIG --> MBUILD
    XEDEXT --> XED
    MBUILD --> XED
```

The dependency specification in [misc/ci-branches.txt:1-2]() defines the required upstream repositories:
- `xedext main` - Extension framework dependency
- `mbuild main` - Build system dependency

**Sources:** [misc/ci-branches.txt:1-3]()

## Automated Testing Framework

XED's CI/CD system incorporates comprehensive test automation with organized test suites and standardized test execution patterns.

```mermaid
graph TB
    subgraph "Test Organization"
        TEST_ROOT["tests/"]
        AVX512_TESTS["tests-avx512/<br/>AVX512 instruction tests"]
        TEST_DIRS["test-00000/ to test-N/<br/>Individual test cases"]
    end
    
    subgraph "Test Execution Structure"
        CMD_FILE["cmd<br/>Test command specification"]
        CODES_FILE["codes<br/>Test classification"]
        EXPECTED["Expected outputs<br/>Reference data"]
        RUNNER["Test runner<br/>run-cmd.py automation"]
    end
    
    TEST_ROOT --> AVX512_TESTS
    AVX512_TESTS --> TEST_DIRS
    TEST_DIRS --> CMD_FILE
    TEST_DIRS --> CODES_FILE
    TEST_DIRS --> EXPECTED
    RUNNER --> TEST_DIRS
```

Each test case follows a standardized structure with command specifications in [tests/tests-avx512/test-00028/cmd:1]() and classification codes in [tests/tests-avx512/test-00028/codes:1](). The testing framework automatically executes these tests as part of the CI/CD pipeline.

**Sources:** [tests/tests-avx512/test-00028/cmd:1-2](), [tests/tests-avx512/test-00028/codes:1-2]()

## Build Notification System

XED implements automated notification systems for CI/CD build status reporting through email and SMS gateways, enabling real-time build failure alerts and status updates.

```mermaid
graph TD
    subgraph "Notification Components"
        BUILD_EVENT["Build Event<br/>Success/Failure"]
        SMS_NOTIF["send_sms.py<br/>SMS notification"]
        EMAIL_NOTIF["zmail.py<br/>Email notification"]
    end
    
    subgraph "Configuration"
        SMS_PHONE["SMS_PHONE<br/>Environment variable"]
        SMTP_HOST["SMTP_HOST<br/>Mail server config"]
        REPLYTO["REPLYTO<br/>Reply address config"]
    end
    
    subgraph "Delivery Methods"
        EMAIL_GATEWAY["Email to SMS Gateway<br/>_send_email_gateway()"]
        DIRECT_EMAIL["Direct Email<br/>SMTP delivery"]
        INTEL_SMTP["Intel SMTP Servers<br/>ecsmtp.hd.intel.com<br/>ecsmtp.iil.intel.com"]
    end
    
    BUILD_EVENT --> SMS_NOTIF
    BUILD_EVENT --> EMAIL_NOTIF
    SMS_PHONE --> SMS_NOTIF
    SMS_NOTIF --> EMAIL_GATEWAY
    EMAIL_NOTIF --> DIRECT_EMAIL
    SMTP_HOST --> DIRECT_EMAIL
    DIRECT_EMAIL --> INTEL_SMTP
    REPLYTO --> DIRECT_EMAIL
```

The notification system supports multiple delivery methods:

- **SMS Notifications**: The `send()` function in [scripts/send_sms.py:44-49]() sends messages via email-to-SMS gateway using the `SMS_PHONE` environment variable
- **Email Notifications**: The `mail()` function in [scripts/zmail.py:173-198]() handles direct email delivery with SMTP server fallback logic
- **Server Configuration**: Automatic fallback between Intel SMTP servers defined in [scripts/zmail.py:68-73]()

**Sources:** [scripts/send_sms.py:26-49](), [scripts/zmail.py:66-198]()

## Package Generation and Kit Creation

XED's packaging system automatically generates distributable kits with standardized directory structures, supporting both development and production deployment scenarios.

```mermaid
graph TB
    subgraph "Kit Generation Process"
        BUILD_COMPLETE["Build Completion<br/>Libraries + Examples"]
        INSTALL_TARGET["mfile.py install<br/>Kit assembly"]
        KIT_STRUCTURE["Kit Directory Structure<br/>Standardized layout"]
    end
    
    subgraph "Kit Components"
        BIN_DIR["bin/<br/>Executables + DLLs"]
        LIB_DIR["lib/<br/>Static libraries<br/>libxed.a"]
        INCLUDE_DIR["include/<br/>Public headers<br/>Generated + static"]
        DOC_DIR["doc/html/<br/>Generated documentation"]
        EXAMPLES_DIR["examples/<br/>Source + binaries"]
        MISC_DIR["misc/<br/>Additional files"]
    end
    
    subgraph "Distribution Options"
        LOCAL_KIT["kits/xed-install-*<br/>Local installation"]
        ZIP_DIST["ZIP archive<br/>mfile.py install zip"]
        SHARED_BUILD["Shared library kit<br/>--shared option"]
    end
    
    BUILD_COMPLETE --> INSTALL_TARGET
    INSTALL_TARGET --> KIT_STRUCTURE
    KIT_STRUCTURE --> BIN_DIR
    KIT_STRUCTURE --> LIB_DIR
    KIT_STRUCTURE --> INCLUDE_DIR
    KIT_STRUCTURE --> DOC_DIR
    KIT_STRUCTURE --> EXAMPLES_DIR
    KIT_STRUCTURE --> MISC_DIR
    
    KIT_STRUCTURE --> LOCAL_KIT
    KIT_STRUCTURE --> ZIP_DIST
    KIT_STRUCTURE --> SHARED_BUILD
```

The kit generation process creates a standardized directory structure as documented in [docsrc/xed-build.txt:202-210](). The packaging system supports multiple distribution formats:

- **Standard Kits**: Created with `./mfile.py install` in the `kits/` directory
- **ZIP Archives**: Generated with `./mfile.py install zip` for easy distribution
- **Example Integration**: Built with `./mfile.py examples install zip` to include compiled examples

**Sources:** [README.md:21-46](), [docsrc/xed-build.txt:184-217]()

## Documentation Automation

The CI/CD pipeline includes automated documentation generation using Doxygen, producing comprehensive API documentation and build guides for each release.

```mermaid
graph LR
    subgraph "Documentation Pipeline"
        DOC_SOURCES["Documentation Sources<br/>docsrc/*.txt"]
        DOXYGEN_CONFIG["Doxyfile.build<br/>Generation configuration"]
        DOC_BUILD["mfile.py doc<br/>Documentation build"]
        HTML_OUTPUT["HTML Documentation<br/>doc/html/"]
    end
    
    subgraph "Content Types"
        BUILD_GUIDE["Build Guide<br/>xed-build.txt"]
        API_DOCS["API Documentation<br/>xed-doc-top.txt"]
        EXAMPLES_DOC["Example Documentation<br/>Extracted from sources"]
    end
    
    DOC_SOURCES --> DOXYGEN_CONFIG
    BUILD_GUIDE --> DOC_SOURCES
    API_DOCS --> DOC_SOURCES
    DOXYGEN_CONFIG --> DOC_BUILD
    DOC_BUILD --> HTML_OUTPUT
    EXAMPLES_DOC --> HTML_OUTPUT
```

The documentation system uses Doxygen configuration in [docsrc/Doxyfile.build]() with the following key settings:

- **Project Name**: `Intel® XED-BUILD` as specified in [docsrc/Doxyfile.build:37]()
- **Output Directory**: Configured via `$(XED_GENDOC)` environment variable in [docsrc/Doxyfile.build:50]()
- **Source Processing**: Includes build documentation from [docsrc/Doxyfile.build:401]()
- **Example Integration**: Processes example code from the examples directory in [docsrc/Doxyfile.build:439]()

**Sources:** [docsrc/Doxyfile.build:37-50](), [docsrc/Doxyfile.build:401-439](), [docsrc/xed-build.txt:130-131]()

---

# Page: Instruction Database

# Instruction Database

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/avx/vex-maps.txt](datafiles/avx/vex-maps.txt)
- [datafiles/avx512f/evex-maps.txt](datafiles/avx512f/evex-maps.txt)
- [datafiles/cpuid.xed.txt](datafiles/cpuid.xed.txt)
- [datafiles/xed-base-maps.txt](datafiles/xed-base-maps.txt)
- [datafiles/xed-chips.txt](datafiles/xed-chips.txt)
- [datafiles/xed-isa.txt](datafiles/xed-isa.txt)
- [pysrc/classifier.py](pysrc/classifier.py)
- [pysrc/map_info_rdr.py](pysrc/map_info_rdr.py)
- [src/common/xed-chip-modes.c](src/common/xed-chip-modes.c)

</details>



## Purpose and Scope

The Instruction Database is the foundational data layer that drives XED's code generation system. It contains comprehensive definitions of x86 instruction sets, encoding patterns, chip models, and architectural features that are transformed into optimized C runtime libraries. This database encompasses instruction definitions, encoding maps, chip feature matrices, and ISA extension specifications.

For information about how this database drives code generation, see [Code Generation Systems](#4). For details about the runtime APIs that consume the generated code, see [Runtime APIs](#5).

## Database Components Overview

The instruction database consists of several interconnected components that together define the complete x86 instruction set architecture:

```mermaid
graph TB
    subgraph "Core Instruction Definitions"
        ISA_BASE["xed-isa.txt<br/>Base x86 instructions"]
        ISA_AVX["avx-isa.txt<br/>AVX extensions"]  
        ISA_AVX512["avx512-*.txt<br/>AVX-512 variants"]
        ISA_AVX10["avx10-*.txt<br/>AVX10.2 extensions"]
    end
    
    subgraph "Encoding Maps"
        BASE_MAPS["xed-base-maps.txt<br/>Legacy encoding maps"]
        VEX_MAPS["vex-maps.txt<br/>VEX encoding space"]
        EVEX_MAPS["evex-maps.txt<br/>EVEX encoding space"]
    end
    
    subgraph "Architecture Definitions"
        CHIPS["xed-chips.txt<br/>Processor models"]
        CPUID["cpuid.xed.txt<br/>Feature detection bits"]
        FIELDS["xed-fields.txt<br/>Operand definitions"]
    end
    
    subgraph "Generated Structures"
        MAP_READER["map_info_rdr.py<br/>Map processing"]
        CLASSIFIER["classifier.py<br/>ISA classification"]
        CHIP_MODES["xed-chip-modes.c<br/>Runtime behavior"]
    end
    
    ISA_BASE --> MAP_READER
    ISA_AVX --> CLASSIFIER
    ISA_AVX512 --> CLASSIFIER
    ISA_AVX10 --> CLASSIFIER
    
    BASE_MAPS --> MAP_READER
    VEX_MAPS --> MAP_READER
    EVEX_MAPS --> MAP_READER
    
    CHIPS --> CHIP_MODES
    CPUID --> CHIP_MODES
    FIELDS --> MAP_READER
```

**Sources:** [datafiles/xed-isa.txt:1-100](), [pysrc/map_info_rdr.py:58-128](), [datafiles/xed-chips.txt:1-107](), [pysrc/classifier.py:99-143](), [src/common/xed-chip-modes.c:27-137]()

## Instruction Definition Format

The core instruction definitions follow a structured format that captures all aspects of x86 instruction encoding and behavior:

| Field | Description | Example |
|-------|-------------|---------|
| `ICLASS` | Instruction mnemonic | `FADD`, `VADDPD` |
| `ATTRIBUTES` | Instruction properties | `NOTSX`, `VEX`, `EVEX` |
| `CATEGORY` | Functional grouping | `X87_ALU`, `AVX512_VFMA` |
| `EXTENSION` | ISA extension | `X87`, `AVX512F` |
| `ISA_SET` | Feature set identifier | `AVX512F_512`, `SSE2` |
| `PATTERN` | Encoding bit pattern | `0xD8 MOD[mm] REG[000]` |
| `OPERANDS` | Operand specifications | `REG0=XED_REG_ST0:rw` |

Each instruction definition in `xed-isa.txt` follows this structure, with multiple patterns possible per instruction class to handle different addressing modes and operand combinations.

**Sources:** [datafiles/xed-isa.txt:22-30](), [datafiles/xed-isa.txt:92-100]()

## Encoding Space Management

XED organizes instruction encodings into distinct spaces, each with specific characteristics and constraints:

```mermaid
graph LR
    subgraph "Encoding Spaces"
        LEGACY["legacy<br/>space_id: 0<br/>Traditional x86"]
        VEX["vex<br/>space_id: 1<br/>VEX prefixed"]
        EVEX["evex<br/>space_id: 2<br/>EVEX prefixed"]
        XOP["xop<br/>space_id: 3<br/>AMD XOP"]
    end
    
    subgraph "Map Information"
        MAP_INFO["map_info_t<br/>• map_name<br/>• space<br/>• map_id<br/>• search_pattern"]
    end
    
    subgraph "Runtime Functions"
        ILD_FUNCS["xed_ild_has_*<br/>• modrm detection<br/>• disp detection<br/>• imm detection"]
        MAP_VALID["xed_ild_map_valid_*<br/>Valid map checking"]
    end
    
    LEGACY --> MAP_INFO
    VEX --> MAP_INFO
    EVEX --> MAP_INFO
    XOP --> MAP_INFO
    
    MAP_INFO --> ILD_FUNCS
    MAP_INFO --> MAP_VALID
```

The `map_info_rdr.py` system processes encoding map definitions and generates optimized lookup functions for instruction length decoding and pattern matching.

**Sources:** [pysrc/map_info_rdr.py:34-51](), [pysrc/map_info_rdr.py:287-384](), [datafiles/xed-base-maps.txt:19-24](), [datafiles/avx/vex-maps.txt:19-23](), [datafiles/avx512f/evex-maps.txt:19-23]()

## Chip Model and Feature System

The database maintains a comprehensive chip model system that defines processor capabilities and ISA extension support:

```mermaid
graph TB
    subgraph "Chip Definitions"
        CHIP_TXT["xed-chips.txt<br/>Processor models<br/>Feature inheritance"]
        CPUID_TXT["cpuid.xed.txt<br/>CPUID bit mappings<br/>Feature detection"]
    end
    
    subgraph "Feature Processing"
        CHIP_MODES["xed-chip-modes.c<br/>set_chip_modes()"]
        FEATURE_TEST["xed_test_features()<br/>Runtime feature checks"]
    end
    
    subgraph "Generated Tables"
        CHIP_FEATURES["xed-chip-features-table<br/>Feature lookup tables"]
        ISA_MAPPINGS["ISA_SET -> CPUID mappings"]
    end
    
    CHIP_TXT --> CHIP_MODES
    CPUID_TXT --> FEATURE_TEST
    
    CHIP_MODES --> CHIP_FEATURES
    FEATURE_TEST --> ISA_MAPPINGS
```

Chip definitions support inheritance through `ALL_OF(chip_name)` and exclusion through `NOT(feature_name)` macros, enabling precise modeling of processor variations.

**Sources:** [datafiles/xed-chips.txt:25-107](), [datafiles/cpuid.xed.txt:18-75](), [src/common/xed-chip-modes.c:72-111]()

## ISA Classification System

The database drives an automated classification system that categorizes instructions by architectural family:

```mermaid
graph LR
    subgraph "Input Processing"
        INST_DEF["Instruction Definitions<br/>ISA_SET field analysis"]
        PATTERN_MATCH["Pattern Matching<br/>Regex-based detection"]
    end
    
    subgraph "Classification Categories"
        SSE_SET["SSE Instructions<br/>sse_isa_sets"]
        AVX_SET["AVX Instructions<br/>avx_isa_sets"] 
        AVX512_SET["AVX512 Instructions<br/>avx512_isa_sets"]
        AMX_SET["AMX Instructions<br/>amx_isa_sets"]
        APX_SET["APX Instructions<br/>apx_isa_sets"]
    end
    
    subgraph "Generated Functions"
        CLASSIFIERS["xed_classify_*<br/>• xed_classify_sse<br/>• xed_classify_avx<br/>• xed_classify_avx512<br/>• xed_classify_amx<br/>• xed_classify_apx"]
    end
    
    INST_DEF --> PATTERN_MATCH
    PATTERN_MATCH --> SSE_SET
    PATTERN_MATCH --> AVX_SET
    PATTERN_MATCH --> AVX512_SET
    PATTERN_MATCH --> AMX_SET
    PATTERN_MATCH --> APX_SET
    
    SSE_SET --> CLASSIFIERS
    AVX_SET --> CLASSIFIERS
    AVX512_SET --> CLASSIFIERS
    AMX_SET --> CLASSIFIERS
    APX_SET --> CLASSIFIERS
```

The classifier automatically detects instruction families using pattern matching on `ISA_SET` field values and generates optimized switch-based classification functions.

**Sources:** [pysrc/classifier.py:77-97](), [pysrc/classifier.py:112-133](), [pysrc/classifier.py:134-142]()

## Database Integration Points

The instruction database integrates with XED's broader architecture through well-defined interfaces:

| Integration Point | Database Component | Generated Output |
|-------------------|-------------------|------------------|
| Instruction Length Decoder | Encoding maps, patterns | `xed-ild.c` functions |
| Fast Encoder (ENC2) | Instruction patterns | Direct encoding functions |
| Decoder Core | Complete ISA definitions | Pattern matching tables |
| Feature Detection | Chip models, CPUID | Runtime capability checks |
| API Classification | ISA sets | Instruction family queries |

The database serves as the single source of truth for all x86 architectural knowledge in XED, ensuring consistency across encoding, decoding, and analysis operations.

**Sources:** [pysrc/map_info_rdr.py:210-436](), [pysrc/classifier.py:27-74](), [src/common/xed-chip-modes.c:64-137]()

---

# Page: Core ISA Definitions

# Core ISA Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/cpuid.xed.txt](datafiles/cpuid.xed.txt)
- [datafiles/xed-chips.txt](datafiles/xed-chips.txt)
- [datafiles/xed-isa.txt](datafiles/xed-isa.txt)
- [pysrc/classifier.py](pysrc/classifier.py)
- [src/common/xed-chip-modes.c](src/common/xed-chip-modes.c)

</details>



This document covers the foundational instruction set architecture definitions that drive XED's code generation pipeline. It focuses on the base x86 instruction definitions, classification systems, and chip feature detection mechanisms stored in structured data files. For information about AVX and vector extensions, see [AVX and Vector Extensions](#3.2). For details about instruction encoding maps and chip-specific compatibility, see [Instruction Maps and Chip Models](#3.3).

## ISA Definition Structure

The core x86 instruction definitions are stored in [datafiles/xed-isa.txt](), using a structured format that captures all essential instruction properties. Each instruction entry contains fields that define encoding patterns, operand specifications, flag effects, and architectural constraints.

### Instruction Entry Format

```mermaid
graph TD
    ENTRY["Instruction Entry"]
    ICLASS["ICLASS: Instruction Name"]
    PATTERN["PATTERN: Encoding Specification"]
    OPERANDS["OPERANDS: Operand Definitions"]
    FLAGS["FLAGS: Flag Effects"]
    ATTRS["ATTRIBUTES: Instruction Properties"]
    EXT["EXTENSION: ISA Extension"]
    CAT["CATEGORY: Instruction Category"]
    
    ENTRY --> ICLASS
    ENTRY --> PATTERN
    ENTRY --> OPERANDS
    ENTRY --> FLAGS
    ENTRY --> ATTRS
    ENTRY --> EXT
    ENTRY --> CAT
    
    PATTERN --> OPCODE["Opcode Bytes"]
    PATTERN --> MODRM["ModRM Encoding"]
    PATTERN --> PREFIX["Prefix Requirements"]
    
    OPERANDS --> REG["Register Operands"]
    OPERANDS --> MEM["Memory Operands"]
    OPERANDS --> IMM["Immediate Values"]
    
    FLAGS --> MUST["Required Flag Effects"]
    FLAGS --> TEST["Flag Test Conditions"]
```

Sources: [datafiles/xed-isa.txt:20-30](), [datafiles/xed-isa.txt:98-109]()

The instruction definitions follow a structured format where each instruction block contains mandatory and optional fields:

| Field | Purpose | Example |
|-------|---------|---------|
| `ICLASS` | Instruction mnemonic | `FADD`, `FMUL`, `MOV` |
| `PATTERN` | Binary encoding specification | `0xD8 MOD[mm] REG[0b000] RM[nnn]` |
| `OPERANDS` | Operand type and access patterns | `REG0=XED_REG_ST0:rw:IMPL:f80` |
| `FLAGS` | Flag register effects | `MUST [ fc0-u fc1-mod fc2-u ]` |
| `EXTENSION` | ISA extension category | `X87`, `SSE`, `AVX512F` |
| `CATEGORY` | Functional grouping | `X87_ALU`, `LOGICAL`, `BITBYTE` |

Sources: [datafiles/xed-isa.txt:22-29](), [datafiles/xed-isa.txt:92-99]()

## Instruction Classification System

XED generates classification functions that categorize instructions by architectural extension families. The classification system enables runtime detection of instruction capabilities and feature requirements.

```mermaid
graph TB
    subgraph "Classification Generation"
        CLASSIFIER["classifier.py"]
        WORK["work() function"]
        EMIT["_emit_function()"]
    end
    
    subgraph "ISA Set Collections"
        SSE["sse_isa_sets"]
        AVX["avx_isa_sets"]
        AVX512["avx512_isa_sets"]
        AMX["amx_isa_sets"]
        APX["apx_isa_sets"]
    end
    
    subgraph "Generated Functions"
        SSE_FUNC["xed_classify_sse()"]
        AVX_FUNC["xed_classify_avx()"]
        AVX512_FUNC["xed_classify_avx512()"]
        AMX_FUNC["xed_classify_amx()"]
        APX_FUNC["xed_classify_apx()"]
    end
    
    CLASSIFIER --> WORK
    WORK --> SSE
    WORK --> AVX
    WORK --> AVX512
    WORK --> AMX
    WORK --> APX
    
    EMIT --> SSE_FUNC
    EMIT --> AVX_FUNC
    EMIT --> AVX512_FUNC
    EMIT --> AMX_FUNC
    EMIT --> APX_FUNC
    
    SSE --> SSE_FUNC
    AVX --> AVX_FUNC
    AVX512 --> AVX512_FUNC
    AMX --> AMX_FUNC
    APX --> APX_FUNC
```

Sources: [pysrc/classifier.py:99-142](), [pysrc/classifier.py:67-74]()

The classification system processes instruction definitions to build sets of ISA extensions for each major architecture family. The `work()` function analyzes instruction `isa_set` fields and groups them using pattern matching:

| Extension Family | Pattern Match | Generated Function |
|------------------|---------------|-------------------|
| SSE | `SSE` regex, `AES`, `PCLMULQDQ` | `xed_classify_sse()` |
| AVX | `AVX` regex, `F16C`, `FMA` | `xed_classify_avx()` |
| AVX512 | AVX512 main ISA detection | `xed_classify_avx512()` |
| AMX | `AMX` regex | `xed_classify_amx()` |
| APX | `APX` regex + special checks | `xed_classify_apx()` |

Sources: [pysrc/classifier.py:100-132](), [pysrc/classifier.py:39-64]()

## Chip Model Definitions

The chip model system defines which ISA extensions are supported by specific processor implementations. This enables XED to validate instruction compatibility and configure decoder behavior for different processor targets.

```mermaid
graph LR
    subgraph "Chip Definitions"
        CHIPS["xed-chips.txt"]
        I86["I86: I86 LAHF"]
        I386["I386: ALL_OF(I386REAL) I386"]
        PENTIUM["PENTIUM: ALL_OF(PENTIUMREAL)"]
        P4["PENTIUM4: SSE2 SSE2MMX CLFSH PAUSE"]
        NEHALEM["NEHALEM: SSE42 POPCNT RDTSCP"]
    end
    
    subgraph "Generated Tables"
        FEATURES["xed-chip-features-table.c/h"]
        LOOKUP["xed_chip_features[]"]
        TEST["xed_test_features()"]
    end
    
    subgraph "Runtime Usage"
        MODES["set_chip_modes()"]
        DECODER["Decoder Configuration"]
        VALIDATION["Instruction Validation"]
    end
    
    CHIPS --> FEATURES
    FEATURES --> LOOKUP
    FEATURES --> TEST
    
    LOOKUP --> MODES
    TEST --> MODES
    MODES --> DECODER
    MODES --> VALIDATION
```

Sources: [datafiles/xed-chips.txt:25-94](), [src/common/xed-chip-modes.c:27-137]()

The chip model format supports inheritance through `ALL_OF()` macros and exclusion through `NOT()` macros:

| Chip Model | Base Extensions | Additional Features |
|------------|----------------|-------------------|
| `I86` | `I86`, `LAHF` | Basic 8086 support |
| `I386` | Inherits from `I386REAL`, `I286` | Protected mode, 32-bit |
| `PENTIUM4` | Inherits from `PENTIUM3` | `SSE2`, `SSE2MMX`, `CLFSH`, `PAUSE` |
| `NEHALEM` | Inherits from `PENRYN` | `SSE42`, `POPCNT`, `RDTSCP` |

Sources: [datafiles/xed-chips.txt:25-30](), [datafiles/xed-chips.txt:40-94]()

## CPUID Feature Detection

The CPUID mapping system connects ISA extensions to processor feature bits, enabling runtime capability detection. This provides the foundation for XED's feature validation and chip-specific decoder configuration.

```mermaid
graph TD
    subgraph "CPUID Definitions"
        CPUID["cpuid.xed.txt"]
        LEAF1["Leaf 1.0 Features"]
        LEAF80["Leaf 80000001 Features"]
        EXTENDED["Extended Features"]
    end
    
    subgraph "Feature Mappings"
        SSE_MAP["SSE: sse.1.0.edx.25"]
        SSE2_MAP["SSE2: sse2.1.0.edx.26"]
        AVX_MAP["AVX: avx.1.0.ecx.28"]
        LONGMODE_MAP["LONGMODE: intel64.80000001.0.edx.29"]
    end
    
    subgraph "Runtime Detection"
        FEATURES_ELEM["xed_features_elem_t"]
        TEST_FUNC["xed_test_features()"]
        CHIP_CONFIG["Chip Configuration"]
    end
    
    CPUID --> SSE_MAP
    CPUID --> SSE2_MAP
    CPUID --> AVX_MAP
    CPUID --> LONGMODE_MAP
    
    SSE_MAP --> FEATURES_ELEM
    SSE2_MAP --> FEATURES_ELEM
    AVX_MAP --> FEATURES_ELEM
    LONGMODE_MAP --> FEATURES_ELEM
    
    FEATURES_ELEM --> TEST_FUNC
    TEST_FUNC --> CHIP_CONFIG
```

Sources: [datafiles/cpuid.xed.txt:18-74](), [src/common/xed-chip-modes.c:65-136]()

The CPUID format specifies the exact leaf, sub-leaf, register, and bit position for each ISA extension:

| ISA Extension | CPUID Specification | Description |
|---------------|-------------------|-------------|
| `XED_ISA_SET_SSE` | `sse.1.0.edx.25` | Leaf 1, sub-leaf 0, EDX bit 25 |
| `XED_ISA_SET_SSE2` | `sse2.1.0.edx.26` | Leaf 1, sub-leaf 0, EDX bit 26 |
| `XED_ISA_SET_LONGMODE` | `intel64.80000001.0.edx.29` | Extended leaf, EDX bit 29 |
| `XED_ISA_SET_AES` | `aes.1.0.ecx.25` | Leaf 1, sub-leaf 0, ECX bit 25 |

Sources: [datafiles/cpuid.xed.txt:54-55](), [datafiles/cpuid.xed.txt:19](), [datafiles/cpuid.xed.txt:36]()

## Code Generation Integration

The ISA definitions are consumed by XED's code generation pipeline to produce optimized runtime libraries. The structured data format enables automated generation of decoders, encoders, and classification functions.

```mermaid
graph TB
    subgraph "Input Data Files"
        ISA_DEF["xed-isa.txt<br/>Core instruction definitions"]
        CHIP_DEF["xed-chips.txt<br/>Processor model definitions"]
        CPUID_DEF["cpuid.xed.txt<br/>Feature bit mappings"]
    end
    
    subgraph "Code Generators"
        MAIN_GEN["generator.py<br/>Main orchestration"]
        CLASSIFIER_GEN["classifier.py<br/>Classification functions"]
        ILD_GEN["ild.py<br/>Instruction length decoder"]
        ENC_GEN["Encoder generators"]
    end
    
    subgraph "Generated Runtime Code"
        CLASSIFIERS["xed-classifiers.c<br/>xed_classify_*() functions"]
        CHIP_FEATURES["xed-chip-features-table.c<br/>Feature lookup tables"]
        DECODERS["Decoder implementation<br/>Pattern matching tables"]
        ENCODERS["Encoder implementation<br/>Instruction generation"]
    end
    
    ISA_DEF --> MAIN_GEN
    ISA_DEF --> CLASSIFIER_GEN
    ISA_DEF --> ILD_GEN
    
    CHIP_DEF --> MAIN_GEN
    CHIP_DEF --> CHIP_FEATURES
    
    CPUID_DEF --> CHIP_FEATURES
    
    CLASSIFIER_GEN --> CLASSIFIERS
    MAIN_GEN --> DECODERS
    MAIN_GEN --> ENCODERS
```

Sources: [pysrc/classifier.py:134-142](), [src/common/xed-chip-modes.c:22-24]()

The code generation process transforms declarative ISA definitions into high-performance C runtime code. Key generated components include:

- **Classification Functions**: Runtime instruction family detection via switch statements
- **Feature Tables**: CPUID-based capability lookup structures  
- **Decoder Tables**: Pattern matching tables for instruction parsing
- **Encoder Functions**: Instruction generation and validation logic

The integration enables XED to maintain a single authoritative source of ISA definitions while generating multiple optimized runtime implementations for different use cases.

Sources: [pysrc/classifier.py:27-37](), [pysrc/classifier.py:67-74](), [src/common/xed-chip-modes.c:67-111]()

---

# Page: AVX and Vector Extensions

# AVX and Vector Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/avx/avx-fields.txt](datafiles/avx/avx-fields.txt)
- [datafiles/avx/avx-isa.txt](datafiles/avx/avx-isa.txt)
- [datafiles/avx/avx-state-bits.txt](datafiles/avx/avx-state-bits.txt)
- [datafiles/avx/avx-vex-enc.txt](datafiles/avx/avx-vex-enc.txt)
- [datafiles/avx10-2/files.cfg](datafiles/avx10-2/files.cfg)
- [datafiles/avx512-skx/skx-isa.xed.txt](datafiles/avx512-skx/skx-isa.xed.txt)
- [datafiles/avx512cd/vconflict-isa.xed.txt](datafiles/avx512cd/vconflict-isa.xed.txt)
- [datafiles/avx512f/avx512-foundation-isa.xed.txt](datafiles/avx512f/avx512-foundation-isa.xed.txt)
- [datafiles/hswbmi/hsw-bmi-vex-isa.xed.txt](datafiles/hswbmi/hsw-bmi-vex-isa.xed.txt)
- [tests/tests-avx512/test-00028/cmd](tests/tests-avx512/test-00028/cmd)
- [tests/tests-avx512/test-00028/codes](tests/tests-avx512/test-00028/codes)

</details>



This document describes how XED defines and processes Advanced Vector Extensions (AVX), AVX-512, and AVX10.2 instruction sets within the instruction database. It covers the structure of instruction definitions, encoding patterns, and the organization of vector extension families.

For information about the broader instruction database structure, see [Core ISA Definitions](#3.1). For details on how these definitions are processed during code generation, see [Code Generation Systems](#4).

## Vector Instruction Organization

Vector instructions are organized into distinct extension families within XED's instruction database. The core AVX instructions use VEX encoding, AVX-512 introduces EVEX encoding, and AVX10.2 provides a converged vector ISA.

Vector Instruction Hierarchy by ISA_SET

```mermaid
graph TB
    subgraph "VEX-Based Extensions"
        A["AVX_INSTRUCTIONS"]
        B["BMI1/BMI2<br/>EXTENSION: BMI1, BMI2"]
        C["FMA<br/>EXTENSION: FMA"]
    end
    
    subgraph "EVEX Foundation (AVX512F)"
        D["EVEX_INSTRUCTIONS<br/>EXTENSION: AVX512EVEX"]
        E["ISA_SET: AVX512F_512"]
        F["ISA_SET: AVX512F_256"]
        G["ISA_SET: AVX512F_128"]
        H["ISA_SET: AVX512F_SCALAR"]
    end
    
    subgraph "EVEX Extensions"
        I["ISA_SET: AVX512DQ_512<br/>ISA_SET: AVX512DQ_256<br/>ISA_SET: AVX512DQ_128"]
        J["ISA_SET: AVX512CD_512<br/>VPCONFLICTD, VPLZCNTD"]
        K["ISA_SET: AVX512BW_512<br/>Byte/Word operations"]
    end
    
    subgraph "AVX10.2 Convergence"
        L["avx10-2-simd-isa.xed.txt<br/>avx10-2-bf16-isa.xed.txt"]
        M["avx512-minmax-isa.xed.txt<br/>avx512-vnni-int16-isa.xed.txt"]
    end
    
    A --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
    D --> M
```

Sources: [datafiles/avx/avx-isa.txt:21](), [datafiles/avx512f/avx512-foundation-isa.xed.txt:27-34](), [datafiles/avx512-skx/skx-isa.xed.txt:34-49](), [datafiles/avx512cd/vconflict-isa.xed.txt:34-49](), [datafiles/avx10-2/files.cfg:28-56]()

## Encoding Pattern Structure

Vector instructions use two primary encoding schemes: VEX for AVX/AVX2 and EVEX for AVX-512/AVX10.2 instructions.

AVX VEX Pattern Components

```mermaid
graph LR
    A["VV1"] --> B["0x58"]
    B --> C["V66"]
    C --> D["VL128"]
    D --> E["V0F"]
    E --> F["MOD[mm] REG[rrr] RM[nnn] MODRM()"]
    
    G["VEXVALID=1"] --> A
    H["Opcode"] --> B
    I["VEX_PREFIX=1"] --> C
    J["VL=0"] --> D
    K["MAP=1"] --> E
    L["ModRM addressing"] --> F
```

AVX-512 EVEX Pattern Components

```mermaid
graph LR
    A["EVV"] --> B["0x58"]
    B --> C["V66"]
    C --> D["V0F"]
    D --> E["BCRC=0 UBIT=1"]
    E --> F["VL512"]
    F --> G["W1"]
    G --> H["REG[rrr] RM[nnn]"]
    
    I["VEXVALID=2"] --> A
    J["Opcode"] --> B
    K["VEX_PREFIX=1"] --> C
    L["MAP=1"] --> D
    M["EVEX control bits"] --> E
    N["Vector length"] --> F
    O["64-bit elements"] --> G
    P["Register encoding"] --> H
```

Sources: [datafiles/avx/avx-isa.txt:29-32](), [datafiles/avx512f/avx512-foundation-isa.xed.txt:38-52](), [datafiles/avx/avx-state-bits.txt:21-36]()

## Instruction Definition Structure

### AVX Instruction Definition Format

AVX instructions in `AVX_INSTRUCTIONS()::` sections follow this structure:

```
{
ICLASS    : VADDPD
EXCEPTIONS: avx-type-2
CPL       : 3
CATEGORY  : AVX
EXTENSION : AVX
ATTRIBUTES: MXCSR
PATTERN : VV1 0x58  V66 VL128 V0F MOD[mm] MOD!=3 REG[rrr] RM[nnn] MODRM()
OPERANDS  : REG0=XMM_R():w:dq:f64 REG1=XMM_N():r:dq:f64 MEM0:r:dq:f64
}
```

Key instruction definition components:
- `ICLASS`: Instruction mnemonic (`VADDPD`, `VADDPS`)
- `EXTENSION`: Always `AVX` for VEX-encoded instructions
- `PATTERN`: Encoding pattern starting with `VV1` (VEXVALID=1)
- `OPERANDS`: `XMM_R()`, `XMM_N()`, `YMM_R()`, `YMM_N()` register specifiers

### AVX-512 Instruction Definition Format

AVX-512 instructions in `EVEX_INSTRUCTIONS()::` sections include EVEX-specific fields:

```
{
ICLASS:      VADDPD
CPL:         3
CATEGORY:    AVX512
EXTENSION:   AVX512EVEX
ISA_SET:     AVX512F_512
EXCEPTIONS:  AVX512-E2
REAL_OPCODE: Y
ATTRIBUTES:  MASKOP_EVEX MXCSR 
PATTERN:    EVV 0x58 V66 V0F MOD[0b11] MOD=3 BCRC=0 UBIT=1 REG[rrr] RM[nnn]  VL512  W1   
OPERANDS:    REG0=ZMM_R3():w:zf64 REG1=MASK1():r:mskw:TXT=ZEROSTR REG2=ZMM_N3():r:zf64 REG3=ZMM_B3():r:zf64
IFORM:       VADDPD_ZMMf64_MASKmskw_ZMMf64_ZMMf64_AVX512
}
```

EVEX-specific instruction components:
- `EVV`: EVEX prefix (VEXVALID=2) instead of VEX
- `ISA_SET`: Granular feature sets (`AVX512F_512`, `AVX512F_SCALAR`, `AVX512DQ_128`)
- `MASK1()`: K-register masking operand with `TXT=ZEROSTR`
- `BCRC=0/1`: Broadcast/rounding control bit
- `ZMM_R3()`, `ZMM_N3()`, `ZMM_B3()`: 512-bit register operands
- `IFORM`: Complete instruction form name for code generation

Sources: [datafiles/avx/avx-isa.txt:22-40](), [datafiles/avx512f/avx512-foundation-isa.xed.txt:28-55](), [datafiles/avx512-skx/skx-isa.xed.txt:28-55]()

## EVEX Advanced Features

### Masking Operations

AVX-512 introduces predicate masking through K-registers with specific operand patterns:

| Feature | EVEX Pattern | Description |
|---------|--------------|-------------|
| Mask Operand | `REG1=MASK1():r:mskw:TXT=ZEROSTR` | K1-K7 for conditional execution |
| Merge Masking | `ZEROING=0` | Preserve destination elements |
| Zero Masking | `ZEROING=1` | Clear masked elements to zero |
| Mask as Control | `MASK_AS_CONTROL` | K-register controls blending |
| No Masking | `MASK=0` | Instruction doesn't support masking |

### Broadcasting Support

EVEX instructions support memory-to-vector broadcasting with specific encoding attributes:

Broadcasting Pattern Encoding

```mermaid
graph TB
    A["MEM0:r:vv:f32:TXT=BCASTSTR"] --> B["BROADCAST_ENABLED"]
    B --> C["ESIZE_32_BITS() NELEM_FULL()"]
    
    D["DISP8_FULL"] --> E["Full vector memory"]
    F["DISP8_TUPLE4"] --> G["4-element broadcast"]
    H["DISP8_SCALAR"] --> I["Scalar broadcast"]
    
    J["EMX_BROADCAST_1TO16_32<br/>EMX_BROADCAST_1TO8_64<br/>EMX_BROADCAST_4TO16_32"] --> K["Broadcast ratios"]
```

### Embedded Rounding and SAE

AVX-512 floating-point operations support embedded rounding modes:

| Rounding Feature | EVEX Pattern | Usage |
|------------------|--------------|-------|
| Rounding Control | `BCRC=1` + `AVX512_ROUND()` | Embedded rounding mode |
| SAE | `SAE()` | Suppress All Exceptions |
| Fixed Length | `FIX_ROUND_LEN512()` | 512-bit operation rounding |
| Round + SAE | `TXT=ROUNDC` / `TXT=SAESTR` | Operand text annotations |

Sources: [datafiles/avx512f/avx512-foundation-isa.xed.txt:37-185](), [datafiles/avx512-skx/skx-isa.xed.txt:37-185](), [datafiles/avx/avx-state-bits.txt:38-42]()

## ISA_SET Taxonomy and Extensions

### Foundation ISA_SET Values

AVX-512 foundation defines granular instruction sets by vector length:

```mermaid
graph TB
    A["AVX512F"] --> B["ISA_SET: AVX512F_512"]
    A --> C["ISA_SET: AVX512F_256"] 
    A --> D["ISA_SET: AVX512F_128"]
    A --> E["ISA_SET: AVX512F_SCALAR"]
    
    F["AVX512DQ"] --> G["ISA_SET: AVX512DQ_512"]
    F --> H["ISA_SET: AVX512DQ_256"]
    F --> I["ISA_SET: AVX512DQ_128"]
    
    J["AVX512CD"] --> K["ISA_SET: AVX512CD_512"]
```

### Specialized Extension ISA_SETs

| EXTENSION | ISA_SET | Key Instructions |
|-----------|---------|------------------|
| `AVX512EVEX` | `AVX512CD_512` | `VPCONFLICTD`, `VPLZCNTD` |
| `AVX512EVEX` | `AVX512F_SCALAR` | `VADDSD`, `VCOMISS` |
| `BMI1` | N/A (VEX) | `ANDN`, `BLSR`, `BEXTR` |
| `BMI2` | N/A (VEX) | `PDEP`, `PEXT`, `MULX` |

### AVX10.2 Convergence

AVX10.2 provides a unified vector ISA combining multiple extensions:

| AVX10.2 Component | Source File |
|-------------------|-------------|
| SIMD Operations | `avx10-2-simd-isa.xed.txt` |
| BF16 Support | `avx10-2-bf16-isa.xed.txt` |
| MINMAX Operations | `avx512-minmax-isa.xed.txt` |
| VNNI INT16 | `avx512-vnni-int16-isa.xed.txt` |
| Compare & Expand | `avx512-com-ef-isa.xed.txt` |
| Saturating Convert | `avx512-sat-cvt-ds-isa.xed.txt` |

Sources: [datafiles/avx512f/avx512-foundation-isa.xed.txt:34-122](), [datafiles/avx512cd/vconflict-isa.xed.txt:34-64](), [datafiles/avx512-skx/skx-isa.xed.txt:34-64](), [datafiles/hswbmi/hsw-bmi-vex-isa.xed.txt:22-48](), [datafiles/avx10-2/files.cfg:28-56]()

## Encoding Field Definitions

### AVX VEX Field Definitions

The VEX encoding uses specific field definitions from the AVX field specification:

| Field | Type | Bits | Visibility | Description |
|-------|------|------|------------|-------------|
| `VEXDEST3` | `SCALAR xed_bits_t` | 1 | `SUPPRESSED` | VEX destination bit 3 |
| `VEXDEST210` | `SCALAR xed_bits_t` | 3 | `SUPPRESSED` | VEX destination bits 2:0 |
| `VL` | `SCALAR xed_bits_t` | 2 | `SUPPRESSED` | Vector length (128/256) |
| `VEX_PREFIX` | `SCALAR xed_bits_t` | 2 | `SUPPRESSED` | Legacy prefix encoding |
| `VEX_C4` | `SCALAR xed_bits_t` | 1 | `SUPPRESSED` | VEX.C4 form indicator |
| `BCAST` | `SCALAR xed_bits_t` | 5 | `SUPPRESSED` | Broadcast configuration |

### VEX State Bit Mappings

VEX encoding uses symbolic state constants defined in AVX state bits:

VEX Encoding Field Mapping

```mermaid
graph TB
    A["VV1 (VEXVALID=1)"] --> B["V66 (VEX_PREFIX=1)"]
    B --> C["V0F (MAP=1)"]  
    C --> D["VL128 (VL=0)"]
    D --> E["NOVSR (VEXDEST3=1, VEXDEST210=111)"]
    
    F["EMX_BROADCAST_1TO4_32 (BCAST=10)<br/>EMX_BROADCAST_1TO8_32 (BCAST=3)<br/>EMX_BROADCAST_2TO4_64 (BCAST=20)"]
```

### EVEX Pattern Extensions

EVEX instructions extend VEX with additional control fields:

| EVEX Field | Pattern Usage | Description |
|------------|---------------|-------------|
| `BCRC` | `BCRC=0` / `BCRC=1` | Broadcast or rounding control |
| `UBIT` | `UBIT=1` | EVEX.U bit (always 1) |  
| `ZEROING` | `ZEROING=0/1` | Merge vs zero masking |
| `MASK` | `MASK=0` | No masking support |
| `W` | `W0` / `W1` | Element size control |
| `NOEVSR` | `NOEVSR` | No EVEX source register |

Sources: [datafiles/avx/avx-fields.txt:22-31](), [datafiles/avx/avx-state-bits.txt:18-42](), [datafiles/avx512f/avx512-foundation-isa.xed.txt:38-52]()

## File Organization Structure

```mermaid
graph TB
    subgraph "Core AVX Files"
        A["avx-isa.txt<br/>Base AVX instructions"]
        B["avx-fields.txt<br/>VEX field definitions"]
        C["avx-vex-enc.txt<br/>VEX encoding rules"]
    end
    
    subgraph "AVX-512 Foundation"
        D["avx512-foundation-isa.xed.txt<br/>Core AVX-512 instructions"]
        E["skx-isa.xed.txt<br/>Skylake-X extensions"]
    end
    
    subgraph "AVX-512 Extensions"
        F["vconflict-isa.xed.txt<br/>Conflict detection"]
        G["avx10-2-simd-isa.xed.txt<br/>AVX10.2 SIMD"]
        H["avx10-256rc-isa.xed.txt<br/>256-bit rounding"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> F
    D --> G
    D --> H
```

Sources: [datafiles/avx/avx-isa.txt:1](), [datafiles/avx/avx-fields.txt:1](), [datafiles/avx512f/avx512-foundation-isa.xed.txt:1](), [datafiles/avx512cd/vconflict-isa.xed.txt:1](), [datafiles/avx10-2/files.cfg:1]()

---

# Page: Instruction Maps and Chip Models

# Instruction Maps and Chip Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/avx/vex-maps.txt](datafiles/avx/vex-maps.txt)
- [datafiles/avx512f/evex-maps.txt](datafiles/avx512f/evex-maps.txt)
- [datafiles/hsw/lzcnt-isa.xed.txt](datafiles/hsw/lzcnt-isa.xed.txt)
- [datafiles/xed-amd-prefetch.txt](datafiles/xed-amd-prefetch.txt)
- [datafiles/xed-base-maps.txt](datafiles/xed-base-maps.txt)
- [pysrc/map_info_rdr.py](pysrc/map_info_rdr.py)

</details>



This document covers how XED organizes x86 instruction encodings into maps and models processor-specific feature support. Instruction maps define the structure of different x86 encoding spaces (legacy, VEX, EVEX, XOP), while chip models determine which instruction sets and features are available on specific processors.

For information about the actual instruction definitions within these maps, see [Core ISA Definitions](#3.1). For details on how maps are used during code generation, see [Code Generation Systems](#4).

## Instruction Maps Overview

XED organizes x86 instructions into maps based on their encoding structure. Each map represents a specific encoding space and opcode organization pattern. The system supports four primary encoding spaces:

```mermaid
graph TD
    subgraph "Encoding Spaces"
        A["legacy<br/>(Traditional x86)"]
        B["vex<br/>(AVX Instructions)"]
        C["evex<br/>(AVX-512 Instructions)"]
        D["xop<br/>(AMD Extended)"]
    end
    
    subgraph "Legacy Maps"
        E["legacy-map0<br/>(Single byte opcodes)"]
        F["legacy-map1<br/>(0x0F escape)"]
        G["legacy-map2<br/>(0x0F 0x38 escape)"]
        H["legacy-map3<br/>(0x0F 0x3A escape)"]
    end
    
    subgraph "VEX Maps"
        I["vex-map1<br/>(V0F)"]
        J["vex-map2<br/>(V0F38)"]
        K["vex-map3<br/>(V0F3A)"]
    end
    
    subgraph "EVEX Maps"
        L["evex-map1<br/>(V0F)"]
        M["evex-map2<br/>(V0F38)"]
        N["evex-map3<br/>(V0F3A)"]
    end
    
    A --> E
    A --> F
    A --> G
    A --> H
    
    B --> I
    B --> J
    B --> K
    
    C --> L
    C --> M
    C --> N
```

**Sources:** [pysrc/map_info_rdr.py:34-50](), [datafiles/xed-base-maps.txt:19-24](), [datafiles/avx/vex-maps.txt:19-23](), [datafiles/avx512f/evex-maps.txt:19-23]()

## Map Definition Structure

Each instruction map is defined by a `map_info_t` object with the following key properties:

| Property | Description | Example Values |
|----------|-------------|----------------|
| `map_name` | Unique identifier for the map | `legacy-map0`, `vex-map1` |
| `space` | Encoding space category | `legacy`, `vex`, `evex`, `xop` |
| `legacy_escape` | First escape byte for legacy maps | `N/A`, `0x0F` |
| `legacy_opcode` | Second escape byte for legacy maps | `N/A`, `0x38`, `0x3A` |
| `map_id` | Numeric map identifier | `0`, `1`, `2`, `3` |
| `modrm` | ModR/M byte requirement | `var`, `yes`, `no` |
| `disp` | Displacement requirement | `var`, `yes`, `no` |
| `imm` | Immediate size in bytes | `var`, `0`, `1`, `2`, `4` |
| `opcpos` | Opcode position in pattern | `0`, `1`, `2` |
| `search_pattern` | Pattern for instruction matching | `''`, `'0x0F'`, `'V0F38'` |

**Sources:** [pysrc/map_info_rdr.py:58-83](), [pysrc/map_info_rdr.py:129-140]()

## Map Processing Pipeline

The system processes instruction maps through several stages to generate runtime lookup tables:

```mermaid
flowchart TD
    A["Map Definition Files<br/>xed-base-maps.txt<br/>vex-maps.txt<br/>evex-maps.txt"] --> B["map_info_rdr.py<br/>read_file()"]
    
    B --> C["map_info_t Objects<br/>Parsed map structures"]
    
    C --> D["fix_nonnumeric_maps()<br/>Assign numeric IDs"]
    
    D --> E["Priority Sorting<br/>Sort by pattern length"]
    
    E --> F["Code Generation"]
    
    subgraph "Generated Outputs"
        G["XED_ILD_MAP Enums<br/>emit_ild_enum_dups()"]
        H["XED_MAPU Enums<br/>emit_ild_enum_unique()"]
        I["Map Feature Tables<br/>emit_map_info_tables()"]
        J["Map Validity Functions<br/>xed_ild_map_valid_*()"]
    end
    
    F --> G
    F --> H
    F --> I
    F --> J
    
    subgraph "Runtime Usage"
        K["Instruction Length Decoder<br/>Uses map validity"]
        L["Pattern Matching<br/>Uses search patterns"]
        M["Feature Detection<br/>Uses modrm/disp/imm tables"]
    end
    
    G --> K
    H --> L
    I --> M
    J --> K
```

**Sources:** [pysrc/map_info_rdr.py:506-517](), [pysrc/map_info_rdr.py:210-214](), [pysrc/map_info_rdr.py:461-487](), [pysrc/map_info_rdr.py:437-458]()

## Encoding Space Management

XED uses a numerical encoding space system to organize different instruction formats:

```mermaid
graph LR
    subgraph "Space ID Mapping"
        A["_space_id = {<br/>'legacy': 0,<br/>'vex': 1,<br/>'evex': 2,<br/>'xop': 3<br/>}"]
    end
    
    subgraph "Conversion Functions"
        B["vexvalid_to_encoding_space()<br/>Number → String"]
        C["encoding_space_to_vexvalid()<br/>String → Number"]
    end
    
    subgraph "Generated Functions"
        D["xed_ild_has_modrm_legacy()"]
        E["xed_ild_has_modrm_vex()"]
        F["xed_ild_has_modrm_evex()"]
        G["xed_ild_has_modrm_xop()"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
```

The system generates specialized functions for each encoding space to determine instruction characteristics like ModR/M byte presence, displacement requirements, and immediate operand sizes.

**Sources:** [pysrc/map_info_rdr.py:33-50](), [pysrc/map_info_rdr.py:287-330]()

## Map Feature Tables

XED generates compact bit-packed tables to efficiently store map characteristics:

### Table Generation Process

```mermaid
flowchart TD
    A["Map Properties<br/>(modrm, disp, imm)"] --> B["Value Conversion<br/>cvt_yes_no_var = {<br/>'yes': 1, 'no': 0, 'var': 2<br/>}<br/>cvt_imm = {<br/>'0': 0, '1': 1, '2': 2,<br/>'4': 4, 'var': 7<br/>}"]
    
    B --> C["Bit Field Allocation<br/>modrm: 2 bits<br/>disp: 2 bits<br/>imm: 4 bits"]
    
    C --> D["Per-Space Packing<br/>convert_list_to_integer()"]
    
    D --> E["Generated Functions<br/>xed_ild_has_modrm_legacy(m)<br/>xed_ild_has_disp_vex(m)<br/>xed_ild_has_imm_evex(m)"]
    
    E --> F["Unified Functions<br/>xed_ild_has_modrm(vv, m)<br/>xed_ild_has_disp(vv, m)<br/>xed_ild_has_imm(vv, m)"]
```

### Generated Function Example

The system generates functions like:
- `xed_ild_has_modrm(vv, m)` - Check if map `m` in space `vv` requires ModR/M
- `xed_ild_map_valid_legacy(m)` - Check if map `m` is valid in legacy space
- `xed_ild_has_imm_vex(m)` - Check immediate size for VEX map `m`

**Sources:** [pysrc/map_info_rdr.py:216-284](), [pysrc/map_info_rdr.py:241-246](), [pysrc/map_info_rdr.py:300-383]()

## Legacy Map Processing

Legacy maps require special handling due to their escape sequence structure:

| Map | Escape Sequence | Pattern | Usage |
|-----|----------------|---------|-------|
| `legacy-map0` | None | `''` | Single-byte opcodes |
| `legacy-map1` | `0x0F` | `'0x0F'` | Two-byte opcodes |
| `legacy-map2` | `0x0F 0x38` | `'0x0F 0x38'` | Three-byte opcodes (Group 1) |
| `legacy-map3` | `0x0F 0x3A` | `'0x0F 0x3A'` | Three-byte opcodes (Group 2) |

The system generates a `xed_legacy_maps[]` table containing escape sequences and map metadata for runtime lookup.

**Sources:** [datafiles/xed-base-maps.txt:20-23](), [pysrc/map_info_rdr.py:97-100](), [pysrc/map_info_rdr.py:413-432]()

## Chip Model Integration

While the provided sources focus on map definitions, chip models in XED determine which instruction maps and features are available on specific processor generations. The map system provides the foundation for chip-specific instruction set modeling by:

1. **Feature Flags**: Maps can be associated with specific ISA sets and extensions
2. **Conditional Compilation**: Different map sets can be enabled based on target processor
3. **Runtime Queries**: Generated functions allow runtime checking of map validity and characteristics

The instruction definitions reference specific extensions and ISA sets that tie into the chip model system.

**Sources:** [datafiles/xed-amd-prefetch.txt:42](), [datafiles/hsw/lzcnt-isa.xed.txt:31]()

---

# Page: Code Generation Systems

# Code Generation Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/private/xed-enc2-check.h](include/private/xed-enc2-check.h)
- [include/private/xed-enc2-private.h](include/private/xed-enc2-private.h)
- [include/public/xed/xed-iform-map.h](include/public/xed/xed-iform-map.h)
- [pysrc/actions_codegen.py](pysrc/actions_codegen.py)
- [pysrc/chipmodel.py](pysrc/chipmodel.py)
- [pysrc/dec_dyn.py](pysrc/dec_dyn.py)
- [pysrc/enc2argcheck.py](pysrc/enc2argcheck.py)
- [pysrc/enc2common.py](pysrc/enc2common.py)
- [pysrc/enc2gen.py](pysrc/enc2gen.py)
- [pysrc/enc2test.py](pysrc/enc2test.py)
- [pysrc/generator.py](pysrc/generator.py)
- [pysrc/ild.py](pysrc/ild.py)
- [pysrc/ild_cdict.py](pysrc/ild_cdict.py)
- [pysrc/ild_nt.py](pysrc/ild_nt.py)
- [pysrc/ild_phash.py](pysrc/ild_phash.py)
- [pysrc/ildutil.py](pysrc/ildutil.py)
- [pysrc/nt_func_gen.py](pysrc/nt_func_gen.py)
- [src/enc2/xed-encode-direct.c](src/enc2/xed-encode-direct.c)
- [src/enc2chk/xed-enc2-check.c](src/enc2chk/xed-enc2-check.c)
- [src/enc2test/test.c](src/enc2test/test.c)
- [src/enc2test/xed-histogram.h](src/enc2test/xed-histogram.h)

</details>



## Purpose and Scope

The Code Generation Systems are Python-based generators that transform Intel x86 instruction set architecture (ISA) definitions into optimized C runtime libraries. These systems convert human-readable ISA specifications, chip models, and instruction patterns into high-performance C code for instruction decoding, encoding, and analysis.

For information about the runtime APIs that use the generated code, see [Runtime APIs](#5). For details about the instruction database that feeds these generators, see [Instruction Database](#3).

## Architecture Overview

The code generation pipeline transforms textual ISA definitions into optimized C runtime code through multiple specialized generators:

```mermaid
graph TD
    subgraph "Input Sources"
        ISA["ISA Definition Files<br/>xed-isa.txt<br/>avx512-foundation-isa.xed.txt"]
        FIELDS["Field Definition Files<br/>xed-fields.txt<br/>operand-width.txt"]
        CHIPS["Chip Model Files<br/>xed-chips.txt<br/>cpuid.xed.txt"]
    end
    
    subgraph "Core Generators"
        MAIN["generator.py<br/>Main Generator<br/>all_generator_info_t"]
        ILD["ild.py<br/>Instruction Length Decoder<br/>pattern_t, ild_storage_t"]
        ENC2["enc2gen.py<br/>Fast Encoder Generator<br/>ENC2 Functions"]
        ENCSTD["Standard Encoder<br/>read-encfile.py<br/>Generic Encoding"]
        CHIPGEN["chipmodel.py<br/>Chip Model Generator<br/>Feature Tables"]
    end
    
    subgraph "Generated Output"
        HEADERS["C Header Files<br/>xed-*.h<br/>Function Prototypes"]
        SOURCES["C Source Files<br/>xed-*.c<br/>Implementations"]
        TABLES["Lookup Tables<br/>Perfect Hash Functions<br/>Feature Detection"]
        TESTS["Test Functions<br/>enc2test.py<br/>Validation Code"]
    end
    
    ISA --> MAIN
    FIELDS --> MAIN
    CHIPS --> MAIN
    
    MAIN --> ILD
    MAIN --> ENC2
    MAIN --> ENCSTD
    MAIN --> CHIPGEN
    
    ILD --> HEADERS
    ILD --> SOURCES
    ILD --> TABLES
    
    ENC2 --> HEADERS
    ENC2 --> SOURCES
    ENC2 --> TESTS
    
    ENCSTD --> HEADERS
    ENCSTD --> SOURCES
    
    CHIPGEN --> HEADERS
    CHIPGEN --> TABLES
```

Sources: [pysrc/generator.py:22-59](), [pysrc/enc2gen.py:21-22](), [pysrc/ild.py:1-17](), [pysrc/chipmodel.py:1-19]()

## Main Generator System

The main generator (`generator.py`) serves as the orchestrator for all code generation activities. It implements the core data structures and coordination logic:

### Core Data Structures

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `all_generator_info_t` | Global state container | Aggregates all generator state and configuration |
| `generator_info_t` | Individual generator state | Manages parser output and instruction processing |
| `instruction_info_t` | Instruction representation | Contains parsed instruction data and patterns |
| `nonterminal_dict_t` | Nonterminal registry | Tracks grammar nonterminals and their relationships |
| `pattern_t` | Instruction patterns | Represents instruction bit patterns for matching |

### Generator Coordination Flow

```mermaid
graph LR
    subgraph "Setup Phase"
        ARGS["setup_arg_parser<br/>Command Line Args"]
        READ["read_xed_db<br/>Database Loading"]
        PARSE["parse_opcode_spec<br/>Pattern Parsing"]
    end
    
    subgraph "Processing Phase"
        VALIDATE["validate_field_width<br/>Field Validation"]
        EXPAND["state_space<br/>Value Expansion"]
        GENERATE["Generator Dispatch"]
    end
    
    subgraph "Output Phase"
        EMIT["codegen.function_object_t<br/>Code Emission"]
        FILES["File Generation"]
    end
    
    ARGS --> READ
    READ --> PARSE
    PARSE --> VALIDATE
    VALIDATE --> EXPAND
    EXPAND --> GENERATE
    GENERATE --> EMIT
    EMIT --> FILES
```

Sources: [pysrc/generator.py:124-276](), [pysrc/generator.py:378-429](), [pysrc/generator.py:432-529]()

## Fast Encoder Generator (ENC2)

The ENC2 system generates high-performance instruction encoding functions optimized for speed and minimal overhead:

### ENC2 Function Generation Strategy

The ENC2 generator analyzes instruction patterns and creates specialized encoding functions for different instruction categories:

```mermaid
graph TD
    subgraph "Instruction Analysis"
        CLASSIFY["Instruction Classification<br/>one_scalable_gpr_and_one_mem<br/>two_scalable_regs"]
        PATTERNS["Pattern Recognition<br/>modrm_reg_first_operand<br/>get_index_vals"]
    end
    
    subgraph "Function Specialization"
        VARIANTS["Variant Generation<br/>create_legacy_one_scalable_gpr<br/>create_avx_functions"]
        NAMING["Function Naming<br/>make_opnd_signature<br/>enc_fn_prefix"]
    end
    
    subgraph "Code Emission"
        ENCODE["Encoding Logic<br/>emit_required_legacy_prefixes<br/>emit_vex_prefix<br/>emit_opcode"]
        MODRM["ModR/M Generation<br/>create_modrm_byte<br/>emit_modrm_sib"]
        REG["Register Encoding<br/>enc_modrm_reg_gpr64<br/>enc_srm_gpr32"]
    end
    
    CLASSIFY --> VARIANTS
    PATTERNS --> NAMING
    VARIANTS --> ENCODE
    NAMING --> MODRM
    ENCODE --> REG
    MODRM --> REG
```

### ENC2 Register Encoding Functions

The ENC2 system generates specialized register encoding functions for different register types and addressing modes:

| Function Pattern | Purpose | Example |
|-----------------|---------|---------|
| `enc_modrm_reg_*` | ModR/M reg field encoding | `enc_modrm_reg_gpr64` |
| `enc_modrm_rm_*` | ModR/M rm field encoding | `enc_modrm_rm_xmm` |
| `enc_vvvv_reg_*` | VEX/EVEX vvvv encoding | `enc_vvvv_reg_ymm` |
| `enc_evex_*` | EVEX-specific encodings | `enc_evex_kmask` |
| `enc_srm_*` | Partial opcode encoding | `enc_srm_gpr32` |

Sources: [pysrc/enc2gen.py:96-227](), [pysrc/enc2gen.py:950-994](), [pysrc/enc2gen.py:1191-1399](), [src/enc2/xed-encode-direct.c:39-569]()

## Instruction Length Decoder Generator

The ILD generator creates optimized code for quickly determining instruction lengths without full decoding:

### ILD Pattern Processing

```mermaid
graph TD
    subgraph "Pattern Analysis"
        INPUT["Input Patterns<br/>pattern_t objects"]
        CONSTRAINTS["Constraint Extraction<br/>get_all_constraints_state_space"]
        CLASSIFY["Pattern Classification<br/>_is_binary_MOD3<br/>_has_VEXDEST210_equals_7_restriction"]
    end
    
    subgraph "Hash Function Generation"
        CDICT["Constraint Dictionary<br/>constraint_dict_t<br/>ild_cdict.py"]
        PHASH["Perfect Hash Functions<br/>phash_t<br/>ild_phash.py"]
        CODEGEN["Code Generation<br/>ild_codegen.py<br/>gen_static_decode"]
    end
    
    subgraph "Lookup Table Creation"
        STORAGE["ILD Storage<br/>ild_storage_t<br/>Map/Opcode indexing"]
        TABLES["Generated Tables<br/>xed3-phash.h<br/>Lookup Functions"]
    end
    
    INPUT --> CONSTRAINTS
    CONSTRAINTS --> CLASSIFY
    CLASSIFY --> CDICT
    CDICT --> PHASH
    PHASH --> CODEGEN
    CODEGEN --> STORAGE
    STORAGE --> TABLES
```

### ILD Optimization Techniques

The ILD system employs several optimization strategies:

- **Constraint Compression**: Reduces operand constraints to minimal bit representations
- **Perfect Hashing**: Creates collision-free hash functions for instruction lookup
- **Pattern Specialization**: Generates specialized functions for common instruction patterns
- **State Space Pruning**: Eliminates impossible operand combinations

Sources: [pysrc/ild.py:152-242](), [pysrc/ild.py:245-265](), [pysrc/ild_cdict.py:109-151](), [pysrc/ild_phash.py:40-96]()

## Chip Model and Feature Generation

The chip model generator creates feature detection tables and processor capability matrices:

### Chip Feature Processing

```mermaid
graph TD
    subgraph "Input Processing"
        CHIPDB["Chip Database<br/>xed-chips.txt<br/>parse_lines"]
        EXPAND["Feature Expansion<br/>recursive_expand<br/>ALL_OF, COMMON_SUBSET"]
    end
    
    subgraph "Feature Analysis"
        MATRIX["Feature Matrix<br/>get_chip_supports_feature_dict"]
        VALIDATE["Validation<br/>_check_in_chip_hierarchy_not_instructions"]
    end
    
    subgraph "Code Generation"
        ENUMS["Enum Generation<br/>xed_chip_enum_t<br/>xed_isa_set_enum_t"]
        TABLES["Feature Tables<br/>xed_chip_features<br/>xed_init_chip_model_info"]
    end
    
    CHIPDB --> EXPAND
    EXPAND --> MATRIX
    MATRIX --> VALIDATE
    VALIDATE --> ENUMS
    ENUMS --> TABLES
```

### Generated Chip Model Artifacts

| Artifact | Purpose | Location |
|----------|---------|----------|
| `xed-chip-enum.h` | Chip enumeration constants | Generated headers |
| `xed-isa-set-enum.h` | ISA set enumeration | Generated headers |
| `xed-chip-features-table.c` | Feature detection tables | Generated source |
| `xed_init_chip_model_info` | Initialization function | Runtime |

Sources: [pysrc/chipmodel.py:236-285](), [pysrc/chipmodel.py:143-152](), [pysrc/chipmodel.py:309-340]()

## Test Generation System

The code generators include comprehensive test generation to validate the produced encoding functions:

### Test Function Architecture

```mermaid
graph TD
    subgraph "Test Data Generation"
        REGS["Register Assignment<br/>get_gpr64, get_xmm<br/>enc2test.py"]
        VALUES["Value Generation<br/>get_imm8, get_disp32<br/>arginfo2value_creator"]
    end
    
    subgraph "Test Function Creation"
        TEMPLATE["Function Templates<br/>_make_test_function_object<br/>test_func_t"]
        ARGS["Argument Setup<br/>trivial_arg_getter<br/>operand2value"]
    end
    
    subgraph "Validation Logic"
        ENCODE["Encoding Test<br/>execute_test<br/>enc2_len validation"]
        DECODE["Decoding Verification<br/>xed_decoded_inst_t<br/>iform comparison"]
        COMPARE["Result Comparison<br/>is_allowed_iform_mismatch"]
    end
    
    REGS --> TEMPLATE
    VALUES --> ARGS
    TEMPLATE --> ENCODE
    ARGS --> DECODE
    ENCODE --> COMPARE
    DECODE --> COMPARE
```

Sources: [pysrc/enc2test.py:27-43](), [pysrc/enc2test.py:469-580](), [src/enc2test/test.c:116-200]()

## Integration with Build System

The code generation systems integrate with XED's build system through coordinated execution:

### Generator Execution Flow

```mermaid
graph LR
    subgraph "Build Orchestration"
        MBUILD["xed_mbuild.py<br/>Build Coordinator"]
        ARGS["Argument Processing<br/>setup_arg_parser"]
    end
    
    subgraph "Generator Execution"
        MAIN["generator.py<br/>Main Generation"]
        PARALLEL["Parallel Generation<br/>ENC2, ILD, Chipmodel"]
    end
    
    subgraph "Output Coordination"
        HEADERS["Header Generation<br/>codegen.xed_file_emitter_t"]
        SOURCES["Source Generation<br/>Function Emission"]
        VALIDATION["Test Compilation<br/>enc2test validation"]
    end
    
    MBUILD --> ARGS
    ARGS --> MAIN
    MAIN --> PARALLEL
    PARALLEL --> HEADERS
    HEADERS --> SOURCES
    SOURCES --> VALIDATION
```

The generators produce thousands of C functions and lookup tables that form the core of XED's runtime performance. Each generator specializes in a specific aspect of instruction processing, from high-speed encoding to efficient length detection, creating a comprehensive and optimized instruction processing system.

Sources: [pysrc/generator.py:124-276](), [pysrc/enc2gen.py:958-994](), [pysrc/ild.py:89-149]()

---

# Page: Instruction Decoder Generation

# Instruction Decoder Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/public/xed/xed-iform-map.h](include/public/xed/xed-iform-map.h)
- [pysrc/actions_codegen.py](pysrc/actions_codegen.py)
- [pysrc/chipmodel.py](pysrc/chipmodel.py)
- [pysrc/dec_dyn.py](pysrc/dec_dyn.py)
- [pysrc/generator.py](pysrc/generator.py)
- [pysrc/ild.py](pysrc/ild.py)
- [pysrc/ild_cdict.py](pysrc/ild_cdict.py)
- [pysrc/ild_codegen.py](pysrc/ild_codegen.py)
- [pysrc/ild_disp.py](pysrc/ild_disp.py)
- [pysrc/ild_easz.py](pysrc/ild_easz.py)
- [pysrc/ild_eosz.py](pysrc/ild_eosz.py)
- [pysrc/ild_imm.py](pysrc/ild_imm.py)
- [pysrc/ild_info.py](pysrc/ild_info.py)
- [pysrc/ild_modrm.py](pysrc/ild_modrm.py)
- [pysrc/ild_nt.py](pysrc/ild_nt.py)
- [pysrc/ild_phash.py](pysrc/ild_phash.py)
- [pysrc/ild_storage.py](pysrc/ild_storage.py)
- [pysrc/ildutil.py](pysrc/ildutil.py)
- [pysrc/nt_func_gen.py](pysrc/nt_func_gen.py)

</details>



## Purpose and Scope

This document covers XED's instruction decoder generation systems, which transform instruction set definitions into optimized C runtime libraries for decoding x86 instructions. The system consists of two major components: the main decoder generator and the Instruction Length Decoder (ILD) generation system.

The main decoder generator ([pysrc/generator.py]()) orchestrates the overall code generation process, parsing instruction definitions and creating the core decoding infrastructure. The ILD system generates specialized code for fast instruction length computation, which is critical for performance in instruction stream processing.

For information about instruction encoding generation, see [4.2](#4.2) and [4.3](#4.3). For the runtime decoder APIs, see [5.1](#5.1).

## System Architecture Overview

The decoder generation system follows a multi-stage pipeline that transforms high-level instruction definitions into optimized lookup tables and C functions:

```mermaid
graph TB
    subgraph "Input Processing"
        ISA_DEFS["ISA Definitions<br/>xed-isa.txt<br/>avx512-*.txt"]
        FIELD_DEFS["Field Definitions<br/>xed-fields.txt<br/>operand widths"]
        STATE_BITS["State Specifications<br/>xed-state-bits.txt"]
    end
    
    subgraph "Main Generator Pipeline"
        MAIN_GEN["generator.py<br/>all_generator_info_t<br/>Main orchestration"]
        PARSER["parser_t<br/>Pattern parsing<br/>Operand analysis"]
        INST_INFO["instruction_info_t<br/>Parsed instruction data<br/>Pattern + operands"]
    end
    
    subgraph "ILD Generation System"
        ILD_MAIN["ild.py<br/>pattern_t generation<br/>ILD orchestration"]
        ILD_CODEGEN["ild_codegen.py<br/>L1/L2/L3 function gen<br/>Lookup table creation"]
        CONSTRAINT_SYS["ild_cdict.py<br/>constraint_dict_t<br/>Perfect hash generation"]
    end
    
    subgraph "Generated Output"
        C_FUNCS["C Functions<br/>xed_ild_*.c<br/>Decoding functions"]
        LOOKUP_TABLES["Lookup Tables<br/>xed3-phash*.h<br/>Perfect hash tables"]
        HEADERS["Header Files<br/>Function prototypes<br/>Data structures"]
    end
    
    ISA_DEFS --> MAIN_GEN
    FIELD_DEFS --> MAIN_GEN
    STATE_BITS --> MAIN_GEN
    
    MAIN_GEN --> PARSER
    PARSER --> INST_INFO
    INST_INFO --> ILD_MAIN
    
    ILD_MAIN --> ILD_CODEGEN
    ILD_MAIN --> CONSTRAINT_SYS
    ILD_CODEGEN --> C_FUNCS
    CONSTRAINT_SYS --> LOOKUP_TABLES
    C_FUNCS --> HEADERS
    LOOKUP_TABLES --> HEADERS
```

Sources: [pysrc/generator.py:20-60](), [pysrc/ild.py:150-200](), [pysrc/ild_codegen.py:240-300]()

## Main Decoder Generator

The main decoder generator in `generator.py` serves as the orchestration hub for the entire code generation process. It implements a sophisticated parsing and analysis system that processes instruction definitions into structured data suitable for code generation.

### Core Data Structures

The system revolves around several key classes:

| Class | Purpose | Key Responsibilities |
|-------|---------|---------------------|
| `all_generator_info_t` | Global state container | Coordinates all generator components |
| `generator_info_t` | Individual generator context | Manages parser and output for each NT |
| `instruction_info_t` | Parsed instruction data | Contains pattern, operands, constraints |
| `partitionable_info_t` | Base pattern analysis | Bit pattern parsing and prebinding |

The `instruction_info_t` class [pysrc/generator.py:1067-1200]() represents a fully parsed instruction with its encoding pattern, operand specifications, and metadata like instruction class, category, and ISA set requirements.

### Pattern Processing Pipeline

```mermaid
graph LR
    subgraph "Input Pattern"
        RAW_PATTERN["Raw Pattern String<br/>'REX.W=1 0x48 MOD[mm] REG[rrr]'"]
    end
    
    subgraph "Pattern Parsing"
        PARSE_OPCODE["parse_opcode_spec()<br/>Tokenize and classify<br/>Handle hex, binary, NTs"]
        BIT_INFO["bit_info_t objects<br/>Typed bit representations<br/>Real bits vs constraints"]
        PREBINDING["prebinding_t objects<br/>Field capture patterns<br/>MOD[mm], REG[rrr]"]
    end
    
    subgraph "Analysis Output"
        IPATTERN["bits_list_t<br/>Structured bit sequence<br/>Types: bit, dontcare, operand, NT"]
        OPERANDS["operand_info_t list<br/>Parsed operand specs<br/>Types, visibility, widths"]
        CONSTRAINTS["Operand deciders<br/>REX.W=1, MODE!=3<br/>Field binding constraints"]
    end
    
    RAW_PATTERN --> PARSE_OPCODE
    PARSE_OPCODE --> BIT_INFO
    PARSE_OPCODE --> PREBINDING
    BIT_INFO --> IPATTERN
    PREBINDING --> OPERANDS
    PARSE_OPCODE --> CONSTRAINTS
```

The pattern parsing function `parse_opcode_spec()` [pysrc/generator.py:695-825]() handles multiple pattern element types:

- **Hex bytes**: `0x48` → converted to binary bits
- **Pattern bindings**: `MOD[mm]` → captured field with dontcare bits
- **Operand deciders**: `REX.W=1` → constraints for instruction selection
- **Nonterminals**: `MODRM()` → references to other grammar rules

Sources: [pysrc/generator.py:695-825](), [pysrc/generator.py:1067-1200](), [pysrc/generator.py:432-530]()

## Instruction Length Decoder (ILD) Generation

The ILD system generates highly optimized code for computing instruction lengths without full decoding. This is critical for performance in applications that need to scan instruction streams quickly.

### ILD Architecture Overview

```mermaid
graph TB
    subgraph "Pattern Analysis"
        PATTERN_GEN["pattern_t Generation<br/>ild.py:get_patterns()<br/>Convert instruction_info_t"]
        NT_ANALYSIS["NT Sequence Analysis<br/>EOSZ, EASZ, IMM, DISP<br/>Determine length factors"]
        CONSTRAINT_EXTRACT["Constraint Extraction<br/>Operand deciders<br/>Pattern dispatching"]
    end
    
    subgraph "Code Generation Layers"
        L3_GEN["L3 Functions<br/>ild_nt.py<br/>Basic NT lookups"]
        L2_GEN["L2 Functions<br/>ild_codegen.py<br/>Argument-dependent"]
        L1_GEN["L1 Functions<br/>Conflict resolution<br/>Map/opcode dispatch"]
    end
    
    subgraph "Hash Table Generation"
        CONSTRAINT_DICT["constraint_dict_t<br/>ild_cdict.py<br/>Perfect hash input"]
        PERFECT_HASH["Perfect Hash Functions<br/>ild_phash.py<br/>Minimal hash tables"]
        STATIC_TABLES["Static Lookup Tables<br/>256-entry arrays<br/>Fast runtime dispatch"]
    end
    
    PATTERN_GEN --> NT_ANALYSIS
    NT_ANALYSIS --> CONSTRAINT_EXTRACT
    CONSTRAINT_EXTRACT --> L3_GEN
    L3_GEN --> L2_GEN
    L2_GEN --> L1_GEN
    
    CONSTRAINT_EXTRACT --> CONSTRAINT_DICT
    CONSTRAINT_DICT --> PERFECT_HASH
    PERFECT_HASH --> STATIC_TABLES
```

### Pattern Generation and Analysis

The ILD system begins by converting `instruction_info_t` objects into `pattern_t` objects [pysrc/ild.py:297-400]() that contain ILD-specific analysis:

- **Map and opcode extraction**: Determines which instruction map and opcode byte
- **ModR/M analysis**: Whether instruction has ModR/M byte and extension opcodes  
- **Length-affecting sequences**: NT sequences that impact instruction length (EOSZ, EASZ, IMM, DISP)
- **Constraint analysis**: Operand deciders needed for pattern disambiguation

The `pattern_t` class extracts critical information for length computation:

| Field | Purpose | Example |
|-------|---------|---------|
| `insn_map` | Instruction map ID | `"legacy_map0"`, `"vex_map1"` |
| `opcode` | Primary opcode byte | `"0x48"`, `"0x0f"` |
| `has_modrm` | ModR/M byte presence | `True`/`False` |
| `eosz_nt_seq` | Operand size NTs | `["OSZ_NONTERM", "DF64"]` |
| `imm_nt_seq` | Immediate size NTs | `["SIMMz", "UIMM8"]` |

Sources: [pysrc/ild.py:297-400](), [pysrc/ild.py:245-280]()

### Multi-Level Function Generation

The ILD system generates functions at three levels of abstraction:

#### L3 Functions (Basic Lookups)
L3 functions [pysrc/ild_nt.py:200-400]() provide the most basic lookup operations, typically implementing simple table lookups or constant returns:

```c
// Example L3 function for immediate width
static inline xed_bits_t xed_lookup_function_SIMM8_IMM_WIDTH_l3() {
    return 1; // 8-bit immediate = 1 byte
}
```

#### L2 Functions (Argument-Dependent)
L2 functions [pysrc/ild_codegen.py:136-200]() add argument dependencies, typically taking operand size (EOSZ) or address size (EASZ) as parameters:

```c
// Example L2 function that depends on EOSZ
static inline void xed_lookup_function_SIMMz_EOSZ_l2(xed_decoded_inst_t* x) {
    xed_bits_t eosz = xed3_operand_get_eosz(x);
    xed_bits_t imm_width = xed_lookup_function_SIMMz_IMM_WIDTH_l3(eosz);
    xed3_operand_set_imm_width(x, imm_width);
}
```

#### L1 Functions (Conflict Resolution)
L1 functions [pysrc/ild_codegen.py:624-700]() resolve conflicts when multiple instructions share the same map/opcode but have different length properties. They dispatch based on additional constraints like ModR/M.reg field or machine mode.

Sources: [pysrc/ild_codegen.py:80-200](), [pysrc/ild_codegen.py:624-700](), [pysrc/ild_nt.py:200-400]()

## Constraint-Based Perfect Hash Generation

The ILD system uses constraint-based perfect hash functions to generate efficient lookup tables for instruction pattern matching. This system is implemented primarily in `ild_cdict.py` and `ild_phash.py`.

### Constraint Dictionary System

```mermaid
graph LR
    subgraph "Input Constraints"
        PATTERNS["Pattern Constraints<br/>REX.W=1, MOD!=3<br/>VEXVALID=0"]
        STATE_SPACE["State Space<br/>Valid operand values<br/>Field bit widths"]
    end
    
    subgraph "Constraint Processing"
        CDICT["constraint_dict_t<br/>Unified constraint analysis<br/>Conflict detection"]
        OPTIMIZATION["Constraint Optimization<br/>MOD3, VEXDEST210_7<br/>Binary reductions"]
        TUPLE2RULE["Tuple Mapping<br/>Constraint combinations<br/>→ Actions/Rules"]
    end
    
    subgraph "Hash Generation"
        PERFECT_HASH["Perfect Hash Function<br/>ild_phash.py<br/>Minimal collision-free"]
        HASH_TABLE["Hash Lookup Table<br/>Runtime dispatch<br/>Function pointers"]
    end
    
    PATTERNS --> CDICT
    STATE_SPACE --> CDICT
    CDICT --> OPTIMIZATION
    OPTIMIZATION --> TUPLE2RULE
    TUPLE2RULE --> PERFECT_HASH
    PERFECT_HASH --> HASH_TABLE
```

The `constraint_dict_t` class [pysrc/ild_cdict.py:550-700]() performs several critical optimizations:

**Binary Constraint Optimization**: Common constraint patterns are optimized to single-bit checks:
- `MOD=3` vs `MOD!=3` → `MOD3` (1 bit instead of 2)
- `VEXDEST210=7` → `VEXDEST210_7` (1 bit instead of 3)  
- `RM=4` → `RM4` (1 bit instead of 3)

**Constraint Conflict Resolution**: When multiple patterns share the same map/opcode, the system generates hash functions that distinguish them based on their constraint differences.

### Perfect Hash Function Generation  

The perfect hash system [pysrc/ild_phash.py:40-200]() creates minimal hash tables where each constraint combination maps to exactly one hash bucket:

```c
// Generated hash function example
static inline xed_uint32_t hash_func_map0_op48(xed_uint64_t key) {
    return (key * 0x9e3779b97f4a7c15ULL) >> 61; // 3-bit hash for 8 entries
}

// Generated lookup table
static const xed3_find_func_t lu_table[8] = {
    xed3_phash_find_map0_op48_key0, // REX.W=0, MOD=0
    xed3_phash_find_map0_op48_key1, // REX.W=0, MOD=1  
    // ... more entries
};
```

The hash key is constructed by packing constraint values into a single integer, with bit allocation determined by the constraint's possible value range.

Sources: [pysrc/ild_cdict.py:550-700](), [pysrc/ild_phash.py:40-200](), [pysrc/ild_cdict.py:480-550]()

## Generated Code Structure

The decoder generation system produces a hierarchical structure of C code organized by encoding space (Legacy, VEX, EVEX) and instruction map:

### Static Dispatch Architecture

```mermaid
graph TB
    subgraph "Top-Level Dispatch"
        MAIN_TABLE["xed3_phash_lu[vexvalid][map_id]<br/>2D dispatch array<br/>Encoding space × Map"]
    end
    
    subgraph "Per-Map Arrays"
        MAP0_ARRAY["xed3_phash_vv0_map_legacy_map0[256]<br/>256-entry opcode array<br/>Function pointers"]
        MAP1_ARRAY["xed3_phash_vv0_map_legacy_map1[256]<br/>Legacy map 1 opcodes"]
        VEX_ARRAYS["VEX map arrays<br/>xed3_phash_vv1_map_*<br/>VEX encoding space"]
    end
    
    subgraph "Per-Opcode Functions"
        HASH_FUNCS["Perfect Hash Functions<br/>xed3_phash_find_map0_op*<br/>Constraint-based dispatch"]
        L1_FUNCS["L1 Resolution Functions<br/>Conflict resolution<br/>ModR/M, mode-based"]
        L2_FUNCS["L2 Length Functions<br/>EOSZ/EASZ dependent<br/>IMM/DISP computation"]
    end
    
    MAIN_TABLE --> MAP0_ARRAY
    MAIN_TABLE --> MAP1_ARRAY  
    MAIN_TABLE --> VEX_ARRAYS
    MAP0_ARRAY --> HASH_FUNCS
    MAP1_ARRAY --> HASH_FUNCS
    VEX_ARRAYS --> HASH_FUNCS
    HASH_FUNCS --> L1_FUNCS
    L1_FUNCS --> L2_FUNCS
```

### File Organization

The generated files follow a consistent naming pattern:

| File Pattern | Purpose | Example |
|-------------|---------|---------|
| `xed3-phash-vv*.h` | Perfect hash functions | `xed3-phash-vv0.h` (Legacy) |
| `xed3-phash-lu-vv*.c` | Lookup table arrays | `xed3-phash-lu-vv1.c` (VEX) |
| `xed-ild-*-l*.h` | ILD function layers | `xed-ild-imm-l2.h` |
| `xed3-operand-lu.h` | Operand access functions | Runtime operand getters |

The main dispatch header `xed3-phash.h` [pysrc/ild_codegen.py:320-360]() contains the top-level dispatch table that maps `(vexvalid, map_id)` pairs to 256-entry opcode arrays.

Sources: [pysrc/ild_codegen.py:240-360](), [pysrc/ild_codegen.py:435-500](), [pysrc/ild.py:140-150]()

---

# Page: Fast Encoder Generation (ENC2)

# Fast Encoder Generation (ENC2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/private/xed-enc2-check.h](include/private/xed-enc2-check.h)
- [include/private/xed-enc2-private.h](include/private/xed-enc2-private.h)
- [pysrc/enc2argcheck.py](pysrc/enc2argcheck.py)
- [pysrc/enc2common.py](pysrc/enc2common.py)
- [pysrc/enc2gen.py](pysrc/enc2gen.py)
- [pysrc/enc2test.py](pysrc/enc2test.py)
- [src/enc2/xed-encode-direct.c](src/enc2/xed-encode-direct.c)
- [src/enc2chk/xed-enc2-check.c](src/enc2chk/xed-enc2-check.c)
- [src/enc2test/test.c](src/enc2test/test.c)
- [src/enc2test/xed-histogram.h](src/enc2test/xed-histogram.h)

</details>



The Fast Encoder Generation (ENC2) system is a specialized code generation framework within XED that produces optimized C functions for x86 instruction encoding. Unlike the standard encoder (covered in [Standard Encoder Generation](#4.3)), ENC2 focuses on performance by generating direct, specialized encoding functions for each instruction form, avoiding the overhead of the more flexible but slower generic encoding interface.

For information about using the generated ENC2 runtime APIs, see [Fast Encoding APIs (ENC2)](#5.3).

## 1. Overview and Purpose

ENC2 generates thousands of specialized encoding functions that directly emit instruction bytes with minimal runtime overhead. Each function is tailored for a specific instruction form with specific operand types, making it significantly faster than the generic encoder.

The key characteristics of ENC2 include:

- Direct byte emission without intermediate representation
- Specialized functions for each instruction variant
- Minimal runtime decision-making
- Optimized register encoding
- Support for all x86 encoding spaces (legacy, VEX, EVEX)

```mermaid
graph TB
    subgraph "ENC2 Generation System"
        ENC2GEN["enc2gen.py<br/>Main ENC2 Generator"]
        PATTERNS["Instruction Pattern<br/>Analysis"]
        FUNCGEN["Encoding Function<br/>Generation"]
        TESTGEN["Test Function<br/>Generation"]
        ARGCHECK["Argument Checking<br/>Generation"]
    end

    subgraph "Input Data"
        ISA["XED ISA Definitions<br/>Instruction patterns"]
        ENCBITS["Encoding Bits<br/>Prefixes, opcodes, etc."]
    end

    subgraph "Generated Output"
        ENCFUNCS["Direct Encoding Functions<br/>Thousands of specialized C functions"]
        TESTFUNCS["Test Functions<br/>Validation code"]
        ARGCHECKFUNCS["Argument Checking Functions<br/>Runtime validation"]
    end

    ISA --> PATTERNS
    ENCBITS --> PATTERNS
    PATTERNS --> FUNCGEN
    FUNCGEN --> ENCFUNCS
    FUNCGEN --> TESTGEN
    TESTGEN --> TESTFUNCS
    FUNCGEN --> ARGCHECK
    ARGCHECK --> ARGCHECKFUNCS
```

Sources: [pysrc/enc2gen.py:21-22](), [pysrc/enc2gen.py:96-183]()

## 2. ENC2 Generation Process

The ENC2 generator analyzes instruction patterns and creates specialized encoding functions based on operand types and encoding requirements.

### 2.1 Function Naming Convention

ENC2 uses a systematic naming convention that encodes the instruction's operand types and other characteristics:

```
xed_enc_<instruction>_<operand_signature>[_<additional_qualifiers>]
```

Where:
- `<instruction>` is the instruction mnemonic
- `<operand_signature>` describes the operand types (e.g., `r32_m32` for a 32-bit register and memory operand)
- `<additional_qualifiers>` may include:
  - `_a<size>` for address size
  - `_e` for EVEX-encoded instructions
  - `_amd` for AMD-specific instructions
  - `_md<mode>` for mode-specific variants

Sources: [pysrc/enc2gen.py:958-993]()

### 2.2 Operand Signature Generation

The operand signature is a critical part of the function name, encoding the types of operands the function handles:

```mermaid
flowchart LR
    subgraph "Operand Analysis"
        OP["Instruction Operands"]
        SIG["Operand Signature"]
        
        subgraph "Register Types"
            GPR["GPR: r8/r16/r32/r64"]
            SIMD["SIMD: x/y/z (xmm/ymm/zmm)"]
            SPECIAL["Special: k/mm/cr/dr"]
        end
        
        subgraph "Memory Types"
            MEM["Memory: m8/m16/m32/m64"]
            VSIB["VSIB: mx/my/mz"]
        end
        
        subgraph "Immediate Types"
            IMM["Immediate: i8/i16/i32/i64"]
        end
    end
    
    OP --> GPR & SIMD & SPECIAL & MEM & VSIB & IMM
    GPR & SIMD & SPECIAL & MEM & VSIB & IMM --> SIG
```

Sources: [pysrc/enc2gen.py:996-1176]()

## 3. ENC2 Runtime Components

The ENC2 system generates several runtime components that work together to provide fast instruction encoding.

### 3.1 Request Structure

The core of the runtime system is the `xed_enc2_req_t` structure, which holds the encoding state:

```mermaid
classDiagram
    class xed_enc2_req_t {
        +xed_uint8_t* itext
        +xed_uint32_t cursor
        +xed_uint8_t has_sib
        +xed_uint8_t has_disp8
        +xed_uint8_t has_disp16
        +xed_uint8_t has_disp32
        +xed_uint8_t mod
        +xed_uint8_t reg
        +xed_uint8_t rm
        +xed_uint8_t rexw
        +xed_uint8_t rexr
        +xed_uint8_t rexx
        +xed_uint8_t rexb
        +xed_uint8_t evexaaa
        +xed_uint8_t evexvv
        +xed_uint8_t evexz
        +xed_uint8_t sibscale
        +xed_uint8_t sibindex
        +xed_uint8_t sibbase
    }
```

Sources: [include/private/xed-enc2-private.h:28-258]()

### 3.2 Encoding Helper Functions

The ENC2 system includes numerous helper functions for encoding specific instruction components:

| Function Category | Purpose | Examples |
|------------------|---------|----------|
| Register Encoding | Encode registers in various fields | `enc_modrm_reg_gpr32`, `enc_evex_vvvv_reg_zmm` |
| Prefix Emission | Emit instruction prefixes | `emit_rex`, `emit_evex` |
| ModRM/SIB Emission | Emit addressing bytes | `emit_modrm`, `emit_sib` |
| Memory Addressing | Handle memory operands | `enc_modrm_rm_mem_bisd32_a64` |
| Immediate/Displacement | Handle immediate values | `emit_i8`, `emit_u32` |

Sources: [src/enc2/xed-encode-direct.c:37-183](), [src/enc2/xed-encode-direct.c:273-308](), [include/private/xed-enc2-private.h:263-424]()

## 4. Generated Encoding Functions

The ENC2 generator creates thousands of specialized encoding functions, each optimized for a specific instruction form.

### 4.1 Function Structure

Each generated encoding function follows a similar pattern:

1. Initialize the request structure
2. Encode registers and operands
3. Emit prefixes (REX, VEX, EVEX)
4. Emit opcode bytes
5. Emit ModRM/SIB bytes if needed
6. Emit displacement and immediate values if needed

```mermaid
flowchart TD
    INIT["Initialize Request"] --> REGS["Encode Registers"]
    REGS --> PREFIX["Emit Prefixes"]
    PREFIX --> OPCODE["Emit Opcode"]
    OPCODE --> MODRM["Emit ModRM/SIB"]
    MODRM --> IMM["Emit Immediates/Displacements"]
    IMM --> RETURN["Return Encoded Length"]
```

Sources: [pysrc/enc2gen.py:580-605]()

### 4.2 Encoding Spaces Support

ENC2 supports all x86 encoding spaces with specialized handling for each:

| Encoding Space | Prefix Handling | Register Encoding | Examples |
|----------------|----------------|-------------------|----------|
| Legacy | REX prefixes | ModRM/SIB | `emit_rex`, `emit_rex_if_needed` |
| VEX | VEX prefixes (C4/C5) | VVVV field | `emit_vex_c4`, `emit_vex_c5` |
| EVEX | EVEX prefix (62h) | EVEX.V'/EVEX.aaa | `emit_evex` |

Sources: [include/private/xed-enc2-private.h:324-424]()

## 5. Argument Checking

ENC2 includes an optional argument validation system to catch programming errors at runtime.

### 5.1 Argument Check Functions

For each encoding function, ENC2 generates a corresponding argument checking function:

```mermaid
flowchart LR
    APP["Application Code"] --> CHKFUNC["Argument Check Function<br/>xed_enc_*_chk()"]
    CHKFUNC --> VALIDATE["Validate Arguments<br/>Register types, ranges, etc."]
    VALIDATE --> ENCFUNC["Encoding Function<br/>xed_enc_*()"]
    ENCFUNC --> BYTES["Encoded Instruction Bytes"]
```

Sources: [pysrc/enc2argcheck.py:24-110](), [src/enc2chk/xed-enc2-check.c:26-196]()

### 5.2 Validation Rules

The argument checking system validates various aspects of the input:

| Validation Type | Examples |
|-----------------|----------|
| Register Type | Ensure XMM registers are used where required |
| Register Range | Ensure registers are valid for the current mode |
| Special Restrictions | Handle special cases like RSP not being valid as an index |
| Value Ranges | Validate scale factors, rounding modes, etc. |

Sources: [src/enc2chk/xed-enc2-check.c:28-179](), [include/private/xed-enc2-check.h:26-58]()

## 6. Testing System

ENC2 includes a comprehensive testing system to validate the correctness of the generated encoding functions.

### 6.1 Test Function Generation

For each encoding function, ENC2 generates multiple test functions that:

1. Call the encoding function with various inputs
2. Decode the resulting bytes
3. Verify that the decoded instruction matches the expected form

```mermaid
flowchart TD
    TESTFUNC["Test Function"] --> ENCFUNC["Call Encoding Function"]
    ENCFUNC --> BYTES["Get Encoded Bytes"]
    BYTES --> DECODE["Decode Bytes"]
    DECODE --> VERIFY["Verify Instruction Form"]
    VERIFY --> RESULT["Report Success/Failure"]
```

Sources: [pysrc/enc2test.py:27-584](), [src/enc2test/test.c:116-198]()

### 6.2 Test Execution

The test system includes a driver program that:

1. Executes all test functions
2. Reports success/failure for each test
3. Provides performance metrics
4. Can generate test output in various formats

Sources: [src/enc2test/test.c:203-366]()

## 7. Integration with XED

ENC2 integrates with the broader XED system to provide a high-performance encoding option.

### 7.1 Relationship to Other Encoders

ENC2 complements the standard encoder, providing a faster alternative when performance is critical:

```mermaid
flowchart LR
    subgraph "XED Encoding Options"
        STANDARD["Standard Encoder<br/>Flexible, feature-rich"]
        ENC2["ENC2 Fast Encoder<br/>High performance"]
    end
    
    APP["Application"] --> CHOICE{"Performance<br/>Critical?"}
    CHOICE -->|Yes| ENC2
    CHOICE -->|No| STANDARD
```

Sources: [src/enc2/xed-encode-direct.c:18-22]()

### 7.2 Error Handling

ENC2 includes a configurable error handling system:

```mermaid
flowchart TD
    ERROR["Error Detected"] --> HANDLER{"Custom<br/>Handler?"}
    HANDLER -->|Yes| CUSTOM["Call User Handler"]
    HANDLER -->|No| DEFAULT["Print Error & Abort"]
```

Sources: [src/enc2/xed-encode-direct.c:583-605]()

## 8. Performance Considerations

ENC2 is designed for maximum performance through several optimizations:

1. **Direct Byte Emission**: No intermediate representation
2. **Specialized Functions**: Each function handles exactly one instruction form
3. **Minimal Runtime Decisions**: Most decisions made at generation time
4. **Zero-Initialization Optimization**: Only set fields that need non-zero values
5. **Efficient Register Encoding**: Direct bit manipulation without lookup tables

Sources: [src/enc2/xed-encode-direct.c:37-183](), [include/private/xed-enc2-private.h:263-424]()

## 9. Conclusion

The ENC2 Fast Encoder Generation system provides a high-performance alternative to the standard XED encoder by generating thousands of specialized encoding functions. While it sacrifices some flexibility compared to the standard encoder, it offers significantly better performance for applications where encoding speed is critical.

For information about using the generated ENC2 runtime APIs, see [Fast Encoding APIs (ENC2)](#5.3).

---

# Page: Standard Encoder Generation

# Standard Encoder Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pysrc/actions.py](pysrc/actions.py)
- [pysrc/codegen.py](pysrc/codegen.py)
- [pysrc/ctables.py](pysrc/ctables.py)
- [pysrc/enum_txt_writer.py](pysrc/enum_txt_writer.py)
- [pysrc/enumer-test.H](pysrc/enumer-test.H)
- [pysrc/enumer-test.cpp](pysrc/enumer-test.cpp)
- [pysrc/enumer.py](pysrc/enumer.py)
- [pysrc/flag_gen.py](pysrc/flag_gen.py)
- [pysrc/genutil.py](pysrc/genutil.py)
- [pysrc/ins_emit.py](pysrc/ins_emit.py)
- [pysrc/opnds.py](pysrc/opnds.py)
- [pysrc/patterns.py](pysrc/patterns.py)
- [pysrc/read-encfile.py](pysrc/read-encfile.py)

</details>



This document describes the standard encoder generation system in XED, which is responsible for creating the flexible encoder infrastructure that supports general-purpose instruction encoding with full feature support. The standard encoder provides a more flexible alternative to the high-performance ENC2 fast encoder (covered in [Fast Encoder Generation (ENC2)](#4.2)), trading some performance for greater flexibility and support for the full range of encoding patterns.

## 1. Overview

The standard encoder generation system processes encoding rules defined in the XED instruction database and generates C code that implements the encoding logic. Unlike the fast encoder (ENC2) which uses direct function calls for each instruction variant, the standard encoder uses a more flexible approach based on pattern matching and rule evaluation.

The system reads encoding rules from specification files, processes them into an intermediate representation, and then generates C code that implements the encoding logic. This includes:

1. Parsing encoding rules and conditions
2. Generating field binding patterns
3. Creating emit patterns for instruction bytes
4. Building lookup tables for efficient encoding

```mermaid
graph TD
    subgraph "Input Files"
        ISA_DEFS["ISA Definition Files<br/>*.txt"]
    end
    
    subgraph "Encoder Generation"
        READ_ENC["read-encfile.py<br/>Parse encoding rules"]
        RULE_PROC["Rule Processing<br/>Conditions & Actions"]
        PATTERN_GEN["Pattern Generation<br/>Field bindings & Emit patterns"]
        CODE_GEN["Code Generation<br/>C functions & tables"]
    end
    
    subgraph "Generated Output"
        FB_FUNCS["Field Binding Functions<br/>xed_encode_instruction_fb_pattern_*"]
        EMIT_FUNCS["Emit Pattern Functions<br/>xed_encode_instruction_emit_pattern_*"]
        TABLES["Lookup Tables<br/>Field values & patterns"]
    end
    
    ISA_DEFS --> READ_ENC
    READ_ENC --> RULE_PROC
    RULE_PROC --> PATTERN_GEN
    PATTERN_GEN --> CODE_GEN
    CODE_GEN --> FB_FUNCS
    CODE_GEN --> EMIT_FUNCS
    CODE_GEN --> TABLES
```

Sources: [pysrc/read-encfile.py:1-100](). [pysrc/ins_emit.py:1-50]()

## 2. Encoding Rule Structure

Encoding rules in XED consist of conditions and actions. The conditions determine when a rule applies, and the actions specify what to do when the rule is selected.

### 2.1 Conditions

Conditions are expressions that test operand values, register types, or other instruction properties. They can include:

- Equality tests (`REG0=GPR32`)
- Inequality tests (`REG0!=XED_REG_INVALID`)
- Bit field tests (`MOD[mm]=*`)
- Nonterminal lookup functions (`REG0=GPRv_R()`)

```mermaid
classDiagram
    class condition_t {
        +string field_name
        +string bits
        +rvalue_t rvalue
        +bool equals
        +string lencode
        +string chip_check
        +bool is_bit_capture()
        +bool is_otherwise()
        +bool is_reg_type()
        +string emit_code()
    }
    
    class conditions_t {
        +List~condition_t~ and_conditions
        +bool contains(string)
        +void and_cond(condition_t)
        +bool has_otherwise()
        +List compute_field_capture_list()
        +List emit_code()
    }
    
    class rvalue_t {
        +string string
        +bool nt
        +string value
        +bool nonterminal()
        +bool null()
        +bool any_valid()
    }
    
    conditions_t "1" *-- "many" condition_t
    condition_t "1" --> "1" rvalue_t
```

Sources: [pysrc/read-encfile.py:364-533]()

### 2.2 Actions

Actions specify what happens when a rule's conditions are met. There are several types of actions:

- Field bindings: Set operand values (`VEXVALID=1`)
- Emit actions: Output instruction bytes (`0x0F`)
- Nonterminal actions: Call other encoding functions (`VEX_PREFIX()`)
- Error/Nothing actions: Special control flow actions

```mermaid
classDiagram
    class action_t {
        +ActionType type
        +string field_name
        +string value
        +string nt
        +string ntluf
        +int int_value
        +ActionEmitType emit_type
        +int nbits
        +bool is_nothing()
        +bool is_error()
        +bool is_nonterminal()
        +bool is_field_binding()
        +bool is_emit_action()
        +List emit_code(string)
    }
    
    class ActionType {
        <<enumeration>>
        FIELD_BINDING
        EMIT
        NONTERMINAL
        NONTERMINAL_LOOKUP_FN
        ERROR
        NOTHING
        RETURN
    }
    
    class ActionEmitType {
        <<enumeration>>
        NUMERIC
        LETTERS
        REG
        DUMMY
    }
    
    action_t --> ActionType
    action_t --> ActionEmitType
```

Sources: [pysrc/actions.py:65-320]()

## 3. Rule Processing Pipeline

The standard encoder generation follows a multi-stage pipeline to process encoding rules and generate code.

### 3.1 Rule Parsing

The first stage parses encoding rules from input files and creates rule objects that represent the conditions and actions.

```mermaid
flowchart TD
    A["Input Rule Text"] --> B["Parse Conditions"]
    B --> C["Parse Actions"]
    C --> D["Create rule_t Object"]
    D --> E["Organize Rules by Nonterminal"]
    
    subgraph "Rule Object Structure"
        F["rule_t"] --> G["conditions_t"]
        F --> H["List of action_t"]
        G --> I["List of condition_t"]
    end
```

Sources: [pysrc/read-encfile.py:668-780]()

### 3.2 Pattern Identification

The system identifies common patterns in the encoding rules to optimize code generation:

1. **Field Binding Patterns**: Groups of field settings that occur together
2. **Emit Patterns**: Sequences of byte emissions that form instruction encodings

```mermaid
flowchart LR
    A["Rule Collection"] --> B["Extract Field Bindings"]
    A --> C["Extract Emit Actions"]
    B --> D["Group Similar Field Bindings"]
    C --> E["Group Similar Emit Patterns"]
    D --> F["Assign Pattern IDs"]
    E --> G["Assign Pattern IDs"]
    F --> H["Generate Pattern Functions"]
    G --> I["Generate Pattern Functions"]
```

Sources: [pysrc/ins_emit.py:430-529]()

### 3.3 Code Generation

The final stage generates C code for the encoder:

1. Field binding functions that set operand values
2. Emit functions that output instruction bytes
3. Lookup tables for pattern selection

```mermaid
flowchart TD
    A["Processed Rules"] --> B["Generate Field Binding Functions"]
    A --> C["Generate Emit Functions"]
    A --> D["Generate Lookup Tables"]
    B --> E["xed_encode_instruction_fb_pattern_*"]
    C --> F["xed_encode_instruction_emit_pattern_*"]
    D --> G["Field Value Tables"]
    D --> H["Pattern Index Tables"]
```

Sources: [pysrc/ins_emit.py:396-429](), [pysrc/ins_emit.py:342-395]()

## 4. Field Binding Generation

Field binding is the process of setting operand values in the encoder request structure. The system generates optimized functions for common field binding patterns.

### 4.1 Field Binding Pattern Identification

The system analyzes all encoding rules to identify common patterns of field bindings:

```python
# Simplified pseudocode for field binding pattern identification
def make_field_bindings_pattern(iform):
    bind_actions = []
    for action in iform.rule.actions:
        if action.is_field_binding():
            bind_actions.append(action.field_name)
    
    fb_ptrn = ', '.join(sorted(bind_actions))
    iform.fb_ptrn = fb_ptrn
```

Sources: [pysrc/ins_emit.py:725-747]()

### 4.2 Field Binding Function Generation

For each unique field binding pattern, the system generates a C function that sets the corresponding operand values:

```mermaid
flowchart TD
    A["Field Binding Pattern"] --> B["Generate Function Header"]
    B --> C["Generate Field Value Lookup"]
    C --> D["Generate Field Setting Code"]
    
    subgraph "Example Function"
        E["void xed_encode_instruction_fb_pattern_42(xed_encoder_request_t* xes) {"]
        F["    const xed_uint8_t* val;"]
        G["    val = xed_encoder_get_start_field_value(xes);"]
        H["    xed_encoder_request_set_reg(xes, *(val+0));"]
        I["    xed_encoder_request_set_mod(xes, *(val+1));"]
        J["    xed_encoder_request_set_rm(xes, *(val+2));"]
        K["}"]
    end
```

Sources: [pysrc/ins_emit.py:396-429]()

## 5. Emit Pattern Generation

Emit patterns define how to output the actual instruction bytes. The system generates specialized functions for each unique emit pattern.

### 5.1 Emit Pattern Identification

The system analyzes encoding rules to identify unique patterns of byte emissions:

```python
# Simplified pseudocode for emit pattern identification
def make_emit_pattern(iform):
    emit_pattern = []
    for action in iform.rule.actions:
        if action.is_emit_action():
            if action.field_name:
                emit_pattern.append(f"emit {action.field_name} nbits={action.nbits}")
            else:
                emit_pattern.append(f"emit {action.field_name} nbits={action.nbits} intval={action.int_value}")
    
    iform.emit_actions = '_'.join(emit_pattern)
```

Sources: [pysrc/ins_emit.py:749-768]()

### 5.2 Emit Function Generation

For each unique emit pattern, the system generates a C function that outputs the instruction bytes:

```mermaid
flowchart TD
    A["Emit Pattern"] --> B["Generate Function Header"]
    B --> C["Process Legacy Map/Escape Bytes"]
    C --> D["Process Nominal Opcode"]
    D --> E["Process Additional Bytes"]
    
    subgraph "Example Function"
        F["void xed_encode_instruction_emit_pattern_17(xed_encoder_request_t* xes) {"]
        G["    // Legacy map handling"]
        H["    if (!xed_encoder_request_get_rex2(xes))"]
        I["        xed_encoder_request_emit_bytes(xes, 8, 0x0F);"]
        J["    // Nominal opcode"]
        K["    xed_encoder_request_emit_bytes(xes, 8, xed_encoder_get_nominal_opcode(xes));"]
        L["    // ModRM byte"]
        M["    xed_encoder_request_encode_emit(xes, 8, xed_encoder_get_modrm(xes));"]
        N["}"]
    end
```

Sources: [pysrc/ins_emit.py:342-395]()

## 6. Instruction Encoding Process

When encoding an instruction using the standard encoder, the system follows these steps:

1. Set up the encoder request with instruction operands
2. Select the appropriate encoding rule based on operands
3. Apply field bindings to set internal fields
4. Use emit patterns to output instruction bytes

```mermaid
sequenceDiagram
    participant App as Application
    participant Encoder as XED Encoder
    participant FB as Field Binding
    participant Emit as Emit Pattern
    
    App->>Encoder: xed_encode(instruction)
    Encoder->>Encoder: Find matching encoding rule
    Encoder->>FB: Call field binding function
    FB->>Encoder: Set internal fields
    Encoder->>Emit: Call emit pattern function
    Emit->>Encoder: Output instruction bytes
    Encoder->>App: Return encoded instruction
```

Sources: [pysrc/read-encfile.py:797-834](), [pysrc/read-encfile.py:836-896]()

## 7. Instruction Groups and Optimization

To optimize the encoding process, the system groups similar instructions together based on their encoding patterns.

### 7.1 Instruction Grouping

Instructions with similar encoding patterns are grouped together to reduce code size and improve performance:

```mermaid
classDiagram
    class ins_group_t {
        +Map iclass2iforms
        +List iforms
        +List iclasses
        +void add_iclass(string, List)
        +List get_iclasses()
        +List get_ith_iforms(int)
        +List get_ith_field(int, string)
        +void sort()
        +List gen_iform_ids_table()
    }
    
    class instructions_group_t {
        +Map iclass2group
        +List groups
        +int num_groups()
        +Map get_iclass2group()
        +Map get_iclass2index_in_group()
    }
    
    instructions_group_t "1" *-- "many" ins_group_t
```

Sources: [pysrc/ins_emit.py:56-183](), [pysrc/ins_emit.py:190-278]()

### 7.2 Table-Based Encoding

The system uses tables to efficiently map from instruction classes to encoding patterns:

```mermaid
flowchart TD
    A["Instruction Class"] --> B["Group Lookup Table"]
    B --> C["Pattern Index Table"]
    C --> D["Field Binding Function"]
    C --> E["Emit Pattern Function"]
    D --> F["Field Value Table"]
    F --> G["Set Operand Fields"]
    E --> H["Output Instruction Bytes"]
```

Sources: [pysrc/ins_emit.py:241-278]()

## 8. Integration with XED Encoder

The standard encoder generation system integrates with the overall XED encoder framework:

```mermaid
flowchart LR
    subgraph "XED Encoder Framework"
        A["Encoder API<br/>xed-encode.h"] --> B["Encoder Request<br/>xed_encoder_request_t"]
        B --> C["Standard Encoder<br/>xed-encode.c"]
        B --> D["Fast Encoder (ENC2)<br/>xed-encode-direct.c"]
        C --> E["Field Binding Functions"]
        C --> F["Emit Pattern Functions"]
    end
    
    subgraph "Code Generation"
        G["read-encfile.py"] --> H["ins_emit.py"]
        H --> I["Generated Field Binding Code"]
        H --> J["Generated Emit Pattern Code"]
    end
    
    I --> E
    J --> F
```

Sources: [pysrc/read-encfile.py:97-98]()

## 9. Summary

The standard encoder generation system in XED provides a flexible approach to instruction encoding that supports the full range of x86 instruction features. By analyzing encoding rules, identifying common patterns, and generating optimized code, the system balances flexibility with performance.

Key components include:
- Rule parsing and condition evaluation
- Field binding pattern identification and function generation
- Emit pattern identification and function generation
- Instruction grouping for optimization

This system complements the fast encoder (ENC2) by providing more comprehensive encoding capabilities at the cost of some performance overhead.

---

# Page: Direct Encoding Interface

# Direct Encoding Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/public/xed/xed-encode-direct.h](include/public/xed/xed-encode-direct.h)
- [include/public/xed/xed-util.h](include/public/xed/xed-util.h)
- [src/common/xed-portability.c](src/common/xed-portability.c)
- [src/common/xed-util.c](src/common/xed-util.c)

</details>



The Direct Encoding Interface (also known as ENC2) provides a high-performance, low-level API for encoding x86 instructions. This interface is designed for applications that require maximum encoding speed with minimal overhead. Unlike the more flexible standard encoding API (covered in [Standard Encoder Generation](#4.3) and [Instruction Encoding APIs](#5.2)), the Direct Encoding Interface offers specialized functions for encoding specific instructions with optimized code paths.

Sources: [include/public/xed/xed-encode-direct.h:29-33]()

## Overview of the ENC2 System

The ENC2 (Encoder 2) system is a specialized encoding subsystem within XED that provides direct instruction encoding capabilities. It focuses on performance by eliminating the overhead associated with the more general-purpose encoding interfaces. The system consists of:

1. A lightweight request structure for managing encoding state
2. Direct encoding functions for specific instruction forms
3. Helper functions for common encoding tasks
4. Error handling mechanisms

Sources: [include/public/xed/xed-encode-direct.h:29-33](), [include/public/xed/xed-encode-direct.h:78-84]()

```mermaid
graph TB
    subgraph "ENC2 Direct Encoding System"
        REQUEST["xed_enc2_req_t<br/>Lightweight encoding state"]
        PAYLOAD["xed_enc2_req_payload_t<br/>Internal encoding fields"]
        DIRECT_FUNCS["Direct Encoding Functions<br/>Instruction-specific encoders"]
        HELPERS["Helper Functions<br/>Segment prefixes, etc."]
        ERROR["Error Handling<br/>User-configurable abort"]
    end

    subgraph "Client Application"
        APP["Application Code"]
        BUFFER["Output Buffer<br/>Raw instruction bytes"]
    end

    APP -- "1. Initialize" --> REQUEST
    APP -- "2. Allocate" --> BUFFER
    REQUEST -- "Contains" --> PAYLOAD
    APP -- "3. Call specific encoder" --> DIRECT_FUNCS
    APP -- "4. Call if needed" --> HELPERS
    DIRECT_FUNCS -- "Write bytes to" --> BUFFER
    HELPERS -- "Write bytes to" --> BUFFER
    ERROR -- "Reports issues to" --> APP
    
    BUFFER -- "5. Extract encoded length" --> APP
```

Sources: [include/public/xed/xed-encode-direct.h:32-76](), [include/public/xed/xed-encode-direct.h:88-97](), [include/public/xed/xed-encode-direct.h:102-103]()

## Core Data Structures

### The ENC2 Request Structure

The core of the Direct Encoding Interface is the `xed_enc2_req_t` structure, which maintains the state needed for encoding instructions. This structure is a wrapper around the internal `xed_enc2_req_payload_t` structure that contains the actual encoding fields.

```mermaid
classDiagram
    class xed_enc2_req_t {
        +xed_enc2_req_payload_t s
    }
    
    class xed_enc2_req_payload_t {
        +xed_uint8_t* itext
        +xed_uint32_t cursor
        +xed_uint32_t has_sib
        +xed_uint32_t has_disp8
        +xed_uint32_t has_disp16
        +xed_uint32_t has_disp32
        +xed_uint32_t rexw
        +xed_uint32_t rexr
        +xed_uint32_t rexx
        +xed_uint32_t rexb
        +xed_uint32_t mod
        +xed_uint32_t reg
        +xed_uint32_t rm
        +Other encoding fields...
    }
    
    xed_enc2_req_t *-- xed_enc2_req_payload_t
```

The `xed_enc2_req_payload_t` structure contains:

- `itext`: Pointer to the output buffer where encoded bytes will be written
- `cursor`: Current position in the output buffer
- Various bit fields for instruction encoding components (REX prefixes, ModR/M byte components, etc.)

Sources: [include/public/xed/xed-encode-direct.h:32-76](), [include/public/xed/xed-encode-direct.h:81-83]()

## Using the Direct Encoding Interface

### Initialization and Basic Usage

To use the Direct Encoding Interface, follow these steps:

1. Allocate an output buffer to hold the encoded instruction bytes
2. Initialize a `xed_enc2_req_t` structure with the output buffer
3. Call the appropriate direct encoding function for the instruction you want to encode
4. Retrieve the length of the encoded instruction

Here's a basic usage pattern:

```
xed_uint8_t buffer[15]; // Maximum x86 instruction length is 15 bytes
xed_enc2_req_t request;

// Initialize the request with the output buffer
xed_enc2_req_t_init(&request, buffer);

// Call a direct encoding function (example)
xed_enc_mov_r64_imm32(&request, XED_REG_RAX, 0x12345678);

// Get the encoded length
xed_uint32_t length = xed_enc2_encoded_length(&request);
```

Sources: [include/public/xed/xed-encode-direct.h:88-97]()

### Helper Functions

The Direct Encoding Interface provides helper functions for common encoding tasks:

- `xed_emit_seg_prefix`: Emits a legacy segment prefix byte

These helper functions operate on the `xed_enc2_req_t` structure and update its state accordingly.

Sources: [include/public/xed/xed-encode-direct.h:102-103]()

## Error Handling

The Direct Encoding Interface includes a configurable error handling mechanism:

1. `xed_enc2_set_error_handler`: Sets a user-defined function to handle encoding errors
2. `xed_enc2_error`: Internal function called when an error occurs during encoding

If no custom error handler is set, the default behavior is to print an error message and call `abort()`.

Sources: [include/public/xed/xed-encode-direct.h:106-120]()

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ENC2 as "ENC2 Encoder"
    participant Handler as "Error Handler"
    
    App->>ENC2: xed_enc2_set_error_handler(custom_handler)
    Note over App,ENC2: Optional: Register custom error handler
    
    App->>ENC2: Call encoding function
    
    alt Encoding succeeds
        ENC2->>App: Return successfully
    else Encoding fails
        ENC2->>Handler: xed_enc2_error(error_message)
        alt Custom handler registered
            Handler->>App: Call custom handler
            App->>App: Handle error
            Note over App,Handler: If custom handler returns, abort() is still called
        else No custom handler
            Handler->>App: Print error and call abort()
        end
    end
```

Sources: [include/public/xed/xed-encode-direct.h:112-120]()

## Comparison with Standard Encoding API

The Direct Encoding Interface differs from the standard encoding API in several key ways:

| Feature | Direct Encoding Interface (ENC2) | Standard Encoding API |
|---------|----------------------------------|------------------------|
| Performance | Optimized for speed | More flexible but slower |
| Abstraction | Low-level, direct byte emission | Higher-level abstraction |
| Flexibility | Limited to predefined instruction forms | Supports all instruction forms |
| Memory Usage | Minimal state | More complex state management |
| Error Handling | Abort-based with optional custom handler | Return code based |
| Instruction Coverage | Common instruction forms | Complete instruction set |

Sources: [include/public/xed/xed-encode-direct.h:29-33]()

## Implementation Details

### Internal Structure Fields

The `xed_enc2_req_payload_t` structure contains numerous bit fields that represent different components of x86 instruction encoding:

- REX prefix fields (`rexw`, `rexr`, `rexx`, `rexb`)
- VEX/EVEX fields for vector instructions (`vexl`, `evexb`, `evexvv`, etc.)
- ModR/M byte components (`mod`, `reg`, `rm`)
- SIB byte components (`sibscale`, `sibindex`, `sibbase`)
- Displacement and immediate value flags

These fields are manipulated by the direct encoding functions to construct the appropriate instruction encoding.

Sources: [include/public/xed/xed-encode-direct.h:36-74]()

### Byte Emission Process

The encoding process involves:

1. Setting the appropriate fields in the `xed_enc2_req_payload_t` structure
2. Emitting instruction prefixes (REX, VEX, EVEX) as needed
3. Emitting the opcode byte(s)
4. Emitting the ModR/M and SIB bytes if required
5. Emitting displacement and immediate values
6. Updating the cursor to reflect the current position in the output buffer

The `cursor` field in the `xed_enc2_req_payload_t` structure tracks the current position in the output buffer and is used to determine the final encoded length.

Sources: [include/public/xed/xed-encode-direct.h:34-35](), [include/public/xed/xed-encode-direct.h:95-97]()

## Best Practices

When using the Direct Encoding Interface, consider the following best practices:

1. Always initialize the `xed_enc2_req_t` structure with `xed_enc2_req_t_init()` before use
2. Ensure the output buffer is large enough (15 bytes is the maximum x86 instruction length)
3. Use the appropriate direct encoding function for the specific instruction form
4. Check the encoded length to verify successful encoding
5. Consider implementing a custom error handler for better error reporting

Sources: [include/public/xed/xed-encode-direct.h:88-91](), [include/public/xed/xed-encode-direct.h:112-120]()

## Integration with Other XED Components

The Direct Encoding Interface is part of the broader XED library and can be used alongside other XED components:

```mermaid
graph TB
    subgraph "XED Library"
        DECODER["Instruction Decoder<br/>xed_decoded_inst_t"]
        STD_ENC["Standard Encoder<br/>xed_encoder_request_t"]
        ENC2["Direct Encoder (ENC2)<br/>xed_enc2_req_t"]
        DISASM["Disassembler<br/>Formatting functions"]
    end
    
    subgraph "Application"
        APP["Application Code"]
    end
    
    APP -- "Decode instructions" --> DECODER
    APP -- "Flexible encoding" --> STD_ENC
    APP -- "High-performance encoding" --> ENC2
    APP -- "Format for display" --> DISASM
    
    DECODER -- "Can convert to" --> STD_ENC
    STD_ENC -- "Can use" --> ENC2
```

Sources: [include/public/xed/xed-encode-direct.h:29-33]()

## Summary

The Direct Encoding Interface (ENC2) provides a high-performance, low-level API for encoding x86 instructions. It offers:

- A lightweight request structure for managing encoding state
- Direct encoding functions for specific instruction forms
- Helper functions for common encoding tasks
- Configurable error handling

This interface is ideal for applications that require maximum encoding speed with minimal overhead, such as just-in-time compilers, binary translators, and performance-critical instrumentation tools.

Sources: [include/public/xed/xed-encode-direct.h:29-33](), [include/public/xed/xed-encode-direct.h:78-84]()

---

# Page: Runtime APIs

# Runtime APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-fields.txt](datafiles/xed-fields.txt)
- [include/public/xed/xed-decoded-inst-api.h](include/public/xed/xed-decoded-inst-api.h)
- [include/public/xed/xed-encode.h](include/public/xed/xed-encode.h)
- [misc/API.NAMES.txt](misc/API.NAMES.txt)
- [src/common/xed-immdis.c](src/common/xed-immdis.c)
- [src/common/xed-operand-values-interface.c](src/common/xed-operand-values-interface.c)
- [src/dec/xed-decoded-inst.c](src/dec/xed-decoded-inst.c)
- [src/enc/xed-encode.c](src/enc/xed-encode.c)
- [src/enc/xed-encoder-hl.c](src/enc/xed-encoder-hl.c)

</details>



This document provides a comprehensive overview of the XED (X86 Encoder Decoder) library's runtime APIs, which allow applications to decode, analyze, and encode x86 instructions. These APIs form the primary interface for interacting with the XED library after it has been initialized.

For information about the build system and code generation, see [Build System](#2). For details on the instruction database that powers XED, see [Instruction Database](#3).

## Overview of XED Runtime API Architecture

XED's runtime APIs are organized around two primary data structures:
- `xed_decoded_inst_t` - For instruction decoding and analysis
- `xed_encoder_request_t` - For instruction encoding

These structures share underlying implementation but serve different purposes in the API.

```mermaid
graph TD
    subgraph "XED Runtime API Architecture"
        DECODED["xed_decoded_inst_t<br/>• Complete instruction representation<br/>• Operand values<br/>• Instruction properties"]
        ENCODER["xed_encoder_request_t<br/>(Same underlying type as xed_decoded_inst_t)<br/>• Encoding parameters<br/>• Operand specifications"]
        
        OPERAND_VALUES["xed_operand_values_t<br/>• Shared operand storage<br/>• Field values<br/>• Mode information"]
        
        INST["xed_inst_t<br/>• Static instruction information<br/>• Operand templates<br/>• Attributes"]
        
        DECODE_API["Decoding APIs<br/>• xed_decode()<br/>• xed_ild_decode()"]
        ENCODE_API["Encoding APIs<br/>• xed_encode()<br/>• xed_encode_nop()"]
        ANALYSIS_API["Analysis APIs<br/>• Operand access<br/>• Flag access<br/>• Instruction properties"]
        PRINT_API["Formatting APIs<br/>• xed_format_context()<br/>• xed_format_generic()"]
        
        DECODE_API --> DECODED
        DECODED --> ANALYSIS_API
        DECODED --> PRINT_API
        DECODED -.-> |"conversion"| ENCODER
        ENCODER --> ENCODE_API
        
        DECODED --> OPERAND_VALUES
        ENCODER --> OPERAND_VALUES
        DECODED --> INST
    end
```

Sources: [src/dec/xed-decoded-inst.c:1-100](). [src/enc/xed-encode.c:1-100](). [include/public/xed/xed-decoded-inst-api.h:1-100]().

## Decoding Instructions

The decoding process converts raw instruction bytes into a structured `xed_decoded_inst_t` representation that can be queried for various properties.

### Decoding Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XED as "XED Library"
    participant DI as "xed_decoded_inst_t"
    
    App->>DI: xed_decoded_inst_zero_set_mode(mode)
    App->>XED: xed_decode(decoded_inst, bytes, length)
    XED->>DI: Populate instruction data
    App->>DI: Query instruction properties
    App->>DI: Access operands
    App->>DI: Analyze flags
    App->>DI: Format for display
```

Sources: [include/public/xed/xed-decoded-inst-api.h:242-270](). [src/dec/xed-decoded-inst.c:30-100]().

### Basic Decoding Example

To decode an instruction:

1. Initialize a `xed_decoded_inst_t` structure with the appropriate machine mode
2. Call `xed_decode()` with the instruction bytes
3. Check for successful decoding
4. Query the decoded instruction for properties

Sources: [include/public/xed/xed-decoded-inst-api.h:242-270]().

### Key Decoding APIs

The primary decoding functions include:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_zero_set_mode()` | Initialize decoder with machine mode |
| `xed_decode()` | Main decoding function |
| `xed_ild_decode()` | Instruction length decoder (faster, less information) |
| `xed_decoded_inst_get_length()` | Get instruction length in bytes |
| `xed_decoded_inst_get_category()` | Get instruction category |
| `xed_decoded_inst_get_iclass()` | Get instruction class |
| `xed_decoded_inst_get_isa_set()` | Get ISA feature set |
| `xed_decoded_inst_get_attribute()` | Check for specific instruction attribute |

Sources: [include/public/xed/xed-decoded-inst-api.h:53-79](). [misc/API.NAMES.txt:48-70]().

## Instruction Analysis

After decoding, XED provides extensive APIs to analyze the instruction's properties, operands, and effects.

### Operand Access

XED provides detailed information about each operand in the instruction:

```mermaid
graph TD
    subgraph "Operand Analysis Flow"
        DECODED["xed_decoded_inst_t"]
        
        NOPERANDS["xed_decoded_inst_noperands()<br/>Get number of operands"]
        
        subgraph "Per-Operand Analysis"
            LENGTH["xed_decoded_inst_operand_length_bits()<br/>Get operand width"]
            ELEMENTS["xed_decoded_inst_operand_elements()<br/>Get vector elements"]
            ELEMENT_SIZE["xed_decoded_inst_operand_element_size_bits()<br/>Get element size"]
            ELEMENT_TYPE["xed_decoded_inst_operand_element_type()<br/>Get element data type"]
            ACTION["xed_decoded_inst_operand_action()<br/>Get read/write action"]
        end
        
        DECODED --> NOPERANDS
        NOPERANDS --> LENGTH
        NOPERANDS --> ELEMENTS
        NOPERANDS --> ELEMENT_SIZE
        NOPERANDS --> ELEMENT_TYPE
        NOPERANDS --> ACTION
    end
```

Sources: [src/dec/xed-decoded-inst.c:500-654](). [include/public/xed/xed-decoded-inst-api.h:158-210]().

### Memory Operand Analysis

For memory operands, XED provides detailed access to addressing components:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_number_of_memory_operands()` | Get count of memory operands |
| `xed_decoded_inst_get_memory_operand_length()` | Get memory access size |
| `xed_decoded_inst_get_base_reg()` | Get base register |
| `xed_decoded_inst_get_index_reg()` | Get index register |
| `xed_decoded_inst_get_scale()` | Get scale factor |
| `xed_decoded_inst_get_seg_reg()` | Get segment register |
| `xed_decoded_inst_get_memory_displacement()` | Get displacement value |
| `xed_decoded_inst_mem_read()` | Check if memory is read |
| `xed_decoded_inst_mem_written()` | Check if memory is written |

Sources: [src/dec/xed-decoded-inst.c:228-360](). [include/public/xed/xed-decoded-inst-api.h:460-493]().

### Immediate and Displacement Values

XED provides access to immediate values and displacements:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_get_unsigned_immediate()` | Get unsigned immediate |
| `xed_decoded_inst_get_signed_immediate()` | Get signed immediate |
| `xed_decoded_inst_get_immediate_width_bits()` | Get immediate width |
| `xed_decoded_inst_get_branch_displacement()` | Get branch displacement |
| `xed_decoded_inst_get_memory_displacement()` | Get memory displacement |

Sources: [src/dec/xed-decoded-inst.c:140-171](). [src/dec/xed-decoded-inst.c:180-227]().

### Flag Analysis

XED provides information about how instructions affect CPU flags:

```mermaid
graph TD
    subgraph "Flag Analysis"
        DECODED["xed_decoded_inst_t"]
        
        USES_FLAGS["xed_decoded_inst_uses_rflags()<br/>Check if instruction uses flags"]
        
        FLAG_INFO["xed_decoded_inst_get_rflags_info()<br/>Get detailed flag information"]
        
        subgraph "Flag Information"
            READ_FLAGS["Read flags"]
            WRITE_FLAGS["Written flags"]
            UNDEF_FLAGS["Undefined flags"]
            COND_WRITE["Conditionally written flags"]
        end
        
        DECODED --> USES_FLAGS
        DECODED --> FLAG_INFO
        FLAG_INFO --> READ_FLAGS
        FLAG_INFO --> WRITE_FLAGS
        FLAG_INFO --> UNDEF_FLAGS
        FLAG_INFO --> COND_WRITE
    end
```

Sources: [src/dec/xed-decoded-inst.c:655-756](). [include/public/xed/xed-decoded-inst-api.h:658-666]().

### Advanced Instruction Properties

XED provides APIs to analyze advanced instruction properties:

| Function | Description |
|----------|-------------|
| `xed_decoded_inst_get_attribute()` | Check specific attribute |
| `xed_decoded_inst_get_attributes()` | Get all attributes |
| `xed_decoded_inst_is_xacquire()` | Check for XACQUIRE prefix |
| `xed_decoded_inst_is_xrelease()` | Check for XRELEASE prefix |
| `xed_decoded_inst_has_mpx_prefix()` | Check for MPX prefix |
| `xed_decoded_inst_vector_length_bits()` | Get vector length (128/256/512) |
| `xed_decoded_inst_masking()` | Check for AVX-512 masking |
| `xed_decoded_inst_zeroing()` | Check for AVX-512 zeroing |
| `xed_decoded_inst_is_broadcast()` | Check for broadcast operation |

Sources: [src/dec/xed-decoded-inst.c:83-131](). [src/dec/xed-decoded-inst.c:845-1050]().

## Instruction Encoding

XED provides APIs to encode x86 instructions from a structured representation.

### Encoding Workflow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant ER as "xed_encoder_request_t"
    participant XED as "XED Library"
    
    App->>ER: xed_encoder_request_zero_set_mode(mode)
    App->>ER: xed_encoder_request_set_iclass(iclass)
    App->>ER: Set effective widths
    App->>ER: Set operands
    App->>ER: Set operand order
    App->>XED: xed_encode(request, bytes, max_len, &encoded_len)
    XED->>ER: Process encoding request
    XED-->>App: Return encoded bytes
```

Sources: [src/enc/xed-encode.c:199-237](). [include/public/xed/xed-encode.h:45-68]().

### Basic Encoding Example

To encode an instruction:

1. Initialize a `xed_encoder_request_t` structure with the appropriate machine mode
2. Set the instruction class
3. Set operand widths
4. Set operands and their order
5. Call `xed_encode()` to generate instruction bytes

Sources: [src/enc/xed-encode.c:582-617](). [include/public/xed/xed-encode.h:248-268]().

### Key Encoding APIs

The primary encoding functions include:

| Function | Description |
|----------|-------------|
| `xed_encoder_request_zero_set_mode()` | Initialize encoder with machine mode |
| `xed_encoder_request_set_iclass()` | Set instruction class |
| `xed_encoder_request_set_effective_operand_width()` | Set operand width |
| `xed_encoder_request_set_effective_address_size()` | Set address size |
| `xed_encoder_request_set_reg()` | Set register operand |
| `xed_encoder_request_set_mem0()` | Set first memory operand |
| `xed_encoder_request_set_uimm0()` | Set unsigned immediate |
| `xed_encoder_request_set_simm()` | Set signed immediate |
| `xed_encoder_request_set_branch_displacement()` | Set branch displacement |
| `xed_encoder_request_set_operand_order()` | Set operand order |
| `xed_encode()` | Main encoding function |

Sources: [src/enc/xed-encode.c:199-237](). [src/enc/xed-encode.c:260-338](). [include/public/xed/xed-encode.h:45-68]().

### High-Level Encoding Interface

XED also provides a higher-level encoding interface through the `xed_encoder_instruction_t` structure and `xed_convert_to_encoder_request()` function:

```mermaid
graph TD
    subgraph "High-Level Encoding"
        INST["xed_encoder_instruction_t<br/>• High-level instruction representation<br/>• Simplified operand specification"]
        
        CONVERT["xed_convert_to_encoder_request()<br/>Convert to low-level encoder request"]
        
        REQUEST["xed_encoder_request_t<br/>Low-level encoder request"]
        
        ENCODE["xed_encode()<br/>Encode instruction bytes"]
        
        BYTES["Encoded instruction bytes"]
        
        INST --> CONVERT
        CONVERT --> REQUEST
        REQUEST --> ENCODE
        ENCODE --> BYTES
    end
```

Sources: [src/enc/xed-encoder-hl.c:26-173](). [include/public/xed/xed-encode.h:232-236]().

## Instruction Formatting and Display

XED provides APIs to format decoded instructions for display in various assembly syntaxes.

### Formatting APIs

The primary formatting functions include:

| Function | Description |
|----------|-------------|
| `xed_format_context()` | Format instruction with specified syntax |
| `xed_format_generic()` | Format using a print info structure |
| `xed_decoded_inst_dump()` | Dump all instruction information |
| `xed_decoded_inst_dump_xed_format()` | Dump in XED's internal format |

Sources: [include/public/xed/xed-decoded-inst-api.h:405-458]().

### Syntax Options

XED supports multiple assembly syntax formats:

- Intel syntax
- AT&T syntax
- XED's internal format

Sources: [include/public/xed/xed-decoded-inst-api.h:428-447]().

## Operand Value Representation

The `xed_operand_values_t` structure is central to both decoding and encoding, storing the values of all operands and instruction fields.

```mermaid
graph TD
    subgraph "Operand Value System"
        OV["xed_operand_values_t<br/>• Field storage<br/>• Mode information<br/>• Operand values"]
        
        subgraph "Field Categories"
            MODE["Machine Mode Fields<br/>• mode (16/32/64)<br/>• smode (stack addr width)<br/>• eosz/easz (effective sizes)"]
            
            REG["Register Fields<br/>• reg0-reg9<br/>• base0/base1<br/>• index<br/>• seg0/seg1"]
            
            MEM["Memory Fields<br/>• mem0/mem1<br/>• disp/disp_width<br/>• scale"]
            
            IMM["Immediate Fields<br/>• uimm0/uimm1<br/>• imm_width<br/>• imm0signed"]
            
            PREFIX["Prefix Fields<br/>• rep<br/>• lock<br/>• seg_ovd"]
        end
        
        OV --> MODE
        OV --> REG
        OV --> MEM
        OV --> IMM
        OV --> PREFIX
    end
```

Sources: [src/common/xed-operand-values-interface.c:32-103](). [datafiles/xed-fields.txt:40-246]().

### Operand Value Access

XED provides numerous functions to access operand values:

| Function | Description |
|----------|-------------|
| `xed_operand_values_get_effective_operand_width()` | Get operand width |
| `xed_operand_values_get_effective_address_width()` | Get address width |
| `xed_operand_values_get_memory_operand_length()` | Get memory access size |
| `xed_operand_values_get_branch_displacement_int64()` | Get branch displacement |
| `xed_operand_values_get_immediate_int64()` | Get immediate value |
| `xed_operand_values_has_memory_displacement()` | Check for memory displacement |
| `xed_operand_values_has_branch_displacement()` | Check for branch displacement |
| `xed_operand_values_has_immediate()` | Check for immediate |

Sources: [src/common/xed-operand-values-interface.c:133-303](). [src/common/xed-operand-values-interface.c:537-574]().

### Operand Value Modification

For encoding or modifying decoded instructions, XED provides functions to set operand values:

| Function | Description |
|----------|-------------|
| `xed_operand_values_set_effective_operand_width()` | Set operand width |
| `xed_operand_values_set_effective_address_width()` | Set address width |
| `xed_operand_values_set_memory_operand_length()` | Set memory access size |
| `xed_operand_values_set_branch_displacement()` | Set branch displacement |
| `xed_operand_values_set_memory_displacement()` | Set memory displacement |
| `xed_operand_values_set_immediate_signed()` | Set signed immediate |
| `xed_operand_values_set_immediate_unsigned()` | Set unsigned immediate |

Sources: [src/common/xed-operand-values-interface.c:665-792](). [src/dec/xed-decoded-inst.c:777-824]().

## Integration with Instruction Database

The runtime APIs interact with XED's instruction database through the `xed_inst_t` structure, which provides static information about each instruction class.

```mermaid
graph TD
    subgraph "Runtime and Database Integration"
        DECODED["xed_decoded_inst_t"]
        
        INST["xed_inst_t<br/>• Static instruction information<br/>• Operand templates<br/>• Attributes"]
        
        ICLASS["xed_iclass_enum_t<br/>Instruction class enumeration"]
        
        CATEGORY["xed_category_enum_t<br/>Instruction category"]
        
        EXTENSION["xed_extension_enum_t<br/>ISA extension"]
        
        ISA_SET["xed_isa_set_enum_t<br/>ISA feature set"]
        
        DECODED --> INST
        INST --> ICLASS
        INST --> CATEGORY
        INST --> EXTENSION
        INST --> ISA_SET
    end
```

Sources: [include/public/xed/xed-decoded-inst-api.h:46-72](). [src/dec/xed-decoded-inst.c:55-69]().

## Conclusion

XED's runtime APIs provide a comprehensive set of functions for decoding, analyzing, and encoding x86 instructions. The APIs are designed around two primary data structures: `xed_decoded_inst_t` for decoding and analysis, and `xed_encoder_request_t` for encoding. These structures share an underlying implementation through the `xed_operand_values_t` structure, which stores all operand and field values.

The decoding APIs allow applications to convert raw instruction bytes into a structured representation that can be queried for various properties, including operands, flags, and instruction attributes. The encoding APIs allow applications to generate instruction bytes from a structured representation, either through a low-level interface or a higher-level interface.

XED also provides formatting APIs to display decoded instructions in various assembly syntaxes, making it useful for disassemblers and debuggers.

---

# Page: Instruction Decoding APIs

# Instruction Decoding APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-fields.txt](datafiles/xed-fields.txt)
- [include/private/xed-decoded-inst-private.h](include/private/xed-decoded-inst-private.h)
- [include/private/xed-ild-extension.h](include/private/xed-ild-extension.h)
- [include/private/xed-ild-private.h](include/private/xed-ild-private.h)
- [include/public/xed/xed-chip-features.h](include/public/xed/xed-chip-features.h)
- [include/public/xed/xed-decoded-inst-api.h](include/public/xed/xed-decoded-inst-api.h)
- [include/public/xed/xed-decoded-inst.h](include/public/xed/xed-decoded-inst.h)
- [include/public/xed/xed-operand-values-interface.h](include/public/xed/xed-operand-values-interface.h)
- [misc/API.NAMES.txt](misc/API.NAMES.txt)
- [src/common/xed-immdis.c](src/common/xed-immdis.c)
- [src/common/xed-operand-values-interface.c](src/common/xed-operand-values-interface.c)
- [src/dec/xed-chip-features.c](src/dec/xed-chip-features.c)
- [src/dec/xed-decoded-inst.c](src/dec/xed-decoded-inst.c)
- [tests/run-cmd.py](tests/run-cmd.py)

</details>



This page documents the core APIs for decoding x86 instructions using the XED library. These APIs allow you to extract detailed information from decoded instructions, including operands, registers, memory references, immediates, and other instruction attributes.

For information about instruction encoding, see [Instruction Encoding APIs](#5.2). For fast encoding using the ENC2 system, see [Fast Encoding APIs (ENC2)](#5.3).

## Overview of Instruction Decoding

The XED instruction decoder converts raw instruction bytes into a structured representation that provides access to all aspects of an x86 instruction. The decoding process involves:

1. Instruction length determination
2. Opcode identification
3. Operand extraction
4. Attribute identification

```mermaid
flowchart TD
    subgraph "Instruction Decoding Process"
        A["Raw Instruction Bytes"] --> B["Length Decoder<br/>(ILD)"]
        B --> C["Full Decoder"]
        C --> D["xed_decoded_inst_t"]
        D --> E["Operand Access APIs"]
        D --> F["Attribute Access APIs"]
        D --> G["Flag Access APIs"]
    end
```

Sources: [src/dec/xed-decoded-inst.c:30-53](), [include/public/xed/xed-decoded-inst-api.h:35-79]()

## Core Data Structures

### xed_decoded_inst_t

The primary data structure for representing a decoded instruction is `xed_decoded_inst_t`. This structure contains all the information about a decoded instruction, including its operands, attributes, and other properties.

```mermaid
classDiagram
    class xed_decoded_inst_t {
        xed_operand_storage_t _operands
        xed_uint8_t _decoded_length
        const xed_inst_t* _inst
        union _byte_array
        union u
    }
    
    class xed_operand_values_t {
        <<typedef of xed_decoded_inst_t>>
    }
    
    xed_decoded_inst_t <|-- xed_operand_values_t : "typedef alias"
```

Sources: [include/public/xed/xed-decoded-inst.h:53-93]()

The `xed_decoded_inst_t` structure serves as the container for all decoded instruction information. It is also aliased as `xed_operand_values_t` for historical reasons, and many operand-related functions accept this type.

## Initialization and Decoding

Before decoding an instruction, you must initialize a `xed_decoded_inst_t` structure with the appropriate machine mode (16/32/64-bit) and addressing mode.

### Initialization Functions

```
xed_decoded_inst_zero(xed_decoded_inst_t* p)
xed_decoded_inst_zero_set_mode(xed_decoded_inst_t* p, const xed_state_t* dstate)
xed_decoded_inst_zero_keep_mode(xed_decoded_inst_t* p)
```

Sources: [include/public/xed/xed-decoded-inst-api.h:238-256]()

### Setting Machine Mode

```
xed_decoded_inst_set_mode(xed_decoded_inst_t* p, xed_machine_mode_enum_t mmode, xed_address_width_enum_t stack_addr_width)
```

Sources: [include/public/xed/xed-decoded-inst-api.h:261-270]()

## Basic Instruction Information

After decoding, you can access basic information about the instruction:

```
xed_iclass_enum_t xed_decoded_inst_get_iclass(const xed_decoded_inst_t* p)
xed_category_enum_t xed_decoded_inst_get_category(const xed_decoded_inst_t* p)
xed_extension_enum_t xed_decoded_inst_get_extension(const xed_decoded_inst_t* p)
xed_isa_set_enum_t xed_decoded_inst_get_isa_set(const xed_decoded_inst_t* p)
```

Sources: [include/public/xed/xed-decoded-inst-api.h:53-79]()

## Operand Access

XED provides a comprehensive set of functions to access instruction operands. The operands are accessed through the `xed_decoded_inst_t` structure.

### Operand Count and Properties

```
unsigned int xed_decoded_inst_noperands(const xed_decoded_inst_t* p)
unsigned int xed_decoded_inst_operand_length_bits(const xed_decoded_inst_t* p, unsigned int operand_index)
unsigned int xed_decoded_inst_operand_elements(const xed_decoded_inst_t* p, unsigned int operand_index)
unsigned int xed_decoded_inst_operand_element_size_bits(const xed_decoded_inst_t* p, unsigned int operand_index)
xed_operand_element_type_enum_t xed_decoded_inst_operand_element_type(const xed_decoded_inst_t* p, unsigned int operand_index)
```

Sources: [src/dec/xed-decoded-inst.c:452-654](), [include/public/xed/xed-decoded-inst-api.h:143-209]()

### Register Operands

```mermaid
flowchart LR
    subgraph "Register Operand Access"
        A["xed_decoded_inst_t"] --> B["xed_decoded_inst_get_reg()"]
        B --> C["REG0, REG1, REG2, etc."]
        A --> D["xed_decoded_inst_get_base_reg()"]
        A --> E["xed_decoded_inst_get_index_reg()"]
        A --> F["xed_decoded_inst_get_seg_reg()"]
    end
```

Sources: [src/dec/xed-decoded-inst.c:30-53](), [include/public/xed/xed-decoded-inst-api.h:465-478]()

The primary function for accessing register operands is:

```
xed_reg_enum_t xed_decoded_inst_get_reg(const xed_decoded_inst_t* p, xed_operand_enum_t reg_operand)
```

This function returns the register specified by `reg_operand`, which can be one of:
- `XED_OPERAND_REG0` through `XED_OPERAND_REG9` for explicit register operands
- `XED_OPERAND_BASE0`, `XED_OPERAND_BASE1` for memory base registers
- `XED_OPERAND_INDEX` for memory index register
- `XED_OPERAND_SEG0`, `XED_OPERAND_SEG1` for segment registers

Sources: [src/dec/xed-decoded-inst.c:30-53]()

### Memory Operands

XED provides functions to access memory operand details:

```
unsigned int xed_decoded_inst_number_of_memory_operands(const xed_decoded_inst_t* p)
unsigned int xed_decoded_inst_get_memory_operand_length(const xed_decoded_inst_t* p, unsigned int memop_idx)
xed_bool_t xed_decoded_inst_mem_read(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_bool_t xed_decoded_inst_mem_written(const xed_decoded_inst_t* p, unsigned int mem_idx)
```

For memory addressing components:

```
xed_reg_enum_t xed_decoded_inst_get_base_reg(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_reg_enum_t xed_decoded_inst_get_index_reg(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_reg_enum_t xed_decoded_inst_get_seg_reg(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_uint_t xed_decoded_inst_get_scale(const xed_decoded_inst_t* p, unsigned int mem_idx)
```

Sources: [src/dec/xed-decoded-inst.c:228-264](), [include/public/xed/xed-decoded-inst-api.h:465-478]()

### Memory Displacement

```
xed_int64_t xed_decoded_inst_get_memory_displacement(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_uint_t xed_decoded_inst_get_memory_displacement_width(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_uint_t xed_decoded_inst_get_memory_displacement_width_bits(const xed_decoded_inst_t* p, unsigned int mem_idx)
```

Sources: [src/dec/xed-decoded-inst.c:182-227](), [include/public/xed/xed-decoded-inst-api.h:480-492]()

### Immediate Values

```
xed_uint64_t xed_decoded_inst_get_unsigned_immediate(const xed_decoded_inst_t* p)
xed_int32_t xed_decoded_inst_get_signed_immediate(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_get_immediate_width(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_get_immediate_width_bits(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_get_immediate_is_signed(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:155-177](), [include/public/xed/xed-decoded-inst-api.h:506-522]()

### Branch Displacement

```
xed_int64_t xed_decoded_inst_get_branch_displacement(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_get_branch_displacement_width(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_get_branch_displacement_width_bits(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:140-151](), [include/public/xed/xed-decoded-inst-api.h:494-504]()

## Instruction Attributes

XED provides functions to query various instruction attributes:

```
xed_uint32_t xed_decoded_inst_get_attribute(const xed_decoded_inst_t* p, xed_attribute_enum_t attr)
xed_attributes_t xed_decoded_inst_get_attributes(const xed_decoded_inst_t* p)
```

Common attribute queries include:

```
xed_uint32_t xed_decoded_inst_is_xacquire(const xed_decoded_inst_t* p)
xed_uint32_t xed_decoded_inst_is_xrelease(const xed_decoded_inst_t* p)
xed_uint32_t xed_decoded_inst_has_mpx_prefix(const xed_decoded_inst_t* p)
xed_bool_t xed_decoded_inst_is_prefetch(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:56-131](), [include/public/xed/xed-decoded-inst-api.h:83-117]()

## RFLAGS Access

XED provides functions to determine how an instruction affects the RFLAGS register:

```
const xed_simple_flag_t* xed_decoded_inst_get_rflags_info(const xed_decoded_inst_t* p)
xed_bool_t xed_decoded_inst_uses_rflags(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:659-756](), [include/public/xed/xed-decoded-inst-api.h:552-562]()

## Vector and AVX512 Support

XED provides functions to query vector instruction properties:

```
xed_uint_t xed_decoded_inst_vector_length_bits(const xed_decoded_inst_t* p)
xed_bool_t xed_decoded_inst_masking(const xed_decoded_inst_t* p)
xed_bool_t xed_decoded_inst_merging(const xed_decoded_inst_t* p)
xed_bool_t xed_decoded_inst_zeroing(const xed_decoded_inst_t* p)
xed_uint_t xed_decoded_inst_avx512_dest_elements(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:854-973](), [include/public/xed/xed-decoded-inst-api.h:213-235]()

## Operand Action Analysis

XED provides functions to determine how operands are used (read, written, or both):

```
xed_operand_action_enum_t xed_decoded_inst_operand_action(const xed_decoded_inst_t* p, unsigned int operand_index)
xed_bool_t xed_decoded_inst_mem_read(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_bool_t xed_decoded_inst_mem_written(const xed_decoded_inst_t* p, unsigned int mem_idx)
xed_bool_t xed_decoded_inst_conditionally_writes_registers(const xed_decoded_inst_t* p)
```

Sources: [src/dec/xed-decoded-inst.c:266-335](), [include/public/xed/xed-decoded-inst-api.h:206-209]()

## Chip Feature Validation

XED provides functions to check if an instruction is valid for a specific processor:

```
xed_bool_t xed_decoded_inst_valid_for_chip(const xed_decoded_inst_t* p, xed_chip_enum_t chip)
xed_bool_t xed_decoded_inst_valid_for_features(const xed_decoded_inst_t* p, const xed_chip_features_t* chip_features)
```

Sources: [src/dec/xed-decoded-inst.c:838-852](), [include/public/xed/xed-decoded-inst-api.h:363-372](), [src/dec/xed-chip-features.c:23-90]()

## Complete Decoding Workflow

The following diagram illustrates the complete workflow for decoding an instruction:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant XDI as "xed_decoded_inst_t"
    participant Decoder as "XED Decoder"
    participant Operands as "Operand Access APIs"
    participant Attributes as "Attribute APIs"
    
    App->>XDI: xed_decoded_inst_zero_set_mode()
    App->>Decoder: xed_decode()
    Decoder->>XDI: Populate instruction data
    App->>XDI: xed_decoded_inst_get_iclass()
    App->>XDI: xed_decoded_inst_get_category()
    App->>Operands: xed_decoded_inst_noperands()
    loop For each operand
        App->>Operands: xed_decoded_inst_get_reg()
        App->>Operands: xed_decoded_inst_get_memory_operand_length()
        App->>Operands: xed_decoded_inst_get_unsigned_immediate()
    end
    App->>Attributes: xed_decoded_inst_get_attribute()
```

Sources: [include/public/xed/xed-decoded-inst-api.h:238-270](), [src/dec/xed-decoded-inst.c:30-177]()

## Operand Field Structure

The following diagram shows the relationship between the operand fields in a decoded instruction:

```mermaid
graph TD
    subgraph "xed_decoded_inst_t Operand Fields"
        A["Instruction Fields"] --> B["Register Operands<br/>REG0-REG9"]
        A --> C["Memory Operands<br/>MEM0, MEM1"]
        A --> D["Immediates<br/>IMM0, IMM1"]
        A --> E["Displacements<br/>DISP, BRDISP"]
        
        C --> F["Base Registers<br/>BASE0, BASE1"]
        C --> G["Index Register<br/>INDEX"]
        C --> H["Segment Registers<br/>SEG0, SEG1"]
        C --> I["Scale<br/>SCALE"]
        C --> J["Memory Displacement<br/>DISP"]
    end
```

Sources: [datafiles/xed-fields.txt:40-210](), [src/common/xed-operand-values-interface.c:227-264]()

## Example Usage Pattern

Here's a typical pattern for using the XED decoding APIs:

1. Initialize a `xed_decoded_inst_t` structure with the appropriate mode
2. Decode the instruction bytes
3. Check if the decode was successful
4. Access instruction properties, operands, and attributes

```
xed_decoded_inst_t xedd;
xed_state_t dstate;
unsigned char itext[15];
unsigned int ilen = 15;

// Set up the machine mode (16/32/64-bit)
dstate.mmode = XED_MACHINE_MODE_LONG_64;
dstate.stack_addr_width = XED_ADDRESS_WIDTH_64b;

// Initialize the decoder structure
xed_decoded_inst_zero_set_mode(&xedd, &dstate);

// Decode the instruction
xed_error_enum_t xed_error = xed_decode(&xedd, itext, ilen);
if (xed_error != XED_ERROR_NONE) {
    // Handle error
}

// Access instruction information
xed_iclass_enum_t iclass = xed_decoded_inst_get_iclass(&xedd);
unsigned int operand_count = xed_decoded_inst_noperands(&xedd);

// Access operands
for (unsigned int i = 0; i < operand_count; i++) {
    // Process each operand
}

// Check for specific attributes
if (xed_decoded_inst_get_attribute(&xedd, XED_ATTRIBUTE_LOCKED)) {
    // Handle locked instruction
}
```

Sources: [include/public/xed/xed-decoded-inst-api.h:238-270](), [src/dec/xed-decoded-inst.c:30-177]()

## Relationship to Other XED Components

The instruction decoding APIs are part of a larger system within XED:

```mermaid
graph TD
    subgraph "XED Architecture"
        A["Instruction Length Decoder<br/>(ILD)"] --> B["Full Decoder"]
        B --> C["xed_decoded_inst_t"]
        C --> D["Decoding APIs"]
        C --> E["Encoding APIs"]
        C --> F["Disassembly APIs"]
        
        G["ISA Definitions"] --> B
        H["Chip Features"] --> B
    end
```

Sources: [include/private/xed-ild-private.h:25-188](), [include/public/xed/xed-chip-features.h:19-48]()

---

# Page: Instruction Encoding APIs

# Instruction Encoding APIs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/public/xed/xed-encode.h](include/public/xed/xed-encode.h)
- [src/enc/xed-encode.c](src/enc/xed-encode.c)
- [src/enc/xed-encoder-hl.c](src/enc/xed-encoder-hl.c)

</details>



## Purpose and Scope

This page covers XED's standard instruction encoding APIs, which allow users to construct x86 instructions programmatically using the `xed_encode` function and `xed_encoder_request_t` structures. These APIs provide a flexible, pattern-based approach to instruction encoding.

For high-performance encoding using instruction-specific functions, see [Fast Encoding APIs (ENC2)](#5.3). For information about parsing assembly text into encoding requests, see [Assembly Parsing](#5.5).

## Core Data Structure

The foundation of XED's standard encoding system is the `xed_encoder_request_t` structure, which is actually a typedef alias for `xed_decoded_inst_t`. This design allows the same data structure to be used for both encoding and decoding operations.

```mermaid
graph TD
    A["xed_encoder_request_t"] --> B["(typedef alias)"]
    B --> C["xed_decoded_inst_t"]
    
    C --> D["Instruction Class"]
    C --> E["Operand Storage"]
    C --> F["Operand Order Array"]
    C --> G["Machine State"]
    C --> H["Encoding Context"]
    
    D --> D1["iclass field"]
    E --> E1["Register operands (REG0-REG9)"]
    E --> E2["Memory operands (MEM0, MEM1)"]
    E --> E3["Immediate values"]
    F --> F1["_operand_order[]"]
    F --> F2["_n_operand_order"]
    G --> G1["Machine mode"]
    G --> G2["Address size"]
    G --> G3["Operand size"]
```

**Core Structure Relationship**

Sources: [include/public/xed/xed-encode.h:39-41](), [src/enc/xed-encode.c:194-207]()

## Encoding Workflow

The standard encoding process follows a systematic workflow where users build up an instruction specification and then invoke the encoder.

```mermaid
flowchart TD
    A["Start Encoding"] --> B["xed_encoder_request_zero_set_mode()"]
    B --> C["xed_encoder_request_set_iclass()"]
    C --> D["Configure Operands"]
    
    D --> E["Set Register Operands"]
    D --> F["Set Memory Operands"] 
    D --> G["Set Immediate Operands"]
    D --> H["Set Branch Operands"]
    
    E --> E1["xed_encoder_request_set_reg()"]
    F --> F1["xed_encoder_request_set_mem0()"]
    F --> F2["xed_encoder_request_set_base0()"]
    F --> F3["xed_encoder_request_set_index()"]
    G --> G1["xed_encoder_request_set_uimm0()"]
    G --> G2["xed_encoder_request_set_simm()"]
    H --> H1["xed_encoder_request_set_branch_displacement()"]
    
    E1 --> I["Set Operand Order"]
    F1 --> I
    G1 --> I
    H1 --> I
    
    I --> I1["xed_encoder_request_set_operand_order()"]
    I1 --> J["xed_encode()"]
    J --> K["Encoded Bytes"]
```

**Standard Encoding Workflow**

Sources: [src/enc/xed-encode.c:582-617](), [examples/xed-enc-lang.c:380-402](), [include/public/xed/xed-encode.h:263-267]()

## Initialization and Setup

Before encoding any instruction, the encoder request must be properly initialized with the target machine state and instruction class.

| Function | Purpose | Parameters |
|----------|---------|------------|
| `xed_encoder_request_zero_set_mode` | Initialize request with machine state | `request`, `dstate` |
| `xed_encoder_request_set_iclass` | Set instruction class | `request`, `iclass` |
| `xed_encoder_request_set_effective_operand_width` | Set operand size | `request`, `width_bits` |
| `xed_encoder_request_set_effective_address_size` | Set address size | `request`, `width_bits` |

The machine state (`xed_state_t`) specifies the processor mode, addressing mode, and other architectural context needed for correct encoding.

Sources: [src/enc/xed-encode.c:199-203](), [src/enc/xed-encode.c:214-217](), [include/public/xed/xed-encode.h:61-67]()

## Operand Configuration

### Register Operands

Register operands are configured using a two-step process: setting the register value and specifying its position in the operand order.

```mermaid
graph LR
    A["Register Operand"] --> B["xed_encoder_request_set_reg()"]
    B --> C["Storage: REG0, REG1, etc."]
    
    A --> D["xed_encoder_request_set_operand_order()"]
    D --> E["Position: 0, 1, 2, etc."]
    
    C --> F["Final Encoding"]
    E --> F
```

**Register Operand Configuration**

The `xed_encoder_request_set_reg` function stores a register in a specific operand storage field (REG0, REG1, etc.), while `xed_encoder_request_set_operand_order` specifies which storage field appears at which position in the instruction.

Sources: [include/public/xed/xed-encode.h:77-79](), [src/enc/xed-encode.c:365-370](), [examples/xed-enc-lang.c:675-679]()

### Memory Operands

Memory operands require configuration of multiple components: base register, index register, scale factor, segment override, displacement, and memory operand size.

| Component | Function | Description |
|-----------|----------|-------------|
| Memory Indicator | `xed_encoder_request_set_mem0` | Mark that MEM0 operand is present |
| Base Register | `xed_encoder_request_set_base0` | Set base register (EAX, RBX, etc.) |
| Index Register | `xed_encoder_request_set_index` | Set index register for scaled addressing |
| Scale Factor | `xed_encoder_request_set_scale` | Set scale (1, 2, 4, or 8) |
| Segment Override | `xed_encoder_request_set_seg0` | Set segment register (ES, DS, etc.) |
| Displacement | `xed_encoder_request_set_memory_displacement` | Set displacement value and width |
| Memory Size | `xed_encoder_request_set_memory_operand_length` | Set operand size in bytes |

Sources: [include/public/xed/xed-encode.h:172-200](), [src/enc/xed-encode.c:305-337](), [examples/xed-enc-lang.c:525-540]()

## Immediates and Branch Displacements

### Immediate Values

XED supports multiple types of immediate operands with different encoding characteristics:

```mermaid
graph TD
    A["Immediate Types"] --> B["Unsigned IMM0"]
    A --> C["Signed IMM0"] 
    A --> D["Second Immediate (IMM1)"]
    
    B --> B1["xed_encoder_request_set_uimm0()"]
    B --> B2["xed_encoder_request_set_uimm0_bits()"]
    C --> C1["xed_encoder_request_set_simm()"]
    D --> D1["xed_encoder_request_set_uimm1()"]
    
    B1 --> E["Byte-width specification"]
    B2 --> F["Bit-width specification"]
    C1 --> G["Signed 32-bit maximum"]
    D1 --> H["Single byte only"]
```

**Immediate Value Types and Functions**

Sources: [include/public/xed/xed-encode.h:144-161](), [src/enc/xed-encode.c:275-300](), [examples/xed-enc-lang.c:567-604]()

### Branch Displacements

Branch instructions require special handling for their displacement values, with different types for relative and absolute branches:

| Branch Type | Function | Operand Type |
|-------------|----------|--------------|
| Relative Branch | `xed_encoder_request_set_relbr` + displacement | `XED_OPERAND_RELBR` |
| Absolute Branch | `xed_encoder_request_set_absbr` + displacement | `XED_OPERAND_ABSBR` |
| Far Pointer | `xed_encoder_request_set_ptr` + displacement | `XED_OPERAND_PTR` |

The displacement value and width are set using `xed_encoder_request_set_branch_displacement`.

Sources: [include/public/xed/xed-encode.h:128-138](), [src/enc/xed-encode.c:253-267](), [examples/xed-enc-lang.c:608-655]()

## Main Encoding Function

The `xed_encode` function performs the actual instruction encoding, taking a configured encoder request and producing encoded bytes.

```mermaid
graph TD
    A["xed_encode()"] --> B["Input Validation"]
    B --> C["xed_encoder_request_set_encoder_vars()"]
    C --> D["xed_encoder_request_set_ilen()"]
    D --> E["xed_encode_precondition()"]
    E --> F["xed_encode_nonterminal_ISA_ENCODE()"]
    F --> G["Success?"]
    
    G -->|Yes| H["xed_encoder_request_bit_offset()"]
    G -->|No| I["Check xed3_operand_get_error()"]
    
    H --> J["Calculate *olen"]
    I --> K["Return specific error"]
    I --> L["XED_ERROR_GENERAL_ERROR"]
    
    J --> M["XED_ERROR_NONE"]
    K --> N["XED_ERROR_BUFFER_TOO_SHORT"]
    
    E --> E1["RIP displacement adjustment"]
    E --> E2["xed_encode_precondition_vl()"]
    E --> E3["xed_encode_precondition_egpr()"]
```

**Main Encoding Function Flow**

The encoding process includes several preprocessing steps that automatically adjust the request based on the operands provided. The `xed_encode_precondition` function handles RIP-relative addressing adjustments, AVX vector length inference from register types, and APX EGPR detection.

### NOP Encoding

XED provides a specialized function for encoding multi-byte NOP instructions using a pre-computed lookup table:

```mermaid
graph TD
    A["xed_encode_nop()"] --> B["Validate ilen (1-9 bytes)"]
    B --> C["xed_nop_array lookup"]
    C --> D["memcpy to output buffer"]
    D --> E["XED_ERROR_NONE"]
    
    B --> F["Invalid length"]
    F --> G["XED_ERROR_GENERAL_ERROR"]
    
    C --> C1["Fixed NOP patterns"]
    C1 --> C2["1B: 0x90"]
    C1 --> C3["2B: 0x66, 0x90"]
    C1 --> C4["9B: 0x66, 0x0F, 0x1F, 0x84, 0x00..."]
```

**NOP Encoding System**

The NOP encoder uses the `xed_nop_array` fixed table containing optimal NOP sequences from 1 to 9 bytes, avoiding the overhead of the general encoding system for this common use case.

### Internal Byte Emission

During encoding, XED uses internal functions to emit instruction bytes with proper bit-level alignment:

| Function | Purpose | Alignment Requirements |
|----------|---------|----------------------|
| `xed_encoder_request_emit_bytes` | Emit aligned bytes (8/16/32/64-bit) | Byte-aligned output only |
| `xed_encoder_request_encode_emit` | Emit arbitrary bit sequences | Handles bit-level positioning |

These functions manage the `_byte_array._enc` buffer and track the current bit offset for precise instruction construction.

Sources: [src/enc/xed-encode.c:582-617](), [src/enc/xed-encode.c:552-580](), [src/enc/xed-encode.c:423-433](), [src/enc/xed-encode.c:411-421](), [src/enc/xed-encode.c:36-75](), [src/enc/xed-encode.c:78-171](), [include/public/xed/xed-encode.h:263-267](), [include/public/xed/xed-encode.h:276-278]()

## Operand Order Management

The operand order array specifies the sequence in which operands appear in the assembly syntax, which is crucial for correct instruction encoding.

```mermaid
graph LR
    A["Operand Order Array"] --> B["_operand_order[0]"]
    A --> C["_operand_order[1]"] 
    A --> D["_operand_order[2]"]
    A --> E["_n_operand_order"]
    
    B --> F["First operand type"]
    C --> G["Second operand type"] 
    D --> H["Third operand type"]
    E --> I["Total operand count"]
    
    F --> J["REG0, MEM0, IMM0, etc."]
    G --> J
    H --> J
```

**Operand Order Array Structure**

The `xed_encoder_request_set_operand_order` function maps operand positions to storage fields, while `xed_encoder_request_operand_order_entries` returns the current count of operands.

Sources: [src/enc/xed-encode.c:340-363](), [include/public/xed/xed-encode.h:97-121]()

## Example Usage Pattern

A typical encoding sequence follows this pattern, as demonstrated in the command-line encoder example:

```mermaid
sequenceDiagram
    participant User
    participant Request as "xed_encoder_request_t"
    participant Encoder as "xed_encode()"
    
    User->>Request: xed_encoder_request_zero_set_mode()
    User->>Request: xed_encoder_request_set_iclass(ADD)
    User->>Request: xed_encoder_request_set_reg(REG0, EAX)
    User->>Request: xed_encoder_request_set_operand_order(0, REG0)
    User->>Request: xed_encoder_request_set_uimm0(42, 4)
    User->>Request: xed_encoder_request_set_operand_order(1, IMM0)
    User->>Encoder: xed_encode(request, buffer, buflen, &olen)
    Encoder-->>User: XED_ERROR_NONE + encoded bytes
```

**Typical Encoding Sequence**

This example shows encoding an `ADD EAX, 42` instruction, demonstrating the complete workflow from initialization through final encoding.

Sources: [examples/xed-enc-lang.c:360-727](), [src/enc/xed-encoder-hl.c:26-173]()

---

# Page: Fast Encoding APIs (ENC2)

# Fast Encoding APIs (ENC2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docsrc/Doxyfile](docsrc/Doxyfile)
- [include/public/xed/xed-encode-check.h](include/public/xed/xed-encode-check.h)

</details>



## Purpose and Scope

The Fast Encoding APIs (ENC2) provide high-performance instruction encoding through automatically generated, instruction-specific functions. Unlike the standard encoding APIs covered in [Instruction Encoding APIs](#5.2), ENC2 generates specialized C functions for each instruction variant, optimizing for maximum encoding speed by eliminating runtime pattern matching and operand validation overhead.

This document covers the ENC2 system architecture, code generation process, usage patterns, and testing framework. For information about standard encoding approaches, see [Instruction Encoding APIs](#5.2). For the code generation system that produces ENC2 functions, see [Fast Encoder Generation (ENC2)](#4.2).

## System Architecture

The ENC2 system consists of three main components: a code generation pipeline that produces instruction-specific functions, a runtime library providing direct encoding primitives, and a comprehensive testing framework.

### ENC2 Code Generation Architecture

```mermaid
flowchart TD
    ISA["ISA Definitions<br/>xed-isa.txt"] --> Parser["enc2gen.py<br/>Parser & Generator"]
    
    Parser --> FuncGen["Function Generation<br/>make_function_object()"]
    Parser --> ArgCheck["Argument Checking<br/>enc2argcheck.py"]
    Parser --> TestGen["Test Generation<br/>enc2test.py"]
    
    FuncGen --> EncFuncs["Generated Encoder Functions<br/>xed_enc_*()"]
    ArgCheck --> ChkFuncs["Checked Functions<br/>xed_enc_*_chk()"]
    TestGen --> TestFuncs["Test Functions<br/>test_*()"]
    
    EncFuncs --> EncLib["ENC2 Runtime Library<br/>xed-enc2-m64-a64.h"]
    ChkFuncs --> ChkLib["Checked Library<br/>xed-chk-enc2-m64-a64.h"]
    TestFuncs --> TestBin["Test Executable<br/>enc2test"]
    
    DirectEnc["Direct Encoding<br/>xed-encode-direct.c"] --> EncLib
    Helpers["ENC2 Helpers<br/>xed-enc2-private.h"] --> EncLib
```

Sources: [pysrc/enc2gen.py:1-50](), [pysrc/enc2argcheck.py:1-30](), [pysrc/enc2test.py:1-40](), [src/enc2/xed-encode-direct.c:1-30]()

### Runtime Request Structure

The core of the ENC2 system is the `xed_enc2_req_t` structure, which maintains encoding state and provides direct access to instruction fields.

```mermaid
flowchart TD
    subgraph "xed_enc2_req_t Structure"
        Cursor["cursor<br/>Current byte position"]
        IText["itext[]<br/>Instruction bytes"]
        
        subgraph "Instruction Fields"
            ModRM["mod, reg, rm<br/>ModRM components"]
            SIB["sibbase, sibindex, sibscale<br/>SIB components"]
            REX["rexw, rexr, rexb, rexx<br/>REX prefix bits"]
            VEX["vvvv, vexpp, vexl<br/>VEX prefix fields"]
            EVEX["evexll, evexz, evexaaa<br/>EVEX prefix fields"]
        end
        
        subgraph "Displacement & Immediate"
            HasDisp["has_disp8, has_disp16, has_disp32<br/>Displacement flags"]
            HasSIB["has_sib<br/>SIB requirement flag"]
        end
    end
    
    Funcs["xed_enc_*() Functions"] --> Cursor
    Funcs --> IText
    Funcs --> ModRM
    Funcs --> REX
    
    SetAPI["set_*() Functions"] --> ModRM
    SetAPI --> SIB
    SetAPI --> REX
    
    EmitAPI["emit_*() Functions"] --> IText
    EmitAPI --> Cursor
```

Sources: [include/private/xed-enc2-private.h:28-290](), [src/enc2/xed-encode-direct.c:571-600]()

## Function Generation Process

ENC2 generates instruction-specific functions through a multi-stage process that analyzes instruction definitions and creates optimized encoding routines.

### Function Generation Pipeline

```mermaid
flowchart TD
    InstDef["Instruction Definition<br/>from ISA database"] --> Classify["Classification<br/>one_scalable_gpr_and_one_mem()"]
    
    Classify --> FuncName["Function Naming<br/>make_opnd_signature()"]
    FuncName --> FuncObj["Function Object<br/>make_function_object()"]
    
    FuncObj --> EmitPrefixes["emit_required_legacy_prefixes()"]
    FuncObj --> EmitEscapes["emit_required_legacy_map_escapes()"]
    FuncObj --> EmitVEX["emit_vex_prefix() / emit_evex()"]
    FuncObj --> EmitOpcode["emit_opcode()"]
    FuncObj --> CreateModRM["create_modrm_byte()"]
    FuncObj --> EmitMemory["Memory Encoding<br/>enc_modrm_rm_mem_*()"]
    FuncObj --> EmitImm["Immediate Encoding<br/>emit_i8() / emit_i32()"]
    
    subgraph "Generated Function Types"
        RegOnly["Register-only variants<br/>xed_enc_add_r32_r32()"]
        MemVariants["Memory variants<br/>xed_enc_add_r32_m32_*()"]
        ImmVariants["Immediate variants<br/>xed_enc_add_r32_i32()"]
    end
    
    EmitMemory --> MemVariants
    EmitImm --> ImmVariants
    CreateModRM --> RegOnly
```

Sources: [pysrc/enc2gen.py:954-989](), [pysrc/enc2gen.py:990-1184](), [pysrc/enc2gen.py:812-894]()

### Operand Classification System

The generator classifies instructions based on their operand patterns to determine which encoding functions to generate:

| Pattern Function | Description | Generated Variants |
|------------------|-------------|-------------------|
| `zero_operands()` | No explicit operands | Single function |
| `one_scalable_gpr_and_one_mem()` | GPRv + memory | Multiple addressing modes |
| `two_scalable_regs()` | Two GPRv registers | Register-register only |
| `one_xmm_reg_one_mem_fixed_opti8()` | XMM + memory + optional imm8 | SIMD memory operations |

Sources: [pysrc/enc2gen.py:656-663](), [pysrc/enc2gen.py:416-430](), [pysrc/enc2gen.py:590-601](), [pysrc/enc2gen.py:467-479]()

## Usage Patterns

ENC2 functions follow consistent naming conventions and usage patterns that make them easy to use for high-performance encoding scenarios.

### Basic Usage Pattern

```c
// Initialize request structure
xed_enc2_req_t request;
xed_enc2_req_t_init(&request, output_buffer);

// Call instruction-specific function
xed_enc_add_r32_r32(&request, XED_REG_EAX, XED_REG_EBX);

// Get encoded length
xed_uint32_t len = xed_enc2_encoded_length(&request);
```

### Function Naming Convention

ENC2 functions follow a systematic naming pattern: `xed_enc_<mnemonic>_<operand_signature>[_<addressing>]`

```mermaid
flowchart LR
    Prefix["xed_enc_"] --> Mnemonic["add / mov / vpaddw"]
    Mnemonic --> OpSig["r32_r32 / x_x_x / r64_m_bisd32"]
    OpSig --> Addressing["_a64 / _md32"]
    
    subgraph "Operand Signatures"
        R32["r32 = 32-bit GPR"]
        M32["m32 = 32-bit memory"]
        X["x = XMM register"]
        BISD["bisd32 = base+index+scale+disp32"]
    end
    
    subgraph "Addressing Suffixes"
        A64["_a64 = 64-bit addressing"]
        MD32["_md32 = 32-bit mode"]
    end
```

Sources: [pysrc/enc2gen.py:990-1184](), [examples/xed-enc2-1.c:27-74]()

### Memory Addressing Functions

ENC2 provides specific functions for different memory addressing modes:

| Function Pattern | Description | Example |
|------------------|-------------|---------|
| `*_m_b_a64()` | Base only | `xed_enc_mov_r64_m64_b_a64(req, dst, base)` |
| `*_m_bd32_a64()` | Base + disp32 | `xed_enc_mov_r64_m64_bd32_a64(req, dst, base, disp)` |
| `*_m_bisd32_a64()` | Base + index + scale + disp32 | `xed_enc_lea_r64_m_bisd32_a64(req, dst, base, index, scale, disp)` |

Sources: [src/enc2/xed-encode-direct.c:754-795](), [examples/xed-enc2-1.c:38-55]()

## Argument Validation

ENC2 provides both unchecked high-performance functions and checked variants that validate arguments at runtime.

### Checked Function Architecture

```mermaid
flowchart TD
    UserCall["User calls xed_enc_*_chk()"] --> CheckFlag{"xed_enc2_check_args?"}
    
    CheckFlag -->|true| Validate["Argument Validation<br/>xed_enc2_invalid_*()"]
    CheckFlag -->|false| CallDirect["Call xed_enc_*() directly"]
    
    Validate --> CheckReg["Register Range Checks<br/>xed_enc2_invalid_gpr32()"]
    Validate --> CheckMode["Mode Compatibility<br/>64-bit regs in 32-bit mode"]
    Validate --> CheckSpecial["Special Restrictions<br/>ESP as index register"]
    
    CheckReg --> CallDirect
    CheckMode --> CallDirect  
    CheckSpecial --> CallDirect
    
    CallDirect --> Result["Encoded Instruction"]
    
    Validate -->|error| ErrorHandler["xed_enc2_error()<br/>User error handler"]
    ErrorHandler --> Abort["abort()"]
```

Sources: [pysrc/enc2argcheck.py:46-116](), [src/enc2chk/xed-enc2-check.c:25-196](), [examples/xed-enc2-2.c:98-124]()

### Validation Categories

The argument checking system validates multiple categories of constraints:

| Check Type | Function | Purpose |
|------------|----------|---------|
| Register Range | `xed_enc2_invalid_gpr32()` | Verify register in valid range |
| Mode Compatibility | `xed_enc2_invalid_gpr64()` | Check 64-bit regs only in 64-bit mode |
| Index Restrictions | `xed_enc2_invalid_gpr64_index()` | Prevent ESP/RSP as index |
| Scale Values | `xed_enc2_invalid_scale()` | Ensure scale is 1,2,4,8 |

Sources: [src/enc2chk/xed-enc2-check.c:53-91](), [include/private/xed-enc2-check.h:27-58]()

## Testing Framework

The ENC2 system includes a comprehensive testing framework that validates both encoding correctness and performance characteristics.

### Test Generation Architecture

```mermaid
flowchart TD
    InstDB["Instruction Database"] --> TestGen["enc2test.py<br/>Test Generator"]
    
    TestGen --> ValueGen["Test Value Generation<br/>get_gpr64(), get_imm32()"]
    TestGen --> FuncCreate["Test Function Creation<br/>_create_enc_test_functions()"]
    
    ValueGen --> RegLists["Register Lists<br/>gpr64, xmm_evex_m64, kreg"]
    ValueGen --> ImmValues["Fixed Immediates<br/>0x7E, 0xAABBCCDD"]
    
    FuncCreate --> TestFunc["test_N_xed_enc_*()"]
    TestFunc --> CallEnc["Call xed_enc_*()"]
    TestFunc --> Decode["xed_decode() validation"]
    TestFunc --> Verify["Operand verification"]
    
    subgraph "Test Execution"
        TestBin["test binary"] --> RunTests["Execute all tests"]
        RunTests --> Timing["Performance measurement"]
        RunTests --> Validation["Correctness validation"]
    end
    
    Verify --> TestBin
    Timing --> HistoAnalysis["Histogram analysis<br/>xed_histogram_t"]
```

Sources: [pysrc/enc2test.py:471-585](), [src/enc2test/test.c:116-234](), [src/enc2test/xed-histogram.h:35-96]()

### Test Value Generation

The test framework generates diverse test values to exercise instruction encoding:

| Value Type | Generator Function | Example Values |
|------------|-------------------|----------------|
| GPR64 | `get_gpr64()` | RAX, RCX, R8-R15, R16-R31 (EGPR) |
| XMM/YMM/ZMM | `get_xmm()` | XMM0-XMM31 (mode-dependent) |
| Immediates | `get_imm32()` | 0xAABBCCDD (fixed test value) |
| Displacements | `get_disp32()` | 0x12345678 (fixed test value) |

Sources: [pysrc/enc2test.py:241-383](), [pysrc/enc2test.py:386-427]()

## Performance Characteristics

ENC2 is designed for maximum encoding performance through several optimization strategies.

### Performance Optimization Strategies

```mermaid
flowchart TD
    subgraph "Compile-Time Optimizations"
        SpecFuncs["Specialized Functions<br/>One per instruction variant"]
        StaticChecks["Static Validation<br/>Eliminate runtime checks"]
        InlineHelpers["Inline Helpers<br/>set_*(), emit_*() functions"]
    end
    
    subgraph "Runtime Optimizations"
        DirectEmit["Direct Byte Emission<br/>emit() inline function"]
        ZeroInit["Zero Initialization Optimization<br/>Skip setting zero values"]
        RegCache["Register Encoding Cache<br/>Pre-computed bit patterns"]
    end
    
    subgraph "Memory Layout"
        CompactReq["Compact Request Structure<br/>xed_enc2_req_t"]
        LinearEmit["Linear Byte Emission<br/>Sequential cursor advancement"]
    end
    
    SpecFuncs --> FastEncode["High-Performance Encoding"]
    DirectEmit --> FastEncode
    CompactReq --> FastEncode
```

Sources: [include/private/xed-enc2-private.h:261-331](), [pysrc/enc2gen.py:920-936](), [src/enc2test/test.c:136-147]()

### Performance Measurement

The test framework includes comprehensive performance measurement capabilities:

| Metric | Measurement Method | Purpose |
|--------|-------------------|---------|
| Encoding Cycles | `xed_get_time()` timing | Per-instruction performance |
| Histogram Analysis | `xed_histogram_t` | Cycle distribution analysis |
| Throughput | Total cycles / instruction count | Overall system performance |

The test harness measures both encoding performance and combined encode+decode performance to validate that ENC2 optimizations translate to real-world benefits.

Sources: [src/enc2test/test.c:121-147](), [src/enc2test/xed-histogram.h:40-96]()

---

# Page: Disassembly and Formatting

# Disassembly and Formatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/xed-symbol-table.c](examples/xed-symbol-table.c)
- [include/private/xed-encode-private.h](include/private/xed-encode-private.h)
- [include/private/xed-encode-types.h](include/private/xed-encode-types.h)
- [include/public/xed/xed-decode.h](include/public/xed/xed-decode.h)
- [include/public/xed/xed-flags.h](include/public/xed/xed-flags.h)
- [include/public/xed/xed-format-options.h](include/public/xed/xed-format-options.h)
- [include/public/xed/xed-ild.h](include/public/xed/xed-ild.h)
- [include/public/xed/xed-immed.h](include/public/xed/xed-immed.h)
- [include/public/xed/xed-portability.h](include/public/xed/xed-portability.h)
- [include/public/xed/xed-print-info.h](include/public/xed/xed-print-info.h)
- [src/dec/xed-agen.c](src/dec/xed-agen.c)
- [src/dec/xed-disas.c](src/dec/xed-disas.c)

</details>



This document covers XED's disassembly and formatting system, which converts decoded instructions to human-readable assembly text. This system provides flexible formatting options, multiple syntax support (Intel and AT&T), and extensible symbolic address resolution.

For instruction decoding APIs, see [Instruction Decoding APIs](#5.1). For assembly parsing (the reverse operation), see [Assembly Parsing](#5.5).

## Core Disassembly Architecture

XED's disassembly system is built around a central formatting engine that processes decoded instructions through configurable formatters and syntax handlers.

```mermaid
graph TB
    subgraph "Input"
        A["xed_decoded_inst_t*"]
        B["xed_print_info_t"]
        C["xed_format_options_t"]
    end
    
    subgraph "Core Formatting Engine"
        D["xed_format_context()"]
        E["xed_decoded_inst_dump()"]
        F["xed_print_operand()"]
    end
    
    subgraph "Syntax Handlers"
        G["instruction_name_intel()"]
        H["instruction_name_att()"]
        I["instruction_suffix_att()"]
    end
    
    subgraph "Operand Formatters"
        J["print_reg()"]
        K["print_mem_operand()"]
        L["print_imm_operand()"]
        M["print_relbr()"]
    end
    
    subgraph "Output Formatters"
        N["Standard Text Output"]
        O["XML Output (xml_a flag)"]
        P["Symbolic Resolution"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    D --> F
    
    F --> G
    F --> H
    F --> I
    
    F --> J
    F --> K
    F --> L
    F --> M
    
    D --> N
    D --> O
    D --> P
    
    style D fill:#e1f5fe
    style F fill:#e8f5e8
```

**Sources:** [src/dec/xed-disas.c:175-180](), [src/dec/xed-disas.c:773-1200](), [include/public/xed/xed-print-info.h:28-94]()

## Print Info Structure and Configuration

The `xed_print_info_t` structure serves as the central configuration and state holder for all disassembly operations.

| Field | Type | Purpose |
|-------|------|---------|
| `p` | `xed_decoded_inst_t*` | The decoded instruction to format |
| `buf` | `char*` | Output buffer for formatted text |
| `blen` | `int` | Buffer length in bytes |
| `runtime_address` | `xed_uint64_t` | Program counter for address calculations |
| `syntax` | `xed_syntax_enum_t` | Intel or AT&T syntax selection |
| `format_options` | `xed_format_options_t` | Detailed formatting controls |
| `disassembly_callback` | Function pointer | Custom symbolic name resolution |

```mermaid
graph LR
    subgraph "xed_print_info_t Structure"
        A["Required Fields"]
        B["Optional Fields"] 
        C["Internal Fields"]
    end
    
    subgraph "Required"
        D["p: xed_decoded_inst_t*"]
        E["buf: char*"]
        F["blen: int"]
    end
    
    subgraph "Optional"
        G["runtime_address"]
        H["syntax"]
        I["format_options"]
        J["disassembly_callback"]
    end
    
    subgraph "Internal"
        K["emitted: xed_bool_t"]
        L["operand_indx"]
        M["skip_operand"]
    end
    
    A --> D
    A --> E
    A --> F
    
    B --> G
    B --> H
    B --> I
    B --> J
    
    C --> K
    C --> L
    C --> M
```

**Sources:** [include/public/xed/xed-print-info.h:32-94](), [src/dec/xed-disas.c:353-416]()

## Format Options and Controls

The `xed_format_options_t` structure provides fine-grained control over disassembly output formatting.

| Option | Default | Description |
|--------|---------|-------------|
| `hex_address_before_symbolic_name` | 1 | Show hex address before symbolic names |
| `xml_a` | 0 | Enable XML-formatted output |
| `xml_f` | 0 | Include flags in XML output |
| `omit_unit_scale` | 0 | Hide "*1" scale in memory operands |
| `no_sign_extend_signed_immediates` | 0 | Don't sign-extend immediate values |
| `write_mask_curly_k0` | 1 | Use curly brackets for write masks, omit k0 |
| `lowercase_hex` | 1 | Use lowercase hexadecimal digits |
| `positive_memory_displacements` | 0 | Show negative displacements as positive |

```mermaid
graph TB
    subgraph "Format Option Categories"
        A["Address Display"]
        B["XML Output"]
        C["Operand Formatting"]
        D["Numeric Display"]
    end
    
    subgraph "Address Options"
        E["hex_address_before_symbolic_name"]
        F["positive_memory_displacements"]
    end
    
    subgraph "XML Options"  
        G["xml_a: Enable XML"]
        H["xml_f: Include Flags"]
    end
    
    subgraph "Operand Options"
        I["omit_unit_scale"]
        J["write_mask_curly_k0"]
        K["no_sign_extend_signed_immediates"]
    end
    
    subgraph "Display Options"
        L["lowercase_hex"]
    end
    
    A --> E
    A --> F
    B --> G
    B --> H
    C --> I
    C --> J
    C --> K
    D --> L
```

**Sources:** [include/public/xed/xed-format-options.h:32-62](), [src/dec/xed-disas.c:227-241]()

## Operand Formatting System

XED handles different operand types through specialized formatting functions, each handling the complexities of their respective operand categories.

```mermaid
graph TB
    subgraph "Operand Type Dispatch"
        A["xed_print_operand()"]
    end
    
    subgraph "Memory Operands"
        B["XED_OPERAND_MEM0"]
        C["XED_OPERAND_MEM1"] 
        D["XED_OPERAND_AGEN"]
    end
    
    subgraph "Immediate Operands"
        E["XED_OPERAND_IMM0"]
        F["XED_OPERAND_IMM1"]
    end
    
    subgraph "Branch Operands"
        G["XED_OPERAND_RELBR"]
        H["XED_OPERAND_ABSBR"]
        I["XED_OPERAND_PTR"]
    end
    
    subgraph "Register Operands"
        J["print_reg()"]
        K["print_reg_writemask()"]
    end
    
    subgraph "Formatting Functions"
        L["Memory: base+index*scale+disp"]
        M["Immediate: 0x values"]
        N["Branch: print_rel_sym()"]
        O["Register: %reg (AT&T) / reg (Intel)"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    A --> I
    
    B --> L
    C --> L
    D --> L
    E --> M
    F --> M
    G --> N
    H --> N
    I --> N
    
    J --> O
    K --> O
```

**Sources:** [src/dec/xed-disas.c:773-1200](), [src/dec/xed-disas.c:800-927](), [src/dec/xed-disas.c:961-1011]()

## Memory Operand Formatting

Memory operands require complex formatting to handle segment overrides, base registers, index registers, scaling, and displacements.

```mermaid
graph LR
    subgraph "Memory Operand Components"
        A["Segment Override"]
        B["Pointer Size"]
        C["Base Register"]
        D["Index Register"]
        E["Scale Factor"]
        F["Displacement"]
    end
    
    subgraph "Formatting Logic"
        G["Check Default Segment"]
        H["Format Pointer Size"]
        I["Format Base+Index"]
        J["Handle Scale"]
        K["Format Displacement"]
    end
    
    subgraph "Output Format"
        L["Intel: [base+index*scale+disp]"]
        M["Segment: seg:[...]"]
        N["Pointer: qword ptr [...]"]
    end
    
    A --> G
    B --> H
    C --> I
    D --> I
    E --> J
    F --> K
    
    G --> M
    H --> N
    I --> L
    J --> L
    K --> L
```

Memory operand formatting handles several special cases:
- **Segment Overrides**: Only printed when not using default segment ([src/dec/xed-disas.c:833-842]())
- **RIP-Relative Addressing**: Calls `print_rel_sym()` for symbolic resolution ([src/dec/xed-disas.c:919-920]())
- **Scale Factors**: Unit scale "*1" omitted based on format options ([src/dec/xed-disas.c:874-879]())
- **MPX Instructions**: Special handling for index registers as pointer operands ([src/dec/xed-disas.c:854-865]())

**Sources:** [src/dec/xed-disas.c:802-926](), [src/dec/xed-disas.c:929-959]()

## Syntax Support: Intel vs AT&T

XED supports both Intel and AT&T assembly syntax through dedicated formatting paths and instruction name resolution.

| Aspect | Intel Syntax | AT&T Syntax |
|--------|--------------|-------------|
| Register Prefix | None | `%` prefix |
| Operand Order | `dest, src` | `src, dest` |
| Memory Syntax | `[base+index*scale+disp]` | `disp(base,index,scale)` |
| Immediate Prefix | None | `$` prefix |
| Instruction Suffixes | None | Size suffixes (b, w, l, q) |

```mermaid
graph TB
    subgraph "Syntax Selection"
        A["pi->syntax"]
        B["XED_SYNTAX_INTEL"]
        C["XED_SYNTAX_ATT"]
    end
    
    subgraph "Intel Formatting"
        D["instruction_name_intel()"]
        E["Standard register names"]
        F["No size suffixes"]
    end
    
    subgraph "AT&T Formatting"
        G["instruction_name_att()"]
        H["% prefix for registers"]
        I["instruction_suffix_att()"]
    end
    
    A --> B
    A --> C
    
    B --> D
    B --> E
    B --> F
    
    C --> G
    C --> H
    C --> I
```

**Sources:** [src/dec/xed-disas.c:441-445](), [src/dec/xed-disas.c:434-439](), [src/dec/xed-disas.c:216-225](), [src/dec/xed-disas.c:531-532]()

## XML Output Format

XED provides structured XML output when the `xml_a` format option is enabled, with optional flag information via the `xml_f` option.

```mermaid
graph TB
    subgraph "XML Structure"
        A["<OPERAND>"]
        B["<REG bits='width'>"]
        C["<MEM bits='width'>"]
        D["<IMM bits='width'>"]
        E["<FLAGS>"]
    end
    
    subgraph "XML Generation Functions"
        F["xml_tag()"]
        G["xml_tag_pi()"]
        H["xml_print_end()"]
        I["xml_print_flags()"]
    end
    
    subgraph "Content"
        J["Register Names"]
        K["Memory Expressions"]
        L["Immediate Values"]
        M["Flag Actions"]
    end
    
    A --> F
    B --> G
    C --> G
    D --> G
    E --> I
    
    B --> J
    C --> K
    D --> L
    E --> M
```

Example XML output structure:
```xml
<OPERAND><REG bits="64">rax</REG></OPERAND>, 
<OPERAND><MEM bits="32">dword ptr [rbx+4]</MEM></OPERAND>
<FLAGS>cf-w sf-w zf-w of-w pf-w af-w</FLAGS>
```

**Sources:** [src/dec/xed-disas.c:243-255](), [src/dec/xed-disas.c:265-298](), [src/dec/xed-disas.c:314-331]()

## Symbolic Disassembly and Address Resolution

XED supports symbolic address resolution through a callback mechanism that allows users to provide custom symbol name lookup.

```mermaid
graph LR
    subgraph "Address Calculation"
        A["runtime_address"]
        B["instruction_length"]
        C["displacement"]
        D["effective_address = PC + displacement"]
    end
    
    subgraph "Symbol Resolution"
        E["xed_get_symbolic_disassembly()"]
        F["disassembly_callback"]
        G["Symbol Lookup"]
    end
    
    subgraph "Output Format"
        H["0x12345678 <symbol+offset>"]
        I["hex_address_before_symbolic_name"]
        J["Symbolic Name Only"]
    end
    
    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> F
    F --> G
    
    G --> H
    I --> H
    I --> J
```

The symbolic disassembly system handles:
- **Branch Targets**: Relative branch instructions with target address calculation ([src/dec/xed-disas.c:674-752]())
- **RIP-Relative Memory**: Memory operands using RIP-relative addressing ([src/dec/xed-disas.c:919-920]())
- **Address Truncation**: 16-bit effective operand size truncation for compatibility ([src/dec/xed-disas.c:705-706]())

**Sources:** [src/dec/xed-disas.c:46-69](), [src/dec/xed-disas.c:674-752](), [src/dec/xed-disas.c:708-751]()

## Prefix and Decoration Handling

XED handles instruction prefixes and operand decorations through a systematic pre-processing and decoration system.

```mermaid
graph TB
    subgraph "Prefix Processing"
        A["xed_decoded_inst_dump_common_pre_mne()"]
        B["Lock Prefixes"]
        C["Rep Prefixes"] 
        D["Address/Data Size"]
        E["Branch Hints"]
        F["APX Features"]
    end
    
    subgraph "Operand Decorations"
        G["xed_print_operand_decorations()"]
        H["Write Masks {k1}"]
        I["Broadcast {1to8}"]
        J["Rounding {rn-sae}"]
        K["Multi-Register +N"]
    end
    
    subgraph "Special Cases"
        L["Suppressed Operands"]
        M["String Operations"]
        N["MPX Bound Instructions"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    
    G --> H
    G --> I
    G --> J
    G --> K
    
    L --> M
    L --> N
```

**Sources:** [src/dec/xed-disas.c:353-416](), [src/dec/xed-disas.c:488-513](), [src/dec/xed-disas.c:75-106]()

---

# Page: Assembly Parsing

# Assembly Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/avx512f/avx512-operand-widths.txt](datafiles/avx512f/avx512-operand-widths.txt)
- [datafiles/xed-operand-width.txt](datafiles/xed-operand-width.txt)
- [include/public/xed/xed-encoder-hl.h](include/public/xed/xed-encoder-hl.h)
- [include/public/xed/xed-immdis.h](include/public/xed/xed-immdis.h)
- [src/encdec/xed-enc-dec.c](src/encdec/xed-enc-dec.c)

</details>



Assembly Parsing in XED provides functionality to parse Intel assembly syntax into structured representations that can be encoded into machine code. This system bridges human-readable assembly language with XED's internal encoding mechanisms.

For information about instruction encoding after parsing, see [Instruction Encoding APIs](#5.2) and [Fast Encoding APIs (ENC2)](#5.3). For disassembly (the reverse operation), see [Disassembly and Formatting](#5.4).

## Overview

The assembly parser accepts Intel assembly syntax strings and converts them into `xed_enc_line_parsed_t` structures containing parsed instruction components. These structures are then converted to encoder requests using the high-level encoder API (`xed_encoder_instruction_t`) and ultimately to machine code bytes through the standard encoding pipeline.

```mermaid
graph LR
    A["Assembly Text Space"] --> B["Parsing Layer"]
    B --> C["Encoder Interface Layer"]
    C --> D["Machine Code Space"]
    
    subgraph "Assembly Text Space"
        A1["mov eax, [ebx+4]"]
        A2["add rax, 0x10"]
        A3["vmovdqa32 zmm1{k1}{z}, zmm2"]
    end
    
    subgraph "Parsing Layer"
        B1["asp_parse_line()"]
        B2["xed_enc_line_parsed_t"]
        B3["refine_operands()"]
    end
    
    subgraph "Encoder Interface Layer"
        C1["xed_encoder_instruction_t"]
        C2["xed_inst1-5()"]
        C3["xed_convert_to_encoder_request()"]
    end
    
    subgraph "Machine Code Space"
        D1["xed_encode()"]
        D2["Machine Code Bytes"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B1
    
    B1 --> B2
    B2 --> B3
    B3 --> C1
    
    C1 --> C2
    C2 --> C3
    C3 --> D1
    
    D1 --> D2
```

Sources: [examples/xed-asmparse.c](), [examples/xed-asmparse-main.c](), [include/public/xed/xed-encoder-hl.h:410-427](), [include/public/xed/xed-encoder-hl.h:464-466]()

## Architecture

The assembly parsing system transforms textual assembly instructions into structured data that can be processed by XED's encoding subsystems.

```mermaid
flowchart TD
    A["Assembly String\n'mov eax, [ebx+4]'"] --> B["asp_parse_line()"]
    B --> C["xed_enc_line_parsed_t\nParsed Structure"]
    C --> D["encode_with_xed()"]
    D --> E["xed_encoder_instruction_t"]
    E --> F["xed_convert_to_encoder_request()"]
    F --> G["xed_encode()"]
    G --> H["Machine Code Bytes"]
    
    I["Prefix Parsing\ngrab_prefixes()"] --> B
    J["Instruction Parsing\ngrab_inst()"] --> B
    K["Operand Parsing\ngrab_operand()"] --> B
    
    L["refine_operands()"] --> C
    M["revise_mnemonic()"] --> D
    N["process_operand()"] --> D
```

Sources: [examples/xed-asmparse.c](), [examples/xed-asmparse-main.c](), [include/public/xed/xed-encoder-hl.h:464-466]()

## Core Data Structures

The assembly parsing system uses several key data structures to represent parsed assembly instructions and their components.

### Parsing Structures

The primary structure representing a parsed assembly line:

| Field | Type | Purpose |
|-------|------|---------|
| `input` | `char*` | Original input string |
| `mode` | `int` | Architecture mode (16/32/64) |
| `iclass_str` | `char*` | Instruction mnemonic string |
| `iclass_e` | `xed_iclass_enum_t` | Resolved instruction class |
| `prefixes` | `slist_t*` | List of instruction prefixes |
| `operands` | `slist_t*` | Raw operand strings |
| `opnds` | `opnd_list_t*` | Parsed operand structures |

Sources: [examples/xed-asmparse.h]()

### Operand Types

```mermaid
graph TB
    A["opnd_list_t"] --> B["OPND_REG\nRegister Operands"]
    A --> C["OPND_IMM\nImmediate Values"]
    A --> D["OPND_MEM\nMemory References"]
    A --> E["OPND_DECORATOR\nAVX-512 Decorators"]
    A --> F["OPND_FARPTR\nFar Pointers"]
    
    B --> B1["reg: xed_reg_enum_t"]
    C --> C1["imm: int64_t"]
    D --> D1["memparse_rec_t\nseg:base:index*scale+disp"]
    E --> E1["Decorator strings\n{k1}, {z}, {sae}"]
    F --> F1["farptr_rec_t\nseg:offset"]
```

Sources: [examples/xed-asmparse.h]()

### Encoder Structures

After parsing, the assembly is converted to encoder structures:

```mermaid
graph TB
    A["xed_encoder_instruction_t"] --> B["mode: xed_state_t\nMachine mode"]
    A --> C["iclass: xed_iclass_enum_t\nInstruction class"]
    A --> D["effective_operand_width: uint32_t\nOperand width in bits"]
    A --> E["effective_address_width: uint32_t\nAddress width in bits"]
    A --> F["prefixes: xed_encoder_prefixes_t\nREP/REPNE/etc."]
    A --> G["operands[]: xed_encoder_operand_t\nArray of operands"]
    A --> H["noperands: uint32_t\nNumber of operands"]
    
    G --> I["type: xed_encoder_operand_type_t\nOperand type"]
    G --> J["union: reg/brdisp/imm0/mem/etc.\nOperand value"]
    G --> K["width_bits: uint32_t\nOperand width"]
```

Sources: [include/public/xed/xed-encoder-hl.h:410-427](), [include/public/xed/xed-encoder-hl.h:62-96]()

## Parsing Process

The assembly parsing process consists of multiple phases that transform text into structured data.

### Phase 1: Lexical Analysis

The parser processes assembly strings in order:

1. **Prefix Extraction** via `grab_prefixes()`
   - Recognizes: REP, REPE, REPNE, LOCK, DATA16, ADDR32, etc.
   - Stores in `prefixes` linked list

2. **Instruction Extraction** via `grab_inst()`
   - Extracts mnemonic (e.g., "MOV", "ADD")
   - Stores in `iclass_str`

3. **Operand Extraction** via `grab_operand()`
   - Splits operands by commas
   - Stores raw strings in `operands` list

Sources: [examples/xed-asmparse.c]()

### Phase 2: Semantic Analysis

```mermaid
flowchart TD
    A["refine_operands()"] --> B["refine_operand()"]
    B --> C{"Operand Type?"}
    
    C --> D["isreg()\nparse_reg()"]
    C --> E["asm_isnumber()\nOPND_IMM"]
    C --> F["ismemref()\nparse_memref()"]
    C --> G["isdecorator()\nparse_decorator()"]
    C --> H["islongptr()\nparse_long_pointer()"]
    
    D --> I["Register Parsing\nHandle decorators"]
    F --> J["Memory Parsing\n[seg:base+index*scale+disp]"]
    
    I --> K["opnd_list_t node"]
    E --> K
    J --> K
    G --> K
    H --> K
```

Sources: [examples/xed-asmparse.c]()

### Phase 3: Encoder Conversion

The parsed structures are converted to encoder structures:

```mermaid
flowchart TD
    A["xed_enc_line_parsed_t"] --> B["encode_with_xed()"]
    B --> C["xed_inst0-5()\nCreate instruction with operands"]
    C --> D["process_prefixes()\nAdd REP/REPNE"]
    C --> E["process_operand()\nConvert each operand"]
    
    E --> F{"Operand Type?"}
    F --> G["OPND_REG → xed_reg()"]
    F --> H["OPND_IMM → xed_imm0()/xed_simm0()"]
    F --> I["OPND_MEM → xed_mem_gbisd()"]
    F --> J["OPND_FARPTR → xed_ptr()"]
    F --> K["OPND_DECORATOR → xed_other()"]
    
    L["xed_encoder_instruction_t"] --> M["xed_convert_to_encoder_request()"]
    M --> N["xed_encode()"]
    N --> O["Machine Code Bytes"]
    
    C --> L
```

Sources: [examples/xed-asmparse-main.c](), [include/public/xed/xed-encoder-hl.h:479-668]()

### Memory Operand Parsing

The `parse_memref()` function handles complex memory syntax:

```mermaid
graph LR
    A["DWORD PTR [ebx+esi*2+4]"] --> B["parse_memref()"]
    B --> C["mem_size: DWORD"]
    B --> D["base: ebx"]
    B --> E["index: esi"]
    B --> F["scale: 2"]
    B --> G["disp: 4"]
    B --> H["decorators: {...}"]
```

Memory operand components:
- **Size qualifiers**: BYTE, WORD, DWORD, QWORD, XMMWORD, YMMWORD, ZMMWORD
- **Segment override**: seg:
- **Base register**: base register
- **Index register**: index register  
- **Scale**: 1, 2, 4, or 8
- **Displacement**: signed integer offset

Sources: [examples/xed-asmparse.c]()

### Memory Operand Encoding

Memory operands are converted to encoder structures using helper functions:

```mermaid
graph TD
    A["memparse_rec_t"] --> B{"Components?"}
    
    B --> C["Base Only\nxed_mem_b()"]
    B --> D["Base+Disp\nxed_mem_bd()"]
    B --> E["Base+Index+Scale+Disp\nxed_mem_bisd()"]
    B --> F["Segment+Base\nxed_mem_gb()"]
    B --> G["Segment+Base+Disp\nxed_mem_gbd()"]
    B --> H["Segment+Disp\nxed_mem_gd()"]
    B --> I["Segment+Base+Index+Scale+Disp\nxed_mem_gbisd()"]
    
    C --> J["xed_encoder_operand_t\ntype: XED_ENCODER_OPERAND_TYPE_MEM"]
    D --> J
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
```

Sources: [include/public/xed/xed-encoder-hl.h:250-396]()

## Instruction Mnemonic Resolution

The parser handles instruction aliases and variations through `revise_mnemonic()`:

### Conditional Instruction Aliases

| Original | Canonical | Category |
|----------|-----------|----------|
| JC, JNAE | JB | Jump conditions |
| CMOVNAE, CMOVC | CMOVB | Conditional moves |
| SETNAE, SETC | SETB | Set conditions |

### Instruction Variants

```mermaid
graph TD
    A["Original Mnemonic"] --> B["revise_mnemonic()"]
    B --> C["Check for _NEAR/_FAR\nfor CALL/RET"]
    B --> D["Check for _CR/_DR\nfor MOV variants"]
    B --> E["Check for REP_ prefix\nfor string ops"]
    B --> F["Check for _LOCK\nfor atomic ops"]
    B --> G["Check for _XMM\nfor SIMD vs string"]
    
    C --> H["Final iclass_enum_t"]
    D --> H
    E --> H
    F --> H
    G --> H
```

Sources: [examples/xed-asmparse-main.c]()

## AVX-512 Decorator Support

The parser supports AVX-512 decorators attached to operands:

### Supported Decorators

| Decorator | Purpose | Example |
|-----------|---------|---------|
| `{k1}`-`{k7}` | Opmask registers | `vmovdqa32 zmm1{k1}, zmm2` |
| `{z}` | Zeroing | `vaddps zmm1{k1}{z}, zmm2, zmm3` |
| `{sae}` | Suppress all exceptions | `vaddss xmm1, xmm2, xmm3{sae}` |
| `{rne-sae}`, `{rd-sae}`, etc. | Rounding control | `vaddss xmm1, xmm2, xmm3{rz-sae}` |
| `{1to2}`, `{1to4}`, etc. | Broadcast | `vaddps zmm1, zmm2, [rax]{1to16}` |

Sources: [examples/xed-asmparse.c](), [examples/xed-asmparse-main.c]()

### Decorator Processing

```mermaid
flowchart TD
    A["Decorator String\n{k1}, {z}, {sae}"] --> B["parse_decorator()"]
    B --> C["Identify Decorator Type"]
    
    C --> D["Mask Register\n{k1}-{k7}"]
    C --> E["Zeroing\n{z}"]
    C --> F["Exception Suppression\n{sae}"]
    C --> G["Rounding Control\n{rne-sae}, {rd-sae}"]
    C --> H["Broadcast\n{1to16}"]
    
    D --> I["OPND_DECORATOR\ntype: DECORATOR_MASK"]
    E --> J["OPND_DECORATOR\ntype: DECORATOR_Z"]
    F --> K["OPND_DECORATOR\ntype: DECORATOR_SAE"]
    G --> L["OPND_DECORATOR\ntype: DECORATOR_RC"]
    H --> M["OPND_DECORATOR\ntype: DECORATOR_BCAST"]
    
    I --> N["xed_other(XED_OPERAND_MASK, value)"]
    J --> O["xed_other(XED_OPERAND_ZEROING, 1)"]
    K --> P["xed_other(XED_OPERAND_SAE, 1)"]
    L --> Q["xed_other(XED_OPERAND_ROUNDC, value)"]
    H --> R["xed_other(XED_OPERAND_BCAST, value)"]
```

Sources: [examples/xed-asmparse.c](), [examples/xed-asmparse-main.c]()

## Integration with Encoding APIs

### Conversion to Encoder Requests

The parsed assembly structures are converted to encoder requests through a series of transformations:

```mermaid
flowchart TD
    A["xed_enc_line_parsed_t"] --> B["encode_with_xed()"]
    B --> C["process_prefixes()"]
    B --> D["process_operand()"]
    B --> E["xed_encoder_instruction_t"]
    
    C --> F["xed_rep(), xed_repne()"]
    D --> G["xed_reg(), xed_imm0()"]
    D --> H["xed_mem_gbisd()"]
    D --> I["xed_other() for decorators"]
    
    E --> J["xed_convert_to_encoder_request()"]
    J --> K["xed_encode()"]
    K --> L["Machine Code Bytes"]
```

The conversion process maps parsed operands to encoder operand types:

| Parsed Type | Encoder Function | Purpose |
|-------------|------------------|---------|
| `OPND_REG` | `xed_reg()` | Register operands |
| `OPND_IMM` | `xed_imm0()`, `xed_relbr()`, `xed_absbr()` | Immediates and branches |
| `OPND_MEM` | `xed_mem_gbisd()` | Memory operands |
| `OPND_FARPTR` | `xed_ptr()` + `xed_imm0()` | Far pointers |
| `OPND_DECORATOR` | `xed_other()` | AVX-512 decorators |

Sources: [examples/xed-asmparse-main.c](), [include/public/xed/xed-encoder-hl.h:153-396](), [include/public/xed/xed-encoder-hl.h:464-466]()

## Usage Example

The primary interface is through the command-line tool or programmatic API:

```
xed-asmparse -64 "mov rax, [rbx + rcx*4 + 0x10]"
```

This processes:
1. Parse the assembly string into components
2. Convert to `xed_encoder_instruction_t`
3. Encode to bytes
4. Output hex representation

### Programmatic API Example

```c
// Parse assembly string
xed_enc_line_parsed_t parsed;
asp_parse_line(&parsed, "mov eax, [ebx+4]", 32);

// Convert to encoder instruction
xed_encoder_instruction_t inst;
encode_with_xed(&inst, &parsed);

// Convert to encoder request and encode
xed_encoder_request_t req;
xed_convert_to_encoder_request(&req, &inst);

unsigned char itext[XED_MAX_INSTRUCTION_BYTES];
unsigned int ilen = XED_MAX_INSTRUCTION_BYTES;
xed_encode(&req, itext, ilen, &ilen);
```

Sources: [examples/xed-asmparse-main.c](), [include/public/xed/xed-encoder-hl.h:464-466]()

## Error Handling

The parser provides detailed error reporting for:
- Invalid mnemonics
- Malformed operands
- Unsupported decorators
- Invalid memory syntax
- Register constraints violations

Errors are reported through `asp_error_printf()` with descriptive messages indicating the specific parsing failure.

Sources: [examples/xed-asmparse.c:98-104](), [examples/xed-asmparse-main.c:Various error cases]()

---

# Page: Tools and Examples

## Python Analysis Tools Usage

The Python analysis tools provide detailed information about the XED instruction database and chip support. These tools are valuable for understanding the x86 instruction set architecture and how different chips implement it.

### Instruction Listing Tool

The `gen_inst_list.py` tool generates a detailed list of instructions supported by a specific chip:

```bash
python pysrc/gen_inst_list.py obj/dgen --chip SKYLAKE
```

This produces a CSV-formatted output with detailed information about each instruction:

```
iclass, explicit-operands, implicit-operands, memop, public/undoc, isa_set, vl, space, prefix, map, opcode, modrm.mod, modrm.reg, modrm.rm, wbit, mode
AESDEC, XMM_B-XMM_N, , RW-R, PUBLIC, AESNI, N/A, legacy, 66, 0F38, DC, *, *, *, *, *
...
```

### Chip Comparison Tool

The `gen_newer_inst_list.py` tool compares instruction support between two chips:

```bash
python pysrc/gen_newer_inst_list.py obj/dgen --basechip SKYLAKE --newchip ICELAKE
```

This shows instructions added or removed between chip generations:

```
+VPCOMPRESSB   AVX512_VBMI2    evex 128
+VPCOMPRESSW   AVX512_VBMI2    evex 128
...
-PCLMULQDQ     PCLMULQDQ       legacy N/A
```

### CPUID Information Tool

The `gen_cpuid.py` tool shows CPUID feature bits required for instructions:

```bash
python pysrc/gen_cpuid.py obj/dgen
```

Output example:
```
AESDEC: legacy: CPUID_BIT_AES
VAESDEC: vex/128: CPUID_BIT_AVX, CPUID_BIT_AES
```

Sources: [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_newer_inst_list.py:1-110](), [pysrc/gen_cpuid.py:1-55](), [pysrc/gen_setup.py:1-85]()
# Tools and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-nops.txt](datafiles/xed-nops.txt)
- [examples/xed-examples-util.c](examples/xed-examples-util.c)
- [examples/xed-examples-util.h](examples/xed-examples-util.h)
- [examples/xed.c](examples/xed.c)
- [pysrc/gen_chip_list.py](pysrc/gen_chip_list.py)
- [pysrc/gen_cpuid.py](pysrc/gen_cpuid.py)
- [pysrc/gen_cpuid_per_chip.py](pysrc/gen_cpuid_per_chip.py)
- [pysrc/gen_dump.py](pysrc/gen_dump.py)
- [pysrc/gen_flags.py](pysrc/gen_flags.py)
- [pysrc/gen_inst_list.py](pysrc/gen_inst_list.py)
- [pysrc/gen_newer_inst_list.py](pysrc/gen_newer_inst_list.py)
- [pysrc/gen_operands.py](pysrc/gen_operands.py)
- [pysrc/gen_setup.py](pysrc/gen_setup.py)
- [src/common/xed-version.c](src/common/xed-version.c)

</details>



This document covers the command-line tools and example programs that demonstrate XED's capabilities for instruction encoding, decoding, and analysis. These tools serve both as practical utilities for developers and as reference implementations showing how to use XED's APIs effectively.

For information about the underlying runtime APIs these tools use, see [Runtime APIs](#5). For details about XED's build system that compiles these tools, see [Build System](#2).

## Tool Ecosystem Overview

XED provides a comprehensive set of command-line tools and example programs that demonstrate different aspects of x86 instruction processing. The main components include the primary XED disassembler tool and various analysis utilities.

```mermaid
graph TB
    subgraph "Command-Line Tools"
        XED["xed<br/>Main Disassembler Tool<br/>examples/xed.c"]
        INST_LIST["gen_inst_list.py<br/>Instruction Listing<br/>pysrc/gen_inst_list.py"]
        DUMP["gen_dump.py<br/>Instruction Dump<br/>pysrc/gen_dump.py"]
    end
    
    subgraph "Core Libraries"
        UTIL["xed-examples-util<br/>Common Utilities<br/>examples/xed-examples-util.c"]
        SETUP["gen_setup.py<br/>Python Utilities<br/>pysrc/gen_setup.py"]
    end
    
    subgraph "XED Runtime APIs"
        DEC["Decoding APIs<br/>xed_decode()"]
        ENC["Encoding APIs<br/>xed_encode()"]
        FMT["Formatting APIs<br/>xed_format_generic()"]
        INST["Instruction APIs<br/>xed_decoded_inst_*()"]
    end
    
    subgraph "Input/Output Formats"
        BIN["Binary Files<br/>ELF/PE/Mach-O"]
        HEX["Hex Strings<br/>Raw Bytes"]
        ASM_IN["Assembly Text<br/>Intel Syntax"]
        DISASM["Disassembly Output<br/>Multiple Formats"]
    end
    
    XED --> UTIL
    XED --> DEC
    XED --> ENC
    XED --> FMT
    XED --> INST
    
    INST_LIST --> SETUP
    DUMP --> SETUP
    
    UTIL --> DEC
    UTIL --> FMT
    
    BIN --> XED
    HEX --> XED
    
    XED --> DISASM
```

Sources: [examples/xed.c:1-977](), [examples/xed-examples-util.c:1-1439](), [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_dump.py:1-56](), [pysrc/gen_setup.py:1-85]()

## XED Command-Line Tool Architecture

The main `xed` tool provides a comprehensive interface for instruction analysis, supporting multiple input formats and output options. Its architecture follows a modular design with specialized handlers for different operations.

```mermaid
graph TB
    subgraph "Input Processing"
        ARGS["Command Line Arguments<br/>main()"]
        FILE_IN["File Input<br/>-i/-ir/-ih options"]
        HEX_IN["Hex String Input<br/>-d option"]
        ASM_ENC["Assembly Encoding<br/>-e option"]
        FILTER["Filter Mode<br/>-F option"]
    end
    
    subgraph "Core Processing Functions"
        DECODE["disas_decode()<br/>Single instruction decode"]
        DECODE_BIN["disas_decode_binary()<br/>Binary data processing"]
        DECODE_ENC["disas_decode_encode()<br/>Decode then re-encode"]
        ENCODE["disas_encode()<br/>Assembly to binary"]
    end
    
    subgraph "Format Handlers"
        ELF["ELF Format<br/>xed_disas_elf()"]
        PE["PE Format<br/>xed_disas_pecoff()"]
        MACHO["Mach-O Format<br/>xed_disas_macho()"]
        RAW["Raw Binary<br/>xed_disas_raw()"]
        HEX_FMT["Hex Format<br/>xed_disas_hex()"]
    end
    
    subgraph "Output Generation"
        DISASM_OUT["disassemble()<br/>Text generation"]
        STATS["Statistics<br/>xed_print_decode_stats()"]
        DOT["Graph Output<br/>Dependency graphs"]
        EMIT["Intel Emit Format<br/>xed_print_intel_asm_emit()"]
        CHIP_CHECK["Chip Compatibility<br/>-chip-check option"]
    end
    
    ARGS --> FILE_IN
    ARGS --> HEX_IN
    ARGS --> ASM_ENC
    ARGS --> FILTER
    
    FILE_IN --> ELF
    FILE_IN --> PE
    FILE_IN --> MACHO
    FILE_IN --> RAW
    FILE_IN --> HEX_FMT
    
    ELF --> DECODE_BIN
    PE --> DECODE_BIN
    MACHO --> DECODE_BIN
    RAW --> DECODE_BIN
    HEX_FMT --> DECODE_BIN
    
    HEX_IN --> DECODE
    ASM_ENC --> ENCODE
    
    DECODE --> DECODE_ENC
    DECODE_BIN --> DISASM_OUT
    DECODE --> DISASM_OUT
    DECODE_ENC --> DISASM_OUT
    ENCODE --> EMIT
    
    DISASM_OUT --> STATS
    DISASM_OUT --> DOT
    DISASM_OUT --> CHIP_CHECK
```

Sources: [examples/xed.c:380-977](), [examples/xed-examples-util.c:629-692](), [examples/xed-examples-util.c:540-577]()

## Python Analysis Tools Workflow

XED includes several Python-based analysis tools that provide insights into the instruction set architecture. These tools read the XED database and perform various analyses on the instruction set.

```mermaid
graph TB
    subgraph "Database Access"
        SETUP["gen_setup.py<br/>Database Access Setup"]
        READ_DB["read_xed_db.py<br/>Database Reader"]
        CHIP_MODEL["chipmodel.py<br/>Chip Model Database"]
    end
    
    subgraph "Analysis Tools"
        INST_LIST["gen_inst_list.py<br/>Instruction Listing"]
        DUMP["gen_dump.py<br/>Instruction Dump"]
        CHIP_LIST["gen_chip_list.py<br/>Chip Instruction Count"]
        NEWER_INST["gen_newer_inst_list.py<br/>Chip Instruction Diff"]
        CPUID["gen_cpuid.py<br/>CPUID Information"]
        FLAGS["gen_flags.py<br/>EFLAGS Report"]
        OPERANDS["gen_operands.py<br/>Operand Analysis"]
    end
    
    subgraph "Data Sources"
        ISA_DEFS["ISA Definitions<br/>all-dec-instructions.txt"]
        CHIP_DEFS["Chip Definitions<br/>all-chip-models.txt"]
        STATE_BITS["State Bits<br/>all-state.txt"]
        CPUID_DEFS["CPUID Definitions<br/>all-cpuid.txt"]
    end
    
    subgraph "Output Formats"
        CSV["CSV Format<br/>Instruction Lists"]
        JSON["JSON Format<br/>Structured Data"]
        TEXT["Text Format<br/>Human Readable"]
    end
    
    SETUP --> READ_DB
    SETUP --> CHIP_MODEL
    
    INST_LIST --> SETUP
    DUMP --> SETUP
    CHIP_LIST --> SETUP
    NEWER_INST --> SETUP
    CPUID --> SETUP
    FLAGS --> SETUP
    OPERANDS --> SETUP
    
    ISA_DEFS --> READ_DB
    CHIP_DEFS --> CHIP_MODEL
    STATE_BITS --> READ_DB
    CPUID_DEFS --> READ_DB
    
    INST_LIST --> CSV
    DUMP --> TEXT
    CHIP_LIST --> TEXT
    NEWER_INST --> TEXT
    CPUID --> TEXT
    FLAGS --> TEXT
    OPERANDS --> TEXT
```

Sources: [pysrc/gen_setup.py:1-85](), [pysrc/gen_inst_list.py:1-177](), [pysrc/gen_dump.py:1-56](), [pysrc/gen_chip_list.py:1-116](), [pysrc/gen_newer_inst_list.py:1-110](), [pysrc/gen_cpuid.py:1-55](), [pysrc/gen_flags.py:1-64](), [pysrc/gen_operands.py:1-61]()

## Key Tool Functions and Capabilities

The XED tools provide comprehensive functionality for instruction analysis and manipulation:

| Tool | Primary Function | Key Capabilities |
|------|------------------|------------------|
| `xed` | Instruction disassembly and analysis | Multi-format file support, chip validation, performance analysis |
| `gen_inst_list.py` | Instruction listing by chip | Detailed instruction information, chip comparison |
| `gen_dump.py` | Instruction database dump | Complete field listing for all instructions |
| `gen_chip_list.py` | Instruction count by chip | Statistical analysis of instruction support |
| `gen_newer_inst_list.py` | Chip instruction differences | Comparison between chip instruction sets |
| `gen_cpuid.py` | CPUID information | CPUID feature bits for instructions |

### Main XED Tool Features

The primary XED tool supports extensive command-line options for different use cases:

- **Input Formats**: ELF, PE/COFF, Mach-O, raw binary, ASCII hex
- **Output Modes**: Intel/AT&T syntax, XML format, dependency graphs
- **Analysis Features**: Chip compatibility checking, instruction histograms, performance measurement
- **Addressing Modes**: 16-bit, 32-bit, 64-bit with appropriate defaults

Key functions in the main tool:
- `main()` - Command-line processing and dispatch [examples/xed.c:380-977]()
- `disas_decode_binary()` - Core decoding functionality [examples/xed-examples-util.c:629-692]()
- `disassemble()` - Text formatting and output [examples/xed-examples-util.c:540-577]()

### Python Analysis Tool Features

The Python analysis tools provide detailed information about the XED instruction database:

- **Instruction Listing**: Detailed information about instructions supported by specific chips
- **Chip Comparison**: Differences in instruction support between chips
- **CPUID Analysis**: CPUID feature bits required for instructions
- **Operand Analysis**: Statistics on operand types and usage
- **Flag Analysis**: EFLAGS usage by instructions

Key functions in the Python tools:
- `work()` - Main processing function in each tool
- `check()` - Instruction filtering by chip [pysrc/gen_inst_list.py:47-56]()
- `print_rec()` - Detailed instruction information output [pysrc/gen_inst_list.py:89-111]()

Sources: [examples/xed.c:221-322](), [examples/xed-examples-util.h:68-116](), [pysrc/gen_inst_list.py:47-156](), [pysrc/gen_dump.py:38-49](), [pysrc/gen_newer_inst_list.py:41-91]()

## Integration with XED Runtime

The tools demonstrate proper usage of XED's runtime APIs and serve as reference implementations for common operations. They showcase the integration between different XED subsystems:

```mermaid
graph LR
    subgraph "Tool Layer"
        CLI["Command Line Tools"]
        EXAMPLES["Example Programs"]
    end
    
    subgraph "Utility Layer"
        UTIL_FUNC["Utility Functions<br/>xed-examples-util"]
        PARSE_LIB["Parser Library<br/>xed-asmparse"]
    end
    
    subgraph "XED Runtime APIs"
        DECODE_API["xed_decode()"]
        ENCODE_API["xed_encode()"]
        FORMAT_API["xed_format_generic()"]
        TABLES_API["xed_tables_init()"]
    end
    
    CLI --> UTIL_FUNC
    EXAMPLES --> UTIL_FUNC
    EXAMPLES --> PARSE_LIB
    
    UTIL_FUNC --> DECODE_API
    UTIL_FUNC --> FORMAT_API
    UTIL_FUNC --> TABLES_API
    
    PARSE_LIB --> ENCODE_API
    PARSE_LIB --> TABLES_API
```

The tools also demonstrate proper initialization and configuration:
- `xed_tables_init()` - Initialize XED's internal tables [examples/xed.c:768]()
- `init_xedd()` - Configure decoder state [examples/xed-examples-util.c:329-363]()
- `xed_format_set_options()` - Set formatting preferences [examples/xed.c:779]()

Sources: [examples/xed.c:768-828](), [examples/xed-examples-util.c:150-174](), [examples/xed-asmparse-main.c:1035-1036]()

---

# Page: XED Command-Line Tool

# XED Command-Line Tool

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/xed-nops.txt](datafiles/xed-nops.txt)
- [examples/xed-examples-util.c](examples/xed-examples-util.c)
- [examples/xed-examples-util.h](examples/xed-examples-util.h)
- [examples/xed.c](examples/xed.c)
- [src/common/xed-version.c](src/common/xed-version.c)

</details>



The XED command-line tool (`xed`) serves as the primary interface to the XED (x86 Encoder Decoder) library, providing functionality for decoding, encoding, and disassembling x86 instructions from various input sources. It's implemented in [examples/xed.c]() and demonstrates the capabilities of the XED library.

For information about the underlying XED runtime APIs, see [Runtime APIs](#5). For details about encoding and decoding examples, see [Example Programs](#6.2).

## Purpose and Capabilities

The XED command-line tool is a comprehensive disassembler and instruction analysis utility that demonstrates most of XED's capabilities. It processes instructions from multiple input formats, performs encoding and decoding operations, and outputs results in various formats suitable for analysis, debugging, and reverse engineering.

### Core Functionality

The tool supports several primary modes of operation:

| Mode | Description | Key Arguments |
|------|-------------|---------------|
| **Disassembly** | Decode and disassemble binary files | `-i`, `-ir`, `-ih` |
| **Instruction Decoding** | Decode hex byte sequences | `-d` |
| **Instruction Encoding** | Encode assembly text to bytes | `-e` |
| **Round-trip Testing** | Decode then re-encode instructions | `-de`, `-ide` |
| **Batch Assembly** | Assemble instruction files | `-ie` |
| **Filter Mode** | Process stdin with prefix matching | `-F` |

Sources: [examples/xed.c:221-322]()

## Command-Line Interface Architecture

The XED tool uses an argument parsing system that configures a central `xed_disas_info_t` structure containing all processing parameters. The main execution flow is implemented in the `main()` function in [examples/xed.c]().

### Main Program Flow

```mermaid
flowchart TD
    A["main() in xed.c"] --> B["Argument Parsing Loop (i=1 to argc)"]
    B --> C["xed_disas_info_t Configuration"]
    C --> D["xed_tables_init()"]
    D --> E{"Input Mode Selection"}
    
    E --> F["File Disassembly"]
    E --> G["Hex String Decode"] 
    E --> H["Assembly Encode"]
    E --> I["Filter Mode"]
    E --> J["Decode/Encode Test"]
    
    F --> K["xed_disas_elf()"]
    F --> L["xed_disas_macho()"] 
    F --> M["xed_disas_pecoff()"]
    F --> N["xed_disas_raw()"]
    F --> O["xed_disas_hex()"]
    
    G --> P["disas_decode()"]
    H --> Q["disas_encode()"]
    I --> R["disas_filter()"]
    J --> S["disas_decode_encode()"]
    
    K --> T["Output Formatting"]
    L --> T
    M --> T
    N --> T
    O --> T
    P --> T
    Q --> T
    R --> T
    S --> T
```

Sources: [examples/xed.c:380-953](), [examples/xed-examples-util.h:68-116]()

## Input Processing Workflow

The tool handles multiple input formats through a unified processing pipeline. The input processing is primarily handled by functions in [examples/xed.c]() and [examples/xed-examples-util.c]().

### Input Processing Pipeline

```mermaid
flowchart LR
    subgraph "Input Sources"
        A["Binary Files<br/>ELF/MACHO/PECOFF"]
        B["Raw Binary Files (-ir)"]
        C["Hex Text Files (-ih)"] 
        D["Command Line<br/>Hex Strings (-d)"]
        E["Assembly Text (-e)"]
        F["stdin Filter (-F)"]
    end
    
    subgraph "Input Processing"
        G["xed_map_region()"]
        H["xed_convert_ascii_to_hex()"]
        I["parse_encode_request()"]
        J["disas_filter()"]
    end
    
    subgraph "Core Operations"
        K["xed_decode()"]
        L["xed_encode()"]
        M["xed_disas_test()"]
    end
    
    subgraph "Output Generation"
        N["disassemble()"]
        O["xed_format_generic()"]
        P["XML/Text Output"]
    end
    
    A --> G
    B --> G
    C --> H
    D --> H
    E --> I
    F --> J
    
    G --> M
    H --> K
    I --> L
    J --> K
    
    K --> N
    L --> P
    M --> N
    
    N --> O
    O --> P
```

Sources: [examples/xed.c:484-934](), [examples/xed-examples-util.c:440-525]()

## Configuration and State Management

The tool's behavior is controlled through the `xed_disas_info_t` structure defined in [examples/xed-examples-util.h:68-116](), which centralizes all configuration parameters. This structure is initialized in `xed_disas_info_init()` and populated during argument parsing in `main()`.

### Key Configuration Parameters

| Parameter | Purpose | Command Line Options |
|-----------|---------|---------------------|
| `dstate` | Machine state (mode, address width) | `-16`, `-32`, `-64`, `-r` |
| `chip` | Target processor validation | `-chip-check` |
| `format_options` | Output formatting control | `-I`, `-A`, `-xml`, `-uc` |
| `addr_start/addr_end` | Address range limits | `-as`, `-ae` |
| `resync` | Symbol-based resynchronization | `-no-resync` |
| `operands[]` | Custom operand values | `-set` |

### Configuration Flow

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["Argument Parser in main()"]
    B --> C["xed_disas_info_t Structure"]
    
    subgraph "Configuration Categories"
        D["Machine State<br/>xed_state_t dstate"]
        E["Input Control<br/>input_file_name, addr_start, addr_end"]
        F["Output Format<br/>xed_format_options_t format_options"]
        G["Processing Options<br/>chip, operands[], operands_value[]"]
    end
    
    C --> D
    C --> E
    C --> F
    C --> G
    
    D --> H["init_xedd()"]
    E --> I["File Processing"]
    F --> J["disassemble()"]
    G --> K["xed_decode()/xed_encode()"]
```

Sources: [examples/xed.c:788-828](), [examples/xed-examples-util.h:68-116](), [examples/xed-examples-util.c:150-153]()

## Decoding and Disassembly Pipeline

The core decoding workflow demonstrates XED's instruction processing capabilities. The main decoding functions are implemented in [examples/xed-examples-util.c]().

### Instruction Decoding Flow

```mermaid
flowchart TD
    A["Input Bytes"] --> B["init_xedd() - Initialize xed_decoded_inst_t"]
    B --> C["decode_internal() - Call xed_decode()"]
    C --> D{"Decode Success?"}
    
    D -->|Yes| E["xed_decoded_inst_t populated"]
    D -->|No| F["xed_decode_error()"]
    
    E --> G["disassemble()"]
    G --> H["xed_format_generic()"]
    H --> I["Output Formatting"]
    
    E --> J["print_attributes() - Show instruction attributes"]
    E --> K["xed_stats_update() - Performance Stats"]
    E --> L["Chip Validation - Check if valid for target chip"]
    
    subgraph "Output Options"
        M["Intel Syntax (global_syntax = XED_SYNTAX_INTEL)"]
        N["AT&T Syntax (global_syntax = XED_SYNTAX_ATT)"] 
        O["XML Format (di->xml_format = 1)"]
        P["Raw Hex (xed_print_hex_line())"]
    end
    
    I --> M
    I --> N
    I --> O
    I --> P
```

Sources: [examples/xed-examples-util.c:313-326](), [examples/xed-examples-util.c:628-692](), [examples/xed-examples-util.c:1070-1121]()

## Encoding and Assembly Processing

The tool provides comprehensive encoding capabilities for generating instruction bytes from assembly text. The encoding functionality is implemented in [examples/xed.c]() with the main encoding functions being `disas_encode()` and `xed_assemble()`.

### Instruction Encoding Flow

```mermaid
flowchart TD
    A["Assembly Text (-e option)"] --> B["parse_encode_request() - Parse assembly syntax"]
    B --> C["xed_encoder_request_t - Encoding request structure"]
    C --> D["xed3_set_generic_operand() - Set custom operands"]
    D --> E["xed_encode() - Encode instruction"]
    E --> F{"Encode Success?"}
    
    F -->|Yes| G["Instruction Bytes in array[]"]
    F -->|No| H["Error Reporting - xed_error_enum_t2str()"]
    
    G --> I["xed_print_hex_line() - Hex Output"]
    G --> J["xed_print_intel_asm_emit() - Intel ASM Emit"]
    G --> K["xed_print_bytes_pseudo_op() - Pseudo-op Format"]
    
    subgraph "Assembly File Processing (-ie option)"
        L["xed_assemble() - Process assembly file"]
        M["fgets() - Line-by-line Processing"]
        N["no_comments() - Comment Stripping"]
        O["printf() - Batch Output"]
    end
    
    A --> L
    L --> M
    M --> N
    N --> B
```

Sources: [examples/xed.c:106-149](), [examples/xed.c:163-213]()

## File Format Support

The tool supports multiple binary file formats through format-specific disassembly modules. These modules are referenced in [examples/xed.c:919-927]() and implemented in separate utility files.

### Supported Formats

| Format | Platform | Module | Key Features |
|--------|----------|--------|--------------|
| **ELF** | Linux | `xed_disas_elf()` | Section targeting, symbol tables |
| **MACHO** | macOS | `xed_disas_macho()` | Universal binaries, segments |
| **PECOFF** | Windows | `xed_disas_pecoff()` | DLL support, imports/exports |
| **Raw Binary** | All | `xed_disas_raw()` | Pure instruction bytes |
| **Hex Text** | All | `xed_disas_hex()` | ASCII hex representation |

### File Format Processing

```mermaid
flowchart TD
    A["Input File (-i option)"] --> B{"File Format Detection"}
    
    B -->|ELF| C["xed_disas_elf()"]
    B -->|MACHO| D["xed_disas_macho()"]
    B -->|PECOFF| E["xed_disas_pecoff()"]
    
    A -->|"-ir" option| F["xed_disas_raw()"]
    A -->|"-ih" option| G["xed_disas_hex()"]
    
    C --> H["xed_disas_test() - Core disassembly function"]
    D --> H
    E --> H
    F --> H
    G --> H
    
    H --> I["xed_decode() - Decode instructions"]
    I --> J["disassemble() - Format output"]
    J --> K["Output to stdout"]
```

Sources: [examples/xed.c:919-927](), [examples/xed-examples-util.c:1164-1208]()

## Advanced Features

### Symbol Resolution and Filtering

The tool supports symbol-based analysis and filtering capabilities. This functionality is particularly useful for analyzing binaries with symbol information.

```mermaid
flowchart LR
    A["Symbol Table<br/>-S option"] --> B["xed_read_nm_symtab()"]
    B --> C["Runtime Address<br/>Resolution via di->symfn"]
    C --> D["disas_filter() - Process stdin with prefix"]
    
    E["Prefix Matching<br/>-F option"] --> D
    F["stdin Input"] --> D
    
    D --> G["Pattern Matching"]
    G --> H["Selective Processing"]
    H --> I["Filtered Output"]
```

### Performance Analysis

The tool includes comprehensive performance measurement and histogram generation through the `xed_stats_t` structure defined in [examples/xed-examples-util.c:57-72]():

```mermaid
flowchart TD
    A["Instruction Processing"] --> B["xed_get_time() - Get start time"]
    B --> C["xed_decode() or xed_encode()"]
    C --> D["xed_get_time() - Get end time"]
    D --> E["xed_stats_update() - Update statistics"]
    
    E --> F["total_time - Accumulate time"]
    E --> G["total_insts - Count instructions"]
    E --> H["update_histogram() - Update timing histogram"]
    
    subgraph "Performance Reporting"
        I["xed_print_decode_stats()"]
        J["xed_print_encode_stats()"]
        K["dump_histo() - Print histogram"]
    end
    
    F --> I
    G --> I
    H --> K
    K --> I
```

Key performance features include:
- Instruction decode timing with `xed_get_time()`
- Performance statistics via `xed_stats_t` structures  
- Histogram generation for decode time analysis
- Chip-specific validation and error counting

Sources: [examples/xed-examples-util.c:57-144](), [examples/xed-examples-util.c:395-435](), [examples/xed.c:831-836]()

## Implementation Architecture

The command-line tool is built on several key components:

### Core Modules

| Module | Purpose | Key Functions |
|--------|---------|---------------|
| **xed.c** | Main program logic | `main()`, argument parsing |
| **xed-examples-util.c** | Common utilities | `disas_decode_binary()`, `xed_disas_test()` |
| **xed-disas-*.c** | Format-specific handlers | File format parsing |
| **xed-enc-lang.c** | Assembly parsing | `parse_encode_request()` |

### Error Handling and Diagnostics

The tool provides comprehensive error reporting and diagnostic capabilities:

- Detailed decode error messages with context
- Chip compatibility validation  
- Symbol-based resynchronization for corrupted streams
- Performance profiling and statistics collection

Sources: [examples/xed-examples-util.c:579-595](), [examples/xed.c:735-738]()

---

# Page: Example Programs

# Example Programs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [datafiles/avx512f/avx512-operand-widths.txt](datafiles/avx512f/avx512-operand-widths.txt)
- [datafiles/xed-fields.txt](datafiles/xed-fields.txt)
- [datafiles/xed-operand-width.txt](datafiles/xed-operand-width.txt)
- [docsrc/Doxyfile](docsrc/Doxyfile)
- [include/public/xed/xed-decoded-inst-api.h](include/public/xed/xed-decoded-inst-api.h)
- [include/public/xed/xed-encode-check.h](include/public/xed/xed-encode-check.h)
- [include/public/xed/xed-encoder-hl.h](include/public/xed/xed-encoder-hl.h)
- [include/public/xed/xed-immdis.h](include/public/xed/xed-immdis.h)
- [misc/API.NAMES.txt](misc/API.NAMES.txt)
- [src/common/xed-immdis.c](src/common/xed-immdis.c)
- [src/common/xed-operand-values-interface.c](src/common/xed-operand-values-interface.c)
- [src/dec/xed-decoded-inst.c](src/dec/xed-decoded-inst.c)
- [src/encdec/xed-enc-dec.c](src/encdec/xed-enc-dec.c)

</details>



This section covers the example programs provided with XED that demonstrate various aspects of instruction encoding, decoding, assembly parsing, and instruction manipulation. These examples serve as practical references for developers integrating XED into their applications.

For information about the XED command-line tool, see [XED Command-Line Tool](#6.1). For Python analysis tools, see [Analysis and Generation Tools](#6.3).

## Overview of Example Categories

XED provides several categories of example programs, each demonstrating different aspects of the library:

```mermaid
graph TD
    Examples["Example Programs"] --> Assembly["Assembly Parsing<br/>xed-asmparse-main.c"]
    Examples --> Decoding["Comprehensive Decoding<br/>xed-ex1.c"]
    Examples --> FastEnc["Fast Encoding (ENC2)<br/>xed-enc2-*.c"]
    Examples --> Patching["Instruction Patching<br/>xed-ex9-patch.c"]
    
    Assembly --> ASMParser["xed-asmparse.c<br/>Assembly Parser Library"]
    Decoding --> DecodeAPIs["Decoder APIs<br/>Metadata Extraction"]
    FastEnc --> ENC2APIs["xed_enc_*_functions<br/>High Performance"]
    Patching --> PatchAPIs["xed_patch_*<br/>In-place Modification"]
    
    ASMParser --> EncReq["xed_encoder_request_t"]
    DecodeAPIs --> DecInst["xed_decoded_inst_t"]
    ENC2APIs --> ENC2Req["xed_enc2_req_t"]
    PatchAPIs --> DecInst
```

Sources: [examples/xed-asmparse-main.c:1-1076](), [examples/xed-ex1.c:1-1339](), [examples/xed-enc2-1.c:1-169](), [examples/xed-enc2-2.c:1-125](), [examples/xed-ex9-patch.c:1-171]()

## Assembly Parsing and Encoding

### Intel Assembly Parser (`xed-asmparse-main.c`)

The assembly parsing example demonstrates converting Intel assembly syntax to encoded instruction bytes. This example uses a sophisticated parser that handles the full complexity of x86 assembly syntax.

**Key Features:**
- Parses Intel assembly syntax including prefixes, operands, and decorators
- Supports multiple instruction modes (16-bit, 32-bit, 64-bit)
- Handles complex operand types including memory references, immediates, and registers
- Processes AVX-512 decorators like masking (`{k1}`) and broadcast (`{1to8}`)

**Usage Pattern:**
1. Parse command-line arguments for mode and assembly text
2. Tokenize assembly line using `asp_parse_line()`
3. Convert parsed structure to `xed_encoder_request_t`
4. Encode using `xed_encode()`

```mermaid
flowchart TD
    Input["Assembly Text<br/>'add rax, [rbx+8]'"] --> Parse["asp_parse_line()<br/>xed_enc_line_parsed_t"]
    Parse --> Convert["encode_with_xed()<br/>xed_encoder_request_t"]
    Convert --> Encode["xed_encode()<br/>Instruction bytes"]
    
    Parse --> Prefixes["process_prefixes()<br/>REP, LOCK, etc."]
    Parse --> Operands["process_operand()<br/>Registers, Memory, Immediates"]
    Parse --> Decorators["process_other_decorator()<br/>AVX-512 masks, broadcast"]
    
    Prefixes --> Convert
    Operands --> Convert
    Decorators --> Convert
```

Sources: [examples/xed-asmparse-main.c:904-969](), [examples/xed-asmparse.c:58-1012]()

### Assembly Parser Library (`xed-asmparse.c`)

The assembly parser provides a complete Intel syntax parser with support for:

**Operand Types:**
- **Registers**: `XED_REG_*` enumeration handling
- **Memory References**: SIB parsing with base/index/scale/displacement
- **Immediates**: Multiple bases (decimal, hex, binary, octal)
- **Far Pointers**: Segment:offset notation
- **Decorators**: AVX-512 masking and broadcast specifiers

**Data Structures:**
- `xed_enc_line_parsed_t`: Complete parsed instruction
- `opnd_list_t`: Operand list with type discrimination
- `memparse_rec_t`: Memory operand components
- `slist_t`: String list for prefixes and decorators

Sources: [examples/xed-asmparse.c:1-1012](), [examples/xed-asmparse.h:24-102]()

## Comprehensive Decoding Example (`xed-ex1.c`)

This example demonstrates the full range of XED's decoding capabilities, serving as a reference for accessing instruction metadata.

**Decoding Features Demonstrated:**
- Basic instruction information (iclass, category, ISA set)
- Operand analysis (types, sizes, actions)
- Flag usage analysis
- Memory operand details
- AVX-512 vector properties
- CPUID feature requirements
- Encoding bit extraction (EVEX/VEX payloads)

```mermaid
graph TD
    Bytes["Instruction Bytes"] --> Decode["xed_decode()<br/>xed_decoded_inst_t"]
    
    Decode --> Basic["Basic Info<br/>print_misc()"]
    Decode --> Operands["Operand Analysis<br/>print_operands()"]
    Decode --> Memory["Memory Analysis<br/>print_memops()"]
    Decode --> Flags["Flag Analysis<br/>print_flags()"]
    Decode --> Encoding["Encoding Bits<br/>print_enc_bits()"]
    
    Basic --> ISASet["xed_decoded_inst_get_isa_set()"]
    Basic --> Category["xed_decoded_inst_get_category()"]
    Basic --> Attributes["xed_decoded_inst_get_attribute()"]
    
    Operands --> OpAction["xed_decoded_inst_operand_action()"]
    Operands --> OpLength["xed_decoded_inst_operand_length_bits()"]
    Operands --> OpElements["xed_decoded_inst_operand_elements()"]
    
    Memory --> MemBase["xed_decoded_inst_get_base_reg()"]
    Memory --> MemIndex["xed_decoded_inst_get_index_reg()"]
    Memory --> MemDisp["xed_decoded_inst_get_memory_displacement()"]
```

Sources: [examples/xed-ex1.c:36-649](), [examples/xed-ex1.c:650-1339](), [src/dec/xed-decoded-inst.c:30-1068]()

## Fast Encoding (ENC2) Examples

### Basic ENC2 Usage (`xed-enc2-1.c`)

The ENC2 interface provides high-performance encoding through instruction-specific functions generated for each instruction variant.

**Key Functions Demonstrated:**
- `xed_enc_lea_r64_m_bisd32_a64()`: LEA with base+index+scale+displacement
- `xed_enc_vpblendvb_x_x_x_x_128()`: AVX instruction with 4 XMM operands  
- `xed_enc_add_lock_m8_r8_b_a64()`: Memory operation with LOCK prefix

**ENC2 Request Structure:**
```c
xed_enc2_req_t request;
xed_enc2_req_t_init(&request, output_buffer);
xed_enc_lea_r64_m_bisd32_a64(&request, dest_reg, base_reg, index_reg, scale, disp32);
xed_uint32_t length = xed_enc2_encoded_length(&request);
```

Sources: [examples/xed-enc2-1.c:27-169](), [include/public/xed/xed-encode-check.h:19-31]()

### ENC2 with Error Checking (`xed-enc2-2.c`)

This example demonstrates the checked ENC2 interface which validates arguments at runtime.

**Error Handling Features:**
- `xed_enc2_set_error_handler()`: Custom error callback
- `xed_enc2_set_check_args()`: Enable/disable runtime checking
- Argument validation for register types and instruction constraints

```mermaid
flowchart TD
    Setup["xed_enc2_set_error_handler()<br/>Custom Error Handler"] --> CheckArgs["xed_enc2_set_check_args(1)<br/>Enable Validation"]
    CheckArgs --> CallEnc["xed_enc_*_chk()<br/>Checked Encoder Function"]
    CallEnc --> Validate["Runtime Argument<br/>Validation"]
    Validate -->|Valid| Encode["Generate Instruction<br/>Bytes"]
    Validate -->|Invalid| Error["Call Error Handler<br/>my_error_handler()"]
    Error --> Exit["exit(1)"]
```

Sources: [examples/xed-enc2-2.c:98-124](), [include/public/xed/xed-encode-check.h:19-31]()

## Instruction Patching (`xed-ex9-patch.c`)

The patching example demonstrates modifying encoded instructions in-place, useful for code generation and dynamic instrumentation.

**Patching Capabilities:**
- **Displacement Patching**: `xed_patch_disp()` for memory operand displacements
- **Branch Displacement**: `xed_patch_brdisp()` for branch targets
- **Immediate Values**: `xed_patch_imm0()` for immediate operands

**Patching Workflow:**
1. Decode original instruction with `xed_decode()`
2. Create patch value using appropriate `xed_*()` constructor
3. Apply patch with `xed_patch_*()` function
4. Verify patch success

```mermaid
sequenceDiagram
    participant Code as "Original Code"
    participant Decoder as "xed_decode()"
    participant Patcher as "xed_patch_*()"
    participant Modified as "Modified Code"
    
    Code->>Decoder: Instruction bytes
    Decoder->>Decoder: xed_decoded_inst_t
    Note over Patcher: Create patch value<br/>xed_disp(), xed_relbr(), etc.
    Decoder->>Patcher: xed_patch_disp(xedd, itext, disp)
    Patcher->>Modified: Updated instruction bytes
    Note over Modified: In-place modification<br/>preserves instruction length
```

Sources: [examples/xed-ex9-patch.c:30-171](), [src/encdec/xed-patch.c:23-85](), [src/encdec/xed-enc-dec.c:1-82]()

## Common Patterns and Utilities

### Initialization and Setup

Most examples follow a common initialization pattern:

```c
xed_tables_init();                          // Initialize XED tables
xed_state_zero(&dstate);                    // Initialize machine state
dstate.mmode = XED_MACHINE_MODE_LONG_64;    // Set 64-bit mode
```

### Error Handling

XED operations return `xed_error_enum_t` values that should be checked:

```c
xed_error_enum_t err = xed_decode(&xedd, itext, ilen);
if (err != XED_ERROR_NONE) {
    printf("ERROR: %s\n", xed_error_enum_t2str(err));
}
```

### Disassembly Output

Examples use `xed_format_generic()` for human-readable disassembly:

```c
xed_print_info_t pi;
xed_init_print_info(&pi);
pi.p = &xedd;
pi.buf = buffer;
pi.blen = buffer_len;
xed_format_generic(&pi);
```

Sources: [examples/xed-ex1.c:676-677](), [examples/xed-enc2-1.c:105-108](), [examples/xed-ex9-patch.c:1-171](), [include/public/xed/xed-decoded-inst-api.h:440-458]()

## Integration Guidelines

### API Selection

| Use Case | Recommended API | Example |
|----------|----------------|---------|
| Assembly parsing | `asp_parse_line()` + `xed_encode()` | `xed-asmparse-main.c` |
| High-performance encoding | ENC2 functions (`xed_enc_*`) | `xed-enc2-1.c` |
| General encoding | `xed_encoder_request_t` + `xed_encode()` | `xed-ex9-patch.c` |
| Instruction analysis | `xed_decode()` + accessor functions | `xed-ex1.c` |
| Code modification | `xed_patch_*()` functions | `xed-ex9-patch.c` |

### Performance Considerations

- **ENC2**: Fastest encoding, instruction-specific functions
- **Standard Encoding**: Flexible but slower, pattern-based
- **Assembly Parsing**: Most flexible input, highest overhead

Sources: [examples/xed-asmparse-main.c:1-1076](), [examples/xed-ex1.c:1-1339](), [examples/xed-enc2-1.c:1-169](), [examples/xed-enc2-2.c:1-125](), [examples/xed-ex9-patch.c:1-171]()

---

# Page: Analysis and Generation Tools

# Analysis and Generation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pysrc/gen_chip_list.py](pysrc/gen_chip_list.py)
- [pysrc/gen_cpuid.py](pysrc/gen_cpuid.py)
- [pysrc/gen_cpuid_per_chip.py](pysrc/gen_cpuid_per_chip.py)
- [pysrc/gen_dump.py](pysrc/gen_dump.py)
- [pysrc/gen_flags.py](pysrc/gen_flags.py)
- [pysrc/gen_inst_list.py](pysrc/gen_inst_list.py)
- [pysrc/gen_newer_inst_list.py](pysrc/gen_newer_inst_list.py)
- [pysrc/gen_operands.py](pysrc/gen_operands.py)
- [pysrc/gen_setup.py](pysrc/gen_setup.py)

</details>



This document covers the utility scripts and tools provided by XED for analyzing the instruction database, generating instruction lists, and performing comparative analysis between different chip models. These tools are primarily Python scripts located in the `pysrc` directory and are designed to help developers understand the XED instruction database structure, examine instruction properties, and analyze differences between processor generations.

For information about the main XED command-line tool, see [XED Command-Line Tool](#6.1). For information about example programs demonstrating XED APIs, see [Example Programs](#6.2).

## 1. Overview of Analysis Tools

XED provides a collection of Python-based analysis tools that operate on the instruction database generated during the build process. These tools help developers:

1. Examine instruction properties across different processor generations
2. Generate comprehensive instruction lists for specific chip models
3. Compare instruction sets between different processor generations
4. Analyze instruction operands, flags, and CPUID requirements

These tools are particularly useful for understanding the x86 instruction set architecture evolution and for identifying instruction support across different processor generations.

```mermaid
graph TD
    subgraph "XED Analysis Tools"
        INST_LIST["Instruction List Generator<br/>gen_inst_list.py"]
        CHIP_COMP["Chip Comparison Tool<br/>gen_newer_inst_list.py"]
        DUMP["Database Dumper<br/>gen_dump.py"]
        CHIP_LIST["Chip List Generator<br/>gen_chip_list.py"]
        CPUID["CPUID Analyzer<br/>gen_cpuid.py"]
        FLAGS["Flags Analyzer<br/>gen_flags.py"]
        OPERANDS["Operand Analyzer<br/>gen_operands.py"]
    end
    
    subgraph "XED Database"
        ISA_DB["ISA Definitions<br/>all-dec-instructions.txt"]
        CHIP_DB["Chip Models<br/>all-chip-models.txt"]
        STATE_DB["State Bits<br/>all-state.txt"]
        CPUID_DB["CPUID Info<br/>all-cpuid.txt"]
        WIDTH_DB["Operand Widths<br/>all-widths.txt"]
    end
    
    subgraph "Output Types"
        INST_LISTS["Instruction Lists"]
        DIFF_REPORTS["Difference Reports"]
        CPUID_REPORTS["CPUID Requirements"]
        FLAG_REPORTS["Flag Usage Reports"]
        OPERAND_REPORTS["Operand Statistics"]
    end
    
    ISA_DB --> INST_LIST
    CHIP_DB --> INST_LIST
    ISA_DB --> CHIP_COMP
    CHIP_DB --> CHIP_COMP
    ISA_DB --> DUMP
    ISA_DB --> CHIP_LIST
    CHIP_DB --> CHIP_LIST
    ISA_DB --> CPUID
    CPUID_DB --> CPUID
    ISA_DB --> FLAGS
    ISA_DB --> OPERANDS
    WIDTH_DB --> OPERANDS
    
    INST_LIST --> INST_LISTS
    CHIP_COMP --> DIFF_REPORTS
    DUMP --> INST_LISTS
    CHIP_LIST --> INST_LISTS
    CPUID --> CPUID_REPORTS
    FLAGS --> FLAG_REPORTS
    OPERANDS --> OPERAND_REPORTS
```

Sources: [pysrc/gen_inst_list.py](), [pysrc/gen_newer_inst_list.py](), [pysrc/gen_dump.py](), [pysrc/gen_chip_list.py](), [pysrc/gen_cpuid.py](), [pysrc/gen_flags.py](), [pysrc/gen_operands.py]()

## 2. Common Infrastructure

All analysis tools share a common infrastructure for accessing the XED database. The `gen_setup.py` module provides utilities for command-line argument parsing, file path resolution, and database loading.

### 2.1 Setup and Database Access

The `gen_setup.py` module provides a standardized way to:
- Parse command-line arguments
- Locate and validate database files
- Load the XED instruction database
- Access chip model information

Key functions include:
- `setup()`: Creates and configures an argument parser with standard options
- `read_db()`: Loads the XED instruction database from generated files
- `read_chips()`: Loads the chip model database

```mermaid
graph LR
    subgraph "Tool Script"
        MAIN["main()"]
        SETUP["setup()"]
        WORK["work(args)"]
    end
    
    subgraph "gen_setup.py"
        CREATE["create()"]
        PARSE["parse()"]
        MAKE_PATHS["make_paths()"]
        READ_DB["read_db()"]
        READ_CHIPS["read_chips()"]
    end
    
    subgraph "Database Readers"
        XED_READER["read_xed_db.xed_reader_t"]
        CHIP_READER["chipmodel.read_database()"]
    end
    
    MAIN --> SETUP
    SETUP --> CREATE
    SETUP --> PARSE
    PARSE --> MAKE_PATHS
    
    WORK --> READ_DB
    WORK --> READ_CHIPS
    
    READ_DB --> XED_READER
    READ_CHIPS --> CHIP_READER
```

Sources: [pysrc/gen_setup.py:35-84]()

## 3. Instruction List Generator

The `gen_inst_list.py` script is a powerful tool for generating detailed instruction lists for specific chip models. It can also compare instruction sets between two different chip models.

### 3.1 Features and Functionality

- Generates a comprehensive list of instructions supported by a specified chip
- Identifies undocumented instructions
- Compares instruction sets between two different chip models
- Provides detailed information about each instruction, including:
  - Instruction class
  - Explicit and implicit operands
  - Memory operations
  - ISA set
  - Vector length (for vector instructions)
  - Encoding space (legacy, VEX, EVEX)
  - Required prefixes
  - Opcode map and value
  - ModRM requirements
  - Mode restrictions

### 3.2 Usage Example

```
python pysrc/gen_inst_list.py obj/dgen --chip SKYLAKE
```

To compare two chips:

```
python pysrc/gen_inst_list.py obj/dgen --chip SKYLAKE --otherchip HASWELL
```

### 3.3 Output Format

When listing instructions for a single chip, the output includes a detailed table with the following columns:
- Instruction class
- Explicit operands
- Implicit operands
- Memory operations
- Public/undocumented status
- ISA set
- Vector length
- Encoding space
- Required prefixes
- Opcode map and value
- ModRM requirements
- REX.W bit requirements
- Mode restrictions

When comparing two chips, the output shows:
- Instructions present in the first chip but not in the second
- Instructions present in the second chip but not in the first
- Instructions common to both chips

Sources: [pysrc/gen_inst_list.py:20-175]()

## 4. Chip Comparison Tool

The `gen_newer_inst_list.py` script is specifically designed for comparing instruction sets between two different chip models, focusing on identifying differences.

### 4.1 Features and Functionality

- Compares instruction sets between a base chip and a new chip
- Identifies instructions present in the base chip but missing in the new chip
- Identifies instructions present in the new chip but missing in the base chip
- Provides information about each instruction's ISA set and encoding space

### 4.2 Usage Example

```
python pysrc/gen_newer_inst_list.py obj/dgen --basechip HASWELL --newchip SKYLAKE
```

### 4.3 Output Format

The output uses a simple format with "+" and "-" prefixes:
- Lines starting with "+" indicate instructions added in the new chip
- Lines starting with "-" indicate instructions removed in the new chip

Each line includes:
- Instruction class
- ISA set
- Encoding space (legacy, VEX, EVEX)
- Vector length (for vector instructions)

Sources: [pysrc/gen_newer_inst_list.py:20-109]()

## 5. Database Dumper

The `gen_dump.py` script provides a way to dump all fields for all instructions in the XED database, which is useful for detailed inspection of instruction properties.

### 5.1 Features and Functionality

- Dumps all fields for all instructions in the XED database
- Sorts instructions by instruction class
- Includes EOSZ (effective operand size) information

### 5.2 Usage Example

```
python pysrc/gen_dump.py obj/dgen
```

### 5.3 Output Format

The output includes all fields for each instruction, with each field on a separate line in the format:
```
field_name: field_value
```

Sources: [pysrc/gen_dump.py:21-56]()

## 6. Chip List Generator

The `gen_chip_list.py` script generates instruction counts for each chip model, categorized by instruction type.

### 6.1 Features and Functionality

- Counts instructions for each chip model
- Categorizes instructions by type (general, MMX, SSE, AVX, AVX-512)
- Identifies scalar variants of vector instructions
- Sorts chips by total instruction count

### 6.2 Usage Example

```
python pysrc/gen_chip_list.py obj/dgen
```

### 6.3 Output Format

The output includes a line for each chip with:
- Chip name
- Total instruction count
- Counts for each instruction category (general, MMX, SSE, AVX, AVX-512)
- Separate counts for scalar variants of each category

Sources: [pysrc/gen_chip_list.py:20-116]()

## 7. CPUID Analyzer

XED provides two CPUID analysis tools:

1. `gen_cpuid.py`: Generates a list of CPUID requirements for each instruction
2. `gen_cpuid_per_chip.py`: Generates CPUID information in JSON format, organized by chip and ISA set

### 7.1 gen_cpuid.py

#### 7.1.1 Features and Functionality

- Lists CPUID requirements for each instruction
- Groups instructions by encoding space (legacy, VEX, EVEX)
- For vector instructions, includes vector length information

#### 7.1.2 Usage Example

```
python pysrc/gen_cpuid.py obj/dgen
```

#### 7.1.3 Output Format

The output includes a line for each instruction with:
- Instruction class
- Encoding space (legacy, VEX, EVEX)
- Vector length (for vector instructions)
- CPUID requirements (comma-separated list)

Sources: [pysrc/gen_cpuid.py:20-55]()

### 7.2 gen_cpuid_per_chip.py

#### 7.2.1 Features and Functionality

- Generates CPUID information in JSON format
- Organizes information by chip, ISA set, and CPUID group
- Provides a structured representation of CPUID requirements

#### 7.2.2 Usage Example

```
python pysrc/gen_cpuid_per_chip.py obj/dgen
```

#### 7.2.3 Output Format

The output is a JSON structure with:
- Chip names as top-level keys
- ISA sets as second-level keys
- CPUID group kinds as third-level keys
- Lists of CPUID records as values

Sources: [pysrc/gen_cpuid_per_chip.py:20-58]()

## 8. Flags Analyzer

The `gen_flags.py` script generates a report of EFLAGS usage by instructions.

### 8.1 Features and Functionality

- Lists EFLAGS usage for each instruction
- Groups instructions by instruction class and ISA set
- Sorts output alphabetically

### 8.2 Usage Example

```
python pysrc/gen_flags.py obj/dgen
```

### 8.3 Output Format

The output includes a line for each instruction with:
- Instruction class
- ISA set
- EFLAGS usage (read, write, undefined)

Sources: [pysrc/gen_flags.py:20-64]()

## 9. Operand Analyzer

The `gen_operands.py` script analyzes operand usage across all instructions in the XED database.

### 9.1 Features and Functionality

- Counts occurrences of each operand type
- Normalizes register and memory operands
- Sorts output by frequency

### 9.2 Usage Example

```
python pysrc/gen_operands.py obj/dgen
```

### 9.3 Output Format

The output includes a line for each operand type with:
- Frequency count
- Operand type

Sources: [pysrc/gen_operands.py:20-61]()

## 10. Integration with Build System

The analysis tools are designed to work with the XED build system and operate on the generated database files. The typical workflow is:

1. Build XED to generate the instruction database
2. Run analysis tools on the generated database
3. Use the analysis results for development, documentation, or debugging

```mermaid
graph TD
    subgraph "Build Process"
        BUILD["XED Build System<br/>xed_mbuild.py"]
        GEN["Code Generation<br/>generator.py"]
        DB["Generated Database Files<br/>obj/dgen/"]
    end
    
    subgraph "Analysis Tools"
        SETUP["Common Setup<br/>gen_setup.py"]
        TOOLS["Analysis Tools<br/>gen_*.py"]
        RESULTS["Analysis Results"]
    end
    
    BUILD --> GEN
    GEN --> DB
    DB --> SETUP
    SETUP --> TOOLS
    TOOLS --> RESULTS
```

Sources: [pysrc/gen_setup.py:35-84]()

## 11. Summary

The XED analysis and generation tools provide a powerful set of utilities for examining the x86 instruction set architecture as represented in the XED database. These tools are valuable for:

- Understanding instruction support across different processor generations
- Identifying differences between processor models
- Analyzing instruction properties such as operands, flags, and CPUID requirements
- Generating comprehensive instruction lists for documentation or testing

The tools share a common infrastructure for accessing the XED database and provide various output formats for different analysis needs.

| Tool | Primary Purpose | Key Features |
|------|----------------|--------------|
| gen_inst_list.py | Generate detailed instruction lists | Comprehensive instruction details, chip comparison |
| gen_newer_inst_list.py | Compare instruction sets | Identify added/removed instructions between chips |
| gen_dump.py | Dump all instruction fields | Complete field listing for all instructions |
| gen_chip_list.py | Count instructions by chip and type | Categorized instruction counts |
| gen_cpuid.py | List CPUID requirements | CPUID requirements for each instruction |
| gen_cpuid_per_chip.py | Generate JSON CPUID data | Structured CPUID information by chip and ISA set |
| gen_flags.py | Analyze EFLAGS usage | EFLAGS read/write/undefined information |
| gen_operands.py | Analyze operand usage | Operand type frequency analysis |

These tools are primarily intended for XED developers and users who need to understand the detailed structure of the x86 instruction set as represented in XED.

---

# Page: Testing Framework

## Instruction Decode/Encode Test Coverage

The XED testing framework provides comprehensive coverage of x86 instruction decoding and encoding functionality. The following diagram illustrates the relationship between test cases and the core XED runtime components they validate:

```mermaid
graph TD
    subgraph "Test Framework Components"
        BulkTests["Bulk Tests"]
        UnitTests["Unit Tests"]
        ReferenceTests["Reference Tests"]
    end
    
    subgraph "XED Runtime Components"
        ILD["Instruction Length Decoder<br/>xed_ild.c"]
        Decoder["Full Decoder<br/>xed-decoded-inst.c"]
        Encoder["Generic Encoder<br/>xed-encode.c"]
        ENC2["ENC2 Fast Encoder<br/>xed-encode-direct.c"]
        Disasm["Disassembler<br/>xed-disas.c"]
    end
    
    BulkTests --> |"Decode Tests"| ILD
    BulkTests --> |"Decode Tests"| Decoder
    BulkTests --> |"Encode Tests"| Encoder
    BulkTests --> |"Encode Tests"| ENC2
    
    UnitTests --> |"Specific Instruction Tests"| Decoder
    UnitTests --> |"Specific Instruction Tests"| Encoder
    UnitTests --> |"Disassembly Validation"| Disasm
    
    ReferenceTests --> |"Round-trip Validation"| Decoder
    ReferenceTests --> |"Round-trip Validation"| Encoder
    
    ILD --> Decoder
    Decoder --> Disasm
    Encoder --> ENC2
```

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00106/stdout.reference:1-20](), [tests/tests-base/test-00452/stdout.reference:1-6]()

## Test Case Structure and Implementation

The XED test cases follow a consistent structure that maps directly to the code entities being tested. The following diagram illustrates how test cases relate to specific XED data structures and functions:

```mermaid
graph LR
    subgraph "Test Case Structure"
        TestInput["Test Input<br/>Hex bytes or assembly"]
        TestCommand["Test Command<br/>xed -d/-e/-de options"]
        RefOutput["Reference Output<br/>stdout.reference"]
    end
    
    subgraph "XED Data Structures"
        XedDecode["xed_decoded_inst_t<br/>Instruction representation"]
        XedOperands["xed_operand_values_t<br/>Operand storage"]
        XedEncode["xed_encoder_request_t<br/>Encoding request"]
    end
    
    subgraph "XED Functions"
        DecodeFunc["xed_decode()<br/>Main decode function"]
        EncodeFunc["xed_encode()<br/>Main encode function"]
        DisasmFunc["xed_format_context()<br/>Disassembly formatter"]
    end
    
    TestInput --> |"Input to"| TestCommand
    TestCommand --> |"Executes"| DecodeFunc
    TestCommand --> |"Executes"| EncodeFunc
    TestCommand --> |"Executes"| DisasmFunc
    
    DecodeFunc --> |"Populates"| XedDecode
    XedDecode --> |"Contains"| XedOperands
    EncodeFunc --> |"Consumes"| XedEncode
    
    XedDecode --> |"Validated against"| RefOutput
    XedOperands --> |"Validated against"| RefOutput
    XedEncode --> |"Validated against"| RefOutput
    
    DisasmFunc --> |"Output compared to"| RefOutput
```

Sources: [tests/tests-base/test-00149/stdout.reference:1-31](), [tests/tests-base/test-00166/stdout.reference:1-31](), [tests/tests-base/test-00255/stdout.reference:1-31](), [tests/tests-base/test-00256/stdout.reference:1-31]()
# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/tests-base/test-00010/stdout.reference](tests/tests-base/test-00010/stdout.reference)
- [tests/tests-base/test-00105/stdout.reference](tests/tests-base/test-00105/stdout.reference)
- [tests/tests-base/test-00106/stdout.reference](tests/tests-base/test-00106/stdout.reference)
- [tests/tests-base/test-00149/stdout.reference](tests/tests-base/test-00149/stdout.reference)
- [tests/tests-base/test-00150/stdout.reference](tests/tests-base/test-00150/stdout.reference)
- [tests/tests-base/test-00166/stdout.reference](tests/tests-base/test-00166/stdout.reference)
- [tests/tests-base/test-00179/stdout.reference](tests/tests-base/test-00179/stdout.reference)
- [tests/tests-base/test-00253/stdout.reference](tests/tests-base/test-00253/stdout.reference)
- [tests/tests-base/test-00254/stdout.reference](tests/tests-base/test-00254/stdout.reference)
- [tests/tests-base/test-00255/stdout.reference](tests/tests-base/test-00255/stdout.reference)
- [tests/tests-base/test-00256/stdout.reference](tests/tests-base/test-00256/stdout.reference)
- [tests/tests-base/test-00452/stdout.reference](tests/tests-base/test-00452/stdout.reference)

</details>



The XED Testing Framework provides comprehensive validation of instruction encoding, decoding, and disassembly functionality across all supported x86 instruction sets and architectures. This framework ensures correctness of the generated runtime libraries and tools through automated test execution and result verification.

For information about the build system that orchestrates test execution, see [Build System](#2). For details about the example programs used in testing, see [Tools and Examples](#6).

## Test Organization Structure

The XED testing framework is organized into multiple layers, each serving different validation purposes:

```mermaid
graph TB
    subgraph "Test Categories"
        BulkTests["bulk-tests/"]
        BaseTests["tests-base/"]
        ExtTests["tests-ext/"]
    end
    
    subgraph "Bulk Test Types"
        NewTests["new-tests.txt"]
        AVX512Tests["avx512x-bulk-tests.txt"]
        OtherBulk["*.txt files"]
    end
    
    subgraph "Individual Tests"
        TestDirs["test-NNNNN/"]
        RefFiles["stdout.reference"]
        InputFiles["input files"]
    end
    
    subgraph "Test Execution Tools"
        XedTool["BUILDDIR/xed"]
        ExampleProgs["xed-ex* programs"]
        Asmparse["xed-asmparse"]
    end
    
    BulkTests --> NewTests
    BulkTests --> AVX512Tests
    BulkTests --> OtherBulk
    
    BaseTests --> TestDirs
    TestDirs --> RefFiles
    TestDirs --> InputFiles
    
    NewTests --> XedTool
    AVX512Tests --> XedTool
    TestDirs --> ExampleProgs
    TestDirs --> Asmparse
```

**Test Directory Structure**

Sources: [tests/bulk-tests/new-tests.txt:1-106](), [tests/bulk-tests/avx512x-bulk-tests.txt:1-47](), [tests/tests-base/test-00010/stdout.reference:1-16]()

## Test Categories and Types

### Bulk Tests

Bulk tests validate large sets of instructions using parameterized test commands. These tests are defined in text files with specific syntax patterns:

| Test Type | Description | Example Command |
|-----------|-------------|-----------------|
| `DEC` | Decode-only tests | `BUILDDIR/xed -d 0fbc00` |
| `ENC` | Encode-only tests | `BUILDDIR/xed -e PUSH RBP` |
| `DEC ENC` | Round-trip encode/decode | `BUILDDIR/xed -de f2480f38f1fa` |
| `AVX` | AVX instruction tests | `BUILDDIR/xed -d C4E2B192` |
| `AVX512X` | AVX-512 specific tests | `BUILDDIR/xed -64 -d 62F1742958DA` |

**Bulk Test Command Format:**
```
<TEST_TYPE> [<TAGS>] ; <COMMAND_LINE>
```

Sources: [tests/bulk-tests/new-tests.txt:18-105](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47]()

### Individual Unit Tests

Individual tests validate specific functionality with precise input/output verification:

```mermaid
graph LR
    TestInput["test-NNNNN/"] --> TestExec["Test Execution"]
    TestExec --> ActualOutput["Actual Output"]
    RefOutput["stdout.reference"] --> Compare["Output Comparison"]
    ActualOutput --> Compare
    Compare --> Result["Pass/Fail"]
```

**Test Structure Example:**
- `tests/tests-base/test-00010/` - Test directory
- `stdout.reference` - Expected output file
- Input provided via command line arguments

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00106/stdout.reference:1-20]()

## Test Execution Framework

### Integration with Build System

The testing framework integrates with the XED build system through `xed_mbuild.py`:

```mermaid
flowchart TD
    BuildSystem["xed_mbuild.py"] --> TestPrep["Test Preparation"]
    TestPrep --> BulkExec["Bulk Test Execution"]
    TestPrep --> UnitExec["Unit Test Execution"]
    
    BulkExec --> XedTool["xed command-line tool"]
    BulkExec --> ExampleTools["xed-ex* examples"]
    
    UnitExec --> IndividualTests["Individual test cases"]
    
    XedTool --> DecodeTests["Decode Validation"]
    XedTool --> EncodeTests["Encode Validation"]
    XedTool --> ChipTests["Chip-specific Tests"]
    
    ExampleTools --> FunctionalTests["Functional API Tests"]
    
    subgraph "Test Tools"
        XedMain["BUILDDIR/xed"]
        XedEx1["xed-ex1"]
        XedEx3["xed-ex3"] 
        XedAsmparse["xed-asmparse"]
        XedCpuid["xed-ex-cpuid"]
    end
    
    DecodeTests --> XedMain
    EncodeTests --> XedMain
    FunctionalTests --> XedEx1
    FunctionalTests --> XedEx3
    FunctionalTests --> XedAsmparse
    ChipTests --> XedCpuid
```

**Test Command Categories:**

| Tool | Purpose | Test Types |
|------|---------|------------|
| `xed` | Main disassembler/encoder | Decode, encode, round-trip |
| `xed-ex1` | Basic decode examples | Simple decode validation |
| `xed-ex3` | Encode examples | Encoding API validation |
| `xed-asmparse` | Assembly parsing | Assembly syntax validation |
| `xed-ex-cpuid` | CPUID validation | Feature set testing |

Sources: [tests/bulk-tests/new-tests.txt:78-82](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [xed_mbuild.py:1-100]()

## Test Command Syntax and Options

### XED Tool Test Commands

The primary test tool supports various modes and options:

**Architecture and Mode Selection:**
```bash
BUILDDIR/xed -64    # 64-bit mode
BUILDDIR/xed -32    # 32-bit mode  
BUILDDIR/xed -16    # 16-bit mode
BUILDDIR/xed -r     # Real mode
```

**Decode Operations:**
```bash
BUILDDIR/xed -d <hex_bytes>           # Basic decode
BUILDDIR/xed -chip-check <CHIP> -d <hex>  # Chip-specific decode
```

**Encode Operations:**
```bash
BUILDDIR/xed -e <mnemonic> <operands>     # Basic encode
BUILDDIR/xed -64 -e <instruction>         # 64-bit encode
```

**Round-trip Testing:**
```bash
BUILDDIR/xed -de <hex_bytes>          # Decode then encode
```

**Feature Control:**
```bash
BUILDDIR/xed -set <FEATURE> 1 -d <hex>    # Enable feature
BUILDDIR/xed -set NO_VEX 1 -d <hex>       # Disable VEX
BUILDDIR/xed -set NO_EVEX 1 -d <hex>      # Disable EVEX
```

Sources: [tests/bulk-tests/new-tests.txt:18-105](), [tests/bulk-tests/avx512x-bulk-tests.txt:25-47]()

## Test Categories by Instruction Set

### Base Instruction Tests

Tests for fundamental x86 instructions and addressing modes:

```mermaid
graph TD
    BaseTests["Base Instruction Tests"] --> DecodeBasic["Basic Decode Tests"]
    BaseTests --> EncodeBasic["Basic Encode Tests"]
    BaseTests --> RoundTrip["Round-trip Tests"]
    
    DecodeBasic --> Legacy["Legacy Instructions"]
    DecodeBasic --> ModRM["ModR/M Variants"]
    DecodeBasic --> Prefixes["Prefix Combinations"]
    
    EncodeBasic --> Mnemonics["Mnemonic Parsing"]
    EncodeBasic --> Operands["Operand Encoding"]
    EncodeBasic --> Sizes["Size Variants"]
    
    RoundTrip --> Consistency["Encode/Decode Consistency"]
    RoundTrip --> Identical["Identical Re-encoding"]
```

Sources: [tests/bulk-tests/new-tests.txt:88-93](), [tests/tests-base/test-00010/stdout.reference:14-15]()

### Vector Instruction Tests

Specialized tests for SIMD and vector instructions:

**AVX/VEX Tests:**
- VEX prefix handling
- Vector length validation
- Broadcast operations
- Masking support

**AVX-512/EVEX Tests:**
- EVEX prefix validation
- 512-bit vector operations  
- Mask register operations
- Embedded rounding

Sources: [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [tests/bulk-tests/new-tests.txt:36-53]()

## Test Result Validation

### Reference Output Format

Individual tests validate against reference output files containing:

```
#XED version: [v13.0.0-19-g53710a81]
<hex_instruction>
<instruction_details>
<operand_information>
<memory_operand_details>
<attribute_information>
YDIS: <disassembly_string>
ICLASS: <instruction_class>
CATEGORY: <instruction_category>
EXTENSION: <isa_extension>
IFORM: <instruction_form>
ISA_SET: <instruction_set>
ATTRIBUTES: <instruction_attributes>
SHORT: <short_disassembly>
Encodable! <re_encoded_hex>
Identical re-encoding
```

**Key Validation Points:**
- Instruction decoding accuracy
- Operand parsing correctness
- Memory addressing validation
- Attribute extraction
- Round-trip encoding consistency

Sources: [tests/tests-base/test-00010/stdout.reference:1-16](), [tests/tests-base/test-00105/stdout.reference:1-20](), [tests/tests-base/test-00149/stdout.reference:1-31]()

## Test Organization by Feature

### Chip-Specific Testing

Tests validate instruction availability and behavior across different processor generations:

| Chip Family | Test Focus | Example Command |
|-------------|------------|-----------------|
| `QUARK` | Embedded subset | `-chip-check QUARK -d F2E100` |
| `PENTIUM` | Basic x86 | `-chip-check PENTIUM -d E100` |
| `HASWELL` | AVX2 features | `-chip-check HASWELL -d f30fbc00` |
| `SKYLAKE_SERVER` | AVX-512 | `-chip-check SKYLAKE_SERVER -d 66 0fae 30` |

### Extension-Specific Testing

Tests organized by instruction set extensions:

```mermaid
graph LR
    Extensions["ISA Extensions"] --> SSE["SSE/SSE2/SSE3/SSE4"]
    Extensions --> AVX["AVX/AVX2"]
    Extensions --> AVX512["AVX-512 variants"]
    Extensions --> Specialized["Specialized Extensions"]
    
    SSE --> SseTests["SSE decode/encode tests"]
    AVX --> AvxTests["VEX prefix tests"]
    AVX512 --> Avx512Tests["EVEX prefix tests"]
    
    Specialized --> BMI["BMI/BMI2"]
    Specialized --> Monitor["MONITOR/MWAIT"]
    Specialized --> CET["CET instructions"]
    Specialized --> APX["APX extensions"]
```

Sources: [tests/bulk-tests/new-tests.txt:19-28](), [tests/bulk-tests/avx512x-bulk-tests.txt:18-47](), [tests/tests-base/test-00254/stdout.reference:1-27](), [tests/tests-base/test-00253/stdout.reference:1-27]()

## Integration with Build and Development Workflow

The testing framework integrates with the overall XED development process:

```mermaid
flowchart TB
    CodeChange["Code Changes"] --> BuildTrigger["Build Trigger"]
    BuildTrigger --> CodeGen["Code Generation"]
    CodeGen --> LibBuild["Library Build"]
    LibBuild --> TestExec["Test Execution"]
    
    TestExec --> BulkRun["Bulk Test Runner"]
    TestExec --> UnitRun["Unit Test Runner"]
    
    BulkRun --> Results["Test Results"]
    UnitRun --> Results
    
    Results --> Pass["All Pass"] 
    Results --> Fail["Test Failures"]
    
    Pass --> Success["Build Success"]
    Fail --> Analysis["Failure Analysis"]
    Analysis --> Debug["Debug/Fix"]
    Debug --> CodeChange
```

**Test Execution Phases:**
1. **Pre-test setup** - Build tools and libraries
2. **Bulk test execution** - Run parameterized test suites  
3. **Unit test validation** - Execute individual test cases
4. **Result aggregation** - Collect and report outcomes
5. **Failure analysis** - Debug test failures

Sources: [xed_mbuild.py:294-416](), [examples/xed_examples_mbuild.py:452-461](), [xed_build_common.py:1-558]()