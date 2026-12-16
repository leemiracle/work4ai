<!-- source: DeepWiki mcp.deepwiki.com · repo YosysHQ/yosys · page 9 Testing and Development · fetched 2026-11-19 -->

# Testing and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.yml](.github/ISSUE_TEMPLATE/bug_report.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/ISSUE_TEMPLATE/docs_report.yml](.github/ISSUE_TEMPLATE/docs_report.yml)
- [.github/ISSUE_TEMPLATE/feature_request.yml](.github/ISSUE_TEMPLATE/feature_request.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/source/appendix/primer.rst](docs/source/appendix/primer.rst)
- [docs/source/using_yosys/synthesis/abc.rst](docs/source/using_yosys/synthesis/abc.rst)
- [docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst](docs/source/yosys_internals/extending_yosys/advanced_bugpoint.rst)
- [docs/source/yosys_internals/extending_yosys/contributing.rst](docs/source/yosys_internals/extending_yosys/contributing.rst)
- [docs/source/yosys_internals/extending_yosys/index.rst](docs/source/yosys_internals/extending_yosys/index.rst)
- [docs/source/yosys_internals/extending_yosys/test_suites.rst](docs/source/yosys_internals/extending_yosys/test_suites.rst)
- [tests/Makefile](tests/Makefile)
- [tests/aiger/generate_mk.py](tests/aiger/generate_mk.py)
- [tests/arch/generate_mk.py](tests/arch/generate_mk.py)
- [tests/bram/generate_mk.py](tests/bram/generate_mk.py)
- [tests/common.mk](tests/common.mk)
- [tests/cxxrtl/generate_mk.py](tests/cxxrtl/generate_mk.py)
- [tests/fmt/generate_mk.py](tests/fmt/generate_mk.py)
- [tests/gen_tests_makefile.py](tests/gen_tests_makefile.py)
- [tests/liberty/generate_mk.py](tests/liberty/generate_mk.py)
- [tests/memfile/generate_mk.py](tests/memfile/generate_mk.py)
- [tests/memlib/generate_mk.py](tests/memlib/generate_mk.py)
- [tests/realmath/generate_mk.py](tests/realmath/generate_mk.py)
- [tests/rpc/generate_mk.py](tests/rpc/generate_mk.py)
- [tests/svinterfaces/generate_mk.py](tests/svinterfaces/generate_mk.py)
- [tests/xprop/generate_mk.py](tests/xprop/generate_mk.py)

</details>



The Yosys Open Synthesis Suite maintains a robust infrastructure for ensuring correctness across a wide variety of hardware architectures and synthesis flows. This section provides a high-level overview of how to verify Yosys functionality, use developer-oriented commands for design minimization and debugging, and follow community guidelines for contributions.

## Test Infrastructure

Yosys employs a multi-tiered testing strategy ranging from unit tests of kernel components to full-flow integration tests for specific FPGA architectures. The primary entry point for testing is the root `Makefile`, which provides targets such as `make test`, `make vanilla-test`, and `make unit-test` [docs/source/yosys_internals/extending_yosys/test_suites.rst:9-11]().

### Test Suite Organization
The test infrastructure is managed via a central Makefile in the `tests/` directory [tests/Makefile:1-128](). Most functional and architecture-specific tests utilize a generation script, `gen_tests_makefile.py`, which dynamically creates Makefiles within test subdirectories based on available `.ys` (Yosys script), `.tcl`, and `.sv` files [tests/gen_tests_makefile.py:1-142]().

| Test Category | Description | Key Files/Tools |
|:---|:---|:---|
| **Vanilla Tests** | The majority of the test coverage, executing Yosys scripts against Verilog or RTLIL inputs [docs/source/yosys_internals/extending_yosys/test_suites.rst:14-32](). | `tests/Makefile`, `autotest.sh` |
| **Unit Tests** | C++ tests for core kernel functionality using the Google Test framework [docs/source/yosys_internals/extending_yosys/test_suites.rst:33-49](). | `tests/unit/` |
| **Architecture Tests** | Verification of synthesis flows for specific targets (Xilinx, Lattice, Intel, etc.) [tests/Makefile:20-35](). | `tests/arch/` |
| **Functional Tests** | Tests for functional-language backends and formal verification components [docs/source/yosys_internals/extending_yosys/test_suites.rst:50-80](). | `tests/functional/` |

For details on adding new tests or configuring the test runner, see **[Test Infrastructure](#9.1)**.

### Testing Workflow
```mermaid
graph TD
    subgraph "Test Generation"
        A["gen_tests_makefile.py"] -- "Scans" --> B["*.ys, *.sv, *.tcl"]
        A -- "Generates" --> C["Subdirectory Makefile"]
    end

    subgraph "Execution"
        D["Root Makefile"] -- "make vanilla-test" --> E["tests/Makefile"]
        E -- "Invokes" --> C
        C -- "Runs" --> F["Yosys Binary"]
        F -- "Produces" --> G["*.log / *.result"]
    end

    subgraph "Verification"
        G -- "grep PASS/FAIL" --> H["Summary Report"]
    end
```
Sources: [tests/Makefile:82-116](), [tests/gen_tests_makefile.py:15-64](), [tests/common.mk:8-35]().

## Developer Tools and Contributing

Yosys provides several internal tools designed to assist developers in debugging complex synthesis issues and minimizing failing test cases.

### Developer Utilities
*   **`bugpoint`**: A command used to automatically minimize a design while maintaining a specific failure condition (e.g., a crash or a specific error message). This is essential for creating Minimal, Complete, and Verifiable Examples (MCVE) [docs/source/yosys_internals/extending_yosys/contributing.rst:28-35]().
*   **`show`**: A pass that generates Graphviz DOT files for visualizing the RTLIL netlist at any stage of the synthesis process.
*   **Equivalence Checking**: Passes like `equiv_make`, `equiv_simple`, and `equiv_status` allow developers to verify that optimizations have not changed the functional behavior of a design.
*   **`stat`**: Provides detailed statistics on cell usage and design complexity.

### Contribution Guidelines
The project follows a standard GitHub-based workflow. Contributors are encouraged to:
1.  Report bugs via the issue tracker with a clear title and reproduction steps [docs/source/yosys_internals/extending_yosys/contributing.rst:7-23]().
2.  Provide minimized designs using `bugpoint` or manual reduction [docs/source/yosys_internals/extending_yosys/contributing.rst:139-157]().
3.  Discuss complex features on the Discourse forum or during the "Developer Jour Fixe" meetings before implementation [docs/source/yosys_internals/extending_yosys/contributing.rst:169-190]().

For details on design minimization and submission standards, see **[Developer Tools and Contributing](#9.2)**.

### Bug Reporting Data Flow
```mermaid
graph LR
    User["User/Developer"] -- "Identifies Bug" --> BP["bugpoint command"]
    BP -- "Reduces Design" --> MCVE["Minimized .v / .ys"]
    MCVE -- "Submit" --> GH["GitHub Issue Tracker"]
    GH -- "Verified By" --> CI["GitHub Actions (CI)"]
    CI -- "Triggers" --> TM["tests/Makefile"]
```
Sources: [docs/source/yosys_internals/extending_yosys/contributing.rst:28-65](), [CONTRIBUTING.md:8-16](), [.github/ISSUE_TEMPLATE/bug_report.yml:46-78]().

---

