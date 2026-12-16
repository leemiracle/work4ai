<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page ISA Feature Management and Tuning · fetched 2026-11-17 -->

# ISA Feature Management and Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/c-family/c-opts.cc](gcc/c-family/c-opts.cc)
- [gcc/c-family/c.opt](gcc/c-family/c.opt)
- [gcc/common.opt](gcc/common.opt)
- [gcc/config/aarch64/aarch64-acle-builtins.cc](gcc/config/aarch64/aarch64-acle-builtins.cc)
- [gcc/config/aarch64/aarch64-acle-builtins.h](gcc/config/aarch64/aarch64-acle-builtins.h)
- [gcc/config/aarch64/aarch64-builtins.cc](gcc/config/aarch64/aarch64-builtins.cc)
- [gcc/config/aarch64/aarch64-builtins.h](gcc/config/aarch64/aarch64-builtins.h)
- [gcc/config/aarch64/aarch64-c.cc](gcc/config/aarch64/aarch64-c.cc)
- [gcc/config/aarch64/aarch64-cores.def](gcc/config/aarch64/aarch64-cores.def)
- [gcc/config/aarch64/aarch64-cost-tables.h](gcc/config/aarch64/aarch64-cost-tables.h)
- [gcc/config/aarch64/aarch64-json-tunings-printer.cc](gcc/config/aarch64/aarch64-json-tunings-printer.cc)
- [gcc/config/aarch64/aarch64-json-tunings-printer.h](gcc/config/aarch64/aarch64-json-tunings-printer.h)
- [gcc/config/aarch64/aarch64-linux.h](gcc/config/aarch64/aarch64-linux.h)
- [gcc/config/aarch64/aarch64-neon-builtins-base.cc](gcc/config/aarch64/aarch64-neon-builtins-base.cc)
- [gcc/config/aarch64/aarch64-neon-builtins-base.def](gcc/config/aarch64/aarch64-neon-builtins-base.def)
- [gcc/config/aarch64/aarch64-neon-sve-bridge-builtins.def](gcc/config/aarch64/aarch64-neon-sve-bridge-builtins.def)
- [gcc/config/aarch64/aarch64-opts.h](gcc/config/aarch64/aarch64-opts.h)
- [gcc/config/aarch64/aarch64-protos.h](gcc/config/aarch64/aarch64-protos.h)
- [gcc/config/aarch64/aarch64-simd-builtin-types.def](gcc/config/aarch64/aarch64-simd-builtin-types.def)
- [gcc/config/aarch64/aarch64-simd-builtins.def](gcc/config/aarch64/aarch64-simd-builtins.def)
- [gcc/config/aarch64/aarch64-simd-pragma-builtins.def](gcc/config/aarch64/aarch64-simd-pragma-builtins.def)
- [gcc/config/aarch64/aarch64-simd.md](gcc/config/aarch64/aarch64-simd.md)
- [gcc/config/aarch64/aarch64-sme.md](gcc/config/aarch64/aarch64-sme.md)
- [gcc/config/aarch64/aarch64-sve-builtins-base.cc](gcc/config/aarch64/aarch64-sve-builtins-base.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-base.def](gcc/config/aarch64/aarch64-sve-builtins-base.def)
- [gcc/config/aarch64/aarch64-sve-builtins-functions.h](gcc/config/aarch64/aarch64-sve-builtins-functions.h)
- [gcc/config/aarch64/aarch64-sve-builtins-shapes.cc](gcc/config/aarch64/aarch64-sve-builtins-shapes.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-shapes.h](gcc/config/aarch64/aarch64-sve-builtins-shapes.h)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.cc](gcc/config/aarch64/aarch64-sve-builtins-sme.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.def](gcc/config/aarch64/aarch64-sve-builtins-sme.def)
- [gcc/config/aarch64/aarch64-sve-builtins-sme.h](gcc/config/aarch64/aarch64-sve-builtins-sme.h)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.cc](gcc/config/aarch64/aarch64-sve-builtins-sve2.cc)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.def](gcc/config/aarch64/aarch64-sve-builtins-sve2.def)
- [gcc/config/aarch64/aarch64-sve-builtins-sve2.h](gcc/config/aarch64/aarch64-sve-builtins-sve2.h)
- [gcc/config/aarch64/aarch64-sve-builtins.def](gcc/config/aarch64/aarch64-sve-builtins.def)
- [gcc/config/aarch64/aarch64-sve.md](gcc/config/aarch64/aarch64-sve.md)
- [gcc/config/aarch64/aarch64-sve2.md](gcc/config/aarch64/aarch64-sve2.md)
- [gcc/config/aarch64/aarch64-tune.md](gcc/config/aarch64/aarch64-tune.md)
- [gcc/config/aarch64/aarch64-tuning-enums.def](gcc/config/aarch64/aarch64-tuning-enums.def)
- [gcc/config/aarch64/aarch64.cc](gcc/config/aarch64/aarch64.cc)
- [gcc/config/aarch64/aarch64.h](gcc/config/aarch64/aarch64.h)
- [gcc/config/aarch64/aarch64.md](gcc/config/aarch64/aarch64.md)
- [gcc/config/aarch64/aarch64.opt](gcc/config/aarch64/aarch64.opt)
- [gcc/config/aarch64/arm_neon.h](gcc/config/aarch64/arm_neon.h)
- [gcc/config/aarch64/iterators.md](gcc/config/aarch64/iterators.md)
- [gcc/config/aarch64/predicates.md](gcc/config/aarch64/predicates.md)
- [gcc/config/aarch64/t-aarch64](gcc/config/aarch64/t-aarch64)
- [gcc/config/aarch64/tuning_models/cortexa320.h](gcc/config/aarch64/tuning_models/cortexa320.h)
- [gcc/config/aarch64/tuning_models/hip12.h](gcc/config/aarch64/tuning_models/hip12.h)
- [gcc/config/rs6000/aix71.h](gcc/config/rs6000/aix71.h)
- [gcc/config/rs6000/aix72.h](gcc/config/rs6000/aix72.h)
- [gcc/config/rs6000/aix73.h](gcc/config/rs6000/aix73.h)
- [gcc/config/rs6000/darwin.opt](gcc/config/rs6000/darwin.opt)
- [gcc/config/rs6000/mma.md](gcc/config/rs6000/mma.md)
- [gcc/config/rs6000/rs6000-builtin.cc](gcc/config/rs6000/rs6000-builtin.cc)
- [gcc/config/rs6000/rs6000-builtins.def](gcc/config/rs6000/rs6000-builtins.def)
- [gcc/config/rs6000/rs6000-c.cc](gcc/config/rs6000/rs6000-c.cc)
- [gcc/config/rs6000/rs6000-cpus.def](gcc/config/rs6000/rs6000-cpus.def)
- [gcc/config/rs6000/rs6000-gen-builtins.cc](gcc/config/rs6000/rs6000-gen-builtins.cc)
- [gcc/config/rs6000/rs6000-opts.h](gcc/config/rs6000/rs6000-opts.h)
- [gcc/config/rs6000/rs6000-overload.def](gcc/config/rs6000/rs6000-overload.def)
- [gcc/config/rs6000/rs6000-protos.h](gcc/config/rs6000/rs6000-protos.h)
- [gcc/config/rs6000/rs6000-tables.opt](gcc/config/rs6000/rs6000-tables.opt)
- [gcc/config/rs6000/rs6000.cc](gcc/config/rs6000/rs6000.cc)
- [gcc/config/rs6000/rs6000.opt](gcc/config/rs6000/rs6000.opt)
- [gcc/config/rs6000/sync.md](gcc/config/rs6000/sync.md)
- [gcc/config/rs6000/sysv4.opt](gcc/config/rs6000/sysv4.opt)
- [gcc/cp/contracts.cc](gcc/cp/contracts.cc)
- [gcc/cp/contracts.h](gcc/cp/contracts.h)
- [gcc/doc/extend.texi](gcc/doc/extend.texi)
- [gcc/doc/invoke.texi](gcc/doc/invoke.texi)
- [gcc/opts.cc](gcc/opts.cc)
- [gcc/testsuite/g++.dg/cpp26/cplusplus.C](gcc/testsuite/g++.dg/cpp26/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp29/cplusplus.C](gcc/testsuite/g++.dg/cpp29/cplusplus.C)
- [gcc/testsuite/gcc.dg/autopar/runtime-auto.c](gcc/testsuite/gcc.dg/autopar/runtime-auto.c)
- [gcc/testsuite/gcc.dg/rtl/aarch64/subs_general_reg.c](gcc/testsuite/gcc.dg/rtl/aarch64/subs_general_reg.c)
- [gcc/testsuite/gcc.target/aarch64/acle/fcvt_intrinsics.c](gcc/testsuite/gcc.target/aarch64/acle/fcvt_intrinsics.c)
- [gcc/testsuite/gcc.target/aarch64/acle/memtag_1.c](gcc/testsuite/gcc.target/aarch64/acle/memtag_1.c)
- [gcc/testsuite/gcc.target/aarch64/neon/arm_neon_test.h](gcc/testsuite/gcc.target/aarch64/neon/arm_neon_test.h)
- [gcc/testsuite/gcc.target/aarch64/neon/discarded_result.c](gcc/testsuite/gcc.target/aarch64/neon/discarded_result.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vaes.c](gcc/testsuite/gcc.target/aarch64/neon/vaes.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vext.c](gcc/testsuite/gcc.target/aarch64/neon/vext.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vhadd.c](gcc/testsuite/gcc.target/aarch64/neon/vhadd.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vrev.c](gcc/testsuite/gcc.target/aarch64/neon/vrev.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vrhadd.c](gcc/testsuite/gcc.target/aarch64/neon/vrhadd.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsha1.c](gcc/testsuite/gcc.target/aarch64/neon/vsha1.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsm3.c](gcc/testsuite/gcc.target/aarch64/neon/vsm3.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsm4.c](gcc/testsuite/gcc.target/aarch64/neon/vsm4.c)
- [gcc/testsuite/gcc.target/aarch64/neon/vsqrt.c](gcc/testsuite/gcc.target/aarch64/neon/vsqrt.c)
- [gcc/testsuite/gcc.target/aarch64/pr123206.c](gcc/testsuite/gcc.target/aarch64/pr123206.c)
- [gcc/testsuite/gcc.target/aarch64/pr66462.c](gcc/testsuite/gcc.target/aarch64/pr66462.c)
- [gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_3.c](gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_3.c)
- [gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_4.c](gcc/testsuite/gcc.target/aarch64/pragma_cpp_predefs_4.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_1.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_1.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_2.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_2.c)
- [gcc/testsuite/gcc.target/aarch64/sme/arm_neon_3.c](gcc/testsuite/gcc.target/aarch64/sme/arm_neon_3.c)
- [gcc/testsuite/gcc.target/aarch64/sme/inlining_10.c](gcc/testsuite/gcc.target/aarch64/sme/inlining_10.c)
- [gcc/testsuite/gcc.target/aarch64/sme/inlining_11.c](gcc/testsuite/gcc.target/aarch64/sme/inlining_11.c)
- [gcc/testsuite/gcc.target/aarch64/sme/zt0_state_8.c](gcc/testsuite/gcc.target/aarch64/sme/zt0_state_8.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f16.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f16.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f32.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f32.c)
- [gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f64.c](gcc/testsuite/gcc.target/aarch64/sve/acle/asm/expa_f64.c)
- [gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-3.c](gcc/testsuite/gcc.target/aarch64/vect-sat-trunc-3.c)
- [gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_2.c](gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_2.c)
- [gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_3.c](gcc/testsuite/gcc.target/aarch64/widen_sum_pairwise_3.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-32bit.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c](gcc/testsuite/gcc.target/powerpc/acmp-tst-indexed.c)
- [gcc/testsuite/gcc.target/powerpc/acmp-tst.c](gcc/testsuite/gcc.target/powerpc/acmp-tst.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c](gcc/testsuite/gcc.target/powerpc/dmf-build-dmr.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/dmf-builtin.c](gcc/testsuite/gcc.target/powerpc/dmf-builtin.c)
- [gcc/testsuite/gcc.target/powerpc/future-3.c](gcc/testsuite/gcc.target/powerpc/future-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-1.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-2.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_builtin-3.c)
- [gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c](gcc/testsuite/gcc.target/powerpc/vsx_arith_vect_1.c)
- [gcc/testsuite/lib/g++-dg.exp](gcc/testsuite/lib/g++-dg.exp)
- [gcc/testsuite/lib/target-supports.exp](gcc/testsuite/lib/target-supports.exp)
- [gcc/tree-parloops.cc](gcc/tree-parloops.cc)

