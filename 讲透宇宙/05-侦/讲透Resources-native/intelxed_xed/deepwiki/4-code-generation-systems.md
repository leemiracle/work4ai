<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 4 Code Generation Systems · fetched 2026-11-16 -->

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

