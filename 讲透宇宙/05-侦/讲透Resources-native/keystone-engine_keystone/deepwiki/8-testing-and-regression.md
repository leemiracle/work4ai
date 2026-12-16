<!-- source: DeepWiki mcp.deepwiki.com · repo keystone-engine/keystone · page 8 Testing and Regression · fetched 2026-11-16 -->

# Testing and Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bindings/Makefile](bindings/Makefile)
- [include/keystone/riscv.h](include/keystone/riscv.h)
- [llvm/CMakeLists.txt](llvm/CMakeLists.txt)
- [llvm/include/llvm/MC/MCInstrDesc.h](llvm/include/llvm/MC/MCInstrDesc.h)
- [llvm/include/llvm/Object/ELFObjectFile.h](llvm/include/llvm/Object/ELFObjectFile.h)
- [llvm/include/llvm/Support/ELFRelocs/RISCV.def](llvm/include/llvm/Support/ELFRelocs/RISCV.def)
- [suite/regress/arm_blx_rel_thumb.py](suite/regress/arm_blx_rel_thumb.py)
- [suite/regress/test1.py](suite/regress/test1.py)
- [suite/regress/x64_bigint.py](suite/regress/x64_bigint.py)
- [suite/regress/x86_ds_default.py](suite/regress/x86_ds_default.py)
- [suite/regress/x86_int_3.py](suite/regress/x86_int_3.py)
- [suite/regress/x86_jmp0.py](suite/regress/x86_jmp0.py)
- [suite/regress/x86_jmp_ptr5.py](suite/regress/x86_jmp_ptr5.py)
- [suite/regress/x86_nasm.py](suite/regress/x86_nasm.py)
- [suite/regress/x86_nasm_directives.py](suite/regress/x86_nasm_directives.py)

</details>



This page documents the testing infrastructure and regression testing suite of the Keystone Assembler Engine. It provides an overview of how Keystone verifies its functionality across different architectures and binding languages, how tests are organized, and how to run and create tests to verify fixes or new features.

## Overview of Testing Infrastructure

Keystone employs a structured approach to testing with a focus on regression tests that ensure once-fixed issues remain fixed and that new features work as expected across all supported architectures and languages.

```mermaid
flowchart TD
    subgraph "Test Infrastructure"
        Core["Core C Tests"]
        Bindings["Language Binding Tests"]
        Regression["Regression Tests"]
        Samples["Sample Programs"]
    end

    Core --> TestExecution["Test Execution"]
    Bindings --> TestExecution
    Regression --> TestExecution
    Samples --> TestExecution

    TestExecution --> Results["Test Results"]
    Results --> |"Pass/Fail"| Verification["Verification"]

    Verification --> |"Fail"| IssueTracking["Issue Tracking"]
    Verification --> |"Pass"| CI["Continuous Integration"]
```

Sources: [bindings/Makefile:17-24](), [suite/regress/test1.py:1-23]()

## Regression Test Framework

Keystone's regression tests are primarily written in Python, leveraging the Python binding of Keystone to test assembly operations across different architectures and edge cases. The regression test framework is built around a `RegressTest` base class that test cases extend.

```mermaid
classDiagram
    class RegressTest {
        +runTest()
        +assertEqual()
    }
    
    class TestX86 {
        +runTest()
    }
    
    class TestARM {
        +runTest()
    }
    
    class TestRISCV {
        +runTest()
    }
    
    RegressTest <|-- TestX86
    RegressTest <|-- TestARM
    RegressTest <|-- TestRISCV
```

Sources: [suite/regress/x86_nasm.py:12-23](), [suite/regress/arm_blx_rel_thumb.py:12-20](), [suite/regress/x64_bigint.py:12-28]()

### Test Structure and Organization

The regression tests are organized in the `suite/regress/` directory by architecture and feature. Each test typically follows this pattern:

1. Initialize a Keystone engine for a specific architecture/mode
2. Assemble a code snippet that tests a particular feature or regression
3. Assert that the encoded bytes match the expected output

