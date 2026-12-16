<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 7 Runtime Libraries · fetched 2026-11-17 -->

# Runtime Libraries

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/cuda/cuda.h](include/cuda/cuda.h)
- [include/demangle.h](include/demangle.h)
- [include/doubly-linked-list.h](include/doubly-linked-list.h)
- [include/floatformat.h](include/floatformat.h)
- [include/gcc-cp-fe.def](include/gcc-cp-fe.def)
- [include/hsa.h](include/hsa.h)
- [include/hsa_ext_amd.h](include/hsa_ext_amd.h)
- [include/longlong.h](include/longlong.h)
- [include/plugin-api.h](include/plugin-api.h)
- [include/splay-tree.h](include/splay-tree.h)
- [libgcc/ChangeLog](libgcc/ChangeLog)
- [libgomp/config/accel/target-indirect.c](libgomp/config/accel/target-indirect.c)
- [libgomp/config/accel/target-indirect.h](libgomp/config/accel/target-indirect.h)
- [libgomp/config/gcn/allocator.c](libgomp/config/gcn/allocator.c)
- [libgomp/config/gcn/team.c](libgomp/config/gcn/team.c)
- [libgomp/config/nvptx/allocator.c](libgomp/config/nvptx/allocator.c)
- [libgomp/config/nvptx/team.c](libgomp/config/nvptx/team.c)
- [libgomp/env.c](libgomp/env.c)
- [libgomp/libgomp-plugin.h](libgomp/libgomp-plugin.h)
- [libgomp/libgomp.h](libgomp/libgomp.h)
- [libgomp/libgomp.texi](libgomp/libgomp.texi)
- [libgomp/oacc-host.c](libgomp/oacc-host.c)
- [libgomp/oacc-init.c](libgomp/oacc-init.c)
- [libgomp/oacc-mem.c](libgomp/oacc-mem.c)
- [libgomp/oacc-parallel.c](libgomp/oacc-parallel.c)
- [libgomp/omp.h.in](libgomp/omp.h.in)
- [libgomp/omp_lib.f90.in](libgomp/omp_lib.f90.in)
- [libgomp/omp_lib.h.in](libgomp/omp_lib.h.in)
- [libgomp/plugin/build-target-indirect-htab.h](libgomp/plugin/build-target-indirect-htab.h)
- [libgomp/plugin/cuda-lib.def](libgomp/plugin/cuda-lib.def)
- [libgomp/plugin/plugin-gcn.c](libgomp/plugin/plugin-gcn.c)
- [libgomp/plugin/plugin-nvptx.c](libgomp/plugin/plugin-nvptx.c)
- [libgomp/target.c](libgomp/target.c)
- [libgomp/testsuite/libgomp.c-c++-common/gcn-kernel-launch-no-tvt-alloc.c](libgomp/testsuite/libgomp.c-c++-common/gcn-kernel-launch-no-tvt-alloc.c)
- [libiberty/testsuite/test-doubly-linked-list.c](libiberty/testsuite/test-doubly-linked-list.c)
- [libstdc++-v3/include/bits/version.def](libstdc++-v3/include/bits/version.def)
- [libstdc++-v3/include/bits/version.h](libstdc++-v3/include/bits/version.h)
- [libstdc++-v3/include/std/mdspan](libstdc++-v3/include/std/mdspan)
- [libstdc++-v3/include/std/type_traits](libstdc++-v3/include/std/type_traits)
- [libstdc++-v3/src/c++23/std.cc.in](libstdc++-v3/src/c++23/std.cc.in)
- [libstdc++-v3/testsuite/20_util/variable_templates_for_traits.cc](libstdc++-v3/testsuite/20_util/variable_templates_for_traits.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/at.cc](libstdc++-v3/testsuite/23_containers/mdspan/at.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/extents/custom_integer.cc](libstdc++-v3/testsuite/23_containers/mdspan/extents/custom_integer.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/int_like.h](libstdc++-v3/testsuite/23_containers/mdspan/int_like.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/layout_traits.h](libstdc++-v3/testsuite/23_containers/mdspan/layout_traits.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/class_mandate_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/class_mandate_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/ctors.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/ctors.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/empty.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/empty.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/mapping.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/mapping.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/padded_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_debug_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_debug_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/layouts/stride_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc](libstdc++-v3/testsuite/23_containers/mdspan/mdspan.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/canonical_slices_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/extent_slice_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/generic.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/generic.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left_padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/left_padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right_padded.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/right_padded.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/stride.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/stride.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/testcases.h](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/selections/testcases.h)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/subextents_neg.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_mapping.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_mapping.cc)
- [libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_neg.cc](libstdc++-v3/testsuite/23_containers/mdspan/submdspan/submdspan_neg.cc)

