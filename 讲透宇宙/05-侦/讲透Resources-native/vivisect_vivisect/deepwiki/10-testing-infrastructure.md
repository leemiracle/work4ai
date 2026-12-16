<!-- source: DeepWiki mcp.deepwiki.com · repo vivisect/vivisect · page 10 Testing Infrastructure · fetched 2026-11-16 -->

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [.github/workflows/style.yml](.github/workflows/style.yml)
- [TESTING.md](TESTING.md)
- [envi/tests/test_expression.py](envi/tests/test_expression.py)
- [vdb/recon/__init__.py](vdb/recon/__init__.py)
- [vdb/recon/sniper.py](vdb/recon/sniper.py)
- [vdb/tests/testrecon.py](vdb/tests/testrecon.py)
- [vdb/tests/teststalker.py](vdb/tests/teststalker.py)
- [vivisect/tests/linux_amd64_chown_data.py](vivisect/tests/linux_amd64_chown_data.py)
- [vivisect/tests/linux_amd64_libc_2_27_data.py](vivisect/tests/linux_amd64_libc_2_27_data.py)
- [vivisect/tests/linux_amd64_libstdc_data.py](vivisect/tests/linux_amd64_libstdc_data.py)
- [vivisect/tests/linux_amd64_ls_data.py](vivisect/tests/linux_amd64_ls_data.py)
- [vivisect/tests/linux_arm_sh_data.py](vivisect/tests/linux_arm_sh_data.py)
- [vivisect/tests/linux_i386_libc_2_13_data.py](vivisect/tests/linux_i386_libc_2_13_data.py)
- [vivisect/tests/linux_i386_libstdc_data.py](vivisect/tests/linux_i386_libstdc_data.py)
- [vivisect/tests/openbsd_amd64_ls_data.py](vivisect/tests/openbsd_amd64_ls_data.py)
- [vivisect/tests/qnx_arm_ksh_data.py](vivisect/tests/qnx_arm_ksh_data.py)
- [vivisect/tests/testelf.py](vivisect/tests/testelf.py)

</details>



The Vivisect project utilizes a multi-layered testing infrastructure to ensure the stability of its binary analysis engine, architecture emulation, and debugging frameworks. The suite ranges from low-level instruction emulation tests to high-level "stability" tests that verify analysis consistency against known-good data for various executable formats.

## Test Suite Organization

Testing is distributed across the major sub-packages of the repository. The infrastructure primarily relies on the standard Python `unittest` framework and is designed to be executed via `python3 -m unittest discover` [[.circleci/config.yml:24-24]()] [[TESTING.md:1-1]]().

### Core Components
*   **Architecture Emulation (`envi`):** Tests for instruction decoding, register state, and memory effects across supported ISAs (ARM, i386, amd64, etc.).
*   **Workspace Analysis (`vivisect`):** Tests for format parsers (PE, ELF, Mach-O), symboliks, calling conventions, and the analysis pipeline.
*   **Debugger Framework (`vtrace` / `vdb`):** Tests for breakpoint hit logic, thread management, memory access, and the "Stalker" code coverage tool.
*   **Stability Testing:** A specialized framework that compares current analysis results (functions, names, imports, relocations) against a "golden" baseline.

