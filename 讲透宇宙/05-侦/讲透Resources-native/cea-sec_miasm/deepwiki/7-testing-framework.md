<!-- source: DeepWiki mcp.deepwiki.com · repo cea-sec/miasm · page 7 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/disasm/full.py](example/disasm/full.py)
- [example/expression/asm_to_ir.py](example/expression/asm_to_ir.py)
- [example/expression/constant_propagation.py](example/expression/constant_propagation.py)
- [example/expression/get_read_write.py](example/expression/get_read_write.py)
- [example/expression/graph_dataflow.py](example/expression/graph_dataflow.py)
- [example/symbol_exec/depgraph.py](example/symbol_exec/depgraph.py)
- [test/arch/arm/arch.py](test/arch/arm/arch.py)
- [test/arch/mips32/arch.py](test/arch/mips32/arch.py)
- [test/arch/msp430/arch.py](test/arch/msp430/arch.py)
- [test/arch/sh4/arch.py](test/arch/sh4/arch.py)
- [test/arch/x86/arch.py](test/arch/x86/arch.py)
- [test/test_all.py](test/test_all.py)

</details>



The Miasm Testing Framework provides comprehensive testing capabilities to ensure the correctness and stability of Miasm's reverse engineering functionality. This document describes the testing infrastructure, test types, and how to run and create tests for the Miasm project.

## Overview

Miasm's testing framework validates various aspects of the system, from low-level architecture support to high-level analysis features. The framework includes:

- A test orchestration system with support for dependencies and products
- Specialized test classes for different types of components
- A tagging system for categorizing and filtering tests
- Support for multiple execution environments (Python, LLVM, GCC)

The testing framework is primarily implemented in [test/test_all.py](), which serves as both the test runner and the definition point for test classes.

Sources: [test/test_all.py:1-42]()

## Test Organization

The testing infrastructure is structured around a hierarchy of test classes, each targeting specific aspects of Miasm's functionality.

```mermaid
classDiagram
    class Test {
        +base_dir: str
        +command_line: list
        +products: list
        +tags: list
        +depends: list
    }
    class RegressionTest {
        +base_dir: "test/" + base_dir
        +get_sample(sample_name): str
    }
    class ArchUnitTest {
        +jitter_engines: list
    }
    class QEMUTest {
        +SCRIPT_NAME: str
        +SAMPLE_NAME: str
        +EXPECTED_PATH: str
    }
    class SemanticTestAsm {
        +shellcode_script: str
    }
    class SemanticTestExec {
        +launcher_dct: dict
    }
    class Example {
        +sample_dir: str
        +example_dir: str
    }
    class TestDepgraph {
        +example_depgraph: str
        +launcher: str
    }
    
    Test <|-- RegressionTest
    Test <|-- Example
    RegressionTest <|-- ArchUnitTest
    RegressionTest <|-- QEMUTest
    RegressionTest <|-- SemanticTestAsm
    RegressionTest <|-- SemanticTestExec
    RegressionTest <|-- TestDepgraph
    Example <|-- ExampleAssembler
    Example <|-- ExampleDisassembler
    Example <|-- ExampleExpression
    Example <|-- ExampleJitter
    Example <|-- ExampleLoader
    Example <|-- ExampleSymbolExec
    
    ExampleAssembler <|-- ExampleShellcode
    ExampleDisassembler <|-- ExampleDisasmFull
    ExampleJitter <|-- ExampleJitterNoPython
```

Sources: [test/test_all.py:18-86](), [test/test_all.py:126-176](), [test/test_all.py:258-299](), [test/test_all.py:415-506](), [test/test_all.py:482-784]()

### Core Test Components

- **Test**: Base class for all tests, defining common attributes like command line, dependencies, and expected outputs
- **TestSet**: Collection of tests to execute, provides methods to add tests and run them
- **RegressionTest**: Specialized test for regression testing, typically located in the test directory
- **Example**: Specialized test for example code, located in the example directory

The system supports test dependencies (tests that must run before other tests) and products (files produced by tests that may be used by other tests).

Sources: [test/test_all.py:38-49](), [test/test_all.py:39-54](), [test/test_all.py:482-501]()

