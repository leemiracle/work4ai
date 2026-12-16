<!-- source: DeepWiki mcp.deepwiki.com · repo openocd-org/openocd · page 7 Developer Guide · fetched 2026-11-16 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.checkpatch.conf](.checkpatch.conf)
- [.gitignore](.gitignore)
- [BUGS](BUGS)
- [HACKING](HACKING)
- [README.Windows.md](README.Windows.md)
- [README.macOS.md](README.macOS.md)
- [README.md](README.md)
- [TODO](TODO)
- [bootstrap](bootstrap)
- [doc/checkpatch.rst](doc/checkpatch.rst)
- [doc/manual/primer/autotools.txt](doc/manual/primer/autotools.txt)
- [doc/manual/primer/docs.txt](doc/manual/primer/docs.txt)
- [doc/manual/primer/tcl.txt](doc/manual/primer/tcl.txt)
- [doc/manual/release.txt](doc/manual/release.txt)
- [doc/manual/scripting.txt](doc/manual/scripting.txt)
- [doc/manual/server.txt](doc/manual/server.txt)
- [doc/manual/style.txt](doc/manual/style.txt)
- [doc/manual/target/notarm.txt](doc/manual/target/notarm.txt)
- [src/helper/time_support_common.c](src/helper/time_support_common.c)
- [tools/initial.sh](tools/initial.sh)
- [tools/release.sh](tools/release.sh)
- [tools/release/helpers.sh](tools/release/helpers.sh)
- [tools/release/version.sh](tools/release/version.sh)
- [tools/scripts/camelcase.txt](tools/scripts/camelcase.txt)
- [tools/scripts/checkpatch.pl](tools/scripts/checkpatch.pl)
- [tools/scripts/const_structs.checkpatch](tools/scripts/const_structs.checkpatch)
- [tools/scripts/spdxcheck.py](tools/scripts/spdxcheck.py)
- [tools/scripts/spdxexclude](tools/scripts/spdxexclude)
- [tools/scripts/spelling.txt](tools/scripts/spelling.txt)
- [tools/scripts/typedefs.txt](tools/scripts/typedefs.txt)
- [tools/st7_dtc_as/st7_dtc_as.pl](tools/st7_dtc_as/st7_dtc_as.pl)

</details>



This guide provides an overview for OpenOCD contributors, covering essential aspects of the development workflow. It introduces coding standards, the patch submission process via Gerrit, the testing infrastructure, static analysis tools, and the release process. For detailed information on each topic, refer to the linked child pages.

## Contributing and Coding Standards

OpenOCD maintains specific coding standards and a structured contribution process to ensure code quality and consistency. All contributions are expected to adhere to these guidelines. The project uses Gerrit for patch submission and review, which facilitates collaborative development and ensures that changes meet project requirements before being merged.

