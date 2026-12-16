<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/flare-floss · page 9 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [floss/strings.py](floss/strings.py)
- [scripts/idaplugin.py](scripts/idaplugin.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_language_id.py](tests/test_language_id.py)
- [tests/test_language_rust_coverage.py](tests/test_language_rust_coverage.py)
- [tests/test_language_rust_known_binary.py](tests/test_language_rust_known_binary.py)
- [tests/test_scripts.py](tests/test_scripts.py)

</details>



## Purpose and Scope

This document describes the testing framework used by FLARE-FLOSS to ensure the reliability and functionality of its string extraction capabilities. The framework includes test fixtures, test data, testing methodology, and automated testing mechanisms. It focuses specifically on the testing aspects of the codebase; for information about the string extraction system itself, see [String Extraction System](#4).

## Testing Architecture Overview

FLARE-FLOSS employs a comprehensive testing framework built on pytest with custom extensions to handle the specific needs of testing a binary analysis tool. The testing system is designed to verify that FLOSS correctly identifies and extracts various types of strings (static, stack, tight, and decoded) from binary samples.

```mermaid
flowchart TD
    subgraph "Test Organization"
        TestData["Test Data Repository"]
        YAMLSpecs["YAML Test Specifications"]
        PythonTests["Python Unit Tests"]
    end

    subgraph "Test Execution"
        PyTest["pytest Framework"]
        CustomCollectors["Custom Test Collectors"]
        TestFixtures["Test Fixtures and Helpers"]
    end

    subgraph "Test Verification"
        StringExtraction["String Extraction Verification"]
        DecodingFunctionDetection["Decoding Function Detection"]
        LanguageIdentification["Language Identification Testing"]
    end

    TestData --> YAMLSpecs
    YAMLSpecs --> CustomCollectors
    PythonTests --> PyTest
    CustomCollectors --> PyTest
    TestFixtures --> PyTest
    PyTest --> StringExtraction
    PyTest --> DecodingFunctionDetection
    PyTest --> LanguageIdentification
```

Sources: [tests/conftest.py:66-93](), [.gitmodules:1-3]()

## Test Data

The testing framework relies on a separate git submodule for test data, which includes binary samples designed to test various features of FLOSS:

- Samples with known embedded strings
- Binaries with various string obfuscation techniques
- Samples in different languages (Go, Rust, .NET)
- Binaries of different architectures (x86, x64)

This test data is maintained in a separate repository (`flare-floss-testfiles`) and is linked as a submodule in the FLOSS repository.

Sources: [.gitmodules:1-3]()

## Test Implementation

### YAML-Based Test Specification

A key feature of the FLOSS testing framework is its use of YAML files to specify test cases. Each YAML file (`test.yml`) describes the expected strings and decoding routines for a set of test binaries across different platforms and architectures.

```mermaid
classDiagram
    class YamlFile {
        <<pytest.File>>
        +collect()
    }
    class FLOSSTest {
        <<pytest.Item>>
        +name: str
        +spec: dict
        +platform: str
        +arch: str
        +filename: str
        +runtest()
        +_test_strings()
        +_test_detection()
    }
    class TestSpec {
        +Test Name: str
        +Output Files: dict
        +Decoded strings: list
        +Decoding routines: dict
        +FLOSS running time: str
        +Xfail: dict
    }

    YamlFile --> FLOSSTest : creates
    FLOSSTest --> TestSpec : uses
```

The `test.yml` files have a structured format:

- **Test Name**: Descriptive name of the test
- **Output Files**: Paths to test binaries by platform and architecture
- **Decoded strings**: List of strings expected to be extracted
- **Decoding routines**: Addresses of functions expected to be identified as decoding routines
- **FLOSS running time**: Time constraint for test execution
- **Xfail**: Expected failures for specific platforms/architectures

Sources: [tests/conftest.py:66-93](), [tests/conftest.py:110-166]()

### Test Execution Flow

The pytest framework, extended with custom collectors and fixtures, processes the test specifications and executes the tests:

```mermaid
sequenceDiagram
    participant PyTest as "pytest"
    participant YamlFile as "YamlFile Collector"
    participant FLOSSTest as "FLOSSTest Item"
    participant FLOSS as "FLOSS Components"
    
    PyTest->>YamlFile: collect()
    YamlFile->>YamlFile: load YAML spec
    loop For each platform/arch
        YamlFile->>FLOSSTest: create test item
    end
    YamlFile-->>PyTest: return test items
    
    loop For each test item
        PyTest->>FLOSSTest: runtest()
        alt Test Decoding Function Detection
            FLOSSTest->>FLOSS: identify_decoding_functions()
            FLOSS-->>FLOSSTest: return top functions
            FLOSSTest->>FLOSSTest: verify expected functions
        end
        alt Test String Extraction
            FLOSSTest->>FLOSS: extract_strings()
            FLOSS-->>FLOSSTest: return extracted strings
            FLOSSTest->>FLOSSTest: verify expected strings
        end
    end
```

Sources: [tests/conftest.py:37-63](), [tests/conftest.py:119-165]()

## Testing Methodology

### String Extraction Testing

The primary focus of the testing framework is to verify that FLOSS correctly extracts strings from binaries. Tests verify:

1. Static strings extraction
2. Stack strings extraction
3. Tight strings extraction
4. Decoded strings extraction

The test framework uses the `extract_strings` utility function to apply FLOSS's string extraction capabilities to test binaries and verify that expected strings are found:

```mermaid
flowchart TD
    subgraph "extract_strings Function"
        direction LR
        identify["identify_decoding_functions()"]
        decode["string_decoder.decode_strings()"]
        stackstrings["stackstrings.extract_stackstrings()"]
        tightstrings["tightstrings.extract_tightstrings()"]
        
        identify --> top_functions
        identify --> decoding_function_features
        top_functions --> decode
        decode --> yield_decoded
        
        decoding_function_features --> no_tightloop_functions
        decoding_function_features --> tightloop_functions
        
        no_tightloop_functions --> stackstrings
        stackstrings --> yield_stack
        
        tightloop_functions --> tightstrings
        tightstrings --> yield_tight
    end
```

Sources: [tests/conftest.py:37-56]()

### Decoding Function Detection Testing

The framework also tests FLOSS's ability to identify functions that perform string decoding. It does this by:

1. Using `identify_decoding_functions` to find potential decoding functions
2. Comparing the resulting function addresses with expected addresses in the test specification

This ensures that FLOSS correctly identifies code regions responsible for runtime string decoding.

Sources: [tests/conftest.py:59-63](), [tests/conftest.py:145-150]()

### Language-Specific Testing

FLOSS includes specialized testing for language-specific extraction capabilities:

1. **Language Identification Tests**: Verify that FLOSS can identify the programming language and version of a binary
2. **Rust String Extraction Tests**: Verify extraction of strings from Rust binaries with known content
3. **Language Coverage Tests**: Measure the percentage of strings successfully extracted from language-specific binaries

These tests ensure that FLOSS properly handles the nuances of different programming languages.

Sources: [tests/test_language_id.py:9-36](), [tests/test_language_rust_known_binary.py:77-136](), [tests/test_language_rust_coverage.py:12-57]()

## Test Fixtures and Utilities

The testing framework includes several fixtures and utility functions to facilitate testing:

| Fixture/Utility | Purpose |
|-----------------|---------|
| `extract_strings` | Combines all string extraction methods for testing |
| `identify_decoding_functions` | Identifies functions that may decode strings |
| `extract_files` | Extracts test binary files from zip archives |
| `get_script_path` | Utility to get paths to script files for testing |
| `run_program` | Utility to execute programs for script testing |

Sources: [tests/conftest.py:37-63](), [tests/test_language_rust_known_binary.py:9-51](), [tests/test_scripts.py:32-43]()

## Error Handling and Reporting

The testing framework includes custom exceptions to provide clear information about test failures:

```mermaid
classDiagram
    class FLOSSTestError {
        +expected
        +got
        +__init__(expected, got)
    }
    class FLOSSStringsNotExtracted {
        <<FLOSSTestError>>
    }
    class FLOSSDecodingFunctionNotFound {
        <<Exception>>
    }
    
    FLOSSTestError <|-- FLOSSStringsNotExtracted
    Exception <|-- FLOSSDecodingFunctionNotFound
```

When a test fails, detailed information about the failure is provided, including:
- Expected strings vs. extracted strings
- Missing expected strings
- Unexpected extracted strings

This helps developers quickly understand what went wrong and how to fix it.

Sources: [tests/conftest.py:96-107](), [tests/conftest.py:170-182]()

## Running the Tests

The tests are designed to be run using the pytest framework. The custom test collectors automatically find and run the appropriate tests based on the YAML specifications and Python test files.

Some tests are configured with time constraints to avoid excessive test execution time:

```python
# Maximum runtime for tests in seconds
MAX_RUNTIME = 30.0
```

Tests that would take longer than this threshold are skipped during normal test execution.

The framework also supports marking tests as "expected to fail" (xfail) when there are known issues that have not yet been resolved.

Sources: [tests/conftest.py:77-89](), [tests/conftest.py:153-158]()

## Integration with Tools

The testing framework also includes tests for FLOSS's integration with other reverse engineering tools. These tests verify that the scripts provided with FLOSS correctly generate import scripts for tools like:

- Binary Ninja
- Ghidra
- IDA Pro
- Radare2
- x64dbg

This ensures that FLOSS can be effectively used within different reverse engineering workflows.

Sources: [tests/test_scripts.py:55-68]()

---