Here's a typical test file structure:

```
suite/regress/
├── regress.py                # Base test framework
├── x86_nasm.py               # x86 NASM syntax tests
├── x86_jmp0.py               # Test for a specific x86 instruction
├── arm_blx_rel_thumb.py      # ARM-specific tests
└── ...                       # Other architecture and feature tests
```

Sources: [suite/regress/x86_nasm.py:1-31](), [suite/regress/x86_jmp0.py:1-36](), [suite/regress/arm_blx_rel_thumb.py:1-23]()

## Test Execution Workflow

The testing process in Keystone follows a differential testing approach where the output of test cases is compared against known correct output. This is orchestrated by the Makefile in the bindings directory.

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Make as Makefile
    participant CSample as C Samples
    participant Binding as Language Binding
    participant Compare as Diff Comparison

    Dev->>Make: make samples
    Make->>CSample: Build C samples
    CSample->>Make: Generate expected output
    Make->>Binding: Run binding tests
    Binding->>Make: Generate actual output
    Make->>Compare: Compare expected vs actual
    Compare->>Dev: Report differences
```

Sources: [bindings/Makefile:25-49](), [bindings/Makefile:66-73]()

## Test Types and Coverage

### Architecture Tests

Keystone has regression tests for all supported architectures. These tests verify that assembly instructions are correctly encoded for each architecture.

| Architecture | Test Files | Features Tested |
|--------------|------------|-----------------|
| x86/x64      | x86_nasm.py, x86_jmp0.py, x64_bigint.py | NASM syntax, jumps, big integers |
| ARM          | arm_blx_rel_thumb.py | Relative BLX in Thumb mode |
| MIPS         | Various | Common instructions |
| SPARC        | Various | Common instructions |
| RISCV        | Various | Common instructions |

Sources: [suite/regress/x86_nasm.py:1-31](), [suite/regress/x64_bigint.py:1-31](), [suite/regress/arm_blx_rel_thumb.py:1-23]()

### Syntax Tests

Keystone supports multiple assembly syntaxes, particularly for x86, and tests ensure these work correctly.

| Syntax | Test Files | Features Tested |
|--------|------------|-----------------|
| Intel (default) | Various x86 tests | Default syntax operations |
| AT&T | x86_jmp0.py | AT&T specific syntax |
| NASM | x86_nasm.py, x86_nasm_directives.py | NASM syntax and directives |

Sources: [suite/regress/x86_nasm.py:16-17](), [suite/regress/x86_jmp0.py:17-21]()

### Feature-Specific Tests

Tests also target specific features or edge cases that have been problematic in the past.

| Feature | Test Files | Description |
|---------|------------|-------------|
| Big Integers | x64_bigint.py | Tests handling of large immediate values |
| Jump Instructions | x86_jmp0.py | Tests various jump instructions |
| Memory References | x86_jmp_ptr5.py | Tests memory operand encoding |
| NASM Directives | x86_nasm_directives.py | Tests NASM-specific directives |

Sources: [suite/regress/x64_bigint.py:4-6](), [suite/regress/x86_jmp0.py:3-6](), [suite/regress/x86_jmp_ptr5.py:3-6]()

## Running Tests

Tests can be run using the Makefile in the bindings directory. The most common commands are:

```bash
# Run all tests
make samples

# Test a specific language binding
make sample_python

# Check the output against expected results
make sample_diff
```

The test process:
1. Builds C sample programs to generate expected output
2. Runs equivalent tests through language bindings
3. Compares outputs to verify they match

Sources: [bindings/Makefile:25-49](), [bindings/Makefile:66-73]()

## Creating New Regression Tests

When fixing bugs or adding features, it's important to add regression tests to prevent future regressions. Here's the process for creating a new test:

1. Create a new Python file in `suite/regress/` following the naming convention
2. Implement a class that extends `RegressTest`
3. Implement the `runTest` method with your test case
4. Document the GitHub issue being fixed (if applicable)

Example template for a new test:

```python
#!/usr/bin/python

