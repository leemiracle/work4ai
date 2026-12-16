<!-- source: DeepWiki mcp.deepwiki.com · repo qilingframework/qiling · page 9 Development and Contributions · fetched 2026-11-16 -->

# Development and Contributions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/workflows/build-ci.yml](.github/workflows/build-ci.yml)
- [.github/workflows/dockerimage.yml](.github/workflows/dockerimage.yml)
- [.github/workflows/giteesync.yml](.github/workflows/giteesync.yml)
- [.github/workflows/pythonpublish.yml](.github/workflows/pythonpublish.yml)
- [.gitignore](.gitignore)
- [Dockerfile](Dockerfile)
- [examples/scripts/dllscollector.bat](examples/scripts/dllscollector.bat)
- [examples/scripts/dylibcollector.sh](examples/scripts/dylibcollector.sh)
- [poetry.lock](poetry.lock)
- [pyproject.toml](pyproject.toml)
- [qiling/os/macos/events/macos.py](qiling/os/macos/events/macos.py)
- [qiling/os/posix/stat.py](qiling/os/posix/stat.py)
- [tests/test_edl.py](tests/test_edl.py)
- [tests/test_onlinux.sh](tests/test_onlinux.sh)
- [tests/test_tendaac15_httpd.py](tests/test_tendaac15_httpd.py)

</details>



This page provides comprehensive information for developers interested in contributing to the Qiling Framework. It covers the development environment setup, build system, testing procedures, and continuous integration pipelines used by the project.

## Development Environment Setup

Setting up a development environment for Qiling requires a few key components to ensure you can build, test, and contribute effectively.

### Prerequisites

- Python 3.8 or newer
- Git for version control
- Optional: Docker for containerized development

### Obtaining the Source Code

```bash
git clone https://github.com/qilingframework/qiling.git
cd qiling
```

### Installing Dependencies

Qiling uses Poetry for dependency management. To set up your development environment:

```bash
# Install Poetry if you don't have it already
pip install poetry

# Install dependencies (including development dependencies)
poetry install
```

To install optional dependencies for specific functionality:

```bash
# For fuzzing capabilities
poetry install --extras fuzz

# For reverse engineering integrations
poetry install --extras RE
```

Sources: [pyproject.toml:29-52]()

## Build System

Qiling uses Poetry as its build system and dependency manager, providing consistent environments across different platforms.

```mermaid
flowchart TB
    subgraph "Build System Architecture"
        A["pyproject.toml"] --> B["Poetry Build Process"]
        C["poetry.lock"] --> B
        B --> D["Python Wheel (.whl)"]
        B --> E["Source Distribution (.tar.gz)"]
        D --> F["PyPI Package"]
        E --> F
    end
```

### Dependency Management

Qiling's core dependencies include:

| Dependency | Purpose | Version |
|------------|---------|---------|
| unicorn | CPU emulation | 2.1.3 |
| capstone | Disassembly | ^4 |
| keystone-engine | Assembly | ^0.9.2 |
| pefile | PE file parsing | >=2022.5.30 |
| python-registry | Windows registry handling | ^1.3.1 |
| pyelftools | ELF file parsing | >=0.28 |
| gevent | Concurrency | >=20.9.0 |

Optional dependencies are grouped into feature sets:

- **fuzz**: unicornafl, fuzzercorn (for fuzzing capabilities)
- **RE**: r2libr (for reverse engineering integrations)

Sources: [pyproject.toml:29-52]()

## Testing Framework

The testing structure in Qiling is designed to validate functionality across different architectures and operating systems.

```mermaid
flowchart TD
    subgraph "Testing Architecture"
        A["Main Tests"] --> B["Platform-Specific Tests"]
        B --> C["Linux Tests"]
        B --> D["Windows Tests"]
        B --> E["macOS Tests"]
        B --> F["UEFI Tests"]
        
        A --> G["Component Tests"]
        G --> H["Debugger Tests"]
        G --> I["Emulation Tests"]
        G --> J["Shellcode Tests"]
        
        K["Test Rootfs"] --> C
        K --> D
        K --> E
        K --> F
    end
```

### Test Organization

Tests are organized by target platform and functionality, located in the `tests/` directory. The main test scripts run specific test suites for different platforms:

- `test_onlinux.sh`: Runs Linux-specific tests
- `test_pe.bat`: Runs Windows-specific tests

Each test validates specific functionality of the framework, often using sample binaries stored in the rootfs directory.

### Running Tests

```bash
# Run Linux tests
cd tests
./test_onlinux.sh

# Run specific test file
python3 ./test_posix.py
```

On Windows:
```cmd
cd tests
test_pe.bat
```

### Test Rootfs

The tests require a rootfs directory containing sample binaries and system files. The test rootfs can be obtained from the Qiling rootfs repository:

```bash
cd examples
wget https://github.com/qilingframework/rootfs/archive/refs/heads/master.zip
unzip master.zip && mv rootfs-master rootfs
```

For Windows testing, DLLs need to be collected from the host system:
```cmd
examples\scripts\dllscollector.bat
```

For macOS testing:
```bash
./examples/scripts/dylibcollector.sh
```

Sources: [tests/test_onlinux.sh:1-21](), [examples/scripts/dllscollector.bat:1-168](), [examples/scripts/dylibcollector.sh:1-20]()

