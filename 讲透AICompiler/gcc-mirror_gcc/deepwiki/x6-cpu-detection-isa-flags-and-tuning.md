<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page CPU Detection, ISA Flags, and Tuning · fetched 2026-11-17 -->

# CPU Detection, ISA Flags, and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/common/config/i386/cpuinfo.h](gcc/common/config/i386/cpuinfo.h)
- [gcc/common/config/i386/i386-common.cc](gcc/common/config/i386/i386-common.cc)
- [gcc/common/config/i386/i386-cpuinfo.h](gcc/common/config/i386/i386-cpuinfo.h)
- [gcc/common/config/i386/i386-isas.h](gcc/common/config/i386/i386-isas.h)
- [gcc/config/i386/acev1intrin.h](gcc/config/i386/acev1intrin.h)
- [gcc/config/i386/avx10v2auxintrin.h](gcc/config/i386/avx10v2auxintrin.h)
- [gcc/config/i386/cpuid.h](gcc/config/i386/cpuid.h)
- [gcc/config/i386/driver-i386.cc](gcc/config/i386/driver-i386.cc)
- [gcc/config/i386/i386-builtin-types.def](gcc/config/i386/i386-builtin-types.def)
- [gcc/config/i386/i386-builtin.def](gcc/config/i386/i386-builtin.def)
- [gcc/config/i386/i386-c.cc](gcc/config/i386/i386-c.cc)
- [gcc/config/i386/i386-expand.cc](gcc/config/i386/i386-expand.cc)
- [gcc/config/i386/i386-isa.def](gcc/config/i386/i386-isa.def)
- [gcc/config/i386/i386-options.cc](gcc/config/i386/i386-options.cc)
- [gcc/config/i386/i386-protos.h](gcc/config/i386/i386-protos.h)
- [gcc/config/i386/i386.cc](gcc/config/i386/i386.cc)
- [gcc/config/i386/i386.h](gcc/config/i386/i386.h)
- [gcc/config/i386/i386.md](gcc/config/i386/i386.md)
- [gcc/config/i386/i386.opt](gcc/config/i386/i386.opt)
- [gcc/config/i386/predicates.md](gcc/config/i386/predicates.md)
- [gcc/config/i386/sse.md](gcc/config/i386/sse.md)
- [gcc/config/i386/x86-tune-costs.h](gcc/config/i386/x86-tune-costs.h)
- [gcc/config/i386/x86-tune-sched.cc](gcc/config/i386/x86-tune-sched.cc)
- [gcc/config/i386/x86-tune.def](gcc/config/i386/x86-tune.def)
- [gcc/doc/tm.texi](gcc/doc/tm.texi)
- [gcc/doc/tm.texi.in](gcc/doc/tm.texi.in)
- [gcc/target.def](gcc/target.def)
- [gcc/targhooks.cc](gcc/targhooks.cc)
- [gcc/targhooks.h](gcc/targhooks.h)
- [gcc/testsuite/g++.dg/other/i386-2.C](gcc/testsuite/g++.dg/other/i386-2.C)
- [gcc/testsuite/g++.dg/other/i386-3.C](gcc/testsuite/g++.dg/other/i386-3.C)
- [gcc/testsuite/g++.target/i386/avx512-pr71921.C](gcc/testsuite/g++.target/i386/avx512-pr71921.C)
- [gcc/testsuite/g++.target/i386/pr71921.C](gcc/testsuite/g++.target/i386/pr71921.C)
- [gcc/testsuite/gcc.dg/vect/costmodel/x86_64/costmodel-pr120398.c](gcc/testsuite/gcc.dg/vect/costmodel/x86_64/costmodel-pr120398.c)
- [gcc/testsuite/gcc.dg/vect/costmodel/x86_64/costmodel-pr123603.c](gcc/testsuite/gcc.dg/vect/costmodel/x86_64/costmodel-pr123603.c)
- [gcc/testsuite/gcc.target/i386/ace-check.h](gcc/testsuite/gcc.target/i386/ace-check.h)
- [gcc/testsuite/gcc.target/i386/acev1-1.c](gcc/testsuite/gcc.target/i386/acev1-1.c)
- [gcc/testsuite/gcc.target/i386/apx-zu-4.c](gcc/testsuite/gcc.target/i386/apx-zu-4.c)
- [gcc/testsuite/gcc.target/i386/avx-1.c](gcc/testsuite/gcc.target/i386/avx-1.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1b.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1b.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1i.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1i.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1j.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1j.c)
- [gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1k.c](gcc/testsuite/gcc.target/i386/avx10v2aux-convert-1k.c)
- [gcc/testsuite/gcc.target/i386/avx_vbroadcastf128.c](gcc/testsuite/gcc.target/i386/avx_vbroadcastf128.c)
- [gcc/testsuite/gcc.target/i386/c86-4g-m7-vect-load-cost-reduc.c](gcc/testsuite/gcc.target/i386/c86-4g-m7-vect-load-cost-reduc.c)
- [gcc/testsuite/gcc.target/i386/funcspec-56.inc](gcc/testsuite/gcc.target/i386/funcspec-56.inc)
- [gcc/testsuite/gcc.target/i386/mvc18.c](gcc/testsuite/gcc.target/i386/mvc18.c)
- [gcc/testsuite/gcc.target/i386/pr122598.c](gcc/testsuite/gcc.target/i386/pr122598.c)
- [gcc/testsuite/gcc.target/i386/pr126283.c](gcc/testsuite/gcc.target/i386/pr126283.c)
- [gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c](gcc/testsuite/gcc.target/i386/pr127720-avx512vl.c)
- [gcc/testsuite/gcc.target/i386/pr127720-f16c.c](gcc/testsuite/gcc.target/i386/pr127720-f16c.c)
- [gcc/testsuite/gcc.target/i386/sse-12.c](gcc/testsuite/gcc.target/i386/sse-12.c)
- [gcc/testsuite/gcc.target/i386/sse-13.c](gcc/testsuite/gcc.target/i386/sse-13.c)
- [gcc/testsuite/gcc.target/i386/sse-14.c](gcc/testsuite/gcc.target/i386/sse-14.c)
- [gcc/testsuite/gcc.target/i386/sse-22.c](gcc/testsuite/gcc.target/i386/sse-22.c)
- [gcc/testsuite/gcc.target/i386/sse-23.c](gcc/testsuite/gcc.target/i386/sse-23.c)
- [gcc/testsuite/gcc.target/i386/vect-alignment-peeling-1.c](gcc/testsuite/gcc.target/i386/vect-alignment-peeling-1.c)
- [gcc/testsuite/gcc.target/i386/vect-alignment-peeling-2.c](gcc/testsuite/gcc.target/i386/vect-alignment-peeling-2.c)
- [gcc/testsuite/gcc.target/i386/vect-epilogues-10.c](gcc/testsuite/gcc.target/i386/vect-epilogues-10.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv2di_high.c)
- [gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c](gcc/testsuite/gcc.target/i386/vect-umulv4di_high.c)
- [gcc/testsuite/gcc.target/i386/xchg-1.c](gcc/testsuite/gcc.target/i386/xchg-1.c)
- [gcc/testsuite/gcc.target/i386/xchg-2.c](gcc/testsuite/gcc.target/i386/xchg-2.c)

