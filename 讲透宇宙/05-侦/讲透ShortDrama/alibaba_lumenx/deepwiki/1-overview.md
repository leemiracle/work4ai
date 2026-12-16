<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- README.md
- README_EN.md
- USER_MANUAL.md
- docs/images/LumenX-Studio-Banner-cybr.png
- docs/images/architecture-cybr.png
- docs/images/playground-overview.jpg
- docs/images/studio-storyboard.jpg
- frontend/public/LumenX-cybr.png
- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/utils/audio_extractor.py

</details>



This page describes the purpose, architecture, and major subsystems of **LumenX Studio**. It is intended as the entry point for the wiki. For setup instructions see [Getting Started](#1.1); for domain terminology see [Core Concepts and Workflows](#1.2).

---

## Purpose

LumenX is an AI-native motion comic and short-video creation platform. It transforms creative text into publishable dynamic videos, providing a complete workflow from script analysis to final export, while also supporting standalone image/video generation. The platform currently includes two core modules: **LumenX Studio** for pipeline-first comic/video production, and **LumenX Playground** for standalone image/video generation.

Sources: [README_EN.md:24-31](), [README.md:24-31]()

---

## Production Workflow

LumenX Studio structures work around a multi-step pipeline, evolving from a legacy 9-step I2V workflow to a unified 5-step R2V workflow. Each step corresponds to a distinct frontend module and a backend subsystem. The end-to-end process typically flows from script analysis to final video export.

**Production Pipeline: Script to Video**

```mermaid
flowchart LR
  S1["Script\n(LLM Analysis)"]
  S2["Art Direction\n(Visual Style)"]
  S3["Cast & Assets\n(Character/Scene/Prop Generation)"]
  S4["Storyboard\n(Frame Composition & Video Generation)"]
  S5["Assembly & Export\n(Audio, Mix, Final Video)"]

  S1 --> S2 --> S3 --> S4 --> S5
```

For a detailed breakdown of the workflow modes and pipeline stages, see [Core Concepts and Workflows](#1.2).

Sources: [README_EN.md:40-48](), [README.md:40-48]()

---

## Major Subsystems

LumenX is composed of several distinct subsystems that collaborate at runtime. These include a Python FastAPI backend, a model and provider catalog layer, a Next.js frontend, and desktop shells built with Tauri or PyInstaller.

**LumenX System Architecture**

```mermaid
graph TD
    subgraph "Desktop Shells"
        Tauri["Tauri (Modern Desktop)"]
        PyInstaller["PyInstaller + pywebview (Legacy Desktop)"]
    end

    subgraph "Frontend (Next.js 14 / React 18)"
        FE_APP["frontend/src/app\n(App Router, Layouts)"]
        FE_COMPONENTS["frontend/src/components\n(UI Modules, Shared Components)"]
        FE_STATE["frontend/src/store\n(Zustand Stores: projectStore, playgroundStore)"]
        FE_API["frontend/src/lib/api.ts\n(API Client)"]
    end

    subgraph "Backend (Python FastAPI)"
        BE_COMIC_GEN["src/apps/comic_gen/api.py\n(Studio API Endpoints)"]
        BE_PLAYGROUND["src/apps/playground/api.py\n(Playground API Endpoints)"]
        BE_PIPELINE["src/apps/comic_gen/pipeline.py\n(ComicGenPipeline Orchestrator)"]
        BE_LLM["src/apps/comic_gen/llm.py\n(ScriptProcessor, Prompt Polish)"]
        BE_ASSETS["src/apps/comic_gen/assets.py\n(AssetGenerator)"]
        BE_VIDEO["src/apps/comic_gen/video.py\n(VideoGenerator)"]
        BE_AUDIO["src/apps/comic_gen/audio.py\n(AudioGenerator)"]
        BE_EXPORT["src/apps/comic_gen/export.py\n(ExportManager)"]
    end

    subgraph "Model & Provider Layer"
        MODEL_CATALOG["config/model_catalog\n(Declarative Model Definitions)"]
        PROVIDER_ADAPTERS["src/models\n(Provider Adapters: Wanx, Kling, Vidu, MuleRouter)"]
        PROVIDER_REGISTRY["src/utils/provider_registry.py\n(Endpoint/Credential Resolution)"]
        OSS_UTILS["src/utils/oss_utils.py\n(OSS Storage Integration)"]
    end

    subgraph "External AI Services & Infrastructure"
        DASHSCOPE["DashScope (Wanx, Qwen, CosyVoice, etc.)"]
        MULERUN["MuleRun (Seedance, GPT-Image-2)"]
        KLING_DIRECT["Kling Direct API"]
        VIDU_DIRECT["Vidu Direct API"]
        ALIBABA_OSS["Alibaba Cloud OSS"]
        FFMPEG["FFmpeg (Local Video Processing)"]
    end

    Tauri --> FE_APP
    PyInstaller --> FE_APP
    FE_APP --> FE_COMPONENTS
    FE_COMPONENTS --> FE_STATE
    FE_COMPONENTS --> FE_API
    FE_API --> BE_COMIC_GEN
    FE_API --> BE_PLAYGROUND

    BE_COMIC_GEN --> BE_PIPELINE
    BE_PLAYGROUND --> BE_PIPELINE
    BE_PIPELINE --> BE_LLM
    BE_PIPELINE --> BE_ASSETS
    BE_PIPELINE --> BE_VIDEO
    BE_PIPELINE --> BE_AUDIO
    BE_PIPELINE --> BE_EXPORT

    BE_LLM --> PROVIDER_ADAPTERS
    BE_ASSETS --> PROVIDER_ADAPTERS
    BE_VIDEO --> PROVIDER_ADAPTERS
    BE_AUDIO --> PROVIDER_ADAPTERS
    BE_EXPORT --> FFMPEG

    PROVIDER_ADAPTERS --> MODEL_CATALOG
    PROVIDER_ADAPTERS --> PROVIDER_REGISTRY
    PROVIDER_ADAPTERS --> OSS_UTILS

    PROVIDER_REGISTRY --> DASHSCOPE
    PROVIDER_REGISTRY --> MULERUN
    PROVIDER_REGISTRY --> KLING_DIRECT
    PROVIDER_REGISTRY --> VIDU_DIRECT
    OSS_UTILS --> ALIBABA_OSS
```

Sources: [README_EN.md:179-201](), [README.md:179-201](), [src/apps/comic_gen/api.py:69-71](), [src/apps/comic_gen/pipeline.py:75-80]()

---

## Directory Layout

The codebase is organized into `frontend/` for the Next.js application and `src/` for the Python backend. Configuration for AI models is found under `config/model_catalog/`, and all generated outputs are stored in `output/`.

```
lumenx/
├── frontend/                  # Next.js Frontend
│   └── src/components/
│       ├── modules/playground/   # Playground module
│       ├── modules/              # Studio business modules
│       └── layout/               # Global layout
├── src/
│   ├── apps/comic_gen/        # Studio backend (API + Pipeline)
│   ├── apps/playground/       # Playground backend (API + Service)
│   ├── models/                # AI model adapters (Wanx/Kling/Vidu/MuleRouter)
│   └── audio/                 # TTS voice synthesis
├── config/model_catalog/      # Model catalog (YAML → JSON)
└── output/                    # Generated outputs (local storage)
```

Sources: [README_EN.md:187-201](), [README.md:187-201]()

---

## Backend

The backend is a **FastAPI** application, primarily defined in `src/apps/comic_gen/api.py` and `src/apps/playground/api.py`. It orchestrates the entire content generation pipeline. All project and asset data is persisted locally in the `output/` directory, managed by the `ComicGenPipeline` class [src/apps/comic_gen/pipeline.py:72]().

The `ComicGenPipeline` [src/apps/comic_gen/pipeline.py:72]() is the central orchestrator, initializing and delegating tasks to specialized components like `ScriptProcessor` [src/apps/comic_gen/pipeline.py:75](), `AssetGenerator` [src/apps/comic_gen/pipeline.py:76](), `StoryboardGenerator` [src/apps/comic_gen/pipeline.py:77](), `VideoGenerator` [src/apps/comic_gen/pipeline.py:78](), `AudioGenerator` [src/apps/comic_gen/pipeline.py:79](), and `ExportManager` [src/apps/comic_gen/pipeline.py:80](). Long-running generation tasks are handled asynchronously using background tasks and tracked internally.

For a detailed overview of the backend architecture, data models, and API endpoints, see [Backend](#2).

Sources: [src/apps/comic_gen/api.py:57](), [src/apps/comic_gen/pipeline.py:72-80](), [src/apps/comic_gen/api.py:70-71]()

---

## Model and Provider Layer

LumenX abstracts various AI providers and models through a declarative model catalog and a Python provider registry. The `config/model_catalog` directory contains YAML definitions for different model families (e.g., `wan`, `kling`, `vidu`, `pixverse`, `seedance`, `qwen`, `gpt-image`, `happyhorse`). These definitions are compiled into `model_catalog.json` and used by the frontend for model selection and parameter configuration.

The `src/models` directory houses base abstractions and specific adapters for providers like Wanx, MuleRouter, Kling, and Vidu, supporting various generation modes (T2I, I2I, T2V, I2V, R2V). The `src/utils/provider_registry.py` module handles the resolution of provider capabilities, credentials, and endpoint overrides.

For an in-depth look at how models are cataloged and integrated, see [Model and Provider Layer](#3).

Sources: [README_EN.md:93-107](), [README.md:93-107](), [src/apps/comic_gen/models.py:107-125](), [src/apps/comic_gen/llm.py:120-208]()

---

## Frontend

The frontend is a **Next.js 14** application built with React. It provides the user interface for both LumenX Studio and LumenX Playground. Key components include the application shell, global navigation, and feature-specific modules. State management is handled using Zustand stores, such as `projectStore` [frontend/src/store/projectStore.ts:1](), and communication with the backend is managed through an `axios`-based API client [frontend/src/lib/api.ts:1]().

The frontend dynamically adapts its API URL based on the environment (development, production, or desktop shell) [frontend/src/lib/api.ts:10-39](). It supports internationalization and theming, providing a consistent user experience.

For a comprehensive understanding of the frontend architecture, state management, and UI components, see [Frontend](#4).

Sources: [frontend/src/lib/api.ts:1-42](), [frontend/src/store/projectStore.ts:1-3]()

---

## Desktop Application and Packaging

LumenX can be deployed as a cross-platform desktop application. The modern approach uses **Tauri** with a Python sidecar, while a legacy option involves **PyInstaller** and `pywebview`. In both cases, the Python backend runs locally, typically listening on `http://127.0.0.1:17177`, and the frontend is served within a webview window. User-specific data and configurations are stored in a dedicated directory (e.g., `~/.lumen-x/`).

For detailed information on desktop packaging and deployment options, see [Desktop Application and Packaging](#5).

Sources: [README_EN.md:135-149](), [README.md:135-149](), [USER_MANUAL.md:25-32]()

---

