<!-- source: DeepWiki mcp.deepwiki.com · repo Decompollaborate/rabbitizer · page 7 Testing · fetched 2026-11-16 -->

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check_format.yml](.github/workflows/check_format.yml)
- [.github/workflows/check_tables.yml](.github/workflows/check_tables.yml)
- [.github/workflows/isolated_python_build.yml](.github/workflows/isolated_python_build.yml)
- [.github/workflows/make.yml](.github/workflows/make.yml)
- [.github/workflows/md_lint.yml](.github/workflows/md_lint.yml)
- [.github/workflows/publish_crate.yml](.github/workflows/publish_crate.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [tests/c/instruction_checks/expected_disasm_utils.h](tests/c/instruction_checks/expected_disasm_utils.h)
- [tests/c/instruction_checks/jalr.c](tests/c/instruction_checks/jalr.c)
- [tests/c/instruction_checks/plain_disassembly.c](tests/c/instruction_checks/plain_disassembly.c)
- [tests/c/instruction_checks/r5900_trunc_cvt.c](tests/c/instruction_checks/r5900_trunc_cvt.c)
- [tests/run_instruction_checks.sh](tests/run_instruction_checks.sh)
- [tests/run_logic_checks.sh](tests/run_logic_checks.sh)

</details>



Rabbitizer employs a multi-layered testing strategy to ensure correctness across its core C library, language bindings, and various MIPS architecture extensions. The test suite ranges from low-level bitfield validation to high-level integration tests using assembly fixtures.

The testing infrastructure is integrated into the GitHub Actions CI/CD pipeline, ensuring that every push and pull request is validated across multiple environments, including C, Python, and Rust workflows [[.github/workflows/make.yml:4-5](), [.github/workflows/publish_crate.yml:3-4](), [.github/workflows/isolated_python_build.yml:3-4]()].

### Test Architecture Overview

The testing suite is divided into four primary categories:

1.  **C Instruction Checks**: Direct validation of the core disassembly engine using predefined word-to-string mappings.
2.  **Logic Checks**: Verification of internal descriptor logic, versioning, and instruction categorization.
3.  **Python & Rust Unit Tests**: Language-specific tests that verify bindings and high-level APIs.
4.  **Assembly Fixtures**: Round-trip verification where assembly files are disassembled and compared against expected outputs.

#### System Testing Flow
"Testing Workflow and Entity Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        "C Tests"
        "Logic Validation"
        "Python Bindings Test"
        "Rust Crate Test"
    end

    subgraph "Code Entity Space"
        "C Tests" --> "expected_disasm_utils.h"
        "C Tests" --> "run_instruction_checks.sh"
        
        "Logic Validation" --> "run_logic_checks.sh"
        
        "Python Bindings Test" --> "unit_tests_py.yml"
        "Python Bindings Test" --> "disasm_test.py"
        
        "Rust Crate Test" --> "publish_crate.yml"
        "Rust Crate Test" --> "cargo test"
    end

    subgraph "Execution Layer"
        "run_instruction_checks.sh" --> "plain_disassembly.elf"
        "run_instruction_checks.sh" --> "jalr.elf"
        "run_instruction_checks.sh" --> "r5900_disasm.elf"
        "unit_tests_py.yml" --> "PyInit_rabbitizer"
    end
```
**Sources:** [[tests/run_instruction_checks.sh:8-15](), [.github/workflows/make.yml:65-88](), [.github/workflows/publish_crate.yml:40-53]()]

---

## C Instruction and Logic Tests

The core C library is tested using specialized test binaries compiled from the `tests/c/instruction_checks/` directory. These tests utilize a `TestEntry` structure to define expected disassembly for specific 32-bit words [[tests/c/instruction_checks/expected_disasm_utils.h:64-70]()].

### Key Components
*   **`expected_disasm_utils.h`**: Provides the `TEST_ENTRY` macro and the `check_expected_output` function, which initializes a `RabbitizerInstruction`, disassembles it, and compares the result to a string literal [[tests/c/instruction_checks/expected_disasm_utils.h:72-73](), [tests/c/instruction_checks/expected_disasm_utils.h:153-191]()].
*   **Architecture Specific Tests**: Separate binaries exist for CPU (`plain_disassembly.c`), PS1 GTE (`r3000gte_disasm.c`), PSP Allegrex (`r4000allegrex_disasm.c`), and PS2 R5900 (`r5900_disasm.c`) [[tests/run_instruction_checks.sh:8-15]()].
*   **Combinatorial Tests**: The `jalr.c` test programmatically generates all 1,024 possible `jalr` register combinations to verify both implicit and explicit return address syntaxes [[tests/c/instruction_checks/jalr.c:33-41]()].

For details, see [C Instruction and Logic Tests](#7.1).

**Sources:** [[tests/c/instruction_checks/expected_disasm_utils.h:64-100](), [tests/c/instruction_checks/plain_disassembly.c:14-59](), [tests/c/instruction_checks/jalr.c:20-31]()]

---

## Python and Assembly Tests

The Python bindings are tested via `disasm_test.py` (referenced in CI) to ensure that the C-extension correctly exposes instruction metadata and configuration options to the Python environment [[.github/workflows/isolated_python_build.yml:26-29]()].

### Assembly Verification
Rabbitizer uses assembly fixtures to perform "golden file" testing. These fixtures include:
*   **R3000GTE**: `gte_instrs.s` for PlayStation coprocessor instructions.
*   **R4000ALLEGREX**: Specific fixtures for PSP-specific VFPU and CPU instructions.
*   **R5900**: Tests for Emotion Engine specific behavior, such as `trunc.w.s` vs `cvt.w.s` under different `gnuMode` settings [[tests/c/instruction_checks/r5900_trunc_cvt.c:14-19]()].

For details, see [Python and Assembly Tests](#7.2).

**Sources:** [[tests/c/instruction_checks/r5900_trunc_cvt.c:12-19](), [.github/workflows/isolated_python_build.yml:1-30]()]

---

## Continuous Integration (CI)

The project uses GitHub Actions to automate testing across different languages and platforms.

| Workflow | Purpose | Key Commands |
| :--- | :--- | :--- |
| `make.yml` | C API & Instruction Checks | `make`, `run_instruction_checks.sh` |
| `publish_crate.yml` | Rust Crate Validation | `cargo test`, `cargo clippy` |
| `check_format.yml` | Code Style Enforcement | `make format`, `make tidy` |
| `check_tables.yml` | Code Generation Integrity | `make -C tables distclean` |

### CI Execution Graph
"CI Pipeline Hierarchy"
```mermaid
graph LR
    subgraph "CI Entry"
        "push/PR"
    end

    subgraph "C Validation"
        "push/PR" --> "build_repo"
        "build_repo" --> "instruction_checks_all"
        "build_repo" --> "logic_checks"
    end

    subgraph "Rust Validation"
        "push/PR" --> "run_tests"
        "run_tests" --> "check_clippy"
        "check_clippy" --> "msrv"
    end

    subgraph "Maintenance"
        "push/PR" --> "check_format"
        "push/PR" --> "check_tables"
    end
```
**Sources:** [[.github/workflows/make.yml:7-88](), [.github/workflows/publish_crate.yml:7-70](), [.github/workflows/check_format.yml:7-56](), [.github/workflows/check_tables.yml:7-30]()]

---