</details>



This page covers the x86/x86-64 backend mechanisms for runtime CPU detection (`cpuid`-based identification), Instruction Set Architecture (ISA) flag handling, option processing via `i386-common.cc` and `i386-options.cc`, target attributes, function multiversioning (FMV), and processor tuning tables (`x86-tune.def` and cost structures).

---

## 1. Runtime CPU Detection and `cpuid` Machinery

The x86 backend and its associated runtime support routines in `libgcc` provide mechanisms to detect CPU features and vendor types at runtime. This enables features like `__builtin_cpu_is()` and `__builtin_cpu_supports()`, as well as automatic CPU detection in the compiler driver (`driver-i386.cc`).

The core data structures describing the host processor model are defined in `gcc/common/config/i386/cpuinfo.h` [gcc/common/config/i386/cpuinfo.h:26-43] and instantiated when executing compiled binaries or during driver-side option inference.

```mermaid
title "Runtime CPU Detection and Query Architecture"
graph TD
    subgraph "User Code / Builtins"
        BUILTIN_IS["__builtin_cpu_is(const char*)"]
        BUILTIN_SUPPORTS["__builtin_cpu_supports(const char*)"]
    end

    subgraph "Core Identification Header"
        CPUINFO["gcc/common/config/i386/cpuinfo.h"]
        MODEL_STRUCT["struct __processor_model"]
        MODEL2_STRUCT["struct __processor_model2"]
        FEATURE_FN["has_cpu_feature(...)"]
        GET_AMD["get_amd_cpu(...)"]
    end

    subgraph "Low-Level CPUID Instruction"
        CPUID_H["gcc/config/i386/cpuid.h"]
    end

    BUILTIN_IS --> MODEL_STRUCT
    BUILTIN_SUPPORTS --> FEATURE_FN
    FEATURE_FN --> MODEL_STRUCT
    GET_AMD --> MODEL2_STRUCT
    MODEL_STRUCT --> CPUID_H
    MODEL2_STRUCT --> CPUID_H

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Key Functions and Structures
*   `struct __processor_model`: Captures vendor (`__cpu_vendor`), CPU type (`__cpu_type`), subtype (`__cpu_subtype`), and a bitmask array of detected ISA features (`__cpu_features`) [gcc/common/config/i386/cpuinfo.h:26-35].
*   `struct __processor_model2`: Tracks family, model, max level, and extended level information [gcc/common/config/i386/cpuinfo.h:37-43].
*   `has_cpu_feature()`: Inline helper that checks whether a given `processor_features` enum bit is set in either the primary feature bitmask or the extended `cpu_features2` array [gcc/common/config/i386/cpuinfo.h:55-77].
*   `get_amd_cpu()`: Evaluates family and model numbers for AMD processors to assign appropriate subtype classifications (e.g., `amdfam10`, `btver1`, `bdver1`-`bdver4`) [gcc/common/config/i386/cpuinfo.h:131-142].

Sources:
- `gcc/common/config/i386/cpuinfo.h` [gcc/common/config/i386/cpuinfo.h:1-1431]
- `gcc/config/i386/cpuid.h` ()

---

## 2. ISA Flag Handling and Option Processing

Command-line option parsing for the x86 backend bridges driver options, common option processing, and target-specific initializations. 

- **Option Definitions**: `gcc/config/i386/i386.opt` defines target-specific flags, `-march=`, `-mtune=`, and ISA extensions.
- **Common Option Handling**: `gcc/common/config/i386/i386-common.cc` implements `ix86_handle_option`, which validates and processes decoded command-line options shared between the driver and the compiler proper [gcc/config/i386/i386-protos.h:20-24].
- **Target Options**: `gcc/config/i386/i386-options.cc` manages processor feature and optimization bitmasks [gcc/config/i386/i386-options.cc:101-102], translating string arguments into internal flags (`ix86_isa_flags`, `ix86_tune_flags`).

```mermaid
title "ISA Flag and Option Processing Flow"
graph LR
    CMD["Command Line Options (-march/-mavx)"] --> OPT["i386.opt"]
    OPT --> COMMON["i386-common.cc: ix86_handle_option"]
    COMMON --> OPTS_CC["i386-options.cc"]
    OPTS_CC --> FLAGS["Internal ISA Bitmasks & ix86_tune_cost"]

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

