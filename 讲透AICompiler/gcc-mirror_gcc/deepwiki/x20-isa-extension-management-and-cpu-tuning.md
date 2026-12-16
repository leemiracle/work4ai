<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page ISA Extension Management and CPU Tuning · fetched 2026-11-17 -->

# ISA Extension Management and CPU Tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/common/config/riscv/riscv-common.cc](gcc/common/config/riscv/riscv-common.cc)
- [gcc/common/config/riscv/riscv-ext-bitmask.def](gcc/common/config/riscv/riscv-ext-bitmask.def)
- [gcc/common/config/riscv/riscv-hwprobe.def](gcc/common/config/riscv/riscv-hwprobe.def)
- [gcc/common/config/riscv/riscv-hwprobe.h](gcc/common/config/riscv/riscv-hwprobe.h)
- [gcc/config/riscv/autovec-opt.md](gcc/config/riscv/autovec-opt.md)
- [gcc/config/riscv/autovec.md](gcc/config/riscv/autovec.md)
- [gcc/config/riscv/constraints.md](gcc/config/riscv/constraints.md)
- [gcc/config/riscv/crypto.md](gcc/config/riscv/crypto.md)
- [gcc/config/riscv/gen-riscv-mcpu-texi.cc](gcc/config/riscv/gen-riscv-mcpu-texi.cc)
- [gcc/config/riscv/genrvv-type-indexer.cc](gcc/config/riscv/genrvv-type-indexer.cc)
- [gcc/config/riscv/iterators.md](gcc/config/riscv/iterators.md)
- [gcc/config/riscv/predicates.md](gcc/config/riscv/predicates.md)
- [gcc/config/riscv/riscv-avlprop.cc](gcc/config/riscv/riscv-avlprop.cc)
- [gcc/config/riscv/riscv-c.cc](gcc/config/riscv/riscv-c.cc)
- [gcc/config/riscv/riscv-cores.def](gcc/config/riscv/riscv-cores.def)
- [gcc/config/riscv/riscv-ext-spacemit.def](gcc/config/riscv/riscv-ext-spacemit.def)
- [gcc/config/riscv/riscv-ext.def](gcc/config/riscv/riscv-ext.def)
- [gcc/config/riscv/riscv-ext.opt](gcc/config/riscv/riscv-ext.opt)
- [gcc/config/riscv/riscv-opts.h](gcc/config/riscv/riscv-opts.h)
- [gcc/config/riscv/riscv-profiles.def](gcc/config/riscv/riscv-profiles.def)
- [gcc/config/riscv/riscv-protos.h](gcc/config/riscv/riscv-protos.h)
- [gcc/config/riscv/riscv-selftests.cc](gcc/config/riscv/riscv-selftests.cc)
- [gcc/config/riscv/riscv-string.cc](gcc/config/riscv/riscv-string.cc)
- [gcc/config/riscv/riscv-subset.h](gcc/config/riscv/riscv-subset.h)
- [gcc/config/riscv/riscv-target-attr.cc](gcc/config/riscv/riscv-target-attr.cc)
- [gcc/config/riscv/riscv-v.cc](gcc/config/riscv/riscv-v.cc)
- [gcc/config/riscv/riscv-vect-permconst.cc](gcc/config/riscv/riscv-vect-permconst.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.cc](gcc/config/riscv/riscv-vector-builtins-bases.cc)
- [gcc/config/riscv/riscv-vector-builtins-bases.h](gcc/config/riscv/riscv-vector-builtins-bases.h)
- [gcc/config/riscv/riscv-vector-builtins-functions.def](gcc/config/riscv/riscv-vector-builtins-functions.def)
- [gcc/config/riscv/riscv-vector-builtins-types.def](gcc/config/riscv/riscv-vector-builtins-types.def)
- [gcc/config/riscv/riscv-vector-builtins.cc](gcc/config/riscv/riscv-vector-builtins.cc)
- [gcc/config/riscv/riscv-vector-builtins.h](gcc/config/riscv/riscv-vector-builtins.h)
- [gcc/config/riscv/riscv-vsetvl.cc](gcc/config/riscv/riscv-vsetvl.cc)
- [gcc/config/riscv/riscv-zicfilp.cc](gcc/config/riscv/riscv-zicfilp.cc)
- [gcc/config/riscv/riscv.cc](gcc/config/riscv/riscv.cc)
- [gcc/config/riscv/riscv.h](gcc/config/riscv/riscv.h)
- [gcc/config/riscv/riscv.md](gcc/config/riscv/riscv.md)
- [gcc/config/riscv/riscv.opt](gcc/config/riscv/riscv.opt)
- [gcc/config/riscv/riscv_vector.h](gcc/config/riscv/riscv_vector.h)
- [gcc/config/riscv/sync-rvwmo.md](gcc/config/riscv/sync-rvwmo.md)
- [gcc/config/riscv/sync-ztso.md](gcc/config/riscv/sync-ztso.md)
- [gcc/config/riscv/sync.md](gcc/config/riscv/sync.md)
- [gcc/config/riscv/t-riscv](gcc/config/riscv/t-riscv)
- [gcc/config/riscv/thead.cc](gcc/config/riscv/thead.cc)
- [gcc/config/riscv/tt-ascalon-d8.md](gcc/config/riscv/tt-ascalon-d8.md)
- [gcc/config/riscv/vector-iterators.md](gcc/config/riscv/vector-iterators.md)
- [gcc/config/riscv/vector.md](gcc/config/riscv/vector.md)
- [gcc/config/riscv/zicond.md](gcc/config/riscv/zicond.md)
- [gcc/doc/riscv-ext.texi](gcc/doc/riscv-ext.texi)
- [gcc/doc/riscv-mcpu.texi](gcc/doc/riscv-mcpu.texi)
- [gcc/doc/riscv-mtune.texi](gcc/doc/riscv-mtune.texi)
- [gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C](gcc/testsuite/g++.target/riscv/rvv/base/pr122448.C)
- [gcc/testsuite/gcc.target/riscv/czero-bext.c](gcc/testsuite/gcc.target/riscv/czero-bext.c)
- [gcc/testsuite/gcc.target/riscv/load-zalasr.c](gcc/testsuite/gcc.target/riscv/load-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load.c](gcc/testsuite/gcc.target/riscv/load.c)
- [gcc/testsuite/gcc.target/riscv/load32-zalasr.c](gcc/testsuite/gcc.target/riscv/load32-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/load32.c](gcc/testsuite/gcc.target/riscv/load32.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p550.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c](gcc/testsuite/gcc.target/riscv/mcpu-sifive-p870-d.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-a100.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c](gcc/testsuite/gcc.target/riscv/mcpu-spacemit-x60.c)
- [gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c](gcc/testsuite/gcc.target/riscv/mcpu-xt-c9501fdvt.c)
- [gcc/testsuite/gcc.target/riscv/multilib.exp](gcc/testsuite/gcc.target/riscv/multilib.exp)
- [gcc/testsuite/gcc.target/riscv/pr108031.c](gcc/testsuite/gcc.target/riscv/pr108031.c)
- [gcc/testsuite/gcc.target/riscv/pr121982.c](gcc/testsuite/gcc.target/riscv/pr121982.c)
- [gcc/testsuite/gcc.target/riscv/pr123313.c](gcc/testsuite/gcc.target/riscv/pr123313.c)
- [gcc/testsuite/gcc.target/riscv/pr124009.c](gcc/testsuite/gcc.target/riscv/pr124009.c)
- [gcc/testsuite/gcc.target/riscv/pr124984.c](gcc/testsuite/gcc.target/riscv/pr124984.c)
- [gcc/testsuite/gcc.target/riscv/pr126245-negcc.c](gcc/testsuite/gcc.target/riscv/pr126245-negcc.c)
- [gcc/testsuite/gcc.target/riscv/pr126873.c](gcc/testsuite/gcc.target/riscv/pr126873.c)
- [gcc/testsuite/gcc.target/riscv/pr127374.c](gcc/testsuite/gcc.target/riscv/pr127374.c)
- [gcc/testsuite/gcc.target/riscv/pr57650.c](gcc/testsuite/gcc.target/riscv/pr57650.c)
- [gcc/testsuite/gcc.target/riscv/predef-__riscv_v_intrinsic.c](gcc/testsuite/gcc.target/riscv/predef-__riscv_v_intrinsic.c)
- [gcc/testsuite/gcc.target/riscv/predef-smt-1.c](gcc/testsuite/gcc.target/riscv/predef-smt-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-4.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/early-break-5.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr122445.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr122445.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr123910.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr125670.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126049.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr126550.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127484.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/pr127547.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/ternop/pr126932.c)
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/zvabd-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c](gcc/testsuite/gcc.target/riscv/rvv/base/intrinsic-detection.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr114017-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr114017-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122270-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-1.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122656-2.c)
- [gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c](gcc/testsuite/gcc.target/riscv/rvv/base/pr122869.c)
- [gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c](gcc/testsuite/gcc.target/riscv/rvv/vsetvl/ffload-3.c)
- [gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c](gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr114194-rv32.c)
- [gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr125395.c](gcc/testsuite/gcc.target/riscv/rvv/xtheadvector/pr125395.c)
- [gcc/testsuite/gcc.target/riscv/smcdeleg-version.c](gcc/testsuite/gcc.target/riscv/smcdeleg-version.c)
- [gcc/testsuite/gcc.target/riscv/smctr-version.c](gcc/testsuite/gcc.target/riscv/smctr-version.c)
- [gcc/testsuite/gcc.target/riscv/ssccfg-version.c](gcc/testsuite/gcc.target/riscv/ssccfg-version.c)
- [gcc/testsuite/gcc.target/riscv/ssctr-version.c](gcc/testsuite/gcc.target/riscv/ssctr-version.c)
- [gcc/testsuite/gcc.target/riscv/ssqosid-version.c](gcc/testsuite/gcc.target/riscv/ssqosid-version.c)
- [gcc/testsuite/gcc.target/riscv/store-zalasr.c](gcc/testsuite/gcc.target/riscv/store-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/store.c](gcc/testsuite/gcc.target/riscv/store.c)
- [gcc/testsuite/gcc.target/riscv/store32-zalasr.c](gcc/testsuite/gcc.target/riscv/store32-zalasr.c)
- [gcc/testsuite/gcc.target/riscv/svrsw60t59b-version.c](gcc/testsuite/gcc.target/riscv/svrsw60t59b-version.c)
- [gcc/testsuite/gcc.target/riscv/target-attr-bad-11.c](gcc/testsuite/gcc.target/riscv/target-attr-bad-11.c)
- [gcc/testsuite/gcc.target/riscv/ziccamoc-version.c](gcc/testsuite/gcc.target/riscv/ziccamoc-version.c)
- [libgcc/config/riscv/feature_bits.c](libgcc/config/riscv/feature_bits.c)