## CI/CD Pipeline

Qiling employs a comprehensive CI/CD pipeline using GitHub Actions for automated testing, building, and deployment.

```mermaid
flowchart TD
    subgraph "CI/CD Workflow"
        A["Code Push/PR"] --> B["Run Tests Workflow"]
        B --> C{Tests Pass?}
        C -->|Yes| D["Build Package"]
        C -->|No| E["Notify Failure"]
        D --> F["Create Artifacts"]
        F --> G{Tag Release?}
        G -->|Yes| H["PyPI Publication"]
        G -->|No| I["Skip Publication"]
        A --> J["Build Docker Image"]
        A --> K["Sync to Gitee"]
    end
```

### Automated Testing

The CI pipeline runs tests on multiple platforms and Python versions to ensure cross-platform compatibility:

- Windows with Python 3.9 and 3.11
- Ubuntu 22.04 with Python 3.9 and 3.11
- Tests include Docker container verification

The test workflow sets up the environment, downloads the rootfs, and runs platform-specific test suites.

Sources: [.github/workflows/build-ci.yml:1-96]()

### Package Building and Publishing

When a tag is created, the CI pipeline automatically:

1. Builds Python packages (wheel and source distribution)
2. Publishes to TestPyPI for verification
3. Publishes to PyPI for general availability

This ensures that releases are properly versioned and available through the Python package index.

Sources: [.github/workflows/pythonpublish.yml:1-45]()

### Docker Image Building

The CI pipeline also builds and publishes Docker images for:
- Tagged releases
- Pushes to the dev branch

These images provide ready-to-use environments for running Qiling without manual setup.

Sources: [.github/workflows/dockerimage.yml:1-24](), [Dockerfile:1-40]()

### Repository Mirroring

To ensure availability in regions with restricted access to GitHub, Qiling is automatically mirrored to Gitee.

Sources: [.github/workflows/giteesync.yml:1-18]()

## Contributing Guidelines

### Code Structure

```mermaid
classDiagram
    class Qiling {
        +run()
        +hook_code()
        +hook_address()
        +patch()
    }
    
    class QlOs {
        <<abstract>>
        +run()
        +set_api()
    }
    
    class QlArch {
        <<abstract>>
        +regs
        +stack_push()
        +stack_pop()
    }
    
    class QlLoader {
        <<abstract>>
        +load()
    }
    
    Qiling -- QlOs : has
    Qiling -- QlArch : has
    Qiling -- QlLoader : has
    
    QlOs <|-- QlOsWindows
    QlOs <|-- QlOsLinux
    QlOs <|-- QlOsMacos
    
    QlArch <|-- QlArchX86
    QlArch <|-- QlArchARM
    
    QlLoader <|-- QlLoaderELF
    QlLoader <|-- QlLoaderPE
```

### Contribution Process

1. **Fork** the repository on GitHub
2. **Clone** your fork locally
3. **Create a branch** for your feature or bugfix
4. **Implement** your changes
5. **Write tests** to validate your changes
6. **Run tests** locally to ensure everything passes
7. **Commit** your changes with descriptive messages
8. **Push** to your fork
9. **Submit a Pull Request** to the main repository

### Pull Request Guidelines

- Ensure all tests pass in the CI pipeline
- Include appropriate documentation for new features
- Follow existing code style patterns
- Reference any related issues in your PR description

## Development Containers

Qiling provides Docker containers to ensure consistent development environments:

```bash
# Build and run the development container
docker build -t qiling:dev .
docker run -it --rm -v $(pwd):/qiling qilingframework/qiling:dev
```

The container includes all dependencies and tools needed for development and testing.

Sources: [Dockerfile:1-40](), [.dockerignore:1-7]()

## Release Process

```mermaid
flowchart LR
    subgraph "Release Process"
        A["Update Version in pyproject.toml"] --> B["Create Release Tag"]
        B --> C["Push Tag to GitHub"]
        C --> D["CI Builds Package"]
        D --> E["CI Publishes to PyPI"]
        E --> F["CI Builds Docker Image"]
        F --> G["Docker Image Published"]
    end
```

When preparing a new release:

1. Update the version in `pyproject.toml`
2. Create a Git tag for the new version
3. Push the tag to GitHub
4. The CI pipeline will automatically:
   - Build the Python package
   - Publish to PyPI
   - Build and publish the Docker image

Sources: [pyproject.toml:1-57](), [.github/workflows/pythonpublish.yml:1-45]()

## Common Development Tasks

### Adding a New Architecture

To add support for a new architecture:

1. Create a new architecture class that inherits from `QlArch`
2. Implement required methods (register access, memory operations)
3. Add appropriate CPU emulation hooks
4. Update the architecture detection in the main Qiling class

### Adding OS Support

To add support for a new operating system:

1. Create a new OS class that inherits from `QlOs`
2. Implement syscall/API handlers specific to the OS
3. Add appropriate loader support for the OS's executable format
4. Implement filesystem and memory management for the OS

### Adding Loader Support

To add support for a new binary format:

1. Create a new loader class that inherits from `QlLoader`
2. Implement loading and parsing of the binary format
3. Add memory mapping for the binary's segments
4. Set up entry point and initialization routines

---

