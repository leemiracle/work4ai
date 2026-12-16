<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · extra page PowerPC, LoongArch, MIPS, and S/390 · fetched 2026-11-17 -->

# PowerPC, LoongArch, MIPS, and S/390

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gcc/ada/link.c](gcc/ada/link.c)
- [gcc/c-family/c-opts.cc](gcc/c-family/c-opts.cc)
- [gcc/c-family/c.opt](gcc/c-family/c.opt)
- [gcc/collect-utils.cc](gcc/collect-utils.cc)
- [gcc/collect-utils.h](gcc/collect-utils.h)
- [gcc/collect2.cc](gcc/collect2.cc)
- [gcc/common.opt](gcc/common.opt)
- [gcc/config/aarch64/aarch64-cores.def](gcc/config/aarch64/aarch64-cores.def)
- [gcc/config/aarch64/aarch64-cost-tables.h](gcc/config/aarch64/aarch64-cost-tables.h)
- [gcc/config/aarch64/aarch64-tune.md](gcc/config/aarch64/aarch64-tune.md)
- [gcc/config/aarch64/tuning_models/cortexa320.h](gcc/config/aarch64/tuning_models/cortexa320.h)
- [gcc/config/aarch64/tuning_models/hip12.h](gcc/config/aarch64/tuning_models/hip12.h)
- [gcc/config/epiphany/epiphany.h](gcc/config/epiphany/epiphany.h)
- [gcc/config/loongarch/constraints.md](gcc/config/loongarch/constraints.md)
- [gcc/config/loongarch/larchintrin.h](gcc/config/loongarch/larchintrin.h)
- [gcc/config/loongarch/lasx.md](gcc/config/loongarch/lasx.md)
- [gcc/config/loongarch/lasxintrin.h](gcc/config/loongarch/lasxintrin.h)
- [gcc/config/loongarch/loongarch-builtins.cc](gcc/config/loongarch/loongarch-builtins.cc)
- [gcc/config/loongarch/loongarch-c.cc](gcc/config/loongarch/loongarch-c.cc)
- [gcc/config/loongarch/loongarch-ftypes.def](gcc/config/loongarch/loongarch-ftypes.def)
- [gcc/config/loongarch/loongarch-opts.cc](gcc/config/loongarch/loongarch-opts.cc)
- [gcc/config/loongarch/loongarch-opts.h](gcc/config/loongarch/loongarch-opts.h)
- [gcc/config/loongarch/loongarch-protos.h](gcc/config/loongarch/loongarch-protos.h)
- [gcc/config/loongarch/loongarch.cc](gcc/config/loongarch/loongarch.cc)
- [gcc/config/loongarch/loongarch.h](gcc/config/loongarch/loongarch.h)
- [gcc/config/loongarch/loongarch.md](gcc/config/loongarch/loongarch.md)
- [gcc/config/loongarch/lsx.md](gcc/config/loongarch/lsx.md)
- [gcc/config/loongarch/predicates.md](gcc/config/loongarch/predicates.md)
- [gcc/config/loongarch/simd.md](gcc/config/loongarch/simd.md)
- [gcc/config/loongarch/sync.md](gcc/config/loongarch/sync.md)
- [gcc/config/mips/constraints.md](gcc/config/mips/constraints.md)
- [gcc/config/mips/driver-native.cc](gcc/config/mips/driver-native.cc)
- [gcc/config/mips/mips-cpus.def](gcc/config/mips/mips-cpus.def)
- [gcc/config/mips/mips-ftypes.def](gcc/config/mips/mips-ftypes.def)
- [gcc/config/mips/mips-protos.h](gcc/config/mips/mips-protos.h)
- [gcc/config/mips/mips-tables.opt](gcc/config/mips/mips-tables.opt)
- [gcc/config/mips/mips.cc](gcc/config/mips/mips.cc)
- [gcc/config/mips/mips.h](gcc/config/mips/mips.h)
- [gcc/config/mips/mips.md](gcc/config/mips/mips.md)
- [gcc/config/mips/mips.opt](gcc/config/mips/mips.opt)
- [gcc/config/mips/predicates.md](gcc/config/mips/predicates.md)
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
- [gcc/config/s390/s390.cc](gcc/config/s390/s390.cc)
- [gcc/config/s390/s390.h](gcc/config/s390/s390.h)
- [gcc/config/s390/s390.md](gcc/config/s390/s390.md)
- [gcc/config/s390/vector.md](gcc/config/s390/vector.md)
- [gcc/cp/contracts.cc](gcc/cp/contracts.cc)
- [gcc/cp/contracts.h](gcc/cp/contracts.h)
- [gcc/defaults.h](gcc/defaults.h)
- [gcc/doc/extend.texi](gcc/doc/extend.texi)
- [gcc/doc/hostconfig.texi](gcc/doc/hostconfig.texi)
- [gcc/doc/ifn.texi](gcc/doc/ifn.texi)
- [gcc/doc/invoke.texi](gcc/doc/invoke.texi)
- [gcc/opts.cc](gcc/opts.cc)
- [gcc/rtlanal.cc](gcc/rtlanal.cc)
- [gcc/testsuite/c-c++-common/pr127153.c](gcc/testsuite/c-c++-common/pr127153.c)
- [gcc/testsuite/g++.dg/cpp26/cplusplus.C](gcc/testsuite/g++.dg/cpp26/cplusplus.C)
- [gcc/testsuite/g++.dg/cpp29/cplusplus.C](gcc/testsuite/g++.dg/cpp29/cplusplus.C)
- [gcc/testsuite/g++.target/loongarch/pr117575.C](gcc/testsuite/g++.target/loongarch/pr117575.C)
- [gcc/testsuite/g++.target/mips/pr126484.C](gcc/testsuite/g++.target/mips/pr126484.C)
- [gcc/testsuite/gcc.dg/autopar/runtime-auto.c](gcc/testsuite/gcc.dg/autopar/runtime-auto.c)
- [gcc/testsuite/gcc.dg/pr121852.c](gcc/testsuite/gcc.dg/pr121852.c)
- [gcc/testsuite/gcc.dg/pr126667.c](gcc/testsuite/gcc.dg/pr126667.c)
- [gcc/testsuite/gcc.dg/torture/pr120144.c](gcc/testsuite/gcc.dg/torture/pr120144.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr123311-1.c](gcc/testsuite/gcc.dg/tree-ssa/pr123311-1.c)
- [gcc/testsuite/gcc.dg/tree-ssa/pr123311-2.c](gcc/testsuite/gcc.dg/tree-ssa/pr123311-2.c)
- [gcc/testsuite/gcc.misc-tests/pr111527.exp](gcc/testsuite/gcc.misc-tests/pr111527.exp)
- [gcc/testsuite/gcc.target/loongarch/bitreverse-la32r.c](gcc/testsuite/gcc.target/loongarch/bitreverse-la32r.c)
- [gcc/testsuite/gcc.target/loongarch/la32/and.c](gcc/testsuite/gcc.target/loongarch/la32/and.c)
- [gcc/testsuite/gcc.target/loongarch/la32/la32.exp](gcc/testsuite/gcc.target/loongarch/la32/la32.exp)
- [gcc/testsuite/gcc.target/loongarch/la64/bitreverse.c](gcc/testsuite/gcc.target/loongarch/la64/bitreverse.c)
- [gcc/testsuite/gcc.target/loongarch/la64/spaceship.c](gcc/testsuite/gcc.target/loongarch/la64/spaceship.c)
- [gcc/testsuite/gcc.target/loongarch/pr125049.c](gcc/testsuite/gcc.target/loongarch/pr125049.c)
- [gcc/testsuite/gcc.target/loongarch/ssp-ilp32.c](gcc/testsuite/gcc.target/loongarch/ssp-ilp32.c)
- [gcc/testsuite/gcc.target/loongarch/vect-mode-tieable.c](gcc/testsuite/gcc.target/loongarch/vect-mode-tieable.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/dot-prod-mixed-signedness.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/dot-prod-mixed-signedness.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-builtin.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-builtin.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-vec-init-2.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-vec-init-2.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-xvldi-2.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/lasx-xvldi-2.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/pr123766.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/pr123766.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/pr125057.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/pr125057.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-concat-128-256-result.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-concat-128-256-result.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-concat-128-256.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-concat-128-256.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-extract-256-128-result.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-extract-256-128-result.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-extract-256-128.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-extract-256-128.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-insert-128-256-result.c](gcc/testsuite/gcc.target/loongarch/vector/lasx/vect-insert-128-256-result.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-builtin.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-builtin.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-mov-2.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-mov-2.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-vec-construct-opt.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-vec-construct-opt.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-vldi-2.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/lsx-vldi-2.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/pr123766.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/pr123766.c)
- [gcc/testsuite/gcc.target/loongarch/vector/lsx/pr126200.c](gcc/testsuite/gcc.target/loongarch/vector/lsx/pr126200.c)
- [gcc/testsuite/gcc.target/mips/bswap-7.c](gcc/testsuite/gcc.target/mips/bswap-7.c)
- [gcc/testsuite/gcc.target/mips/frame-barrier-1.c](gcc/testsuite/gcc.target/mips/frame-barrier-1.c)
- [gcc/testsuite/gcc.target/mips/max-1.c](gcc/testsuite/gcc.target/mips/max-1.c)
- [gcc/testsuite/gcc.target/mips/min-1.c](gcc/testsuite/gcc.target/mips/min-1.c)
- [gcc/testsuite/gcc.target/mips/mips16e2-cache.c](gcc/testsuite/gcc.target/mips/mips16e2-cache.c)
- [gcc/testsuite/gcc.target/mips/mips16e2-cmov.c](gcc/testsuite/gcc.target/mips/mips16e2-cmov.c)
- [gcc/testsuite/gcc.target/mips/mips16e2-gp.c](gcc/testsuite/gcc.target/mips/mips16e2-gp.c)
- [gcc/testsuite/gcc.target/mips/mips16e2.c](gcc/testsuite/gcc.target/mips/mips16e2.c)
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
- [gcc/testsuite/gcc.target/riscv/rvv/autovec/reduc/pr123501.c](gcc/testsuite/gcc.target/riscv/rvv/autovec/reduc/pr123501.c)
- [gcc/testsuite/gcc.target/s390/clz-ctz-1.c](gcc/testsuite/gcc.target/s390/clz-ctz-1.c)
- [gcc/testsuite/gcc.target/s390/fminmax-1.c](gcc/testsuite/gcc.target/s390/fminmax-1.c)
- [gcc/testsuite/gcc.target/s390/fminmax-2.c](gcc/testsuite/gcc.target/s390/fminmax-2.c)
- [gcc/testsuite/gcc.target/s390/pr125992.c](gcc/testsuite/gcc.target/s390/pr125992.c)
- [gcc/testsuite/gcc.target/s390/pr126054.c](gcc/testsuite/gcc.target/s390/pr126054.c)
- [gcc/testsuite/gcc.target/s390/pr126667.c](gcc/testsuite/gcc.target/s390/pr126667.c)
- [gcc/testsuite/gcc.target/s390/pr127692-1.c](gcc/testsuite/gcc.target/s390/pr127692-1.c)
- [gcc/testsuite/gcc.target/s390/vector/reduc-minmax-1.c](gcc/testsuite/gcc.target/s390/vector/reduc-minmax-1.c)
- [gcc/testsuite/gcc.target/s390/vector/vmal-1.c](gcc/testsuite/gcc.target/s390/vector/vmal-1.c)
- [gcc/testsuite/gcc.target/s390/vector/vmal-2.c](gcc/testsuite/gcc.target/s390/vector/vmal-2.c)
- [gcc/testsuite/gcc.target/s390/vxe3/vcmp-1.c](gcc/testsuite/gcc.target/s390/vxe3/vcmp-1.c)
- [gcc/testsuite/gcc.target/s390/zvector/vec_perm-1.c](gcc/testsuite/gcc.target/s390/zvector/vec_perm-1.c)
- [gcc/testsuite/lib/g++-dg.exp](gcc/testsuite/lib/g++-dg.exp)
- [gcc/tree-parloops.cc](gcc/tree-parloops.cc)
- [include/libiberty.h](include/libiberty.h)
- [libgcc/config/mips/linux-unwind.h](libgcc/config/mips/linux-unwind.h)
- [libiberty/argv.c](libiberty/argv.c)

