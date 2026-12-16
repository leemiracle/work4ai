<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 2 Build System · fetched 2026-11-16 -->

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

