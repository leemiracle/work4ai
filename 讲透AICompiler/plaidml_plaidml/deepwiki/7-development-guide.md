<!-- source: DeepWiki mcp.deepwiki.com · repo plaidml/plaidml · page 7 Development Guide · fetched 2026-11-17 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmake/git-clang-format.py](cmake/git-clang-format.py)
- [docs/docs.py](docs/docs.py)
- [environment-minimal-restrictive.yml](environment-minimal-restrictive.yml)
- [environment.yml](environment.yml)
- [plaidbench/plaidbench.py](plaidbench/plaidbench.py)
- [plaidbench/plaidbench/gen-cifar.py](plaidbench/plaidbench/gen-cifar.py)
- [plaidbench/plaidbench/gen-imdb.py](plaidbench/plaidbench/gen-imdb.py)

</details>



This guide provides essential information for developers working with the PlaidML codebase. It covers environment setup, development workflows, testing processes, and documentation. For information about the specific architecture of PlaidML components, please see [Architecture](#2).

## Development Environment Setup

Setting up a proper development environment is the first step in contributing to PlaidML. The project uses Conda to manage dependencies and provides configuration scripts to simplify the setup process.

### Conda Environment

PlaidML development requires Python 3.7 with specific library versions. The project provides Conda environment files to ensure consistent development environments.

```mermaid
flowchart TD
    A["environment.yml"] --> B["Conda Environment"]
    C["environment-minimal-restrictive.yml"] --> B
    B --> D["Development Tools"]
    B --> E["Build Tools"]
    B --> F["Testing Tools"]
    
    D --> D1["Python 3.7"]
    D --> D2["Clang-format"]
    D --> D3["Pre-commit hooks"]
    
    E --> E1["CMake"]
    E --> E2["Ninja"]
    
    F --> F1["TensorFlow 1.14/1.15"]
    F --> F2["Keras 2.2.4"]
```

To set up the development environment:

1. Install Miniconda or Anaconda if you don't have it already
2. Clone the PlaidML repository:
   ```bash
   git clone https://github.com/plaidml/plaidml.git
   cd plaidml
   ```
3. Create and activate the Conda environment:
   ```bash
   conda env create -f environment.yml
   conda activate plaidml
   ```

Sources: [environment.yml:1-38](), [environment-minimal-restrictive.yml:1-40]()

### Key Dependencies

PlaidML requires several key dependencies for development:

| Category | Dependencies |
|----------|-------------|
| Build Tools | CMake, Ninja, Clang |
| Machine Learning | TensorFlow 1.14.0, Keras 2.2.4, Numpy 1.21.6 |
| Documentation | Doxygen, Sphinx, Breathe |
| Code Quality | clang-format, pre_commit, yapf, cpplint |

Sources: [environment.yml:1-38]()

## Development Workflow

### Code Formatting

PlaidML uses `clang-format` to maintain consistent code formatting across the codebase. The project includes a Git integration script to help with formatting during development.

```mermaid
flowchart LR
    A["Local Changes"] --> B["git-clang-format"]
    B --> C["Formatting Applied"]
    B --> D["Format Check Only"]
    
    C --> E["Commit Changes"]
    D --> F["CI Validation"]
```

To format your code before committing:

1. Make changes to your code
2. Run `git clang-format` to format changed files
3. For CI-compatible checking, use `git clang-format --ci`

Sources: [cmake/git-clang-format.py:1-603]()

### Documentation Development

The PlaidML codebase includes scripts to help with documentation development. The documentation uses Doxygen for code documentation and Sphinx for building the final documentation website.

```mermaid
flowchart TD
    A["Source Code"] --> B["Doxygen"]
    B --> C["XML Documentation"]
    C --> D["Sphinx"]
    E["RST Files"] --> D
    D --> F["HTML Documentation"]
    
    G["docs.py Script"] --> H["Live Reload Server"]
    H --> F
```

To work on documentation:

1. Make changes to documentation files
2. Run `./docs/docs.py` to start a live-reload server
3. View changes at http://localhost:5500

Sources: [docs/docs.py:1-31]()

## Testing

### Running Tests

PlaidML uses a comprehensive testing framework to ensure code quality. Tests can be run through the build system.

### Benchmarking with PlaidBench

PlaidBench is PlaidML's benchmarking tool designed to measure the performance of different machine learning models.

```mermaid
flowchart TD
    A["plaidbench.py"] --> B["CLI Interface"]
    B --> C["Model Selection"]
    C --> D1["Image Models"]
    C --> D2["Text Models"]
    
    D1 --> E1["CIFAR Dataset"]
    D2 --> E2["IMDB Dataset"]
    
    E1 --> F["Performance Measurement"]
    E2 --> F
```

The benchmarking system includes scripts to generate test datasets:

- `gen-cifar.py`: Generates image datasets for CNN models
- `gen-imdb.py`: Generates text datasets for NLP models

Sources: [plaidbench/plaidbench.py:1-21](), [plaidbench/plaidbench/gen-cifar.py:1-27](), [plaidbench/plaidbench/gen-imdb.py:1-32]()

## Continuous Integration

PlaidML uses a CI system to automatically validate changes to the codebase. The CI pipeline performs several checks on each pull request:

```mermaid
flowchart TD
    A["Pull Request"] --> B["CI Pipeline"]
    
    B --> C1["Code Formatting Check"]
    B --> C2["Build Verification"]
    B --> C3["Unit Tests"]
    B --> C4["Integration Tests"]
    
    C1 --> D["git-clang-format --ci"]
    C2 --> E["Build with CMake/Bazel"]
    C3 --> F["Test Suite"]
    C4 --> G["Benchmarks"]
    
    D --> Z["PR Approval"]
    E --> Z
    F --> Z
    G --> Z
```

Key CI checks include:

1. **Code formatting**: Verifies code follows the project style guide
2. **Build verification**: Ensures code builds correctly
3. **Unit tests**: Runs the test suite
4. **Integration tests**: Validates system components work together

Sources: [cmake/git-clang-format.py:132-136]()

## Build System

PlaidML uses a dual build system approach with both CMake and Bazel supported. The primary entry point is a configuration script that sets up the build environment.

```mermaid
flowchart TD
    A["Source Code"] --> B["Configure Script"]
    
    B --> C1["CMake Build"]
    B --> C2["Bazel Build"]
    
    C1 --> D1["Make/Ninja"]
    C2 --> D2["Bazel Command"]
    
    D1 --> E["Built Artifacts"]
    D2 --> E
    
    E --> F1["Libraries"]
    E --> F2["Executables"]
    E --> F3["Tests"]
```

### Building with CMake

The CMake build system offers a traditional approach to building the project. This is recommended for development work.

### Building with Bazel

Bazel provides a more reproducible build experience and is used in the CI system. It's recommended for production builds.

## Project Structure

The PlaidML project is organized into several key components:

```mermaid
flowchart TD
    A["PlaidML Repository"] --> B1["Core Libraries"]
    A --> B2["MLIR Dialects"]
    A --> B3["Backend Implementations"]
    A --> B4["Tools and Utilities"]
    A --> B5["Tests"]
    
    B1 --> C1["EDSL"]
    B1 --> C2["Runtime"]
    
    B2 --> D1["Tile Dialect"]
    B2 --> D2["PXA Dialect"]
    B2 --> D3["StdX Dialect"]
    
    B3 --> E1["X86 Backend"]
    B3 --> E2["Other Backends"]
    
    B4 --> F1["plaidbench"]
    B4 --> F2["Documentation"]
```

Understanding this organization helps developers navigate the codebase and locate relevant components for their work.

Sources: [environment.yml:1-38](), [docs/docs.py:1-31](), [plaidbench/plaidbench.py:1-21]()

## Debugging and Profiling

PlaidML includes several tools to help with debugging and profiling:

1. **gperftools**: Included in the development environment for profiling
2. **Benchmarking**: Tools to measure performance across different models and backends
3. **Logging**: Comprehensive logging system to capture runtime information

Sources: [environment.yml:12]()

## Contributing Guidelines

When contributing to PlaidML, please follow these guidelines:

1. Ensure code is properly formatted using `git clang-format`
2. Add tests for new functionality
3. Update documentation for API changes
4. Run the test suite locally before submitting a pull request
5. Follow the project's code style and conventions

This workflow ensures that contributions maintain the project's quality standards and can be efficiently reviewed.

---

