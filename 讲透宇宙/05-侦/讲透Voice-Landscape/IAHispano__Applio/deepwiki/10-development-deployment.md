<!-- source: DeepWiki mcp.deepwiki.com · repo IAHispano/Applio · page 10 Development & Deployment · fetched 2026-12-09 -->

# Development & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/code_formatter.yml](.github/workflows/code_formatter.yml)
- [.github/workflows/pre_compiled.yml](.github/workflows/pre_compiled.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [Dockerfile](Dockerfile)
- [Makefile](Makefile)
- [README.md](README.md)
- [docker-compose.yaml](docker-compose.yaml)
- [run-applio.sh](run-applio.sh)
- [run-tensorboard.sh](run-tensorboard.sh)

</details>



This document covers the development workflow, build processes, and deployment strategies for Applio. It provides technical details for developers contributing to the project, understanding the automated release pipeline, and managing deployments across different environments.

For information about local installation and setup, see [Local Installation](#2.1). For Docker-specific deployment details, see [Docker Deployment](#2.3). For configuration management, see [Configuration Management](#2.4).

## CI/CD Pipeline Architecture

The Applio project uses GitHub Actions for continuous integration, automated formatting, and releases. The primary workflow is triggered by commits to the main branch and handles version detection, AI-powered changelog generation, and multi-platform distribution.

### Release Workflow Process

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PUSH["Push to main/master"]
        PATH_TRIG["assets/config_template.json modification"]
    end
    
    subgraph "Version Detection"
        CHECKOUT["actions/checkout@v4"]
        VERSION_CHECK["salsify/action-detect-and-tag-new-version@v2.0.3"]
        CONFIG_READ["cat ./assets/config_template.json | jq -r '.version'"]
    end
    
    subgraph "Changelog Generation"
        COMMIT_HISTORY["GitHub API compare fetch"]
        GEMINI_API["Gemini 3.6-flash API summarization"]
        CHANGELOG_CREATE["summarized_changelog.txt creation"]
    end
    
    subgraph "Release Publication"
        NODE_SETUP["actions/setup-node@v4"]
        GH_RELEASE["npx gh-release"]
        PACKAGE_JSON["package.json generation"]
    end
    
    subgraph "Pre-Compiled Worker"
        DISPATCH["workflow_dispatch trigger"]
        WIN_BUILD["Windows Runner compilation"]
        HF_UPLOAD["HuggingFace Hub upload"]
    end
    
    PUSH --> PATH_TRIG
    PATH_TRIG --> CHECKOUT
    CHECKOUT --> VERSION_CHECK
    VERSION_CHECK --> CONFIG_READ
    CONFIG_READ --> COMMIT_HISTORY
    COMMIT_HISTORY --> GEMINI_API
    GEMINI_API --> CHANGELOG_CREATE
    CHANGELOG_CREATE --> NODE_SETUP
    NODE_SETUP --> PACKAGE_JSON
    PACKAGE_JSON --> GH_RELEASE
    GH_RELEASE -.-> DISPATCH
    DISPATCH --> WIN_BUILD
    WIN_BUILD --> HF_UPLOAD
```

Sources: [.github/workflows/release.yml:1-11](), [.github/workflows/release.yml:22-29](), [.github/workflows/pre_compiled.yml:1-8]()

### Version Management System

The version management system uses `assets/config_template.json` as the single source of truth for version information during the release cycle.

```mermaid
graph LR
    subgraph "Version Source"
        TEMPLATE["assets/config_template.json"]
        VERSION_FIELD["version: '3.2.9'"]
    end
    
    subgraph "Detection Process"
        JQ_COMMAND["jq -r '.version'"]
        VERSION_CHECK_ACTION["salsify/action-detect-and-tag-new-version"]
        TAG_TEMPLATE["tag-template: '{VERSION}'"]
    end
    
    subgraph "Release Artifacts"
        GIT_TAG["Git Tag (vX.X.X)"]
        GITHUB_RELEASE["GitHub Release"]
        HUGGINGFACE_ZIP["HF Compiled/Windows/ApplioVX.zip"]
    end
    
    TEMPLATE --> VERSION_FIELD
    VERSION_FIELD --> JQ_COMMAND
    JQ_COMMAND --> VERSION_CHECK_ACTION
    VERSION_CHECK_ACTION --> TAG_TEMPLATE
    TAG_TEMPLATE --> GIT_TAG
    GIT_TAG --> GITHUB_RELEASE
    GITHUB_RELEASE --> HUGGINGFACE_ZIP
```

Sources: [.github/workflows/release.yml:27-28](), [.github/workflows/pre_compiled.yml:31-35]()

## Build and Release Process

### Automated Release Pipeline

The release process is automated and consists of several key stages:

| Stage | Component | Function |
|-------|-----------|----------|
| **Version Detection** | `salsify/action-detect-and-tag-new-version` | Compares `config_template.json` version with existing tags. |
| **Changelog Generation** | Gemini AI (`gemini-3.6-flash`) | Analyzes commit history and file diffs to create a user-facing summary. |
| **Release Creation** | `gh-release` npm package | Publishes the GitHub release with the AI-generated changelog. |
| **Windows Compilation** | `pre_compiled.yml` | Builds a standalone Windows environment and uploads to Hugging Face. |

The pipeline uses several external dependencies:
- **Gemini API**: AI-powered changelog summarization using the `gemini-3.6-flash` model [.github/workflows/release.yml:66]().
- **Custom gh-release**: Modified version from `https://github.com/IAHispano/gh-release.git` [.github/workflows/release.yml:101]().
- **Hugging Face Hub**: Storage for pre-compiled Windows binaries [.github/workflows/pre_compiled.yml:47-60]().

Sources: [.github/workflows/release.yml:30-90](), [.github/workflows/pre_compiled.yml:11-61]()

### Changelog Generation Process

The changelog generation uses an AI-powered approach to summarize commit history while filtering noise like formatting or CI updates:

```mermaid
sequenceDiagram
    participant Pipeline as "Release Pipeline"
    participant GitHub as "GitHub API"
    participant Gemini as "Gemini AI"
    participant Release as "GitHub Release"
    
    Pipeline->>GitHub: Fetch commits/files since PREV_TAG
    GitHub-->>Pipeline: Raw commit & file status data
    Pipeline->>Gemini: Send history + System Instructions
    Note over Gemini: Group by impact, ignore noise,<br/>No file names, No 'volume envelope'
    Gemini-->>Pipeline: Summarized bullet points
    Pipeline->>Release: Create release with summary
```

Sources: [.github/workflows/release.yml:30-82]()

## Distribution Architecture

### Multi-Platform Distribution Strategy

Applio employs a distribution strategy targeting local, containerized, and cloud environments:

```mermaid
graph TB
    subgraph "Source Control"
        MAIN_REPO["IAHispano/Applio<br/>GitHub Repository"]
        TEMPLATE_VER["config_template.json<br/>Version: 3.2.9"]
    end
    
    subgraph "Release Channels"
        GITHUB_RELEASES["GitHub Releases<br/>Source Code + Tags"]
        HUGGINGFACE_HUB["HuggingFace Hub<br/>Compiled Windows ZIP"]
    end
    
    subgraph "Deployment Methods"
        WIN_INSTALL["run-install.bat<br/>Local Windows"]
        UNIX_INSTALL["run-install.sh<br/>Linux/macOS"]
        DOCKER_ENV["Dockerfile<br/>Containerized"]
        CLOUD_ENV["Applio.ipynb<br/>Colab/Kaggle"]
    end
    
    MAIN_REPO --> TEMPLATE_VER
    TEMPLATE_VER --> GITHUB_RELEASES
    GITHUB_RELEASES --> HUGGINGFACE_HUB
    
    HUGGINGFACE_HUB --> WIN_INSTALL
    GITHUB_RELEASES --> UNIX_INSTALL
    GITHUB_RELEASES --> DOCKER_ENV
    GITHUB_RELEASES --> CLOUD_ENV
```

Sources: [Dockerfile:1-35](), [README.md:26-32](), [README.md:60-75]()

### Release Artifacts

| Artifact Type | Location | Target Environment |
|---------------|----------|-------------------|
| **Source Release** | GitHub Releases | Developers, Linux/macOS source builds. |
| **Compiled Windows** | `HuggingFace/Compiled/Windows/ApplioV{version}.zip` | Windows users (standalone environment). |
| **Docker Image** | Built from `Dockerfile` | Containerized environments (NVIDIA GPU support). |
| **Cloud Notebooks** | `assets/Applio.ipynb` | Google Colab, Kaggle. |

The pre-compiled Windows worker removes unnecessary files like `.git`, `.github`, and shell scripts before compression to reduce size [.github/workflows/pre_compiled.yml:27-30]().

Sources: [.github/workflows/pre_compiled.yml:36-61](), [Dockerfile:28-35](), [README.md:30-32]()

## Contributing Workflow

### Code Formatting Standards

Applio enforces strict code formatting using `autoflake` and `black`. The `code_formatter.yml` workflow automatically applies these standards to pull requests and commits to `main`.

- **autoflake**: Removes unused imports and variables [.github/workflows/code_formatter.yml:33-34]().
- **black**: Enforces a consistent code style across the entire repository [.github/workflows/code_formatter.yml:36-37]().

Sources: [.github/workflows/code_formatter.yml:1-57]()

### Build Scripts

The repository includes several scripts to simplify development and installation:

- **`run-install.bat` / `run-install.sh`**: Sets up the environment and installs dependencies [.github/workflows/pre_compiled.yml:25](), [README.md:62-65]().
- **`run-applio.sh`**: Launches the Gradio interface with MPS fallback for macOS [.run-applio.sh:1-11]().
- **`Makefile`**: Provides shortcuts for `run-install`, `run-applio`, and `run-tensorboard` [.Makefile:9-23]().
- **`run-tensorboard.sh`**: Launches TensorBoard monitoring [.run-tensorboard.sh:1-6]().

Sources: [README.md:60-82](), [Makefile:1-22](), [run-applio.sh:1-10]()

## Configuration and Environment Management

### Docker Configuration

The `Dockerfile` provides a standardized environment based on `python:3.12-trixie`. It includes:
- **System Deps**: `ffmpeg`, `libportaudio2` [Dockerfile:11-14]().
- **PyTorch**: Specifically version `2.7.1` with CUDA `12.8` support [Dockerfile:24]().
- **Persistence**: Volume mapping for `/app/logs/` to store trained models [Dockerfile:28]().
- **Networking**: Default port `6969` [Dockerfile:5]().

Sources: [Dockerfile:1-35](), [docker-compose.yaml:1-16]()

---