Sources:
- `gcc/config/i386/i386-options.cc` [gcc/config/i386/i386-options.cc:1-4270]
- `gcc/common/config/i386/i386-common.cc` ()
- `gcc/config/i386/i386.opt` ()

---

## 3. Target Attributes and Function Multiversioning

The x86 backend supports function-specific option overrides and Function Multiversioning (FMV) via target attributes:
*   `__attribute__((target("arch=...")))` or `__attribute__((target("avx2,bmi2")))` allows individual functions to be compiled with different ISA configurations.
*   `__attribute__((target_clones("avx2","default")))` automatically generates multiple versions of a function optimized for different CPU capabilities, along with a dispatch stub that evaluates CPU features at runtime using the underlying `cpuid` machinery.

During parsing and middle-end lowering, target attributes modify the local target globals context (`target_globals`), ensuring that instruction selection and optimization passes operate with the correct ISA flags enabled for each function node.

Sources:
- `gcc/config/i386/i386-options.cc` [gcc/config/i386/i386-options.cc:1-4270]
- `gcc/config/i386/i386.cc` [gcc/config/i386/i386.cc:1-29687]

---

## 4. x86 Tuning Tables and Processor Costs

Processor tuning controls instruction scheduling parameters, vectorization cost models, and instruction selection heuristics (such as avoiding partial register dependencies or utilizing specific address generation idioms).

