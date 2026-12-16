<!-- source: DeepWiki mcp.deepwiki.com · repo osquery/osquery · page 9 Development · fetched 2026-11-19 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/cleanup_ec2_runners.yml](.github/workflows/cleanup_ec2_runners.yml)
- [.github/workflows/cve_scan_runner.yml](.github/workflows/cve_scan_runner.yml)
- [.github/workflows/hosted_runners.yml](.github/workflows/hosted_runners.yml)
- [.github/workflows/self_hosted_runners.yml](.github/workflows/self_hosted_runners.yml)
- [docs/wiki/development/cve-scan.md](docs/wiki/development/cve-scan.md)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-c-common/windows/aarch64/include/aws/common/config.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/SDKConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h](libraries/cmake/source/aws-sdk-cpp/config/aws-cpp-sdk-core/windows/aarch64/aws/core/VersionConfig.h)
- [libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h](libraries/cmake/source/aws-sdk-cpp/config/aws-crt-cpp/windows/aarch64/aws/crt/Config.h)
- [osquery/process/posix/process.cpp](osquery/process/posix/process.cpp)
- [osquery/process/windows/process.cpp](osquery/process/windows/process.cpp)
- [tools/analysis/profile.py](tools/analysis/profile.py)
- [tools/ci/scripts/cve/osquery/__init__.py](tools/ci/scripts/cve/osquery/__init__.py)
- [tools/ci/scripts/cve/osquery/github_api.py](tools/ci/scripts/cve/osquery/github_api.py)
- [tools/ci/scripts/cve/osquery/manifest_api.py](tools/ci/scripts/cve/osquery/manifest_api.py)
- [tools/ci/scripts/cve/requirements.txt](tools/ci/scripts/cve/requirements.txt)
- [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](tools/ci/scripts/cve/third_party_libraries_cves_scanner.py)
- [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](tools/ci/scripts/cve/validate_manifest_libraries_versions.py)
- [tools/ci/scripts/macos/package_tests.sh](tools/ci/scripts/macos/package_tests.sh)
- [tools/tests/CMakeLists.txt](tools/tests/CMakeLists.txt)
- [tools/tests/test_additional.py](tools/tests/test_additional.py)
- [tools/tests/test_base.py](tools/tests/test_base.py)
- [tools/tests/test_example_queries.py](tools/tests/test_example_queries.py)
- [tools/tests/test_extensions.py](tools/tests/test_extensions.py)
- [tools/tests/test_osqueryd.py](tools/tests/test_osqueryd.py)
- [tools/tests/test_osqueryi.py](tools/tests/test_osqueryi.py)
- [tools/tests/test_release.py](tools/tests/test_release.py)
- [tools/tests/test_windows_service.py](tools/tests/test_windows_service.py)
- [tools/tests/utils.py](tools/tests/utils.py)

</details>