</details>



This page details the implementation of backend code generation for several architectures: PowerPC (rs6000), LoongArch, MIPS, and S/390. It covers specific features like PowerPC's Matrix Multiply Assist (MMA), Vector Scalar eXtension (VSX), Table of Contents (TOC) management, and builtin function generation. For LoongArch, it describes support for Loongson SIMD eXtension (LSX) and Loongson Advanced SIMD eXtension (LASX). For MIPS and S/390, the focus is on their respective vector processing capabilities.

## PowerPC (rs6000) Backend

The PowerPC backend, identified as `rs6000` in GCC, is implemented primarily in `gcc/config/rs6000/rs6000.cc` [gcc/config/rs6000/rs6000.cc:1-29674](). This file contains the core logic for instruction selection, register allocation, ABI compliance, and handling of architecture-specific features.

### Matrix Multiply Assist (MMA)

MMA is a PowerPC feature designed to accelerate matrix operations. Support for MMA is enabled via the `-mmma` option [gcc/config/rs6000/rs6000-builtin.cc:139-141](). Builtin functions related to MMA are defined in `gcc/config/rs6000/rs6000-builtins.def` and handled in `gcc/config/rs6000/rs6000-builtin.cc`. The machine description patterns for MMA instructions are found in `gcc/config/rs6000/mma.md`.