</details>



This document describes how the AArch64 backend manages ISA features, architecture versions, and CPU-specific tuning parameters. It covers the compile-time representation of features, the selection of CPU targets and architectures, cost models for optimization decisions, JSON tuning dumps, and runtime CPU feature detection.

For information about core code generation patterns and instruction selection, see [5.3.1](). For details on vector extensions (SVE, SME, SIMD), see [5.3.2]().

---

## System Overview

The AArch64 backend uses a feature management system that tracks ISA capabilities, manages dependencies between features, and provides CPU-specific optimization parameters. The system operates at three levels:

1. **Feature Flags**: Binary flags representing individual ISA capabilities (e.g., `AARCH64_FL_SVE`, `AARCH64_FL_LSE`) [gcc/config/aarch64/aarch64.h:173-181]().
2. **Architecture Definitions**: Named architecture versions that bundle related features (e.g., `armv8-a`, `armv9-a`).
3. **CPU Definitions**: Specific processor implementations with their feature sets and tuning parameters.

### ISA System Architecture

Title: ISA Feature and Tuning System Architecture
```mermaid
graph TB
    subgraph "Compile-Time Configuration"
        CMDLINE["Command Line Options<br/>-march/-mcpu/-mtune"]
        OPTPARSE["aarch64_handle_option()<br/>aarch64-common.cc:98"]
        
        ARCHDEF["Architecture Definitions<br/>aarch64-arches.def"]
        EXTDEF["Extension Definitions<br/>aarch64-option-extensions.def"]
        CPUDEF["CPU Core Definitions<br/>aarch64-cores.def"]
    end
    
    subgraph "Feature Flag System"
        FLAGS["aarch64_isa_flags<br/>aarch64_feature_flags"]
        ASMFLAGS["aarch64_asm_isa_flags<br/>aarch64_feature_flags"]
        FEATDEPS["feature_deps::<br/>aarch64-feature-deps.h"]
    end
    
    subgraph "Tuning System"
        TUNESELECT["aarch64_tune<br/>enum aarch64_cpu"]
        TUNEPARAMS["aarch64_tune_params<br/>struct tune_params"]
        COSTMODEL["Cost Tables<br/>cpu_addrcost_table<br/>cpu_regmove_cost<br/>simd_vec_cost"]
        JSONDUMP["JSON Tuning Dumps<br/>aarch64-json-tunings-printer.h"]
    end
    
    subgraph "Runtime Detection"
        CPUINFO["__init_cpu_features_resolver()<br/>cpuinfo.c:268"]
        HWCAP["HWCAP Detection<br/>getauxval()"]
        MIDR["MIDR_EL1 Reading<br/>CPU Identification"]
    end
    
    CMDLINE --> OPTPARSE
    OPTPARSE --> ARCHDEF
    OPTPARSE --> EXTDEF
    OPTPARSE --> CPUDEF
    
    ARCHDEF --> FLAGS
    EXTDEF --> FLAGS
    CPUDEF --> FLAGS
    CPUDEF --> TUNESELECT
    
    FLAGS --> FEATDEPS
    FEATDEPS --> ASMFLAGS
    
    TUNESELECT --> TUNEPARAMS
    TUNEPARAMS --> COSTMODEL
    TUNEPARAMS --> JSONDUMP
    
    HWCAP --> CPUINFO
    MIDR --> CPUINFO
    CPUINFO --> FLAGS
```
Sources: [gcc/config/aarch64/aarch64.cc:1-500](), [gcc/config/aarch64/aarch64.h:158-228](), [gcc/common/config/aarch64/aarch64-common.cc:76-150]()