</details>



## Purpose and Scope
This page documents the ISA extension management, `-march` string parsing, processor core definition, architecture profiles, and performance cost modeling infrastructure in the GCC RISC-V backend. It covers how extensions are declared in `riscv-ext.def`, parsed and validated in `riscv-common.cc`, mapped to target options via `riscv-ext.opt`, and utilized alongside microarchitectural cost models in `riscv.cc` and `riscv-cores.def`.

Sources: [gcc/config/riscv/riscv-ext.def:1-72](), [gcc/common/config/riscv/riscv-common.cc:1-225](), [gcc/config/riscv/riscv.cc:298-322]()

---

## 1. RISC-V Extension Definitions (`riscv-ext.def`)
The declarative backbone for RISC-V ISA extensions in GCC is `riscv-ext.def`. Each extension is defined using the `DEFINE_RISCV_EXT` macro, capturing metadata like its name, uppercase macro prefix, description, dependencies, supported specification versions, option grouping, feature bitmask positions, and extra flags (such as `EXT_FLAG_MACRO`).

```mermaid
graph TB
    subgraph "Definition Space"
        DEF["riscv-ext.def<br/>DEFINE_RISCV_EXT()"]
    end
    
    subgraph "Generation Pipeline"
        GENOPT["gen-riscv-ext-opt.cc"]
        GENTEXI["gen-riscv-ext-texi.cc"]
    end
    
    subgraph "Code Entity Space"
        OPT["riscv-ext.opt<br/>TargetVariable & Mask()"]
        TEXI["riscv-ext.texi<br/>Documentation Multitable"]
        COMMON["riscv-common.cc<br/>riscv_ext_infos map"]
    end
    
    DEF --> GENOPT --> OPT
    DEF --> GENTEXI --> TEXI
    DEF --> COMMON
```
Sources: [gcc/config/riscv/riscv-ext.def:22-72](), [gcc/config/riscv/riscv-ext.opt:25-124](), [gcc/common/config/riscv/riscv-common.cc:199-215]()

