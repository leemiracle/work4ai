<!-- source: DeepWiki mcp.deepwiki.com · repo RVC-Project/Retrieval-based-Voice-Conversion-WebUI · page 5 Development · fetched 2026-12-09 -->

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docker.yml](.github/workflows/docker.yml)
- [.github/workflows/genlocale.yml](.github/workflows/genlocale.yml)
- [.github/workflows/pull_format.yml](.github/workflows/pull_format.yml)
- [.github/workflows/push_format.yml](.github/workflows/push_format.yml)
- [.github/workflows/sync_dev.yml](.github/workflows/sync_dev.yml)
- [.github/workflows/unitest.yml](.github/workflows/unitest.yml)
- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [Retrieval_based_Voice_Conversion_WebUI.ipynb](Retrieval_based_Voice_Conversion_WebUI.ipynb)
- [Retrieval_based_Voice_Conversion_WebUI_v2.ipynb](Retrieval_based_Voice_Conversion_WebUI_v2.ipynb)
- [docs/en/README.en.md](docs/en/README.en.md)
- [docs/fr/README.fr.md](docs/fr/README.fr.md)
- [docs/jp/README.ja.md](docs/jp/README.ja.md)
- [docs/kr/Changelog_KO.md](docs/kr/Changelog_KO.md)
- [docs/kr/README.ko.han.md](docs/kr/README.ko.han.md)
- [docs/kr/README.ko.md](docs/kr/README.ko.md)
- [docs/pt/README.pt.md](docs/pt/README.pt.md)
- [docs/tr/README.tr.md](docs/tr/README.tr.md)

</details>



This page provides essential information for developers who want to understand, modify, or contribute to the Retrieval-based Voice Conversion WebUI codebase. This document covers the project structure, dependency management, internationalization system, Docker deployment capabilities, and CI/CD workflows.

