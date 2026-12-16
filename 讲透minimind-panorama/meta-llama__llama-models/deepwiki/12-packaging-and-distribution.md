<!-- source: DeepWiki mcp.deepwiki.com · repo meta-llama/llama-models · page 12 Packaging and Distribution · fetched 2026-11-26 -->

# Packaging and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-to-test-pypi.yml](.github/workflows/publish-to-test-pypi.yml)
- [MANIFEST.in](MANIFEST.in)
- [models/__init__.py](models/__init__.py)

</details>



This document covers the build system, asset packaging, and distribution workflows for the llama-models repository. It explains how the Python package is structured, built, and published through automated CI/CD pipelines.

For information about development workflows and testing procedures, see [Development and Testing](#11). For installation instructions, see [Installation and Setup](#1.1).

## Overview

The llama-models repository uses a standard Python packaging approach with automated distribution to TestPyPI. The system handles both manual releases and automated builds triggered from external repositories. Key components include manifest-based asset inclusion, GitHub Actions workflows, and integration with the Python Package Index ecosystem.

## Package Structure and Asset Management

The package structure is defined by `MANIFEST.in`, which specifies exactly which files are included in the distributed package. This ensures that essential assets like tokenizer models and example resources are bundled correctly.

```mermaid
graph TD
    subgraph "Source Repository"
        SRC["Source Code"]
        MANIFEST["MANIFEST.in"]
        SETUP["setup.py"]
        PYPROJECT["pyproject.toml"]
    end
    
    subgraph "Asset Categories"
        TOKENIZERS["Tokenizer Models<br/>llama3/tokenizer.model<br/>llama4/tokenizer.model"]
        RESOURCES["Example Resources<br/>dog.jpg<br/>pasta.jpeg"]
        PROMPTS["Prompt Formats<br/>prompt_format.md files"]
        METADATA["Package Metadata<br/>README.md<br/>pyproject.toml"]
    end
    
    subgraph "Package Build"
        BUILD_TOOL["python -m build"]
        WHEEL["Binary Wheel (.whl)"]
        TARBALL["Source Tarball (.tar.gz)"]
    end
    
    MANIFEST --> TOKENIZERS
    MANIFEST --> RESOURCES
    MANIFEST --> PROMPTS
    MANIFEST --> METADATA
    
    SRC --> BUILD_TOOL
    SETUP --> BUILD_TOOL
    PYPROJECT --> BUILD_TOOL
    TOKENIZERS --> BUILD_TOOL
    RESOURCES --> BUILD_TOOL
    PROMPTS --> BUILD_TOOL
    METADATA --> BUILD_TOOL
    
    BUILD_TOOL --> WHEEL
    BUILD_TOOL --> TARBALL
```

**Package Asset Inclusion Structure**

The `MANIFEST.in` file defines a dual-path inclusion strategy, specifying assets under both `models/` and `llama_models/` directories to ensure compatibility across different import patterns.

### Asset Categories

| Asset Type | Purpose | Files Included |
|------------|---------|----------------|
| **Tokenizer Models** | Core tokenization functionality | `llama3/tokenizer.model`, `llama4/tokenizer.model` |
| **Example Resources** | Sample images for testing multimodal capabilities | `dog.jpg`, `pasta.jpeg` |
| **Prompt Formats** | Documentation for model-specific prompting | `prompt_format.md` files for each model version |
| **Package Metadata** | Standard Python package information | `README.md`, `pyproject.toml` |

*Sources: [MANIFEST.in:1-17]()*

## CI/CD Pipeline Architecture

The distribution system uses GitHub Actions to automate the build and publish process. The workflow supports both manual releases and automated triggers from external repositories.

```mermaid
graph TD
    subgraph "Triggers"
        MANUAL["workflow_dispatch<br/>Manual Trigger"]
        EXTERNAL["repository_dispatch<br/>llama-stack Integration"]
    end
    
    subgraph "Build Job"
        CHECKOUT["actions/checkout@v4"]
        DATE["Get Date Step"]
        VERSION_UPDATE["Update Version<br/>sed -i setup.py"]
        PYTHON_SETUP["actions/setup-python@v5<br/>Python 3.11"]
        INSTALL_BUILD["pip install build"]
        BUILD_DIST["python -m build"]
        UPLOAD_ARTIFACT["actions/upload-artifact@v4<br/>python-package-distributions"]
    end
    
    subgraph "Publish Job"
        DOWNLOAD_ARTIFACT["actions/download-artifact@v4"]
        PUBLISH_TESTPYPI["pypa/gh-action-pypi-publish@release/v1<br/>repository-url: test.pypi.org"]
    end
    
    subgraph "Outputs"
        TESTPYPI_PKG["TestPyPI Package<br/>test.pypi.org/p/llama-models"]
    end
    
    MANUAL --> CHECKOUT
    EXTERNAL --> CHECKOUT
    
    CHECKOUT --> DATE
    DATE --> VERSION_UPDATE
    VERSION_UPDATE --> PYTHON_SETUP
    PYTHON_SETUP --> INSTALL_BUILD
    INSTALL_BUILD --> BUILD_DIST
    BUILD_DIST --> UPLOAD_ARTIFACT
    
    UPLOAD_ARTIFACT --> DOWNLOAD_ARTIFACT
    DOWNLOAD_ARTIFACT --> PUBLISH_TESTPYPI
    PUBLISH_TESTPYPI --> TESTPYPI_PKG
```

**GitHub Actions Workflow Pipeline**

### Workflow Configuration

The `publish-to-test-pypi.yml` workflow defines two main trigger mechanisms:

- **Manual Dispatch**: Allows manual triggering with custom version input
- **Repository Dispatch**: Automated triggering from `llama-stack` repository for nightly builds

The workflow operates in two distinct jobs that run sequentially:

### Build Job Configuration

| Step | Action | Purpose |
|------|--------|---------|
| **Checkout** | `actions/checkout@v4` | Retrieve source code with credential persistence disabled |
| **Date Generation** | Custom bash script | Generate date stamp for version numbering |
| **Version Update** | `sed` command | Dynamically update version in `setup.py` based on trigger type |
| **Python Setup** | `actions/setup-python@v5` | Configure Python 3.11 environment |
| **Build Tool Installation** | `pip install build` | Install PyPA build package |
| **Package Build** | `python -m build` | Generate wheel and source distributions |
| **Artifact Storage** | `actions/upload-artifact@v4` | Store built packages for publishing job |

### Publish Job Configuration

The publish job requires the `testrelease` environment and uses trusted publishing with OIDC authentication. It downloads the built distributions and publishes them to TestPyPI using the official PyPA publishing action.

*Sources: [.github/workflows/publish-to-test-pypi.yml:1-75]()*

## Version Management

The system supports dynamic version management through `sed` commands that modify the `setup.py` file during the build process. This approach enables both automated nightly builds and manual release candidates.

```mermaid
graph LR
    subgraph "Version Sources"
        NIGHTLY["Nightly Build<br/>github.event.client_payload.version"]
        MANUAL["Manual RC<br/>inputs.version"]
        DEFAULT["Default Version<br/>setup.py baseline"]
    end
    
    subgraph "Version Processing"
        SED_CMD["sed -i 's/version=\"\\([^\"]*\\)\"/version=\"${VERSION}\"/' setup.py"]
    end
    
    subgraph "Build Process"
        SETUP_PY["setup.py<br/>Updated Version"]
        BUILD["python -m build"]
        PACKAGE["Final Package<br/>Versioned Distribution"]
    end
    
    NIGHTLY --> SED_CMD
    MANUAL --> SED_CMD
    DEFAULT --> SETUP_PY
    
    SED_CMD --> SETUP_PY
    SETUP_PY --> BUILD
    BUILD --> PACKAGE
```

**Dynamic Version Management Flow**

### Version Update Logic

The workflow implements conditional version updating based on the trigger type:

- **Repository Dispatch from llama-stack-nightly**: Uses version from `client_payload.version`
- **Manual Workflow Dispatch**: Uses version from user input
- **Default**: Maintains version specified in `setup.py`

The version update uses a `sed` regular expression that replaces the version string in the `setup.py` file while preserving the file structure.

*Sources: [.github/workflows/publish-to-test-pypi.yml:26-33]()*

## Distribution Targets

The current distribution setup publishes exclusively to TestPyPI, providing a staging environment for package testing before potential production releases.

### TestPyPI Configuration

| Configuration | Value | Purpose |
|---------------|-------|---------|
| **Repository URL** | `https://test.pypi.org/legacy/` | TestPyPI upload endpoint |
| **Package URL** | `https://test.pypi.org/p/llama-models` | Public package page |
| **Authentication** | OIDC Trusted Publishing | Secure, credential-free publishing |
| **Environment** | `testrelease` | GitHub Actions environment protection |

The system uses GitHub's OIDC trusted publishing feature, eliminating the need for API tokens while maintaining security through environment-based access controls.

*Sources: [.github/workflows/publish-to-test-pypi.yml:58-74]()*

## Integration with External Systems

The packaging system integrates with the broader Meta AI ecosystem through repository dispatch events, enabling coordinated releases across multiple repositories.

```mermaid
graph TD
    subgraph "External Integration"
        LLAMA_STACK["llama-stack Repository"]
        DISPATCH_EVENT["repository_dispatch<br/>build-models-package"]
        PAYLOAD["client_payload<br/>source: llama-stack-nightly<br/>version: X.X.XX.devYYYYMMDD"]
    end
    
    subgraph "llama-models Workflow"
        TRIGGER_HANDLER["Workflow Trigger Handler"]
        VERSION_EXTRACT["Extract Version from Payload"]
        BUILD_PROCESS["Standard Build Process"]
    end
    
    subgraph "Output"
        NIGHTLY_PKG["Nightly Package<br/>Coordinated Version"]
    end
    
    LLAMA_STACK --> DISPATCH_EVENT
    DISPATCH_EVENT --> PAYLOAD
    PAYLOAD --> TRIGGER_HANDLER
    TRIGGER_HANDLER --> VERSION_EXTRACT
    VERSION_EXTRACT --> BUILD_PROCESS
    BUILD_PROCESS --> NIGHTLY_PKG
```

**External Repository Integration Flow**

This integration enables the `llama-stack` repository to trigger synchronized package builds, ensuring version consistency across the ecosystem. The dispatch payload includes both source identification and version information, allowing for coordinated releases.

*Sources: [.github/workflows/publish-to-test-pypi.yml:4-12, 27-29]()*