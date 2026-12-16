<!-- source: DeepWiki mcp.deepwiki.com · repo mete0r/pyhwp · extra page Unit Testing · fetched 2026-11-16 -->

# Unit Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [buildout.cfg](buildout.cfg)
- [samples/match-field-start-end.dat](samples/match-field-start-end.dat)
- [src/hwp5/compressed.py](src/hwp5/compressed.py)
- [tools/unpack/pyhwp_unpack.py](tools/unpack/pyhwp_unpack.py)
- [tools/unpack/setup.py](tools/unpack/setup.py)
- [tox.ini.in](tox.ini.in)

</details>



## Purpose and Scope

This document describes the unit testing infrastructure for the pyhwp project, including test organization, execution with `nose`/`unittest`, test discovery, and coverage reporting. Unit tests validate individual components such as binary models, XML models, storage layers, and compression handlers.

For CLI testing with `clitest`, see [CLI Testing](#7.4.2). For XSLT stylesheet testing, see [XSLT Testing](#7.4.3). For multi-environment testing across Python versions, see [Multi-Environment Testing with Tox](#7.4.4).

---

## Test Organization

### Directory Structure

The unit tests are organized in the `pyhwp-tests` directory, separate from the main source code in `pyhwp`. This separation maintains a clean boundary between implementation and test code.

```mermaid
graph TB
    subgraph "Repository Root"
        PYHWP["pyhwp/<br/>(Source Code)"]
        TESTS["pyhwp-tests/<br/>(Test Suite)"]
        SAMPLES["samples/<br/>(Test Data)"]
        ETC["etc/<br/>(Configuration)"]
    end
    
    subgraph "Test Directory Structure"
        HWP5_TESTS["hwp5_tests/<br/>(Unit Tests)"]
        HWP5_XSL_TESTS["hwp5_xsl_tests/<br/>(XSLT Tests)"]
    end
    
    subgraph "Test Configuration"
        TESTLOG["testlog.conf<br/>(Logging Config)"]
    end
    
    TESTS --> HWP5_TESTS
    TESTS --> HWP5_XSL_TESTS
    ETC --> TESTLOG
    
    HWP5_TESTS -.tests.-> PYHWP
    SAMPLES -.fixtures.-> HWP5_TESTS
    TESTLOG -.configures.-> HWP5_TESTS
```

**Test Directory Layout**

| Directory/File | Purpose |
|----------------|---------|
| `pyhwp-tests/hwp5_tests/` | Unit tests for hwp5 package components |
| `pyhwp-tests/hwp5_xsl_tests/` | XSLT stylesheet validation tests |
| `pyhwp-tests/hwp5_tests/fixtures/` | Test fixtures and expected outputs |
| `samples/` | Sample HWP files for testing |
| `etc/testlog.conf` | Logging configuration for tests |

Sources: [tox.ini.in:17](), [.gitignore:40-43]()

---

## Test Discovery and Execution

### Test Discovery Mechanism

The test suite uses `nosetests` for test discovery and execution. Tests follow the standard Python unittest discovery conventions:

- Test modules must match the pattern `test*.py`
- Test classes must inherit from `unittest.TestCase`
- Test methods must start with `test_`

The `nosetests` runner discovers all tests within the `pyhwp-tests` directory tree automatically.

```mermaid
graph LR
    subgraph "Test Discovery Flow"
        NOSE["nosetests<br/>Test Runner"]
        DISCOVER["Test Discovery<br/>test*.py pattern"]
        COLLECT["Test Collection<br/>TestCase classes<br/>test_* methods"]
        EXECUTE["Test Execution<br/>setUp → test → tearDown"]
    end
    
    subgraph "Test Sources"
        TESTDIR["pyhwp-tests/<br/>hwp5_tests/"]
        MODULES["test_binmodel.py<br/>test_xmlmodel.py<br/>test_storage.py<br/>etc."]
    end
    
    TESTDIR --> NOSE
    NOSE --> DISCOVER
    DISCOVER --> MODULES
    MODULES --> COLLECT
    COLLECT --> EXECUTE
```

Sources: [tox.ini.in:17]()

### Running Tests with Nose

The primary method for running unit tests is through `nosetests` with coverage integration:

```bash
# Run tests with coverage
coverage run -p --source=hwp5,hwp5_tests nosetests -v -w <workdir> pyhwp-tests \
    --logging-config=etc/testlog.conf \
    --with-xunit \
    --xunit-file=nosetests.xml
```

**Command-line Options Explained**

| Option | Purpose |
|--------|---------|
| `coverage run -p` | Run tests under coverage with parallel mode |
| `--source=hwp5,hwp5_tests` | Measure coverage for hwp5 and hwp5_tests modules |
| `-v` | Verbose output showing individual test names |
| `-w <workdir>` | Working directory for test execution |
| `--logging-config=etc/testlog.conf` | Configure logging behavior during tests |
| `--with-xunit` | Generate xUnit-compatible XML report |
| `--xunit-file=nosetests.xml` | Output file for xUnit report |

Sources: [tox.ini.in:17]()

### Running Tests with unittest

Tests can also be run directly with Python's built-in unittest discovery:

```bash
# Discover and run all tests
python -m unittest discover -s pyhwp-tests -p "test*.py" -v

# Run specific test module
python -m unittest hwp5_tests.test_binmodel

# Run specific test case
python -m unittest hwp5_tests.test_binmodel.TestBinaryModel

# Run specific test method
python -m unittest hwp5_tests.test_binmodel.TestBinaryModel.test_parse_record
```

Sources: [tox.ini.in:17]()

---

## Test Execution Flow

### Pre-Test Cleanup

Before running tests, the system performs cleanup operations to ensure a clean test environment:

```mermaid
graph TD
    START["Test Execution Start"]
    CLEANUP["cleanup-pyc.py<br/>Remove *.pyc files"]
    MKDIR["mkdir.py<br/>Create temp directory"]
    INSTALL["Install Dependencies<br/>nose, coverage"]
    RUNTESTS["Execute Test Suite<br/>nosetests"]
    COVERAGE["Generate Coverage Report<br/>coverage combine"]
    
    START --> CLEANUP
    CLEANUP --> MKDIR
    MKDIR --> INSTALL
    INSTALL --> RUNTESTS
    RUNTESTS --> COVERAGE
    
    subgraph "Cleanup Targets"
        PYC1["pyhwp/*.pyc"]
        PYC2["pyhwp_uno/*.pyc"]
        PYC3["unokit/*.pyc"]
    end
    
    CLEANUP -.removes.-> PYC1
    CLEANUP -.removes.-> PYC2
    CLEANUP -.removes.-> PYC3
```

Sources: [tox.ini.in:8-9]()

### Test Execution Workflow

The complete test execution workflow integrates multiple testing phases:

```mermaid
sequenceDiagram
    participant Tox as tox
    participant Env as Test Environment
    participant Cleanup as cleanup-pyc.py
    participant Nose as nosetests
    participant Cov as coverage
    participant CLI as test-cli.py
    participant XSL as xsltest
    
    Tox->>Env: Create virtualenv
    Tox->>Cleanup: Remove .pyc files
    Cleanup-->>Tox: Clean
    Tox->>Env: Install dependencies
    Tox->>Nose: Run unit tests
    Nose->>Cov: Track coverage
    Cov-->>Nose: .coverage data
    Nose-->>Tox: Test results + xUnit XML
    Tox->>CLI: Run CLI tests
    CLI-->>Tox: CLI test results
    Tox->>XSL: Run XSLT tests
    XSL-->>Tox: XSLT test results
    Tox->>Cov: Combine coverage
    Cov-->>Tox: coverage.xml
```

Sources: [tox.ini.in:8-20]()

---

## Code Coverage

### Coverage Configuration

The test suite uses the `coverage` tool to measure code coverage with the following configuration:

**Coverage Command Structure**
```bash
coverage run -p --source=hwp5,hwp5_tests nosetests ...
```

**Coverage Options**

| Option | Purpose |
|--------|---------|
| `-p` / `--parallel-mode` | Append machine name and process ID to coverage data file, enabling parallel test execution across tox environments |
| `--source=hwp5,hwp5_tests` | Limit coverage measurement to hwp5 package and hwp5_tests to avoid measuring third-party libraries |

Sources: [tox.ini.in:17]()

### Coverage Data Files

Coverage tracking generates multiple data files that must be combined for accurate reporting:

```mermaid
graph TB
    subgraph "Coverage Data Generation"
        PY27[".coverage.py27.hostname.pid"]
        PY35[".coverage.py35.hostname.pid"]
        PY38[".coverage.py38.hostname.pid"]
        PYPY[".coverage.pypy.hostname.pid"]
    end
    
    subgraph "Coverage Combine"
        COMBINE["coverage combine"]
        MERGED[".coverage<br/>(merged data)"]
    end
    
    subgraph "Coverage Reports"
        XML["coverage.xml<br/>(Cobertura format)"]
        HTML["htmlcov/<br/>(HTML report)"]
        TERM["Terminal Report<br/>(stdout)"]
    end
    
    PY27 --> COMBINE
    PY35 --> COMBINE
    PY38 --> COMBINE
    PYPY --> COMBINE
    COMBINE --> MERGED
    MERGED --> XML
    MERGED --> HTML
    MERGED --> TERM
```

Sources: [.gitignore:8,44-45](), [tox.ini.in:17]()

### Coverage Reports

The coverage data can be reported in multiple formats:

```bash
# Generate XML report (Cobertura format for CI)
coverage xml -o coverage.xml

# Generate HTML report for local viewing
coverage html -d htmlcov

# Print terminal report
coverage report

# Show missing lines for specific module
coverage report -m hwp5.binmodel
```

Sources: [.gitignore:44-45]()

---

## Test Structure and Patterns

### Standard Test Case Structure

Unit tests follow the standard `unittest.TestCase` structure with setup and teardown hooks:

```python
import unittest
from hwp5 import <module_under_test>

class TestComponentName(unittest.TestCase):
    """Test suite for ComponentName"""
    
    def setUp(self):
        """Set up test fixtures before each test method"""
        # Initialize test data
        pass
    
    def tearDown(self):
        """Clean up after each test method"""
        # Release resources
        pass
    
    def test_specific_functionality(self):
        """Test specific aspect of component"""
        # Arrange
        # Act
        # Assert
        pass
```

### Test Naming Conventions

| Convention | Example | Purpose |
|------------|---------|---------|
| Test module | `test_binmodel.py` | Tests for `binmodel.py` |
| Test class | `TestBinaryModel` | Tests for `BinaryModel` class |
| Test method | `test_parse_record` | Tests `parse_record()` method |
| Test fixture | `fixtures/expected_output.xml` | Expected output for comparison |

---

## Testing Different Components

### Component Test Coverage

The unit test suite covers all major components of the pyhwp library:

```mermaid
graph TB
    subgraph "Core Components"
        BINMODEL["Binary Models<br/>binmodel, bintype"]
        XMLMODEL["XML Models<br/>xmlmodel, treeop"]
        STORAGE["Storage Layer<br/>storage, filestructure"]
        COMPRESS["Compression<br/>compressed.py"]
        DATAIO["Data I/O<br/>dataio"]
        RECORDS["Record Stream<br/>recordstream, tagids"]
    end
    
    subgraph "Test Modules"
        T_BIN["test_binmodel.py<br/>test_bintype.py"]
        T_XML["test_xmlmodel.py<br/>test_treeop.py"]
        T_STOR["test_storage.py<br/>test_filestructure.py"]
        T_COMP["test_compressed.py"]
        T_IO["test_dataio.py"]
        T_REC["test_recordstream.py<br/>test_tagids.py"]
    end
    
    T_BIN -.tests.-> BINMODEL
    T_XML -.tests.-> XMLMODEL
    T_STOR -.tests.-> STORAGE
    T_COMP -.tests.-> COMPRESS
    T_IO -.tests.-> DATAIO
    T_REC -.tests.-> RECORDS
```

Sources: [tox.ini.in:17]()

### Binary Model Testing

Tests for binary model parsing validate the correct interpretation of HWP binary structures. These tests typically:

- Load sample HWP data from fixtures
- Parse records using `binmodel` parsers
- Verify parsed fields match expected values
- Test edge cases and malformed data handling

**Example Test Pattern for Binary Models**
```python
def test_parse_para_header(self):
    """Test parsing of HWPTAG_PARA_HEADER record"""
    # Load binary data from fixture
    record_data = load_fixture('para_header.bin')
    
    # Parse using binmodel
    para_header = parse_para_header(record_data)
    
    # Verify parsed fields
    self.assertEqual(para_header.level, 2)
    self.assertEqual(para_header.seqno, 196)
    self.assertEqual(para_header.tagid, 66)
```

Sources: [samples/match-field-start-end.dat:1-23]()

### XML Model Testing

XML model tests verify the construction of XML trees from HWP structures and tree manipulation operations. These tests:

- Create XML trees from binary models
- Apply tree operations (`treeop` functions)
- Validate XML structure and content
- Test XSLT transformations (see [XSLT Testing](#7.4.3))

### Storage Layer Testing

Storage layer tests validate OLE compound document access and stream handling:

- Test opening HWP files (OLE format)
- Verify stream enumeration
- Test stream reading and decompression
- Validate error handling for corrupted files

### Compression Testing

Compression tests validate the zlib decompression with raw deflate format (wbits=-15):

**Compression Module Example**

The `compressed.py` module implements incremental decompression:

```python
class ZLibIncrementalDecoder(codecs.IncrementalDecoder):
    def __init__(self, errors='strict', wbits=15):
        # wbits=-15 for raw deflate without gzip header
```

Tests verify:
- Correct decompression of compressed streams
- Incremental decompression behavior
- Handling of already-decompressed data (fallback case)
- Buffer size handling

Sources: [src/hwp5/compressed.py:29-43,46-79]()

---

## Test Fixtures and Sample Data

### Fixture Organization

Test fixtures provide known inputs and expected outputs for deterministic testing:

```mermaid
graph TB
    subgraph "Fixture Types"
        SAMPLES["samples/<br/>Real HWP files<br/>Organized by SHA1"]
        FIXTURES["hwp5_tests/fixtures/<br/>Expected outputs"]
        BINDATA["Binary test data<br/>.dat, .bin files"]
        XMLDATA["XML expected output<br/>.xml files"]
    end
    
    subgraph "Test Usage"
        TESTS["Unit Tests"]
    end
    
    SAMPLES -.input.-> TESTS
    FIXTURES -.expected.-> TESTS
    BINDATA --> FIXTURES
    XMLDATA --> FIXTURES
```

Sources: [samples/match-field-start-end.dat:1](), [tox.ini.in:19]()

### Sample Data Format

Test sample files like `match-field-start-end.dat` contain serialized Python objects representing expected record structures:

**Example Record Structure**
```python
{
    'level': 2,
    'seqno': 196,
    'tagid': 66,
    'tagname': 'HWPTAG_PARA_HEADER',
    'payload': b'...',
    'size': 22
}
```

These fixtures enable precise validation of record parsing against known-good data.

Sources: [samples/match-field-start-end.dat:1-23]()

### Fixture Preparation

XSLT test fixtures are prepared using a dedicated script:

```bash
python misc/prepare-hwp5-xsl-fixtures.py \
    --fixtures-dir=pyhwp-tests/hwp5_tests/fixtures \
    --out-dir=<tempdir>/hwp5_xsl_fixtures
```

This generates intermediate XML files from sample HWP documents for XSLT transformation testing.

Sources: [tox.ini.in:19]()

---

## Logging Configuration

### Test Logging

Tests use a dedicated logging configuration to control output verbosity and capture diagnostic information:

**Logging Configuration File**: `etc/testlog.conf`

The `--logging-config` option passed to `nosetests` loads this configuration:

```bash
nosetests --logging-config=etc/testlog.conf
```

This allows:
- Controlled log output during test execution
- Debugging failing tests without modifying code
- Separation of test output from application logs
- Consistent logging behavior across test runs

Sources: [tox.ini.in:17]()

---

## xUnit XML Output

### Test Result Reporting

The test suite generates xUnit-compatible XML reports for integration with CI systems:

```bash
nosetests --with-xunit --xunit-file=nosetests.xml
```

**xUnit Report Structure**
```xml
<?xml version="1.0" encoding="UTF-8"?>
<testsuite name="nosetests" tests="..." errors="..." failures="..." skip="...">
  <testcase classname="hwp5_tests.test_binmodel.TestBinaryModel" 
            name="test_parse_record" 
            time="0.003">
  </testcase>
  <!-- ... more test cases ... -->
</testsuite>
```

The xUnit XML format enables:
- Integration with Travis CI (see [Continuous Integration](#7.6))
- Test result visualization in CI dashboards
- Historical test trend analysis
- Failure reporting and notifications

Sources: [tox.ini.in:17]()

---

## Best Practices

### Writing Effective Unit Tests

**Test Isolation**
- Each test should be independent and not rely on other tests
- Use `setUp()` and `tearDown()` for per-test initialization/cleanup
- Avoid shared mutable state between tests

**Test Clarity**
- Use descriptive test method names: `test_parse_compressed_para_text`
- Include docstrings explaining what is being tested
- Follow Arrange-Act-Assert pattern

**Fixture Management**
- Store reusable test data in fixtures directory
- Use small, focused fixtures rather than large files when possible
- Document fixture format and purpose

**Coverage Goals**
- Aim for high coverage of core parsing logic
- Test edge cases and error conditions
- Don't test third-party library functionality

### Running Tests During Development

```bash
# Quick test run (single environment)
python -m unittest discover -s pyhwp-tests

# Test with coverage
coverage run -m unittest discover -s pyhwp-tests
coverage report -m

# Test specific module during development
python -m unittest hwp5_tests.test_compressed -v

# Test single test case for debugging
python -m unittest hwp5_tests.test_compressed.TestDecompress.test_wbits -v
```

---

## Integration with Build System

### Buildout Integration

The buildout configuration includes test runner setup:

```ini
[buildout]
develop = .
parts =
    pyhwp
    clitest
```

This ensures test dependencies are available in the development environment.

Sources: [buildout.cfg:1-5]()

### Tox Integration

Unit tests are executed as part of the tox testing pipeline across multiple Python environments. See [Multi-Environment Testing with Tox](#7.4.4) for complete tox configuration details.

```bash
# Run unit tests across all Python versions
tox

# Run unit tests for specific environment
tox -e py38

# Run unit tests with coverage
tox -e py38 -- coverage report
```

Sources: [tox.ini.in:1-21]()

---