For information about actual voice conversion functionality, see [Voice Conversion System](#3), and for details about the training pipeline, see [Training Pipeline](#4).

## Project Structure

The RVC (Retrieval-based Voice Conversion) project follows an organized structure to manage its various components, including web interfaces, core voice conversion modules, training systems, and internationalization support.

```mermaid
graph TD
    subgraph "Repository Root"
        ROOT["RVC Repository"]
        CONFIG["Configuration Files"]
        ENTRYPOINTS["Entry Point Scripts"]
        MODULES["Core Modules"]
        ASSETS["Assets Directory"]
        I18N["i18n Directory"]
        DOCS["Documentation"]
        TOOLS["Utility Tools"]
        GH["GitHub Workflows"]
    end

    ROOT --> CONFIG
    ROOT --> ENTRYPOINTS
    ROOT --> MODULES
    ROOT --> ASSETS
    ROOT --> I18N
    ROOT --> DOCS
    ROOT --> TOOLS
    ROOT --> GH

    CONFIG --> CFG1["requirements*.txt - Dependencies"]
    CONFIG --> CFG2["pyproject.toml - Poetry config"]
    CONFIG --> CFG3[".gitignore - Excluded files"]

    ENTRYPOINTS --> EP1["infer-web.py - Web UI"]
    ENTRYPOINTS --> EP2["gui_v1.py - Realtime GUI"]

    MODULES --> MOD1["infer/ - Inference & training code"]
    MODULES --> MOD2["configs/ - System configuration"]
    MODULES --> MOD3["lib/ - Core libraries"]

    ASSETS --> AST1["hubert/ - Feature extraction models"]
    ASSETS --> AST2["pretrained/ - Base models"]
    ASSETS --> AST3["uvr5_weights/ - Audio separation models"]

    I18N --> I18N1["locale/ - Translation files"]
    I18N --> I18N2["scan_i18n.py - i18n scanner"]
    I18N --> I18N3["locale_diff.py - Translation diff generator"]

    DOCS --> DOC1["en/ - English documentation"]
    DOCS --> DOC2["jp/ - Japanese documentation"]
    DOCS --> DOC3["kr/ - Korean documentation"]
    DOCS --> DOC4["fr/ - French documentation"]
    DOCS --> DOC5["tr/ - Turkish documentation"]
    DOCS --> DOC6["pt/ - Portuguese documentation"]

    TOOLS --> TOOL1["download_models.py - Model downloader"]
    TOOLS --> TOOL2["other utility scripts"]

    GH --> GH1["unitest.yml - Testing workflow"]
    GH --> GH2["genlocale.yml - i18n sync"]
    GH --> GH3["push_format.yml - Code formatting"]
    GH --> GH4["docker.yml - Docker build & publish"]
```

Sources: [README.md](), [.gitignore](), [.github/workflows/genlocale.yml](), [.github/workflows/unitest.yml]()

### Key Files and Their Purposes

| File/Directory | Purpose |
|----------------|---------|
| `infer-web.py` | Main entry point for web-based UI for training and inference |
| `gui_v1.py` | Entry point for real-time voice conversion GUI |
| `infer/` | Contains modules for inference, training, and models |
| `i18n/` | Contains internationalization framework and translation files |
| `assets/` | Storage for pre-trained models and weights |
| `docs/` | Documentation in multiple languages |
| `tools/` | Utility scripts for tasks like downloading models |
| `.github/workflows/` | CI/CD configuration files |
| `requirements*.txt` | Dependency specifications for different platforms |

Sources: [README.md](), [.gitignore]()

## Dependency Management

The RVC project uses a flexible dependency management approach, supporting both traditional pip-based installation and Poetry for more advanced dependency management. This allows the project to accommodate various hardware platforms and operating systems.

### Platform-Specific Requirements Files

```mermaid
flowchart TD
    subgraph "Dependency Management"
        START["User Environment"]
        
        START --> PLATFORM{"Which Platform?"}
        
        PLATFORM -->|"NVIDIA GPU"| NVIDIA["requirements.txt"]
        PLATFORM -->|"AMD/Intel GPU (Windows)"| DML["requirements-dml.txt"]
        PLATFORM -->|"AMD GPU (Linux)"| ROCM["requirements-amd.txt"]
        PLATFORM -->|"Intel GPU (Linux)"| IPEX["requirements-ipex.txt"]
        
        NVIDIA --> PYTORCH["PyTorch with CUDA"]
        DML --> PYTORCH_DML["PyTorch with DirectML"]
        ROCM --> PYTORCH_ROCM["PyTorch with ROCm"]
        IPEX --> PYTORCH_IPEX["PyTorch with IPEX"]
        
        PYTORCH & PYTORCH_DML & PYTORCH_ROCM & PYTORCH_IPEX --> COMMON["Common Dependencies"]
        
        COMMON --> FAISS["FAISS for feature retrieval"]
        COMMON --> GRADIO["Gradio for Web UI"]
        COMMON --> AUDIO["Audio Processing Libraries"]
    end
```

Sources: [README.md:64-90](), [docs/en/README.en.md:61-102]()

The project uses different requirement files for different hardware platforms:

| Requirements File | Target Platform | Key Dependencies |
|-------------------|-----------------|------------------|
| `requirements.txt` | NVIDIA GPUs | PyTorch with CUDA |
| `requirements-dml.txt` | AMD/Intel GPUs on Windows | PyTorch with DirectML |
| `requirements-amd.txt` | AMD GPUs on Linux | PyTorch with ROCm |
| `requirements-ipex.txt` | Intel GPUs on Linux | PyTorch with IPEX |

### Poetry Integration

For more advanced dependency management, the project supports Poetry:

```bash
# Install Poetry
curl -sSL https://install.python-poetry.org | python3 -

# Initialize Poetry in the project directory
poetry init -n
poetry env use "path to your python.exe"

# Install dependencies
poetry install
```

Poetry is particularly useful for managing Python version conflicts and creating reproducible environments.

Sources: [README.md:91-102](), [docs/en/README.en.md:78-86]()

## Internationalization (i18n)

The RVC project features a comprehensive internationalization system to support multiple languages. The system uses JSON-based translation files and includes automated workflows for keeping translations synchronized.

```mermaid
flowchart TD
    subgraph "i18n System"
        DEV["Developer adds/modifies UI text"]
        SCAN["scan_i18n.py detects changes"]
        DIFF["locale_diff.py generates diffs"]
        PR["GitHub Action creates Pull Request"]
        MERGE["Updated translations merged"]
        
        DEV --> SCAN
        SCAN --> DIFF
        DIFF --> PR
        PR --> MERGE
        MERGE --> RUNTIME["Runtime language selection"]
        
        RUNTIME --> DETECT["System language detection"]
        RUNTIME --> USER["User language selection"]
        
        DETECT & USER --> LOAD["Load appropriate locale"]
        LOAD --> UI["Localized UI"]
    end
```

Sources: [.github/workflows/genlocale.yml]()

### Supported Languages

The project currently supports the following languages:

- English (en_US)
- Chinese Simplified (zh_CN)
- Japanese (ja_JP)
- Korean (ko_KR)
- French (fr_FR)
- Turkish (tr_TR)
- Portuguese (pt_PT)

### Translation Workflow

1. UI text is defined in the code
2. The `scan_i18n.py` script detects translatable strings
3. The `locale_diff.py` script generates diffs between current translations and needed translations
4. A GitHub Action (`genlocale.yml`) automatically creates a Pull Request with updated translation JSONs
5. When merged, the new translations become available to users

### Adding New Translations

To add support for a new language:

1. Create a new JSON file in the `i18n/locale` directory
2. Add translations for all existing keys
3. Update the language selection UI to include the new language

Sources: [.github/workflows/genlocale.yml:1-38]()

## Docker Deployment

The RVC project supports deployment via Docker, making it easy to run in containerized environments without worrying about dependencies.

```mermaid
flowchart LR
    subgraph "Docker Deployment"
        TAG["New version tagged"]
        ACTION["docker.yml workflow triggered"]
        BUILD["Docker image built for multiple architectures"]
        PUSH["Image pushed to GitHub Container Registry"]
        DEPLOY["Users pull and deploy container"]
        
        TAG --> ACTION
        ACTION --> BUILD
        BUILD --> PUSH
        PUSH --> DEPLOY
    end
```

Sources: [.github/workflows/docker.yml]()

### Docker Workflow

1. A new version is tagged in the repository
2. The `docker.yml` GitHub Action workflow is triggered
3. Docker images are built for multiple architectures (linux/amd64, linux/arm64)
4. Images are published to GitHub Container Registry (ghcr.io)
5. Users can pull and run the container

The Docker workflow support makes it easier for users to deploy the application without dealing with dependency management themselves.

Sources: [.github/workflows/docker.yml:1-71]()

## CI/CD Workflows

The RVC project uses GitHub Actions for continuous integration and deployment, automating testing, code formatting, and release processes.

```mermaid
flowchart TD
    subgraph "CI/CD Workflows"
        PR["Pull Request Created"]
        PUSH["Push to Branch"]
        TAG["Version Tagged"]
        
        PR --> CHECK["pull_format.yml checks PR format"]
        PR --> TEST["unitest.yml runs tests"]
        
        CHECK -->|"Invalid (non-dev target)"| CLOSE["PR closed"]
        CHECK -->|"Valid"| FORMAT["code formatted with Black"]
        
        PUSH --> I18N["genlocale.yml syncs translations"]
        PUSH --> FORMAT
        
        FORMAT --> COMMIT["Formatted code committed"]
        
        PUSH -->|"to dev branch"| DEV["dev branch"]
        DEV -->|"Manual trigger sync_dev.yml"| SYNC["Sync to main branch"]
        SYNC --> MAIN["main branch"]
        
        MAIN --> TAG
        TAG --> DOCKER["docker.yml builds image"]
        DOCKER --> PUBLISH["Publish to registry"]
    end
```

Sources: [.github/workflows/unitest.yml](), [.github/workflows/push_format.yml](), [.github/workflows/pull_format.yml](), [.github/workflows/sync_dev.yml]()

### Key Workflows

| Workflow | File | Purpose |
|----------|------|---------|
| Unit Testing | `unitest.yml` | Runs tests across multiple Python versions |
| Pull Request Format | `pull_format.yml` | Ensures PRs are correctly targeted to dev branch |
| Code Formatting | `push_format.yml` | Automatically formats code with Black |
| i18n Sync | `genlocale.yml` | Synchronizes translation files |
| Branch Sync | `sync_dev.yml` | Merges dev into main branch |
| Docker Build | `docker.yml` | Builds and publishes Docker images |

### Development Workflow Guidelines

1. Development should be done on the `dev` branch or in feature branches
2. Pull requests should always target the `dev` branch (PRs to `main` are automatically closed)
3. Code is automatically formatted using Black when pushed
4. Translation files are automatically synchronized
5. The `main` branch is updated from `dev` using a manual workflow trigger
6. Docker images are built automatically when new versions are tagged

Sources: [.github/workflows/unitest.yml:1-37](), [.github/workflows/push_format.yml:1-53](), [.github/workflows/pull_format.yml:1-49](), [.github/workflows/genlocale.yml:1-38](), [.github/workflows/sync_dev.yml:1-24]()

## Contributing to the Project

To contribute to the RVC project, follow these guidelines:

1. Fork the repository
2. Create a branch from `dev` for your changes
3. Make your changes, ensuring tests pass
4. Format your code using Black (`black .`)
5. Create a pull request targeting the `dev` branch
6. Wait for automated checks to pass and for maintainers to review

The project uses the MIT license, allowing for open use, modification, and distribution.

Sources: [LICENSE]()

---

