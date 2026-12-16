<!-- source: DeepWiki mcp.deepwiki.com · repo Rikorose/DeepFilterNet · page 8 Development and CI/CD · fetched 2026-11-25 -->

# Development and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/dependabot.yml](.github/dependabot.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/python_lint.yml](.github/workflows/python_lint.yml)
- [.github/workflows/rust_lint.yml](.github/workflows/rust_lint.yml)
- [.github/workflows/test_df.yml](.github/workflows/test_df.yml)
- [.github/workflows/test_pypi_release.yml](.github/workflows/test_pypi_release.yml)
- [DeepFilterNet/requirements_dnsmos.txt](DeepFilterNet/requirements_dnsmos.txt)

</details>



This page documents the development processes, continuous integration, and continuous deployment infrastructure for the DeepFilterNet project. It provides information for developers contributing to the codebase, including how testing is performed, how code quality is maintained, and how releases are managed. For information about the testing framework specifically, see [Testing Framework](#8.1).

## Development Overview

DeepFilterNet employs a comprehensive development workflow that combines Rust and Python components with robust CI/CD pipelines to ensure high-quality releases across multiple platforms and deployment targets.

```mermaid
flowchart TD
    subgraph "Development Process"
        PR["Pull Request"] --> CITests["CI Tests"]
        CITests --> CodeReview["Code Review"]
        CodeReview --> Merge["Merge to Main"]
        Merge --> ReleaseTag["Release Tag"]
        ReleaseTag --> Deployment["Deployment"]
    end

    subgraph "Quality Checks"
        direction LR
        RustLint["Rust Linting\n(fmt, clippy)"]
        PythonLint["Python Linting\n(flake8, black, isort)"]
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        PerformanceTests["Performance Tests\n(DNSMOS metrics)"]
    end

    PR --> RustLint
    PR --> PythonLint
    PR --> UnitTests
    PR --> IntegrationTests
    PR --> PerformanceTests
```

Sources: [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [.github/workflows/test_df.yml]()

## CI/CD Infrastructure

DeepFilterNet uses GitHub Actions for all continuous integration and deployment processes. The CI/CD infrastructure is designed to support the hybrid Rust/Python architecture of the project while ensuring consistent quality across all deployment targets.

```mermaid
flowchart TD
    subgraph "CI Workflows"
        PushEvents["Push Events"] --> RustCI["Rust CI"]
        PushEvents --> PythonCI["Python CI"]
        PushEvents --> TestDF["Test DF"]
        
        PR["Pull Requests"] --> RustCI
        PR --> PythonCI
        PR --> TestDF
        
        Schedule["Scheduled Runs"] --> RustCI
        Schedule --> PythonCI
        Schedule --> TestDF
        Schedule --> TestPyPI["Test PyPI Release"]
    end
    
    subgraph "CD Workflows"
        TagPush["Tag Push\n(v*.*.*)"] --> CreateRelease["Create GitHub Release"]
        CreateRelease --> BuildArtifacts["Build Artifacts"]
        BuildArtifacts --> PublishPyPI["Publish to PyPI"]
        BuildArtifacts --> PublishGitHub["Publish to GitHub Releases"]
        
        Manual["Manual Trigger"] --> CreateRelease
    end
    
    RustCI --> |"Success"| MergePR["Merge PR"]
    PythonCI --> |"Success"| MergePR
    TestDF --> |"Success"| MergePR
    
    MergePR --> TagPush
```

Sources: [.github/workflows/publish.yml](), [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml](), [.github/workflows/test_pypi_release.yml]()

## Continuous Integration

### Rust CI

The Rust CI process ensures code quality through linting and testing of the Rust components of DeepFilterNet.

```mermaid
flowchart LR
    subgraph "Rust CI Pipeline"
        direction TB
        CodePush["Code Push"] --> FmtCheck["rustfmt Check"]
        CodePush --> ClippyCheck["Clippy Check"]
        CodePush --> TestRun["Run Tests"]
        CodePush --> BuildCheck["Build Check"]
        
        FmtCheck --> |"Success"| QualityAssured["Quality Assured"]
        ClippyCheck --> |"Success"| QualityAssured
        TestRun --> |"Success"| QualityAssured
        BuildCheck --> |"Success"| QualityAssured
    end
```

The Rust CI performs the following checks:
- **Formatting**: Ensures code follows the standard Rust formatting conventions using `rustfmt`
- **Linting**: Uses `clippy` to find potential issues, with warnings treated as errors (`-D warnings`)
- **Testing**: Runs tests for the Rust components with `--all-features`
- **Building**: Verifies that all packages build properly

Sources: [.github/workflows/rust_lint.yml:12-58]()

### Python CI

The Python CI process ensures code quality through linting and formatting checks of the Python components.

```mermaid
flowchart LR
    subgraph "Python CI Pipeline"
        direction TB
        CodePush["Code Push"] --> Flake8["Flake8 Check"]
        CodePush --> Black["Black Check"]
        CodePush --> Isort["Isort Check"]
        
        Flake8 --> |"Success"| QualityAssured["Quality Assured"]
        Black --> |"Success"| QualityAssured
        Isort --> |"Success"| QualityAssured
    end
```

The Python CI performs the following checks:
- **Flake8**: Checks for PEP 8 compliance and common programming errors
- **Black**: Verifies code is formatted according to Black's style
- **Isort**: Checks that imports are properly sorted and grouped

Sources: [.github/workflows/python_lint.yml:12-34]()

### Functional Testing

The functional testing workflow verifies that DeepFilterNet performs as expected on actual audio data.

```mermaid
flowchart TD
    subgraph "Functional Testing"
        TestInput["Test Audio Input"] --> PythonAPI["Python API Test"]
        TestInput --> RustAPI["Rust API Test"]
        
        PythonAPI --> MetricsCheck["Check DNSMOS Metrics"]
        RustAPI --> MetricsCheck
        
        MetricsCheck --> |"Pass"| TestPass["Test Passed"]
        MetricsCheck --> |"Fail"| TestFail["Test Failed"]
    end
```

The functional testing:
1. Tests the Python CLI (`deepFilter`) on sample audio data with different models (DeepFilterNet, DeepFilterNet2, DeepFilterNet3)
2. Tests the Rust CLI (`deep-filter`) with ONNX models
3. Verifies the enhanced audio quality using DNSMOS metrics (overall, signal, background noise, and distortion scores)

Sources: [.github/workflows/test_df.yml:131-153]()

## Continuous Deployment

DeepFilterNet's CD process automatically builds and publishes packages and binaries to both PyPI and GitHub Releases when a version tag is pushed.

### Release Artifacts

```mermaid
flowchart TD
    subgraph "DeepFilterNet Release Artifacts"
        Release["Version Tag Release"] --> PyPI["PyPI Packages"]
        Release --> GitHubReleases["GitHub Releases"]
        
        subgraph "PyPI Packages"
            DeepFilterLib["DeepFilterLib"]
            DeepFilterDataLoader["DeepFilterDataLoader"]
            DeepFilterNet["DeepFilterNet"]
        end
        
        subgraph "GitHub Releases"
            DeepFilterBinaries["deep-filter Binaries"]
            LADSPAPlugins["LADSPA Plugins"]
        end
    end
```

Sources: [.github/workflows/publish.yml:14-48](), [.github/workflows/publish.yml:49-192](), [.github/workflows/publish.yml:293-387](), [.github/workflows/publish.yml:388-482]()

### Build Matrix

The CD pipeline uses a build matrix to create artifacts for multiple platforms, architectures, and Python versions:

| Component | Python Versions | Platforms |
|-----------|----------------|-----------|
| PyDF (DeepFilterLib) | 3.8, 3.9, 3.10, 3.11 | Linux (x86_64, aarch64), macOS (x86_64, aarch64), Windows |
| PyDF-data (DeepFilterDataLoader) | 3.8, 3.9, 3.10, 3.11 | Linux (x86_64) |
| DeepFilterNet | n/a (pure Python) | All platforms |
| deep-filter binary | n/a | Linux (x86_64, armv7, aarch64), macOS (x86_64, aarch64), Windows |
| LADSPA Plugin | n/a | Linux (x86_64, armv7, aarch64), Windows |

Sources: [.github/workflows/publish.yml:54-103](), [.github/workflows/publish.yml:313-333](), [.github/workflows/publish.yml:404-435]()

## Release Process

The release process is triggered either automatically when a version tag (matching `v*[0-9]+.[0-9]+.[0-9]+`) is pushed or manually through workflow dispatch.

```mermaid
sequenceDiagram
    participant Developer
    participant GitHub
    participant PyPI
    
    Developer->>GitHub: Push Version Tag
    GitHub->>GitHub: Create Draft Release
    
    par Build Python Packages
        GitHub->>GitHub: Build Python Wheels (PyDF, PyDF-data)
        GitHub->>GitHub: Build DeepFilterNet Package
    and Build Binaries
        GitHub->>GitHub: Build deep-filter binaries
        GitHub->>GitHub: Build LADSPA plugins
    end
    
    GitHub->>PyPI: Publish Python Packages
    GitHub->>GitHub: Upload Binaries to Release
    GitHub->>Developer: Notify Release Complete
```

The release process includes:

1. **Versioning**: The version is extracted from the `libDF/Cargo.toml` manifest
2. **Release Creation**: A draft GitHub release is created
3. **Artifact Building**:
   - Python wheels for PyDF and PyDF-data for multiple platforms and Python versions
   - Pure Python package for DeepFilterNet
   - Rust binaries for deep-filter CLI
   - LADSPA plugin libraries
4. **Publishing**:
   - Python packages published to PyPI
   - Binaries and plugins uploaded to GitHub Releases

Sources: [.github/workflows/publish.yml:14-48](), [.github/workflows/publish.yml:213-242]()

## Dependency Management

DeepFilterNet uses Dependabot for automated dependency updates:

```mermaid
flowchart LR
    subgraph "Dependency Management"
        Dependabot["GitHub Dependabot"] --> RustDeps["Rust Dependencies"]
        Dependabot --> PythonDeps["Python Dependencies"]
        Dependabot --> ActionsDeps["GitHub Actions"]
        
        RustDeps --> PRs["Pull Requests"]
        PythonDeps --> PRs
        ActionsDeps --> PRs
        
        PRs --> CI["CI Checks"]
        CI --> |"Pass"| Merge["Merge"]
    end
```

Dependabot is configured to:
- Update Cargo dependencies daily for all Rust packages
- Update Python dependencies in `DeepFilterNet/` daily
- Update GitHub Actions dependencies weekly
- Group `tract` packages together to ensure compatibility

Sources: [.github/dependabot.yml]()

## Development Guidelines

When contributing to DeepFilterNet, developers should follow these guidelines:

1. **Code Quality**:
   - Rust code should pass rustfmt and clippy checks
   - Python code should pass flake8, black, and isort checks
   - All tests should pass

2. **Testing**:
   - New features should include tests
   - Speech enhancement quality should be verified with DNSMOS metrics

3. **Versioning**:
   - Follow semantic versioning
   - Update version in `libDF/Cargo.toml`

4. **Release Process**:
   - Create a tag following the pattern `v*.*.*`
   - Push the tag to trigger the release workflow

5. **Cross-Platform**:
   - Consider compatibility with all target platforms (Linux, macOS, Windows)
   - Consider ARM and x86 architectures

Sources: [.github/workflows/publish.yml](), [.github/workflows/test_df.yml](), [.github/workflows/rust_lint.yml](), [.github/workflows/python_lint.yml]()

---