</details>



GCC provides a comprehensive suite of runtime libraries that provide the necessary support for compiled programs. These libraries range from low-level arithmetic helpers and exception handling to full implementations of language standard libraries and parallel programming runtimes.

### Core Runtime Architecture
The runtime libraries act as the bridge between the compiled machine code and the operating system. They handle tasks that are either too complex to inline (like floating-point emulation on soft-float targets) or require global state management (like thread pools for OpenMP).

#### Code-to-System Mapping
The following diagram illustrates how different runtime libraries interface with the generated code and the underlying system.

**Runtime Library Interconnect**
```mermaid
graph TD
    subgraph "Compiled Application"
        APP["Application Binary"]
    end

    subgraph "GCC Runtime Suite"
        LIBGCC["libgcc (Low-level)"]
        LIBSTDC["libstdc++ (C++)"]
        LIBGOMP["libgomp (Parallelism)"]
        LIBSAN["libsanitizer (Security)"]
        LIBFORT["libgfortran (Fortran)"]
        LIBGO["libgo (Go)"]
        LIBPHOBOS["libphobos (D)"]
        LIBGRUST["libgrust (Rust)"]
        LIBGCOBOL["libgcobol (COBOL)"]
        LIBGA68["libga68 (Algol 68)"]
    end

    subgraph "Operating System / Hardware"
        OS["OS Kernel (Pthreads, Memory)"]
        GPU["Accelerator (NVPTX, GCN)"]
    end

    APP --> LIBSTDC
    APP --> LIBGOMP
    APP --> LIBGCC
    APP --> LIBFORT
    APP --> LIBGO
    APP --> LIBPHOBOS
    APP --> LIBGRUST
    APP --> LIBGCOBOL
    APP --> LIBGA68
    APP --> LIBSAN
    
    LIBSTDC --> LIBGCC
    LIBGOMP --> OS
    LIBGOMP --> GPU
    LIBGCC --> OS
    LIBSAN --> OS
```
**Sources:**
- [libgomp/libgomp.texi:37-40]()
- [libstdc++-v3/include/bits/c++config.h:1-50]() (implied infrastructure)

---

### [libgcc — Low-Level Runtime](#7.1)

`libgcc` is the fundamental support library for GCC. It provides "helper" functions for operations that the target processor cannot perform directly in hardware.

*   **Arithmetic Helpers:** Implements soft-float support and multi-word integer arithmetic (e.g., `__divdi3` for 64-bit division on 32-bit systems) [libgcc/ChangeLog:63-65](). It also includes fixed-point arithmetic routines, particularly for embedded targets like AVR [libgcc/ChangeLog:31-35]().
*   **Exception Unwinding:** Contains the DWARF-based unwinder used for C++ and Ada exceptions, with target-specific implementations like those for RS/6000 FreeBSD [libgcc/ChangeLog:104-114]().
*   **Target Specifics:** Extensive use of assembly for performance-critical routines on architectures like AVR [libgcc/ChangeLog:7-12]() and AArch64 [libgcc/ChangeLog:100-102]().

