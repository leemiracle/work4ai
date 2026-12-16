<!-- source: DeepWiki mcp.deepwiki.com · repo qemu/qemu · page 2 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.mailmap](.mailmap)
- [MAINTAINERS](MAINTAINERS)
- [Makefile](Makefile)
- [configs/meson/windows.txt](configs/meson/windows.txt)
- [configure](configure)
- [docs/meson.build](docs/meson.build)
- [meson.build](meson.build)
- [meson_options.txt](meson_options.txt)
- [scripts/meson-buildoptions.py](scripts/meson-buildoptions.py)
- [scripts/meson-buildoptions.sh](scripts/meson-buildoptions.sh)
- [scripts/modinfo-collect.py](scripts/modinfo-collect.py)
- [scripts/modinfo-generate.py](scripts/modinfo-generate.py)
- [scripts/oss-fuzz/output_reproducer.py](scripts/oss-fuzz/output_reproducer.py)
- [scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py](scripts/oss-fuzz/reorder_fuzzer_qtest_trace.py)
- [scripts/probe-gdb-support.py](scripts/probe-gdb-support.py)
- [tests/Makefile.include](tests/Makefile.include)
- [tests/fp/meson.build](tests/fp/meson.build)
- [tests/functional/meson.build](tests/functional/meson.build)
- [tests/functional/qemu_test/ports.py](tests/functional/qemu_test/ports.py)
- [tests/functional/qemu_test/uncompress.py](tests/functional/qemu_test/uncompress.py)
- [tests/functional/qemu_test/utils.py](tests/functional/qemu_test/utils.py)
- [tests/include/meson.build](tests/include/meson.build)
- [tests/meson.build](tests/meson.build)
- [tests/tcg/meson.build](tests/tcg/meson.build)
- [tests/tcg/mipsel/meson.build](tests/tcg/mipsel/meson.build)
- [ui/meson.build](ui/meson.build)

</details>



QEMU employs a hybrid build system architecture combining a traditional POSIX shell-based `configure` script frontend with a modern Meson build system backend using Ninja as the primary build executor [configure:1-60](), [Makefile:140-173](). This design accommodates the complex cross-platform, multi-architecture, and cross-compilation requirements of QEMU development, providing flexibility for environment detection, code generation, and compilation orchestration.

This page offers a high-level overview of the build system's architecture, its main components, cross-compilation support, and the compilation workflow. Detailed technical explanations on configuration detection, Meson build definitions, QAPI code generation, Rust integration, and compilation phases are covered in the child page [Configuration and Build Process](#2.1).

---

## Build System Architecture Overview

QEMU’s build system operates across three logical layers:

1.  **Configuration Layer**  
    The `configure` shell script serves as the initial user interface [configure:1-60](). It performs host environment detection, dependency discovery, and command-line option parsing [configure:202-245](). It generates `config-host.mak` [configure:1-60]() and delegates declarative definitions to Meson.

2.  **Build Definition Layer**  
    The Meson build scripts (`meson.build` and subprojects) declaratively define build targets, dependencies, compiler and linker flags, and code generation steps [meson.build:1-50](). This layer integrates native C, generated code (e.g., QAPI), and Rust components into a unified build graph.

3.  **Execution Layer**  
    A traditional top-level `Makefile` provides user convenience by coordinating configuration status checks and invoking the Ninja build tool (`build.ninja`) [Makefile:81-173]().

### Build System Data Flow and Code Entities

Title: QEMU Build System Data Flow and Code Entities
```mermaid
flowchart TD
    user["User"] --> configure["configure shell script [configure:1-60]"]
    configure --> env_detect["Environment & toolchain probe [meson.build:82-128]"]
    configure --> options_parse["Option parsing [configure:202-245]"]
    
    env_detect --> config_host_mak["config-host.mak [meson.build:32]"]
    options_parse --> meson_options["meson_options.txt [meson_options.txt:1-50]"]
    
    config_host_mak --> meson_setup["Meson setup [meson.build:1-10]"]
    meson_options --> meson_setup
    
    meson_setup --> build_ninja["build.ninja [Makefile:117-125]"]
    build_ninja --> makefile["Makefile wrapper [Makefile:140-173]"]
    makefile --> ninja["Ninja build executor [Makefile:168-173]"]
    ninja --> qemu_binaries["QEMU targets & tests [tests/Makefile.include:3-37]"]
```