### Vector Scalar eXtension (VSX)

VSX provides enhanced vector processing capabilities on PowerPC. The `-mvsx` option enables VSX support [gcc/config/rs6000/rs6000-builtin.cc:93-95](). The `rs6000_vector_unit` array tracks the vector unit used for different machine modes [gcc/config/rs6000/rs6000.cc:179-180](). Builtin functions for VSX are managed similarly to MMA, with definitions in `rs6000-builtins.def` and implementation in `rs6000-builtin.cc`.

### Table of Contents (TOC)

On PowerPC, especially in 64-bit environments, the Table of Contents (TOC) is used for addressing global data and functions. The `toc_initialized` and `need_toc_init` flags in `rs6000.cc` manage the state of TOC initialization [gcc/config/rs6000/rs6000.cc:162-163](). The `toc_section` variable points to the section where the TOC resides [gcc/config/rs6000/rs6000.cc:178]().

### Builtin Function Generation

The PowerPC backend provides extensive support for target-specific builtin functions. These builtins are defined in `gcc/config/rs6000/rs6000-builtins.def` and `gcc/config/rs6000/rs6000-overload.def`. The `rs6000_builtin_is_supported` function [gcc/config/rs6000/rs6000-builtin.cc:164-217]() checks if a given builtin is supported by the current target configuration (e.g., CPU type, enabled extensions). If a builtin is used without the necessary options, `rs6000_invalid_builtin` [gcc/config/rs6000/rs6000-builtin.cc:68-160]() issues an error.

