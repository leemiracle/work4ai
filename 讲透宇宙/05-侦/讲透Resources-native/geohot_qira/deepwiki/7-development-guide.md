<!-- source: DeepWiki mcp.deepwiki.com · repo geohot/qira · page 7 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [fetchlibs.sh](fetchlibs.sh)
- [requirements.txt](requirements.txt)
- [run_tests.sh](run_tests.sh)
- [run_tests_static.sh](run_tests_static.sh)

</details>



This document provides essential information for developers who want to work with or contribute to the QIRA (QEMU Interactive Runtime Analyser) codebase. It covers setting up a development environment, running tests, and contributing to the project. For an overview of QIRA's architecture, see [Architecture Overview](#1.2).

## Development Environment Setup

Setting up a development environment for QIRA requires a few steps to ensure all dependencies are properly installed and configured.

### Prerequisites

- Python 2.7
- GCC/G++ (4.8+ recommended)
- Clang (for some components)
- Git

### Setting Up Your Environment

1. Clone the repository
2. Install dependencies
3. Set up the virtual environment

```bash
git clone https://github.com/geohot/qira.git
cd qira
./install.sh
source venv/bin/activate
```

The `install.sh` script handles the installation of all required dependencies, including setting up a Python virtual environment.

### Dependencies

QIRA relies on several Python packages and system libraries:

```mermaid
graph TD
    subgraph "Python Dependencies"
        Flask["Flask (Web server)"]
        SocketIO["Flask-SocketIO (WebSocket)"]
        Capstone["Capstone (Disassembly)"]
        Pyelftools["pyelftools (ELF parsing)"]
        Pillow["Pillow (Image processing)"]
    end
    
    subgraph "System Components"
        QEMU["QEMU (Tracing backend)"]
        PIN["PIN (Alternative tracer)"]
    end
    
    QIRA["QIRA Core"] --> Flask
    QIRA --> SocketIO
    QIRA --> Capstone
    QIRA --> Pyelftools
    QIRA --> Pillow
    QIRA --> QEMU
    QIRA --> PIN
```

The exact version requirements for Python packages are defined in the requirements.txt file:

Sources: [requirements.txt:1-28]()

## Project Structure and Workflow

The QIRA codebase is organized into several components, each with a specific role in the system.

```mermaid
flowchart TD
    subgraph "Development Workflow"
        Dev["Developer"] -->|"1. Makes changes"| Code["Code"]
        Code -->|"2. Run unit tests"| UnitTests["Unit Tests"]
        UnitTests -->|"3. Run integration tests"| IntegrationTests["Integration Tests"]
        IntegrationTests -->|"4. Submit PR"| PR["Pull Request"]
    end
    
    subgraph "Testing Components"
        UnitTests -->|"Uses"| Nose["nose (Test runner)"]
        IntegrationTests -->|"Uses"| RunTests["run_tests.sh"]
        StaticTests["Static Analysis Tests"] -->|"Uses"| RunTestsStatic["run_tests_static.sh"]
    end
    
    Dev -->|"Can also run"| StaticTests
```

### Development Workflow

1. Make changes to the codebase
2. Run unit tests to verify functionality
3. Run integration tests to ensure system-wide compatibility
4. Submit a pull request with your changes

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15](), [.travis.yml:1-25]()

## Testing

Testing is a critical part of the QIRA development process. The project includes several types of tests to ensure functionality across different components.

### Running Tests

QIRA provides several scripts for running tests:

| Script | Purpose | Command |
|--------|---------|---------|
| `run_tests.sh` | Run unit and integration tests | `./run_tests.sh` |
| `run_tests_static.sh` | Run static analysis tests | `./run_tests_static.sh` |
| `run_tests.sh distrib` | Test distribution package | `./run_tests.sh distrib` |

### Unit Tests

Unit tests use the `nose` testing framework and can be run with:

```bash
source venv/bin/activate
nosetests -v -s
```

### Integration Tests

Integration tests launch QIRA with a test binary and verify that the web interface loads correctly:

```bash
./qira qira_tests/bin/loop &
# Wait for QIRA to start
curl http://localhost:3002/ | grep "<title>qira</title>"
```

### Static Analysis Tests

Static analysis tests verify the functionality of QIRA's static analysis components:

```bash
cd tests_auto
python autogen.py --dwarf
cd ../static2
python testing.py
```

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant TestRunner as "Test Runner"
    participant QIRA as "QIRA Core"
    participant Web as "Web Server"
    
    Dev->>TestRunner: ./run_tests.sh
    TestRunner->>TestRunner: Activate virtual environment
    TestRunner->>TestRunner: Run unit tests with nose
    TestRunner->>QIRA: Start QIRA with test binary
    QIRA->>Web: Start web server
    TestRunner->>Web: Verify web interface loads
    Web-->>TestRunner: Return HTML response
    TestRunner-->>Dev: Report test results
```

Sources: [run_tests.sh:12-26](), [run_tests_static.sh:3-14]()

## Cross-Platform Development

QIRA supports multiple architectures through its tracing backends. The `fetchlibs.sh` script is used to fetch libraries for different architectures during development.

```mermaid
graph TD
    subgraph "Supported Architectures"
        X86["x86/x86_64"]
        ARM["ARM (armhf, armel, arm64)"]
        PowerPC["PowerPC"]
        MIPS["MIPS/MIPSEL"]
    end
    
    subgraph "Tracing Backends"
        QEMU["QEMU Tracer"]
        PIN["PIN Tracer"]
    end
    
    FetchLibs["fetchlibs.sh"] -->|"Downloads libraries for"| X86
    FetchLibs -->|"Downloads libraries for"| ARM
    FetchLibs -->|"Downloads libraries for"| PowerPC
    FetchLibs -->|"Downloads libraries for"| MIPS
    
    X86 --> QEMU
    ARM --> QEMU
    PowerPC --> QEMU
    MIPS --> QEMU
    
    X86 --> PIN
```

The `fetchlibs.sh` script uses debootstrap to download the necessary libraries for different architectures:

Sources: [fetchlibs.sh:1-70]()

## Continuous Integration

QIRA uses Travis CI for continuous integration testing. The CI pipeline runs the test suite on each pull request to ensure code quality.

```mermaid
flowchart TD
    PR["Pull Request"] -->|"Triggers"| Travis["Travis CI"]
    Travis -->|"1. Install dependencies"| Install["./install.sh"]
    Install -->|"2. Run tests"| Tests["./run_tests.sh"]
    Tests -->|"3. Run static tests"| StaticTests["./run_tests_static.sh"]
    StaticTests -->|"Pass/Fail"| Result["Build Result"]
    Result -->|"Report back to"| PR
```

The Travis CI configuration specifies:
- Python 2.7 environment
- GCC/G++ 4.8
- Clang for some components

Sources: [.travis.yml:1-25]()

## Contributing Guidelines

When contributing to QIRA, developers should follow these guidelines:

### Code Structure

```mermaid
flowchart TD
    subgraph "QIRA Component Structure"
        Core["qira.py (Core entry point)"]
        Middleware["middleware/ (Data processing)"]
        Web["web/ (Web interface)"]
        Tracers["tracers/ (Execution tracing)"]
        Static["static2/ (Static analysis)"]
        Tests["tests/ (Test suite)"]
    end
    
    Developer["Developer"] -->|"1. Identify component"| Core
    Developer -->|"May modify"| Middleware
    Developer -->|"May modify"| Web
    Developer -->|"May modify"| Tracers
    Developer -->|"May modify"| Static
    Developer -->|"Should add"| Tests
```

### Contribution Workflow

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Ensure tests pass (`./run_tests.sh` and `./run_tests_static.sh`)
5. Submit a pull request

### Testing Requirements

All new features or bug fixes should include appropriate tests:
- Unit tests for individual components
- Integration tests for system-wide changes
- Static analysis tests for static analysis features

Sources: [run_tests.sh:1-28](), [run_tests_static.sh:1-15]()

## Distribution Building

QIRA supports building distribution packages for easier deployment. The distribution process is tested with:

```bash
./run_tests.sh distrib
```

This runs:
1. `./bdistrib.sh` to build the distribution package
2. Installs the package from the `distrib/qira` directory
3. Runs tests against the installed distribution

Sources: [run_tests.sh:4-10]()

## Development Tools and Utilities

QIRA provides several utilities to help with development:

### Testing Utilities

- `qira_tests/bin/loop`: Test binary for integration tests
- `tests_auto/autogen.py`: Generates test cases for static analysis
- `static2/testing.py`: Tests for the static analysis component

Sources: [run_tests.sh:16](), [run_tests_static.sh:9-13]()

### Environment Management

The Python virtual environment is used to isolate the QIRA dependencies from the system Python installation:

```bash
source venv/bin/activate  # Activate the virtual environment
deactivate                # Deactivate when finished
```

Sources: [run_tests.sh:12](), [run_tests_static.sh:3]()

---

