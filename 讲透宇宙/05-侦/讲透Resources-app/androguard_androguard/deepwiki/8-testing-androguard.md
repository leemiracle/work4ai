<!-- source: DeepWiki mcp.deepwiki.com · repo androguard/androguard · page 8 Testing Androguard · fetched 2026-11-16 -->

# Testing Androguard

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build_documentation.yml](.github/workflows/build_documentation.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [tests/data/APK/Annotation_classes.dex](tests/data/APK/Annotation_classes.dex)
- [tests/data/APK/FillArrays.dex](tests/data/APK/FillArrays.dex)
- [tests/data/APK/StringTests.dex](tests/data/APK/StringTests.dex)
- [tests/data/APK/Test.dex](tests/data/APK/Test.dex)
- [tests/parse_dex.py](tests/parse_dex.py)
- [tests/test_analysis.py](tests/test_analysis.py)
- [tests/test_annotations.py](tests/test_annotations.py)
- [tests/test_arsc.py](tests/test_arsc.py)
- [tests/test_axml.py](tests/test_axml.py)
- [tests/test_cli_decompile.py](tests/test_cli_decompile.py)
- [tests/test_decompiler.py](tests/test_decompiler.py)
- [tests/test_decompiler_dataflow.py](tests/test_decompiler_dataflow.py)
- [tests/test_decompiler_dominator.py](tests/test_decompiler_dominator.py)
- [tests/test_decompiler_rpo.py](tests/test_decompiler_rpo.py)
- [tests/test_dex.py](tests/test_dex.py)
- [tests/test_dexcodeparsing.py](tests/test_dexcodeparsing.py)
- [tests/test_loadorder.py](tests/test_loadorder.py)
- [tests/test_misc.py](tests/test_misc.py)
- [tests/test_rename.py](tests/test_rename.py)
- [tests/test_strings.py](tests/test_strings.py)
- [tests/test_types.py](tests/test_types.py)

</details>



This document provides comprehensive information about Androguard's test suite, including how to run tests, understand test organization, and extend the test framework. For details on the infrastructure, see [Test Infrastructure and Data](#8.1). For a walkthrough of specific test files, see [Key Test Modules](#8.2).

## Purpose and Overview

The Androguard test suite serves several critical purposes:

1. Verify correctness of Androguard's core functionality.
2. Prevent regression errors when making changes.
3. Document expected behavior of APIs.
4. Provide examples of how to use Androguard components.

The test suite uses Python's built-in `unittest` framework and contains tests for all major Androguard components: APK parsing, DEX analysis, Android XML processing, resource handling, and decompilation.

### Test Architecture Overview

The following diagram maps high-level test categories to the primary code entities they validate.

**Test Category to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Test Suite Space"
        APKTest["APKTest (tests/test_apk.py)"]
        VMClassTest["VMClassTest (tests/test_dex.py)"]
        AnalysisTest["AnalysisTest (tests/test_analysis.py)"]
        AXMLTest["AXMLTest (tests/test_axml.py)"]
        ARSCTest["ARSCTest (tests/test_arsc.py)"]
        DecompilerTest["DecompilerTest (tests/test_decompiler.py)"]
    end
    
    subgraph "Code Entity Space"
        APK_Class["APK Class (androguard/core/apk/__init__.py)"]
        DEX_Class["DEX Class (androguard/core/dex.py)"]
        Analysis_Class["Analysis Class (androguard/core/analysis/analysis.py)"]
        AXML_Parser["AXMLParser (androguard/core/axml/__init__.py)"]
        ARSC_Parser["ARSCParser (androguard/core/axml/__init__.py)"]
        DAD_Decompiler["DvClass/DvMethod (androguard/decompiler/decompile.py)"]
    end
    
    APKTest -- "validates" --> APK_Class
    VMClassTest -- "validates" --> DEX_Class
    AnalysisTest -- "validates" --> Analysis_Class
    AXMLTest -- "validates" --> AXML_Parser
    ARSCTest -- "validates" --> ARSC_Parser
    DecompilerTest -- "validates" --> DAD_Decompiler
```

Sources: [tests/test_dex.py:6-21](), [tests/test_axml.py:6-91](), [tests/test_analysis.py:5-13](), [tests/test_decompiler.py:5-11]()

## Test Directory Structure

The Androguard test suite is organized in a conventional Python unit test structure. The main test directory contains Python test files and a `data` subdirectory with test fixtures.

```mermaid
graph TD
    TestsDir["tests/"]
    TestFiles["Test Files (.py)"]
    DataDir["data/"]
    
    TestsDir --> TestFiles
    TestsDir --> DataDir
    
    DataDir --> APKDir["APK/"]
    DataDir --> AXMLDir["AXML/"]
    
    TestFiles --> TestAPK["test_apk.py"]
    TestFiles --> TestDEX["test_dex.py"]
    TestFiles --> TestAXML["test_axml.py"]
    TestFiles --> TestAnalysis["test_analysis.py"]
    TestFiles --> TestARSC["test_arsc.py"]
    TestFiles --> TestDecompiler["test_decompiler.py"]
    TestFiles --> OtherTests["Other test files..."]
    
    APKDir --> SampleAPKs["Sample APK files"]
    APKDir --> DEXFiles["DEX files"]
    APKDir --> CertFiles["Certificate files"]
    
    AXMLDir --> ManifestFiles["AndroidManifest.xml files"]
    AXMLDir --> LayoutFiles["Layout XML files"]
```

Sources: [tests/test_dex.py:9-25](), [tests/test_axml.py:10](), [tests/test_analysis.py:10-15](), [tests/test_decompiler.py:8-13]()

## Running Tests

### Basic Test Execution

To run the entire test suite:

```bash
python -m unittest discover -s tests
```

To run a specific test file:

```bash
python -m unittest tests.test_apk
```

### CI Workflows
Androguard utilizes GitHub Actions for continuous integration. The workflows are defined in the `.github/workflows/` directory:
- `tests.yml`: Runs the test suite across different Python versions and platforms upon every push or pull request.
- `tests_mac_arm.yml`: Specialized testing for macOS ARM environments.
- `pythonpublish.yml`: Handles automated publishing to PyPI.
- `build_documentation.yml`: Manages MkDocs documentation builds.

Sources: [.github/workflows/tests.yml:1-1](), [.github/workflows/pythonpublish.yml:1-1](), [.github/workflows/build_documentation.yml:1-1]()

## Key Test Components

### APK Tests
The APK tests verify the functionality of Androguard's `APK` class. These tests cover signature verification (v1, v2, v3, v3.1), manifest parsing, and certificate handling. For details, see [Key Test Modules](#8.2).

### DEX Tests
The DEX tests verify the functionality of Androguard's `DEX` class [androguard/core/dex.py:1-1]().
- **testVMClass**: Validates counts of `ClassDefItems`, `StringDataItems`, `FieldIdItems`, and `MethodIdItems` [tests/test_dex.py:27-60]().
- **testAccessflags**: Ensures class, method, and field access flags (e.g., `public`, `static`, `constructor`) are correctly parsed [tests/test_dex.py:61-173]().
- **testInstructions**: Iterates through Dalvik opcodes to ensure `DALVIK_OPCODES_FORMAT` mappings are correct [tests/test_dex.py:174-228]().
- **testcode**: Compares raw method bytecode against a simplified reference parser [tests/test_dexcodeparsing.py:15-53]().

Sources: [tests/test_dex.py:21-228](), [tests/test_dexcodeparsing.py:13-53]()

### Analysis Tests
The `AnalysisTest` class in `test_analysis.py` validates the high-level `Analysis` engine [androguard/core/analysis/analysis.py:1-1]().
- **testAPK**: Validates counts of internal vs. external classes and methods [tests/test_analysis.py:20-120]().
- **testMultiDexExternal**: Specifically tests how the `Analysis` object handles class references across multiple DEX files when they are added sequentially [tests/test_analysis.py:167-207]().
- **testXrefs**: Verifies that `create_xref()` correctly populates `XREF_TO` and `XREF_FROM` relationships.

Sources: [tests/test_analysis.py:13-207]()

### AXML and ARSC Tests
- **test_axml.py**: Tests the `AXMLPrinter` and `AXMLParser`. It includes checks for attribute name sanitization and invalid XML character handling [tests/test_axml.py:92-230]().
- **test_arsc.py**: Validates the `ARSCParser`, testing resource ID resolution via `get_res_id_by_key` [tests/test_arsc.py:52-62](), locale-specific string retrieval [tests/test_arsc.py:121-149](), and configuration fallback logic [tests/test_arsc.py:177-223]().

Sources: [tests/test_axml.py:91-230](), [tests/test_arsc.py:32-223]()

### Decompiler Tests
Decompiler validation ensures the DAD (DAD is A Decompiler) engine produces valid Java source and AST structures.
- **testSimplification**: Verifies expression simplification logic [tests/test_decompiler.py:12-18]().
- **testArrays**: Checks for correct array initialization decompilation [tests/test_decompiler.py:19-34]().
- **test_all_decompiler**: Iterates through all methods in a sample APK to ensure the decompiler does not crash and produces expected output types [tests/test_decompiler.py:35-57]().

Sources: [tests/test_decompiler.py:1-80]()

### Miscellaneous and Specialized Tests
- **test_strings.py**: Validates MUTF-8 encoding/decoding via `androguard.core.mutf8` [tests/test_strings.py:33-100]() and ensures complex Unicode strings are correctly handled in DEX files [tests/test_strings.py:11-31]().
- **test_types.py**: Tests the conversion of Dalvik literals to Python types [tests/test_types.py:141-164]().
- **test_misc.py**: Tests utility functions like `clean_file_name` [tests/test_misc.py:10-43]() and `get_package_class_name` [tests/test_misc.py:44-96]().
- **test_rename.py**: Ensures that renaming methods, fields, and classes correctly updates the internal `DEX` and `Analysis` structures [tests/test_rename.py:10-41]().
- **test_annotations.py**: Validates the extraction of Android annotations from DEX files [tests/test_annotations.py:9-30]().

Sources: [tests/test_strings.py:10-103](), [tests/test_types.py:139-166](), [tests/test_misc.py:9-98](), [tests/test_rename.py:10-44](), [tests/test_annotations.py:9-30]()

## Test Data Directory Layout

The `tests/data` directory is the source of truth for all binary fixtures. For details, see [Test Infrastructure and Data](#8.1).

| Directory | Content Type | Example File |
|-----------|--------------|--------------|
| `tests/data/APK/` | Full APKs and raw DEX | `TestActivity.apk`, `classes.dex` |
| `tests/data/AXML/` | Binary XML files | `AndroidManifest.xml` |
| `tests/data/AndroguardTest/` | Android project source | Used to generate test fixtures |

Sources: [tests/test_dex.py:24-25](), [tests/test_analysis.py:15-16](), [tests/test_axml.py:10]()

---

