<!-- source: DeepWiki mcp.deepwiki.com · repo jina-ai/serve · page 6 Development Infrastructure · fetched 2026-11-19 -->

# Development Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CLA.md](.github/CLA.md)
- [.github/CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)
- [.github/images/meetup.svg](.github/images/meetup.svg)
- [.github/workflows/autocommit.yml](.github/workflows/autocommit.yml)
- [.github/workflows/benchmark.yml](.github/workflows/benchmark.yml)
- [.github/workflows/cd.yml](.github/workflows/cd.yml)
- [.github/workflows/ci-no-code-related.yml](.github/workflows/ci-no-code-related.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/cla.yml](.github/workflows/cla.yml)
- [.github/workflows/codeql-analysis.yml](.github/workflows/codeql-analysis.yml)
- [.github/workflows/commit-lint.yml](.github/workflows/commit-lint.yml)
- [.github/workflows/force-docker-build.yml](.github/workflows/force-docker-build.yml)
- [.github/workflows/force-docs-build.yml](.github/workflows/force-docs-build.yml)
- [.github/workflows/force-release.yml](.github/workflows/force-release.yml)
- [.github/workflows/hacktoberfest.yml](.github/workflows/hacktoberfest.yml)
- [.github/workflows/label-pr.yml](.github/workflows/label-pr.yml)
- [.github/workflows/nightly-tests.yml](.github/workflows/nightly-tests.yml)
- [.github/workflows/tag.yml](.github/workflows/tag.yml)
- [.github/workflows/update-announcement.yml](.github/workflows/update-announcement.yml)
- [Dockerfiles/debianx.Dockerfile](Dockerfiles/debianx.Dockerfile)
- [MANIFEST.in](MANIFEST.in)
- [RELEASE.md](RELEASE.md)
- [conda/meta.yaml](conda/meta.yaml)
- [docs/Makefile](docs/Makefile)
- [docs/_static/main.css](docs/_static/main.css)
- [docs/_templates/page.html](docs/_templates/page.html)
- [docs/_templates/sidebar/brand.html](docs/_templates/sidebar/brand.html)
- [docs/cli/index.rst](docs/cli/index.rst)
- [docs/conf.py](docs/conf.py)
- [docs/jina-ai-cloud/login.md](docs/jina-ai-cloud/login.md)
- [docs/makedoc.sh](docs/makedoc.sh)
- [docs/requirements.txt](docs/requirements.txt)
- [jina/parsers/base.py](jina/parsers/base.py)
- [jina_cli/export.py](jina_cli/export.py)
- [scripts/announcement.py](scripts/announcement.py)
- [scripts/create-conda-recipe.py](scripts/create-conda-recipe.py)
- [scripts/prepend_version_json.py](scripts/prepend_version_json.py)
- [scripts/release.sh](scripts/release.sh)
- [setup.py](setup.py)

</details>



This page provides a comprehensive overview of the development infrastructure used in the Jina-serve repository. It covers the tooling, automation, and processes that support the development lifecycle, including CI/CD pipelines, documentation systems, package distribution mechanisms, and helper utilities.

