<!-- source: DeepWiki mcp.deepwiki.com · repo getzep/zep · page 7 Development Guide · fetched 2026-11-22 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidance for developers contributing to Zep integrations and working with the core platform. It covers the development environment setup, CI/CD pipeline architecture, testing strategies, and release processes for the modular integration packages.

For general project structure information, see [Project Structure](#6). For specific integration documentation, see [AI Framework Integrations](#3). For contributing workflow basics, see [Contributing](#5.1).

## Development Environment Overview

Zep uses a modular development approach with separate integration packages for different AI frameworks. The codebase is organized as a UV workspace with independent packages that can be developed, tested, and released separately.

### Development Workflow Architecture

```mermaid
flowchart TD
    subgraph "Local Development"
        Fork["Fork Repository"]
        Clone["Clone Fork Locally"]
        Branch["Create Feature Branch"]
        Code["Implement Changes"]
        LocalTest["Run Local Tests"]
    end
    
    subgraph "Package Structure"
        Workspace["UV Workspace Root"]
        IntegrationDir["integrations/python/"]
        ZepAutogen["zep_autogen/"]
        ZepCrewai["zep_crewai/"]
        ZepLivekit["zep_livekit/"]
        
        Workspace --> IntegrationDir
        IntegrationDir --> ZepAutogen
        IntegrationDir --> ZepCrewai
        IntegrationDir --> ZepLivekit
    end
    
    subgraph "Testing Pipeline"
        PathsFilter["dorny/paths-filter"]
        DetectChanges["detect-changes job"]
        TestMatrix["Matrix: python 3.10-3.13"]
        TestIntegration["test-integration action"]
    end
    
    subgraph "Release Pipeline"
        ReleasePublished["Release Published Event"]
        WorkflowDispatch["workflow_dispatch"]
        DetectPackage["detect-package job"]
        BuildJob["build job"]
        PublishJob["publish job"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> LocalTest
    LocalTest --> PathsFilter
    
    PathsFilter --> DetectChanges
    DetectChanges --> TestMatrix
    TestMatrix --> TestIntegration
    
    ReleasePublished --> DetectPackage
    WorkflowDispatch --> DetectPackage
    DetectPackage --> BuildJob
    BuildJob --> PublishJob
```

Sources: [.github/workflows/test-integrations.yml:1-44](), [.github/workflows/release-integrations.yml:1-106](), [integrations/README.md:22-38]()

## Package Development Structure

Each integration package follows a standardized structure that enables consistent development and automated processing. The structure is designed to support independent development while maintaining integration consistency.

### Package Organization Pattern

```mermaid
graph TD
    subgraph "Package Root: integrations/python/zep_{framework}/"
        SrcDir["src/zep_{framework}/"]
        TestsDir["tests/"]
        ExamplesDir["examples/"]
        PyProject["pyproject.toml"]
        ReadMe["README.md"]
        ChangeLog["CHANGELOG.md"]
    end
    
    subgraph "Source Structure"
        InitPy["__init__.py"]
        MemoryPy["memory.py"]
        ExceptionsPy["exceptions.py"]
        ToolsPy["tools.py"]
        
        SrcDir --> InitPy
        SrcDir --> MemoryPy
        SrcDir --> ExceptionsPy
        SrcDir --> ToolsPy
    end
    
    subgraph "Development Commands"
        UvSync["uv sync --extra dev"]
        UvRunPytest["uv run pytest"]
        UvBuild["uv build"]
        UvRunRuff["uv run ruff check ."]
        UvRunMypy["uv run mypy src/"]
    end
    
    PyProject -.->|configures| UvSync
    TestsDir -.->|target| UvRunPytest
    SrcDir -.->|target| UvRunRuff
    SrcDir -.->|target| UvRunMypy
```

Sources: [integrations/README.md:24-38](), [integrations/README.md:44-58](), [.github/actions/test-integration/action.yml:25-45]()

## CI/CD Pipeline Architecture

The CI/CD system automatically detects changes to integration packages and runs comprehensive testing across multiple Python versions. The pipeline uses path-based filtering to optimize build times and supports both automatic and manual release workflows.

### Test Integration Pipeline

```mermaid
flowchart LR
    subgraph "Trigger Events"
        PullRequest["pull_request"]
        PushMain["push to main"]
        PathFilter["paths: integrations/python/**"]
    end
    
    subgraph "Change Detection"
        DornyPathsFilter["dorny/paths-filter@v3"]
        FilterConfig["filters:\n- autogen: zep_autogen/**\n- crewai: zep_crewai/**"]
        OutputChanges["outputs.packages"]
    end
    
    subgraph "Test Matrix Execution"
        MatrixPackage["matrix.package"]
        MatrixPython["matrix.python-version:\n3.10, 3.11, 3.12, 3.13"]
        TestAction["test-integration action"]
    end
    
    subgraph "Test Action Steps"
        SetupUv["astral-sh/setup-uv@v3"]
        UvPythonInstall["uv python install"]
        UvSync["uv sync --extra dev"]
        RuffCheck["uv run ruff check ."]
        RuffFormat["uv run ruff format --check ."]
        MypyCheck["uv run mypy src/"]
        PytestRun["uv run pytest tests/"]
        CovReport["--cov-report=xml"]
        CodecovUpload["codecov/codecov-action@v4"]
    end
    
    PullRequest --> PathFilter
    PushMain --> PathFilter
    PathFilter --> DornyPathsFilter
    DornyPathsFilter --> FilterConfig
    FilterConfig --> OutputChanges
    OutputChanges --> MatrixPackage
    MatrixPackage --> MatrixPython
    MatrixPython --> TestAction
    TestAction --> SetupUv
    SetupUv --> UvPythonInstall
    UvPythonInstall --> UvSync
    UvSync --> RuffCheck
    RuffCheck --> RuffFormat
    RuffFormat --> MypyCheck
    MypyCheck --> PytestRun
    PytestRun --> CovReport
    CovReport --> CodecovUpload
```

Sources: [.github/workflows/test-integrations.yml:1-44](), [.github/actions/test-integration/action.yml:1-53]()

### Release Pipeline Architecture

The release system supports both automated releases triggered by GitHub release tags and manual releases via workflow dispatch. The pipeline includes package detection, comprehensive testing, building, and publishing to PyPI.

```mermaid
flowchart TD
    subgraph "Release Triggers"
        ReleaseEvent["release: types [published]"]
        WorkflowDispatch["workflow_dispatch:\npackage: [autogen, crewai, livekit]"]
        TagPattern["Tag Pattern: zep-{package}-v*"]
    end
    
    subgraph "Package Detection Logic"
        DetectJob["detect-package job"]
        ExtractTag["BASH_REMATCH[1] from tag"]
        InputPackage["github.event.inputs.package"]
        OutputPackage["outputs.package"]
    end
    
    subgraph "Test Job"
        TestJob["test job"]
        PythonMatrix["strategy.matrix:\npython-version: [3.10-3.13]"]
        TestIntegrationCall["uses: test-integration action"]
        PackageExists["Check: zep_{package} directory"]
    end
    
    subgraph "Build Job"
        BuildJob["build job"]
        SetupUv["astral-sh/setup-uv@v3"]
        UvBuild["uv build"]
        UploadArtifacts["upload-artifact@v4:\nname: {package}-dist"]
        WorkingDir["working-directory:\nintegrations/python/zep_{package}"]
    end
    
    subgraph "Publish Job"
        PublishJob["publish job"]
        Environment["environment: release"]
        IdTokenWrite["permissions: id-token: write"]
        DownloadArtifacts["download-artifact@v4"]
        PyPIPublish["pypa/gh-action-pypi-publish@release/v1"]
        TrustedPublishing["Trusted Publishing to PyPI"]
    end
    
    ReleaseEvent --> TagPattern
    WorkflowDispatch --> InputPackage
    TagPattern --> ExtractTag
    ExtractTag --> DetectJob
    InputPackage --> DetectJob
    DetectJob --> OutputPackage
    OutputPackage --> TestJob
    TestJob --> PackageExists
    PackageExists --> TestIntegrationCall
    TestIntegrationCall --> BuildJob
    BuildJob --> WorkingDir
    WorkingDir --> UvBuild
    UvBuild --> UploadArtifacts
    UploadArtifacts --> PublishJob
    PublishJob --> IdTokenWrite
    IdTokenWrite --> DownloadArtifacts
    DownloadArtifacts --> PyPIPublish
    PyPIPublish --> TrustedPublishing
```

Sources: [.github/workflows/release-integrations.yml:3-106]()

## Testing Strategy

The testing framework implements a multi-layered approach with linting, type checking, unit testing, and coverage reporting. Tests run across Python versions 3.10 through 3.13 to ensure compatibility.

### Testing Components

| Test Type | Tool | Command | Purpose |
|-----------|------|---------|---------|
| Code Formatting | `ruff` | `uv run ruff check .` | Style consistency |
| Format Validation | `ruff` | `uv run ruff format --check .` | Format compliance |
| Type Checking | `mypy` | `uv run mypy src/` | Static type validation |
| Unit Testing | `pytest` | `uv run pytest tests/ -v` | Functional correctness |
| Coverage | `pytest-cov` | `--cov=zep_{package} --cov-report=xml` | Test completeness |
| Coverage Upload | `codecov` | `codecov/codecov-action@v4` | Coverage tracking |

### Development Testing Workflow

For local development, developers can run the complete test suite using the same commands executed in CI:

```bash
# Navigate to package directory
cd integrations/python/zep_autogen

# Install development dependencies
uv sync --extra dev

# Run complete test suite
uv run ruff check .
uv run ruff format --check .
uv run mypy src/
uv run pytest tests/ -v --cov=zep_autogen --cov-report=xml
```

Sources: [.github/actions/test-integration/action.yml:30-45](), [integrations/README.md:44-58]()

## Package Release Process

The release system uses semantic versioning with package-specific tags and supports both automated and manual release workflows. Each package is released independently to PyPI using trusted publishing.

### Release Workflow States

```mermaid
stateDiagram-v2
    [*] --> Development
    Development --> TagCreated : Create release tag
    Development --> ManualTrigger : workflow_dispatch
    
    TagCreated --> PackageDetection : Extract from zep-{package}-v*
    ManualTrigger --> PackageDetection : Use input parameter
    
    PackageDetection --> TestExecution : Matrix across Python versions
    TestExecution --> TestPassed : All tests pass
    TestExecution --> TestFailed : Any test fails
    TestFailed --> [*]
    
    TestPassed --> BuildPackage : uv build
    BuildPackage --> UploadArtifacts : Store dist/
    UploadArtifacts --> PublishPyPI : Trusted publishing
    PublishPyPI --> [*]
    
    state TestExecution {
        [*] --> LintCheck
        LintCheck --> TypeCheck
        TypeCheck --> UnitTests
        UnitTests --> CoverageReport
        CoverageReport --> [*]
    }
```

### Release Tag Format

The release system expects tags following the pattern `zep-{package}-v{version}`, where:
- `{package}` corresponds to the integration name (`autogen`, `crewai`, `livekit`)  
- `{version}` follows semantic versioning (e.g., `1.0.0`, `1.2.3-beta1`)

Examples:
- `zep-autogen-v1.0.0` - AutoGen integration version 1.0.0
- `zep-crewai-v0.2.1` - CrewAI integration version 0.2.1
- `zep-livekit-v1.1.0-alpha` - LiveKit integration pre-release

Sources: [.github/workflows/release-integrations.yml:29-37](), [.github/workflows/release-integrations.yml:87-106]()

## Development Best Practices

### Code Quality Standards

All packages must maintain consistent code quality through automated tooling:

- **Linting**: Use `ruff` for code style enforcement
- **Formatting**: Maintain consistent formatting with `ruff format`
- **Type Safety**: Include type hints and validate with `mypy`
- **Testing**: Maintain high test coverage with comprehensive unit tests
- **Documentation**: Include README, examples, and inline documentation

### Package Independence

Each integration package operates independently with its own:
- Dependency management via `pyproject.toml`
- Testing configuration and test suite
- Release versioning and changelog
- Documentation and examples
- CI/CD pipeline execution

### Development Commands Reference

| Task | Command | Context |
|------|---------|---------|
| Install dev deps | `uv sync --extra dev` | Package root |
| Run tests | `uv run pytest` | Package root |
| Check linting | `uv run ruff check .` | Package root |
| Format code | `uv run ruff format .` | Package root |
| Type check | `uv run mypy src/` | Package root |
| Build package | `uv build` | Package root |
| Install locally | `uv pip install -e .` | Package root |

Sources: [integrations/README.md:44-58](), [.github/actions/test-integration/action.yml:25-45]()

---

