<!-- source: DeepWiki mcp.deepwiki.com · repo sstsimulator/sst-core · page 5 Development and Testing · fetched 2026-11-22 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/format-diff](scripts/format-diff)
- [src/sst/core/elemLoader.cc](src/sst/core/elemLoader.cc)
- [src/sst/core/elemLoader.h](src/sst/core/elemLoader.h)
- [src/sst/core/factory.cc](src/sst/core/factory.cc)
- [src/sst/core/factory.h](src/sst/core/factory.h)
- [src/sst/core/model/xmlToPython.py](src/sst/core/model/xmlToPython.py)
- [src/sst/core/sstinfo.cc](src/sst/core/sstinfo.cc)
- [src/sst/core/sstinfo.h](src/sst/core/sstinfo.h)
- [src/sst/core/testingframework/readme.md](src/sst/core/testingframework/readme.md)
- [src/sst/core/testingframework/sst_test_engine_loader.py](src/sst/core/testingframework/sst_test_engine_loader.py)
- [src/sst/core/testingframework/sst_unittest.py](src/sst/core/testingframework/sst_unittest.py)
- [src/sst/core/testingframework/sst_unittest_parameterized.py](src/sst/core/testingframework/sst_unittest_parameterized.py)
- [src/sst/core/testingframework/sst_unittest_support.py](src/sst/core/testingframework/sst_unittest_support.py)
- [src/sst/core/testingframework/test_engine.py](src/sst/core/testingframework/test_engine.py)
- [src/sst/core/testingframework/test_engine_globals.py](src/sst/core/testingframework/test_engine_globals.py)
- [src/sst/core/testingframework/test_engine_junit.py](src/sst/core/testingframework/test_engine_junit.py)
- [src/sst/core/testingframework/test_engine_support.py](src/sst/core/testingframework/test_engine_support.py)
- [src/sst/core/testingframework/test_engine_unittest.py](src/sst/core/testingframework/test_engine_unittest.py)
- [src/sst/core/warnmacros.h](src/sst/core/warnmacros.h)
- [tests/testsuite_default_sstinfo.py](tests/testsuite_default_sstinfo.py)
- [tests/testsuite_testengine_testing.py](tests/testsuite_testengine_testing.py)

</details>



