<!-- source: DeepWiki mcp.deepwiki.com · repo hacksider/Deep-Live-Cam · page 2 Installation Guide · fetched 2026-11-19 -->

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/ui.json](modules/ui.json)
- [requirements.txt](requirements.txt)

</details>



This guide covers the installation process for Deep-Live-Cam, a real-time face swap and video deepfake application. This document explains both pre-built and manual installation options as well as how to set up GPU acceleration for optimal performance.

## SCOPING: This page has child pages
This is a PARENT page. The following child pages provide granular technical details:
- [Basic Installation](#2.1) — Step-by-step instructions for standard Python environment setup across Windows, Linux, and macOS.
- [GPU Acceleration Setup](#2.2) — Detailed instructions for setting up CUDA, CoreML, DirectML, and OpenVINO execution providers.
- [Model Download and Setup](#2.3) — Explain how to download and configure the required AI models (inswapper, GFPGAN, GPEN).

---

## Installation Options Overview

Deep-Live-Cam offers two main installation methods: pre-built packages for non-technical users and manual installation from source code for more advanced users.

### High-Level Installation Flow
The following diagram maps the installation process to the core components required by the system.

```mermaid
flowchart TD
    Start["InstallationOptions"] --> A{"TechnicalExperience?"}
    A -->|"Basic"| B["PrebuiltInstallation"]
    A -->|"Advanced"| C["ManualInstallation"]
    
    B --> D["DownloadPrebuiltUltimate"]
    B --> E["RunExecutable"]
    
    C --> G["InstallPlatformPrerequisites"]
    C --> H["gitCloneDeepLiveCam"]
    C --> I["DownloadOnnxModelsToModelsDir"]
    C --> J["PipInstallRequirements"]
    C --> K["ConfigureExecutionProviders"]
    
    D --> F["InstallationComplete"]
    E --> F
    K --> F
```
Sources: [README.md:33-39](), [README.md:131-189]()

---

## Pre-built Installation

The pre-built version is available for Windows, Mac Silicon, and CPU users. This version includes exclusive features and is recommended for non-technical users as it simplifies requirement handling. For details, see [Basic Installation](#2.1).

**Steps:**
1. Visit the official quickstart: [deeplivecam.net/index.php/quickstart](https://deeplivecam.net/index.php/quickstart).
2. Download and run the package.

Sources: [README.md:33-40]()

---

## Manual Installation

Manual installation provides control over the environment and is necessary for Linux users or developers.

### Platform Prerequisites
The application relies on specific system-level binaries before the Python environment can be initialized.

| Prerequisite | Recommended Version | File Reference |
|--------------|---------------------|----------------|
| Python | 3.14 (3.11-3.14 supported) | [README.md:144-144]() |
| ffmpeg | Latest (`iex (irm ffmpeg.tc.ht)`) | [README.md:147-147]() |
| VS Runtimes | 2022 (Windows) | [README.md:148-148]() |

Sources: [README.md:142-149]()

### Dependency Mapping
This diagram bridges the natural language setup steps to the specific code entities and requirements files.

```mermaid
graph TD
    subgraph EnvironmentSetup
        VENV["PythonVenvCmd"]
        REQ["requirements.txt"]
    end
    
    subgraph CodeEntitySpace
        ONNX["onnxruntime-gpu / silicon"]
        INSIGHT["insightface==0.7.3"]
        PYSIDE["PySide6>=6.7"]
        NSFW["opennsfw2==0.18.0"]
    end
    
    VENV --> REQ
    REQ --> ONNX
    REQ --> INSIGHT
    REQ --> PYSIDE
    REQ --> NSFW
    
    subgraph ModelAssets
        SWAPPER["inswapper_128_fp16.onnx"]
        ENHANCER["gfpgan-1024.onnx"]
    end
    
    ONNX --> SWAPPER
    INSIGHT --> SWAPPER
```
Sources: [requirements.txt:1-18](), [README.md:157-162]()

---

## GPU Acceleration Setup

To achieve real-time performance, Deep-Live-Cam utilizes different `onnxruntime` execution providers depending on the hardware.

*   **NVIDIA (CUDA):** Uses `onnxruntime-gpu` for hardware acceleration. For details, see [GPU Acceleration Setup](#2.2).
*   **Apple Silicon (CoreML):** Uses `onnxruntime` optimized for ARM64 macOS.
*   **DirectML / OpenVINO:** Supported via appropriate ONNX runtime configurations.

**Example CUDA/GPU Configuration Reference:**
```bash
pip install -r requirements.txt
python run.py --execution-provider cuda
```
Sources: [requirements.txt:12-14](), [README.md:164-181]()

---

## Model Setup

The application requires specific pre-trained models to be placed in the `/models` directory. Without these, the frame processors will fail to initialize.

1.  **Face Swapper:** `inswapper_128_fp16.onnx` [README.md:160-160]()
2.  **Face Enhancer:** `gfpgan-1024.onnx` [README.md:159-159]()

For download links and configuration, see [Model Download and Setup](#2.3).

Sources: [README.md:157-162](), [models/instructions.txt:1-4]()

---

## Troubleshooting & Verification

### Common Fixes
*   **Virtual Environment:** It is highly recommended to use a virtual environment (`venv`) to avoid package conflicts [README.md:166-168]().
*   **GUI Configuration:** The application UI styles are defined in `modules/ui.json`, ensuring consistent appearance across platforms [modules/ui.json:1-158]().

### Verification
Run the application using:
```bash
python run.py
```
If successful, the GUI will launch.

Sources: [README.md:166-181](), [modules/ui.json:1-158]()

---