Key aspects of contributing include:
*   **Gerrit Workflow**: Patches are submitted to the OpenOCD Gerrit server for review. This involves creating a commit, pushing it to Gerrit, and iterating based on feedback. For details, see [Submitting patches to the OpenOCD Gerrit server](HACKING:18-30) and [Step by step procedure](HACKING:123-172).
*   **Coding Style**: OpenOCD enforces a consistent coding style, primarily for C and Tcl code. This includes rules for indentation, whitespace, line endings, and identifier naming. The `checkpatch.pl` script is used to verify adherence to these standards. For details, see [C Style Guide](doc/manual/style.txt:37-212) and [Tcl Style Guide](doc/manual/style.txt:29-33).
*   **SPDX License Headers**: All source files must include appropriate SPDX license identifiers. An example can be seen in [tools/scripts/checkpatch.pl:2]().
*   **Naming Conventions**: Specific conventions are followed for identifiers, including the use of `lower_case_with_underscores` for most identifiers, `UPPER_CASE` for macros and enumerators, and `_t` suffix for `typedef` names. OpenOCD identifiers should never use `MixedCaps` or `CamelCase`. For details, see [Naming Rules](doc/manual/style.txt:125-135).
*   **Doxygen Documentation**: Code should be documented using Doxygen comments to generate API documentation.
*   **Endianness**: OpenOCD runs on both Little Endian and Big Endian hosts, so code must be endian-clean and not rely on specific byte ordering.
*   **Static Analysis and Runtime Testing**: Tools like Valgrind, Clang Static Analyzer, and sanitizers are used to identify memory errors, undefined behavior, and other bugs. Code coverage analysis is also encouraged. For details, see [HACKING:46-115] and [Contributing and Coding Standards](#7.1).

Sources: [HACKING:18-30](), [HACKING:46-115](), [HACKING:123-172](), [doc/manual/style.txt:29-33](), [doc/manual/style.txt:37-212](), [doc/manual/style.txt:125-135](), [tools/scripts/checkpatch.pl:2]()

## Testing Infrastructure

OpenOCD employs a comprehensive testing infrastructure to ensure the reliability and correctness of the codebase. This includes various types of tests, from smoke tests to hardware-in-the-loop validation, and is integrated into the CI/CD pipeline.

*   **Test Directory Structure**: The `testing/` directory contains smoke tests and TCL command tests.
*   **Unit Tests**: The `tcl_commands/` subdirectory within `testing/` houses unit tests for target creation, configuration, and SMP commands.
*   **Hardware-in-the-Loop (HIL) Tests**: Examples of HIL tests for various boards are available, demonstrating how OpenOCD interacts with physical hardware.
*   **CI/CD Snapshot Workflow**: The project utilizes GitHub Actions for continuous integration, as defined in [.github/workflows/snapshot.yml](). This workflow automates building, testing, and packaging OpenOCD snapshots.
*   **Running and Interpreting Tests**: Contributors are encouraged to run tests locally and understand how to interpret their results. For details, see [Testing Infrastructure](#7.2).

Sources: [.github/workflows/snapshot.yml]()

## Static Analysis Tools

OpenOCD leverages several static analysis tools to maintain code quality and identify potential issues early in the development cycle. These tools help enforce coding standards and detect common programming errors.

*   **`checkpatch.pl`**: This Perl script, located at [tools/scripts/checkpatch.pl](), is a primary tool for enforcing OpenOCD's coding style. It checks for various formatting, naming, and structural issues. The configuration for `checkpatch.pl` is defined in [.checkpatch.conf]().
    *   **Configuration**: The `.checkpatch.conf` file specifies parameters like `--max-line-length`, `--tab-size`, and `--ignore` rules for specific message types.
    *   **Customizations**: The `checkpatch.pl` script includes OpenOCD-specific modifications, marked with `OpenOCD specific: Begin` and `OpenOCD specific: End` comments, for example, to handle Markdown linting with `pymarkdownlnt` [tools/scripts/checkpatch.pl:95-99]().
*   **Valgrind Memcheck**: Used for runtime testing to detect memory leaks, uninitialized data, and memory corruption.
*   **Clang Static Analyzer**: Identifies various bugs in C code, providing detailed explanations of problematic execution paths.
*   **Sanitizers (GCC/Clang)**: Advanced instrumentation options (`-fsanitize=*`) to detect undefined behavior and memory errors at runtime.
*   **Sparse Static Analyzer**: Helps identify bugs in C code, with future plans to use its `bitwise` attribute for endianness checks.
*   **Code Coverage Analysis**: Tools like `gcov` and `lcov` are used to assess test coverage and identify areas needing more testing.

For detailed usage of these tools, refer to [HACKING:46-115] and [Contributing and Coding Standards](#7.1).

### "checkpatch.pl" Workflow
```mermaid
graph TD
    A[Developer writes/modifies code] --> B{Commit changes};
    B --> C[Run checkpatch.pl];
    C -- "Configuration from .checkpatch.conf" --> D[checkpatch.pl script];
    D -- "Checks for style, formatting, naming" --> E{Issues found?};
    E -- Yes --> F[Developer fixes issues];
    E -- No --> G[Proceed to Gerrit submission];
    D -- "OpenOCD specific checks (e.g., Markdown linting)" --> H[Additional checks];
```
Sources: [tools/scripts/checkpatch.pl](), [.checkpatch.conf](), [tools/scripts/checkpatch.pl:95-99](), [HACKING:46-115]()

## Release Process

The OpenOCD release process is designed to produce stable and consistent versions of the software. It involves a series of automated and manual steps to ensure quality and proper versioning.

*   **Release Motivation**: Releases provide stable versions for users, enable consistent packaging by distributors, and allow developers to focus on larger issues. For details, see [Why Produce Releases?](doc/manual/release.txt:15-43).
*   **Version Labels**: OpenOCD uses a `x.y.z` versioning scheme, with additional tags for release candidates (`-rcN`) and development versions (`-dev`). The `tools/release/version.sh` script is used to manipulate these version IDs. For details, see [Version Labels](doc/manual/release.txt:58-71) and [tools/release/version.sh]().
*   **Release Script**: The `tools/release.sh` script automates many aspects of the release process, including bootstrapping, configuring, building, and packaging.
*   **Snapshot Releases**: The CI/CD pipeline automatically generates snapshot releases on every push, as configured in [.github/workflows/snapshot.yml](). These snapshots are useful for testing the latest development changes.

### Release Process Flow
```mermaid
graph TD
    A[Developer commits changes] --> B{Push to repository};
    B --> C[CI/CD Snapshot Workflow (.github/workflows/snapshot.yml)];
    C -- "Automated build, test, package" --> D[Snapshot Release];
    B --> E[Maintainer initiates formal release (tools/release.sh)];
    E -- "Version bumping (tools/release/version.sh)" --> F[Bootstrap (./bootstrap)];
    F --> G[Configure (./configure)];
    G --> H[Build (make)];
    H --> I[Package (make distcheck)];
    I --> J[Stage archives];
    J --> K[Formal Release (e.g., 0.12.0)];
    K -- "Updates NEWS file" --> L[NEWS file (NEWS)];
```
Sources: [doc/manual/release.txt:15-43](), [doc/manual/release.txt:58-71](), [tools/release.sh](), [tools/release/version.sh](), [.github/workflows/snapshot.yml](), [bootstrap]()

For more in-depth information on contributing to OpenOCD, including detailed coding standards and the Gerrit workflow, please visit [Contributing and Coding Standards](#7.1). For a comprehensive understanding of the testing framework and how to leverage it, refer to [Testing Infrastructure](#7.2).

---