The `DEFINE_RISCV_EXT` macro fields include:
- `NAME`: String name (e.g. `"i"`, `"zba"`).
- `UPPERCASE_NAME`: Macro identifier (e.g. `RVI`, `ZBA`, `RVV`).
- `FULL_NAME`: Human-readable description.
- `DEP_EXTS`: Dependent extensions or predicate functions.
- `SUPPORTED_VERSIONS`: List of supported major/minor versions and ISA spec classes.
- `FLAG_GROUP`: Target variable group (`base`, `zi`, `zb`, `zk`, `zvb`, etc.).
- `BITMASK_GROUP_ID` & `BITMASK_BIT_POSITION`: C API feature bits mapping.
- `EXTRA_EXTENSION_FLAGS`: Modifiers like `EXT_FLAG_MACRO`.

Sources: [gcc/config/riscv/riscv-ext.def:22-72]()

---

## 2. `-march` Parsing and Extension Management (`riscv-common.cc`)
The driver and frontend process architecture strings (`-march=...`) using common hooks located in `gcc/common/config/riscv/riscv-common.cc`. The extension metadata from `riscv-ext.def` populates the global `riscv_ext_infos` unordered map.

```mermaid
graph TB
    subgraph "Natural Language Space"
        MARCH["-march=rv64gc_zba"]
    end
    
    subgraph "Code Entity Space (riscv-common.cc)"
        PARSE["riscv_subset_list::parse()"]
        MAP["riscv_ext_infos<br/>std::unordered_map<std::string, riscv_ext_info_t>"]
        IMPLIED["riscv_ext_info_t::apply_implied_ext()"]
        OPTS["riscv_ext_info_t::set_opts(gcc_options *opts)"]
    end
    
    subgraph "Target Options (riscv-ext.opt)"
        MASK["riscv_base_subext<br/>riscv_zb_subext<br/>MASK_ZBA"]
    end
    
    MARCH --> PARSE
    PARSE --> MAP
    MAP --> IMPLIED
    IMPLIED --> OPTS
    OPTS --> MASK
```
Sources: [gcc/common/config/riscv/riscv-common.cc:116-215](), [gcc/config/riscv/riscv-ext.opt:25-124]()