This workflow highlights how the `configure` script prepares the build environment and parameters, resulting in a Meson-driven Ninja build wrapped by the Makefile interface [configure:1-60](), [Makefile:81-173]().

**Sources:** [configure:1-60](), [configure:202-245](), [meson.build:1-50](), [meson.build:32](), [meson.build:82-128](), [meson_options.txt:1-50](), [Makefile:81-173](), [tests/Makefile.include:3-37]()

---

## Configuration Phase

The `configure` shell script is responsible for probing the host environment and setting up essential build parameters while avoiding heavy configuration overhead by delegating extensive logic to Meson [configure:1-60]().

### Key Responsibilities:

- **Host OS and CPU detection:** Determines the host system and CPU architecture via compilation tests, identifying hosts such as `x86_64`, `aarch64`, `ppc64`, `riscv64`, etc. [meson.build:55-60]().
- **Toolchain verification:** Checks for the presence and minimal required versions of essential tools, including `cc`, `rustc` (>= 1.83.0), `bindgen` (>= 0.60.0), and Python installations [meson.build:82-128]().
- **Configure option parsing:** Parses user-supplied flags (`--enable-*`, `--disable-*`, `--cross-prefix=*`, etc.) and maps them into Meson-compatible option variables [configure:202-245](), [scripts/meson-buildoptions.sh:2-90]().

