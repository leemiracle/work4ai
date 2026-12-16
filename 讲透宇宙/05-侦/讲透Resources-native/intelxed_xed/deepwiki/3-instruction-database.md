<!-- source: DeepWiki mcp.deepwiki.com · repo intelxed/xed · page 3 Instruction Database · fetched 2026-11-16 -->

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