## Test Types

### Regression Tests

Regression tests ensure that core functionality continues to work as expected after code changes. These tests focus on:

- Core components: graph system, location database, etc.
- Expression system: operations, simplifications, parsing
- IR: symbolic execution, IR transformations
- OS-dependent features: Windows API, Linux stdlib

```mermaid
graph TD
    subgraph "Regression Tests"
        Core["Core Tests"]
        Expression["Expression Tests"]
        IR["IR Tests"]
        OSDep["OS Dependent Tests"]
        Analysis["Analysis Tests"]
    end
    
    Core --> |"Tests"| CoreModules["Core Modules
    - graph.py
    - locationdb.py
    - asmblock.py
    - modint.py"]
    
    Expression --> |"Tests"| ExprModules["Expression Modules
    - expression.py
    - simplifications.py
    - parser.py"]
    
    IR --> |"Tests"| IRModules["IR Modules
    - symbexec.py
    - ir.py
    - reduce_graph.py"]
    
    OSDep --> |"Tests"| OSModules["OS Modules
    - Windows API
    - Linux stdlib"]
    
    Analysis --> |"Tests"| AnalysisModules["Analysis Modules
    - depgraph.py
    - data_flow.py
    - range.py"]
```

Sources: [test/test_all.py:38-54](), [test/test_all.py:310-402]()

### Architecture Tests

Architecture tests validate the correctness of architecture-specific functionality:

- Instruction decoding
- Assembly syntax
- Semantic behavior
- Architecture-specific IR lifting

Each supported architecture (x86, ARM, MIPS, etc.) has its own set of tests with instruction test cases.

Sources: [test/test_all.py:56-69](), [test/test_all.py:72-121](), [test/arch/x86/arch.py:34-556](), [test/arch/arm/arch.py:19-246](), [test/arch/mips32/arch.py:11-241](), [test/arch/msp430/arch.py:19-106](), [test/arch/sh4/arch.py:14-391]()

### QEMU Tests

QEMU tests compare Miasm's behavior against QEMU's implementation, focusing on:

- Instruction execution
- Register operations
- Memory operations
- Flags computation

These tests are particularly important for validating the correctness of the emulation system.

Sources: [test/test_all.py:126-146](), [test/test_all.py:149-244]()

### Semantic Tests

Semantic tests focus on the semantic behavior of assembly code:

- `SemanticTestAsm`: Tests assembling source code into binary
- `SemanticTestExec`: Tests executing assembled code

Sources: [test/test_all.py:258-308]()

### Example Tests

Example tests demonstrate Miasm's usage and serve as functional tests:

- Assembler examples
- Disassembler examples
- Expression analysis examples
- Jitter (Just-In-Time) examples
- Symbol execution examples

Sources: [test/test_all.py:482-501](), [test/test_all.py:504-590](), [test/test_all.py:596-662](), [test/test_all.py:670-704](), [test/test_all.py:720-772](), [test/test_all.py:776-851]()

## Test Execution System

The test execution system in Miasm provides flexibility in running tests with different configurations and environments.

```mermaid
graph TB
    subgraph "Test Execution Flow"
        TestSet["TestSet
        Collection of tests"]
        Arguments["Command-line Arguments
        - Tags filtering
        - Execution mode
        - Coverage"]
        TestRunner["Test Runner
        test_all.py"]
        
        TestSet --> TestRunner
        Arguments --> TestRunner
        
        TestRunner --> Filtering["Test Filtering
        - Include/exclude tags
        - Test selection"]
        
        Filtering --> |"Selected tests"| Execution["Test Execution
        - Sequential/Parallel
        - With/without coverage"]
        
        Execution --> |"Test products"| Results["Test Results
        - Success/Failure
        - Generated files"]
    end
```

Sources: [test/test_all.py:912-977]()

### Command-line Options

The test runner supports multiple command-line options:

| Option | Description |
|--------|-------------|
| `-m, --mono` | Force monothreading |
| `-c, --coverage` | Include code coverage |
| `-t, --omit-tags` | Omit tests based on tags |
| `-o, --only-tags` | Restrict to tests based on tags |
| `-n, --do-not-clean` | Do not clean test products |

