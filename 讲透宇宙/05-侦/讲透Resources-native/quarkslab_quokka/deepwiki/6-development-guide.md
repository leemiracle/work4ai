<!-- source: DeepWiki mcp.deepwiki.com · repo quarkslab/quokka · page 6 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/gen_ref_pages.py](docs/gen_ref_pages.py)
- [docs/roadmap.md](docs/roadmap.md)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides guidance for developers contributing to Quokka. It covers the development environment setup, project structure, workflows for modifying the IDA plugin (C++) and Python library, testing procedures, and documentation practices. 

For build system details, see [Build System](#4). For CI/CD pipeline information, see [CI/CD Pipeline](#5). For detailed contributing guidelines and code style requirements, see [Contributing Guidelines](#6.4).

## Purpose and Scope

This guide is intended for developers who want to:

- Contribute code to the Quokka project
- Fix bugs or add features to the IDA plugin or Python library
- Improve documentation or tests
- Understand the development workflows and toolchain

It does not cover end-user usage of Quokka, which is documented in the main documentation pages referenced in [mkdocs.yml:28-45]().

## Development Environment Overview

Quokka development requires different toolchains depending on the component being modified:

| Component | Languages | Build System | Key Dependencies |
|-----------|-----------|--------------|------------------|
| IDA Plugin | C++17 | CMake 3.13+ | IDA SDK 7.4-9.2, Abseil, Protocol Buffers |
| Python Library | Python 3.8+ | setuptools, pyproject.toml | Protocol Buffers, Capstone, NetworkX |
| Documentation | Markdown, Python | MkDocs, Doxygen | mkdocstrings, gen-files plugin |
| Tests | Python | pytest | pytest, coverage |

The project uses Git for version control and GitHub Actions for CI/CD. All development artifacts are tracked in [.gitignore:1-52]() to prevent accidental commits of build outputs.

## Development Workflow Overview

The following diagram illustrates the typical development workflow for contributing to Quokka:

```mermaid
graph TB
    subgraph "Local Development"
        Fork["Fork Repository<br/>quarkslab/quokka"]
        Clone["Clone Fork<br/>git clone"]
        Branch["Create Branch<br/>git checkout -b feature/xyz"]
        
        subgraph "C++ Development"
            FetchSDK["Run fetch_sdk script<br/>ci/fetch_sdk.sh/.bat"]
            CMakeConfig["Configure CMake<br/>cmake -B build"]
            CMakeBuild["Build Plugin<br/>cmake --build build"]
            InstallPlugin["Install to IDA<br/>cmake --install build"]
        end
        
        subgraph "Python Development"
            PySetup["Install Package<br/>pip install -e .[dev]"]
            PyTest["Run Tests<br/>pytest tests/python"]
            PyLint["Check Code<br/>ruff, mypy (optional)"]
        end
        
        subgraph "Documentation"
            DocBuild["Build Docs<br/>mkdocs build"]
            DocServe["Preview Docs<br/>mkdocs serve"]
        end
    end
    
    subgraph "Submission"
        Commit["Commit Changes<br/>git commit"]
        Push["Push to Fork<br/>git push origin"]
        PR["Create Pull Request<br/>GitHub"]
    end
    
    subgraph "CI Validation"
        CIBuild["Build Matrix<br/>3 OS × 12 SDK"]
        CITest["Python Tests<br/>pytest"]
        CISec["Security Scan<br/>zizmor"]
        CIDoc["Doc Build<br/>mkdocs"]
    end
    
    Fork --> Clone
    Clone --> Branch
    
    Branch --> FetchSDK
    Branch --> PySetup
    Branch --> DocBuild
    
    FetchSDK --> CMakeConfig
    CMakeConfig --> CMakeBuild
    CMakeBuild --> InstallPlugin
    
    PySetup --> PyTest
    PyTest --> PyLint
    
    DocBuild --> DocServe
    
    InstallPlugin --> Commit
    PyLint --> Commit
    DocServe --> Commit
    
    Commit --> Push
    Push --> PR
    
    PR --> CIBuild
    PR --> CITest
    PR --> CISec
    PR --> CIDoc
```

**Sources:** [.gitignore:1-52](), [mkdocs.yml:1-79]()

## Project Structure

The repository is organized into distinct directories for different components:

```mermaid
graph TB
    subgraph "Root Directory"
        Root["quokka/"]
    end
    
    subgraph "C++ Source"
        SrcDir["src/<br/>Plugin Implementation"]
        IncludeDir["include/<br/>C++ Headers"]
        ProtoDir["proto/<br/>quokka.proto"]
    end
    
    subgraph "Python Source"
        PyBindings["bindings/python/quokka/<br/>Python Library"]
        PyTests["tests/python/<br/>Unit Tests"]
    end
    
    subgraph "Build System"
        CMakeRoot["CMakeLists.txt<br/>Root Configuration"]
        CMakeModules["cmake/<br/>FindIdaSdk.cmake"]
        PyProject["pyproject.toml<br/>Python Package Config"]
        SetupPy["setup.py<br/>Build Script"]
    end
    
    subgraph "CI/CD"
        Workflows[".github/workflows/<br/>build.yml, python.yml<br/>release.yml, doc.yml"]
        CIScripts["ci/<br/>fetch_sdk scripts"]
    end
    
    subgraph "Documentation"
        DocsDir["docs/<br/>Markdown Documentation"]
        MkDocs["mkdocs.yml<br/>Site Configuration"]
        GenRef["docs/gen_ref_pages.py<br/>API Reference Generator"]
        Doxygen["doxygen_template.cfg<br/>C++ Documentation"]
    end
    
    subgraph "Dependencies (gitignored)"
        ThirdParty["third_party/idasdk*/<br/>IDA SDKs"]
        BuildArtifacts["build*/<br/>CMake Build Outputs"]
        SiteDir["site/<br/>Generated Docs"]
    end
    
    Root --> SrcDir
    Root --> IncludeDir
    Root --> ProtoDir
    Root --> PyBindings
    Root --> PyTests
    Root --> CMakeRoot
    Root --> CMakeModules
    Root --> PyProject
    Root --> SetupPy
    Root --> Workflows
    Root --> CIScripts
    Root --> DocsDir
    Root --> MkDocs
    Root --> GenRef
    Root --> Doxygen
    Root --> ThirdParty
    Root --> BuildArtifacts
    Root --> SiteDir
```

**Sources:** [.gitignore:1-52]()

Detailed coverage of the project structure is provided in [Project Structure](#6.1).

## Key Development Areas

### C++ IDA Plugin Development

The IDA plugin is written in C++17 and uses the IDA SDK to export binary information. Development involves:

1. **SDK Acquisition**: The IDA SDK is not included in the repository. Use `ci/fetch_sdk.sh` (Linux/macOS) or `ci/fetch_sdk.bat` (Windows) to download the required SDK version from Quarkslab servers.

2. **Build Configuration**: The CMake build system automatically detects the IDA SDK using `cmake/FindIdaSdk.cmake`. Multiple SDK versions can coexist in `third_party/idasdk*/` directories.

3. **Plugin Architecture**: The plugin entry point is defined in `src/Quokka.cpp`, which implements the IDA plugin interface (`PLUGIN` structure with `init()`, `run()`, `term()` methods).

4. **Testing**: C++ plugin testing requires manual validation with IDA Pro, as automated testing of IDA plugins is not feasible. CI validates that the plugin compiles successfully across all supported SDK versions.

For detailed IDA plugin architecture, see [IDA Plugin (C++)](#2).

### Python Library Development

The Python library provides the API for loading and analyzing `.quokka` exports. Development workflow:

1. **Editable Installation**: Install the package in development mode with test dependencies:
   ```bash
   pip install -e .[dev]
   ```

2. **Code Organization**: The Python source is located in `bindings/python/quokka/`. Key modules include:
   - `program.py`: `Program` class (main entry point)
   - `function.py`: `Function`, `Chunk`, `SuperChunk` classes
   - `block.py`: `Block` class
   - `instruction.py`: `Instruction` class
   - `data.py`: `Data`, `Structure` classes

3. **Protocol Buffer Bindings**: The `quokka_pb2.py` file is auto-generated from `proto/quokka.proto` during build. Do not edit it manually.

4. **Testing**: Run unit tests with pytest:
   ```bash
   pytest tests/python/
   ```

For Python library details, see [Python Library](#3).

### Documentation Development

Quokka uses a dual documentation system:

1. **MkDocs for User Documentation**: Markdown files in `docs/` are built into a static site using MkDocs with the Material theme. Configuration is in [mkdocs.yml:1-79]().

2. **mkdocstrings for Python API Reference**: The [docs/gen_ref_pages.py:1-34]() script automatically generates Python API documentation from docstrings.

3. **Doxygen for C++ API Reference**: C++ documentation is generated from inline comments using Doxygen, configured in `doxygen_template.cfg`.

4. **Local Preview**:
   ```bash
   mkdocs serve
   ```
   This serves the documentation at `http://localhost:8000/`.

For comprehensive documentation system details, see [Documentation System](#6.2).

## Testing Infrastructure

Testing is primarily focused on the Python library:

```mermaid
graph LR
    subgraph "Test Execution"
        Pytest["pytest<br/>Test Runner"]
        TestFiles["tests/python/*.py<br/>Unit Tests"]
    end
    
    subgraph "Test Fixtures"
        QuokkaFile["tests/python/qb-crackme.quokka<br/>Test Export"]
        BinaryFile["tests/python/qb-crackme<br/>Test Binary"]
    end
    
    subgraph "Test Configuration"
        PytestIni["pytest.ini<br/>Configuration"]
        PyprojectToml["pyproject.toml<br/>Test Dependencies"]
    end
    
    subgraph "CI Integration"
        PythonYml[".github/workflows/python.yml<br/>CI Test Workflow"]
    end
    
    Pytest --> TestFiles
    TestFiles --> QuokkaFile
    TestFiles --> BinaryFile
    Pytest --> PytestIni
    PyprojectToml --> Pytest
    PythonYml --> Pytest
```

**Sources:** [.gitignore:32-42]()

The test suite includes:

- Unit tests for core Python classes (`Program`, `Function`, `Block`, `Instruction`)
- Integration tests using the `qb-crackme` test binary
- CI validation on every pull request via [.github/workflows/python.yml]()

For detailed testing documentation, see [Testing](#6.3).

## Common Development Tasks

### Adding a New Field to the Export

When adding a new field to the `.quokka` export format:

1. **Modify Protocol Buffer Schema**: Update `proto/quokka.proto` with the new field.

2. **Update C++ Exporter**: Modify the relevant exporter in `src/` (e.g., `src/ExportFunctions.cpp`, `src/ExportStructures.cpp`) to populate the new field.

3. **Regenerate Protobuf Code**: Both C++ and Python protobuf code is auto-generated during build. For manual regeneration:
   ```bash
   # C++: handled by CMake
   cmake --build build
   
   # Python: handled by setup.py
   python setup.py build
   ```

4. **Update Python API**: Add accessor methods or properties to the relevant Python class in `bindings/python/quokka/`.

5. **Update Tests**: Add test cases to validate the new field is correctly exported and accessible.

6. **Document the Change**: Update relevant documentation in `docs/` and add docstrings to new Python methods.

### Updating IDA SDK Support

To add support for a new IDA SDK version:

1. **Update SDK Lockfile**: Add the new SDK entry to `ci/sdk_lockfile` with download URL and SHA256 hash.

2. **Update CMake Configuration**: Ensure `cmake/FindIdaSdk.cmake` can detect the new SDK version.

3. **Update CI Matrix**: Add the new SDK version to the build matrix in [.github/workflows/build.yml]().

4. **Test Compatibility**: Verify that the plugin compiles and runs with the new SDK version.

5. **Update Documentation**: Update version compatibility information in documentation.

### Building Documentation Locally

To build and preview documentation:

```bash
# Install documentation dependencies
pip install -e .[doc]

# Build and serve documentation
mkdocs serve

# Build documentation only (outputs to site/)
mkdocs build
```

The documentation is automatically deployed to GitHub Pages on every push to `main` via [.github/workflows/doc.yml]().

## Build Artifacts and Caching

The [.gitignore:1-52]() file specifies which build artifacts are excluded from version control:

| Pattern | Description |
|---------|-------------|
| `third_party/idasdk*/` | Downloaded IDA SDKs |
| `build*/` | CMake build directories |
| `dist/`, `*.egg-info/` | Python distribution artifacts |
| `site/` | Generated documentation site |
| `__pycache__/`, `*.pyc` | Python bytecode |
| `.pytest_cache/` | pytest cache |
| `docs/reference/python/` | Auto-generated API reference |

These directories are recreated during the build process and should never be committed.

## Development Roadmap

The project maintains a roadmap of planned features and improvements in [docs/roadmap.md:1-52](). Key areas of future development include:

- **Export Information**: Types, stack variables, decompiler output ([docs/roadmap.md:8-18]())
- **Refactoring**: Reference manager rewrite, function chunk interface removal ([docs/roadmap.md:20-33]())
- **Disassembler Support**: Ghidra and Binary Ninja exporters ([docs/roadmap.md:34-38]())
- **Documentation**: Export modes documentation ([docs/roadmap.md:48-51]())

Contributors are encouraged to review the roadmap and contribute to these initiatives. Open an issue on GitHub to discuss new feature requests or propose changes to the roadmap.

## Development Workflow Checklist

Before submitting a pull request, ensure:

- [ ] Code follows project style conventions
- [ ] New features include appropriate tests
- [ ] All tests pass locally (`pytest tests/python/`)
- [ ] Documentation is updated for user-facing changes
- [ ] Commit messages are clear and descriptive
- [ ] Branch is rebased on latest `main`
- [ ] CI checks pass (automatic on PR submission)

For detailed contributing guidelines, see [Contributing Guidelines](#6.4).

**Sources:** [mkdocs.yml:1-79](), [.gitignore:1-52](), [docs/roadmap.md:1-52](), [docs/gen_ref_pages.py:1-34]()

---

