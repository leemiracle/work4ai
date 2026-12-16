<!-- source: DeepWiki mcp.deepwiki.com · repo unclecode/crawl4ai · page 13 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker-release.yml](.github/workflows/docker-release.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [Dockerfile](Dockerfile)
- [README.md](README.md)
- [crawl4ai/__version__.py](crawl4ai/__version__.py)
- [docs/md_v2/blog/releases/0.7.1.md](docs/md_v2/blog/releases/0.7.1.md)
- [docs/md_v2/blog/releases/0.7.2.md](docs/md_v2/blog/releases/0.7.2.md)

</details>



This section provides reference information for Crawl4AI developers and contributors, including version numbering conventions, release history structure, documentation system details, and contribution guidelines.

For detailed changelogs, see [Release History](#13.1). For information on the documentation portal, see [Documentation Structure](#13.2). For developer setup, see [Contributing and Development](#13.3).

---

## Version Numbering and Release System

Crawl4AI follows [Semantic Versioning 2.0.0](https://semver.org/) with specific conventions for different distribution channels.

### Version Number Format

```
MAJOR.MINOR.PATCH[-PRERELEASE][+BUILD]

Examples:
  0.9.0           # Stable release
  0.9.0-rc1       # Release candidate
  0.9.0+nightly   # Nightly build
```

**Components:**
- **MAJOR**: Incompatible API changes.
- **MINOR**: New functionality, backward compatible.
- **PATCH**: Bug fixes, backward compatible.
- **PRERELEASE**: Optional suffix (alpha, beta, rc).
- **BUILD**: Optional build metadata (nightly).

### Python Package Versioning

The version is defined in `crawl4ai/__version__.py` [crawl4ai/__version__.py:4-7]():

```python
__version__ = "0.9.0"
__nightly_version__ = None
```

**PyPI Distribution:**
- **Stable**: `pip install crawl4ai` [README.md:79-79]()
- **Prerelease**: `pip install crawl4ai --pre` [README.md:82-82]()
- **Post-install**: `crawl4ai-setup` [README.md:85-85]()

### Docker Image Versioning

Docker images use a tagging strategy defined via build arguments in the `Dockerfile` [Dockerfile:4-6]():

```dockerfile
ARG C4AI_VER=0.9.0
ENV C4AI_VERSION=$C4AI_VER
LABEL c4ai.version=$C4AI_VER
```

**Docker Hub Tags** [.github/workflows/docker-release.yml:74-78]():
- `unclecode/crawl4ai:latest` -> Points to the most recent stable version.
- `unclecode/crawl4ai:0.9.0` -> Specific version.
- `unclecode/crawl4ai:0.9` -> Minor version tag.
- `Multi-Architecture`: Supports `linux/amd64` and `linux/arm64` [.github/workflows/docker-release.yml:79-79]().

### Versioning Logic Diagram

The following diagram bridges the release concepts to the specific code entities that manage them.

**System Release Mapping**
```mermaid
graph TD
    subgraph "Code_Entities"
        VFile["crawl4ai/__version__.py"]
        DFile["Dockerfile:ARG_C4AI_VER"]
        CLog["CHANGELOG.md"]
        RWork["release.yml"]
    end

    subgraph "Distribution_Space"
        PyPI["PyPI_Package"]
        DHub["Docker_Hub_Image"]
        GHR["GitHub_Release"]
    end

    VFile -- "defines_version" --> PyPI
    DFile -- "labels_image" --> DHub
    CLog -- "documents_history" --> GHR
    RWork -- "orchestrates_publish" --> PyPI
    RWork -- "creates_tag" --> GHR

    PyPI -- "used_by" --> Pip["pip_install"]
    DHub -- "used_by" --> DRun["docker_run"]
```
Sources: [crawl4ai/__version__.py:1-7](), [Dockerfile:4-6](), [CHANGELOG.md:1-8](), [.github/workflows/release.yml:1-75]()

---

## Release History Structure

### Changelog Format
The project maintains a structured history in `CHANGELOG.md` [CHANGELOG.md:1-6]() based on "Keep a Changelog". Categories include:
- **Security**: Critical patches and hardening (e.g., Docker API hardening in v0.9.0 [CHANGELOG.md:16-28]()).
- **Breaking Changes**: Explicitly listed to warn users (e.g., Auth on by default in Docker [CHANGELOG.md:34-35]()).
- **Added**: New features (e.g., DomainMapper in v0.8.7 [README.md:44-44]()).
- **Fixed**: Bug fixes and stability improvements [CHANGELOG.md:50-51]().

### Release Notes
Detailed release notes with narrative context are maintained for major versions, such as the v0.9.0 security release [CHANGELOG.md:8-15]().

For details, see [Release History](#13.1).

---

## Documentation Structure

### Documentation Portal
The documentation is designed to be "LLM Friendly," providing structured information that can be easily consumed by both humans and AI agents [README.md:38-38]().

**Core Components:**
- **Navigation**: Hierarchical structure covering everything from Quick Start to Core Architecture.
- **Page Actions**: A feature allowing users to interact with page content specifically for AI context ingestion.
- **Reference Material**: Versioned history and technical specifications.

### Documentation Entity Bridge

**Docs to Code Mapping**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        UserReq["'How_do_I_install_0.9.0?'"]
        UserReq2["'What_changed_in_the_Docker_API?'"]
    end

    subgraph "Code_Entity_Space"
        README["README.md:Quick_Start"]
        CLog["CHANGELOG.md:Breaking_Changes"]
        Migrate["deploy/docker/MIGRATION.md"]
    end

    UserReq --> README
    UserReq2 --> CLog
    CLog -- "references" --> Migrate
```
Sources: [README.md:74-89](), [CHANGELOG.md:30-47]()

For details, see [Documentation Structure](#13.2).

---

## Contributing and Development

### Development Environment
The project supports various installation types for developers, managed through the `Dockerfile` and `requirements.txt` [Dockerfile:143-168]():
- `default`: Core crawling capabilities.
- `torch`: Adds PyTorch support for ML-based tasks [Dockerfile:161-162]().
- `transformer`: Adds NLP and transformer-based model loading [Dockerfile:163-165]().
- `all`: Full suite including `torch`, `transformers`, and `nltk` [Dockerfile:146-156]().

### Project Infrastructure
- **Testing**: Uses `pytest` (indicated by `.pytest_cache` and `tests/` patterns in [.gitignore:61, 277]()).
- **CI/CD**: Automated pipelines for PyPI releases [.github/workflows/release.yml:1-68]() and Docker image builds [.github/workflows/docker-release.yml:1-82]().
- **Health Monitoring**: Integrated health checks for containerized deployments [Dockerfile:208-213]().

For details, see [Contributing and Development](#13.3).

---
**Sources:**
- [crawl4ai/__version__.py:1-9]()
- [CHANGELOG.md:1-60]()
- [Dockerfile:1-213]()
- [README.md:1-124]()
- [.github/workflows/release.yml:1-114]()
- [.github/workflows/docker-release.yml:1-101]()
- [.gitignore:1-314]()

---

