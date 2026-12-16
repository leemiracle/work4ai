<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 7 Deployment and Distribution · fetched 2026-11-19 -->

# Deployment and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-publish.yml](.github/workflows/python-publish.yml)
- [pyproject.toml](pyproject.toml)

</details>



This document describes how PDFMathTranslate is packaged, built, published, and distributed across multiple platforms. It covers the automated CI/CD pipeline, version management, package publishing to PyPI, multi-architecture Docker image builds, Windows executable creation, and cloud platform deployment options.

For information about installing and running the distributed packages, see [Getting Started](#2). For details on the CI/CD pipeline implementation from a development perspective, see [CI/CD Pipeline](#8.5).

## Overview

PDFMathTranslate employs a multi-channel distribution strategy to serve different user segments:

| Distribution Channel | Target Users | Format | Platform Support |
|---------------------|--------------|--------|------------------|
| PyPI / TestPyPI | Developers, Python users | Python package | All platforms with Python 3.11-3.12 |
| Docker Hub / GHCR | System administrators, cloud deployments | Container images | linux/amd64, linux/arm64 |
| Windows Executable | End users (Windows) | Standalone .exe | Windows x64 |
| Cloud Platforms | Casual users | One-click deploy | Heroku, Render, Zeabur, Sealos, Koyeb |

The distribution pipeline is fully automated through GitHub Actions, triggered on every push to the `main` or `master` branches [[.github/workflows/python-publish.yml:3-7]](). Version detection determines whether to create a release (PyPI) or development build (TestPyPI).

**Sources:** [pyproject.toml:1-12](), [.github/workflows/python-publish.yml:1-25]()

## Version Management

### Version Detection and Bumping

Version management uses the `bumpver` tool configured in `pyproject.toml` [[pyproject.toml:88-99]]():

```toml
[bumpver]
current_version = "1.9.11"
version_pattern = "MAJOR.MINOR.PATCH[.PYTAGNUM]"

[bumpver.file_patterns]
"pyproject.toml" = [
    'current_version = "{version}"',
    'version = "{version}"'
]
"pdf2zh/__init__.py" = [
    '__version__ = "{version}"'
]
```

The CI/CD pipeline automatically detects version changes by comparing the current commit with its parent [[.github/workflows/python-publish.yml:73-86]]():

```mermaid
flowchart TD
    Push["Push to main branch"]
    CheckParent["check-parent-commit<br/>Extract parent SHA"]
    DetectVersion["check-version<br/>salsify/action-detect-and-tag-new-version"]
    ExtractVersion["Extract version from<br/>pyproject.toml:3"]
    
    IsRelease{"Version<br/>changed?"}
    
    BumpDev["Bump for dev release<br/>bumpver update --patch --tag=final --dry"]
    AppendTimestamp["Append .dev{timestamp}"]
    SetDevVersion["bumpver update --set-version"]
    
    GetReleaseVersion["Extract release version<br/>from pyproject.toml"]
    
    CreateTag["Create git tag<br/>v{VERSION}"]
    
    Push --> CheckParent
    CheckParent --> DetectVersion
    DetectVersion --> ExtractVersion
    ExtractVersion --> IsRelease
    
    IsRelease -->|No| BumpDev
    BumpDev --> AppendTimestamp
    AppendTimestamp --> SetDevVersion
    
    IsRelease -->|Yes| GetReleaseVersion
    GetReleaseVersion --> CreateTag
```

**Version Bump Logic:**
- **Release version**: When `version` in `pyproject.toml` increases, creates a git tag `v{VERSION}` and publishes to PyPI [[.github/workflows/python-publish.yml:78-86]]().
- **Development version**: Otherwise, calculates next patch version and appends `.dev{timestamp}`, publishes to TestPyPI [[.github/workflows/python-publish.yml:91-97]]().

**Sources:** [pyproject.toml:88-99](), [.github/workflows/python-publish.yml:73-105]()

## Package Distribution

For detailed information on publishing workflows and semantic versioning, see [Package Distribution](#7.1).

### Build Process

The `build` job creates Python distribution packages using `uv` [[.github/workflows/python-publish.yml:50-114]](). The build creates both source distribution (`.tar.gz`) and wheel (`.whl`) packages using the `hatchling` backend [[pyproject.toml:74-76]]().

### Publishing to PyPI

Two separate jobs handle publishing based on release status:
- **Release Publishing (PyPI)**: Triggered when a version tag is detected [[.github/workflows/python-publish.yml:115-136]]().
- **Development Publishing (TestPyPI)**: Triggered for developmental builds [[.github/workflows/python-publish.yml:137-160]]().

**Sources:** [pyproject.toml:74-76](), [.github/workflows/python-publish.yml:50-160]()

## Docker Multi-Platform Distribution

For details on the multi-platform build process and manifest lists, see [Docker Images](#7.2).

### Build Strategy

Docker images are built for `linux/amd64` and `linux/arm64` using a matrix strategy [[.github/workflows/python-publish.yml:162-171]](). The process uses **digest-based pushing** to enable multi-architecture manifest creation across parallel runners [[.github/workflows/python-publish.yml:229-251]]().

```mermaid
graph TB
    subgraph BuildJob["build-docker-image (Matrix)"]
        AMD64["Platform: linux/amd64<br/>Runner: ubuntu-latest"]
        ARM64["Platform: linux/arm64<br/>Runner: ubuntu-24.04-arm"]
    end
    
    BuildAMD["docker buildx build --push-by-digest"]
    BuildARM["docker buildx build --push-by-digest"]
    
    AMD64 --> BuildAMD
    ARM64 --> BuildARM
    
    MergeJob["merge-docker-image job"]
    CreateManifest["docker buildx imagetools create"]
    
    BuildAMD --> MergeJob
    BuildARM --> MergeJob
    MergeJob --> CreateManifest
```

**Sources:** [.github/workflows/python-publish.yml:161-316]()

## Windows Executable

For details on the PyStand-based Windows build and asset bundling, see [Windows Executable](#7.3).

### Build Architecture

The Windows executable uses **PyStand** to embed Python 3.12.9 [[.github/workflows/python-publish.yml:23]](). It bundles all dependencies into a standalone directory structure including a custom `_pystand_static.int` configuration and optional offline assets from BabelDOC [[.github/workflows/python-publish.yml:318-430]]().

**Sources:** [.github/workflows/python-publish.yml:23](), [.github/workflows/python-publish.yml:318-430]()

## Cloud Platform Deployment

For one-click deployment configuration for Heroku, Render, and others, see [Cloud Platform Deployment](#7.4).

PDFMathTranslate supports rapid deployment to several cloud platforms. Configuration is managed via files like `app.json` (for Heroku) or platform-specific templates that reference the Docker image `byaidu/pdf2zh:latest`.

**Sources:** [.github/workflows/python-publish.yml:18-22]()

---

