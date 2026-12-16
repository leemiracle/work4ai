<!-- source: DeepWiki mcp.deepwiki.com · repo mrexodia/dumpulator · page 5 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)
- [tests/DumpulatorTests/README.md](tests/DumpulatorTests/README.md)
- [tests/run-tests.py](tests/run-tests.py)

</details>



This page provides comprehensive information for contributors who want to develop Dumpulator or run its tests. It covers setting up a development environment, understanding the testing framework, and working with the CI/CD pipeline. For information about using Dumpulator as a library, see [Usage Guide](#4).

## Development Environment Setup

### Prerequisites

To develop Dumpulator, you'll need the following tools and dependencies:

- Python 3.9 or higher
- Development packages specified in `setup.cfg`:
  - unicorn ~=2.0.0
  - pefile >=2021.9.3
  - capstone ~=4.0.2
  - libclang ~=15.0.0 (for development only)
- Visual Studio (for building test DLLs on Windows)

### Building from Source

To set up a development environment:

```bash
# Clone the repository
git clone https://github.com/mrexodia/dumpulator
cd dumpulator

# Install in development mode with all dependencies
python setup.py develop
```

This will install all required dependencies including development dependencies through the custom implementation in `setup.py`.

Sources: [setup.cfg:19-31](), [setup.py:26-41]()

## Testing Framework

The Dumpulator project uses a custom testing framework designed to exercise both the Python API and the emulation capabilities of the library. Tests are primarily implemented as DLLs that export test functions that can be executed within the emulated environment.

### Test Architecture

```mermaid
flowchart TD
    subgraph "Test System"
        TestRunner["run-tests.py"]
        TestEnvironments["Environment Classes"]
        TestDLLs["Test DLLs (x86/x64)"]
        HarnessDumps["Harness Dumps (x86/x64)"]
        
        TestRunner --> TestEnvironments
        TestRunner --> TestDLLs
        TestRunner --> HarnessDumps
        
        TestRunner -- "1. Load" --> HarnessDumps
        TestRunner -- "2. Create" --> DumpulatorInstance["Dumpulator Instance"]
        TestRunner -- "3. Map" --> TestDLLs
        TestRunner -- "4. Setup Environment" --> TestEnvironments
        TestRunner -- "5. Execute Test" --> DumpulatorInstance
        TestRunner -- "6. Report Results" --> Results
    end
```

Sources: [tests/run-tests.py:64-72]()

### Test Components

The testing system consists of several key components:

1. **Test DLLs**: Compiled C/C++ DLLs that contain test functions
   - `Tests_x64.dll` for 64-bit tests
   - `Tests_x86.dll` for 32-bit tests

2. **Harness Dumps**: Minidump files used as the execution environment
   - `HarnessMinimal_x64.dmp` for 64-bit tests
   - `HarnessMinimal_x86.dmp` for 32-bit tests

3. **Test Environments**: Python classes that set up the emulation environment
   - Base `TestEnvironment` class
   - Specialized environments (e.g., `HandleEnvironment`)

4. **Test Runner**: The `run-tests.py` script that orchestrates test execution

#### Test Discovery and Collection

Tests are discovered automatically by inspecting the exports from the test DLLs. The naming convention for tests follows a pattern:

```
<Prefix>_<description>Test
```

Where `<Prefix>` determines which test environment to use (e.g., "Handle" for using `HandleEnvironment`).

```mermaid
classDiagram
    class TestEnvironment {
        +setup(Dumpulator dp)
    }
    
    class HandleEnvironment {
        +setup(Dumpulator dp)
    }
    
    class MemoryEnvironment {
        +setup(Dumpulator dp)
    }
    
    TestEnvironment <|-- HandleEnvironment
    TestEnvironment <|-- MemoryEnvironment
    
    class run_tests.py {
        +collect_environments()
        +collect_tests(dll_data)
        +run_tests(dll_path, harness_dump, filter)
        +print_results(result_name, results)
    }
    
    run_tests.py --> TestEnvironment : instantiates
```

Sources: [tests/run-tests.py:15-33](), [tests/run-tests.py:35-46]()

### Running Tests

The test runner supports various options for running tests:

```bash
# Run all tests
python tests/run-tests.py

# Run only x64 tests
python tests/run-tests.py --arch x64

# Run tests with a specific prefix
python tests/run-tests.py --prefix Handle

# Run specific tests
python tests/run-tests.py --tests Handle_CreateFileTest

# List all available tests
python tests/run-tests.py --list
```

Sources: [tests/run-tests.py:137-211]()

### Adding New Tests

To add a new test:

1. Create a new C/C++ file in the `DumpulatorTests/Tests` project
2. Implement a test function with the signature:
   ```cpp
   bool <Prefix>_<description>Test();
   ```
3. The test should return `true` for success and `false` for failure

If your test requires a custom environment:

1. Define a new environment class in `run-tests.py`:
   ```python
   class <Prefix>Environment(TestEnvironment):
       def setup(self, dp: Dumpulator):
           # Setup code here
           pass
   ```

Sources: [tests/DumpulatorTests/README.md:15-24]()

## CI/CD Pipeline

Dumpulator uses GitHub Actions for continuous integration and deployment. The CI/CD pipeline ensures all tests pass on each commit and handles automatic releases to PyPI when tags are pushed.

### Build and Test Workflow

```mermaid
flowchart TD
    Push["Push or Pull Request"] --> CI["GitHub Actions CI Job"]
    
    subgraph "CI Process"
        Setup["Setup Python Environment"] --> BuildStep["Build Dumpulator"]
        BuildStep --> BuildTests["Build Test DLLs"]
        BuildTests --> DownloadDumps["Download Test Dumps"]
        DownloadDumps --> RunTests["Run All Tests"]
    end
    
    CI --> Setup
    RunTests --> Result["Pass/Fail"]
    
    Tag["Tag Push (v*)"] --> PublishJob["Publish Job"]
    
    subgraph "Publish Process"
        SetupPublish["Setup Environment"] --> Package["Build Package"]
        Package --> PyPI["Publish to PyPI"]
        PyPI --> GitHubRelease["Create GitHub Release"]
    end
    
    PublishJob --> SetupPublish
```

The build workflow runs on Windows 2019 and performs the following steps:

1. Sets up a Python 3.9 environment
2. Builds Dumpulator in development mode
3. Sets up MSBuild for compiling test DLLs
4. Builds the test DLLs for x86 and x64
5. Downloads test minidump files
6. Runs multiple test scenarios:
   - StringEncryptionFun tests (x86 and x64)
   - DumpulatorTests
   - ExceptionTest (x86 and x64)

Sources: [.github/workflows/build.yml:1-83]()

### Release Process

When a tag with a version number (e.g., `v1.0.0`) is pushed to the repository, the CI pipeline automatically:

1. Creates a source distribution package
2. Publishes the package to PyPI
3. Creates a GitHub release with automatically generated release notes

The version number is automatically extracted from the tag name and injected into `setup.cfg` during the build process.

Sources: [.github/workflows/build.yml:85-112](), [setup.py:11-25]()

## Building Test DLLs

The test DLLs need to be compiled using Visual Studio:

```bash
# Using MSBuild directly
msbuild /p:Configuration=Release /p:Platform=Win32 tests\DumpulatorTests\DumpulatorTests.sln
msbuild /p:Configuration=Release /p:Platform=x64 tests\DumpulatorTests\DumpulatorTests.sln

# Or through the test runner (Windows only)
python tests/run-tests.py  # Will build the DLLs if not found
```

The test runner can automatically detect Visual Studio installations using `vswhere.exe` and build the test DLLs if they're not already present.

Sources: [tests/run-tests.py:92-135](), [.github/workflows/build.yml:39-43]()

## Creating Minidump Test Files

To create new minidump test files for use with the test harness:

1. Start a clean Windows environment
2. Load the test executable in x64dbg
3. Install and enable the DisableParallelLoader plugin
4. Use the `dbh` command to hide the debugger from the PEB
5. Run to the entry point
6. Use the `minidump` command to create the dump file

Sources: [tests/DumpulatorTests/README.md:1-14]()

---