# Github issue: #123456
# Author: Your Name

from keystone import *
import regress

class TestArch(regress.RegressTest):
    def runTest(self):
        # Initialize Keystone engine
        ks = Ks(KS_ARCH_X86, KS_MODE_32)
        # Assemble test code
        encoding, count = ks.asm(b"test instruction")
        # Assert expected result
        self.assertEqual(encoding, [0x12, 0x34])

if __name__ == '__main__':
    regress.main()
```

Sources: [suite/regress/test1.py:1-23](), [suite/regress/x86_nasm.py:1-31]()

## Test Coverage and Quality Assurance

The regression test suite aims to cover:

1. All supported architectures (X86, ARM, MIPS, SPARC, RISCV, etc.)
2. All supported assembly syntaxes
3. Edge cases and special instructions
4. Previously fixed bugs to prevent regressions

```mermaid
graph TD
    subgraph "Test Coverage Areas"
        Arch["Architecture Support"]
        Syntax["Assembly Syntax"]
        Features["Special Features"]
        Bugs["Regression Tests"]
    end

    Arch --> X86["X86/X64 Tests"]
    Arch --> ARM["ARM Tests"]
    Arch --> MIPS["MIPS Tests"]
    Arch --> RISCV["RISC-V Tests"]
    Arch --> Others["Other Architectures"]

    Syntax --> Intel["Intel Syntax"]
    Syntax --> ATT["AT&T Syntax"]
    Syntax --> NASM["NASM Syntax"]

    Features --> BigInts["Big Integers"]
    Features --> Directives["Assembly Directives"]
    Features --> MemRefs["Memory References"]

    Bugs --> GHIssues["GitHub Issues"]
    Bugs --> EdgeCases["Edge Cases"]
```

Sources: [bindings/Makefile:7-13](), [suite/regress/x86_nasm.py:3-6](), [suite/regress/x64_bigint.py:3-6]()

## Integration with Build System

Keystone's testing infrastructure is integrated with its build system. The LLVM-based build configuration includes options for enabling and running tests.

| CMake Option | Description |
|--------------|-------------|
| LLVM_BUILD_TESTS | Controls whether to build LLVM unit tests |
| LIT_ARGS | Arguments to pass to the LLVM integrated tester |

Sources: [llvm/CMakeLists.txt:278-282](), [llvm/CMakeLists.txt:293-294]()

When building Keystone from source, tests can be enabled and run as part of the build process to ensure the build is functioning correctly.

## Cross-language Testing

One of Keystone's strengths is its multiple language bindings. The testing infrastructure verifies that all language bindings produce the same results.

```mermaid
flowchart TD
    subgraph "Language Bindings Tests"
        Python["Python Bindings"]
        Rust["Rust Bindings"]
        Go["Go Bindings"]
        NodeJS["NodeJS Bindings"]
        Ruby["Ruby Bindings"]
    end

    CSamples["C Reference Samples"] --> ExpectedOutput["Expected Output"]
    
    Python --> PythonOutput["Python Output"]
    Rust --> RustOutput["Rust Output"]
    Go --> GoOutput["Go Output"]
    NodeJS --> NodeOutput["NodeJS Output"]
    Ruby --> RubyOutput["Ruby Output"]
    
    PythonOutput --> Comparison["Comparison"]
    RustOutput --> Comparison
    GoOutput --> Comparison
    NodeOutput --> Comparison
    RubyOutput --> Comparison
    ExpectedOutput --> Comparison
    
    Comparison --> Results["Test Results"]
```

Sources: [bindings/Makefile:40-61](), [bindings/Makefile:84-89]()

## Conclusion

Keystone's testing infrastructure ensures the reliability and correctness of the assembler engine across multiple architectures and programming languages. The regression test suite particularly helps maintain backward compatibility and prevents the reintroduction of fixed bugs.

Contributors to Keystone are encouraged to add tests for new features or bug fixes to maintain the quality and reliability of the codebase.