Key data structures and methods in `riscv-common.cc`:
- `struct riscv_version_t`: Tracks major/minor version and ISA spec class [gcc/common/config/riscv/riscv-common.cc:75-87]().
- `struct riscv_implied_info_t`: Manages extension dependencies and dynamic predicates [gcc/common/config/riscv/riscv-common.cc:90-110]().
- `class riscv_ext_info_t`: Encapsulates extension flags, supported versions, and option setting logic (`set_opts`, `clean_opts`, `check_opts`) [gcc/common/config/riscv/riscv-common.cc:117-197]().

Sources: [gcc/common/config/riscv/riscv-common.cc:75-197]()

---

## 3. Processor Models and Profiles (`riscv-cores.def`)
Processor tuning targets and core configurations are maintained in `gcc/config/riscv/riscv-cores.def` via the `RISCV_TUNE` and `RISCV_CORE` macros.

```mermaid
graph LR
    subgraph "Definitions (riscv-cores.def)"
        TUNE["RISCV_TUNE(TUNE_NAME, PIPELINE_MODEL, TUNE_INFO)"]
        CORE["RISCV_CORE(CORE_NAME, ARCH, MICRO_ARCH, MVENDORID, MARCHID, MIMPID)"]
    end
    
    subgraph "Backend Code (riscv.cc)"
        INFOTABLE["riscv_tune_info_table[]"]
        PARAM["struct riscv_tune_param"]
    end
    
    subgraph "Options"
        MCPU["-mcpu="]
        MTUNE["-mtune="]
    end
    
    MCPU --> CORE --> INFOTABLE
    MTUNE --> TUNE --> INFOTABLE
    INFOTABLE --> PARAM
```
Sources: [gcc/config/riscv/riscv-cores.def:20-109]()