---

## Feature Flag Representation

Features are represented using the `aarch64_feature_flags` type, which is a bitset where each feature (ISA mode, extension, or architecture) has a unique bit position [gcc/config/aarch64/aarch64.h:25-46]().

### Feature Enumeration and Flag Generation

All features are defined in a single `aarch64_feature` enum, with ISA modes first followed by extensions and architectures.

Title: Feature Flag Code Entity Mapping
```mermaid
graph LR
    subgraph "Source Definitions"
        ISAMODES["aarch64-isa-modes.def"]
        EXTENSIONS["aarch64-option-extensions.def"]
        ARCHES["aarch64-arches.def"]
    end
    
    subgraph "Code Entities"
        FEATENUM["enum aarch64_feature<br/>aarch64.h:162"]
        FLAGCONST["AARCH64_FL_XXX<br/>aarch64.h:173"]
        ISAMASK["AARCH64_ISA_MODE_XXX<br/>aarch64.h:183"]
    end
    
    ISAMODES --> FEATENUM
    EXTENSIONS --> FEATENUM
    ARCHES --> FEATENUM
    
    FEATENUM --> FLAGCONST
    FEATENUM --> ISAMASK
```

| Macro Pattern | Example | Description |
|--------------|---------|-------------|
| `AARCH64_FL_<IDENT>` | `AARCH64_FL_SVE` | Feature flag for extension [gcc/config/aarch64/aarch64.h:173-181]() |
| `AARCH64_ISA_MODE_<IDENT>` | `AARCH64_ISA_MODE_SM_ON` | ISA mode mask [gcc/config/aarch64/aarch64.h:183-194]() |
| `AARCH64_HAVE_ISA(X)` | `AARCH64_HAVE_ISA(SVE)` | Test if feature is enabled [gcc/config/aarch64/aarch64.h:214]() |

