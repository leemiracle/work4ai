<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 6 Development Guide · fetched 2026-11-25 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [buzz/buzz.py](buzz/buzz.py)
- [buzz/settings/settings.py](buzz/settings/settings.py)
- [buzz/widgets/application.py](buzz/widgets/application.py)
- [buzz/widgets/main_window.py](buzz/widgets/main_window.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [pytest.ini](pytest.ini)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)
- [tests/widgets/main_window_test.py](tests/widgets/main_window_test.py)

</details>



This guide provides an overview of the development workflow for Buzz contributors and maintainers. It covers the essential information needed to set up a development environment, understand the codebase structure, and contribute effectively.

For detailed environment setup instructions, see [Setting Up Development Environment](#6.1). For in-depth technical architecture details, see [Code Architecture Deep Dive](#6.2). For contribution workflows and code style guidelines, see [Contributing Guidelines](#6.3).

---

## Development Workflow Overview

Buzz follows a standard fork-and-pull-request workflow. The development process typically involves:

1.  **Environment Setup**: Install dependencies using the `uv` package manager and platform-specific tools.
2.  **Local Development**: Run Buzz from source with `uv run buzz`.
3.  **Making Changes**: Implement features or fixes in the appropriate modules.
4.  **Testing**: Verify changes work across platforms and backends using the `pytest` suite.
5.  **Internationalization**: Update translation files if UI text changed.
6.  **Submission**: Create a pull request with changes.

The following diagram illustrates the typical development cycle:

```mermaid
graph TD
    Fork["Fork Repository<br/>github.com/chidiwilliams/buzz"]
    Clone["Clone Repository<br/>git clone --recursive"]
    Setup["Setup Environment<br/>uv sync"]
    
    Develop["Make Changes<br/>Edit source files"]
    Test["Test Locally<br/>uv run buzz"]
    
    I18n{"UI Text<br/>Changed?"}
    TranslationPO["Update Translations<br/>make translation_po"]
    TranslationMO["Compile Translations<br/>make translation_mo"]
    
    Commit["Commit Changes<br/>git commit"]
    Push["Push to Fork<br/>git push origin"]
    PR["Create Pull Request"]
    
    CI["CI Pipeline Runs<br/>GitHub Actions"]
    Review["Code Review"]
    Merge["Merge to main"]
    
    Fork --> Clone
    Clone --> Setup
    Setup --> Develop
    Develop --> Test
    Test --> I18n
    
    I18n -->|"Yes"| TranslationPO
    TranslationPO --> TranslationMO
    TranslationMO --> Commit
    
    I18n -->|"No"| Commit
    
    Commit --> Push
    Push --> PR
    PR --> CI
    CI --> Review
    Review --> Merge
```

**Sources**: [CONTRIBUTING.md:1-123]()

---

## Development Environment Requirements

Buzz requires different tools and dependencies depending on the target platform. The application is built on `PyQt6` and requires various system libraries for audio and GPU processing.

| Platform | Package Manager | System Dependencies | Optional GPU Support |
| :--- | :--- | :--- | :--- |
| **Linux** | `uv` | `libyaml-dev`, `libportaudio2`, `libpulse0`, `ffmpeg`, `libxkbcommon-x11-0` | CUDA 12, cuBLAS, cuDNN for Faster Whisper; Vulkan SDK for Whisper.cpp |
| **macOS** | `uv` (via curl/brew) | `ffmpeg` | CoreML (native); Vulkan SDK for Whisper.cpp |
| **Windows** | `uv`, Chocolatey | `make`, `cmake`, `ffmpeg`, VS Build Tools 2022 | CUDA 12, cuBLAS, cuDNN (bundled in installer); Vulkan SDK for Whisper.cpp |

**Sources**: [CONTRIBUTING.md:45-123](), [snap/snapcraft.yaml:76-116]()

---

## Repository Structure and Key Files

The codebase is organized into a main package with several specialized sub-packages for data access, settings, and UI.

```mermaid
graph LR
    subgraph "Repository Root"
        BuzzPy["buzz/buzz.py<br/>Application Entry Point"]
        AppPy["buzz/widgets/application.py<br/>Application Lifecycle"]
        PyProject["pyproject.toml<br/>Dependency Specification"]
    end
    
    subgraph "Source Code (buzz/)"
        DB["db/<br/>DAO and Services"]
        Settings["settings/<br/>QSettings Wrappers"]
        Transcriber["transcriber/<br/>ASR Backends"]
        Widgets["widgets/<br/>Qt UI Components"]
        Locale["locale/<br/>Translation Files"]
    end
    
    subgraph "Development Tools"
        CI[".github/workflows/<br/>CI/CD Pipelines"]
        Tests["tests/<br/>Pytest Suite"]
    end
    
    subgraph "Persistence Layer"
        TDAO["TranscriptionDAO<br/>buzz/db/dao/transcription_dao.py"]
        TService["TranscriptionService<br/>buzz/db/service/transcription_service.py"]
    end
    
    BuzzPy --> AppPy
    AppPy --> TService
    TService --> TDAO
    AppPy --> Widgets
```

**Sources**: [buzz/buzz.py:97-108](), [buzz/widgets/application.py:15-23](), [buzz/widgets/application.py:69-74]()

---

## Running Buzz from Source

The standard workflow for running Buzz during development uses the `uv` package manager for fast dependency resolution and virtual environment management.

### Basic Development Commands

```bash
# Clone repository with submodules
git clone --recursive https://github.com/chidiwilliams/buzz.git
cd buzz

# Install dependencies and create virtual environment
uv sync

# Run Buzz from source
uv run buzz

# Run tests
uv run pytest
```

The application initialization happens in `buzz/buzz.py`, which sets up logging, CUDA paths, and launches the `Application` class [buzz/buzz.py:59-108]().

**Sources**: [CONTRIBUTING.md:47-107](), [buzz/buzz.py:10-58]()

---

## Development Environment by Platform

### Linux Development Setup

Linux requires several system-level libraries for `PyQt6` and audio handling.

1.  **System Packages**: `sudo apt-get install libyaml-dev libportaudio2 libpulse0 ffmpeg` [CONTRIBUTING.md:52-54]().
2.  **GPU Setup**: For Faster Whisper on GPU, you may need to export `LD_LIBRARY_PATH` to point to the `nvidia/cudnn/lib` directory within your `.venv` [CONTRIBUTING.md:64-71]().
3.  **Vulkan**: Install Vulkan SDK for Whisper.cpp hardware acceleration [CONTRIBUTING.md:73-75]().

### macOS Development Setup

1.  **System Packages**: `brew install ffmpeg uv` [CONTRIBUTING.md:81-82]().
2.  **Run**: `uv sync && uv run buzz` [CONTRIBUTING.md:83-84]().

### Windows Development Setup

Windows setup requires the Visual Studio Build Tools with the "Desktop development with C++" workload [CONTRIBUTING.md:98]().

1.  **Build Tools**: Install `make` and `cmake` via Chocolatey [CONTRIBUTING.md:96]().
2.  **Whisper.cpp**: Must be built manually: `uv run make buzz/whisper_cpp` [CONTRIBUTING.md:105]().
3.  **DLLs**: Copy runtime DLLs from `dll_backup` to the `buzz` package directory: `cp -r .\dll_backup\ .\buzz\` [CONTRIBUTING.md:106]().

---

## Common Development Tasks

### Internationalization Workflow

Buzz uses `gettext` for translations. The workflow is managed via the `Makefile`.

*   **Extract Strings**: `make translation_po locale=[locale]` (e.g., `en_US`) [CONTRIBUTING.md:7-14]().
*   **Compile**: `make translation_mo` to generate the `.mo` files used at runtime [CONTRIBUTING.md:17]().

### Model Storage and Caching

During development, models are cached in platform-specific directories:
*   **Linux**: `~/.cache/Buzz`
*   **macOS**: `~/Library/Caches/Buzz`
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache`

The environment variable `HF_HOME` is used to control where HuggingFace models are stored [buzz/buzz.py:16-23]().

**Sources**: [docs/docs/faq.md:6-12](), [buzz/buzz.py:19-23]()

---

## Debugging and Troubleshooting

### Log File Locations

Logs are essential for debugging application crashes or transcription errors.
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Logs\logs.txt` [CONTRIBUTING.md:33]().
*   **macOS**: `~/Library/Logs/Buzz/logs.txt` [CONTRIBUTING.md:32]().
*   **Linux**: Check terminal output or the `user_log_dir` [buzz/buzz.py:67-77]().

### Testing Development Builds

Developers can verify fixes by checking the CI artifacts on GitHub Actions. The `latest/edge` channel on Snap also provides the most recent development version for Linux [CONTRIBUTING.md:37-39]().

---

## Next Steps

*   For detailed environment setup with platform-specific troubleshooting, see [Setting Up Development Environment](#6.1)
*   For deep technical details on module organization and design patterns, see [Code Architecture Deep Dive](#6.2)
*   For code style guidelines and PR submission process, see [Contributing Guidelines](#6.3)

---

