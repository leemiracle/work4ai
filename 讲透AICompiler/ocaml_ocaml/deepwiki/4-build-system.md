<!-- source: DeepWiki mcp.deepwiki.com · repo ocaml/ocaml · page 4 Build System · fetched 2026-11-17 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.depend](.depend)
- [.gitattributes](.gitattributes)
- [.gitignore](.gitignore)
- [AI.md](AI.md)
- [BOOTSTRAP.adoc](BOOTSTRAP.adoc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [Changes](Changes)
- [HACKING.adoc](HACKING.adoc)
- [INSTALL.adoc](INSTALL.adoc)
- [Makefile](Makefile)
- [Makefile.build_config.in](Makefile.build_config.in)
- [Makefile.common](Makefile.common)
- [Makefile.config.in](Makefile.config.in)
- [Makefile.dev](Makefile.dev)
- [README.adoc](README.adoc)
- [README.win32.adoc](README.win32.adoc)
- [VERSION](VERSION)
- [aclocal.m4](aclocal.m4)
- [boot/ocamlc](boot/ocamlc)
- [boot/ocamllex](boot/ocamllex)
- [build-aux/ax_check_compile_flag.m4](build-aux/ax_check_compile_flag.m4)
- [build-aux/ocaml_version.m4](build-aux/ocaml_version.m4)
- [configure](configure)
- [configure.ac](configure.ac)
- [ocaml-variants.opam](ocaml-variants.opam)
- [otherlibs/Makefile.otherlibs.common](otherlibs/Makefile.otherlibs.common)
- [otherlibs/str/.depend](otherlibs/str/.depend)
- [otherlibs/systhreads/.depend](otherlibs/systhreads/.depend)
- [otherlibs/systhreads/Makefile](otherlibs/systhreads/Makefile)
- [otherlibs/unix/.depend](otherlibs/unix/.depend)
- [parsing/HACKING.adoc](parsing/HACKING.adoc)
- [runtime/HACKING.adoc](runtime/HACKING.adoc)
- [runtime/caml/m.h.in](runtime/caml/m.h.in)
- [runtime/caml/s.h.in](runtime/caml/s.h.in)
- [stdlib/CONTRIBUTING.md](stdlib/CONTRIBUTING.md)
- [stdlib/HACKING.adoc](stdlib/HACKING.adoc)
- [stdlib/Makefile](stdlib/Makefile)
- [testsuite/HACKING.adoc](testsuite/HACKING.adoc)
- [testsuite/Makefile](testsuite/Makefile)
- [testsuite/tests/lib-bigarray/change_layout.ml](testsuite/tests/lib-bigarray/change_layout.ml)
- [testsuite/tests/lib-bigarray/change_layout.reference](testsuite/tests/lib-bigarray/change_layout.reference)
- [tools/check-typo](tools/check-typo)
- [typing/HACKING.adoc](typing/HACKING.adoc)
- [utils/config.common.ml.in](utils/config.common.ml.in)
- [utils/config.fixed.ml](utils/config.fixed.ml)
- [utils/config.generated.ml.in](utils/config.generated.ml.in)
- [utils/config.mli](utils/config.mli)

</details>



The OCaml build system orchestrates the process of configuring, compiling, and installing the OCaml compiler along with its standard and auxiliary libraries. It employs a staged bootstrapping approach wherein bootstrap binaries are first built and used to compile the full compiler and libraries, ensuring consistency across compilation phases.

---

## Overview

The build system integrates several key mechanisms:

- **Configuration**: Platform detection and environment setup via the `configure` script.
- **Bootstrapping**: Initial compiler tools (`boot/ocamlc`, `boot/ocamllex`) are built to seed compilation.
- **Compilation**: Building compiler executables, the runtime system, the standard library, and other ancillary libraries.
- **Testing**: Using the `ocamltest` infrastructure to verify correctness throughout development.
- **Installation and Release**: Supporting packaging and versioning for distribution.

This system is based on a mix of GNU Make, autoconf scripts, and custom tooling designed for cross-platform support and ease of extension.

Sources: [Makefile:16-29](), [configure.ac:16-27](), [boot/ocamlc:1-5](), [boot/ocamllex:1-5]()

---

## Build System Architecture

The following diagram shows the high-level architecture of the build system, bridging natural language concepts and code entities:

```mermaid
flowchart TB
    subgraph "Configuration"
        AC["configure.ac"]
        CONF["configure (shell script)"]
        MAKECFG["Makefile.config"]
        CFGML["utils/config.ml"]
        RUNTIME_HEADERS["runtime/caml/m.h / s.h"]
        AUTOCONF["autoconf tool"]
    end

    subgraph "Bootstrap Phase"
        BOOT_OCAMLC["boot/ocamlc (bootstrap bytecode compiler)"]
        BOOT_OCAMLLEX["boot/ocamllex (bootstrap lexer)"]
    end

    subgraph "Full Compilation"
        OCAMLC["ocamlc (bytecode compiler)"]
        OCAMLOPT["ocamlopt (native code compiler)"]
        RUNTIME["Runtime System (runtime/)"]
        STDLIB["Standard Library (stdlib/)"]
        OTHERLIBS["Other Libraries (otherlibs/)"]
    end

    AUTOCONF --> AC
    AC --> CONF
    CONF --> MAKECFG
    CONF --> CFGML
    CONF --> RUNTIME_HEADERS

    BOOT_OCAMLLEX --> OCAMLC
    BOOT_OCAMLC --> OCAMLC
    OCAMLC --> STDLIB
    OCAMLC --> OTHERLIBS
    OCAMLC --> OCAMLOPT
    RUNTIME --> OCAMLC
```

This architecture captures the flow from configuration through bootstrapping and into the full compilation of the compiler and libraries. The runtime system supports execution throughout this process.

Sources: [configure:58-61](), [Makefile:25-41](), [VERSION:3-9]()

---

## Configuration and Setup

OCaml's platform detection and configuration are driven by the traditional GNU autoconf system. The primary entry point is the `configure.ac` file which generates the `configure` shell script using autoconf.

- The `configure` script queries the system for compiler availability, platform architecture (e.g., `amd64`, `arm64`), linker flags, and optional runtime features like Thread Sanitizer support.
- Configuration variables are propagated into Makefiles via `Makefile.config` and are also embedded into the compiler via `utils/config.ml`.
- The runtime system headers (`runtime/caml/m.h`, `runtime/caml/s.h`) reflect configuration options relevant to the runtime behavior.
- Git-based extensions support caching and customized configure arguments for development builds.

This robust setup adapts the build system to diverse platforms and toolchains seamlessly.

For comprehensive details, see [Configuration and Setup](#4.1).

Sources: [configure.ac:16-24](), [configure.ac:78-83](), [Makefile:64-89](), [VERSION:3-9]()

---

## Dependency Management

OCaml manages source and module dependencies carefully to ensure correct incremental builds:

- **`ocamldep`**: This tool analyses OCaml source files to establish compilation dependencies at the module level, outputting `.depend` files consumed by the build system.
- **Load Path**: The internal module `utils/load_path.ml` manages directories where compiled interface (`.cmi`), bytecode object (`.cmo`), and native object (`.cmx`) files are searched for during compilation.
- **Link Dependencies**: The `utils/linkdeps.ml` module tracks module linking dependencies.
- The overall integration with the Dune build system (used externally) complements this by providing higher-level project dependency management.

This ensures modular compilation with correct tracking of dependency graphs.

For more on dependency resolution, see [Dependency Management](#4.2).

Sources: [.depend:1-22](), [Makefile:72-79](), [Makefile:111]()

---

## Library Building

The build system compiles OCaml's standard library and other core libraries in a carefully staged process:

### Standard Library

- Controlled primarily by `stdlib/Makefile`.
- The OCaml standard library is built in multiple stages:
  1. **Coldstart**: Initial build using the bootstrapped compiler `boot/ocamlc`.
  2. **Coreall**: Building with `ocamlc` running on the bootstrap runtime `boot/ocamlrun`.
  3. **Coreboot**: Building with `ocamlc` running on the final runtime `runtime/ocamlrun`.
- This staged approach ensures consistency and reusability of compiled artifacts.

### Other Libraries

- Libraries like `threads`, `str`, `unix` reside in `otherlibs/`.
- They share a common build infrastructure defined in `otherlibs/Makefile.otherlibs.common`.
- These libraries are compiled after the base standard library is ready, supporting optional features and extensions.

For full exposition, see [Library Building](#4.3).

Sources: [stdlib/Makefile:29-46](), [Makefile:32-41](), [Makefile:57]()

---

## CI and Release Infrastructure

OCaml's continuous integration and release process includes:

- **Testing Framework**: `ocamltest` is the primary test runner, which runs the comprehensive OCaml testsuite [testsuite/Makefile].
- **CI Pipelines**: The project uses GitHub Actions for Linux/macOS, AppVeyor for Windows, and Inria's Jenkins infrastructure to automate builds and tests on multiple platforms.
- **Release Process**: Versioning and release notes are managed using `build-aux/ocaml_version.m4`, with changelogs in the `Changes` file.
- These tools ensure high code quality and automate release packaging.

Details on workflows and tooling can be found in [CI and Release Infrastructure](#4.4).

Sources: [testsuite/Makefile:42-51](), [VERSION:3-11](), [Changes:1-15]()

---

## Build System Components Association

To relate the natural-language components of the build system to the actual code and files, we provide this detailed association diagram:

```mermaid
graph LR
    subgraph "Build Logic & Templates"
        MAKEFILE["Makefile"]
        MAKEFILE_COMMON["Makefile.common"]
        CONFIG_AC["configure.ac"]
    end

    subgraph "Build Tools & Scripts"
        CONFIGURE_SH["configure (shell script)"]
        BOOT_OCAMLC_BIN["boot/ocamlc (binary)"]
        BOOT_OCAMLLEX_BIN["boot/ocamllex (binary)"]
        OCAMLDEP_TOOL["ocamldep (tool)"]
    end

    subgraph "Generated Outputs & Artifacts"
        MAKEFILE_CONFIG["Makefile.config"]
        CONFIG_ML["utils/config.ml"]
        STDLIB_CMA["stdlib/stdlib.cma (compiled archive)"]
        DEPEND_FILE[".depend (dependencies)"]
    end

    CONFIG_AC -- "processed by autoconf" --> CONFIGURE_SH
    CONFIGURE_SH -- "generates" --> MAKEFILE_CONFIG
    CONFIGURE_SH -- "generates" --> CONFIG_ML
    MAKEFILE -- "includes" --> MAKEFILE_COMMON
    MAKEFILE -- "includes" --> MAKEFILE_CONFIG

    BOOT_OCAMLC_BIN -- "used to build" --> STDLIB_CMA
    OCAMLDEP_TOOL -- "generates" --> DEPEND_FILE
```

This diagram maps key build stages and codebase entities, elucidating how configuration, bootstrapping, dependency tracking, and library builds connect.

Sources: [Makefile:16-26](), [configure.ac:16-20](), [VERSION:3-11](), [stdlib/Makefile:133-134]()

---

## Summary of Key Files

| File                     | Role                                                                    |
|--------------------------|-------------------------------------------------------------------------|
| `Makefile`               | Main build entry point, includes rules and dependencies [Makefile:16]().|
| `configure`              | Shell script for system/platform detection and config file generation [configure:1](). |
| `Makefile.common`        | Shared build rules across components [Makefile:26]().                   |
| `boot/ocamlc`            | Bootstrap bytecode compiler binary [boot/ocamlc:1-5]().                 |
| `boot/ocamllex`          | Bootstrap lexer binary [boot/ocamllex:1-5]().                           |
| `stdlib/Makefile`        | Build system for the standard library [stdlib/Makefile:1-46]().         |
| `.depend`                 | Generated dependency files for modules [.depend:1-22]().                |
| `utils/load_path.ml`     | Module managing load paths for compiled units [Makefile:72]().          |
| `testsuite/Makefile`     | Defines rules for running tests using `ocamltest` [testsuite/Makefile:48-51](). |

---

For detailed discussion and technical depth on each of these topics, see the child pages:

- [Configuration and Setup](#4.1)
- [Dependency Management](#4.2)
- [Library Building](#4.3)
- [CI and Release Infrastructure](#4.4)

---

This overview provides a map of OCaml's build system and its integration with various sources, settings, and tools to produce the final working compiler and its libraries.

Sources:  
[Makefile:16-41](), [configure.ac:16-152](), [boot/ocamlc:1-5](), [boot/ocamllex:1-5](), [.depend:1-22](), [stdlib/Makefile:29-46](), [testsuite/Makefile:48-51](), [VERSION:3-11](), [Changes:1-15]()

---

