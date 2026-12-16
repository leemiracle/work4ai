<!-- source: DeepWiki mcp.deepwiki.com · repo lifting-bits/mcsema · page 6 Testing and Validation · fetched 2026-11-16 -->

# Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/MakingTests.md](tests/MakingTests.md)
- [tests/test_suite_generator/CMakeLists.txt](tests/test_suite_generator/CMakeLists.txt)
- [tests/test_suite_generator/src/start.py](tests/test_suite_generator/src/start.py)

</details>



This document describes McSema's comprehensive testing and validation framework, which provides automated end-to-end testing of the binary lifting process across multiple architectures and platforms. The testing system validates the complete pipeline from control flow recovery through instruction translation to executable recompilation.

For information about the build system and development environment setup, see [Development and Building](#5). For debugging lifted binaries and troubleshooting issues, see [Debugging and Troubleshooting](#8).

## Test Suite Architecture

McSema's testing framework consists of two main components: a CMake-based test suite generator that creates test cases and artifacts, and a Python-based test runner that executes the complete lifting and validation workflow.

### Test Suite Generator

The test suite generator uses CMake to automatically build test binaries and generate associated artifacts for multiple target architectures and platforms.

```mermaid
graph TB
    subgraph "Test Suite Generator"
        A["CMakeLists.txt"] --> B["GenerateTest()"]
        A --> C["AddBinaryTest()"]
        B --> D["Source Files<br/>.c/.cpp/.adb"]
        C --> E["Pre-built Binaries"]
    end
    
    subgraph "Build Process"
        D --> F["clang/clang++<br/>Compilation"]
        E --> G["Binary Analysis"]
        F --> H["Test Binaries"]
        G --> H
    end
    
    subgraph "Artifact Generation"
        H --> I["GenerateBinaryOutput()"]
        H --> J["ExportCFG()"]
        I --> K["Expected stdout"]
        J --> L["CFG Files"]
        L --> M["mcsema-lift<br/>Bitcode Generation"]
        M --> N["LLVM Bitcode"]
    end
    
    subgraph "Test Data Structure"
        K --> O["test_suite/<br/>Architecture/Platform"]
        N --> O
        L --> O
        H --> O
    end
```

**Test Suite Generation Workflow**

Sources: [tests/test_suite_generator/CMakeLists.txt:251-345](), [tests/test_suite_generator/CMakeLists.txt:170-249]()

### Test Data Organization

The testing framework organizes test artifacts in a structured directory hierarchy that supports multiple architectures and platforms.

```mermaid
graph TB
    subgraph "Test Suite Directory Structure"
        A["test_suite/"] --> B["x86/"]
        A --> C["amd64/"]
        A --> D["aarch64/"]
        
        B --> E["linux/"]
        B --> F["windows/"]
        C --> G["linux/"]
        C --> H["windows/"]
        C --> I["macos/"]
        
        E --> J["bin/<br/>Test Binaries"]
        E --> K["cfg/<br/>Control Flow Graphs"]
        E --> L["bc/<br/>LLVM Bitcode"]
        E --> M["stdout/<br/>Expected Output"]
        E --> N["docs/<br/>Test Descriptions"]
        E --> O["cppflags/<br/>Compiler Flags"]
        E --> P["linkerflags/<br/>Linker Flags"]
        E --> Q["input/<br/>Test Input Data"]
    end
```

**Test Data Directory Structure**

Sources: [tests/test_suite_generator/src/start.py:34-84](), [tests/test_suite_generator/CMakeLists.txt:239-248]()

## Test Execution Pipeline

The `start.py` script orchestrates the complete testing workflow, performing lifting, recompilation, and output validation for each test case.

### Test Runner Architecture

```mermaid
graph TB
    subgraph "Test Class"
        A["Test.__init__()"] --> B["Load Test Metadata"]
        B --> C["cfg_path"]
        B --> D["bitcode_path"]
        B --> E["binary_path"]
        B --> F["expected_output"]
        B --> G["cpp_flags"]
        B --> H["linker_flags"]
    end
    
    subgraph "Toolset Acquisition"
        I["acquire_toolset()"] --> J["TRAILOFBITS_LIBRARIES<br/>Environment Check"]
        J --> K["mcsema-lift-X.Y"]
        J --> L["mcsema-disass"]
        J --> M["clang/clang++"]
        J --> N["libmcsema_rt32/64"]
        J --> O["ABI Libraries"]
    end
    
    subgraph "Test Execution"
        P["execute_tests()"] --> Q["lift_test_cfg()"]
        Q --> R["compile_lifted_code()"]
        R --> S["execute_compiled_bitcode()"]
        S --> T["compare_output()"]
    end
    
    A --> P
    I --> P
```

**Test Execution Architecture**

Sources: [tests/test_suite_generator/src/start.py:27-118](), [tests/test_suite_generator/src/start.py:157-265]()

### Three-Phase Validation Process

The test runner performs a comprehensive three-phase validation of the lifting process:

```mermaid
graph TB
    subgraph "Phase 1: Lifting Validation"
        A["Test CFG"] --> B["mcsema-lift"]
        B --> C["--arch architecture"]
        B --> D["--os platform"]
        B --> E["--cfg cfg_path"]
        B --> F["--abi_libraries ABI_libs"]
        B --> G["LLVM Bitcode Output"]
    end
    
    subgraph "Phase 2: Recompilation Validation"
        G --> H["clang++"]
        H --> I["libmcsema_rt32/64"]
        H --> J["Custom CXX Flags"]
        H --> K["Custom Linker Flags"]
        H --> L["Executable Binary"]
    end
    
    subgraph "Phase 3: Execution Validation"
        L --> M["execute_with_timeout()"]
        M --> N["Test Input Data"]
        M --> O["Actual Output"]
        O --> P["compare_output()"]
        P --> Q["Frequency-based<br/>Output Comparison"]
        Q --> R["Test Result"]
    end
```

**Three-Phase Validation Pipeline**

Sources: [tests/test_suite_generator/src/start.py:367-399](), [tests/test_suite_generator/src/start.py:401-445](), [tests/test_suite_generator/src/start.py:447-481]()

## Test Types and Coverage

### Architecture and Platform Support

The testing framework supports comprehensive coverage across multiple architectures and operating systems:

| Architecture | Linux | Windows | macOS | Status |
|--------------|-------|---------|-------|--------|
| x86 (32-bit) | ✓ | ✓ | - | Full Support |
| amd64 (64-bit) | ✓ | ✓ | ✓ | Full Support |
| aarch64 | ✓ | - | ✓ | Lifting Only* |

*Note: Recompilation testing is currently limited to amd64 architecture due to runtime library availability.

Sources: [tests/test_suite_generator/src/start.py:525-526](), [tests/test_suite_generator/src/start.py:317-319]()

### Test Categories

The framework supports two primary categories of tests:

**Generated Tests** - Built from source code using `GenerateTest()`:
- C/C++ source files compiled for multiple architectures
- Support for custom compiler and linker flags
- Automatic generation of expected outputs
- Ada language support (64-bit architectures only)

**Binary Tests** - Pre-built binaries using `AddBinaryTest()`:
- Integration with external binary files
- Custom metadata and documentation
- Platform-specific binary format support

Sources: [tests/test_suite_generator/CMakeLists.txt:251-345](), [tests/test_suite_generator/CMakeLists.txt:170-249]()

## Output Validation Mechanisms

### Flexible Output Comparison

The test framework implements a sophisticated output validation system that accounts for non-deterministic program behavior:

```mermaid
graph TB
    subgraph "Output Validation Process"
        A["Actual Program Output"] --> B["compare_output()"]
        C["Expected Output"] --> B
        B --> D["Exact String Match"]
        D --> E{"Match?"}
        E -->|Yes| F["Test Pass"]
        E -->|No| G["Frequency Count Analysis"]
        G --> H["Character Frequency Table"]
        H --> I{"Frequency Match?"}
        I -->|Yes| J["Test Pass<br/>(Multithreaded Safe)"]
        I -->|No| K["Test Fail"]
    end
```

**Output Validation Logic**

This approach handles multithreaded applications that may produce output in different orders across executions while maintaining validation accuracy.

Sources: [tests/test_suite_generator/src/start.py:119-142]()

### Timeout and Error Handling

The test execution system includes comprehensive timeout and error handling:

- **Execution Timeout**: 60 seconds for compilation, 1200 seconds for lifting
- **Process Management**: Automatic cleanup of long-running processes
- **Error Categorization**: Detailed error reporting with exit codes and output streams
- **Failure Analysis**: Preservation of intermediate files for debugging

Sources: [tests/test_suite_generator/src/start.py:483-520]()

## Building and Running Tests

### Prerequisites

The testing system requires specific environment configuration:

```bash
# Required environment variables
export TRAILOFBITS_LIBRARIES=<path_to_remill_libraries>
export IDAT64_PATH=<path_to_idat64>  # Optional with prebuilt CFGs
export CMAKE_PROGRAM_PATH=$(dirname ${IDAT64_PATH})
```

### Build Process

```bash
cd tests/test_suite_generator
mkdir build && cd build
cmake ..
make
make install  # Installs to ../test_suite
```

### Test Execution

```bash
cd test_suite_generator/test_suite
python2 start.py
```

The test runner will automatically:
1. Validate the required toolset availability
2. Enumerate available test cases
3. Execute the three-phase validation pipeline
4. Generate comprehensive success/failure reports

Sources: [tests/MakingTests.md:6-35]()

## Integration with CI/CD

The testing framework integrates with McSema's broader development workflow through:

- **Automated Test Generation**: CMake integration ensures tests are rebuilt when source changes
- **Multi-Platform Support**: Tests execute across different operating systems and architectures  
- **Toolchain Validation**: Automatic detection and validation of required tools and libraries
- **Artifact Preservation**: Test results and intermediate files are preserved for debugging

The `start.py` script returns appropriate exit codes for integration with continuous integration systems, enabling automated validation of McSema functionality across the supported platform matrix.

Sources: [tests/test_suite_generator/src/start.py:572-576](), [tests/test_suite_generator/CMakeLists.txt:347-407]()

---

