<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/rlds · page 9 Development Guide · fetched 2026-11-24 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pip_package/setup.py](pip_package/setup.py)
- [rlds/tfds/BUILD.bazel](rlds/tfds/BUILD.bazel)

</details>



## Purpose and Scope

This page provides guidance for developers contributing to the RLDS library itself, including information on repository organization, build system, and development workflow. If you are looking to use RLDS in your own projects, see the [Getting Started](#2) guide. For detailed information on specific development topics, see:
- [Package Structure](#9.1) for internal module organization
- [Build System](#9.2) for Bazel build configuration
- [Development Environment](#9.3) for setting up your local development environment

This guide focuses on the technical infrastructure that supports RLDS development, testing, and release processes.

## Repository Organization

The RLDS repository is organized into several top-level directories that serve distinct purposes in the development and distribution lifecycle.

### Directory Structure

```mermaid
graph TB
    Root["rlds/ (repository root)"]
    
    RldsCore["rlds/ (package)"]
    Types["rlds/rlds_types.py"]
    Meta["rlds/metadata/"]
    Trans["rlds/transformations/"]
    Tfds["rlds/tfds/"]
    Examples["rlds/examples/"]
    
    PipPkg["pip_package/"]
    Setup["pip_package/setup.py"]
    Version["pip_package/rlds_version.py"]
    
    Docker["docker/"]
    Release["docker/release.dockerfile"]
    
    Docs["docs/"]
    
    Root --> RldsCore
    Root --> PipPkg
    Root --> Docker
    Root --> Docs
    
    RldsCore --> Types
    RldsCore --> Meta
    RldsCore --> Trans
    RldsCore --> Tfds
    RldsCore --> Examples
    
    PipPkg --> Setup
    PipPkg --> Version
    
    Docker --> Release
```

**Sources:** [pip_package/setup.py:1-89]()

### Core Package Components

The `rlds/` directory contains the main library code, organized into several modules:

| Module | Purpose | Key Files |
|--------|---------|-----------|
| `rlds/` | Core data types and public API | `rlds_types.py`, `__init__.py` |
| `rlds/metadata/` | Episode metadata standards | `metadata_types.py` |
| `rlds/transformations/` | Data processing utilities | 8 specialized modules |
| `rlds/tfds/` | TFDS integration | `config_generator.py`, `episode_writer.py` |
| `rlds/examples/` | Example notebooks | Jupyter notebooks demonstrating usage |

### Distribution Infrastructure

The `pip_package/` directory contains files needed for packaging and distribution:

- `setup.py`: Package configuration, dependencies, and metadata [pip_package/setup.py:1-89]()
- `rlds_version.py`: Centralized version number management

The `docker/` directory provides containerized development environments with all dependencies pre-installed.

**Sources:** [pip_package/setup.py:1-89]()

## Dependency Management Strategy

RLDS employs a deliberate dependency management strategy to avoid version conflicts in downstream projects.

### Core Dependencies

The library has minimal required dependencies, installed with the base package:

```python
requirements = [
    'absl-py',
    'numpy',
]
```

These are specified in [pip_package/setup.py:29-32]().

### Optional Dependencies

TensorFlow, TensorFlow Datasets, and Reverb are marked as optional dependencies:

```python
optional_requirements = [
    'tensorflow',
    'tensorflow-datasets',
    'dm-reverb'
]
```

This approach is documented in [pip_package/setup.py:34-40](), with the comment explaining the rationale: "TF is a requirement, but some of the libraries that depend on us require a specific version of TF, so we let them install it."

Users can install optional dependencies using:
```bash
pip install rlds[tensorflow]
```

This is configured in the `extras_require` parameter [pip_package/setup.py:69-71]().

### Rationale

By making TensorFlow optional, RLDS allows downstream projects to:
- Pin specific TensorFlow versions without conflicts
- Use RLDS in non-TensorFlow contexts (e.g., data analysis with NumPy only)
- Reduce installation size when TensorFlow features are not needed

**Sources:** [pip_package/setup.py:29-71]()

## Build System Overview

RLDS uses Bazel as its primary build system. Bazel provides reproducible builds, dependency management, and efficient incremental compilation.

### Build Target Structure

```mermaid
graph LR
    subgraph "rlds/tfds/"
        TfdsLib["py_library: tfds"]
        ConfigGen["py_library: config_generator"]
        EpisodeWriter["py_library: episode_writer"]
        ConfigTest["py_test: config_generator_test"]
    end
    
    subgraph "Dependencies"
        RldsTypes["//rlds:rlds_types"]
        TF["requirement('tensorflow')"]
        TFDS["requirement('tensorflow-datasets')"]
        Numpy["requirement('numpy')"]
        Absl["requirement('absl-py')"]
    end
    
    TfdsLib -->|"depends on"| ConfigGen
    ConfigGen -->|"depends on"| RldsTypes
    ConfigGen -->|"depends on"| TF
    ConfigGen -->|"depends on"| TFDS
    ConfigGen -->|"depends on"| Numpy
    
    EpisodeWriter -->|"depends on"| RldsTypes
    EpisodeWriter -->|"depends on"| TFDS
    
    ConfigTest -->|"tests"| ConfigGen
    ConfigTest -->|"depends on"| Absl
    ConfigTest -->|"depends on"| Numpy
    ConfigTest -->|"depends on"| TF
    ConfigTest -->|"depends on"| TFDS
```

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

### Key Build File Components

Each module in RLDS has a `BUILD.bazel` file defining:

1. **Library targets** (`py_library`): Define Python modules and their dependencies
   - Example: [rlds/tfds/BUILD.bazel:24-31]() defines the `tfds` library
   - Example: [rlds/tfds/BUILD.bazel:33-43]() defines `config_generator`

2. **Test targets** (`py_test`): Define unit tests
   - Example: [rlds/tfds/BUILD.bazel:55-67]() defines `config_generator_test`

3. **Dependencies**: Specify both internal (`//rlds:rlds_types`) and external (`requirement("tensorflow")`) dependencies
   - Internal dependencies use the `//` prefix for workspace-relative paths
   - External dependencies use `requirement()` loaded from `@py_deps//:requirements.bzl` [rlds/tfds/BUILD.bazel:17]()

### Visibility and Access Control

Build targets can specify visibility constraints:
```python
package(default_visibility = ["//visibility:public"])
```

This line in [rlds/tfds/BUILD.bazel:20]() makes all targets in the package publicly accessible.

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

## Development Workflow

The typical development workflow for contributing to RLDS follows this pattern:

```mermaid
graph TB
    Clone["Clone repository<br/>git clone"]
    
    Setup["Setup environment<br/>Install dependencies<br/>Configure Bazel"]
    
    Branch["Create feature branch<br/>git checkout -b feature-name"]
    
    Develop["Make code changes<br/>Edit .py files"]
    
    BuildLocal["Build locally<br/>bazel build //rlds/..."]
    
    Test["Run tests<br/>bazel test //rlds/..."]
    
    TestFail{"Tests pass?"}
    
    Lint["Code quality checks<br/>Formatting, linting"]
    
    Commit["Commit changes<br/>git commit"]
    
    PR["Create pull request<br/>GitHub"]
    
    Review["Code review"]
    
    CI["Continuous Integration<br/>Automated testing"]
    
    CIFail{"CI pass?"}
    
    Merge["Merge to main"]
    
    Clone --> Setup
    Setup --> Branch
    Branch --> Develop
    Develop --> BuildLocal
    BuildLocal --> Test
    Test --> TestFail
    TestFail -->|"No"| Develop
    TestFail -->|"Yes"| Lint
    Lint --> Commit
    Commit --> PR
    PR --> Review
    Review --> CI
    CI --> CIFail
    CIFail -->|"No"| Develop
    CIFail -->|"Yes"| Merge
```

**Sources:** [rlds/tfds/BUILD.bazel:1-68]()

## Testing Practices

RLDS follows comprehensive testing practices to ensure library reliability.

### Test Organization

Tests are co-located with source code in the same directory. For example:
- Source: `rlds/tfds/config_generator.py`
- Test: `rlds/tfds/config_generator_test.py`

This pattern is visible in [rlds/tfds/BUILD.bazel:33-43]() (library) and [rlds/tfds/BUILD.bazel:55-67]() (test).

### Test Target Configuration

Test targets in Bazel specify:

```python
py_test(
    name = "config_generator_test",
    srcs = ["config_generator_test.py"],
    python_version = "PY3",
    srcs_version = "PY3",
    deps = [
        ":config_generator",
        requirement("absl-py"),
        requirement("numpy"),
        requirement("tensorflow"),
        requirement("tensorflow-datasets"),
    ],
)
```

Key elements from [rlds/tfds/BUILD.bazel:55-67]():
- `name`: Test target identifier
- `srcs`: Test source files
- `python_version`: Required Python version
- `deps`: Test dependencies (module under test plus testing utilities)

### Running Tests

Tests can be run using Bazel commands:
```bash
# Run all tests
bazel test //rlds/...

# Run specific test
bazel test //rlds/tfds:config_generator_test

# Run tests with verbose output
bazel test //rlds/tfds:config_generator_test --test_output=all
```

**Sources:** [rlds/tfds/BUILD.bazel:55-67]()

## Version Management and Release Process

RLDS uses a centralized versioning system that supports both stable releases and nightly development builds.

### Version Number Management

The version number is centrally defined in `pip_package/rlds_version.py` and imported by `setup.py`:

```python
spec = import_util.spec_from_file_location('rlds_version', 'rlds_version.py')
rlds_version = import_util.module_from_spec(spec)
spec.loader.exec_module(rlds_version)

version = rlds_version.__version__
```

This pattern from [pip_package/setup.py:25-51]() ensures a single source of truth for version information.

### Release Types

```mermaid
graph LR
    Version["rlds_version.__version__<br/>(e.g., '0.1.8')"]
    
    StableCheck{"--nightly flag?"}
    
    StableVersion["Stable Release<br/>version = '0.1.8'"]
    
    NightlyVersion["Nightly Release<br/>version = '0.1.8.dev20240115'"]
    
    PyPI["Upload to PyPI<br/>pip install rlds"]
    
    Version --> StableCheck
    StableCheck -->|"No"| StableVersion
    StableCheck -->|"Yes"| NightlyVersion
    
    StableVersion --> PyPI
    NightlyVersion --> PyPI
```

**Sources:** [pip_package/setup.py:25-57]()

### Nightly Builds

Nightly builds append a development suffix to the version:

```python
if '--nightly' in sys.argv:
  sys.argv.remove('--nightly')
  version += '.dev' + datetime.datetime.now().strftime('%Y%m%d')
```

This code from [pip_package/setup.py:54-56]() creates versions like `0.1.8.dev20240115`, allowing users to test latest changes before stable releases.

### Package Metadata

The `setup()` function defines package metadata for PyPI [pip_package/setup.py:58-88]():

| Field | Purpose |
|-------|---------|
| `name` | Package name on PyPI (`'rlds'`) |
| `version` | Semantic version number |
| `description` | Short package description |
| `long_description` | Detailed description (Markdown format) |
| `author` | Package maintainer (`'Google Research'`) |
| `license` | Software license (`'Apache License, Version 2.0'`) |
| `keywords` | Search keywords for PyPI |
| `packages` | Python packages to include (via `find_packages()`) |
| `install_requires` | Required dependencies |
| `extras_require` | Optional dependency groups |
| `classifiers` | PyPI classifiers (development status, audience, topics) |

**Sources:** [pip_package/setup.py:58-88]()

## Package Distribution

RLDS supports multiple distribution channels and build systems to accommodate different development workflows.

### Distribution Channels

```mermaid
graph TB
    Source["Source Code<br/>(GitHub)"]
    
    BazelBuild["Bazel Build<br/>Internal Google workflow"]
    
    SetupBuild["setup.py<br/>External distribution"]
    
    PyPIStable["PyPI (Stable)<br/>pip install rlds"]
    
    PyPINightly["PyPI (Nightly)<br/>pip install rlds<br/>(dev builds)"]
    
    GitHub["GitHub Source<br/>git clone"]
    
    Source --> BazelBuild
    Source --> SetupBuild
    Source --> GitHub
    
    SetupBuild --> PyPIStable
    SetupBuild --> PyPINightly
```

**Sources:** [pip_package/setup.py:1-89]()

### Development vs Production Builds

The build system supports both development and production use cases:

**Development (Bazel)**:
- Used for internal development and testing
- Manages dependencies through `@py_deps//:requirements.bzl` [rlds/tfds/BUILD.bazel:17]()
- Provides fine-grained build targets for selective compilation
- Enables efficient incremental builds

**Production (setup.py)**:
- Used for PyPI distribution
- Manages dependencies through `install_requires` and `extras_require` [pip_package/setup.py:29-71]()
- Produces wheel packages for end users
- Supports both stable and nightly releases

This dual-system approach allows RLDS to integrate with Google's internal infrastructure while remaining accessible to external users.

**Sources:** [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

## Contributing Guidelines

When contributing to RLDS, developers should:

1. **Maintain minimal dependencies**: Avoid adding new required dependencies; prefer optional dependencies when possible
2. **Write comprehensive tests**: Every new feature should have corresponding test coverage
3. **Follow existing patterns**: Use Bazel build file patterns consistent with existing modules
4. **Document changes**: Update relevant wiki pages and docstrings
5. **Maintain backward compatibility**: RLDS is used by downstream projects; breaking changes require careful coordination

For detailed information on setting up your development environment, see [Development Environment](#9.3). For information on the internal package structure and module relationships, see [Package Structure](#9.1).

**Sources:** [pip_package/setup.py:1-89](), [rlds/tfds/BUILD.bazel:1-68]()

---

