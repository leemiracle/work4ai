<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/THULAC-Python · page 6 Developer Guide · fetched 2026-11-19 -->

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/testAllCutMethod.py](tests/testAllCutMethod.py)
- [tests/testInitVariables.py](tests/testInitVariables.py)
- [tox.ini](tox.ini)

</details>



## Purpose and Scope

This developer guide provides essential information for developers who want to understand, extend, test, or contribute to the THULAC-Python codebase. It covers development environment setup, testing procedures, and provides guidance on maintaining Python 2/3 compatibility. For details about the overall system architecture, refer to [System Architecture](#2) and for information about performance optimization techniques, see [Performance Optimization](#5).

## Development Environment Setup

### Prerequisites

Before starting development with THULAC-Python, ensure you have the following:

1. Python environment (both Python 2.7 and Python 3.4+ for complete testing)
2. git (for version control)
3. pip (for package management)
4. C++ compiler (optional, for building the C++ extension)

### Setting Up the Development Environment

```
# Clone the repository
git clone https://github.com/thunlp/THULAC-Python
cd THULAC-Python

# Install development dependencies
pip install nose tox

# Install the package in development mode
pip install -e .
```

### Project Structure

```mermaid
graph TD
    subgraph "Project Structure"
        Root["THULAC-Python Repository"]
        Src["thulac/"]
        Tests["tests/"]
        Models["models/"]
        Dict["dict/"]
        Tox["tox.ini"]
        Setup["setup.py"]
    end
    
    Root --> Src
    Root --> Tests
    Root --> Models
    Root --> Dict
    Root --> Tox
    Root --> Setup
    
    subgraph "Source Code"
        Src --> CorePy["thulac.py"]
        Src --> Character["character.py"]
        Src --> Base["base.py"]
        Src --> SoExtension["_thulac.so (C++ extension)"]
        Src --> CB["cb_tagging.py"]
        Src --> Manage["manage.py"]
    end
    
    subgraph "Test Suite"
        Tests --> TestInit["testInitVariables.py"]
        Tests --> TestCut["testAllCutMethod.py"]
        Tests --> TestFiles["textForTest/"]
    end
```

Sources: [tox.ini](), [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

## Building and Testing

THULAC-Python uses `tox` for automated testing across multiple Python versions. The project maintains compatibility with both Python 2.7 and 3.4+.

### Running Tests

To run tests on all supported Python versions:

```
tox
```

To run tests on a specific Python version:

```
tox -e py27  # For Python 2.7
tox -e py34  # For Python 3.4
```

To run tests directly using nose:

```
nosetests
```

### Test Structure

The test suite is organized as follows:

```mermaid
graph LR
    subgraph "Test Organization"
        TestSuite["Test Suite"]
        InitTests["Initialization Tests<br/>(testInitVariables.py)"]
        CutTests["Text Cutting Tests<br/>(testAllCutMethod.py)"]
    end
    
    TestSuite --> InitTests
    TestSuite --> CutTests
    
    subgraph "Initialization Tests"
        InitTests --> TestSegOnly["testSegOnly()"]
        InitTests --> TestTagAndDeli["testTagAndDeli()"]
        InitTests --> TestUserDict["testUserDict()"]
        InitTests --> TestT2S["testT2S()"]
        InitTests --> TestFilt["testFilt()"]
        InitTests --> TestRmSpace["testrmSpace()"]
    end
    
    subgraph "Cutting Method Tests"
        CutTests --> TestCutFile["testCutFile()"]
        CutTests --> TestFastCut["testFastCut()"]
        CutTests --> TestFastCutFile["testFastCutFile()"]
    end
```

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

### Test Categories

The test suite covers:

1. **Initialization Tests**: Verify that configuration parameters work as expected
2. **Cutting Method Tests**: Ensure the various text processing methods function correctly

| Test Group | File | Description |
|------------|------|-------------|
| Initialization Tests | [tests/testInitVariables.py]() | Tests for initialization options including `seg_only`, `T2S`, `filt`, `deli`, `user_dict`, and `rm_space` |
| Cutting Method Tests | [tests/testAllCutMethod.py]() | Tests for text cutting methods including `cut_f`, `fast_cut`, and `fast_cut_f` |

Sources: [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

### Writing New Tests

When adding new features or fixing bugs, add corresponding tests by following these guidelines:

1. Place new tests in the `tests/` directory
2. Name test files with the prefix `test`
3. Name test functions with the prefix `test`
4. Use assertions to verify expected behavior
5. For file I/O tests, use the `textForTest/` directory

Example test function pattern:

```python
def testFeature():
    # Setup
    thu = thulac.thulac(parameters)
    
    # Execute
    result = thu.method(input)
    
    # Assert
    assert result == expected_output
```

Sources: [tests/testAllCutMethod.py:17-21](), [tests/testInitVariables.py:6-10]()

## Extending THULAC-Python

### Extension Points

The modular architecture of THULAC-Python provides several extension points for adding new functionality:

```mermaid
graph TD
    subgraph "Extension Points"
        ThuClass["thulac.thulac Class"]
        Pre["Preprocesser"]
        Post["Postprocesser"]
        Filter["Filter"]
        Special["Special Case Handlers"]
        Dict["Dictionary Integration"]
    end
    
    ThuClass --> Pre
    ThuClass --> Post
    ThuClass --> Filter
    ThuClass --> Special
    ThuClass --> Dict
    
    subgraph "Implementation Details"
        Pre --> CleanMethod["clean() Method"]
        Pre --> T2SMethod["T2S() Method"]
        
        Post --> AdjustSeg["adjustSeg() Method"]
        Post --> AdjustTag["adjustTag() Method"]
        
        Special --> TimeWord["TimeWord Class"]
        Special --> Punctuation["Punctuation Class"]
        
        Dict --> DatStructure["Double Array Trie"]
    end
```

### Common Extension Scenarios

1. **Adding a new preprocessing step**: Extend the `Preprocesser` class
2. **Custom postprocessing**: Extend the `Postprocesser` class
3. **New special case handler**: Create a specialized handler similar to `TimeWord` or `Punctuation`
4. **Custom dictionaries**: Use the user dictionary feature or extend the dictionary loading mechanism

### Development Guidelines

1. **Maintain backward compatibility**: Ensure changes don't break existing functionality
2. **Follow Python 2/3 compatibility practices**: See section below
3. **Add tests for new features**: All extensions should include corresponding tests
4. **Document code changes**: Add docstrings and update external documentation as needed

## Python 2/3 Compatibility

THULAC-Python maintains compatibility with both Python 2.7 and Python 3.4+. The `tox.ini` file configures testing environments for both versions.

```mermaid
graph TD
    subgraph "Compatibility Strategy"
        Code["THULAC-Python Code"]
        Py2["Python 2.7 Environment"]
        Py3["Python 3.4+ Environment"]
        Tox["tox.ini Configuration"]
    end
    
    Code --> Py2
    Code --> Py3
    Tox --> Py2
    Tox --> Py3
    
    subgraph "Key Compatibility Issues"
        Text["Text Handling"]
        IOOps["File I/O Operations"]
        Imports["Import Statements"]
        Print["Print Statements"]
    end
```

Sources: [tox.ini:1-3]()

### Compatibility Guidelines

When developing for THULAC-Python, follow these guidelines to maintain Python 2/3 compatibility:

1. **Text Processing**:
   - Be explicit about string types (text vs. bytes)
   - Use Unicode strings where possible

2. **Import Statements**:
   - For Python 2/3 compatibility modules, import at the top of the file
   - Example: `from __future__ import print_function, unicode_literals, division`

3. **File I/O**:
   - Be explicit about binary mode vs. text mode
   - Use context managers (`with` statements) for file operations

4. **Iterator Methods**:
   - Use methods compatible with both versions (e.g., `.items()` instead of `.iteritems()`)

### Testing Compatibility

Always run tests on both Python versions using tox:

```
tox
```

The `tox.ini` file defines the test environments:

```ini
[tox]
envlist = py27， py34  

[testenv]
commands = nosetests
deps = nose
```

Sources: [tox.ini:1-7]()

## Debugging and Troubleshooting

### Common Issues

1. **Model Loading Errors**:
   - Verify model files are in the correct location
   - Check file permissions

2. **Segmentation Results Differ**:
   - Different Python versions may produce slightly different results
   - Check if user dictionaries are loaded correctly

3. **Performance Issues**:
   - Ensure C++ extensions are properly compiled if using fast methods
   - Check input text size and memory constraints

### Debugging Tools

1. **Verbose Output**: Add print statements to track data flow through the pipeline
2. **Unit Tests**: Isolate components for testing
3. **Python Debuggers**: Use `pdb` or IDE-integrated debuggers

```mermaid
graph TD
    subgraph "Debugging Flow"
        Issue["Identify Issue"]
        Isolate["Isolate Component"]
        Test["Write Test Case"]
        Debug["Debug Component"]
        Fix["Implement Fix"]
        Verify["Verify Fix with Tests"]
    end
    
    Issue --> Isolate
    Isolate --> Test
    Test --> Debug
    Debug --> Fix
    Fix --> Verify
    Verify -->|If issue persists| Isolate
```

## Contributing to THULAC-Python

When contributing to THULAC-Python:

1. **Fork the repository** on GitHub
2. **Create a feature branch** for your changes
3. **Add tests** for new functionality
4. **Ensure all tests pass** on both Python 2.7 and 3.4+
5. **Submit a pull request** with a clear description of the changes

For significant changes, consider opening an issue for discussion before implementing.

Sources: [tox.ini](), [tests/testAllCutMethod.py](), [tests/testInitVariables.py]()

---

