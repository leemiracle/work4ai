<!-- source: DeepWiki mcp.deepwiki.com · repo Grid2op/grid2op · page 9 Development and Testing · fetched 2026-11-13 -->

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [Dockerfile](Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [docs/conf.py](docs/conf.py)
- [grid2op/__init__.py](grid2op/__init__.py)
- [grid2op/tests/helper_list_test.py](grid2op/tests/helper_list_test.py)
- [grid2op/tests/test_BackendAction.py](grid2op/tests/test_BackendAction.py)
- [grid2op/tests/test_soft_overflows.py](grid2op/tests/test_soft_overflows.py)
- [setup.py](setup.py)
- [utils/make_release.py](utils/make_release.py)
- [utils/templateDockerFile](utils/templateDockerFile)
- [utils/templateDockerFile_light](utils/templateDockerFile_light)
- [utils/templateDockerFile_test](utils/templateDockerFile_test)

</details>



This page covers the development infrastructure, testing framework, and deployment processes for Grid2Op. It provides information for developers contributing to the codebase, maintainers managing releases, and users who need to understand the testing and build systems.

For information about the package structure and dependencies from a user perspective, see [Package Structure and Dependencies](#9.1). For details about the testing framework and how to run tests, see [Testing Framework](#9.2).

## Package Structure and Dependencies

Grid2Op is organized as a standard Python package with comprehensive dependency management and build configuration defined in `setup.py`. The package supports multiple installation modes through extras requirements.

### Core Dependencies

The package defines several categories of dependencies:

| Category | Purpose | Key Dependencies |
|----------|---------|------------------|
| `required` | Core functionality | `numpy`, `scipy`, `pandas`, `pandapower`, `tqdm`, `networkx` |
| `optional` | Enhanced features | `matplotlib`, `plotly`, `numba`, `lightsim2grid`, `gymnasium` |
| `test` | Testing infrastructure | `lightsim2grid`, `numba`, `gymnasium`, `nbconvert` |
| `docs` | Documentation generation | `sphinx`, `numpydoc`, `sphinx-rtd-theme` |
| `gym` | Legacy OpenAI Gym support | `gym>=0.17.2` |

The dependency management includes Python version-specific handling, particularly for Python 3.7 compatibility and Python 3.12 adjustments where certain packages may not be available.

### Console Scripts and Entry Points

Grid2Op provides several command-line utilities defined in the entry points:

```mermaid
graph TB
    subgraph "Console Scripts"
        MAIN["grid2op.main"]
        DOWNLOAD["grid2op.download"]
        REPLAY["grid2op.replay"]
        TESTINSTALL["grid2op.testinstall"]
    end
    
    subgraph "Command Line Module"
        CMDLINE["grid2op.command_line"]
    end
    
    MAIN --> CMDLINE
    DOWNLOAD --> CMDLINE
    REPLAY --> CMDLINE
    TESTINSTALL --> CMDLINE
```

### Test Suite Configuration

The package includes a custom test suite discovery mechanism that automatically finds and runs tests from the `grid2op/tests` directory using the pattern `test_*.py`.

Sources: [setup.py:15-18](), [setup.py:24-126]()

## Testing Framework

Grid2Op employs a comprehensive testing framework built on Python's `unittest` module with custom test discovery and execution patterns.

### Test Discovery and Execution

The testing system uses a custom test suite function that discovers tests from the `grid2op/tests` directory:

```mermaid
graph TB
    subgraph "Test Discovery"
        LOADER["unittest.TestLoader"]
        DISCOVER["discover('grid2op/tests', pattern='test_*.py')"]
        SUITE["test_suite"]
    end
    
    subgraph "Test Execution"
        SETUP["setUp()"]
        TEARDOWN["tearDown()"]
        TESTCASE["TestCase methods"]
    end
    
    LOADER --> DISCOVER
    DISCOVER --> SUITE
    SUITE --> SETUP
    SETUP --> TESTCASE
    TESTCASE --> TEARDOWN
```

### Test Patterns and Conventions

The codebase follows specific testing patterns, as demonstrated in test files:

**Backend Testing**: Tests like `TestXXXBus` provide comprehensive validation of backend implementations by comparing reference and test backends across multiple scenarios.

**Environment Testing**: Tests validate environment behavior through agent interactions, using both `DoNothingAgent` and `RandomAgent` for comprehensive coverage.

**Component Testing**: Individual components like `ValueStore` and `_BackendAction` have dedicated test classes that validate their core functionality.

### Test Environment Management

Test environments are created with specific configurations to ensure reproducible testing:

```python
# Pattern used in tests
with warnings.catch_warnings():
    warnings.filterwarnings("ignore")
    self.env = grid2op.make("test_environment", test=True, _add_to_name=type(self).__name__)
```

Sources: [setup.py:15-18](), [grid2op/tests/test_BackendAction.py:184-212](), [grid2op/tests/helper_list_test.py:1-19]()

## CI/CD Pipeline

Grid2Op uses GitHub Actions for continuous integration and deployment, with a comprehensive multi-platform build system.

### Build Matrix and Platforms

The CI pipeline supports multiple Python versions and operating systems:

```mermaid
graph TB
    subgraph "Build Matrix"
        LINUX["Linux (manylinux_2_28)"]
        MACOS["macOS (macos-latest)"]
        WINDOWS["Windows (windows-2019)"]
    end
    
    subgraph "Python Versions"
        PY38["Python 3.8"]
        PY39["Python 3.9"]
        PY310["Python 3.10"]
        PY311["Python 3.11"]
        PY312["Python 3.12"]
    end
    
    subgraph "Build Outputs"
        WHEEL["Wheel Packages"]
        SDIST["Source Distribution"]
        ARTIFACTS["Build Artifacts"]
    end
    
    LINUX --> PY38
    LINUX --> PY39
    LINUX --> PY310
    LINUX --> PY311
    LINUX --> PY312
    
    MACOS --> PY38
    MACOS --> PY39
    MACOS --> PY310
    MACOS --> PY311
    MACOS --> PY312
    
    WINDOWS --> PY38
    WINDOWS --> PY39
    WINDOWS --> PY310
    WINDOWS --> PY311
    WINDOWS --> PY312
    
    PY38 --> WHEEL
    PY39 --> WHEEL
    PY310 --> WHEEL
    PY311 --> WHEEL
    PY312 --> WHEEL
    
    WHEEL --> ARTIFACTS
    SDIST --> ARTIFACTS
```

### Build Process

The CI pipeline follows a structured build process:

1. **Source Checkout**: Uses `actions/checkout@v4` with submodule support
2. **Python Setup**: Configures Python environment for each version
3. **Dependency Installation**: Installs build dependencies (`pip`, `wheel`, `setuptools`)
4. **Package Building**: Executes `python setup.py bdist_wheel`
5. **Installation Testing**: Verifies the built package can be imported
6. **Artifact Collection**: Uploads wheels and source distributions

### Automatic Class Generation Testing

A specialized test job validates that Grid2Op's automatic class generation works across different platforms:

```mermaid
graph LR
    subgraph "Auto Class Test"
        CHECKOUT["Checkout Sources"]
        SETUP["Setup Python"]
        BUILD["Build Package"]
        INSTALL["Install Package"]
        TEST["Test Auto Generation"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> BUILD
    BUILD --> INSTALL
    INSTALL --> TEST
```

This test runs `python -m unittest grid2op/tests/automatic_classes.py -f` to ensure the dynamic class generation system works properly.

Sources: [.github/workflows/main.yml:1-277]()

## Documentation System

Grid2Op uses Sphinx for documentation generation with a comprehensive configuration supporting multiple output formats and extensions.

### Sphinx Configuration

The documentation system is configured in `docs/conf.py` with the following key components:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Extensions | Feature support | `sphinx.ext.autodoc`, `sphinx.ext.napoleon`, `sphinx_rtd_theme` |
| Theme | Visual presentation | `sphinx_rtd_theme` with custom CSS |
| Auto-documentation | API reference | `autodocsumm` for module summaries |
| Math rendering | LaTeX support | `sphinx.ext.imgmath` |

### Documentation Build Process

```mermaid
graph TB
    subgraph "Documentation Sources"
        RST["RST Files"]
        DOCSTRINGS["Python Docstrings"]
        CONFIG["docs/conf.py"]
    end
    
    subgraph "Sphinx Processing"
        AUTODOC["sphinx.ext.autodoc"]
        NAPOLEON["sphinx.ext.napoleon"]
        THEME["sphinx_rtd_theme"]
    end
    
    subgraph "Output Formats"
        HTML["HTML Documentation"]
        PDF["PDF Documentation"]
    end
    
    RST --> AUTODOC
    DOCSTRINGS --> AUTODOC
    CONFIG --> AUTODOC
    AUTODOC --> NAPOLEON
    NAPOLEON --> THEME
    THEME --> HTML
    THEME --> PDF
```

### Version Management

Documentation versions are automatically managed through the configuration, with version numbers extracted from the main package and formatted appropriately for documentation display.

Sources: [docs/conf.py:1-89]()

## Release Management

Grid2Op includes sophisticated release management tools that automate version updates, Docker image creation, and release artifact generation.

### Version Update Process

The release process is managed by `utils/make_release.py`, which performs coordinated updates across multiple files:

```mermaid
graph TB
    subgraph "Version Update Targets"
        SETUP["setup.py"]
        INIT["grid2op/__init__.py"]
        DOCS["docs/conf.py"]
        DOCKER["Dockerfile"]
    end
    
    subgraph "Release Process"
        VALIDATE["Version Validation"]
        UPDATE["File Updates"]
        STAGE["Git Staging"]
        GENERATE["Test Data Generation"]
    end
    
    subgraph "Docker Images"
        STANDARD["Standard Image"]
        LIGHT["Light Image"]
        TEST["Test Image"]
    end
    
    VALIDATE --> UPDATE
    UPDATE --> SETUP
    UPDATE --> INIT
    UPDATE --> DOCS
    UPDATE --> DOCKER
    UPDATE --> STAGE
    STAGE --> GENERATE
    GENERATE --> STANDARD
    GENERATE --> LIGHT
    GENERATE --> TEST
```

### Docker Image Management

The system maintains multiple Docker image variants through template files:

| Template | Purpose | Features |
|----------|---------|----------|
| `templateDockerFile` | Standard release | Full installation with optional dependencies |
| `templateDockerFile_light` | Lightweight | Minimal installation |
| `templateDockerFile_test` | Development | Editable installation for testing |

### Release Validation

The release system includes comprehensive validation:

- **Version Format Validation**: Ensures semantic versioning compliance
- **Version Progression**: Prevents downgrade releases
- **Pre-release Detection**: Handles release candidates and development versions
- **Test Data Generation**: Creates compatibility test data for each release

### Automated Release Workflow

```mermaid
graph LR
    subgraph "Pre-Release Steps"
        VERSION["Version Input"]
        VALIDATE["Validation"]
        UPDATE["File Updates"]
    end
    
    subgraph "Release Actions"
        COMMIT["Git Commit"]
        TAG["Git Tag"]
        BUILD["Docker Build"]
        PUSH["Docker Push"]
    end
    
    VERSION --> VALIDATE
    VALIDATE --> UPDATE
    UPDATE --> COMMIT
    COMMIT --> TAG
    TAG --> BUILD
    BUILD --> PUSH
```

Sources: [utils/make_release.py:1-236](), [utils/templateDockerFile:1-44](), [utils/templateDockerFile_light:1-44](), [utils/templateDockerFile_test:1-40]()

## Development Tools and Utilities

Grid2Op provides several utilities to support development and testing workflows.

### Container Support

The project includes comprehensive Docker support for different development scenarios:

**Development Container**: Based on Python 3.8 with full development environment setup, including build tools and Git access.

**Testing Container**: Configured for running tests in isolated environments with all test dependencies.

**Production Container**: Optimized for deployment with minimal dependencies.

### Package Management

The package includes sophisticated dependency management with conditional requirements based on Python version and platform capabilities. The `MANIFEST.in` file controls package distribution, excluding test files and Python cache directories while including essential data files.

### Development Scripts

The `helper_list_test.py` utility provides test discovery and listing capabilities, allowing developers to enumerate available tests programmatically.

Sources: [Dockerfile:1-44](), [MANIFEST.in:1-6](), [grid2op/tests/helper_list_test.py:1-19]()

---