For information about deployment and runtime environments, see [Deployment & Orchestration](#5).

## CI/CD Pipelines

Jina-serve employs a robust continuous integration and continuous deployment pipeline implemented using GitHub Actions. These pipelines automate testing, building, and deployment processes.

### Continuous Integration Pipeline

The CI pipeline is triggered on every pull request and performs a series of checks and tests to ensure code quality and compatibility.

```mermaid
flowchart TD
    PR["Pull Request"] --> Lint["Lint Checks"]
    Lint --> DocString["Docstring Checks"]
    DocString --> CodeFormat["Code Format"]
    CodeFormat --> Tests["Run Tests"]
    Tests --> Build["Build Wheels"]
    
    Tests --> K8sTest["Kubernetes Tests"]
    Tests --> DockerTest["Docker Tests"]
    Tests --> ImportTest["Import Compatibility"]
    
    subgraph "Core Tests"
        CoreTest["Core Tests"]
        DocV2Test["DocArray V2 Tests"]
        StatefulTest["Stateful Tests"]
    end
    
    Tests --> CoreTest
    Tests --> DocV2Test
    Tests --> StatefulTest
```

Sources: [.github/workflows/ci.yml:1-757]()

Key aspects of the CI pipeline:

1. **Code Quality Checks**:
   - Commit message linting
   - Flake8 for Python code linting
   - Docstring validation
   - Black code formatting checks

2. **Testing**:
   - Core unit and integration tests
   - Platform-specific tests (Kubernetes, Docker)
   - Cross-version compatibility tests
   - Import tests

3. **Build Verification**:
   - Wheel building for multiple Python versions
   - Multi-architecture builds (amd64, arm64)

### Continuous Deployment Pipeline

The CD pipeline is triggered on merges to the master branch and handles the automated release of development builds, documentation updates, and container images.

```mermaid
flowchart TD
    MergeMaster["Merge to Master"] --> SchemaUpdate["Update API Schema"]
    SchemaUpdate --> DockerUpdate["Update Docker Images"]
    DockerUpdate --> DevRelease["Dev Release to PyPI"]
    SchemaUpdate --> BenchmarkPrep["Prepare Benchmark"]
    
    subgraph "Build Pipeline"
        BuildWheels["Build Wheels"]
        subgraph "Platform Matrix"
            Linux["Linux"]
            MacOS["macOS x86_64"]
            MacOSArm["macOS ARM64"]
        end
        BuildWheels --> Linux
        BuildWheels --> MacOS
        BuildWheels --> MacOSArm
    end
    
    MergeMaster --> BuildWheels
    BuildWheels --> DevRelease
```

Sources: [.github/workflows/cd.yml:1-876]()

Key components of the CD pipeline:

1. **Schema and Documentation Updates**:
   - Updates API schema
   - Regenerates documentation
   - Updates Docker Hub description

2. **Artifact Building**:
   - Builds wheels for multiple Python versions (3.8, 3.9, 3.10, 3.11)
   - Supports multiple platforms (Linux, macOS with x86_64 and ARM64)

3. **Package Distribution**:
   - Publishes development packages to PyPI
   - Builds and pushes multi-architecture Docker images

### Release Process

Jina-serve follows a systematic release process for publishing stable versions:

```mermaid
flowchart TD
    TagCreation["Create Git Tag (v*)"] --> SchemaUpdate["Update API Schema"]
    SchemaUpdate --> DocUpdate["Update Documentation"]
    DocUpdate --> DockerUpdate["Update Docker Images"]
    DockerUpdate --> CreateGitHubRelease["Create GitHub Release"]
    CreateGitHubRelease --> BenchmarkTrigger["Trigger Benchmarks"]
    
    ManualRelease["Manual Release"] --> TokenCheck["Token Validation"]
    TokenCheck --> BuildWheels["Build Wheels"]
    BuildWheels --> PublishPyPI["Publish to PyPI"]
    PublishPyPI --> BumpVersion["Bump Version in Repository"]
```

Sources: [.github/workflows/tag.yml:1-109](), [.github/workflows/force-release.yml:1-168]()

The release process includes:

| Release Type | Trigger | Versioning Convention | Target |
|--------------|---------|------------------------|--------|
| Development | Merge to master | x.y.z.devN | Test users, early adopters |
| Release Candidate | Manual workflow | x.y.zrcN | Pre-release validation |
| Stable | Git tag (v*) | x.y.z | Production users |

The release script handles version incrementing, changelog generation, and package publishing:

Sources: [scripts/release.sh:1-125]()

## Documentation System

Jina-serve uses Sphinx for documentation generation, with a customized configuration to support multiple versions, API references, and rich formatting.

```mermaid
flowchart TD
    DocSources["Documentation Sources"]
    ConfigFiles["Configuration Files"]
    Templates["HTML Templates"]
    StyleSheets["Style Sheets"]
    
    DocSources --> SphinxBuild["Sphinx Build Process"]
    ConfigFiles --> SphinxBuild
    Templates --> SphinxBuild
    StyleSheets --> SphinxBuild
    
    SphinxBuild --> HTML["HTML Documentation"]
    SphinxBuild --> REST["REST API Reference"]
    
    subgraph "Documentation Components"
        APIRef["API Reference"]
        UserGuides["User Guides"]
        Tutorials["Tutorials"]
        CLIDocs["CLI Documentation"]
    end
    
    HTML --> APIRef
    HTML --> UserGuides
    HTML --> Tutorials
    HTML --> CLIDocs
    
    GHPages["GitHub Pages"]
    HTML --> GHPages
```

Sources: [docs/conf.py:1-227](), [docs/makedoc.sh:1-57](), [docs/_templates/page.html:1-227]()

Key features of the documentation system:

1. **Framework and Extensions**:
   - Built with Sphinx and extensive extensions
   - Custom extensions for API documentation, code snippets, and more
   - Support for Markdown and reStructuredText

2. **Multi-version Support**:
   - Documentation for multiple versions of Jina-serve
   - Version selector in the UI
   - Automatic version detection and building

3. **Documentation Workflow**:
   - Automated documentation building via GitHub Actions
   - Deployment to GitHub Pages
   - PR previews with Netlify for documentation changes

The documentation build is configured in `docs/conf.py` and includes various Sphinx extensions such as:
- `sphinx.ext.autodoc` for API documentation generation
- `sphinx_autodoc_typehints` for type hints
- `sphinxcontrib.apidoc` for API documentation
- `myst_parser` for Markdown support
- `sphinx_design` and `sphinx_inline_tabs` for UI components

Sources: [docs/conf.py:100-118](), [docs/requirements.txt:1-18]()

## Package Distribution

Jina-serve provides multiple distribution channels to reach different user environments:

### PyPI Package

```mermaid
flowchart TD
    SrcCode["Source Code"] --> Setup["setup.py"]
    Setup --> Build["Build Package"]
    
    Build --> WheelsLinux["Linux Wheels"]
    Build --> WheelsMacOS["macOS Wheels"]
    
    WheelsLinux --> PublishPyPI["Publish to PyPI"]
    WheelsMacOS --> PublishPyPI
    
    PublishPyPI --> UserInstall["User Installation"]
```

Sources: [setup.py:1-258]()

The PyPI packaging configuration includes:

1. **Package Variants**:
   - Core dependencies (minimal installation)
   - Performance-oriented dependencies
   - Standard dependencies (recommended)
   - Development dependencies

2. **Platform Support**:
   - Linux (x86_64, ARM64)
   - macOS (x86_64, ARM64)
   - Python versions 3.7, 3.8, 3.9, 3.10, 3.11

### Docker Images

```mermaid
flowchart TD
    Dockerfile["Dockerfiles/debianx.Dockerfile"] --> BuildProcess["Docker Build Process"]
    
    subgraph "Build Arguments"
        PyVersion["Python Version"]
        JinaVersion["Jina Version"]
        PipTag["PIP Tag (core/perf/standard)"]
    end
    
    PyVersion --> BuildProcess
    JinaVersion --> BuildProcess
    PipTag --> BuildProcess
    
    BuildProcess --> Images["Docker Images"]
    
    Images --> LatestImage["jinaai/jina:latest*"]
    Images --> VersionedImage["jinaai/jina:x.y.z*"]
    Images --> MasterImage["jinaai/jina:master*"]
```

Sources: [Dockerfiles/debianx.Dockerfile:1-79](), [.github/workflows/force-docker-build.yml:1-168](), [RELEASE.md:87-156]()

Docker image distribution features:

1. **Image Variants**:
   - By Python version (3.7, 3.8, 3.9, 3.10, 3.11)
   - By dependency level (core, performance, standard, development)

2. **Platform Support**:
   - Multi-arch images for Linux (amd64, arm64)

3. **Tagging Convention**:
   - `jinaai/jina:{version}{python_version}{extra}`
   - Example: `jinaai/jina:3.11.0-py310-standard`

### Conda Packages

Conda packages are created through automated scripts that convert PyPI packages to conda format:

Sources: [scripts/create-conda-recipe.py:1-216](), [conda/meta.yaml:1-158]()

## Helper Utilities

The repository includes various helper utilities to facilitate development workflows:

```mermaid
flowchart TD
    subgraph "Development Utilities"
        ReleaseScript["Release Script"]
        CondaConverter["Conda Recipe Generator"]
        AnnounceScript["Announcement Script"]
        VersionUtil["Version Utilities"]
    end
    
    ReleaseScript --> PublishPyPI["Publish to PyPI"]
    CondaConverter --> PublishConda["Create Conda Package"]
    AnnounceScript --> UpdateDocs["Update Documentation"]
    VersionUtil --> VersionJson["Update Version JSON"]
```

Sources: [scripts/release.sh:1-125](), [scripts/create-conda-recipe.py:1-216](), [scripts/announcement.py:1-90](), [scripts/prepend_version_json.py:1-22]()

Key helper utilities include:

1. **Release Scripts**:
   - Automates version bumping
   - Generates release notes
   - Publishes packages

2. **Documentation Helpers**:
   - Announcement management
   - Version tracking
   - Documentation building

3. **Development Tools**:
   - Code formatting and linting
   - Command-line interfaces
   - Test utilities

## Code Quality and Testing

Jina-serve maintains code quality through automated testing and quality checks:

```mermaid
flowchart TD
    subgraph "Quality Checks"
        CommitLint["Commit Message Linting"]
        CodeLint["Code Linting (Flake8)"]
        DocLint["Documentation Linting"]
        BlackFormat["Black Formatting"]
    end
    
    subgraph "Testing Infrastructure"
        UnitTests["Unit Tests"]
        IntegrationTests["Integration Tests"]
        K8sTests["Kubernetes Tests"]
        DockerTests["Docker Tests"]
    end
    
    PR["Pull Request"] --> CommitLint
    PR --> CodeLint
    PR --> DocLint
    PR --> BlackFormat
    
    PR --> UnitTests
    PR --> IntegrationTests
    PR --> K8sTests
    PR --> DockerTests
    
    UnitTests --> CodeCov["Code Coverage"]
    IntegrationTests --> CodeCov
    K8sTests --> CodeCov
    DockerTests --> CodeCov
```

Sources: [.github/workflows/ci.yml:14-756]()

Testing infrastructure includes:

1. **Test Types**:
   - Unit tests
   - Integration tests
   - Platform-specific tests (Kubernetes, Docker)
   - Cross-version compatibility tests

2. **Quality Enforcement**:
   - Automated linting and formatting checks
   - Commit message validation
   - Code coverage tracking with CodeCov

3. **Continuous Testing**:
   - Tests run on every PR
   - Nightly tests for broader compatibility checks
   - Cross-platform tests (Windows, Linux)

## Security and Compliance

The project includes security scanning and compliance checks:

1. **CodeQL Analysis**:
   - Automated code scanning for security vulnerabilities
   - Runs on every push to master and every PR

2. **Contributor License Agreement**:
   - Automated CLA verification for contributors
   - Required for all contributions

Sources: [.github/workflows/codeql-analysis.yml:1-77](), [.github/workflows/cla.yml:1-26](), [.github/CLA.md:1-111]()

## Project Management

The repository includes tooling for project management:

1. **Issue and PR Management**:
   - Automated labeling of PRs
   - Stale issue handling
   - Contributor guidelines enforcement

2. **Community Standards**:
   - Code of Conduct
   - Contribution guidelines
   - Licensing and attribution

Sources: [.github/workflows/label-pr.yml:1-83](), [.github/CODE_OF_CONDUCT.md:1-79]()

---