This page provides a comprehensive overview of the development process and testing framework for the SST-Core project. It covers how to write tests, run the test suite, and contribute code to the project. For information about the actual Element Library Interface (ELI) that enables component development, see [Element Library Interface (ELI)](#5.3).

## Testing Framework Architecture

SST-Core includes a robust testing framework built on Python's unittest module with custom extensions to support SST-specific testing requirements. The framework enables both unit testing and integration testing of simulation components and core functionality.

```mermaid
flowchart TB
    subgraph "Test Execution Framework"
        TestEngine["TestEngine"]
        SSTTestCase["SSTTestCase"]
        TestRunner["SSTTextTestRunner"]
        TestResult["SSTTextTestResult"]
        TestSuite["SSTTestSuite"]
        JUnitReport["JUnitTestSuite"]
    end
    
    subgraph "Support Systems"
        SSTUnitTestSupport["Support Functions"]
        ConfigAccess["Configuration Access"]
        SkipLogic["Test Skipping Logic"]
        Logging["Logging System"]
        Parameterized["Parameterized Tests"]
    end
    
    subgraph "Command Line Interface"
        CLI["sst-test-core / sst-test-elements"]
        Loader["sst_test_engine_loader.py"]
    end
    
    CLI --> Loader
    Loader --> TestEngine
    TestEngine --> TestSuite
    TestSuite --> SSTTestCase
    TestEngine --> TestRunner
    TestRunner --> TestResult
    TestResult --> JUnitReport
    
    SSTTestCase --> SSTUnitTestSupport
    SSTUnitTestSupport --> ConfigAccess
    SSTUnitTestSupport --> SkipLogic
    SSTUnitTestSupport --> Logging
    SSTTestCase --> Parameterized
```

Sources: [src/sst/core/testingframework/test_engine.py:102-169](), [src/sst/core/testingframework/sst_unittest.py:43-226](), [src/sst/core/testingframework/test_engine_unittest.py:110-257]()

## Writing Tests

SST tests are Python classes that extend the `SSTTestCase` base class. This class provides specialized methods for running SST simulations and verifying their results.

### SSTTestCase

The core of the testing framework is the `SSTTestCase` class which extends Python's `unittest.TestCase`. 

```mermaid
classDiagram
    class unittest.TestCase {
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
        +assert methods...
    }
    
    class SSTTestCase {
        +initializeClass(testname)
        +setUp()
        +tearDown()
        +setUpClass()
        +tearDownClass()
        +get_testsuite_name()
        +get_testcase_name()
        +get_testsuite_dir()
        +get_test_output_run_dir()
        +get_test_output_tmp_dir()
        +get_test_runtime_sec()
        +run_sst(sdl_file, out_file, ...)
    }
    
    unittest.TestCase <|-- SSTTestCase
```

Sources: [src/sst/core/testingframework/sst_unittest.py:43-226]()

### Creating a Test

Here's an example of how to create a basic test case:

1. Create a Python file with a name matching the pattern `testsuite_<type>_<name>.py`
2. Import the necessary modules
3. Create a class that extends `SSTTestCase`
4. Implement test methods that start with `test_`

```python
# Example test case
import sst
from sst_unittest import SSTTestCase

class MyTestCase(SSTTestCase):
    def test_simple_simulation(self):
        # Run an SST simulation
        out_file = self.get_test_output_run_dir() + "/test_output.txt"
        self.run_sst(
            sdl_file="path/to/model.py",
            out_file=out_file,
            timeout_sec=60
        )
        
        # Verify the results
        with open(out_file, 'r') as f:
            output = f.read()
        self.assertIn("Simulation completed successfully", output)
```

### Running SST Simulations

The most important method provided by `SSTTestCase` is `run_sst()`, which launches an SST simulation and monitors its execution. This method handles both serial and parallel (MPI) runs.

Key parameters for `run_sst()`:

- `sdl_file`: The Python model file to simulate
- `out_file`: Where to save simulation output
- `num_ranks`: Number of MPI ranks (default from command line)
- `num_threads`: Number of threads (default from command line)
- `timeout_sec`: Maximum allowed runtime in seconds (default 120)
- `expected_rc`: Expected return code (default 0)

Sources: [src/sst/core/testingframework/sst_unittest.py:232-382]()

### Support Functions

The testing framework provides numerous support functions for file operations, configuration access, platform detection, and more:

- **Configuration access**: Functions to access SST configuration files and build settings
- **Platform detection**: Functions to detect OS type, version, and capabilities
- **Logging utilities**: Various logging functions with different severity levels
- **Test skipping**: Skip tests based on system capabilities or test scenarios

Sources: [src/sst/core/testingframework/sst_unittest_support.py:76-388](), [src/sst/core/testingframework/sst_unittest_support.py:389-468]()

### Parameterized Tests

For testing with multiple input combinations, the framework supports parameterized tests through the `parameterized` decorator:

```python
from sst_unittest import SSTTestCase
from sst_unittest_parameterized import parameterized

class ParameterizedTestCase(SSTTestCase):
    @parameterized([
        ("small", 10),
        ("medium", 100),
        ("large", 1000),
    ])
    def test_simulation_scaling(self, name, size):
        # Run a simulation with the given size parameter
        sdl_file = f"models/test_{name}.py"
        out_file = self.get_test_output_run_dir() + f"/test_{name}.txt"
        self.run_sst(
            sdl_file=sdl_file,
            out_file=out_file,
            other_args=f"--size={size}"
        )
        # Assert results here
```

Sources: [src/sst/core/testingframework/sst_unittest_parameterized.py:312-383]()

## Running Tests

SST-Core provides built-in commands for running the test suite:

- `sst-test-core`: Runs the SST-Core test suite
- `sst-test-elements`: Runs tests for registered SST Elements

### Command-Line Options

The test engine accepts numerous command-line options:

```
# Basic usage
sst-test-core [-v|--verbose] [-d|--debug] [-c|--concurrent[=N]]

# Test selection
sst-test-core [-y|--testsuite_types TYPE] [-p|--list_of_paths PATH] [-e|--test_names NAME]

# Test execution
sst-test-core [-r|--ranks N] [-t|--threads N] [-a|--sst_run_args "ARGS"]

# Output control
sst-test-core [-o|--out_dir DIR] [-z|--logfailmode] [-l|--list_testsuites]
```

Sources: [src/sst/core/testingframework/test_engine.py:214-298]()

### Test Discovery Process

```mermaid
flowchart TD
    Start["Start Test Engine"] --> ParseArgs["Parse Command-Line Arguments"]
    ParseArgs --> CreateDirs["Create Output Directories"]
    CreateDirs --> LoadConf["Load Configuration Files"]
    LoadConf --> FindTests["Find Test Suites"]
    
    FindTests --> TestPaths{Paths Specified?}
    TestPaths -->|Yes| CheckPath["Check Each Path"]
    TestPaths -->|No| GetFromConf["Get Paths from Config"]
    
    GetFromConf --> CheckPath
    CheckPath --> IsDir{Is Directory?}
    IsDir -->|Yes| FindPattern["Find Files Matching Pattern"]
    IsDir -->|No| AddFile["Add File Directly"]
    
    FindPattern --> WildcardSpec{Using Wildcards?}
    WildcardSpec -->|Yes| MatchWild["testsuite_<wildcard>.py"]
    WildcardSpec -->|No| MatchType["testsuite_<type>_*.py"]
    
    MatchWild --> AddSuites["Add Matching Suites"]
    MatchType --> TypeAll{Type='all'?}
    TypeAll -->|Yes| MatchAll["testsuite_*.py"]
    TypeAll -->|No| MatchSpecific["testsuite_<type>_*.py"]
    
    MatchAll --> AddSuites
    MatchSpecific --> AddSuites
    AddFile --> AddSuites
    
    AddSuites --> NameFilter{Test Names Specified?}
    NameFilter -->|Yes| PruneTests["Keep Only Named Tests"]
    NameFilter -->|No| AllTests["Keep All Tests"]
    
    PruneTests --> RunTests["Run Tests"]
    AllTests --> RunTests
```

Sources: [src/sst/core/testingframework/test_engine.py:462-498]()

### Test Execution

Tests can be run in two modes:

1. **Sequential mode**: Tests run one after another (default)
2. **Concurrent mode**: Tests run in parallel with multiple threads using the `-c` option

The execution process includes:

1. Setup phase: Initializing test environment and preparing output directories
2. Discovery phase: Finding test suites based on patterns and paths
3. Execution phase: Running the tests and collecting results
4. Reporting phase: Generating console output and JUnit XML reports

Sources: [src/sst/core/testingframework/test_engine_unittest.py:546-744](), [src/sst/core/testingframework/test_engine.py:142-193]()

## Development Process

### Contributing Code

The SST-Core project follows a structured development process managed through GitHub. The general workflow for contributing code is:

```mermaid
flowchart TD
    Fork["Fork SST-Core Repository"] --> Clone["Clone Fork Locally"]
    Clone --> SetupRemote["Setup Official Remote"]
    SetupRemote --> CreateBranch["Create Feature Branch"]
    CreateBranch --> Develop["Make Code Changes"]
    Develop --> FormatCheck["Run Formatting Check"]
    FormatCheck --> Test["Run Tests Locally"]
    Test --> Push["Push to Fork"]
    Push --> PR["Create Pull Request to devel"]
    PR --> AutoTest["AutoTester Runs"]
    AutoTest --> Review["SST Team Reviews"]
    Review --> |"Approved"| Merge["Merged to devel"]
    Merge --> Nightly["Nightly Testing"]
    Nightly --> |"Pass"| MasterMerge["Merged to master"]
```

Sources: [CONTRIBUTING.md:1-188]()

### Code Formatting Standards

SST-Core uses a strict code formatting standard, enforced by clang-format:

- Code must adhere to the style specified in the `.clang-format` file
- PRs are automatically checked for formatting compliance
- A script `clang-format-test.sh` is provided to check and fix formatting
- PRs will not proceed with testing until formatting checks pass

Sources: [CONTRIBUTING.md:28-30](), [scripts/format-diff:1-74]()

### Testing Requirements

When submitting code changes:

1. **Bug fixes**:
   - Create a "Bug Report" issue describing the bug
   - Create a branch from `devel` with the fix
   - Submit a PR targeting the `devel` branch

2. **New features**:
   - Open a "Feature Request" issue at least two weeks before PR submission
   - Apply the "In Process" label when development starts
   - Implement the feature with proper testing
   - Submit a PR targeting the `devel` branch with reference to the issue

3. **Testing requirements**:
   - All PRs must include tests for new functionality
   - Tests must pass in both serial and parallel configurations
   - Tests should be comprehensive and validate the feature's behavior

Sources: [CONTRIBUTING.md:138-169](), [CONTRIBUTING.md:29-33]()

### Automated Testing

SST uses a multi-stage testing approach:

1. **PR Testing**: The AutoTester automatically runs tests when a PR is approved
2. **Nightly Testing**: Full regression testing across all supported platforms
3. **Continuous Integration**: Tests run on various OS configurations

Pull requests follow a rigorous testing process before being merged:

1. PR marked with "AT: PRE-TEST INSPECTED" tag
2. AutoTester builds and tests across multiple platforms
3. If tests pass, PR is manually merged by SST-Core team
4. Nightly testing validates the `devel` branch
5. Successful nightly tests trigger automatic merge to `master`

Sources: [CONTRIBUTING.md:173-188]()

## Advanced Testing Features

### Test Scenarios

The testing framework supports "scenarios" that can be used to conditionally skip tests:

```python
from sst_unittest import SSTTestCase
from sst_unittest_support import skip_on_scenario

class ScenarioTestCase(SSTTestCase):
    @skip_on_scenario("fast_test", "Skipped in fast test mode")
    def test_long_simulation(self):
        # A long-running test that will be skipped when the "fast_test" scenario is active
        pass
```

To activate scenarios, use the `-s` or `--scenarios` option:

```
sst-test-core -s fast_test
```

Sources: [src/sst/core/testingframework/sst_unittest_support.py:380-391]()

### Configuration-Aware Testing

Tests can query the build configuration to adapt their behavior:

```python
from sst_unittest import SSTTestCase
from sst_unittest_support import sst_core_config_include_file_get_value

class ConfigAwareTest(SSTTestCase):
    def test_feature(self):
        # Check if a feature was enabled in the build
        have_feature = sst_core_config_include_file_get_value("HAVE_FEATURE", bool, False)
        if not have_feature:
            self.skipTest("Feature not enabled in build")
        
        # Test the feature
        # ...
```

Sources: [src/sst/core/testingframework/sst_unittest_support.py:483-507]()

### Output Handling

The testing framework handles different types of output:

- Console output with different verbosity levels
- JUnit XML reports for CI integration
- Failure logs for debugging
- Per-rank output merging for parallel tests

JUnit reports are automatically generated in the XML output directory and can be integrated with CI systems:

```
<testsuites name="SST TESTING FRAMEWORKS" disabled="0" errors="0" failures="0" tests="42" time="123.45">
  <testsuite name="test_core_basic" tests="10" failures="0" errors="0" skipped="0" time="45.67">
    <testcase classname="test_core_basic.BasicTest" name="test_simulation" time="12.34"/>
    <!-- More test cases -->
  </testsuite>
  <!-- More test suites -->
</testsuites>
```

Sources: [src/sst/core/testingframework/test_engine_junit.py:55-101](), [src/sst/core/testingframework/test_engine_unittest.py:258-437]()

## Conclusion

The SST testing framework provides a robust environment for developing and testing SST-Core components. By following the established development process and utilizing the testing tools, contributors can ensure high-quality contributions that maintain the stability and reliability of the SST simulation environment.

For more details on specific testing subsystems, refer to:
- [Testing Framework](#5.1) for detailed information on the testing framework
- [Contributing to SST-Core](#5.2) for more information on the contribution process
- [Element Library Interface (ELI)](#5.3) for guides on developing components

---

