<!-- source: DeepWiki mcp.deepwiki.com · repo radareorg/radare2-r2pipe · page 6 Testing and Quality Assurance · fetched 2026-11-16 -->

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/.gitignore](python/.gitignore)
- [python/requirements-test.txt](python/requirements-test.txt)
- [python/test/.DS_Store](python/test/.DS_Store)
- [python/test/ls](python/test/ls)
- [python/test/test_integration.py](python/test/test_integration.py)
- [python/test/test_unit.py](python/test/test_unit.py)

</details>



This document covers the testing infrastructure, test categories, and quality assurance practices for the r2pipe multi-language binding repository. It focuses primarily on the most mature testing implementation in the Python binding, while also addressing cross-language testing considerations and continuous integration setup.

For information about the build system configuration, see [Build System and Development](#4).

## Testing Infrastructure Overview

The r2pipe repository implements a multi-tiered testing approach with the Python implementation serving as the reference for testing patterns. The testing infrastructure validates both individual language bindings and cross-platform compatibility of the r2pipe communication protocols.

```mermaid
graph TD
    subgraph "Testing Infrastructure"
        CI[".github/workflows/ci.yml"]
        
        subgraph "Python Tests (Reference)"
            INTEG["test_integration.py<br/>TestR2PipeIntegration"]
            UNIT["test_unit.py<br/>TestR2PipeUnit"]
            REQ["requirements-test.txt<br/>pytest, coverage"]
        end
        
        subgraph "Test Data & Fixtures"
            TESTBIN["test/ls<br/>Mach-O Test Binary"]
            TESTDIR["test/ Directory<br/>Test Resources"]
        end
        
        subgraph "Language-Specific Tests"
            PYTHON_TESTS["Python unittest"]
            OTHER_TESTS["Other Language Tests<br/>(Implementation Specific)"]
        end
        
        subgraph "Communication Backend Testing"
            PROCESS["Process Spawn Tests<br/>r2pipe.open(file)"]
            HTTP["HTTP Backend Tests<br/>http://host:port"]
            CCALL["Native Call Tests<br/>ccall:// scheme"]
            ENV["Environment Tests<br/>R2PIPE_IN/OUT"]
        end
    end
    
    CI --> PYTHON_TESTS
    CI --> OTHER_TESTS
    PYTHON_TESTS --> INTEG
    PYTHON_TESTS --> UNIT
    INTEG --> PROCESS
    INTEG --> HTTP
    INTEG --> CCALL
    UNIT --> ENV
    TESTBIN --> INTEG
    TESTDIR --> INTEG
    REQ --> PYTHON_TESTS
```

**Sources:** [python/test/test_integration.py:1-97](), [python/test/test_unit.py:1-33](), [python/requirements-test.txt:1-3]()

## Test Categories and Implementation

The testing framework is organized into several distinct categories, each validating different aspects of the r2pipe functionality:

### Integration Tests

Integration tests validate end-to-end functionality across different communication backends and usage patterns. The `TestR2PipeIntegration` class provides comprehensive coverage of real-world usage scenarios.

```mermaid
graph LR
    subgraph "TestR2PipeIntegration Methods"
        SETUP["setUp()<br/>Initialize test instances"]
        TEARDOWN["tearDown()<br/>Cleanup resources"]
        
        subgraph "Connection Tests"
            OPEN_SUCCESS["test_open_successfully<br/>Basic file opening"]
            OPEN_FAIL_FILE["test_open_unsuccessfully_file<br/>Invalid file handling"]
            OPEN_FAIL_URL["test_open_unsuccessfully_url<br/>Invalid URL handling"]
            OPEN_PARAMS["test_open_successfully_with_params<br/>Parameter passing"]
        end
        
        subgraph "Command Execution Tests"
            CMD_SUCCESS["test_r2cmd_successfully<br/>Basic command execution"]
            CMD_JSON["test_r2cmd_json_successfully<br/>JSON command parsing"]
            CMD_HELLO["test_r2cmd_hello_* variants<br/>String formatting tests"]
            CMD_NULLBYTE["test_r2cmd_no_nullbyte_bug<br/>Binary data handling"]
        end
        
        subgraph "Backend Tests"
            CCALL_TEST["test_r2ccal_successfully<br/>Native call backend"]
        end
    end
    
    SETUP --> OPEN_SUCCESS
    SETUP --> OPEN_FAIL_FILE
    SETUP --> OPEN_FAIL_URL
    SETUP --> OPEN_PARAMS
    OPEN_SUCCESS --> CMD_SUCCESS
    CMD_SUCCESS --> CMD_JSON
    CMD_JSON --> CCALL_TEST
    CCALL_TEST --> TEARDOWN
```

**Key Test Methods:**
- `test_open_successfully()` - Validates basic file opening with `r2pipe.open('/bin/ls')`
- `test_r2cmd_json_successfully()` - Tests JSON command execution with `cmdj("pij 1")`
- `test_r2ccal_successfully()` - Validates native call backend using `ccall://` scheme
- `test_r2cmd_no_nullbyte_bug()` - Ensures binary data integrity with `prx @r:SP`

**Sources:** [python/test/test_integration.py:7-97]()

### Unit Tests

Unit tests focus on individual components and internal functionality validation through the `TestR2PipeUnit` class:

| Test Method | Purpose | Key Validation |
|-------------|---------|----------------|
| `test_version()` | Version consistency | `r2pipe.version() == r2pipe.VERSION` |
| `test_native_r2lib()` | Native library loading | Platform-specific DLL/CDLL instantiation |
| `test_race_io()` | Concurrency testing | External shell script execution |
| `test_native_rcore()` | Core functionality | `RCore().cmd_str()` execution |

**Sources:** [python/test/test_unit.py:9-33]()

## Communication Backend Testing

The test suite validates all supported r2pipe communication backends through systematic testing:

```mermaid
graph TD
    subgraph "Backend Test Matrix"
        subgraph "Process Communication"
            SPAWN_TEST["File Opening Test<br/>r2pipe.open('test/ls')"]
            SPAWN_PARAMS["Parameter Test<br/>r2pipe.open(file, ['-nn'])"]
            ENV_TEST["Environment Test<br/>R2PIPE_IN/OUT variables"]
        end
        
        subgraph "Network Communication"
            HTTP_TEST["HTTP Backend Test<br/>http://host:port scheme"]
            URL_FAIL["Invalid URL Test<br/>404://notfound handling"]
        end
        
        subgraph "Native Communication"
            CCALL_TEST["Native Call Test<br/>ccall:///path/to/binary"]
            RCORE_TEST["RCore Direct Test<br/>RCore().cmd_str()"]
            LIB_LOAD["Library Loading Test<br/>r2lib() function"]
        end
    end
    
    SPAWN_TEST --> SPAWN_PARAMS
    SPAWN_PARAMS --> ENV_TEST
    HTTP_TEST --> URL_FAIL
    CCALL_TEST --> RCORE_TEST
    RCORE_TEST --> LIB_LOAD
```

**Backend Validation Methods:**
- **Process Spawn:** `setUp()` creates `r2pipe.open(os.path.join(self.curdir, "ls"), ["-2"])`
- **Native Calls:** `test_r2ccal_successfully()` uses `ccall://` scheme with test binary
- **HTTP Communication:** Error handling tests for invalid URLs like `"404://notfound"`
- **Environment Variables:** Tests for `R2PIPE_IN/OUT` pipe communication

**Sources:** [python/test/test_integration.py:14-15](), [python/test/test_integration.py:49-53](), [python/test/test_integration.py:29-31]()

## Test Data and Fixtures

The test suite relies on carefully prepared test data to ensure consistent and reliable testing across different platforms:

### Test Binary Analysis

The primary test fixture is a Mach-O executable located at `python/test/ls` which serves multiple validation purposes:

```mermaid
graph LR
    subgraph "Test Binary: python/test/ls"
        BINARY["Mach-O Executable<br/>test/ls"]
        
        subgraph "Expected Outputs"
            ENTRY["Entry Point Analysis<br/>'push rbp' instruction"]
            HEX["Hexadecimal Output<br/>'0xfeedfacf' magic"]
            JSON_OUT["JSON Structure<br/>pij command output"]
        end
        
        subgraph "Test Validations"
            BASIC_CMD["Basic Command<br/>pi 1 → 'push rbp'"]
            JSON_CMD["JSON Command<br/>pij 1 → dict with 'opcode'"]
            HEX_CMD["Hex Command<br/>pxW 4~:0[1] → '0xfeedfacf'"]
        end
    end
    
    BINARY --> ENTRY
    BINARY --> HEX
    BINARY --> JSON_OUT
    ENTRY --> BASIC_CMD
    HEX --> HEX_CMD
    JSON_OUT --> JSON_CMD
```

**Test Expectations:**
- `pi 1` command returns `"push rbp"` for entry point disassembly
- `pxW 4~:0[1]` returns `"0xfeedfacf"` for Mach-O magic number
- `pij 1` returns JSON array with `{'opcode': 'push rbp'}` structure

**Sources:** [python/test/test_integration.py:34-36](), [python/test/test_integration.py:40-41](), [python/test/test_integration.py:44-47]()

## Test Dependencies and Configuration

The testing infrastructure requires specific dependencies and configuration managed through dedicated files:

### Test Requirements

```
pytest
coverage
```

The `requirements-test.txt` specifies minimal testing dependencies focusing on the `pytest` framework and `coverage` analysis tools.

### Test Environment Setup

```mermaid
graph TD
    subgraph "Test Environment"
        SETUP_CLASS["setUpClass()<br/>Initialize test directory"]
        SETUP_METHOD["setUp()<br/>Create r2pipe instances"]
        TEARDOWN["tearDown()<br/>Cleanup resources"]
        
        subgraph "Test Instances"
            R2_LS["self.r2_ls<br/>File-based instance"]
            R2_DASH["self.r2<br/>Stdin instance"]
        end
        
        subgraph "Resource Management"
            QUIT_LS["self.r2_ls.quit()"]
            QUIT_DASH["self.r2.quit()"]
        end
    end
    
    SETUP_CLASS --> SETUP_METHOD
    SETUP_METHOD --> R2_LS
    SETUP_METHOD --> R2_DASH
    TEARDOWN --> QUIT_LS
    TEARDOWN --> QUIT_DASH
```

**Key Configuration:**
- `setUpClass()` establishes `cls.curdir = os.path.dirname(os.path.realpath(__file__))`
- `setUp()` creates two instances: file-based (`test/ls`) and stdin-based (`"-"`)
- `tearDown()` ensures proper cleanup with `quit()` calls

**Sources:** [python/test/test_integration.py:10-19](), [python/requirements-test.txt:1-3]()

## Quality Assurance Practices

The testing framework implements several quality assurance practices to ensure reliability and maintainability:

### Error Handling Validation

```mermaid
graph LR
    subgraph "Error Handling Tests"
        FILE_ERROR["test_open_unsuccessfully_file<br/>with self.assertRaises(Exception)"]
        URL_ERROR["test_open_unsuccessfully_url<br/>with self.assertRaises(Exception)"]
        
        subgraph "Error Scenarios"
            BAD_FILE["r2pipe.open('/bin/unexistent')"]
            BAD_URL["r2pipe.open('404://notfound')"]
        end
        
        subgraph "Exception Validation"
            ASSERT_RAISES["assertRaises(Exception)<br/>Context Manager"]
        end
    end
    
    FILE_ERROR --> BAD_FILE
    URL_ERROR --> BAD_URL
    BAD_FILE --> ASSERT_RAISES
    BAD_URL --> ASSERT_RAISES
```

### Data Integrity Testing

The test suite includes specific checks for data integrity issues:

- **Null Byte Handling:** `test_r2cmd_no_nullbyte_bug()` validates binary data processing
- **String Formatting:** Multiple `test_r2cmd_hello_*` variants test command parsing edge cases
- **JSON Structure:** `test_r2cmd_json_successfully()` validates response structure integrity

### Platform-Specific Testing

The unit tests include platform-aware validation:

```python
if sys.platform.startswith("win"):
    self.assertIsInstance(lib, ctypes.WinDLL)
else:
    self.assertIsInstance(lib, ctypes.CDLL)
```

**Sources:** [python/test/test_integration.py:25-31](), [python/test/test_integration.py:91-96](), [python/test/test_unit.py:18-23]()