For details on the organization of analysis and architecture tests, see [Vivisect and envi Test Suites](#10.1).

---

## Stability Testing and Binary Data

Vivisect employs "Stability Tests" to prevent regressions in its analysis engine. Instead of just checking for crashes, these tests perform a full analysis of a binary and compare the resulting workspace metadata against pre-computed ground truth.

### The ELF Stability Suite
The `ELFTests` class in `vivisect/tests/testelf.py` [[vivisect/tests/testelf.py:60-60]()] demonstrates this pattern. It iterates through a collection of binaries across different architectures (Linux amd64, Linux i386, QNX ARM, OpenBSD amd64) [[vivisect/tests/testelf.py:63-77]()] and validates:
*   **Functions:** Ensuring all expected functions are discovered.
*   **Names:** Comparing symbol names while ignoring minor duplicate suffixes [[vivisect/tests/testelf.py:36-51]()].
*   **Imports/Exports:** Validating the resolution of dynamic symbols [[vivisect/tests/testelf.py:56-57]()].
*   **ELF PLT Uniformity:** A specialized check `do_check_elfplt` ensures that Procedure Linkage Table entries are identified uniformly [[vivisect/tests/testelf.py:110-151]()].

### Data Files
Baseline data is stored in Python modules (e.g., `linux_amd64_ls_data.py`) which contain dictionaries of expected addresses and symbols [[vivisect/tests/linux_amd64_ls_data.py:1-125]()]. These baselines are generated for various common libraries and utilities:
*   `libc` (multiple versions/archs) [[vivisect/tests/linux_amd64_libc_2_27_data.py:1-1]()].
*   `libstdc++` [[vivisect/tests/linux_amd64_libstdc_data.py:1-1]()].
*   System utilities like `ls`, `sh`, and `chown` [[vivisect/tests/linux_arm_sh_data.py:1-1]()] [[vivisect/tests/linux_amd64_chown_data.py:1-1]]().

---

## CI/CD and Coverage Configuration

The project uses automated pipelines to ensure code quality across different Python versions and platforms.

### CircleCI Configuration
The primary CI pipeline is defined in `.circleci/config.yml` [[.circleci/config.yml:1-1]()].
*   **Environment:** Uses a Docker image (e.g., `cimg/python:3.11.4`) [[.circleci/config.yml:51-51]()].
*   **External Data:** Clones a separate repository, `vivtestfiles`, to provide the large binary blobs required for stability testing [[.circleci/config.yml:34-34]()].
*   **Multi-arch Support:** Installs `i386` libraries on the runner to support testing 32-bit emulation and debugging components [[.circleci/config.yml:38-40]()].

### GitHub Actions
GitHub Actions are utilized for auxiliary tasks, such as linting and style enforcement (e.g., `.github/workflows/style.yml`), ensuring the codebase adheres to project standards before merging.

### Testing Architecture Overview

The following diagram illustrates the relationship between the test runners, the analysis engine, and the stability data.

**Test Execution Flow**
```mermaid
graph TD
    subgraph "CI_Environment"
        RUNNER["unittest discover"]
        VTEST["vivtestfiles (Binaries)"]
    end

    subgraph "Vivisect_Package"
        VCLI["VivCli / VivWorkspace"]
        ELF_P["Elf Parser"]
        AMODS["Analysis Modules"]
    end

    subgraph "Stability_Baselines"
        LS_DATA["linux_amd64_ls_data"]
        LIBC_DATA["linux_i386_libc_data"]
    end

    RUNNER --> VCLI
    VCLI --> VTEST
    VCLI --> ELF_P
    VCLI --> AMODS
    
    RUNNER --> LS_DATA
    RUNNER --> LIBC_DATA
    
    RUNNER -- "Compares Result vs Baseline" --> VCLI
```
Sources: [[vivisect/tests/testelf.py:81-98]()], [[.circleci/config.yml:24-34]()]

---

## Debugger and Recon Testing

The `vtrace` and `vdb` test suites focus on the interaction between the debugger and live processes. This includes testing the "Recon" subsystem, which monitors library calls.

### Recon Subsystem
The Recon system uses `ReconBreak` (a subclass of `vt_breakpoints.Breakpoint`) to intercept well-known library calls [[vdb/recon/__init__.py:101-105]()]. Tests in `vdb/tests/testrecon.py` verify that:
*   Calling conventions are correctly detected for the platform (e.g., `stdcall` for Windows i386, `sysvamd64call` for Linux amd64) [[vdb/recon/__init__.py:20-24]()].
*   Arguments are correctly extracted and formatted as strings, pointers, or integers [[vdb/recon/__init__.py:26-76]()].

For details on debugger-specific testing, see [vtrace and vdb Test Suites](#10.2).

**Recon Breakpoint Logic**
```mermaid
graph LR
    subgraph "vtrace_Entity_Space"
        TR["vtrace.Trace"]
        BP["vtrace.breakpoints.Breakpoint"]
    end

    subgraph "vdb_Recon_Logic"
        RB["vdb.recon.ReconBreak"]
        GETA["getArgs()"]
        REPR["reprargs()"]
    end

    RB -- "inherits" --> BP
    RB -- "uses" --> GETA
    RB -- "uses" --> REPR
    GETA -- "queries" --> TR
    REPR -- "reads memory" --> TR
```
Sources: [[vdb/recon/__init__.py:101-105]()], [[vdb/recon/__init__.py:119-123]()], [[vdb/recon/__init__.py:26-32]()]

---

## Child Pages
- [Vivisect and envi Test Suites](#10.1): Detailed breakdown of architecture emulation tests and binary analysis stability checks.
- [vtrace and vdb Test Suites](#10.2): Detailed coverage of debugger backend testing, breakpoint stability, and the Stalker tool.

Sources:
- CI/CD: [[.circleci/config.yml:1-74]()]
- ELF Testing: [[vivisect/tests/testelf.py:1-151]()]
- Recon Infrastructure: [[vdb/recon/__init__.py:1-150]()]
- Data Baselines: [[vivisect/tests/linux_amd64_ls_data.py:1-130]()], [[vivisect/tests/linux_amd64_chown_data.py:1-108]()]

---