Sources: [gcc/config/aarch64/aarch64.h:162-206](), [gcc/config/aarch64/aarch64-isa-modes.def:1-40]()

---

## Architecture and Extension Definitions

### Architecture Definitions
Architecture versions are defined in `aarch64-arches.def` with their baseline feature sets. The `AARCH64_ARCH` macro defines each version:

```c
// Format: AARCH64_ARCH(NAME, CORE, ARCH_IDENT, ARCH_REV, FLAGS)
AARCH64_ARCH("armv8-a", generic_armv8_a, V8A, 8, (SIMD))
AARCH64_ARCH("armv9.5-a", generic_armv9_a, V9_5A, 9, (V9_4A, CPA, FAMINMAX, LUT))
```
Sources: [gcc/config/aarch64/aarch64.h:158-228]()

### Extension Definitions
Extensions are defined in `aarch64-option-extensions.def` with dependency information. The `REQUIRES` field creates transitive dependencies (e.g., enabling SVE automatically enables SIMD and FP) [gcc/config/aarch64/aarch64-option-extensions.def:20-84]().

Sources: [gcc/config/aarch64/aarch64-option-extensions.def:20-84]()

---

## CPU Selection and Configuration

### Processor Table
The backend maintains a table of supported processors in `all_cores`. Each entry includes a pointer to a `tune_params` structure and a list of CPU-specific feature flags via `feature_deps::cpu_##IDENT` [gcc/config/aarch64/aarch64-feature-deps.h:1-100]().