For details, see [libgcc — Low-Level Runtime](#7.1).

---

### [libstdc++ — C++ Standard Library](#7.2)

`libstdc++-v3` is the GNU implementation of the ISO C++ Standard Library. It is a highly optimized, template-heavy library supporting C++98 through C++26.

*   **Feature Tracking:** Uses `version.def` to manage feature-test macros like `__cpp_lib_ranges` and `__cpp_lib_format` [libstdc++-v3/include/bits/version.def:66-100](). The `version.h` file is AutoGen-ed from `version.def` and `version.tpl` [libstdc++-v3/include/bits/version.h:23-27]().
*   **Modern C++:** Includes full support for C++23 modules (`module std`) [libstdc++-v3/src/c++23/std.cc.in:40-45]() and advanced ranges/algorithms [libstdc++-v3/src/c++23/std.cc.in:44-269](). It also provides `mdspan` for multi-dimensional arrays [libstdc++-v3/include/std/mdspan:29-30]().

For details, see [libstdc++ — C++ Standard Library](#7.2).

---

### [libgomp — OpenMP and OpenACC Runtime](#7.3)

`libgomp` handles multi-platform shared-memory parallel programming (OpenMP) and accelerator offloading (OpenACC). It is the GNU implementation of both APIs [libgomp/libgomp.texi:37-40]().

*   **Offloading Infrastructure:** Manages device descriptors (`gomp_device_descr`) and image registration for external accelerators [libgomp/target.c:87-107](). The initialization of offloading plugins is handled by `gomp_init_targets_once` [libgomp/target.c:130-133]().
*   **Plugins:** Implements target-specific logic for AMD GCN [libgomp/plugin/plugin-gcn.c:1-20]() and NVIDIA PTX [libgomp/plugin/plugin-nvptx.c:1-28]() through a plugin architecture. These plugins dynamically load necessary libraries like `libcuda.so.1` for NVPTX [libgomp/plugin/plugin-nvptx.c:129-130]().
*   **Memory Mapping:** Uses splay trees to track host-to-device memory mappings (`gomp_map_lookup`) [libgomp/target.c:207-224]().

For details, see [libgomp — OpenMP and OpenACC Runtime](#7.3).

---

### [libgfortran and Language-Specific Runtimes](#7.4)

Each high-level language supported by GCC typically requires a dedicated runtime for its unique semantics.

*   **libgfortran:** Provides the implementation for Fortran I/O (list-directed and formatted), mathematical intrinsics, and Coarray support via `libcaf`.
*   **Other Runtimes:** Includes `libgo` (Go), `libphobos` (D), `libgrust` (Rust), `libgcobol` (COBOL), and `libga68` (Algol 68).

For details, see [libgfortran and Language-Specific Runtimes](#7.4).

---

### [Sanitizer and Security Libraries](#7.5)

GCC includes a suite of libraries designed to detect programming errors and enforce security policies at runtime.

*   **Sanitizers:** Support for AddressSanitizer (ASan), ThreadSanitizer (TSan), LeakSanitizer (LSan), UndefinedBehaviorSanitizer (UBSan), and HWAddressSanitizer (HWASan).
*   **Security:** `libvtv` for Vtable Verification to prevent C++ devirtualization attacks, and `libitm` for Transactional Memory support.

For details, see [Sanitizer and Security Libraries](#7.5).

---

### [Support Libraries (libiberty, libbacktrace, libffi, zlib, libdecnumber)](#7.6)

Beyond language-specific and core runtimes, GCC also bundles and uses several general-purpose support libraries.

*   **libiberty:** Provides various utility functions, including the C++ demangler.
*   **libbacktrace:** Used for obtaining stack backtraces.
*   **libffi:** A Foreign Function Interface library, allowing calls to functions in other languages.
*   **libatomic:** Provides atomic operations for various architectures.
*   **libquadmath:** Implements quad-precision floating-point arithmetic.
*   **libdecnumber:** Provides decimal floating-point arithmetic.
*   **zlib:** A data compression library, often used for internal data formats.

For details, see [Support Libraries (libiberty, libbacktrace, libffi, zlib, libdecnumber)](#7.6).

---

### Summary of Major Code Entities

The following table summarizes the main runtime libraries, their primary directories, and key code entities or concepts associated with them.

**Runtime Library Overview**
```mermaid
graph TD
    subgraph "GCC Runtime Libraries"
        A[libgcc] --> A1["Arithmetic Helpers (e.g., __divdi3)"]
        A --> A2["Exception Unwinding (DWARF)"]
        A --> A3["Target-specific assembly (e.g., AVR, AArch64)"]

        B[libstdc++] --> B1["C++ Standard Library (Containers, Algorithms)"]
        B --> B2["Feature-test macros (version.def)"]
        B --> B3["C++23 Modules (module std)"]
        B --> B4["ABI Versioning"]

        C[libgomp] --> C1["OpenMP Runtime"]
        C --> C2["OpenACC Runtime"]
        C --> C3["Offloading Infrastructure (gomp_device_descr)"]
        C --> C4["GPU Offloading Plugins (NVPTX, GCN)"]

        D[libgfortran] --> D1["Fortran I/O (st_parameter_dt)"]
        D --> D2["Intrinsics"]
        D --> D3["Coarray support (libcaf)"]

        E[Language-Specific Runtimes] --> E1["libgo (Go)"]
        E --> E2["libphobos (D)"]
        E --> E3["libgrust (Rust)"]
        E --> E4["libgcobol (COBOL)"]
        E --> E5["libga68 (Algol 68)"]

        F[Sanitizer Libraries] --> F1["AddressSanitizer (ASan)"]
        F --> F2["ThreadSanitizer (TSan)"]
        F --> F3["UndefinedBehaviorSanitizer (UBSan)"]
        F --> F4["libvtv (Vtable Verification)"]

        G[Support Libraries] --> G1["libiberty (Demangler, Utilities)"]
        G --> G2["libbacktrace (Stack Traces)"]
        G --> G3["libffi (Foreign Function Interface)"]
        G --> G4["libatomic (Atomic Operations)"]
        G --> G5["libquadmath (Quad-precision math)"]
        G --> G6["libdecnumber (Decimal arithmetic)"]
        G --> G7["zlib (Compression)"]
    end
```

| Library | Primary Directory | Key Symbols / Files | Role |
| :--- | :--- | :--- | :--- |
| **libgcc** | `libgcc/` | `lib1funcs.S`, `unwind-dw2.c`, `__divdi3` | Low-level CPU helpers & unwinding |
| **libstdc++** | `libstdc++-v3/` | `std::vector`, `__cpp_lib_ranges`, `version.def`, `mdspan` | C++ Standard Library implementation |
| **libgomp** | `libgomp/` | `gomp_target_init`, `gomp_malloc`, `gomp_device_descr`, `plugin-gcn.c`, `plugin-nvptx.c` | OpenMP/OpenACC execution & offloading |
| **libgfortran**| `libgfortran/` | `st_parameter_dt`, `gfc_unit`, `libcaf` | Fortran I/O and intrinsics |
| **libsanitizer**| `libsanitizer/` | `asan_init`, `tsan_init`, `ubsan_init` | Runtime error detection and security |
| **libgo** | `libgo/` | `runtime.go` | Go language runtime |
| **libphobos** | `libphobos/` | `std.d` | D language runtime |
| **libgrust** | `libgrust/` | `std.rs` | Rust language runtime |
| **libgcobol** | `libgcobol/` | `cobol_runtime.c` | COBOL language runtime |
| **libga68** | `libga68/` | `a68_runtime.c` | Algol 68 language runtime |
| **libiberty** | `libiberty/` | `demangle.c`, `xmalloc.c` | Portability and utility routines |
| **libbacktrace**| `libbacktrace/` | `backtrace.c` | Stack backtrace generation |
| **libffi** | `libffi/` | `ffi.h` | Foreign Function Interface |
| **libatomic** | `libatomic/` | `__atomic_load` | Atomic operations |
| **libquadmath** | `libquadmath/` | `quadmath.h` | Quad-precision math |
| **libdecnumber**| `libdecnumber/` | `decNumber.h` | Decimal arithmetic |
| **zlib** | `zlib/` | `zlib.h` | Data compression |

**Sources:**
- [libgcc/ChangeLog:1-15]()
- [libstdc++-v3/include/bits/version.h:23-45]()
- [libgomp/target.c:79-107]()
- [libgomp/plugin/plugin-gcn.c:1-20]()
- [libgomp/plugin/plugin-nvptx.c:1-28]()
- [libstdc++-v3/include/std/mdspan:29-30]()
- [libstdc++-v3/src/c++23/std.cc.in:40-45]()

---

