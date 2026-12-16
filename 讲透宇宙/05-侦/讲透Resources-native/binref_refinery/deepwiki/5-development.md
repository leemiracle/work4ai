<!-- source: DeepWiki mcp.deepwiki.com · repo binref/refinery · page 5 Development · fetched 2026-11-16 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.coveragerc](.coveragerc)
- [.github/actions/setup/action.yml](.github/actions/setup/action.yml)
- [.github/workflows/docs.yml](.github/workflows/docs.yml)
- [.github/workflows/preview.yml](.github/workflows/preview.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [.github/workflows/test.yml](.github/workflows/test.yml)
- [codecov.yml](codecov.yml)
- [refinery/lib/decorators.py](refinery/lib/decorators.py)
- [test/lib/test_crypto.py](test/lib/test_crypto.py)
- [test/lib/test_decompression.py](test/lib/test_decompression.py)
- [test/lib/test_decorators.py](test/lib/test_decorators.py)
- [test/lib/test_deobfuscation.py](test/lib/test_deobfuscation.py)
- [test/lib/test_environment.py](test/lib/test_environment.py)

</details>



This document covers the development workflow, testing infrastructure, and continuous integration/continuous deployment (CI/CD) processes for the refinery framework. It provides guidance for contributors on setting up development environments, running tests, and understanding the automated build and release pipelines.

For information about the core framework architecture and unit system, see [Core Framework](#2). For testing-specific implementation details of individual units, see [Testing and CI/CD](#5.1).

## Development Environment Setup

The refinery project uses a standard Python development workflow. Contributors are expected to work within a virtual environment and install the package in editable mode with all optional dependencies to ensure all units and their tests can be executed.

### CI/CD Pipeline Architecture

The refinery project implements a comprehensive CI/CD pipeline using GitHub Actions with multiple workflows for testing, security auditing, documentation generation, and package publishing.

**CI/CD Pipeline Overview**
```mermaid
flowchart TB
    subgraph "Trigger_Events"
        PushMaster["Push to master branch"]
        PullRequest["Pull request events"]
        TagPush["Tag push (release)"]
        Manual["Workflow Dispatch"]
    end
    
    subgraph "Test_Workflow_(.github/workflows/test.yml)"
        TestMatrix["test job<br/>Python 3.8, 3.13<br/>Windows, macOS, Linux"]
        AuditJob["audit job<br/>pip-audit security scan"]
        CoverageJob["coverage job<br/>pytest-cov + Codecov upload"]
    end
    
    subgraph "Documentation_Workflow_(.github/workflows/docs.yml)"
        DocsGen["Generate docs with pdoc3"]
        DocsUpload["Upload to binref.github.io"]
    end
    
    subgraph "Publish_Workflow_(.github/workflows/publish.yml)"
        PublishTest["Run tests on release"]
        BuildPackage["Build sdist"]
        PyPIUpload["Upload to PyPI"]
    end

    subgraph "Preview_Workflow_(.github/workflows/preview.yml)"
        Compatibility["Check forward compatibility"]
    end
    
    PushMaster --> TestMatrix
    PushMaster --> DocsGen
    PullRequest --> TestMatrix
    TagPush --> PublishTest
    Manual --> Compatibility
    
    TestMatrix --> AuditJob
    TestMatrix --> CoverageJob
    DocsGen --> DocsUpload
    PublishTest --> BuildPackage
    BuildPackage --> PyPIUpload
```

Sources: [.github/workflows/test.yml:1-118](), [.github/workflows/publish.yml:1-57](), [.github/workflows/docs.yml:1-40](), [.github/workflows/preview.yml:1-35]()

### Test Workflow Architecture

The main test workflow implements a comprehensive testing strategy across multiple platforms and Python versions. It utilizes a separate repository, `binref/refinery-test-data`, to store binary samples and test vectors, which is cloned during the CI process [.github/workflows/test.yml:36-40]().

**Test Matrix Configuration**
```mermaid
graph LR
    subgraph "Python_Versions"
        Py38["Python 3.8"]
        Py313["Python 3.13"]
    end
    
    subgraph "Operating_Systems"
        Windows["windows-latest"]
        MacOS["macos-15-intel"]
        Ubuntu["ubuntu-latest"]
    end
    
    subgraph "Test_Jobs"
        TestJob["test job<br/>Matrix execution"]
        AuditJob["audit job<br/>Python 3.13 only"]
        CoverageJob["coverage job<br/>Windows, Python 3.13"]
    end
    
    Py38 --> TestJob
    Py313 --> TestJob
    Py313 --> AuditJob
    Py313 --> CoverageJob
    
    Windows --> TestJob
    MacOS --> TestJob
    Ubuntu --> TestJob
    
    Windows --> AuditJob
    MacOS --> AuditJob
    Ubuntu --> AuditJob
    
    Windows --> CoverageJob
```

The test workflow employs a reusable composite action for environment setup:
- **Setup Action**: Handles Python installation, `pip` upgrades, and platform-specific dependencies like `xclip` and `xvfb` for Linux [.github/actions/setup/action.yml:1-37]().

Sources: [.github/workflows/test.yml:12-51](), [.github/actions/setup/action.yml:1-37]()

### Security and Quality Assurance

The pipeline includes automated security auditing using `pypa/gh-action-pip-audit` to scan for known vulnerabilities in dependencies [.github/workflows/test.yml:52-83](). Code coverage is measured using `pytest-cov` and uploaded to Codecov for tracking [.github/workflows/test.yml:84-118](). The coverage configuration in `.coveragerc` explicitly omits third-party libraries and specific obfuscation units to ensure accurate metrics for the core framework [.coveragerc:1-15]().

**Security and Quality Pipeline**
```mermaid
flowchart LR
    Setup["Install .[all]"] --> SecurityAudit["pip-audit scan"]
    TestExecution["pytest -n=8"] --> CoverageCollection["pytest-cov collection"]
    CoverageCollection --> CodecovUpload["codecov-action"]
    SecurityAudit --> QualityGate["Quality gate"]
    CodecovUpload --> QualityGate
```

Sources: [.github/workflows/test.yml:52-118](), [.coveragerc:1-15](), [codecov.yml:1-15]()

## Release Process

The release process is triggered by pushing tags matching the pattern `[0-9]+\.*` [.github/workflows/publish.yml:5](). It ensures that the current state passes tests on all major platforms before building the package.

**Release Pipeline Flow**
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant GH as GitHub Actions
    participant PyPI as PyPI Registry
    
    Dev->>GH: Push version tag
    GH->>GH: Run Test Matrix (Win/Mac/Linux)
    Note over GH: publish.yml [8-38]
    GH->>GH: Build sdist (python -m build)
    Note over GH: publish.yml [50-54]
    GH->>PyPI: Publish (pypa/gh-action-pypi-publish)
    Note over GH: publish.yml [55-56]
```

Sources: [.github/workflows/publish.yml:1-57]()

## Documentation Infrastructure

The documentation system uses `pdoc3` to generate API documentation from docstrings and publishes it to a dedicated GitHub Pages repository (`binref/binref.github.io`) [.github/workflows/docs.yml:36]().

**Documentation Workflow**
```mermaid
flowchart TD
    PushMaster["Push to master"] --> InstallAll["pip install .[all] pdoc3"]
    InstallAll --> GenerateDocs["pdoc3 --html --template-dir pdoc3-template"]
    GenerateDocs --> PushPages["Git push to binref.github.io"]
```

Sources: [.github/workflows/docs.yml:1-40]()

## Development Utilities

The codebase includes internal decorators to simplify unit development:
- `unicoded`: Handles the boilerplate for units that process text patches within binary data [refinery/lib/decorators.py:45-67]().
- `masked`: An AST-based decorator that automatically applies bit-masks to arithmetic operations within a function, useful for implementing cryptographic primitives [refinery/lib/decorators.py:70-128]().

Sources: [refinery/lib/decorators.py:1-174]()

## Further Reading

- [Testing and CI/CD](#5.1) — Detailed guide on the testing framework and test data management.
- [Tutorials and Examples](#5.2) — Practical examples of using refinery for malware analysis.

---