#### PowerPC Builtin Function Flow
```mermaid
graph TD
    A[Source Code] --> B{Call to PowerPC Builtin};
    B --> C{Frontend (e.g., C/C++)};
    C --> D[GIMPLE IR];
    D --> E{Builtin Expansion Pass};
    E -- Calls targetm.builtin_function_vectorized --> F{rs6000_builtin_md_vectorized_function};
    F -- Checks rs6000_builtin_is_supported --> G{Target Configuration};
    G -- If supported --> H[Generate RTL for Builtin];
    G -- If not supported --> I[rs6000_invalid_builtin (Error)];
    H --> J[RTL Optimizations];
    J --> K[Instruction Selection];
    K --> L[Assembly Output];

    subgraph rs6000-builtin.cc
        F; G; I;
    end
    subgraph rs6000.cc
        H;
    end
    subgraph rs6000-builtins.def
        B;
    end
```
Sources:
* [gcc/config/rs6000/rs6000.cc:1-29674]()
* [gcc/config/rs6000/rs6000-builtin.cc:68-160]()
* [gcc/config/rs6000/rs6000-builtin.cc:164-217]()
* [gcc/config/rs6000/rs6000-builtin.cc:139-141]()
* [gcc/config/rs6000/rs6000-builtin.cc:93-95]()
* [gcc/config/rs6000/rs6000.cc:179-180]()
* [gcc/config/rs6000/rs6000.cc:162-163]()
* [gcc/config/rs6000/rs6000.cc:178]()
* `gcc/config/rs6000/rs6000-builtins.def`
* `gcc/config/rs6000/rs6000-overload.def`
* `gcc/config/rs6000/mma.md`

## LoongArch Backend

The LoongArch backend is implemented in `gcc/config/loongarch/loongarch.cc` [gcc/config/loongarch/loongarch.cc:1-12514]() and its machine description file `gcc/config/loongarch/loongarch.md` [gcc/config/loongarch/loongarch.md:1-5157](). It supports various features of the LoongArch architecture, including its vector extensions.

### Loongson SIMD eXtension (LSX)

LSX is a 128-bit SIMD instruction set for LoongArch. The machine description patterns for LSX instructions are defined in `gcc/config/loongarch/lsx.md` [gcc/config/loongarch/lsx.md:1-3186](). This file defines `unspec` values for various LSX operations, such as `UNSPEC_LSX_VAVG_S`, `UNSPEC_LSX_VBITCLR`, and `UNSPEC_LSX_VFCVT` [gcc/config/loongarch/lsx.md:22-113](). It also defines mode iterators like `LSX_D`, `LSX_W`, and `ILSX_WHB` for different vector types [gcc/config/loongarch/lsx.md:129-145](), and attributes like `lsxfmt` for instruction suffixes [gcc/config/loongarch/lsx.md:201-207]().

