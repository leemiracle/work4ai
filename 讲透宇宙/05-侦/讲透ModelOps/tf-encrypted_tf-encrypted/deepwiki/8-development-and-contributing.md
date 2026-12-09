<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 8 Development and Contributing · fetched 2026-11-28 -->

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.circleci/config.yml](.circleci/config.yml)
- [Makefile](Makefile)
- [NOTICE](NOTICE)
- [README.md](README.md)
- [docs/CONTRIBUTING.md](docs/CONTRIBUTING.md)
- [docs/INSTALL.md](docs/INSTALL.md)
- [requirements.txt](requirements.txt)
- [tf_encrypted/operations/secure_random/secure_random_test.py](tf_encrypted/operations/secure_random/secure_random_test.py)

</details>



This document covers the development workflow, build system, testing framework, and contribution guidelines for tf-encrypted. It provides technical details on how to set up a development environment, compile custom operations, run tests, and contribute code to the project.

For information about installation and basic setup, see [Getting Started](#2). For details about deployment and serving infrastructure, see [Deployment and Serving](#7).

## Build System Architecture

The tf-encrypted build system is centered around a comprehensive Makefile that handles compilation of custom TensorFlow operations, dependency management, and platform-specific builds. The system supports multiple TensorFlow versions and handles platform differences between Linux and macOS.

### Build System Overview

```mermaid
graph TD
    subgraph "Build System Components"
        Makefile["Makefile<br/>Central build orchestration"]
        Requirements["requirements.txt<br/>Python dependencies"]
        Setup["setup.py<br/>Package configuration"]
    end
    
    subgraph "Custom Operations Build"
        LibSodium["libsodium<br/>Cryptographic library"]
        SecureRandom["secure_random<br/>Secure RNG ops"]
        Int128["int128<br/>High-precision ops"]
        Aux["aux<br/>Auxiliary ops"]
        Dataset["dataset<br/>Dataset ops"]
    end
    
    subgraph "TensorFlow Integration"
        TFFlags["TF_CFLAGS/TF_LFLAGS<br/>Compiler flags"]
        TFVersion["CURRENT_TF_VERSION<br/>Version detection"]
        CPPVersion["CPP_VERSION<br/>C++ standard selection"]
    end
    
    subgraph "Build Targets"
        Bootstrap["bootstrap<br/>Initial setup"]
        Build["build<br/>Compile all ops"]
        BuildAll["build-all<br/>Multi-version build"]
        Clean["clean<br/>Cleanup artifacts"]
    end
    
    Makefile --> Requirements
    Makefile --> Setup
    Makefile --> LibSodium
    Makefile --> TFFlags
    Makefile --> TFVersion
    
    LibSodium --> SecureRandom
    TFFlags --> SecureRandom
    TFFlags --> Int128
    TFFlags --> Aux
    TFFlags --> Dataset
    
    Bootstrap --> Build
    Build --> SecureRandom
    Build --> Int128
    Build --> Aux
    Build --> Dataset
    
    BuildAll --> Build
    Clean --> LibSodium
```

Sources: [Makefile:1-406](), [requirements.txt:1-17](), [setup.py]()

### Custom TensorFlow Operations Compilation

The build system compiles several custom TensorFlow operations written in C++. These operations provide cryptographic primitives and high-precision arithmetic not available in standard TensorFlow.

#### Operation Compilation Flow

```mermaid
graph LR
    subgraph "Source Files"
        SecureRandomCC["operations/secure_random/secure_random.cc"]
        SecureRandomH["operations/secure_random/generators.h"]
        Int128CC["operations/tf_i128/*.cc"]
        Int128H["operations/tf_i128/*.h"]
        AuxCC["operations/aux/*.cc"]
        DatasetCC["operations/dataset/*.cc"]
    end
    
    subgraph "Dependencies"
        LibSodiumLib["build/lib/libsodium.a"]
        TensorFlowFlags["TF_CFLAGS/TF_LFLAGS"]
        CompilerFlags["C++ standard flags"]
    end
    
    subgraph "Build Process"
        GCC["g++ compiler"]
        LinkerFlags["-fPIC -shared -O2"]
        VersionSuffix["_tf_$(CURRENT_TF_VERSION).so"]
    end
    
    subgraph "Output Libraries"
        SecureRandomSO["tf_encrypted/operations/secure_random/secure_random_module_tf_*.so"]
        Int128SO["tf_encrypted/operations/tf_i128/tf_i128_module_tf_*.so"]
        AuxSO["tf_encrypted/operations/aux/aux_module_tf_*.so"]
        DatasetSO["tf_encrypted/operations/dataset/tf_dataset_module_tf_*.so"]
    end
    
    SecureRandomCC --> GCC
    SecureRandomH --> GCC
    LibSodiumLib --> GCC
    TensorFlowFlags --> GCC
    CompilerFlags --> GCC
    LinkerFlags --> GCC
    
    GCC --> SecureRandomSO
    
    Int128CC --> GCC
    Int128H --> GCC
    GCC --> Int128SO
    
    AuxCC --> GCC
    GCC --> AuxSO
    
    DatasetCC --> GCC
    GCC --> DatasetSO
    
    VersionSuffix --> SecureRandomSO
    VersionSuffix --> Int128SO
    VersionSuffix --> AuxSO
    VersionSuffix --> DatasetSO
```

Sources: [Makefile:316-381](), [operations/secure_random/secure_random.cc](), [operations/tf_i128/](), [operations/aux/](), [operations/dataset/]()

### Build Targets and Dependencies

The Makefile provides several key targets for different aspects of the build process:

| Target | Purpose | Dependencies |
|--------|---------|--------------|
| `bootstrap` | Initial environment setup | `pythoncheck`, `pipcheck` |
| `build` | Compile all custom operations | `secure_random`, `aux`, `int128`, `dataset` |
| `build-all` | Multi-version TensorFlow build | TensorFlow 2.9.1 installation |
| `libsodium` | Compile libsodium dependency | `$(LIBSODIUM_OUT)` |
| `secure_random` | Compile secure random operations | `$(LIBSODIUM_OUT)`, source files |
| `int128` | Compile 128-bit integer operations | TensorFlow flags, OpenMP |
| `aux` | Compile auxiliary operations | TensorFlow flags |
| `dataset` | Compile dataset operations | TensorFlow flags |
| `clean` | Remove build artifacts | None |

Sources: [Makefile:56-61](), [Makefile:387-394](), [Makefile:326-340](), [Makefile:362-378]()

## Testing Framework

The testing framework uses pytest with parallel execution and marker-based test categorization. Tests are organized by protocol type and functionality, enabling selective test execution during development and CI.

### Test Organization and Execution

```mermaid
graph TD
    subgraph "Test Framework Structure"
        Pytest["pytest<br/>Test runner"]
        XDist["pytest-xdist<br/>Parallel execution"]
        Markers["Test markers<br/>Protocol categorization"]
    end
    
    subgraph "Test Categories"
        ABY3Tests["aby3 tests<br/>ABY3 protocol"]
        PondTests["pond tests<br/>Pond protocol"] 
        SecureNNTests["securenn tests<br/>SecureNN protocol"]
        LayersTests["layers tests<br/>Keras layers"]
        OtherTests["other tests<br/>Remaining functionality"]
    end
    
    subgraph "Test Execution Flow"
        MakeTest["make test"]
        ParallelRuns["Parallel test runs<br/>-n 8 -x"]
        TestResults["Test results<br/>Exit on first failure"]
    end
    
    subgraph "Quality Checks"
        Lint["make lint<br/>flake8 linting"]
        Fmt["make fmt<br/>isort + black formatting"]
        TypeCheck["make typecheck<br/>mypy type checking"]
    end
    
    Pytest --> XDist
    Pytest --> Markers
    
    Markers --> ABY3Tests
    Markers --> PondTests
    Markers --> SecureNNTests
    Markers --> LayersTests
    Markers --> OtherTests
    
    MakeTest --> ParallelRuns
    ParallelRuns --> ABY3Tests
    ParallelRuns --> PondTests
    ParallelRuns --> SecureNNTests
    ParallelRuns --> LayersTests
    ParallelRuns --> OtherTests
    
    ParallelRuns --> TestResults
    
    Lint --> TestResults
    Fmt --> TestResults
    TypeCheck --> TestResults
```

Sources: [Makefile:67-73](), [Makefile:74-83](), [requirements.txt:9-10]()

### Test Execution Strategy

The test suite is divided into five sequential runs to isolate protocol-specific tests and prevent interference:

```bash
pytest -n 8 -x -m "aby3" tf_encrypted
pytest -n 8 -x -m "pond" tf_encrypted  
pytest -n 8 -x -m "securenn" tf_encrypted
pytest -n 8 -x -m "layers" tf_encrypted
pytest -n 8 -x -m "not aby3 and not pond and not securenn and not layers" tf_encrypted
```

Each run uses 8 parallel workers (`-n 8`) and stops on first failure (`-x`) for faster feedback during development.

Sources: [Makefile:68-72]()

## Continuous Integration Pipeline

The CI/CD pipeline uses CircleCI with separate jobs for Linux and macOS builds, supporting both development and release workflows.

### CI/CD Architecture

```mermaid
graph TD
    subgraph "CircleCI Workflow"
        BuildLinux["build<br/>Linux Python 3.8"]
        BuildMacOS["build-macos<br/>macOS Xcode 13.0.0"]
        DeployLinux["deploy<br/>Linux artifacts"]
        DeployMacOS["deploy-macos<br/>macOS artifacts"]
    end
    
    subgraph "Build Steps"
        Bootstrap["Bootstrap environment<br/>venv + make bootstrap"]
        Lint["Linting<br/>make lint"]
        Test["Testing<br/>make test"]
        Docs["Documentation<br/>make docs"]
    end
    
    subgraph "Deploy Steps"
        DockerBuild["Docker build<br/>make docker"]
        PyPIBuild["PyPI build<br/>make pypi-push"]
        ReleaseCheck["Release validation<br/>RELEASE_CONFIRM=yes"]
    end
    
    subgraph "Triggers"
        MasterBranch["master branch"]
        TaggedRelease["Tagged release<br/>semver pattern"]
        PullRequest["Pull requests"]
    end
    
    BuildLinux --> Bootstrap
    BuildLinux --> Lint
    BuildLinux --> Test
    BuildLinux --> Docs
    
    BuildMacOS --> Bootstrap
    BuildMacOS --> Lint
    BuildMacOS --> Test
    BuildMacOS --> Docs
    
    DeployLinux --> DockerBuild
    DeployLinux --> PyPIBuild
    DeployLinux --> ReleaseCheck
    
    DeployMacOS --> PyPIBuild
    DeployMacOS --> ReleaseCheck
    
    MasterBranch --> BuildLinux
    MasterBranch --> BuildMacOS
    MasterBranch --> DeployLinux
    MasterBranch --> DeployMacOS
    
    TaggedRelease --> BuildLinux
    TaggedRelease --> BuildMacOS
    TaggedRelease --> DeployLinux
    TaggedRelease --> DeployMacOS
    
    PullRequest --> BuildLinux
    PullRequest --> BuildMacOS
```

Sources: [.circleci/config.yml:1-181](), [.circleci/config.yml:59-115](), [.circleci/config.yml:144-181]()

### Environment Setup and Caching

The CI system uses different bootstrap strategies for Linux and macOS:

**Linux Environment:**
- Uses `circleci/python:3.8` Docker image
- Python virtual environment creation
- Dependency caching based on `requirements.txt` checksum
- Resource class: `large` for sufficient memory

**macOS Environment:**
- Uses Xcode 13.0.0 environment
- Miniconda installation and conda environment setup
- Homebrew package installation (`libtool`, `automake`, `libomp`)
- Extended caching including Miniconda installation

Sources: [.circleci/config.yml:4-26](), [.circleci/config.yml:61-115](), [.circleci/config.yml:128-142]()

## Development Workflow

### Setting Up Development Environment

1. **Initial Setup:**
   ```bash
   git clone https://github.com/tf-encrypted/tf-encrypted.git
   cd tf-encrypted
   pip install -e .
   make bootstrap
   ```

2. **Build Custom Operations:**
   ```bash
   make build
   ```

3. **Run Tests:**
   ```bash
   make test
   ```

4. **Code Quality Checks:**
   ```bash
   make lint
   make fmt
   make typecheck
   ```

Sources: [docs/INSTALL.md:15-47](), [Makefile:56-61](), [Makefile:67-84]()

### Code Standards and Quality

The project enforces code quality through multiple tools:

| Tool | Purpose | Configuration |
|------|---------|---------------|
| `black` | Code formatting | Line length, style consistency |
| `isort` | Import sorting | Atomic, recursive processing |
| `flake8` | Linting | Multiple plugins for style, docs, imports |
| `mypy` | Type checking | Static type analysis |

The formatting and linting tools are configured to work together and are enforced in CI.

Sources: [requirements.txt:1-7](), [Makefile:74-83](), [docs/CONTRIBUTING.md:50-53]()

### Pull Request Process

1. **Pre-submission Checklist:**
   - Run `make test` and `make lint` locally
   - Add unit tests for new functionality
   - Update documentation and docstrings
   - Add entry to CHANGELOG.md for major changes

2. **Commit Standards:**
   - Maintain logical, intelligible commit history
   - Separate semantic changes from code movement
   - Squash progression commits without logical justification
   - Use descriptive commit messages

3. **Review Process:**
   - Provide context and overview in PR description
   - Use GitHub keywords to link related issues
   - Allow maintainer push access for collaborative fixes
   - Address reviewer feedback promptly

Sources: [docs/CONTRIBUTING.md:20-54](), [docs/CONTRIBUTING.md:26-40](), [docs/CONTRIBUTING.md:42-54]()

### Release Process

The project uses semantic versioning with automated release workflows:

| Release Type | Trigger | Actions |
|--------------|---------|---------|
| `master` | Push to master branch | Build artifacts only |
| `release-candidate` | Tag with `-rc` suffix | Build + push to PyPI test |
| `release` | Version tag without `-rc` | Full release to PyPI and Docker Hub |

Release validation requires `RELEASE_CONFIRM=yes` environment variable to prevent accidental releases.

Sources: [Makefile:112-133](), [Makefile:269-275](), [.circleci/config.yml:163-180]()

---

