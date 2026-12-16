<!-- source: DeepWiki mcp.deepwiki.com · repo clearbluejar/ghidriff · page 6 Testing Framework · fetched 2026-11-16 -->

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/test_decomp_unmatched.py](tests/test_decomp_unmatched.py)
- [tests/test_diff.py](tests/test_diff.py)
- [tests/test_ghidra_zip_format_import.py](tests/test_ghidra_zip_format_import.py)
- [tests/test_import.py](tests/test_import.py)
- [tests/test_startup.py](tests/test_startup.py)

</details>



This document provides an overview of ghidriff's comprehensive testing infrastructure, which ensures reliability across multiple Python and Ghidra versions through automated testing, forked process execution, and continuous integration workflows.

For detailed information about specific test categories, see [Test Categories](#6.1). For CI/CD implementation details, see [CI/CD Workflows](#6.2). For PyPI package validation, see [PyPI Testing Pipeline](#6.3). For code quality enforcement, see [Code Quality](#6.4).

## Testing Architecture Overview

The ghidriff testing framework is built around pytest with specialized configurations to handle the unique challenges of testing Ghidra-integrated Python code, particularly the JVM initialization constraints and binary analysis workflows.

```mermaid
graph TB
    subgraph "Test Execution Environment"
        PYTEST["pytest Framework"]
        FORKED["@pytest.mark.forked<br/>JVM Isolation"]
        FIXTURE["shared_datadir Fixture<br/>Test Data Management"]
    end
    
    subgraph "Test Categories"
        IMPORT["Import Tests<br/>test_import.py"]
        DIFF["Diff Tests<br/>test_diff.py"]
        GZF["GZF Format Tests<br/>test_ghidra_zip_format_import.py"]
        STARTUP["Startup Tests<br/>test_startup.py"]
        DECOMP["Decompilation Tests<br/>test_decomp_unmatched.py"]
    end
    
    subgraph "Test Data Sources"
        SHARED["shared_datadir<br/>Test Data Directory"]
        BINS["bins/ Directory<br/>Binary Samples"]
        SYMBOLS["symbols/ Directory<br/>Symbol Files"]
        EXTERNAL["ghidriff-test-data<br/>External Repository"]
    end
    
    subgraph "Validation Targets"
        ENGINE["GhidraDiffEngine<br/>Core Functionality"]
        VTD["VersionTrackingDiff<br/>Diff Engine"]
        PYGHIDRA["PyGhidra Integration<br/>Ghidra Bridge"]
        OUTPUT["Output Generation<br/>JSON/Markdown"]
    end
    
    PYTEST --> FORKED
    FORKED --> IMPORT
    FORKED --> DIFF
    FORKED --> GZF
    FORKED --> STARTUP
    FORKED --> DECOMP
    
    FIXTURE --> SHARED
    SHARED --> BINS
    SHARED --> SYMBOLS
    EXTERNAL --> BINS
    
    IMPORT --> ENGINE
    DIFF --> VTD
    GZF --> PYGHIDRA
    STARTUP --> PYGHIDRA
    DECOMP --> OUTPUT
```

Sources: [tests/test_import.py:1-98](), [tests/test_diff.py:1-222](), [tests/test_startup.py:1-73](), [tests/test_ghidra_zip_format_import.py:1-196](), [tests/test_decomp_unmatched.py:1-93]()

## Forked Process Testing Strategy

A critical aspect of the testing framework is the use of forked processes to handle JVM initialization constraints. Since PyGhidra can only initialize the JVM once per process, tests that require Ghidra functionality use the `@pytest.mark.forked` decorator.

```mermaid
flowchart LR
    subgraph "Test Process Management"
        MAIN["Main pytest Process"]
        FORK1["Forked Process 1<br/>test_diff_afd_cve_2023_21768"]
        FORK2["Forked Process 2<br/>test_diff_afd_cve_2023_21768_gzf"]
        FORK3["Forked Process 3<br/>test_gzf_import_program"]
        FORK4["Forked Process 4<br/>test_diff_ntoskrnl_decomp_unmatched"]
    end
    
    subgraph "JVM Lifecycle"
        INIT["PyGhidra.start()<br/>JVM Initialization"]
        ANALYSIS["Binary Analysis<br/>Ghidra Processing"]
        CLEANUP["Process Termination<br/>JVM Cleanup"]
    end
    
    MAIN --> FORK1
    MAIN --> FORK2
    MAIN --> FORK3
    MAIN --> FORK4
    
    FORK1 --> INIT
    FORK2 --> INIT
    FORK3 --> INIT
    FORK4 --> INIT
    
    INIT --> ANALYSIS
    ANALYSIS --> CLEANUP
```

Sources: [tests/test_diff.py:31](), [tests/test_ghidra_zip_format_import.py:13](), [tests/test_import.py:13](), [tests/test_decomp_unmatched.py:11]()

## Test Data Management

The testing framework uses a structured approach to manage test data through the `shared_datadir` fixture, which provides access to binary samples and symbol files stored in separate directories.

| Directory | Purpose | Example Files |
|-----------|---------|---------------|
| `bins/` | Binary samples for testing | `afd.sys.x64.10.0.22621.1028`, `ntoskrnl.exe.x64.10.0.22621.2792.10-1-5.gzf` |
| `symbols/` | Symbol files (PDB, etc.) | Symbol files for binary analysis |

The test data is organized to support various testing scenarios:

```mermaid
graph TD
    subgraph "Test Data Structure"
        DATADIR["shared_datadir<br/>Test Data Root"]
        BINS_DIR["bins/<br/>Binary Samples"]
        SYMBOLS_DIR["symbols/<br/>Symbol Files"]
    end
    
    subgraph "Binary Types"
        RAW["Raw Binaries<br/>afd.sys.x64.10.0.22621.1028"]
        GZF["GZF Files<br/>afd.sys.x64.10.0.22621.1028.gzf"]
        KERNEL["Kernel Images<br/>ntoskrnl.exe.x64.10.0.22621.2792.10-1-5.gzf"]
    end
    
    subgraph "Test Scenarios"
        CVE["CVE Testing<br/>afd.sys versions"]
        IMPORT["Import Testing<br/>Multiple formats"]
        DECOMP["Decompilation Testing<br/>Function analysis"]
    end
    
    DATADIR --> BINS_DIR
    DATADIR --> SYMBOLS_DIR
    
    BINS_DIR --> RAW
    BINS_DIR --> GZF
    BINS_DIR --> KERNEL
    
    RAW --> CVE
    GZF --> IMPORT
    KERNEL --> DECOMP
```

Sources: [tests/test_import.py:9-11](), [tests/test_diff.py:7-8](), [tests/test_ghidra_zip_format_import.py:9-10]()

## Test Validation Patterns

The testing framework employs consistent validation patterns to ensure diff results meet expected criteria. Tests validate both structural aspects and specific function-level changes.

### Common Validation Patterns

1. **Function Count Validation**: Tests verify exact counts of added, deleted, and modified functions
2. **Specific Function Validation**: Tests check for presence of specific functions like `AfdNotifyRemoveIoCompletion`
3. **JSON Schema Validation**: Tests validate the structure of output JSON using `validate_diff_json()`
4. **Match Type Validation**: Tests verify specific correlation types like `"Decomp Match"`

Example validation from CVE-2023-21768 tests:
```python
assert len(pdiff['functions']['modified']) == 12
assert len(pdiff['functions']['added']) == 28
assert len(pdiff['functions']['deleted']) == 0

func_name = "AfdNotifyRemoveIoCompletion"
assert any([func_name in func['old']['name'] or func_name in func['new']['name']
           for func in pdiff['functions']['modified']]) is True
```

Sources: [tests/test_diff.py:126-132](), [tests/test_ghidra_zip_format_import.py:97-104](), [tests/test_decomp_unmatched.py:88-92]()

## Test Engine Integration

Tests instantiate and configure `GhidraDiffEngine` instances with comprehensive parameter coverage to validate all aspects of the diffing process.

```mermaid
graph LR
    subgraph "Test Configuration"
        PARSER["get_parser()<br/>Argument Parser"]
        ARGS["Parsed Arguments<br/>Configuration"]
        ENGINE_ARGS["Engine Parameters<br/>verbose, threaded, etc."]
    end
    
    subgraph "Engine Creation"
        DIFF_ENGINE["VersionTrackingDiff<br/>Test Engine Instance"]
        SETUP["setup_project()<br/>Binary Import"]
        ANALYZE["analyze_project()<br/>Ghidra Analysis"]
        DIFFERENCE["diff_bins()<br/>Comparison Logic"]
    end
    
    subgraph "Output Validation"
        PDIFF["pdiff Object<br/>Structured Results"]
        JSON_VAL["validate_diff_json()<br/>Schema Check"]
        OUTPUT["dump_pdiff_to_path()<br/>File Generation"]
    end
    
    PARSER --> ARGS
    ARGS --> ENGINE_ARGS
    ENGINE_ARGS --> DIFF_ENGINE
    
    DIFF_ENGINE --> SETUP
    SETUP --> ANALYZE
    ANALYZE --> DIFFERENCE
    
    DIFFERENCE --> PDIFF
    PDIFF --> JSON_VAL
    PDIFF --> OUTPUT
```

Sources: [tests/test_diff.py:91-106](), [tests/test_import.py:69-84](), [tests/test_ghidra_zip_format_import.py:62-77]()

## Version Compatibility Testing

The testing framework includes version-specific logic to handle compatibility across different Ghidra versions, particularly for GZF (Ghidra Zip Format) files which require Ghidra 11.0+.

```python
if HeadlessPyGhidraLauncher().app_info.version < '11.0':
    # gzf files were made with 11.0
    print('Skip testing gzf on < 11.0')
    return
```

This ensures tests gracefully handle version differences while maintaining comprehensive coverage across supported Ghidra versions.

Sources: [tests/test_import.py:20-23](), [tests/test_ghidra_zip_format_import.py:22-25]()

---