### Command-Line Option Processing
Title: Option Processing and Flag Resolution
```mermaid
graph TB
    USER["User: -march / -mcpu"]
    HANDLE["aarch64_handle_option()<br/>aarch64-common.cc:98"]
    OVERRIDE["aarch64_override_options()<br/>aarch64.cc"]
    
    PARSE_CPU["Parse CPU in all_cores"]
    PARSE_ARCH["Parse Arch in all_architectures"]
    
    SET_FLAGS["Set aarch64_isa_flags"]
    SET_TUNE["Set aarch64_tune_params"]
    
    USER --> HANDLE
    HANDLE --> OVERRIDE
    OVERRIDE --> PARSE_CPU
    OVERRIDE --> PARSE_ARCH
    PARSE_CPU --> SET_FLAGS
    PARSE_ARCH --> SET_FLAGS
    PARSE_CPU --> SET_TUNE
```
Sources: [gcc/common/config/aarch64/aarch64-common.cc:98-150](), [gcc/config/aarch64/aarch64.cc:20000-21000]()

---

## Tuning Parameter System and JSON Dumps

### Tuning Structure Hierarchy
The `tune_params` structure contains all CPU-specific optimization parameters, including instruction costs, prefetch tuning, and register move costs.

#### Address Cost Model
The `cpu_addrcost_table` defines costs for different addressing modes, such as scaled offsets and pre/post-modify writeback.

