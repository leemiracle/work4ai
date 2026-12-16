<!-- source: DeepWiki mcp.deepwiki.com · repo mandiant/Ghidrathon · page 6 Development and Testing · fetched 2026-11-16 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [data/python/tests/runall.py](data/python/tests/runall.py)
- [data/python/tests/test_pythonenv.py](data/python/tests/test_pythonenv.py)

</details>



This document covers the development and testing infrastructure for Ghidrathon, including the continuous integration pipeline, test execution framework, and quality assurance processes. This page focuses on the technical implementation of testing and development workflows.

For specific information about the testing framework implementation, see [Testing Framework](#6.1). For Python environment compatibility testing, see [Python Environment Testing](#6.2). For contributor guidelines and code standards, see [Contributing Guidelines](#6.3).

## CI/CD Pipeline Architecture

Ghidrathon uses GitHub Actions for continuous integration, with a comprehensive pipeline that validates code quality and functionality across multiple platforms and configurations.

### Continuous Integration Workflow

```mermaid
graph TD
    subgraph "GitHub Actions Workflow"
        trigger["Push/PR to main branch"]
        code_style["code_style job"]
        tests["tests job"]
    end
    
    subgraph "Code Quality Checks"
        isort["isort --profile black"]
        black["black -l 120 --check"]
        java_format["google-java-format"]
    end
    
    subgraph "Test Matrix"
        ghidra_versions["Ghidra 10.3.2 / 11.0"]
        python_versions["Python 3.8 / 3.12"] 
        os_matrix["ubuntu-latest, windows-latest, macos-latest"]
        jep_version["jep-4.2.0.jar"]
    end
    
    subgraph "Test Execution Steps"
        setup["Setup Java 17 + Gradle 7.3"]
        deps["Download Ghidra + Jep dependencies"]
        build["gradle -PGHIDRA_INSTALL_DIR"]
        install["Install Ghidrathon extension"]
        configure["ghidrathon_configure.py"]
        headless["analyzeHeadless with PostScript"]
    end
    
    subgraph "Test Validation"
        runall_py["runall.py test suite"]
        hello_py["hello.py integration test"]
        exit_code["Check exit code 0"]
        file_check["Verify hello.txt exists"]
    end
    
    trigger --> code_style
    code_style --> isort
    code_style --> black  
    code_style --> java_format
    code_style --> tests
    
    tests --> ghidra_versions
    tests --> python_versions
    tests --> os_matrix
    tests --> jep_version
    
    tests --> setup
    setup --> deps
    deps --> build
    build --> install
    install --> configure
    configure --> headless
    headless --> runall_py
    headless --> hello_py
    runall_py --> exit_code
    hello_py --> file_check
```

The CI pipeline implements a two-phase approach where code quality must pass before tests execute. The `code_style` job runs linting tools, while the `tests` job validates functionality across a comprehensive matrix of environments.

**Sources:** [.github/workflows/tests.yml:1-134]()

### Test Matrix Configuration

Ghidrathon tests against multiple configurations to ensure broad compatibility:

| Component | Versions/Platforms |
|-----------|-------------------|
| **Ghidra** | 10.3.2, 11.0 |
| **Python** | 3.8, 3.12 |
| **Operating Systems** | Ubuntu Latest, Windows Latest, macOS Latest |
| **Java** | 17 (Temurin) |
| **Gradle** | 7.3 |
| **Jep** | 4.2.0 |

The matrix generates 12 test combinations (2 Ghidra × 2 Python × 3 OS), with each configuration testing both scenarios where `GHIDRATHON_SAVE_PATH` environment variable is set and unset.

**Sources:** [.github/workflows/tests.yml:46-56]()

## Test Execution Framework

### Headless Test Execution

```mermaid
graph LR
    subgraph "Test Orchestration"
        analyzeHeadless["analyzeHeadless command"]
        import_binary["Import demangler_gnu_v2_24"]
        post_scripts["PostScript execution"]
    end
    
    subgraph "Python Test Scripts"
        hello_py["hello.py integration test"]
        runall_py["runall.py test runner"]
    end
    
    subgraph "Test Discovery and Execution"
        unittest_loader["unittest.TestLoader()"]
        test_discovery["loader.discover() pattern='test_*.py'"]
        test_runner["unittest.TextTestRunner"]
        test_results["wasSuccessful() exit code"]
    end
    
    subgraph "Test Modules"
        test_pythonenv["test_pythonenv.py"]
        test_other["test_*.py modules"]
    end
    
    analyzeHeadless --> import_binary
    import_binary --> post_scripts
    post_scripts --> hello_py
    post_scripts --> runall_py
    
    runall_py --> unittest_loader
    unittest_loader --> test_discovery
    test_discovery --> test_pythonenv
    test_discovery --> test_other
    test_pythonenv --> test_runner
    test_other --> test_runner
    test_runner --> test_results
```

Tests execute within Ghidra's headless analysis mode using the `analyzeHeadless` command. The framework imports a binary file and executes Python scripts via the `-PostScript` parameter.

**Sources:** [.github/workflows/tests.yml:114-129](), [data/python/tests/runall.py:22-32]()

### Test Runner Implementation

The `runall.py` script serves as the primary test harness, implementing a lightweight unittest-based framework:

```python
# Key components from runall.py
loader = unittest.TestLoader()
directory = str(pathlib.Path(__file__).resolve().parent)
suite = loader.discover(directory, pattern="test_*.py")
return 0 if unittest.TextTestRunner(verbosity=2, failfast=True).run(suite).wasSuccessful() else -1
```

The test runner uses Python's `unittest.TestLoader.discover()` method to automatically find and execute all test modules matching the `test_*.py` pattern. The `failfast=True` parameter ensures immediate termination on first failure.

**Sources:** [data/python/tests/runall.py:23-28]()

## Development Workflow

### Build and Installation Process

```mermaid
graph TD
    subgraph "Development Dependencies"
        java17["Java 17+ (Temurin)"]
        gradle73["Gradle 7.3"]
        python_reqs["requirements.txt dependencies"]
        ghidra_install["GHIDRA_INSTALL_DIR"]
    end
    
    subgraph "Build Process"
        gradle_build["gradle -PGHIDRA_INSTALL_DIR=path"]
        dist_creation["Generate dist/ directory"]
        zip_extension["Create Ghidrathon.zip"]
    end
    
    subgraph "Installation Steps"
        unzip_extension["Extract to Ghidra/Extensions/"]
        configure_script["python ghidrathon_configure.py"]
        save_file["Generate ghidrathon.save"]
    end
    
    subgraph "Test Configuration"
        env_unset["Test without GHIDRATHON_SAVE_PATH"]
        env_set["Test with GHIDRATHON_SAVE_PATH"]
        validation["Validate test results"]
    end
    
    java17 --> gradle_build
    gradle73 --> gradle_build
    python_reqs --> gradle_build
    ghidra_install --> gradle_build
    
    gradle_build --> dist_creation
    dist_creation --> zip_extension
    zip_extension --> unzip_extension
    unzip_extension --> configure_script
    configure_script --> save_file
    
    save_file --> env_unset
    save_file --> env_set
    env_unset --> validation
    env_set --> validation
```

**Sources:** [.github/workflows/tests.yml:96-108](), [.github/workflows/tests.yml:110-133]()

### Code Quality Standards

The development workflow enforces strict code quality standards through automated linting:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| **isort** | Python import sorting | `--profile black --length-sort --line-width 120` |
| **black** | Python code formatting | `-l 120 --check` |
| **google-java-format** | Java code formatting | `--dry-run --set-exit-if-changed` |

All code must pass these quality checks before tests execute. The tools use consistent line width limits (120 characters) and integrate with common development environments.

**Sources:** [.github/workflows/tests.yml:25-37]()

## Multi-Platform Testing

### Platform-Specific Configurations

Each operating system requires specific handling for dependency downloads and path management:

```mermaid
graph TB
    subgraph "Platform Handling"
        linux["ubuntu-latest"]
        windows["windows-latest"] 
        macos["macos-latest"]
    end
    
    subgraph "Download Methods"
        wget_unix["wget for Linux/macOS"]
        powershell_win["PowerShell for Windows"]
    end
    
    subgraph "Path Configurations"
        tmp_unix["GHIDRATHON_SAVE_PATH: /tmp/"]
        tmp_win["GHIDRATHON_SAVE_PATH: C:\\Temp\\"]
    end
    
    subgraph "Archive Handling"
        unzip_unix["unzip command"]
        tar_win["tar -xf for Windows"]
    end
    
    linux --> wget_unix
    macos --> wget_unix
    windows --> powershell_win
    
    linux --> tmp_unix
    macos --> tmp_unix
    windows --> tmp_win
    
    wget_unix --> unzip_unix
    powershell_win --> tar_win
```

The CI system accommodates platform differences in command availability, path separators, and archive extraction tools. Windows uses PowerShell commands (`Invoke-WebRequest`, `tar -xf`) while Unix-like systems use traditional tools (`wget`, `unzip`).

**Sources:** [.github/workflows/tests.yml:80-107]()

### Test Validation Logic

Test success validation occurs through multiple checks:

1. **Exit Code Validation**: Searches log output for `'runall.py called exit with code 0'`
2. **File System Validation**: Verifies `hello.txt` file creation
3. **Python Environment Validation**: Tests module imports and functionality

The validation logic uses Python inline scripts to parse log files and check file system state, ensuring robust test result verification across all platforms.

**Sources:** [.github/workflows/tests.yml:115-133]()

---

