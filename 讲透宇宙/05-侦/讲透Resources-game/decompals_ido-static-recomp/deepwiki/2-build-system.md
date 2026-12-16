<!-- source: DeepWiki mcp.deepwiki.com · repo decompals/ido-static-recomp · page 2 Build System · fetched 2026-11-16 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [Makefile](Makefile)
- [version_info.c](version_info.c)

</details>



The `ido-static-recomp` build system is a multi-stage pipeline driven by a central `Makefile`. It manages the compilation of the static recompiler engine (`recomp.elf`), the translation of original IRIX MIPS binaries into C code, and the final compilation of those C files into native host executables. This process is fully automated via GitHub Actions for cross-platform releases.

## Build Pipeline Overview

The build process is split into two primary phases to handle the chicken-and-egg problem of using the recompiler to build the toolchain components.

1.  **Setup Phase**: The recompiler engine (`recomp.elf`) is built from C++ source using the host compiler. This phase also builds the `rabbitizer` dependency.
2.  **Recompilation Phase**: The `recomp.elf` binary takes original IDO binaries (e.g., `cfe`, `uopt`) as input and emits C source code. These generated `.c` files are then compiled and linked with `libc_impl.c` to produce the final native binaries.

### Pipeline Flow Diagram

This diagram illustrates how the `Makefile` coordinates the transition from original IRIX binaries to native executables.

```mermaid
graph TD
    subgraph "Phase 1: Setup"
        [recomp.cpp] --> |"g++"| RECOMP_ELF["recomp.elf"]
        [rabbitizer] --> |"make"| RAB_LIB["librabbitizerpp.a"]
        RAB_LIB --> RECOMP_ELF
    end

    subgraph "Phase 2: Recompilation"
        IDO_BIN["IRIX IDO Binaries (e.g., cfe)"] --> |"recomp.elf"| GEN_C["Generated .c files"]
        GEN_C --> |"gcc"| TARGET_BIN["Native Host Binaries"]
        LIBC_IMPL["libc_impl.c"] --> |"gcc"| TARGET_BIN
    end

    RECOMP_ELF -.-> |"Invoked by Makefile"| GEN_C
```

**Sources:**
- `Makefile` [Makefile:169-172]() (Setup target)
- `Makefile` [Makefile:198-212]() (Recompilation recipes)

## Makefile Logic

The `Makefile` serves as the orchestrator for the entire project. It detects the host operating system and configures flags for Linux, macOS, Windows (via MSYS2), and FreeBSD. It supports two main IDO versions: `5.3` and `7.1`, which change the list of binaries to be recompiled (`IDO_TC`) and the library dependencies (`IDO_LIBS`).

### Key Configuration Variables

| Variable | Default | Description |
| :--- | :--- | :--- |
| `VERSION` | `7.1` | IDO version to build (`5.3` or `7.1`). |
| `RELEASE` | `0` | If `1`, enables optimizations (`-Os`) and strips binaries. |
| `ASAN` | `0` | If `1`, enables AddressSanitizer and UndefinedBehaviorSanitizer. |
| `TARGET` | `native` | On macOS, can be set to `universal` for x86+ARM builds. |

For a comprehensive list of targets and variables, see the [Makefile Reference](#2.1).

**Sources:**
- `Makefile` [Makefile:9-18]() (Default variables)
- `Makefile` [Makefile:20-31]() (IDO version logic)
- `Makefile` [Makefile:45-58]() (OS detection)

## CI/CD and Versioning

The project uses GitHub Actions to ensure compatibility across different environments and to automate the distribution of binaries. The workflow utilizes a build matrix to compile every combination of supported OS and IDO version.

### Version Metadata
During the build, the `Makefile` extracts version information from `git` using `git describe`. This data, along with the build timestamp, is passed to `version_info.c` via preprocessor macros (`PACKAGE_VERSION` and `DATETIME`). This allows the final binaries to report their exact build provenance when queried.

```mermaid
graph LR
    subgraph "Metadata Injection"
        GIT["git describe"] --> |"PACKAGE_VERSION"| MAKE["Makefile"]
        DATE["date"] --> |"DATETIME"| MAKE
        MAKE --> |"-D macros"| V_INFO["version_info.c"]
        V_INFO --> |"print_version_info()"| TARGET["Native Binary"]
    end
```

For details on the automation steps and artifact packaging, see [CI/CD Workflow](#2.2).

**Sources:**
- `Makefile` [Makefile:61-69]() (Git version extraction)
- `version_info.c` [version_info.c:52-64]() (Version printing function)
- `.github/workflows/build.yml` [build.yml:10-31]() (Build matrix definition)

## Related Pages
- [Makefile Reference](#2.1) — Detailed documentation of targets, flags, and the `compile_template`.
- [CI/CD Workflow](#2.2) — Deep dive into GitHub Actions, dependencies, and release packaging.

---