#### Vector Costs
Vector costs are split between `simd_vec_cost` for Advanced SIMD and `sve_vec_cost` for SVE. These include:
- `int_stmt_cost` / `fp_stmt_cost`: Basic operation costs.
- `reduc_i8_cost` ... `reduc_f64_cost`: Costs for tree reductions.
- `gather_load_x32_cost` / `scatter_store_elt_cost`: Costs for SVE non-contiguous memory access.

### JSON Tuning Dumps
The backend includes machinery to serialize and parse tuning parameters using JSON formats via `aarch64-json-tunings-printer.h` [gcc/config/aarch64/aarch64.cc:106]() and `aarch64-json-tunings-parser.h` [gcc/config/aarch64/aarch64.cc:107](). This allows engineers to inspect and override specific cost parameters or core tuning profiles without recompiling the entire compiler backend.

Sources: [gcc/config/aarch64/aarch64-protos.h:176-304](), [gcc/config/aarch64/aarch64.cc:106-107]()

---

## Runtime CPU Feature Detection

### HWCAP-Based Detection
The runtime system detects CPU features using auxiliary vectors (`getauxval`) on Linux within `__init_cpu_features_resolver()`.

Title: Runtime Feature Detection Entity Mapping
```mermaid
graph TB
    AUXV["getauxval(AT_HWCAP)"]
    RESOLVER["__init_cpu_features_resolver()<br/>cpuinfo.c:268"]
    FEAT_STRUCT["__aarch64_cpu_features<br/>cpuinfo.c:260"]
    FEAT_ENUM["enum CPUFeatures<br/>cpuinfo.h:35"]
    
    AUXV --> RESOLVER
    RESOLVER --> FEAT_STRUCT
    FEAT_STRUCT -->|Matches| FEAT_ENUM
```

The mapping associates HWCAP bits (like `HWCAP_SVE`) to internal feature bits (like `FEAT_SVE`). This data is used by the Function Multi-Versioning (FMV) system to select optimized code paths at runtime.

Sources: [libgcc/config/aarch64/cpuinfo.c:260-261](), [gcc/common/config/aarch64/cpuinfo.h:35-95]()

---

## ISA Mode Management

ISA modes represent execution states, particularly for SME (Scalable Matrix Extension). These include:
- `SM_ON` / `SM_OFF`: Streaming mode state.
- `ZA_ON`: ZA array state.

The backend uses `AARCH64_STATE_SHARED`, `AARCH64_STATE_IN`, and `AARCH64_STATE_OUT` to track how functions interact with this architectural state [gcc/config/aarch64/aarch64.cc:144-146]().

Sources: [gcc/config/aarch64/aarch64.h:216-229](), [gcc/config/aarch64/aarch64.cc:144-155]()

---

