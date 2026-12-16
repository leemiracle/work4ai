<!-- source: DeepWiki mcp.deepwiki.com · repo PDFMathTranslate/PDFMathTranslate · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [pyproject.toml](pyproject.toml)

</details>



This document guides you through installing PDFMathTranslate and performing your first PDF translation. It provides an overview of installation methods, system requirements, and basic usage patterns. For detailed installation instructions, see [Installation](#2.1). For comprehensive usage examples, see [Quick Start Guide](#2.2).

For information about advanced configuration options, see [Advanced Configuration](#6). For details about different user interfaces, see [User Interfaces](#3).

## Prerequisites

PDFMathTranslate requires the following system specifications:

| Requirement | Specification |
|-------------|---------------|
| Python Version | 3.11 or 3.12 (for pip/uv installation) |
| Operating System | Windows, Linux, macOS, or Docker-compatible platform |
| Network Access | Required for translation services and model downloads |
| Disk Space | ~200 MB for Python installation, ~500 MB for Docker image |

**Sources:** [README.md:97](), [pyproject.toml:8]()

## Installation Methods Overview

PDFMathTranslate provides multiple installation channels to accommodate different user needs and technical environments:

```mermaid
graph TB
    User["User"]
    
    subgraph "Python-Based Installation"
        UV["uv tool install<br/>pdf2zh"]
        PIP["pip install<br/>pdf2zh"]
    end
    
    subgraph "Standalone Applications"
        WinExe["Windows Executable<br/>pdf2zh.exe"]
        Docker["Docker Image<br/>byaidu/pdf2zh"]
    end
    
    subgraph "Integration Tools"
        Zotero["Zotero Plugin<br/>zotero-pdf2zh"]
        Online["Online Services<br/>pdf2zh.com"]
    end
    
    subgraph "Entry Points"
        CLI["CLI: pdf2zh command<br/>pdf2zh.pdf2zh:main"]
        GUI["Web GUI: pdf2zh -i<br/>Gradio on :7860"]
    end
    
    User --> UV
    User --> PIP
    User --> WinExe
    User --> Docker
    User --> Zotero
    User --> Online
    
    UV --> CLI
    PIP --> CLI
    WinExe --> GUI
    Docker --> GUI
    
    CLI --> GUI
```

**Diagram: Installation methods and their relationship to entry points**

The following table summarizes each installation method:

| Method | Target User | Internet Required | Complexity | Documentation |
|--------|-------------|-------------------|------------|---------------|
| **uv tool** | Python developers | Yes (initial) | Low | [Installation](#2.1) |
| **pip** | Python users | Yes (initial) | Low | [Installation](#2.1) |
| **Windows .exe** | End users | Yes (first run) | Very Low | [Installation](#2.1) |
| **Docker** | DevOps/Cloud | Yes (initial) | Medium | [Docker Deployment](#3.3) |
| **Zotero Plugin** | Researchers | Yes | Medium | [Zotero Plugin](#3.7) |
| **Online Service** | Casual users | Yes (always) | None | N/A |

**Sources:** [README.md:92-204](), [pyproject.toml:78-80]()

## Quick Installation

The fastest way to get started on most systems:

**Using uv (recommended for Python users):**
```bash
pip install uv
uv tool install --python 3.12 pdf2zh
```

**Using pip:**
```bash
pip install pdf2zh
```

**Using Docker:**
```bash
docker pull byaidu/pdf2zh
docker run -d -p 7860:7860 byaidu/pdf2zh
```

**Windows Standalone:**
1. Download `pdf2zh-version-win64.zip` from the [releases page](https://github.com/Byaidu/PDFMathTranslate/releases)
2. Extract and double-click `pdf2zh.exe`

**Sources:** [README.md:94-192]()

## Network Configuration

Users in regions with restricted access to Hugging Face may need to configure an alternative endpoint before first use. The system requires downloading the DocLayout-YOLO ONNX model on initial execution.

**For bash/zsh:**
```bash
export HF_ENDPOINT=https://hf-mirror.com
```

**For PowerShell:**
```powershell
$env:HF_ENDPOINT = "https://hf-mirror.com"
```

**Sources:** [README.md:224-240]()

## First Translation Workflow

The following diagram illustrates the typical workflow from installation to viewing translated output:

```mermaid
flowchart LR
    subgraph "Setup Phase"
        Install["Installation<br/>pip/uv/docker/exe"]
        ModelDownload["Automatic Model Download<br/>DocLayout-YOLO ONNX"]
    end
    
    subgraph "Translation Phase"
        Input["Input PDF<br/>local file or URL"]
        Command["Execute Command<br/>pdf2zh document.pdf"]
        Processing["Translation Processing<br/>See pipeline in #5"]
    end
    
    subgraph "Output Phase"
        MonoPDF["document-mono.pdf<br/>Translated only"]
        DualPDF["document-dual.pdf<br/>Bilingual side-by-side"]
        ViewOutput["View in PDF reader"]
    end
    
    Install --> ModelDownload
    ModelDownload --> Input
    Input --> Command
    Command --> Processing
    Processing --> MonoPDF
    Processing --> DualPDF
    MonoPDF --> ViewOutput
    DualPDF --> ViewOutput
```

**Diagram: End-to-end workflow from installation to viewing output**

**Sources:** [README.md:106-127]()

## Basic Command Structure

The `pdf2zh` command-line tool follows this pattern:

```bash
pdf2zh [OPTIONS] INPUT_FILE
```

**Minimal example (translates to Chinese using Google Translate):**
```bash
pdf2zh document.pdf
```

**Specifying target language:**
```bash
pdf2zh document.pdf -lo en  # Translate to English
```

**Using a different translation service:**
```bash
pdf2zh document.pdf -s deepl  # Use DeepL instead of Google
```

**Launching the web GUI:**
```bash
pdf2zh -i
```

The CLI entry point is defined as `pdf2zh.pdf2zh:main`.

**Sources:** [README.md:107-152](), [README.md:254-279](), [pyproject.toml:79]()

## Understanding Output Files

PDFMathTranslate generates two output files in the current working directory:

```mermaid
graph LR
    Input["input.pdf"]
    
    subgraph "Translation Process"
        Process["pdf2zh execution"]
    end
    
    subgraph "Output Files"
        Mono["input-mono.pdf<br/>Target language only<br/>Original layout preserved"]
        Dual["input-dual.pdf<br/>Bilingual document<br/>Source | Translation"]
    end
    
    Input --> Process
    Process --> Mono
    Process --> Dual
```

**Diagram: Output file generation**

| Output File | Description | Use Case |
|-------------|-------------|----------|
| `*-mono.pdf` | Contains only translated text in target language | Distribution to readers who only need the translation |
| `*-dual.pdf` | Side-by-side bilingual document with original and translation | Academic review, language learning, verification |

Both output formats preserve mathematical formulas, document layout, figures, and tables.

**Sources:** [README.md:53-57](), [README.md:106-126]()

## Interface Selection Guide

PDFMathTranslate provides multiple interfaces. Choose based on your use case:

| Interface | Command | Use Case | Port | Details |
|-----------|---------|----------|------|---------|
| **CLI** | `pdf2zh file.pdf` | Batch processing, automation, scripting | N/A | [Command-Line Interface](#3.1) |
| **Web GUI** | `pdf2zh -i` | Interactive use, parameter experimentation | 7860 | [Web GUI (Gradio)](#3.2) |
| **Docker** | `docker run -p 7860:7860 byaidu/pdf2zh` | Cloud deployment, isolation | 7860 | [Docker Deployment](#3.3) |
| **Python API** | `from pdf2zh import translate` | Programmatic integration | N/A | [Python API](#3.5) |

**Sources:** [README.md:144-155](), [README.md:187-198](), [README.md:254-279]()

## Translation Service Configuration

PDFMathTranslate defaults to Google Translate (no API key required). To use other services, configure environment variables before running:

**Example for OpenAI:**
```bash
export OPENAI_API_KEY="sk-..."
pdf2zh document.pdf -s openai
```

**Example for DeepL:**
```bash
export DEEPL_AUTH_KEY="..."
pdf2zh document.pdf -s deepl
```

For comprehensive service configuration, see [Translation Services](#4) and [Service Configuration](#4.1).

**Sources:** [README.md:161-228](), [pyproject.toml:22-23]()

## Verification of Successful Installation

To verify installation is successful, run:

```bash
pdf2zh --version
```

**Successful first run indicators:**
1. Model loading/download progress appears.
2. Translation progress bar shows processing pages.
3. Two output PDF files are created in the current directory.

**Sources:** [README.md:69](), [README.md:106-126](), [README.md:226-240]()

## Common First-Time Issues

| Issue | Symptom | Solution | Reference |
|-------|---------|----------|-----------|
| Model download failure | "Unable to download model" | Set `HF_ENDPOINT` environment variable | See Network Configuration above |
| Missing vc_redist.x64.exe | Windows exe fails to launch | Install [Visual C++ Redistributable](https://aka.ms/vs/17/release/vc_redist.x64.exe) | [README.md:169]() |
| Python version mismatch | Installation fails | Use Python 3.11-3.12 | [pyproject.toml:8]() |
| Port 7860 in use | GUI fails to start | Use `--serverport` flag | [README.md:273]() |

For additional troubleshooting, see [Troubleshooting](#10).

**Sources:** [README.md:167-171](), [README.md:224-240](), [pyproject.toml:8]()

## Next Steps

1. **Explore CLI options**: See [Command-Line Interface](#3.1) for all available flags.
2. **Try the web interface**: Launch with `pdf2zh -i` and explore the graphical interface.
3. **Configure advanced options**: See [Advanced Configuration](#6) for custom prompts and font management.
4. **Set up translation services**: Configure API keys in [Service Configuration](#4.1).

**Sources:** [README.md:244-281]()

---