### Loongson Advanced SIMD eXtension (LASX)

LASX is a 256-bit SIMD instruction set, an extension to LSX. Its instruction patterns and `unspec` values are defined in `gcc/config/loongarch/lasx.md` [gcc/config/loongarch/lasx.md:1-3781](). Similar to LSX, LASX defines its own set of `unspec` values (e.g., `UNSPEC_LASX_XVAVG_S`, `UNSPEC_LASX_XVFCLASS`) [gcc/config/loongarch/lasx.md:23-124](), mode iterators (e.g., `LASX_D`, `LASX_WD`, `ILASX_WHB`) [gcc/config/loongarch/lasx.md:127-143](), and attributes (e.g., `lasxfmt`, `flasxfmt`) [gcc/config/loongarch/lasx.md:218-224]() for handling 256-bit vector operations.

#### LoongArch Vector Extension Processing
```mermaid
graph TD
    A[Source Code] --> B{Vector Intrinsic Call};
    B --> C{LoongArch Frontend};
    C --> D[GIMPLE IR (VECTOR_CST, VEC_PERM_EXPR, etc.)];
    D --> E{RTL Expansion (expand_expr)};
    E -- Uses loongarch.md, lsx.md, lasx.md --> F{Instruction Selection};
    F -- For LSX --> G[LSX RTL Patterns];
    F -- For LASX --> H[LASX RTL Patterns];
    G --> I[LSX Assembly];
    H --> J[LASX Assembly];
    I --> K[Final Assembly];
    J --> K;

    subgraph gcc/config/loongarch/
        F; G; H;
        loongarch.md; lsx.md; lasx.md;
    end
    subgraph gcc/config/loongarch/loongarch.cc
        E;
    end
```
Sources:
* [gcc/config/loongarch/loongarch.cc:1-12514]()
* [gcc/config/loongarch/loongarch.md:1-5157]()
* [gcc/config/loongarch/lsx.md:1-3186]()
* [gcc/config/loongarch/lsx.md:22-113]()
* [gcc/config/loongarch/lsx.md:129-145]()
* [gcc/config/loongarch/lsx.md:201-207]()
* [gcc/config/loongarch/lasx.md:1-3781]()
* [gcc/config/loongarch/lasx.md:23-124]()
* [gcc/config/loongarch/lasx.md:127-143]()
* [gcc/config/loongarch/lasx.md:218-224]()

## MIPS Backend

The MIPS backend is implemented in `gcc/config/mips/mips.cc` and `gcc/config/mips/mips.md`. It supports various MIPS architectures and extensions. The `mips.h` header defines target-specific macros and configurations.

Vector support in MIPS typically refers to MIPS SIMD Architecture (MSA). The `mips.md` file contains instruction patterns for MSA operations. The `mips.cc` file handles the ABI, register usage, and specific optimizations for MIPS processors.

Sources:
* `gcc/config/mips/mips.cc`
* `gcc/config/mips/mips.md`
* `gcc/config/mips/mips.h`

## S/390 Backend

The S/390 (IBM Z) backend is implemented in `gcc/config/s390/s390.cc` [gcc/config/s390/s390.cc:1-18731]() and `gcc/config/s390/s390.md` [gcc/config/s390/s390.md:1-11918](). It provides support for the IBM Z architecture, including its vector facility.

### Vector Support

The S/390 vector facility provides 128-bit vector registers and instructions. Vector-related `unspec` values are defined in `s390.md`, such as `UNSPEC_VEC_SMULT_EVEN`, `UNSPEC_VEC_GATHER`, `UNSPEC_VEC_PACK`, and `UNSPEC_VEC_PERM` [gcc/config/s390/s390.md:142-257](). The `gcc/config/s390/vector.md` file contains specific machine description patterns for vector instructions.

The `s390.cc` file contains functions that manage vector register allocation, vector ABI, and cost models for different S/390 processors (e.g., `z900_cost`, `z990_cost`) [gcc/config/s390/s390.cc:142-203](). The `s390.h` header defines architecture-specific constants and macros.

Sources:
* [gcc/config/s390/s390.cc:1-18731]()
* [gcc/config/s390/s390.md:1-11918]()
* [gcc/config/s390/s390.md:142-257]()
* [gcc/config/s390/s390.cc:142-203]()
* `gcc/config/s390/vector.md`
* `gcc/config/s390/s390.h`

---

