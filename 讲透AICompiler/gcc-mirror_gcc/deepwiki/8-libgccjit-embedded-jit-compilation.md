<!-- source: DeepWiki mcp.deepwiki.com · repo gcc-mirror/gcc · page 8 libgccjit — Embedded JIT Compilation · fetched 2026-11-17 -->

# libgccjit — Embedded JIT Compilation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile.def](Makefile.def)
- [Makefile.in](Makefile.in)
- [Makefile.tpl](Makefile.tpl)
- [config/acx.m4](config/acx.m4)
- [config/clang-plugin.m4](config/clang-plugin.m4)
- [config/gcc-plugin.m4](config/gcc-plugin.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [contrib/config-list.mk](contrib/config-list.mk)
- [contrib/gen_autofdo_event.py](contrib/gen_autofdo_event.py)
- [contrib/header-tools/README](contrib/header-tools/README)
- [contrib/header-tools/reduce-headers](contrib/header-tools/reduce-headers)
- [contrib/regression/btest-gcc.sh](contrib/regression/btest-gcc.sh)
- [contrib/sarif-listener.py](contrib/sarif-listener.py)
- [gcc/Makefile.in](gcc/Makefile.in)
- [gcc/acinclude.m4](gcc/acinclude.m4)
- [gcc/auto-profile.cc](gcc/auto-profile.cc)
- [gcc/auto-profile.h](gcc/auto-profile.h)
- [gcc/c-family/c-pragma.cc](gcc/c-family/c-pragma.cc)
- [gcc/c-family/c-pragma.h](gcc/c-family/c-pragma.h)
- [gcc/c/Make-lang.in](gcc/c/Make-lang.in)
- [gcc/cfg-flags.def](gcc/cfg-flags.def)
- [gcc/config.gcc](gcc/config.gcc)
- [gcc/config.in](gcc/config.in)
- [gcc/config/aarch64/gcc-auto-profile](gcc/config/aarch64/gcc-auto-profile)
- [gcc/config/i386/gcc-auto-profile](gcc/config/i386/gcc-auto-profile)
- [gcc/config/i386/sol2.h](gcc/config/i386/sol2.h)
- [gcc/config/i386/x86-64.h](gcc/config/i386/x86-64.h)
- [gcc/config/sol2.h](gcc/config/sol2.h)
- [gcc/config/sol2.opt](gcc/config/sol2.opt)
- [gcc/config/sparc/driver-sparc.cc](gcc/config/sparc/driver-sparc.cc)
- [gcc/config/sparc/freebsd.h](gcc/config/sparc/freebsd.h)
- [gcc/config/sparc/linux.h](gcc/config/sparc/linux.h)
- [gcc/config/sparc/linux64.h](gcc/config/sparc/linux64.h)
- [gcc/config/sparc/sol2.h](gcc/config/sparc/sol2.h)
- [gcc/config/sparc/sparc.cc](gcc/config/sparc/sparc.cc)
- [gcc/config/sparc/sparc.h](gcc/config/sparc/sparc.h)
- [gcc/config/sparc/sparc.md](gcc/config/sparc/sparc.md)
- [gcc/configure](gcc/configure)
- [gcc/configure.ac](gcc/configure.ac)
- [gcc/cp/Make-lang.in](gcc/cp/Make-lang.in)
- [gcc/diagnostics/sarif-sink.h](gcc/diagnostics/sarif-sink.h)
- [gcc/doc/install.texi](gcc/doc/install.texi)
- [gcc/gcc-ar.cc](gcc/gcc-ar.cc)
- [gcc/gcc.cc](gcc/gcc.cc)
- [gcc/gcov-dump.cc](gcc/gcov-dump.cc)
- [gcc/gcov-io.h](gcc/gcov-io.h)
- [gcc/gcov.cc](gcc/gcov.cc)
- [gcc/go/gospec.cc](gcc/go/gospec.cc)
- [gcc/intl.h](gcc/intl.h)
- [gcc/lto-ltrans-cache.cc](gcc/lto-ltrans-cache.cc)
- [gcc/lto/Make-lang.in](gcc/lto/Make-lang.in)
- [gcc/lto/lto-lang.cc](gcc/lto/lto-lang.cc)
- [gcc/profile.cc](gcc/profile.cc)
- [gcc/profile.h](gcc/profile.h)
- [gcc/system.h](gcc/system.h)
- [gcc/testsuite/c-c++-common/gomp/groupprivate-1.c](gcc/testsuite/c-c++-common/gomp/groupprivate-1.c)
- [gcc/testsuite/gcc.dg/stack-usage-1.c](gcc/testsuite/gcc.dg/stack-usage-1.c)
- [gcc/testsuite/gcc.target/i386/pr61599-1.c](gcc/testsuite/gcc.target/i386/pr61599-1.c)
- [gcc/testsuite/lib/profopt.exp](gcc/testsuite/lib/profopt.exp)
- [gcc/toplev.cc](gcc/toplev.cc)
- [libbacktrace/aclocal.m4](libbacktrace/aclocal.m4)
- [libbacktrace/configure](libbacktrace/configure)
- [libiberty/aclocal.m4](libiberty/aclocal.m4)
- [libiberty/configure](libiberty/configure)
- [libtool.m4](libtool.m4)
- [zlib/configure](zlib/configure)

</details>



The `libgccjit` library provides a pure C API for embedding the GNU Compiler Collection (GCC) as a Just-In-Time (JIT) compiler within other applications. It allows developers to generate and compile code at runtime, leveraging GCC's extensive optimization pipeline and multi-platform backend support.

Unlike traditional GCC usage, which involves external process execution, `libgccjit` operates through a library interface that manages the compilation state internally. The architecture is split into two primary phases: **Recording** (capturing the intent of the code) and **Playback** (translating that intent into GIMPLE and machine code).

## System Architecture Overview

The library follows a factory pattern centered around a compilation context (`gcc_jit_context`). The lifecycle of a JIT-compiled function involves defining types, functions, and blocks through the API, which are then lowered into GCC's internal representations.

### Bridge: API Entities to Code Implementation

The following diagram maps the public C API concepts to their internal C++ implementation classes within the `gcc/jit` directory.

```mermaid
graph TD
    subgraph "Public API (libgccjit.h)"
        A["gcc_jit_context"]
        B["gcc_jit_type"]
        C["gcc_jit_function"]
        D["gcc_jit_block"]
        E["gcc_jit_rvalue"]
    end

    subgraph "Internal Recording (jit-recording.h)"
        A1["recording::context"]
        B1["recording::type"]
        C1["recording::function"]
        D1["recording::block"]
        E1["recording::rvalue"]
    end

    A -->|Manages| A1
    B -->|Maps to| B1
    C -->|Maps to| C1
    D -->|Maps to| D1
    E -->|Maps to| E1

    A1 -->|Lowering| P["jit-playback.cc"]
    P -->|Generates| G["GCC GIMPLE/Trees"]
```
**Sources:**
- Public API definitions: [gcc/jit/libgccjit.h]() (assumed based on standard library structure)
- Internal recording classes: [gcc/jit/jit-recording.h]() (inferred from `jit-recording.cc` usage)

## Context Management and Recording

All `libgccjit` operations occur within a `gcc_jit_context`. This object acts as a container for all types, globals, and functions defined during a session. The recording layer captures these API calls as a directed acyclic graph (DAG) of recording objects.

*   **Contexts**: Created via `gcc_jit_context_acquire`. They can be nested to share state.
*   **Recording Layer**: The file `jit-recording.cc` implements the logic for validating API calls and storing the structure of the code to be generated.
*   **Types and Rvalues**: The library provides a rich type system including primitives, structs, and pointers, which are recorded as `recording::type` objects.

For details on the C API and the recording mechanism, see [JIT API and Recording Layer](#8.1).

**Sources:**
- Recording implementation: [gcc/jit/jit-recording.cc]()
- API entry points: [gcc/jit/libgccjit.cc]()

## Playback and GCC Integration

Once the code is fully recorded, the `gcc_jit_context_compile` call initiates the **Playback** phase. This phase transitions from the JIT-specific recording objects to GCC's core `tree` and `gimple` representations.

```mermaid
graph LR
    subgraph "libgccjit Playback"
        PC["playback::context::replay"]
        H["Handle Recording Objects"]
    end

    subgraph "GCC Middle-End"
        T["tree.h (GENERIC)"]
        G["gimple.h (GIMPLE)"]
        O["Optimization Passes"]
    end

    subgraph "Backend"
        M["Machine Code / Object File"]
    end

    PC --> H
    H --> T
    T --> G
    G --> O
    O --> M
```

The playback layer (`jit-playback.cc`) effectively acts as a GCC frontend. It iterates through the recorded functions and blocks, creating `LABEL_EXPR`, `GIMPLE_ASSIGN`, and other internal GCC nodes.

*   **In-Memory Compilation**: The library can produce a machine code image in memory that can be cast to a function pointer and executed immediately.
*   **Object File Generation**: Alternatively, it can output `.o` files for later linking.

For details on how the JIT interface interacts with the GCC optimization passes and backends, see [JIT Integration with GCC Backend](#8.2).

**Sources:**
- Playback implementation: [gcc/jit/jit-playback.cc]()
- Integration with GCC toplevel: [gcc/toplev.cc]()

## Key Files Summary

| File | Role |
| :--- | :--- |
| `gcc/jit/libgccjit.h` | The public C interface for the library. |
| `gcc/jit/jit-recording.cc` | Implements the "Recording" phase; validates and stores API calls. |
| `gcc/jit/jit-playback.cc` | Implements the "Playback" phase; converts recorded data to GCC Trees/GIMPLE. |
| `gcc/jit/libgccjit.cc` | The main wrapper implementation for API functions. |
| `gcc/config.gcc` | Configures target-specific objects for the JIT compiler via `jit_target_objs`. |

**Sources:**
- Library structure: [gcc/jit/jit-recording.cc](), [gcc/jit/jit-playback.cc]()
- JIT target objects configuration: [gcc/config.gcc:153-154]()

---