Sources: [test/test_all.py:912-924]()

### Tags System

The tags system allows categorizing and filtering tests based on their characteristics:

| Tag | Description |
|-----|-------------|
| `regression` | Regression tests |
| `example` | Examples |
| `long` | Very time-consuming tests |
| `llvm` | Tests requiring LLVM |
| `gcc` | GCC-based tests |
| `python` | Python jitted tests |
| `z3` | Tests needing Z3 dependency |
| `qemu` | QEMU tests |
| `cparser` | Tests needing pycparser |
| `linux` | Tests that must run on Linux |

Sources: [test/test_all.py:26-36]()

## Creating Tests

### Creating Regression Tests

Regression tests are created by extending the `RegressionTest` class:

```python
testset += RegressionTest(["script_name.py"], base_dir="path/to/dir")
```

For tests with expected output files (products):

```python
testset += RegressionTest(["script_name.py"], 
                         base_dir="path/to/dir",
                         products=["output1.txt", "output2.dot"])
```

Sources: [test/test_all.py:310-320]()

### Creating Architecture Tests

Architecture tests require defining test cases with assembly instructions and their binary encodings:

```python
reg_tests_arch = [
    ("address    INSTRUCTION  OPERANDS", "binary_encoding"),
    # More test cases...
]

for s, l in reg_tests_arch:
    # Test disassembly
    mn = machine.dis(binary, options)
    assert str(mn) == assembly_string
    
    # Test assembly
    l = machine.fromstring(assembly_string, options)
    a = machine.asm(l)
    assert binary in a
```

Sources: [test/arch/x86/arch.py:34-556](), [test/arch/arm/arch.py:19-246](), [test/arch/mips32/arch.py:11-241]()

### Creating Example Tests

Example tests demonstrate how to use Miasm's features and validate their functionality:

```python
testset += ExampleClass(["script_name.py", "arg1", "arg2"], 
                       products=["output.dot"])
```

Sources: [test/test_all.py:502-590]()

## Integration with unittest

Miasm's testing framework integrates with Python's `unittest` module for compatibility with standard Python testing tools.

The `TestSequence` class provides this integration by parameterizing tests and running them through the unittest framework.

Sources: [test/test_all.py:861-906]()

## Testing Architecture-Specific Features

Architecture testing is a significant part of Miasm's testing framework, focusing on instruction decoding, encoding, and semantic behavior.

The workflow for architecture tests typically follows this pattern:

```mermaid
graph LR
    subgraph "Architecture Testing Workflow"
        TestCases["Test Cases
        - Assembly instructions
        - Binary encodings"]
        
        TestCases --> Disassembly["Disassembly Test
        Binary → Assembly"]
        
        Disassembly --> Assembly["Assembly Test
        Assembly → Binary"]
        
        Assembly --> Semantic["Semantic Test
        Execute instructions"]
    end
```

Each architecture module (x86, ARM, MIPS, etc.) includes comprehensive test cases for its instruction set.

Sources: [test/arch/x86/arch.py:1-836](), [test/arch/arm/arch.py:1-787](), [test/arch/mips32/arch.py:1-277](), [test/arch/msp430/arch.py:1-108](), [test/arch/sh4/arch.py:1-433]()

## Example Use Cases

### Basic Regression Test

Running a simple regression test for a core module:

```bash
python test/test_all.py -o regression
```

### Architecture-Specific Test

Testing a specific architecture:

```bash
python test/test_all.py -o regression -o x86
```

### Testing with Different JIT Engines

Testing with specific JIT engines:

```bash
python test/test_all.py -o llvm  # Test with LLVM JIT
python test/test_all.py -o gcc   # Test with GCC JIT
python test/test_all.py -o python # Test with Python JIT
```

Sources: [test/test_all.py:75-121](), [test/test_all.py:784-849]()

## Conclusion

Miasm's testing framework provides a robust system for validating the correctness of the various components of the framework. By combining different test types, execution environments, and validation methods, it ensures that Miasm's functionality remains reliable across different platforms and use cases.

The modular design of the testing framework also makes it easier to add new tests as the framework evolves, maintaining the quality and reliability of the codebase.

---