For full configuration process details, see the child page [Configuration and Build Process](#2.1).

**Sources:** [configure:202-245](), [meson.build:55-128](), [scripts/meson-buildoptions.sh:2-90]()

---

## Build Definition Layer (Meson)

Meson is used as QEMU’s primary build system backend, defining the complete build graph, source files, compiler arguments, and code generation steps [meson.build:1-50]().

### Core Elements:

- **Project declaration:** The top-level `meson.build` declares the QEMU project, specifying minimum Meson versions (>= 1.6.0), base languages (`c`, optionally `cpp`, `objc`, and `rust`), and global build options [meson.build:1-10]().
- **Source sets and target directories:** Meson’s `sourceset` module groups sources by target binaries such as `x86_64-softmmu`, `linux-user`, or `bsd-user` [meson.build:28](), [meson.build:59-74]().
- **Code generation integration:** Includes build dependencies and custom targets to generate code from the QAPI schema, trace events, and keymap/code generators [meson.build:52-56](), [ui/meson.build:20-32]().

Title: Build Definition to Code Entities
```mermaid
graph TD
    meson_project["meson.build [meson.build:1-10]"] --> lang_support["Languages: C, Rust [meson.build:82-110]"]
    lang_support --> rust_check["rustc check [meson.build:101-110]"]
    lang_support --> bindgen_check["bindgen check [meson.build:115-128]"]
    meson_project --> source_sets["sourceset module [meson.build:28]"]
    source_sets --> target_dirs["target_dirs parsing [meson.build:59-74]"]
    target_dirs --> have_system["have_system (SoftMMU) [meson.build:68-72]"]
    target_dirs --> have_user["have_user (Linux/BSD User) [meson.build:74]"]
```

This diagram shows how the Meson build script organizes language support and source sets for different execution targets.

**Sources:** [meson.build:1-10](), [meson.build:28](), [meson.build:59-74](), [meson.build:82-128](), [ui/meson.build:20-32]()

---

## Cross-Compilation Support

QEMU's build system provides comprehensive cross-compilation capabilities to build binaries targeting different architectures or platforms than the host environment.

- **Cross-Prefix Configuration:** The `configure` script accepts `--cross-prefix=` parameters to target external toolchains and set up cross-compilation execution flags [configure:205-207]().
- **Containerized Builds:** For testing and isolated compilation (such as TCG guest tests), container wrappers and integration scripts under `tests/docker/` and `tests/tcg/meson.build` allow automatic cross-compiler discovery and execution within targeted container environments [tests/tcg/meson.build:80-115]().

**Sources:** [configure:175-180](), [configure:205-207](), [tests/tcg/meson.build:80-115]()

---

## Rust Integration

Rust is tightly integrated into QEMU’s build process to leverage safety and concurrency features for device and core components.

- **Tooling and Bindings:** Requires `rustc` and `bindgen` to generate seamless bindings between C and Rust parts [meson.build:95-128]().
- **Workspace and Crates:** Rust source code resides under the `rust/` directory and is compiled as part of the overall build graph managed by Meson.
- **Lints and Options:** Stricter Rust linting can be enabled via `--enable-strict-rust-lints` [meson.build:137](), [scripts/meson-buildoptions.sh:56-57]().

For a detailed overview of Rust code organization, bindings, and examples of writing Rust devices, see the child page [Rust Integration](#2.2).

**Sources:** [meson.build:95-146](), [meson_options.txt:1-130](), [scripts/meson-buildoptions.sh:56-57]()

---

## Build Execution Layer (Makefile and Ninja)

While Meson generates the Ninja build files (`build.ninja`), QEMU provides a traditional `Makefile` that acts as a user-friendly frontend for invoking Ninja and other build tools [Makefile:81-173]().

- **Ninja invocation:** The Makefile translates `make` commands into Ninja invocations, passing appropriate flags for parallel execution, job server integration, and target selection [Makefile:140-173]().
- **Reconfiguration:** When configuration files (`config-host.mak`, `build.ninja`) become stale, the Makefile automatically triggers re-running `configure` and Meson setup [Makefile:81-125]().

Title: Makefile to Ninja Execution Mapping
```mermaid
sequenceDiagram
    participant User as User [Makefile:33]
    participant Makefile as Makefile [Makefile:81-89]
    participant Ninja as Ninja [Makefile:168-173]
    participant Compiler as Compiler

    User->>Makefile: make all
    Makefile->>Makefile: check config-host.mak
    Makefile->>Ninja: run-ninja (ninja-cmd-goals)
    Ninja->>Compiler: cc / rustc compilation
    Compiler-->>Ninja: Objects / Binaries
    Ninja-->>Makefile: Build complete
    Makefile-->>User: Done
```

This diagram illustrates how the traditional Makefile passes build execution control to Ninja, which drives compilation with the underlying toolchain.

**Sources:** [Makefile:33](), [Makefile:81-125](), [Makefile:140-173](), [tests/Makefile.include:3-37]()

---

## Testing Framework Integration

QEMU’s build system integrates extensive testing frameworks to validate code correctness across targets and configurations.

- **Test Suites:** Tests are categorized into `quick` (default), `slow`, and `thorough` suites [meson.build:11-18](), [tests/Makefile.include:3-37]().
- **Functional Tests:** Python-based functional tests reside in `tests/functional/` and are integrated as Meson test targets [tests/functional/meson.build:1-143]().
- **TCG Tests:** Emulation tests are configured via `tests/tcg/meson.build`, supporting cross-compilers and containerized execution [tests/tcg/meson.build:1-203]().

For extensive details on testing configuration and CI pipelines, see the child page [Continuous Integration and Containers](#2.3).

**Sources:** [meson.build:11-18](), [tests/Makefile.include:3-37](), [tests/functional/meson.build:1-143](), [tests/tcg/meson.build:1-203]()

---

For further details on specific build subsystems, explore the child pages:
- [Configuration and Build Process](#2.1)
- [Rust Integration](#2.2)
- [Continuous Integration and Containers](#2.3)

---