Each `RISCV_TUNE` entry links a microarchitecture name (e.g., `"sifive-p600-series"`, `"xiangshan-nanhu"`, `"generic-ooo"`) to a pipeline model defined in `riscv.md` and a detailed cost model structure (`sifive_p870_tune_info`, `xiangshan_nanhu_tune_info`, etc.) in `riscv.cc`. `RISCV_CORE` maps specific hardware IDs (`mvendorid`, `marchid`, `mimpid`) to core names for `-mcpu=native` probing.

Sources: [gcc/config/riscv/riscv-cores.def:20-109](), [gcc/config/riscv/riscv.cc:464-711]()

---

## 4. Performance Cost Models and Tuning Infrastructure (`riscv.cc`)
Code generation and RTL optimization passes query the active performance cost model through target hooks and helper functions implemented in `gcc/config/riscv/riscv.cc`.

```mermaid
graph TB
    subgraph "Tuning Selection"
        CLI["-mtune/-mcpu Options"]
        DEFAULT["riscv_default_mtune()"]
        PARSE["riscv_parse_tune()"]
    end
    
    subgraph "Tuning Tables"
        TABLE["riscv_tune_info_table[]"]
        CORES["riscv-cores.def"]
    end
    
    subgraph "Cost Models"
        PARAM["riscv_tune_param"]
        FP_COSTS["fp_add, fp_mul, fp_div"]
        INT_COSTS["int_mul, int_div"]
        MEM_COSTS["memory_cost, branch_cost"]
        VECOSTS["cpu_vector_cost"]
        FUSION["fusible_ops"]
    end
    
    subgraph "Optimization Decisions"
        INSNCOST["riscv_insn_cost()"]
        RTXCOST["riscv_rtx_costs()"]
        SCHED["Instruction Scheduling"]
        IFCONV["If-Conversion"]
    end
    
    CLI --> PARSE
    DEFAULT --> PARSE
    PARSE --> TABLE
    CORES --> TABLE
    TABLE --> PARAM
    
    PARAM --> FP_COSTS
    PARAM --> INT_COSTS
    PARAM --> MEM_COSTS
    PARAM --> VECOSTS
    PARAM --> FUSION
    
    FP_COSTS --> RTXCOST
    INT_COSTS --> RTXCOST
    MEM_COSTS --> RTXCOST
    VECOSTS --> RTXCOST
    FUSION --> SCHED
    
    RTXCOST --> INSNCOST
    INSNCOST --> IFCONV
```
Sources: [gcc/config/riscv/riscv.cc:298-322](), [gcc/config/riscv/riscv.cc:836-840](), [gcc/config/riscv/riscv.cc:919-936]()

### Tuning Parameter Structure (`riscv_tune_param`)
The `riscv_tune_param` struct defines processor-specific weights:
- Integer and floating-point execution latencies (`int_mul`, `int_div`, `fp_add`, `fp_mul`, `fp_div`) [gcc/config/riscv/riscv.cc:298-322]().
- Issue rate and branch penalty (`issue_rate`, `branch_cost`, `memory_cost`) [gcc/config/riscv/riscv.cc:298-322]().
- Vector execution costs (`vec_costs`) and memory alignment policies [gcc/config/riscv/riscv.cc:396-461]().
- Instruction macro-fusion pairs (`fusible_ops`) [gcc/config/riscv/riscv.cc:277-294]().

Sources: [gcc/config/riscv/riscv.cc:298-322]()

---