This page provides an overview of the tools, frameworks, and best practices for developing osquery. It covers the testing framework, continuous integration/continuous deployment (CI/CD) system, and security vulnerability scanning. For information about building osquery from source, see [Building and Deploying](#8).

## Development Environment

Setting up a proper development environment is the first step to contributing to osquery. The project uses a variety of tools for testing, building, and analyzing code.

### Prerequisites

The following tools are required for osquery development:

| Platform | Tools |
|----------|-------|
| All | Git, CMake (3.21.4+), Python (3.7+) |
| Linux | GCC (10+) or Clang (11+), ccache |
| macOS | Xcode Command Line Tools, ccache |
| Windows | Visual Studio 2019+, Windows SDK |

### Key Python Packages

For testing and development tasks, the following Python packages are required:

```
pexpect==3.3
psutil
timeout_decorator
six
thrift==0.11.0
```

Sources: [tools/tests/test_base.py:77-91](), [tools/tests/requirements.txt]()

## Testing Framework

The testing framework in osquery consists of both C++ unit tests and Python integration tests. The Python test framework is particularly extensive and provides infrastructure for testing the osquery daemon and shell.

```mermaid
graph TD
    subgraph "Python Testing Framework"
        Tester["Tester Class"] --> SequentialTestLoader["Sequential Test Loader"]
        Tester --> SelectedTestLoader["Selected Test Loader"]
        
        SequentialTestLoader --> unittest["Python unittest"]
        SelectedTestLoader --> unittest
        
        subprocess["subprocess"] --> ProcRunner["ProcRunner Class"]
        
        ProcRunner --> OsqueryWrapper["OsqueryWrapper"]
        ProcRunner --> ProcessGenerator["ProcessGenerator"]

        EXClient["EXClient"] --> Thrift["Thrift Communication"]
        
        ProcessGenerator --> QueryTester["QueryTester"]
        ProcessGenerator --> DaemonTests["Daemon Tests"]
        ProcessGenerator --> ExtensionTests["Extension Tests"]
    end

    subgraph "Test Types"
        unitTests["C++ Unit Tests"] 
        integrationTests["Python Integration Tests"]
        
        integrationTests --> DaemonTests
        integrationTests --> ShellTests["Shell Tests"]
        integrationTests --> ExtensionTests
    end
```

Sources: [tools/tests/test_base.py](), [tools/tests/test_osqueryd.py](), [tools/tests/test_osqueryi.py](), [tools/tests/test_extensions.py]()

### Test Execution Flow

The main entry point for running tests is through the `Tester` class, which handles parsing command-line arguments and executing the selected tests.

```mermaid
sequenceDiagram
    participant User
    participant Tester as "Tester Class"
    participant TestLoader as "Test Loader"
    participant TestCase as "Test Cases"
    participant OsqueryWrapper as "OsqueryWrapper"
    participant Osqueryd as "osqueryd Process"
    
    User->>Tester: Execute test script
    Tester->>Tester: Parse arguments
    Tester->>TestLoader: Load test cases
    
    alt Selected specific tests
        TestLoader->>TestLoader: Load selected tests
    else Run all tests
        TestLoader->>TestLoader: Load all tests sequentially
    end
    
    TestLoader->>TestCase: Initialize test cases
    TestCase->>OsqueryWrapper: Create osquery process
    OsqueryWrapper->>Osqueryd: Spawn process
    Osqueryd-->>OsqueryWrapper: Return handle
    
    TestCase->>Osqueryd: Execute test operations
    Osqueryd-->>TestCase: Return results
    
    TestCase->>TestCase: Assert expectations
    TestCase-->>Tester: Report test results
    Tester-->>User: Display test summary
```

Sources: [tools/tests/test_base.py:576-638]()

### Key Testing Classes

| Class | Purpose |
|-------|---------|
| `Tester` | Main entry point for test execution |
| `OsqueryWrapper` | Wrapper for the osquery interactive shell |
| `ProcRunner` | Helper for running subprocess operations |
| `ProcessGenerator` | Base class for testing with osquery processes |
| `EXClient` | Client for Thrift extension communication |
| `QueryTester` | Testing class for running SQL queries |

Sources: [tools/tests/test_base.py:158-176](), [tools/tests/test_base.py:225-317](), [tools/tests/test_base.py:456-518](), [tools/tests/test_base.py:661-694]()

### Writing Integration Tests

Integration tests typically extend one of the base classes provided by the framework:

1. `ProcessGenerator`: For tests that need to spawn osquery processes
2. `QueryTester`: For tests that execute SQL queries against osquery

Example test class structure:

```python
class ExampleTests(test_base.ProcessGenerator, unittest.TestCase):
    def setUp(self):
        super().setUp()
        # Initialize test environment
        
    def test_example_feature(self):
        # Run osquery daemon with specific flags
        daemon = self._run_daemon({"disable_watchdog": True})
        self.assertTrue(daemon.isAlive())
        
        # Execute test logic
        
        # Clean up
        daemon.kill()
        
    def tearDown(self):
        # Clean up resources
        super().tearDown()
```

Sources: [tools/tests/test_osqueryd.py:22-166](), [tools/tests/test_extensions.py:27-282]()

## CI/CD System

Osquery uses GitHub Actions for continuous integration and deployment across multiple platforms. The CI/CD system automates build, test, and package creation for each supported platform.

### CI/CD Workflow Architecture

```mermaid
graph TD
    subgraph "Triggers"
        PR["Pull Request"] --> Workflow
        Push["Push to main/master"] --> Workflow
        Schedule["Daily Schedule"] --> Workflow
    end
    
    subgraph "Workflow"
        Workflow["GitHub Actions Workflow"]
        Workflow --> CodeCheck["Code Style Check"]
        Workflow --> LibrariesCheck["Libraries Manifest Check"]
        
        CodeCheck --> Build
        LibrariesCheck --> Build
        
        Build["Build Jobs"]
        Build --> LinuxBuild["Linux Build"]
        Build --> MacOSBuild["macOS Build"]
        Build --> WindowsBuild["Windows Build"]
        
        LinuxBuild --> LinuxTest["Linux Test"]
        MacOSBuild --> MacOSTest["macOS Test"]
        WindowsBuild --> WindowsTest["Windows Test"]
        
        LinuxTest --> LinuxPackage["Linux Package"]
        MacOSTest --> MacOSPackage["macOS Package"]
        WindowsTest --> WindowsPackage["Windows Package"]
    end
    
    subgraph "Artifacts"
        LinuxPackage --> DEBPackage["DEB Package"]
        LinuxPackage --> RPMPackage["RPM Package"]
        LinuxPackage --> TGZPackage["TGZ Package"]
        
        MacOSPackage --> PKGPackage["PKG Package"]
        MacOSPackage --> MacTGZPackage["macOS TGZ Package"]
        
        WindowsPackage --> MSIPackage["MSI Package"]
        WindowsPackage --> WindowsZIPPackage["Windows ZIP Package"]
    end
```

Sources: [.github/workflows/hosted_runners.yml](), [.github/workflows/self_hosted_runners.yml]()

### Build Matrix Configuration

The CI system builds osquery with multiple configurations across supported platforms:

| Platform | Architectures | Build Types |
|----------|---------------|-------------|
| Linux    | x86_64, aarch64 | Release, RelWithDebInfo, Debug |
| macOS    | x86_64, arm64 | Release, Debug |
| Windows  | x64, arm64 | Release |

Sources: [.github/workflows/hosted_runners.yml:253-256](), [.github/workflows/hosted_runners.yml:540-542](), [.github/workflows/hosted_runners.yml:970-971](), [.github/workflows/self_hosted_runners.yml:193-200]()

### Build and Test Flow

```mermaid
flowchart TD
    Start["Code Change"] --> CodeCheck["Code Style Check"]
    Start --> ManifestCheck["Library Manifest Check"]
    
    CodeCheck --> BuildCheck{Checks Passed?}
    ManifestCheck --> BuildCheck
    
    BuildCheck -->|No| FailBuild["Build Failed"]
    BuildCheck -->|Yes| ParallelBuilds["Start Parallel Builds"]
    
    ParallelBuilds --> LinuxBuild["Linux Build"]
    ParallelBuilds --> MacOSBuild["macOS Build"]
    ParallelBuilds --> WindowsBuild["Windows Build"]
    
    LinuxBuild --> LinuxTest["Run Linux Tests"]
    MacOSBuild --> MacOSTest["Run macOS Tests"]
    WindowsBuild --> WindowsTest["Run Windows Tests"]
    
    LinuxTest --> LinuxTestPass{Tests Passed?}
    MacOSTest --> MacOSTestPass{Tests Passed?}
    WindowsTest --> WindowsTestPass{Tests Passed?}
    
    LinuxTestPass -->|No| FailBuild
    MacOSTestPass -->|No| FailBuild
    WindowsTestPass -->|No| FailBuild
    
    LinuxTestPass -->|Yes| LinuxPackage["Create Linux Packages"]
    MacOSTestPass -->|Yes| MacOSPackage["Create macOS Packages"]
    WindowsTestPass -->|Yes| WindowsPackage["Create Windows Packages"]
    
    LinuxPackage --> UploadArtifacts["Upload Artifacts"]
    MacOSPackage --> UploadArtifacts
    WindowsPackage --> UploadArtifacts
```

Sources: [.github/workflows/hosted_runners.yml:40-67](), [.github/workflows/hosted_runners.yml:250-525](), [.github/workflows/hosted_runners.yml:530-792](), [.github/workflows/hosted_runners.yml:960-1566]()

## CVE Scanning

Osquery uses an automated system to scan for CVEs (Common Vulnerabilities and Exposures) in its third-party dependencies. This process helps maintain security by identifying and addressing vulnerabilities.

### CVE Scanning Architecture

```mermaid
graph TD
    subgraph "CVE Scanning System"
        Scanner["CVE Scanner"]
        Manifest["Third-Party Libraries Manifest"]
        Validator["Manifest Validator"]
        NIST["NIST NVD API"]
        GitHub["GitHub API"]
        
        Scanner --> Manifest
        Scanner --> NIST
        Scanner --> GitHub
        
        Validator --> Manifest
        Validator --> GitRepo["Git Repository"]
    end
    
    subgraph "Workflow"
        DailyTrigger["Daily Schedule"] --> RunScanner["Run CVE Scanner"]
        PRTrigger["Pull Request"] --> RunValidator["Run Manifest Validator"]
        
        RunScanner --> FindVulnerabilities["Find Vulnerabilities"]
        FindVulnerabilities --> CreateIssues["Create GitHub Issues"]
        
        RunValidator --> ValidateFormat["Validate Manifest Format"]
        RunValidator --> ValidateVersions["Validate Library Versions"]
    end
```

Sources: [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py](), [tools/ci/scripts/cve/validate_manifest_libraries_versions.py](), [.github/workflows/cve_scan_runner.yml]()

### CVE Scanning Process

The CVE scanning process uses a manifest file that contains metadata about third-party libraries. It validates this manifest against the current state of the repository and scans for vulnerabilities.

1. **Manifest Validation**: Ensures that the manifest format is correct and that library versions match what's in the repository.
2. **Vulnerability Scanning**: Uses the NIST National Vulnerability Database (NVD) API to find vulnerabilities in the libraries.
3. **Issue Creation**: Creates GitHub issues for found vulnerabilities with appropriate labels.

Sources: [tools/ci/scripts/cve/validate_manifest_libraries_versions.py:28-87](), [tools/ci/scripts/cve/third_party_libraries_cves_scanner.py:40-107](), [docs/wiki/development/cve-scan.md]()

### Library Manifest Structure

The library manifest (`libraries/third_party_libraries_manifest.json`) contains metadata for each third-party library:

| Field | Description |
|-------|-------------|
| `product` | Library product name (as used in CPE) |
| `vendor` | Library vendor name (as used in CPE) |
| `version` | Library version |
| `commit` | Git commit hash for the library |
| `ignored-cves` | List of CVE IDs to ignore |

Sources: [tools/ci/scripts/cve/validate_manifest_libraries_versions.py:51-89](), [docs/wiki/development/cve-scan.md:14-21]()

## Profiling and Analysis

Osquery includes tools for profiling and analyzing performance to help developers identify bottlenecks and optimize code.

### Profile Tool Architecture

```mermaid
graph TD
    subgraph "Profile Tool"
        ProfileScript["profile.py"]
        RunQuery["Run Query"]
        MeasurePerformance["Measure Performance"]
        GenerateReport["Generate Report"]
        
        ProfileScript --> RunQuery
        RunQuery --> MeasurePerformance
        MeasurePerformance --> GenerateReport
        
        ProfileScript --> LeakCheck["Check Memory Leaks"]
        LeakCheck --> Valgrind["Valgrind (Linux)"]
        LeakCheck --> Leaks["leaks (macOS)"]
    end
    
    subgraph "Metrics"
        MeasurePerformance --> CPUTime["CPU Time"]
        MeasurePerformance --> Memory["Memory Usage"]
        MeasurePerformance --> Duration["Query Duration"]
        MeasurePerformance --> FDs["File Descriptors"]
    end
```

Sources: [tools/analysis/profile.py]()

### Using the Profiling Tool

The profile tool can analyze individual queries, tables, or configurations:

```bash
# Profile a single query
./tools/analysis/profile.py --query "SELECT * FROM processes" --count 10

# Profile a specific table
./tools/analysis/profile.py --tables ./specs --restrict processes

# Check for memory leaks
./tools/analysis/profile.py --leaks --query "SELECT * FROM processes" 
```

Sources: [tools/analysis/profile.py:235-391]()

### Performance Metrics

The profiling tool captures several key metrics:

| Metric | Description | Thresholds |
|--------|-------------|------------|
| `utilization` | CPU utilization percentage | 8%, 20%, 50% |
| `cpu_time` | Total CPU time (user + system) | 0.4s, 1s, 10s |
| `memory` | RSS memory usage | 8MB, 12MB, 24MB |
| `fds` | Number of file descriptors | 10, 20, 50 |
| `duration` | Query execution time | 0.8s, 1s, 3s |

Sources: [tools/analysis/profile.py:28-35](), [tools/analysis/profile.py:155-180]()

## Development Workflow

### Pull Request Process

```mermaid
flowchart TD
    Start["Fork Repository"] --> Clone["Clone Fork"]
    Clone --> Branch["Create Feature Branch"]
    Branch --> Code["Make Changes"]
    Code --> Test["Run Local Tests"]
    Test --> Push["Push to Fork"]
    Push --> PR["Create Pull Request"]
    
    PR --> CIChecks["CI Checks Run"]
    CIChecks --> CIResult{CI Passed?}
    
    CIResult -->|No| FixIssues["Fix Issues"]
    FixIssues --> Push
    
    CIResult -->|Yes| CodeReview["Code Review"]
    CodeReview --> ReviewResult{Review Passed?}
    
    ReviewResult -->|No| FixIssues
    ReviewResult -->|Yes| Merge["Merge PR"]
```

### Code Style and Formatting

Osquery enforces code style and formatting through automated checks. The project uses clang-format for C++ code formatting.

To check code formatting:
```bash
cmake -G "Unix Makefiles" -DOSQUERY_ENABLE_FORMAT_ONLY=ON
cmake --build . --target format_check
```

To automatically format code:
```bash
cmake --build . --target format
```

Sources: [.github/workflows/hosted_runners.yml:87-101]()

### Working with Third-Party Libraries

When updating a third-party library to address a CVE:

1. Update the library code (usually a git submodule)
2. Update the library manifest with the new version and commit hash
3. Link the PR to any relevant CVE issues
4. Run and pass the manifest validation check

Sources: [docs/wiki/development/cve-scan.md:13-32]()

## Additional Development Tools

### Debugging

For debugging osquery, you can use:
- Debug builds (`cmake -DCMAKE_BUILD_TYPE=Debug`)
- Verbose logging (`--verbose`)
- Watchdog disabled mode (`--disable_watchdog=true`)

### Cross-Platform Development

Osquery's testing framework includes tools for testing across platforms:

- Platform-agnostic test helpers in `test_base.py`
- Platform-specific test utilities in the respective test files
- Cross-platform Python utilities in `utils.py`

Sources: [tools/tests/utils.py:64-69](), [tools/tests/test_base.py:26-36]()

### Extension Development

For developing osquery extensions:

1. Use the extension template from examples
2. Test with the extension test framework
3. Use the `--extensions_socket` flag to specify the socket path for communication

Sources: [tools/tests/test_extensions.py:74-135]()

---