### Tuning Definitions (`x86-tune.def`)
Tunable features are defined using the `DEF_TUNE` macro in `gcc/config/i386/x86-tune.def` [gcc/config/i386/x86-tune.def:42]. Each tuning flag associates a symbolic name (e.g., `X86_TUNE_SCHEDULE`, `X86_TUNE_PARTIAL_REG_DEPENDENCY`, `X86_TUNE_MOVX`) with a bitmask of applicable microarchitectures (`m_PPRO`, `m_CORE_ALL`, `m_ZNVER`, etc.) [gcc/config/i386/x86-tune.def:41-143].

```mermaid
title "Tuning Infrastructure and Cost Model Entities"
graph TD
    subgraph "Tuning Definitions"
        TUNE_DEF["x86-tune.def: DEF_TUNE(...)"]
        TUNES_MAP["Processor Bitmasks (m_CORE_ALL, m_ZNVER)"]
    end

    subgraph "Cost Structures"
        I386_H["i386.h: struct processor_costs"]
        HARD_REG["hard_register costs"]
        COSTS_H["x86-tune-costs.h"]
    end

    subgraph "Global State"
        IX86_TUNE_COST["ix86_tune_cost"]
        IX86_COST["ix86_cost"]
    end

    TUNE_DEF --> TUNES_MAP
    COSTS_H --> I386_H
    I386_H --> IX86_TUNE_COST
    I386_H --> IX86_COST

    classDef default fill:#fff,stroke:#333,stroke-width:2px;
```

### Cost Structures (`processor_costs`)
The `struct processor_costs` defined in `gcc/config/i386/i386.h` [gcc/config/i386/i386.h:122-166] holds quantitative cost data utilized by the register allocator and instruction scheduler:
*   `hard_register`: Encapsulates register-to-register and load/store costs for integer, FP, MMX, SSE, YMM, ZMM, and mask registers [gcc/config/i386/i386.h:125-159].
*   Arithmetic and shift latencies (`add`, `lea`, `shift_var`, `shift_const`, `mult_init`) [gcc/config/i386/i386.h:161-166].
*   Specific microarchitectural costs provided by processor-specific headers included from `gcc/config/i386/x86-tune-costs.h` [gcc/config/i386/i386-options.cc:95].

These are exposed globally via `ix86_tune_cost` (set by `-mtune`) and `ix86_cost` (set by `-mtune` or `-Os`) [gcc/config/i386/i386.cc:128-131].

Sources:
- `gcc/config/i386/x86-tune.def` [gcc/config/i386/x86-tune.def:1-815]
- `gcc/config/i386/i386.h` [gcc/config/i386/i386.h:122-166]
- `gcc/config/i386/i386.cc` [gcc/config/i386/i386.cc:128-131]
- `gcc/config/i386/i386-options.cc` [gcc/config/i386/i386-options.cc:95]

---

