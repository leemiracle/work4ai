# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- .github/workflows/backend-ci.yml
- Dockerfile.backend
- Dockerfile.frontend
- dev.bat
- docker-compose.yml
- docker/nginx.conf
- frontend/README.md
- frontend/scripts/run-next-dev.mjs
- requirements-docker.txt
- scripts/dev-setup.js
- scripts/open-browser.js
- scripts/start-backend.js
- start_backend.sh
- start_frontend.sh
- tests/test_cross_phase.py
- tests/test_model_catalog.py

</details>



This page covers how to set up and run LumenX Studio in **development mode** from source. It covers cloning the repository, installing dependencies, configuring environment variables, and starting both the backend and frontend services.

For a conceptual overview of what LumenX Studio does and how its subsystems relate to each other, see [Overview](#1). For runtime configuration details specific to the packaged desktop application, see [Desktop Application and Packaging](#5).

---

## Prerequisites

The following tools must be installed and available on your `PATH` before proceeding.

| Requirement | Minimum Version | Purpose |
|---|---|---|
| Python | 3.11+ | Backend runtime |
| Node.js | 18+ | Frontend build and dev server |
| FFmpeg | Any recent | Video processing and audio merging |
| Alibaba Cloud DashScope API Key | — | Required for all AI model calls (Qwen/Wanx) |

Sources: [README_EN.md:107-111]()

---

## Repository Layout

**Development mode directory structure:**

```
lumenx/
├── frontend/          # Next.js 14 frontend (npm workspace)
├── src/               # Python backend source
│   ├── apps/
│   │   └── comic_gen/ # FastAPI app, pipeline, generators
│   ├── models/        # AI model interfaces (Wanx, etc.)
│   └── utils/         # Shared utilities (OSS, etc.)
├── output/            # Auto-created: generated media files
│   └── uploads/       # Uploaded reference images
├── start_backend.sh   # Backend launch script
├── requirements.txt   # Python dependencies
└── .env               # Local environment config (not committed)
```

Sources: [README_EN.md:183-193](), [start_backend.sh:1-19]()

---

## Step 1 — Clone the Repository

```bash
git clone https://github.com/alibaba/lumenx.git
cd lumenx
```

Sources: [README_EN.md:113-117]()

---

## Step 2 — Configure Environment Variables

The backend reads configuration from a `.env` file in the project root. An example template is provided.

```bash
cp .env.example .env
```

Then open `.env` and set the following variables:

| Variable | Required | Description |
|---|---|---|
| `DASHSCOPE_API_KEY` | **Yes** | Alibaba Cloud Model Studio (Bailian) API key |
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | Optional | Required only if using OSS storage |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | Optional | Required only if using OSS storage |
| `OSS_BUCKET_NAME` | Optional | OSS bucket name |
| `OSS_ENDPOINT` | Optional | OSS regional endpoint (e.g. `oss-cn-beijing.aliyuncs.com`) |
| `OSS_BASE_PATH` | Optional | Path prefix for objects stored in OSS |

`DASHSCOPE_API_KEY` is the only value required to run the system. OSS variables are optional; without them, generated files are stored on the local filesystem under `output/`. For details on OSS integration, see [OSS Storage Integration](#2.9).

To obtain a `DASHSCOPE_API_KEY`, log in at the Alibaba Cloud DashScope console and create an API key under the API-KEY management section.

Sources: [README_EN.md:119-128](), [USER_MANUAL.md:33-54]()

---

## Step 3 — Install Python Dependencies

There are two primary ways to set up the Python environment: using `scripts/dev-setup.js` for a guided setup or manually installing dependencies.

### Option A: Guided Setup with `scripts/dev-setup.js`

The `scripts/dev-setup.js` script automates the creation of a Python virtual environment, installation of Python dependencies, and installation of frontend dependencies. It also attempts to pre-download the Demucs model required for audio dubbing.

```bash
node scripts/dev-setup.js
```

This script will:
1. Create a Python virtual environment at `.venv/` if it doesn't exist [scripts/dev-setup.js:12-13]().
2. Install Python dependencies into the virtual environment using `pip install -e .` [scripts/dev-setup.js:22]().
3. Install frontend dependencies in `frontend/node_modules` if missing [scripts/dev-setup.js:29-32]().
4. Attempt to download the `htdemucs` model for audio processing [scripts/dev-setup.js:36-41]().

Sources: [scripts/dev-setup.js:1-47]()

### Option B: Manual Setup

If you prefer to set up the Python environment manually:

```bash
python3 -m venv .venv
source .venv/bin/activate # On Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Also create the output directory structure expected by the backend:

```bash
mkdir -p output/uploads
```

**Key Python packages installed:**

| Package | Role |
|---|---|
| `fastapi`, `uvicorn[standard]` | HTTP API server |
| `dashscope` | Alibaba Cloud Qwen/Wanx model SDK |
| `oss2` | Alibaba Cloud OSS client |
| `pydantic`, `pydantic-settings` | Data model validation and `.env` parsing |
| `python-dotenv` | `.env` file loading |
| `requests` | HTTP calls to AI model APIs |
| `alibabacloud-videoenhan20200320` | Video enhancement SDK |

Full dependency details are covered in [Tauri Shell](#5.1).

Sources: [requirements.txt:1-24](), [README_EN.md:128-139]()

---

## Step 4 — Start the Backend

There are two ways to start the backend: using the `start_backend.sh` script (for Linux/macOS) or `scripts/start-backend.js` (cross-platform).

### Option A: Using `start_backend.sh` (Linux/macOS)

```bash
./start_backend.sh
```

**What this script does:**

[start_backend.sh:1-19]() performs three actions before launching the server:

1. Sets `NO_PROXY=*.aliyuncs.com,localhost,127.0.0.1` to ensure Alibaba Cloud API calls bypass any system HTTP proxy (macOS system proxies are read by `requests`, but PAC rules are not parsed).
2. Changes the working directory to the project root.
3. Starts `uvicorn` targeting `src.apps.comic_gen.api:app` on port **17177**, bound to `0.0.0.0`.

Sources: [start_backend.sh:1-19]()

### Option B: Using `scripts/start-backend.js` (Cross-platform)

```bash
node scripts/start-backend.js
```

This script performs similar actions to `start_backend.sh` but is implemented in Node.js for cross-platform compatibility. It activates the Python virtual environment and starts `uvicorn` with the same parameters.

Sources: [scripts/start-backend.js:1-24]()

The backend is available at `http://localhost:17177` once the server prints its startup message.

> **Note:** The `README.md` mentions port `8000` in some places, but `start_backend.sh` and `scripts/start-backend.js` use port `17177`. The scripts are authoritative for development mode.

---

## Step 5 — Install and Start the Frontend

There are two ways to start the frontend: using the `start_frontend.sh` script (for Linux/macOS) or `dev.bat` (for Windows), or manually.

### Option A: Using `start_frontend.sh` (Linux/macOS)

```bash
./start_frontend.sh
```

This script navigates into the `frontend` directory, checks if `node_modules` exists, installs dependencies if not, and then runs `npm run dev`.

Sources: [start_frontend.sh:1-18]()

### Option B: Using `dev.bat` (Windows)

```bash
dev.bat
```

This batch script performs similar actions to `start_frontend.sh` for Windows users. It checks for `node_modules` and runs `npm install` if necessary, then executes `npm run dev`.

Sources: [dev.bat:1-9]()

### Option C: Manual Frontend Start

```bash
cd frontend
npm install # Only if node_modules is missing
npm run dev
```

The `npm run dev` command internally uses `frontend/scripts/run-next-dev.mjs` [frontend/README.md:8](). This script automatically enables Watchpack polling on macOS to prevent `EMFILE` errors in large workspaces, improving development stability [frontend/scripts/run-next-dev.mjs:17-24]().

The Next.js development server starts on `http://localhost:3008`. In development mode, the frontend API client (`src/api.ts`) automatically targets the backend at `http://localhost:17177`.

Sources: [README_EN.md:142-148](), [frontend/scripts/run-next-dev.mjs:1-67]()

---

## Service Map

**Development mode: ports and entry points**

```mermaid
graph TD
  Browser["Browser\nhttp://localhost:3008"]
  NextDev["Next.js Dev Server\n(npm run dev)\nfrontend/"]
  FastAPI["FastAPI / uvicorn\n(start_backend.sh / scripts/start-backend.js)\nsrc.apps.comic_gen.api:app\nport 17177"]
  DashScope["Alibaba Cloud\nDashScope API\n(Qwen + Wanx)"]
  OSS["Alibaba Cloud OSS\n(optional)"]
  OutputDir["output/\n(local filesystem)"]

  Browser --> NextDev
  NextDev --> FastAPI
  FastAPI --> DashScope
  FastAPI --> OSS
  FastAPI --> OutputDir
```

Sources: [start_backend.sh:19](), [scripts/start-backend.js:17-18](), [frontend/scripts/run-next-dev.mjs:41](), [scripts/open-browser.js:10-11]()

---

## Setup Flow

**Sequence of setup steps and the files they affect:**

```mermaid
flowchart TD
  A["git clone"] --> B["cp .env.example .env"]
  B --> C["Edit .env:\nDASHSCOPE_API_KEY"]
  C --> D1["node scripts/dev-setup.js\n(Automated Python/Node setup)"]
  C --> D2["Manual Python Setup:\npython3 -m venv .venv\nsource .venv/bin/activate\npip install -r requirements.txt"]
  D1 & D2 --> E["mkdir -p output/uploads"]
  E --> F1["./start_backend.sh\n(Linux/macOS)"]
  E --> F2["node scripts/start-backend.js\n(Cross-platform)"]
  F1 & F2 --> G1["./start_frontend.sh\n(Linux/macOS)"]
  F1 & F2 --> G2["dev.bat\n(Windows)"]
  F1 & F2 --> G3["Manual Frontend Start:\ncd frontend && npm install && npm run dev"]
  G1 & G2 & G3 --> H["Open http://localhost:3008"]
```

Sources: [README_EN.md:104-148](), [start_backend.sh:1-19](), [scripts/dev-setup.js:1-47](), [scripts/start-backend.js:1-24](), [start_frontend.sh:1-18](), [dev.bat:1-9](), [frontend/scripts/run-next-dev.mjs:1-67]()

---

## Accessing the Application

Once both services are running:

| Resource | URL |
|---|---|
| Frontend application | `http://localhost:3008` |
| Backend API root | `http://localhost:17177` |
| Swagger UI (API docs) | `http://localhost:17177/docs` |
| ReDoc (API docs) | `http://localhost:17177/redoc` |

The Swagger UI at `/docs` provides a complete interactive reference for all REST endpoints. For documentation of the API surface, see [REST API Endpoints](#2.3).

Sources: [README_EN.md:152-155](), [start_backend.sh:12](), [scripts/open-browser.js:10-11]()

---

## Optional: Docker Compose Setup

LumenX can also be run using Docker Compose, which sets up both the backend and frontend services in containers. This is useful for consistent environments or deployment.

To use Docker Compose:

1.  Ensure Docker and Docker Compose are installed.
2.  Copy the example environment file: `cp .env.example .env`
3.  Edit `.env` to include your `DASHSCOPE_API_KEY` and any other desired configurations (e.g., OSS settings).
4.  Build and run the services:

    ```bash
    docker compose up --build
    ```

This command will:
*   Build the `backend` service using `Dockerfile.backend` [docker-compose.yml:5-7]().
*   Build the `frontend` service using `Dockerfile.frontend` [docker-compose.yml:19-21]().
*   Mount the local `output/` directory to `/app/output` inside the backend container for persistence of generated files [docker-compose.yml:14-15]().
*   Expose the backend on port `17177` and the frontend on port `3000` (mapped from container port `80`) [docker-compose.yml:16-17](), [docker-compose.yml:22-23]().
*   Pass environment variables from `.env` to the backend container [docker-compose.yml:9-10]().
*   Set `NO_PROXY` for the backend container to bypass proxy for Alibaba Cloud services [docker-compose.yml:11-12]().

Once running, the frontend will be accessible at `http://localhost:3000` and the backend API at `http://localhost:17177`.

Sources: [docker-compose.yml:1-28](), [Dockerfile.backend](), [Dockerfile.frontend](), [requirements-docker.txt](), [docker/nginx.conf]()

---

## Optional: OSS Storage Configuration

Without OSS configured, all generated images and videos are saved under `output/` on the local filesystem and served via FastAPI's static file handler.

To enable OSS (recommended for larger projects or cross-device workflows):

1. Create a **Private** bucket in the Alibaba Cloud OSS console.
2. Create a RAM user with OSS read/write permissions and generate an AccessKey.
3. Add the following to `.env`:

```env
ALIBABA_CLOUD_ACCESS_KEY_ID=LTAI5t...
ALIBABA_CLOUD_ACCESS_KEY_SECRET=...
OSS_BUCKET_NAME=my-lumenx-bucket
OSS_ENDPOINT=oss-cn-beijing.aliyuncs.com
OSS_BASE_PATH=lumenx
```

The `OSS_ENDPOINT` value should not include the `https://` prefix. The `OSSImageUploader` utility (see [OSS Storage Integration](#2.9)) reads these variables at startup and generates signed URLs with a 2-hour TTL for display and a 30-minute TTL for AI API calls.

Sources: [README_EN.md:163-178](), [USER_MANUAL.md:59-82]()

---

## Config File Locations by Mode

| Mode | Config Location |
|---|---|
| Development | `.env` in project root |
| Packaged desktop app | `~/.lumen-x/config.json` |

For details on the packaged application configuration, see [Desktop Application and Packaging](#5).

Sources: [README_EN.md:175-178](), [USER_MANUAL.md:24-30]()

---

# Page: Core Concepts and Workflows

# Core Concepts and Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/6-visual-design-v0.2/03-review-hub/index.html
- docs/design/mock-02-storyboard-r2v.html
- docs/design/r2v-workflow-v3-unified.md
- docs/design/tasty-sam/HANDOFF-R2V-MOCKMATCH.md
- docs/design/tasty-sam/theming/PHASE2-WHITE-ALPHA-MAPPING.md
- docs/design/tasty-sam/theming/PHASE3-LOGO-ACCEPTANCE.md
- frontend/messages/en.json
- frontend/messages/zh.json
- frontend/src/components/layout/PipelineSidebar.tsx
- frontend/src/components/project/ProjectClient.tsx
- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page defines the domain vocabulary and data structures used throughout the LumenX Studio codebase. It is the reference for understanding what every major entity represents before reading the detailed implementation pages. For how these entities are implemented as Pydantic models, see [Data Models](). For how the pipeline orchestrates them, see [ComicGen Pipeline]().

---

## The Production Pipeline

LumenX Studio converts raw novel text into a finished motion comic through six sequential pipeline stages. Every stage produces or consumes one or more domain entities.

**Pipeline stage flow**

```mermaid
flowchart LR
  S1["1. Script Analysis\n(LLM entity extraction)"]
  S2["2. Asset Generation\n(T2I / I2I)"]
  S3["3. Storyboard\n(frame layout + render)"]
  S4["4. Video Generation\n(I2V / R2V)"]
  S5["5. Audio Generation\n(TTS / SFX / BGM)"]
  S6["6. Export\n(FFmpeg merge)"]

  S1 --> S2 --> S3 --> S4 --> S5 --> S6
```

Sources: [frontend/messages/zh.json:1-25](), [frontend/messages/en.json:1-25]()

---

## Domain Model and Workflows

LumenX Studio supports two primary workflow modes: the unified R2V 5-step workflow and the legacy I2V 9-step workflow. Projects can also operate in either scripted or freeform content modes.

### Unified R2V 5-Step Workflow

This is the modern, streamlined workflow, designed for efficiency and leveraging advanced R2V (Reference-to-Video) capabilities. It consists of 5 main steps:

1.  **Script Editor**: Import and parse script text, extracting entities.
2.  **Art Direction**: Define the global visual style and aesthetic.
3.  **Cast**: Manage characters, scenes, and props, including asset generation and voice binding.
4.  **Storyboard**: Compose shots, refine prompts, and generate image and video takes. This step supports both T2I/I2V and direct R2V generation modes per shot.
5.  **Assembly**: Assemble the timeline, mix audio, and export the final video.

This workflow is activated when a project's `workflow_mode` is set to `"r2v"` [frontend/src/store/projectStore.ts:243](). The frontend component `ProjectClient` [frontend/src/components/project/ProjectClient.tsx:45-56]() dynamically selects the `UNIFIED_STEPS` array for navigation.

**Unified R2V 5-Step Workflow**

```mermaid
graph TD
    A[Script Editor] --> B[Art Direction]
    B --> C[Cast]
    C --> D[Storyboard]
    D --> E[Assembly]

    subgraph "Cast (Step 3)"
        C1[Character Assets]
        C2[Scene Assets]
        C3[Prop Assets]
        C4[Voice Binding]
        C --> C1
        C --> C2
        C --> C3
        C --> C4
    end

    subgraph "Storyboard (Step 4)"
        D1[Shot Composition]
        D2[Prompt Refinement]
        D3[T2I/I2V Generation]
        D4[Direct R2V Generation]
        D5[Dialogue Audio]
        D --> D1
        D --> D2
        D --> D3
        D --> D4
        D --> D5
    end

    subgraph "Assembly (Step 5)"
        E1[Timeline Editing]
        E2[Audio Mixing]
        E3[Final Export]
        E --> E1
        E --> E2
        E --> E3
    end
```

Sources: [docs/design/r2v-workflow-v3-unified.md:40-42](), [frontend/src/components/project/ProjectClient.tsx:45-56](), [frontend/messages/en.json:3-11]()

### Legacy I2V 9-Step Workflow

This is the older, more granular workflow, which separates image and video generation into distinct steps. Projects created before the unified workflow or explicitly set to `"i2v_legacy"` will follow this path.

1.  **Script**: Import and parse script text.
2.  **Art Direction**: Define the global visual style.
3.  **Assets**: Generate and manage character, scene, and prop images. (This step is largely superseded by "Cast" in the unified workflow).
4.  **Storyboard**: Compose the frame list and render each shot.
5.  **Motion**: Generate video clips from storyboard frames using I2V.
6.  **Assembly**: Assemble the timeline.
7.  **Voice Acting**: Bind voices to characters and generate dialogue audio.
8.  **Final Mix**: Multi-track audio mixing and timeline editing.
9.  **Export**: Render the final video.

The frontend component `ProjectClient` [frontend/src/components/project/ProjectClient.tsx:35-42]() dynamically selects the `LEGACY_STEPS` array for navigation if `currentProject?.workflow_mode` is not `"r2v"`.

**Legacy I2V 9-Step Workflow**

```mermaid
graph TD
    A[Script] --> B[Art Direction]
    B --> C[Assets]
    C --> D[Storyboard Composer]
    D --> E[Motion Generator]
    E --> F[Timeline Assembly]
    F --> G[Voice Acting]
    G --> H[Final Mix]
    H --> I[Export]

    subgraph "Assets (Step 3)"
        C1[Character Assets]
        C2[Scene Assets]
        C3[Prop Assets]
        C --> C1
        C --> C2
        C --> C3
    end

    subgraph "Storyboard Composer (Step 4)"
        D1[Frame List]
        D2[Frame Rendering]
        D --> D1
        D --> D2
    end

    subgraph "Motion Generator (Step 5)"
        E1[I2V Task Creation]
        E2[Video Clip Generation]
        E --> E1
        E --> E2
    end

    subgraph "Timeline Assembly (Step 6)"
        F1[Clip Merging]
        F --> F1
    end

    subgraph "Voice Acting (Step 7)"
        G1[Voice Binding]
        G2[Dialogue TTS]
        G --> G1
        G --> G2
    end

    subgraph "Final Mix (Step 8)"
        H1[Multi-track Mixing]
        H2[Volume Balance]
        H --> H1
        H --> H2
    end

    subgraph "Export (Step 9)"
        I1[Resolution/Format Selection]
        I2[Final Render]
        I --> I1
        I --> I2
    end
```

Sources: [docs/design/r2v-workflow-v3-unified.md:35-37](), [frontend/src/components/project/ProjectClient.tsx:35-42](), [frontend/messages/en.json:3-25]()

### Scripted vs. Freeform Content Modes

Projects can also be configured with a `content_mode` [frontend/src/store/projectStore.ts:243]() which influences the initial steps of the workflow:

*   **Scripted Mode**: The default mode, where the project starts with a script that is parsed and used to drive subsequent steps. All steps are available.
*   **Freeform Mode**: Designed for projects that do not start with a detailed script. In this mode, the "Script Editor" step is skipped, and the workflow begins directly at "Art Direction" [frontend/src/components/project/ProjectClient.tsx:96-98](). This allows users to generate content more spontaneously, focusing on visual and motion aspects without a predefined narrative.

Sources: [frontend/src/components/project/ProjectClient.tsx:70-83]()

---

## Entity Relationship Overview

All domain entities belong to a single `Script` project. The diagram below maps the natural-language names to their Python class names in `models.py`.

**Domain entity relationships (class names)**

```mermaid
erDiagram
  Script {
    string id
    string title
    string original_text
    string workflow_mode
    string content_mode
  }
  Series {
    string id
    string title
    string description
    string content_mode
    string workflow_mode
  }
  Character {
    string id
    string name
    int visual_weight
    string voice_id
    string source
  }
  Scene {
    string id
    string name
    string time_of_day
    string source
  }
  Prop {
    string id
    string name
    string source
  }
  StoryboardFrame {
    string id
    string scene_id
    list character_ids
    list prop_ids
    string generation_mode
  }
  VideoTask {
    string id
    string generation_mode
    string status
    string frame_id
    string asset_id
  }
  ImageAsset {
    string selected_id
    list variants
  }
  AssetUnit {
    string selected_image_id
    string selected_video_id
  }
  ArtDirection {
    string selected_style_id
  }
  ModelSettings {
    string t2i_model
    string i2i_model
    string i2v_model
  }
  PromptConfig {
    string storyboard_polish
    string video_polish
    string r2v_polish
  }
  GlobalAssetLibrary {
    list characters
    list scenes
    list props
  }

  Script ||--o{ Character : "characters"
  Script ||--o{ Scene : "scenes"
  Script ||--o{ Prop : "props"
  Script ||--o{ StoryboardFrame : "frames"
  Script ||--o{ VideoTask : "video_tasks"
  Script ||--o| ArtDirection : "art_direction"
  Script ||--|| ModelSettings : "model_settings"
  Script ||--|| PromptConfig : "prompt_config"
  Script }|--|| Series : "series_id"

  Series ||--o{ Character : "characters"
  Series ||--o{ Scene : "scenes"
  Series ||--o{ Prop : "props"
  Series ||--o| ArtDirection : "art_direction"
  Series ||--|| ModelSettings : "model_settings"
  Series ||--|| PromptConfig : "prompt_config"

  StoryboardFrame }o--|| Scene : "scene_id"
  StoryboardFrame }o--o{ Character : "character_ids"
  StoryboardFrame }o--o{ Prop : "prop_ids"
  StoryboardFrame ||--o| ImageAsset : "rendered_image_asset"
  StoryboardFrame ||--o{ VideoTask : "video_tasks"

  Character ||--o| AssetUnit : "reference_sheet"
  Scene ||--o| ImageAsset : "image_asset"
  Prop ||--o| ImageAsset : "image_asset"

  GlobalAssetLibrary ||--o{ Character : "characters"
  GlobalAssetLibrary ||--o{ Scene : "scenes"
  GlobalAssetLibrary ||--o{ Prop : "props"
```

Sources: [src/apps/comic_gen/models.py:85-266](), [frontend/src/store/projectStore.ts:33-187](), [src/apps/comic_gen/pipeline.py:89]()

---

## Core Entities

### Script

`Script` ([src/apps/comic_gen/models.py:240-266]()) is the top-level project container. Everything belongs to a single script.

| Field | Type | Purpose |
|---|---|---|
| `id` | `str` | Unique project identifier |
| `title` | `str` | Human-readable project name |
| `original_text` | `str` | The raw novel/script text submitted by the user |
| `characters` | `List[Character]` | Entities extracted from the script |
| `scenes` | `List[Scene]` | Location environments extracted from the script |
| `props` | `List[Prop]` | Objects extracted from the script |
| `frames` | `List[StoryboardFrame]` | Ordered storyboard frames |
| `video_tasks` | `List[VideoTask]` | Video generation tasks across all frames |
| `art_direction` | `Optional[ArtDirection]` | Global visual style configuration |
| `model_settings` | `ModelSettings` | Active AI model selections |
| `merged_video_url` | `Optional[str]` | URL of the final exported video |
| `series_id` | `Optional[str]` | ID of the parent series, if any |
| `workflow_mode` | `"r2v"` or `"i2v_legacy"` | Determines the pipeline steps |
| `prompt_config` | `Optional[PromptConfig]` | Custom prompt templates for LLM stages |

In the frontend, the equivalent TypeScript interface is `Project` in [frontend/src/store/projectStore.ts:170-187]().

Sources: [src/apps/comic_gen/models.py:240-266](), [frontend/src/store/projectStore.ts:170-187]()

### Series

A `Series` ([src/apps/comic_gen/models.py:233-244]()) acts as a container for multiple `Script` (episode) projects, allowing for shared assets and consistent settings across episodes.

| Field | Type | Purpose |
|---|---|---|
| `id` | `str` | Unique series identifier |
| `title` | `str` | Human-readable series title |
| `description` | `str` | Description of the series |
| `characters` | `List[Character]` | Characters shared across all episodes in the series |
| `scenes` | `List[Scene]` | Scenes shared across all episodes in the series |
| `props` | `List[Prop]` | Props shared across all episodes in the series |
| `art_direction` | `Optional[ArtDirection]` | Global art direction for the series |
| `prompt_config` | `Optional[PromptConfig]` | Custom prompt templates for the series |
| `model_settings` | `Optional[ModelSettings]` | Default model settings for the series |
| `workflow_mode` | `"r2v"` or `"i2v_legacy"` | Default workflow mode for new episodes in the series |
| `content_mode` | `"scripted"` or `"freeform"` | Default content mode for new episodes in the series |
| `custom_voices` | `List[CustomVoice]` | User-cloned or designed voices shared across the series |

Sources: [src/apps/comic_gen/models.py:233-244](), [frontend/src/store/projectStore.ts:233-244]()

### Character

`Character` ([src/apps/comic_gen/models.py:85-137]()) represents a named person or figure extracted from the script. A character holds visual assets and voice information.

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Unique character identifier |
| `name` | `str` | Character's name |
| `description` | `Optional[str]` | Textual description |
| `age`, `gender`, `clothing` | `Optional[str]` | Descriptive attributes |
| `visual_weight` | `Optional[int]` | Prominence in the narrative (1-5) |
| `reference_sheet` | `Optional[AssetUnit]` | Unified container for character images and motion references (new schema) |
| `voice_id` | `Optional[str]` | ID of the bound TTS voice |
| `source` | `"episode"` or `"series"` | Indicates if the character is episode-local or series-shared [frontend/src/store/projectStore.ts:99]() |

Sources: [src/apps/comic_gen/models.py:85-137](), [frontend/src/store/projectStore.ts:54-100]()

### Scene

`Scene` ([src/apps/comic_gen/models.py:139-154]()) is a named location environment.

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Unique scene identifier |
| `name` | `str` | Scene name |
| `description` | `str` | Textual description |
| `image_asset` | `Optional[ImageAsset]` | Container for scene background images |
| `time_of_day`, `lighting_mood` | `Optional[str]` | Descriptors for prompt construction |
| `source` | `"episode"` or `"series"` | Indicates if the scene is episode-local or series-shared [frontend/src/store/projectStore.ts:116]() |

Sources: [src/apps/comic_gen/models.py:139-154](), [frontend/src/store/projectStore.ts:102-116]()

### Prop

`Prop` ([src/apps/comic_gen/models.py:156-172]()) is a physical object relevant to the narrative.

| Field | Type | Description |
|---|---|---|
| `id` | `str` | Unique prop identifier |
| `name` | `str` | Prop name |
| `description` | `str` | Textual description |
| `image_asset` | `Optional[ImageAsset]` | Container for prop images |
| `source` | `"episode"` or `"series"` | Indicates if the prop is episode-local or series-shared [frontend/src/store/projectStore.ts:130]() |

Sources: [src/apps/comic_gen/models.py:156-172](), [frontend/src/store/projectStore.ts:118-130]()

### StoryboardFrame

`StoryboardFrame` ([src/apps/comic_gen/models.py:174-220]()) is a single panel in the comic. It links a scene and a set of characters and props, describes what is happening, and holds the generated images and video for that panel.

**Visual atoms** (the fields used during storyboard generation) are:

| Field | Role |
|---|---|---|
| `visual_atmosphere` | Lighting, mood, volumetric effects |
| `character_acting` | Character expression, body language, micro-details |
| `key_action_physics` | Key action with physics — deformation, texture, motion |

**Camera parameters:**

| Field | Role |
|---|---|---|
| `shot_size` | 特写 / 近景 / 中景 / 全景 / 远景 |
| `camera_angle` | Shot type label (legacy) |
| `camera_movement` | Camera motion description |
| `composition` | Visual composition guide |

**Image outputs:**

| Field | Role |
|---|---|---|
| `image_asset` | First-pass storyboard image (T2I sketch) |
| `rendered_image_asset` | High-fidelity render (I2I, used as I2V input) |

**Prompt fields** — the frame stores both Chinese and English prompt variants:
- `image_prompt_cn` — polished Chinese prompt for user review
- `image_prompt_en` — polished English prompt fed to the Wan model

Sources: [src/apps/comic_gen/models.py:174-220]()

### ImageAsset and ImageVariant

`ImageAsset` ([src/apps/comic_gen/models.py:139-142]()) is a container that holds a history of generated images for one slot (e.g. a scene's background).

`ImageVariant` ([src/apps/comic_gen/models.py:126-135]()) is one individual generated image within an asset.

| Field | Type | Purpose |
|---|---|---|
| `id` | `str` | Variant identifier |
| `url` | `str` | Resolved image URL (OSS or local) |
| `prompt_used` | `Optional[str]` | The exact prompt used to generate this variant |
| `is_favorited` | `bool` | Favorited/pinned — exempt from auto-deletion |
| `is_uploaded_source` | `bool` | Marks user-uploaded files vs. AI-generated |
| `upload_type` | `Optional[str]` | `full_body`, `head_shot`, `three_views`, or `image` |

`ImageAsset.selected_id` points to the `ImageVariant.id` that is currently active. The constant `MAX_VARIANTS_PER_ASSET = 10` ([src/apps/comic_gen/models.py:137]()) limits the number of non-favorited variants retained per slot.

**ImageAsset / ImageVariant structure**

```mermaid
classDiagram
  class ImageAsset {
    +Optional~str~ selected_id
    +List~ImageVariant~ variants
  }
  class ImageVariant {
    +str id
    +str url
    +float created_at
    +Optional~str~ prompt_used
    +bool is_favorited
    +bool is_uploaded_source
    +Optional~str~ upload_type
  }
  ImageAsset "1" --> "0..*" ImageVariant : "variants"
```

Sources: [src/apps/comic_gen/models.py:126-142]()

### AssetUnit and VideoVariant

`AssetUnit` ([src/apps/comic_gen/models.py:154-168]()) is the unified container used by `Character` that holds both a pool of static images and a pool of motion-reference videos in one structure. It replaces the legacy `ImageAsset` fields (`full_body_asset`, `three_view_asset`, `headshot_asset`) for new data.

`VideoVariant` ([src/apps/comic_gen/models.py:144-152]()) is one generated motion-reference video within an `AssetUnit`.

| `AssetUnit` field | Purpose |
|---|---|
| `selected_image_id` | Active `ImageVariant.id` |
| `image_variants` | Pool of `ImageVariant` objects |
| `selected_video_id` | Active `VideoVariant.id` |
| `video_variants` | Pool of `VideoVariant` objects |
| `image_prompt` / `video_prompt` | Prompts cached for regeneration |

Sources: [src/apps/comic_gen/models.py:144-168]()

### VideoTask

`VideoTask` ([src/apps/comic_gen/models.py:63-83](), [frontend/src/lib/api.ts:125-166]()) tracks a single video generation job. One task is created per generation request, and the frontend polls its `status` field until the video is ready.

| Field | Values / Notes |
|---|---|
| `status` | `pending` → `processing` → `completed` / `failed` |
| `generation_mode` | `i2v` or `r2v` — see generation modes below |
| `model` | e.g. `wan2.6-i2v` |
| `duration` | 5 or 10 seconds |
| `resolution` | `720p` (default) |
| `shot_type` | `single` or `multi` (wan2.6-i2v only) |
| `reference_video_urls` | Up to 3 reference video URLs for R2V mode |
| `frame_id` | Set when the task belongs to a storyboard frame |
| `asset_id` | Set when the task belongs to a character/scene/prop asset |
| `provider_name`, `provider_task_id`, `provider_request_id` | Provider-side identifiers for debugging [frontend/src/lib/api.ts:163-165]() |
| `is_starred` | User-starred shortlist flag [frontend/src/lib/api.ts:148]() |
| `label` | User-attached short free-text note [frontend/src/lib/api.ts:151]() |
| `workbench_tab` | Source tab in the Storyboard R2V workbench (`t2i_i2v` or `direct_r2v`) [frontend/src/lib/api.ts:154]() |

Sources: [src/apps/comic_gen/models.py:63-83](), [frontend/src/lib/api.ts:125-166]()

### ArtDirection

`ArtDirection` ([src/apps/comic_gen/models.py:222-227]()) holds the global visual style for the entire project. It influences every image and video generation call.

| Field | Purpose |
|---|---|
| `selected_style_id` | Which style is currently active |
| `style_config` | The full style definition (positive + negative prompts, name, thumbnail) |
| `custom_styles` | User-created style configurations |
| `ai_recommendations` | Styles recommended by the Qwen LLM after analyzing the script |

A `StyleConfig` object (in the frontend at [frontend/src/store/projectStore.ts:167-176]()) has `positive_prompt` and `negative_prompt` fields. These are appended to every generation prompt.

Sources: [src/apps/comic_gen/models.py:222-227](), [frontend/src/store/projectStore.ts:167-176]()

### ModelSettings

`ModelSettings` ([src/apps/comic_gen/models.py:229-238]()) records which AI model variant to use at each pipeline stage. This allows the user to trade speed for quality per stage.

| Field | Default | Stage |
|---|---|---|
| `t2i_model` | `wan2.6-t2i` | Asset image generation |
| `i2i_model` | `wan2.6-image` | Storyboard frame rendering |
| `i2v_model` | `wan2.6-i2v` | Video generation |
| `character_aspect_ratio` | `9:16` | Character image output size |
| `scene_aspect_ratio` | `16:9` | Scene image output size |
| `prop_aspect_ratio` | `1:1` | Prop image output size |
| `storyboard_aspect_ratio` | `16:9` | Storyboard frame output size |

Available model options are listed in the frontend constants `T2I_MODELS`, `I2I_MODELS`, and `I2V_MODELS` at [frontend/src/store/projectStore.ts:6-10]().

Sources: [src/apps/comic_gen/models.py:229-238](), [frontend/src/store/projectStore.ts:6-10]()

### PromptConfig

`PromptConfig` ([src/apps/comic_gen/models.py:240-244]()) allows users to override the default system prompts used by the LLM for various polishing and extraction tasks.

| Field | Purpose | Default Value (Backend) |
|---|---|---|
| `storyboard_polish` | Template for polishing storyboard image prompts | `DEFAULT_STORYBOARD_POLISH_PROMPT` [src/apps/comic_gen/llm.py:124-162]() |
| `video_polish` | Template for polishing I2V video prompts | `DEFAULT_VIDEO_POLISH_PROMPT` [src/apps/comic_gen/llm.py:164-185]() |
| `r2v_polish` | Template for polishing R2V video prompts | `DEFAULT_R2V_POLISH_PROMPT` [src/apps/comic_gen/llm.py:187-208]() |
| `storyboard_extraction` | Template for extracting storyboard elements | `DEFAULT_STORYBOARD_EXTRACTION_PROMPT` [src/apps/comic_gen/api.py:51]() |

Sources: [src/apps/comic_gen/models.py:240-244](), [frontend/src/store/projectStore.ts:230-234](), [src/apps/comic_gen/llm.py:124-208]()

### GlobalAssetLibrary

`GlobalAssetLibrary` ([src/apps/comic_gen/pipeline.py:89]()) is a project-independent store for characters, scenes, and props. Assets in this library can be imported into any series or project, providing a reusable pool of content.

Sources: [src/apps/comic_gen/pipeline.py:89]()

---

## Enumerations

### GenerationStatus

Defined in [src/apps/comic_gen/models.py:17-21](). Applies to `Character`, `Scene`, `Prop`, `StoryboardFrame`, and `VideoTask`.

| Value | Meaning |
|---|---|
| `pending` | Not yet started |
| `processing` | Generation in progress |
| `completed` | Generation succeeded |
| `failed` | Generation failed |

Sources: [src/apps/comic_gen/models.py:17-21]()

### AspectRatio

Defined in [src/apps/comic_gen/models.py:11-15](). Used in `ModelSettings` and asset-generation calls.

| Value | Pixel size (example for 1024px max dimension) |
|---|---|
| `1:1` | 1024 × 1024 |
| `9:16` | 576 × 1024 |
| `16:9` | 1024 × 576 |
| `21:9` | Cinematic widescreen (e.g., 1024x438) |

Sources: [src/apps/comic_gen/models.py:11-15](), [frontend/src/store/projectStore.ts:187-193]()

### ProviderBackend

Defined in [src/apps/comic_gen/models.py:107-110](). Specifies whether a model uses DashScope or a direct vendor API.

| Value | Meaning |
|---|---|
| `dashscope` | Uses Alibaba Cloud DashScope as the intermediary |
| `vendor` | Connects directly to the model provider's API |

Sources: [src/apps/comic_gen/models.py:107-110]()

---

## Generation Mode Acronyms

The codebase uses several acronyms for AI generation modes. These appear as model IDs, API parameters, and UI labels throughout the codebase.

**Generation modes and their code representations**

```mermaid
flowchart TD
  T2I["T2I\nText-to-Image\nField: t2i_model\nModel: wan2.6-t2i"]
  I2I["I2I\nImage-to-Image\nField: i2i_model\nModel: wan2.6-image"]
  I2V["I2V\nImage-to-Video\nField: i2v_model\nModel: wan2.6-i2v"]
  R2V["R2V\nReference-to-Video\nField: generation_mode=r2v\nModel: wan2.6-r2v"]
  T2V["T2V\nText-to-Video\n(SDK fallback only)"]

  Assets["Asset Generation\nCharacter / Scene / Prop"] --> T2I
  Assets --> I2I
  Storyboard["Storyboard Rendering\nStoryboardFrame"] --> I2I
  Motion["Video Generation\nVideoTask"] --> I2V
  Motion --> R2V
  Motion --> T2V
```

| Acronym | Full Name | Primary Input | Output | Key Model |
|---|---|---|---|---|
| **T2I** | Text-to-Image | Text prompt | Static image | `wan2.6-t2i` |
| **I2I** | Image-to-Image | Reference image + prompt | Styled image | `wan2.6-image` |
| **I2V** | Image-to-Video | First frame image + prompt | Video clip | `wan2.6-i2v` |
| **R2V** | Reference-to-Video | Reference video(s) + prompt | Video clip | `wan2.6-r2v` |
| **T2V** | Text-to-Video | Text prompt | Video clip | SDK fallback |

`generation_mode` is a field on `VideoTask` ([src/apps/comic_gen/models.py:81]()) with values `"i2v"` or `"r2v"`. R2V tasks populate `reference_video_urls` with up to three motion reference videos drawn from character, scene, or prop `AssetUnit.video_variants`.

Sources: [src/apps/comic_gen/models.py:63-83](), [frontend/src/store/projectStore.ts:6-10]()

---

## Pipeline Stage Summary

The table below maps each pipeline stage to the entities it produces and the generation modes it uses.

| Stage | Triggered by | Input | Output entity | Mode |
|---|---|---|---|---|
| **Script Analysis** | User submits raw text | `Script.original_text` | `Character`, `Scene`, `Prop` lists | LLM (Qwen) |
| **Art Direction** | User selects / AI recommends style | Script text | `ArtDirection.style_config` | LLM (Qwen) |
| **Asset Generation** | User clicks Generate on an asset | Entity `description` + `ArtDirection` | `ImageVariant` added to `ImageAsset` / `AssetUnit` | T2I, then I2I |
| **Storyboard** | User triggers frame analysis | `Script.original_text` + entities | `StoryboardFrame` list | LLM (Qwen) |
| **Storyboard Rendering** | User renders a frame | `StoryboardFrame.composition_data` + reference images | `StoryboardFrame.rendered_image_asset` | I2I |
| **Video Generation** | User submits a video task | `rendered_image_asset` or reference videos | `VideoTask` → `video_url` | I2V or R2V |
| **Audio Generation** | User triggers audio | `StoryboardFrame.dialogue` + speaker | `audio_url`, `sfx_url` per frame | TTS / SFX |
| **Export** | User initiates merge | Selected `VideoTask.video_url` per frame | `Script.merged_video_url` | FFmpeg |

Sources: [frontend/messages/en.json:3-25](), [src/apps/comic_gen/models.py:174-266](), [frontend/src/store/projectStore.ts:1-449]()

---

# Page: Backend

# Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page describes the Python backend of LumenX Studio: its FastAPI application, the directory layout, and how the API layer, pipeline orchestrator, and specialist generators relate to one another. For details on individual subsystems, see the child pages linked in each section — for example, data models ([Data Models](#2.1)), the pipeline class ([ComicGen Pipeline](#2.2)), REST endpoints ([REST API Endpoints](#2.3)), and the AI integrations ([LLM Integration and Prompt Assembly](#2.4)–[Playground Backend Service](#2.8)).

---

## Directory Layout

All backend Python source lives under `src/`. The primary application code is in `src/apps/comic_gen/`, and shared utilities are in `src/utils/`. Additionally, `src/apps/playground/` contains a separate FastAPI application for the Playground feature.

```
src/
├── apps/
│   ├── comic_gen/
│   │   ├── api.py          # FastAPI application + all HTTP routes for comic generation
│   │   ├── pipeline.py     # ComicGenPipeline — central orchestrator
│   │   ├── models.py       # Pydantic data models for comic generation
│   │   ├── llm.py          # ScriptProcessor — LLM integration for script analysis and prompt polishing
│   │   ├── assets.py       # AssetGenerator — image generation for characters, scenes, props
│   │   ├── storyboard.py   # StoryboardGenerator — frame rendering
│   │   ├── video.py        # VideoGenerator — video generation (I2V, R2V, T2V)
│   │   ├── audio.py        # AudioGenerator — TTS/SFX/BGM
│   │   └── export.py       # ExportManager — FFmpeg merge/export
│   └── playground/
│       ├── api.py          # FastAPI application + HTTP routes for playground
│       ├── service.py      # Playground generation orchestration
│       ├── models.py       # Pydantic data models for playground
│       └── storage.py      # Persistence for playground generations
└── utils/
    ├── oss_utils.py        # OSSImageUploader, sign_oss_urls_in_data
    ├── system_check.py     # FFmpeg/dependency checks
    ├── provider_registry.py # Resolves provider backends
    ├── model_catalog.py    # Model catalog utilities
    └── __init__.py         # setup_logging, get_user_data_dir, get_logger
output/
├── projects.json           # Project state (written by ComicGenPipeline)
├── series.json             # Series state (written by ComicGenPipeline)
├── library_assets.json     # Global asset library state (written by ComicGenPipeline)
└── playground/             # Playground output directories
    ├── images/
    └── videos/
```

Sources: [src/apps/comic_gen/pipeline.py:1-21](), [src/apps/comic_gen/api.py:1-20](), [src/apps/comic_gen/api.py:70-71](), [src/apps/comic_gen/api.py:96-100](), [src/apps/comic_gen/api.py:111-114]()

---

## High-Level Architecture

The backend consists of two main FastAPI applications: the core comic generation pipeline (`src/apps/comic_gen`) and the Playground service (`src/apps/playground`). The `comic_gen` app includes the `ComicGenPipeline` orchestrator, which delegates tasks to specialized generators for script processing, asset generation, storyboard rendering, video generation, audio generation, and export. Both applications interact with external AI providers and Alibaba Cloud OSS for storage.

**Component architecture and call flow**

```mermaid
graph TD
    FE["Frontend (Next.js)"]
    API_COMIC["src/apps/comic_gen/api.py\nFastAPI app"]
    API_PLAY["src/apps/playground/api.py\nFastAPI app"]
    PIPE["src/apps/comic_gen/pipeline.py\nComicGenPipeline"]
    LLM_PROC["src/apps/comic_gen/llm.py\nScriptProcessor"]
    ASSET_GEN["src/apps/comic_gen/assets.py\nAssetGenerator"]
    SB_GEN["src/apps/comic_gen/storyboard.py\nStoryboardGenerator"]
    VID_GEN["src/apps/comic_gen/video.py\nVideoGenerator"]
    AUD_GEN["src/apps/comic_gen/audio.py\nAudioGenerator"]
    EXP_MGR["src/apps/comic_gen/export.py\nExportManager"]
    OSS_UTIL["src/utils/oss_utils.py\nOSSImageUploader"]
    DISK_COMIC["output/projects.json\noutput/series.json\noutput/library_assets.json"]
    DISK_PLAY["output/playground/"]
    AI_PROVIDERS["AI Providers\n(Dashscope, Kling, Vidu, etc.)"]
    OSS_STORAGE["Alibaba OSS"]

    FE -->|"HTTP REST /comic_gen"| API_COMIC
    FE -->|"HTTP REST /playground"| API_PLAY

    API_COMIC -->|"delegates all ops"| PIPE
    PIPE --> LLM_PROC
    PIPE --> ASSET_GEN
    PIPE --> SB_GEN
    PIPE --> VID_GEN
    PIPE --> AUD_GEN
    PIPE --> EXP_MGR
    PIPE -->|"_save_data / _load_data"| DISK_COMIC

    LLM_PROC --> AI_PROVIDERS
    ASSET_GEN --> AI_PROVIDERS
    VID_GEN --> AI_PROVIDERS
    AUD_GEN --> AI_PROVIDERS

    ASSET_GEN --> OSS_UTIL
    VID_GEN --> OSS_UTIL
    AUD_GEN --> OSS_UTIL
    OSS_UTIL --> OSS_STORAGE

    API_COMIC -->|"sign_oss_urls_in_data"| OSS_UTIL

    API_PLAY -->|"orchestrates generation"| AI_PROVIDERS
    API_PLAY -->|"persists data"| DISK_PLAY
    API_PLAY -->|"uploads assets"| OSS_UTIL
```

Sources: [src/apps/comic_gen/api.py:14-17](), [src/apps/comic_gen/pipeline.py:23-40](), [src/apps/comic_gen/api.py:70-71]()

---

## API Layer

The entry point for the comic generation workflow is the `FastAPI` application instance created in `src/apps/comic_gen/api.py` [src/apps/comic_gen/api.py:57](). A single `ComicGenPipeline` instance is created at module load and shared across all request handlers [src/apps/comic_gen/api.py:117](). The Playground feature has its own router mounted under `/playground` [src/apps/comic_gen/api.py:70-71]().

### Middleware and Static Files

| Configuration | Detail |
|---|---|
| CORS | `allow_origins=["*"]`, all methods and headers [src/apps/comic_gen/api.py:78-85]() |
| Cache headers | `Cache-Control: public, max-age=86400` on `/files/` paths [src/apps/comic_gen/api.py:88-93]() |
| Static mounts | `output/` directory served under multiple `/files/…` aliases, including `/files/playground` [src/apps/comic_gen/api.py:101-114]() |
| `.env` loading | `load_dotenv` at startup; also reloaded after `POST /config/env` [src/apps/comic_gen/api.py:66-67]() |

The static file mounts support legacy path variations (`/files/outputs/videos`, `/files/videos`, `/files/assets`, etc.) because older `projects.json` files may reference different path formats.

### Async Execution Model

Long-running operations (LLM calls, image generation, video generation) are never run directly in the async event loop. Two mechanisms are used:

1.  **`BackgroundTasks`** — FastAPI background tasks are used for asset generation, video task processing, and motion reference generation. The endpoint returns immediately with a task ID; the client polls `GET /tasks/{task_id}`.
2.  **`def` handlers** — By default, all new endpoints are `def` (not `async def`) to ensure blocking I/O runs on AnyIO's threadpool, preventing the event loop from freezing [src/apps/comic_gen/api.py:1-22]().

For details, see [REST API Endpoints](#2.3).

### OSS URL Signing

All responses pass through the `signed_response()` helper before being sent to the frontend [src/apps/comic_gen/api.py:159](). This function:

1.  Converts Pydantic models to `dict` via `model_dump()`.
2.  If `OSSImageUploader` is configured, calls `sign_oss_urls_in_data()` to recursively replace OSS object keys with time-limited signed URLs [src/apps/comic_gen/api.py:159-161]().
3.  Returns a `JSONResponse` directly (bypassing FastAPI's re-validation, which would strip extra fields).

For details, see [OSS Storage Integration](#3.4).

Sources: [src/apps/comic_gen/api.py:1-161]()

---

## Pipeline Orchestrator

`ComicGenPipeline` ([src/apps/comic_gen/pipeline.py:72]()) is the central class that the API layer calls for all comic generation operations. It owns:

-   All in-memory project state (`self.scripts: Dict[str, Script]`, `self.series_store: Dict[str, Series]`, `self.library_store: GlobalAssetLibrary`) [src/apps/comic_gen/pipeline.py:82-89]()
-   References to each specialist generator (`ScriptProcessor`, `AssetGenerator`, `StoryboardGenerator`, `VideoGenerator`, `AudioGenerator`, `ExportManager`) [src/apps/comic_gen/pipeline.py:75-80]()
-   The persistence files (`output/projects.json`, `output/series.json`, `output/library_assets.json`) [src/apps/comic_gen/pipeline.py:82-84]()
-   In-memory task registries (`asset_generation_tasks`, `video_generation_tasks`) [src/apps/comic_gen/pipeline.py:96-97]()
-   Logic for recovering orphan tasks after a backend restart [src/apps/comic_gen/pipeline.py:111-142]()

**ComicGenPipeline constructor and dependencies**

```mermaid
classDiagram
    class ComicGenPipeline {
        +scripts: Dict[str, Script]
        +series_store: Dict[str, Series]
        +library_store: GlobalAssetLibrary
        +data_file: str
        +series_data_file: str
        +library_data_file: str
        +asset_generation_tasks: Dict
        +video_generation_tasks: Dict
        +create_project(...)
        +reparse_project(...)
        +generate_assets(...)
        +generate_asset(...)
        +create_asset_generation_task(...)
        +process_asset_generation_task(...)
        +analyze_text_to_frames(...)
        +refine_frame_prompt(...)
        +generate_storyboard(...)
        +create_video_task(...)
        +process_video_task(...)
        +generate_audio(...)
        +merge_videos(...)
        +export_project(...)
        +_load_data()
        +_load_series_data()
        +_load_library_data()
        +_save_data()
        +_save_series_data()
        +_save_library_data()
        +_recover_orphan_tasks()
    }
    class ScriptProcessor {
        +parse_novel(...)
        +analyze_to_storyboard(...)
        +polish_storyboard_prompt(...)
        +analyze_script_for_styles(...)
    }
    class AssetGenerator {
        +generate_character(...)
        +generate_scene(...)
        +generate_prop(...)
        +generate_motion_ref(...)
    }
    class StoryboardGenerator {
        +generate_storyboard_frames(...)
    }
    class VideoGenerator {
        +create_video_task(...)
        +poll_video_task(...)
    }
    class AudioGenerator {
        +get_available_voices(...)
        +generate_dialogue_line(...)
        +generate_sfx(...)
        +generate_bgm(...)
    }
    class ExportManager {
        +render_project(...)
    }

    ComicGenPipeline --> ScriptProcessor : script_processor
    ComicGenPipeline --> AssetGenerator : asset_generator
    ComicGenPipeline --> StoryboardGenerator : storyboard_generator
    ComicGenPipeline --> VideoGenerator : video_generator
    ComicGenPipeline --> AudioGenerator : audio_generator
    ComicGenPipeline --> ExportManager : export_manager
```

Sources: [src/apps/comic_gen/pipeline.py:72-80](), [src/apps/comic_gen/pipeline.py:82-89]()

### State Persistence

Projects, series, and global library assets are stored as JSON in `output/projects.json`, `output/series.json`, and `output/library_assets.json` respectively. The `_load_data()`, `_load_series_data()`, `_load_library_data()` methods deserialize each entry as a Pydantic model, and `_save_data()`, `_save_series_data()`, `_save_library_data()` serialize them back [src/apps/comic_gen/pipeline.py:82-89](). A `threading.RLock` (`_save_lock`) prevents concurrent write races when background tasks complete simultaneously [src/apps/comic_gen/pipeline.py:85]().

### Orphan Task Recovery

On startup, `ComicGenPipeline` attempts to recover orphan video tasks. Since FastAPI's `BackgroundTasks` are in-memory, any restart of the Uvicorn server will clear the queue, leaving tasks on disk in a "pending" or "processing" state. The `_recover_orphan_tasks()` method [src/apps/comic_gen/pipeline.py:127-142]() sweeps these records and marks them as "failed" with a specific reason, allowing the frontend to display a "Retry" option instead of an eternal spinner. Auto-resume is intentionally not implemented to avoid potential double-charging from AI providers.

Sources: [src/apps/comic_gen/pipeline.py:72-153]()

---

## Production Pipeline Stages

The `ComicGenPipeline` methods map directly to the user workflow, orchestrating the various specialist generators.

| Step | User Action | Pipeline Method | Specialist |
|---|---|---|---|
| 1 | Create/analyze script | `create_project`, `reparse_project` | `ScriptProcessor.parse_novel` [src/apps/comic_gen/llm.py:12-13]() |
| 2 | Generate assets | `generate_asset`, `create_asset_generation_task` | `AssetGenerator` [src/apps/comic_gen/assets.py:1-20]() |
| 3 | Build storyboard | `analyze_text_to_frames`, `generate_storyboard_frames` | `ScriptProcessor`, `StoryboardGenerator` [src/apps/comic_gen/storyboard.py:1-15]() |
| 4 | Generate video clips | `create_video_task`, `process_video_task` | `VideoGenerator` [src/apps/comic_gen/video.py:1-18]() |
| 5 | Generate audio | `generate_audio`, `generate_dialogue_line` | `AudioGenerator` [src/apps/comic_gen/audio.py:1-20]() |
| 6 | Mix and merge | `merge_videos` | `ExportManager` [src/apps/comic_gen/export.py:1-15]() + FFmpeg |
| 7 | Export | `export_project` | `ExportManager` [src/apps/comic_gen/export.py:1-15]() |

For details, see [ComicGen Pipeline](#2.2).

Sources: [src/apps/comic_gen/pipeline.py:75-80]()

---

## Key Dependencies

| Package | Role |
|---|---|
| `fastapi` | HTTP framework, routing, request/response validation |
| `uvicorn` | ASGI server (runs the FastAPI app) |
| `pydantic` ≥ 2.0 | Data model definition and serialization |
| `dashscope` | SDK for Alibaba Cloud Qwen LLM and Wanx image/video models |
| `oss2` | Alibaba Cloud OSS client for file storage |
| `alibabacloud-videoenhan20200320` | SDK for video enhancement APIs |
| `python-dotenv` | `.env` file loading at startup and `set_key` for saving |
| `requests` | Direct HTTP calls for model APIs that lack SDK support |
| `python-multipart` | File upload support in FastAPI |
| `pyyaml` | YAML configuration files |
| `ffmpeg-python` | Pythonic wrapper for FFmpeg commands |
| `demucs` | Audio source separation (for voice/music/sfx extraction) |

Sources: [requirements.txt:1-24]()

---

## Configuration and Environment

The API reads all credentials from environment variables. On startup, `api.py` loads `.env` from the project root [src/apps/comic_gen/api.py:66-67](). The `POST /config/env` endpoint writes updated values back to either `.env` (development) or `~/.lumen-x/config.json` (packaged desktop build).

| Variable | Purpose |
|---|---|
| `DASHSCOPE_API_KEY` | Required for all AI model calls (LLM, image, video, audio) |
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | OSS and video enhancement SDK authentication |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | OSS and video enhancement SDK authentication |
| `OSS_BUCKET_NAME` | Target OSS bucket for file storage |
| `OSS_ENDPOINT` | OSS regional endpoint URL |
| `OSS_BASE_PATH` | Key prefix within the OSS bucket (default: `lumenx`) |
| `LUMEN_X_PACKAGED` | Set to `"true"` in packaged desktop builds to use JSON config path |
| `KLING_PROVIDER_MODE` | Provider backend for Kling models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:113-116]() |
| `VIDU_PROVIDER_MODE` | Provider backend for Vidu models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:117-120]() |
| `PIXVERSE_PROVIDER_MODE` | Provider backend for Pixverse models (`dashscope` or `vendor`) [src/apps/comic_gen/models.py:121-124]() |
| `KLING_ACCESS_KEY` | Access key for Kling vendor mode |
| `KLING_SECRET_KEY` | Secret key for Kling vendor mode |
| `VIDU_API_KEY` | API key for Vidu vendor mode |

For the packaged application context, see [Desktop Application and Packaging](#5).

Sources: [src/apps/comic_gen/api.py:258-392](), [src/apps/comic_gen/models.py:113-124](), [frontend/src/lib/api.ts:83-96]()

---

## Child Pages

Each subsystem has a dedicated page with full implementation details:

-   **[Data Models](#2.1)** — All Pydantic models in `src/apps/comic_gen/models.py`
-   **[ComicGen Pipeline](#2.2)** — Full method surface of `ComicGenPipeline`
-   **[REST API Endpoints](#2.3)** — All HTTP routes in `src/apps/comic_gen/api.py`
-   **[LLM Integration and Prompt Assembly](#2.4)** — `ScriptProcessor` in `src/apps/comic_gen/llm.py` and prompt assembly
-   **[Asset Generation](#2.5)** — `AssetGenerator` in `src/apps/comic_gen/assets.py`
-   **[Storyboard, Video and Export](#2.6)** — `StoryboardGenerator`, `VideoGenerator`, and `ExportManager`
-   **[Audio and Voice](#2.7)** — `AudioGenerator` and `src/audio/tts.py`
-   **[Playground Backend Service](#2.8)** — `src/apps/playground` architecture and functionality

---

# Page: Data Models

# Data Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page documents all Pydantic data models defined in [src/apps/comic_gen/models.py](), which is the canonical schema layer for the entire LumenX backend. These models govern how project data is serialized to `projects.json`, exchanged over the REST API, and interpreted by the pipeline orchestrators and generators.

For how these models flow through the API layer, see [2.3](). For how the pipeline creates and mutates them, see [2.2](). The frontend mirrors many of these shapes as TypeScript interfaces in [frontend/src/store/projectStore.ts](); discrepancies between the two are noted where relevant.

---

## Enumerations

### `AspectRatio`

[src/apps/comic_gen/models.py:11-16]()

| Member | Value | Common Use |
|--------|-------|------------|
| `SQUARE` | `"1:1"` | Props |
| `PORTRAIT` | `"9:16"` | Characters |
| `LANDSCAPE` | `"16:9"` | Scenes, storyboard |
| `CINEMA` | `"21:9"` | Wide-format storyboard |

### `GenerationStatus`

[src/apps/comic_gen/models.py:18-22]()

| Member | Value | Meaning |
|--------|-------|---------|
| `PENDING` | `"pending"` | Not yet started |
| `PROCESSING` | `"processing"` | AI call in flight |
| `COMPLETED` | `"completed"` | Asset ready |
| `FAILED` | `"failed"` | Generation error |

`GenerationStatus` is used as the `status` field on `Character`, `Scene`, `Prop`, and `StoryboardFrame`.

### Storyboard Schema V2 Enums

These enums are part of the structured data for Storyboard Dramatization v2, providing granular control over camera and staging details.

*   `ShotSizeEnum` [src/apps/comic_gen/models.py:26-33]()
*   `CameraAngleEnum` [src/apps/comic_gen/models.py:35-44]()
*   `CameraMovementType` [src/apps/comic_gen/models.py:46-60]()
*   `CameraSpeed` [src/apps/comic_gen/models.py:62-65]()

### `ProviderBackend`

[src/apps/comic_gen/models.py:107-109]()

Defines the available backend providers for AI models.

| Member | Value |
|--------|-------|
| `DASHSCOPE` | `"dashscope"` |
| `VENDOR` | `"vendor"` |

Sources: [src/apps/comic_gen/models.py:11-65](), [src/apps/comic_gen/models.py:107-109]()

---

## Constants

```python
MAX_VARIANTS_PER_ASSET = 10
```

[src/apps/comic_gen/models.py:137]()

Defines the maximum number of non-favorited `ImageVariant` entries kept per `ImageAsset` before `cleanup_old_variants` (see [2.7]()) prunes older ones. Favorited variants are excluded from the count.

Sources: [src/apps/comic_gen/models.py:137]()

---

## Image Asset Models

### `ImageVariant`

[src/apps/comic_gen/models.py:126-135]()

Represents a single generated (or uploaded) image result.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique variant identifier |
| `url` | `str` | Storage URL (local path or OSS object key) |
| `created_at` | `float` | Unix timestamp (default: `time.time()`) |
| `prompt_used` | `Optional[str]` | The exact prompt that produced this variant |
| `is_favorited` | `bool` | Pinned; excluded from auto-cleanup |
| `is_uploaded_source` | `bool` | Marks user-uploaded files |
| `upload_type` | `Optional[str]` | e.g. `full_body`, `head_shot`, `three_views`, `image` |

### `ImageAsset`

[src/apps/comic_gen/models.py:139-142]()

A container that groups `ImageVariant` entries and tracks which one is active.

| Field | Type | Description |
|-------|------|-------------|
| `selected_id` | `Optional[str]` | ID of the active `ImageVariant` |
| `variants` | `List[ImageVariant]` | Ordered history, newest last |

**Relationship diagram — image asset containment:**

```mermaid
graph TD
  ImageAsset["ImageAsset"]
  selected_id["selected_id: Optional[str]"]
  variants["variants: List[ImageVariant]"]
  ImageVariant["ImageVariant"]
  url["url: str"]
  is_favorited["is_favorited: bool"]
  is_uploaded_source["is_uploaded_source: bool"]

  ImageAsset --> selected_id
  ImageAsset --> variants
  variants --> ImageVariant
  ImageVariant --> url
  ImageVariant --> is_favorited
  ImageVariant --> is_uploaded_source
```

Sources: [src/apps/comic_gen/models.py:126-142]()

---

## Video Asset Models

### `VideoVariant`

[src/apps/comic_gen/models.py:144-152]()

Stores a single completed video clip, primarily for use as a Motion Reference in R2V generation.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Unique identifier |
| `url` | `str` | Video file URL |
| `created_at` | `float` | Unix timestamp |
| `prompt_used` | `Optional[str]` | Prompt that generated this clip |
| `audio_url` | `Optional[str]` | Driving audio URL (for lip-sync) |
| `source_image_id` | `Optional[str]` | `ImageVariant.id` used as the first frame |
| `is_favorited` | `bool` | Pins the variant |

### `VideoTask`

[src/apps/comic_gen/models.py:172-194]()

Tracks the lifecycle of a video generation job. Used for both storyboard-frame video and asset-level R2V reference video.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `id` | `str` | — | Task UUID |
| `project_id` | `str` | — | Parent project |
| `frame_id` | `Optional[str]` | `None` | Storyboard frame, if applicable |
| `asset_id` | `Optional[str]` | `None` | Character/Scene/Prop ID, if applicable |
| `image_url` | `str` | — | Input image for I2V |
| `prompt` | `str` | — | Generation prompt |
| `status` | `GenerationStatus` | `"pending"` | `pending/processing/completed/failed` |
| `video_url` | `Optional[str]` | `None` | Output URL when done |
| `duration` | `int` | `5` | Seconds (5 or 10) |
| `seed` | `Optional[int]` | `None` | Reproducibility seed |
| `resolution` | `str` | `"720p"` | Video resolution |
| `generate_audio` | `bool` | `False` | Trigger audio generation |
| `audio_url` | `Optional[str]` | `None` | Generated or uploaded audio |
| `prompt_extend` | `bool` | `True` | Use model's prompt extension |
| `negative_prompt` | `Optional[str]` | `None` | Negative prompt |
| `model` | `str` | `"wan2.6-i2v"` | Wan model identifier |
| `shot_type` | `str` | `"single"` | `single` or `multi` (wan2.6-i2v only) |
| `generation_mode` | `str` | `"i2v"` | `i2v` (Image-to-Video) or `r2v` (Reference-to-Video) |
| `reference_video_urls` | `List[str]` | `[]` | R2V reference videos (max 3) |
| `created_at` | `float` | `time.time()` | Creation timestamp |
| `error` | `Optional[str]` | `None` | Failure reason |
| `is_starred` | `bool` | `False` | User-starred shortlist flag |
| `label` | `Optional[str]` | `None` | User-attached short free-text note |
| `workbench_tab` | `Optional[str]` | `None` | Source tab in Storyboard R2V workbench |
| `provider_name` | `Optional[str]` | `None` | Provider name (e.g., "kling") |
| `provider_task_id` | `Optional[str]` | `None` | Provider's internal task ID |
| `provider_request_id` | `Optional[str]` | `None` | Provider's internal request ID |

Sources: [src/apps/comic_gen/models.py:144-152](), [src/apps/comic_gen/models.py:172-194](), [frontend/src/lib/api.ts:125-165]()

---

## `AssetUnit`

[src/apps/comic_gen/models.py:154-169]()

A unified container that holds both a pool of static images and a pool of motion-reference videos for a single logical asset slot (e.g., a character's full-body view).

| Field | Type | Description |
|-------|------|-------------|
| `selected_image_id` | `Optional[str]` | Active `ImageVariant.id` |
| `image_variants` | `List[ImageVariant]` | Pool of still images |
| `selected_video_id` | `Optional[str]` | Active `VideoVariant.id` |
| `video_variants` | `List[VideoVariant]` | Pool of motion references |
| `image_prompt` | `Optional[str]` | Prompt for image generation |
| `video_prompt` | `Optional[str]` | Prompt for video generation |
| `image_updated_at` | `float` | Timestamp of last image update |
| `video_updated_at` | `float` | Timestamp of last video update (default `0.0`) |

`AssetUnit` supersedes the older separate `ImageAsset` + `VideoTask` pattern for entity-level assets. Legacy `ImageAsset` fields on `Character` are retained for backward compatibility.

Sources: [src/apps/comic_gen/models.py:154-169]()

---

## Entity Models

### `Character`

[src/apps/comic_gen/models.py:200-252]()

Represents a named character extracted from the source script.

**Core identity fields:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID |
| `name` | `str` | Character name |
| `description` | `str` | Physical appearance and personality |
| `age` | `Optional[str]` | e.g. `"25"`, `"middle-aged"` |
| `gender` | `Optional[str]` | e.g. `"female"` |
| `clothing` | `Optional[str]` | Clothing description |
| `visual_weight` | `int` | Importance 1–5 (default 3) |

**Active asset slots (new):**

| Field | Type | Description |
|-------|------|-------------|
| `full_body` | `Optional[AssetUnit]` | Full-body master images + motion |
| `three_views` | `Optional[AssetUnit]` | Three-view character sheets + motion |
| `head_shot` | `Optional[AssetUnit]` | Close-up headshots + motion |

**Legacy asset fields** (retained for backward compatibility):

| Field | Notes |
|-------|-------|
| `full_body_asset` | `ImageAsset`; legacy full-body container |
| `three_view_asset` | `ImageAsset`; legacy three-view container |
| `headshot_asset` | `ImageAsset`; legacy headshot container |
| `full_body_image_url` | Scalar URL; superseded by `full_body` |
| `three_view_image_url` | Scalar URL; superseded by `three_views` |
| `headshot_image_url` | Scalar URL; superseded by `head_shot` |
| `image_url` | Mapped to `three_view_image_url` |
| `avatar_url` | Mapped to `headshot_image_url` |
| `video_assets` | `List[VideoTask]`; legacy R2V list |
| `*_updated_at` | Timestamps now inside `AssetUnit` |

**Metadata:**

| Field | Type | Description |
|-------|------|-------------|
| `is_consistent` | `bool` | Derived assets match full-body master |
| `base_character_id` | `Optional[str]` | Parent character for variants |
| `voice_id` | `Optional[str]` | TTS voice ID |
| `voice_name` | `Optional[str]` | Human-readable voice name |
| `locked` | `bool` | Prevent regeneration |
| `status` | `GenerationStatus` | Current generation state |

### `Scene`

[src/apps/comic_gen/models.py:254-270]()

Represents a named location extracted from the script.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID |
| `name` | `str` | Location name |
| `description` | `str` | Visual environment description |
| `visual_weight` | `int` | 1–5 (default 3) |
| `time_of_day` | `Optional[str]` | e.g. `"Night"`, `"Dawn"` |
| `lighting_mood` | `Optional[str]` | Atmospheric lighting notes |
| `image_url` | `Optional[str]` | Legacy scalar URL |
| `image_asset` | `Optional[ImageAsset]` | Active image container |
| `video_assets` | `List[VideoTask]` | R2V reference videos |
| `video_prompt` | `Optional[str]` | Video generation prompt |
| `locked` | `bool` | Prevent regeneration |
| `status` | `GenerationStatus` | Generation state |

### `Prop`

[src/apps/comic_gen/models.py:272-290]()

Represents a named object extracted from the script.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID |
| `name` | `str` | Object name |
| `description` | `str` | Visual description |
| `image_url` | `Optional[str]` | Legacy scalar URL |
| `image_asset` | `Optional[ImageAsset]` | Active image container |
| `video_assets` | `List[VideoTask]` | R2V reference videos |
| `video_prompt` | `Optional[str]` | Video generation prompt |
| `video_url` | `Optional[str]` | Direct video URL (legacy) |
| `audio_url` | `Optional[str]` | Audio URL |
| `sfx_url` | `Optional[str]` | Sound effect URL |
| `bgm_url` | `Optional[str]` | Background music URL |
| `locked` | `bool` | Prevent regeneration |
| `status` | `GenerationStatus` | Generation state |

Sources: [src/apps/comic_gen/models.py:200-290]()

---

## `StoryboardFrame`

[src/apps/comic_gen/models.py:292-360]()

The central model for a single panel in the storyboard. A frame belongs to one `Scene` and references zero or more `Character` and `Prop` entities.

**Entity references:**

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | UUID |
| `scene_id` | `str` | Foreign key → `Scene.id` |
| `character_ids` | `List[str]` | Foreign keys → `Character.id` |
| `prop_ids` | `List[str]` | Foreign keys → `Prop.id` |

**Visual atoms (new — Storyboard Dramatization v2):**

| Field | Type | Description |
|-------|------|-------------|
| `visual_atmosphere` | `Optional[str]` | Lighting, mood, volumetric effects |
| `character_acting` | `Optional[str]` | Expression, body language, micro-details |
| `key_action_physics` | `Optional[str]` | Key action with physics details |
| `camera_movement_data` | `Optional[CameraMovementData]` | Structured camera movement |
| `blocking_data` | `Optional[Blocking]` | Structured character blocking |
| `dialogue_structured` | `Optional[DialogueStructured]` | Structured dialogue |
| `audio_note` | `Optional[AudioNote]` | Structured audio notes |
| `lighting_data` | `Optional[LightingData]` | Structured lighting data |

**Camera parameters:**

| Field | Type | Description |
|-------|------|-------------|
| `shot_size` | `Optional[ShotSizeEnum]` | `特写/近景/中景/全景/远景` |
| `camera_angle` | `Optional[CameraAngleEnum]` | `平视/俯视/仰视` |
| `camera_movement` | `Optional[str]` | e.g. `"slow pan right"` (legacy) |
| `composition` | `Optional[str]` | Visual composition guidance |

**Prompts:**

| Field | Type | Description |
|-------|------|-------------|
| `image_prompt` | `Optional[str]` | Legacy combined T2I prompt |
| `image_prompt_cn` | `Optional[str]` | Chinese prompt for user review |
| `image_prompt_en` | `Optional[str]` | English prompt for model |
| `video_prompt` | `Optional[str]` | I2V prompt |

**Generated media:**

| Field | Type | Description |
|-------|------|-------------|
| `image_asset` | `Optional[ImageAsset]` | Storyboard sketch images |
| `rendered_image_asset` | `Optional[ImageAsset]` | High-fidelity rendered images |
| `video_url` | `Optional[str]` | Rendered video clip URL |
| `selected_video_id` | `Optional[str]` | Active `VideoTask.id` |
| `audio_url` | `Optional[str]` | Dialogue audio URL |
| `sfx_url` | `Optional[str]` | Sound effect URL |

**Status:**

| Field | Type | Description |
|-------|------|-------------|
| `locked` | `bool` | Prevent regeneration |
| `status` | `GenerationStatus` | Generation state |
| `updated_at` | `float` | Unix timestamp |
| `composition_data` | `Optional[Dict[str,Any]]` | JSON canvas layout for the frame |

**Legacy fields** (retained for compatibility):

| Field | Notes |
|-------|-------|
| `action_description` | Superseded by `character_acting` |
| `facial_expression` | Subsumed into `character_acting` |
| `dialogue` | Dialogue text for TTS |
| `speaker` | Speaker name for TTS |
| `atmosphere` | Superseded by `visual_atmosphere` |
| `image_url` | Scalar URL; use `image_asset` |
| `rendered_image_url` | Scalar URL; use `rendered_image_asset` |

Sources: [src/apps/comic_gen/models.py:292-360]()

---

## Project Configuration Models

### `ModelSettings`

[src/apps/comic_gen/models.py:362-370]()

Stores per-project model selections and aspect ratios for each generation stage.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `t2i_model` | `str` | `"wan2.6-t2i"` | Text-to-Image model |
| `i2i_model` | `str` | `"wan2.6-image"` | Image-to-Image model |
| `i2v_model` | `str` | `"wan2.6-i2v"` | Image-to-Video model |
| `character_aspect_ratio` | `str` | `"9:16"` | Character image ratio |
| `scene_aspect_ratio` | `str` | `"16:9"` | Scene image ratio |
| `prop_aspect_ratio` | `str` | `"1:1"` | Prop image ratio |
| `storyboard_aspect_ratio` | `str` | `"16:9"` | Storyboard frame ratio |

### `ArtDirection`

[src/apps/comic_gen/models.py:373-378]()

Stores the global visual style configuration for the project.

| Field | Type | Description |
|-------|------|-------------|
| `selected_style_id` | `str` | ID of the active style config |
| `style_config` | `Dict[str, Any]` | Full style spec (positive/negative prompt, name, etc.) |
| `custom_styles` | `List[Dict[str, Any]]` | User-defined styles |
| `ai_recommendations` | `List[Dict[str, Any]]` | Styles recommended by Qwen LLM |

The `style_config` dict matches the shape of `StyleConfig` as used on the frontend (`positive_prompt`, `negative_prompt`, `name`, `id`, `is_custom`, `reason`). See [frontend/src/store/projectStore.ts:167-176]() for the TypeScript counterpart.

### `PromptConfig`

[src/apps/comic_gen/models.py:381-386]()

Allows users to override the default system prompts used for LLM-based prompt polishing and extraction.

| Field | Type | Description |
|-------|------|-------------|
| `storyboard_polish` | `str` | Prompt for polishing storyboard image prompts |
| `video_polish` | `str` | Prompt for polishing I2V video prompts |
| `r2v_polish` | `str` | Prompt for polishing R2V video prompts |
| `storyboard_extraction` | `Optional[str]` | Prompt for extracting storyboard frames |
| `entity_extraction` | `Optional[str]` | Prompt for extracting characters, scenes, props |
| `style_analysis` | `Optional[str]` | Prompt for analyzing script style |

### `ProviderRoutingConfig`

[src/apps/comic_gen/models.py:112-123]()

Configures which backend provider (DashScope or vendor) to use for specific model families.

| Field | Type | Default | Description |
|-------|------|---------|-------------|
| `KLING_PROVIDER_MODE` | `ProviderBackend` | `DASHSCOPE` | Provider for `kling-*` models |
| `VIDU_PROVIDER_MODE` | `ProviderBackend` | `DASHSCOPE` | Provider for `vidu*` models |
| `PIXVERSE_PROVIDER_MODE` | `ProviderBackend` | `DASHSCOPE` | Provider for `pixverse-*` models |

Sources: [src/apps/comic_gen/models.py:112-123](), [src/apps/comic_gen/models.py:362-386](), [frontend/src/store/projectStore.ts:167-176]()

---

## `Script` (Root Model)

[src/apps/comic_gen/models.py:388-413]()

The top-level document stored per project. All pipeline operations read from and write to a `Script` instance, which is persisted as a JSON object in `projects.json`.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Project UUID |
| `title` | `str` | Human-readable title |
| `original_text` | `str` | Raw source novel/script text |
| `characters` | `List[Character]` | Extracted character entities |
| `scenes` | `List[Scene]` | Extracted scene entities |
| `props` | `List[Prop]` | Extracted prop entities |
| `frames` | `List[StoryboardFrame]` | Ordered storyboard frames |
| `video_tasks` | `List[VideoTask]` | Global video job list |
| `style_preset` | `str` | Legacy style key (e.g. `"realistic"`) |
| `style_prompt` | `Optional[str]` | Legacy custom style prompt |
| `art_direction` | `Optional[ArtDirection]` | New visual style configuration |
| `model_settings` | `ModelSettings` | Per-stage model and ratio settings |
| `prompt_config` | `Optional[PromptConfig]` | Custom LLM prompts |
| `provider_routing_config` | `Optional[ProviderRoutingConfig]` | Provider routing settings |
| `merged_video_url` | `Optional[str]` | Final assembled video URL |
| `created_at` | `float` | Unix timestamp |
| `updated_at` | `float` | Unix timestamp |

Sources: [src/apps/comic_gen/models.py:388-413]()

---

## `Series`

[src/apps/comic_gen/models.py:415-432]()

Represents a series, which can contain multiple `Script` (episode) instances. It allows for shared assets and configurations across episodes.

| Field | Type | Description |
|-------|------|-------------|
| `id` | `str` | Series UUID |
| `title` | `str` | Series title |
| `description` | `Optional[str]` | Series description |
| `characters` | `List[Character]` | Characters shared across episodes |
| `scenes` | `List[Scene]` | Scenes shared across episodes |
| `props` | `List[Prop]` | Props shared across episodes |
| `art_direction` | `Optional[ArtDirection]` | Shared art direction |
| `model_settings` | `Optional[ModelSettings]` | Shared model settings |
| `prompt_config` | `Optional[PromptConfig]` | Shared prompt configurations |
| `provider_routing_config` | `Optional[ProviderRoutingConfig]` | Shared provider routing |
| `workflow_mode` | `Optional[str]` | Workflow mode for the series (`r2v` or `i2v_legacy`) |
| `custom_voices` | `List[Dict[str, Any]]` | Custom TTS voices for the series |
| `created_at` | `float` | Unix timestamp |
| `updated_at` | `float` | Unix timestamp |

Sources: [src/apps/comic_gen/models.py:415-432]()

---

## `GlobalAssetLibrary`

[src/apps/comic_gen/models.py:434-441]()

A project-independent global repository for reusable assets.

| Field | Type | Description |
|-------|------|-------------|
| `characters` | `List[Character]` | Global character assets |
| `scenes` | `List[Scene]` | Global scene assets |
| `props` | `List[Prop]` | Global prop assets |
| `custom_styles` | `List[Dict[str, Any]]` | Global custom styles |
| `bgm_presets` | `List[Dict[str, Any]]` | Global background music presets |

Sources: [src/apps/comic_gen/models.py:434-441]()

---

## Model Relationship Overview

**Full entity relationship diagram:**

```mermaid
erDiagram
  Script {
    str id
    str title
    str original_text
    float created_at
    float updated_at
  }
  Series {
    str id
    str title
    str description
    float created_at
    float updated_at
  }
  GlobalAssetLibrary {
    List[Character] characters
    List[Scene] scenes
    List[Prop] props
    List[Dict] custom_styles
    List[Dict] bgm_presets
  }
  Character {
    str id
    str name
    str description
    int visual_weight
    bool locked
    GenerationStatus status
  }
  Scene {
    str id
    str name
    str description
    bool locked
    GenerationStatus status
  }
  Prop {
    str id
    str name
    str description
    bool locked
    GenerationStatus status
  }
  StoryboardFrame {
    str id
    str scene_id
    bool locked
    GenerationStatus status
    float updated_at
  }
  AssetUnit {
    str selected_image_id
    str selected_video_id
    float image_updated_at
    float video_updated_at
  }
  ImageAsset {
    str selected_id
  }
  ImageVariant {
    str id
    str url
    bool is_favorited
    bool is_uploaded_source
  }
  VideoVariant {
    str id
    str url
    bool is_favorited
  }
  VideoTask {
    str id
    GenerationStatus status
    str generation_mode
    str model
  }
  ModelSettings {
    str t2i_model
    str i2i_model
    str i2v_model
    str character_aspect_ratio
  }
  ArtDirection {
    str selected_style_id
  }
  PromptConfig {
    str storyboard_polish
    str video_polish
  }
  ProviderRoutingConfig {
    ProviderBackend KLING_PROVIDER_MODE
  }
  CameraMovementData {
    str primary
    str speed
  }
  Blocking {
    str description
  }
  DialogueStructured {
    str speaker
    str line
  }
  AudioNote {
    str sfx
  }
  LightingData {
    str quality
  }


  Script ||--o{ Character : "characters"
  Script ||--o{ Scene : "scenes"
  Script ||--o{ Prop : "props"
  Script ||--o{ StoryboardFrame : "frames"
  Script ||--o{ VideoTask : "video_tasks"
  Script ||--|| ModelSettings : "model_settings"
  Script ||--o| ArtDirection : "art_direction"
  Script ||--o| PromptConfig : "prompt_config"
  Script ||--o| ProviderRoutingConfig : "provider_routing_config"

  Series ||--o{ Character : "characters"
  Series ||--o{ Scene : "scenes"
  Series ||--o{ Prop : "props"
  Series ||--o| ArtDirection : "art_direction"
  Series ||--o| ModelSettings : "model_settings"
  Series ||--o| PromptConfig : "prompt_config"
  Series ||--o| ProviderRoutingConfig : "provider_routing_config"

  Character ||--o| AssetUnit : "full_body"
  Character ||--o| AssetUnit : "three_views"
  Character ||--o| AssetUnit : "head_shot"
  Character ||--o{ VideoTask : "video_assets (legacy)"
  Character ||--o| ImageAsset : "full_body_asset (legacy)"

  Scene ||--o| ImageAsset : "image_asset"
  Scene ||--o{ VideoTask : "video_assets"

  Prop ||--o| ImageAsset : "image_asset"
  Prop ||--o{ VideoTask : "video_assets"

  StoryboardFrame ||--o| ImageAsset : "image_asset"
  StoryboardFrame ||--o| ImageAsset : "rendered_image_asset"
  StoryboardFrame ||--o| CameraMovementData : "camera_movement_data"
  StoryboardFrame ||--o| Blocking : "blocking_data"
  StoryboardFrame ||--o| DialogueStructured : "dialogue_structured"
  StoryboardFrame ||--o| AudioNote : "audio_note"
  StoryboardFrame ||--o| LightingData : "lighting_data"

  AssetUnit ||--o{ ImageVariant : "image_variants"
  AssetUnit ||--o{ VideoVariant : "video_variants"

  ImageAsset ||--o{ ImageVariant : "variants"
```

Sources: [src/apps/comic_gen/models.py:1-441]()

---

## Asset Generation Stage Mapping

The following diagram maps each model to the pipeline stage and generator that produces it. This bridges the model names to the code entities that use them.

**Models by pipeline stage:**

```mermaid
flowchart TD
  subgraph "ScriptProcessor (llm.py)"
    SP["ScriptProcessor.parse_novel()"]
    SP --> CharModel["Character"]
    SP --> SceneModel["Scene"]
    SP --> PropModel["Prop"]
    SP --> FrameModel["StoryboardFrame"]
    SP --> PromptConfigModel["PromptConfig"]
  end

  subgraph "AssetGenerator (assets.py)"
    AG["AssetGenerator.generate_*()"]
    AG --> ImageVariantModel["ImageVariant"]
    AG --> ImageAssetModel["ImageAsset"]
    AG --> AssetUnitModel["AssetUnit"]
    AG --> CleanUp["cleanup_old_variants (MAX_VARIANTS_PER_ASSET=10)"]
  end

  subgraph "VideoGenerator (video.py)"
    VG["VideoGenerator.create_video_task()"]
    VG --> VideoTaskModel["VideoTask"]
    VG --> VideoVariantModel["VideoVariant"]
  end

  subgraph "ComicGenPipeline (pipeline.py)"
    PL["ComicGenPipeline"]
    PL --> ScriptModel["Script (projects.json)"]
    PL --> SeriesModel["Series (series.json)"]
    PL --> GlobalAssetLibraryModel["GlobalAssetLibrary (library_assets.json)"]
    PL --> ModelSettingsModel["ModelSettings"]
    PL --> ArtDirectionModel["ArtDirection"]
    PL --> ProviderRoutingConfigModel["ProviderRoutingConfig"]
  end

  ScriptProcessor --> ComicGenPipeline
  AssetGenerator --> ComicGenPipeline
  VideoGenerator --> ComicGenPipeline
```

Sources: [src/apps/comic_gen/models.py:1-441](), [src/apps/comic_gen/pipeline.py:75-80]()

---

## Legacy vs. Current Field Strategy

Several fields on `Character` and `StoryboardFrame` are marked `[LEGACY]` in their `description` strings. The migration path is:

| Legacy Pattern | Current Pattern |
|----------------|----------------|
| `Character.full_body_asset: ImageAsset` | `Character.full_body: AssetUnit` |
| `Character.three_view_asset: ImageAsset` | `Character.three_views: AssetUnit` |
| `Character.headshot_asset: ImageAsset` | `Character.head_shot: AssetUnit` |
| `Character.video_assets: List[VideoTask]` | `AssetUnit.video_variants: List[VideoVariant]` |
| `StoryboardFrame.action_description` | `StoryboardFrame.character_acting` |
| `StoryboardFrame.atmosphere` | `StoryboardFrame.visual_atmosphere` |
| `StoryboardFrame.image_prompt` | `StoryboardFrame.image_prompt_en` + `image_prompt_cn` |
| `Script.style_preset` + `style_prompt` | `Script.art_direction: ArtDirection` |
| `StoryboardFrame.camera_angle` | `StoryboardFrame.camera_angle_v2: CameraAngleEnum` |
| `StoryboardFrame.shot_size` | `StoryboardFrame.shot_size_v2: ShotSizeEnum` |
| `StoryboardFrame.camera_movement` | `StoryboardFrame.camera_movement_data: CameraMovementData` |
| `StoryboardFrame.dialogue` + `speaker` | `StoryboardFrame.dialogue_structured: DialogueStructured` |

Legacy fields are kept in the model to allow old `projects.json` files to deserialize without data loss. New code should write to the current fields only.

Sources: [src/apps/comic_gen/models.py:211-246](), [src/apps/comic_gen/models.py:300-355](), [src/apps/comic_gen/models.py:398-403]()

---

## Frontend Counterparts

The TypeScript interfaces in [frontend/src/store/projectStore.ts]() mirror the backend Pydantic models with some differences:

| Backend (`models.py`) | Frontend (`projectStore.ts`) | Notes |
|-----------------------|------------------------------|-------|
| `Script` | `Project` | `original_text` → `originalText` (camelCase) |
| `Character` | `Character` | Legacy `full_body_asset` fields preserved |
| `ImageAsset` | `ImageAsset` | Identical shape |
| `ImageVariant` | `ImageVariant` | Missing `is_favorited`, `is_uploaded_source` |
| `VideoTask` | `VideoTask` | Identical shape |
| `ArtDirection` | `ArtDirection` | Uses typed `StyleConfig` instead of `Dict[str, Any]` |
| `ModelSettings` | `ModelSettings` | Identical shape |
| `AssetUnit` | `AssetUnit` | Frontend `AssetUnit` is a subset of backend, only containing `selected_image_id` and `image_variants` [frontend/src/store/projectStore.ts:33-36]() |
| `VideoVariant` | _(not present)_ | No direct frontend counterpart yet |
| `PromptConfig` | `PromptConfig` | Identical shape |
| `Series` | `Series` | Identical shape |

The `selectProject` action in the store performs a `snake_case → camelCase` transform for `original_text` at fetch time [frontend/src/store/projectStore.ts:309-313]().

Sources: [frontend/src/store/projectStore.ts:5-244](), [src/apps/comic_gen/models.py:388-432]()

---

# Page: ComicGen Pipeline

# ComicGen Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/shared/PendingTaskAffordance.tsx
- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/apps/comic_gen/storyboard.py
- tests/test_video_task_recovery.py

</details>



This page documents `ComicGenPipeline`, the central orchestrator class for LumenX Studio's backend. It manages all project state, delegates generation work to specialist sub-generators, and exposes a unified method surface that the REST API layer consumes.

For the data models that `ComicGenPipeline` operates on, see [Data Models](#2.1). For the REST API endpoints that call into the pipeline, see [REST API Endpoints](#2.3). For the individual specialist generators, see [Asset Generation](#2.5), [Storyboard, Video and Export](#2.6), and [Audio and Voice](#2.7).

---

## Class Overview

`ComicGenPipeline` is defined in [src/apps/comic_gen/pipeline.py:72-79](). It is instantiated once and shared across all API requests [src/apps/comic_gen/api.py:117](). At construction time it:

1. Instantiates all six sub-generators [src/apps/comic_gen/pipeline.py:75-79]().
2. Loads persisted project state from `output/projects.json`, `output/series.json`, and `output/library_assets.json` [src/apps/comic_gen/pipeline.py:82-89]().
3. Initializes in-memory task dictionaries for async operations [src/apps/comic_gen/pipeline.py:95-98]().
4. Recovers orphan video tasks that were interrupted by a backend restart [src/apps/comic_gen/pipeline.py:111-122]().

**Sub-generator composition:**

```mermaid
graph TD
    P["ComicGenPipeline\n(pipeline.py)"]

    P -->|"self.script_processor"| SP["ScriptProcessor\n(llm.py)"]
    P -->|"self.asset_generator"| AG["AssetGenerator\n(assets.py)"]
    P -->|"self.storyboard_generator"| SG["StoryboardGenerator\n(storyboard.py)"]
    P -->|"self.video_generator"| VG["VideoGenerator\n(video.py)"]
    P -->|"self.audio_generator"| AuG["AudioGenerator\n(audio.py)"]
    P -->|"self.export_manager"| EM["ExportManager\n(export.py)"]

    P -->|"self.scripts"| DS["output/projects.json"]
    P -->|"self.series_store"| SS["output/series.json"]
    P -->|"self.library_store"| LS["output/library_assets.json"]
    P -->|"self.asset_generation_tasks"| AT["In-memory dict\nasset_generation_tasks"]
    P -->|"self.video_generation_tasks"| VT["In-memory dict\nvideo_generation_tasks"]
```
Sources: [src/apps/comic_gen/pipeline.py:75-98]()

---

## State Persistence

All project data is serialized as a flat JSON dictionary keyed by `script_id`. The file path for projects is `output/projects.json` [src/apps/comic_gen/pipeline.py:82](). Series data is stored in `output/series.json` [src/apps/comic_gen/pipeline.py:83](), and global library assets in `output/library_assets.json` [src/apps/comic_gen/pipeline.py:84]().

| Method | Behavior |
|---|---|
| `_load_data()` | Reads `output/projects.json`; deserializes each entry into a `Script` Pydantic model. Returns `{}` on missing file or parse error. [src/apps/comic_gen/pipeline.py:85]() |
| `_save_data()` | Acquires `self._save_lock` (a `threading.RLock`) before writing, preventing concurrent write races. Calls `.dict()` on each `Script` instance for serialization. [src/apps/comic_gen/pipeline.py:67-70]() |
| `_load_series_data()` | Reads `output/series.json`; deserializes into `Series` Pydantic models. [src/apps/comic_gen/pipeline.py:86]() |
| `_save_series_data()` | Acquires `self._save_lock` before writing `series_store`. [src/apps/comic_gen/pipeline.py:67-70]() |
| `_load_library_data()` | Reads `output/library_assets.json`; deserializes into `GlobalAssetLibrary`. [src/apps/comic_gen/pipeline.py:87]() |
| `_save_library_data()` | Acquires `self._save_lock` before writing `library_store`. [src/apps/comic_gen/pipeline.py:67-70]() |

> **Note:** In-memory task state (`asset_generation_tasks`, `video_generation_tasks`) is **not** persisted to disk. These are reset on every server restart, but `_recover_orphan_tasks()` handles marking interrupted video tasks as failed.

Sources: [src/apps/comic_gen/pipeline.py:82-87](), [src/apps/comic_gen/pipeline.py:67-70]()

---

## Production Pipeline Stages

The pipeline maps to the seven workflow steps visible in the frontend. Each stage is triggered by an explicit method call from the API layer; there is no automatic chaining.

```mermaid
flowchart LR
    S1["Step 1\nScript Analysis"]
    S2["Step 2\nAsset Generation"]
    S3["Step 3\nStoryboard"]
    S4["Step 4\nVideo Tasks"]
    S5["Step 5\nMerge"]
    S6["Step 6\nAudio"]
    S7["Step 7\nExport"]

    S1 -->|"create_project()\nreparse_project()"| S2
    S2 -->|"generate_asset()\ngenerate_assets()"| S3
    S3 -->|"analyze_text_to_frames()\ngenerate_storyboard_render()"| S4
    S4 -->|"create_video_task()\nprocess_video_task()"| S5
    S5 -->|"merge_videos()"| S6
    S6 -->|"AudioGenerator"| S7
    S7 -->|"export_project()"| OUT["Final Video"]
```
Sources: [src/apps/comic_gen/pipeline.py]() (general structure)

---

## Method Surface Reference

### Project Lifecycle

| Method | Signature summary | Notes |
|---|---|---|
| `create_project` | `(title, text, skip_analysis=False) → Script` | Calls `script_processor.parse_novel()` or `create_draft_script()` if `skip_analysis=True`. [src/apps/comic_gen/pipeline.py:720-751]() |
| `reparse_project` | `(script_id, text) → Script` | Re-runs LLM parse; preserves ID, timestamps, `art_direction`, `model_settings`, `style_*`, `merged_video_url`. [src/apps/comic_gen/pipeline.py:753-790]() |
| `get_script` | `(script_id) → Optional[Script]` | Read-only lookup. [src/apps/comic_gen/pipeline.py:155-158]() |
| `update_project_style` | `(script_id, style_preset, style_prompt) → Script` | Legacy style fields; superseded by `save_art_direction`. [src/apps/comic_gen/pipeline.py:792-809]() |
| `save_art_direction` | `(script_id, selected_style_id, style_config, ...) → Script` | Stores `ArtDirection` object on the `Script`. [src/apps/comic_gen/pipeline.py:811-836]() |
| `export_project` | `(script_id, options) → str` | Delegates to `ExportManager.render_project()`. [src/apps/comic_gen/pipeline.py:1490-1500]() |

Sources: [src/apps/comic_gen/pipeline.py:155-158](), [src/apps/comic_gen/pipeline.py:720-836](), [src/apps/comic_gen/pipeline.py:1490-1500]()

---

### Series and Global Asset Library Management

`ComicGenPipeline` manages `Series` objects and a `GlobalAssetLibrary` to enable asset sharing and consistency across multiple projects/episodes.

```mermaid
graph TD
    P["ComicGenPipeline"]
    P -- "manages" --> S["Series (output/series.json)"]
    P -- "manages" --> GAL["GlobalAssetLibrary (output/library_assets.json)"]

    S -- "contains" --> SC["Series.characters[]"]
    S -- "contains" --> SS["Series.scenes[]"]
    S -- "contains" --> SP["Series.props[]"]

    GAL -- "contains" --> GAC["GlobalAssetLibrary.characters[]"]
    GAL -- "contains" --> GAS["GlobalAssetLibrary.scenes[]"]
    GAL -- "contains" --> GAP["GlobalAssetLibrary.props[]"]

    subgraph Asset Resolution Scope
        direction LR
        EpisodeLocal[Episode-Local Assets] --> SeriesAssets[Series Assets]
        SeriesAssets --> GlobalLibrary[Global Library Assets]
    end
```
Sources: [src/apps/comic_gen/pipeline.py:83-89]()

**Asset Resolution:**
When an asset (character, scene, prop) is requested for a specific `script_id` (episode), the pipeline resolves it by checking scopes in the following order:
1. **Episode-local:** `script.characters`, `script.scenes`, `script.props` [src/apps/comic_gen/pipeline.py:160-162]().
2. **Series-level:** If the script belongs to a series, `series.characters`, `series.scenes`, `series.props` [src/apps/comic_gen/pipeline.py:163-165]().
3. **Global Library:** `global_asset_library.characters`, `global_asset_library.scenes`, `global_asset_library.props` [src/apps/comic_gen/pipeline.py:166-168]().

This hierarchy allows for episode-specific overrides, series-wide consistency, and a shared pool of reusable assets.

**Series and Library Methods:**

| Method | Signature summary | Notes |
|---|---|---|
| `create_series` | `(title, description) → Series` | Creates a new series. [src/apps/comic_gen/pipeline.py:1502-1516]() |
| `get_series` | `(series_id) → Optional[Series]` | Read-only lookup for a series. [src/apps/comic_gen/pipeline.py:1518-1521]() |
| `update_series` | `(series_id, **kwargs) → Series` | Updates series metadata. [src/apps/comic_gen/pipeline.py:1523-1536]() |
| `delete_series` | `(series_id) → None` | Deletes a series and its associated episodes. [src/apps/comic_gen/pipeline.py:1538-1554]() |
| `add_asset_to_library` | `(asset_type, asset_data) → AssetUnit` | Adds an asset to the global library. [src/apps/comic_gen/pipeline.py:1600-1630]() |
| `delete_library_asset` | `(asset_type, asset_id, force=False) → None` | Deletes a global library asset. Raises `LibraryAssetInUseError` if referenced by frames and `force=False`. [src/apps/comic_gen/pipeline.py:1632-1689]() |
| `_repair_series_bindings` | `() → None` | Ensures all scripts have a valid `series_id` if they belong to a series. [src/apps/comic_gen/pipeline.py:90]() |

Sources: [src/apps/comic_gen/pipeline.py:160-168](), [src/apps/comic_gen/pipeline.py:1502-1689]()

### Asset CRUD

| Method | Affected entity | Operation |
|---|---|---|
| `add_character` | `Character` | Appends with UUID-prefixed ID `char_<8hex>`. [src/apps/comic_gen/pipeline.py:446-464]() |
| `delete_character` | `Character` | Filters `script.characters` by ID. [src/apps/comic_gen/pipeline.py:466-478]() |
| `add_scene` | `Scene` | Appends with ID `scene_<8hex>`. [src/apps/comic_gen/pipeline.py:480-498]() |
| `delete_scene` | `Scene` | Filters `script.scenes` by ID. [src/apps/comic_gen/pipeline.py:500-512]() |
| `add_prop` | `Prop` | Appends with ID `prop_<8hex>`. [src/apps/comic_gen/pipeline.py:514-532]() |
| `delete_prop` | `Prop` | Filters `script.props` by ID. [src/apps/comic_gen/pipeline.py:534-546]() |
| `toggle_asset_lock` | `Character / Scene / Prop` | Flips `asset.locked` boolean. [src/apps/comic_gen/pipeline.py:548-560]() |
| `update_asset_image` | any asset type | Sets `image_url`; also sets `avatar_url` for characters. [src/apps/comic_gen/pipeline.py:562-574]() |
| `update_asset_description` | any asset type | Thin wrapper over `update_asset_attributes`. [src/apps/comic_gen/pipeline.py:576-585]() |
| `update_asset_attributes` | any asset type | Generic `setattr` loop over arbitrary field dict. [src/apps/comic_gen/pipeline.py:587-600]() |
| `sync_descriptions_from_script_entities` | all | Clears cached prompts (`full_body_prompt`, etc.) so the UI regenerates them. [src/apps/comic_gen/pipeline.py:602-619]() |

Sources: [src/apps/comic_gen/pipeline.py:446-619]()

---

### Asset Image Generation

`generate_asset()` is the core single-asset generation path [src/apps/comic_gen/pipeline.py:247-334](). It resolves:

1.  **Model names** — from `script.model_settings.t2i_model` or explicit `model_name` override.
2.  **Output size** — via `ASPECT_RATIO_TO_SIZE` lookup on the per-type aspect ratio setting.
3.  **Style prompt** — priority order shown below.
4.  **Asset entity** — searches `script.characters`, `script.scenes`, or `script.props` by `asset_id`.

**Style resolution priority (highest to lowest):**

```
ArtDirection.style_config.positive_prompt
  └─ passed style_prompt argument
       └─ passed style_preset argument (legacy: "{preset} style")
            └─ script.style_preset + script.style_prompt (legacy fallback)
```

After resolving all parameters it delegates to:
- `asset_generator.generate_character()` for characters [src/apps/comic_gen/pipeline.py:299]()
- `asset_generator.generate_scene()` for scenes [src/apps/comic_gen/pipeline.py:314]()
- `asset_generator.generate_prop()` for props [src/apps/comic_gen/pipeline.py:329]()

`generate_assets()` [src/apps/comic_gen/pipeline.py:226-245]() is the batch variant. It sorts characters so base characters (those without `base_character_id`) are generated before derived variants.

`add_uploaded_asset_variant()` [src/apps/comic_gen/pipeline.py:621-718]() handles user-uploaded images. It creates an `ImageVariant` with `is_uploaded_source=True` and updates both the new `AssetUnit` structure and legacy `ImageAsset` fields for backward compatibility.

Sources: [src/apps/comic_gen/pipeline.py:226-334](), [src/apps/comic_gen/pipeline.py:621-718]()

---

### Async Asset Generation Task System

Long-running generation calls are wrapped in a two-phase task pattern so the HTTP request can return immediately.

```mermaid
stateDiagram-v2
    [*] --> "pending": "create_asset_generation_task()"
    "pending" --> "processing": "process_asset_generation_task()"
    "processing" --> "completed": "generate_asset() succeeds"
    "processing" --> "failed": "generate_asset() raises"
    "completed" --> [*]
    "failed" --> [*]
```

**Image generation task methods:**

| Method | Role |
|---|---|
| `create_asset_generation_task(...)` | Allocates UUID task ID; stores params dict in `asset_generation_tasks`; sets asset status to `PROCESSING`; returns `(script, task_id)` immediately. [src/apps/comic_gen/pipeline.py:336-378]() |
| `process_asset_generation_task(task_id)` | Called by `BackgroundTasks` or `ThreadPoolExecutor` in the API layer; invokes `generate_asset()` synchronously. [src/apps/comic_gen/pipeline.py:380-414]() |
| `get_asset_generation_task_status(task_id)` | Checks `asset_generation_tasks` first, then `video_generation_tasks`; returns status dict. [src/apps/comic_gen/pipeline.py:416-430]() |

**Motion reference (video) task methods:**

| Method | Role |
|---|---|
| `create_motion_ref_task(...)` | Same pattern; stores in `video_generation_tasks`. [src/apps/comic_gen/pipeline.py:1040-1082]() |
| `process_motion_ref_task(script_id, task_id)` | Calls `generate_motion_ref()` synchronously in the background. [src/apps/comic_gen/pipeline.py:1084-1118]() |

The parameters stored per task include all generation options (`style_preset`, `reference_image_url`, `style_prompt`, `generation_type`, `prompt`, `apply_style`, `negative_prompt`, `batch_size`, `model_name`) so the background worker needs no additional arguments.

Sources: [src/apps/comic_gen/pipeline.py:336-430](), [src/apps/comic_gen/pipeline.py:1040-1118]()

---

### Storyboard Management

**Frame generation from text:**

`analyze_text_to_frames()` [src/apps/comic_gen/pipeline.py:872-953]() drives the LLM-based storyboard step:

1.  Builds an `entities_json` dict from `script.characters`, `script.scenes`, `script.props`.
2.  Passes it with the raw text to `script_processor.analyze_to_storyboard()`.
3.  Resolves entity references by name-matching LLM output against known entity lists (with fallback to first scene).
4.  Constructs `StoryboardFrame` objects and **replaces** `script.frames` entirely.

**Prompt refinement:**

`refine_frame_prompt()` [src/apps/comic_gen/pipeline.py:955-985]() calls `script_processor.polish_storyboard_prompt()` and writes back `image_prompt_cn`, `image_prompt_en`, and legacy `image_prompt` fields on the frame.

**Frame rendering:**

`generate_storyboard_render()` [src/apps/comic_gen/pipeline.py:1266-1370]() renders a single frame:

1.  Sets `frame.status = PROCESSING`.
2.  Resolves `reference_image_urls` from `composition_data`: OSS object keys and `http://` URLs pass through directly; local paths are resolved relative to `output/`.
3.  Looks up `storyboard_aspect_ratio` from `script.model_settings` and maps it to a pixel size via `ASPECT_RATIO_TO_SIZE`.
4.  Calls `storyboard_generator.generate_frame()` with the resolved paths and model settings.

**Frame CRUD:**

| Method | Behavior |
|---|---|
| `add_frame` | Creates `StoryboardFrame` with ID `frame_<8hex>`; inserts at `insert_at` or appends. [src/apps/comic_gen/pipeline.py:987-1005]() |
| `copy_frame` | Deep-copies frame with new ID; resets `locked=False`; inserts after original by default. [src/apps/comic_gen/pipeline.py:1007-1022]() |
| `delete_frame` | Filters `script.frames` by ID. [src/apps/comic_gen/pipeline.py:1024-1038]() |
| `update_frame` | Selective field update via kwargs (`image_prompt`, `action_description`, `dialogue`, `camera_angle`, `scene_id`, `character_ids`). [src/apps/comic_gen/pipeline.py:1120-1152]() |
| `reorder_frames` | Accepts ordered list of frame IDs; rebuilds `script.frames` in that order. [src/apps/comic_gen/pipeline.py:1154-1168]() |
| `toggle_frame_lock` | Flips `frame.locked` boolean. [src/apps/comic_gen/pipeline.py:1170-1184]() |

Sources: [src/apps/comic_gen/pipeline.py:872-1038](), [src/apps/comic_gen/pipeline.py:1120-1184](), [src/apps/comic_gen/pipeline.py:1266-1370]()

---

### Video Task Management

`create_video_task()` [src/apps/comic_gen/pipeline.py:1372-1437]() creates a `VideoTask` record attached to the `Script`:

-   If `generation_mode == "r2v"`, forces `model = "wan2.6-r2v"`.
-   For local file `image_url` values, copies the source file to `output/video_inputs/<task_id><ext>` as a snapshot so later mutations to the source do not affect the task.
-   Appends the `VideoTask` to `script.video_tasks`.

`select_video_for_frame()` [src/apps/comic_gen/pipeline.py:1467-1488]() links a completed `VideoTask` to a `StoryboardFrame` by setting `frame.selected_video_id` and syncing `frame.video_url`.

`merge_videos()` [src/apps/comic_gen/pipeline.py:1490-1500]() collects the selected video from each frame and invokes FFmpeg (via the bundled or system binary discovered by `get_ffmpeg_path()`). Raises `RuntimeError` with installation instructions if FFmpeg is not found.

**Motion reference generation:**

`generate_motion_ref()` [src/apps/comic_gen/pipeline.py:1186-1264]() generates I2V clips for asset previews (not storyboard frames):

-   For `asset_type in ["full_body", "head_shot"]`: looks up the selected image from the character's `AssetUnit`, calls `video_generator.generate_i2v()`, and stores the result as a `VideoVariant` inside the `AssetUnit`.
-   For `asset_type in ["scene", "prop"]`: stores the result as a `VideoTask` inside `target_asset.video_assets`.

Sources: [src/apps/comic_gen/pipeline.py:1372-1437](), [src/apps/comic_gen/pipeline.py:1467-1488](), [src/apps/comic_gen/pipeline.py:1490-1500](), [src/apps/comic_gen/pipeline.py:1186-1264]()

---

### Task Recovery

The `ComicGenPipeline` includes a mechanism to recover from backend restarts that might leave asynchronous tasks in an indeterminate state.

`_recover_orphan_tasks()` [src/apps/comic_gen/pipeline.py:127-153]() is called during pipeline initialization. It iterates through all `Script` objects and their `video_tasks`. Any `VideoTask` found with a `status` of `"pending"` or `"processing"` is updated to `"failed"` with a specific error message: "Backend was restarted while this task was running. Click Retry to run it again." [src/apps/comic_gen/pipeline.py:124-125]().

This ensures that users are not left with eternally spinning loaders in the UI and are instead presented with a clear option to retry the task. It intentionally does not auto-resume tasks to avoid potential double-charging from providers.

`mark_video_task_failed()` [src/apps/comic_gen/pipeline.py:1439-1465]() provides a robust way to mark a video task as failed from any part of the pipeline, ensuring the status and error message are persisted. It prevents downgrading already `completed` tasks.

Sources: [src/apps/comic_gen/pipeline.py:124-153](), [src/apps/comic_gen/pipeline.py:1439-1465](), [tests/test_video_task_recovery.py:80-116]()

---

## Data Flow Summary

```mermaid
sequenceDiagram
    participant API as "api.py\n(FastAPI)"
    participant P as "ComicGenPipeline"
    participant Sub as "Sub-generator\n(AssetGenerator etc.)"
    participant OSS as "OSSImageUploader"
    participant FS as "output/*.json"

    API->>P: "create_asset_generation_task(...)"
    P-->>API: "(script, task_id)"
    API->>P: "process_asset_generation_task(task_id)\n[BackgroundTasks]"
    P->>P: "generate_asset(...)"
    P->>Sub: "generate_character/scene/prop(...)"
    Sub->>OSS: "upload_file(local_path)"
    OSS-->>Sub: "object_key"
    Sub-->>P: "updated asset model"
    P->>FS: "_save_data() / _save_series_data() / _save_library_data()"
```
Sources: [src/apps/comic_gen/pipeline.py:336-414](), [src/apps/comic_gen/pipeline.py:67-70]()

---

## Thread Safety

`_save_data()`, `_save_series_data()`, and `_save_library_data()` all acquire `self._save_lock` (a `threading.RLock`) before every write to their respective JSON files [src/apps/comic_gen/pipeline.py:85-87](). This prevents data corruption when multiple background generation tasks complete concurrently and each tries to persist state.

In-memory task dictionaries (`asset_generation_tasks`, `video_generation_tasks`) are plain dicts with no explicit locking. They are written once at task creation and updated sequentially by the single background worker assigned to each task, so concurrent write conflicts are not expected in practice.

Sources: [src/apps/comic_gen/pipeline.py:85-87](), [src/apps/comic_gen/pipeline.py:67-70]()

---

# Page: REST API Endpoints

# REST API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page documents every HTTP endpoint exposed by the FastAPI application in [src/apps/comic_gen/api.py](). It covers request and response shapes, async task handling via `BackgroundTasks`, static file serving, and OSS URL signing applied to all responses. For the underlying pipeline methods called by these endpoints, see [ComicGen Pipeline](#2.2). For the data models returned in responses, see [Data Models](#2.1). For the frontend API client that consumes these endpoints, see [State Management and API Client](#4.2).

---

## Application Initialization

The FastAPI application is instantiated as `app = FastAPI(title="AI Comic Gen API")` [src/apps/comic_gen/api.py:57](). At module load time, the following setup occurs:

- `setup_logging()` configures logging to the user data directory [src/apps/comic_gen/api.py:61]().
- The `.env` file at the project root is loaded via `load_dotenv` [src/apps/comic_gen/api.py:66]().
- The playground router is included at `/playground` [src/apps/comic_gen/api.py:71]().
- CORS middleware is added with `allow_origins=["*"]`, permitting all origins [src/apps/comic_gen/api.py:78-85]().
- An HTTP middleware adds `Cache-Control: public, max-age=86400` headers to all `/files/` responses [src/apps/comic_gen/api.py:88-93]().
- `output/`, `output/uploads/`, `output/video/`, `output/assets/`, `output/playground/images/`, and `output/playground/videos/` directories are created [src/apps/comic_gen/api.py:96-99]().
- A singleton `ComicGenPipeline` instance is created as `pipeline` [src/apps/comic_gen/api.py:117]().

Sources: [src/apps/comic_gen/api.py:57-117]()

---

## Static File Serving

Multiple `StaticFiles` mounts are registered to serve locally generated output files. This handles both current and legacy path formats stored in `projects.json`.

**Static File Mounts**

| Route prefix | Filesystem directory | Mount name |
|---|---|---|
| `/files/outputs/videos` | `output/video` | `files_outputs_videos` |
| `/files/outputs/assets` | `output/assets` | `files_outputs_assets` |
| `/files/outputs` | `output` | `files_outputs` |
| `/files/videos` | `output/video` | `files_videos` |
| `/files/assets` | `output/assets` | `files_assets` |
| `/files` | `output` | `files` |
| `/files/playground` | `output/playground` | `files_playground` |

Sources: [src/apps/comic_gen/api.py:103-113]()

---

## OSS URL Signing

All endpoints return responses through the `signed_response()` helper [src/apps/comic_gen/api.py:159-161](). This function:

1. Converts Pydantic model instances to plain dicts via `model_dump()`.
2. Checks if `OSSImageUploader` is configured.
3. If configured, calls `sign_oss_urls_in_data()` to recursively replace OSS object keys with short-lived signed URLs in the entire response payload.
4. Returns a `JSONResponse` directly, bypassing Pydantic re-validation.

When OSS is not configured, URLs remain as local relative paths, which are served via the static file mounts above.

For details on `OSSImageUploader` and `sign_oss_urls_in_data`, see [OSS Storage Integration](#3.4).

Sources: [src/apps/comic_gen/api.py:159-161](), [src/apps/comic_gen/api.py:52]()

---

## Async Task Pattern

Long-running generation operations (image/video generation) follow a consistent pattern:

**Async Generation Flow**

```mermaid
sequenceDiagram
    participant "Client" as C
    participant "FastAPI" as API
    participant "BackgroundTasks" as BG
    participant "pipeline" as P

    C->>API: "POST /projects/{id}/assets/generate"
    API->>P: "create_asset_generation_task()"
    P-->>API: "(script, task_id)"
    API->>BG: "add_task(process_asset_generation_task, task_id)"
    API-->>C: "{ ...script, _task_id: task_id }"
    Note over BG,P: "runs in background"
    BG->>P: "process_asset_generation_task(task_id)"
    C->>API: "GET /tasks/{task_id}"
    API->>P: "get_asset_generation_task_status(task_id)"
    P-->>API: "{ status, progress, error, script_id }"
    API-->>C: "task status object"
```

The pattern applies to:
- Asset image generation (`/assets/generate`)
- Motion reference video generation (`/assets/generate_motion_ref`)
- Frame video generation (`/assets/{type}/{id}/generate_video`)
- Video task processing (`/video_tasks`)

For LLM-heavy operations like project creation and art style analysis, the endpoints use `asyncio.get_event_loop().run_in_executor(None, partial(...))` to run the blocking call on the default `ThreadPoolExecutor` without blocking the event loop [src/apps/comic_gen/api.py:221-224](). The general convention is to `def` handlers unless `await` is explicitly used, to avoid blocking the event loop [src/apps/comic_gen/api.py:2-21]().

Sources: [src/apps/comic_gen/api.py:2-21](), [src/apps/comic_gen/api.py:221-224]()

---

## Endpoint Reference

### Health and Diagnostics

**Health and Diagnostics Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/debug/config` | `debug_config` | Diagnostic endpoint to check OSS and path configuration. |
| `GET` | `/system/check` | `check_system` | Check FFmpeg and system dependencies. |

The `debug_config` endpoint returns information about OSS configuration, output directory existence, current working directory, and presence of key environment variables [src/apps/comic_gen/api.py:141-157]().

Sources: [src/apps/comic_gen/api.py:141-157]()

### Uploads

**Upload Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `POST` | `/upload` | `upload_file` | Upload any file; returns OSS URL or local relative URL. |

The `upload_file` endpoint accepts `multipart/form-data` with a `file` field. It saves the file to `output/uploads/{uuid}{ext}`, attempts to upload it to OSS if configured, and returns a JSON object `{ "url": str }`. If OSS is unavailable, it returns the local relative path as the URL. The file extension is validated against an allow-list `_UPLOAD_EXT_MAP` [src/apps/comic_gen/api.py:121-138]().

Sources: [src/apps/comic_gen/api.py:121-138]()

### Projects

**Project Resource Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/projects/` | `list_projects` | List all projects. |
| `POST` | `/projects` | `create_project` | Create project from novel text. |
| `GET` | `/projects/{script_id}` | `get_project` | Retrieve a project by ID. |
| `DELETE` | `/projects/{script_id}` | `delete_project` | Permanently remove a project. |
| `PUT` | `/projects/{script_id}/reparse` | `reparse_project` | Re-analyze text, replace all entities. |
| `POST` | `/projects/{script_id}/sync_descriptions` | `sync_descriptions` | Clear cached prompts so they regenerate from descriptions. |
| `PATCH` | `/projects/{script_id}/style` | `update_project_style` | Set `style_preset` and `style_prompt`. |
| `POST` | `/projects/{script_id}/model_settings` | `update_model_settings` | Set T2I/I2I/I2V models and aspect ratios. |
| `POST` | `/projects/{script_id}/prompt_config` | `update_prompt_config` | Update project-specific prompt templates. |
| `POST` | `/projects/{script_id}/workflow_mode` | `update_workflow_mode` | Set project workflow mode (R2V or I2V legacy). |

**`POST /projects` — `CreateProjectRequest`**

```python
class CreateProjectRequest(BaseModel):
    title: str
    text: str
    series_id: Optional[str] = None
    episode_id: Optional[str] = None
    workflow_mode: Optional[str] = None # "r2v" or "i2v_legacy"
```
- If `skip_analysis=true` query parameter is provided, calls `pipeline.create_draft_script()` (no LLM).
- Otherwise, calls `pipeline.create_project()` which runs LLM entity extraction in an executor.
- Returns the full `Script` object.

**`PUT /projects/{script_id}/reparse` — `ReparseProjectRequest`**

```python
class ReparseProjectRequest(BaseModel):
    text: str
```
Replaces all characters, scenes, props, and frames while preserving `art_direction`, `model_settings`, `style_preset`, `style_prompt`, and `merged_video_url` from the original.

**`PATCH /projects/{script_id}/style` — `UpdateStyleRequest`**

```python
class UpdateStyleRequest(BaseModel):
    selected_style_id: str
    style_config: ArtDirection
```

**`POST /projects/{script_id}/model_settings` — `UpdateModelSettingsRequest`**

```python
class UpdateModelSettingsRequest(BaseModel):
    model_settings: ModelSettings
```

**`POST /projects/{script_id}/prompt_config` — `UpdatePromptConfigRequest`**

```python
class UpdatePromptConfigRequest(BaseModel):
    prompt_config: PromptConfig
```

**`POST /projects/{script_id}/workflow_mode` — `UpdateWorkflowModeRequest`**

```python
class UpdateWorkflowModeRequest(BaseModel):
    workflow_mode: Literal["r2v", "i2v_legacy"]
```

Sources: [src/apps/comic_gen/api.py:216-419](), [src/apps/comic_gen/models.py:600-603](), [src/apps/comic_gen/models.py:605-607](), [src/apps/comic_gen/models.py:610-612](), [src/apps/comic_gen/models.py:614-616](), [src/apps/comic_gen/models.py:618-620]()

### Series and Episodes

**Series and Episode Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/series` | `list_series` | List all series. |
| `POST` | `/series` | `create_series` | Create a new series. |
| `GET` | `/series/{series_id}` | `get_series` | Retrieve a series by ID. |
| `DELETE` | `/series/{series_id}` | `delete_series` | Delete a series. |
| `PATCH` | `/series/{series_id}` | `update_series` | Update series metadata. |
| `POST` | `/series/{series_id}/model_settings` | `update_series_model_settings` | Update series-level model settings. |
| `POST` | `/series/{series_id}/prompt_config` | `update_series_prompt_config` | Update series-level prompt templates. |
| `POST` | `/series/{series_id}/art_direction` | `update_series_art_direction` | Update series-level art direction. |
| `POST` | `/series/{series_id}/characters` | `create_series_character` | Add a character to a series. |
| `DELETE` | `/series/{series_id}/characters/{char_id}` | `delete_series_character` | Delete a character from a series. |
| `POST` | `/series/{series_id}/scenes` | `create_series_scene` | Add a scene to a series. |
| `DELETE` | `/series/{series_id}/scenes/{scene_id}` | `delete_series_scene` | Delete a scene from a series. |
| `POST` | `/series/{series_id}/props` | `create_series_prop` | Add a prop to a series. |
| `DELETE` | `/series/{series_id}/props/{prop_id}` | `delete_series_prop` | Delete a prop from a series. |
| `POST` | `/series/{series_id}/assets/{type}/{asset_id}/upload` | `upload_series_asset` | Upload an image as a new variant for a series asset. |
| `POST` | `/series/{series_id}/assets/variant/select` | `select_series_asset_variant` | Set `selected_id` on a series `ImageAsset`. |
| `POST` | `/series/{series_id}/assets/variant/delete` | `delete_series_asset_variant` | Remove a variant from a series asset. |
| `POST` | `/series/{series_id}/assets/variant/favorite` | `toggle_series_variant_favorite` | Toggle `is_favorited` on a series variant. |
| `POST` | `/series/{series_id}/assets/update_attributes` | `update_series_asset_attributes` | Patch arbitrary fields on a series asset. |
| `POST` | `/series/{series_id}/assets/update_description` | `update_series_asset_description` | Update `description` field for a series asset. |
| `POST` | `/series/{series_id}/assets/toggle_lock` | `toggle_series_asset_lock` | Toggle `locked` flag for a series asset. |
| `POST` | `/series/{series_id}/reconcile_assets` | `reconcile_series_assets` | Reconcile episode-local assets with series assets. |
| `GET` | `/series/{series_id}/custom_voices` | `get_series_custom_voices` | Get custom voices for a series. |

These endpoints manage `Series` objects and their associated assets, which can be shared across multiple `Script` (episode) objects. The reconciliation endpoint (`reconcile_series_assets`) helps migrate episode-specific assets into the series-level library.

Sources: [src/apps/comic_gen/api.py:1600-2300]()

### CRUD: Characters, Scenes, Props

These endpoints operate directly on the in-memory `Script` object and call `pipeline._save_data()` without delegating to the `ComicGenPipeline` generation methods.

**Entity CRUD Endpoints**

| Method | Path | Request Body | Response |
|---|---|---|---|
| `POST` | `/projects/{id}/characters` | `CreateCharacterRequest` | `{ status, character }` |
| `DELETE` | `/projects/{id}/characters/{char_id}` | — | `{ status, message }` |
| `POST` | `/projects/{id}/scenes` | `CreateSceneRequest` | `{ status, scene }` |
| `DELETE` | `/projects/{id}/scenes/{scene_id}` | — | `{ status, message }` |
| `POST` | `/projects/{id}/props` | `CreatePropRequest` | `{ status, prop }` |
| `DELETE` | `/projects/{id}/props/{prop_id}` | — | `{ status, message }` |

**`CreateCharacterRequest`**
```python
class CreateCharacterRequest(BaseModel):
    name: str
    description: str
    age: Optional[str] = None
    gender: Optional[str] = None
    clothing: Optional[str] = None
```
**`CreateSceneRequest`**
```python
class CreateSceneRequest(BaseModel):
    name: str
    description: str
    time_of_day: Optional[str] = None
    lighting_mood: Optional[str] = None
```
**`CreatePropRequest`**
```python
class CreatePropRequest(BaseModel):
    name: str
    description: str
```

Deleting a character also removes its `id` from all `frame.character_ids`. Deleting a prop removes its `id` from all `frame.prop_ids`.

Sources: [src/apps/comic_gen/api.py:1431-1594]()

### Assets

**Asset Management Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `POST` | `/projects/{id}/generate_assets` | `generate_assets` | Batch-generate all character/scene/prop assets (synchronous). |
| `POST` | `/projects/{id}/assets/generate` | `generate_single_asset` | Async single-asset generation with task polling. |
| `POST` | `/projects/{id}/assets/generate_motion_ref` | `generate_motion_ref` | Async I2V for asset motion reference. |
| `POST` | `/projects/{id}/assets/{type}/{asset_id}/upload` | `upload_asset` | Upload an image as a new variant. |
| `POST` | `/projects/{id}/assets/{type}/{asset_id}/generate_video` | `generate_asset_video` | I2V generation for a specific asset. |
| `DELETE` | `/projects/{id}/assets/{type}/{asset_id}/videos/{video_id}` | `delete_asset_video` | Delete a video from an asset. |
| `POST` | `/projects/{id}/assets/toggle_lock` | `toggle_asset_lock` | Toggle `locked` flag. |
| `POST` | `/projects/{id}/assets/update_image` | `update_asset_image` | Manually set `image_url`. |
| `POST` | `/projects/{id}/assets/update_attributes` | `update_asset_attributes` | Patch arbitrary fields on an asset. |
| `POST` | `/projects/{id}/assets/update_description` | `update_asset_description` | Update `description` field. |
| `POST` | `/projects/{id}/assets/variant/select` | `select_asset_variant` | Set `selected_id` on an `ImageAsset`. |
| `POST` | `/projects/{id}/assets/variant/delete` | `delete_asset_variant` | Remove a variant from an asset. |
| `POST` | `/projects/{id}/assets/variant/favorite` | `toggle_variant_favorite` | Toggle `is_favorited` on a variant. |

**`GenerateAssetRequest`** [src/apps/comic_gen/api.py:723-734]()
```python
class GenerateAssetRequest(BaseModel):
    asset_id: str
    asset_type: Literal["character", "scene", "prop"]
    style_preset: Optional[str] = None
    reference_image_url: Optional[str] = None
    style_prompt: Optional[str] = None
    generation_type: Literal["all", "full_body", "three_view", "headshot"] = "all"
    prompt: Optional[str] = None
    apply_style: bool = True
    negative_prompt: Optional[str] = None
    batch_size: int = 1
    model_name: Optional[str] = None
```
Returns `{ ...Script, _task_id: str }`. The client polls `GET /tasks/{task_id}` for completion.

**`GenerateMotionRefRequest`** [src/apps/comic_gen/api.py:535-542]()
```python
class GenerateMotionRefRequest(BaseModel):
    asset_id: str
    asset_type: Literal["character", "scene", "prop"]
    prompt: Optional[str] = None
    audio_url: Optional[str] = None
    duration: int = 5
    batch_size: int = 1
    model: Optional[str] = None
    reference_image_url: Optional[str] = None
```
Returns `{ ...Script, _task_id: str }`.

**`UploadAssetRequest` / `upload_asset`** [src/apps/comic_gen/api.py:157-208]()
Form data: `file` (multipart), query params: `upload_type`, `description`.
Saves to `output/uploads/`, uploads to OSS if configured, calls `pipeline.add_uploaded_asset_variant()`, and returns the updated `Script`.

**`SelectVariantRequest`**
```python
class SelectVariantRequest(BaseModel):
    asset_id: str
    asset_type: Literal["character", "scene", "prop"]
    variant_id: str
    generation_type: Optional[Literal["full_body", "three_view", "headshot", "image", "video"]] = None
```

Sources: [src/apps/comic_gen/api.py:514-997]()

### Global Asset Library

**Global Asset Library Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/library/assets` | `list_library_assets` | List all global library assets. |
| `POST` | `/library/assets` | `create_library_asset` | Create a new global library asset. |
| `GET` | `/library/assets/{asset_id}` | `get_library_asset` | Retrieve a global library asset by ID. |
| `DELETE` | `/library/assets/{asset_id}` | `delete_library_asset` | Delete a global library asset. |
| `POST` | `/library/assets/{asset_id}/upload` | `upload_library_asset_variant` | Upload a variant for a global library asset. |
| `POST` | `/library/assets/{asset_id}/variant/select` | `select_library_asset_variant` | Select a variant for a global library asset. |
| `POST` | `/library/assets/{asset_id}/variant/delete` | `delete_library_asset_variant` | Delete a variant from a global library asset. |
| `POST` | `/library/assets/{asset_id}/variant/favorite` | `toggle_library_variant_favorite` | Toggle favorite status for a global library asset variant. |
| `POST` | `/library/assets/{asset_id}/update_attributes` | `update_library_asset_attributes` | Update attributes of a global library asset. |
| `POST` | `/library/assets/{asset_id}/update_description` | `update_library_asset_description` | Update description of a global library asset. |
| `POST` | `/library/assets/{asset_id}/toggle_lock` | `toggle_library_asset_lock` | Toggle lock status for a global library asset. |

These endpoints manage assets stored in the `GlobalAssetLibrary` [src/apps/comic_gen/pipeline.py:89](), which are accessible across all projects and series. The `delete_library_asset` endpoint can raise a `LibraryAssetInUseError` if the asset is still referenced by storyboard frames [src/apps/comic_gen/pipeline.py:51-70]().

Sources: [src/apps/comic_gen/api.py:2302-2700](), [src/apps/comic_gen/pipeline.py:51-70]()

### Storyboard Frames

**Storyboard Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `POST` | `/projects/{id}/storyboard/analyze` | `analyze_to_storyboard` | LLM analysis: text → storyboard frames. |
| `POST` | `/projects/{id}/storyboard/refine_prompt` | `refine_storyboard_prompt` | LLM prompt polish (raw → CN/EN). |
| `POST` | `/projects/{id}/storyboard/render` | `render_frame` | I2I render from composition data. |
| `POST` | `/projects/{id}/generate_storyboard` | `generate_storyboard` | Batch storyboard generation. |
| `POST` | `/projects/{id}/frames` | `add_frame` | Insert a blank frame. |
| `DELETE` | `/projects/{id}/frames/{frame_id}` | `delete_frame` | Delete frame. |
| `POST` | `/projects/{id}/frames/copy` | `copy_frame` | Duplicate a frame. |
| `PUT` | `/projects/{id}/frames/reorder` | `reorder_frames` | Reorder by ID list. |
| `POST` | `/projects/{id}/frames/toggle_lock` | `toggle_frame_lock` | Toggle `locked` flag. |
| `POST` | `/projects/{id}/frames/update` | `update_frame` | Patch frame fields. |
| `POST` | `/projects/{id}/frames/{frame_id}/annotate` | `annotate_frame` | Add user annotations (starred, label, workbench_tab). |
| `POST` | `/projects/{id}/frames/{frame_id}/upload_t2i` | `upload_t2i_frame` | Upload an image for a T2I frame. |

**`AnalyzeToStoryboardRequest`**
```python
class AnalyzeToStoryboardRequest(BaseModel):
    text: str
    workflow_mode: Literal["r2v", "i2v_legacy"] = "r2v"
```
Delegates to `pipeline.analyze_text_to_frames()`, which calls `ScriptProcessor.analyze_to_storyboard()`. Replaces `script.frames` entirely with newly generated `StoryboardFrame` objects.

**`RefinePromptRequest`**
```python
class RefinePromptRequest(BaseModel):
    frame_id: str
    raw_prompt: str
    assets: List[Dict[str, Any]]
    polish_type: Literal["storyboard", "video", "r2v"]
    slots: Optional[List[Dict[str, Any]]] = None
```
Returns `{ "prompt_cn": str, "prompt_en": str }`.

**`RenderFrameRequest`** [src/apps/comic_gen/api.py:1198-1203]()
```python
class RenderFrameRequest(BaseModel):
    frame_id: str
    composition_data: Optional[Dict[str, Any]] = None
    prompt: str
    batch_size: int = 1
    model: Optional[str] = None
    negative_prompt: Optional[str] = None
    aspect_ratio: Optional[AspectRatio] = None
```
Calls `pipeline.generate_storyboard_render()` synchronously (blocking). Uses the I2I model specified in `script.model_settings.i2i_model`.

**`UpdateFrameRequest`**
```python
class UpdateFrameRequest(BaseModel):
    frame_id: str
    image_prompt: Optional[str] = None
    action_description: Optional[str] = None
    dialogue: Optional[Union[str, DialogueStructured]] = None
    camera_angle: Optional[CameraAngleEnum] = None
    shot_size: Optional[ShotSizeEnum] = None
    camera_movement: Optional[Union[str, CameraMovementData]] = None
    blocking: Optional[Union[str, Blocking]] = None
    lighting: Optional[Union[str, LightingData]] = None
    audio_note: Optional[AudioNote] = None
    scene_id: Optional[str] = None
    character_ids: Optional[List[str]] = None
    prop_ids: Optional[List[str]] = None
    image_url: Optional[str] = None
    rendered_image_url: Optional[str] = None
    status: Optional[GenerationStatus] = None
    locked: Optional[bool] = None
    video_tasks: Optional[List[VideoTask]] = None
    selected_video_id: Optional[str] = None
    video_prompt: Optional[str] = None
    is_key_frame: Optional[bool] = None
    is_split_frame: Optional[bool] = None
    split_from_frame_id: Optional[str] = None
    split_index: Optional[int] = None
    duration: Optional[float] = None
```

Sources: [src/apps/comic_gen/api.py:573-631](), [src/apps/comic_gen/api.py:1087-1224](), [src/apps/comic_gen/models.py:87-92](), [src/apps/comic_gen/models.py:622-648]()

### Video Tasks

**Video Task Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `POST` | `/projects/{id}/video_tasks` | `create_video_task` | Create one or more video generation tasks. |
| `POST` | `/projects/{id}/generate_video` | `generate_video` | Batch video generation (legacy). |
| `POST` | `/projects/{id}/frames/{frame_id}/select_video` | `select_video` | Assign a `VideoTask` to a frame. |
| `POST` | `/projects/{id}/merge` | `merge_videos` | FFmpeg-merge selected frame videos. |
| `GET` | `/tasks/{task_id}` | `get_task_status` | Polls the status of an async task. |

**`CreateVideoTaskRequest`** [src/apps/comic_gen/api.py:657-672]()

```python
class CreateVideoTaskRequest(BaseModel):
    image_url: str
    prompt: str
    frame_id: Optional[str] = None
    duration: int = 5
    seed: Optional[int] = None
    resolution: str = "720p"
    generate_audio: bool = False
    audio_url: Optional[str] = None
    prompt_extend: bool = True
    negative_prompt: Optional[str] = None
    batch_size: int = 1
    model: Optional[str] = None
    shot_type: Literal["single", "multi"] = "single"
    generation_mode: Literal["i2v", "r2v"] = "i2v"
    reference_video_urls: Optional[List[str]] = None
    reference_image_urls: Optional[List[str]] = None
    ratio: Optional[str] = None
    workbench_tab: Optional[Literal["t2i_i2v", "direct_r2v"]] = None
```

`batch_size` controls how many `VideoTask` objects are created in a single request. Each task is submitted as an independent `BackgroundTasks` callback. Returns `List[VideoTask]`.

When `generation_mode == "r2v"`, the model is automatically overridden to `"wan2.6-r2v"` [src/apps/comic_gen/pipeline.py:1285-1286]().

The input image is snapshotted to `output/video_inputs/{task_id}.ext` before the task runs to ensure the source image is not modified or deleted mid-generation.

**`POST /projects/{id}/merge`**
No request body. Calls `pipeline.merge_videos()`, which uses FFmpeg to concatenate all selected frame video files. Raises `HTTP 400` for validation errors (no videos selected) and `HTTP 500` for FFmpeg failures. On success, sets `script.merged_video_url = "videos/{filename}"`.

**`GET /tasks/{task_id}`** — `get_task_status` [src/apps/comic_gen/api.py:771-784]()

Polls the in-memory `pipeline.asset_generation_tasks` and `pipeline.video_generation_tasks` dictionaries.

Response:
```json
{
  "task_id": "...",
  "status": "pending | processing | completed | failed",
  "progress": 0-100,
  "error": null | "...",
  "asset_id": "...",
  "asset_type": "...",
  "script_id": "...",
  "created_at": 1234567890.0,
  "script": "<signed Script JSON, if completed>"
}
```

When `status == "completed"`, the response also includes the full updated `Script` object as a serialized JSON string in the `script` field.

Sources: [src/apps/comic_gen/api.py:657-720](), [src/apps/comic_gen/api.py:1242-1263](), [src/apps/comic_gen/api.py:771-784](), [src/apps/comic_gen/models.py:650-665]()

### Audio

**Audio Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/voices` | `get_voices` | List available TTS voices. |
| `POST` | `/projects/{id}/characters/{char_id}/voice` | `bind_voice` | Bind a TTS voice to a character. |
| `POST` | `/projects/{id}/generate_audio` | `generate_audio` | Batch audio generation (TTS + SFX + BGM). |
| `POST` | `/projects/{id}/frames/{frame_id}/audio` | `generate_line_audio` | Per-frame line audio with speed/pitch. |
| `POST` | `/projects/{id}/mix/generate_sfx` | `generate_mix_sfx` | Trigger SFX generation (delegates to `generate_audio`). |
| `POST` | `/projects/{id}/mix/generate_bgm` | `generate_mix_bgm` | Trigger BGM generation (delegates to `generate_audio`). |
| `POST` | `/voice/clone` | `clone_voice` | Clone a voice from an audio file. |
| `POST` | `/voice/design` | `design_voice` | Design a voice from a prompt. |
| `GET` | `/bgm_presets` | `get_bgm_presets` | Get a list of BGM presets. |

**`BindVoiceRequest`**
```python
class BindVoiceRequest(BaseModel):
    voice_id: str
    voice_name: str
```

**`GenerateLineAudioRequest`**
```python
class GenerateLineAudioRequest(BaseModel):
    speed: float = 1.0
    pitch: float = 0.0
```
Calls `pipeline.generate_dialogue_line()` with per-line TTS parameters. Returns updated `Script`.

**`CloneVoiceRequest`**
```python
class CloneVoiceRequest(BaseModel):
    series_id: str
    label: str
    audio_url: str
    target_model: str
```

**`DesignVoiceRequest`**
```python
class DesignVoiceRequest(BaseModel):
    series_id: str
    label: str
    voice_prompt: str
    target_model: str
```

Sources: [src/apps/comic_gen/api.py:1028-1084](), [src/apps/comic_gen/api.py:2702-2770]()

### Export

**Export Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `POST` | `/projects/{id}/export` | `export_project` | Export the entire project as a video. |

The `export_project` endpoint triggers the final video export process, which typically involves merging all generated video clips, adding audio, and potentially burning in subtitles.

Sources: [src/apps/comic_gen/api.py:1265-1276]()

### Configuration

**Configuration Endpoints**

| Method | Path | Function | Description |
|---|---|---|---|
| `GET` | `/config/env` | `get_env_config` | Read current environment variables. |
| `POST` | `/config/env` | `update_env_config` | Save and apply environment config. |
| `GET` | `/config/info` | `get_config_info` | Report config file path and mode. |
| `GET` | `/config/model_catalog` | `get_model_catalog` | Get the full model catalog. |
| `GET` | `/config/prompt_templates` | `get_prompt_templates` | Get default prompt templates. |

**`EnvConfigPayload`** model [frontend/src/lib/api.ts:82-101]()
```typescript
export interface EnvConfigPayload {
    DASHSCOPE_API_KEY?: string;
    ALIBABA_CLOUD_ACCESS_KEY_ID?: string;
    ALIBABA_CLOUD_ACCESS_KEY_SECRET?: string;
    OSS_BUCKET_NAME?: string;
    OSS_ENDPOINT?: string;
    OSS_BASE_PATH?: string;
    OSS_ENABLE?: boolean;
    KLING_PROVIDER_MODE?: ProviderMode;
    VIDU_PROVIDER_MODE?: ProviderMode;
    PIXVERSE_PROVIDER_MODE?: ProviderMode;
    KLING_ACCESS_KEY?: string;
    KLING_SECRET_KEY?: string;
    VIDU_API_KEY?: string;
    endpoint_overrides?: Record<string, string>;
    secrets_configured?: Record<string, boolean>;
    [key: string]: string | Record<string, string> | Record<string, boolean> | boolean | undefined;
}
```

`POST /config/env` updates `os.environ` immediately in the running process, calls `set_key()` to persist to `.env` (development) or `~/.lumen-x/config.json` (packaged mode), and resets the `OSSImageUploader` singleton via `OSSImageUploader.reset_instance()` so the new credentials take effect [src/apps/comic_gen/api.py:349-356]().

`get_user_config_path()` [src/apps/comic_gen/api.py:267-287]() determines the storage location: `.env` in the project root for development, or `~/.lumen-x/config.json` when `LUMEN_X_PACKAGED=true` or `sys.frozen` is set.

Sources: [src/apps/comic_gen/api.py:258-392](), [frontend/src/lib/api.ts:82-101]()

---

## Endpoint Map

The following diagram maps all endpoint groups to the pipeline methods they invoke.

**API Routes to Pipeline Methods**

```mermaid
graph LR
    subgraph "Projects"
        PROJ_CREATE["POST /projects\ncreate_project"]
        PROJ_GET["GET /projects/{id}\nget_project"]
        PROJ_REPARSE["PUT /projects/{id}/reparse\nreparse_project"]
        PROJ_STYLE["PATCH /projects/{id}/style\nupdate_project_style"]
        PROJ_MODEL["POST /projects/{id}/model_settings\nupdate_model_settings"]
        PROJ_PROMPT_CONFIG["POST /projects/{id}/prompt_config\nupdate_prompt_config"]
        PROJ_WORKFLOW_MODE["POST /projects/{id}/workflow_mode\nupdate_workflow_mode"]
    end

    subgraph "Series"
        SERIES_LIST["GET /series\nlist_series"]
        SERIES_CREATE["POST /series\ncreate_series"]
        SERIES_GET["GET /series/{id}\nget_series"]
        SERIES_DELETE["DELETE /series/{id}\ndelete_series"]
        SERIES_PATCH["PATCH /series/{id}\nupdate_series"]
        SERIES_RECONCILE["POST /series/{id}/reconcile_assets\nreconcile_series_assets"]
    end

    subgraph "Assets"
        ASSET_GEN["POST /projects/{id}/assets/generate\ncreate_asset_generation_task\nprocess_asset_generation_task"]
        ASSET_MOTION["POST /projects/{id}/assets/generate_motion_ref\ncreate_motion_ref_task\nprocess_motion_ref_task"]
        ASSET_UPLOAD["POST /projects/{id}/assets/{type}/{id}/upload\nadd_uploaded_asset_variant"]
        ASSET_VARIANT["POST /projects/{id}/assets/variant/select|delete|favorite\nselect_asset_variant\ntoggle_variant_favorite"]
        ASSET_UPDATE_ATTR["POST /projects/{id}/assets/update_attributes\nupdate_asset_attributes"]
        ASSET_UPDATE_DESC["POST /projects/{id}/assets/update_description\nupdate_asset_description"]
        ASSET_TOGGLE_LOCK["POST /projects/{id}/assets/toggle_lock\ntoggle_asset_lock"]
    end

    subgraph "Global Library"
        LIB_LIST["GET /library/assets\nlist_library_assets"]
        LIB_CREATE["POST /library/assets\ncreate_library_asset"]
        LIB_DELETE["DELETE /library/assets/{id}\ndelete_library_asset"]
        LIB_UPLOAD["POST /library/assets/{id}/upload\nupload_library_asset_variant"]
        LIB_VARIANT["POST /library/assets/{id}/variant/select|delete|favorite\nselect_library_asset_variant\ntoggle_library_variant_favorite"]
    end

    subgraph "Storyboard Frames"
        SB_ANALYZE["POST /projects/{id}/storyboard/analyze\nanalyze_text_to_frames"]
        SB_REFINE["POST /projects/{id}/storyboard/refine_prompt\nrefine_frame_prompt"]
        SB_RENDER["POST /projects/{id}/storyboard/render\ngenerate_storyboard_render"]
        SB_ADD_FRAME["POST /projects/{id}/frames\nadd_frame"]
        SB_DELETE_FRAME["DELETE /projects/{id}/frames/{id}\ndelete_frame"]
        SB_UPDATE_FRAME["POST /projects/{id}/frames/update\nupdate_frame"]
        SB_ANNOTATE_FRAME["POST /projects/{id}/frames/{id}/annotate\nannotate_frame"]
    end

    subgraph "Video Tasks"
        VID_TASK_CREATE["POST /projects/{id}/video_tasks\ncreate_video_task\nprocess_video_task"]
        VID_TASK_STATUS["GET /tasks/{task_id}\nget_task_status"]
        VID_MERGE["POST /projects/{id}/merge\nmerge_videos"]
        VID_SELECT["POST /projects/{id}/frames/{id}/select_video\nselect_video_for_frame"]
    end

    subgraph "Audio"
        AUD_VOICES["GET /voices\nget_voices"]
        AUD_BIND_VOICE["POST /projects/{id}/characters/{id}/voice\nbind_voice"]
        AUD_GENERATE["POST /projects/{id}/generate_audio\ngenerate_audio"]
        AUD_LINE["POST /projects/{id}/frames/{id}/audio\ngenerate_dialogue_line"]
        AUD_CLONE["POST /voice/clone\nclone_voice"]
        AUD_DESIGN["POST /voice/design\ndesign_voice"]
        AUD_BGM_PRESETS["GET /bgm_presets\nget_bgm_presets"]
    end

    subgraph "Configuration"
        CONFIG_ENV_GET["GET /config/env\nget_env_config"]
        CONFIG_ENV_POST["POST /config/env\nupdate_env_config"]
        CONFIG_MODEL_CATALOG["GET /config/model_catalog\nget_model_catalog"]
        CONFIG_PROMPT_TEMPLATES["GET /config/prompt_templates\nget_prompt_templates"]
    end

    subgraph "pipeline [ComicGenPipeline]"
        P_PIPELINE["pipeline"]
    end

    PROJ_CREATE --> P_PIPELINE
    PROJ_GET --> P_PIPELINE
    PROJ_REPARSE --> P_PIPELINE
    PROJ_STYLE --> P_PIPELINE
    PROJ_MODEL --> P_PIPELINE
    PROJ_PROMPT_CONFIG --> P_PIPELINE
    PROJ_WORKFLOW_MODE --> P_PIPELINE

    SERIES_LIST --> P_PIPELINE
    SERIES_CREATE --> P_PIPELINE
    SERIES_GET --> P_PIPELINE
    SERIES_DELETE --> P_PIPELINE
    SERIES_PATCH --> P_PIPELINE
    SERIES_RECONCILE --> P_PIPELINE

    ASSET_GEN --> P_PIPELINE
    ASSET_MOTION --> P_PIPELINE
    ASSET_UPLOAD --> P_PIPELINE
    ASSET_VARIANT --> P_PIPELINE
    ASSET_UPDATE_ATTR --> P_PIPELINE
    ASSET_UPDATE_DESC --> P_PIPELINE
    ASSET_TOGGLE_LOCK --> P_PIPELINE

    LIB_LIST --> P_PIPELINE
    LIB_CREATE --> P_PIPELINE
    LIB_DELETE --> P_PIPELINE
    LIB_UPLOAD --> P_PIPELINE
    LIB_VARIANT --> P_PIPELINE

    SB_ANALYZE --> P_PIPELINE
    SB_REFINE --> P_PIPELINE
    SB_RENDER --> P_PIPELINE
    SB_ADD_FRAME --> P_PIPELINE
    SB_DELETE_FRAME --> P_PIPELINE
    SB_UPDATE_FRAME --> P_PIPELINE
    SB_ANNOTATE_FRAME --> P_PIPELINE

    VID_TASK_CREATE --> P_PIPELINE
    VID_TASK_STATUS --> P_PIPELINE
    VID_MERGE --> P_PIPELINE
    VID_SELECT --> P_PIPELINE

    AUD_VOICES --> P_PIPELINE
    AUD_BIND_VOICE --> P_PIPELINE
    AUD_GENERATE --> P_PIPELINE
    AUD_LINE --> P_PIPELINE
    AUD_CLONE --> P_PIPELINE
    AUD_DESIGN --> P_PIPELINE
    AUD_BGM_PRESETS --> P_PIPELINE

    CONFIG_ENV_GET --> P_PIPELINE
    CONFIG_ENV_POST --> P_PIPELINE
    CONFIG_MODEL_CATALOG --> P_PIPELINE
    CONFIG_PROMPT_TEMPLATES --> P_PIPELINE
```

Sources: [src/apps/comic_gen/api.py:1-2770]()

---

## Response Shape Convention

All endpoints that return project state pass through `signed_response()`. The shape is always the serialized `Script` Pydantic model unless noted otherwise. Async task endpoints return `{ ...Script, _task_id: str }`.

**Typical error responses:**

| Scenario | HTTP Status | Detail |
|---|---|---|
| Project not found | `404` | `"Project not found"` |
| Asset not found | `404` | `"{Type} {id} not found"` |
| Invalid `asset_type` | `400` | `"Invalid asset_type: ..."` |
| FFmpeg not found during merge | `400` or `500` | Install instructions |
| Unhandled exception | `500` | `str(e)` |
| Library asset in use | `409` | `LibraryAssetInUseError` details |

Sources: [src/apps/comic_gen/api.py:396-419](), [src/apps/comic_gen/api.py:1242-1263](), [src/apps/comic_gen/pipeline.py:51-70]()

---

## Frontend–Backend Binding

The diagram below maps frontend `api.ts` / `crudApi` methods to their corresponding backend routes.

**Frontend api.ts to Backend Route Binding**

```mermaid
graph LR
    subgraph "api.ts [api object]"
        A1["createProject()"]
        A2["generateAsset()"]
        A3["getTaskStatus()"]
        A4["createVideoTask()"]
        A5["analyzeToStoryboard()"]
        A6["refineFramePrompt()"]
        A7["renderFrame()"]
        A8["mergeVideos()"]
        A9["saveEnvConfig()"]
        A10["polishVideoPrompt()"]
        A11["generateMotionRef()"]
        A12["listSeries()"]
        A13["createSeries()"]
        A14["getSeries()"]
        A15["deleteSeries()"]
        A16["updateSeries()"]
        A17["reconcileSeriesAssets()"]
        A18["listLibraryAssets()"]
        A19["createLibraryAsset()"]
        A20["deleteLibraryAsset()"]
        A21["cloneVoice()"]
        A22["designVoice()"]
        A23["getBgmPresets()"]
    end

    subgraph "api.ts [crudApi object]"
        C1["createCharacter()"]
        C2["deleteCharacter()"]
        C3["createScene()"]
        C4["deleteScene()"]
        C5["createProp()"]
        C6["deleteProp()"]
        C7["createFrame()"]
        C8["deleteFrame()"]
        C9["reorderFrames()"]
        C10["updateFrame()"]
        C11["annotateFrame()"]
        C12["uploadT2iFrame()"]
        C13["updateProjectStyle()"]
        C14["updateModelSettings()"]
        C15["updatePromptConfig()"]
        C16["updateWorkflowMode()"]
        C17["bindVoice()"]
        C18["generateLineAudio()"]
        C19["uploadAsset()"]
        C20["selectAssetVariant()"]
        C21["deleteAssetVariant()"]
        C22["toggleVariantFavorite()"]
        C23["updateAssetAttributes()"]
        C24["updateAssetDescription()"]
        C25["toggleAssetLock()"]
        C26["uploadLibraryAssetVariant()"]
        C27["selectLibraryAssetVariant()"]
        C28["deleteLibraryAssetVariant()"]
        C29["toggleLibraryVariantFavorite()"]
        C30["updateLibraryAssetAttributes()"]
        C31["updateLibraryAssetDescription()"]
        C32["toggleLibraryAssetLock()"]
    end

    subgraph "api.py [FastAPI routes]"
        B1["POST /projects"]
        B2["POST /projects/{id}/assets/generate"]
        B3["GET /tasks/{task_id}"]
        B4["POST /projects/{id}/video_tasks"]
        B5["POST /projects/{id}/storyboard/analyze"]
        B6["POST /projects/{id}/storyboard/refine_prompt"]
        B7["POST /projects/{id}/storyboard/render"]
        B8["POST /projects/{id}/merge"]
        B9["POST /config/env"]
        B10["POST /video/polish_prompt"]
        B11["POST /projects/{id}/assets/generate_motion_ref"]
        B12["GET /series"]
        B13["POST /series"]
        B14["GET /series/{id}"]
        B15["DELETE /series/{id}"]
        B16["PATCH /series/{id}"]
        B17["POST /series/{id}/reconcile_assets"]
        B18["GET /library/assets"]
        B19["POST /library/assets"]
        B20["DELETE /library/assets/{id}"]
        B21["POST /voice/clone"]
        B22["POST /voice/design"]
        B23["GET /bgm_presets"]

        B24["POST /projects/{id}/characters"]
        B25["DELETE /projects/{id}/characters/{char_id}"]
        B26["POST /projects/{id}/scenes"]
        B27["DELETE /projects/{id}/scenes/{scene_id}"]
        B28["POST /projects/{id}/props"]
        B29["DELETE /projects/{id}/props/{prop_id}"]
        B30["POST /projects/{id}/frames"]
        B31["DELETE /projects/{id}/frames/{frame_id}"]
        B32["PUT /projects/{id}/frames/reorder"]
        B33["POST /projects/{id}/frames/update"]
        B34["POST /projects/{id}/frames/{frame_id}/annotate"]
        B35["POST /projects/{id}/frames/{frame_id}/upload_t2i"]
        B36["PATCH /projects/{id}/style"]
        B37["POST /projects/{id}/model_settings"]
        B38["POST /projects/{id}/prompt_config"]
        B39["POST /projects/{id}/workflow_mode"]
        B40["POST /projects/{id}/characters/{char_id}/voice"]
        B41["POST /projects/{id}/frames/{frame_id}/audio"]
        B42["POST /projects/{id}/assets/{type}/{asset_id}/upload"]
        B43["POST /projects/{id}/assets/variant/select"]
        B44["POST /projects/{id}/assets/variant/delete"]
        B45["POST /projects/{id}/assets/variant/favorite"]
        B46["POST /projects/{id}/assets/update_attributes"]
        B47["POST /projects/{id}/assets/update_description"]
        B48["POST /projects/{id}/assets/toggle_lock"]
        B49["POST /library/assets/{asset_id}/upload"]
        B50["POST /library/assets/{asset_id}/variant/select"]
        B51["POST /library/assets/{asset_id}/variant/delete"]
        B52["POST /library/assets/{asset_id}/variant/favorite"]
        B53["POST /library/assets/{asset_id}/update_attributes"]
        B54["POST /library/assets/{asset_id}/update_description"]
        B55["POST /library/assets/{asset_id}/toggle_lock"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A6 --> B6
    A7 --> B7
    A8 --> B8
    A9 --> B9
    A10 --> B10
    A11 --> B11
    A12 --> B12
    A13 --> B13
    A14 --> B14
    A15 --> B15
    A16 --> B16
    A17 --> B17
    A18 --> B18
    A19 --> B19
    A20 --> B20
    A21 --> B21
    A22 --> B22
    A23 --> B23

    C1 --> B24
    C2 --> B25
    C3 --> B26
    C4 --> B27
    C5 --> B28
    C6 --> B29
    C7 --> B30
    C8 --> B31
    C9 --> B32
    C10 --> B33
    C11 --> B34
    C12 --> B35
    C13 --> B36
    C14 --> B37
    C15 --> B38
    C16 --> B39
    C17 --> B40
    C18 --> B41
    C19 --> B42
    C20 --> B43
    C21 --> B44
    C22 --> B45
    C23 --> B46
    C24 --> B47
    C25 --> B48
    C26 --> B49
    C27 --> B50
    C28 --> B51
    C29 --> B52
    C30 --> B53
    C31 --> B54
    C32 --> B55
```

Sources: [frontend/src/lib/api.ts:49-1681](), [src/apps/comic_gen/api.py:216-2770]()

---

# Page: LLM Integration and Prompt Assembly

# LLM Integration and Prompt Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- frontend/src/__tests__/prompt-config.test.ts
- frontend/src/components/project/PromptConfigModal.tsx
- frontend/src/components/series/SeriesPromptConfigModal.tsx
- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/llm_adapter.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/models/factory.py
- src/models/mulerouter.py

</details>



This page documents `ScriptProcessor`, the class in [src/apps/comic_gen/llm.py]() responsible for all large language model interactions in the LumenX backend. It covers the Alibaba Cloud Qwen models used, the prompts sent to each, the structure of the responses expected, JSON repair logic, bilingual output conventions, and error handling. It also details the `LLMAdapter` for unified LLM access and the configurable prompt templates via `PromptConfigModal`.

For how `ScriptProcessor` is instantiated and called within the broader pipeline, see the [ComicGen Pipeline](#2.2) page. For the data models that LLM output is mapped into (`Script`, `Character`, `Scene`, `StoryboardFrame`, etc.), see [Data Models](#2.1).

---

## Overview

`ScriptProcessor` centralises every call to the configured LLM provider. It performs five distinct LLM tasks:

| Method | Model | Input | Output |
|---|---|---|---|
| `parse_novel` | `qwen-max` (or configured) | Raw novel text | `Script` with entities + draft frames |
| `analyze_script_for_styles` | `qwen-plus` (or configured) | Script text (≤2000 chars) | List of 3 style recommendations |
| `analyze_to_storyboard` | `qwen-max` (or configured) | Script text + entities JSON | List of frame dicts |
| `polish_storyboard_prompt` | `qwen-plus` (or configured) | Draft prompt + asset list | `{prompt_cn, prompt_en}` |
| `polish_video_prompt` | `qwen-plus` (or configured) | Draft video prompt | `{prompt_cn, prompt_en}` |
| `polish_r2v_prompt` | `qwen-plus` (or configured) | Draft R2V prompt + slots | `{prompt_cn, prompt_en}` |

All methods rely on the `LLMAdapter` to resolve the appropriate API key and model. The `LLMAdapter` reads keys from environment variables like `DASHSCOPE_API_KEY` or `OPENAI_API_KEY` [src/apps/comic_gen/llm_adapter.py:34-36]().

---

## LLM Adapter (`llm_adapter.py`)

The `LLMAdapter` class in [src/apps/comic_gen/llm_adapter.py]() provides a unified interface for interacting with different LLM providers, specifically Alibaba Cloud DashScope and any OpenAI-compatible API. This abstraction allows the `ScriptProcessor` to remain agnostic to the underlying LLM service.

### Configuration

The adapter's behavior is controlled by environment variables:
- `LLM_PROVIDER`: Specifies the provider (`dashscope` or `openai`). Defaults to `dashscope` [src/apps/comic_gen/llm_adapter.py:28]().
- `DASHSCOPE_API_KEY`: API key for DashScope.
- `OPENAI_API_KEY`: API key for OpenAI-compatible services.
- `OPENAI_BASE_URL`: Base URL for OpenAI-compatible services (e.g., `https://api.openai.com/v1`, `https://api.deepseek.com/v1`, `http://localhost:11434/v1` for Ollama) [src/apps/comic_gen/llm_adapter.py:51-52]().
- `OPENAI_MODEL`: Specific model name for OpenAI-compatible services (e.g., `gpt-4o`, `deepseek-chat`, `qwen2.5:72b`) [src/apps/comic_gen/llm_adapter.py:68]().

### Model Fallback Chain (DashScope)

For the `dashscope` provider, the adapter implements a fallback mechanism for Qwen models. If the primary model (`qwen3.7-plus`) is unavailable, it attempts `qwen3.6-plus`, and then `qwen-plus` [src/apps/comic_gen/llm_adapter.py:64](). This ensures resilience against temporary model unavailability.

### `_resolve_image_for_vision` Utility

The `_resolve_image_for_vision` function in [src/apps/comic_gen/llm.py:68-113]() converts various image URL formats into a format directly consumable by vision-capable LLMs (e.g., DashScope's Qwen-VL). It handles:
- `http(s)://` or `data:image/` URLs: returned as-is.
- Relative paths (e.g., `output/*`, `/files/*`): resolved to local file paths and converted to Base64 Data URIs. This is crucial because DashScope cannot access `localhost` or private OSS paths directly.
- Path traversal prevention: Ensures resolved paths remain within the `output/` directory [src/apps/comic_gen/llm.py:89-93]().

### LLM Adapter in the System

```mermaid
graph TD
    A[User Request] --> B[FastAPI Endpoint]
    B --> C[ComicGenPipeline]
    C --> D[ScriptProcessor]
    D --> E[LLMAdapter]
    E --> F{LLM_PROVIDER env var}
    F -- "dashscope" --> G[DashScope API (OpenAI-compatible endpoint)]
    F -- "openai" --> H[OpenAI-compatible API (OpenAI, DeepSeek, Ollama)]
    G -- "Model Fallback" --> G
    H -- "Configured Model" --> H
    E -- "is_configured()" --> I{API Key Present?}
    I -- "No" --> J[Raise Error / Fallback]
    D -- "_resolve_image_for_vision()" --> K[Image URL Resolution]
    K -- "Local Path" --> L[Base64 Data URI]
    K -- "Remote URL" --> M[Direct URL]
    L --> G
    M --> G
```
Sources: [src/apps/comic_gen/llm_adapter.py:25-144](), [src/apps/comic_gen/llm.py:68-113](), [src/apps/comic_gen/pipeline.py:76]()

---

## Class Structure

**ScriptProcessor in context of the pipeline**

```mermaid
graph TD
    CP["ComicGenPipeline"] -->|"instantiates"| SP["ScriptProcessor\n(llm.py)"]
    CP -->|"calls parse_novel"| PN["parse_novel()"]
    CP -->|"calls analyze_to_storyboard"| AS["analyze_to_storyboard()"]
    CP -->|"calls polish_storyboard_prompt"| PSP["polish_storyboard_prompt()"]
    SP --> PN
    SP --> AS
    SP --> PSP
    SP --> PSV["polish_video_prompt()"]
    SP --> PSR["polish_r2v_prompt()"]
    SP --> ASS["analyze_script_for_styles()"]
    SP --> LA["LLMAdapter"]
    LA -->|"chat()"| LLM["LLM Provider (DashScope/OpenAI-compatible)"]
```

Sources: [src/apps/comic_gen/llm.py:15-18](), [src/apps/comic_gen/pipeline.py:76]()

---

## Novel Parsing (`parse_novel`)

`parse_novel` is the entry point for project creation. It calls `_construct_prompt` to build Prompt A, submits it to the LLM via `LLMAdapter`, parses the response, and delegates to `_create_script_from_data`.

**Call path: `parse_novel` → `_create_script_from_data`**

```mermaid
flowchart LR
    A["parse_novel(title, text)"] --> B["_construct_prompt(text)\nPrompt A: Entity Extractor"]
    B --> C["LLMAdapter.chat()\nmodel=qwen-max (or configured)"]
    C --> D{"LLM Response"}
    D -->|"success"| E["Strip markdown fences\n(```json ... ```)"]
    E --> F["json.loads(content)"]
    F --> G["_create_script_from_data(title, text, data)"]
    G --> H["Script object"]
    D -->|"error"| I["raise RuntimeError"]
    F -->|"JSONDecodeError"| I
```

Sources: [src/apps/comic_gen/llm.py:1004-1060]()

### Prompt A: Entity Extractor

`_construct_prompt` instructs the model to extract only characters, scenes, and props — storyboard frames are a separate step. The key constraints embedded in the prompt [src/apps/comic_gen/llm.py:1062-1108]():

- All descriptive names must be in **Simplified Chinese**.
- Character `description` must cover **permanent physical traits only** — not expressions or temporary actions.
- Characters with significantly different costumes get **separate entries** (e.g., `叶墨` and `叶墨 (古装)`).
- The expected JSON shape is `{ characters, scenes, props }` with no `frames` key.

### Building a `Script` from LLM Data (`_create_script_from_data`)

The method performs two passes over characters to link costume variants to their base characters via `base_character_id` [src/apps/comic_gen/llm.py:1130-1135](). LLM-generated string IDs (e.g., `char_001`) are mapped to UUIDs via `llm_id_to_uuid`, allowing frames to cross-reference characters and scenes correctly [src/apps/comic_gen/llm.py:1110-1117]().

**Entity ID resolution in `_create_script_from_data`**

```mermaid
flowchart TD
    L["LLM IDs\n(char_001, scene_001...)"] --> M["llm_id_to_uuid dict"]
    M -->|"maps to"| U["Python UUIDs"]
    U --> CH["Character objects"]
    U --> SC["Scene objects"]
    U --> PR["Prop objects"]
    U --> FR["StoryboardFrame objects\n(char_ids, prop_ids, scene_id resolved)"]
```

Sources: [src/apps/comic_gen/llm.py:1110-1230]()

### Draft Script (no LLM)

`create_draft_script` produces an empty `Script` (no characters, scenes, props, or frames) without making any API call. Used when the `skip_analysis` flag is set in `ComicGenPipeline.create_project` [src/apps/comic_gen/llm.py:1232-1246]().

---

## Art Style Analysis (`analyze_script_for_styles`)

This method uses the configured LLM (defaulting to `qwen-plus`) with `response_format={'type': 'json_object'}` to obtain exactly 3 visual style recommendations from the script text. Input is capped at 2000 characters to stay within token limits [src/apps/comic_gen/llm.py:1250-1310](). It can also leverage vision capabilities if the LLM supports it and an initial frame image is provided [src/apps/comic_gen/llm.py:1280-1282]().

Each recommendation contains:

| Field | Type | Description |
|---|---|---|
| `name` | string | Short English style name |
| `description` | string | 1–2 sentence description (Chinese) |
| `reason` | string | Why this style fits the script (≤50 Chinese chars) |
| `positive_prompt` | string | SD-style positive keywords (English) |
| `negative_prompt` | string | SD-style negative keywords (English) |
| `id` | string | Auto-assigned `ai-rec-{n}-{uuid8}` |
| `is_custom` | bool | Always `false` for AI-generated recommendations |

The system prompt explicitly forbids style prompts from containing specific entities (people, locations, objects) — they must describe only lighting, tone, texture, and artistic medium [src/apps/comic_gen/llm.py:1300-1303]().

### JSON Repair Logic

Because LLM responses can be truncated or malformed, `analyze_script_for_styles` implements a three-tier repair strategy [src/apps/comic_gen/llm.py:1330-1399]():

**JSON repair fallback chain**

```mermaid
flowchart TD
    R["Raw LLM content"] --> T1["Try json.loads directly"]
    T1 -->|"success"| OK["Use parsed data"]
    T1 -->|"JSONDecodeError"| T2["Regex-extract outermost {...}\nthen call repair_json()"]
    T2 -->|"success"| OK
    T2 -->|"fails"| T3["Brute-force close with '}]}' suffix"]
    T3 -->|"success"| OK
    T3 -->|"fails"| FB["_mock_style_recommendations()"]
```

`repair_json` counts unbalanced `{`, `[`, and `"` and appends the necessary closing tokens [src/apps/comic_gen/llm.py:1330-1351]().

Sources: [src/apps/comic_gen/llm.py:1250-1409]()

---

## Storyboard Generation (`analyze_to_storyboard`)

This is Prompt B. It accepts raw script text plus the already-extracted entities as JSON context and instructs the LLM (defaulting to `qwen-max`) to decompose each narrative beat into individual storyboard frames using **visual atomization**: each frame must contain exactly one main action, representing approximately 3–5 seconds of screen time [src/apps/comic_gen/llm.py:1411-1480]().

### Expected Frame Fields

Each element in the returned `frames` array contains:

| Field | Meaning |
|---|---|
| `scene_ref_name` | Name matching an existing `Scene.name` |
| `character_ref_names` | Names of characters **visible** in this frame |
| `prop_ref_names` | Names of props present |
| `visual_atmosphere` | Environment, lighting, mood |
| `action_description` | All dynamic elements: character acting + physics |
| `shot_size` | e.g., `特写`, `中景`, `全景` |
| `camera_angle` | e.g., `俯视`, `平视` |
| `camera_movement` | e.g., `静止`, `快速推镜头` |
| `dialogue` | Spoken line, or `null` |
| `speaker` | Character name, or `null` |

All text must be in Simplified Chinese.

### Entity Resolution in `analyze_text_to_frames`

After `analyze_to_storyboard` returns raw frame dicts, `ComicGenPipeline.analyze_text_to_frames` resolves entity names to UUIDs by fuzzy matching against `script.characters`, `script.scenes`, and `script.props` [src/apps/comic_gen/pipeline.py:780-806]().

**Flow from script text to `StoryboardFrame` objects**

```mermaid
sequenceDiagram
    participant API as "api.py (endpoint)"
    participant PL as "ComicGenPipeline"
    participant SP as "ScriptProcessor"
    participant LLMA as "LLMAdapter"
    participant LLM as "LLM Provider"

    API->>PL: "analyze_text_to_frames(script_id, text)"
    PL->>PL: "build entities_json from script.characters/scenes/props"
    PL->>SP: "analyze_to_storyboard(text, entities_json)"
    SP->>LLMA: "chat(qwen-max, Prompt B)"
    LLMA->>LLM: "API Call"
    LLM-->>LLMA: "raw JSON {frames: [...]}"
    LLMA-->>SP: "raw JSON {frames: [...]}"
    SP-->>PL: "List[Dict] frame dicts"
    PL->>PL: "resolve entity names → UUIDs"
    PL->>PL: "construct StoryboardFrame objects"
    PL-->>API: "updated Script"
```

Sources: [src/apps/comic_gen/llm.py:1411-1480](), [src/apps/comic_gen/pipeline.py:755-836]()

---

## Prompt Polishing

Three separate methods handle prompt polishing for different generation contexts. All use the configured LLM (defaulting to `qwen-plus`) and return `{"prompt_cn": "...", "prompt_en": "..."}`. These methods can also accept an optional `image_url` for vision-capable LLMs to provide better context [src/apps/comic_gen/llm.py:1480]().

### Storyboard Image Prompt (`polish_storyboard_prompt`)

Takes a raw draft prompt and a list of asset descriptors, and produces bilingual prompts where assets are referenced as `Image 1`, `Image 2`, etc. (matching the multi-reference image workflow) [src/apps/comic_gen/llm.py:1480]().

Asset context is built as:
```
Image 1: character - 叶墨 (25-year-old male, dark hair...)
Image 2: scene - 卧室 (dimly lit bedroom...)
```

The system prompt ([src/apps/comic_gen/llm.py:124-162]()) forbids hallucinating emotions or actions not present in the draft.

### Video Prompt (`polish_video_prompt`)

Optimises a draft for Image-to-Video generation. Focuses on motion description and camera movement [src/apps/comic_gen/llm.py:1480](). The model is instructed to produce output following the structure:

> *Motion Description* + *Camera Movement*

The system prompt for this is defined in `DEFAULT_VIDEO_POLISH_PROMPT` [src/apps/comic_gen/llm.py:164-185]().

### R2V Prompt (`polish_r2v_prompt`)

Handles Reference-to-Video prompts, which require character references in the form `[character1:name]`, `[character2:name]`, `[character3:name]` matching the slot positions of uploaded reference videos [src/apps/comic_gen/llm.py:1480]().

The method receives a `slots` list of `{description}` dicts and injects them as context so the model knows what each slot contains. The system prompt `DEFAULT_R2V_POLISH_PROMPT` [src/apps/comic_gen/llm.py:187-208]() explicitly states rules for preserving and converting character tags.

**All prompt polishing methods compared**

```mermaid
flowchart LR
    D1["draft image prompt\n+ asset list\n+ optional image_url"] --> PSP["polish_storyboard_prompt()\nLLMAdapter.chat()\nJSON mode"]
    D2["draft video prompt\n+ optional image_url"] --> PSV["polish_video_prompt()\nLLMAdapter.chat()\nJSON mode"]
    D3["draft R2V prompt\n+ slots\n+ optional image_url"] --> PSR["polish_r2v_prompt()\nLLMAdapter.chat()\nJSON mode"]
    PSP --> BI["{ prompt_cn, prompt_en }"]
    PSV --> BI
    PSR --> BI
    BI -->|"image"| WIM["Image generation model\n(uses prompt_en)"]
    BI -->|"video"| WVM["Video generation model\n(uses prompt_en)"]
    BI -->|"display"| FE["Frontend\n(displays prompt_cn)"]
```

Sources: [src/apps/comic_gen/llm.py:1480](), [src/apps/comic_gen/llm.py:124-208]()

---

## Error Handling Patterns

All methods follow a consistent pattern:

1.  **API key check**: If `LLMAdapter.is_configured` is `false`, either raise `ValueError` (in `parse_novel`) or return a mock/fallback result (all other methods).
2.  **`PolishError`**: For prompt polishing, a structured `PolishError` is raised for specific failure reasons like `is_configured_false`, `api_error`, `json_parse_error`, `missing_keys`, or `model_echo` [src/apps/comic_gen/llm.py:23-52](). This allows the frontend to display specific error messages.
3.  **HTTP error check**: Non-200 status codes from the LLM API are caught by `LLMAdapter` and re-raised as `RuntimeError` [src/apps/comic_gen/llm_adapter.py:143-144]().
4.  **Markdown fence stripping**: Responses are cleaned of ` ```json ` or ` ``` ` wrappers before `json.loads` [src/apps/comic_gen/llm.py:14-20]().
5.  **JSON parse failure**: Falls back to mock data or returns the original draft as-is (`fallback_result`).
6.  **Unexpected exceptions**: Logged with `exc_info=True` for full tracebacks; non-critical methods return fallback values rather than propagating the exception.
7.  **Model Echo Detection**: The `_is_echo` function [src/apps/comic_gen/llm.py:55-66]() checks if the LLM's polished output is too similar to the input draft (e.g., >95% similarity). If so, it's treated as a `model_echo` `PolishError`, indicating the model failed to make meaningful changes.

| Method | On missing API key | On LLM failure | On JSON failure |
|---|---|---|---|
| `parse_novel` | `raise ValueError` | `raise RuntimeError` | `raise RuntimeError` |
| `analyze_script_for_styles` | return mock list | return mock list | attempt repair → mock |
| `analyze_to_storyboard` | return mock frames | return mock frames | return mock frames |
| `polish_storyboard_prompt` | `PolishError(is_configured_false)` | `PolishError(api_error)` | `PolishError(json_parse_error)` |
| `polish_video_prompt` | `PolishError(is_configured_false)` | `PolishError(api_error)` | `PolishError(json_parse_error)` |
| `polish_r2v_prompt` | `PolishError(is_configured_false)` | `PolishError(api_error)` | `PolishError(json_parse_error)` |

Sources: [src/apps/comic_gen/llm.py:23-66](), [src/apps/comic_gen/llm.py:1480](), [src/apps/comic_gen/llm_adapter.py:143-144]()

---

## Bilingual Output Convention

Methods that return polished prompts always produce a dict with two keys:

-   `prompt_cn` — Simplified Chinese, for display in the frontend UI.
-   `prompt_en` — English, passed to the image/video generation models (which prefer English input).

The `StoryboardFrame` model stores both: `image_prompt_cn` and `image_prompt_en`. The pipeline updates the legacy `image_prompt` field with the English value as well [src/apps/comic_gen/pipeline.py:856-859]().

Sources: [src/apps/comic_gen/llm.py:1480](), [src/apps/comic_gen/models.py:202-204](), [src/apps/comic_gen/pipeline.py:856-859]()

---

## Mock Fallbacks

Each LLM method has a corresponding mock/fallback so the system remains functional without a live API key during development:

| Mock method | Returns |
|---|---|
| `_mock_parse` | Hardcoded `Script` with 2 chars, 1 scene, 1 prop, 3 frames |
| `_mock_style_recommendations` | 3 styles: Cinematic Realism, Anime, Film Noir |
| `_mock_storyboard_frames` | 1 example frame with a bedroom scene |
| `fallback_result` (inline) | `{"prompt_cn": draft, "prompt_en": draft}` |

Sources: [src/apps/comic_gen/llm.py:1248-1249](), [src/apps/comic_gen/llm.py:1401-1409](), [src/apps/comic_gen/llm.py:1480]()

---

## Configurable Prompt Templates (`PromptConfigModal`)

LumenX allows users to customize the system prompts used for polishing storyboard, I2V video, and R2V video prompts. This is managed through the `PromptConfig` Pydantic model [src/apps/comic_gen/models.py:227-231]() and configured via the `PromptConfigModal` in the frontend [frontend/src/components/project/PromptConfigModal.tsx]().

### `PromptConfig` Model

The `PromptConfig` model defines the fields for custom prompts:
- `storyboard_polish`: Custom prompt for storyboard image generation.
- `video_polish`: Custom prompt for Image-to-Video generation.
- `r2v_polish`: Custom prompt for Reference-to-Video generation.
- `storyboard_extraction`: (Optional) Custom prompt for storyboard frame extraction.

These custom prompts are stored at the project level and can override the `DEFAULT_STORYBOARD_POLISH_PROMPT`, `DEFAULT_VIDEO_POLISH_PROMPT`, and `DEFAULT_R2V_POLISH_PROMPT` defined in [src/apps/comic_gen/llm.py:124-208]().

### Prompt Resolution Logic

When a prompt is needed, the system checks for a custom prompt in the `PromptConfig` associated with the current project. If a custom prompt is provided (i.e., not empty or whitespace), it is used; otherwise, the system falls back to the hardcoded default prompt [frontend/src/__tests__/prompt-config.test.ts:11-13]().

Placeholders like `{ASSETS}`, `{DRAFT}`, and `{SLOTS}` are substituted dynamically into the prompt templates before being sent to the LLM [frontend/src/__tests__/prompt-config.test.ts:39-45]().

### `PromptConfigModal` (Frontend)

The `PromptConfigModal` component [frontend/src/components/project/PromptConfigModal.tsx]() provides a user interface for viewing and editing these custom prompts.
- It fetches the current project's `PromptConfig` and the system defaults from the backend via `api.getPromptConfig(currentProject.id)` [frontend/src/components/project/PromptConfigModal.tsx:57]().
- Users can edit the custom prompts in text areas.
- A "Reset to Default" button allows clearing a custom prompt, effectively reverting to the system default [frontend/src/components/project/PromptConfigModal.tsx:85-87]().
- Changes are saved via `api.updatePromptConfig` [frontend/src/components/project/PromptConfigModal.tsx:74]().
- The modal also allows selecting the specific LLM model to be used for polishing, offering options like `qwen3.7-plus`, `qwen3.6-plus`, and `qwen-plus` [frontend/src/components/project/PromptConfigModal.tsx:150](). These models are chosen for their vision capabilities, which enhance polishing when an initial frame or reference image is provided.

### Series-level Prompt Configuration

Similar to project-level configuration, series can also have their own `PromptConfig` [frontend/src/store/projectStore.ts:242](). The `SeriesPromptConfigModal` component [frontend/src/components/series/SeriesPromptConfigModal.tsx]() provides the UI for managing these settings at the series level. This allows for prompt customization that applies to all episodes within a specific series.

### Prompt Assembly Data Flow

```mermaid
graph TD
    A[User Input Draft Prompt] --> B{Prompt Type}
    B -- "Storyboard Image" --> C[polish_storyboard_prompt()]
    B -- "I2V Video" --> D[polish_video_prompt()]
    B -- "R2V Video" --> E[polish_r2v_prompt()]

    C --> F{Project/Series PromptConfig}
    D --> F
    E --> F

    F -- "Custom Prompt Exists" --> G[Use Custom Prompt]
    F -- "No Custom Prompt" --> H[Use Default Prompt\n(from llm.py)]

    G --> I[Substitute Placeholders\n({ASSETS}, {DRAFT}, {SLOTS})]
    H --> I

    I --> J[LLMAdapter.chat()]
    J --> K[LLM Provider]
    K --> L[Polished {prompt_cn, prompt_en}]
    L --> M[Frontend Display / Generation Model]
```

Sources: [src/apps/comic_gen/models.py:227-231](), [src/apps/comic_gen/llm.py:124-208](), [frontend/src/components/project/PromptConfigModal.tsx](), [frontend/src/components/series/SeriesPromptConfigModal.tsx](), [frontend/src/store/projectStore.ts:242](), [frontend/src/__tests__/prompt-config.test.ts:11-13](), [frontend/src/__tests__/prompt-config.test.ts:39-45]()

---

# Page: Asset Generation

# Asset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/CharacterWorkbench.tsx
- frontend/src/components/modules/ConsistencyVault.tsx
- frontend/src/components/modules/StoryboardComposer.tsx
- frontend/src/components/project/CreateProjectDialog.tsx
- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/assets.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page documents the `AssetGenerator` class in `src/apps/comic_gen/assets.py`, which is responsible for generating static reference images for all entity types in a project: characters (full body, three-view sheet, headshot, and a unified reference sheet), scenes, and props. It also covers the `cleanup_old_variants` helper and the `ASPECT_RATIO_TO_SIZE` mapping.

For the underlying image model that `AssetGenerator` delegates to, see [Model Catalog](#3.1) and [Provider Adapters](#3.2). For OSS upload and signed URL mechanics, see [OSS Storage Integration](#3.4). For how `AssetGenerator` is invoked from the pipeline and API layer, see [ComicGen Pipeline](#2.2) and [REST API Endpoints](#2.3). For the data models (`ImageAsset`, `ImageVariant`, `AssetUnit`, `Character`, `Scene`, `Prop`) referenced throughout, see [Data Models](#2.1).

---

## Key Entities

| Symbol | Location | Role |
|---|---|---|
| `AssetGenerator` | `assets.py:49` | Orchestrates image generation for all entity types |
| `cleanup_old_variants` | `assets.py:13` | Enforces per-asset variant count limit |
| `ASPECT_RATIO_TO_SIZE` | `assets.py:41-47` | Maps aspect ratio strings to pixel dimensions |
| `MAX_VARIANTS_PER_ASSET` | `models.py:137` | Maximum non-favorited variants retained per asset (10) |
| `WanxImageModel` | `src/models/image.py:37` | Default image generation model used by `AssetGenerator` |
| `MuleRouterImageModel` | `src/models/mulerouter.py:10` | Routes image generation requests to appropriate models (e.g., gpt-image) |
| `OSSImageUploader` | `src/utils/oss_utils.py:80` | Handles upload of generated images to Alibaba Cloud OSS |
| `ImageAsset` | `models.py:139` | Container holding a list of `ImageVariant` objects with a selected ID |
| `ImageVariant` | `models.py:126` | Single generated (or uploaded) image with metadata |
| `AssetUnit` | `models.py:153` | Unified asset container for characters, holding image and video variants |

Sources: [src/apps/comic_gen/assets.py:1-12](), [src/apps/comic_gen/models.py:126-153](), [src/models/image.py:37](), [src/models/mulerouter.py:10](), [src/utils/oss_utils.py:80]()

---

## ASPECT_RATIO_TO_SIZE Mapping

The `ASPECT_RATIO_TO_SIZE` dictionary translates the human-readable aspect ratios stored in `ModelSettings` into the pixel dimension strings required by the image API.

[src/apps/comic_gen/assets.py:41-47]()

| Aspect Ratio Key | Pixel Dimensions | Typical Use |
|---|---|---|
| `"9:16"` | `576*1024` | Portrait |
| `"3:4"` | `768*1024` | Portrait (mild) |
| `"1:1"` | `1024*1024` | Square |
| `"4:3"` | `1024*768` | Landscape (mild) |
| `"16:9"` | `1024*576` | Landscape |

These defaults can be overridden at call time via the `size` parameter on each generation method.

Sources: [src/apps/comic_gen/assets.py:41-47]()

---

## AssetGenerator Initialization

`AssetGenerator.__init__` accepts an optional `config` dictionary with two keys:

- `config['model']` — passed directly to `WanxImageModel` as its configuration
- `config['output_dir']` — local directory for writing generated images (default: `output/assets`)

[src/apps/comic_gen/assets.py:49-52]()

The `WanxImageModel` instance is stored as `self.model`. A `MuleRouterImageModel` is lazily initialized if a `gpt-image` model is requested [src/apps/comic_gen/assets.py:58-63]().

Sources: [src/apps/comic_gen/assets.py:49-63]()

---

## Character Generation

`generate_character` is the most complex generation method. It handles four image types for a character and supports both forward generation (from description) and **reverse generation** (from uploaded reference images).

### Method Signature

```python
generate_character(
    character: Character, generation_type: str = "all", prompt: str = "",
    positive_prompt: str = None, negative_prompt: str = "", batch_size: int = 1,
    model_name: str = None, i2i_model_name: str = None, size: str = None
) -> Character
```

[src/apps/comic_gen/assets.py:65-66]()

### Generation Types

| `generation_type` | Assets Generated |
|---|---|
| `"full_body"` | Full body portrait image (`full_body_asset`) |
| `"three_view"` | Three-view character sheet (`three_view_asset`) |
| `"headshot"` | Close-up portrait (`headshot_asset`) |
| `"reference_sheet"` | Unified character reference sheet (`reference_sheet`) |
| `"all"` | All three legacy types in sequence |

### Unified Reference Sheet Generation Flow (`generation_type="reference_sheet"`)

This is the primary method for character asset generation in the R2V workflow. It generates a single image containing multiple views (front, side, back) of a character.

**Title: Character Reference Sheet Generation Flow**

```mermaid
flowchart TD
    A["generate_character(type=reference_sheet)"] --> B{"prompt provided?"}
    B -- "No" --> C["Build default prompt:\n'Character reference sheet for {name}. {description}. Multiple views: front, side, back. Clean background, studio lighting.'"]
    B -- "Yes" --> D["Use provided prompt"]
    C --> E["Append positive_prompt (style suffix) if present"]
    D --> E
    E --> F["Set effective_size = size or '1024*1024'"]
    F --> G["Loop batch_size times"]
    G --> H["Generate variant_id (UUID)"]
    H --> I["Construct sheet_path: output/assets/characters/{character.id}_refsheet_{variant_id}.png"]
    I --> J["Call _get_model_for(model_name).generate(\n  effective_prompt, sheet_path,\n  negative_prompt, model_name, size=effective_size\n)"]
    J --> K["Create ImageVariant with generated URL (rel_path)"]
    K --> L["Append variant to character.reference_sheet.image_variants"]
    L --> M{"First variant or no selected_image_id?"}
    M -- "Yes" --> N["Set character.reference_sheet.selected_image_id = variant_id\nSet character.image_url = rel_path"]
    N --> O{"OSS configured?"}
    O -- "Yes" --> P["Upload sheet_path to OSS (sub_path='assets/characters')"]
    P --> Q["Update variant.url and character.image_url with OSS object_key"]
    Q --> R["Sleep 1s (if not last in batch)"]
    R --> G
    O -- "No" --> R
    M -- "No" --> O
    G -- "Loop End" --> S{"successful_generations == 0?"}
    S -- "Yes" --> T["Raise RuntimeError"]
    S -- "No" --> U["Set character.status = GenerationStatus.COMPLETED"]
    U --> V["Return character"]
```

Sources: [src/apps/comic_gen/assets.py:79-147]()

### Legacy Character Asset Generation Flow (`generation_type="full_body"`, `"three_view"`, `"headshot"`, `"all"`)

This path is used for the legacy I2V workflow.

**Title: Legacy Character Asset Generation Flow**

```mermaid
flowchart TD
    A["generate_character(type=legacy)"] --> B{"generation_type == 'all'?"}
    B -- "Yes" --> C["Call for full_body, then three_view, then headshot"]
    B -- "No" --> D{"Determine target asset type (full_body, three_view, headshot)"}
    D --> E["Construct base prompt based on character name/description"]
    E --> F{"Is this a reverse generation scenario?\n(e.g., generating full_body from uploaded three_view/headshot)"}
    F -- "Yes" --> G["Resolve reference_image_path from uploaded source"]
    F -- "No" --> H["Resolve reference_image_path from existing full_body_asset (for three_view/headshot)"]
    G --> I["Prepend 'STRICTLY MAINTAIN...' prefix to prompt"]
    H --> I
    I --> J{"reference_image_path exists?"}
    J -- "Yes" --> K["Use i2i_model_name (default: wan2.6-image)"]
    J -- "No" --> L["Use model_name (default: wan2.6-t2i)"]
    K --> M["Call _get_model_for(model_name).generate(\n  prompt, output_path,\n  negative_prompt, model_name, size, reference_image_path\n)"]
    L --> M
    M --> N["Create ImageVariant"]
    N --> O["Append variant to appropriate asset (e.g., character.full_body_asset.variants)"]
    O --> P["Call cleanup_old_variants()"]
    P --> Q{"OSS configured?"}
    Q -- "Yes" --> R["Upload to OSS"]
    Q -- "No" --> S["Store local path"]
    R --> T["Update variant URL with OSS object_key"]
    S --> T
    T --> U["Update legacy image_url field (e.g., character.full_body_image_url)"]
    U --> V["Repeat for batch_size"]
    V --> W["Update character.status and consistency flags"]
    W --> X["Return character"]
```

Sources: [src/apps/comic_gen/assets.py:150-435]()

### Reverse Generation

Reverse generation allows a user who has uploaded a headshot or three-view image to derive the other asset types from it, rather than always requiring a full body first.

**Title: Reverse Generation Reference Priority**

```mermaid
flowchart LR
    subgraph "Full Body target"
        FB_A["Check three_view_asset\nfor is_uploaded_source=True"]
        FB_B["Check headshot_asset\nfor is_uploaded_source=True"]
        FB_A -- "found" --> FB_REF["ref_image_path = uploaded URL"]
        FB_B -- "found (fallback)" --> FB_REF
    end
    subgraph "Three View target"
        TV_A["Check headshot_asset\nfor is_uploaded_source=True"]
        TV_A -- "found" --> TV_REF["uploaded_reference_url = uploaded URL"]
    end
    subgraph "Headshot target"
        HS_A["Check three_view_asset\nfor is_uploaded_source=True"]
        HS_A -- "found" --> HS_REF["uploaded_reference_url = uploaded URL"]
    end
    FB_REF --> MODEL_I2I["Force I2I model\n(wan2.6-image)\n+ consistency prefix in prompt"]
    TV_REF --> MODEL_I2I
    HS_REF --> MODEL_I2I
```

When a reference image is present for full body generation, the model is overridden to `i2i_model_name` (default `wan2.6-image`) and the following prefix is prepended to the prompt:

> `STRICTLY MAINTAIN the SAME character appearance, face, hairstyle, skin tone, and clothing as the reference image.`

[src/apps/comic_gen/assets.py:169-177]()

Sources: [src/apps/comic_gen/assets.py:150-257]()

### Consistency Tracking

After generation:

- `"all"` sets `character.is_consistent = True`
- `"full_body"` alone sets `character.is_consistent = False` (derived assets now lag the master)
- `"three_view"` or `"headshot"` sets `is_consistent = True` only if both derived timestamps are ≥ `full_body_updated_at`

[src/apps/comic_gen/assets.py:430-435]()

Sources: [src/apps/comic_gen/assets.py:430-435]()

---

## Scene Generation

`generate_scene` generates a landscape reference image for a scene environment.

```python
generate_scene(
    scene: Scene, positive_prompt: str = None, negative_prompt: str = "",
    batch_size: int = 1, model_name: str = None, size: str = None
) -> Scene
```

[src/apps/comic_gen/assets.py:446-448]()

- Default `size`: `"1024*576"` (landscape 16:9)
- Prompt template: `"Scene Concept Art: {name}. {description}. High quality, detailed. {positive_prompt}"`
- Output path: `output/assets/scenes/{scene.id}_{uuid}.png`
- OSS sub-path: `assets/scenes`
- Results stored in `scene.image_asset` (`ImageAsset`)

Sources: [src/apps/comic_gen/assets.py:446-506]()

---

## Prop Generation

`generate_prop` generates a square isolated image for a prop object.

```python
generate_prop(
    prop: Prop, positive_prompt: str = None, negative_prompt: str = "",
    batch_size: int = 1, model_name: str = None, size: str = None
) -> Prop
```

[src/apps/comic_gen/assets.py:508-510]()

- Default `size`: `"1024*1024"` (square 1:1)
- Prompt template: `"Prop Design: {name}. {description}. Isolated on white background, high quality, detailed. {positive_prompt}"`
- Output path: `output/assets/props/{prop.id}_{uuid}.png`
- OSS sub-path: `assets/props`
- Results stored in `prop.image_asset` (`ImageAsset`)

Sources: [src/apps/comic_gen/assets.py:508-568]()

---

## Prompt Construction

All generation methods follow the same pattern for prompt construction:

**Title: Prompt Assembly Pattern**

```mermaid
flowchart LR
    A["Entity description fields\n(name, description, etc.)"] --> B["base_prompt\n(constructed from entity data)"]
    C["positive_prompt\n(style suffix from ArtDirection)"] --> D["generation_prompt\n= base_prompt + style_suffix\n(only if not already present)"]
    B --> D
    D --> E["ImageGenModel.generate()"]
    F["negative_prompt"] --> E
```

The key design principle: the **base prompt** (without style) is constructed from the entity's descriptive fields, while the **generation prompt** passed to the model includes the style suffix appended.

[src/apps/comic_gen/assets.py:77-82]()

Default style suffix (when `positive_prompt` is `None`):
```
cinematic lighting, movie still, 8k, highly detailed, realistic
```

Sources: [src/apps/comic_gen/assets.py:61-82](), [src/apps/comic_gen/assets.py:449-457](), [src/apps/comic_gen/assets.py:511-519]()

---

## Batch Generation

All generation methods accept a `batch_size` parameter. Each batch iteration:

1. Generates a unique `variant_id = str(uuid.uuid4())`
2. Writes the image to a UUID-suffixed filename
3. Creates an `ImageVariant` and prepends it to the asset's `variants` list (e.g., `character.reference_sheet.image_variants`)
4. Calls `cleanup_old_variants` after each insert (for `ImageAsset` types)
5. Auto-selects the new variant as `selected_id` if `batch_size == 1` or if no variant is currently selected
6. Sleeps 1 second between API calls to avoid rate limiting (for character reference sheet generation)

If all variants in a batch fail, a `RuntimeError` is raised. Partial failures (some variants succeed) are tolerated — the method logs the error and continues to the next iteration.

[src/apps/comic_gen/assets.py:88-147](), [src/apps/comic_gen/assets.py:150-209](), [src/apps/comic_gen/assets.py:459-498](), [src/apps/comic_gen/assets.py:521-560]()

Sources: [src/apps/comic_gen/assets.py:88-147](), [src/apps/comic_gen/assets.py:150-209](), [src/apps/comic_gen/assets.py:459-498](), [src/apps/comic_gen/assets.py:521-560]()

---

## ImageVariant Lifecycle

**Title: ImageVariant Lifecycle within ImageAsset**

```mermaid
stateDiagram-v2
    [*] --> "Created": "uuid generated"
    "Created" --> "Stored locally": "model.generate() writes PNG"
    "Stored locally" --> "Prepended to variants[]": "ImageVariant(id, url, prompt_used)"
    "Prepended to variants[]" --> "cleanup_old_variants()": "enforce MAX_VARIANTS_PER_ASSET"
    "cleanup_old_variants()" --> "Selected": "auto-select if first or batch_size==1"
    "Selected" --> "Uploaded to OSS": "OSSImageUploader.upload_file()"
    "Uploaded to OSS" --> "variant.url = object_key": "OSS Object Key stored"
    "variant.url = object_key" --> "Signed on read": "sign_oss_urls_in_data() at API response time"
    "Prepended to variants[]" --> "Favorited": "user marks is_favorited=True"
    "Favorited" --> "Protected": "excluded from cleanup"
```

The `url` field in `ImageVariant` transitions from a local relative path (e.g., `assets/characters/char_001_refsheet_{uuid}.png`) to an OSS Object Key (e.g., `lumenx/proj_123/assets/characters/char_001_refsheet_{uuid}.png`) if OSS is configured.

Sources: [src/apps/comic_gen/models.py:126-135](), [src/apps/comic_gen/assets.py:108-133]()

---

## cleanup_old_variants

[src/apps/comic_gen/assets.py:13-38]()

`cleanup_old_variants(image_asset: ImageAsset)` enforces the `MAX_VARIANTS_PER_ASSET` (10) limit on non-favorited variants within a single `ImageAsset`.

**Algorithm:**

1. Partition `variants` into `favorited` and `non_favorited`
2. Sort `non_favorited` by `created_at` ascending (oldest first)
3. If `len(non_favorited) > MAX_VARIANTS_PER_ASSET`, slice off and discard the oldest `(len - MAX)` entries
4. Rebuild `image_asset.variants = favorited + non_favorited_reversed` (favorited first, then newest non-favorited first)

**Key behaviors:**

- `is_favorited = True` variants are **never removed** regardless of count
- Oldest unfavorited variants are dropped first
- The caller is responsible for calling this after each new variant is inserted

Sources: [src/apps/comic_gen/assets.py:13-38](), [src/apps/comic_gen/models.py:137]()

---

## OSS Upload

After each successful image generation, `AssetGenerator` attempts an OSS upload inside a `try/except` block so that a failed upload does not abort the generation itself.

**Title: OSS Upload Decision per Generated Variant**

```mermaid
flowchart TD
    A["Image written to local path"] --> B["OSSImageUploader()"]
    B --> C{"uploader.is_configured?"}
    C -- "Yes" --> D["upload_file(local_path, sub_path=...)"]
    D --> E{"upload success?"}
    E -- "Yes (object_key)" --> F["variant.url = object_key"]
    F --> G["Sync legacy URL field\n(e.g. character.image_url)"]
    C -- "No" --> H["variant.url = relative local path"]
    E -- "No" --> H
```

The sub-path used by `upload_file` determines the OSS folder:

| Entity Type | `sub_path` |
|---|---|
| Characters | `assets/characters` |
| Scenes | `assets/scenes` |
| Props | `assets/props` |

The stored Object Key is later converted to a signed URL by `sign_oss_urls_in_data` when the API response is built [src/apps/comic_gen/api.py:159-161](). See [OSS Storage Integration](#3.4) for full details.

Sources: [src/apps/comic_gen/assets.py:123-133](), [src/apps/comic_gen/assets.py:187-199](), [src/apps/comic_gen/assets.py:486-498](), [src/apps/comic_gen/assets.py:548-560](), [src/apps/comic_gen/api.py:159-161]()

---

## Full Generation Flow Summary

**Title: AssetGenerator Public Method Surface and Delegation**

```mermaid
flowchart TD
    subgraph "AssetGenerator (assets.py)"
        GC["generate_character()\ntype: full_body / three_view / headshot / reference_sheet / all"]
        GS["generate_scene()"]
        GP["generate_prop()"]
        CUV["cleanup_old_variants()"]
        GM["_get_model_for(model_name)"]
    end
    subgraph "Image Generation Models"
        WM["WanxImageModel (src/models/image.py)"]
        MRM["MuleRouterImageModel (src/models/mulerouter.py)"]
        T2I["_generate_wan26_http()\n(wan2.6-t2i)"]
        I2I["_generate_wan26_image_http()\n(wan2.6-image, async poll)"]
        SDK["_generate_sdk()\n(wan2.5-i2i-preview)"]
        GPTI["_generate_gpt_image()\n(gpt-image)"]
        DL["_download_image()"]
    end
    subgraph "OSSImageUploader (src/utils/oss_utils.py)"
        UPL["upload_file(local_path, sub_path)"]
        SIGN["sign_url_for_api()"]
    end

    GC --> GM
    GS --> GM
    GP --> GM

    GM --> WM
    GM --> MRM

    WM --> T2I
    WM --> I2I
    WM --> SDK
    MRM --> GPTI

    T2I --> DL
    I2I --> DL
    SDK --> DL

    GC --> CUV
    GC --> UPL
    GS --> UPL
    GP --> UPL

    WM --> UPL
    MRM --> UPL

    I2I --> SIGN
    SDK --> SIGN
    GPTI --> SIGN
```

Sources: [src/apps/comic_gen/assets.py:49-568](), [src/models/image.py:37-482](), [src/models/mulerouter.py:10-100](), [src/utils/oss_utils.py:80-272]()

---

# Page: Storyboard, Video and Export

# Storyboard, Video and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/lib/api.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/apps/comic_gen/storyboard.py
- tests/test_ffmpeg_path_safety.py

</details>



This page documents the backend components responsible for generating storyboard frames, creating and managing video generation tasks (Text-to-Video, Image-to-Video, Reference-to-Video), and finally exporting the assembled video with options like clip merging, subtitle burning, and format/resolution control using FFmpeg.

---

## Storyboard Generation

The `StoryboardGenerator` class in `src/apps/comic_gen/storyboard.py` is responsible for rendering individual storyboard frames. It is initialized by `ComicGenPipeline.__init__` [src/apps/comic_gen/pipeline.py:77]().

**Initialization**

```python
class StoryboardGenerator:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.model = WanxImageModel(self.config.get('model', {}))
        self.output_dir = self.config.get('output_dir', 'output/storyboard')
```

The `StoryboardGenerator` uses a `WanxImageModel` [src/apps/comic_gen/storyboard.py:14]() for image generation and stores outputs in `output/storyboard` [src/apps/comic_gen/storyboard.py:15]().

**`generate_storyboard` Method**

The `generate_storyboard` method iterates through all `StoryboardFrame` objects within a `Script` and calls `generate_frame` for each one [src/apps/comic_gen/storyboard.py:17-39](). It accepts resolved lists of `Character` and `Scene` objects, which can come from the episode, series, or global asset library [src/apps/comic_gen/storyboard.py:23-24](). Frames that are already `COMPLETED` are skipped [src/apps/comic_gen/storyboard.py:33-35]().

**`generate_frame` Method**

This method is the core of storyboard frame rendering [src/apps/comic_gen/storyboard.py:42-130]().

1.  **Status Update**: Sets the `frame.status` to `PROCESSING` [src/apps/comic_gen/storyboard.py:43]().
2.  **Size**: Uses a default size of `"1024*576"` for storyboard frames, but can be overridden [src/apps/comic_gen/storyboard.py:46]().
3.  **Reference Image Collection**:
    *   Prioritizes `ref_image_paths` or `ref_image_path` provided directly by the frontend [src/apps/comic_gen/storyboard.py:58-65]().
    *   If no explicit references are provided, it auto-collects reference images from associated `Character` and `Scene` objects [src/apps/comic_gen/storyboard.py:67-130]().
        *   For characters, it prioritizes `three_view_asset`, then `full_body_asset`, then `headshot_asset`, falling back to legacy `_image_url` fields [src/apps/comic_gen/storyboard.py:76-99]().
        *   For scenes, it uses `scene.image_asset` or `scene.image_url` [src/apps/comic_gen/storyboard.py:114-122]().
        *   It handles both OSS object keys and local file paths, converting local paths to absolute paths [src/apps/comic_gen/storyboard.py:104-111, src/apps/comic_gen/storyboard.py:125-130]().
4.  **Prompt Construction**: A rich prompt is constructed using the frame's `action_description`, `camera_movement`, `shot_size`, `camera_angle`, and `lighting` details, along with character and scene descriptions [src/apps/comic_gen/storyboard.py:132-144]().
5.  **LLM Polish**: If `frame.polish_prompt_cn` is provided, the prompt is sent to the LLM for polishing using `ScriptProcessor.polish_storyboard_prompt` [src/apps/comic_gen/storyboard.py:146-150](). The default prompt for this is `DEFAULT_STORYBOARD_POLISH_PROMPT` [src/apps/comic_gen/llm.py:124-162]().
6.  **Image Generation**: The `WanxImageModel` is called with the polished prompt, reference images, and other parameters [src/apps/comic_gen/storyboard.py:152-164]().
7.  **Result Handling**: The generated image URL is stored in `frame.rendered_image_url`, and a new `ImageVariant` is added to `frame.rendered_image_asset` [src/apps/comic_gen/storyboard.py:166-177](). The frame status is updated to `COMPLETED` or `FAILED` [src/apps/comic_gen/storyboard.py:178-182]().

**Storyboard Generation Flow**

```mermaid
graph TD
    A[ComicGenPipeline.generate_storyboard] --> B{For each StoryboardFrame in Script}
    B --> C{Is frame.status COMPLETED?}
    C -- Yes --> B
    C -- No --> D[StoryboardGenerator.generate_frame]
    D --> E[Set frame.status = PROCESSING]
    E --> F{Collect Reference Images}
    F -- Frontend provided refs --> G[Use provided ref_image_paths]
    F -- No provided refs --> H[Auto-collect from Character.three_view_asset/full_body_asset/headshot_asset and Scene.image_asset]
    G & H --> I[Construct rich prompt from frame details, character/scene descriptions]
    I --> J{Is frame.polish_prompt_cn present?}
    J -- Yes --> K[ScriptProcessor.polish_storyboard_prompt (using DEFAULT_STORYBOARD_POLISH_PROMPT)]
    J -- No --> L[Use raw prompt]
    K & L --> M[WanxImageModel.generate_image]
    M --> N{Image Generation Result}
    N -- Success --> O[Update frame.rendered_image_url and frame.rendered_image_asset, set status = COMPLETED]
    N -- Failure --> P[Set status = FAILED, log error]
    O & P --> B
    B -- All frames processed --> Q[Return updated Script]
```

Sources: [src/apps/comic_gen/storyboard.py:11-182](), [src/apps/comic_gen/pipeline.py:77](), [src/apps/comic_gen/llm.py:124-162]()

---

## Video Generation

The `VideoGenerator` class in `src/apps/comic_gen/video.py` handles the creation and polling of video generation tasks. It is initialized by `ComicGenPipeline.__init__` [src/apps/comic_gen/pipeline.py:78]().

**Initialization**

```python
class VideoGenerator:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.output_dir = self.config.get('output_dir', 'output/video')
        self.kling_model = None # Lazily initialized
        self.vidu_model = None # Lazily initialized
        self.mulerouter_video_model = None # Lazily initialized
```

The `VideoGenerator` lazily initializes various video models (Kling, Vidu, Mulerouter) based on configuration [src/apps/comic_gen/video.py:14-17]().

**`create_video_task` Method**

This method creates a new video generation task [src/apps/comic_gen/video.py:20-129]().

1.  **Model Resolution**: It resolves the appropriate video model (`kling`, `vidu`, or `mulerouter`) based on the `model_name` and `generation_mode` (e.g., `i2v`, `r2v`, `t2v`) [src/apps/comic_gen/video.py:24-44]().
2.  **Prompt Polish**: If `polish_prompt_cn` is provided, the prompt is polished using `ScriptProcessor.polish_video_prompt` (for I2V/T2V) or `ScriptProcessor.polish_r2v_prompt` (for R2V) [src/apps/comic_gen/video.py:46-60](). The default prompts are `DEFAULT_VIDEO_POLISH_PROMPT` and `DEFAULT_R2V_POLISH_PROMPT` respectively [src/apps/comic_gen/llm.py:164-208]().
3.  **Reference Handling**:
    *   For I2V, it uses `image_url` as the source image [src/apps/comic_gen/video.py:64]().
    *   For R2V, it uses `reference_video_urls` and `reference_image_urls` [src/apps/comic_gen/video.py:65-66]().
4.  **Task Submission**: The task is submitted to the resolved video model's `generate_video` method [src/apps/comic_gen/video.py:68-109]().
5.  **Task Object Creation**: A `VideoTask` object is created with `pending` status and returned [src/apps/comic_gen/video.py:111-129]().

**`poll_video_task` Method**

This method polls the status of an existing video generation task [src/apps/comic_gen/video.py:132-150]().

1.  **Model Resolution**: Similar to `create_video_task`, it resolves the correct video model [src/apps/comic_gen/video.py:135-144]().
2.  **Polling**: It calls the model's `poll_video_task` method with the `provider_task_id` [src/apps/comic_gen/video.py:146-147]().
3.  **Status Update**: Based on the polling result, it updates the `VideoTask` status to `COMPLETED`, `FAILED`, or `PROCESSING`, and populates `video_url`, `duration`, `error`, and provider-specific IDs [src/apps/comic_gen/video.py:149-150]().

**Video Generation Task Flow**

```mermaid
graph TD
    A[ComicGenPipeline.create_video_task] --> B[VideoGenerator.create_video_task]
    B --> C{Resolve Video Model (Kling/Vidu/Mulerouter)}
    C --> D{Polish Prompt (I2V/T2V or R2V)}
    D --> E[Prepare References (image_url for I2V, video/image_urls for R2V)]
    E --> F[Call Model.generate_video]
    F --> G[Create VideoTask object (status: PENDING)]
    G --> H[Return VideoTask]

    I[ComicGenPipeline.poll_video_task] --> J[VideoGenerator.poll_video_task]
    J --> K{Resolve Video Model}
    K --> L[Call Model.poll_video_task with provider_task_id]
    L --> M{Polling Result}
    M -- Completed --> N[Update VideoTask: status=COMPLETED, video_url, duration]
    M -- Failed --> O[Update VideoTask: status=FAILED, error]
    M -- Processing --> P[Update VideoTask: status=PROCESSING]
    N & O & P --> Q[Return updated VideoTask]
```

Sources: [src/apps/comic_gen/video.py:11-150](), [src/apps/comic_gen/pipeline.py:78](), [src/apps/comic_gen/llm.py:164-208]()

---

## Export Management

The `ExportManager` class in `src/apps/comic_gen/export.py` is responsible for the final video export process. It is initialized by `ComicGenPipeline.__init__` [src/apps/comic_gen/pipeline.py:80]().

**Initialization**

```python
class ExportManager:
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.output_dir = self.config.get('output_dir', 'output/export')
        os.makedirs(self.output_dir, exist_ok=True)
```

The `ExportManager` stores outputs in `output/export` [src/apps/comic_gen/export.py:13-14]().

**`render_project` Method**

This method orchestrates the full export process [src/apps/comic_gen/export.py:16-51]().

1.  **Input**: Takes a `Script` object and `options` (resolution, format, subtitles).
2.  **Video Stitching**: Calls `_stitch_video` to merge individual video clips into a single video [src/apps/comic_gen/export.py:29]().
3.  **Audio Mixing**: Calls `_mix_audio` to combine dialogue, SFX, and BGM [src/apps/comic_gen/export.py:32]().
4.  **Subtitle Burning**: Calls `_add_subtitles` to burn subtitles into the video if requested [src/apps/comic_gen/export.py:35]().
5.  **Output**: Returns the path to the final exported video [src/apps/comic_gen/export.py:49]().

**FFmpeg Integration**

The `ExportManager` uses FFmpeg for all video processing tasks. The `_stitch_video`, `_mix_audio`, and `_add_subtitles` methods are private helpers that encapsulate FFmpeg commands.

*   **`_stitch_video`**: Merges video clips from `StoryboardFrame`s. It creates a temporary concat list file and uses `ffmpeg -f concat` to combine them [src/apps/comic_gen/export.py:53-55]().
*   **`_mix_audio`**: Combines multiple audio tracks (dialogue, background music, sound effects) using FFmpeg's audio filtergraph capabilities [src/apps/comic_gen/export.py:57-59]().
*   **`_add_subtitles`**: Burns subtitles into the video using FFmpeg's `subtitles` filter. It can handle various subtitle formats [src/apps/comic_gen/export.py:61-63]().

**Export Process Flow**

```mermaid
graph TD
    A[ComicGenPipeline.export_project] --> B[ExportManager.render_project]
    B --> C[Get FFmpeg path]
    C --> D[Collect video clips from StoryboardFrames]
    D --> E[ExportManager._stitch_video (FFmpeg concat)]
    E --> F[Collect audio tracks (dialogue, SFX, BGM)]
    F --> G[ExportManager._mix_audio (FFmpeg audio filtergraph)]
    G --> H{Subtitle burning requested?}
    H -- Yes --> I[ExportManager._add_subtitles (FFmpeg subtitles filter)]
    H -- No --> J[Final Video Output]
    I & J --> K[Return path to final exported video]
```

Sources: [src/apps/comic_gen/export.py:11-63](), [src/apps/comic_gen/pipeline.py:80]()

---

## Path Safety and FFmpeg

The `ComicGenPipeline` and `ExportManager` employ robust path validation to prevent path traversal vulnerabilities when interacting with FFmpeg subprocess calls. The `_safe_resolve_path` utility function [src/apps/comic_gen/pipeline.py:38-49]() ensures that any path used in an FFmpeg command remains strictly within the designated output directories.

This is critical because FFmpeg commands often take file paths as arguments, and without proper validation, a malicious input could lead to arbitrary file access or execution. The `_safe_resolve_path` function checks that the resolved absolute path starts with the base directory, preventing `../` or absolute path attacks [src/apps/comic_gen/pipeline.py:45-47]().

Tests for this path safety are located in `tests/test_ffmpeg_path_safety.py` [tests/test_ffmpeg_path_safety.py:1-159]().

**Path Safety Mechanism**

```mermaid
graph TD
    A[User Input Path (e.g., video_url)] --> B[Call _safe_resolve_path(base_dir, input_path)]
    B --> C{Is resolved path within base_dir?}
    C -- Yes --> D[Use safe_resolved_path in FFmpeg command]
    C -- No --> E[Raise ValueError (Path Traversal Attempt)]
```

Sources: [src/apps/comic_gen/pipeline.py:38-49](), [tests/test_ffmpeg_path_safety.py:1-159]()

---

# Page: Audio and Voice

# Audio and Voice

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ArtDirection.tsx
- frontend/src/components/modules/Cast.tsx
- frontend/src/components/modules/cast/VoiceCloneModal.tsx
- frontend/src/components/modules/cast/VoiceDesignModal.tsx
- frontend/src/components/modules/cast/VoicePickerModal.tsx
- src/apps/comic_gen/audio.py
- src/audio/tts.py

</details>



This page documents the audio generation subsystem: the `AudioGenerator` class, the `TTSProcessor` TTS backend, and the `AudioExtractor` utility. It covers how dialogue audio, sound effects, and background music are generated and attached to `StoryboardFrame` objects, as well as voice binding, cloning, and design.

For how the `ComicGenPipeline` calls `AudioGenerator`, see [ComicGen Pipeline](). For the API endpoints that trigger audio generation, see [REST API Endpoints](). For the frontend Voice Acting Studio that drives per-character voice binding and bulk generation, see [Cast and Consistency Vault](). For how audio is merged into the final video export, see [Storyboard, Video and Export]().

---

## System Overview

The audio subsystem produces three kinds of audio assets per storyboard frame:

| Audio Type | Field on `StoryboardFrame` | Production Method |
|---|---|---|
| Dialogue (TTS) | `audio_url` | `AudioGenerator.generate_dialogue()` → `TTSProcessor.synthesize()` |
| Sound Effects (SFX) | `sfx_url` | `AudioGenerator.generate_sfx()` / `generate_sfx_from_video()` |
| Background Music (BGM) | `bgm_url` | `AudioGenerator.generate_bgm()` |

All paths stored on frames are relative to the `output/` directory, enabling them to be served as static files by the FastAPI application.

**Module layout:**

| File | Class | Role |
|---|---|---|
| `src/apps/comic_gen/audio.py` | `AudioGenerator` | Orchestrates all audio tasks per frame |
| `src/audio/tts.py` | `TTSProcessor` | Calls DashScope CosyVoice/Qwen3-TTS API for speech synthesis |
| `src/utils/audio_extractor.py` | `AudioExtractor` | Extracts audio tracks from video files via FFmpeg |

Sources: [src/apps/comic_gen/audio.py:1-10](), [src/audio/tts.py:1-12](), [src/utils/audio_extractor.py:1-11]()

---

## AudioGenerator

`AudioGenerator` is the central class for audio production. It is instantiated by `ComicGenPipeline` and acts as the coordinator between the frame data model, the TTS backend, and mock/stub implementations for SFX and BGM.

**Audio generation data flow:**

```mermaid
flowchart TD
    API["REST API\n(api.py)"] --> AG["AudioGenerator\n(audio.py)"]
    AG --> GD["generate_dialogue()"]
    AG --> GSFX["generate_sfx()"]
    AG --> GBGM["generate_bgm()"]
    AG --> GSFXV["generate_sfx_from_video()"]

    GD --> CHK{"tts != None\nand character.voice_id?"}
    CHK -- "Yes" --> RGD["_real_generate_dialogue()\n→ TTSProcessor.synthesize()"]
    CHK -- "No" --> MGD["_mock_generate_dialogue()\n→ writes dummy bytes"]

    RGD --> F1["frame.audio_url = rel_path"]
    MGD --> F1

    GSFX --> F2["frame.sfx_url = rel_path\n(mock stub)"]
    GBGM --> F3["frame.bgm_url = rel_path\n(mock stub)"]
    GSFXV --> F2
```

Sources: [src/apps/comic_gen/audio.py:1-273]()

### Initialization

`AudioGenerator.__init__` accepts an optional `config` dict. The key configuration value is `output_dir`, which defaults to `output/audio`.

[src/apps/comic_gen/audio.py:77-80]()

`TTSProcessor` is initialized here. If initialization fails (e.g., missing API key), the instance falls back to mock mode: `self.tts = None`.

[src/apps/comic_gen/audio.py:82-88]()

### Voice Listing

`get_available_voices()` returns a list of `{"id", "name", "gender", "model", "family", "supports_instruction", "dialect", "lang_primary", "origin"}` dicts. When a real `TTSProcessor` is available, it delegates to `TTSProcessor.list_voices()` and wraps the result, adding metadata for frontend filtering. When in mock mode, it returns a hardcoded fallback list of four voices.

[src/apps/comic_gen/audio.py:89-121]()

### Dialogue Generation

`generate_dialogue(frame, character, speed, pitch, volume, instructions, model_override, family_override)` is the main entry point for TTS.

**Processing steps:**

1. Retrieves the effective dialogue text using `_effective_dialogue_text()` which prefers `frame.dialogue_structured.line` and falls back to `frame.dialogue`.
2. Returns early if the text is empty.
3. Sets `frame.status = GenerationStatus.PROCESSING`.
4. Retrieves effective instructions using `_effective_instructions()`, which prefers `frame.dialogue_instructions` and lazy-builds from `frame.dialogue_structured` if missing.
5. If `self.tts` is not available, sets `frame.status = GenerationStatus.FAILED` and `frame.audio_error`.
6. Calls `self.tts.synthesize()` with the text, voice ID (from `character.voice_id` or `frame.dialogue_voice_id`), instructions, and other parameters.
7. Stores the returned `audio_url` on the frame.
8. Computes and stores a hash of the dialogue text, voice ID, and instructions (`dialogue_text_hash`) for staleness detection.
9. Sets `frame.status = GenerationStatus.COMPLETED`.
10. Handles exceptions by setting `frame.status = GenerationStatus.FAILED` and `frame.audio_error`.

[src/apps/comic_gen/audio.py:123-189]()

**Dialogue Staleness Detection:**

The `dialogue_audio_is_stale(frame, character)` function checks if an existing `frame.audio_url` is outdated. It compares a hash of the current dialogue text, voice ID, and instructions with the `frame.dialogue_text_hash` stored when the audio was generated. If `frame.audio_url` exists but `dialogue_text_hash` does not, it's considered stale (legacy frame).

[src/apps/comic_gen/audio.py:63-75]()

### Sound Effects (SFX)

`generate_sfx(frame)` is currently a stub. It writes dummy bytes to `output/audio/sfx/{frame.id}.mp3` and sets `frame.sfx_url`.

`generate_sfx_from_video(frame)` is a Video-to-Audio stub that checks for the presence of `frame.video_url` before writing a dummy file to `output/audio/sfx/{frame.id}_v2a.mp3`.

Both methods are marked with a `TODO` for integration with an actual SFX model (noted as MMAudio in comments).

[src/apps/comic_gen/audio.py:191-240]()

### Background Music (BGM)

`generate_bgm(frame)` is a stub that sleeps 1 second, writes dummy bytes to `output/audio/bgm/{frame.id}.mp3`, and sets `frame.bgm_url`.

[src/apps/comic_gen/audio.py:242-255]()

**BGM Presets:**

`BGM_PRESETS` is a list of dictionaries defining stable IDs, human-readable labels, mood tags, and relative URLs for background music. `get_bgm_presets()` returns this list for UI display.

[src/apps/comic_gen/audio.py:19-38]()

---

## TTSProcessor

`TTSProcessor` wraps the DashScope `SpeechSynthesizer` (models `cosyvoice-v2`, `cosyvoice-v3-flash`, `cosyvoice-v3-plus`, `qwen3-tts-flash`, `qwen3-tts-instruct-flash`) from the `dashscope.audio.tts_v2` package.

### Available Voices

The `VOICES` class-level dict maps short voice IDs to the DashScope model identifiers and includes additional metadata like `name`, `gender`, `model`, `family`, `supports_instruction`, `dialect`, and `lang_primary`. This expanded metadata is used by the frontend for filtering and grouping voices.

The `VOICES` dictionary includes:
- `cosyvoice-v2` voices (e.g., `longxiaochun_v2`, `longcheng_v2`).
- `cosyvoice-v3` voices (e.g., `longanyang`, `longanhuan`).
- `qwen3-tts` voices (e.g., `Cherry`, `Serena`, `Ethan`), which support instructions.

[src/audio/tts.py:18-74]()

### Initialization

`TTSProcessor.__init__` accepts optional `api_key`, `model`, and `voice` parameters. If no API key is provided, it reads from the `DASHSCOPE_API_KEY` environment variable and sets `dashscope.api_key` globally. It also initializes a cache for voice preview audio.

[src/audio/tts.py:105-124]()

### Speech Synthesis

`synthesize(text, output_path, voice_id, instructions, speed, pitch, volume, model_override, family_override)` performs the following:

1. Resolves the actual model and voice ID based on `voice_id`, `model_override`, and `family_override`.
2. Constructs `input_params` including `text`, `voice`, `model`, `speed`, `pitch`, `volume`, and `instructions`.
3. Creates a `SpeechSynthesizer` instance.
4. Calls `synthesizer.call(text, voice=voice_id, model=model, speed=speed, pitch=pitch, volume=volume, instructions=instructions)` to get raw audio bytes.
5. Retrieves `request_id` and `first_package_delay` from the synthesizer for logging.
6. Writes the audio bytes to `output_path`.
7. Returns `(output_path, first_package_delay, request_id)`.

[src/audio/tts.py:126-199]()

**Synthesis call flow:**

```mermaid
sequenceDiagram
    participant AG as "AudioGenerator"
    participant TTS as "TTSProcessor"
    participant SS as "SpeechSynthesizer\n(dashscope)"
    participant FS as "Filesystem"

    AG->>TTS: "synthesize(text, output_path, voice_id, ...)"
    TTS->>SS: "SpeechSynthesizer(model, voice_id, ...)"
    TTS->>SS: "synthesizer.call(text, voice=voice_id, ...)"
    SS-->>TTS: "audio_data (bytes)"
    TTS->>FS: "write audio_data to output_path"
    TTS-->>AG: "(output_path, first_package_delay, request_id)"
```

Sources: [src/audio/tts.py:126-199]()

### Voice Listing

`TTSProcessor.list_voices()` is a static method that returns the `VOICES` dict directly. `AudioGenerator.get_available_voices()` calls this when `self.tts` is not `None`.

[src/audio/tts.py:76-79]()

### Voice Cloning

`clone_voice(series_id, audio_url, label)`:
1. Downloads the audio file from `audio_url`.
2. Calls `dashscope.audio.tts_v2.VoiceClone.call()` to clone the voice.
3. Stores the cloned voice metadata in the database.
4. Returns the `CustomVoice` object.

[src/audio/tts.py:201-240]()

### Voice Design

`design_voice_preview(voice_prompt, preview_text)`:
1. Calls `dashscope.audio.tts_v2.VoiceDesign.call()` to generate a temporary voice based on `voice_prompt`.
2. Synthesizes `preview_text` using this temporary voice.
3. Returns the temporary `voice_id` and the URL of the preview audio.

[src/audio/tts.py:242-276]()

`design_voice_accept(series_id, voice_id, voice_prompt, label)`:
1. Calls `dashscope.audio.tts_v2.VoiceDesign.accept()` to persist the temporary voice.
2. Stores the designed voice metadata in the database.
3. Returns the `CustomVoice` object.

[src/audio/tts.py:278-309]()

### Voice Preview Caching

`preview_voice(voice_id, text)`:
1. Generates an MD5 hash of the `voice_id` and `text` to use as a cache key.
2. If a cached audio URL exists, returns it.
3. Otherwise, synthesizes the `text` using the `voice_id`.
4. Caches the generated audio URL and returns it.

[src/audio/tts.py:311-368]()

---

## Voice Binding, Cloning, and Design (Frontend)

The frontend provides comprehensive UI for managing character voices.

### VoicePickerModal

The `VoicePickerModal` component [frontend/src/components/modules/cast/VoicePickerModal.tsx:38-67]() is used to select and manage voices for characters. It features a tabbed layout:
- **系统音色 (System Voices):** Displays a curated list of system voices, grouped by family (CosyVoice, Qwen3) and dialect/language. It also includes a "Recommended" section based on character gender.
- **我的复刻 (My Clones):** (Placeholder, implemented by `VoiceCloneModal`) Allows users to clone voices from audio samples.
- **我的设计 (My Designs):** (Placeholder, implemented by `VoiceDesignModal`) Allows users to design voices from text prompts.

Each voice card in the modal displays the voice name, gender, and dialect/language tag, along with an inline play button to preview the voice.

```mermaid
graph TD
    A[VoicePickerModal] --> B{Tab Selection}
    B -- "System Voices" --> C[SystemVoiceList]
    C --> C1[Recommended Voices]
    C --> C2[CosyVoice Group]
    C --> C3[Qwen3 Standard Group]
    C --> C4[Dialect/International Group]
    B -- "My Clones" --> D[VoiceCloneModal]
    B -- "My Designs" --> E[VoiceDesignModal]

    C1 --> F[VoiceCard]
    C2 --> F
    C3 --> F
    C4 --> F
    F --> G[Play Button]
    G --> H[api.previewVoice()]
    H --> I[Audio Playback]
    F --> J[Select Voice]
    J --> K[onApply(voiceId, voiceName)]
```

Sources: [frontend/src/components/modules/cast/VoicePickerModal.tsx:1-653]()

### VoiceCloneModal

The `VoiceCloneModal` component [frontend/src/components/modules/cast/VoiceCloneModal.tsx:32-40]() allows users to clone a voice from an audio sample.

**Workflow:**
1. **File Upload:** Users can drag and drop an audio file or select one from their system. Supported formats include MP3, WAV, and M4A, with a maximum size of 10MB.
2. **Labeling:** Users provide a label for the cloned voice.
3. **Cloning:** The audio file is uploaded to the backend, which then calls the `api.cloneVoice()` endpoint.
4. **Completion:** Upon successful cloning, the new custom voice is added to the "My Clones" tab in the `VoicePickerModal`.

Sources: [frontend/src/components/modules/cast/VoiceCloneModal.tsx:1-302]()

### VoiceDesignModal

The `VoiceDesignModal` component [frontend/src/components/modules/cast/VoiceDesignModal.tsx:30-37]() enables users to design a new voice using a text prompt.

**Workflow:**
1. **Character Context:** Displays the character's name and description as read-only context.
2. **Voice Prompt:** Users enter a text description (voice prompt) for the desired voice. An "AI Translate" button can generate a voice prompt from the character description.
3. **Preview Text:** Users can provide custom text for previewing the designed voice.
4. **Preview Generation:** Clicking "Preview" sends the voice prompt and preview text to `api.designVoicePreview()`, which generates a temporary voice and synthesizes the preview audio.
5. **Playback:** The preview audio can be played directly within the modal.
6. **Labeling:** Users provide a label for the designed voice.
7. **Acceptance:** Clicking "Accept" calls `api.designVoiceAccept()` to persist the temporary voice.
8. **Completion:** The new custom voice is added to the "My Designs" tab in the `VoicePickerModal`.

Sources: [frontend/src/components/modules/cast/VoiceDesignModal.tsx:1-388]()

---

## AudioExtractor

`AudioExtractor` in `src/utils/audio_extractor.py` is a utility class (all static methods) for extracting audio tracks from video files. It is used independently from `AudioGenerator`, typically as a post-processing utility.

### FFmpeg Dependency

All methods rely on FFmpeg, resolved via `get_ffmpeg_path()` from `src/utils/system_check`. This function handles both packaged (PyInstaller `bin/ffmpeg`) and system-installed FFmpeg.

`check_ffmpeg()` runs `ffmpeg -version` and returns `True` if it exits cleanly.

[src/utils/audio_extractor.py:17-31]()

### Single File Extraction

`extract_audio(video_path, output_path, audio_format, audio_bitrate)`:

- `audio_format` defaults to `mp3`; `audio_bitrate` defaults to `192k`.
- If `output_path` is `None`, the output is placed in the same directory as the input video, using the video's filename stem.
- Builds and runs this FFmpeg command:

```
ffmpeg -i <video_path> -vn -acodec libmp3lame -ab <audio_bitrate> -y <output_path>
```

For non-MP3 formats, the codec is set to `copy` instead of `libmp3lame`.

[src/utils/audio_extractor.py:33-98]()

### Batch Extraction

`batch_extract(video_paths, audio_format, audio_bitrate)` iterates over a list of video paths and calls `extract_audio()` for each one, collecting results as a list of dicts with keys `video`, `audio`, `status`, and optionally `error`.

[src/utils/audio_extractor.py:100-142]()

---

## Frame Audio Attachment and Serving

**Per-frame audio fields** on `StoryboardFrame`:

| Field | Set By | Path Pattern |
|---|---|---|
| `audio_url` | `generate_dialogue()` | `dialogue/{frame.id}.mp3` |
| `sfx_url` | `generate_sfx()` / `generate_sfx_from_video()` | `sfx/{frame.id}.mp3` or `sfx/{frame.id}_v2a.mp3` |
| `bgm_url` | `generate_bgm()` | `bgm/{frame.id}.mp3` |

All paths are stored relative to the `output/` directory. The FastAPI application mounts `output/` as a static file directory, making these paths directly accessible to the frontend.

For the final video assembly, these audio tracks are mixed with the frame's video clip via FFmpeg—that process is documented in [Storyboard, Video and Export]().

---

## Current Limitations

| Feature | Status |
|---|---|
| Dialogue TTS | Fully implemented via DashScope CosyVoice and Qwen3-TTS |
| Emotion/Delivery instructions | Implemented for Qwen3-TTS models that support instructions |
| Speed / Pitch / Volume control | Implemented and passed to `TTSProcessor.synthesize()` |
| Voice Cloning | Implemented via DashScope VoiceClone API |
| Voice Design | Implemented via DashScope VoiceDesign API |
| SFX generation | Stub only — outputs dummy bytes |
| SFX from video (V2A) | Stub only |
| BGM generation | Stub only, but BGM presets are available |

Sources: [src/apps/comic_gen/audio.py:123-189](), [src/audio/tts.py:126-199](), [src/audio/tts.py:201-309]()

---

# Page: Playground Backend Service

# Playground Backend Service

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/playground/MediaInput.tsx
- frontend/src/components/modules/playground/ModeSelector.tsx
- frontend/src/components/modules/playground/ModelSelector.tsx
- frontend/src/components/modules/playground/PlaygroundPage.tsx
- frontend/src/components/modules/playground/PromptInput.tsx
- frontend/src/components/modules/playground/ResultGallery.tsx
- src/apps/playground/service.py

</details>



This page provides an in-depth technical overview of the Playground backend service in the LumenX codebase, specifically within the `src/apps/playground` directory. It documents the implementation and responsibilities of key modules handling API routes, service orchestration of AI generations, data models defining requests and responses, and storage management for persistence of generations, outputs, prompt templates, and interaction history. 

The Playground service enables the freeform AI generation feature set of LumenX—supporting image and video generation modes such as text-to-image (T2I), image-to-image (I2I), and various video generation modes. It acts as an interface layer between the frontend Playground UI and the underlying AI model adapters, ensuring generation requests are stored, executed, and results managed properly.

---
## 1. Module Overview and Responsibilities

The Playground backend service comprises the following core modules:

| Module/File          | Primary Purpose                                                                                                                            |
|----------------------|--------------------------------------------------------------------------------------------------------------------------------------------|
| `api.py`             | Implements FastAPI routes exposed for playground operations: generating content, querying generation status and results, managing templates and history. |
| `service.py`         | Contains the main orchestration class `PlaygroundService` which manages generation record lifecycle and delegates generation to AI model adapters.          |
| `models.py`          | Defines Pydantic data models representing request payloads and response types for generation requests, outputs, and modes.                  |
| `storage.py`         | Implements persistent storage of playground generations, outputs, prompt templates, and history. Manages file system locations and CRUD functions.             |

These components cooperate to process generation requests, track their status, persist outputs and metadata, and support frontend queries for history and saved templates.

Sources:  
[src/apps/playground/api.py:1-180]()  
[src/apps/playground/service.py:1-165]()  
[src/apps/playground/models.py:1-82]()  
[src/apps/playground/storage.py:1-143]()

---

## 2. API Routes (`api.py`)

`api.py` defines the FastAPI router implementing HTTP endpoints for client interaction with the Playground service.

### 2.1 Key Routes

- **Generation Request Endpoint** (`POST /playground/generate`):  
  Accepts a generation request payload (mirroring `GenerateRequest` model), invokes `PlaygroundService.create_generation()`, initiating the generation record creation with status "pending". The request is enqueued for asynchronous processing.

- **Generation Status & Result Endpoints** (`GET /playground/generations/{generation_id}` and `/status/{generation_id}`):  
  Provide retrieval of the complete generation record or status only, including outputs and error messages if any.

- **Generation History** (`GET /playground/history`):  
  Returns a list of recent generation records for session history UI.

- **Templates List** (`GET /playground/templates`):  
  Returns saved prompt templates usable to prefill generation parameters.

- **Save Output to Library** (`POST /playground/generations/{generation_id}/outputs/{output_id}/save`):  
  Copies a generated output asset to a global library directory and flags it as saved.

- **Delete Generation** (`DELETE /playground/generations/{generation_id}`):  
  Removes a generation record and associated output files.

### 2.2 Data Flow on a Generate Request

1. Client submits POST request with generation parameters.
2. Route handler validates and parses payload into a `GenerateRequest` Pydantic model.
3. Calls `PlaygroundService.create_generation()` to create and store a new generation record (status pending).
4. Background worker/thread calls `PlaygroundService.process_generation()` passing this generation ID:
   - Delegates actual AI call to correct adapter based on `model_id`.
   - Updates generation status through various stages: processing → completed/failed.
5. Client polls generation status endpoints; server returns updated generation records with outputs or errors.

### 2.3 HTTP Layer Details

- Uses Pydantic schemas from `models.py` to validate input/output.
- Background task execution is hinted but actual async worker setup is external.
- Returns structured JSON including IDs, timestamps, modes, prompts, and output metadata.

Sources:  
[src/apps/playground/api.py:1-180]()

---

## 3. Service Layer (`service.py`)

At the core is the `PlaygroundService` class that encapsulates the orchestration of generation lifecycle and routing to underlying AI providers.

### 3.1 Responsibilities

- **Generation Record Creation**:  
  - `create_generation(request: GenerateRequest) -> PlaygroundGeneration`  
    Creates a new generation record with a unique UUID, default status "pending", stores it persistently and returns it.

- **Generation Execution**:  
  - `process_generation(generation_id: str) -> None`  
    Retrieves saved generation record and, depending on mode (`PlaygroundMode`), delegates to:
    - `_process_image_generation()` for T2I/I2I
    - `_process_video_generation()` for T2V/I2V/R2V/V2V  
    Handles exceptions and updates status accordingly (to completed or failed with error message).

- **Saving Outputs to Library**:  
  - `save_to_library(generation_id: str, output_id: str, category: str = "general") -> bool`  
    Copies media files to `output/assets/{category}/` directory, marks output as saved, and creates a global library asset record by importing from comic_gen's pipeline module.

- **Output and Directory Management**:  
  Tracks output directories organized as `output/playground/images` and `output/playground/videos` for storing intermediate/generated media files.

### 3.2 Lazy Initialization of Model Adapters

Instantiates and caches AI model adapter instances (`WanxModel`, `KlingModel`, etc.) on first use. These adapters handle provider-specific inference calls.

### 3.3 Generation Modes and Routing

- Differentiates modes via `PlaygroundMode` enum:  
  - Image generation: `T2I`, `I2I`  
  - Video generation: `T2V`, `I2V`, `R2V`, `V2V`  
- Each mode type has a distinct processing function.

### 3.4 Error Logging & Debugging

Uses centralized logger from `utils.get_logger` to record errors or unusual states, aiding backend diagnostics.

---

### Process Flow Diagram: PlaygroundService Generation Lifecycle

```mermaid
flowchart TD
  A[Receive GenerateRequest] --> B[create_generation()]
  B --> C[Store Generation as Pending]
  C --> D[Background Worker calls process_generation()]
  D --> E{Check Mode}
  E -- T2I/I2I --> F[_process_image_generation()]
  E -- T2V/I2V/R2V/V2V --> G[_process_video_generation()]
  F & G --> H[Update Generation Status]
  H --> I{Success?}
  I -- Yes --> J[Status = Completed]
  I -- No --> K[Status = Failed; Log error]
  J & K --> L[Update generation in storage]
  L --> M[Client polls status endpoints]
```

Sources:  
[src/apps/playground/service.py:1-165]()  
[src/apps/playground/models.py:10-50]()

---

## 4. Data Models (`models.py`)

Playground request and response schemas are defined using Pydantic for validation and serialization.

### 4.1 Key Models

- `GenerateRequest`:  
  Defines the request payload for generation, including:
  - `mode` (enum `PlaygroundMode`, e.g. T2I, I2I, R2V)  
  - `model_id` string identifier for the AI model  
  - `prompt` and optional `negative_prompt` strings  
  - `input_media` list of strings (media file references)  
  - `parameters` dictionary for additional generation config  
  - `batch_size` integer for multi-output generation  

- `PlaygroundOutput`:  
  Represents a single generated output item:
  - `id` UUID string  
  - `media_path` file system or URL path to media  
  - `media_type` string enum: 'image' or 'video'  
  - `thumbnail_path` optional preview image path  
  - `saved_to_library` boolean flag  

- `PlaygroundGeneration`:  
  A full generation record encompassing metadata and results:
  - Unique `id`  
  - Generation mode and model id  
  - Prompt texts  
  - List of output objects (`PlaygroundOutput[]`)  
  - Status string (`pending`, `processing`, `completed`, `failed`)  
  - Optional error message  
  - ISO-8601 timestamp `created_at`

- `PlaygroundMode` enum:  
  Enumerates valid generation modes: `T2I`, `I2I`, `T2V`, `I2V`, `R2V`, `V2V`.

### 4.2 Validation and Defaults

- Optional fields are correctly handled with defaults or empty lists.
- Batch size defaults to 1 if unspecified.
- Model ids and modes have strict typed enforcement.

These models form the contract used both in the API layer and the service orchestration.

Sources:  
[src/apps/playground/models.py:1-82]()

---

## 5. Storage Layer (`storage.py`)

`PlaygroundStorage` is the persistence abstraction used by `PlaygroundService` to save and retrieve generation records, outputs, prompt templates, and generation history.

### 5.1 Storage Scope

- **Generations**:  
  Persisted on disk as JSON files or via another durable format keyed by generation ID. Metadata and statuses are updated as generation progresses.

- **Outputs**:  
  Media assets are saved under the `output/playground/images` or `output/playground/videos` directories depending on type. File references are tracked via `media_path` attributes.

- **Templates**:  
  Prompt templates saved independently, supporting user reuse and UI preset lists.

- **History**:  
  Maintains a timestamped record of past generation sessions retrievable for browsing.

### 5.2 API Methods

- `add_generation(gen: PlaygroundGeneration)`: Saves a new generation record.
- `get_generation(generation_id: str) -> Optional[PlaygroundGeneration]`: Fetches a generation by ID.
- `update_generation(gen: PlaygroundGeneration)`: Updates the existing generation record.
- `delete_generation(generation_id: str)`: Deletes a generation and its associated outputs.
- `list_generations() -> List[PlaygroundGeneration]`: Returns all stored generations, used for history endpoints.
- `list_templates()`: Retrieves all prompt templates.
- `add_template(template)`: Saves a new prompt template.

### 5.3 File and Directory Management

- Maintains the storage root directory consistent within the `output/playground` subtree.
- Ensures directories exist during file operations.
- Handles scenario of missing files during save or delete operations gracefully.

This layer abstracts the backend storage details ensuring stable, consistent data operations decoupled from the service logic.

Sources:  
[src/apps/playground/storage.py:1-143]()

---

## 6. Bridging Natural Language to Code Entities

Two diagrams illustrate relationships from concepts ("Natural Language Space") to concrete code entities ("Code Entity Space") in the Playground backend.

### 6.1 Overall Playground Backend Mapping

```mermaid
graph TB
  subgraph NaturalLanguageSpace
    direction TB
    A[User prompts & generation requests]
    B[Generation modes: T2I, I2I, T2V...]
    C[Generated media outputs]
    D[Prompt templates & history]
    E[Library saved assets]
  end

  subgraph CodeEntitySpace
    direction TB
    F[src/apps/playground/api.py]
    G[PlaygroundService (service.py)]
    H[PlaygroundStorage (storage.py)]
    I[Models: GenerateRequest, PlaygroundGeneration, PlaygroundOutput (models.py)]
    J[Model adapters: WanxModel, KlingModel, ViduModel (service.py)]
    K[Output directories: "output/playground/images" / "output/playground/videos"]
  end

  A -->|HTTP API calls| F
  F -->|calls| G
  B -->|playground_mode enum| I
  G -->|delegates generation| J
  G -->|persists data| H
  H -->|stores files| K
  F -->|returns data| A
  I -->|validate payload| F
  D -->|list templates/history| F
  E -->|via save_to_library| G
```

### 6.2 Generation Request Handling Data Flow

```mermaid
flowchart LR
  User["User via frontend"]
  API["playground/api.py: generate endpoint"]
  Service["PlaygroundService (service.py)"]
  Storage["PlaygroundStorage (storage.py)"]
  Adapter["Model adapter"]
  FileSys["output/playground/*"]

  User -->|POST /generate| API
  API -->|create_generation| Service
  Service -->|add_generation| Storage
  Storage --> StoreData["Persist generation record"]
  Service -->|process_generation (async)| Service
  Service -->|calls adapter| Adapter
  Adapter -->|generate media| FileSys
  Service -->|update_generation| Storage
  Storage -->|read/write| FileSys
  API -->|GET status/result| Storage
  Storage --> User
```

Sources:  
[src/apps/playground/api.py:1-180]()  
[src/apps/playground/service.py:20-160]()  
[src/apps/playground/storage.py:10-143]()  
[src/apps/playground/models.py:10-70]()

---

## 7. Summary

The Playground backend service is a critical subsystem of LumenX, enabling versatile AI generation modes through a cleanly divided architecture:

- **API Layer:** provides RESTful HTTP endpoints defining the playground backend interface.
- **Service Layer:** orchestrates creation, execution, and lifecycle management of generation tasks. Routes requests to the appropriate AI model adapters.
- **Models:** enforce structure and validations on generation inputs, outputs, and metadata.
- **Storage:** handles persistence of data and media assets, ensuring durability and retrieval for frontend consumption.

This separation improves maintainability and clarity while supporting the rich Playground UI features like queuing, prompt templates, history, and saving generated assets to the user's library.

For further exploration, see related pages documenting the more detailed frontend Playground UI components, provider adapters, and the overall LumenX backend pipeline.

---

# References and Sources

- `src/apps/playground/api.py:1-350`  
- `src/apps/playground/service.py:1-165`  
- `src/apps/playground/models.py:1-85`  
- `src/apps/playground/storage.py:1-163`

---

# Page: Model and Provider Layer

# Model and Provider Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/model_catalog/families/gpt-image.yaml
- config/model_catalog/families/kling.yaml
- config/model_catalog/families/pixverse.yaml
- config/model_catalog/families/qwen.yaml
- config/model_catalog/families/seedance.yaml
- config/model_catalog/families/vidu.yaml
- frontend/src/__tests__/video-params.test.ts
- src/config.py
- src/utils/__init__.py
- src/utils/model_catalog.py
- src/utils/provider_media.py
- src/utils/provider_registry.py
- tests/test_local_only_flow.py
- tests/test_provider_media.py
- tests/test_provider_registry.py

</details>



LumenX is designed to be flexible, abstracting away the complexities of interacting with various AI models and providers. This layer defines a declarative model catalog, a Python-based provider registry, and a system for resolving endpoints and credentials. This architecture allows LumenX to seamlessly integrate new AI capabilities and switch between providers based on configuration or environmental variables.

This page provides a high-level overview of these components. For detailed information on each aspect, please refer to the linked child pages.

## Model Catalog

The Model Catalog is the central source of truth for all AI models supported by LumenX. It is defined declaratively using YAML files located under `config/model_catalog/families/` [config/model_catalog/families/kling.yaml:1-123](). Each YAML file describes a "model family" (e.g., Kling, Vidu, Qwen) and lists the specific models within that family, their capabilities (e.g., T2I, I2V, R2V), supported backends, and parameters.

The catalog also includes `catalog.meta.yaml` for global defaults and metadata. Build scripts process these YAML definitions into a `model_catalog.json` file [src/utils/model_catalog.py:26]() used by the backend and a `modelCatalog.json` file [src/utils/model_catalog.py:28]() for the frontend. The frontend uses helpers to resolve model selection groups, visibility surfaces, and legacy ID aliases, ensuring a consistent user experience across different models and providers.

For details on the structure of the YAML files, validation, and frontend integration, see [Model Catalog](#3.1).

Sources:
- [config/model_catalog/families/kling.yaml]()
- [src/utils/model_catalog.py]()

## Provider Adapters

The `src/models` directory houses the Python provider adapters, which are responsible for translating LumenX's internal requests into provider-specific API calls. The `base.py` module defines the abstract interfaces that all adapters must implement, ensuring a consistent contract for different AI services. A factory pattern in `factory.py` dispatches requests to the appropriate adapter based on the resolved provider and model.

These adapters handle various modalities (Text-to-Image, Image-to-Image, Text-to-Video, Image-to-Video, Reference-to-Video), manage asynchronous polling for long-running generation tasks, and process media references. Examples include adapters for WanX, MuleRouter, Kling, Vidu, Doubao, and Qwen-VL.

For an in-depth look at the base abstractions, the dispatch mechanism, and specific adapter implementations, see [Provider Adapters](#3.2).

Sources:
- [config/model_catalog/families/kling.yaml]()
- [config/model_catalog/families/pixverse.yaml]()
- [config/model_catalog/families/vidu.yaml]()
- [src/utils/provider_registry.py]()
- [tests/test_provider_registry.py]()

## Provider Registry, Media Refs and Endpoints

The `src/utils/provider_registry.py` module is crucial for dynamically determining which backend (e.g., "dashscope", "vendor", "mulerouter") should handle a request for a given model [src/utils/provider_registry.py:7](). It uses `ProviderFamilyConfig` objects [src/utils/provider_registry.py:11]() to store information about model families, including their default backend, environment variable keys for overrides, supported modalities, and credential sources [src/utils/provider_registry.py:65-275](). The `ProviderRegistry` class [src/utils/provider_registry.py:22]() resolves the appropriate backend based on the model name and environment variables [src/utils/provider_registry.py:53-63]().

The `src/utils/provider_media.py` module handles the complex task of resolving media references (images, audio, video) for different providers and their specific input requirements. This includes converting local file paths to data URIs, uploading to OSS and generating signed URLs, or passing remote URLs directly [src/utils/provider_media.py:108-180](). The `src/utils/media_refs.py` module classifies media reference types (e.g., local path, remote URL, data URI, OSS object key) [src/utils/provider_media.py:9-15]().

Credential resolution and endpoint overrides are managed through environment variables and the `ProviderFamilyConfig` definitions, allowing for flexible deployment and configuration.

### Provider Resolution Flow

The following diagram illustrates how a model request is routed to the correct provider backend and how media inputs are resolved:

```mermaid
graph TD
    A[Model Request] --> B{Resolve Provider Backend};
    B -- "Model Name" --> C[ProviderRegistry.get_family_config()];
    C -- "Family Config" --> D[ProviderRegistry.resolve_backend()];
    D -- "Backend (e.g., 'dashscope', 'vendor')" --> E[Provider Adapter (e.g., WanXAdapter, KlingAdapter)];
    E -- "Media Input (e.g., 'uploads/image.png')" --> F{Resolve Media Input};
    F -- "Media Ref Type (e.g., 'MEDIA_REF_LOCAL_PATH')" --> G[provider_media.resolve_media_input()];
    G -- "OSS Uploader Configured?" --> H{Yes};
    H -- "Upload & Sign URL" --> I[OSSImageUploader.upload_file() & .sign_url_for_api()];
    I -- "Signed URL" --> J[ResolvedMediaInput];
    G -- "OSS Uploader Not Configured?" --> K{No};
    K -- "DashScope Image?" --> L{Yes};
    L -- "Encode as Data URI" --> M[base64.b64encode()];
    M -- "Data URI" --> J;
    L -- "DashScope Non-Image?" --> N{Yes};
    N -- "Temp URL Resolver?" --> O{Yes};
    O -- "Generate Temp URL" --> P[dashscope_temp_url_resolver()];
    P -- "Temp URL + Header" --> J;
    O -- "Temp URL Resolver?" --> Q{No};
    Q -- "Error: Missing OSS/Resolver" --> R[ValueError];
    K -- "Vendor Kling Image?" --> S{Yes};
    S -- "Encode as Base64" --> T[base64.b64encode()];
    T -- "Base64 String" --> J;
    K -- "Vendor Vidu Image?" --> U{Yes};
    U -- "Error: Requires URL-compatible source" --> V[ValueError];
    J --> W[Provider API Call];

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#ccf,stroke:#333,stroke-width:2px
    style D fill:#ccf,stroke:#333,stroke-width:2px
    style E fill:#fcf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#afa,stroke:#333,stroke-width:2px
    style I fill:#ffc,stroke:#333,stroke-width:2px
    style J fill:#dfd,stroke:#333,stroke-width:2px
    style K fill:#faa,stroke:#333,stroke-width:2px
    style L fill:#afa,stroke:#333,stroke-width:2px
    style M fill:#ffc,stroke:#333,stroke-width:2px
    style N fill:#afa,stroke:#333,stroke-width:2px
    style O fill:#afa,stroke:#333,stroke-width:2px
    style P fill:#ffc,stroke:#333,stroke-width:2px
    style Q fill:#faa,stroke:#333,stroke-width:2px
    style R fill:#fcc,stroke:#333,stroke-width:2px
    style S fill:#afa,stroke:#333,stroke-width:2px
    style T fill:#ffc,stroke:#333,stroke-width:2px
    style U fill:#afa,stroke:#333,stroke-width:2px
    style V fill:#fcc,stroke:#333,stroke-width:2px
    style W fill:#f9f,stroke:#333,stroke-width:2px
```
**Diagram: Provider and Media Resolution Flow**

Sources:
- [src/utils/provider_registry.py]()
- [src/utils/provider_media.py]()
- [tests/test_provider_registry.py]()
- [tests/test_provider_media.py]()

## OSS Storage Integration

LumenX integrates with Object Storage Service (OSS) for efficient handling of large media files, especially when interacting with AI providers that require URL-based inputs. The `src/utils/oss_utils.py` module contains the `OSSImageUploader` class, which is initialized as a singleton based on environment variables.

This utility handles uploading local files to OSS, generating signed URLs for temporary access (with configurable display vs. API TTLs), and recursively signing URLs within API responses to ensure frontend access. It also provides a local-only fallback mechanism if OSS is not configured. Maintenance scripts in the `scripts/` directory assist with OSS-related tasks.

For a detailed explanation of the OSS integration, including configuration, upload mechanisms, and URL signing, see [OSS Storage Integration](#3.4).

Sources:
- [src/utils/provider_media.py]()
- [tests/test_provider_media.py]()

---

# Page: Model Catalog

# 3.1. Model Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/backend-ci.yml
- config/model_catalog/catalog.meta.yaml
- config/model_catalog/families/gpt-image.yaml
- config/model_catalog/families/happyhorse.yaml
- config/model_catalog/families/kling.yaml
- config/model_catalog/families/pixverse.yaml
- config/model_catalog/families/qwen.yaml
- config/model_catalog/families/seedance.yaml
- config/model_catalog/families/vidu.yaml
- config/model_catalog/families/wan.yaml
- config/model_catalog/generated/model_catalog.json
- dev.bat
- frontend/src/__tests__/model-catalog.test.ts
- frontend/src/generated/modelCatalog.json
- frontend/src/lib/modelCatalog.ts
- scripts/dev-setup.js
- scripts/start-backend.js
- scripts/validate_model_catalog.py
- src/utils/model_catalog.py
- tests/test_cross_phase.py
- tests/test_model_catalog.py

</details>



The Model Catalog is a central component of LumenX, providing a declarative way to define and manage the various AI models and providers integrated into the platform. It abstracts away the complexities of different provider APIs and model capabilities, offering a unified interface for both the backend and frontend. This page details the structure of the model catalog, its build and validation processes, and how it's consumed by the frontend.

## Catalog Structure and YAML Definitions

The model catalog is defined by a collection of YAML files located under `config/model_catalog/` [config/model_catalog/families/happyhorse.yaml:1-139]().
The core of the catalog is `catalog.meta.yaml` [config/model_catalog/catalog.meta.yaml:1-8](), which defines global metadata and default model settings. Individual model families are defined in separate YAML files within the `config/model_catalog/families/` directory, such as `wan.yaml` [config/model_catalog/families/wan.yaml:1-232](), `kling.yaml` [config/model_catalog/families/kling.yaml:1-123](), `vidu.yaml`, `pixverse.yaml`, `seedance.yaml`, `qwen.yaml`, `gpt-image.yaml`, and `happyhorse.yaml` [config/model_catalog/families/happyhorse.yaml:1-139]().

Each family YAML file typically includes:
*   `family`: A unique identifier for the model family (e.g., `wan`, `kling`).
*   `display_name`: A human-readable name for the family (e.g., "Wan (通义万相)" [config/model_catalog/families/wan.yaml:2-2]()).
*   `provider`: The underlying AI provider (e.g., `aliyun`, `kling`, `mulerouter`).
*   `routing_prefixes`: Prefixes used to route requests to models within this family.
*   `supported_backends`: A list of backend services that can serve models from this family (e.g., `dashscope`, `vendor`).
*   `default_backend`: The preferred backend for this family.
*   `backend_env_key`: An optional environment variable key that can override the `default_backend` (e.g., `KLING_PROVIDER_MODE` [config/model_catalog/families/kling.yaml:11-11]()).
*   `credential_sources`: A mapping of backends to environment variables containing API keys or credentials.
*   `supported_modalities`: A list of AI generation types supported (e.g., `t2i`, `i2i`, `i2v`, `r2v`, `t2v`, `v2v`).
*   `transport`: Defines how different media inputs (image, audio, video) are transported to specific backends (e.g., `dashscope_temp_file_url`, `kling_vendor_base64_image`).
*   `docs`: References to official documentation or snapshot IDs.
*   `models`: A list of individual models within the family. Each model can define:
    *   `id`: A unique identifier for the model (e.g., `wan2.7-image-pro` [config/model_catalog/families/wan.yaml:33-33]()).
    *   `display_name`, `description`, `status` (`active`, `planned`, `deprecated`, `hidden`), `release_stage`.
    *   `capabilities`: Specific capabilities of the model.
    *   `runtime`: Backend-specific runtime configurations, including `gateway` and `api_model_id`.
    *   `modes`: For models that support multiple modes (e.g., I2V and R2V from a single video model), this section defines each mode with its own `legacy_id`, `display_name`, `description`, `capabilities`, `ui` settings, `duration` configuration, `params` (supported parameters like `resolution`, `seed`, `negativePrompt`), and `inputs` (e.g., `reference_images` limits).

The `catalog.meta.yaml` file [config/model_catalog/catalog.meta.yaml:1-8]() defines global defaults, particularly for `model_settings`, which specify the default models to use for different modalities (e.g., `t2i_model`, `i2i_model`, `i2v_model`, `r2v_model`, `image_model`). These defaults are crucial for initializing model selections in the application.

Sources:
- [config/model_catalog/families/happyhorse.yaml:1-139]()
- [config/model_catalog/families/wan.yaml:1-232]()
- [config/model_catalog/families/kling.yaml:1-123]()
- [config/model_catalog/catalog.meta.yaml:1-8]()

## Build and Validation Process

The model catalog is processed and validated by Python scripts.

### Build Process

The `build_catalog_dict` function [src/utils/model_catalog.py:300-300]() in `src/utils/model_catalog.py` [src/utils/model_catalog.py:1-196]() is responsible for reading all YAML files and consolidating them into a single JSON structure. This process involves:
1.  Reading `catalog.meta.yaml` for global defaults.
2.  Iterating through each family YAML file in `config/model_catalog/families/`.
3.  For each family, extracting common properties and then processing individual `models`.
4.  If a model defines `modes`, it generates separate entries for each mode, creating a "canonical mode ID" (e.g., `wan/wan2.6-video#i2v` [frontend/src/generated/modelCatalog.json:32-32]()) and mapping legacy model IDs to these canonical IDs for backward compatibility.
5.  Merging runtime configurations from the family level with mode-specific overrides.
6.  Generating `model_lines` and `modes` sections in the final catalog, alongside the `models` section.
7.  Creating a `compat.legacy_model_ids` mapping [frontend/src/generated/modelCatalog.json:3-43]() to resolve old model IDs to their new canonical forms.

The `write_generated_catalog` function [src/utils/model_catalog.py:1190-1190]() writes this consolidated JSON to `config/model_catalog/generated/model_catalog.json` [config/model_catalog/generated/model_catalog.json:1-216]().
Additionally, `write_frontend_generated_catalog` [src/utils/model_catalog.py:1200-1200]() writes a copy to `frontend/src/generated/modelCatalog.json` [frontend/src/generated/modelCatalog.json:1-216](), which is directly consumed by the frontend.

### Validation

The `scripts/validate_model_catalog.py` script [scripts/validate_model_catalog.py:1-1]() performs checks on the generated catalog. This script is also integrated into the CI pipeline via `.github/workflows/backend-ci.yml` [backend-ci.yml:47-48](), ensuring that any changes to the catalog adhere to defined rules.

Key validation checks include:
*   **Deterministic Generation**: Ensures that the catalog build process is deterministic, producing identical output given the same input [tests/test_model_catalog.py:95-103]().
*   **Default Model Settings**: Verifies that default model settings are correctly populated from `catalog.meta.yaml` [tests/test_model_catalog.py:33-39]().
*   **Legacy Model IDs**: Confirms that legacy model IDs are correctly mapped to canonical mode IDs [tests/test_model_catalog.py:69-75]().
*   **Visibility and Documentation**: Checks that models marked as visible in the UI (`visible_in` property) have associated documentation (`context_hub_doc_ids`) [tests/test_model_catalog.py:88-93]().
*   **Backend and Modality Support**: Ensures that all specified backends and modalities are supported and correctly configured.
*   **Frontend Catalog Drift**: Detects discrepancies between the backend-generated catalog and the frontend's copy [tests/test_model_catalog.py:156-160]().

The `build_catalog_validation_report` function [src/utils/model_catalog.py:1100-1100]() generates a report detailing any errors, warnings, and statistics about the catalog.

```mermaid
graph TD
    A[config/model_catalog/catalog.meta.yaml] --> B(Python Script: build_catalog_dict)
    C[config/model_catalog/families/*.yaml] --> B
    B -- Consolidate & Validate --> D{Generated Catalog Data}
    D -- write_generated_catalog --> E[config/model_catalog/generated/model_catalog.json]
    D -- write_frontend_generated_catalog --> F[frontend/src/generated/modelCatalog.json]
    F --> G(Frontend: modelCatalog.ts)
    E --> H(Backend: src/utils/model_catalog.py)
    B -- Validation Report --> I(scripts/validate_model_catalog.py)
    I --> J(CI Pipeline: backend-ci.yml)
```
Title: Model Catalog Build and Validation Flow
Sources:
- [config/model_catalog/catalog.meta.yaml:1-8]()
- [config/model_catalog/families/happyhorse.yaml:1-139]()
- [src/utils/model_catalog.py:300-300]()
- [src/utils/model_catalog.py:1-196]()
- [frontend/src/generated/modelCatalog.json:32-32]()
- [frontend/src/generated/modelCatalog.json:3-43]()
- [src/utils/model_catalog.py:1190-1190]()
- [config/model_catalog/generated/model_catalog.json:1-216]()
- [src/utils/model_catalog.py:1200-1200]()
- [frontend/src/generated/modelCatalog.json:1-216]()
- [scripts/validate_model_catalog.py:1-1]()
- [backend-ci.yml:47-48]()
- [tests/test_model_catalog.py:95-103]()
- [tests/test_model_catalog.py:33-39]()
- [tests/test_model_catalog.py:69-75]()
- [tests/test_model_catalog.py:88-93]()
- [tests/test_model_catalog.py:156-160]()
- [src/utils/model_catalog.py:1100-1100]()

## Frontend Model Catalog Resolution Helpers

The frontend consumes the `modelCatalog.json` file via `frontend/src/lib/modelCatalog.ts` [frontend/src/lib/modelCatalog.ts:1-456](). This TypeScript module provides helper functions and types to interact with the catalog data, enabling dynamic model selection and configuration in the UI.

### Key Concepts

*   **`ModelCatalog` Interface**: Defines the structure of the loaded catalog, including `defaults`, `models`, `model_lines`, `modes`, and `compat` sections [frontend/src/lib/modelCatalog.ts:92-143]().
*   **`CatalogModel` Interface**: Represents an individual model entry, including its `id`, `display_name`, `description`, `family`, `status`, `capabilities`, `duration`, `params`, `inputs`, and `ui` properties [frontend/src/lib/modelCatalog.ts:68-90]().
*   **`SelectionGroup`**: Categorizes models based on their primary generation type (e.g., `t2i`, `i2i`, `image`, `i2v`, `r2v`). This helps in filtering models for specific UI contexts [frontend/src/lib/modelCatalog.ts:63-63]().
*   **`VisibilitySurface`**: Defines where a model should be visible in the UI (e.g., `project_settings`, `series_settings`, `video_sidebar`, `global_settings`) [frontend/src/lib/modelCatalog.ts:66-66](). Models can be hidden from certain surfaces or entirely (`visible_in: []` [config/model_catalog/families/happyhorse.yaml:108-108]()).
*   **Legacy ID Aliases**: The `compat.legacy_model_ids` [frontend/src/generated/modelCatalog.json:3-43]() section in `modelCatalog.json` maps older, flat model IDs to their canonical mode IDs (e.g., `happyhorse-1.1-i2v` to `happyhorse/happyhorse-1.1-video#i2v` [frontend/src/generated/modelCatalog.json:6-6]). This ensures backward compatibility for existing project files.

### Resolution Helpers

The `frontend/src/lib/modelCatalog.ts` module provides several utility functions:

*   **`getCanonicalModeId(legacyId: string)`**: Resolves a legacy flat model ID to its canonical mode ID [frontend/src/lib/modelCatalog.ts:162-164]().
*   **`getLegacyModelId(canonicalModeId: string)`**: Resolves a canonical mode ID back to its legacy flat ID [frontend/src/lib/modelCatalog.ts:167-169]().
*   **`getCanonicalModeEntry(canonicalModeId: string)`**: Retrieves the full catalog entry for a given canonical mode ID [frontend/src/lib/modelCatalog.ts:172-174]().
*   **`getModelLineEntry(modelLineId: string)`**: Retrieves the model line entry for a given model line ID [frontend/src/lib/modelCatalog.ts:177-179]().
*   **`getModeGateway(canonicalModeId: string, backend: string)`**: Returns the gateway string for a specific canonical mode and backend [frontend/src/lib/modelCatalog.ts:182-191]().
*   **`getCanonicalDefaults()`**: Returns the default model settings using canonical IDs [frontend/src/lib/modelCatalog.ts:194-196]().
*   **`DEFAULT_MODEL_SETTINGS`**: A frozen object containing the default model settings, including aspect ratios [frontend/src/lib/modelCatalog.ts:206-208]().
*   **`resolveModelSettings(settings: Partial<FrontendModelSettings>, surface: VisibilitySurface)`**: This function is critical for handling model selection. It takes user-defined settings and a `VisibilitySurface`, then resolves model IDs. If a selected model is unknown, deprecated, or not visible on the given surface, it falls back to the catalog's default model for that modality [frontend/src/__tests__/model-catalog.test.ts:75-88](). It also normalizes canonical mode IDs to legacy IDs for compatibility when needed [frontend/src/__tests__/model-catalog.test.ts:91-173]().

```mermaid
graph TD
    A[frontend/src/generated/modelCatalog.json] --> B(frontend/src/lib/modelCatalog.ts)
    B -- getCanonicalModeId(legacyId) --> C{Legacy ID Aliases}
    B -- getLegacyModelId(canonicalModeId) --> C
    B -- getCanonicalModeEntry(canonicalModeId) --> D{Model Modes}
    B -- getModelLineEntry(modelLineId) --> E{Model Lines}
    B -- getModeGateway(canonicalModeId, backend) --> D
    B -- getCanonicalDefaults() --> F{Default Model Settings}
    B -- DEFAULT_MODEL_SETTINGS --> F
    B -- resolveModelSettings(settings, surface) --> G{Visibility Surfaces & Selection Groups}
    G --> H(Frontend UI Components)
    C --> H
    D --> H
    E --> H
    F --> H
```
Title: Frontend Model Catalog Resolution
Sources:
- [frontend/src/lib/modelCatalog.ts:1-456]()
- [frontend/src/lib/modelCatalog.ts:92-143]()
- [frontend/src/lib/modelCatalog.ts:68-90]()
- [frontend/src/lib/modelCatalog.ts:63-63]()
- [frontend/src/lib/modelCatalog.ts:66-66]()
- [config/model_catalog/families/happyhorse.yaml:108-108]()
- [frontend/src/generated/modelCatalog.json:3-43]()
- [frontend/src/generated/modelCatalog.json:6-6]()
- [frontend/src/lib/modelCatalog.ts:162-164]()
- [frontend/src/lib/modelCatalog.ts:167-169]()
- [frontend/src/lib/modelCatalog.ts:172-174]()
- [frontend/src/lib/modelCatalog.ts:177-179]()
- [frontend/src/lib/modelCatalog.ts:182-191]()
- [frontend/src/lib/modelCatalog.ts:194-196]()
- [frontend/src/lib/modelCatalog.ts:206-208]()
- [frontend/src/__tests__/model-catalog.test.ts:75-88]()
- [frontend/src/__tests__/model-catalog.test.ts:91-173]()

---

# Page: Provider Adapters

# Provider Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .env.example
- frontend/src/__tests__/prompt-config.test.ts
- frontend/src/components/project/EnvConfigDialog.tsx
- frontend/src/components/project/PromptConfigModal.tsx
- frontend/src/components/series/SeriesPromptConfigModal.tsx
- src/apps/comic_gen/llm_adapter.py
- src/models/factory.py
- src/models/image.py
- src/models/kling.py
- src/models/mulerouter.py
- src/models/qwen_vl.py
- src/models/vidu.py
- src/models/wanx.py
- tests/test_wanx_provider_media.py

</details>



This page details the implementation of provider adapters within LumenX, focusing on the `src/models` directory. These adapters serve as the interface between the LumenX backend and various AI model providers, abstracting away provider-specific APIs and data formats. The core components include base abstractions, a factory for dispatching model instances, and specific adapters for providers like Wanx, MuleRouter (Seedance/GPT-Image-2), Kling, Vidu, Doubao, and Qwen-VL. These adapters support various generation modes (T2I, I2I, T2V, I2V, R2V), handle asynchronous polling for task completion, and manage media reference transport.

## Base Abstractions

The `src/models/base.py` file defines the abstract base classes for different types of generation models. These classes establish a common interface that all provider-specific adapters must implement, ensuring consistency across various AI services.

- `ImageGenModel`: An abstract base class for image generation models [src/models/image.py:20-42](). It defines the `generate` method, which takes a prompt, an output path, and additional keyword arguments, returning the path to the generated image and the API duration.
- `VideoGenModel`: An abstract base class for video generation models. It defines the `generate` method, which takes a prompt, an output path, and additional keyword arguments, returning the path to the generated video and the API duration.

These base classes enforce a contract for adapters, allowing the rest of the LumenX backend to interact with different providers uniformly.

## Model Factory and Dispatch

The `src/models/factory.py` module is responsible for instantiating the correct provider adapter based on the model configuration. This factory pattern centralizes model creation and allows for easy extension with new providers.

```python
class ModelFactory:
    @staticmethod
    def create_model(config):
        model_name = config.get('model.name')
        if model_name == 'wanx':
            return WanxModel(config.get('model'))
        elif model_name in ('kling', 'kling-v3'):
            from .kling import KlingModel
            return KlingModel(config.get('model') or {})
        elif model_name in ('vidu', 'viduq3-pro', 'viduq3-turbo'):
            from .vidu import ViduModel
            return ViduModel(config.get('model') or {})
        elif model_name in ('seedance', 'seedance-2.0'):
            from .mulerouter import MuleRouterVideoModel
            return MuleRouterVideoModel(config.get('model') or {})
        else:
            raise ValueError(f"Unknown model: {model_name}")
```
[src/models/factory.py:6-22]()

The `ModelFactory.create_model` static method takes a `config` dictionary, extracts the `model.name`, and returns an instance of the corresponding adapter class. This dynamic dispatch mechanism allows LumenX to support a diverse range of AI models without tightly coupling the core logic to specific providers.

### Model Factory Dispatch
```mermaid
graph TD
    A[ModelFactory.create_model(config)] --> B{config.model.name?};
    B -- "wanx" --> C[WanxModel];
    B -- "kling" --> D[KlingModel];
    B -- "vidu" --> E[ViduModel];
    B -- "seedance" --> F[MuleRouterVideoModel];
    B -- "else" --> G[Raise ValueError];
```
Sources:
- [src/models/factory.py:6-22]()

## Provider Adapters

LumenX integrates with several AI model providers, each with its own adapter. These adapters handle the specifics of API calls, authentication, request/response parsing, and media handling.

### Wanx Adapter (`src/models/wanx.py`)

The `WanxModel` adapter integrates with Alibaba Cloud's DashScope platform, supporting various image and video generation models (e.g., Wanx 2.5, 2.6, 2.7). It handles T2V, I2V, and R2V modes.

Key features:
- **API Key Management**: Retrieves `DASHSCOPE_API_KEY` from environment variables [src/models/wanx.py:29-33]().
- **Media Reference Handling**: Uses `resolve_media_input` and `resolve_media_inputs` from `src/utils/provider_media.py` to manage image and video inputs. This includes handling local file paths, remote URLs, and converting local files to `data:` URIs or uploading them to DashScope's temporary storage (OSS) to obtain `oss://` URLs [src/models/wanx.py:84-140]().
- **Asynchronous Polling**: For video generation, it submits a task and then polls the DashScope API for task status until completion or failure.
- **Model Resolution**: Includes logic to resolve specific Wanx model names for media transport consistency (e.g., `wan2.5-i2v` resolves to `wan2.6-i2v` for media handling) [src/models/wanx.py:53-63]().
- **DashScope Temporary URL Creation**: The `_create_dashscope_temp_url` method handles uploading local files to DashScope's temporary storage, returning an `oss://` URL required by some DashScope APIs [src/models/wanx.py:142-180](). This is crucial when OSS is not configured for LumenX itself, or when DashScope requires its own internal OSS references.

The `WanxImageModel` (defined in `src/models/image.py`) specifically handles image generation (T2I and I2I) via DashScope. It determines the appropriate model based on whether reference images are provided and supports different reference image limits for various Wanx models [src/models/image.py:69-98](). It uses HTTP API for newer models (Wan2.6+, Qwen-image) and SDK for others [src/models/image.py:107-128]().

### MuleRouter Adapter (`src/models/mulerouter.py`)

The `MuleRouterVideoModel` and `MuleRouterImageModel` adapters integrate with MuleRouter/MuleRun for Seedance 2.0 (video) and GPT-Image-2 (image) models. This adapter supports two backend modes:
- **MuleRun CLI mode**: Executes `mulerun studio run` commands as a subprocess [src/models/mulerouter.py:133-174](). This mode is prioritized if `MULERUN_TOKEN` is available and the CLI is installed and authenticated [src/models/mulerouter.py:115-127]().
- **MuleRouter HTTP mode**: Makes direct API calls to `api.mulerouter.ai` using `MULEROUTER_API_KEY` [src/models/mulerouter.py:193-195]().

Key features:
- **Backend Detection**: Dynamically determines whether to use the CLI or HTTP API based on environment variables and CLI availability [src/models/mulerouter.py:115-127]().
- **Model-Specific Routing**: Routes requests to `mulerouter.ai` for GPT-Image-2, which is exclusively available there [src/models/mulerouter.py:82-86]().
- **Image Size Normalization**: For GPT-Image-2, it normalizes DashScope-style image sizes (e.g., `1024*768`) to the `WxH` format expected by GPT-Image-2 [src/models/mulerouter.py:50-63]().
- **Asynchronous Polling**: Both CLI and HTTP modes involve polling for task completion, with a `POLL_INTERVAL` of 20 seconds and `MAX_WAIT` of 900 seconds [src/models/mulerouter.py:41-42]().
- **Media Reference Handling**: Resolves local image paths for CLI `--image` flags [src/models/mulerouter.py:176-188]() and handles image/video URLs for HTTP API.

### Kling Adapter (`src/models/kling.py`)

The `KlingModel` adapter integrates with Kling AI for T2V and I2V generation.

Key features:
- **Authentication**: Uses JWT tokens signed with `KLING_ACCESS_KEY` and `KLING_SECRET_KEY`. Tokens are cached and refreshed before expiry [src/models/kling.py:33-49]().
- **T2V and I2V Support**: Implements `generate` method to handle both text-to-video and image-to-video requests [src/models/kling.py:86-135]().
- **Media Reference Handling**: Resolves image inputs for I2V, preferring local files for base64 encoding or passing through remote URLs [src/models/kling.py:56-85](). It uses `OSSImageUploader` via `resolve_media_input` for robust media transport.
- **Asynchronous Polling**: Submits a task and then polls the Kling API for status updates until the video is generated or the task fails [src/models/kling.py:157-177]().
- **Parameter Mapping**: Maps LumenX parameters like `duration`, `aspect_ratio`, `negative_prompt`, `mode`, `sound`, and `cfg_scale` to Kling API equivalents [src/models/kling.py:91-96]().

### Vidu Adapter (`src/models/vidu.py`)

The `ViduModel` adapter integrates with Vidu AI for T2V and I2V generation.

Key features:
- **Authentication**: Uses a `Token` header with `VIDU_API_KEY` [src/models/vidu.py:28-31]().
- **T2V and I2V Support**: The `generate` method dispatches to `_submit_t2v` or `_submit_i2v` based on input [src/models/vidu.py:89-117]().
- **Media Reference Handling**: `_resolve_vendor_image_input` ensures that image inputs are correctly resolved, preferring remote URLs or requiring OSS-backed signed URLs for local files [src/models/vidu.py:49-79]().
- **Asynchronous Polling**: Submits a task and polls the Vidu API for completion, mapping raw Vidu states to normalized statuses (pending, running, succeeded, failed) [src/models/vidu.py:122-154]().
- **Parameter Mapping**: Handles parameters like `duration`, `resolution`, `aspect_ratio`, `seed`, `style`, `bgm`, and `movement_amplitude` [src/models/vidu.py:83-86]().

### Doubao Adapter

While not explicitly detailed in the provided `src/models` files, the `EnvConfigDialog.tsx` frontend component indicates support for Doubao through `DOUBAO_API_KEY` and `DOUBAO_PROVIDER_MODE` environment variables. This suggests a similar adapter structure exists for Doubao, likely handling T2V/I2V generation and media transport.

### Qwen-VL Adapter (`src/models/qwen_vl.py`)

The `QwenVLModel` is a specialized adapter for Qwen-VL models, primarily used for prompt optimization, particularly for I2V scenarios.

Key features:
- **Prompt Optimization**: The `optimize_prompt` method takes an image path and an original prompt, using the Qwen-VL model to generate a more detailed and complete prompt based on the image content [src/models/qwen_vl.py:71-111]().
- **OpenAI-Compatible API**: It leverages the `openai` Python client to interact with DashScope's OpenAI-compatible endpoint for Qwen-VL models [src/models/qwen_vl.py:53-65]().
- **Image Encoding**: Converts local images to base64 `data:` URIs for inclusion in the API request [src/models/qwen_vl.py:66-69]().
- **System Prompt**: Uses a detailed `I2V_OPTIMIZATION_PROMPT` to guide the Qwen-VL model in structuring the optimized prompt [src/models/qwen_vl.py:11-37]().

### LLM Adapter (`src/apps/comic_gen/llm_adapter.py`)

The `LLMAdapter` provides a unified interface for general LLM calls, supporting both DashScope and OpenAI-compatible APIs. While not a generation model adapter itself, it's crucial for prompt polishing and other text-based LLM interactions within the ComicGen pipeline.

Key features:
- **Provider Selection**: Configurable via `LLM_PROVIDER` environment variable (`dashscope` or `openai`) [src/apps/comic_gen/llm_adapter.py:27-28]().
- **OpenAI Client Compatibility**: Uses the `openai` package, adapting `base_url` and `api_key` based on the selected provider [src/apps/comic_gen/llm_adapter.py:49-58]().
- **DashScope Model Fallback**: For DashScope, it implements a fallback chain for models (e.g., `qwen3.7-plus` -> `qwen3.6-plus` -> `qwen-plus`) to ensure resilience against model unavailability [src/apps/comic_gen/llm_adapter.py:65-66, 101-124]().
- **Chat Completion**: Provides a `chat` method for sending messages and receiving responses, with optional model overrides and response format constraints [src/apps/comic_gen/llm_adapter.py:73-85](). This adapter is used by the `PromptConfigModal` for prompt polishing [frontend/src/components/project/PromptConfigModal.tsx:140-151]().

### Provider Adapter Architecture
```mermaid
graph TD
    A[LumenX Backend] --> B{ModelFactory.create_model()};
    B --> C[WanxModel];
    B --> D[MuleRouterVideoModel];
    B --> E[MuleRouterImageModel];
    B --> F[KlingModel];
    B --> G[ViduModel];
    B --> H[QwenVLModel];
    B --> I[LLMAdapter];

    C -- T2V/I2V/R2V --> C1[DashScope API];
    D -- T2V/I2V/R2V --> D1[MuleRouter HTTP API];
    D -- T2V/I2V/R2V --> D2[MuleRun CLI];
    E -- T2I/I2I --> E1[MuleRouter HTTP API];
    E -- T2I/I2I --> E2[MuleRun CLI];
    F -- T2V/I2V --> F1[Kling API];
    G -- T2V/I2V --> G1[Vidu API];
    H -- Prompt Optimization --> H1[DashScope OpenAI-Compatible API];
    I -- Chat Completion --> I1[DashScope OpenAI-Compatible API];
    I -- Chat Completion --> I2[OpenAI-Compatible API];

    subgraph Media Handling
        C -- resolve_media_input --> M1[OSSImageUploader];
        C -- _create_dashscope_temp_url --> M2[DashScope Temp Storage];
        F -- resolve_media_input --> M1;
        G -- resolve_media_input --> M1;
        H -- _encode_image_to_base64 --> M3[Base64 Encoding];
    end

    M1 -- Upload/Sign URL --> C1;
    M1 -- Upload/Sign URL --> F1;
    M1 -- Upload/Sign URL --> G1;
    M2 -- oss:// URL --> C1;
    M3 -- data: URI --> H1;
```
Sources:
- [src/models/factory.py:6-22]()
- [src/models/wanx.py:22-180]()
- [src/models/image.py:43-168]()
- [src/models/mulerouter.py:1-195]()
- [src/models/kling.py:24-186]()
- [src/models/vidu.py:25-185]()
- [src/models/qwen_vl.py:40-111]()
- [src/apps/comic_gen/llm_adapter.py:24-144]()
- [src/utils/oss_utils.py]()
- [src/utils/provider_media.py]()

## Media Reference Handling

A critical aspect of provider adapters is managing media references (images, videos, audio) for input to AI models. Different providers and even different models within the same provider may have varying requirements for how media is supplied:
- **Direct URL**: Some APIs accept publicly accessible HTTP/HTTPS URLs.
- **Base64 Encoding**: For smaller files, some APIs allow embedding the media directly in the request body as a base64-encoded string (e.g., `data:image/png;base64,...`).
- **Provider-Specific Temporary Storage**: Providers like DashScope offer temporary storage (often OSS-backed) where users can upload files and receive a provider-specific reference (e.g., `oss://...`) to include in the API request. This is handled by `WanxModel._create_dashscope_temp_url` [src/models/wanx.py:142-180]().
- **LumenX OSS Integration**: If LumenX is configured with OSS (via `OSS_BUCKET_NAME`, `OSS_ENDPOINT`, etc. in `.env.example` [/.env.example:8-11]()), local files can be uploaded to LumenX's own OSS bucket, and a signed URL is generated for the provider. This is managed by `src/utils/oss_utils.py` and integrated via `src/utils/provider_media.py`.

The `src/utils/provider_media.py` module (not fully detailed here but referenced extensively) plays a central role in abstracting this complexity. It provides `resolve_media_input` and `resolve_media_inputs` functions that intelligently determine the best way to transport media based on the model, backend, and available configurations (e.g., whether OSS is configured, or if a provider-specific temporary upload mechanism is needed).

For example, `WanxModel` uses `_resolve_sdk_image_input` to handle image inputs, which in turn calls `resolve_media_input` [src/models/wanx.py:108-114](). If OSS is not configured, it falls back to `_create_dashscope_temp_url` to upload to DashScope's internal storage [tests/test_wanx_provider_media.py:88-98](). Similarly, `KlingModel` and `ViduModel` use `_resolve_vendor_image_input` which relies on `resolve_media_input` and `OSSImageUploader` [src/models/kling.py:77-83](), [src/models/vidu.py:71-77]().

## Asynchronous Polling

Many AI generation tasks (especially video) are asynchronous. Provider adapters implement polling mechanisms to wait for task completion. This typically involves:
1. Submitting an initial request to start the generation task, which returns a `task_id`.
2. Periodically making `GET` requests to a status endpoint using the `task_id`.
3. Checking the status in the response and continuing to poll until the status indicates `succeeded` or `failed`.
4. Retrieving the final media URL upon success and downloading the content.
5. Implementing timeouts to prevent indefinite waiting.

Examples of polling logic can be seen in:
- `MuleRouterVideoModel.generate` [src/models/mulerouter.py:300-329]()
- `KlingModel.generate` [src/models/kling.py:157-177]()
- `ViduModel.generate` [src/models/vidu.py:122-154]()
- `WanxModel.generate` (via `_poll_dashscope_task`) [src/models/wanx.py:300-329]()

## Environment Configuration

Provider adapters rely heavily on environment variables for API keys, access keys, and endpoint overrides. The `EnvConfigDialog.tsx` frontend component allows users to configure these settings, which are then stored and accessed by the backend.

Relevant environment variables include:
- `DASHSCOPE_API_KEY` [/.env.example:2]()
- `ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET` (for OSS) [/.env.example:5-6]()
- `KLING_ACCESS_KEY`, `KLING_SECRET_KEY` [/.env.example:13-14]()
- `VIDU_API_KEY` [/.env.example:18]()
- `MULEROUTER_API_KEY` [/.env.example:26]()
- `LLM_PROVIDER`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL` (for LLMAdapter) [/.env.example:31-50]()
- Provider-specific base URL overrides (e.g., `DASHSCOPE_BASE_URL`, `KLING_BASE_URL`, `VIDU_BASE_URL`, `MULEROUTER_BASE_URL`) [/.env.example:60-63]()

The `EnvConfigDialog` also allows setting `_PROVIDER_MODE` (e.g., `KLING_PROVIDER_MODE`) to `dashscope` or `vendor`, indicating whether to route requests through DashScope's proxy or directly to the vendor API [frontend/src/components/project/EnvConfigDialog.tsx:22-24, 47-49]().

Sources:
- [src/models/mulerouter.py:1-195]()
- [src/models/wanx.py:1-180]()
- [src/models/kling.py:1-186]()
- [src/models/vidu.py:1-185]()
- [src/models/qwen_vl.py:1-111]()
- [src/models/image.py:1-168]()
- [src/models/factory.py:1-22]()
- [src/apps/comic_gen/llm_adapter.py:1-144]()
- [frontend/src/components/project/EnvConfigDialog.tsx:1-189]()
- [/.env.example:1-63]()

---

# Page: Provider Registry, Media Refs and Endpoints

# Provider Registry, Media Refs and Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/__tests__/video-params.test.ts
- src/config.py
- src/utils/__init__.py
- src/utils/endpoints.py
- src/utils/provider_media.py
- src/utils/provider_registry.py
- tests/test_image_provider_media.py
- tests/test_local_only_flow.py
- tests/test_provider_media.py
- tests/test_provider_registry.py
- tests/test_wan26_image_refs.py

</details>



This page details the mechanisms LumenX uses to abstract AI provider interactions, specifically focusing on how provider capabilities, credentials, endpoint overrides, and media reference transport (URLs, Base64, or OSS object keys) are resolved. It covers the core Python modules `src/utils/provider_registry.py`, `src/utils/provider_media.py`, `src/utils/media_refs.py` (implicitly, as `provider_media.py` depends on it), and `src/utils/endpoints.py`, along with their associated tests.

## Provider Registry

The `ProviderRegistry` class [src/utils/provider_registry.py:22-63]() is a central component for managing AI model provider configurations. It allows LumenX to dynamically determine which backend (e.g., "dashscope", "vendor", "mulerouter") should handle a request for a given model family, and how media inputs should be processed for that backend.

### `ProviderFamilyConfig`

Each AI model family is defined by a `ProviderFamilyConfig` dataclass [src/utils/provider_registry.py:10-20](). This configuration includes:
*   `model_family`: A prefix used to identify models belonging to this family (e.g., "wan2.7-", "kling-").
*   `backend_default`: The default backend to use for this family (e.g., "dashscope").
*   `backend_env_key`: An optional environment variable key (e.g., "KLING_PROVIDER_MODE") that can override the `backend_default`.
*   `credential_sources`: A dictionary mapping backend names to tuples of environment variable keys for credentials (e.g., `{"dashscope": ("DASHSCOPE_API_KEY",)}`).
*   `supported_modalities`: A tuple of modalities supported by this family (e.g., "t2i", "i2v").
*   `image_input_mode`, `audio_input_mode`, `reference_video_input_mode`: Dictionaries specifying how media inputs for each modality should be handled for different backends (e.g., "dashscope_multimodal_message", "kling_vendor_base64_image").

The `DEFAULT_PROVIDER_FAMILIES` tuple [src/utils/provider_registry.py:65-275]() defines the out-of-the-box configurations for various model families like WanX, Kling, Vidu, and Qwen.

### `ProviderRegistry` Class

The `ProviderRegistry` class [src/utils/provider_registry.py:22-63]() manages these `ProviderFamilyConfig` instances.
*   `register_family(config: ProviderFamilyConfig)` [src/utils/provider_registry.py:30-42()]: Adds a new provider family configuration to the registry. It performs basic validation on the `model_family` and `backend_default`.
*   `get_family_config(model_name: str)` [src/utils/provider_registry.py:43-51()]: Given a `model_name`, it finds the most specific `ProviderFamilyConfig` by matching prefixes. For example, "wan2.7-t2i" would match "wan2.7-" before "wan2-".
*   `resolve_backend(model_name: str, env: Optional[Mapping[str, str]] = None)` [src/utils/provider_registry.py:53-63()]: Determines the active backend for a given `model_name`. It first checks if an environment variable specified by `backend_env_key` overrides the default. If the environment variable is set to a supported backend, that backend is used; otherwise, it falls back to the `backend_default`.

The `get_default_provider_registry()` function [src/utils/provider_registry.py:273-275]() initializes a `ProviderRegistry` with the `DEFAULT_PROVIDER_FAMILIES`.

### Provider Routing Logic

The routing logic prioritizes environment variables for overriding backend selection. For example, for a Kling model, `KLING_PROVIDER_MODE` environment variable can switch between "dashscope" and "vendor" backends [src/utils/provider_registry.py:120-121](). If an invalid mode is specified, it defaults to the `backend_default` [tests/test_provider_registry.py:53-56]().

#### Provider Registry Diagram

```mermaid
graph TD
    subgraph "Provider Registry (src/utils/provider_registry.py)"
        A[ProviderRegistry] --> B{get_family_config(model_name)}
        B --> C{Resolve model_family prefix}
        C --> D[ProviderFamilyConfig]
        D --> E{resolve_backend(model_name, env)}
        E --> F{Check backend_env_key in env}
        F -- "Env var set & valid" --> G[Return env-specified backend]
        F -- "Env var unset or invalid" --> H[Return backend_default]
        D -- "Contains" --> I[credential_sources]
        D -- "Contains" --> J[supported_modalities]
        D -- "Contains" --> K[image_input_mode]
        D -- "Contains" --> L[audio_input_mode]
        D -- "Contains" --> M[reference_video_input_mode]
    end

    subgraph "Environment"
        N[os.environ]
    end

    F -- "Reads from" --> N
```
Sources:
* `src/utils/provider_registry.py`
* `tests/test_provider_registry.py`

## Media Reference Resolution

The `src/utils/provider_media.py` module is responsible for resolving various types of media references (local paths, remote URLs, data URIs, OSS object keys) into a format suitable for a specific AI provider backend and modality. This is crucial because different providers and even different modalities within the same provider may expect media inputs in different forms (e.g., a direct URL, a Base64 encoded string, or a special OSS resource identifier).

### `ResolvedMediaInput`

The `ResolvedMediaInput` dataclass [src/utils/provider_media.py:29-39]() encapsulates the result of media resolution:
*   `value`: The actual string to be sent to the provider (e.g., a signed URL, a Base64 string).
*   `headers`: Any HTTP headers required by the provider for this media input (e.g., `X-DashScope-OssResourceResolve`).
*   `source_ref`: The original media reference string.
*   `media_ref_type`: The classified type of the original media reference (e.g., `MEDIA_REF_LOCAL_PATH`).

### Key Functions

*   `_normalize_modality(modality: str)` [src/utils/provider_media.py:41-46()]: Standardizes modality strings (e.g., "image", "audio", "video", "reference_video").
*   `_mode_for_modality(family_config, backend: str, modality: str)` [src/utils/provider_media.py:48-61()]: Retrieves the specific input mode string (e.g., "dashscope_multimodal_message", "kling_vendor_base64_image") from the `ProviderFamilyConfig` for a given backend and modality.
*   `_encode_image_as_data_uri(local_path: str)` [src/utils/provider_media.py:64-70()]: Reads a local image file and encodes it as a Base64 data URI.
*   `_encode_local_file_base64(local_path: str)` [src/utils/provider_media.py:73-75()]: Reads a local file and encodes its raw bytes as a Base64 string.
*   `_signed_url_from_object_key(ref: str, uploader)` [src/utils/provider_media.py:85-88()]: If an OSS uploader is configured, it generates a signed URL for an OSS object key.
*   `_upload_then_sign(local_path: str, uploader, sub_path: str = _DASHSCOPE_TEMP_SUB_PATH)` [src/utils/provider_media.py:90-97()]: Uploads a local file to OSS and then generates a signed URL for it.

### Resolution Logic (`resolve_media_input`)

The core logic resides in `resolve_media_input` [src/utils/provider_media.py:240-349](). This function takes a media reference, model name, backend, modality, an OSS uploader instance, and the project root, and returns a `ResolvedMediaInput`.

The resolution process is highly dependent on the `input_mode` defined in the `ProviderFamilyConfig` for the specific backend and modality.

#### Example: DashScope Image Input (`dashscope_multimodal_message`)

For DashScope image inputs, the system handles various reference types:
*   **Remote URL**: Passed through directly [src/utils/provider_media.py:115]().
*   **Data URI**: Passed through directly [src/utils/provider_media.py:117]().
*   **OSS Object Key**: If OSS is configured, a signed URL is generated [src/utils/provider_media.py:120-122](). If not, it raises an error.
*   **Local Path**: If OSS is configured, the file is uploaded and a signed URL is generated [src/utils/provider_media.py:130-132](). If OSS is not configured, the image is Base64 encoded into a data URI [src/utils/provider_media.py:133]().

#### Example: DashScope URL-based Media Input (`dashscope_temp_file_url`)

For other DashScope media types (audio, video), which expect URLs:
*   **Remote URL**: Passed through directly [src/utils/provider_media.py:154]().
*   **OSS Object Key**: If OSS is configured, a signed URL is generated [src/utils/provider_media.py:156-158]().
*   **Local Path**: If OSS is configured, the file is uploaded and a signed URL is generated [src/utils/provider_media.py:166-168](). If OSS is not configured, it requires a `dashscope_temp_url_resolver` callback to generate a temporary URL [src/utils/provider_media.py:170-174](). This resolver is responsible for making the local file accessible to DashScope, often by uploading it to a temporary storage. A special header `X-DashScope-OssResourceResolve: enable` is added if a temporary OSS URL is used [src/utils/provider_media.py:179]().

#### Example: Kling Vendor Base64 Image Input (`kling_vendor_base64_image`)

For Kling's vendor backend expecting Base64 images:
*   **Local Path**: The file is read and Base64 encoded directly [src/utils/provider_media.py:200-202]().
*   **Data URI**: The Base64 part of the data URI is extracted [src/utils/provider_media.py:204]().
*   Other URL types are not directly supported and will raise an error unless OSS is configured to convert them to a local path first.

The `resolve_media_inputs` function [src/utils/provider_media.py:342-349]() is a utility to resolve a list of media references.

### Media Reference Resolution Flow

```mermaid
graph TD
    A[Input: Media Reference (ref)] --> B{classify_media_ref(ref)}
    B --> C{ref_type: MEDIA_REF_LOCAL_PATH}
    B --> D{ref_type: MEDIA_REF_REMOTE_URL}
    B --> E{ref_type: MEDIA_REF_DATA_URI}
    B --> F{ref_type: MEDIA_REF_OBJECT_KEY}
    B --> G{ref_type: MEDIA_REF_BLOB_URL / UNKNOWN}

    C -- "Resolve local_path" --> C1[resolve_local_media_path(ref, project_root)]
    C1 --> H{Get input_mode for backend/modality}

    D --> H
    E --> H
    F --> H
    G --> H

    H -- "dashscope_multimodal_message" --> I{OSS Configured?}
    I -- Yes --> J[Upload local/object_key to OSS, get signed URL]
    I -- No --> K[Encode local as data URI; Error for object_key]
    J --> L[ResolvedMediaInput (signed URL)]
    K --> L

    H -- "dashscope_temp_file_url" --> M{OSS Configured?}
    M -- Yes --> N[Upload local/object_key to OSS, get signed URL]
    M -- No --> O{dashscope_temp_url_resolver provided?}
    O -- Yes --> P[Call resolver for local_path, get temp URL]
    O -- No --> Q[Error: OSS or resolver required]
    N --> R[ResolvedMediaInput (signed URL), add X-DashScope-OssResourceResolve header]
    P --> R
    Q --> S[Error]

    H -- "kling_vendor_base64_image" --> T[Encode local as plain Base64; Extract from data URI]
    T --> U[ResolvedMediaInput (Base64 string)]

    H -- "vidu_vendor_image_url" --> V{OSS Configured?}
    V -- Yes --> W[Upload local to OSS, get signed URL]
    V -- No --> X[Error: URL-compatible source required]
    W --> Y[ResolvedMediaInput (signed URL)]
    X --> S

    L --> Z[Return ResolvedMediaInput]
    R --> Z
    U --> Z
    Y --> Z
    S --> Z

    subgraph "src/utils/provider_media.py"
        B
        C
        D
        E
        F
        G
        H
        I
        J
        K
        L
        M
        N
        O
        P
        Q
        R
        S
        T
        U
        V
        W
        X
        Y
        Z
    end

    subgraph "src/utils/media_refs.py"
        B
        C1
    end

    subgraph "src/utils/oss_utils.py"
        J
        N
        W
    end
```
Sources:
* `src/utils/provider_media.py`
* `src/utils/media_refs.py`
* `tests/test_provider_media.py`
* `tests/test_local_only_flow.py`
* `tests/test_image_provider_media.py`
* `tests/test_wan26_image_refs.py`

## Endpoints

The `src/utils/endpoints.py` module provides a simple utility for resolving base URLs for various AI providers.

*   `PROVIDER_DEFAULTS` [src/utils/endpoints.py:4-9()]: A dictionary mapping provider keys (e.g., "DASHSCOPE", "KLING") to their default base URLs.
*   `get_provider_base_url(provider: str, default: str = None)` [src/utils/endpoints.py:12-21()]: This function retrieves the base URL for a given provider. It first checks for an environment variable named `{PROVIDER}_BASE_URL` (e.g., `KLING_BASE_URL`). If the environment variable is set, its value is used. Otherwise, it falls back to the `default` parameter if provided, or to the value in `PROVIDER_DEFAULTS`. This allows for easy overriding of provider endpoints via environment variables, which is useful for testing or custom deployments.

```mermaid
graph TD
    A[Call get_provider_base_url(provider_key)] --> B{Construct env_key: {PROVIDER_KEY}_BASE_URL}
    B --> C{Check os.getenv(env_key)}
    C -- "Env var found" --> D[Return env var value (stripped)]
    C -- "Env var not found" --> E{Is 'default' parameter provided?}
    E -- Yes --> F[Return 'default' parameter value (stripped)]
    E -- No --> G{Look up provider_key in PROVIDER_DEFAULTS}
    G -- "Key found" --> H[Return default URL from PROVIDER_DEFAULTS (stripped)]
    G -- "Key not found" --> I[Return empty string]

    subgraph "src/utils/endpoints.py"
        A
        B
        C
        D
        E
        F
        G
        H
        I
    end

    subgraph "Environment"
        J[os.environ]
    end

    C -- "Reads from" --> J
```
Sources:
* `src/utils/endpoints.py`
* `src/config.py`

---

# Page: OSS Storage Integration

# OSS Storage Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/utils/media_refs.py
- src/utils/oss_utils.py
- tests/test_media_refs.py

</details>



This page documents how LumenX Studio uses Alibaba Cloud Object Storage Service (OSS) for storing and serving generated assets. It covers the `OSSImageUploader` class, URL signing strategy, the `sign_oss_urls_in_data` pipeline, and the operational scripts. For how generated images are produced before being uploaded, see [Image Generation (2.5)]() and [Video Generation (2.6)](). For how the API layer uses these utilities to sign responses, see [REST API Endpoints (2.3)]().

---

## Overview

LumenX Studio operates in one of two storage modes:

| Mode | When Active | Asset References Stored As | Served Via |
|---|---|---|---|
| **Local** | OSS env vars not set | Relative local paths (`assets/...`) | FastAPI `StaticFiles` at `/files/` |
| **OSS** | All 4 env vars present | OSS Object Keys (`lumenx/...`) | Signed HTTPS URLs (per-request) |

The design principle is **Private OSS with Dynamic Signing**: assets are stored in a private bucket, and time-limited signed URLs are generated on demand — never stored permanently. The frontend always receives signed URLs, never raw Object Keys.

Sources: [src/utils/oss_utils.py:1-14](), [src/apps/comic_gen/api.py:56-69]()

---

## Environment Variables

The following variables must be set for OSS mode to activate:

| Variable | Purpose |
|---|---|
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | Alibaba Cloud credential |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | Alibaba Cloud credential |
| `OSS_ENDPOINT` | Bucket endpoint (e.g., `oss-cn-hangzhou.aliyuncs.com`) |
| `OSS_BUCKET_NAME` | Target bucket name |
| `OSS_BASE_PATH` | Key prefix, defaults to `lumenx` |
| `OSS_ENABLE` | Boolean flag to enable/disable OSS uploads. Defaults to `True` if unset. |

The `is_oss_configured()` function in `oss_utils.py` checks that all four required variables are present. The `is_oss_enabled()` function checks the `OSS_ENABLE` flag.

Sources: [src/utils/oss_utils.py:16-24](), [src/utils/oss_utils.py:29-41](), [src/apps/comic_gen/api.py:258-265]()

---

## OSSImageUploader

`OSSImageUploader` is the central class for all OSS operations, located in [src/utils/oss_utils.py:66-335]().

### Singleton Pattern

The class uses `__new__` to implement a process-wide singleton, reusing the same `oss2.Bucket` connection. The URL cache (`_url_cache`) is also held on the instance.

```python
OSSImageUploader()      # always returns the same instance
OSSImageUploader.reset_instance()  # forces re-initialization (used when credentials change)
```

`reset_instance()` is called by the `/config/env` POST endpoint whenever the user updates credentials at runtime.

Sources: [src/utils/oss_utils.py:78-85](), [src/utils/oss_utils.py:123-126](), [src/apps/comic_gen/api.py:381-386]()

### Initialization

On first instantiation, `__init__` reads the five environment variables and calls `oss2.Bucket()` with a 5-second connection timeout. If any credential is missing, `self.bucket` is set to `None` and `is_configured` returns `False`. Debug prints are included for terminal output during initialization.

Sources: [src/utils/oss_utils.py:87-121]()

### Core Methods

**`upload_file(local_path, sub_path, custom_filename)`** [src/utils/oss_utils.py:145-197]()

Uploads a local file and returns its **Object Key** (not a URL). The key is assembled as:

```
{base_path}/{sub_path}/{filename}
```

Example: `lumenx/proj_abc/storyboard/frame_001_v1.png`

The upload is skipped if `is_oss_enabled()` returns `False`. It also includes a security check to ensure that only files within the `output/` directory or system temporary directory can be uploaded, preventing path traversal vulnerabilities. Returns `None` on failure; callers must handle this gracefully.

Sources: [src/utils/oss_utils.py:145-197]()

**`generate_signed_url(object_key, expires)`** [src/utils/oss_utils.py:199-231]()

Calls `oss2.Bucket.sign_url('GET', object_key, expires)` and caches the result. The cache key is `(object_key, expires)`. A cached URL is reused if at least 10 minutes of validity remain (`expires - 600` seconds since generation).

Sources: [src/utils/oss_utils.py:199-231]()

**`sign_url_for_display(object_key)`** [src/utils/oss_utils.py:233-237]()

Wrapper with TTL = `SIGN_URL_EXPIRES_DISPLAY = 7200` seconds (2 hours). Used for URLs returned to the frontend.

Sources: [src/utils/oss_utils.py:14](), [src/utils/oss_utils.py:233-237]()

**`sign_url_for_api(object_key)`** [src/utils/oss_utils.py:241-243]()

Wrapper with TTL = `SIGN_URL_EXPIRES_API = 1800` seconds (30 minutes). Used when passing reference image or video URLs to external AI APIs (Dashscope).

Sources: [src/utils/oss_utils.py:15](), [src/utils/oss_utils.py:241-243]()

**`is_configured`** (property) [src/utils/oss_utils.py:129-132]()

Returns `True` iff `self.bucket is not None`.

Sources: [src/utils/oss_utils.py:129-132]()

**Legacy methods** [src/utils/oss_utils.py:254-272]()

`upload_image()` and `upload_video()` are thin wrappers over `upload_file()` with preset `sub_path` values. `get_oss_url()` delegates to `sign_url_for_display()`.

Sources: [src/utils/oss_utils.py:254-272]()

### Method Summary

```mermaid
classDiagram
    class OSSImageUploader {
        -_instance
        -_initialized
        -_url_cache
        -access_key_id
        -access_key_secret
        -endpoint
        -bucket_name
        -base_path
        -auth
        -bucket
        +__new__()
        +__init__()
        +reset_instance()
        +is_configured
        -_build_object_key(sub_path, filename)
        +upload_file(local_path, sub_path, custom_filename) Optional[str]
        +generate_signed_url(object_key, expires) Optional[str]
        +sign_url_for_display(object_key) Optional[str]
        +sign_url_for_api(object_key) Optional[str]
        +object_exists(object_key) bool
        +upload_image(local_path, project_id, image_id, variant_id) Optional[str]
        +upload_video(local_path, project_id, video_id, variant_id) Optional[str]
        +get_oss_url(object_key) Optional[str]
    }
```
**Diagram: OSSImageUploader Class Methods**

Sources: [src/utils/oss_utils.py:66-335]()

---

## Module-Level Utilities

### `is_oss_configured()`

[src/utils/oss_utils.py:18-24]()

Checks if the necessary environment variables (`ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`, `OSS_ENDPOINT`, `OSS_BUCKET_NAME`) are set.

Sources: [src/utils/oss_utils.py:18-24]()

### `is_oss_enabled()`

[src/utils/oss_utils.py:29-41]()

Checks the `OSS_ENABLE` environment variable. If unset, it defaults to `True`. If set to "false", "0", "no", or "off" (case-insensitive), it returns `False`, disabling new OSS uploads.

Sources: [src/utils/oss_utils.py:29-41]()

### `get_oss_base_path()`

[src/utils/oss_utils.py:44-47]()

Retrieves the `OSS_BASE_PATH` from environment variables, defaulting to `"lumenx"` if not set.

Sources: [src/utils/oss_utils.py:44-47]()

### `is_object_key(value)`

[src/utils/oss_utils.py:49-56]()

Determines whether a string is an OSS Object Key (as opposed to a full URL, `blob:`, `data:`, or local path). This function leverages `classify_media_ref` from `src/utils/media_refs.py`.

Sources: [src/utils/oss_utils.py:49-56](), [src/utils/media_refs.py:47-82]()

### `is_local_path(value)`

[src/utils/oss_utils.py:58-63]()

Determines whether a string is a local file path, also using `classify_media_ref`.

Sources: [src/utils/oss_utils.py:58-63](), [src/utils/media_refs.py:47-82]()

### `sign_oss_urls_in_data(data, uploader)`

[src/utils/oss_utils.py:275-310]()

Recursively walks a nested dict/list structure and converts every string that `is_object_key()` identifies into a signed URL via `sign_url_for_display()`. This is called by `signed_response()` in `api.py` before every API response is returned to the frontend.

Sources: [src/utils/oss_utils.py:275-310]()

### `convert_local_path_to_object_key(local_path, project_id)`

[src/utils/oss_utils.py:313-330]()

Converts a local relative path to the OSS Object Key format, optionally scoping it under a project ID.

Sources: [src/utils/oss_utils.py:313-330]()

---

## Data Flow Diagrams

### Object Key Lifecycle

**Diagram: Asset upload and signed URL delivery**

```mermaid
sequenceDiagram
    participant "Generator" as gen
    participant "OSSImageUploader" as oss
    participant "OSS Bucket" as bucket
    participant "API (api.py)" as api
    participant "Frontend" as fe

    gen->>gen: "Generate asset to output/..."
    gen->>oss: "upload_file(local_path, sub_path)"
    alt OSS Enabled
        oss->>bucket: "put_object(object_key, file)"
        bucket-->>oss: "HTTP 200"
        oss-->>gen: "object_key (e.g. lumenx/storyboard/frame.png)"
    else OSS Disabled
        oss-->>gen: "None (caller uses local_path)"
    end
    gen->>gen: "Store object_key or local_path in model field"
    fe->>api: "GET /projects/{id}"
    api->>api: "signed_response(script)"
    api->>api: "sign_oss_urls_in_data(data, uploader)"
    api->>oss: "sign_url_for_display(object_key)"
    oss->>oss: "Check _url_cache"
    oss->>bucket: "sign_url('GET', key, 7200)"
    bucket-->>oss: "signed https://... URL"
    oss-->>api: "signed URL"
    api-->>fe: "JSON with signed URLs (no Object Keys)"
```

Sources: [src/utils/oss_utils.py:145-310](), [src/apps/comic_gen/api.py:93-117]()

---

### AI API Reference Image Flow

**Diagram: Signing Object Keys for external AI API calls**

```mermaid
flowchart TD
    A["ref_image_path value"] --> B{"is local file?"}
    B -->|"os.path.exists"| C["upload_file(path, 'temp/ref_images')"]
    C --> D["sign_url_for_api(object_key)"]
    B -->|"starts with http"| E["use as-is"]
    B -->|"is_object_key(path)"| F["sign_url_for_api(path)"]
    D --> G["signed URL, 30-min TTL"]
    F --> G
    G --> H["Add to AI API payload"]
    E --> H
```

Sources: [src/models/image.py:200-238](), [src/models/wanx.py:79-111]()

---

### Signed Response Pipeline

**Diagram: signed_response and sign_oss_urls_in_data call chain**

```mermaid
flowchart LR
    endpoint["FastAPI endpoint handler"] --> sr["signed_response(data)"]
    sr --> pd["model_dump() if Pydantic"]
    pd --> check{"uploader.is_configured?"}
    check -->|"No"| jr1["JSONResponse(data)"]
    check -->|"Yes"| su["sign_oss_urls_in_data(data, uploader)"]
    su --> pv["process_value(value)"]
    pv --> isk{"is_object_key(value)?"}
    isk -->|"Yes"| sd["sign_url_for_display(object_key)"]
    isk -->|"No, dict"| rec1["recurse keys"]
    isk -->|"No, list"| rec2["recurse items"]
    isk -->|"No, other"| pass["pass through"]
    sd --> jr2["JSONResponse(signed_data)"]
    rec1 --> jr2
    rec2 --> jr2
    pass --> jr2
```

Sources: [src/apps/comic_gen/api.py:93-117](), [src/utils/oss_utils.py:275-310]()

---

## OSS Usage Across Subsystems

| Subsystem | File | Upload Sub-path | Signing Mode |
|---|---|---|---|
| Asset generation | `assets.py` | `assets/characters`, `assets/scenes`, `assets/props` | `sign_url_for_api` (ref images) |
| Storyboard rendering | `storyboard.py` | `storyboard` | Upload + store Object Key |
| I2V / R2V video input | `wanx.py` | `temp/i2v_input`, `temp/r2v_input` | `sign_url_for_api` |
| Image I2I reference | `image.py` | `temp/ref_images` | `sign_url_for_api` |
| User file uploads | `api.py` | `assets` (via `upload_image`) | `sign_url_for_display` |
| API responses | `api.py` | — | `sign_oss_urls_in_data` |

Sources: [src/apps/comic_gen/storyboard.py:202-224](), [src/models/wanx.py:79-175](), [src/models/image.py:200-240](), [src/apps/comic_gen/api.py:130-148]()

---

## Local vs. OSS Mode

When OSS is not configured, the backend falls back to local filesystem storage:

- Generated files are written to `output/` subdirectories.
- `StaticFiles` mounts in `api.py` serve these files at paths like `/files/assets/...`, `/files/video/...`.
- Asset URLs stored in `projects.json` are relative paths such as `assets/characters/foo.png`.

When OSS is configured:

- After local generation, files are uploaded and the relative path is replaced with the Object Key.
- Object Keys are stored in `projects.json` and all model fields.
- Every API response automatically converts Object Keys to signed URLs via `signed_response()`.

The `/debug/config` endpoint exposes the current OSS configuration state and is useful for diagnosing misconfigured environments.

Sources: [src/apps/comic_gen/api.py:56-91](), [src/utils/oss_utils.py:16-30]()

---

## URL Cache

`_url_cache` is a dict on the singleton instance. Its structure:

```python
_url_cache: Dict[Tuple[str, int], Tuple[str, float]]
              # (object_key, expires) -> (signed_url, generation_timestamp)
```

A cache hit occurs when `now - timestamp < (expires - 600)`, i.e., the cached URL still has at least 10 minutes of validity. This prevents unnecessary re-signing on repeated API calls for the same object.

Sources: [src/utils/oss_utils.py:84](), [src/utils/oss_utils.py:215-227]()

---

## Credential Hot-Reload

When the user saves new OSS credentials through the frontend settings UI, the `/config/env` POST endpoint:

1. Updates `os.environ` with the new values.
2. Saves the values to `.env` (dev) or `~/.lumen-x/config.json` (packaged).
3. Calls `OSSImageUploader.reset_instance()`, setting `_instance = None`.

The next call to `OSSImageUploader()` creates a fresh instance reading the updated env vars.

Sources: [src/apps/comic_gen/api.py:364-392](), [src/utils/oss_utils.py:123-126]()

---

## Utility Scripts

### `scripts/check_oss.py`

[scripts/check_oss.py:1-27]()

A standalone diagnostic script. Loads `.env`, constructs an `oss2.Bucket` directly, and checks whether a hard-coded test Object Key exists. If not found, it lists the first five objects in the bucket. Useful for verifying bucket access and confirming the correct `OSS_BASE_PATH`.

Sources: [scripts/check_oss.py:1-27]()

### `scripts/migrate_assets_to_oss.py`

[scripts/migrate_assets_to_oss.py:1-176]()

A one-time migration script for projects that were created before OSS was configured. It:

1. Loads `output/projects.json`.
2. Recursively finds all string values that are local paths or Object Keys not present in OSS (`is_migratable_path()`).
3. Uploads each file to the appropriate sub-path (`assets/characters`, `storyboard`, `videos`, etc.) via `OSSImageUploader.upload_file()`.
4. Replaces the value with the returned Object Key.
5. Backs up the original `projects.json` and writes the updated version.

Run this once after enabling OSS on an existing installation.

Sources: [scripts/migrate_assets_to_oss.py:1-176]()

---

## Object Key Format Reference

```
{OSS_BASE_PATH}/{sub_path}/{filename}
```

| Component | Example |
|---|---|
| `OSS_BASE_PATH` | `lumenx` |
| `sub_path` for characters | `assets/characters` |
| `sub_path` for storyboard frames | `storyboard` |
| `sub_path` for I2V input (temp) | `temp/i2v_input` |
| `sub_path` for R2V references (temp) | `temp/r2v_input` |
| `sub_path` for reference images (temp) | `temp/ref_images` |
| Full example | `lumenx/storyboard/frame_abc_v1.png` |

Sources: [src/utils/oss_utils.py:147-157](), [src/apps/comic_gen/storyboard.py:212-218](), [src/models/wanx.py:84-87](), [src/models/image.py:213-216]()

---

# Page: Frontend

# Frontend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/app/globals.css
- frontend/src/app/layout.tsx
- frontend/src/app/page.tsx
- frontend/src/components/layout/TauriDragBar.tsx
- frontend/src/components/library/AssetInspector.tsx
- frontend/src/components/library/AssetLibraryPage.tsx
- frontend/src/components/library/NewLibraryAssetDialog.tsx
- frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts
- frontend/src/components/project/ProjectCard.tsx
- frontend/src/components/settings/SettingsPage.tsx
- frontend/src/lib/characterImage.ts

</details>



This page describes the top-level architecture of the LumenX Studio frontend: its technology stack, directory structure, application routing, global navigation, state management, API communication layer, internationalization, theming, and the feature modules. For details on individual workflow step components, see [Project Workspace and Pipeline Steps](#4.3). For the API client reference, see [State Management and API Client](#4.2). For the Zustand stores, see [State Management and API Client](#4.2).

---

## Technology Stack

The frontend is a **Next.js 14** single-page application using a static export strategy. It runs embedded inside the backend's static file server in production, and against a separate Next.js dev server in development.

| Technology | Role |
|---|---|
| Next.js 14 (`output: export`) | Framework; static HTML/JS export |
| React 18 | Component model |
| TypeScript | Type safety across the UI |
| Tailwind CSS | Utility-first styling |
| Zustand | Global state management |
| framer-motion | Sidebar and component animations |
| Axios | HTTP requests to the FastAPI backend |
| lucide-react | Icon set used throughout the UI |

Sources: [frontend/yarn.lock:676-684](), [frontend/src/app/layout.tsx:1-21]()

---

## Directory Structure

```
frontend/src/
├── app/
│   ├── layout.tsx          # Root layout; mounts EnvConfigChecker
│   ├── page.tsx            # Home screen; hash-based routing
│   └── globals.css         # Tailwind base + glassmorphism utilities
├── components/
│   ├── layout/
│   │   ├── AppShell.tsx            # Main application layout
│   │   ├── GlobalSidebar.tsx       # Global navigation
│   │   ├── PipelineSidebar.tsx     # Project-specific step navigation
│   │   └── TauriDragBar.tsx        # Desktop app drag area
│   ├── project/
│   │   ├── ProjectCard.tsx         # Displays project overview
│   │   ├── ProjectClient.tsx       # Dynamic project editor wrapper
│   │   ├── CreateProjectDialog.tsx # Dialog for new projects
│   │   └── EnvConfigDialog.tsx     # Dialog for environment configuration
│   ├── canvas/
│   │   └── CreativeCanvas.tsx      # Animated background
│   └── EnvConfigChecker.tsx        # Startup API key check
├── lib/
│   ├── api.ts              # All backend API calls
│   ├── modelCatalog.ts     # Frontend model catalog definitions
│   ├── transport.ts        # API transport logic
│   └── utils.ts            # getAssetUrl, cn helpers
└── store/
    ├── projectStore.ts     # Zustand store for project data
    ├── editorStore.ts      # Zustand store for script editor
    ├── settingsStore.ts    # Zustand store for user settings
    └── toastStore.ts       # Zustand store for toast notifications
```

Sources: [frontend/src/app/page.tsx:1-15](), [frontend/src/app/layout.tsx:1-21](), [frontend/src/lib/api.ts:1-27](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/editorStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10]()

---

## Application Shell and Routing

The frontend uses **hash-based routing** rather than Next.js file-system routing. This allows the statically exported build to be served from the backend's `/static` path without a separate routing server. The main application shell is orchestrated by `AppShell` [frontend/src/components/layout/AppShell.tsx]() which integrates global navigation and the main content area.

The `frontend/src/app/page.tsx` file acts as the primary router, dynamically loading different feature pages based on the URL hash.

**Routing logic in `page.tsx`:**
- On mount and on `hashchange`, the `Home` component inspects `window.location.hash`.
- It maps specific hash patterns to different components:
    - `#/project/{id}`: Renders `ProjectClient` [frontend/src/app/page.tsx:24]() for project-specific workflows.
    - `#/series/{id}`: Renders `SeriesDetailPage` [frontend/src/app/page.tsx:25]() for series management.
    - `#/library`: Renders `AssetLibraryPage` [frontend/src/app/page.tsx:28]() for global asset management.
    - `#/settings`: Renders `SettingsPage` [frontend/src/app/page.tsx:27]() for user and application settings.
    - `#/playground`: Renders `PlaygroundPage` [frontend/src/app/page.tsx:29]() for freeform generation.
    - `#/editor/{id}`: Renders `ScriptEditorShell` [frontend/src/app/page.tsx:30]() for script editing.
- If no specific hash matches, it renders the project home grid.

This means navigating to a specific feature is as simple as setting `window.location.hash`.

For details on the application shell, global sidebar, and theming, see [Application Shell, Routing and Theming](#4.1).

Sources: [frontend/src/app/page.tsx:1-30]()

**Application entry flow diagram:**

```mermaid
flowchart TD
    L["layout.tsx\n(RootLayout)"] --> P["page.tsx\n(Home Router)"]
    L --> TD["TauriDragBar"]
    L --> ECC["EnvConfigChecker"]
    P --> AS["AppShell"]
    AS --> GS["GlobalSidebar"]
    AS --> MainContent["Main Content Area"]

    MainContent -- "hash #/project/:id" --> PC["ProjectClient"]
    MainContent -- "hash #/series/:id" --> SD["SeriesDetailPage"]
    MainContent -- "hash #/library" --> AL["AssetLibraryPage"]
    MainContent -- "hash #/settings" --> SP["SettingsPage"]
    MainContent -- "hash #/playground" --> PP["PlaygroundPage"]
    MainContent -- "hash #/editor/:id" --> SES["ScriptEditorShell"]
    MainContent -- "default" --> HG["Home Grid\n(ProjectCard list)"]

    PC --> PSB["PipelineSidebar"]
    PC --> WM["Workflow Module Components"]

    HG --> CPD["CreateProjectDialog"]
    HG --> CSD["CreateSeriesDialog"]
    HG --> ECD["EnvConfigDialog"]
```

Sources: [frontend/src/app/page.tsx:1-30](), [frontend/src/app/layout.tsx:1-39](), [frontend/src/components/layout/TauriDragBar.tsx:1-28](), [frontend/src/components/EnvConfigChecker.tsx:1-49]()

---

## Global Sidebar Navigation

The `GlobalSidebar` [frontend/src/components/layout/GlobalSidebar.tsx]() provides top-level navigation to different sections of the application, such as Home, Library, Playground, and Settings. It is a persistent element of the `AppShell`.

For details, see [Application Shell, Routing and Theming](#4.1).

---

## State Management

LumenX Studio uses **Zustand** for global state management. Key stores include:
- `useProjectStore` [frontend/src/store/projectStore.ts]() for managing project data, series, and episodes.
- `editorStore` [frontend/src/store/editorStore.ts]() for the script editor's state.
- `useSettingsStore` [frontend/src/store/settingsStore.ts]() for user preferences like theme, language, and API keys.
- `desktopStore` [frontend/src/store/desktopStore.ts]() for desktop-specific application state.
- `toastStore` [frontend/src/store/toastStore.ts]() for displaying transient notifications.
- `usePlaygroundStore` [frontend/src/store/playgroundStore.ts]() for the Playground module's state.

State is persisted to browser `localStorage` via Zustand's `persist` middleware, ensuring that user preferences and project lists survive page reloads. The backend is treated as the authoritative source; `syncProjects()` in `page.tsx` fetches from the backend and calls `setProjects()` on mount.

For a full reference of all store properties and actions, see [State Management and API Client](#4.2).

Sources: [frontend/src/app/page.tsx:9](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10]()

---

## API Client and Transport

All HTTP communication with the FastAPI backend flows through [frontend/src/lib/api.ts](). There are two exported objects:

### `api` Object

Handles all non-CRUD operations: project management, asset generation, video tasks, audio, style, export, and environment config.

### `crudApi` Object

Handles fine-grained CRUD for entities managed within a project: characters, scenes, props, and storyboard frames.

### `API_URL` Resolution

The API base URL is resolved at runtime by `getApiUrl()` [frontend/src/lib/transport.ts:1-28]():

| Context | Detection | API URL |
|---|---|---|
| Development | `window.location.port === '3000'` or `'3001'` | `http://localhost:17177` |
| Production / packaged | Any other port | Same origin as the page |
| SSR (server-side, not used) | `typeof window === 'undefined'` | `http://localhost:17177` |
| Tauri | `isTauri()` [frontend/src/lib/transport.ts:1-28]() | `http://127.0.0.1:17177` |

For details on the API client, transport, and polling patterns, see [State Management and API Client](#4.2).

Sources: [frontend/src/lib/api.ts:6](), [frontend/src/lib/transport.ts:1-28]()

**API surface diagram:**

```mermaid
flowchart TD
    FE["Frontend Components"] -->|"import"| APITS["api.ts"]
    APITS --> APIURL["API_URL\n(getApiUrl from transport.ts)"]
    APIURL -->|"dev port 3000/3001"| DEV["http://hostname:17177"]
    APIURL -->|"production"| PROD["same origin"]
    APIURL -->|"Tauri"| TAURI["http://127.0.0.1:17177"]

    APITS --> APIOBJ["api object"]
    APITS --> CRUDOBJ["crudApi object"]

    APIOBJ --> PM["Project Management\ncreateProject, getProject,\ndeleteProject, reparseProject"]
    APIOBJ --> AM["Asset Management\ngenerateAsset, uploadAsset,\nselectAssetVariant, toggleAssetLock"]
    APIOBJ --> VT["Video Tasks\ncreateVideoTask, getTaskStatus"]
    APIOBJ --> SB["Storyboard\nanalyzeToStoryboard, renderFrame,\nrefineFramePrompt"]
    APIOBJ --> AU["Audio\ngenerateAudio, generateLineAudio,\nbindVoice, getVoices"]
    APIOBJ --> EX["Export\nexportProject, mergeVideos"]
    APIOBJ --> CF["Config\ngetEnvConfig, saveEnvConfig"]
    APIOBJ --> LL["Library\nlistLibraryAssets, createLibraryAsset, uploadLibraryImage"]

    CRUDOBJ --> CC["createCharacter / deleteCharacter"]
    CRUDOBJ --> CS["createScene / deleteScene"]
    CRUDOBJ --> CP["createProp / deleteProp"]
    CRUDOBJ --> CF2["createFrame / deleteFrame\ncopyFrame / reorderFrames"]
```

Sources: [frontend/src/lib/api.ts:49-586](), [frontend/src/lib/transport.ts:1-28]()

---

## Internationalization (i18n)

The frontend supports internationalization using `next-intl`. Messages are defined in JSON files (e.g., `en.json`, `zh.json`) and accessed via the `useTranslations` hook. The `SettingsPage` [frontend/src/components/settings/SettingsPage.tsx:5]() allows users to select their preferred language.

For details, see [Settings, Configuration UI and i18n](#4.7).

Sources: [frontend/src/components/settings/SettingsPage.tsx:5](), [frontend/src/app/page.tsx:21]()

---

## Theming

The UI uses a dark glassmorphism theme defined in [frontend/src/app/globals.css](). Five theme presets are available, including `atelier-dark` (default), `bridge-dark`, `brand-dark`, `atelier-light`, and `brand-light`. These themes are managed by CSS variables and applied via classes on the `<html>` element.

The `SettingsPage` [frontend/src/components/settings/SettingsPage.tsx:136-142]() allows users to select their preferred theme.

For details, see [Application Shell, Routing and Theming](#4.1).

Sources: [frontend/src/app/globals.css:1-160](), [frontend/src/components/settings/SettingsPage.tsx:136-142]()

---

## Feature Modules

The frontend is composed of several feature modules, each responsible for a specific part of the application's functionality. These modules are dynamically loaded by `page.tsx` based on the current hash route.

- **Project Workspace and Pipeline Steps**: Manages the core project workflow, including script editing, asset management, and video generation. For details, see [Project Workspace and Pipeline Steps](#4.3).
- **Script Editor**: A Tiptap-based editor for screenplays. For details, see [Script Editor](#4.4).
- **Playground (Freeform Studio)**: A studio for freeform AI content generation. For details, see [Playground (Freeform Studio)](#4.5).
- **Series, Projects and Asset Library**: Manages series-level settings, project creation, and the global asset library. For details, see [Series, Projects and Asset Library](#4.6).
- **Settings, Configuration UI and i18n**: Provides UI for application settings, API keys, model configuration, and language selection. For details, see [Settings, Configuration UI and i18n](#4.7).
- **Shared UI Components**: Reusable UI elements used across the application. For details, see [Shared UI Components](#4.8).

---

## Environment Configuration Check

On every page load, `EnvConfigChecker` [frontend/src/components/EnvConfigChecker.tsx:1-49]() calls `api.getEnvConfig()` to check whether critical API keys (e.g., `DASHSCOPE_API_KEY`, `ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`) are set. If any are missing, it opens the `EnvConfigDialog` in required mode, blocking the user until credentials are saved.

Sources: [frontend/src/components/EnvConfigChecker.tsx:20-42]()

---

## Module Interaction Overview

The diagram below maps frontend source files and key code entities to their roles in the overall system.

```mermaid
flowchart LR
    subgraph "Entry & Shell"
        LT["layout.tsx\nRootLayout"]
        P["page.tsx\nHome Router"]
        AS["AppShell.tsx"]
        GS["GlobalSidebar.tsx"]
        TD["TauriDragBar.tsx"]
        ECC["EnvConfigChecker.tsx"]
    end

    subgraph "State Management"
        PS["projectStore.ts\nuseProjectStore"]
        ES["editorStore.ts\neditorStore"]
        SS["settingsStore.ts\nuseSettingsStore"]
        DS["desktopStore.ts\ndesktopStore"]
        TS["toastStore.ts\ntoastStore"]
        PGS["playgroundStore.ts\nusePlaygroundStore"]
    end

    subgraph "API & Utils"
        APITS["api.ts\napi, crudApi"]
        TR["transport.ts\ngetApiUrl, isTauri"]
        UT["utils.ts\ngetAssetUrl"]
        MC["modelCatalog.ts\nmodel definitions"]
    end

    subgraph "Feature Modules"
        PC["ProjectClient.tsx\n(Project Workspace)"]
        SD["SeriesDetailPage.tsx\n(Series Management)"]
        AL["AssetLibraryPage.tsx\n(Asset Library)"]
        SP["SettingsPage.tsx\n(Settings UI)"]
        PP["PlaygroundPage.tsx\n(Freeform Studio)"]
        SES["ScriptEditorShell.tsx\n(Script Editor)"]
        SC["Shared UI Components"]
    end

    subgraph "Backend"
        BE["FastAPI Backend"]
    end

    LT --> P
    LT --> TD
    LT --> ECC
    P --> AS
    AS --> GS
    AS --> PC
    AS --> SD
    AS --> AL
    AS --> SP
    AS --> PP
    AS --> SES
    AS --> SC

    PC --> PS
    PC --> APITS
    PC --> SS
    SD --> PS
    SD --> APITS
    AL --> PS
    AL --> APITS
    SP --> SS
    SP --> APITS
    PP --> PGS
    PP --> APITS
    SES --> ES
    SES --> APITS

    APITS --> TR
    APITS --> UT
    APITS --> MC
    APITS --> BE

    ECC --> APITS
    GS --> P
    SC --> PS
    SC --> SS
    SC --> APITS
```

Sources: [frontend/src/app/page.tsx:1-30](), [frontend/src/app/layout.tsx:1-39](), [frontend/src/components/layout/TauriDragBar.tsx:1-28](), [frontend/src/components/EnvConfigChecker.tsx:1-49](), [frontend/src/lib/api.ts:1-586](), [frontend/src/lib/transport.ts:1-28](), [frontend/src/lib/utils.ts:1-25](), [frontend/src/lib/modelCatalog.ts:1-10](), [frontend/src/store/projectStore.ts:1-10](), [frontend/src/store/editorStore.ts:1-10](), [frontend/src/store/settingsStore.ts:1-10](), [frontend/src/store/desktopStore.ts:1-10](), [frontend/src/store/toastStore.ts:1-10](), [frontend/src/store/playgroundStore.ts:1-10]()

---

# Page: Application Shell, Routing and Theming

# Application Shell, Routing and Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/LumenX-cybr-transparent.png
- frontend/public/logo-dark.png
- frontend/public/logo-light-teal.png
- frontend/public/logo-light.png
- frontend/scripts/check-no-hardcoded-colors.mjs
- frontend/src/app/globals.css
- frontend/src/app/layout.tsx
- frontend/src/app/page.tsx
- frontend/src/components/layout/AppShell.tsx
- frontend/src/components/layout/BottomTabBar.tsx
- frontend/src/components/layout/GlobalSidebar.tsx
- frontend/src/components/layout/LumenXBranding.tsx
- frontend/src/components/layout/OfflineBanner.tsx
- frontend/src/components/layout/TauriDragBar.tsx
- frontend/src/components/layout/TauriMenuListener.tsx
- frontend/src/components/library/AssetInspector.tsx
- frontend/src/components/library/AssetLibraryPage.tsx
- frontend/src/components/library/NewLibraryAssetDialog.tsx
- frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts
- frontend/src/components/project/ProjectCard.tsx
- frontend/src/components/settings/SettingsPage.tsx
- frontend/src/lib/characterImage.ts
- frontend/src/lib/useOnline.ts
- src-tauri/Cargo.lock
- src-tauri/Cargo.toml
- src-tauri/capabilities/default.json
- src-tauri/src/lib.rs
- src-tauri/src/menu.rs

</details>



This page describes the frontend application's structural layout: how views are organized, how navigation between the home screen and project editor works, the step-based pipeline sidebar, and the global theming system. For information about state management across these views, see [State Management and API Client](#4.2). For the API client used by all views, see [State Management and API Client](#4.2). For the individual workflow step modules rendered inside `ProjectClient`, see [Project Workspace and Pipeline Steps](#4.3).

---

## Overview

The frontend is a Next.js 14 application configured with `output: export` for static deployment. Rather than using Next.js file-based or query-parameter routing, navigation between the home screen and individual project editors is handled entirely through **hash-based routing** implemented in a single `page.tsx` entry point. This approach is required for compatibility with the Tauri desktop shell, which loads the app from a local static file server.

Sources: [frontend/src/app/page.tsx:1-69]()

---

## Directory Layout

```
frontend/src/
├── app/
│   ├── page.tsx            # Single-page entry point; Home + hash routing
│   ├── globals.css         # Global CSS: base styles, glass utilities, Atelier theme tokens
│   └── layout.tsx          # Root Next.js layout, theme initialization, TauriDragBar
├── components/
│   ├── canvas/
│   │   └── CreativeCanvas.tsx       # Three.js background scene
│   ├── layout/
│   │   ├── AppShell.tsx             # Main application shell, global layout
│   │   ├── GlobalSidebar.tsx        # Global navigation sidebar
│   │   ├── PipelineSidebar.tsx      # Step navigation sidebar (within ProjectClient)
│   │   ├── BottomTabBar.tsx         # Mobile global navigation
│   │   ├── OfflineBanner.tsx        # Offline status indicator
│   │   ├── TauriDragBar.tsx         # Tauri window drag region
│   │   └── LumenXBranding.tsx       # LumenX logo and branding
│   ├── project/
│   │   ├── ProjectClient.tsx        # Project editor shell (dynamic import)
│   │   ├── ProjectCard.tsx
│   │   ├── CreateProjectDialog.tsx
│   │   └── EnvConfigDialog.tsx
│   ├── modules/                     # Workflow step modules (ScriptEditor, Playground, etc.)
│   ├── library/                     # AssetLibraryPage and related components
│   ├── settings/                    # SettingsPage and related components
│   └── common/                      # Shared UI components
├── store/
│   └── projectStore.ts              # Zustand store
└── lib/
    ├── api.ts                       # API client
    └── utils.ts                     # URL helpers
```

---

## Application Shell and Routing

The main application shell is orchestrated by `frontend/src/app/layout.tsx` and `frontend/src/app/page.tsx`.

### `layout.tsx`

The root `RootLayout` component in `layout.tsx` sets up the basic HTML structure, imports global styles, and initializes the theme and font size based on local storage and environment detection.

- **Theme Initialization**: A `script` tag directly in `head` reads `localStorage.getItem("lumenx-settings")` to apply the user's preferred theme (`atelier-dark`, `bridge-dark`, `brand-dark`, `atelier-light`, `brand-light`) as a class on the `<html>` element before the React app hydrates. This prevents a flash of unstyled content (FOUC). The default is `atelier-dark`. [frontend/src/app/layout.tsx:17-20]()
- **Font Size Adjustment**: Another `script` tag detects if the app is running within a Tauri or pywebview desktop environment. If so, it sets `document.documentElement.style.fontSize='81.25%'` for a more compact UI suitable for embedded windows. [frontend/src/app/layout.tsx:23-27]()
- **Providers**: The `Providers` component wraps the entire application, providing context for internationalization (`next-intl`), Zustand stores, and other global services. [frontend/src/app/layout.tsx:31]()
- **`TauriDragBar`**: For Tauri desktop builds, `TauriDragBar` provides a draggable region for the window, replacing the native title bar. [frontend/src/app/layout.tsx:32]()
- **`EnvConfigChecker`**: This component checks for essential environment configurations (e.g., API keys) and prompts the user if they are missing. [frontend/src/app/layout.tsx:33]()

Sources: [frontend/src/app/layout.tsx:1-39]()

### `page.tsx` (Hash-Based Routing)

The `page.tsx` component acts as the central router for the entire application, using `window.location.hash` to determine which top-level view to render. This is crucial for compatibility with desktop environments that serve the frontend as static files.

The component uses `useState` to manage the `activeTab` (e.g., "workspace", "library", "settings") and `activeProjectId` or `activeSeriesId` based on the hash. An `useEffect` hook sets up a `hashchange` event listener to parse the URL hash and update the state accordingly. [frontend/src/app/page.tsx:3-11]()

**Supported Hash Routes:**

- `#/`: Displays the "workspace" (project list).
- `#/project/{projectId}`: Opens a specific project in `ProjectClient`.
- `#/series/{seriesId}`: Opens a specific series in `SeriesDetailPage`.
- `#/series/{seriesId}/episode/{projectId}`: Opens a specific episode (project) within a series.
- `#/library`: Displays the global asset library in `AssetLibraryPage`.
- `#/settings`: Displays the application settings in `SettingsPage`.
- `#/playground`: Displays the AI playground in `PlaygroundPage`.
- `#/studio/editor`: Opens the script editor in `ScriptEditorShell`.

**Routing Diagram**

```mermaid
graph TD
    A[User navigates to URL] --> B{window.location.hash changes};
    B -- hashchange event --> C[page.tsx useEffect];
    C --> D{Parse hash};
    D -- "#/" --> E[Set activeTab="workspace"];
    D -- "#/project/{id}" --> F[Set activeTab="workspace", activeProjectId=id];
    D -- "#/series/{id}" --> G[Set activeTab="workspace", activeSeriesId=id];
    D -- "#/series/{seriesId}/episode/{projectId}" --> H[Set activeTab="workspace", activeSeriesId=seriesId, activeProjectId=projectId];
    D -- "#/library" --> I[Set activeTab="library"];
    D -- "#/settings" --> J[Set activeTab="settings"];
    D -- "#/playground" --> K[Set activeTab="playground"];
    D -- "#/studio/editor" --> L[Set activeTab="editor"];

    E --> M[Render AppShell with Workspace content];
    F --> M;
    G --> M;
    H --> M;
    I --> M[Render AppShell with AssetLibraryPage];
    J --> M[Render AppShell with SettingsPage];
    K --> M[Render AppShell with PlaygroundPage];
    L --> M[Render AppShell with ScriptEditorShell];

    M --> N[AppShell];
    N --> O[GlobalSidebar];
    N --> P[BottomTabBar];
    N --> Q[OfflineBanner];
    N --> R[TauriDragBar];
    N --> S[CreativeCanvas];
    N --> T[Main Content Area (based on activeTab)];

    T -- activeTab="workspace" --> T1[ProjectCard grid, CreateProjectDialog, EnvConfigDialog];
    T -- activeTab="workspace" and activeProjectId --> T2[ProjectClient];
    T -- activeTab="workspace" and activeSeriesId --> T3[SeriesDetailPage];
    T -- activeTab="library" --> T4[AssetLibraryPage];
    T -- activeTab="settings" --> T5[SettingsPage];
    T -- activeTab="playground" --> T6[PlaygroundPage];
    T -- activeTab="editor" --> T7[ScriptEditorShell];
```
Sources: [frontend/src/app/page.tsx:1-31](), [frontend/src/components/layout/AppShell.tsx:1-24]()

### `AppShell`

The `AppShell` component (`frontend/src/components/layout/AppShell.tsx`) provides the overarching layout for the application. It includes:

- **`GlobalSidebar`**: The main navigation sidebar on the left (desktop only).
- **`BottomTabBar`**: A mobile-friendly navigation bar at the bottom.
- **`OfflineBanner`**: Displays a banner if the application detects it's offline.
- **`TauriDragBar`**: A draggable region for Tauri windows.
- **`CreativeCanvas`**: The animated Three.js background.
- The main content area, which renders the component corresponding to the `activeTab`.

Sources: [frontend/src/components/layout/AppShell.tsx:1-24]()

### `GlobalSidebar`

The `GlobalSidebar` (`frontend/src/components/layout/GlobalSidebar.tsx`) is the primary navigation component for desktop users. It features:

- **LumenX Branding**: Displays the application logo and "LUMENX Studio" branding, with a slogan "Render Noise into Narrative". Clicking the branding navigates to the workspace. [frontend/src/components/layout/GlobalSidebar.tsx:92-101]()
- **Navigation Items**: A list of buttons for "Workspace", "Library", "Editor", "Playground", and "Settings". These are defined in `GLOBAL_NAV_ITEMS` and map to specific hash routes. [frontend/src/components/layout/GlobalSidebar.tsx:18-24](), [frontend/src/components/layout/GlobalSidebar.tsx:106-114]()
- **Active State**: The active tab is highlighted with a left accent bar and distinct styling. [frontend/src/components/layout/GlobalSidebar.tsx:47-50]()
- **Tauri Drag Region**: The entire sidebar is marked with `data-tauri-drag-region` to allow dragging the window in Tauri. [frontend/src/components/layout/GlobalSidebar.tsx:87]()
- **Version Display**: The application version (`v0.2.0`) is displayed at the bottom. [frontend/src/components/layout/GlobalSidebar.tsx:26](), [frontend/src/components/layout/GlobalSidebar.tsx:125-127]()

Sources: [frontend/src/components/layout/GlobalSidebar.tsx:1-131]()

### `PipelineSidebar`

The `PipelineSidebar` (`frontend/src/components/layout/PipelineSidebar.tsx`) is specific to the `ProjectClient` view and provides navigation through the workflow steps (e.g., Script, Art Direction, Assets). It uses `framer-motion` for smooth transitions between active steps.

Sources: [frontend/src/components/layout/PipelineSidebar.tsx:1-145]()

### `BottomTabBar`

The `BottomTabBar` (`frontend/src/components/layout/BottomTabBar.tsx`) provides a mobile-friendly alternative to the `GlobalSidebar`, displaying the same `GLOBAL_NAV_ITEMS` as icons at the bottom of the screen. It is hidden on medium and larger screens.

Sources: [frontend/src/components/layout/BottomTabBar.tsx:1-48]()

### `OfflineBanner`

The `OfflineBanner` (`frontend/src/components/layout/OfflineBanner.tsx`) is a simple component that displays a "You are offline" message when the `useOnline` hook detects a loss of internet connectivity.

Sources: [frontend/src/components/layout/OfflineBanner.tsx:1-20](), [frontend/src/lib/useOnline.ts:1-16]()

### `TauriDragBar`

The `TauriDragBar` (`frontend/src/components/layout/TauriDragBar.tsx`) is a small, fixed-position bar at the top of the window in Tauri desktop builds. It's marked with `data-tauri-drag-region` to enable dragging the window, and also contains the Tauri traffic light controls for macOS.

Sources: [frontend/src/components/layout/TauriDragBar.tsx:1-20](), [src-tauri/src/lib.rs:123-126]()

### `LumenXBranding`

The `LumenXBranding` component (`frontend/src/components/layout/LumenXBranding.tsx`) renders the LumenX logo and text. It dynamically selects the logo image (`logo-dark.png`, `logo-light.png`, `logo-light-teal.png`) and applies CSS filters based on the active theme to ensure brand consistency across different visual styles.

Sources: [frontend/src/components/layout/LumenXBranding.tsx:1-70]()

### `CreativeCanvas` Background

`CreativeCanvas` ([frontend/src/components/canvas/CreativeCanvas.tsx:1-56]()) renders an animated Three.js scene behind all UI layers using `@react-three/fiber` and `@react-three/drei`:

- **`Stars`** — 5000 particles, `radius=100`, `depth=50`
- **`Grid`** — infinite grid with section color `#646cff` (matching `primary`)
- **Framer-motion overlay** — animated radial gradient pulsing at 10-second intervals (`mix-blend-screen`)
- **Gradient overlay div** — `from-background/20 to-background/50` for UI readability

The component is dynamically imported with `ssr: false` in `page.tsx` and `AppShell.tsx`.

Sources: [frontend/src/components/canvas/CreativeCanvas.tsx:1-56](), [frontend/src/app/page.tsx:16](), [frontend/src/components/layout/AppShell.tsx:19]()

---

## Theming: Atelier Theme Tokens

LumenX Studio implements a 5-preset token system, referred to as "Tasty Sam", for its theming. This system follows an architecture of `seed` (brand DNA) → `semantic` (semantic roles) → `component` (component-level). The naming convention for CSS variables aligns 100% with Tailwind semantic classes (e.g., `bg-surface`, `text-foreground`).

The theme definitions are located in `frontend/src/app/globals.css`. The default theme is `atelier-dark`. Themes are applied by adding a class (e.g., `html.atelier-dark`) to the `<html>` element.

Each theme block defines a set of CSS custom properties (tokens) for colors, fonts, and visual effects.

**Example: `atelier-dark` Theme Tokens**

```css
/* frontend/src/app/globals.css:17-94 */
:root,
html.atelier-dark {
  color-scheme: dark;

  --seed-primary:   #34d8c4;
  --seed-primary-2: #5ee9d6;
  --seed-accent:    #ffa94d;
  --seed-accent-2:  #ffbf73;
  --seed-ink:       #f2ede4;
  --seed-base:      #0c0b0e;

  --color-bg-base:     #0c0b0e;
  --color-bg-surface:  #131116;
  --color-bg-elevated: #181620;
  --color-bg-inset:    #0a090c;
  --color-bg-input:    rgba(0, 0, 0, 0.28);
  --color-bg-hover:    rgba(255, 255, 255, 0.045);
  --color-glass:       rgba(255, 255, 255, 0.045);
  --color-overlay:     rgba(8, 7, 10, 0.8);

  --color-border-default: rgba(255, 255, 255, 0.06);
  --color-border-subtle:  rgba(255, 255, 255, 0.03);

  --color-text-primary:   #f2ede4;
  --color-text-secondary: #a8a2b0;
  --color-text-muted:     #8b8597;

  --color-primary:       var(--seed-primary);
  --color-primary-hover: var(--seed-primary-2);
  --color-accent:        var(--seed-accent);
  --color-accent-hover:  var(--seed-accent-2);
  --color-on-accent:     #0c0b0e;
  --color-on-warm:       oklch(0.18 0.01 280);

  /* body 渐变（保留现有机制，tokens.css 未含）*/
  --foreground-rgb:      242, 237, 228;
  --background-start-rgb: 12, 11, 14;
  --background-end-rgb:   12, 11, 14;

  --color-status-pending-fg:     oklch(0.85 0.13 230);
  --color-status-pending-border: oklch(0.75 0.16 230 / 0.45);
  --color-status-pending-bg:     oklch(0.75 0.16 230 / 0.10);
  --color-status-processing-fg:     oklch(0.88 0.16 80);
  --color-status-processing-border: oklch(0.78 0.18 80 / 0.45);
  --color-status-processing-bg:     oklch(0.78 0.18 80 / 0.10);
  --color-status-completed-fg:     oklch(0.85 0.15 175);
  --color-status-completed-border: oklch(0.78 0.16 175 / 0.45);
  --color-status-completed-bg:     oklch(0.78 0.16 175 / 0.10);
  --color-status-failed-fg:     oklch(0.78 0.20 25);
  --color-status-failed-border: oklch(0.68 0.21 25 / 0.45);
  --color-status-failed-bg:     oklch(0.68 0.21 25 / 0.10);
  --color-status-starred-fg:     oklch(0.90 0.15 70);
  --color-status-starred-border: oklch(0.82 0.16 70 / 0.55);
  --color-status-starred-bg:     oklch(0.82 0.16 70 / 0.18);
  --color-status-starred-solid:  oklch(0.82 0.16 70);

  --glow-primary: 0 0 0 1px rgba(52, 216, 196, 0.30), 0 0 24px -6px rgba(52, 216, 196, 0.45);
  --glow-accent:  0 0 0 1px rgba(255, 169, 77, 0.35), 0 0 28px -6px rgba(255, 169, 77, 0.50);
  --halation:     inset 0 0 42px -8px rgba(255, 169, 77, 0.27);
  --bloom:        radial-gradient(60% 50% at 18% 0%, rgba(52, 216, 196, 0.10), transparent 70%),
                  radial-gradient(55% 45% at 88% 100%, rgba(255, 169, 77, 0.08), transparent 70%);
  --grain-op: 0.08;

  --font-inter:          'Space Grotesk', sans-serif;
  --font-jetbrains-mono: 'JetBrains Mono', monospace;
  --font-space-grotesk:  'Space Grotesk', sans-serif;
  --font-display:        'Fraunces', Georgia, serif;

  --card-bg:      var(--color-bg-surface);
  --card-border:  var(--color-border-default);
  --card-radius:  14px;
  --btn-pri-bg:   var(--color-primary);
  --btn-pri-fg:   var(--color-on-accent);
  --btn-pri-glow: var(--glow-primary);
  --input-bg:     var(--color-bg-input);
  --input-border: var(--color-border-default);
  --sidebar-bg:   var(--color-bg-inset);
  --logo-filter:  hue-rotate(-64deg) saturate(1.35) brightness(1.08);
}
```

**Theme Options:**

The `THEME_OPTIONS` array in `SettingsPage.tsx` defines the available themes, their IDs, i18n keys for names and descriptions, and their primary/accent colors. [frontend/src/components/settings/SettingsPage.tsx:136-142]()

- `atelier-dark`: Default, full Atelier theme with teal primary and orange accent.
- `bridge-dark`: Dark theme with blue primary and orange accent.
- `brand-dark`: Dark theme with blue primary and pink accent.
- `atelier-light`: Light theme with teal primary and orange accent.
- `brand-light`: Light theme with blue primary and pink accent.

Users can select their preferred theme in the `SettingsPage`. The `useSettingsStore` Zustand store manages the active theme. [frontend/src/components/settings/SettingsPage:16](), [frontend/src/components/settings/SettingsPage:136-142]()

### Global CSS Utilities

`globals.css` also defines several utility classes:

- **Glassmorphism Effects**:
    - `glass-panel`: `bg-glass backdrop-blur-md border border-glass-border`
    - `glass-input`: `bg-black/20 backdrop-blur-sm border border-white/10 rounded-md px-3 py-2 focus:outline-none focus:border-primary/50`
    - `glass-button`: `bg-white/5 hover:bg-white/10 backdrop-blur-sm border border-white/10 rounded-md px-4 py-2 active:scale-95`
    These classes leverage CSS variables like `--color-glass` and `--color-border-default` for theme-aware styling. [frontend/src/app/globals.css:31-37]()
- **Atelier Card**: `atelier-card` and `atelier-card-head` classes are used for section panels in `SettingsPage` to create a translucent, warm-graphite card effect with blur, soft shadow, and hairline border. [frontend/src/components/settings/SettingsPage.tsx:169-171]()
- **Atelier Pill Tabs**: `atelier-pill-tabs` and `atelier-pill-tab-active` are used for segmented controls, such as asset type selection in `NewLibraryAssetDialog`. [frontend/src/components/library/NewLibraryAssetDialog.tsx:147-168]()
- **Atelier Project Card**: `atelier-proj-card` and `atelier-proj-featured` classes are used for project cards, with `atelier-proj-featured` applying an amber halation effect for starred projects. [frontend/src/components/project/ProjectCard.tsx:142]()
- **Atelier Reveal**: `atelier-reveal` is a utility class for subtle entrance animations. [frontend/src/components/library/NewLibraryAssetDialog.tsx:120]()

Sources: [frontend/src/app/globals.css:1-1080](), [frontend/src/components/settings/SettingsPage.tsx:169-171](), [frontend/src/components/library/NewLibraryAssetDialog.tsx:147-168](), [frontend/src/components/project/ProjectCard.tsx:142](), [frontend/src/components/library/NewLibraryAssetDialog.tsx:120]()

### Hardcoded Color Lint Scripts

To enforce the use of theme tokens and prevent hardcoded colors, a lint script `frontend/scripts/check-no-hardcoded-colors.mjs` is used. This script scans the codebase for direct color values (e.g., `#RRGGBB`, `rgb()`, `hsl()`) and flags them, ensuring that all styling adheres to the defined theme tokens.

Sources: [frontend/scripts/check-no-hardcoded-colors.mjs]()

---

## Component and File Dependency Map

**Application Shell and Routing Component Graph**

```mermaid
graph TD
    RootLayout["frontend/src/app/layout.tsx"] --> GlobalsCSS["frontend/src/app/globals.css"];
    RootLayout --> Providers["frontend/src/components/Providers.tsx"];
    RootLayout --> TauriDragBar["frontend/src/components/layout/TauriDragBar.tsx"];
    RootLayout --> EnvConfigChecker["frontend/src/components/EnvConfigChecker.tsx"];
    RootLayout --> PageTSX["frontend/src/app/page.tsx"];

    PageTSX -- "hashchange listener" --> AppShell["frontend/src/components/layout/AppShell.tsx"];
    PageTSX -- "dynamic import" --> ProjectClient["frontend/src/components/project/ProjectClient.tsx"];
    PageTSX -- "dynamic import" --> SeriesDetailPage["frontend/src/components/series/SeriesDetailPage.tsx"];
    PageTSX -- "dynamic import" --> AssetLibraryPage["frontend/src/components/library/AssetLibraryPage.tsx"];
    PageTSX -- "dynamic import" --> SettingsPage["frontend/src/components/settings/SettingsPage.tsx"];
    PageTSX -- "dynamic import" --> PlaygroundPage["frontend/src/components/modules/playground/PlaygroundPage.tsx"];
    PageTSX -- "dynamic import" --> ScriptEditorShell["frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx"];

    AppShell --> GlobalSidebar["frontend/src/components/layout/GlobalSidebar.tsx"];
    AppShell --> BottomTabBar["frontend/src/components/layout/BottomTabBar.tsx"];
    AppShell --> OfflineBanner["frontend/src/components/layout/OfflineBanner.tsx"];
    AppShell --> CreativeCanvas["frontend/src/components/canvas/CreativeCanvas.tsx"];

    GlobalSidebar --> LumenXBranding["frontend/src/components/layout/LumenXBranding.tsx"];
    LumenXBranding -- "theme-based logo selection" --> LogoDark["public/logo-dark.png"];
    LumenXBranding -- "theme-based logo selection" --> LogoLight["public/logo-light.png"];
    LumenXBranding -- "theme-based logo selection" --> LogoLightTeal["public/logo-light-teal.png"];

    ProjectClient --> PipelineSidebar["frontend/src/components/layout/PipelineSidebar.tsx"];
    ProjectClient --> CreativeCanvas;

    SettingsPage -- "theme selection" --> useSettingsStore["frontend/src/store/settingsStore.ts"];
    SettingsPage --> THEME_OPTIONS["frontend/src/components/settings/SettingsPage.tsx::THEME_OPTIONS"];

    GlobalsCSS -- "defines" --> AtelierThemeTokens["Atelier Theme Tokens (CSS Variables)"];
    AtelierThemeTokens -- "used by" --> GlassPanel["glass-panel"];
    AtelierThemeTokens -- "used by" --> AtelierCard["atelier-card"];
    AtelierThemeTokens -- "used by" --> AtelierPillTabs["atelier-pill-tabs"];
    AtelierThemeTokens -- "used by" --> AtelierProjCard["atelier-proj-card"];

    LintScript["frontend/scripts/check-no-hardcoded-colors.mjs"] -- "enforces" --> AtelierThemeTokens;
```

Sources: [frontend/src/app/layout.tsx:1-39](), [frontend/src/app/page.tsx:1-31](), [frontend/src/components/layout/AppShell.tsx:1-24](), [frontend/src/components/layout/GlobalSidebar.tsx:1-131](), [frontend/src/components/layout/BottomTabBar.tsx:1-48](), [frontend/src/components/layout/OfflineBanner.tsx:1-20](), [frontend/src/components/layout/TauriDragBar.tsx:1-20](), [frontend/src/components/layout/LumenXBranding.tsx:1-70](), [frontend/src/components/canvas/CreativeCanvas.tsx:1-56](), [frontend/src/components/layout/PipelineSidebar.tsx:1-145](), [frontend/src/app/globals.css:1-1080](), [frontend/src/components/settings/SettingsPage.tsx:136-142](), [frontend/scripts/check-no-hardcoded-colors.mjs]()

---

# Page: State Management and API Client

# State Management and API Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts
- frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts
- frontend/src/components/modules/ScriptEditor/panels/L3CompletionPanel.tsx
- frontend/src/lib/api.ts
- frontend/src/lib/scriptEditorApi.ts
- frontend/src/lib/transport.ts
- frontend/src/store/desktopStore.ts
- frontend/src/store/editorStore.ts
- frontend/src/store/projectStore.ts
- frontend/src/store/toastStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py

</details>



This page documents the client-side state management layer of the LumenX Studio frontend, centered on several Zustand stores, and the API client layer responsible for communication with the backend. It covers all state properties, actions, persistence configuration, and the TypeScript interfaces that mirror the backend data model on the frontend.

For the backend data models that these interfaces reflect, see [2.1. Data Models](). For the backend API endpoints, see [2.3. REST API Endpoints]().

---

## Zustand Stores

The LumenX frontend utilizes several Zustand stores to manage different aspects of the application state. Zustand is a lightweight state management solution that provides a simple API for creating and consuming stores.

### `projectStore`

The `projectStore` ([frontend/src/store/projectStore.ts]()) manages all project-related data, including the list of projects, the currently active project, and various flags related to project operations (e.g., loading, analyzing). It is wrapped with the `persist` middleware to ensure that certain parts of its state survive page reloads.

#### Architecture Diagram — `projectStore` in Context

```mermaid
flowchart TD
    subgraph "Frontend Modules"
        ScriptEditor["Script Editor"]
        ProjectClient["ProjectClient (Workflow Orchestrator)"]
        StoryboardR2V["StoryboardR2V Workbench"]
        AssetLibrary["AssetLibraryPage"]
    end

    subgraph "useProjectStore (projectStore.ts)"
        STATE["State\n(projects, currentProject,\nselectedFrameId, generatingTasks,\nrenderingFrames, isAnalyzingStoryboard, ...)"]
        ACTIONS["Actions\n(createProject, analyzeProject,\nupdateProject, deleteProject,\naddGeneratingTask, ...)"]
        PERSIST["persist middleware\n→ localStorage key: project-storage"]
    end

    APICLIENT["lib/api.ts"]
    BACKEND["FastAPI Backend (src/apps/comic_gen/api.py)"]

    ScriptEditor & ProjectClient & StoryboardR2V & AssetLibrary --> STATE
    ScriptEditor & ProjectClient & StoryboardR2V & AssetLibrary --> ACTIONS
    ACTIONS --> APICLIENT
    APICLIENT --> BACKEND
    PERSIST -.->|"persists: projects,\ngeneratingTasks"| LOCALSTORAGE[("localStorage")]
```
Sources: [frontend/src/store/projectStore.ts:1-449](), [src/apps/comic_gen/api.py:1-161]()

#### TypeScript Interfaces

The `projectStore` file is the authoritative source for frontend type definitions that mirror backend Pydantic models.
[frontend/src/store/projectStore.ts:18-244]()

| Interface | Backend equivalent | Key fields |
|---|---|---|
| `ImageVariant` | `ImageVariant` ([src/apps/comic_gen/models.py:126-136]()) | `id`, `url`, `created_at`, `prompt_used`, `is_favorited`, `is_uploaded_source`, `upload_type` |
| `ImageAsset` | `ImageAsset` ([src/apps/comic_gen/models.py:138-141]()) | `selected_id`, `variants: ImageVariant[]` |
| `VideoVariant` | `VideoVariant` ([src/apps/comic_gen/models.py:143-153]()) | `id`, `url`, `created_at`, `prompt_used`, `audio_url`, `source_image_id`, `is_favorited` |
| `AssetUnit` | `AssetUnit` ([src/apps/comic_gen/models.py:155-168]()) | `selected_image_id`, `image_variants`, `selected_video_id`, `video_variants`, `image_prompt`, `video_prompt` |
| `VideoTask` | `VideoTask` ([frontend/src/lib/api.ts:125-166](), [src/apps/comic_gen/models.py:250-266]()) | `id`, `project_id`, `image_url`, `prompt`, `status`, `video_url`, `duration`, `created_at`, `model`, `generation_mode`, `reference_video_urls`, `error`, `is_starred`, `label`, `workbench_tab`, `provider_name`, `provider_task_id`, `provider_request_id` |
| `Character` | `Character` ([src/apps/comic_gen/models.py:300-319]()) | `id`, `name`, `description`, `reference_sheet`, `voice_id`, `locked`, `source` |
| `Scene` | `Scene` ([src/apps/comic_gen/models.py:321-336]()) | `id`, `name`, `description`, `image_asset`, `video_assets`, `locked`, `time_of_day`, `lighting_mood`, `source` |
| `Prop` | `Prop` ([src/apps/comic_gen/models.py:338-350]()) | `id`, `name`, `description`, `image_asset`, `video_assets`, `locked`, `source` |
| `StoryboardFrame` | `StoryboardFrame` ([src/apps/comic_gen/models.py:352-369]()) | `id`, `scene_id`, `image_asset`, `rendered_image_asset`, `status`, `locked` |
| `StylePreset` | (internal config) | `id`, `name`, `positive_prompt`, `negative_prompt`, `thumbnail` |
| `StyleConfig` | `ArtDirection.style_config` ([src/apps/comic_gen/models.py:371-378]()) | `id`, `name`, `positive_prompt`, `negative_prompt`, `is_custom`, `reason` |
| `ArtDirection` | `ArtDirection` ([src/apps/comic_gen/models.py:380-385]()) | `selected_style_id`, `style_config`, `custom_styles`, `ai_recommendations` |
| `ModelSettings` | `ModelSettings` ([src/apps/comic_gen/models.py:387-400]()) | `t2i_model`, `i2i_model`, `i2v_model`, `character_aspect_ratio`, `scene_aspect_ratio`, `prop_aspect_ratio`, `storyboard_aspect_ratio` |
| `PromptConfig` | `PromptConfig` ([src/apps/comic_gen/models.py:402-407]()) | `storyboard_polish`, `video_polish`, `r2v_polish`, `storyboard_extraction` |
| `Series` | `Series` ([src/apps/comic_gen/models.py:409-420]()) | `id`, `title`, `description`, `characters`, `scenes`, `props`, `art_direction`, `prompt_config`, `model_settings`, `workflow_mode` |
| `Project` | `Script` ([src/apps/comic_gen/models.py:422-439]()) | `id`, `title`, `originalText`, `characters`, `scenes`, `props`, `frames`, `video_tasks`, `art_direction`, `model_settings`, `merged_video_url`, `series_id`, `workflow_mode` |

Sources: [frontend/src/store/projectStore.ts:18-244](), [src/apps/comic_gen/models.py:18-439](), [frontend/src/lib/api.ts:125-166]()

#### Model Option Constants

Constants are exported for use in UI dropdowns (e.g., `ModelSettingsModal`).
[frontend/src/store/projectStore.ts:6-10](), [frontend/src/store/projectStore.ts:187-193]()

| Constant | Type | Values |
|---|---|---|
| `I2I_MODELS` | Text-to-Image options | `wan2.6-t2i`, `wan2.5-t2i-preview`, `wan2.2-t2i-plus`, `wan2.2-t2i-flash` |
| `I2V_MODELS` | Image-to-Image options | `wan2.6-image`, `wan2.5-i2i-preview` |
| `T2I_MODELS` | Image-to-Video options | `wan2.6-i2v`, `wan2.5-i2v-preview`, `wan2.2-i2v-plus`, `wan2.2-i2v-flash` |
| `ASPECT_RATIOS` | Aspect ratio options | `9:16`, `3:4`, `1:1`, `4:3`, `16:9` |

Sources: [frontend/src/store/projectStore.ts:6-10](), [frontend/src/store/projectStore.ts:187-193]()

#### State Properties

The `ProjectStore` interface declares all state fields.
[frontend/src/store/projectStore.ts:246-288]()

| Property | Type | Persisted | Description |
|---|---|---|---|
| `projects` | `Project[]` | ✅ | Full list of all local projects |
| `currentProject` | `Project \| null` | ❌ | The currently open project |
| `isLoading` | `boolean` | ❌ | True while `createProject` is in flight |
| `isAnalyzing` | `boolean` | ❌ | True while `analyzeProject` is in flight |
| `isAnalyzingArtStyle` | `boolean` | ❌ | True while `analyzeArtStyle` is in flight |
| `selectedFrameId` | `string \| null` | ❌ | ID of the frame selected in the storyboard inspector |
| `generatingTasks` | `{ assetId, generationType, batchSize }[]` | ✅ | Active asset generation jobs (survives reload) |
| `renderingFrames` | `Set<string>` | ❌ | Set of frame IDs currently being rendered |
| `isAnalyzingStoryboard` | `boolean` | ❌ | True while storyboard analysis is running; persists across tab switches |
| `isGeneratingVideo` | `boolean` | ❌ | True while a video generation task is active |
| `isGeneratingAudio` | `boolean` | ❌ | True while an audio generation task is active |
| `isExporting` | `boolean` | ❌ | True while an export task is active |
| `isMergingAudio` | `boolean` | ❌ | True while audio merging is active |
| `isImportingFile` | `boolean` | ❌ | True while a file import is in progress |
| `isReparsingProject` | `boolean` | ❌ | True while project re-parsing is in progress |
| `isCreatingSeries` | `boolean` | ❌ | True while a new series is being created |
| `isUpdatingSeries` | `boolean` | ❌ | True while a series is being updated |
| `isDeletingSeries` | `boolean` | ❌ | True while a series is being deleted |
| `seriesList` | `Series[]` | ❌ | List of all series |
| `currentSeries` | `Series \| null` | ❌ | The currently selected series |
| `globalAssetLibrary` | `GlobalAssetLibrary \| null` | ❌ | Global assets available across projects/series |

Sources: [frontend/src/store/projectStore.ts:246-288]()

#### Actions

The `projectStore` provides a comprehensive set of actions for managing project data and triggering backend operations.
[frontend/src/store/projectStore.ts:290-737]()

**State Transition Diagram — Project Lifecycle**

```mermaid
stateDiagram-v2
    [*] --> "projects:[]"
    "projects:[]" --> "projects:[P]": "createProject(title, text)"
    "projects:[P]" --> "currentProject=P": "selectProject(id)"
    "currentProject=P" --> "currentProject=P'": "analyzeProject(script)"
    "currentProject=P" --> "currentProject=P'": "updateProject(id, data)"
    "currentProject=P" --> "currentProject=null": "deleteProject(id)"
    "currentProject=P" --> "currentProject=null": "clearCurrentProject()"
```
Sources: [frontend/src/store/projectStore.ts:290-737]()

##### Project CRUD

*   `createProject(title, text, skipAnalysis?)`: Sets `isLoading: true`, calls `api.createProject`, appends the returned project to `projects`, sets it as `currentProject`, then clears `isLoading`. Throws on failure. [frontend/src/store/projectStore.ts:290-304]()
*   `analyzeProject(script)`: Sets `isAnalyzing: true`. If a `currentProject` exists, calls `api.reparseProject(currentProject.id, script)` and merges the response back into both `projects` and `currentProject`. If no current project exists, falls back to `createProject`. Always clears `isAnalyzing` in the `finally` block. [frontend/src/store/projectStore.ts:306-332]()
*   `selectProject(id)`: Fetches `/projects/{id}` to get the latest backend state, transforms `original_text` → `originalText`, and updates `currentProject` and the matching entry in `projects`. [frontend/src/store/projectStore.ts:334-368]()
*   `updateProject(id, data)`: Synchronous, local-only patch. Merges `data` into both `currentProject` and the matching entry in `projects`, updating `updatedAt`. [frontend/src/store/projectStore.ts:370-380]()
*   `deleteProject(id)`: Calls `api.deleteProject(id)`, then removes the project from `projects` and clears `currentProject` if it matches. [frontend/src/store/projectStore.ts:382-399]()
*   `loadProjects()`: Calls `api.getProjects()` to fetch all projects from the backend and updates the `projects` array. [frontend/src/store/projectStore.ts:401-409]()
*   `clearCurrentProject()`: Sets `currentProject: null` without touching the `projects` array. [frontend/src/store/projectStore.ts:411-413]()
*   `setProjects(projects)`: Direct replacement of the `projects` array. [frontend/src/store/projectStore.ts:288]()

##### Series Management

*   `loadSeriesList()`: Fetches all series from the backend and updates `seriesList`. [frontend/src/store/projectStore.ts:415-423]()
*   `createSeries(title, description)`: Calls `api.createSeries`, adds the new series to `seriesList`, and sets `isCreatingSeries`. [frontend/src/store/projectStore.ts:425-439]()
*   `selectSeries(id)`: Fetches a specific series by ID and sets it as `currentSeries`. [frontend/src/store/projectStore.ts:441-454]()
*   `updateSeries(id, data)`: Calls `api.updateSeries` and updates the `seriesList` and `currentSeries`. [frontend/src/store/projectStore.ts:456-470]()
*   `deleteSeries(id)`: Calls `api.deleteSeries` and removes the series from `seriesList` and `currentSeries`. [frontend/src/store/projectStore.ts:472-484]()
*   `clearCurrentSeries()`: Sets `currentSeries: null`. [frontend/src/store/projectStore.ts:486-488]()

##### Art Style Analysis

*   `analyzeArtStyle(scriptId, text)`: Sets `isAnalyzingArtStyle: true`, calls `api.analyzeScriptForStyles(scriptId, text)`, then merges the returned `recommendations` into `currentProject.art_direction.ai_recommendations`. [frontend/src/store/projectStore.ts:492-534]()

##### Selection State

*   `setSelectedFrameId(id)`: Sets `selectedFrameId` to the given frame ID or `null`. [frontend/src/store/projectStore.ts:536-538]()

##### Asset Generation State

These actions track in-progress image generation jobs. `generatingTasks` is persisted so that if the user refreshes mid-generation, the loading indicator is restored.
[frontend/src/store/projectStore.ts:540-547]()

| Action | Signature | Effect |
|---|---|---|
| `addGeneratingTask` | `(assetId, generationType, batchSize)` | Appends a task descriptor to `generatingTasks` |
| `removeGeneratingTask` | `(assetId, generationType)` | Removes the matching task from `generatingTasks` |

##### Storyboard Rendering State

`renderingFrames` is a `Set<string>` (not persisted) tracking which frame IDs are currently being rendered.
[frontend/src/store/projectStore.ts:549-560]()

| Action | Effect |
|---|---|
| `addRenderingFrame(frameId)` | Adds `frameId` to the set |
| `removeRenderingFrame(frameId)` | Removes `frameId` from the set |

*   `setIsAnalyzingStoryboard(value)`: Sets the `isAnalyzingStoryboard` flag. [frontend/src/store/projectStore.ts:562-564]()

##### Global Asset Library

*   `loadGlobalAssetLibrary()`: Fetches the global asset library from the backend and updates `globalAssetLibrary`. [frontend/src/store/projectStore.ts:566-574]()
*   `deleteGlobalAsset(assetId, assetType, force)`: Calls `api.deleteGlobalAsset` to remove an asset from the global library. [frontend/src/store/projectStore.ts:576-590]()

##### Other Flags

*   `setIsGeneratingVideo(value)`: Sets the `isGeneratingVideo` flag. [frontend/src/store/projectStore.ts:592-594]()
*   `setIsGeneratingAudio(value)`: Sets the `isGeneratingAudio` flag. [frontend/src/store/projectStore.ts:596-598]()
*   `setIsExporting(value)`: Sets the `isExporting` flag. [frontend/src/store/projectStore.ts:600-602]()
*   `setIsMergingAudio(value)`: Sets the `isMergingAudio` flag. [frontend/src/store/projectStore.ts:604-606]()
*   `setIsImportingFile(value)`: Sets the `isImportingFile` flag. [frontend/src/store/projectStore.ts:608-610]()
*   `setIsReparsingProject(value)`: Sets the `isReparsingProject` flag. [frontend/src/store/projectStore.ts:612-614]()

#### Persistence Configuration

The store uses Zustand's `persist` middleware with the following configuration:
[frontend/src/store/projectStore.ts:616-623]()

```typescript
name: 'project-storage', // localStorage key
partialize: state => ({
    projects: state.projects,
    generatingTasks: state.generatingTasks,
    seriesList: state.seriesList,
    globalAssetLibrary: state.globalAssetLibrary,
})
```

All transient UI state (`currentProject`, `isLoading`, `isAnalyzing`, `isAnalyzingArtStyle`, `selectedFrameId`, `renderingFrames`, `isAnalyzingStoryboard`, etc.) is intentionally excluded from persistence. `currentProject` is always re-fetched from the backend when `selectProject` is called.

**Persistence Boundary Diagram:**

```mermaid
flowchart LR
    subgraph "useProjectStore"
        projects["projects[]"]
        generatingTasks["generatingTasks[]"]
        seriesList["seriesList[]"]
        globalAssetLibrary["globalAssetLibrary"]
        currentProject["currentProject"]
        isLoading["isLoading"]
        isAnalyzing["isAnalyzing"]
        isAnalyzingArtStyle["isAnalyzingArtStyle"]
        selectedFrameId["selectedFrameId"]
        renderingFrames["renderingFrames (Set)"]
        isAnalyzingStoryboard["isAnalyzingStoryboard"]
        isGeneratingVideo["isGeneratingVideo"]
        isGeneratingAudio["isGeneratingAudio"]
        isExporting["isExporting"]
        isMergingAudio["isMergingAudio"]
        isImportingFile["isImportingFile"]
        isReparsingProject["isReparsingProject"]
        isCreatingSeries["isCreatingSeries"]
        isUpdatingSeries["isUpdatingSeries"]
        isDeletingSeries["isDeletingSeries"]
        currentSeries["currentSeries"]
    end

    LS[("localStorage\nkey: project-storage")]

    projects -->|"persisted"| LS
    generatingTasks -->|"persisted"| LS
    seriesList -->|"persisted"| LS
    globalAssetLibrary -->|"persisted"| LS
    currentProject -. "not persisted" .-> LS
    isLoading -. "not persisted" .-> LS
    isAnalyzing -. "not persisted" .-> LS
    isAnalyzingArtStyle -. "not persisted" .-> LS
    selectedFrameId -. "not persisted" .-> LS
    renderingFrames -. "not persisted" .-> LS
    isAnalyzingStoryboard -. "not persisted" .-> LS
    isGeneratingVideo -. "not persisted" .-> LS
    isGeneratingAudio -. "not persisted" .-> LS
    isExporting -. "not persisted" .-> LS
    isMergingAudio -. "not persisted" .-> LS
    isImportingFile -. "not persisted" .-> LS
    isReparsingProject -. "not persisted" .-> LS
    isCreatingSeries -. "not persisted" .-> LS
    isUpdatingSeries -. "not persisted" .-> LS
    isDeletingSeries -. "not persisted" .-> LS
    currentSeries -. "not persisted" .-> LS
```
Sources: [frontend/src/store/projectStore.ts:246-623]()

### `editorStore`

The `editorStore` ([frontend/src/store/editorStore.ts]()) manages the state specific to the Tiptap-based script editor. This includes the current project ID, editor dirty state, last save time, loading indicators, script format, view modes, sidebar states, and derived data from script analysis (scenes, characters, duration, word count, confidence score). It also handles the state for L3 LLM completion.

#### State Properties

| Property | Type | Description |
|---|---|---|
| `projectId` | `string \| null` | The ID of the project currently open in the editor. |
| `isDirty` | `boolean` | Indicates if the editor content has unsaved changes. |
| `lastSavedAt` | `Date \| null` | Timestamp of the last successful save. |
| `isLoading` | `boolean` | Indicates if the editor is loading content. |
| `currentFormat` | `ScriptFormat` | The current script format (e.g., 'chinese_short'). |
| `currentRendering` | `TextRendering` | The current text rendering mode (e.g., 'cjk_zh'). |
| `viewMode` | `ViewMode` | The current editor view mode ('edit', 'storyboard', 'read', 'focus'). |
| `editorMode` | `EditorMode` | The overall editor mode ('full', 'embedded', 'focus'). |
| `leftSidebarCollapsed` | `boolean` | State of the left sidebar. |
| `rightSidebarCollapsed` | `boolean` | State of the right sidebar. |
| `activeRightPanel` | `string` | The currently active panel in the right sidebar. |
| `rightPanelLocked` | `boolean` | Indicates if the right panel is locked open. |
| `derivedScenes` | `DerivedScene[]` | List of scenes derived from script analysis. |
| `derivedCharacters` | `DerivedCharacter[]` | List of characters derived from script analysis. |
| `estimatedDuration` | `number` | Estimated duration of the script in seconds. |
| `wordCount` | `number` | Total word count of the script. |
| `confidenceScore` | `number` | Confidence score of the script's structural analysis (0-1). |
| `l3Status` | `L3Status` | Status of L3 LLM completion ('idle', 'loading', 'success', 'error'). |
| `l3Results` | `L3Result[] \| null` | Results from L3 LLM completion. |
| `l3LastFetchTime` | `number \| null` | Timestamp of the last L3 fetch. |

Sources: [frontend/src/store/editorStore.ts:36-66]()

#### Actions

The `editorStore` provides actions to modify its state, such as setting the project ID, marking the editor as dirty, updating derived data, and managing L3 completion status.
[frontend/src/store/editorStore.ts:68-97](), [frontend/src/store/editorStore.ts:126-158]()

*   `setProjectId(id)`: Sets the `projectId`.
*   `setDirty(dirty)`: Sets the `isDirty` flag.
*   `setLastSavedAt(date)`: Sets the `lastSavedAt` timestamp.
*   `setLoading(loading)`: Sets the `isLoading` flag.
*   `setFormat(format)`: Sets the `currentFormat`.
*   `setRendering(rendering)`: Sets the `currentRendering`.
*   `setViewMode(mode)`: Sets the `viewMode`.
*   `setEditorMode(mode)`: Sets the `editorMode`.
*   `toggleLeftSidebar()`: Toggles `leftSidebarCollapsed`.
*   `toggleRightSidebar()`: Toggles `rightSidebarCollapsed`.
*   `setActiveRightPanel(panel)`: Sets the `activeRightPanel`.
*   `setRightPanelLocked(locked)`: Sets the `rightPanelLocked` flag.
*   `updateDerivation(data)`: Updates derived data fields (`scenes`, `characters`, `duration`, `wordCount`, `confidenceScore`).
*   `setL3Status(status)`: Sets the `l3Status`.
*   `setL3Results(results)`: Sets the `l3Results`.
*   `setL3LastFetchTime(time)`: Sets the `l3LastFetchTime`.
*   `reset()`: Resets the store to its initial state.

Sources: [frontend/src/store/editorStore.ts:68-97](), [frontend/src/store/editorStore.ts:126-158]()

### `settingsStore`

(Not provided in the given files, but typically manages user preferences and application settings.)

### `desktopStore`

The `desktopStore` ([frontend/src/store/desktopStore.ts]()) manages state specific to the Tauri desktop application, primarily concerning the backend sidecar's readiness.

#### State Properties

| Property | Type | Description |
|---|---|---|
| `isDesktop` | `boolean` | Whether the application is running in a Tauri desktop environment. |
| `backendReady` | `boolean` | Whether the Python backend sidecar is ready and responsive. |
| `backendChecking` | `boolean` | Whether a health check for the backend is currently in progress. |
| `backendError` | `string \| null` | An error message if the backend failed to start or respond. |

Sources: [frontend/src/store/desktopStore.ts:10-17]()

#### Actions

*   `init()`: Detects if the app is running in desktop mode (`isTauri()`) and initializes `isDesktop`. If in desktop mode, it calls `startHealthCheck()`. In web mode, it assumes the backend is externally managed and sets `backendReady: true`. [frontend/src/store/desktopStore.ts:32-43]()
*   `startHealthCheck()`: Initiates a polling mechanism (`checkBackendReady()`) to determine if the backend is ready. It attempts up to `maxAttempts` (150, or 30 seconds at 200ms intervals) before reporting an error. [frontend/src/store/desktopStore.ts:45-72]()
*   `setBackendReady(ready)`: Directly sets the `backendReady` state. [frontend/src/store/desktopStore.ts:74]()

Sources: [frontend/src/store/desktopStore.ts:32-74]()

### `toastStore`

(Not provided in the given files, but typically manages transient UI notifications.)

### `usePlaygroundStore`

(Not provided in the given files, but typically manages state for the freeform generation playground.)

---

## API Client Layer

The frontend communicates with the FastAPI backend through a dedicated API client layer, primarily defined in `lib/api.ts` and `lib/scriptEditorApi.ts`. This layer handles API URL resolution, request serialization, and response deserialization.

### `lib/api.ts`

This file defines the main API client for general project and asset management.

#### API URL Resolution (`API_URL`)

The `API_URL` constant is dynamically determined based on the environment to ensure correct routing to the backend.
[frontend/src/lib/api.ts:11-39]()

1.  **Explicit Override**: If `NEXT_PUBLIC_API_URL` environment variable is set, it takes precedence.
2.  **Tauri Desktop**: If `window.location.protocol` is `tauri:` or `https:` with `hostname` `tauri.localhost`, it targets `http://127.0.0.1:BACKEND_PORT`.
3.  **Development Mode**: If `NODE_ENV` is `development`, it targets the same hostname as the frontend but on `BACKEND_PORT` (default `17177`).
4.  **Production/Packaged**: In production, the frontend is served by the backend, so it uses the same origin (`protocol`, `hostname`, `port`).
5.  **SSR Fallback**: Defaults to `http://localhost:BACKEND_PORT` for server-side rendering.

```mermaid
graph TD
    A[Start: getApiUrl()] --> B{NEXT_PUBLIC_API_URL set?};
    B -- Yes --> C[Return NEXT_PUBLIC_API_URL];
    B -- No --> D{Running in browser (window defined)?};
    D -- No --> E[Return http://localhost:BACKEND_PORT (SSR)];
    D -- Yes --> F{Tauri Desktop (tauri: protocol or tauri.localhost)?};
    F -- Yes --> G[Return http://127.0.0.1:BACKEND_PORT];
    F -- No --> H{NODE_ENV === 'development'?};
    H -- Yes --> I[Return ${protocol}//${hostname}:${BACKEND_PORT}];
    H -- No --> J[Return ${protocol}//${hostname}${port ? ':' + port : ''} (Same Origin)];
```
Sources: [frontend/src/lib/api.ts:11-39]()

#### API Client (`api`)

The `api` object (not explicitly shown in the provided `api.ts` snippet, but implied by its usage in `projectStore.ts`) would contain methods for interacting with various backend endpoints. These methods typically wrap `axios` calls.

Example methods (inferred from `projectStore.ts` usage):

*   `createProject(title, text)`: `POST /projects`
*   `reparseProject(id, script)`: `POST /projects/{id}/reparse`
*   `getProjects()`: `GET /projects`
*   `getProject(id)`: `GET /projects/{id}`
*   `deleteProject(id)`: `DELETE /projects/{id}`
*   `analyzeScriptForStyles(scriptId, text)`: `POST /projects/{id}/analyze_script_for_styles`
*   `createSeries(title, description)`: `POST /series`
*   `getSeriesList()`: `GET /series`
*   `getSeries(id)`: `GET /series/{id}`
*   `updateSeries(id, data)`: `PATCH /series/{id}`
*   `deleteSeries(id)`: `DELETE /series/{id}`
*   `getGlobalAssetLibrary()`: `GET /library`
*   `deleteGlobalAsset(assetId, assetType, force)`: `DELETE /library/{asset_type}/{asset_id}`

Sources: [frontend/src/store/projectStore.ts:290-590]()

### `lib/scriptEditorApi.ts`

This file provides specific API calls related to the script editor's functionality, such as document persistence, snapshots, and LLM-driven content derivation.

#### API Base URL

It reuses the same `getApiUrl()` logic as `lib/api.ts` to determine `API_BASE`.
[frontend/src/lib/scriptEditorApi.ts:4-27]()

#### `scriptEditorApi` Methods

| Method | Endpoint | Description |
|---|---|---|
| `saveDocument(projectId, content, createSnapshot)` | `POST /projects/{projectId}/document` | Saves the editor's JSON content to the backend. Optionally creates a snapshot. |
| `loadDocument(projectId)` | `GET /projects/{projectId}/document` | Loads the editor's JSON content for a project. |
| `listSnapshots(projectId)` | `GET /projects/{projectId}/document/snapshots` | Retrieves a list of available document snapshots. |
| `createSnapshot(projectId)` | `POST /projects/{projectId}/document/snapshots` | Creates a new snapshot of the current document. |
| `restoreSnapshot(projectId, timestamp)` | `POST /projects/{projectId}/document/snapshots/{timestamp}/restore` | Restores the document to a previous snapshot. |
| `importDocument(projectId, file)` | `POST /projects/{projectId}/document/import` | Imports a document (FDX/Fountain/TXT) and converts it to Tiptap JSON. |
| `exportDocument(projectId, content, format)` | `POST /projects/{projectId}/document/export` | Exports the Tiptap JSON content to a specified format (PDF/DOCX). |
| `syncDerivation(projectId, data)` | `POST /projects/{projectId}/sync_derivation` | Synchronizes derived data (e.g., scenes, characters) to the backend. |
| `deriveGaps(projectId, params)` | `POST /projects/{projectId}/derive_gaps` | Requests L3 LLM completion for missing entities (props, beats, locations). |
| `confirmShotBlock(projectId, shotId, data)` | `POST /projects/{projectId}/shot_blocks/{shotId}/confirm` | Confirms a `ShotBlock` in the script editor. |

Sources: [frontend/src/lib/scriptEditorApi.ts:40-129]()

### `lib/transport.ts`

This file provides a transport layer abstraction (`tauriApiRequest`) that allows the same frontend code to make API requests in both web and Tauri desktop environments.
[frontend/src/lib/transport.ts:1-89]()

#### `isTauri()`

A utility function to detect if the application is running within a Tauri environment by checking for `window.__TAURI__`.
[frontend/src/lib/transport.ts:10-12]()

#### `tauriApiRequest<T>(method, path, body?)`

This function conditionally routes API requests:
[frontend/src/lib/transport.ts:24-67]()

*   **Tauri Mode**: If `isTauri()` is true, it dynamically imports `@tauri-apps/api/core` and uses `invoke('api_proxy', ...)` to send the request to the Rust backend, which then proxies it to the Python sidecar.
*   **Web Mode**: If not in Tauri, it uses standard `fetch` API to make HTTP requests to the `baseUrl` (resolved from `NEXT_PUBLIC_API_URL` or `http://localhost:17177`).

#### `checkBackendReady()`

This function performs a health check on the backend, also adapting to the environment:
[frontend/src/lib/transport.ts:72-89]()

*   **Tauri Mode**: Invokes `check_backend_health` via Tauri IPC.
*   **Web Mode**: Makes a `GET` request to `/health` on the backend, with a 2-second timeout.

### API Client and Transport Diagram

```mermaid
graph TD
    FrontendApp[Frontend Application] -->|Calls API methods| APIClient[lib/api.ts & lib/scriptEditorApi.ts]
    APIClient -->|Uses transport layer| Transport[lib/transport.ts]

    subgraph "Transport Layer (lib/transport.ts)"
        Transport --> IsTauri{isTauri()?}
        IsTauri -- Yes --> TauriIPC[Tauri IPC (invoke)]
        IsTauri -- No --> WebFetch[Web Fetch API]
    end

    TauriIPC --> RustBackend[Rust Tauri Backend]
    RustBackend --> PythonSidecar[Python FastAPI Backend]
    WebFetch --> PythonFastAPI[Python FastAPI Backend]

    PythonFastAPI --> DataStore[(output/projects.json, etc.)]
    PythonSidecar --> DataStore

    style FrontendApp fill:#f9f,stroke:#333,stroke-width:2px
    style APIClient fill:#bbf,stroke:#333,stroke-width:2px
    style Transport fill:#ccf,stroke:#333,stroke-width:2px
    style TauriIPC fill:#eef,stroke:#333,stroke-width:1px
    style WebFetch fill:#eef,stroke:#333,stroke-width:1px
    style RustBackend fill:#fcf,stroke:#333,stroke-width:2px
    style PythonSidecar fill:#afa,stroke:#333,stroke-width:2px
    style PythonFastAPI fill:#afa,stroke:#333,stroke-width:2px
    style DataStore fill:#ffc,stroke:#333,stroke-width:2px
```
Sources: [frontend/src/lib/api.ts:1-178](), [frontend/src/lib/scriptEditorApi.ts:1-129](), [frontend/src/lib/transport.ts:1-89]()

---

## Polling Patterns

The frontend employs polling for long-running backend tasks, such as asset generation and video processing, to update the UI with the latest status.

### Backend Task Status

The backend's `VideoTask` model ([src/apps/comic_gen/models.py:250-266]()) and `VideoTask` interface ([frontend/src/lib/api.ts:125-166]()) define a `status` field that can be `pending`, `processing`, `completed`, or `failed`. The `ComicGenPipeline` ([src/apps/comic_gen/pipeline.py:146-153]()) also includes logic to recover orphan tasks (tasks left in `pending` or `processing` after a backend restart) by marking them as `failed`.

### Frontend Polling Implementation

Polling is typically implemented using `setInterval` or recursive `setTimeout` calls within React hooks or Zustand actions.

#### Example: `useAutoSave`

The `useAutoSave` hook ([frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts]()) demonstrates a polling pattern for saving editor content:

*   It uses `setInterval` to trigger a `save()` operation every `AUTOSAVE_INTERVAL_MS` (30 seconds) if `isDirty` is true. [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:42-55]()
*   The `save()` function calls `scriptEditorApi.saveDocument()`. [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:29]()

#### Example: `useL3Completion`

The `useL3Completion` hook ([frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts]()) uses a debounced polling pattern for LLM-driven content completion:

*   It debounces editor updates using `setTimeout` to trigger `fetchL3()` after `DEBOUNCE_MS` (2 seconds) of inactivity. [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:112-119]()
*   `fetchL3()` calls `scriptEditorApi.deriveGaps()` to get LLM completion results. [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:80]()
*   It includes logic to prevent frequent calls by checking `l3LastFetchTime` against `CACHE_TTL_MS` (5 minutes). [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:53]()
*   An `AbortController` is used to cancel previous in-flight requests if a new one is triggered. [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:66-69]()

#### Example: `desktopStore` Health Check

The `desktopStore`'s `startHealthCheck()` action ([frontend/src/store/desktopStore.ts:45-72]()) uses a recursive `setTimeout` to poll `checkBackendReady()` every 200ms for up to 30 seconds.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:1-92](), [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:1-148](), [frontend/src/store/desktopStore.ts:45-72](), [frontend/src/lib/transport.ts:72-89](), [src/apps/comic_gen/models.py:250-266](), [frontend/src/lib/api.ts:125-166](), [src/apps/comic_gen/pipeline.py:146-153]()

---

# Page: Project Workspace and Pipeline Steps

# Project Workspace and Pipeline Steps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/messages/en.json
- frontend/messages/zh.json
- frontend/src/components/layout/PipelineSidebar.tsx
- frontend/src/components/project/ProjectClient.tsx

</details>



This page provides an overview of the `ProjectClient` component, which orchestrates the project workspace in LumenX Studio. It details how the client selects between `LEGACY_STEPS` and `UNIFIED_STEPS` based on the project's workflow mode, computes the status of each pipeline step, handles custom navigation events, and manages modals for entity extraction confirmation and voice-related tasks. This page serves as a high-level guide, with detailed explanations for each module provided in linked child pages.

## Pipeline Workflow Selection

The `ProjectClient` component dynamically determines the set of pipeline steps to display based on the `workflow_mode` of the `currentProject` and the `content_mode` of its associated series.

- If `currentProject?.workflow_mode` is not `"r2v"`, the `LEGACY_STEPS` array is used. This path supports older projects or those explicitly configured for the legacy workflow.
- If `currentProject?.workflow_mode` is `"r2v"`, the `UNIFIED_STEPS` array is used. This represents the modern, unified R2V workflow.
    - Furthermore, if the `seriesContentMode` is `"freeform"`, the "Script" step is omitted from `UNIFIED_STEPS`, and the remaining steps are re-numbered accordingly. This caters to projects that do not start with a traditional script.

The `LEGACY_STEPS` define a 6-step pipeline, while `UNIFIED_STEPS` define a 5-step pipeline. The labels and icons for these steps are defined within the `ProjectClient.tsx` file.

**Pipeline Step Selection Logic**
```mermaid
graph TD
    A[ProjectClient] --> B{currentProject.workflow_mode == "r2v"?};
    B -- Yes --> C{seriesContentMode == "freeform"?};
    C -- Yes --> D[UNIFIED_STEPS - "script" step];
    C -- No --> E[UNIFIED_STEPS];
    B -- No --> F[LEGACY_STEPS];

    D --> G[Render PipelineSidebar with selected steps];
    E --> G;
    F --> G;
```
Sources: [frontend/src/components/project/ProjectClient.tsx:85-104]()

## Step Status Computation

Each step in the pipeline can display a status indicator (`"ready"`, `"idle"`, `"gated"`) and an optional `statusLabel`. This status is computed dynamically within `ProjectClient` based on the current state of the `currentProject` object.

- **`script`**: Currently status-less, as there's no direct field on the episode to verify its "done" state.
- **`art_direction`**: Marked `"ready"` if `currentProject?.art_direction` exists, otherwise `"idle"`.
- **`cast`**: Marked `"ready"` if `currentProject?.characters` exist. The `statusLabel` indicates the number of characters and how many have `voice_id`s bound.
- **`storyboard_r2v` / `storyboard`**: Marked `"ready"` if `currentProject?.frames` exist.
- **`motion`**: Marked `"ready"` if there are `video_tasks` with `status` other than `"pending"`.
- **`assembly`**: Marked `"ready"` if `currentProject?.merged_video_url` exists. It is `"gated"` if there are no frames, but remains clickable.

These statuses provide visual cues in the `PipelineSidebar` to guide the user through the workflow.

Sources: [frontend/src/components/project/ProjectClient.tsx:112-129](), [frontend/src/components/layout/PipelineSidebar.tsx:20-25]()

## Custom Navigation Events

The `ProjectClient` handles navigation between pipeline steps. When a step is clicked in the `PipelineSidebar`, the `onStepChange` handler updates the `activeStep` state, which in turn renders the corresponding module.

The `PipelineSidebar` also provides a breadcrumb navigation system. The `handleBack` function allows users to navigate back through the project hierarchy by manipulating `window.location.hash`.

Sources: [frontend/src/components/project/ProjectClient.tsx:59-60](), [frontend/src/components/layout/PipelineSidebar.tsx:47-58]()

## Modals Hosted by ProjectClient

`ProjectClient` is responsible for hosting several key modals that facilitate various pipeline operations:

-   **`ModelSettingsModal`**: Allows users to configure model-specific settings.
-   **`EnvConfigDialog`**: Provides an interface for environment configuration.
-   **`PromptConfigModal`**: Enables customization of prompt templates.
-   **`EntityConfirmModal`**: This modal is crucial for the entity extraction and reconciliation process. It appears after script processing to confirm or reconcile extracted characters, scenes, and props with existing series entities.

Sources: [frontend/src/components/project/ProjectClient.tsx:20-24](), [frontend/src/components/project/ProjectClient.tsx:60-62]()

## Module Summary and Child Pages

Each step in the pipeline corresponds to a specific module, detailed in its own child page.

| Step ID | Module Component | Purpose | Child Page |
|---|---|---|---|
| `script` | `ScriptProcessor` | Script ingestion, parsing, and entity extraction. | [Script Module and Art Direction](#4.3.1) |
| `art_direction` | `ArtDirection` | Defining the visual style and aesthetic for the project. | [Script Module and Art Direction](#4.3.1) |
| `cast` | `Cast` | Managing characters, scenes, and props, including asset generation and voice binding (unified workflow). | [Cast and Consistency Vault](#4.3.2) |
| `assets` | `ConsistencyVault` | Managing characters, scenes, and props, including asset generation (legacy workflow). | [Cast and Consistency Vault](#4.3.2) |
| `storyboard_r2v` | `StoryboardR2V` | Composing shots, refining prompts, and generating takes for the R2V workflow. | [Storyboard R2V Workbench](#4.3.3) |
| `storyboard` | `StoryboardComposer` | Arranging frames and rendering images for the legacy I2V workflow. | [Legacy Storyboard, Motion and Assembly](#4.3.4) |
| `motion` | `VideoGenerator` | Generating video clips from storyboard frames (legacy workflow). | [Legacy Storyboard, Motion and Assembly](#4.3.4) |
| `assembly` | `VideoAssembly` | Assembling video clips, mixing audio, and exporting the final video. | [Legacy Storyboard, Motion and Assembly](#4.3.4) |

Sources: [frontend/src/components/project/ProjectClient.tsx:13-19](), [frontend/src/components/project/ProjectClient.tsx:35-56]()

### Script Module and Art Direction

This module covers the initial stages of content creation, from script ingestion to defining the visual style. It involves the `ScriptProcessor` for parsing scripts and extracting entities, and the `ArtDirection` module for setting the project's aesthetic. The `EntityConfirmModal` plays a key role in reconciling extracted entities.

For details, see [Script Module and Art Direction](#4.3.1).

### Cast and Consistency Vault

This section details how characters, scenes, and props are managed. It covers the `Cast` module for unified workflows, including asset browsing, generation, variant selection, and voice management via modals like `VoicePicker` and `VoiceClone`. For legacy workflows, the `ConsistencyVault` handles similar asset management.

For details, see [Cast and Consistency Vault](#4.3.2).

### Storyboard R2V Workbench

This module focuses on the modern R2V workflow for storyboarding. It describes the `StoryboardR2V` component and its sub-components for shot composition, prompt refinement, candidate generation, and task management. It also touches upon the `t2i_i2v` vs `direct_r2v` generation modes.

For details, see [Storyboard R2V Workbench](#4.3.3).

### Legacy Storyboard, Motion and Assembly

This section covers the older I2V pipeline path. It includes the `StoryboardComposer` for frame arrangement, `VideoGenerator` for creating video clips, and `VideoAssembly` for merging and exporting the final video.

For details, see [Legacy Storyboard, Motion and Assembly](#4.3.4).

---

# Page: Script Module and Art Direction

# Script Module and Art Direction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/scripts/check-playground-colors.mjs
- frontend/src/components/common/GroupedModelGrid.tsx
- frontend/src/components/modals/UploadAssetModal.tsx
- frontend/src/components/modules/ArtDirection.tsx
- frontend/src/components/modules/Cast.tsx
- frontend/src/components/modules/EntityConfirmModal.tsx
- frontend/src/components/modules/ScriptProcessor.tsx
- frontend/src/components/modules/VideoAssembly.tsx
- frontend/src/components/modules/cast/VoiceCloneModal.tsx
- frontend/src/components/modules/cast/VoiceDesignModal.tsx
- frontend/src/components/modules/cast/VoicePickerModal.tsx
- frontend/src/components/series/SeriesArtDirectionPanel.tsx
- frontend/src/components/settings/UpdateChecker.tsx

</details>



This page documents the Script Module, focusing on the `ScriptProcessor` component for script editing and entity management, and the `ArtDirection` module for defining visual styles. It covers how entities are extracted and reconciled, how art styles are recommended and applied, and how style configurations propagate through the pipeline.

---

## Script Processor Module

The Script Processor Module is the first step in the LumenX Studio production pipeline. It provides a script text editor, an AI-powered entity extraction flow, and an entity management panel where characters, scenes, and props extracted from the script can be inspected, edited, and managed. This page documents the `ScriptProcessor` React component and its subcomponents.

For details on the backend LLM processing that parses the script, see [LLM Integration and Prompt Assembly](#2.4). For the Zustand store that holds project and entity state, see [State Management and API Client](#4.2). For the API client methods invoked here, see [State Management and API Client](#4.2).

---

## Component Overview

The `ScriptProcessor` component is defined in [frontend/src/components/modules/ScriptProcessor.tsx]() and renders a two-panel layout:

- **Left panel**: A full-height textarea for editing the raw script text.
- **Right panel** (collapsible): The Entity Recognition Panel, listing all `ScriptNode` objects derived from the current project.

A floating attribute modal overlays both panels when a node is selected, and a `CreateEntityDialog` modal is used to manually add new entities.

**Layout of `ScriptProcessor`**

```mermaid
graph TD
    SP["ScriptProcessor"]
    SP --> LE["Left: Script Editor (textarea)"]
    SP --> EP["Right: Entity Recognition Panel"]
    SP --> AM["Floating Attribute Modal (AnimatePresence)"]
    SP --> CD["CreateEntityDialog (AnimatePresence)"]
    EP --> NL["Node List (ScriptNode[])"]
    EP --> PlusBtn["Plus Button -> setIsCreateDialogOpen"]
    NodeCard["NodeCard (click -> setSelectedNode)"]
    NL --> NodeCard
    NodeCard --> DeleteBtn["Trash2 Button -> handleDeleteNode"]
    AM --> SaveBtn["Save Button -> api.updateAssetAttributes"]
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:129-356]()

---

## ScriptNode Interface

`ScriptNode` is a local TypeScript interface that provides a flat, unified representation of characters, scenes, and props extracted from the backend `Project` model. It is defined at [frontend/src/components/modules/ScriptProcessor.tsx:9-19]().

| Field | Type | Applicable To | Description |
|---|---|---|---|
| `type` | `"character" \| "scene" \| "prop"` | All | Entity category |
| `id` | `string` (optional) | All | Backend entity ID |
| `name` | `string` | All | Display name |
| `desc` | `string` | All | Visual description |
| `age` | `string` (optional) | character | Character age |
| `gender` | `string` (optional) | character | Character gender |
| `clothing` | `string` (optional) | character | Clothing description |
| `visual_weight` | `number` (optional) | character, scene | Importance scale 1–5 |

The component populates `nodes: ScriptNode[]` from `currentProject` in a `useEffect` that runs whenever `currentProject` changes [frontend/src/components/modules/ScriptProcessor.tsx:50-88](). The mapping is:

- `currentProject.characters` → `type: "character"`, mapping `description → desc`, `age`, `gender`, `clothing`, `visual_weight`
- `currentProject.scenes` → `type: "scene"`, mapping `description → desc`, `visual_weight`
- `currentProject.props` → `type: "prop"`, mapping `description → desc`

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:9-19](), [frontend/src/components/modules/ScriptProcessor.tsx:50-88]()

---

## Entity Extraction Flow

Clicking the "提取实体" (Extract Entities) button triggers `handleAnalyze`, which calls `analyzeProject(script)` from `useProjectStore`.

**Entity Extraction Data Flow**

```mermaid
sequenceDiagram
    participant User
    participant ScriptProcessor
    participant useProjectStore
    participant api_ts as "api.ts"
    participant Backend as "PUT /projects/{id}/reparse"

    User->>ScriptProcessor: "Click 提取实体"
    ScriptProcessor->>useProjectStore: "analyzeProject(script)"
    useProjectStore->>useProjectStore: "set({ isAnalyzing: true })"
    useProjectStore->>api_ts: "api.extractPreview(currentProject.id, script)"
    api_ts->>Backend: "PUT /projects/{scriptId}/extract_preview { script_text }"
    Backend-->>api_ts: "ExtractionPreview (characters, scenes, props)"
    api_ts-->>useProjectStore: "preview"
    useProjectStore->>useProjectStore: "set({ pendingExtraction: preview, pendingExtractionScript: script, isAnalyzing: false })"
    useProjectStore-->>ScriptProcessor: "pendingExtraction updated"
    ScriptProcessor->>ScriptProcessor: "useEffect -> open ReconcileModal if series_id"
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:100-147](), [frontend/src/store/projectStore.ts:261-287](), [frontend/src/lib/api.ts:72-75]()

The `isAnalyzing` boolean from the store drives the spinner animation on the "提取实体" button and its disabled state.

### Entity Reconciliation (`EntityConfirmModal`)

After `api.extractPreview` completes, if the current project belongs to a series (`currentProject?.series_id` is not null), a `lumenx:openReconcile` event is dispatched [frontend/src/components/modules/ScriptProcessor.tsx:90-98](). This event is handled by `ScriptProcessor` to open the `ReconcileModal` (which is `EntityConfirmModal` in the codebase) [frontend/src/components/modules/EntityConfirmModal.tsx]().

The `EntityConfirmModal` allows users to:
- **Review extracted entities**: See newly extracted characters, scenes, and props.
- **Reconcile with existing series entities**: Match new entities to existing ones in the series or create new ones.
- **Confirm or discard**: Apply the changes to the project or cancel.

This reconciliation step is crucial for maintaining consistency across episodes in a series.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:90-98](), [frontend/src/components/modules/EntityConfirmModal.tsx]()

---

## Script Text Editing

The script textarea at [frontend/src/components/modules/ScriptProcessor.tsx:157-170]() is an uncontrolled-style textarea bound to local `script` state. On every keystroke, it:

1. Updates local `script` state via `setScript`.
2. Calls `updateProject(currentProject.id, { originalText: newText })` to keep the Zustand store's `currentProject.originalText` in sync.

This local sync does **not** persist to the backend — persistence only happens when the user triggers `handleAnalyze` (re-parse).

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:157-170]()

---

## Entity Recognition Panel

The right panel is animated with `framer-motion` and toggled by a collapse button [frontend/src/components/modules/ScriptProcessor.tsx:174-245](). It renders each `ScriptNode` as a card with:

- An icon indicating type: `User` (blue) for characters, `MapPin` (green) for scenes, `Box` (yellow) for props.
- A `visual_weight` bar (5-segment indicator) shown when `node.visual_weight` is set.
- A `Trash2` delete button visible on hover, calling `handleDeleteNode`.
- Click on the card → `setSelectedNode(node)` to open the attribute modal.

A `+` button in the panel header opens the `CreateEntityDialog`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:174-245]()

---

## CRUD Operations

### Delete Entity

`handleDeleteNode` at [frontend/src/components/modules/ScriptProcessor.tsx:150-166]() dispatches to the correct `crudApi` method based on `node.type`, then refreshes the project:

| `node.type` | API call |
|---|---|
| `"character"` | `crudApi.deleteCharacter(projectId, node.id)` |
| `"scene"` | `crudApi.deleteScene(projectId, node.id)` |
| `"prop"` | `crudApi.deleteProp(projectId, node.id)` |

After deletion, `api.getProject(currentProject.id)` is called to fetch the updated project, which is then written to the store via `updateProject`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:150-166]()

### Create Entity

`handleCreateNode` at [frontend/src/components/modules/ScriptProcessor.tsx:356]() receives `{ name, description, type }` from `CreateEntityDialog` and dispatches:

| `data.type` | API call |
|---|---|
| `"character"` | `crudApi.createCharacter(projectId, data)` |
| `"scene"` | `crudApi.createScene(projectId, data)` |
| `"prop"` | `crudApi.createProp(projectId, data)` |

After creation, the project is re-fetched and the store is updated.

**CRUD Call Graph**

```mermaid
flowchart TD
    SP["ScriptProcessor"]
    SP -->|"handleDeleteNode"| D{"node.type?"}
    D -->|"character"| DC["crudApi.deleteCharacter"]
    D -->|"scene"| DS["crudApi.deleteScene"]
    D -->|"prop"| DP["crudApi.deleteProp"]

    SP -->|"handleCreateNode"| C{"node.type?"}
    C -->|"character"| CC["crudApi.createCharacter"]
    C -->|"scene"| CS["crudApi.createScene"]
    C -->|"prop"| CP["crudApi.createProp"]

    DC --> GET["api.getProject -> updateProject"]
    DS --> GET
    DP --> GET
    CC --> GET
    CS --> GET
    CP --> GET
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:150-166](), [frontend/src/components/modules/ScriptProcessor.tsx:356](), [frontend/src/lib/api.ts:504-550]()

---

## Attribute Editing Modal

When a `ScriptNode` is selected, a full-screen overlay renders at [frontend/src/components/modules/ScriptProcessor.tsx:248-356](). The modal presents:

- **Visual Description** (`desc`): textarea, editable for all entity types.
- **Age**, **Gender**, **Clothing**: text inputs shown only for `type === "character"`.
- **Visual Weight**: a 1–5 button row shown for `character` and `scene` types. The tooltip labels convey: `1` = background extra, `3` = supporting character, `5` = core protagonist (requires LoRA training).

All edits via form fields call `handleNodeUpdate`, which updates local `nodes[]` state and `selectedNode` immediately without any API call [frontend/src/components/modules/ScriptProcessor.tsx:123-127]().

The **"保存配置"** (Save Configuration) button at [frontend/src/components/modules/ScriptProcessor.tsx:344-356]() persists edits to the backend by constructing an `attributes` object and calling `api.updateAssetAttributes(projectId, node.id, node.type, attributes)`. On success it calls `updateProject` with the returned updated project.

**Attribute fields sent per entity type:**

| Field | Character | Scene | Prop |
|---|---|---|---|
| `description` | ✓ | ✓ | ✓ |
| `visual_weight` | ✓ | ✓ | — |
| `age` | ✓ | — | — |
| `gender` | ✓ | — | — |
| `clothing` | ✓ | — | — |

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:248-356](), [frontend/src/lib/api.ts:358-365]()

---

## CreateEntityDialog Sub-component

`CreateEntityDialog` is defined at [frontend/src/components/modules/ScriptProcessor.tsx:356](). It is a self-contained modal with:

- A type selector toggle between `"character"`, `"scene"`, and `"prop"`.
- A **Name** text input (required).
- A **Description** textarea.
- A **Create** button calling `onCreate({ name, description, type })`.

It renders into the same `z-50` overlay layer as the attribute modal. The `onClose` and `onCreate` handlers are passed down from `ScriptProcessor`.

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:356]()

---

## State Dependencies

**Component state and store connections**

```mermaid
flowchart TD
    subgraph "useProjectStore (Zustand)"
        CP["currentProject"]
        UP["updateProject()"]
        AP["analyzeProject()"]
        IA["isAnalyzing"]
        PE["pendingExtraction"]
    end

    subgraph "ScriptProcessor (local state)"
        SC["script: string"]
        ND["nodes: ScriptNode[]"]
        SN["selectedNode: ScriptNode | null"]
        SP2["showPanel: boolean"]
        ICD["isCreateDialogOpen: boolean"]
        RO["reconcileOpen: boolean"]
    end

    CP -->|"useEffect sync"| ND
    CP -->|"originalText"| SC
    AP -->|"sets"| IA
    IA -->|"drives button disabled + spinner"| SC
    PE -->|"triggers"| RO

    SC -->|"updateProject on change"| UP
    SN -->|"api.updateAssetAttributes on save"| CP
```

Sources: [frontend/src/components/modules/ScriptProcessor.tsx:21-35](), [frontend/src/store/projectStore.ts:189-231]()

---

## API Methods Used

| Method | Location | Purpose |
|---|---|---|
| `analyzeProject(script)` | `useProjectStore` | Re-parse script via `PUT /projects/{id}/reparse` |
| `api.extractPreview(projectId, script)` | `api.ts` | Extract entities from script for preview/reconciliation |
| `api.getProject(id)` | `api.ts` | Refresh project after CRUD ops |
| `api.updateAssetAttributes(...)` | `api.ts` | Persist attribute edits from the modal |
| `crudApi.createCharacter(...)` | `api.ts` | Create a new character entity |
| `crudApi.deleteCharacter(...)` | `api.ts` | Delete a character entity |
| `crudApi.createScene(...)` | `api.ts` | Create a new scene entity |
| `crudApi.deleteScene(...)` | `api.ts` | Delete a scene entity |
| `crudApi.createProp(...)` | `api.ts` | Create a new prop entity |
| `crudApi.deleteProp(...)` | `api.ts` | Delete a prop entity |
| `updateProject(id, data)` | `useProjectStore` | Write refreshed project back to store |

Sources: [frontend/src/lib/api.ts:49-586](), [frontend/src/store/projectStore.ts:261-287]()

---

## Art Direction Module

The `ArtDirection` module, implemented in [frontend/src/components/modules/ArtDirection.tsx](), allows users to define and apply a visual style to their project. This style influences subsequent asset generation steps (e.g., character images, scene backgrounds, storyboard frames).

### Core Functionality

The module provides:
- **Style Recommendation**: AI-generated style suggestions.
- **Style Presets**: Predefined visual styles.
- **Custom Styles**: User-defined styles with positive and negative prompts.
- **Series-level Inheritance**: Art direction can be inherited from a parent series.
- **Prompt Management**: Editing positive and negative prompts for selected styles.

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204]()

### Data Flow and State Management

The `ArtDirection` component interacts heavily with the `useProjectStore` Zustand store to manage the current project's art direction settings.

```mermaid
graph TD
    User[("User Interaction")] --> ArtDirectionComponent["ArtDirection (frontend/src/components/modules/ArtDirection.tsx)"]

    subgraph Frontend State
        ADState["Local State (selectedStyle, customStyles, aiRecommendations, presets, categories, etc.)"]
        ProjectStore["useProjectStore (currentProject, updateProject, analyzeArtStyle, isAnalyzingArtStyle)"]
    end

    subgraph Backend API
        API["api.ts (getStylePresets, analyzeArtStyle, updateProjectArtDirection, updateSeries, getSeries, clearProjectArtDirection)"]
    end

    ArtDirectionComponent --> ADState
    ArtDirectionComponent --> ProjectStore
    ProjectStore --> API
    API --> Backend["Backend (src/apps/comic_gen/api.py)"]

    ADState -- "Updates UI" --> ArtDirectionComponent
    ProjectStore -- "Provides project data" --> ArtDirectionComponent
    Backend -- "Returns data" --> API
    API -- "Updates project/series" --> ProjectStore
```

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204](), [frontend/src/store/projectStore.ts]()

Key state variables and their roles:
- `currentProject`: The active project, containing its `art_direction` configuration.
- `selectedStyle`: The currently chosen `StyleConfig` for the project.
- `customStyles`: User-created styles.
- `aiRecommendations`: Styles suggested by AI.
- `presets`, `categories`: Loaded from `api.getStylePresets()`.
- `seriesBaseline`: The `StyleConfig` inherited from the parent series, if any.

Sources: [frontend/src/components/modules/ArtDirection.tsx:20-29](), [frontend/src/components/modules/ArtDirection.tsx:56-59]()

### Style Recommendation

The "AI 推荐" (AI Recommendation) feature is triggered by `analyzeArtStyle` from `useProjectStore` [frontend/src/components/modules/ArtDirection.tsx:20](). This calls the backend API to generate `ai_recommendations` based on the script content. These recommendations are then displayed to the user.

Sources: [frontend/src/components/modules/ArtDirection.tsx:20]()

### Style Presets and Custom Styles

The module fetches a list of `StylePreset` and `StylePresetCategory` objects from the backend via `api.getStylePresets()` [frontend/src/components/modules/ArtDirection.tsx:130](). These presets are displayed in a categorized grid. Users can select a preset, or create/edit custom styles.

Each `StyleConfig` (whether preset, recommended, or custom) includes:
- `id`: Unique identifier.
- `name`: Display name.
- `positive_prompt`: Text to guide image generation (e.g., "cinematic lighting, vibrant colors").
- `negative_prompt`: Text to avoid in image generation (e.g., "blurry, low quality").

Sources: [frontend/src/components/modules/ArtDirection.tsx:130](), [frontend/src/components/modules/ArtDirection.tsx:134-142]()

### Series-level Art Direction

LumenX supports inheriting art direction from a parent series.
- If a project is part of a series (`currentProject?.series_id` is set) and has no explicit `art_direction` configured, it **inherits** the `art_direction` from the series (`seriesBaseline`) [frontend/src/components/modules/ArtDirection.tsx:66-78]().
- Users can **override** the series baseline by applying a project-specific style.
- A project's art direction can be **promoted** to become the series baseline [frontend/src/components/modules/ArtDirection.tsx:114-128]().
- The project's art direction can be **reset** to inherit from the series again [frontend/src/components/modules/ArtDirection.tsx:88-112]().

This inheritance mechanism ensures visual consistency across episodes in a series while allowing for episode-specific variations.

Sources: [frontend/src/components/modules/ArtDirection.tsx:66-78](), [frontend/src/components/modules/ArtDirection.tsx:88-112](), [frontend/src/components/modules/ArtDirection.tsx:114-128]()

### Prompt Management

Users can edit the `positive_prompt` and `negative_prompt` associated with a selected style. These prompts are crucial for guiding the image generation models. The `resolvePositivePrompt` helper function ensures that the correct positive prompt is displayed, falling back to the preset's prompt if a custom one isn't defined [frontend/src/components/modules/ArtDirection.tsx:134-142]().

Sources: [frontend/src/components/modules/ArtDirection.tsx:134-142]()

### Downstream Propagation of `style_config`

The `style_config` chosen in the Art Direction module is stored within the `currentProject.art_direction.style_config` object in the `useProjectStore`. This `style_config` is then propagated downstream to other modules that perform asset generation.

For example, when generating character images, scene images, or storyboard frames, the `AssetGenerator` (backend) and `StoryboardR2V` (frontend) modules access this `style_config` to construct appropriate prompts for the underlying image/video generation models. The `positive_prompt` and `negative_prompt` from the `style_config` are appended or prepended to the entity-specific prompts, ensuring that all generated visuals adhere to the chosen art style.

This centralized `style_config` ensures a consistent visual aesthetic throughout the entire project pipeline.

Sources: [frontend/src/components/modules/ArtDirection.tsx:1-1204](), [frontend/src/store/projectStore.ts]()

---

# Page: Cast and Consistency Vault

# Cast and Consistency Vault

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ArtDirection.tsx
- frontend/src/components/modules/AssetGrid.tsx
- frontend/src/components/modules/Cast.tsx
- frontend/src/components/modules/CharacterWorkbench.tsx
- frontend/src/components/modules/ConsistencyVault.tsx
- frontend/src/components/modules/StoryboardComposer.tsx
- frontend/src/components/modules/cast/CastWorkbenchModal.tsx
- frontend/src/components/modules/cast/VoiceCloneModal.tsx
- frontend/src/components/modules/cast/VoiceDesignModal.tsx
- frontend/src/components/modules/cast/VoicePickerModal.tsx
- frontend/src/components/modules/storyboard-r2v/AssetDrawer.tsx
- frontend/src/components/modules/storyboard-r2v/VideoConfigModal.tsx
- frontend/src/components/project/CreateProjectDialog.tsx
- src/apps/comic_gen/assets.py

</details>



This page documents the asset management features within LumenX Studio, focusing on the **Cast** module (for the unified R2V workflow) and the legacy **Consistency Vault** (for the I2V workflow). These modules provide interfaces for browsing, generating, uploading, and managing reference images and motion-reference videos for characters, scenes, and props. They are crucial for building and maintaining the visual reference library consumed by downstream modules like Storyboard and Video Generation.

The scope includes the frontend components `frontend/src/components/modules/Cast.tsx`, `frontend/src/components/modules/cast/CastWorkbenchModal.tsx`, `frontend/src/components/modules/ConsistencyVault.tsx`, and `frontend/src/components/modules/CharacterWorkbench.tsx`, along with shared sub-components like `VariantSelector`, `VideoVariantSelector`, `UploadAssetModal`, `VoicePickerModal`, `VoiceCloneModal`, and `VoiceDesignModal`. For backend asset generation logic, refer to [2.5. Asset Generation](). For how these assets are consumed, see [4.3.3. Storyboard R2V Workbench]() and [4.3.4. Legacy Storyboard, Motion and Assembly]().

## Workflow Modes and Module Selection

LumenX Studio supports two primary workflow modes, which dictate which asset management module is presented to the user:

-   **Unified R2V Workflow (`workflowMode: "r2v"`)**: Uses the **Cast** module (`frontend/src/components/modules/Cast.tsx`) and the **CastWorkbenchModal** (`frontend/src/components/modules/cast/CastWorkbenchModal.tsx`). This is the recommended and default workflow for new projects.
-   **Legacy I2V Workflow (`workflowMode: "i2v_legacy"`)**: Uses the **Consistency Vault** module (`frontend/src/components/modules/ConsistencyVault.tsx`) and the **CharacterWorkbench** (`frontend/src/components/modules/CharacterWorkbench.tsx`). This mode is maintained for compatibility with older projects.

The `CreateProjectDialog` allows users to select the workflow mode when creating a new project [frontend/src/components/project/CreateProjectDialog.tsx:105-136]().

## Cast Module (Unified R2V Workflow)

The `Cast` module (`frontend/src/components/modules/Cast.tsx`) is the asset management step for the R2V workflow. It provides a read-only, per-episode view of frame-referenced assets (characters, scenes, props).

### Design Principles

-   **Per-episode lens**: Displays assets relevant to the current episode, aggregated from frame references.
-   **Three sections**: Organizes assets into Characters, Scenes, and Props.
-   **Status badges**: Indicates asset readiness (`ready`, `pending`, `new`).
-   **Workbench launcher**: Clicking an asset opens the `CastWorkbenchModal` for generation and variant selection.

Sources: [frontend/src/components/modules/Cast.tsx:2-20]()

### Data Aggregation

The `Cast` module aggregates asset data from `currentProject.frames`, `currentProject.characters`, `currentProject.scenes`, and `currentProject.props`. It calculates `appearances` (how many frames reference an asset) and determines `status` based on the presence of a `referenceImageUrl`. Assets without a reference image are marked `pending`.

The `resolveCharacterImage`, `resolveSceneImage`, and `resolvePropImage` functions handle legacy fallback URLs to ensure existing data renders correctly during migration to the unified `reference_sheet` schema.

Sources: [frontend/src/components/modules/Cast.tsx:110-148](), [frontend/src/components/modules/Cast.tsx:52-73]()

### Cast Workbench Modal

The `CastWorkbenchModal` (`frontend/src/components/modules/cast/CastWorkbenchModal.tsx`) is a unified interface for generating and iterating on reference images for a single character, scene, or prop.

#### Design Intent

-   **Single prompt**: For characters, the legacy `headshot`/`full_body`/`three_view` triplet is fused into a single "character reference sheet" composition. Scenes and props have their own templates.
-   **Editable prompt**: Prompt templates are pre-filled but fully editable. The art-direction style is shown read-only.
-   **Variant gallery**: Generated variants appear in a side gallery. Clicking a variant selects it as the entity's reference image. Multiple re-rolls accumulate.
-   **Toast notifications**: Provides feedback for long-running generation tasks.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:2-19]()

#### Generation Flow

The generation process within `CastWorkbenchModal` involves:

1.  **Prompt Construction**: The prompt is built from the entity's name, description, and a composition guidance template (e.g., `CHARACTER_TEMPLATES` for characters [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:101-125]()). The project's art direction style is appended by the backend if `apply_style` is true.
2.  **API Call**: `api.generateAsset` is called with the constructed prompt, negative prompt, model, and size.
3.  **Task Polling**: `startAssetPoll` initiates an interval to poll `api.getTaskStatus` for the returned `taskId`.
4.  **State Update**: On completion or failure, the project store is updated, and toast notifications are displayed.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:300-340]()

#### Asset Locking

The `CastWorkbenchModal` allows users to "lock" an asset, preventing further AI generation for it. This is useful when a satisfactory reference image has been achieved. The lock state is managed by `api.toggleAssetLock`.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:400-410]()

#### Voice Picker, Clone, and Design Modals

For characters, the `CastWorkbenchModal` integrates voice management through `VoicePickerModal`, `VoiceCloneModal`, and `VoiceDesignModal`.

-   **`VoicePickerModal`**: Allows selecting a voice for a character from system voices, cloned voices, or designed voices. It supports previewing voices and applies the selected voice to the character.
    -   **System Voices**: Fetched via `api.getVoices()`.
    -   **Custom Voices (Clone/Design)**: Fetched via `api.listCustomVoices(seriesId)`.
    -   **Preview**: `api.previewVoice` generates and plays audio for a given voice ID and sample text.
    -   **Deletion**: `api.deleteCustomVoice` removes custom voices.
    Sources: [frontend/src/components/modules/cast/VoicePickerModal.tsx:1-176]()
-   **`VoiceCloneModal`**: (Not shown in provided code, but referenced) Allows users to clone a voice.
-   **`VoiceDesignModal`**: (Not shown in provided code, but referenced) Allows users to design a custom voice.

These voice modals are opened from the `CastWorkbenchModal` when managing a character.

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:690-700]()

### Cast Module Component Architecture

```mermaid
graph TD
  Cast["Cast\n(modules/Cast.tsx)"]
  Cast --> CWM["CastWorkbenchModal\n(modules/cast/CastWorkbenchModal.tsx)"]
  CWM --> VPM["VoicePickerModal\n(modules/cast/VoicePickerModal.tsx)"]
  VPM --> VCM["VoiceCloneModal\n(modules/cast/VoiceCloneModal.tsx)"]
  VPM --> VDM["VoiceDesignModal\n(modules/cast/VoiceDesignModal.tsx)"]
  CWM --> GMG["GroupedModelGrid\n(common/GroupedModelGrid.tsx)"]
  CWM --> PI["PreviewImage\n(shared/preview/PreviewImage.tsx)"]
  CWM --> VS["VariantSelector\n(common/VariantSelector.tsx)"]
  Cast --> PI_Cast["PreviewImage"]
  Cast --> LBP["LightboxProvider\n(shared/preview/LightboxProvider.tsx)"]
  Cast --> WAB["WorkflowActionButton\n(shared/WorkflowActionButton.tsx)"]
  Cast --> SPH["StepPageHeader\n(shared/StepPageHeader.tsx)"]
```

Sources: [frontend/src/components/modules/Cast.tsx:32](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:29-31](), [frontend/src/components/modules/cast/VoicePickerModal.tsx:28-30]()

### Generation Task Polling (Unified)

The `startAssetPoll` function in `CastWorkbenchModal.tsx` manages the polling for asset generation tasks.

```mermaid
sequenceDiagram
  participant "User" as U
  participant "CastWorkbenchModal" as CWM
  participant "useProjectStore" as PS
  participant "api.generateAsset" as GA
  participant "api.getTaskStatus" as GTS
  participant "api.getProject" as GP
  participant "toastStore" as TS

  U->>CWM: "Click Generate"
  CWM->>PS: "addGeneratingTask(entityId, generationType)"
  CWM->>GA: "POST /projects/{id}/assets/{assetId}/generate"
  GA-->>CWM: "{ _task_id }"
  CWM->>CWM: "startAssetPoll(entityId, taskId, ...)"
  loop "every 2.5 seconds"
    CWM->>GTS: "GET /tasks/{taskId}/status"
    GTS-->>CWM: "{ status: 'completed' | 'failed' | 'processing' }"
    alt "status == 'completed'"
      CWM->>CWM: "clearInterval"
      CWM->>PS: "removeGeneratingTask"
      CWM->>GP: "GET /projects/{id}"
      GP-->>CWM: "freshProjectData"
      CWM->>PS: "updateProject(projectId, freshProjectData)"
      CWM->>TS: "toast.success('Generation complete')"
      break
    alt "status == 'failed'"
      CWM->>CWM: "clearInterval"
      CWM->>PS: "removeGeneratingTask"
      CWM->>TS: "toast.error('Generation failed')"
      break
    end
  end
```

Sources: [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84]()

## Consistency Vault (Legacy I2V Workflow)

The `ConsistencyVault` module (`frontend/src/components/modules/ConsistencyVault.tsx`) is the legacy asset management step for the I2V workflow. It provides a tabbed browser for viewing, generating, uploading, and managing reference images and motion-reference videos for characters, scenes, and props.

### Component Architecture

**Consistency Vault component tree**

```mermaid
graph TD
  CV["ConsistencyVault\n(modules/ConsistencyVault.tsx)"]
  
  CV -->|"activeTab === character"| CW["CharacterWorkbench\n(modules/CharacterWorkbench.tsx)"]
  CV -->|"activeTab === scene/prop"| CDM["CharacterDetailModal\n(inline in ConsistencyVault.tsx)"]
  CV --> AC["AssetCard\n(inline in ConsistencyVault.tsx)"]
  CV --> CAD["CreateAssetDialog\n(inline in ConsistencyVault.tsx)"]
  CV --> UAM["UploadAssetModal\n(modals/UploadAssetModal.tsx)"]
  
  CW --> WP1["WorkbenchPanel\nfull_body"]
  CW --> WP2["WorkbenchPanel\nthree_view"]
  CW --> WP3["WorkbenchPanel\nheadshot"]
  WP1 --> VS1["VariantSelector\n(common/VariantSelector.tsx)"]
  WP2 --> VS2["VariantSelector"]
  WP3 --> VS3["VariantSelector"]
  WP1 --> VVS1["VideoVariantSelector\n(common/VideoVariantSelector.tsx)"]
  WP3 --> VVS3["VideoVariantSelector"]
  
  CDM --> VS4["VariantSelector"]
  CDM --> VVS4["VideoVariantSelector"]
```

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:1-50](), [frontend/src/components/modules/CharacterWorkbench.tsx:1-30]()

### Tabbed Asset Browser

`ConsistencyVault` renders a top-level tab bar for three asset types. `activeTab` drives which list is displayed and which `crudApi` methods are called.

| Tab | Icon | Data source | `crudApi` used |
|---|---|---|---|
| `character` | `User` | `currentProject.characters` | `createCharacter`, `deleteCharacter` |
| `scene` | `MapPin` | `currentProject.scenes` | `createScene`, `deleteScene` |
| `prop` | `Box` | `currentProject.props` | `createProp`, `deleteProp` |

The `assets` variable is computed directly from `currentProject` based on the active tab.
The asset grid renders one `AssetCard` per entry and appends a "Add {activeTab}" card that opens `CreateAssetDialog`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:20-21](), [frontend/src/components/modules/ConsistencyVault.tsx:355-444]()

### AssetCard

`AssetCard` (defined inline in `ConsistencyVault.tsx`) renders a thumbnail card for a single asset. It surfaces:

-   The asset's primary image (first available variant URL).
-   A generating spinner overlay when `isAssetGenerating(asset.id)` is true.
-   Quick-action buttons for generate, upload, lock/unlock, and delete.
-   A click handler that sets `selectedAssetId` and `selectedAssetType`, which opens either `CharacterWorkbench` or `CharacterDetailModal` via `AnimatePresence`.

The lock toggle calls `api.toggleAssetLock` directly and refreshes the project on success.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:414-430]()

### Generation State Management

Generation status is tracked globally in the `useProjectStore` Zustand store so that in-progress tasks survive tab navigation. Each task is stored as `{ assetId, generationType, batchSize }`.

| Store action | When called |
|---|---|
| `addGeneratingTask(assetId, generationType, batchSize)` | Immediately before calling the API |
| `removeGeneratingTask(assetId, generationType)` | On poll completion (success or failure) |

Helper selectors:

-   `isAssetGenerating(assetId)` — returns `true` if any task exists for that asset.
-   `getAssetGeneratingTypes(assetId)` — returns `[{ type, batchSize }]` for all in-flight tasks for that asset.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:23-57]()

### Image Generation Flow (`handleGenerate`)

**`handleGenerate` polling flow**

```mermaid
sequenceDiagram
  participant "User" as U
  participant "ConsistencyVault" as CV
  participant "api.generateAsset" as GA
  participant "api.getTaskStatus (poll)" as GTS
  participant "api.getProject" as GP
  participant "useProjectStore" as PS

  U->>CV: "Click generate"
  CV->>PS: "addGeneratingTask(assetId, generationType, batchSize)"
  CV->>GA: "POST /projects/{id}/assets/{assetId}/generate"
  GA-->>CV: "{ _task_id }"
  loop "every 2 seconds"
    CV->>GTS: "GET /tasks/{task_id}/status"
    GTS-->>CV: "{ status: pending | processing | completed | failed }"
  end
  CV->>GP: "GET /projects/{id}"
  GP-->>CV: "updatedProject"
  CV->>PS: "updateProject + removeGeneratingTask"
```

Key parameters passed to `api.generateAsset`:

| Parameter | Source |
|---|---|
| `projectId` | `currentProject.id` |
| `assetId` | from the clicked asset |
| `type` | `activeTab` (`"character"`, `"scene"`, `"prop"`) |
| `stylePrompt` | `currentProject.art_direction.style_config.positive_prompt` |
| `generationType` | defaults to `"all"`; can be `"full_body"`, `"three_view"`, `"headshot"` |
| `prompt` | custom prompt text |
| `applyStyle` | boolean from style settings |
| `negativePrompt` | from style/advanced settings |
| `batchSize` | 1–4, controlled in `VariantSelector` |
| `t2iModel` | `currentProject.model_settings.t2i_model` |

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:69-160]()

### Video Generation Flow (`handleGenerateVideo`)

`handleGenerateVideo` creates motion-reference videos by calling `api.generateMotionRef`. It maps asset-level sub-types to backend asset type values:

| `type` arg | `assetSubType` arg | `finalAssetType` sent | `generationType` key |
|---|---|---|---|
| `"character"` | `"full_body"` (default) | `"full_body"` | `"video_full_body"` |
| `"character"` | `"head_shot"` | `"head_shot"` | `"video_head_shot"` |
| `"scene"` | any | `"scene"` | `"video_full_body"` |
| `"prop"` | any | `"prop"` | `"video_full_body"` |

Polling occurs every 3 seconds (vs. 2 seconds for images). On completion, `api.getProject` is called to refresh the project state.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:207-297]()

### CharacterWorkbench (Character Modal)

When a character asset is clicked, `CharacterWorkbench` (`frontend/src/components/modules/CharacterWorkbench.tsx`) opens as a full-screen overlay. It presents three side-by-side `WorkbenchPanel` columns, one for each image type.

**CharacterWorkbench panel layout**

```mermaid
graph LR
  CW["CharacterWorkbench"]
  CW --> P1["WorkbenchPanel\n1. Master Asset (full_body)\naspectRatio=9:16"]
  CW --> P2["WorkbenchPanel\n2. Three-Views (three_view)\naspectRatio=16:9\nisLocked if no full_body"]
  CW --> P3["WorkbenchPanel\n3. Avatar/Headshot (headshot)\naspectRatio=1:1\nisLocked if no full_body"]
  P1 -->|"mode=static"| VS["VariantSelector"]
  P1 -->|"mode=motion"| VVS["VideoVariantSelector"]
  P3 -->|"mode=static"| VS2["VariantSelector"]
  P3 -->|"mode=motion"| VVS2["VideoVariantSelector"]
```

#### Panel Modes (Static vs Motion)

Panels 1 and 3 (`full_body` and `headshot`) support two modes toggled by a `Static | Motion` switcher:

-   **Static mode**: shows `VariantSelector` for browsing and generating still images.
-   **Motion mode**: shows `VideoVariantSelector` and a motion prompt text area. Generation calls `handleGenerateMotionRef`, which invokes `onGenerateVideo` with a fixed 5-second duration.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:29-36]()

#### Reverse Generation

When a user uploads a non-full-body image first (three-view or headshot upload detected via `is_uploaded_source` on variants), the workbench enters **reverse generation mode** for the full-body panel. The prompts are prefixed with `"STRICTLY MAINTAIN the SAME character appearance..."` to enforce consistency.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:50-66]()

#### Prompt Initialization

Each panel's prompt is initialized from a template that incorporates `asset.name` and `asset.description`. If the asset already has a stored prompt (e.g., `asset.full_body_prompt`), that takes precedence. Prompts are re-initialized when the asset changes.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:59-83](), [frontend/src/components/modules/CharacterWorkbench.tsx:186-207]()

#### Audio Upload for Motion References

`WorkbenchPanel` supports uploading an audio file to drive lip-sync in generated motion reference videos. The audio is uploaded via `api.uploadFile`, returning a URL that is passed as `audioUrl` to `api.generateMotionRef`. When audio is present, the default motion prompt template switches to a lip-sync variant.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:124-171]()

#### Variant Actions in CharacterWorkbench

| Action | API call |
|---|---|
| Select variant | `api.selectAssetVariant(projectId, assetId, "character", variantId, subType)` |
| Delete variant | `api.deleteAssetVariant(projectId, assetId, "character", variantId)` |
| Favorite variant | `api.favoriteAssetVariant(projectId, assetId, "character", variantId, isFavorited, subType)` |

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:258-290]()

#### Footer Controls

The workbench footer contains:
-   **Negative Prompt** textarea — applies to all panels.
-   **Apply Art Direction Style** checkbox — when checked, `stylePrompt` from `currentProject.art_direction.style_config.positive_prompt` is appended to generation calls.
-   A collapsible **Art Direction Style** preview showing the positive and negative style prompts that will be appended.

Sources: [frontend/src/components/modules/CharacterWorkbench.tsx:430-510]()

### CharacterDetailModal (Scene/Prop Modal)

When a scene or prop asset is clicked, `CharacterDetailModal` (defined inline in `ConsistencyVault.tsx`) opens. It has a two-column layout:

-   **Left (50%)**: A tab switcher between `Image Reference` and `Video Reference`, containing either `VariantSelector` or `VideoVariantSelector`.
-   **Right (50%)**: Description editor, video prompt editor (when video tab is active), style settings, and advanced settings (negative prompt).

Unlike `CharacterWorkbench`, scenes and props have only a single image type (no `full_body` / `three_view` / `headshot` breakdown). Generation always uses `generationType = "all"`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:520-800]()

#### Style Controls

| Control | Default |
|---|---|
| `applyStyle` checkbox | `true` |
| `negativePrompt` textarea | `"low quality, bad anatomy..."` (prefilled) |
| Style preview | Shows `stylePrompt` from `art_direction` when `applyStyle` is `true` |

The advanced settings section (negative prompt) is toggled by a `ChevronRight` button and animated with `framer-motion`.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:526-550](), [frontend/src/components/modules/ConsistencyVault.tsx:685-745]()

### UploadAssetModal

`UploadAssetModal` (`frontend/src/components/modals/UploadAssetModal.tsx`) allows users to upload their own reference images rather than AI-generating them.

**Supported upload sub-types by asset type:**

| `assetType` | Available `uploadType` values | Backend field |
|---|---|---|
| `character` | `full_body`, `head_shot`, `three_views` | per-type asset slot |
| `scene` | `image` | `image_asset` |
| `prop` | `image` | `image_asset` |

The modal supports:
-   File selection via `<input type="file">` or drag-and-drop (`onDrop`).
-   Validation: image files only, max 10 MB.
-   A description field pre-filled from `defaultDescription` that will be saved alongside the upload (used for subsequent generation).

On submit, `api.uploadAsset(scriptId, assetType, assetId, file, uploadType, description)` is called. On success, `onUploadComplete(updatedScript)` is invoked, which triggers `updateProject` in the store.

Uploaded variants are flagged with `is_uploaded_source = true` on the backend, which `CharacterWorkbench` detects to activate reverse generation mode.

Sources: [frontend/src/components/modals/UploadAssetModal.tsx:81-108](), [frontend/src/components/modals/UploadAssetModal.tsx:18-30]()

### Description Sync

The **同步描述 (Sync Descriptions)** button in the header calls `api.syncDescriptions(currentProject.id)`. This propagates any description edits made in the Script Processor module back to the asset objects in the project. Existing generated images are not deleted; only the stored description field is updated. Re-generating after sync will use the new descriptions.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:314-334]()

### Asset CRUD

| Operation | Handler | API call |
|---|---|---|
| Create | `handleCreateAsset` | `crudApi.createCharacter/Scene/Prop` |
| Delete | `handleDeleteAsset` | `crudApi.deleteCharacter/Scene/Prop` |
| Update description | `handleUpdateDescription` | `api.updateAssetDescription` |
| Toggle lock | inline in `AssetCard` | `api.toggleAssetLock` |

After every mutation, `api.getProject` is called to refresh the project, and `updateProject` is dispatched to the store.

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:163-204](), [frontend/src/components/modules/ConsistencyVault.tsx:59-67]()

## Shared Components

### VariantSelector Component

`VariantSelector` (`frontend/src/components/common/VariantSelector.tsx`) is a shared component used inside both `CastWorkbenchModal`, `CharacterWorkbench` (per panel) and `CharacterDetailModal`.

**VariantSelector internal layout**

```mermaid
graph TD
  VS["VariantSelector"]
  VS --> MV["Main Viewer\n(selected variant image or fallback URL)"]
  VS --> GC["Generation Controls\nbatchSize selector x1 x2 x3 x4\nGenerate button"]
  VS --> FS["Variants Filmstrip\n(scrollable thumbnail row)"]
  VS --> LB["Lightbox Modal\n(click-to-zoom)"]
  
  FS --> TH["Thumbnail\nselect / delete / favorite actions"]
```

Key props:

| Prop | Type | Purpose |
|---|---|---|
| `asset` | `ImageAsset` | Provides `variants[]` and `selected_id` |
| `currentImageUrl` | `string` | Legacy fallback URL if no variants exist |
| `onSelect(variantId)` | function | Called when user clicks a thumbnail |
| `onDelete(variantId)` | function | Called from delete button on thumbnail |
| `onFavorite(variantId, bool)` | function | Marks variant as protected from auto-cleanup |
| `onGenerate(batchSize)` | function | Called when Generate button is clicked |
| `isGenerating` | boolean | Shows spinner overlay on main viewer |
| `aspectRatio` | `"9:16" \| "16:9" \| "1:1"` | Controls `aspect-*` CSS class |

**Favoriting** marks a variant with `is_favorited = true`, which prevents it from being auto-deleted by `cleanup_old_variants` on the backend. Favorited variants show a yellow star badge and a "Protected" label; the delete button is hidden while favorited.

Sources: [frontend/src/components/common/VariantSelector.tsx:1-256]()

### VideoVariantSelector Component

`VideoVariantSelector` (`frontend/src/components/common/VideoVariantSelector.tsx`) mirrors `VariantSelector` but for `VideoTask` objects.

Key props:

| Prop | Type | Purpose |
|---|---|---|
| `videos` | `VideoTask[]` | List of video tasks |
| `onDelete(videoId)` | function | Deletes selected video |
| `onGenerate(duration)` | function | Triggers generation at given duration |
| `isGenerating` | boolean | Shows spinner in empty state |
| `aspectRatio` | `string` | Controls aspect ratio class |

The component auto-selects the latest completed video on mount. Thumbnails use `video.image_url` (a static snapshot/poster frame). Status indicators on thumbnails:

| `video.status` | Indicator |
|---|---|
| `pending` / `processing` | Spinning `RefreshCw` icon |
| `failed` | Red `X` icon |
| `completed` | `Play` icon |

Sources: [frontend/src/components/common/VideoVariantSelector.tsx:1-193]()

## Backend Asset Generation (`AssetGenerator`)

The `AssetGenerator` class (`src/apps/comic_gen/assets.py`) handles the backend logic for generating character, scene, and prop images.

### `generate_character`

This method is responsible for generating character assets. In the R2V workflow, it specifically handles the `reference_sheet` generation type.

-   **Prompting**: Constructs a prompt based on the character's name, description, and a composition guidance. It also incorporates `positive_prompt` and `negative_prompt` from the art direction.
-   **Image Generation**: Calls `self._get_model_for(model_name).generate()` to invoke the appropriate image generation model (e.g., `WanxImageModel` or `MuleRouterImageModel`).
-   **Variant Management**: Creates an `ImageVariant` for each generated image and appends it to the `character.reference_sheet.image_variants` list. It also sets the `selected_image_id` if it's the first variant.
-   **OSS Upload**: If configured, uploads the generated image to OSS and updates the variant's URL to the OSS object key.
-   **Status Update**: Updates the character's `status` to `GenerationStatus.PROCESSING` and then `GenerationStatus.COMPLETED` or `FAILED`.

Sources: [src/apps/comic_gen/assets.py:65-148]()

### `cleanup_old_variants`

This utility function enforces a limit on the number of non-favorited variants per asset (`MAX_VARIANTS_PER_ASSET`). It removes the oldest non-favorited variants when the limit is exceeded, ensuring favorited variants are always preserved.

Sources: [src/apps/comic_gen/assets.py:13-39]()

### Aspect Ratio to Size Mapping

The `ASPECT_RATIO_TO_SIZE` dictionary defines standard image dimensions for different aspect ratios, used during generation.

Sources: [src/apps/comic_gen/assets.py:41-47]()

## Data Flow Summary

**Data flow through Cast/Consistency Vault**

```mermaid
flowchart TD
  Store["useProjectStore\ncurrentProject\ngeneratingTasks"]
  
  Store -->|"characters / scenes / props"| Cast_CV["Cast / ConsistencyVault"]
  Cast_CV -->|"addGeneratingTask / removeGeneratingTask"| Store
  Cast_CV -->|"updateProject"| Store

  Cast_CV -->|"api.generateAsset"| BE_IMG["Backend: AssetGenerator\n(src/apps/comic_gen/assets.py)"]
  Cast_CV -->|"api.generateMotionRef"| BE_VID["Backend: VideoGenerator\n(src/apps/comic_gen/video.py)"]
  Cast_CV -->|"api.uploadAsset"| BE_UPL["Backend: Upload endpoint\n(src/apps/comic_gen/api.py)"]
  Cast_CV -->|"api.syncDescriptions"| BE_SYNC["Backend: syncDescriptions\n(src/apps/comic_gen/api.py)"]
  Cast_CV -->|"api.getTaskStatus (poll)"| BE_TASK["Backend: task status endpoint"]
  Cast_CV -->|"crudApi.create/delete*"| BE_CRUD["Backend: CRUD endpoints"]
  Cast_CV -->|"api.getVoices / listCustomVoices / previewVoice / deleteCustomVoice"| BE_AUDIO["Backend: AudioGenerator\n(src/apps/comic_gen/audio.py)"]

  BE_IMG -->|"_task_id"| Cast_CV
  BE_VID -->|"_task_id"| Cast_CV
  BE_AUDIO -->|"voice data / audio URL"| Cast_CV
```

Sources: [frontend/src/components/modules/ConsistencyVault.tsx:69-160](), [frontend/src/components/modules/ConsistencyVault.tsx:207-297](), [frontend/src/lib/api.ts](), [frontend/src/components/modules/cast/CastWorkbenchModal.tsx:37-84](), [frontend/src/components/modules/cast/VoicePickerModal.tsx:103-116](), [src/apps/comic_gen/assets.py:65-148]()

---

# Page: Storyboard R2V Workbench

# Storyboard R2V Workbench

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/StoryboardR2V.tsx
- frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx
- frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx
- frontend/src/components/modules/storyboard-r2v/FieldTagChip.tsx
- frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx
- frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx
- frontend/src/components/modules/storyboard-r2v/PromptExpandModal.tsx
- frontend/src/components/modules/storyboard-r2v/ShotCard.tsx
- frontend/src/components/modules/storyboard-r2v/StoryboardGenerateDialog.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/SectionShell.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/ShotPanel.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueueButton.tsx
- frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx
- frontend/src/components/modules/storyboard-r2v/shotNodeHelpers.ts

</details>



The Storyboard R2V Workbench, implemented in `frontend/src/components/modules/StoryboardR2V.tsx` [frontend/src/components/modules/StoryboardR2V.tsx:40-40](), is a core module within LumenX Studio for generating video from storyboard frames. It supports both a two-step `t2i_i2v` workflow (Text-to-Image followed by Image-to-Video) and a direct `direct_r2v` workflow (Reference-to-Video). This workbench provides a rich UI for managing individual shots, configuring generation parameters, reviewing candidates, and managing the task queue.

## Purpose and Scope

The Storyboard R2V Workbench is designed to streamline the process of turning static storyboard frames into dynamic video clips. It allows users to:
- Define and refine prompts for each shot.
- Generate initial images (T2I) as a first step for I2V.
- Configure video generation parameters (model, duration, resolution, etc.).
- Review and compare multiple video candidates.
- Manage the lifecycle of generation tasks.
- Integrate character, scene, and prop assets into prompts.
- Refine dialogue audio and dub videos.

This page details the main `StoryboardR2V` component and its key sub-components, explaining their roles, data flow, and interactions.

## Core Concepts

### ShotNode Model

The `ShotNode` interface [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:37-104]() represents a single storyboard shot within the workbench. It encapsulates all the data required for generating and managing a video clip, including:
- `id`: Unique identifier for the shot.
- `prompt`: The main text prompt for generation.
- `tabMode`: `"t2i_i2v"` or `"direct_r2v"`, indicating the current generation workflow for the shot.
- `t2iImageUrl`, `t2iTaskId`, `t2iStatus`: Fields related to the Text-to-Image (T2I) generation step, used in `t2i_i2v` mode.
- `t2iImageUrls`, `t2iSelectedIndex`: A history of generated T2I images and the currently active one. The history is bounded by `T2I_HISTORY_LIMIT` (10 images) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:107-107]() to prevent excessive local storage usage.
- `videoUrl`, `videoTaskId`, `videoStatus`: Fields for the most recent video generation attempt.
- `finalTakeId`: The ID of the video task selected as the final output for assembly.
- `videoTaskIdsByTab`: A record storing lists of video task IDs for each `tabMode`, preserving generation history.
- `imageUrl`: The URL of the storyboard frame image.
- `duration`, `visualDescription`, `assembledPrompt`, `dialogueStructured`, `cameraMovementStructured`, `shotSize`, `cameraAngle`, `transitionHint`: Structured metadata derived from the script or user input.
- `isVideoPinned`: A boolean indicating if a user has manually pinned an active video take, preventing automatic selection of newer generations.

### Generation Modes: `t2i_i2v` vs `direct_r2v`

The workbench supports two primary video generation workflows:

1.  **`t2i_i2v` (Text-to-Image then Image-to-Video)**:
    -   **Step 1 (T2I)**: The user first generates an initial image from a text prompt using a T2I model. This image serves as the "first frame" or reference for the subsequent video generation. This is handled by the `T2ISubsection` component.
    -   **Step 2 (I2V)**: Once an image is selected, it is used as input for an Image-to-Video (I2V) model to generate the final video clip.
    -   This mode is suitable when precise control over the initial visual is desired before motion is added.

2.  **`direct_r2v` (Direct Reference-to-Video)**:
    -   The user directly generates a video from a text prompt and potentially other reference assets (like character images, scene images) using a Reference-to-Video (R2V) model.
    -   This mode bypasses the explicit T2I step, offering a more direct path to video generation when an initial image is not strictly required or can be inferred by the R2V model.

The `tabMode` property of `ShotNode` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:40-40]() controls which workflow is active for a given shot. The available models for each mode are filtered based on `VIDEO_I2V_MODELS` and `VIDEO_R2V_MODELS` from the model catalog [frontend/src/lib/modelCatalog.ts]().

## `StoryboardR2V` Component Structure

The main `StoryboardR2V` component orchestrates the entire workbench. It manages the list of `ShotNode`s, global video configuration, and various modal/drawer states.

```mermaid
graph TD
    A[StoryboardR2V] --> B[ShotCard (for each shot)]
    A --> C[AssetDrawer]
    A --> D[TaskQueuePanel]
    A --> E[CompareModal]
    A --> F[GenerationBanner]
    A --> G[StoryboardGenerateDialog]
    B --> B1[Prompt Input]
    B --> B2[AssetChipBar]
    B --> B3[DialogueAudioRow]
    B --> B4[PolishPanel]
    B --> B5[ParamsSection]
    B --> B6[T2ISubsection]
    B --> B7[CandidatesSection]
    B5 --> B5a[Model Picker]
    B5 --> B5b[Basic Params]
    B5 --> B5c[Advanced Params]
    B7 --> B7a[CandidateThumb (for each video task)]

    subgraph ShotNode Data Flow
        ShotNode[ShotNode Model] --> B
        ShotNode --> B5
        ShotNode --> B6
        ShotNode --> B7
    end

    subgraph Global State
        ProjectStore[useProjectStore] --> A
        ProjectStore --> B
        ProjectStore --> C
        ProjectStore --> D
    end

    subgraph Model Catalog
        ModelCatalog[Model Catalog] --> A
        ModelCatalog --> B5a
    end
```

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:40-40]()

### State Management

-   **`shots`**: An array of `ShotNode` objects, derived from `currentProject.frames`. This state is initialized by mapping `currentProject.frames` to `ShotNode`s using `frameToShotNode` [frontend/src/components/modules/StoryboardR2V.tsx:54-55](). `migrateShotNode` is used for backward compatibility with older local storage drafts [frontend/src/components/modules/StoryboardR2V.tsx:51-51]().
-   **`videoConfig`**: Global video generation settings, including selected I2V and R2V models, and default duration. This state is persisted in `localStorage` [frontend/src/components/modules/StoryboardR2V.tsx:62-64]() to maintain user preferences across sessions.
-   **`drawerState`**: Controls the visibility and target shot of the `AssetDrawer` [frontend/src/components/modules/StoryboardR2V.tsx:118-121]().
-   **`queueOpen`**: Controls the visibility of the `TaskQueuePanel` [frontend/src/components/modules/StoryboardR2V.tsx:126-127]().
-   **`compareSelectedIds`**: A `Set` of video task IDs selected for comparison in the `CompareModal` [frontend/src/components/modules/StoryboardR2V.tsx:129-129]().

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:52-129]()

### Key Functions and Handlers

-   **`handleShotParamsChange`**: Updates a `ShotNode`'s parameters (e.g., model, duration, negative prompt) and persists model selections to `localStorage` [frontend/src/components/modules/StoryboardR2V.tsx:160-160]().
-   **`handleGenerateT2I`**: Triggers a T2I image generation for a specific shot in `t2i_i2v` mode [frontend/src/components/modules/StoryboardR2V.tsx:170-170]().
-   **`handleGenerateVideo`**: Initiates video generation for a shot, assembling the prompt and parameters based on the current `tabMode` and calling the backend API [frontend/src/components/modules/StoryboardR2V.tsx:171-171]().
-   **`handleRefineFrame`**: Calls the backend to refine the prompt for a shot, typically used for polishing text prompts [frontend/src/components/modules/StoryboardR2V.tsx:172-172]().
-   **`handleUpdateDialogue`**: Updates the dialogue text for a shot [frontend/src/components/modules/StoryboardR2V.tsx:173-173]().
-   **`handleSSEEvent`**: Processes Server-Sent Events (SSE) from the backend, updating the status of video tasks and T2I generations in real-time [frontend/src/components/modules/StoryboardR2V.tsx:200-200](). This is crucial for providing live feedback on generation progress.
-   **`buildAssembledPrompt`**: A helper function that constructs the final prompt string for generation by combining the shot's prompt, visual description, and structured dialogue/camera movement information [frontend/src/components/modules/storyboard-r2v/buildAssembledPrompt.ts]().

Sources: [frontend/src/components/modules/StoryboardR2V.tsx:160-200]()

## Shot-Panel Components

Each `ShotCard` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:160-160]() within the `StoryboardR2V` workbench represents a single storyboard frame and contains several sub-components that manage its specific generation workflow.

### `ShotCard`

The `ShotCard` component [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:160-160]() is the primary container for a single shot's UI. It displays the shot's prompt, provides controls for editing, generation, and navigation, and hosts the `ParamsSection`, `T2ISubsection`, and `CandidatesSection`.

-   **Props**: Receives the `ShotNode` data, index, total shots, project assets (characters, scenes, props), and various callback functions for updating the shot, generating content, and managing its lifecycle [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:110-157]().
-   **UI Elements**:
    -   Prompt input area.
    -   Action buttons (move up/down, duplicate, delete).
    -   Tab selector for `t2i_i2v` or `direct_r2v` mode [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:175-175]().
    -   Generation controls (count selector, generate button) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:143-149]().
    -   `AssetChipBar` for inserting assets into the prompt [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:1-10]().
    -   `DialogueAudioRow` for managing dialogue and audio [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:1-10]().
    -   `PolishPanel` for prompt refinement [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]().
    -   `PromptExpandModal` for editing long prompts [frontend/src/components/modules/storyboard-r2v/PromptExpandModal.tsx]().
    -   `FieldTagChip` for structured prompt elements [frontend/src/components/modules/storyboard-r2v/FieldTagChip.tsx]().
    -   `PendingTaskAffordance` for displaying generation status [frontend/src/components/shared/PendingTaskAffordance.tsx]().

Sources: [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:1-179]()

### `ParamsSection`

The `ParamsSection` [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:79-87]() handles the configuration of generation parameters for a shot.

-   **Model Selection**: Displays a list of available models (filtered by the active `tabMode`) and allows the user to select one. Model parameters are dynamically loaded from the `modelCatalog` [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:113-114]().
-   **Basic Parameters**: Controls for duration, resolution, and aspect ratio.
-   **Advanced Parameters**: Collapsible section for negative prompt, seed, CFG scale, movement amplitude, sound, and watermark settings. The visibility of these parameters is driven by the `modelParams` defined in the model catalog [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:118-118]().
-   **State Management**: Uses `usePanelSectionState` [frontend/src/components/modules/storyboard-r2v/shot-panel/usePanelSectionState.ts]() to persist its open/closed state across renders.
-   **`ParamsState`**: Defines the structure of all configurable parameters [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:33-52]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/ParamsSection.tsx:1-154]()

### `T2ISubsection`

The `T2ISubsection` [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:79-91]() is specific to the `t2i_i2v` workflow. It manages the Text-to-Image (T2I) generation step.

-   **Hero State**: When no T2I image or storyboard frame exists, it displays a "hero" state with CTAs for generating an image from the prompt or uploading an external image [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:104-114]().
-   **Compact State**: Once an image is available, it switches to a compact view, showing a carousel of generated T2I images.
-   **Image History**: Displays `t2iImageUrls` and allows selection of the active image (`t2iSelectedIndex`) [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:55-56]().
-   **Upload Functionality**: Supports uploading external images with validation for type and size [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:161-178]().
-   **Status Indicators**: Shows loading spinners and error messages during T2I generation or upload.

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/T2ISubsection.tsx:1-181]()

### `CandidatesSection`

The `CandidatesSection` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:111-127]() displays all video tasks generated for a shot, grouped into "batches."

-   **Batch Grouping**: Video tasks are grouped into batches based on their creation time and shared parameters (model, prompt) [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:71-108]().
-   **Filtering and Sorting**: Allows filtering by "all," "starred," or "this model," and sorting by time or model [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:130-151]().
-   **`CandidateThumb`**: Each video task is rendered as a `CandidateThumb` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:1-10](), providing a preview, status, and controls.
-   **Compare Mode**: Supports selecting multiple candidates for comparison in the `CompareModal` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:114-114]().
-   **Active Take Selection**: Users can "pin" a specific video task as the active take for the shot, which is then used in assembly [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:44-46]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidatesSection.tsx:1-173]()

### `CandidateThumb`

A `CandidateThumb` [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:40-55]() represents a single video generation result within the `CandidatesSection`.

-   **Video Preview**: Displays a video preview using `PreviewVideo` [frontend/src/components/shared/preview/PreviewVideo.tsx]().
-   **Status Overlay**: Shows the status of the video task (pending, processing, completed, failed) [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:56-59]().
-   **Starring**: Allows users to mark favorite takes [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:31-31]().
-   **Labeling**: Users can add a short label to each take [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:32-32]().
-   **Pinning**: A "Pin" icon allows setting a task as the active take for the shot [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:35-36]().
-   **Compare Selection**: Supports `Shift+Click` for multi-selection to compare videos [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:8-8]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CandidateThumb.tsx:1-145]()

### `CompareModal`

The `CompareModal` [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:28-28]() provides a side-by-side comparison view for up to four selected video candidates.

-   **Sync Playback**: By default, all videos play in sync, driven by a master clock [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:53-72]().
-   **Independent Playback**: A toggle allows each video to play on its own timeline [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:36-36]().
-   **Mute/Solo**: Videos are muted by default, with a "Solo" option to unmute one at a time [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:36-36]().
-   **Keyboard Shortcuts**: Supports `ESC` to close, `Space` to play/pause, and `S` to cycle solo mode [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:109-124]().
-   **Focus Trap**: Ensures accessibility by trapping keyboard focus within the modal [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:76-106]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/CompareModal.tsx:1-171]()

### `TaskQueuePanel`

The `TaskQueuePanel` [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:38-46]() is a slide-out side panel that provides an overview of all video tasks across the entire project.

-   **Task Buckets**: Organizes tasks into "Active," "Done," and "Failed" categories [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:50-65]().
-   **Task Cards**: Each task is displayed as a single-line card with status, shot label, and actions like "jump to shot," "cancel," or "retry" [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:33-35]().
-   **Responsive Layout**: Adapts its layout based on screen size, acting as an overlay on smaller screens and a pushing column on larger ones [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:81-100]().

Sources: [frontend/src/components/modules/storyboard-r2v/shot-panel/TaskQueuePanel.tsx:1-149]()

### `AssetChipBar`

The `AssetChipBar` [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:9-10]() displays chips for characters, scenes, and props associated with the current project. Clicking a chip inserts the asset's name into the shot's prompt.

Sources: [frontend/src/components/modules/storyboard-r2v/AssetChipBar.tsx:1-53]()

### `AssetDrawer`

The `AssetDrawer` is a component that allows users to browse and select assets (characters, scenes, props) to be associated with a shot. It's opened via `onOpenDrawer` callback from `ShotCard` [frontend/src/components/modules/storyboard-r2v/ShotCard.tsx:125-125]().

Sources: [frontend/src/components/modules/storyboard-r2v/AssetDrawer.tsx]() (not provided in full, but referenced)

### `VideoConfigModal`

The `VideoConfigModal` (now largely replaced by `ParamsSection` per-shot) was previously used for global video configuration. Its functionality for model selection and duration is now integrated into `ParamsSection` [frontend/src/components/modules/StoryboardR2V.tsx:113-117]().

Sources: [frontend/src/components/modules/storyboard-r2v/VideoConfigModal.tsx]() (not provided in full, but referenced)

### `GenerationBanner`

The `GenerationBanner` [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:10-17]() provides real-time feedback on the overall generation process, especially during multi-step operations like prompt refinement or dialogue generation.

-   **States**: `idle`, `phase1` (initial generation), `phase2` (refinement), `dialogue` (audio generation), `summary` (completion summary) [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:8-8]().
-   **Dynamic Captions**: Displays rotating captions during `phase1` to keep the user informed [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:31-40]().
-   **Progress Indicators**: Shows progress for refinement and dialogue generation [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:71-74]().
-   **Summary**: Presents a summary of generated frames and dialogue status, with an optional CTA to generate missing dialogue [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:139-160]().

Sources: [frontend/src/components/modules/storyboard-r2v/GenerationBanner.tsx:1-165]()

### `PolishPanel`

The `PolishPanel` [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]() allows users to refine the prompt for a shot using AI. It typically provides suggestions for improving the prompt's clarity or effectiveness.

Sources: [frontend/src/components/modules/storyboard-r2v/PolishPanel.tsx]() (not provided in full, but referenced)

### `DialogueAudioRow`

The `DialogueAudioRow` [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:43-60]() component manages the dialogue text and associated audio for a shot.

-   **Audio Generation**: Triggers text-to-speech (TTS) generation for the dialogue.
-   **Audio Playback**: Allows playing back the generated audio.
-   **Dubbing**: Provides functionality to preview and apply dubbed audio to a video, including adjusting the offset [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:57-58]().
-   **Dialogue Workbench Modal**: Opens a modal (`DialogueWorkbenchModal`) for detailed editing of dialogue, emotion, and delivery, as well as managing dubbing [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:115-135]().

Sources: [frontend/src/components/modules/storyboard-r2v/DialogueAudioRow.tsx:1-189]()

## Data Flow and Interactions

The `StoryboardR2V` component acts as the central hub, managing the `shots` array and passing individual `ShotNode` data and callbacks down to `ShotCard` instances. `ShotCard` then further delegates to its sub-components.

-   **Shot Updates**: Changes made within `ParamsSection`, `T2ISubsection`, or `DialogueAudioRow` are propagated up to `ShotCard` and then to `StoryboardR2V` via callbacks, which then updates the `shots` array state.
-   **Generation Triggers**: When a user initiates T2I or video generation from a `ShotCard`, the `handleGenerateT2I` or `handleGenerateVideo` callbacks in `StoryboardR2V` are invoked. These functions construct the necessary payload and call the backend API.
-   **Real-time Updates**: Server-Sent Events (SSE) are used to receive real-time updates on the status of generation tasks. The `handleSSEEvent` function processes these events and updates the `shots` state, triggering re-renders of affected `ShotCard`s and `CandidateThumb`s.
-   **Asset Integration**: `AssetChipBar` provides a quick way to insert asset names into the prompt. The `AssetDrawer` offers a more comprehensive asset browsing and selection experience.
-   **Persistence**: `ShotNode` data is ultimately persisted to the backend as part of the `Project`'s `frames` array. Local storage is used for transient preferences like `videoConfig` and `usePanelSectionState` for section collapse states.

This modular architecture ensures that each component has a clear responsibility, making the workbench maintainable and scalable.

## API Surface Used by This Module

```mermaid
graph TD
    subgraph "Frontend Components"
        SRV[StoryboardR2V]
        SC[ShotCard]
        PS[ParamsSection]
        TS[T2ISubsection]
        CS[CandidatesSection]
        CT[CandidateThumb]
        CM[CompareModal]
        TQP[TaskQueuePanel]
        DAR[DialogueAudioRow]
    end

    subgraph "Backend API (lib/api.ts)"
        A_GET_PROJECT[api.getProject]
        A_UPDATE_FRAME[api.updateFrame]
        A_RENDER_FRAME[api.renderFrame]
        A_REFINE_FRAME_PROMPT[api.refineFramePrompt]
        A_UPLOAD_T2I_FRAME[api.uploadT2IFrame]
        A_CREATE_VIDEO_TASK[api.createVideoTask]
        A_CANCEL_VIDEO_TASK[api.cancelVideoTask]
        A_RETRY_VIDEO_TASK[api.retryVideoTask]
        A_UPDATE_VIDEO_TASK[api.updateVideoTask]
        A_GET_VIDEO_TASKS[api.getVideoTasks]
        A_GENERATE_DIALOGUE[api.generateDialogue]
        A_PREVIEW_DUB[api.previewDub]
        A_APPLY_DUB[api.applyDub]
        A_REVERT_DUB[api.revertDub]
        A_SSE_REFINE_EVENTS[api.sseRefineEvents]
    end

    SRV --> A_GET_PROJECT
    SRV --> A_UPDATE_FRAME
    SRV --> A_RENDER_FRAME
    SRV --> A_REFINE_FRAME_PROMPT
    SRV --> A_UPLOAD_T2I_FRAME
    SRV --> A_CREATE_VIDEO_TASK
    SRV --> A_CANCEL_VIDEO_TASK
    SRV --> A_RETRY_VIDEO_TASK
    SRV --> A_UPDATE_VIDEO_TASK
    SRV --> A_GET_VIDEO_TASKS
    SRV --> A_GENERATE_DIALOGUE
    SRV --> A_PREVIEW_DUB
    SRV --> A_APPLY_DUB
    SRV --> A_REVERT_DUB
    SRV --> A_SSE_REFINE_EVENTS

    SC --> A_UPDATE_FRAME
    SC --> A_RENDER_FRAME
    SC --> A_REFINE_FRAME_PROMPT
    SC --> A_CREATE_VIDEO_TASK

    TS --> A_UPLOAD_T2I_FRAME
    TS --> A_RENDER_FRAME

    CS --> A_UPDATE_VIDEO_TASK
    CS --> A_CANCEL_VIDEO_TASK
    CS --> A_RETRY_VIDEO_TASK

    CT --> A_UPDATE_VIDEO_TASK
    CT --> A_CANCEL_VIDEO_TASK
    CT --> A_RETRY_VIDEO_TASK

    TQP --> A_CANCEL_VIDEO_TASK
    TQP --> A_RETRY_VIDEO_TASK

    DAR --> A_GENERATE_DIALOGUE
    DAR --> A_PREVIEW_DUB
    DAR --> A_APPLY_DUB
    DAR --> A_REVERT_DUB
```

| Function | HTTP Method | Endpoint | Description |
|---|---|---|---|
| `api.getProject` | `GET` | `/projects/{id}` | Fetches the current project data, including frames and video tasks. |
| `api.updateFrame` | `POST` | `/projects/{id}/frames/update` | Updates properties of a specific storyboard frame. |
| `api.renderFrame` | `POST` | `/projects/{id}/storyboard/render` | Triggers T2I image generation for a frame. |
| `api.refineFramePrompt` | `POST` | `/projects/{id}/storyboard/refine_prompt` | Refines a frame's prompt using AI. |
| `api.uploadT2IFrame` | `POST` | `/projects/{id}/frames/{frameId}/t2i_upload` | Uploads an image to be used as a T2I reference. |
| `api.createVideoTask` | `POST` | `/projects/{id}/video_tasks` | Creates a new video generation task for a frame. |
| `api.cancelVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/cancel` | Cancels an in-progress video task. |
| `api.retryVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/retry` | Retries a failed video task. |
| `api.updateVideoTask` | `POST` | `/projects/{id}/video_tasks/{taskId}/update` | Updates properties of a video task (e.g., starring, labeling, final take). |
| `api.getVideoTasks` | `GET` | `/projects/{id}/video_tasks` | Fetches all video tasks for a project. |
| `api.generateDialogue` | `POST` | `/projects/{id}/frames/{frameId}/generate_dialogue` | Generates audio for a frame's dialogue. |
| `api.previewDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/preview_dub` | Generates a preview of a video with dubbed audio. |
| `api.applyDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/apply_dub` | Applies dubbed audio to a video task. |
| `api.revertDub` | `POST` | `/projects/{id}/video_tasks/{taskId}/revert_dub` | Reverts dubbed audio from a video task. |
| `api.sseRefineEvents` | `GET` | `/projects/{id}/sse/refine_events` | Establishes an SSE connection for real-time generation updates. |

Sources: [frontend/src/lib/api.ts:367-586]()

---

# Page: Legacy Storyboard, Motion and Assembly

# Legacy Storyboard, Motion and Assembly

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/CharacterWorkbench.tsx
- frontend/src/components/modules/ConsistencyVault.tsx
- frontend/src/components/modules/PromptBuilder.tsx
- frontend/src/components/modules/PropertiesPanel.tsx
- frontend/src/components/modules/ScriptProcessor.tsx
- frontend/src/components/modules/StoryboardComposer.tsx
- frontend/src/components/modules/VideoAssembly.tsx
- frontend/src/components/modules/VideoCreator.tsx
- frontend/src/components/modules/VideoGenerator.tsx
- frontend/src/components/modules/VideoQueue.tsx
- frontend/src/components/modules/VideoSidebar.tsx
- frontend/src/components/project/CreateProjectDialog.tsx
- src/apps/comic_gen/assets.py

</details>



This page documents the legacy I2V (Image-to-Video) path within LumenX Studio, covering the `StoryboardComposer` for frame management, the `PropertiesPanel` for contextual information, the `VideoGenerator` module (comprising `VideoCreator`, `VideoSidebar`, `VideoQueue`, and `PromptBuilder`) for motion generation, and `VideoAssembly` for timeline merging and export. This workflow is distinct from the newer R2V (Reference-to-Video) workflow.

For documentation of the backend API endpoints that receive video task requests, see [2.3](). For the `WanxModel` backend class that executes I2V and R2V generation, see [2.6](). For the `VideoTask` TypeScript interface and `api.createVideoTask` method, see [3.3](). For the `VideoVariantSelector` shared component, see [3.5]().

---

## StoryboardComposer: Frame Grid and Rendering

The `StoryboardComposer` component [frontend/src/components/modules/StoryboardComposer.tsx]() provides the primary interface for managing storyboard frames in the legacy I2V workflow. It displays frames in a grid, allows for creation, deletion, copying, reordering, and editing of individual frames.

### Key Features

-   **Frame Grid Display**: Renders `currentProject.frames` as a series of cards. Each card displays the frame's image, description, and dialogue. [frontend/src/components/modules/StoryboardComposer.tsx:600-605]()
-   **Frame Actions**:
    -   **Delete**: `handleDeleteFrame` [frontend/src/components/modules/StoryboardComposer.tsx:90-103]()
    -   **Copy**: `handleCopyFrame` [frontend/src/components/modules/StoryboardComposer.tsx:105-117]()
    -   **Move**: `handleMoveFrame` allows reordering frames up or down. [frontend/src/components/modules/StoryboardComposer.tsx:137-164]()
    -   **Create**: `handleCreateFrame` adds a new frame, optionally at a specific index. [frontend/src/components/modules/StoryboardComposer.tsx:119-135]()
-   **Frame Editing**: Clicking a frame opens `StoryboardFrameEditor` for detailed editing of its properties (image, prompt, dialogue, etc.). [frontend/src/components/modules/StoryboardComposer.tsx:85-88]()
-   **Image Upload**: Users can upload images to a frame, which are then processed and stored. [frontend/src/components/modules/StoryboardComposer.tsx:43-45]()
-   **AI Analysis to Storyboard**: The `handleAnalyzeToStoryboard` function [frontend/src/components/modules/StoryboardComposer.tsx:49-82]() takes the project's `originalText` and sends it to the backend API (`api.analyzeToStoryboard`) to generate an initial set of storyboard frames. This is a core AI-driven feature for quickly populating the storyboard.
-   **Extract Last Frame**: `handleExtractLastFrame` [frontend/src/components/modules/VideoCreator.tsx:97-122]() allows extracting the last frame of a previously generated video and using it as the input image for the next storyboard frame, promoting visual continuity.

### Data Flow

```mermaid
graph TD
    User[User Interaction] --> StoryboardComposer["StoryboardComposer (frontend/src/components/modules/StoryboardComposer.tsx)"]
    StoryboardComposer --> useProjectStore["useProjectStore (Zustand)"]
    StoryboardComposer --> api["API Calls (lib/api.ts)"]
    useProjectStore -- "currentProject.frames" --> StoryboardComposer
    api -- "updateProject" --> useProjectStore
    api -- "analyzeToStoryboard" --> Backend["Backend (src/apps/comic_gen/storyboard.py)"]
    api -- "crudApi.deleteFrame" --> Backend
    api -- "crudApi.copyFrame" --> Backend
    api -- "crudApi.createFrame" --> Backend
    api -- "crudApi.reorderFrames" --> Backend
    api -- "api.extractLastFrame" --> Backend
    Backend -- "Updated Project Data" --> api
```

Sources: [frontend/src/components/modules/StoryboardComposer.tsx:11-135](), [frontend/src/components/modules/StoryboardComposer.tsx:49-82]()

---

## PropertiesPanel: Contextual Inspector

The `PropertiesPanel` [frontend/src/components/modules/PropertiesPanel.tsx]() provides contextual information and controls based on the currently active step in the pipeline. For the legacy I2V workflow, it offers insights into the script, assets, and storyboard.

### Role in I2V Workflow

-   **Script Inspector**: Displays basic statistics about the script (word count, character count, scene count) and the applied art direction style. [frontend/src/components/modules/PropertiesPanel.tsx:66-90]()
-   **Assets Inspector**: Shows an overview of assets and allows setting aspect ratios for characters, scenes, and props. This is crucial for controlling the output dimensions of generated images. [frontend/src/components/modules/PropertiesPanel.tsx:94-158]()
-   **Storyboard Inspector**: When the "storyboard" step is active, this inspector would typically show details about the selected storyboard frame or overall storyboard statistics.

The panel is hidden for the "motion" and "assembly" steps, as these steps have their own dedicated sidebars (`VideoSidebar` and `VideoAssembly`'s right panel, respectively). [frontend/src/components/modules/PropertiesPanel.tsx:20-22]()

### Data Flow

The `PropertiesPanel` primarily reads from the `currentProject` state managed by `useProjectStore` to display relevant information. It can also trigger updates to project settings, such as aspect ratios, via API calls.

```mermaid
graph TD
    ProjectStore["useProjectStore (Zustand)"] --> PropertiesPanel["PropertiesPanel (frontend/src/components/modules/PropertiesPanel.tsx)"]
    PropertiesPanel --> ScriptInspector
    PropertiesPanel --> AssetsInspector
    PropertiesPanel --> StoryboardInspector
    AssetsInspector -- "api.updateModelSettings" --> API["API Calls (lib/api.ts)"]
    API -- "updateProject" --> ProjectStore
```

Sources: [frontend/src/components/modules/PropertiesPanel.tsx:18-19](), [frontend/src/components/modules/PropertiesPanel.tsx:96-128]()

---

## VideoGenerator: Motion Generation Orchestrator

The `VideoGenerator` component [frontend/src/components/modules/VideoGenerator.tsx]() is the main entry point for the motion generation step. It orchestrates the `VideoCreator` (for submitting tasks) and `VideoSidebar` (for settings and queue management).

### Component Hierarchy

```mermaid
graph TD
    VG["VideoGenerator\n(frontend/src/components/modules/VideoGenerator.tsx)"]
    VC["VideoCreator\n(frontend/src/components/modules/VideoCreator.tsx)\n70% width"]
    VS["VideoSidebar\n(frontend/src/components/modules/VideoSidebar.tsx)\n30% width"]
    VQ["VideoQueue\n(frontend/src/components/modules/VideoQueue.tsx)"]
    PB["PromptBuilder\n(frontend/src/components/modules/PromptBuilder.tsx)"]
    TC["TaskCard\n(frontend/src/components/modules/VideoQueue.tsx)"]

    VG --> VC
    VG --> VS
    VS --> VQ
    VC --> PB
    VQ --> TC
```

Sources: [frontend/src/components/modules/VideoGenerator.tsx:160-172]()

`VideoGenerator` holds the shared `params` state for video generation settings and the `tasks` array for tracking video generation tasks. It also manages `remixData` for iterating on previous generations.

### Task Lifecycle and Polling

`VideoGenerator` implements a polling mechanism to update the status of video generation tasks.

```mermaid
sequenceDiagram
    participant User
    participant VideoCreator
    participant VideoGenerator
    participant API as "api.createVideoTask"
    participant Poll as "setInterval (3s)"
    participant VQ as "VideoQueue"

    User->>VideoCreator: "Submit (Ctrl+Enter or button)"
    VideoCreator->>VideoGenerator: "onTaskCreated(optimisticProject)"
    VideoGenerator->>VQ: "setTasks(optimisticTasks)"
    VideoCreator->>API: "api.createVideoTask(...)"
    API-->>VideoCreator: "task created"
    VideoCreator->>API: "api.getProject(id)"
    API-->>VideoCreator: "updatedProject"
    VideoCreator->>VideoGenerator: "onTaskCreated(updatedProject)"
    VideoGenerator->>VQ: "setTasks(server tasks)"
    loop "while pending or processing tasks exist"
        Poll->>API: "api.getProject(id)"
        API-->>Poll: "project with video_tasks"
        Poll->>VideoGenerator: "setTasks + updateProject"
        VideoGenerator->>VQ: "render updated statuses"
    end
```

Sources: [frontend/src/components/modules/VideoGenerator.tsx:74-91]()

Key behaviors:
-   **Optimistic update**: `VideoCreator.handleSubmit` immediately pushes `temp-{timestamp}` task objects into the queue before awaiting the API response, giving instant visual feedback.
-   **Polling interval**: 3000 ms, active only when at least one task has `status === "pending"` or `status === "processing"`.
-   **Batch submission**: For each selected image, `api.createVideoTask` is called once with `batchSize` controlling the number of videos generated server-side per call.

---

## VideoCreator: Task Submission Interface

`VideoCreator` [frontend/src/components/modules/VideoCreator.tsx]() is the left panel of the `VideoGenerator` module, responsible for configuring and submitting video generation tasks.

### Generation Modes

`VideoCreator` supports two modes: I2V (Image-to-Video) and R2V (Reference-to-Video). The mode is selected via a toggle. [frontend/src/components/modules/VideoCreator.tsx:87-95]()

#### I2V Mode

1.  **Frame Selection Tab**: Displays `currentProject.frames` as a thumbnail grid. Clicking a frame calls `handleFrameSelect`, which sets `selectedImages` to that frame's `image_url` and auto-fills the prompt from `frame.image_prompt`, `frame.action_description`, and `frame.dialogue`. [frontend/src/components/modules/VideoCreator.tsx:124-144]()
2.  **Upload Tab**: Accepts file upload via `<input type="file" accept="image/*" multiple>`. Each file is converted to a blob URL and immediately uploaded via `api.uploadFile`; the resulting server URL is stored in `uploadingPaths` keyed by blob URL. [frontend/src/components/modules/VideoCreator.tsx:80-81]()
3.  **Quick Select**: The upload tab also shows thumbnails of character and scene assets from `currentProject` for quick selection.

#### R2V Mode

R2V generates video by animating reference character videos into a new scene. Switching to R2V forces the model to `wan2.6-i2v` in `params`, then submits with `model: 'wan2.6-r2v'` and a `referenceVideos` array. [frontend/src/components/modules/VideoCreator.tsx:91-95]()

-   **Cast slot structure**: `castSlots` is an array of `{ url: string; name: string }` objects. Slots correspond to `@Ref_A`, `@Ref_B`, `@Ref_C` tags in the generated video. [frontend/src/components/modules/VideoCreator.tsx:85-85]()
-   **Available reference videos** are assembled from:
    -   `character.full_body.video_variants` → label: `"{name} - Full Body Motion Reference"`
    -   `character.head_shot.video_variants` → label: `"{name} - Headshot Motion Reference"`
    -   `character.video_assets` (legacy)
    -   `scene.video_assets`
    -   `prop.video_assets`

The `insertCharacter` method on `PromptBuilderRef` inserts a `[character1:name]` token at the cursor position in the prompt text area. This token maps slot index 0 → `character1`, 1 → `character2`, 2 → `character3`. [frontend/src/components/modules/PromptBuilder.tsx:210-213]()

### Prompt Polish

`VideoCreator` exposes a Polish button that calls either:
-   `api.polishVideoPrompt(prompt)` in I2V mode
-   `api.polishR2VPrompt(prompt, slotInfo)` in R2V mode, where `slotInfo` contains the `description` for each filled cast slot

The response `{ prompt_cn, prompt_en }` is stored in `polishedPrompt` state and shown inline. The polished prompt is not automatically applied to the main prompt; the user inspects it separately. [frontend/src/components/modules/VideoCreator.tsx:159-161]()

### Motion Description Injection

Camera and subject motion parameters from `params` are converted to English text via `getMotionDescription()` and appended to the user prompt at submit time. [frontend/src/components/modules/VideoCreator.tsx:40-77]()

```typescript
finalPrompt = `${prompt}, ${motionDesc}`
```

`cameraMovement` maps preset keys like `pan_left_slow` → `"camera slowly pans to the left"`. `subjectMotion` maps `dynamic` → `"dynamic action"`, etc. Motion description is omitted if both fields are at their default values (`none` and `still`).

---

## VideoSidebar: Settings and Queue

`VideoSidebar` [frontend/src/components/modules/VideoSidebar.tsx]() is the right panel of the `VideoGenerator` module, providing access to generation settings and the task queue.

### Tabs

It features two tabs rendered with `framer-motion` `AnimatePresence`: **Motion Params** (settings) and **Queue** (renders `VideoQueue`). [frontend/src/components/modules/VideoSidebar.tsx:155-158]()

The Queue tab badge shows the count of active (`pending` or `processing`) tasks. [frontend/src/components/modules/VideoSidebar.tsx:145-149]()

### Settings Panel Sections

| Section | Controls |
|---|---|
| Basic Settings | Model selection (from `I2V_MODELS`), Duration (5s/10s), Shot Type (single/multi, wan2.6-i2v only) |
| Quality & Specs | Resolution (480p/720p/1080p), Batch Size (1x/2x/4x) |
| Creative & Audio | Prompt Enhancer toggle, Audio mode (Mute/AI Sound/Sound Driven), Negative Prompt (collapsible) |
| Advanced | Seed input with randomize button |

**Audio mode logic** (`setAudioMode`): [frontend/src/components/modules/VideoSidebar.tsx:98-113]()
-   `mute` → `generateAudio: false, audioUrl: ""`
-   `ai` → `generateAudio: true, audioUrl: ""`
-   `custom` → `generateAudio: false`, triggers file upload if `audioUrl` is empty

Audio settings are grayed out (`opacity-50 pointer-events-none`) unless `params.model` is `"wan2.5-i2v-preview"` or `"wan2.6-i2v"` (`isAudioSupported`).

In R2V mode, all model buttons except `wan2.6-i2v` are `disabled`.

---

## PromptBuilder: Structured Prompt Editing

`PromptBuilder` [frontend/src/components/modules/PromptBuilder.tsx]() is a text-area-based prompt editor used within `VideoCreator` that understands typed tokens for camera moves and character references.

### Segment Format

| Segment Type | Serialized Form | Example |
|---|---|---|
| `text` | Plain string | `a dragon flies over the city` |
| `camera` | `(camera: <value>)` | `(camera: camera pans left)` |
| `character` | `[<id>:<label>]` | `[character1:雷震]` |

Sources: [frontend/src/components/modules/PromptBuilder.tsx:66-77]()

`parseTextToSegments` uses a single regex to split raw textarea content back into the typed segment array. `segmentsToText` reconstructs the serialized string from segments. This round-trip is used to detect external prop changes without overwriting local cursor state.

### Imperative Methods

`PromptBuilderRef` exposes three imperative methods callable from `VideoCreator` via `promptBuilderRef.current`: [frontend/src/components/modules/PromptBuilder.tsx:202-214]()

| Method | Effect |
|---|---|
| `insertCamera()` | Inserts `(camera: camera pans left)` at cursor |
| `insertText(text)` | Inserts arbitrary text at cursor |
| `insertCharacter(index, name, thumbnail?)` | Inserts `[characterN:name]` at cursor |

**CAMERA_GROUPS** defines two preset categories used in the camera picker UI: [frontend/src/components/modules/PromptBuilder.tsx:22-45]()

-   **Basic Movement**: pan left/right, tilt up/down, zoom in/out
-   **Cinematic**: orbit, FPV, drone, handheld, tracking, static

IME composition events (`onCompositionStart`, `onCompositionEnd`) gate segment parsing to avoid mid-composition parses that corrupt CJK input. [frontend/src/components/modules/PromptBuilder.tsx:162-171]()

---

## VideoQueue: Task Monitoring

`VideoQueue` [frontend/src/components/modules/VideoQueue.tsx]() displays the list of video generation tasks and their statuses. It is rendered within `VideoSidebar`.

### TaskCard Rendering

`TaskCard` renders differently depending on `task.status`: [frontend/src/components/modules/VideoQueue.tsx:76-234]()

```mermaid
flowchart TD
    status{"task.status"}
    status -- "pending or processing" --> P["Compact card:\nLoader spinner, truncated prompt,\n'排队中' or '生成中...' label"]
    status -- "completed" --> C["Detailed card:\nInput/Output comparison\nRemix button\nCopy/Download actions"]
    status -- "failed" --> F["Error card:\nAlertCircle icon\n'重试任务' button (calls onRemix)"]

    C --> CV["Input side: image_url OR\nreference_video_urls grid\nwith @A/@B/@C badges"]
    C --> CO["Output side: video element\nwith controls"]
```

When `task.image_url` is absent but `task.reference_video_urls` has entries, the input side renders a 2×2 grid of `<video>` thumbnails with colored `@A`, `@B`, `@C` badges indicating slot assignments. This is the R2V completed-task view. [frontend/src/components/modules/VideoQueue.tsx:150-167]()

Filter tabs allow narrowing the displayed list to `all`, `processing` (pending + processing), or `completed`. Tasks are always displayed in reverse chronological order (newest first). [frontend/src/components/modules/VideoQueue.tsx:17-24]()

### Remix Functionality

`VideoQueue.TaskCard` renders a **Remix** button on completed tasks that calls `onRemix(task)`, which bubbles up to `VideoGenerator.handleRemix`. This handler: [frontend/src/components/modules/VideoQueue.tsx:138-143]()

1.  Sets `remixData` to a partial `VideoTask` (image_url, prompt, negative_prompt, seed, duration, audio_url, prompt_extend).
2.  Merges compatible params (duration, seed, resolution, generateAudio, audioUrl, promptExtend, negativePrompt) into the `params` state.
3.  Resets `cameraMovement` and `subjectMotion` to defaults (since motion description is embedded in the prompt text, not stored separately in the task).

`VideoCreator` detects `remixData` via `useEffect` and applies it by setting `selectedImages` and `segments`, then calls `onRemixClear()`. [frontend/src/components/modules/VideoGenerator.tsx:100-124]()

---

## VideoAssembly: Timeline Merge and Export

The `VideoAssembly` component [frontend/src/components/modules/VideoAssembly.tsx]() is responsible for merging selected video clips from individual storyboard frames into a final video and handling its export.

### Phases

The assembly process is divided into three phases, controlled by tabs: "Takes", "Mix", and "Export". [frontend/src/components/modules/VideoAssembly.tsx:135-141]()

1.  **Takes**: In this phase, users select the best video variant for each storyboard frame.
    -   `videosByFrame` memoizes completed video tasks grouped by their `frame_id`. [frontend/src/components/modules/VideoAssembly.tsx:28-41]()
    -   `handleSelectVideo` allows users to choose a specific video variant for a given frame, updating `currentProject.frames[].selected_video_id`. [frontend/src/components/modules/VideoAssembly.tsx:43-51]()
    -   A visual timeline displays frames, indicating which ones have a selected video.
2.  **Mix**: This phase (not fully detailed in provided code, but implied by the tab) would typically involve audio mixing, adding background music, sound effects, and voiceovers.
3.  **Export**: This phase handles the final merging and downloading of the video.
    -   `handleMerge` triggers the backend API (`api.mergeVideos`) to combine all selected video clips into a single `merged_video_url`. [frontend/src/components/modules/VideoAssembly.tsx:53-74]()
    -   `handleDownload` initiates the download of the `merged_video_url` to the user's local machine. It handles proxying in development and direct asset URL resolution in production. [frontend/src/components/modules/VideoAssembly.tsx:78-105]()

### Data Flow

```mermaid
graph TD
    ProjectStore["useProjectStore (Zustand)"] --> VideoAssembly["VideoAssembly (frontend/src/components/modules/VideoAssembly.tsx)"]
    VideoAssembly -- "currentProject.video_tasks" --> videosByFrame["Grouped Video Variants"]
    VideoAssembly -- "currentProject.frames" --> FrameSelection["Frame Selection UI"]
    FrameSelection -- "handleSelectVideo" --> API_SelectVideo["api.selectVideo"]
    API_SelectVideo -- "updateProject" --> ProjectStore
    VideoAssembly -- "handleMerge" --> API_MergeVideos["api.mergeVideos"]
    API_MergeVideos -- "updateProject" --> ProjectStore
    VideoAssembly -- "handleDownload" --> DownloadMergedVideo["Download Merged Video"]
```

Sources: [frontend/src/components/modules/VideoAssembly.tsx:18-20](), [frontend/src/components/modules/VideoAssembly.tsx:28-41](), [frontend/src/components/modules/VideoAssembly.tsx:43-51](), [frontend/src/components/modules/VideoAssembly.tsx:53-74](), [frontend/src/components/modules/VideoAssembly.tsx:78-105]()

---

# Page: Script Editor

# Script Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/design/script-editor-design-decisions.md
- frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx
- frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/index.tsx

</details>



The Script Editor, located under `frontend/src/components/modules/ScriptEditor/` [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-1]() in the codebase, is a Tiptap-based screenplay editor designed for LumenX Studio. Its primary purpose is to provide a robust environment for writing and editing screenplays, which then serve as the foundational input for the AI-driven video generation pipeline. This page provides a high-level overview of its architecture, including its shell layout, editor setup, core extensions, various panels and sidebars, and mechanisms for persistence and data derivation.

The editor is not merely a text editor; it's a structured content editor that understands screenplay elements, enabling LumenX to automatically extract entities and generate video pipeline assets. This design choice is rooted in the principle that LumenX aims to be "the only editor that can automatically turn a script into a video," rather than just "the best scriptwriting tool" [docs/design/script-editor-design-decisions.md:22-23]().

## Shell Layout and Core Components

The `ScriptEditorShell` component [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:30-34]() orchestrates the entire editor interface. It provides a flexible layout that can operate in `full`, `embedded`, or `focus` modes, controlling the visibility of toolbars and sidebars.

The shell integrates several key functional areas:
- **Format Toolbar**: Provides quick access to formatting options and view mode changes [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:83-84]().
- **Top Toolbar**: Displays status information like save status, word count, and offers controls for collapsing sidebars [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:87-122]().
- **Left Sidebar**: Houses navigation and analytical tools [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:128-131]().
- **Main Content Area**: This is where the Tiptap editor instance (`EditorContent`) resides, or the `StoryboardView` when in storyboard mode [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:135-140]().
- **Right Panel**: Contains various panels for managing script entities and pipeline status [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:200-203]().

```mermaid
graph TD
    A[ScriptEditorShell] --> B[FormatToolbar]
    A --> C[TopToolbar]
    A --> D[LeftSidebar]
    A --> E[MainContentArea]
    A --> F[RightPanelContainer]

    E --> G[EditorContent]
    E --> H[StoryboardView]

    D --> D1[SceneNavigator]
    D --> D2[OutlineView]
    D --> D3[SearchPanel]

    F --> F1[CharactersPanel]
    F --> F2[PropsPanel]
    F --> F3[LocationsPanel]
    F --> F4[ShotsPanel]
    F --> F5[NotesPanel]
    F --> F6[PipelinePanel]
    F --> F7[L3CompletionPanel]

    subgraph "Hooks"
        A --- H1[useEditorSetup]
        A --- H2[usePasteHandler]
        A --- H3[useKeyboardShortcuts]
        A --- H4[useContinuityCheck]
        A --- H5[useSceneFolding]
        A --- H6[useViewMode]
        A --- H7[useOfflineCache]
        A --- H8[useL3Completion]
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#ccf,stroke:#333,stroke-width:1px
    style E fill:#ccf,stroke:#333,stroke-width:1px
    style F fill:#ccf,stroke:#333,stroke-width:1px
    style G fill:#eef,stroke:#333,stroke-width:1px
    style H fill:#eef,stroke:#333,stroke-width:1px
    style D1 fill:#eef,stroke:#333,stroke-width:1px
    style D2 fill:#eef,stroke:#333,stroke-width:1px
    style D3 fill:#eef,stroke:#333,stroke-width:1px
    style F1 fill:#eef,stroke:#333,stroke-width:1px
    style F2 fill:#eef,stroke:#333,stroke-width:1px
    style F3 fill:#eef,stroke:#333,stroke-width:1px
    style F4 fill:#eef,stroke:#333,stroke-width:1px
    style F5 fill:#eef,stroke:#333,stroke-width:1px
    style F6 fill:#eef,stroke:#333,stroke-width:1px
    style F7 fill:#eef,stroke:#333,stroke-width:1px
    style H1 fill:#fcf,stroke:#333,stroke-width:1px
    style H2 fill:#fcf,stroke:#333,stroke-width:1px
    style H3 fill:#fcf,stroke:#333,stroke-width:1px
    style H4 fill:#fcf,stroke:#333,stroke-width:1px
    style H5 fill:#fcf,stroke:#333,stroke-width:1px
    style H6 fill:#fcf,stroke:#333,stroke-width:1px
    style H7 fill:#fcf,stroke:#333,stroke-width:1px
    style H8 fill:#fcf,stroke:#333,stroke-width:1px
```
**Script Editor Shell Layout**
Sources: [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-251]()

## Editor Setup and Extensions

The core editing functionality is powered by Tiptap, a wrapper around ProseMirror. The `useEditorSetup` hook [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:8]() initializes the Tiptap editor instance with a predefined set of extensions. These extensions define the schema and behavior for various screenplay elements, such as `SceneHeading`, `Action`, `Dialogue`, `CharacterCue`, `Parenthetical`, `Transition`, `Section`, `Note`, `CharacterMention`, and `ShotBlock`. Each element is treated as a distinct Node Extension, allowing for semantic understanding and structured data extraction [docs/design/script-editor-design-decisions.md:88-89]().

The editor also incorporates features like a format engine for applying screenplay-specific styling, scene folding for better navigation, and keyboard shortcuts for efficient writing. Continuity checking helps maintain script consistency.

For a detailed exploration of the editor's core setup, the specific extensions used, and advanced features like scene folding and continuity checking, see [Editor Core and Extensions](#4.4.1).

Sources: [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:8](), [docs/design/script-editor-design-decisions.md:88-89]()

## Panels and Sidebar

The Script Editor provides a rich set of panels and a sidebar to enhance the writing and production workflow.

### Left Sidebar
The `LeftSidebar` component [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:19]() offers three main tabs:
- **Scene Navigator**: Allows quick jumping between scenes.
- **Outline View**: Provides a hierarchical overview of the script's structure.
- **Search Panel**: Enables searching for text within the script, with filtering options by node type (e.g., `sceneHeading`, `characterCue`, `dialogue`, `action`, `note`) [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:12-13](). The search results provide snippets and allow direct navigation to the matched text [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:94-98]().

### Right Panels
The `RightPanelContainer` [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:200]() dynamically displays various panels based on the active tab. These panels are crucial for entity management and pipeline integration:
- **Characters Panel**: Manages character entities.
- **Props Panel**: Extracts and lists props mentioned in action text, using regular expressions to identify potential props in both Chinese and English text [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:23-37]().
- **Locations Panel**: Manages locations.
- **Shots Panel**: Displays and manages shot blocks.
- **Notes Panel**: For general script notes.
- **Pipeline Panel**: Shows the status and progress of the script through the video generation pipeline.
- **L3 Completion Panel**: Assists with AI-driven content completion.

For a comprehensive overview of each panel, the sidebar components, the toolbar, and dialogs for import/export/snapshot, refer to [Editor Panels, Sidebar and Dialogs](#4.4.2).

Sources: [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:19](), [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:12-13](), [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:94-98](), [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:200](), [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:23-37]()

## Autosave and Offline Cache

The Script Editor is designed with robust persistence mechanisms to prevent data loss and ensure a smooth user experience.
- **Autosave**: The `useAutoSave` hook (detailed in the child page) automatically saves the editor's content at regular intervals.
- **Offline Cache**: The `useOfflineCache` hook [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:42]() manages local storage of script content. It detects if there's a newer version of the script saved locally compared to the server, prompting the user to restore from the local cache if necessary [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:150-152](). This ensures that work is not lost even if the user goes offline or closes the browser unexpectedly.
- **Snapshots**: Beyond autosave, the editor supports creating snapshots, providing version control for the script.

These persistence features, along with how editor content is derived into pipeline entities, are covered in detail in [Editor Persistence and Derivation](#4.4.3).

Sources: [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:42](), [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:150-152]()

---

# Page: Editor Core and Extensions

# Editor Core and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx
- frontend/src/components/modules/ScriptEditor/components/MentionList.tsx
- frontend/src/components/modules/ScriptEditor/components/ShortcutHelpPanel.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/serializers.ts
- frontend/src/components/modules/ScriptEditor/extensions/Action.ts
- frontend/src/components/modules/ScriptEditor/extensions/CharacterCue.ts
- frontend/src/components/modules/ScriptEditor/extensions/CharacterMention.ts
- frontend/src/components/modules/ScriptEditor/extensions/Dialogue.ts
- frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts
- frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts
- frontend/src/components/modules/ScriptEditor/extensions/Note.ts
- frontend/src/components/modules/ScriptEditor/extensions/Parenthetical.ts
- frontend/src/components/modules/ScriptEditor/extensions/SceneHeading.ts
- frontend/src/components/modules/ScriptEditor/extensions/Section.ts
- frontend/src/components/modules/ScriptEditor/extensions/Transition.ts
- frontend/src/components/modules/ScriptEditor/extensions/index.ts
- frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts
- frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts
- frontend/src/components/modules/ScriptEditor/hooks/useFormatEngine.ts
- frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts
- frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts
- frontend/src/components/modules/ScriptEditor/index.tsx

</details>



This page documents the core architecture and implementation details of the LumenX script editor module located under `frontend/src/components/modules/ScriptEditor`. It covers the setup of the editor via the `useEditorSetup` hook, the comprehensive set of custom script extensions, the formatting engine, scene folding functionality for large scripts, keyboard shortcut integration, and continuity checking features. The focus is on the proximate code entities and their data flow, with diagrams bridging domain concepts to code structures.

---

## 4.4.1 Editor Core and Extensions

---

### Purpose and Scope

The screenplay editor in LumenX Studio is a sophisticated text editing environment based on Tiptap (a headless rich text editor built on ProseMirror). It supports classic screenplay structure nodes such as Scene Headings, Actions, Dialogue blocks (including Dual Dialogue), and many domain-specific extensions (e.g. Shots, Character Mentions, Notes).

This section covers:

- `useEditorSetup`: The main hook initializing a configured editor instance.
- Script editor extensions comprising screenplay node types and helper nodes.
- The format engine for serialization and document structure.
- Scene folding for handling very large scripts efficiently.
- Keyboard shortcuts enriching the scriptwriting experience.
- Continuity checking providing real-time warnings about story coherence.

---

## 1. useEditorSetup: Editor Lifecycle Management Hook

The `useEditorSetup` hook is the primary React hook that creates and manages the Tiptap Editor instance used in the script editor UI. Its responsibilities include:

- Instantiating Tiptap with configured extensions and options.
- Registering the full set of screenplay-specific extensions (`SceneHeading`, `Action`, `CharacterCue`, `Dialogue`, `DualDialogue`, etc.) via the bundled `scriptExtensions`.
- Integrating Tiptap's `StarterKit` selectively, disabling some default nodes (e.g., paragraphs, headings, lists) that conflict with the screenplay schema.
- Adding Tiptap utilities like `Placeholder` and `CharacterCount` for UX enhancements.
- Binding event handlers for document `onUpdate` (to mark the editor as dirty and update character counts) and `onSelectionUpdate` (reserved for UI context updates).
- Cleanup of editor instance on component unmount.

```ts
export function useEditorSetup(options: UseEditorSetupOptions = {}) {
  const { content = '', editable = true } = options;
  const t = useTranslations('scriptEditor');

  const editor = useEditor({
    extensions: [
      StarterKit.configure({
        heading: false,
        paragraph: false,
        bulletList: false,
        orderedList: false,
        listItem: false,
        listKeymap: false,
        blockquote: false,
        codeBlock: false,
        horizontalRule: false,
        undoRedo: { depth: 200 },
      }),
      ...scriptExtensions,
      Placeholder.configure({
        placeholder: ({ node }) => {
          if (node.type.name === 'sceneHeading') {
            return t('placeholders.sceneHeading');
          }
          return t('placeholders.startTyping');
        },
      }),
      CharacterCount,
    ],
    content: content || '',
    editable,
    onUpdate: ({ editor }) => {
      const store = useEditorStore.getState();
      store.setDirty(true);
      const text = editor.state.doc.textContent;
      store.updateDerivation({ wordCount: text.length });
    },
    onSelectionUpdate: ({ editor: _editor }) => {
      // Reserved for future right panel switching logic
    },
  });

  const isReady = !!editor && !editor.isDestroyed;

  return { editor, isReady };
}
```

Key details:
- Disabling default Tiptap nodes like `heading` and `paragraph` is intentional, to avoid conflicts with custom screenplay node definitions.
- The `scriptExtensions` bundle includes all screenplay-specific node extensions, registered in a specific order vital for schema correctness (e.g., `Action` must be registered first).
- The `onUpdate` handler updates dirty state and word count live.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts:1-96]()

---

## 2. Script Extensions Bundle

The screenplay editor defines a rich set of custom node extensions that correspond to classic screenplay elements and additional constructs. These are grouped in the `scriptExtensions` array and include:

- `SceneHeading` — scene title blocks
- `Action` — action/description blocks
- `CharacterCue` — character speaking lines
- `Dialogue` — dialogue text blocks
- `DualDialogue` (and nested `DialogueColumn`) — side-by-side double dialogues
- `Parenthetical` — actor directions within dialogue
- `Transition` — film editing transitions
- `Section` — screenplay outline/section headings
- `Note` — in-line production notes
- `CharacterMention` — `@` mentions of characters with autocomplete
- `ShotBlock` — shot description blocks
- `Keymap` — keyboard control extensions for node cycling and navigation

The extensions are exported and composed as follows:

```ts
export const scriptExtensions = [
  Action,         // registered first to be the first from 'block' group
  SceneHeading,
  CharacterCue,
  Dialogue,
  Transition,
  Parenthetical,
  DualDialogue,
  DialogueColumn,
  Note,
  Section,
  Keymap,
  ShotBlock,
  CharacterMention,
];
```

This ordering is critical, especially `Action` first to satisfy ProseMirror's content matching logic on empty docs and prevent infinite recursion errors.

Each extension defines:

- Node schema with content model, defining marks and groups.
- Parsing/rendering rules for HTML.
- Commands to insert/set nodes (e.g., `DualDialogue` defines a command to set its node).
- Custom keyboard handlers where applicable (`Keymap` extension).

For example, `DualDialogue` is a container node with exactly two `DialogueColumn` child nodes, representing two-character side-by-side simultaneous dialogue.

Sources: [frontend/src/components/modules/ScriptEditor/extensions/index.ts:1-54](), [frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts:1-84]()

---

## 3. Keyboard Shortcut Integration

Keyboard shortcuts enhance user productivity and include:

- Tab / Shift+Tab — cycles node types (`Action`, `CharacterCue`, `Dialogue`, `Parenthetical`)
- Enter — creates the next logical node type (e.g., `characterCue` → `dialogue`)
- Cmd + Enter — inserts a new `SceneHeading`
- Cmd + D — inserts a `DualDialogue` block
- Cmd + B / Cmd + I — toggle bold/italic formatting
- Cmd + Shift + E — toggles scene folding (fold/unfold)
- Cmd + Shift + F — focuses sidebar search panel
- Cmd + / — show/hide shortcut help panel
- Escape — exit focus mode or close help panel

The `useKeyboardShortcuts` hook sets up these global handlers attached to the document. It uses the editor instance's chainable commands for node toggling and insertion and dispatches custom events for UI components (e.g., scene folding and search focus).

Example snippet handling the dual dialogue insertion:

```ts
if (mod && !e.shiftKey && e.key === 'd') {
  e.preventDefault();
  try {
    editor
      .chain()
      .focus()
      .insertContent([
        { type: 'characterCue', content: [{ type: 'text', text: t('components.characterAPlaceholder') }] },
        { type: 'dialogue', content: [{ type: 'text', text: '' }] },
        { type: 'characterCue', content: [{ type: 'text', text: t('components.characterBPlaceholder') }] },
        { type: 'dialogue', content: [{ type: 'text', text: '' }] },
      ])
      .run();
  } catch {
    // fallback with paragraphs if node types not recognized
  }
  return;
}
```

The `Keymap` extension complements these shortcuts by intercepting `Tab`, `Shift+Tab`, `Enter`, and `Mod+Enter` within the editor view and managing node cycling behavior consistently.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts:1-140](), [frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts:1-108]()

---

## 4. Scene Folding for Large Scripts

Handling very large scripts with many scenes (≥30) can degrade performance and usability. The editor provides a scene folding feature implemented in the `useSceneFolding` hook.

### Strategy:

- Only scenes near the current editing cursor (current scene ± 1) remain expanded.
- Other scenes’ content is folded via DOM attribute (`data-scene-collapsed`), controlled by CSS.
- Folding never manipulates ProseMirror's document structure or positions, preserving cursor navigation, search features, and undo history.
- The user can toggle between "all expanded" and "smart folding" modes.

### Implementation Details:

- Collects all `sceneHeading` nodes and caches their IDs and document positions.
- On cursor movement (debounced), calculates which scene is current.
- Computes a folding set: all scenes except current and neighbors folded.
- Applies fold/unfold states asynchronously using `requestAnimationFrame` to modify DOM attributes on scene heading elements.
- Provides APIs to fold/unfold individual scenes or toggle all.

The fold state is stored as a React stateful `Set<string>` of folded scene IDs.

### DOM Manipulation:

To fold scenes, the `data-scene-collapsed="true"` attribute is set on scene heading DOM elements. Styling in CSS hides or collapses the associated content visually.

```mermaid
flowchart LR
  subgraph Editor
    A["Tiptap Editor State"] --> B["Collect sceneHeading nodes (id, pos)"]
    C["User Cursor Position"] --> D["Calculate currentSceneIndex"]
    E["FoldedScenes Set"] --> F["Modify DOM attribute (data-scene-collapsed)"]
  end

  A -->|descendants| B
  B --> D
  D -->|current ±1 expanded| E
  E --> F
```

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts:1-216]()

---

## 5. Format Engine (Serialization and Parsing)

Though not shown in full in this excerpt, the editor includes format engine utilities which:

- Serialize the internal Tiptap document AST to screenplay formats.
- Parse screenplay text or HTML back into the custom node schema.
- Ensure roundtrip fidelity with domain-specific nodes like dual dialogue, shots, character mentions.

This engine coordinates with the extensions to maintain correct parsing/serialization rules matching the screenplay standard.

Sources: See references in `dialogs/serializers.ts` and extension parse/renderHTML methods in extension files.

---

## 6. Continuity Checking

The editor incorporates a story continuity checker implemented in the `useContinuityCheck` hook. This provides real-time feedback on character and location consistency without LLM cost.

### Functionality:

- Extracts per-scene character presence from the ProseMirror document.
- Gathers location appearances from derived scene metadata.
- Detects discontinuities such as character disappearance or suspicious large gaps in their appearance sequences.
- Emits warnings labeled by severity and type (`character_disappeared`, `location_reuse`, etc.).
- Debounces analysis on editor updates for performance.

### Data Flow:

```mermaid
flowchart TD
  subgraph Editor Data
    E["Editor Instance"] --> F["Extract characterSceneMap (Map<string, number[]> )"]
    G["Derived Scenes (scene metadata)"] --> H["Extract locationStats"]
  end

  subgraph ContinuityChecker
    F --> I["Detect disappearance warnings"]
    H --> I
    I --> J["ContinuityReport {characterStats, locationStats, warnings}"]
  end

  E -->|onUpdate| ContinuityChecker
  J -->|display| ContinuityIndicator UI
```

The continuity report supports UI components like `ContinuityIndicator` that show badges, lists of warnings, and allow jumping to affected scenes.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts:1-226](), [frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx:1-116]()

---

## 7. System Overview Diagram: From Domain to Code Entities

```mermaid
graph LR
  subgraph Domain Concepts
    SH["Scene Heading"]
    AC["Action Text"]
    CC["Character Cue"]
    DL["Dialogue"]
    DDL["Dual Dialogue"]
    PC["Parenthetical"]
    TR["Transition"]
    SC["Section"]
    NT["Note"]
    CM["Character Mention"]
    SB["Shot Block"]
  end

  subgraph Editor Extensions (Code Entities)
    SHx["SceneHeading Extension"]
    ACx["Action Extension"]
    CCx["CharacterCue Extension"]
    DLx["Dialogue Extension"]
    DDLx["DualDialogue & DialogueColumn"]
    PCx["Parenthetical Extension"]
    TRx["Transition Extension"]
    SCx["Section Extension"]
    NTx["Note Extension"]
    CMx["CharacterMention Extension"]
    SBx["ShotBlock Extension"]
    KX["Keymap Extension"]
  end

  Domain Concepts --> Editor Extensions

  Editor Extensions -->|registered in| ScriptExt["`scriptExtensions` array"]

  ScriptExt -->|used by| UseEditor["`useEditorSetup` hook"]

  UseEditor -->|provides| EditorInstance["Tiptap Editor"]

  EditorInstance -->|trigger| ContinuityCheck["`useContinuityCheck` hook"]

  EditorInstance -->|trigger| SceneFolding["`useSceneFolding` hook"]

  EditorInstance -->|keyboard| UseKeyboard["`useKeyboardShortcuts` hook"]

```

---

## 8. Keyboard and Event Integration Diagram

```mermaid
sequenceDiagram
  participant User
  participant EditorInstance as Tiptap Editor
  participant KeymapExt as Keymap Extension
  participant KeyboardHook as useKeyboardShortcuts Hook
  participant EditorStore

  User->>EditorInstance: Keyboard events (Tab, Enter, Cmd+D, Cmd+Shift+E, etc)
  EditorInstance->>KeymapExt: Intercept keys (Tab, Shift+Tab, Enter)
  KeymapExt->>EditorInstance: Transform nodes accordingly
  KeyboardHook->>KeyboardHook: Listen for global hotkeys
  KeyboardHook->>EditorInstance: Execute commands (toggleBold, toggleItalic, insert DualDialogue)
  KeyboardHook->>EditorStore: Update viewMode or dispatch custom events
```

---

# Summary

The LumenX screenplay editor builds upon the extendable Tiptap/ProseMirror platform, registering a comprehensive set of screenplay-specific extensions carefully ordered and configured. The `useEditorSetup` hook provides a single entry point for editor lifecycle and configuration. The editor is enriched by tailored keyboard shortcuts implemented with the `Keymap` extension and a global shortcut hook. Large documents are handled effectively through a CSS-based scene folding strategy implemented in `useSceneFolding`. Story consistency is monitored via the continuity checking system in `useContinuityCheck`, providing the writer with actionable real-time warnings.

---

## Sources

- `frontend/src/components/modules/ScriptEditor/hooks/useEditorSetup.ts:1-96`  
- `frontend/src/components/modules/ScriptEditor/extensions/index.ts:1-55`  
- `frontend/src/components/modules/ScriptEditor/extensions/DualDialogue.ts:1-85`  
- `frontend/src/components/modules/ScriptEditor/hooks/useKeyboardShortcuts.ts:1-141`  
- `frontend/src/components/modules/ScriptEditor/extensions/Keymap.ts:1-109`  
- `frontend/src/components/modules/ScriptEditor/hooks/useSceneFolding.ts:1-216`  
- `frontend/src/components/modules/ScriptEditor/hooks/useContinuityCheck.ts:1-227`  
- `frontend/src/components/modules/ScriptEditor/components/ContinuityIndicator.tsx:1-117`

---

# Page: Editor Panels, Sidebar and Dialogs

# Editor Panels, Sidebar and Dialogs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx
- frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/ImportDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/PipelineLinkDialog.tsx
- frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx
- frontend/src/components/modules/ScriptEditor/panels/CharacterPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/LocationPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/PipelinePanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/ShotPanel.tsx
- frontend/src/components/modules/ScriptEditor/panels/index.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx
- frontend/src/components/modules/ScriptEditor/sidebar/index.tsx
- frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx
- frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx

</details>



This page details the user interface components surrounding the core script editing area within the LumenX Script Editor. This includes the various side panels (right-hand side), the sidebar (left-hand side), the top toolbar, and several dialogs for import, export, and snapshot management. It also covers the `StoryboardView` and the editor's paste handling mechanism.

## Editor Shell Layout

The `ScriptEditorShell` component [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:30-34]() orchestrates the overall layout of the script editor. It uses a three-column structure: a left sidebar, the central editor content area (which can switch to `StoryboardView`), and a right panel. The visibility and collapse state of these sidebars are managed by the `useEditorStore` Zustand store [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:51-53]().

```mermaid
graph TD
    A[ScriptEditorShell] --> B[FormatToolbar]
    A --> C[Top Toolbar]
    A --> D[Main Content Area]
    D --> D1{View Mode}
    D1 -- "edit, read, focus" --> D2[EditorContent]
    D1 -- "storyboard" --> D3[StoryboardView]
    A --> E[LeftSidebar]
    A --> F[RightPanelContainer]

    subgraph "Main Content Area"
        D2 -- "Offline/Local Restore Banner" --> D4[Status Indicators]
        D3 -- "Shot Click Event" --> A
    end

    subgraph "ScriptEditorShell State"
        S[useEditorStore]
        S -- "isDirty, lastSavedAt, wordCount" --> C
        S -- "derivedScenes" --> D3
        S -- "leftSidebarCollapsed, rightSidebarCollapsed" --> E
        S -- "leftSidebarCollapsed, rightSidebarCollapsed" --> F
        S -- "currentFormat, currentRendering" --> B
    end

    subgraph "Hooks"
        H1[useEditorSetup] --> A
        H2[usePasteHandler] --> A
        H3[useKeyboardShortcuts] --> A
        H4[useContinuityCheck] --> A
        H5[useSceneFolding] --> A
        H6[useViewMode] --> A
        H7[useOfflineCache] --> A
        H8[useL3Completion] --> A
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#ccf,stroke:#333,stroke-width:1px
    style D fill:#cfc,stroke:#333,stroke-width:1px
    style E fill:#fcc,stroke:#333,stroke-width:1px
    style F fill:#fcf,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style H1 fill:#eef,stroke:#333,stroke-width:1px
    style H2 fill:#eef,stroke:#333,stroke-width:1px
    style H3 fill:#eef,stroke:#333,stroke-width:1px
    style H4 fill:#eef,stroke:#333,stroke-width:1px
    style H5 fill:#eef,stroke:#333,stroke-width:1px
    style H6 fill:#eef,stroke:#333,stroke-width:1px
    style H7 fill:#eef,stroke:#333,stroke-width:1px
    style H8 fill:#eef,stroke:#333,stroke-width:1px
```
Title: Script Editor Shell Architecture
Sources: [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-251]()

## Editor Panels (Right Sidebar)

The right sidebar, rendered by `RightPanelContainer` [frontend/src/components/modules/ScriptEditor/panels/index.tsx:33-38](), provides contextual information and tools related to the script content. It features a tabbed interface allowing users to switch between different panels. The active panel and its locked state are managed by `useEditorStore` [frontend/src/components/modules/ScriptEditor/panels/index.tsx:40-43]().

The panels include:
*   **Characters Panel (`CharacterPanel`)**: Displays a list of characters detected in the script.
*   **Props Panel (`PropsPanel`)**: Lists props extracted from action text. The `extractProps` function [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:23-40]() uses regular expressions to identify potential props in both Chinese and English text.
*   **Locations Panel (`LocationPanel`)**: Shows locations identified in scene headings.
*   **Shots Panel (`ShotPanel`)**: Provides an overview of `shotBlock` elements in the script.
*   **Notes Panel (`NotesPanel`)**: Lists all `note` elements, allowing filtering by resolved/unresolved status. Notes are extracted by traversing the editor's document and checking for nodes of type 'note' [frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx:34-46]().
*   **Pipeline Panel (`PipelinePanel`)**: Likely provides status or controls related to the content generation pipeline.
*   **L3 Completion Panel (`L3CompletionPanel`)**: Offers AI-assisted completion features.

The `RightPanelContainer` dynamically switches the active panel based on the editor's selection if the panel is not locked [frontend/src/components/modules/ScriptEditor/panels/index.tsx:83-109](). For example, selecting a character cue will automatically switch to the Characters panel.

```mermaid
graph TD
    A[RightPanelContainer] --> B{Tab Bar}
    A --> C{Panel Content Area}

    subgraph "Tab Bar"
        B -- "Primary Tabs" --> B1[Characters]
        B -- "Primary Tabs" --> B2[Shots]
        B -- "Primary Tabs" --> B3[Pipeline]
        B -- "Secondary Tabs" --> B4[Locations]
        B -- "Secondary Tabs" --> B5[Props]
        B -- "Secondary Tabs" --> B6[Notes]
        B -- "Secondary Tabs" --> B7[L3 Completion (AI)]
        B -- "Toggle Lock" --> B8[Lock/Unlock Button]
    end

    subgraph "Panel Content Area"
        C -- "activePanel === 'characters'" --> P1[CharacterPanel]
        C -- "activePanel === 'shots'" --> P2[ShotPanel]
        C -- "activePanel === 'pipeline'" --> P3[PipelinePanel]
        C -- "activePanel === 'locations'" --> P4[LocationPanel]
        C -- "activePanel === 'props'" --> P5[PropsPanel]
        C -- "activePanel === 'notes'" --> P6[NotesPanel]
        C -- "activePanel === 'ai'" --> P7[L3CompletionPanel]
    end

    subgraph "State Management"
        S[useEditorStore] --> A
        S -- "activeRightPanel" --> B
        S -- "rightPanelLocked" --> B8
        S -- "derivedScenes" --> P4, P5, P6
    end

    subgraph "Editor Interaction"
        E[Editor (Tiptap)] --> A
        A -- "on 'selectionUpdate' event" --> S
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#cfc,stroke:#333,stroke-width:1px
    style P1 fill:#eef,stroke:#333,stroke-width:1px
    style P2 fill:#eef,stroke:#333,stroke-width:1px
    style P3 fill:#eef,stroke:#333,stroke-width:1px
    style P4 fill:#eef,stroke:#333,stroke-width:1px
    style P5 fill:#eef,stroke:#333,stroke-width:1px
    style P6 fill:#eef,stroke:#333,stroke-width:1px
    style P7 fill:#eef,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style E fill:#eee,stroke:#333,stroke-width:1px
```
Title: Right Panel Container Architecture
Sources: [frontend/src/components/modules/ScriptEditor/panels/index.tsx:1-223]()

## Editor Sidebar (Left Sidebar)

The left sidebar, managed by `LeftSidebar` [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:19-21](), provides navigation and search functionalities. It also uses a tabbed interface.

The sidebar tabs include:
*   **Scene Navigator (`SceneNavigator`)**: Lists all scenes in the script, allowing quick navigation. It also supports visual reordering of scenes via drag-and-drop (though the actual editor transaction for reordering is a placeholder) [frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx:185-198](). Users can assign colors to scenes.
*   **Outline View (`OutlineView`)**: Presents a hierarchical view of the script, showing sections and nested scenes. It extracts sections and scenes by traversing the editor's document [frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx:31-74]().
*   **Search Panel (`SearchPanel`)**: Allows users to search for text within the script, with options to filter by node type (e.g., scene heading, character cue, dialogue, action, note) [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:12-13](). Search results provide snippets and allow direct navigation to the match location [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:94-101]().

```mermaid
graph TD
    A[LeftSidebar] --> B{Tab Bar}
    A --> C{Tab Content Area}

    subgraph "Tab Bar"
        B -- "Tab: Scenes" --> B1[Film Icon]
        B -- "Tab: Outline" --> B2[TreePine Icon]
        B -- "Tab: Search" --> B3[Search Icon]
    end

    subgraph "Tab Content Area"
        C -- "activeTab === 'scenes'" --> P1[SceneNavigator]
        C -- "activeTab === 'outline'" --> P2[OutlineView]
        C -- "activeTab === 'search'" --> P3[SearchPanel]
    end

    subgraph "State Management"
        S[useState<SidebarTab>] --> A
        S -- "activeTab" --> B, C
        E[Editor (Tiptap)] --> P1, P2, P3
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:1px
    style C fill:#cfc,stroke:#333,stroke-width:1px
    style P1 fill:#eef,stroke:#333,stroke-width:1px
    style P2 fill:#eef,stroke:#333,stroke-width:1px
    style P3 fill:#eef,stroke:#333,stroke-width:1px
    style S fill:#eee,stroke:#333,stroke-width:1px
    style E fill:#eee,stroke:#333,stroke-width:1px
```
Title: Left Sidebar Architecture
Sources: [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:1-88]()

## Toolbar

The `FormatToolbar` [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:26-27]() is located at the top of the editor. It provides controls for:
*   **Script Format Selection**: Allows choosing between different screenplay formats (e.g., 'hollywood', 'chinese_film') [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:31-35]().
*   **Text Rendering Selection**: Configures how text is rendered (e.g., 'latin', 'cjk_zh') [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:37-41]().
*   **Undo/Redo**: Standard undo and redo functionality for editor changes [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:50-56]().
*   **AI Tool (Placeholder)**: A button for future AI-assisted features [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:125-133]().
*   **View Mode Toggle**: Switches the editor's display mode between 'edit', 'storyboard', 'read', and 'focus' [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:43-48]().
*   **Export (Placeholder)**: A button for exporting the script [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:163-170]().

The `useFormatEngine` hook manages the `currentFormat` and `currentRendering` states [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:28]().

## Dialogs

The editor integrates several dialogs for managing script data:

### Import Dialog (`ImportDialog`)
This dialog facilitates importing scripts from various formats. It likely handles parsing and converting external script data into the editor's internal Tiptap JSON format.

### Export Dialog (`ExportDialog`)
The `ExportDialog` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:99-100]() allows users to export the script in different formats:
*   **Fountain (`.fountain`)**: A plain text markup language for screenplays. Handled by `toFountain` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:129]().
*   **Final Draft FDX (`.fdx`)**: An XML-based format for Final Draft software. Handled by `toFDX` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:131]().
*   **Plain Text (`.txt`)**: Simple text export. Handled by `toPlainText` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:138]().
*   **PDF (`.pdf`)**: Exported via a backend API call to `scriptEditorApi.exportDocument` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:148]().
*   **DOCX (`.docx`)**: Also exported via a backend API call to `scriptEditorApi.exportDocument` [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:148]().

Frontend serialization functions (`toFountain`, `toFDX`, `toPlainText`) convert the Tiptap JSON document to the target format, while PDF and DOCX exports leverage the backend for more complex rendering. The `downloadBlob` and `downloadText` utility functions handle the actual file download in the browser [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:81-96]().

### Snapshot List Dialog (`SnapshotListDialog`)
The `SnapshotListDialog` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:45-49]() allows users to view and restore previous versions (snapshots) of their script.
*   It fetches a list of snapshots for the current project using `scriptEditorApi.listSnapshots` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:61]().
*   Snapshots are displayed with their creation timestamp, formatted using `formatRelativeTime` and `formatTimestamp` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:158]().
*   Users can restore a snapshot, which calls `scriptEditorApi.restoreSnapshot` [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:79]() and updates the editor content via the `onRestore` callback.

### Pipeline Link Dialog (`PipelineLinkDialog`)
This dialog is likely used to link script elements to the content generation pipeline, possibly for initiating asset generation or other pipeline stages.

## Storyboard View (`StoryboardView`)

The `StoryboardView` [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:75-77]() provides a visual representation of the script's `shotBlock` elements.
*   It extracts `ShotBlockData` from the editor's document by traversing the AST and identifying nodes of type 'shotBlock' [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:29-53]().
*   Each shot is displayed as a card, showing its number, description, duration, status (draft, confirmed, rendered), and a thumbnail if available [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:184-200]().
*   The view includes statistics like total shots and total duration [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:99-104]().
*   It supports drag-and-drop reordering of shots, which updates the visual order but requires an editor transaction to persist the change in the script document [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:107-139]().
*   Clicking on a shot card navigates the editor to the corresponding `shotBlock` in the script [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:61-77]().

## Paste Handling

The `usePasteHandler` hook [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:10]() is responsible for processing pasted content. It analyzes the pasted text and can suggest formatting options via the `PasteHintBar` [frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx](). This helps maintain script formatting consistency when content is brought in from external sources.

Sources:
- [frontend/src/components/modules/ScriptEditor/ScriptEditorShell.tsx:1-251]()
- [frontend/src/components/modules/ScriptEditor/panels/index.tsx:1-223]()
- [frontend/src/components/modules/ScriptEditor/panels/PropsPanel.tsx:1-116]()
- [frontend/src/components/modules/ScriptEditor/panels/NotesPanel.tsx:1-155]()
- [frontend/src/components/modules/ScriptEditor/sidebar/index.tsx:1-88]()
- [frontend/src/components/modules/ScriptEditor/sidebar/SceneNavigator.tsx:1-228]()
- [frontend/src/components/modules/ScriptEditor/sidebar/OutlineView.tsx:1-180]()
- [frontend/src/components/modules/ScriptEditor/sidebar/SearchPanel.tsx:1-183]()
- [frontend/src/components/modules/ScriptEditor/toolbar/FormatToolbar.tsx:1-173]()
- [frontend/src/components/modules/ScriptEditor/dialogs/ExportDialog.tsx:1-252]()
- [frontend/src/components/modules/ScriptEditor/dialogs/SnapshotListDialog.tsx:1-215]()
- [frontend/src/components/modules/ScriptEditor/views/StoryboardView.tsx:1-248]()
- [frontend/src/components/modules/ScriptEditor/components/PasteHintBar.tsx]()

---

# Page: Editor Persistence and Derivation

# Editor Persistence and Derivation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts
- frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts
- frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts
- frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts
- frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts
- frontend/src/components/modules/ScriptEditor/panels/L3CompletionPanel.tsx
- frontend/src/lib/scriptEditorApi.ts
- frontend/src/store/editorStore.ts

</details>



This section documents the implementation details of editor persistence and data derivation in the Script Editor module of LumenX Studio. It covers how the script editor content is saved persistently to the backend, cached offline for resilience, versioned via snapshots, and how the raw editor content is analyzed and derived into structured pipeline entities such as scenes and characters. It also explains the L3 completion mechanism, which uses AI-generated incremental data to assist script authors.

---

## 1. Editor Persistence: Saving, Loading, Snapshots, and Import/Export

Persistence operations for script editor contents rely on the `scriptEditorApi.ts` module, which exports an API client wrapping backend HTTP endpoints for document operations. The API base URL is resolved dynamically based on environment variables and runtime context, supporting dev/staging/production environments smoothly [frontend/src/lib/scriptEditorApi.ts:1-129]().

**Key API methods:**

| Method            | Parameters                                   | Description                                                                                   |
|-------------------|----------------------------------------------|-----------------------------------------------------------------------------------------------|
| `saveDocument`    | `projectId: string`, `content: object`, `createSnapshot?: boolean` | Saves the editor document content to backend, optionally creating a snapshot for versioning. |
| `loadDocument`    | `projectId: string`                           | Loads the latest saved document content for a project.                                       |
| `listSnapshots`   | `projectId: string`                           | Lists all available snapshots for a project.                                                 |
| `createSnapshot`  | `projectId: string`                           | Creates a snapshot of the current document state.                                            |
| `restoreSnapshot` | `projectId: string`, `timestamp: string`     | Restores a specific snapshot by timestamp.                                                   |
| `importDocument`  | `projectId: string`, `file: File`             | Imports a document file (FDX, Fountain, TXT) and converts it to Tiptap JSON format.           |
| `exportDocument`  | `projectId: string`, `content: any`, `format: string` | Exports the editor content to formats like PDF or DOCX, returning a Blob.                     |
| `syncDerivation`  | `projectId: string`, `data: any`              | Syncs derived entities (scenes, characters, etc.) to backend.                                |
| `deriveGaps`      | `projectId: string`, `params: { already_extracted?, gaps? }` | Requests L3 AI to incrementally fill missing metadata gaps.                                  |
| `confirmShotBlock`| `projectId: string`, `shotId: string`, `data: any` | Confirms edits on a ShotBlock entity.                                                       |

The HTTP client uses Axios and uses environment variables for backend URL resolution supporting multiple deployment scenarios.

### Data Flow for Persistence

```mermaid
flowchart LR
  A[Tiptap Editor Content]
  B[scriptEditorApi.saveDocument()]
  C[Backend API: /projects/:id/document (POST)]
  D[Persistent Document Storage]
  E[Snapshots Management in Backend]
  F[scriptEditorApi.loadDocument()]
  G[Editor Content Loading]

  A --> B --> C --> D
  C --> E
  F --> C --> G
```

- The editor content JSON AST is sent to backend via `saveDocument`.
- Backend stores the document and optionally records a snapshot.
- `loadDocument` fetches the latest saved content to initialize editor state.

Sources: [frontend/src/lib/scriptEditorApi.ts:1-129]()


---

## 2. Editor State Management: `editorStore`

The editor state including persistence metadata, view modes, and derived data are managed centrally in a Zustand store `editorStore.ts`. This store maintains essential flags like `isDirty`, `lastSavedAt`, loading state, and UI state (view mode, sidebar visibility). It also holds derived data such as extracted scenes, characters, script statistics, and L3 completion results.

**State structure highlights:**

- `projectId`: currently loaded project ID
- `isDirty`: whether editor content has unsaved changes
- `lastSavedAt`: timestamp of last save
- `currentFormat` & `currentRendering`: script format and rendering mode
- `viewMode`: one of `'edit' | 'storyboard' | 'read' | 'focus'`
- `derivedScenes[]`: array of scene objects {id, number, location, timeOfDay, title}
- `derivedCharacters[]`: array of character objects {id, name, occurrences, firstAppearance}
- `wordCount`, `estimatedDuration`, `confidenceScore`: script metadata
- L3 completion fields: status, results, last fetch time

The store exposes setter methods to update each of these properties and reset the store to initial state.

### State Update for Derived Data

Derived scenes and characters are updated via a single `updateDerivation` method that accepts partial data, allowing incremental derivation updates.

Sources: [frontend/src/store/editorStore.ts:1-158]()

---

## 3. Auto Save Mechanism: `useAutoSave`

The `useAutoSave` hook implements automatic persistence for the editor:

- Automatically saves every 30 seconds if the editor content is dirty.
- Supports manual save on Cmd+S / Ctrl+S keypress with snapshot creation.
- Intercepts the browser `beforeunload` event to warn users of unsaved changes and attempts a last-second save using beacon API.
- Prevents concurrent saves with a guard flag.

The save logic calls `scriptEditorApi.saveDocument` with the raw JSON content from the Tiptap editor.

### Auto Save Data Flow

```mermaid
flowchart LR
  A[Tiptap Editor]
  B[useAutoSave Hook]
  C[Timer: 30s interval]
  D[Cmd+S / Ctrl+S Key Capture]
  E[scriptEditorApi.saveDocument]
  F[Backend Persistence]

  A --> B
  B --> C --> E --> F
  B --> D --> E --> F
```

- The hook subscribes to timers and key events to trigger saves.
- Saves content via API and updates `isDirty` and `lastSavedAt` in `editorStore`.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:1-92]()

---

## 4. Offline Caching: `useOfflineCache`

To improve resilience especially for unstable network scenarios, an IndexedDB-backed offline cache exists implemented in `useOfflineCache`.

**Core features:**

- Stores document content keyed by `projectId` in IndexedDB `scriptEditorCache` store.
- After each successful auto-save, writes the content to IndexedDB.
- On editor initialization, compares local cache age to decide if a "restore local changes" banner should be shown.
- When offline, continues saving content locally on editor updates.
- When network reconnects (`online` event), triggers synchronization back to backend.
- Provides APIs to restore from local cache or dismiss the prompt.

### Offline Cache Logical Flow

```mermaid
flowchart LR
  A[Tiptap Editor Updates]
  B[useOfflineCache Hook]
  C[IndexedDB Cache]
  D[Network Online/Offline Events]
  E[Backend API Sync]

  A --> B
  B --> C
  D --> B
  B --> E
```

The hook uses `indexedDB` APIs via helper functions (`openDB`, `getCache`, `setCache`) to read/write cached editor content.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts:1-165]()

---

## 5. View Mode Management: `useViewMode`

`useViewMode` hook manages editor view modes defining UI behaviors and editing capabilities:

- **edit:** Full editing with toolbars and sidebars visible.
- **storyboard:** Shows ShotBlock grid view, toolbar visible, sidebars hidden except grid.
- **read:** Read-only mode hides toolbar, disables editing.
- **focus:** Full screen focused mode hides toolbars and sidebars, editor centered.

The hook exposes current mode, setter callback, and derived booleans for controlling whether the editor should render as read-only, show toolbars, and display sidebars.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts:1-54]()

---

## 6. Real-time Data Derivation: `useDerivation`

The `useDerivation` hook handles real-time structural analysis and extraction of key entities from the editor document AST (Abstract Syntax Tree). It implements an L1 derivation engine that runs on editor updates, debounced by 500ms.

**Derivation logic includes:**

- Parsing scene headings to extract scene metadata:
  - Scene number (incremented per heading)
  - Interior/Exterior tag (`intExt`)
  - Location and time of day parsed from heading text via regex (supporting English and Chinese formats)
  - Scene title text
- Identifying character cues and extracting unique characters with first appearance scene and occurrence counts.
- Computing:
  - Total character count in script (approximate word count)
  - Estimated duration assuming ~60s per scene
  - Confidence score measuring how much text is structurally tagged versus raw (ratio of structured chars to total chars)

The derived scene and character arrays plus stats are saved to the global editor store.

### Derivation Flowchart

```mermaid
flowchart LR
  A[Editor Document AST]
  B[useDerivation Hook]
  C[Scene Headings Extraction]
  D[Character Cues Extraction]
  E[Statistics Calculation]
  F[Derived Scene & Character Arrays]
  G[Update editorStore with Derived Data]

  A --> B --> C
  A --> B --> D
  B --> E
  E --> F
  F --> G
```

This derivation enables downstream pipeline stages to consume structured pipeline-ready entities.

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts:1-161]()

---

## 7. L3 AI Incremental Completion: `useL3Completion`

Beyond L1 structure extraction, an L3 layer leverages AI to fill gaps such as missing props, beats, and locations.

**Key points:**

- The hook watches the script confidence score and triggers an API call to `/derive_gaps` 2 seconds after the user stops typing, when confidence is below a threshold (0.7).
- Calls are debounced to avoid excessive requests, and results are cached for 5 minutes.
- On success, AI-suggested entities are stored in `editorStore.l3Results`, with status updated accordingly.
- Failure or cancelation does not block editing.
- Provides callbacks for applying or rejecting suggested entities (connected to UI panel).
- Integrates tightly with the backend L3 processing pipeline.

### L3 Completion Flow

```mermaid
flowchart TD
  E[Tiptap Editor Edits] -->|stops typing| D(Debounce Timer 2s)
  D -->|Check confidence < threshold| C{Trigger L3 derive_gaps API?}
  C -- Yes --> B[scriptEditorApi.deriveGaps]
  B --> A[L3 AI Completion Results]
  A --> editorStore.l3Results
  A --> Update l3Status

  note right of E
    User edits script <br/>
    Confidence score tracks quality of L1 extraction
  end
```

Sources: [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:1-148]()

---

## Summary Diagram: End-to-End Editor Persistence and Derivation Pipeline

```mermaid
flowchart LR
  subgraph EditorContentSpace["Editor Content Space"]
    E[Tiptap Editor Content (JSON AST)]
    S[SceneHeadings, CharacterCues Nodes]
    W[Raw Word Count]
  end

  subgraph DerivationLayer["Derivation & AI Assistance"]
    L1[useDerivation Hook: Extract Scenes & Characters]
    L3[useL3Completion Hook: AI-incremental Gap Filling]
  end

  subgraph EditorStateStore["EditorStore State"]
    DS[derivedScenes[]]
    DC[derivedCharacters[]]
    WC[wordCount]
    CONF[confidenceScore]
    L3R[l3Results]
  end

  subgraph PersistenceAPI["Backend Persistence API (scriptEditorApi)"]
    Save[saveDocument()]
    Load[loadDocument()]
    Snapshot[createSnapshot(), listSnapshots(), restoreSnapshot()]
    SyncDeriv[syncDerivation()]
  end

  subgraph OfflineCacheLayer["Offline Cache (IndexedDB)"]
    CacheDB["IndexedDB: scriptEditorCache"]
  end

  %% Flows
  E --> S --> L1
  E --> W --> L1
  L1 --> DS & DC & WC & CONF --> EditorStateStore
  EditorStateStore -->|L3 trigger| L3 --> L3R --> EditorStateStore

  EditorStateStore --> Save --> PersistenceAPI
  PersistenceAPI --> Load --> E
  EditorStateStore --> SyncDeriv --> PersistenceAPI
  Save --> CacheDB
  CacheDB --> E

  %% Keyboard and timer triggers
  E --> AutoSave["useAutoSave: Timer & Cmd+S triggers"] --> Save
  CacheDB -- localRestore --> E

  %% View mode control
  EditorStateStore --> ViewMode["useViewMode Hook: edit, read, storyboard, focus"]

```

This diagram illustrates the interaction between the editor AST, derivation logic, editor state, backend persistence API, offline cache, and AI completion layers.

---

# Conclusion

The LumenX Script Editor integrates a tightly coupled system for persistence, offline caching, real-time structural derivation, and AI-assisted incremental data completion:

- The editor content is persistently saved and versioned via snapshots through a carefully designed API wrapper (`scriptEditorApi.ts`).
- A global `editorStore` maintains UI states and derived metadata accessible to the entire editor UI.
- Auto save mechanisms continuously persist changes with manual snapshot support.
- Offline resilience is achieved by storing editor content in IndexedDB and synchronizing once the network is restored.
- Immediate structural data extraction (L1) derives scenes and characters from the Tiptap AST for pipeline consumption.
- An L3 AI layer supplements missing elements proactively to improve completeness and script quality.
- View modes adapt the UI for editing, reading, storyboard visualization, and focus workflows.

Together these subsystems enable robust editing experiences with continuous data synchronization and intelligent enhancement.

---

### Sources

- [frontend/src/lib/scriptEditorApi.ts:1-129]()
- [frontend/src/store/editorStore.ts:1-158]()
- [frontend/src/components/modules/ScriptEditor/hooks/useAutoSave.ts:1-92]()
- [frontend/src/components/modules/ScriptEditor/hooks/useOfflineCache.ts:1-165]()
- [frontend/src/components/modules/ScriptEditor/hooks/useViewMode.ts:1-54]()
- [frontend/src/components/modules/ScriptEditor/hooks/useDerivation.ts:1-161]()
- [frontend/src/components/modules/ScriptEditor/hooks/useL3Completion.ts:1-148]()

---

# Page: Playground (Freeform Studio)

# Playground (Freeform Studio)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/modules/playground/AssetPickerModal.tsx
- frontend/src/components/modules/playground/DetailPanel.tsx
- frontend/src/components/modules/playground/GalleryView.tsx
- frontend/src/components/modules/playground/MediaInput.tsx
- frontend/src/components/modules/playground/ModeSelector.tsx
- frontend/src/components/modules/playground/ModelSelector.tsx
- frontend/src/components/modules/playground/ParameterBar.tsx
- frontend/src/components/modules/playground/PlaygroundPage.tsx
- frontend/src/components/modules/playground/PromptHistoryDrawer.tsx
- frontend/src/components/modules/playground/PromptInput.tsx
- frontend/src/components/modules/playground/PromptTemplateModal.tsx
- frontend/src/components/modules/playground/QueuePanel.tsx
- frontend/src/components/modules/playground/ResultCard.tsx
- frontend/src/components/modules/playground/ResultGallery.tsx
- frontend/src/components/modules/playground/usePlaygroundStore.ts
- frontend/src/lib/utils.ts

</details>



The Playground, also known as Freeform Studio, provides a flexible environment for users to experiment with various AI generation models (Text-to-Image, Image-to-Image, Text-to-Video, Image-to-Video, R2V, and Video-to-Video). This page details the UI components, state management, and data flow within the Playground, focusing on `PlaygroundPage` orchestration, request queuing, input controls, and result display.

## PlaygroundPage Orchestration and Request Queue

The `PlaygroundPage` component [frontend/src/components/modules/playground/PlaygroundPage.tsx:68-344]() is the central orchestrator for the Playground UI. It manages the overall state, dispatches generation requests, and handles polling for generation status updates.

### State Management with `usePlaygroundStore`

The Playground's state is managed using a Zustand store, `usePlaygroundStore` [frontend/src/components/modules/playground/usePlaygroundStore.ts](). This store holds critical information such as:
*   `mode`: The currently selected generation mode (e.g., 't2i', 'i2v').
*   `modelId`: The ID of the selected AI model.
*   `prompt`, `negativePrompt`: User-defined prompts.
*   `inputMedia`: An array of input media paths.
*   `parameters`: A dictionary of generation parameters (e.g., size, duration).
*   `batchSize`: The number of outputs to generate in a single request.
*   `history`: A list of past `PlaygroundGeneration` objects.
*   `templates`: User-saved prompt templates.
*   `queue`: A list of pending `QueuedRequest` objects.
*   `activeGenerationIds`: IDs of generations currently being processed.
*   `maxConcurrent`: The maximum number of concurrent generations allowed.

The `PlaygroundPage` subscribes to various parts of this store to render the UI and react to state changes [frontend/src/components/modules/playground/PlaygroundPage.tsx:70-89]().

### Generation Request Lifecycle

1.  **Enqueue Request**: When the user initiates a generation (e.g., by clicking a "Generate" button), the `handleGenerate` callback [frontend/src/components/modules/playground/PlaygroundPage.tsx:162-175]() is triggered. It constructs a `QueuedRequest` object based on the current UI state and adds it to the `queue` via `enqueueRequest` [frontend/src/components/modules/playground/usePlaygroundStore.ts:190-192]().
2.  **Dispatch Request**: A `useEffect` hook acts as a queue dispatcher [frontend/src/components/modules/playground/PlaygroundPage.tsx:178-229](). It monitors the `queue` and `activeCount`. If there are pending requests and the number of active generations is below `maxConcurrent`, it takes the first request from the queue, marks it as dispatching (`markDispatching` [frontend/src/components/modules/playground/usePlaygroundStore.ts:200-202]()), and sends it to the backend via `playgroundApi.generate` [frontend/src/lib/api:10-10]().
3.  **Start Polling**: Upon successful dispatch, a new `PlaygroundGeneration` is created in a "pending" state (`startGeneration` [frontend/src/components/modules/playground/usePlaygroundStore.ts:179-181]()), and `startPolling` [frontend/src/components/modules/playground/PlaygroundPage.tsx:133-158]() is called to periodically check the generation's status.
4.  **Status Updates**: The `startPolling` function uses `setInterval` to call `playgroundApi.getGenerationStatus` [frontend/src/lib/api:10-10]() and `playgroundApi.getGeneration` [frontend/src/lib/api:10-10](). It updates the `PlaygroundGeneration` in the store via `updateGeneration` [frontend/src/components/modules/playground/usePlaygroundStore.ts:184-186]() until the generation reaches a terminal state ('completed' or 'failed').
5.  **Cleanup**: When a generation is complete or fails, its polling timer is cleared [frontend/src/components/modules/playground/PlaygroundPage.tsx:147-149]().

```mermaid
graph TD
    subgraph Frontend
        PlaygroundPage[PlaygroundPage.tsx] --> usePlaygroundStore[usePlaygroundStore.ts]
        PlaygroundPage -- "handleGenerate()" --> enqueueRequest[usePlaygroundStore.enqueueRequest()]
        PlaygroundPage -- "useEffect (queue dispatcher)" --> markDispatching[usePlaygroundStore.markDispatching()]
        PlaygroundPage -- "useEffect (queue dispatcher)" --> playgroundApi.generate[playgroundApi.generate()]
        PlaygroundPage -- "startGeneration()" --> usePlaygroundStore.startGeneration[usePlaygroundStore.startGeneration()]
        PlaygroundPage -- "startPolling()" --> playgroundApi.getGenerationStatus[playgroundApi.getGenerationStatus()]
        PlaygroundPage -- "startPolling()" --> playgroundApi.getGeneration[playgroundApi.getGeneration()]
        PlaygroundPage -- "updateGeneration()" --> usePlaygroundStore.updateGeneration[usePlaygroundStore.updateGeneration()]
    end

    subgraph Backend
        playgroundApi.generate -- "POST /playground/generate" --> PlaygroundBackendService[src/apps/playground/service.py]
        playgroundApi.getGenerationStatus -- "GET /playground/generations/{id}/status" --> PlaygroundBackendService
        playgroundApi.getGeneration -- "GET /playground/generations/{id}" --> PlaygroundBackendService
    end

    style PlaygroundPage fill:#ace,stroke:#333,stroke-width:2px
    style usePlaygroundStore fill:#f9f,stroke:#333,stroke-width:2px
    style enqueueRequest fill:#f9f,stroke:#333,stroke-width:2px
    style markDispatching fill:#f9f,stroke:#333,stroke-width:2px
    style startGeneration fill:#f9f,stroke:#333,stroke-width:2px
    style updateGeneration fill:#f9f,stroke:#333,stroke-width:2px
    style playgroundApi.generate fill:#afa,stroke:#333,stroke-width:2px
    style playgroundApi.getGenerationStatus fill:#afa,stroke:#333,stroke-width:2px
    style playgroundApi.getGeneration fill:#afa,stroke:#333,stroke-width:2px
    style PlaygroundBackendService fill:#afa,stroke:#333,stroke-width:2px
```
**Playground Generation Flow**
Sources: [frontend/src/components/modules/playground/PlaygroundPage.tsx:68-344](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/lib/api:10-10]()

## ModeSelector and ModelSelector

### ModeSelector

The `ModeSelector` component [frontend/src/components/modules/playground/ModeSelector.tsx]() allows users to choose the desired generation mode (e.g., T2I, I2V). It displays a list of available modes and updates the `mode` state in `usePlaygroundStore` when a selection is made. The available modes are defined by `PlaygroundMode` in `usePlaygroundStore.ts` [frontend/src/components/modules/playground/usePlaygroundStore.ts:12-12]().

### ModelSelector

The `ModelSelector` component [frontend/src/components/modules/playground/ModelSelector.tsx]() enables users to select a specific AI model for the chosen mode.
*   It dynamically filters available models based on the currently selected `mode` using `getModelsForMode` [frontend/src/components/modules/playground/playgroundModels.ts:7-7]().
*   Models are grouped by `family` for better organization in the UI [frontend/src/components/modules/playground/ModelSelector.tsx:49-61]().
*   It updates the `modelId` state in `usePlaygroundStore` upon selection [frontend/src/components/modules/playground/ModelSelector.tsx:43-46]().
*   If the currently selected model is not available for the new mode, it automatically selects the first available model for that mode [frontend/src/components/modules/playground/ModelSelector.tsx:38-41]().

```mermaid
graph TD
    PlaygroundPage --> ModeSelector[ModeSelector.tsx]
    PlaygroundPage --> ModelSelector[ModelSelector.tsx]

    ModeSelector -- "Updates mode" --> usePlaygroundStore[usePlaygroundStore.ts]
    ModelSelector -- "Updates modelId" --> usePlaygroundStore

    usePlaygroundStore -- "mode change" --> ModelSelector
    ModelSelector -- "getModelsForMode(mode)" --> playgroundModels[playgroundModels.ts]
    ModelSelector -- "getModelDisplayInfo(modelId)" --> playgroundModels
```
**Mode and Model Selection Flow**
Sources: [frontend/src/components/modules/playground/PlaygroundPage.tsx:68-344](), [frontend/src/components/modules/playground/ModeSelector.tsx](), [frontend/src/components/modules/playground/ModelSelector.tsx](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/components/modules/playground/playgroundModels.ts:7-7]()

## MediaInput

The `MediaInput` component [frontend/src/components/modules/playground/MediaInput.tsx]() handles the selection and display of input media (images or videos) for modes that require them (e.g., I2I, I2V, R2V, V2V).
*   It dynamically adjusts its UI and accepted file types based on the current `mode` and `modelId` [frontend/src/components/modules/playground/MediaInput.tsx:189-194](). For example, R2V with Seedance model has specific configurations.
*   Users can upload local files via drag-and-drop or file input [frontend/src/components/modules/playground/MediaInput.tsx:200-201](). Uploaded files are sent to the backend via `playgroundApi.uploadMedia` [frontend/src/lib/api:10-10]() and their paths are stored in `inputMedia` in `usePlaygroundStore`.
*   Users can also select existing assets from the global asset library using `AssetPickerModal` [frontend/src/components/modules/playground/AssetPickerModal.tsx]().
*   `SingleRefPreview` [frontend/src/components/modules/playground/MediaInput.tsx:111-169]() is used to display a single input media with its dimensions and format.
*   `resolveMediaSrc` [frontend/src/components/modules/playground/MediaInput.tsx:90-97]() converts internal media paths to browser-loadable URLs, handling both local `output/...` paths (served via `/files` endpoint) and external URLs.

```mermaid
graph TD
    PlaygroundPage --> MediaInput[MediaInput.tsx]
    MediaInput -- "Reads mode, modelId, inputMedia" --> usePlaygroundStore[usePlaygroundStore.ts]
    MediaInput -- "Updates inputMedia" --> usePlaygroundStore

    MediaInput -- "Local Upload" --> playgroundApi.uploadMedia[playgroundApi.uploadMedia()]
    MediaInput -- "Asset Library Selection" --> AssetPickerModal[AssetPickerModal.tsx]
    AssetPickerModal -- "Selects asset" --> MediaInput

    MediaInput -- "Displays media" --> SingleRefPreview[SingleRefPreview]
    SingleRefPreview -- "Resolves path" --> resolveMediaSrc[resolveMediaSrc()]
    resolveMediaSrc -- "Uses API_URL" --> API_URL[API_URL (from lib/api.ts)]
```
**Media Input Flow**
Sources: [frontend/src/components/modules/playground/MediaInput.tsx:1-502](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/lib/api:10-10](), [frontend/src/components/modules/playground/AssetPickerModal.tsx]()

## PromptInput with Templates and History

The `PromptInput` component [frontend/src/components/modules/playground/PromptInput.tsx]() provides the text areas for entering positive and negative prompts.

*   It uses `textarea` elements for `prompt` and `negativePrompt` [frontend/src/components/modules/playground/PromptInput.tsx:26-31, 71-76](), updating the `usePlaygroundStore` state on change.
*   A character counter displays the current prompt length against a `MAX_LENGTH` [frontend/src/components/modules/playground/PromptInput.tsx:51-53]().
*   A toggle allows showing/hiding the negative prompt input [frontend/src/components/modules/playground/PromptInput.tsx:56-68]().

### Prompt Templates

The `PromptTemplateModal` component [frontend/src/components/modules/playground/PromptTemplateModal.tsx]() is accessed via a button in `PromptInput` [frontend/src/components/modules/playground/PromptInput.tsx:35-42]().
*   It allows users to browse, create, and apply prompt templates.
*   Templates are categorized (image, video, general) [frontend/src/components/modules/playground/PromptTemplateModal.tsx:10-14]().
*   Users can save the current prompt as a new template [frontend/src/components/modules/playground/PromptTemplateModal.tsx:183-186]() or apply an existing template, which updates the `prompt`, `negativePrompt`, `mode`, `modelId`, and `parameters` in `usePlaygroundStore` [frontend/src/components/modules/playground/usePlaygroundStore.ts:230-244]().
*   Templates are persisted via `playgroundApi.createTemplate` and `playgroundApi.deleteTemplate` [frontend/src/lib/api:10-10]().

### Prompt History

The `PromptHistoryDrawer` component [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx]() is also accessed via a button in `PromptInput` [frontend/src/components/modules/playground/PromptInput.tsx:43-50]().
*   It displays a deduplicated list of previously used prompts from the `history` in `usePlaygroundStore` [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx:88-103]().
*   Users can search through their prompt history [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx:106-110]().
*   Clicking a history item copies the prompt to the main input [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx:112-117]() and closes the drawer.
*   There's an option to save a history prompt as a new template [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx:120-127]().

```mermaid
graph TD
    PlaygroundPage --> PromptInput[PromptInput.tsx]
    PromptInput -- "Reads/Writes prompt, negativePrompt" --> usePlaygroundStore[usePlaygroundStore.ts]

    PromptInput -- "Open Template Modal" --> PromptTemplateModal[PromptTemplateModal.tsx]
    PromptTemplateModal -- "Reads/Writes templates, prompt, mode, modelId, parameters, negativePrompt" --> usePlaygroundStore
    PromptTemplateModal -- "Create/Delete Template" --> playgroundApi[playgroundApi (lib/api.ts)]

    PromptInput -- "Open History Drawer" --> PromptHistoryDrawer[PromptHistoryDrawer.tsx]
    PromptHistoryDrawer -- "Reads history, prompt" --> usePlaygroundStore
    PromptHistoryDrawer -- "Set Prompt" --> usePlaygroundStore
    PromptHistoryDrawer -- "Open Template Modal (for saving)" --> PromptTemplateModal
```
**Prompt Input, Templates, and History Flow**
Sources: [frontend/src/components/modules/playground/PromptInput.tsx:1-83](), [frontend/src/components/modules/playground/PromptTemplateModal.tsx:1-420](), [frontend/src/components/modules/playground/PromptHistoryDrawer.tsx:1-241](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/lib/api:10-10]()

## ParameterBar

The `ParameterBar` component [frontend/src/components/modules/playground/ParameterBar.tsx]() allows users to adjust various generation parameters.

*   It dynamically displays relevant parameters based on the selected `mode` and `modelId` [frontend/src/components/modules/playground/ParameterBar.tsx:200-201]().
*   It uses `getModelParams` [frontend/src/components/modules/playground/playgroundModels.ts:7-7]() to retrieve the available parameters and their options for the current model.
*   Common parameters include:
    *   **Image Size/Resolution**: Controlled by `ParamDropdown` [frontend/src/components/modules/playground/ParameterBar.tsx:35-106](), with options like "1024x1024" and formatted with aspect ratios [frontend/src/components/modules/playground/ParameterBar.tsx:109-113]().
    *   **Video Duration**: Controlled by `DurationStepper` [frontend/src/components/modules/playground/ParameterBar.tsx:163-194]().
    *   **Batch Size**: A dropdown for selecting 1, 2, or 4 outputs [frontend/src/components/modules/playground/ParameterBar.tsx:14-14]().
    *   **Seed**: An input for specifying a generation seed.
    *   **ControlNet**: A toggle for enabling/disabling ControlNet.
*   Changes to parameters are reflected in the `parameters` state of `usePlaygroundStore` [frontend/src/components/modules/playground/usePlaygroundStore.ts:158-160]().

```mermaid
graph TD
    PlaygroundPage --> ParameterBar[ParameterBar.tsx]
    ParameterBar -- "Reads mode, modelId, parameters" --> usePlaygroundStore[usePlaygroundStore.ts]
    ParameterBar -- "Updates parameters, batchSize" --> usePlaygroundStore

    ParameterBar -- "getModelParams(mode, modelId)" --> playgroundModels[playgroundModels.ts]
    ParameterBar -- "getModelDuration(mode, modelId)" --> playgroundModels

    ParameterBar -- "Image Size/Resolution" --> ParamDropdown[ParamDropdown]
    ParameterBar -- "Video Duration" --> DurationStepper[DurationStepper]
    ParameterBar -- "ControlNet" --> PillToggle[PillToggle]
```
**Parameter Bar Flow**
Sources: [frontend/src/components/modules/playground/ParameterBar.tsx:1-512](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/components/modules/playground/playgroundModels.ts:7-7]()

## ResultGallery, ResultCard, GalleryView, DetailPanel, and QueuePanel

The results of generations are displayed and managed by several interconnected components.

### ResultGallery

The `ResultGallery` component [frontend/src/components/modules/playground/ResultGallery.tsx]() is the main container for displaying generation results.
*   It fetches `history` from `usePlaygroundStore` [frontend/src/components/modules/playground/ResultGallery.tsx:43-43]().
*   It allows filtering results by media type (all, image, video) [frontend/src/components/modules/playground/ResultGallery.tsx:117-123]() and sorting them by creation time [frontend/src/components/modules/playground/ResultGallery.tsx:126-133]().
*   It can display results in either a `grid` view (individual `ResultCard`s) or a `gallery` view (`GalleryView`) [frontend/src/components/modules/playground/ResultGallery.tsx:46-46]().
*   It inserts session dividers into the history list to group generations by time [frontend/src/components/modules/playground/ResultGallery.tsx:136-163]().

### ResultCard

The `ResultCard` component [frontend/src/components/modules/playground/ResultCard.tsx]() represents a single generation output (or a pending/failed generation).
*   It displays a thumbnail/preview of the generated media, along with prompt, model, and status [frontend/src/components/modules/playground/ResultCard.tsx:126-126]().
*   For failed generations, it shows an error message and provides retry/delete options [frontend/src/components/modules/playground/ResultCard.tsx:46-123]().
*   For completed generations, it offers actions like download, save to library, use as reference, generate video (for images), and toggle featured status [frontend/src/components/modules/playground/ResultCard.tsx:142-142]().
*   `getMediaUrl` [frontend/src/components/modules/playground/ResultCard.tsx:27-30]() is used to construct the URL for displaying media.

### GalleryView

The `GalleryView` component [frontend/src/components/modules/playground/GalleryView.tsx]() provides a larger, focused view of a single generation result within the `ResultGallery`.
*   It displays the selected media (image or video) prominently [frontend/src/components/modules/playground/GalleryView.tsx:110-128]().
*   It includes navigation controls to move between generations [frontend/src/components/modules/playground/GalleryView.tsx:57-64]().
*   It shows basic information about the current generation (prompt, model, parameters) [frontend/src/components/modules/playground/GalleryView.tsx:159-177]().
*   Clicking on the media or info bar opens the `DetailPanel` [frontend/src/components/modules/playground/GalleryView.tsx:85-89]().

### DetailPanel

The `DetailPanel` component [frontend/src/components/modules/playground/DetailPanel.tsx]() provides a comprehensive view of a single `PlaygroundGeneration` and its outputs.
*   It's a modal/drawer that appears over the main content [frontend/src/components/modules/playground/DetailPanel.tsx:68-456]().
*   It displays the generated media, full prompt, negative prompt, model details, and all parameters [frontend/src/components/modules/playground/DetailPanel.tsx:181-200]().
*   Actions include download, copy prompt, save to library, use as reference, generate video, retry, and delete [frontend/src/components/modules/playground/DetailPanel.tsx:132-179]().
*   It allows navigation to previous/next generations within the current filtered list [frontend/src/components/modules/playground/DetailPanel.tsx:104-110]().

### QueuePanel

The `QueuePanel` component [frontend/src/components/modules/playground/QueuePanel.tsx]() displays the current state of the generation queue.
*   It shows pending requests and active generations, along with their status [frontend/src/components/modules/playground/QueuePanel.tsx:1-1]().
*   It provides an overview of the `queue` and `activeGenerationIds` from `usePlaygroundStore`.

```mermaid
graph TD
    PlaygroundPage --> ResultGallery[ResultGallery.tsx]
    ResultGallery -- "Reads history, activeGenerationIds, queue" --> usePlaygroundStore[usePlaygroundStore.ts]

    ResultGallery -- "Grid View" --> ResultCard[ResultCard.tsx]
    ResultCard -- "Displays generation output"
    ResultCard -- "Actions (Download, Save, Retry, Delete)" --> playgroundApi[playgroundApi (lib/api.ts)]
    ResultCard -- "Use as Reference" --> usePlaygroundStore.useResultAsReference[usePlaygroundStore.useResultAsReference()]
    ResultCard -- "Toggle Featured" --> usePlaygroundStore.toggleFeatured[usePlaygroundStore.toggleFeatured()]
    ResultCard -- "Open Detail" --> DetailPanel[DetailPanel.tsx]

    ResultGallery -- "Gallery View" --> GalleryView[GalleryView.tsx]
    GalleryView -- "Displays selected generation"
    GalleryView -- "Open Detail" --> DetailPanel

    DetailPanel -- "Displays full generation details"
    DetailPanel -- "Actions (Download, Save, Retry, Delete)" --> playgroundApi
    DetailPanel -- "Use as Reference" --> usePlaygroundStore.useResultAsReference
    DetailPanel -- "Toggle Featured" --> usePlaygroundStore.toggleFeatured
    DetailPanel -- "Navigation"

    PlaygroundPage --> QueuePanel[QueuePanel.tsx]
    QueuePanel -- "Reads queue, activeGenerationIds, maxConcurrent" --> usePlaygroundStore
```
**Result Display and Management Flow**
Sources: [frontend/src/components/modules/playground/ResultGallery.tsx:1-348](), [frontend/src/components/modules/playground/ResultCard.tsx:1-383](), [frontend/src/components/modules/playground/GalleryView.tsx:1-235](), [frontend/src/components/modules/playground/DetailPanel.tsx:1-456](), [frontend/src/components/modules/playground/QueuePanel.tsx:1-1](), [frontend/src/components/modules/playground/usePlaygroundStore.ts](), [frontend/src/lib/api:10-10]()

## `usePlaygroundStore` State Model

The `usePlaygroundStore` [frontend/src/components/modules/playground/usePlaygroundStore.ts]() is a Zustand store that centralizes the state for the Playground.

### State Structure

```typescript
interface PlaygroundState {
  // Current input state
  mode: PlaygroundMode;
  modelId: string;
  prompt: string;
  negativePrompt: string;
  inputMedia: string[]; // Array of media paths (local or URL)
  parameters: Record<string, any>; // Dynamic parameters
  batchSize: number;

  // History and Templates
  history: PlaygroundGeneration[];
  templates: PlaygroundTemplate[];
  featuredByGen: Record<string, string | undefined>; // generationId -> outputId

  // UI state
  showHistoryDrawer: boolean;
  showTemplateModal: boolean;

  // Generation queue
  queue: QueuedRequest[];
  activeGenerationIds: string[];
  maxConcurrent: number; // Max concurrent generations

  // Actions
  setMode: (mode: PlaygroundMode) => void;
  setModelId: (modelId: string) => void;
  setPrompt: (prompt: string) => void;
  setNegativePrompt: (negativePrompt: string) => void;
  setInputMedia: (inputMedia: string[]) => void;
  addInputMedia: (mediaPath: string) => void;
  removeInputMedia: (mediaPath: string) => void;
  setParameters: (parameters: Record<string, any>) => void;
  setParameter: (key: string, value: any) => void;
  setBatchSize: (batchSize: number) => void;

  setHistory: (history: PlaygroundGeneration[]) => void;
  startGeneration: (generation: PlaygroundGeneration) => void;
  updateGeneration: (generation: PlaygroundGeneration) => void;
  removeGeneration: (id: string) => void;
  clearHistory: () => void;

  setTemplates: (templates: PlaygroundTemplate[]) => void;
  addTemplate: (template: PlaygroundTemplate) => void;
  removeTemplate: (id: string) => void;
  toggleTemplateFavorite: (id: string) => void;
  isTemplateFavorited: (id: string) => boolean;
  applyTemplate: (template: PlaygroundTemplate) => void;

  setShowHistoryDrawer: (show: boolean) => void;
  setShowTemplateModal: (show: boolean) => void;

  enqueueRequest: (request: QueuedRequest) => void;
  markDispatching: (requestId: string, generationId: string) => void;
  removeFromQueue: (requestId: string) => void;

  useResultAsReference: (mediaPath: string, mediaType: 'image' | 'video', targetMode?: PlaygroundMode) => void;
  toggleFeatured: (generationId: string, outputId: string) => void;
}

interface PlaygroundGeneration {
  id: string;
  mode: PlaygroundMode;
  model_id: string;
  prompt: string;
  negative_prompt?: string;
  input_media: string[];
  parameters: Record<string, any>;
  batch_size: number;
  outputs: PlaygroundOutput[];
  status: 'pending' | 'processing' | 'completed' | 'failed';
  error?: string;
  created_at: string;
}

interface PlaygroundOutput {
  id: string;
  media_path: string;
  media_type: 'image' | 'video';
  thumbnail_path?: string;
  saved_to_library: boolean;
}

interface PlaygroundTemplate {
  id: string;
  name: string;
  category: string;
  prompt: string;
  negative_prompt?: string;
  default_mode?: PlaygroundMode;
  default_model_id?: string;
  default_parameters?: Record<string, any>;
  created_at: string;
  updated_at: string;
}

interface QueuedRequest {
  id: string; // Client-side ID for queue management
  mode: PlaygroundMode;
  modelId: string;
  prompt: string;
  negativePrompt?: string;
  inputMedia: string[];
  parameters: Record<string, any>;
  batchSize: number;
}
```

### Key Actions and Their Effects

*   **`setMode`, `setModelId`, `setPrompt`, `setNegativePrompt`, `setInputMedia`, `setParameters`, `setBatchSize`**: Directly update the input state for the next generation.
*   **`setHistory`**: Replaces the entire generation history. Used on initial load [frontend/src/components/modules/playground/PlaygroundPage.tsx:95-98]().
*   **`startGeneration`**: Adds a new generation to the `history` in a 'pending' or 'processing' state and adds its ID to `activeGenerationIds` [frontend/src/components/modules/playground/usePlaygroundStore.ts:179-181]().
*   **`updateGeneration`**: Finds and updates an existing generation in `history`. Used during polling [frontend/src/components/modules/playground/PlaygroundPage.tsx:144-144](). If the generation is completed or failed, it's removed from `activeGenerationIds`.
*   **`removeGeneration`**: Deletes a generation from `history` [frontend/src/components/modules/playground/usePlaygroundStore.ts:187-189]().
*   **`enqueueRequest`**: Adds a new request to the `queue` [frontend/src/components/modules/playground/usePlaygroundStore.ts:190-192]().
*   **`markDispatching`**: Moves a request from `queue` to `activeGenerationIds` when it's sent to the backend [frontend/src/components/modules/playground/usePlaygroundStore.ts:200-202]().
*   **`removeFromQueue`**: Removes a request from the `queue` (e.g., after it's dispatched or cancelled) [frontend/src/components/modules/playground/usePlaygroundStore.ts:203-205]().
*   **`applyTemplate`**: Updates the current input state (`prompt`, `negativePrompt`, `mode`, `modelId`, `parameters`) based on the selected template [frontend/src/components/modules/playground/usePlaygroundStore.ts:230-244]().
*   **`useResultAsReference`**: Sets the `inputMedia` and potentially `mode` based on a selected output from a previous generation [frontend/src/components/modules/playground/usePlaygroundStore.ts:246-255]().
*   **`toggleFeatured`**: Marks an output as "featured" within its generation, used for display in the gallery [frontend/src/components/modules/playground/usePlaygroundStore.ts:257-266]().

Sources: [frontend/src/components/modules/playground/usePlaygroundStore.ts]()

---

# Page: Series, Projects and Asset Library

# Series, Projects and Asset Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/public/assets/styles/japanese_anime__fashion_battle_anime__man__portrait.png
- frontend/src/app/globals.css
- frontend/src/app/page.tsx
- frontend/src/components/common/AssetCard.tsx
- frontend/src/components/common/ModelSettingsModal.tsx
- frontend/src/components/layout/EpisodeMiniList.tsx
- frontend/src/components/library/AssetInspector.tsx
- frontend/src/components/library/AssetLibraryPage.tsx
- frontend/src/components/library/NewLibraryAssetDialog.tsx
- frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts
- frontend/src/components/project/ProjectCard.tsx
- frontend/src/components/project/ProjectSettings.tsx
- frontend/src/components/series/ImportAssetsDialog.tsx
- frontend/src/components/series/ImportFileDialog.tsx
- frontend/src/components/series/SeriesDetailPage.tsx
- frontend/src/components/series/SeriesModelSettingsModal.tsx
- frontend/src/components/series/__tests__/ImportFileDialog.spec.tsx
- frontend/src/components/series/__tests__/SeriesDetailPage.spec.tsx
- frontend/src/components/settings/SettingsPage.tsx
- frontend/src/lib/characterImage.ts
- frontend/vitest.setup.ts

</details>



This page documents the frontend components responsible for managing series, projects (episodes within a series or standalone), and the global asset library. These components provide the user interface for organizing content, configuring generation settings at different scopes, and managing reusable assets.

## Series-Level UI

Series-level UI components are primarily found under `frontend/src/components/series/` and manage the overall series structure, art direction, model settings, and asset import.

### `SeriesDetailPage`

The `SeriesDetailPage` component orchestrates the display and management of a specific series. It is dynamically imported and rendered when the URL hash matches `#/series/:seriesId` or `#/series/:seriesId/episode/:episodeId` [frontend/src/app/page.tsx:25]().

**Key Responsibilities:**
- Fetches and displays series details, including its episodes, characters, scenes, and props.
- Manages the state for various modals and panels related to series configuration.
- Provides navigation to individual episodes or the script editor.
- Handles actions like creating new episodes, importing assets, and updating series settings.

**State and Data Flow:**
- On mount, it fetches the series data using `api.getSeries(seriesId)` [frontend/src/components/series/SeriesDetailPage.tsx:50-57]().
- It maintains local state for `activeTab` (e.g., "episodes", "characters", "scenes", "props") to switch between different views within the series detail page [frontend/src/components/series/SeriesDetailPage.tsx:39]().
- It uses `useProjectStore` to manage the `currentProject` when an episode is selected, allowing other components to access episode-specific data [frontend/src/components/series/SeriesDetailPage.tsx:100-102]().

**Sub-components:**
- `EpisodeMiniList`: Displays a list of episodes within the series [frontend/src/components/layout/EpisodeMiniList.tsx]().
- `SeriesArtDirectionPanel`: Configures art direction for the series.
- `SeriesModelSettingsModal`: Configures model settings for the series.
- `SeriesPromptConfigModal`: Configures prompt templates for the series.
- `ImportAssetsDialog`: Allows importing assets from other series.
- `ImportFileDialog`: Allows importing script files.

Sources:
- [frontend/src/app/page.tsx:25]()
- [frontend/src/components/series/SeriesDetailPage.tsx:39]()
- [frontend/src/components/series/SeriesDetailPage.tsx:50-57]()
- [frontend/src/components/layout/EpisodeMiniList.tsx]()

### `SeriesArtDirectionPanel`

This component allows users to define the art direction for an entire series. It includes fields for style preset, positive prompt, and negative prompt.

**Key Features:**
- **Style Presets:** Offers a selection of predefined visual styles (e.g., "realistic", "cartoon", "anime") [frontend/src/components/series/SeriesArtDirectionPanel.tsx:15-24]().
- **Prompt Inputs:** Provides text areas for `stylePrompt` (positive) and `negativePrompt` to guide AI generation [frontend/src/components/series/SeriesArtDirectionPanel.tsx:100-119]().
- **Live Preview:** Shows a combined preview of the art direction string that will be used by generators [frontend/src/components/series/SeriesArtDirectionPanel.tsx:121-127]().
- **Saving:** Calls `api.updateSeriesArtDirection` to persist changes to the backend [frontend/src/components/series/SeriesArtDirectionPanel.tsx:50-64]().

Sources:
- [frontend/src/components/series/SeriesArtDirectionPanel.tsx:15-24]()
- [frontend/src/components/series/SeriesArtDirectionPanel.tsx:50-64]()
- [frontend/src/components/series/SeriesArtDirectionPanel.tsx:100-119]()
- [frontend/src/components/series/SeriesArtDirectionPanel.tsx:121-127]()

### `SeriesModelSettingsModal`

This modal allows configuring AI model settings and aspect ratios specifically for a series. These settings override global defaults and project-level settings.

**Key Features:**
- **Model Selection:** Users can choose specific models for T2I (Text-to-Image), I2I (Image-to-Image), and I2V (Image-to-Video) generation within the series [frontend/src/components/series/SeriesModelSettingsModal.tsx:139-154]().
- **Aspect Ratio Configuration:** Defines default aspect ratios for characters, scenes, props, and storyboards [frontend/src/components/series/SeriesModelSettingsModal.tsx:158-187]().
- **Loading/Saving:** Fetches existing series model settings via `api.getSeriesModelSettings` and saves updates via `api.updateSeriesModelSettings` [frontend/src/components/series/SeriesModelSettingsModal.tsx:40-72]().

Sources:
- [frontend/src/components/series/SeriesModelSettingsModal.tsx:40-72]()
- [frontend/src/components/series/SeriesModelSettingsModal.tsx:139-154]()
- [frontend/src/components/series/SeriesModelSettingsModal.tsx:158-187]()

### `SeriesPromptConfigModal`

This modal provides an interface to customize the prompt templates used for various AI generation tasks at the series level.

**Key Features:**
- **Customizable Prompts:** Allows editing prompt templates for tasks like `storyboard_polish`, `video_polish`, `r2v_polish`, `entity_extraction`, `style_analysis`, and `storyboard_extraction` [frontend/src/components/series/SeriesPromptConfigModal.tsx:114-143]().
- **Loading/Saving:** Retrieves current prompt configurations using `api.getSeriesPromptConfig` and updates them with `api.updateSeriesPromptConfig` [frontend/src/components/series/SeriesPromptConfigModal.tsx:39-70]().
- **Reset to Default:** Provides an option to revert all prompt settings to their system defaults [frontend/src/components/series/SeriesPromptConfigModal.tsx:150-157]().

Sources:
- [frontend/src/components/series/SeriesPromptConfigModal.tsx:39-70]()
- [frontend/src/components/series/SeriesPromptConfigModal.tsx:114-143]()
- [frontend/src/components/series/SeriesPromptConfigModal.tsx:150-157]()

### `ImportAssetsDialog`

This dialog facilitates importing characters, scenes, and props from one series into another.

**Workflow:**
1. **Select Source Series:** Users choose a source series from a list of available series [frontend/src/components/series/ImportAssetsDialog.tsx:71-75]().
2. **Select Assets:** After selecting a source, the dialog displays assets (characters, scenes, props) from that series, categorized by type. Users can select individual assets or all assets within a category [frontend/src/components/series/ImportAssetsDialog.tsx:98-143]().
3. **Import:** The selected assets are then imported into the current series via `api.importSeriesAssets` [frontend/src/components/series/ImportAssetsDialog.tsx:146-157]().

**Asset Representation:**
- Assets are represented by `SelectableAsset` interface, which includes `id`, `name`, `description`, `imageUrl`, and `type` [frontend/src/components/series/ImportAssetsDialog.tsx:20-26]().
- `getAssetImageUrl` helper function resolves the appropriate image URL for characters, scenes, and props [frontend/src/components/series/ImportAssetsDialog.tsx:28-46]().

Sources:
- [frontend/src/components/series/ImportAssetsDialog.tsx:20-26]()
- [frontend/src/components/series/ImportAssetsDialog.tsx:28-46]()
- [frontend/src/components/series/ImportAssetsDialog.tsx:71-75]()
- [frontend/src/components/series/ImportAssetsDialog.tsx:98-143]()
- [frontend/src/components/series/ImportAssetsDialog.tsx:146-157]()

### `ImportFileDialog`

This dialog allows users to import script files (e.g., `.txt`, `.md`, `.json`) into a series.

**Key Features:**
- **File Upload:** Supports uploading local files [frontend/src/components/series/ImportFileDialog.tsx:100-101]().
- **URL Import:** Allows importing scripts from a URL [frontend/src/components/series/ImportFileDialog.tsx:102-103]().
- **Content Preview:** Displays a preview of the imported script content [frontend/src/components/series/ImportFileDialog.tsx:104-105]().
- **Heuristic Analysis:** Utilizes `usePasteHandler` to analyze the script content and suggest formatting (e.g., scene headings, dialogue) [frontend/src/components/series/ImportFileDialog.tsx:106-107](). This leverages the `HEURISTIC_RULES` defined in `frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts` to identify screenplay elements.
- **Import Action:** Calls `api.importScriptToSeries` to add the script to the series [frontend/src/components/series/ImportFileDialog.tsx:110-121]().

Sources:
- [frontend/src/components/series/ImportFileDialog.tsx:100-101]()
- [frontend/src/components/series/ImportFileDialog.tsx:102-103]()
- [frontend/src/components/series/ImportFileDialog.tsx:104-105]()
- [frontend/src/components/series/ImportFileDialog.tsx:106-107]()
- [frontend/src/components/series/ImportFileDialog.tsx:110-121]()
- [frontend/src/components/modules/ScriptEditor/hooks/usePasteHandler.ts:37-83]()

### `EpisodeMiniList`

This component displays a compact list of episodes within a series, typically used in the series detail page sidebar.

**Key Features:**
- **Episode Listing:** Shows episode titles and provides links to navigate to individual episodes [frontend/src/components/layout/EpisodeMiniList.tsx:40-50]().
- **Active Episode Highlight:** Highlights the currently selected episode [frontend/src/components/layout/EpisodeMiniList.tsx:43]().
- **Create New Episode:** Includes a button to create a new episode within the series [frontend/src/components/layout/EpisodeMiniList.tsx:53-60]().

Sources:
- [frontend/src/components/layout/EpisodeMiniList.tsx:40-50]()
- [frontend/src/components/layout/EpisodeMiniList.tsx:43]()
- [frontend/src/components/layout/EpisodeMiniList.tsx:53-60]()

## Project Home

The project home screen (`frontend/src/app/page.tsx`) serves as the entry point for managing projects and series. It displays a grid of `ProjectCard` components and provides dialogs for creating new projects or series.

### `ProjectCard`

`ProjectCard` is a reusable component that displays a project or episode in a card format.

**Key Features:**
- **Project Information:** Shows the project title, creation date, and a derived status (e.g., "completed", "processing", "pending") [frontend/src/components/project/ProjectCard.tsx:124-128]().
- **Cover Image:** Displays a cover image derived from the project's frames or scenes [frontend/src/components/project/ProjectCard.tsx:22-43]().
- **Actions:** Provides options to open the project, toggle its starred status, and delete it [frontend/src/components/project/ProjectCard.tsx:108-121]().
- **Starred Status:** Projects can be "starred" (featured) by the user, indicated by a visual highlight [frontend/src/components/project/ProjectCard.tsx:90-105]().

Sources:
- [frontend/src/components/project/ProjectCard.tsx:22-43]()
- [frontend/src/components/project/ProjectCard.tsx:90-105]()
- [frontend/src/components/project/ProjectCard.tsx:108-121]()
- [frontend/src/components/project/ProjectCard.tsx:124-128]()

### `CreateProjectDialog`

This modal allows users to create a new standalone project.

**Key Features:**
- **Title and Description:** Users provide a title and optional description for the new project [frontend/src/app/page.tsx:145-153]().
- **Workflow Mode:** Selects between "R2V" (Rhythm-to-Video) and "I2V Legacy" (Image-to-Video) workflow modes [frontend/src/app/page.tsx:156-161]().
- **Content Mode:** Specifies if the project is "scripted" or "freeform" [frontend/src/app/page.tsx:38]().
- **Generation Mode:** Sets the default generation mode for shots (R2V or I2V) [frontend/src/app/page.tsx:39]().
- **Creation:** Calls `api.createProject` to create the project and then navigates to its detail page [frontend/src/app/page.tsx:102-116]().

Sources:
- [frontend/src/app/page.tsx:38]()
- [frontend/src/app/page.tsx:39]()
- [frontend/src/app/page.tsx:102-116]()
- [frontend/src/app/page.tsx:145-153]()
- [frontend/src/app/page.tsx:156-161]()

### `CreateSeriesDialog`

This modal is used to create a new series. It is defined directly within `frontend/src/app/page.tsx`.

**Key Features:**
- **Title and Description:** Users input a title and optional description for the new series [frontend/src/app/page.tsx:145-153]().
- **Workflow Mode:** Allows selection of "R2V" or "I2V Legacy" workflow [frontend/src/app/page.tsx:156-161]().
- **Content Mode:** Defines if the series will be "scripted" or "freeform" [frontend/src/app/page.tsx:38]().
- **Default Generation Mode:** Sets the default generation mode for shots within the series [frontend/src/app/page.tsx:39]().
- **Creation:** Calls `api.createSeriesV2` to create the series and then navigates to its detail page [frontend/src/app/page.tsx:102-116]().

Sources:
- [frontend/src/app/page.tsx:38]()
- [frontend/src/app/page.tsx:39]()
- [frontend/src/app/page.tsx:102-116]()
- [frontend/src/app/page.tsx:145-153]()
- [frontend/src/app/page.tsx:156-161]()

### `ProjectSettings`

This modal, distinct from `SeriesModelSettingsModal`, configures visual style settings for a standalone project.

**Key Features:**
- **Style Presets:** Offers a selection of predefined visual styles (e.g., "realistic", "cartoon", "anime") [frontend/src/components/project/ProjectSettings.tsx:15-24]().
- **Prompt Inputs:** Provides text areas for `stylePrompt` (positive) and `negativePrompt` to guide AI generation [frontend/src/components/project/ProjectSettings.tsx:100-119]().
- **Live Preview:** Shows a combined preview of the art direction string that will be used by generators [frontend/src/components/project/ProjectSettings.tsx:121-127]().
- **Saving:** Calls `api.updateProjectStyle` to persist changes to the backend [frontend/src/components/project/ProjectSettings.tsx:50-64]().

Sources:
- [frontend/src/components/project/ProjectSettings.tsx:15-24]()
- [frontend/src/components/project/ProjectSettings.tsx:50-64]()
- [frontend/src/components/project/ProjectSettings.tsx:100-119]()
- [frontend/src/components/project/ProjectSettings.tsx:121-127]()

## Global Asset Library

The `AssetLibraryPage` provides a centralized place to manage reusable characters, scenes, and props across all projects and series.

### `AssetLibraryPage`

This component displays and manages all global, series-specific, and project-specific assets. It is dynamically imported and rendered when the URL hash matches `#/library` [frontend/src/app/page.tsx:28]().

**Key Features:**
- **Asset Aggregation:** Gathers assets from all series, standalone projects, and a global pool [frontend/src/components/library/AssetLibraryPage.tsx:108-162]().
- **Filtering and Sorting:** Allows filtering assets by type ("characters", "scenes", "props", "all"), searching by name, and sorting by "default", "name", "recent", or "usage" [frontend/src/components/library/AssetLibraryPage.tsx:92-95]().
- **View Modes:** Supports viewing assets grouped "by type" or "by source" [frontend/src/components/library/AssetLibraryPage.tsx:96]().
- **Asset Inspector:** When an asset is selected, `AssetInspector` is displayed to show details and actions for that asset [frontend/src/components/library/AssetLibraryPage.tsx:98]().
- **New Asset Creation:** Provides a dialog (`NewLibraryAssetDialog`) to create new global assets [frontend/src/components/library/AssetLibraryPage.tsx:99]().

**Asset Data Resolution:**
- `getImageUrl`: Helper function to get the primary image URL for a character, scene, or prop [frontend/src/components/library/AssetLibraryPage.tsx:48-56]().
- `variantCount`: Returns the number of variants available for an asset [frontend/src/components/library/AssetLibraryPage.tsx:58-61]().
- `recencyOf`: Calculates a recency score for sorting assets by their latest image update [frontend/src/components/library/AssetLibraryPage.tsx:64-85]().

Sources:
- [frontend/src/app/page.tsx:28]()
- [frontend/src/components/library/AssetLibraryPage.tsx:48-56]()
- [frontend/src/components/library/AssetLibraryPage.tsx:58-61]()
- [frontend/src/components/library/AssetLibraryPage.tsx:64-85]()
- [frontend/src/components/library/AssetLibraryPage.tsx:92-95]()
- [frontend/src/components/library/AssetLibraryPage.tsx:96]()
- [frontend/src/components/library/AssetLibraryPage.tsx:98]()
- [frontend/src/components/library/AssetLibraryPage.tsx:99]()
- [frontend/src/components/library/AssetLibraryPage.tsx:108-162]()

### `AssetInspector`

This component displays detailed information and actions for a selected asset in the `AssetLibraryPage`.

**Key Features:**
- **Hero Image and Variants:** Shows the primary image of the asset and a strip of its variants. Users can select different variants to view [frontend/src/components/library/AssetInspector.tsx:112-113]().
- **Metadata Display:** Presents metadata such as asset type, source, variant count, and creation time. It is designed to dynamically display additional fields like SEED, MODEL, and SIZE if they become available in the backend data model [frontend/src/components/library/AssetInspector.tsx:167-179]().
- **Prompt Display:** Shows the prompt used to generate the active variant [frontend/src/components/library/AssetInspector.tsx:165-166]().
- **Actions:**
    - **Download:** Allows downloading the active variant image [frontend/src/components/library/AssetInspector.tsx:181-190]().
    - **Toggle Star:** Marks/unmarks the asset as starred [frontend/src/components/library/AssetInspector.tsx:200-207]().
    - **Generate More Variants:** For project-level assets, this action triggers the generation of additional variants via `api.generateAssetVariants` [frontend/src/components/library/AssetInspector.tsx:210-249](). This feature is disabled for series or global assets as they lack a direct generation endpoint.
    - **Promote to Global Library:** For project or series assets, this action moves the asset to the global library via `api.promoteAssetToLibrary` [frontend/src/components/library/AssetInspector.tsx:251-264]().

**Helper Functions:**
- `primaryImageAsset`: Normalizes character image assets (from `reference_sheet` or `full_body_asset`) into a standard `ImageAsset` structure [frontend/src/components/library/AssetInspector.tsx:41-44]().
- `fallbackUrl`: Provides a fallback image URL if no variants are available [frontend/src/components/library/AssetInspector.tsx:46-51]().
- `downloadExt`: Determines the file extension for downloads based on URL or content type [frontend/src/components/library/AssetInspector.tsx:64-75]().

Sources:
- [frontend/src/components/library/AssetInspector.tsx:41-44]()
- [frontend/src/components/library/AssetInspector.tsx:46-51]()
- [frontend/src/components/library/AssetInspector.tsx:64-75]()
- [frontend/src/components/library/AssetInspector.tsx:112-113]()
- [frontend/src/components/library/AssetInspector.tsx:165-166]()
- [frontend/src/components/library/AssetInspector.tsx:167-179]()
- [frontend/src/components/library/AssetInspector.tsx:181-190]()
- [frontend/src/components/library/AssetInspector.tsx:200-207]()
- [frontend/src/components/library/AssetInspector.tsx:210-249]()
- [frontend/src/components/library/AssetInspector.tsx:251-264]()

### `NewLibraryAssetDialog`

This dialog allows users to create new assets directly in the global asset library.

**Key Features:**
- **Asset Type Selection:** Users choose the type of asset to create: "characters", "scenes", or "props" [frontend/src/components/library/NewLibraryAssetDialog.tsx:141-169]().
- **Name and Description:** Input fields for the asset's name and an optional description [frontend/src/components/library/NewLibraryAssetDialog.tsx:173-191]().
- **Image Upload/URL:** Users can upload a local image file or provide an image URL for the asset [frontend/src/components/library/NewLibraryAssetDialog.tsx:195-220]().
    - Local file uploads are handled by `api.uploadLibraryImage` [frontend/src/components/library/NewLibraryAssetDialog.tsx:63-78]().
- **Creation:** Calls `api.createLibraryAsset` to add the new asset to the global library [frontend/src/components/library/NewLibraryAssetDialog.tsx:91-96]().

Sources:
- [frontend/src/components/library/NewLibraryAssetDialog.tsx:63-78]()
- [frontend/src/components/library/NewLibraryAssetDialog.tsx:91-96]()
- [frontend/src/components/library/NewLibraryAssetDialog.tsx:141-169]()
- [frontend/src/components/library/NewLibraryAssetDialog.tsx:173-191]()
- [frontend/src/components/library/NewLibraryAssetDialog.tsx:195-220]()

## Component Relationship Diagram

**Series, Projects, and Asset Library UI Flow**

```mermaid
graph TD
    A[frontend/src/app/page.tsx] --> B{Hash-based Routing}
    B -- "#/series/:seriesId" --> C[SeriesDetailPage]
    B -- "#/series/:seriesId/episode/:episodeId" --> C
    B -- "#/project/:projectId" --> D[ProjectClient]
    B -- "#/library" --> E[AssetLibraryPage]
    B -- "Default (no hash)" --> F[Project Grid (ProjectCard)]

    C --> C1[EpisodeMiniList]
    C --> C2[SeriesArtDirectionPanel]
    C --> C3[SeriesModelSettingsModal]
    C --> C4[SeriesPromptConfigModal]
    C --> C5[ImportAssetsDialog]
    C --> C6[ImportFileDialog]
    C --> C7[CreateProjectDialog (for new episode)]

    F --> F1[ProjectCard]
    F --> F2[CreateProjectDialog (for new standalone project)]
    F --> F3[CreateSeriesDialog]
    F --> F4[ProjectSettings]

    E --> E1[AssetInspector]
    E --> E2[NewLibraryAssetDialog]

    C5 -- "Imports assets from other series" --> C
    C6 -- "Imports script to series" --> C
    E1 -- "Promote to Global Library" --> E
    E1 -- "Generate More Variants" --> E
    E2 -- "Creates new global asset" --> E

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
```

Sources:
- [frontend/src/app/page.tsx:1-31]()
- [frontend/src/components/series/SeriesDetailPage.tsx]()
- [frontend/src/components/layout/EpisodeMiniList.tsx]()
- [frontend/src/components/series/SeriesArtDirectionPanel.tsx]()
- [frontend/src/components/series/SeriesModelSettingsModal.tsx]()
- [frontend/src/components/series/SeriesPromptConfigModal.tsx]()
- [frontend/src/components/series/ImportAssetsDialog.tsx]()
- [frontend/src/components/series/ImportFileDialog.tsx]()
- [frontend/src/components/project/ProjectCard.tsx]()
- [frontend/src/components/project/CreateProjectDialog.tsx]()
- [frontend/src/app/page.tsx:33-161]() (for `CreateSeriesDialog`)
- [frontend/src/components/project/ProjectSettings.tsx]()
- [frontend/src/components/library/AssetLibraryPage.tsx]()
- [frontend/src/components/library/AssetInspector.tsx]()
- [frontend/src/components/library/NewLibraryAssetDialog.tsx]()

## Data Flow: Series and Project Management

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Next.js Frontend"
    participant API as "FastAPI Backend"
    participant DB as "Database"

    User->>Frontend: Navigates to Home Page
    Frontend->>API: GET /api/projects, GET /api/series
    API->>DB: Query projects and series
    DB-->>API: Project[], Series[]
    API-->>Frontend: Project[], Series[]
    Frontend->>User: Displays Project Grid and Series List

    User->>Frontend: Clicks "Create Series"
    Frontend->>Frontend: Opens CreateSeriesDialog
    User->>Frontend: Enters details, clicks "Create"
    Frontend->>API: POST /api/series (createSeriesV2)
    API->>DB: Insert new series
    DB-->>API: New Series Object
    API-->>Frontend: New Series Object
    Frontend->>User: Navigates to SeriesDetailPage (#/series/:id)

    User->>Frontend: Clicks on a Series Card
    Frontend->>User: Navigates to SeriesDetailPage (#/series/:id)
    Frontend->>API: GET /api/series/:id
    API->>DB: Query series details
    DB-->>API: Series Object (with episodes, assets)
    API-->>Frontend: Series Object
    Frontend->>User: Displays Series Details

    User->>Frontend: Opens SeriesModelSettingsModal
    Frontend->>API: GET /api/series/:id/model_settings
    API->>DB: Query model settings
    DB-->>API: ModelSettings
    API-->>Frontend: ModelSettings
    User->>Frontend: Modifies settings, clicks "Save"
    Frontend->>API: PUT /api/series/:id/model_settings
    API->>DB: Update model settings
    DB-->>API: Success
    API-->>Frontend: Success

    User->>Frontend: Clicks "Import Assets" in SeriesDetailPage
    Frontend->>Frontend: Opens ImportAssetsDialog
    Frontend->>API: GET /api/series (for source selection)
    API-->>Frontend: Series[]
    User->>Frontend: Selects source series and assets
    Frontend->>API: POST /api/series/:targetId/import_assets (importSeriesAssets)
    API->>DB: Copy assets
    DB-->>API: Success
    API-->>Frontend: Success

    User->>Frontend: Navigates to AssetLibraryPage (#/library)
    Frontend->>API: GET /api/library/assets, GET /api/projects, GET /api/series
    API->>DB: Query global, project, series assets
    DB-->>API: Aggregated Assets
    API-->>Frontend: Aggregated Assets
    Frontend->>User: Displays AssetLibraryPage

    User->>Frontend: Selects an asset in AssetLibraryPage
    Frontend->>Frontend: Displays AssetInspector
    User->>Frontend: Clicks "Generate More Variants" (for project asset)
    Frontend->>API: POST /api/projects/:projectId/assets/:assetId/generate_variants
    API->>Backend: Start generation task
    Backend-->>API: Task ID
    API-->>Frontend: Task ID
    Frontend->>API: Poll /api/tasks/:taskId
    API->>Backend: Check task status
    Backend-->>API: Task Status (e.g., "completed" with new variants)
    API-->>Frontend: New Variants
    Frontend->>User: Updates AssetInspector with new variants
```

Sources:
- [frontend/src/app/page.tsx:1-161]()
- [frontend/src/components/series/SeriesDetailPage.tsx:1-150]()
- [frontend/src/components/series/SeriesModelSettingsModal.tsx:1-81]()
- [frontend/src/components/series/ImportAssetsDialog.tsx:1-157]()
- [frontend/src/components/library/AssetLibraryPage.tsx:1-169]()
- [frontend/src/components/library/AssetInspector.tsx:1-264]()
- [src/apps/comic_gen/api.py]() (Backend API endpoints)
- [src/apps/comic_gen/services/project.py]() (Backend project/series logic)
- [src/apps/comic_gen/services/assets.py]() (Backend asset generation/management)

---

# Page: Settings, Configuration UI and i18n

# Settings, Configuration UI and i18n

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/messages/en.json
- frontend/messages/zh.json
- frontend/scripts/check-playground-colors.mjs
- frontend/src/__tests__/i18n.test.ts
- frontend/src/__tests__/settings-store.test.ts
- frontend/src/components/EnvConfigChecker.tsx
- frontend/src/components/Providers.tsx
- frontend/src/components/canvas/CreativeCanvas.tsx
- frontend/src/components/common/GroupedModelGrid.tsx
- frontend/src/components/layout/PipelineSidebar.tsx
- frontend/src/components/modals/UploadAssetModal.tsx
- frontend/src/components/modules/EntityConfirmModal.tsx
- frontend/src/components/project/EnvConfigDialog.tsx
- frontend/src/components/project/ProjectClient.tsx
- frontend/src/components/series/SeriesArtDirectionPanel.tsx
- frontend/src/components/settings/SettingsControls.tsx
- frontend/src/components/settings/UpdateChecker.tsx
- frontend/src/store/settingsStore.ts
- frontend/tailwind.config.ts
- src/models/kling.py
- src/models/qwen_vl.py
- src/models/vidu.py
- tests/test_kling_provider_routing.py
- tests/test_vidu_provider_routing.py

</details>



This page details the frontend components responsible for managing application settings and configuration, including API keys, provider modes, endpoint overrides, default models, prompts, theme, and language. It also covers the internationalization (i18n) implementation using `next-intl` and related tests.

## SettingsPage and SettingsControls

The `SettingsPage` (not explicitly provided but implied by `SettingsControls`) is the primary interface for users to configure various aspects of the LumenX application. It leverages `SettingsControls.tsx` to render individual setting sections and input fields.

### Key Components and Functionality

*   **`SectionCard`** `[frontend/src/components/settings/SettingsControls.tsx:8-40]()`: A reusable UI component for grouping related settings. It provides a title and an optional description, encapsulating the content within a styled card.
*   **`FormRow`** `[frontend/src/components/settings/SettingsControls.tsx:44-62]()`: Organizes a single setting input with a label and an optional hint, ensuring consistent layout.
*   **`FieldLabel`** `[frontend/src/components/settings/SettingsControls.tsx:65-71]()`: A styled label for form fields, typically rendered in a mono uppercase font.
*   **`KeyField`** `[frontend/src/components/settings/SettingsControls.tsx:77-146]()`: A specialized input component for API keys. It features:
    *   Password masking with a toggle to reveal/hide the key `[frontend/src/components/settings/SettingsControls.tsx:106-107]()`.
    *   A copy-to-clipboard button `[frontend/src/components/settings/SettingsControls.tsx:124-131]()`.
    *   Optional status indicators (e.g., "ok" or "warn") with corresponding icons and text `[frontend/src/components/settings/SettingsControls.tsx:134-143]()`.
*   **`Toggle`** `[frontend/src/components/settings/SettingsControls.tsx:149-186]()`: A standard toggle switch for boolean settings, with a label and optional sub-text.
*   **`ModeSegment`** `[frontend/src/components/settings/SettingsControls.tsx:189-209]()`: A segmented button group used for selecting between different provider modes (e.g., "dashscope" or "vendor").

### Data Flow

Settings are managed client-side using the `useSettingsStore` Zustand store `[frontend/src/store/settingsStore.ts]()`. Changes made in the UI are dispatched to this store, which then persists them (e.g., to `localStorage`). Sensitive information like API keys might be handled differently, potentially interacting with the backend for secure storage or validation.

### Theme and Language Settings

The `SettingsPage` allows users to select their preferred theme and language.
*   **Theme**: The `theme` state from `useSettingsStore` `[frontend/src/store/settingsStore.ts]()` controls the application's visual appearance. When the theme changes, `Providers.tsx` `[frontend/src/components/Providers.tsx:17-22]()` updates the `documentElement`'s class list to apply the new theme. The `CreativeCanvas` component `[frontend/src/components/canvas/CreativeCanvas.tsx:62-63]()` also adapts its background based on the selected theme (dark/light).
*   **Language**: The `locale` state from `useSettingsStore` `[frontend/src/store/settingsStore.ts]()` determines the application's language. `Providers.tsx` `[frontend/src/components/Providers.tsx:30-31]()` sets the `lang` attribute on the `documentElement` and wraps the application in `NextIntlClientProvider` `[frontend/src/components/Providers.tsx:34]()` to provide translated messages.

### Diagram: Settings UI Component Hierarchy

```mermaid
graph TD
    A[SettingsPage] --> B[SectionCard "API Keys"]
    A --> C[SectionCard "Provider Modes"]
    A --> D[SectionCard "Endpoint Overrides"]
    A --> E[SectionCard "Default Models"]
    A --> F[SectionCard "Prompts"]
    A --> G[SectionCard "Theme"]
    A --> H[SectionCard "Language"]

    B --> B1[FormRow "DashScope API Key"]
    B1 --> B1a[KeyField]
    B --> B2[FormRow "Kling Access Key"]
    B2 --> B2a[KeyField]
    B --> B3[FormRow "Kling Secret Key"]
    B3 --> B3a[KeyField]
    B --> B4[FormRow "Vidu API Key"]
    B4 --> B4a[KeyField]
    B --> B5[FormRow "MuleRouter API Key"]
    B5 --> B5a[KeyField]

    C --> C1[FormRow "Kling Provider Mode"]
    C1 --> C1a[ModeSegment]
    C --> C2[FormRow "Vidu Provider Mode"]
    C2 --> C2a[ModeSegment]
    C --> C3[FormRow "PixVerse Provider Mode"]
    C3 --> C3a[ModeSegment]

    D --> D1[FormRow "DashScope Base URL"]
    D1 --> D1a[Input]
    D --> D2[FormRow "Kling Base URL"]
    D2 --> D2a[Input]
    D --> D3[FormRow "Vidu Base URL"]
    D3 --> D3a[Input]
    D --> D4[FormRow "MuleRouter Base URL"]
    D4 --> D4a[Input]

    G --> G1[FormRow "Application Theme"]
    G1 --> G1a[ThemeSelector]

    H --> H1[FormRow "Application Language"]
    H1 --> H1a[LanguageSelector]

    style A fill:#ececff,stroke:#9370DB,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style G fill:#f9f9f9,stroke:#333,stroke-width:1px
    style H fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `frontend/src/components/settings/SettingsControls.tsx`(), `frontend/src/store/settingsStore.ts`(), `frontend/src/components/Providers.tsx`(), `frontend/src/components/canvas/CreativeCanvas.tsx`()

## EnvConfigDialog and EnvConfigChecker

The `EnvConfigDialog` `[frontend/src/components/project/EnvConfigDialog.tsx]()` is a critical modal for configuring environment-specific settings, particularly API keys and provider modes, which are essential for the backend services to function. The `EnvConfigChecker` `[frontend/src/components/EnvConfigChecker.tsx]()` (not fully provided but implied) likely triggers this dialog if necessary configurations are missing.

### Key Components and Functionality

*   **`EnvConfigDialog`** `[frontend/src/components/project/EnvConfigDialog.tsx:9-13]()`: A modal dialog that allows users to input and save environment configuration variables.
    *   It manages state for various API keys (DashScope, Kling, Vidu, MuleRouter) and OSS credentials `[frontend/src/components/project/EnvConfigDialog.tsx:15-31]()`.
    *   It allows selection of `ProviderMode` for Kling, Vidu, and PixVerse, defaulting to "dashscope" but allowing "vendor" mode `[frontend/src/components/project/EnvConfigDialog.tsx:22-24, 57-64]()`.
    *   Supports endpoint overrides for various providers `[frontend/src/components/project/EnvConfigDialog.tsx:32, 33-38]()`.
    *   Includes validation logic to ensure required fields are filled `[frontend/src/components/project/EnvConfigDialog.tsx:68-87, 118-126]()`.
    *   Interacts with the backend `api.getEnvConfig()` and `api.saveEnvConfig()` to load and persist configurations `[frontend/src/components/project/EnvConfigDialog.tsx:108-110, 130-131]()`.
*   **`normalizeProviderMode`** `[frontend/src/components/project/EnvConfigDialog.tsx:57]()`: A helper function to ensure provider modes are correctly set to either "vendor" or "dashscope".
*   **`getValidationErrors`** `[frontend/src/components/project/EnvConfigDialog.tsx:68]()`: Checks for missing required API keys based on the selected provider modes.

### Provider Modes

The `ProviderMode` `[frontend/src/lib/api.ts]()` concept allows users to choose how certain AI services are accessed:
*   **`dashscope`**: Indicates that the service should be routed through Alibaba Cloud's DashScope platform, potentially leveraging unified billing and management.
*   **`vendor`**: Indicates direct integration with the vendor's API, requiring specific vendor API keys.

This choice impacts which API keys are required and how the backend `src/models` adapters (e.g., `src/models/kling.py` `[src/models/kling.py:25-28]()`, `src/models/vidu.py` `[src/models/vidu.py:25-29]()`) authenticate and make requests. For example, `KlingModel` `[src/models/kling.py:25]()` and `ViduModel` `[src/models/vidu.py:25]()` retrieve their API keys from the environment or configuration.

### Diagram: EnvConfigDialog Data Flow

```mermaid
graph TD
    A[User opens EnvConfigDialog] --> B{isOpen = true?}
    B -- Yes --> C[loadConfig()]
    C --> D[api.getEnvConfig()]
    D -- Fetches config --> E[normalizeEnvConfig()]
    E -- Updates state --> F[config state in EnvConfigDialog]

    F -- User modifies config --> G[handleChange() / handleEndpointChange()]
    G -- Updates config state --> F

    F -- User clicks Save --> H[handleSave()]
    H --> I{getValidationErrors(config)}
    I -- No errors --> J[api.saveEnvConfig(config)]
    J -- Saves config --> K[Alert "Config Saved"]
    K --> L[onClose()]
    L -- If isRequired --> M[window.location.reload()]

    I -- Errors present --> N[Alert "Required fields missing"]

    style A fill:#ececff,stroke:#9370DB,stroke-width:2px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style J fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `frontend/src/components/project/EnvConfigDialog.tsx`(), `src/models/kling.py`(), `src/models/vidu.py`()

## ModelSettingsModal and GroupedModelGrid

The `ModelSettingsModal` (referenced in `ProjectClient.tsx` `[frontend/src/components/project/ProjectClient.tsx:20]()`) and `GroupedModelGrid` `[frontend/src/components/common/GroupedModelGrid.tsx]()` are used to display and select AI models, often categorized by their family or type.

### Key Components and Functionality

*   **`ModelSettingsModal`**: A modal dialog (not fully provided) that likely presents a list of available AI models for selection, often using `GroupedModelGrid`.
*   **`GroupedModelGrid`** `[frontend/src/components/common/GroupedModelGrid.tsx:121]()`: A UI component for displaying a grid of selectable AI models, grouped by their family.
    *   It takes an array of `GroupableModel` objects `[frontend/src/components/common/GroupedModelGrid.tsx:35-43]()`, which include `id`, `name`, `description`, `family`, and optional `badges` and `recommended` flags.
    *   Models are grouped based on their `family` property `[frontend/src/components/common/GroupedModelGrid.tsx:89-90]()`.
    *   `FAMILY_DISPLAY_NAMES` `[frontend/src/components/common/GroupedModelGrid.tsx:11-16]()` and `MODEL_ORDER` `[frontend/src/components/common/GroupedModelGrid.tsx:20-28]()` are derived from `modelCatalog.json` `[frontend/src/components/common/GroupedModelGrid.tsx:3]()` to provide display names and sorting order for families and models.
    *   The `buildGroups` function `[frontend/src/components/common/GroupedModelGrid.tsx:85-115]()` organizes the flat list of models into `FamilyGroup` objects, sorting them by `maxOrder`.
    *   Selected models are highlighted with an accent color and a checkmark `[frontend/src/components/common/GroupedModelGrid.tsx:154-163]()`.

### Model Catalog Integration

The model data for `GroupedModelGrid` is sourced from `modelCatalog.json` `[frontend/src/components/common/GroupedModelGrid.tsx:3]()`, which is a generated file containing definitions of various AI models and their capabilities. This ensures that the UI accurately reflects the available models and their metadata.

### Diagram: Model Selection Flow

```mermaid
graph TD
    A[User opens ModelSettingsModal] --> B[ModelSettingsModal]
    B --> C[GroupedModelGrid]
    C -- models: GroupableModel[] --> D[buildGroups()]
    D -- FamilyGroup[] --> E[Render Grouped Sections]

    E --> F[Model Card 1]
    E --> G[Model Card 2]
    E --> H[Model Card N]

    F -- onClick --> I[onSelect(model.id)]
    I -- Updates selectedId --> C
    C -- Highlights selected model --> F

    style A fill:#ececff,stroke:#9370DB,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style C fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `frontend/src/components/project/ProjectClient.tsx`(), `frontend/src/components/common/GroupedModelGrid.tsx`()

## UpdateChecker

The `UpdateChecker` `[frontend/src/components/settings/UpdateChecker.tsx]()` (not fully provided) is a component responsible for notifying users about new versions of the application. It typically fetches version information from a remote source and compares it with the current application version. If an update is available, it displays a notification or a link to download the new version.

## next-intl Messages (en/zh) and i18n Tests

LumenX uses `next-intl` for internationalization, supporting English (`en`) and Chinese (`zh`).

### Message Files

*   **`frontend/messages/en.json`** `[frontend/messages/en.json]()`: Contains all English translations for the application's UI. This includes labels for pipeline steps `[frontend/messages/en.json:2-25]()`, modal titles, button texts, hints, and error messages.
*   **`frontend/messages/zh.json`** `[frontend/messages/zh.json]()`: Contains all Chinese translations, mirroring the structure of the English message file. For example, `stepHeader.scriptTitle` is "Script Editor" in English `[frontend/messages/en.json:3]()` and "脚本编辑器" in Chinese `[frontend/messages/zh.json:3]()`.

### Usage in Components

Components use the `useTranslations` hook from `next-intl` to access translated messages. For example, `ProjectClient.tsx` uses `useTranslations("project")` and `useTranslations("pipeline")` `[frontend/src/components/project/ProjectClient.tsx:63-64]()` to fetch translations relevant to project management and pipeline steps. Similarly, `PipelineSidebar.tsx` uses `useTranslations("common")` and `useTranslations("pipeline")` `[frontend/src/components/layout/PipelineSidebar.tsx:47-48]()`.

### i18n Tests

The `frontend/src/__tests__/i18n.test.ts` `()` file (not provided) would contain tests to ensure:
*   All keys present in `en.json` are also present in `zh.json` (and vice-versa) to prevent missing translations.
*   Placeholders (e.g., `{count}`, `{name}`) are correctly used in both languages.
*   The `getMessages` utility `[frontend/src/lib/i18n.ts]()` correctly loads messages based on the locale.

### Diagram: i18n Data Flow

```mermaid
graph TD
    A[User selects Language] --> B[settingsStore.locale updated]
    B --> C[Providers component re-renders]
    C --> D[getMessages(locale)]
    D -- Loads messages/en.json or messages/zh.json --> E[NextIntlClientProvider]
    E -- Provides messages to children --> F[UI Components (e.g., ProjectClient, PipelineSidebar)]
    F --> G[useTranslations hook]
    G -- Fetches translated strings --> H[Rendered UI with selected language]

    style A fill:#ececff,stroke:#9370DB,stroke-width:2px
    style B fill:#f9f9f9,stroke:#333,stroke-width:1px
    style D fill:#f9f9f9,stroke:#333,stroke-width:1px
    style E fill:#f9f9f9,stroke:#333,stroke-width:1px
    style F fill:#f9f9f9,stroke:#333,stroke-width:1px
```
Sources: `frontend/messages/en.json`(), `frontend/messages/zh.json`(), `frontend/src/components/project/ProjectClient.tsx`(), `frontend/src/components/layout/PipelineSidebar.tsx`(), `frontend/src/components/Providers.tsx`(), `frontend/src/store/settingsStore.ts`()

---

# Page: Shared UI Components

# Shared UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- frontend/src/components/common/VariantSelector.tsx
- frontend/src/components/shared/PendingTaskAffordance.tsx
- frontend/src/components/shared/StepPageHeader.tsx
- frontend/src/components/shared/ToastContainer.tsx
- frontend/src/components/shared/preview/LightboxProvider.tsx
- frontend/src/components/shared/preview/PreviewImage.tsx
- frontend/src/components/shared/preview/PreviewVideo.tsx
- frontend/src/lib/a11y.ts
- frontend/src/lib/atelierCover.ts
- tests/test_video_task_recovery.py

</details>



This page documents the reusable UI components shared across multiple workflow steps in the LumenX Studio frontend. These components are not tied to a single workflow module; instead, they are imported wherever the relevant capability is needed — image variant management, video variant management, generation model configuration, and structured prompt construction.

For the workflow modules that *consume* these components, see page [3.4](). For state management details (including `ImageAsset`, `ImageVariant`, `VideoTask`, `ModelSettings`), see page [3.2]().

---

## VariantSelector

**File:** `frontend/src/components/common/VariantSelector.tsx`

`VariantSelector` is a self-contained image variant browser. It renders a primary image viewer, a filmstrip of all available variants, batch generation controls, per-variant favoriting and deletion, and a full-screen lightbox.

### Props

| Prop | Type | Description |
|---|---|---|
| `asset` | `ImageAsset \| undefined` | The asset containing `variants[]` and `selected_id`. |
| `currentImageUrl` | `string?` | Legacy fallback URL shown when `asset` has no selected variant. |
| `onSelect` | `(variantId: string) => void` | Called when the user clicks a variant thumbnail to select it. |
| `onDelete` | `(variantId: string) => void` | Called when the user deletes the currently selected variant (via overlay button or filmstrip button). |
| `onFavorite` | `(variantId: string, isFavorited: boolean) => void` | Optional. Called when star button is toggled. Favorited variants show a "Protected" badge and do not show the delete button. |
| `onGenerate` | `(batchSize: number) => void` | Called with the chosen batch size (1–4) when the Generate button is clicked. |
| `isGenerating` | `boolean` | When `true`, shows a spinner overlay on the main viewer and disables the Generate button. |
| `generatingBatchSize` | `number?` | Persisted batch size from the parent, shown in the spinner label. |
| `aspectRatio` | `string` | One of `"9:16"`, `"16:9"`, `"1:1"`. Controls the CSS aspect ratio of the main viewer. Default: `"9:16"`. |

### Internal State

| State | Type | Purpose |
|---|---|---|
| `batchSize` | `number` | Currently selected batch size (1–4). Defaults to 1. |
| `localGeneratingBatchSize` | `number` | Captures `batchSize` at the moment generation begins (detected via `prevIsGenerating` ref) for display in the spinner. [frontend/src/components/common/VariantSelector.tsx:45-50]() |
| `zoomedImage` | `string \| null` | URL of image to display in lightbox. `null` means the lightbox is closed. |

### Behavior Notes

- The displayed image is derived from `asset.variants.find(v => v.id === asset.selected_id)`. If no variant is selected, `currentImageUrl` is used as a fallback. [frontend/src/components/common/VariantSelector.tsx:58-61]()
- Image URLs are resolved through `getAssetUrl()` from `@/lib/utils`, which handles both local paths and OSS URLs. [frontend/src/components/common/VariantSelector.tsx:60-61]()
- Favorited variants are protected from the delete button rendering entirely. [frontend/src/components/common/VariantSelector.tsx:204-219]()
- The lightbox (`zoomedImage`) is triggered by clicking the main viewer area. [frontend/src/components/common/VariantSelector.tsx:79-81]()

### Component Layout Diagram

**VariantSelector Layout Structure**

```mermaid
graph TD
    VS["VariantSelector"]
    VS --> MainViewer["MainViewer\n(aspect-ratio div)"]
    VS --> Controls["Controls & Filmstrip"]

    MainViewer --> ImgDisplay["img (selectedVariant or currentImageUrl)"]
    MainViewer --> ZoomHint["Zoom hint (hover)"]
    MainViewer --> OverlayActions["Delete button (hover overlay)"]
    MainViewer --> GeneratingOverlay["Spinner overlay (isGenerating)"]
    MainViewer --> Lightbox["Lightbox Modal (zoomedImage != null)"]

    Controls --> BatchSelector["Batch Size Selector (x1 x2 x3 x4)"]
    Controls --> GenerateBtn["Generate button → onGenerate(batchSize)"]
    Controls --> Filmstrip["Variants Filmstrip (overflow-x-auto)"]

    Filmstrip --> VariantThumb["Variant Thumbnail"]
    VariantThumb --> SelectAction["onClick → onSelect(variant.id)"]
    VariantThumb --> StarBtn["Star button → onFavorite(id, !isFavorited)"]
    VariantThumb --> DeleteBtn["Delete button (hidden if favorited)"]
    VariantThumb --> SelectedBadge["Check badge (isSelected)"]
    VariantThumb --> ProtectedBadge["Protected badge (isFavorited)"]
```
Sources:
- `frontend/src/components/common/VariantSelector.tsx`

---

## VideoVariantSelector

**File:** `frontend/src/components/common/VideoVariantSelector.tsx`

`VideoVariantSelector` is the video counterpart to `VariantSelector`. It renders a primary video player, a filmstrip of `VideoTask` objects (using their `image_url` as thumbnail), duration controls, and generation/delete actions.

### Props

| Prop | Type | Description |
|---|---|---|
| `videos` | `VideoTask[]` | List of video tasks (completed, pending, failed). |
| `onSelect` | `(videoId: string) => void?` | Called when a thumbnail is clicked. Selection is also managed internally. |
| `onDelete` | `(videoId: string) => void` | Called to delete the currently displayed video. |
| `onGenerate` | `(duration: number) => void` | Called with `duration` when the Generate Video button is clicked. |
| `isGenerating` | `boolean` | Shows spinner in empty state and disables the Generate button. |
| `aspectRatio` | `string` | One of `"16:9"`, `"1:1"`, `"9:16"`. Default: `"16:9"`. |

### Internal State

| State | Type | Purpose |
|---|---|---|
| `duration` | `number` | Currently selected duration in seconds. Currently fixed to 5s. |
| `selectedVideoId` | `string \| null` | Tracks the displayed video. Auto-selects the most recent completed video on mount/update. |

### Auto-Selection Logic

On each change to `videos`, if no `selectedVideoId` is set, the component selects the most recently created completed video. If none are complete, it falls back to the most recently created video of any status. [frontend/src/components/common/VideoVariantSelector.tsx:33-47]()

### Status Indicators in Filmstrip

Each filmstrip thumbnail renders a status icon overlaid on the `image_url` snapshot:

| `VideoTask.status` | Icon |
|---|---|
| `processing` or `pending` | `RefreshCw` (spinning) |
| `failed` | `X` (red) |
| `completed` | `Play` (white) |

Sources:
- `frontend/src/components/common/VideoVariantSelector.tsx`

---

## ModelSettingsModal

**File:** `frontend/src/components/common/ModelSettingsModal.tsx`

`ModelSettingsModal` is a full-screen modal (using framer-motion `AnimatePresence`) that lets users configure three generation model families and per-asset-type aspect ratios. Settings are persisted back to the project via `api.updateModelSettings`.

### Props

| Prop | Type | Description |
|---|---|---|
| `isOpen` | `boolean` | Controls rendering. Returns `null` when `false`. |
| `onClose` | `() => void` | Called on cancel, backdrop click, or after successful save. |

### Configurable Settings

The modal exposes seven settings, each initialized from `currentProject.model_settings`:

| Setting | State Var | Store Field | Options Source |
|---|---|---|---|
| T2I model | `t2iModel` | `model_settings.t2i_model` | `T2I_MODELS` |
| I2I model | `i2iModel` | `model_settings.i2i_model` | `I2I_MODELS` |
| I2V model | `i2vModel` | `model_settings.i2v_model` | `I2V_MODELS` |
| Character aspect ratio | `characterAspectRatio` | `model_settings.character_aspect_ratio` | `ASPECT_RATIOS` |
| Scene aspect ratio | `sceneAspectRatio` | `model_settings.scene_aspect_ratio` | `ASPECT_RATIOS` |
| Prop aspect ratio | `propAspectRatio` | `model_settings.prop_aspect_ratio` | `ASPECT_RATIOS` |
| Storyboard aspect ratio | `storyboardAspectRatio` | `model_settings.storyboard_aspect_ratio` | `ASPECT_RATIOS` |

`T2I_MODELS`, `I2I_MODELS`, `I2V_MODELS`, and `ASPECT_RATIOS` are constants imported from `@/store/projectStore`.

### Save Flow

```mermaid
sequenceDiagram
    participant "User" as User
    participant "ModelSettingsModal" as Modal
    participant "api.updateModelSettings" as API
    participant "useProjectStore.updateProject" as Store

    User->>Modal: "Click Save Settings"
    Modal->>Modal: "setIsSaving(true)"
    Modal->>API: "updateModelSettings(projectId, t2iModel, i2iModel, i2vModel, characterAR, sceneAR, propAR, storyboardAR)"
    API-->>Modal: "updatedProject"
    Modal->>Store: "updateProject(projectId, updatedProject)"
    Modal->>Modal: "onClose()"
```

### Modal Section Structure

The modal body is split into three labeled sections, separated by horizontal dividers:

1.  **Assets (Text-to-Image)** — T2I model selector + character/scene/prop aspect ratio selectors.
2.  **Storyboard (Image-to-Image)** — I2I model selector + storyboard aspect ratio selector.
3.  **Motion (Image-to-Video)** — I2V model selector only; aspect ratio follows storyboard automatically.

Sources:
- `frontend/src/components/common/ModelSettingsModal.tsx`

---

## PromptBuilder

**File:** `frontend/src/components/modules/PromptBuilder.tsx`

`PromptBuilder` is a structured prompt editor implemented as a plain `<textarea>` with a custom serialization layer. It works with typed segments (`PromptSegment`) but presents them to the user as editable text using a compact inline notation.

### Types

```typescript
type PromptSegment =
  | { type: "text";      value: string; id: string }
  | { type: "camera";    value: string; label: string; id: string }
  | { type: "character"; value: string; label: string; thumbnail?: string; id: string }
```

Character `value` is a slot identifier (`character1`, `character2`, `character3`). The `label` is the display name.

### Props

| Prop | Type | Description |
|---|---|---|
| `segments` | `PromptSegment[]` | Controlled segment array from parent. |
| `onChange` | `(segments: PromptSegment[]) => void` | Called with updated segments on every keystroke (after IME composition). |
| `onSubmit` | `() => void?` | Called on Ctrl+Enter / Cmd+Enter. |
| `placeholder` | `string?` | Placeholder text for the textarea. |

### Ref API (`PromptBuilderRef`)

`PromptBuilder` is a `forwardRef` component. The parent can call:

| Method | Description |
|---|---|
| `insertCamera()` | Inserts `(camera: camera pans left)` at the cursor. |
| `insertText(text)` | Inserts arbitrary text at the cursor. |
| `insertCharacter(index, name, thumbnail?)` | Inserts `[character{index+1}:name]` at the cursor. |

### Serialization Format

Segments are serialized to and from plain text using two token patterns:

| Segment Type | Text Representation | Example |
|---|---|---|
| `text` | plain string | `A warrior stands on a cliff` |
| `camera` | `(camera: <value>)` | `(camera: camera pans left)` |
| `character` | `[<value>:<label>]` | `[character1:雷震]` |

`segmentsToText` joins all segments into a single string. `parseTextToSegments` uses the regex `/\[(character\d+):([^\]]+)\]|\(camera:\s*([^)]+)\)/g` to split the string back into typed segments. [frontend/src/components/modules/PromptBuilder.tsx:80-132]()

### IME Composition Handling

To prevent cursor jumps during CJK input method composition, a `isComposing` ref is set during `onCompositionStart` and cleared on `onCompositionEnd`. The `onChange` → `parseTextToSegments` → parent `onChange` cycle is suppressed while `isComposing.current` is `true`. [frontend/src/components/modules/PromptBuilder.tsx:162-171]()

### Camera Movement Options

`CAMERA_GROUPS` defines two groups of camera options presented externally (e.g., by the VideoGenerator module when calling `insertCamera`):

| Group | Options |
|---|---|
| Basic Movement | Pan Left, Pan Right, Tilt Up, Tilt Down, Zoom In, Zoom Out |
| Cinematic | Orbit, FPV, Drone, Handheld, Tracking, Static |

These are not rendered inside `PromptBuilder` itself — only the serialization format uses them. The parent is responsible for providing a picker UI that calls `ref.insertCamera()` or `ref.insertText(value)`.

### Segment Lifecycle Diagram

**PromptBuilder Data Flow**

```mermaid
flowchart LR
    Parent["Parent Component\n(segments prop)"]
    PB["PromptBuilder\n(forwardRef)"]
    Textarea["textarea\n(local value state)"]
    Parser["parseTextToSegments()"]
    Serializer["segmentsToText()"]
    RefAPI["PromptBuilderRef\n(insertCamera / insertText / insertCharacter)"]

    Parent -- "segments (PromptSegment[])" --> Serializer
    Serializer -- "setText on sync" --> Textarea
    Textarea -- "onChange event" --> Parser
    Parser -- "onChange(PromptSegment[])" --> Parent

    RefAPI -- "insertTextAtCursor(token)" --> Textarea
    Textarea -- "re-parses after insert" --> Parser
```
Sources:
- `frontend/src/components/modules/PromptBuilder.tsx`

---

## PreviewImage and PreviewVideo

**Files:** `frontend/src/components/shared/preview/PreviewImage.tsx`, `frontend/src/components/shared/preview/PreviewVideo.tsx`

`PreviewImage` and `PreviewVideo` are enhanced replacements for raw `<img>` and `<video>` tags, providing consistent URL resolution, error handling with retry logic, and integrated lightbox functionality. They are designed to be drop-in replacements across the workbench.

### Common Features

-   **URL Resolution:** Both components automatically route raw paths through `getAssetUrl()` to handle relative paths and OSS URLs. [frontend/src/components/shared/preview/PreviewImage.tsx:101](), [frontend/src/components/shared/preview/PreviewVideo.tsx:78]()
-   **Error Fallback:** If an asset fails to load, a sized-adaptive error panel is displayed.
    -   First failure triggers an automatic retry with a cache-busting nonce. [frontend/src/components/shared/preview/PreviewImage.tsx:108-113](), [frontend/src/components/shared/preview/PreviewVideo.tsx:85-90]()
    -   Subsequent failures show a panel with a retry button, and for larger sizes, a "Copy URL" button. [frontend/src/components/shared/preview/PreviewImage.tsx:114-115](), [frontend/src/components/shared/preview/PreviewVideo.tsx:91-92]()
    -   The size bucket (`micro`, `mid`, `large`) is determined by `ResizeObserver` to adapt the error message and controls. [frontend/src/components/shared/preview/PreviewImage.tsx:86-99](), [frontend/src/components/shared/preview/PreviewVideo.tsx:63-76]()
-   **Click-to-Lightbox:** Both components integrate with `LightboxProvider`.
    -   A magnify button (🔍) appears on hover (or always if `alwaysShowMagnify` is true). [frontend/src/components/shared/preview/PreviewImage.tsx:48](), [frontend/src/components/shared/preview/PreviewVideo.tsx:31]()
    -   If `clickToLightbox` is true, clicking the entire component area opens the lightbox. [frontend/src/components/shared/preview/PreviewImage.tsx:57](), [frontend/src/components/shared/preview/PreviewVideo.tsx:34]()
    -   Support for group navigation (`groupId`, `groupIndex`) when wrapped in a `LightboxGroupRegistrar`. [frontend/src/components/shared/preview/PreviewImage.tsx:49-50](), [frontend/src/components/shared/preview/PreviewVideo.tsx:29-30]()

### `PreviewImage` Specifics

-   **Props:** `src`, `alt`, `className`, `noLightbox`, `groupId`, `groupIndex`, `alwaysShowMagnify`, `clickToLightbox`, `placeholder`. [frontend/src/components/shared/preview/PreviewImage.tsx:38-61]()
-   **Placeholder:** If `src` is empty, it renders an optional `placeholder` node without error styling. [frontend/src/components/shared/preview/PreviewImage.tsx:143-147]()

### `PreviewVideo` Specifics

-   **Props:** `src`, `poster`, `alt`, `className`, `noLightbox`, `groupId`, `groupIndex`, `alwaysShowMagnify`, `clickToLightbox`, `hoverPlay`, `placeholder`. [frontend/src/components/shared/preview/PreviewVideo.tsx:23-38]()
-   **Hover-to-Play:** By default (`hoverPlay=true`), videos automatically play on mouse enter and pause/rewind on mouse leave. [frontend/src/components/shared/preview/PreviewVideo.tsx:145-154]()
-   **Play Indicator:** A subtle play icon is shown when not hovering to indicate it's a video. [frontend/src/components/shared/preview/PreviewVideo.tsx:171-178]()
-   **Poster Image:** Supports a `poster` URL for the video thumbnail. [frontend/src/components/shared/preview/PreviewVideo.tsx:24]()

### Preview Component Interaction Diagram

```mermaid
graph TD
    User["User Interaction"]
    PI["PreviewImage"]
    PV["PreviewVideo"]
    LB["LightboxProvider"]
    GAU["getAssetUrl()"]

    User -- "Hover/Click" --> PI
    User -- "Hover/Click" --> PV

    PI -- "src prop" --> GAU
    PV -- "src/poster prop" --> GAU

    GAU -- "Resolved URL" --> PI
    GAU -- "Resolved URL" --> PV

    PI -- "Load Error" --> PI_Error["Error Fallback Panel\n(Retry, Copy URL)"]
    PV -- "Load Error" --> PV_Error["Error Fallback Panel\n(Retry, Copy URL)"]

    PI -- "Click (if clickToLightbox) or Magnify Button" --> LB
    PV -- "Click (if clickToLightbox) or Magnify Button" --> LB

    LB -- "Opens fullscreen viewer" --> User
```
Sources:
- `frontend/src/components/shared/preview/PreviewImage.tsx`
- `frontend/src/components/shared/preview/PreviewVideo.tsx`

---

## LightboxProvider

**File:** `frontend/src/components/shared/preview/LightboxProvider.tsx`

`LightboxProvider` is a singleton React Context that manages a single, portal-mounted fullscreen viewer for image and video previews. It ensures only one lightbox is open at a time and provides keyboard navigation (ESC to close, arrow keys for group navigation).

### Why Singleton?

-   Prevents multiple lightboxes from opening simultaneously, avoiding z-index conflicts and ambiguous ESC key behavior.
-   Centralizes keyboard navigation handling.
-   Manages shared state for group-based navigation.

### Usage

1.  **Mount:** `LightboxProvider` should be mounted once at the app root (e.g., `ProjectClient` or `layout.tsx`). [frontend/src/components/shared/preview/LightboxProvider.tsx:13-14]()
2.  **Consume:** Components use the `useLightbox()` hook to interact with the provider. [frontend/src/components/shared/preview/LightboxProvider.tsx:47]()

### `useLightbox()` Hook

Returns an object with methods to control the lightbox:

-   `open(item: LightboxItem)`: Opens a single image or video. [frontend/src/components/shared/preview/LightboxProvider.tsx:37]()
-   `openInGroup(groupId: string, index: number)`: Opens an item within a registered group, enabling arrow key navigation. [frontend/src/components/shared/preview/LightboxProvider.tsx:39]()
-   `registerGroup(id: string, items: LightboxItem[])`: Registers a group of items for navigation. Called by `LightboxGroupRegistrar`. [frontend/src/components/shared/preview/LightboxProvider.tsx:41]()
-   `unregisterGroup(id: string)`: Unregisters a group. [frontend/src/components/shared/preview/LightboxProvider.tsx:42]()

### `LightboxItem` Type

```typescript
type LightboxItem = {
    src: string; // Raw URL (relative or absolute)
    alt?: string;
    kind: "image" | "video";
};
```
[frontend/src/components/shared/preview/LightboxProvider.tsx:28-33]()

### Keyboard Handlers

-   `Escape`: Closes the lightbox. [frontend/src/components/shared/preview/LightboxProvider.tsx:135-137]()
-   `ArrowLeft`/`ArrowRight`: Navigates to the previous/next item if the lightbox is open in a group. [frontend/src/components/shared/preview/LightboxProvider.tsx:138-142]()

### LightboxProvider Architecture

```mermaid
graph TD
    AppRoot["App Root (e.g., layout.tsx)"]
    LP["LightboxProvider"]
    UL["useLightbox() Hook"]
    PI["PreviewImage"]
    PV["PreviewVideo"]
    LGR["LightboxGroupRegistrar\n(Implicitly registers groups)"]
    LP_Modal["Lightbox Modal (Portal)"]

    AppRoot --> LP
    LP -- "Provides Context" --> UL
    UL -- "open(), openInGroup()" --> PI
    UL -- "open(), openInGroup()" --> PV
    UL -- "registerGroup(), unregisterGroup()" --> LGR

    LP -- "Renders" --> LP_Modal
    LP_Modal -- "Displays currentItem" --> PI_Content["Image Content"]
    LP_Modal -- "Displays currentItem" --> PV_Content["Video Content"]

    subgraph "Lightbox State"
        direction LR
        Groups["groups: Record<string, LightboxItem[]>"]
        ActiveGroup["activeGroup: string | null"]
        ActiveIndex["activeIndex: number"]
        SingleItem["singleItem: LightboxItem | null"]
    end

    LP -- "Manages" --> Groups
    LP -- "Manages" --> ActiveGroup
    LP -- "Manages" --> ActiveIndex
    LP -- "Manages" --> SingleItem
```
Sources:
- `frontend/src/components/shared/preview/LightboxProvider.tsx`

---

## ToastContainer

**File:** `frontend/src/components/shared/ToastContainer.tsx`

`ToastContainer` provides a stack of project-aware notifications in the bottom-right corner of the screen. It is mounted once at the app root to ensure toasts persist across page and project navigation.

### `Toast` Type

```typescript
type Toast = {
    id: string;
    kind: ToastKind; // "info", "progress", "success", "error", "warning"
    title: string;
    body?: string;
    projectTitle?: string; // Optional project context
    action?: { label: string; onClick: () => void };
};
```
[frontend/src/store/toastStore.ts]() (not provided, but inferred from usage)

### `KIND_STYLES`

A constant object `KIND_STYLES` maps `ToastKind` to specific Tailwind CSS classes for ring, background, icon, and icon color, ensuring consistent visual styling for different toast types. [frontend/src/components/shared/ToastContainer.tsx:12-43]()

### `ToastCard` Component

Each individual toast is rendered by `ToastCard`.
-   Uses `framer-motion` for layout animations (`motion.div`, `AnimatePresence`). [frontend/src/components/shared/ToastContainer.tsx:51-56]()
-   Displays `projectTitle` (if present), `title`, and `body`. [frontend/src/components/shared/ToastContainer.tsx:60-70]()
-   Error toasts with long bodies (`> 40` characters) include a "Copy Error Details" button. [frontend/src/components/shared/ToastContainer.tsx:71-78]()
-   Supports an optional `action` button. [frontend/src/components/shared/ToastContainer.tsx:81-91]()
-   Includes a dismiss button (`X` icon). [frontend/src/components/shared/ToastContainer.tsx:93-99]()

### `useToastStore`

The component interacts with `useToastStore` (a Zustand store) to retrieve the list of active toasts and to dismiss them. [frontend/src/components/shared/ToastContainer.tsx:10]()

### ToastContainer Structure

```mermaid
graph TD
    AppRoot["App Root (Providers.tsx)"]
    TC["ToastContainer"]
    AnimatePresence["AnimatePresence (framer-motion)"]
    ToastCard["ToastCard (for each toast)"]
    ToastStore["useToastStore (Zustand)"]

    AppRoot --> TC
    TC --> AnimatePresence
    AnimatePresence --> ToastCard
    ToastCard -- "toasts array" --> ToastStore
    ToastCard -- "dismiss(id)" --> ToastStore

    subgraph ToastCard Details
        Icon["Icon (CheckCircle2, AlertCircle, etc.)"]
        ProjectTitle["Project Title (optional)"]
        Title["Title"]
        Body["Body (optional, with copy for errors)"]
        ActionBtn["Action Button (optional)"]
        DismissBtn["Dismiss Button"]

        ToastCard --> Icon
        ToastCard --> ProjectTitle
        ToastCard --> Title
        ToastCard --> Body
        ToastCard --> ActionBtn
        ToastCard --> DismissBtn
    end
```
Sources:
- `frontend/src/components/shared/ToastContainer.tsx`
- `frontend/src/store/toastStore.ts` (inferred)

---

## PendingTaskAffordance

**File:** `frontend/src/components/shared/PendingTaskAffordance.tsx`

`PendingTaskAffordance` is a component designed to improve the user experience for long-running or potentially stalled background tasks. It replaces a simple spinner with a self-narrating block that provides elapsed time, and after a threshold, reveals "Cancel" and "Diagnose" actions.

### Purpose

-   **Elapsed Time:** Shows the live elapsed time since the task started (e.g., "已等待 2m 14s"). [frontend/src/components/shared/PendingTaskAffordance.tsx:41-47]()
-   **Actionable Recovery:** After a configurable `revealAfterMs` threshold (default 60s), "Cancel" and "Diagnose" buttons appear, giving users options instead of just waiting. [frontend/src/components/shared/PendingTaskAffordance.tsx:69]()
-   **Self-Serve Diagnostics:** The "Diagnose" button opens a modal that pings the backend's `/health` endpoint and displays task ID and log file path, streamlining support for stuck tasks. [frontend/src/components/shared/PendingTaskAffordance.tsx:137-141]()

### Props

| Prop | Type | Description |
|---|---|---|
| `createdAt` | `number?` | Task creation timestamp (epoch seconds). Used for accurate elapsed time. Falls back to component mount time if omitted. [frontend/src/components/shared/PendingTaskAffordance.tsx:28-29]() |
| `statusLabel` | `string` | Current status text (e.g., "排队中" / "生成中"). [frontend/src/components/shared/PendingTaskAffordance.tsx:30]() |
| `revealAfterMs` | `number?` | Time in milliseconds after which Cancel/Diagnose buttons are shown. Default: 60,000 (60s). [frontend/src/components/shared/PendingTaskAffordance.tsx:32]() |
| `taskId` | `string?` | Optional task ID passed to the Diagnose modal. [frontend/src/components/shared/PendingTaskAffordance.tsx:34]() |
| `onCancel` | `() => Promise<void> \| void?` | Callback for the Cancel button. If async, errors are caught and displayed. [frontend/src/components/shared/PendingTaskAffordance.tsx:36]() |
| `compact` | `boolean?` | Renders smaller text and icons for dense UIs. [frontend/src/components/shared/PendingTaskAffordance.tsx:38]() |

### `DiagnoseModal`

This internal component is rendered as a portal when the "Diagnose" button is clicked.
-   It fetches backend health status via `api.healthCheck()`. [frontend/src/components/shared/PendingTaskAffordance.tsx:163]()
-   It can fetch a tail of the backend log via `api.diagnoseLogTail()`. [frontend/src/components/shared/PendingTaskAffordance.tsx:169-170]()
-   Provides buttons to copy the task ID, log file path, and log text. [frontend/src/components/shared/PendingTaskAffordance.tsx:165]()

### Task Recovery in Backend

The backend includes logic to recover from orphaned tasks (e.g., due to a backend restart). The `ComicGenPipeline._recover_orphan_tasks()` method marks `pending` or `processing` video tasks as `failed` with a clear reason, making the "Retry" button in the UI usable. [tests/test_video_task_recovery.py:80-100]()
The `pipeline.mark_video_task_failed` helper ensures that exceptions escaping background tasks are properly recorded as failed status and error messages. [tests/test_video_task_recovery.py:133-142]()

### PendingTaskAffordance Flow

```mermaid
graph TD
    PTA["PendingTaskAffordance"]
    Timer["Internal Timer (useEffect)"]
    StatusDisplay["Status Label + Elapsed Time"]
    ActionButtons["Cancel & Diagnose Buttons"]
    CancelHandler["onCancel() Callback"]
    DiagnoseModal["DiagnoseModal (Portal)"]
    BackendAPI["API Endpoints (/health, /diagnose/log_tail)"]

    PTA -- "createdAt prop" --> Timer
    PTA -- "statusLabel prop" --> StatusDisplay
    Timer -- "elapsedMs" --> StatusDisplay
    Timer -- "elapsedMs >= revealAfterMs" --> ActionButtons

    ActionButtons -- "Click Cancel" --> CancelHandler
    CancelHandler -- "Calls onCancel prop" --> PTA

    ActionButtons -- "Click Diagnose" --> DiagnoseModal
    DiagnoseModal -- "Fetches health/log" --> BackendAPI
    BackendAPI -- "Health Status, Log Tail" --> DiagnoseModal
    DiagnoseModal -- "Displays info" --> User["User"]
```
Sources:
- `frontend/src/components/shared/PendingTaskAffordance.tsx`
- `tests/test_video_task_recovery.py`

---

## StepPageHeader

**File:** `frontend/src/components/shared/StepPageHeader.tsx`

`StepPageHeader` provides a unified, mock-aligned header for each step in the R2V workflow. It replaces older header patterns with a consistent "wb-head" style, featuring a mono eyebrow, a Fraunces display title, optional info pills, a subtitle, and a trailing actions slot.

### Props

| Prop | Type | Description |
|---|---|---|
| `stepNumber` | `number` | 1-based step number, displayed as a primary-colored numeral in the eyebrow. [frontend/src/components/shared/StepPageHeader.tsx:17]() |
| `englishName` | `string` | English name of the step (e.g., "Script", "Storyboard R2V"). [frontend/src/components/shared/StepPageHeader.tsx:19]() |
| `title` | `string` | Localized main title, rendered in Fraunces display. [frontend/src/components/shared/StepPageHeader.tsx:21]() |
| `subtitle` | `string` | Localized one-liner subtitle. [frontend/src/components/shared/StepPageHeader.tsx:23]() |
| `pills` | `ReactNode?` | Optional row of info pills (e.g., "画风", "模型"). Callers compose `StepPill` components here. [frontend/src/components/shared/StepPageHeader.tsx:25-26]() |
| `trailing` | `ReactNode?` | Right-aligned slot for actions like queue buttons, CTAs, or counters. [frontend/src/components/shared/StepPageHeader.tsx:28]() |

### `StepPill` Component

A helper component for rendering individual info pills within the `pills` slot.
```typescript
export function StepPill({ label, value }: { label: string; value: ReactNode }) { /* ... */ }
```
[frontend/src/components/shared/StepPageHeader.tsx:68-75]()

### Visual Structure

The header follows a specific typographic and layout hierarchy:
1.  **Eyebrow:** `STEP 0N · ENGLISH_NAME` (monospaced, uppercase, `text-text-muted` with `stepNumber` in `text-primary`). [frontend/src/components/shared/StepPageHeader.tsx:44-49]()
2.  **Title:** Large, bold, `font-display` (`Fraunces`). [frontend/src/components/shared/StepPageHeader.tsx:51-54]()
3.  **Pills:** Inline with the title, using `StepPill` for consistent styling. [frontend/src/components/shared/StepPageHeader.tsx:55]()
4.  **Subtitle:** Smaller, `text-text-secondary`. [frontend/src/components/shared/StepPageHeader.tsx:56]()
5.  **Trailing Actions:** Right-aligned content. [frontend/src/components/shared/StepPageHeader.tsx:58-60]()

### StepPageHeader Layout

```mermaid
graph TD
    Header["StepPageHeader"]
    Eyebrow["Eyebrow\n(STEP 0N · ENGLISH_NAME)"]
    TitleArea["Title Area"]
    Subtitle["Subtitle"]
    Trailing["Trailing Actions"]

    Header --> Eyebrow
    Header --> TitleArea
    Header --> Subtitle
    Header --> Trailing

    TitleArea --> Title["Title (Fraunces)"]
    TitleArea --> Pills["Pills (StepPill components)"]
```
Sources:
- `frontend/src/components/shared/StepPageHeader.tsx`

---

## Helper Functions

### `a11y.ts`

**File:** `frontend/src/lib/a11y.ts`

This file contains accessibility helpers, primarily `rovingKeyDown()`.

#### `rovingKeyDown(e: KeyboardEvent<HTMLElement>)`

Implements roving tabindex navigation for elements within a container, typically used for `role="tab"` or `role="radio"` groups.
-   **Behavior:** Handles `ArrowLeft`, `ArrowRight`, `ArrowUp`, `ArrowDown`, `Home`, and `End` keys.
-   **Focus Management:** Moves focus to the next/previous item (wrapping around) and triggers its `click()` event for activation.
-   **Skipping Disabled:** Skips items with `aria-disabled="true"` or `disabled` attributes.
-   **Integration:** Designed to be attached to a container's `onKeyDown` event. It pairs with a pattern where the active item has `tabIndex={0}` and others have `tabIndex={-1}`.

Sources:
- `frontend/src/lib/a11y.ts`

### `atelierCover.ts`

**File:** `frontend/src/lib/atelierCover.ts`

This file provides primitives for rendering deterministic typographic covers, used when an asset or project lacks a derived image. These helpers ensure a consistent visual fallback across the application.

#### `GRAIN_URL`

A `data:image/svg+xml` URL for a fine film-grain texture. This is layered over derived covers using `mix-blend-overlay` to add a tactile, photographic feel. [frontend/src/lib/atelierCover.ts:9-10]()

#### `COVER_GRADIENTS`

An array of CSS `linear-gradient` strings. These gradients blend cinematic accent colors (teal/amber) into warm graphite, ensuring legibility for serif titles. [frontend/src/lib/atelierCover.ts:16-21]()

#### `coverGradient(seed: string): string`

A pure function that deterministically selects a gradient from `COVER_GRADIENTS` based on a `seed` string (e.g., an asset ID or title). This ensures that a given item always receives the same cover across renders. [frontend/src/lib/atelierCover.ts:23-27]()

Sources:
- `frontend/src/lib/atelierCover.ts`

---

## Component Usage Map

This diagram shows which workflow modules import each shared component.

**Common Component Consumer Map**

```mermaid
graph LR
    VS["VariantSelector\n(common/VariantSelector.tsx)"]
    VVS["VideoVariantSelector\n(common/VideoVariantSelector.tsx)"]
    MSM["ModelSettingsModal\n(common/ModelSettingsModal.tsx)"]
    PB["PromptBuilder\n(modules/PromptBuilder.tsx)"]
    PI["PreviewImage\n(shared/preview/PreviewImage.tsx)"]
    PV["PreviewVideo\n(shared/preview/PreviewVideo.tsx)"]
    TC["ToastContainer\n(shared/ToastContainer.tsx)"]
    PTA["PendingTaskAffordance\n(shared/PendingTaskAffordance.tsx)"]
    SPH["StepPageHeader\n(shared/StepPageHeader.tsx)"]
    A11Y["a11y.ts"]
    AC["atelierCover.ts"]

    CV["ConsistencyVault\n(4.3.2)"]
    SBC["StoryboardComposer\n(4.3.4)"]
    VG["VideoGenerator\n(4.3.4)"]
    SFE["StoryboardFrameEditor\n(components/canvas/StoryboardFrameEditor.tsx)"]
    ShotCard["ShotCard\n(4.3.3)"]
    ProjectClient["ProjectClient\n(4.3)"]
    AppRoot["App Root (layout.tsx/Providers.tsx)"]
    ScriptProcessor["ScriptProcessor\n(4.3.1)"]
    ArtDirection["ArtDirection\n(4.3.1)"]
    Cast["Cast\n(4.3.2)"]
    StoryboardR2V["StoryboardR2V\n(4.3.3)"]
    VideoAssembly["VideoAssembly\n(4.3.4)"]
    AssetLibraryPage["AssetLibraryPage\n(4.6)"]
    ProjectCard["ProjectCard\n(4.6)"]
    SeriesDetailPage["SeriesDetailPage\n(4.6)"]
    PlaygroundPage["PlaygroundPage\n(4.5)"]

    CV --> VS
    CV --> VVS
    SFE --> VS
    SBC --> MSM
    VG --> PB
    VG --> MSM

    ShotCard --> PI
    ShotCard --> PV
    ShotCard --> PTA
    ShotCard --> AC

    ProjectClient --> TC
    ProjectClient --> SPH
    ProjectClient --> PI
    ProjectClient --> PV

    AppRoot --> TC
    AppRoot --> PI
    AppRoot --> PV

    ScriptProcessor --> SPH
    ArtDirection --> SPH
    Cast --> SPH
    StoryboardR2V --> SPH
    VideoAssembly --> SPH

    AssetLibraryPage --> PI
    AssetLibraryPage --> AC

    ProjectCard --> AC
    SeriesDetailPage --> AC

    PlaygroundPage --> PI
    PlaygroundPage --> PV

    A11Y -- "Used by various interactive components" --> UI_Elements["Interactive UI Elements"]
```
Sources:
- `frontend/src/components/common/VariantSelector.tsx`
- `frontend/src/components/common/VideoVariantSelector.tsx`
- `frontend/src/components/common/ModelSettingsModal.tsx`
- `frontend/src/components/modules/PromptBuilder.tsx`
- `frontend/src/components/shared/preview/PreviewImage.tsx`
- `frontend/src/components/shared/preview/PreviewVideo.tsx`
- `frontend/src/components/shared/ToastContainer.tsx`
- `frontend/src/components/shared/PendingTaskAffordance.tsx`
- `frontend/src/components/shared/StepPageHeader.tsx`
- `frontend/src/lib/a11y.ts`
- `frontend/src/lib/atelierCover.ts`
- `frontend/src/components/canvas/ShotCard.tsx` (inferred)
- `frontend/src/app/project/[projectId]/client.tsx` (inferred)
- `frontend/src/app/layout.tsx` (inferred)
- `frontend/src/components/modules/ScriptProcessor.tsx` (inferred)
- `frontend/src/components/modules/ArtDirection.tsx` (inferred)
- `frontend/src/components/modules/Cast.tsx` (inferred)
- `frontend/src/components/modules/StoryboardR2V.tsx` (inferred)
- `frontend/src/components/modules/VideoAssembly.tsx` (inferred)
- `frontend/src/app/library/page.tsx` (inferred)
- `frontend/src/components/projects/ProjectCard.tsx` (inferred)
- `frontend/src/app/series/[seriesId]/page.tsx` (inferred)
- `frontend/src/app/playground/page.tsx` (inferred)

---

# Page: Desktop Application and Packaging

# Desktop Application and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/ffmpeg
- build_mac.sh
- build_windows.ps1
- create_icon.sh
- icon.icns
- lumenx_top_left_screenshot.png
- main.py
- requirements.txt
- src-tauri/tauri.conf.json

</details>



This page provides an overview of how LumenX Studio is delivered as a desktop application. It details the two primary approaches: a modern solution leveraging the Tauri framework with a Python sidecar, and a legacy method using PyInstaller to bundle the application with a `pywebview` shell. This page serves as a high-level introduction, with detailed technical explanations provided in linked child pages.

## Architecture Overview

LumenX Studio offers two distinct desktop application architectures:

1.  **Tauri Shell with Python Sidecar (Modern Approach):** This is the preferred and actively developed method. The frontend is a Next.js application running within a Tauri shell, which communicates with a Python backend sidecar. This approach offers better native integration and performance.
2.  **PyInstaller + pywebview Bundle (Legacy Approach):** This method packages the entire application (FastAPI backend, Next.js frontend, and `pywebview` browser engine) into a single executable. While functional, it is considered legacy and is being phased out in favor of Tauri.

### Tauri Architecture

The Tauri application acts as a lightweight wrapper around the Next.js frontend. The Python backend runs as a separate process (a "sidecar") managed by Tauri. Communication between the frontend and backend occurs via Tauri's inter-process communication (IPC) mechanisms.

**Tauri Desktop Application Architecture**

```mermaid
graph TD
    subgraph "User's Operating System"
        TauriApp["Tauri Application (Rust)"]
        TauriApp -- "Manages" --> TauriWindow["Tauri Window (Webview2/WKWebView)"]
        TauriWindow -- "Loads Frontend" --> NextjsFrontend["Next.js Frontend"]
        TauriApp -- "Launches & Manages" --> PythonSidecar["Python Backend Sidecar"]
        NextjsFrontend -- "Tauri IPC" --> PythonSidecar
        PythonSidecar -- "FastAPI API" --> FastAPIApp["FastAPI Application"]
    end
```
Sources: [src-tauri/tauri.conf.json:1-55]()

### PyInstaller + pywebview Architecture (Legacy)

The legacy desktop application is a self-contained executable that embeds the FastAPI/uvicorn backend, the Next.js static frontend, and a `pywebview` window. The user interacts with a native-looking window that is essentially a local web application running on `127.0.0.1`.

**PyInstaller Desktop Application Architecture (Legacy)**

```mermaid
flowchart TD
    subgraph "OS Process (PyInstaller bundle)"
        main["main.py"]
        subgraph "Thread: server_thread (daemon)"
            uvicorn["uvicorn on 127.0.0.1:17177"]
            static["StaticFiles /static → static/"]
            api["FastAPI app (src/apps/comic_gen/api.py)"]
        end
        subgraph "Thread: main thread"
            webview["webview.create_window()"]
            wv2["WebView2 / WKWebView engine"]
        end
    end
    main --> uvicorn
    main --> webview
    uvicorn --> static
    uvicorn --> api
    webview -->|"HTTP GET 127.0.0.1:17177/static/index.html"| static
    wv2 -->|"fetch() API calls"| api
```
Sources: [main.py:79-148]()

## Tauri Shell

The Tauri shell provides a modern, performant, and secure way to package the LumenX Studio frontend as a native desktop application. It leverages Rust for the native shell and integrates with the Python backend as a sidecar process.

For detailed information on the Tauri configuration, Rust code, sidecar management, and build processes, see [Tauri Shell](#5.1).

## PyInstaller Builds (Legacy)

The legacy desktop application uses PyInstaller to bundle the Python backend and Next.js frontend into a single executable. `main.py` serves as the entry point, managing the embedded FastAPI server and the `pywebview` window.

### Application Entry Point (`main.py`)

The `main.py` script is the core of the PyInstaller-based desktop application. It handles environment setup, logging, starting the FastAPI backend with `uvicorn`, and launching the `pywebview` window.

**Key Responsibilities of `main.py`:**

*   **Path Resolution:** Determines if the application is running in a packaged environment (`sys._MEIPASS`) or development mode.
*   **User Data Directory:** Creates and switches to a user-specific data directory (`~/.lumen-x`) for logs and persistent storage.
*   **Logging:** Redirects standard output and error streams to a file (`app.log`) and the console using `TeeOutput`.
*   **Backend Server:** Starts the FastAPI application using `uvicorn` on `127.0.0.1:17177` in a separate thread. It also mounts the pre-built Next.js frontend as static files.
*   **Frontend Window:** Launches a `pywebview` window that loads the local web application served by the backend.
*   **Platform-Specifics:** Includes logic for checking and installing WebView2 Runtime on Windows.

For a detailed breakdown of `main.py` and its components, see [PyInstaller Builds (main.py, macOS, Windows)](#5.2).

Sources: [main.py:1-148]()

### macOS Packaging (`build_mac.sh`)

The `build_mac.sh` script automates the process of creating a macOS desktop application using PyInstaller. It handles frontend compilation, Python dependency installation, PyInstaller execution, and DMG creation.

**Key Steps:**

1.  **Frontend Build:** Compiles the Next.js frontend into static assets.
2.  **Python Environment:** Sets up a virtual environment and installs Python dependencies, including `pyinstaller`.
3.  **FFmpeg Bundling:** Copies the `ffmpeg` executable into the bundle.
4.  **PyInstaller Execution:** Uses `pyinstaller` to create a macOS `.app` bundle, including necessary hidden imports and data files.
5.  **DMG Creation:** Packages the `.app` into a `.dmg` installer using `hdiutil`.

For a comprehensive guide to the macOS build process, including icon handling and specific PyInstaller arguments, see [PyInstaller Builds (main.py, macOS, Windows)](#5.2).

Sources: [build_mac.sh:1-230](), [icon.icns:1-34](), [create_icon.sh:1-34]()

### Windows Packaging (`build_windows.ps1`)

The `build_windows.ps1` PowerShell script automates the Windows desktop application build process. It mirrors the macOS script's functionality but adapts to Windows-specific tools and conventions.

**Key Steps:**

1.  **Frontend Build:** Compiles the Next.js frontend.
2.  **Python Environment:** Sets up a virtual environment and installs Python dependencies.
3.  **FFmpeg Bundling:** Copies `ffmpeg.exe` into the bundle.
4.  **PyInstaller Execution:** Creates a single-file executable (`--onefile`) for Windows, managing hidden imports and platform-specific exclusions like `uvloop`.
5.  **WebView2 Runtime:** The `main.py` script includes logic to check for and optionally install the WebView2 Runtime, which is crucial for `pywebview` on Windows.

For an in-depth explanation of the Windows build process, including PowerShell commands and PyInstaller arguments, see [PyInstaller Builds (main.py, macOS, Windows)](#5.2).

Sources: [build_windows.ps1:1-226](), [main.py:99-109]()

## Docker Deployment

While primarily focused on desktop applications, LumenX Studio also supports Docker deployment for server-side or containerized environments. This involves separate Dockerfiles for the backend and frontend, along with `docker-compose` for orchestration.

For details on the Docker container topology, build arguments, and how frontend paths differ in Docker builds, see [Docker Deployment](#5.3).

---

# Page: Tauri Shell

# Tauri Shell

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- build_sidecar.sh
- build_tauri_mac.sh
- frontend/src/components/layout/GlobalSidebar.tsx
- frontend/src/components/layout/TauriMenuListener.tsx
- lumenx_top_left_screenshot.png
- src-tauri/Cargo.lock
- src-tauri/Cargo.toml
- src-tauri/capabilities/default.json
- src-tauri/icons/128x128.png
- src-tauri/icons/128x128@2x.png
- src-tauri/icons/256x256.png
- src-tauri/icons/32x32.png
- src-tauri/icons/512x512.png
- src-tauri/icons/512x512@2x.png
- src-tauri/icons/64x64.png
- src-tauri/icons/icon.icns
- src-tauri/icons/icon.png
- src-tauri/src/lib.rs
- src-tauri/src/main.rs
- src-tauri/src/menu.rs
- src-tauri/src/sidecar.rs
- src-tauri/tauri.conf.json

</details>



This page details the implementation of the LumenX Studio desktop application using Tauri, focusing on the `src-tauri` directory. It covers the Tauri configuration, Rust source code for the main application and sidecar management, menu definitions, and associated build scripts and assets. The Tauri shell provides a native desktop experience, integrating the Next.js frontend with a Python FastAPI backend.

## Tauri Configuration (`tauri.conf.json`)

The `tauri.conf.json` file [src-tauri/tauri.conf.json:1-55]() is the central configuration for the Tauri application. It defines application metadata, build processes, window properties, security settings, bundling options, and update mechanisms.

Key configurations include:
*   `productName`: "LumenX Studio" [src-tauri/tauri.conf.json:3]()
*   `version`: "1.2.1" [src-tauri/tauri.conf.json:4]()
*   `identifier`: "com.lumenx.studio" [src-tauri/tauri.conf.json:5]()
*   `build`:
    *   `frontendDist`: Points to the compiled Next.js frontend output directory `../frontend/out` [src-tauri/tauri.conf.json:7]().
    *   `devUrl`: Specifies the development server URL `http://localhost:3008` [src-tauri/tauri.conf.json:8]() for hot-reloading during development.
    *   `beforeBuildCommand`: Executes `cd frontend && TAURI_BUILD=true npm run build` [src-tauri/tauri.conf.json:9]() to build the frontend before the Tauri application.
    *   `beforeDevCommand`: Executes `cd frontend && npm run dev` [src-tauri/tauri.conf.json:10]() to start the frontend development server.
*   `app`:
    *   `macOSPrivateApi`: Enabled for macOS-specific features [src-tauri/tauri.conf.json:13]().
    *   `windows`: Defines the main window properties, including `title`, `width`, `height`, `minWidth`, `minHeight`, `decorations` (set to `true` but `titleBarStyle` is `Overlay` and `hiddenTitle` is `true` for custom titlebar styling) [src-tauri/tauri.conf.json:14-25]().
    *   `security`: Configures the Content Security Policy (CSP) to allow resources from `self`, `127.0.0.1`, `localhost`, and `https` for various content types [src-tauri/tauri.conf.json:27-28]().
*   `bundle`:
    *   `active`: `true` [src-tauri/tauri.conf.json:31]() to enable bundling.
    *   `targets`: Specifies `dmg` and `app` for macOS distribution [src-tauri/tauri.conf.json:32]().
    *   `icon`: Lists paths to various icon sizes and formats [src-tauri/tauri.conf.json:34-41]().
    *   `macOS`: Sets `minimumSystemVersion` to "12.0" [src-tauri/tauri.conf.json:43]().
    *   `externalBin`: Includes the Python backend executable `binaries/lumenx-backend` [src-tauri/tauri.conf.json:45]() as a sidecar.
*   `plugins`:
    *   `updater`: Configures the application updater with an endpoint pointing to GitHub releases [src-tauri/tauri.conf.json:48-53]().

Sources:
* `src-tauri/tauri.conf.json`

## Cargo Manifest (`Cargo.toml`)

The `Cargo.toml` file defines the Rust project's metadata and dependencies. For LumenX Studio, it specifies the `tauri` and `tauri-build` dependencies, along with other crates like `serde`, `reqwest`, `tokio`, and `open`.

```toml
[package]
name = "lumenx-studio"
version = "1.2.1"
description = "LumenX Studio"
authors = ["LumenX Team"]
license = ""
repository = "https://github.com/alibaba/lumenx"
edition = "2021"

[build-dependencies]
tauri-build = { version = "2.0.0-beta", features = [] }

[dependencies]
serde = { version = "1.0", features = ["derive"] }
serde_json = "1.0"
tauri = { version = "2.0.0-beta", features = ["tray-icon", "menu", "process-command", "shell-open", "os-all", "dialog-all", "webview-active-window", "window-all", "protocol-asset", "updater"] }
tauri-plugin-shell = { git = "https://github.com/tauri-apps/plugins-workspace", branch = "v2", features = ["rustls-tls"] }
tauri-plugin-notification = { git = "https://github.com/tauri-apps/plugins-workspace", branch = "v2" }
tauri-plugin-updater = { git = "https://github.com/tauri-apps/plugins-workspace", branch = "v2" }
tauri-plugin-process = { git = "https://github.com/tauri-apps/plugins-workspace", branch = "v2" }
tauri-plugin-dialog = { git = "https://github.com/tauri-apps/plugins-workspace", branch = "v2" }
reqwest = { version = "0.12", features = ["json"], default-features = false }
tokio = { version = "1", features = ["full"] }
open = "5.0.0"

[features]
# this feature is used for production builds or when `devPath` points to the filesystem
# DO NOT REMOVE `custom-protocol`
custom-protocol = ["tauri/custom-protocol"]
```
The `tauri` dependency includes several features such as `tray-icon`, `menu`, `process-command`, `shell-open`, `os-all`, `dialog-all`, `webview-active-window`, `window-all`, `protocol-asset`, and `updater` [src-tauri/Cargo.toml:15-15](). These features enable various functionalities like system tray integration, native menus, process execution, opening external links, OS-specific APIs, dialogs, window management, asset loading, and application updates.

Sources:
* `src-tauri/Cargo.toml`

## Main Rust Application (`lib.rs` and `main.rs`)

The core Tauri application logic resides in `src-tauri/src/lib.rs` and `src-tauri/src/main.rs`. The `main.rs` file simply calls the `run()` function from `lib.rs`.

### `lib.rs` Overview

The `lib.rs` file [src-tauri/src/lib.rs:1-149]() is the main entry point for the Tauri application. It handles:
*   **Sidecar Management**: Starts and manages the Python FastAPI backend as a sidecar process.
*   **API Proxy**: Provides IPC commands to proxy API requests from the frontend to the Python backend.
*   **Menu Handling**: Configures the native macOS menu bar and handles menu item events.
*   **Window Events**: Manages window events, including cleaning up the sidecar on application exit.
*   **Tauri Plugins**: Initializes various Tauri plugins for shell, notifications, updater, process management, and dialogs.

### API Proxy

The `api_proxy` command [src-tauri/src/lib.rs:28-65]() allows the frontend to communicate with the Python backend. It takes `method`, `path`, and an optional `body` as arguments, constructs an HTTP request to `http://127.0.0.1:17177` (the default address for the Python backend), and returns the `status` and `body` of the response. This abstracts the backend's network location from the frontend.

The `check_backend_health` command [src-tauri/src/lib.rs:68-79]() is used to verify if the Python backend is running and responsive by sending a GET request to the `/health` endpoint.

### Application Lifecycle and Setup

The `run()` function [src-tauri/src/lib.rs:82-149]() orchestrates the Tauri application.
1.  **Backend State**: An `AtomicBool` `backend_running` [src-tauri/src/lib.rs:83]() is used to signal the sidecar thread to stop when the application exits.
2.  **Plugin Initialization**: Several Tauri plugins are initialized [src-tauri/src/lib.rs:87-91]().
3.  **Menu Event Handling**: The `on_menu_event` handler [src-tauri/src/lib.rs:92-115]() listens for menu item clicks.
    *   For internal navigation (e.g., "Preferences", "New Project"), it uses `window.eval()` [src-tauri/src/lib.rs:95-107]() to update the frontend's hash-based routing.
    *   For external links (e.g., "Documentation", "Release Notes"), it uses the `open` crate to open URLs in the default browser [src-tauri/src/lib.rs:109-114]().
4.  **Setup Hook**: The `setup` hook [src-tauri/src/lib.rs:117-135]() performs initial setup:
    *   Builds and sets the native macOS menu bar using `menu::build_menu` [src-tauri/src/lib.rs:119-121]().
    *   Spawns a new thread to start the Python sidecar using `sidecar::start_backend` [src-tauri/src/lib.rs:131-133]().
5.  **Window Event Handling**: The `on_window_event` handler [src-tauri/src/lib.rs:137-141]() captures window destruction events to set `backend_running` to `false`, signaling the sidecar thread to terminate.
6.  **IPC Commands**: Registers the `api_proxy` and `check_backend_health` functions as IPC commands available to the frontend [src-tauri/src/lib.rs:143-146]().

### Frontend Integration for Custom Titlebar

The `GlobalSidebar` component in the frontend includes a `data-tauri-drag-region` attribute [frontend/src/components/layout/GlobalSidebar.tsx:87]() on its `aside` element, allowing the entire sidebar to act as a draggable region for the window. Additionally, a `tauri-titlebar-inset` div [frontend/src/components/layout/GlobalSidebar.tsx:90]() is conditionally rendered for Tauri, likely to accommodate macOS traffic lights.

#### Tauri Application Flow
```mermaid
graph TD
    A[Tauri Application Start] --> B{lib.rs::run()};
    B --> C[Initialize Tauri Plugins];
    B --> D[Setup Native Menu (menu.rs::build_menu)];
    B --> E[Spawn Sidecar Thread (sidecar.rs::start_backend)];
    B --> F[Register IPC Commands (api_proxy, check_backend_health)];
    B --> G[Listen for Menu Events];
    B --> H[Listen for Window Events];

    G -- "Internal Navigation" --> G1[window.eval() to update frontend hash];
    G -- "External Links" --> G2[open::that() in default browser];

    F -- "Frontend calls api_proxy" --> F1[reqwest::Client sends HTTP to 127.0.0.1:17177];
    F -- "Frontend calls check_backend_health" --> F2[reqwest::Client sends GET to /health];

    H -- "Window Destroyed" --> H1[Set backend_running to false];
    H1 --> E1[Sidecar thread terminates];

    E --> E2[Python FastAPI Backend];
    E2 -- "Serves API requests" --> F1;
    E2 -- "Responds to /health" --> F2;
```

Sources:
* `src-tauri/src/lib.rs`
* `src-tauri/src/main.rs`
* `frontend/src/components/layout/GlobalSidebar.tsx`

## Menu (`menu.rs` and `TauriMenuListener`)

The application defines a comprehensive native menu bar for macOS, configured in `src-tauri/src/menu.rs` [src-tauri/src/menu.rs:1-106](). This menu includes standard application, file, edit, view, window, and help menus.

### `menu.rs`

The `build_menu` function [src-tauri/src/menu.rs:6-106]() constructs the menu structure:
*   **App Menu**: Contains "About LumenX Studio", "Preferences", "Services", "Hide", "Hide Others", "Show All", and "Quit" items [src-tauri/src/menu.rs:9-27](). "Preferences" is a custom `MenuItem` with ID `preferences` and a keyboard shortcut `CmdOrCtrl+,` [src-tauri/src/menu.rs:17]().
*   **File Menu**: Includes "New Project", "Open Project...", and "Close Window" [src-tauri/src/menu.rs:30-40](). "New Project" and "Open Project" are custom `MenuItem`s with IDs `new_project` and `open_project` respectively, and associated shortcuts [src-tauri/src/menu.rs:35-36]().
*   **Edit Menu**: Standard "Undo", "Redo", "Cut", "Copy", "Paste", "Select All" items [src-tauri/src/menu.rs:43-56]().
*   **View Menu**: Provides "Zoom In", "Zoom Out", "Actual Size" (reset zoom), and "Fullscreen" options [src-tauri/src/menu.rs:59-69](). Zoom items are custom `MenuItem`s with IDs `zoom_in`, `zoom_out`, `zoom_reset` and shortcuts [src-tauri/src/menu.rs:64-66]().
*   **Window Menu**: Standard "Minimize", "Maximize", and "Close Window" items [src-tauri/src/menu.rs:73-82]().
*   **Help Menu**: Contains "Documentation", "Release Notes", and "Report Issue..." [src-tauri/src/menu.rs:86-95](). These are custom `MenuItem`s with IDs `docs`, `release_notes`, `report_issue` [src-tauri/src/menu.rs:91-94]().

The `lib.rs` `on_menu_event` handler [src-tauri/src/lib.rs:92-115]() processes clicks on these custom menu items. For internal actions like "Preferences" or "New Project", it directly manipulates the frontend's URL hash using `window.eval()` [src-tauri/src/lib.rs:95-107](). For external links like "Documentation", it uses the `open` crate to launch the default web browser [src-tauri/src/lib.rs:109-114]().

### `TauriMenuListener.tsx`

The frontend component `frontend/src/components/layout/TauriMenuListener.tsx` (not provided in full, but mentioned in the file list) would typically listen for Tauri events emitted by the Rust backend, potentially for menu actions that require more complex frontend state changes than simple hash navigation. However, based on the `lib.rs` implementation, most menu actions are handled directly by `window.eval()` for hash changes or `open::that()` for external links, suggesting `TauriMenuListener.tsx` might be for other types of events or a more complex menu interaction not fully detailed here.

Sources:
* `src-tauri/src/menu.rs`
* `src-tauri/src/lib.rs`
* `frontend/src/components/layout/TauriMenuListener.tsx`

## Sidecar (`sidecar.rs`, `build_sidecar.sh`, `build_tauri_mac.sh`)

The Python FastAPI backend runs as a sidecar process within the Tauri application. This setup is managed by `src-tauri/src/sidecar.rs` and supported by shell scripts.

### `sidecar.rs`

The `sidecar.rs` module (not provided in full, but mentioned in the file list) is responsible for launching and managing the Python backend executable. It likely contains the `start_backend` function called by `lib.rs` [src-tauri/src/lib.rs:132](). This function would typically:
1.  Locate the `lumenx-backend` executable, which is bundled as an `externalBin` in `tauri.conf.json` [src-tauri/tauri.conf.json:45]().
2.  Execute the backend process.
3.  Monitor the `backend_running` atomic boolean [src-tauri/src/lib.rs:83]() to know when to terminate the backend process.
4.  Handle stdout/stderr of the backend for logging or debugging.

### `build_sidecar.sh`

The `build_sidecar.sh` script (not provided in full, but mentioned in the file list) is crucial for preparing the Python backend for bundling with Tauri. It would typically:
1.  Activate a Python virtual environment.
2.  Install Python dependencies.
3.  Use PyInstaller to package the Python FastAPI application into a single executable.
4.  Place the resulting executable in the `src-tauri/binaries` directory, as specified by `tauri.conf.json`'s `externalBin` [src-tauri/tauri.conf.json:45]().

### `build_tauri_mac.sh`

The `build_tauri_mac.sh` script (not provided in full, but mentioned in the file list) automates the entire build process for macOS. It would typically:
1.  Call `build_sidecar.sh` to prepare the Python backend.
2.  Execute `npm run build` in the `frontend` directory (as specified by `beforeBuildCommand` in `tauri.conf.json` [src-tauri/tauri.conf.json:9]()).
3.  Run the Tauri build command (`cargo tauri build`) to compile the Rust application and bundle all assets, including the sidecar, into a `.app` and `.dmg` package.

#### Sidecar Build and Runtime Flow
```mermaid
graph TD
    A[Developer runs build_tauri_mac.sh] --> B[build_sidecar.sh];
    B --> C[PyInstaller packages Python Backend];
    C --> D[lumenx-backend executable placed in src-tauri/binaries];
    A --> E[Tauri build process starts];
    E -- "Reads tauri.conf.json" --> F[Bundles lumenx-backend as externalBin];
    E --> G[Bundles frontend/out];
    E --> H[Compiles Rust code];
    H --> I[LumenX Studio.app / .dmg created];

    J[User launches LumenX Studio.app] --> K[Tauri app starts (lib.rs::run)];
    K --> L[Spawns sidecar thread];
    L --> M[Executes src-tauri/binaries/lumenx-backend];
    M --> N[Python FastAPI Backend starts on 127.0.0.1:17177];
    K -- "Frontend requests" --> O[api_proxy IPC command];
    O --> N;
    K -- "App closes" --> P[Sidecar thread terminates backend];
```

Sources:
* `src-tauri/src/sidecar.rs`
* `build_sidecar.sh`
* `build_tauri_mac.sh`
* `src-tauri/tauri.conf.json`

## Capabilities (`capabilities/default.json`)

The `src-tauri/capabilities/default.json` file (not provided in full, but mentioned in the file list) defines the permissions and access rights granted to the Tauri application. This is a security feature of Tauri, ensuring the application only has access to necessary system resources. For LumenX Studio, this file would likely include permissions for:
*   `shell:allow-execute`: To run the Python sidecar executable.
*   `shell:allow-open`: To open external URLs in the browser.
*   `fs:allow-read`, `fs:allow-write`: For file system access, e.g., saving project data, exporting videos.
*   `http:allow-all`: To make HTTP requests to the local backend and potentially external APIs.
*   `window:allow-all`: For window management operations.
*   `notification:allow-all`: To display desktop notifications.
*   `process:allow-all`: For process management, especially for the sidecar.

Sources:
* `src-tauri/capabilities/default.json`

## Icon Asset Set

The application uses a set of icons for various sizes and platforms, as specified in `tauri.conf.json` [src-tauri/tauri.conf.json:34-41](). These icons are located in the `src-tauri/icons` directory.

The icon set includes:
*   `32x32.png` [src-tauri/icons/32x32.png]()
*   `128x128.png` [src-tauri/icons/128x128.png]()
*   `128x128@2x.png` [src-tauri/icons/128x128@2x.png]()
*   `256x256.png` (not provided in full)
*   `512x512.png` [src-tauri/icons/512x512.png]()
*   `512x512@2x.png` [src-tauri/icons/512x512@2x.png]()
*   `icon.icns` [src-tauri/icons/icon.icns]() (macOS icon bundle)
*   `icon.png` [src-tauri/icons/icon.png]() (generic icon, likely a larger size)

These assets ensure the application's icon displays correctly across different operating systems and display densities.

Sources:
* `src-tauri/tauri.conf.json`
* `src-tauri/icons/32x32.png`
* `src-tauri/icons/128x128.png`
* `src-tauri/icons/128x128@2x.png`
* `src-tauri/icons/512x512.png`
* `src-tauri/icons/512x512@2x.png`
* `src-tauri/icons/icon.icns`
* `src-tauri/icons/icon.png`

---

# Page: PyInstaller Builds (main.py, macOS, Windows)

# PyInstaller Builds (main.py, macOS, Windows)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- .pyinstaller-hooks/hook-dashscope.py
- .pyinstaller-hooks/hook-oss2.py
- bin/ffmpeg
- build.spec.template
- build_mac.sh
- build_windows.ps1
- create_icon.sh
- frontend/.eslintrc.json
- icon.icns
- main.py
- package.json
- requirements.txt
- src-tauri/binaries/lumenx-backend-aarch64-apple-darwin
- src-tauri/binaries/lumenx-backend-x86_64-apple-darwin
- src-tauri/build.rs
- src/utils/system_check.py

</details>



This page details the PyInstaller-based desktop application builds for LumenX Studio, focusing on the `main.py` entry point and the macOS and Windows packaging scripts. These builds provide a self-contained application experience, bundling the Python backend, frontend assets, and necessary dependencies into a single executable or application bundle.

## Application Entry Point: `main.py`

The `main.py` script serves as the entry point for the PyInstaller-packaged desktop application. It orchestrates the startup of the FastAPI backend and the pywebview frontend.

### Execution Environment

When packaged by PyInstaller, `main.py` detects this state via `sys.frozen` [main.py:8]().
- `application_path`: In a frozen environment, this is set to `sys._MEIPASS` [main.py:10](), which points to the temporary directory where PyInstaller extracts bundled files. In development, it's the script's directory [main.py:19]().
- `sys.path` modification: The script adds `sys._MEIPASS` and its `Resources` subdirectory to `sys.path` to ensure Python can find bundled modules and data [main.py:11-17]().

### User Data Directory

The application changes its current working directory to `~/.lumen-x` [main.py:27-29](). This directory is created if it doesn't exist and serves as the primary location for:
- User-specific data
- Configuration files
- Logs
- Webview storage

This ensures that application data is stored in a standard user-specific location, separate from the application's installation directory.

### Logging with `TeeOutput`

The `TeeOutput` class [main.py:38-56]() is a custom utility that redirects `sys.stdout` and `sys.stderr` to both a log file (`~/.lumen-x/logs/app.log`) and the original console output. This allows for persistent logging to a file while still displaying output in the console during development or when running the executable directly.

```mermaid
classDiagram
    class TeeOutput {
        -file_path: str
        -original_stream: IO
        +__init__(file_path, original_stream)
        +write(message: str)
        +flush()
        +isatty(): bool
    }
```
Sources: [main.py:38-56]()

The `setup_logging` function from `src.utils` is called after redirection to configure the standard logging system [main.py:76]().

### Backend Server (`uvicorn`)

The `run_server` function [main.py:79-91]() starts the FastAPI application (`src.apps.comic_gen.api.app`) using `uvicorn`.
- **Host and Port**: The server listens on `127.0.0.1:17177` [main.py:87-88](), ensuring it's only accessible locally.
- **Static Files**: The frontend's static assets (built into the `static/` directory) are mounted at the `/static` endpoint [main.py:80-81]().
- **Reloading**: `reload=False` is set for production builds [main.py:89]().
- **Platform-specific**: On Windows, `uvloop` is explicitly excluded in `build_windows.ps1` [build_windows.ps1:119]() because it's not supported.

```mermaid
graph TD
    A[main.py] --> B{threading.Thread(target=run_server)}
    B --> C[uvicorn.run(app, host="127.0.0.1", port=17177)]
    C --> D[FastAPI app from src.apps.comic_gen.api]
    D -- "/static" --> E[StaticFiles(directory="static")]
```
Sources: [main.py:79-91](), [build_windows.ps1:119]()

### Frontend Window (`pywebview`)

The `open_webview` function [main.py:94-140]() launches the graphical user interface using `pywebview`.
- **Delay**: A `time.sleep(2)` [main.py:96]() ensures the backend server has time to start before the webview attempts to connect.
- **WebView2 Runtime (Windows)**: On Windows, `ensure_webview2_runtime` from `src.utils.webview2_installer` is called to check for and potentially install the WebView2 Runtime [main.py:99-108](). This is crucial for `pywebview` to function correctly on Windows using the `edgechromium` GUI backend.
- **Window Configuration**: A `webview.create_window` call [main.py:112-119]() sets up the window title, initial URL (pointing to the local FastAPI server's static frontend), dimensions, and resizability.
- **Persistence**: `private_mode=False` and `storage_path=os.path.expanduser("~/.lumen-x/webview_storage")` [main.py:127-128]() are used to ensure that browser data like cookies and `localStorage` are persisted across sessions.
- **GUI Backend (Windows)**: On Windows, `gui='edgechromium'` is explicitly specified [main.py:124]() for better performance and compatibility.
- **Exit**: After the webview window is closed, `os._exit(0)` [main.py:139]() is called to terminate the entire application process.

```mermaid
graph TD
    A[main.py] --> F{threading.Thread(target=open_webview)}
    F --> G[time.sleep(2)]
    G --> H{sys.platform == 'win32'}
    H -- "True" --> I[ensure_webview2_runtime()]
    I --> J[webview.create_window(...)]
    H -- "False" --> J
    J --> K[webview.start(url="http://127.0.0.1:17177/static/index.html", ...)]
    K --> L[os._exit(0)]
```
Sources: [main.py:94-140]()

### `mimetypes` Configuration

Before starting the server, `mimetypes.add_type` calls [main.py:70-72]() are made to ensure that `.css` and `.js` files are served with the correct MIME types, which can be important for webview rendering.

Sources: [main.py:1-148]()

## PyInstaller Configuration and Hooks

PyInstaller uses `.spec` files and hooks to correctly bundle Python applications.

### `build.spec.template`

The `build.spec.template` file defines the PyInstaller build process. While not directly executed, the `build_mac.sh` and `build_windows.ps1` scripts construct their PyInstaller commands based on the principles outlined in such a template. Key aspects include:
- **`--name`**: Sets the name of the executable or application bundle.
- **`--windowed`**: Creates a GUI application without a console window.
- **`--add-data`**: Includes non-Python files and directories. For LumenX, this is crucial for bundling the `static/` frontend assets and the `src/` Python source code.
- **`--add-binary`**: Includes binary files like `ffmpeg`.
- **`--hidden-import`**: Explicitly tells PyInstaller to include modules that it might not detect through static analysis, especially those loaded dynamically (e.g., `uvicorn` submodules, `webview`, `starlette`, `fastapi`, and various Alibaba Cloud SDKs).
- **`--collect-all`**: A more aggressive way to collect all submodules and data files for a given package.

Sources: [build_mac.sh:113-154](), [build_windows.ps1:110-154]()

### PyInstaller Hooks

Custom hooks are used to ensure specific libraries are correctly bundled.
- **`hook-dashscope.py`**: This hook ensures that the `dashscope` library, used for AI model interactions, is fully included.
- **`hook-oss2.py`**: This hook handles the `oss2` library, which is Alibaba Cloud's SDK for Object Storage Service. It ensures all necessary components for OSS interaction are present.

These hooks are typically placed in a `.pyinstaller-hooks` directory and automatically discovered by PyInstaller.

Sources: [.pyinstaller-hooks/hook-dashscope.py](), [.pyinstaller-hooks/hook-oss2.py]()

## macOS Build Process (`build_mac.sh`)

The `build_mac.sh` script automates the creation of a macOS `.app` bundle and a `.dmg` installer.

### Frontend Build
The script first navigates to the `frontend/` directory and uses `yarn` or `npm` to build the Next.js frontend. The output is placed in the `static/` directory at the project root. The `frontend/.next` cache is then removed to prevent conflicts.
Sources: [build_mac.sh:11-43]()

### Python Environment Setup
It checks for `python3`, creates a virtual environment (`.venv`) if it doesn't exist, and activates it. Then, `pip` is upgraded, and dependencies from `requirements.txt` are installed, followed by `pyinstaller` itself.
Sources: [build_mac.sh:44-77]()

### FFmpeg Bundling
The script attempts to find `ffmpeg` in `bin/ffmpeg`. If not found, it tries to copy it from the system's `PATH` using `which ffmpeg`. If `ffmpeg` cannot be located, the script exits with an error. The bundled `ffmpeg` is made executable.
Sources: [build_mac.sh:83-101]()

### PyInstaller Execution
PyInstaller is invoked with various arguments:
- `--name "LumenX Studio"`
- `--windowed`
- `--icon=icon.icns` (if `icon.icns` exists)
- `--add-data "static:static"`: Bundles the frontend.
- `--add-data "src:src"`: Bundles the Python source.
- `--add-binary "bin/ffmpeg:."`: Bundles FFmpeg.
- Numerous `--hidden-import` and `--collect-all` flags to ensure all dependencies are included.
The entry point is `main.py`.
Sources: [build_mac.sh:102-154]()

### DMG Packaging
After PyInstaller creates the `.app` bundle in `dist/`, the script copies it to `dist_mac/`. It then uses `hdiutil` to create a `.dmg` file:
1. A temporary directory (`dist_mac/dmg_tmp`) is created.
2. The `.app` bundle is copied into this temporary directory.
3. An optional `运行APP前_先点我安装.sh` script is copied if present.
4. A symbolic link to `/Applications` is created within the temporary directory for easy drag-and-drop installation.
5. `hdiutil create` is used to generate the final `.dmg` from the temporary directory.
Sources: [build_mac.sh:161-223]()

```mermaid
graph TD
    A[Start build_mac.sh] --> B{Build Frontend (yarn/npm)}
    B --> C{Setup Python Venv & Install Dependencies}
    C --> D{Prepare FFmpeg (copy to bin/)}
    D --> E{Run PyInstaller}
    E -- Creates dist/LumenX Studio.app --> F{Copy to dist_mac/}
    F --> G{Create DMG (hdiutil)}
    G -- Includes .app, optional script, /Applications symlink --> H[dist_mac/LumenX Studio.dmg]
```
Sources: [build_mac.sh]()

## Windows Build Process (`build_windows.ps1` / `build_windows.bat`)

The `build_windows.ps1` (PowerShell) script performs a similar process for Windows. A `.bat` equivalent would follow the same logic.

### Frontend Build
Similar to macOS, the script builds the frontend using `yarn` or `npm` and places output in `static/`.
Sources: [build_windows.ps1:8-37]()

### Python Environment Setup
It checks for `python`, creates and activates a virtual environment (`.venv\Scripts\Activate.ps1`), installs `requirements.txt` dependencies, and then `pyinstaller`.
Sources: [build_windows.ps1:38-71]()

### FFmpeg Bundling
The script checks for `bin\ffmpeg.exe`. If not found, it attempts to copy `ffmpeg.exe` from the system `PATH`. If `ffmpeg` is not found, the script exits.
Sources: [build_windows.ps1:83-100]()

### PyInstaller Execution
PyInstaller is invoked with arguments tailored for Windows:
- `--name "TronComic"` (note the different app name compared to macOS)
- `--onefile`: Creates a single executable file.
- `--windowed`
- `--icon=icon.ico` (if `icon.ico` exists)
- `--add-data "static;static"`: Bundles the frontend.
- `--add-data "src;src"`: Bundles the Python source.
- `--add-binary "bin\ffmpeg.exe;."`: Bundles FFmpeg.
- `--exclude-module "uvloop"`: Explicitly excludes `uvloop` as it's not Windows-compatible.
- Numerous `--hidden-import` and `--collect-all` flags.
The entry point is `main.py`.
Sources: [build_windows.ps1:109-193]()

```mermaid
graph TD
    A[Start build_windows.ps1] --> B{Build Frontend (yarn/npm)}
    B --> C{Setup Python Venv & Install Dependencies}
    C --> D{Prepare FFmpeg (copy to bin/)}
    D --> E{Run PyInstaller}
    E -- Creates dist/TronComic.exe --> F{Copy to dist_windows/}
    F --> G[dist_windows/TronComic.exe]
```
Sources: [build_windows.ps1]()

## FFmpeg Bundling

Both macOS and Windows build scripts include `ffmpeg` as a bundled binary.
- **macOS**: `build_mac.sh` copies `ffmpeg` to `bin/ffmpeg` and uses `--add-binary "bin/ffmpeg:."` [build_mac.sh:117]().
- **Windows**: `build_windows.ps1` copies `ffmpeg.exe` to `bin\ffmpeg.exe` and uses `--add-binary "bin\ffmpeg.exe;."` [build_windows.ps1:118]().

At runtime, `src/utils/system_check.py`'s `get_ffmpeg_path()` function is designed to first look for a bundled `ffmpeg` within the PyInstaller environment (`sys._MEIPASS`) before falling back to the system `PATH` or common installation locations.
Sources: [src/utils/system_check.py:25-40]()

## WebView2 Installer (`webview2_installer.py`)

On Windows, `main.py` attempts to ensure the WebView2 Runtime is installed using `src.utils.webview2_installer.ensure_webview2_runtime()` [main.py:101](). This is critical for `pywebview` to use the Edge Chromium engine, which provides a modern and performant web rendering experience. If the runtime is not found or installation fails, a warning is printed, guiding the user to manually install it.
Sources: [main.py:99-108]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dockerignore
- Dockerfile.backend
- Dockerfile.frontend
- docker-compose.yml
- docker/nginx.conf
- frontend/.gitignore
- frontend/next.config.mjs
- frontend/package-lock.json
- frontend/package.json
- frontend/scripts/run-vitest.mjs
- frontend/src/__tests__/endpoint-config.test.ts
- frontend/src/components/modules/ScriptEditor/extensions/ShotBlock.ts
- frontend/vitest.config.mts
- frontend/vitest.ui.config.mts
- requirements-docker.txt

</details>



This page details how to deploy LumenX using Docker, focusing on the `docker-compose.yml` configuration, the `Dockerfile.backend` and `Dockerfile.frontend` build processes, the `requirements-docker.txt` dependencies, and the `docker/nginx.conf` setup. It covers the container topology, build arguments, and how frontend `basePath` and `distDir` settings are adjusted for Docker environments.

## Container Topology

The Docker deployment for LumenX utilizes two primary services: `backend` and `frontend`, orchestrated by `docker-compose.yml` [docker-compose.yml:1-28]().

The `backend` service runs the Python FastAPI application, exposing port `17177`. It mounts a local `output` directory into the container for persistent storage of generated assets [docker-compose.yml:13-13](). Environment variables, including `NO_PROXY` settings, are loaded from a `.env` file [docker-compose.yml:9-12]().

The `frontend` service builds and serves the Next.js application using Nginx. It exposes port `80` and depends on the `backend` service [docker-compose.yml:24-25](). Nginx is configured to serve static frontend files and proxy API requests to the `backend` container [docker/nginx.conf:1-67]().

```mermaid
graph TD
    User -->|HTTP/S Request| NginxFrontend["frontend (Nginx)"]
    NginxFrontend -->|Serve Static Files| FrontendApp["Next.js Frontend App"]
    NginxFrontend -->|Proxy API Requests (e.g., /projects, /upload)| BackendService["backend (FastAPI)"]
    BackendService -->|Reads/Writes| OutputVolume["/app/output (Persistent Volume)"]

    subgraph Docker Compose Services
        NginxFrontend
        BackendService
    end
```
Sources:
- [docker-compose.yml:1-28]()
- [docker/nginx.conf:1-67]()

## Backend Service

The `backend` service is built using `Dockerfile.backend`. This Dockerfile sets up a Python environment, installs dependencies from `requirements-docker.txt`, and runs the FastAPI application.

### `Dockerfile.backend`

The `Dockerfile.backend` uses a multi-stage build process.
1.  **Builder Stage**: It starts with a Python 3.11 base image, copies `requirements-docker.txt`, and installs the Python dependencies.
2.  **Runner Stage**: It then uses a smaller Python 3.11 slim-buster image, copies the installed dependencies and the application source code, and sets the entrypoint to run the FastAPI application using `uvicorn`.

```mermaid
graph TD
    A[Python 3.11 Base Image] --> B{Copy requirements-docker.txt}
    B --> C[Install Python Dependencies (pip)]
    C --> D[Python 3.11 Slim-Buster Image]
    D --> E{Copy Installed Dependencies}
    E --> F{Copy Application Source Code}
    F --> G[Set Working Directory /app]
    G --> H[Expose Port 17177]
    H --> I[CMD: uvicorn src.main:app --host 0.0.0.0 --port 17177]
```
Sources:
- `Dockerfile.backend`

### `requirements-docker.txt`

This file lists the Python packages required for the backend service when running in a Docker container. It typically includes core dependencies like `fastapi`, `uvicorn`, `pydantic`, and other project-specific libraries. This separation from `requirements.txt` allows for Docker-specific optimizations or different dependency versions if needed.

Sources:
- `requirements-docker.txt`

## Frontend Service

The `frontend` service is built using `Dockerfile.frontend` and served by Nginx.

### `Dockerfile.frontend`

The `Dockerfile.frontend` also uses a multi-stage build:
1.  **Builder Stage**: It uses a `node:20-alpine` image, copies `package.json` and `package-lock.json`, installs Node.js dependencies using `npm ci` [Dockerfile.frontend:6-7](), and then copies the rest of the frontend source code [Dockerfile.frontend:9-9](). Crucially, it sets `DOCKER_BUILD=true` [Dockerfile.frontend:13-13]() before running `npm run build` [Dockerfile.frontend:14-14](). This environment variable influences the Next.js build configuration.
2.  **Nginx Stage**: It uses an `nginx:alpine` image, copies the built frontend assets from the builder stage's `/app/out` directory to Nginx's web root `/usr/share/nginx/html` [Dockerfile.frontend:19-19](), and replaces the default Nginx configuration with `docker/nginx.conf` [Dockerfile.frontend:20-20]().

```mermaid
graph TD
    A[node:20-alpine Base Image] --> B{Copy package.json, package-lock.json}
    B --> C[npm ci (Install Node.js Dependencies)]
    C --> D{Copy Frontend Source Code}
    D --> E[Set ENV DOCKER_BUILD=true]
    E --> F[npm run build (Next.js Build)]
    F --> G[nginx:alpine Base Image]
    G --> H{Copy /app/out to /usr/share/nginx/html}
    H --> I{Copy docker/nginx.conf to /etc/nginx/conf.d/default.conf}
    I --> J[Expose Port 80]
    J --> K[CMD: nginx -g "daemon off;"]
```
Sources:
- [Dockerfile.frontend:1-24]()
- [Dockerfile.frontend:6-7]()
- [Dockerfile.frontend:9-9]()
- [Dockerfile.frontend:13-13]()
- [Dockerfile.frontend:14-14]()
- [Dockerfile.frontend:19-19]()
- [Dockerfile.frontend:20-20]()

### Frontend `basePath` and `distDir` in Docker Builds

The `frontend/next.config.mjs` file [frontend/next.config.mjs:1-47]() dynamically adjusts the Next.js build output based on environment variables.
When `DOCKER_BUILD` is set to `true` (as it is in `Dockerfile.frontend` [Dockerfile.frontend:13-13]()), the `nextConfig` object is configured as follows:
-   `output: 'export'` [frontend/next.config.mjs:12-12]() ensures a static HTML export.
-   `distDir: 'out'` [frontend/next.config.mjs:13-13]() specifies that the build output should be placed in the `out` directory within the `frontend` project. This `out` directory is then copied to the Nginx web root.
-   `basePath: undefined` [frontend/next.config.mjs:14-14]() and `assetPrefix: undefined` [frontend/next.config.mjs:15-15]() mean that the frontend assets are expected to be served from the root path (`/`), without any subpath prefix. This is suitable for Nginx serving directly from `/usr/share/nginx/html`.

This configuration differs from the default production build (`/static` basePath) and Tauri builds, ensuring the frontend assets are correctly located and referenced within the Dockerized Nginx environment.

Sources:
- [frontend/next.config.mjs:1-47]()
- [frontend/next.config.mjs:12-12]()
- [frontend/next.config.mjs:13-13]()
- [frontend/next.config.mjs:14-14]()
- [frontend/next.config.mjs:15-15]()
- [Dockerfile.frontend:13-13]()

## Nginx Configuration (`docker/nginx.conf`)

The `docker/nginx.conf` file [docker/nginx.conf:1-67]() configures Nginx to serve the frontend application and proxy API requests to the backend.

-   **Static File Serving**: The `location /` block [docker/nginx.conf:9-11]() uses `try_files` to serve static files from `/usr/share/nginx/html`. If a specific file or directory is not found, it falls back to `index.html`, enabling client-side routing for the Next.js application.
-   **API Proxying**: Multiple `location` blocks (e.g., `/projects`, `/files/`, `/upload`, `/tasks/`, `/video/`, `/voices`, `/config/`, `/docs`, `/openapi.json`) [docker/nginx.conf:14-66]() are configured to `proxy_pass` requests to the `backend` service running on port `17177`. This ensures that all API calls from the frontend are correctly routed to the backend container.
    -   `proxy_set_header Host $host;` and `proxy_set_header X-Real-IP $remote_addr;` [docker/nginx.conf:16-17]() are used to pass original host and client IP information to the backend.
    -   `client_max_body_size 100M;` [docker/nginx.conf:19-19]() is set for routes like `/projects` and `/upload` to allow larger request bodies, which is important for file uploads.

```mermaid
graph TD
    A[Incoming HTTP Request] --> B{Nginx Listener (Port 80)}
    B -- "Path: /" --> C{Serve Static Files from /usr/share/nginx/html}
    C --> D[Frontend HTML/JS/CSS]
    B -- "Path: /projects" --> E{Proxy Pass to backend:17177}
    B -- "Path: /files/" --> E
    B -- "Path: /tasks/" --> E
    B -- "Path: /upload" --> E
    B -- "Path: /video/" --> E
    B -- "Path: /voices" --> E
    B -- "Path: /config/" --> E
    B -- "Path: /docs" --> E
    B -- "Path: /openapi.json" --> E
    E --> F[Backend FastAPI Service]
```
Sources:
- [docker/nginx.conf:1-67]()
- [docker/nginx.conf:9-11]()
- [docker/nginx.conf:14-66]()
- [docker/nginx.conf:16-17]()
- [docker/nginx.conf:19-19]()

---

# Page: Development, Testing and Contribution

# Development, Testing and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/commands/lumenx-git-publish.md
- .claude/commands/lumenx-model-onboarding.md
- .codex/workflows/lumenx-git-publish.md
- .codex/workflows/lumenx-model-onboarding.md
- AGENTS.md
- CONTRIBUTING.md
- LICENSE
- [docs/images/LumenX Studio Banner.jpeg](docs/images/LumenX Studio Banner.jpeg)
- docs/images/architecture.svg
- scripts/check_workflow_parity.py
- scripts/git-hooks/install.sh
- scripts/git-hooks/pre-commit
- scripts/git-hooks/pre-push
- tests/test_pipeline.py

</details>



This page provides a high-level overview of the developer workflow for LumenX Studio, covering dependencies, build configuration, testing strategies, continuous integration, agent workflows, and contribution guidelines. Detailed information for each topic is provided in linked child pages.

---

## Dependencies and Build Configuration

LumenX Studio relies on both Python and Node.js ecosystems for its backend and frontend, respectively. The project's dependencies and build configurations are managed through standard tools.

For Python, dependencies are listed in `requirements.txt` and `pyproject.toml`. The frontend, built with Next.js, uses `package.json` for scripts and `next.config.mjs` for build-time configurations such as output export, `distDir`, `basePath`, proxy rewrites, and image patterns. TypeScript configurations are defined in `tsconfig.json` for path aliases, and `tailwind.config.ts` handles Tailwind CSS settings.

For details, see [Dependencies and Build Configuration](#6.1).

Sources: [CONTRIBUTING.md:28-29](), [CONTRIBUTING.md:136-138]()

---

## Testing and CI

LumenX Studio employs a comprehensive testing strategy across its backend and frontend components, integrated with a Continuous Integration (CI) pipeline to ensure code quality and stability.

The Python backend utilizes `pytest` for its test suite, covering critical areas such as the `ComicGenPipeline` [tests/test_pipeline.py:1-8](), series management, model catalog integrity, provider routing, media handling, FFmpeg path safety, video task recovery, and cross-phase interactions. In-package tests are also present for shared asset pools. The frontend uses `Vitest` for unit and integration testing, configured via `vitest.config.mts` and `vitest.ui.config.mts`, with a custom runner `run-vitest.mjs`. The CI process is orchestrated by GitHub Actions, specifically `backend-ci.yml`, which automates testing and deployment workflows.

For details, see [Testing and CI](#6.2).

Sources: [CONTRIBUTING.md:87-90](), [CONTRIBUTING.md:197-198](), [tests/test_pipeline.py:1-8]()

---

## Agent Workflows, Scripts and Git Hooks

LumenX Studio leverages AI coding agents and a suite of utility scripts and Git hooks to streamline development, enforce standards, and automate repetitive tasks.

The `AGENTS.md` file [AGENTS.md:1-4]() outlines conventions for AI agents like Codex CLI and Qoder, mirroring `CLAUDE.md` for consistent guidance. Specific workflows for agents are defined in `.claude/commands/` and `.codex/workflows/`, including `lumenx-model-onboarding` [AGENTS.md:34-37]() for integrating new models and `lumenx-git-publish` [AGENTS.md:20-23]() for managing GitHub contributions. The `scripts/` directory contains various utilities for building and validating the model catalog, performing OSS checks and migrations, ensuring workflow parity, and setting up development environments. Git hooks, installed via `scripts/git-hooks/install.sh` [scripts/git-hooks/install.sh:1-25](), enforce `pre-commit` [scripts/git-hooks/pre-commit:1-69]() and `pre-push` [scripts/git-hooks/pre-push:1-56]() checks, such as preventing direct pushes to `main` and scanning for sensitive data.

For details, see [Agent Workflows, Scripts and Git Hooks](#6.3).

### Agent Workflow Overview

This diagram illustrates the interaction between AI agents, their defined workflows, and the scripts/hooks that support them.

```mermaid
graph TD
    User[("Developer / User")] --> Request[("Request Action")]
    Request --> Agent[("AI Coding Agent (Codex/Qoder)")]
    Agent --> AGENTS_MD["AGENTS.md (Guidance)"]
    Agent --> WorkflowDef[(".codex/workflows/*.md")]
    WorkflowDef --> CommandDef[(".claude/commands/*.md")]
    CommandDef --> ScriptExec[("scripts/ Directory")]
    ScriptExec --> GitHooks[("scripts/git-hooks/")]

    subgraph "Key Workflows"
        W1[".codex/workflows/lumenx-model-onboarding.md"]
        W2[".codex/workflows/lumenx-git-publish.md"]
        W3[".codex/workflows/lumenx-build.md"]
    end

    subgraph "Scripts & Hooks"
        S1["scripts/build_model_catalog.py"]
        S2["scripts/validate_model_catalog.py"]
        S3["scripts/check_workflow_parity.py"]
        H1["scripts/git-hooks/pre-commit"]
        H2["scripts/git-hooks/pre-push"]
    end

    WorkflowDef --> W1
    WorkflowDef --> W2
    WorkflowDef --> W3
    ScriptExec --> S1
    ScriptExec --> S2
    ScriptExec --> S3
    GitHooks --> H1
    GitHooks --> H2

    H1 -- "Enforces standards before commit" --> GitCommit[("git commit")]
    H2 -- "Enforces standards before push" --> GitPush[("git push")]
    S3 -- "Ensures consistency" --> W1
    S3 -- "Ensures consistency" --> W2
    S3 -- "Ensures consistency" --> W3
    W1 -- "Updates" --> S1
    S1 -- "Validates" --> S2
    S2 -- "Generates" --> ModelCatalogJSON[("config/model_catalog/generated/model_catalog.json")]
    W2 -- "Guides" --> GitPush
    W2 -- "Guides" --> GitPR[("gh pr create")]
```
Sources: [AGENTS.md:1-161](), [.claude/commands/lumenx-git-publish.md:1-163](), [.claude/commands/lumenx-model-onboarding.md:1-232](), [.codex/workflows/lumenx-git-publish.md:1-187](), [.codex/workflows/lumenx-model-onboarding.md:1-230](), [scripts/check_workflow_parity.py:1-165](), [scripts/git-hooks/install.sh:1-27](), [scripts/git-hooks/pre-commit:1-69](), [scripts/git-hooks/pre-push:1-56]()

---

## Design Docs and Contribution Guide

The project maintains a comprehensive set of documentation, including design documents and a contribution guide, to facilitate understanding and collaboration.

The `docs/` directory houses various design plans, such as API references, model catalog design, R2V exploration, script editor research, playground roadmap, visual design specifications, and theming handoffs. The `CONTRIBUTING.md` file [CONTRIBUTING.md:1-336]() provides a detailed guide for external contributors, covering aspects like bug reporting, feature requests, code style, commit conventions, and the pull request process. Additionally, `LICENSE` [LICENSE:1-21](), `CHANGELOG.md`, and `USER_MANUAL.md` provide essential information regarding licensing, project changes, and user instructions.

For details, see [Design Docs and Contribution Guide](#6.4).

### Contribution Process Flow

This diagram outlines the typical steps a contributor follows, from setting up their environment to submitting a pull request.

```mermaid
graph TD
    A[("Start Contribution")] --> B{{"Fork & Clone Repository"}}
    B --> C{{"Set Up Dev Environment"}}
    C --> D{{"Create Feature Branch"}}
    D --> E{{"Make Code Changes"}}
    E --> F{{"Run Linters & Tests"}}
    F --> G{{"Commit Changes (Conventional Commits)"}}
    G --> H{{"Push to Fork"}}
    H --> I{{"Open Pull Request"}}
    I --> J{{"Address Review Feedback"}}
    J --> K{{"Merge to Main"}}

    subgraph "Pre-Commit Checks (scripts/git-hooks/pre-commit)"
        PC1["Check for sensitive files"]
        PC2["Check for sensitive content"]
        PC3["Check branch (no direct main commits)"]
    end

    subgraph "Pre-Push Checks (scripts/git-hooks/pre-push)"
        PP1["Check for direct main pushes"]
        PP2["Check for tracked sensitive files"]
    end

    subgraph "Quality Gates (CONTRIBUTING.md)"
        QG1["pytest"]
        QG2["black --check src/"]
        QG3["flake8 src/"]
        QG4["cd frontend && npm test"]
        QG5["cd frontend && npm run lint"]
    end

    E --> PC1
    E --> PC2
    E --> PC3
    G --> PP1
    G --> PP2
    F --> QG1
    F --> QG2
    F --> QG3
    F --> QG4
    F --> QG5
```
Sources: [CONTRIBUTING.md:1-336](), [LICENSE:1-21](), [scripts/git-hooks/pre-commit:1-69](), [scripts/git-hooks/pre-push:1-56]()

---

# Page: Dependencies and Build Configuration

# Dependencies and Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- bin/ffmpeg
- build_mac.sh
- build_windows.ps1
- create_icon.sh
- frontend/.gitignore
- frontend/next.config.mjs
- frontend/package-lock.json
- frontend/package.json
- frontend/scripts/run-vitest.mjs
- frontend/src/__tests__/endpoint-config.test.ts
- frontend/src/__tests__/i18n.test.ts
- frontend/src/__tests__/settings-store.test.ts
- frontend/src/components/Providers.tsx
- frontend/src/components/canvas/CreativeCanvas.tsx
- frontend/src/components/modules/ScriptEditor/extensions/ShotBlock.ts
- frontend/src/components/settings/SettingsControls.tsx
- frontend/src/store/settingsStore.ts
- frontend/tailwind.config.ts
- frontend/tsconfig.json
- frontend/vitest.config.mts
- frontend/vitest.ui.config.mts
- icon.icns
- main.py
- requirements.txt

</details>



This page documents the Python dependencies declared in `requirements.txt` and the frontend build configuration, including `package.json` scripts, `next.config.mjs`, `tsconfig.json` paths, and `tailwind.config.ts`. It details how these configurations support development, production, and desktop application builds (Tauri and PyInstaller).

---

## Python Dependencies

This section documents all Python runtime dependencies declared in `requirements.txt`. It covers the minimum version constraints, the subsystem each package serves, and notes on how each package is used within LumenX Studio's codebase.

For information about how these dependencies are installed during the macOS build process, see [build_mac.sh:60-70](). For the Windows build process, see [build_windows.ps1:59-64]().

### Dependency Overview

**Dependency-to-Subsystem Map**

```mermaid
graph LR
    subgraph "Web Framework"
        fastapi["fastapi"]
        uvicorn["uvicorn[standard]"]
        python_multipart["python-multipart"]
        starlette["starlette"]
    end

    subgraph "AI & Model APIs"
        dashscope["dashscope"]
        alibabacloud_video["alibabacloud-videoenhan20200320"]
        alibabacloud_tea_openapi["alibabacloud-tea-openapi"]
        alibabacloud_tea_util["alibabacloud-tea-util"]
    end

    subgraph "Data & Config"
        pydantic["pydantic"]
        pydantic_settings["pydantic-settings"]
        python_dotenv["python-dotenv"]
        pyyaml["pyyaml"]
        PyJWT["PyJWT"]
        defusedxml["defusedxml"]
    end

    subgraph "Storage & Network"
        oss2["oss2"]
        requests["requests"]
    end

    subgraph "Desktop Runtime"
        pywebview["pywebview"]
    end

    subgraph "Audio Processing"
        demucs["demucs"]
        soundfile["soundfile"]
    end

    fastapi --> uvicorn
    fastapi --> starlette
    fastapi --> python_multipart
```

Sources: [requirements.txt]()

### Runtime Dependencies

#### Web Framework

| Package | Min Version | Role |
|---|---|---|
| `fastapi` | 0.115.0 | HTTP API framework; defines all REST endpoints in `src/apps/comic_gen/api.py` |
| `uvicorn[standard]` | 0.30.0 | ASGI server; runs the FastAPI app on `127.0.0.1:17177` |
| `python-multipart` | 0.0.9 | Enables `multipart/form-data` file upload parsing in FastAPI routes |
| `starlette` | (transitive) | Powers FastAPI's routing and `StaticFiles` middleware used in `main.py` |

The `[standard]` extra for `uvicorn` pulls in `uvloop` (fast event loop on Unix) and `httptools` (fast HTTP parser). Both are referenced as `--hidden-import` entries in [build_mac.sh:146-148]() to ensure they are bundled by PyInstaller.

The ASGI application is started via `uvicorn.run` in the `run_server` function at [main.py:79-91](), binding to `127.0.0.1:17177`. `StaticFiles` from `starlette` is used to serve the compiled Next.js frontend from the `static/` directory.

Sources: [requirements.txt:1-4](), [main.py:79-91]()

#### AI and Model APIs

| Package | Min Version | Role |
|---|---|---|
| `dashscope` | 1.20.0 | Alibaba Cloud SDK for Qwen LLM calls, Wan image/video generation, and TTS |
| `alibabacloud-videoenhan20200320` | 1.0.0 | Alibaba Cloud Video Enhancement SDK; used for R2V (reference-to-video) generation |
| `alibabacloud-tea-openapi` | 0.3.0 | Alibaba Cloud OpenAPI base library; transitive dependency of `alibabacloud-videoenhan20200320` |
| `alibabacloud-tea-util` | 0.3.0 | Alibaba Cloud utility helpers; transitive dependency of `alibabacloud-videoenhan20200320` |

**`dashscope`** is the primary AI interface. It is used across three subsystems:

- **LLM integration**: Calls to `qwen-max` and `qwen-plus` models for script parsing, entity extraction, and prompt polishing.
- **Image generation**: Wan 2.5/2.6 T2I and I2I model calls.
- **Audio / TTS**: Text-to-speech synthesis.

**`alibabacloud-videoenhan20200320`** is used in the video generation subsystem specifically for the R2V (Reference-to-Video) workflow, where an existing video clip is used as a motion reference.

```mermaid
graph TD
    dashscope["dashscope SDK"]
    llm_py["src/apps/comic_gen/llm.py\n(ScriptProcessor)"]
    image_gen_py["src/apps/comic_gen/image_gen.py\n(WanxImageModel)"]
    tts_py["src/audio/tts.py"]
    video_gen_py["src/apps/comic_gen/video.py\n(WanxModel)"]
    alibabacloud_video["alibabacloud-videoenhan20200320"]

    dashscope --> llm_py
    dashscope --> image_gen_py
    dashscope --> tts_py
    alibabacloud_video --> video_gen_py
```

Sources: [requirements.txt:7-8](), [requirements.txt:20-23](), [build_mac.sh:139-142]()

#### Data Validation and Configuration

| Package | Min Version | Role |
|---|---|---|
| `pydantic` | 2.0.0 | Data model definition and validation for all API request/response types |
| `pydantic-settings` | 2.0.0 | Environment-variable-backed settings management |
| `defusedxml` | 0.7.1 | XML parsing library with security features to prevent XML-related vulnerabilities. |
| `python-dotenv` | 1.0.0 | Loads `.env` files into environment variables at startup |
| `pyyaml` | 6.0 | YAML parsing; used for configuration files and style preset data |
| `PyJWT` | 2.8.0 | JSON Web Token implementation for Python. |

**`pydantic`** (v2) is used extensively to define the full domain model: `Script`, `Character`, `Scene`, `Prop`, `StoryboardFrame`, `ImageAsset`, `ImageVariant`, `VideoTask`, `ArtDirection`, `ModelSettings`, and the `GenerationStatus` / `AspectRatio` enumerations.

**`python-dotenv`** reads the `.env` file at startup, populating `DASHSCOPE_API_KEY`, `ALIBABA_CLOUD_ACCESS_KEY_ID`, `ALIBABA_CLOUD_ACCESS_KEY_SECRET`, `OSS_BUCKET_NAME`, `OSS_ENDPOINT`, and `OSS_BASE_PATH`.

Sources: [requirements.txt:11-15](), [requirements.txt:19](), [build_mac.sh:143-145]()

#### Storage and Network

| Package | Min Version | Role |
|---|---|---|
| `oss2` | 2.18.0 | Alibaba Cloud Object Storage Service (OSS) client |
| `requests` | 2.31.0 | General-purpose HTTP client for polling AI task APIs and downloading generated assets |

**`oss2`** backs the `OSSImageUploader` class. It handles uploading reference images and generated assets to OSS, generating signed URLs for both display (2-hour TTL) and AI API calls (30-minute TTL).

**`requests`** is used in the image and video generation modules for direct HTTP calls to the Alibaba Cloud DashScope REST API — specifically for the asynchronous polling workflow where a task is submitted and then polled until completion.

Sources: [requirements.txt:17-18](), [requirements.txt:24-25]()

#### Audio Processing

| Package | Min Version | Role |
|---|---|---|
| `demucs` | 4.0.0 | Source separation for audio processing. |
| `soundfile` | 0.12.0 | Reads and writes sound files. |

These packages are used for advanced audio processing tasks, such as separating vocals from background music or handling various audio file formats.

Sources: [requirements.txt:28-29]()

#### Desktop Runtime

| Package | Min Version | Role |
|---|---|---|
| `pywebview` | 5.0.0 | Embeds a native OS web browser window to host the frontend |

**`pywebview`** is used exclusively in `main.py`. The `open_webview` function at [main.py:94-139]() creates a `webview.Window` pointing to `http://127.0.0.1:17177/static/index.html`. On Windows, the `edgechromium` GUI backend (Edge WebView2 Runtime) is used explicitly. On macOS, the default WebKit backend is used. Persistent `localStorage` data is stored at `~/.lumen-x/webview_storage`.

Sources: [requirements.txt:8](), [main.py:94-139](), [build_mac.sh:134]()

### Complete Dependency Table

| Package | Min Version | Category | Primary Consumer |
|---|---|---|---|
| `fastapi` | 0.115.0 | Web Framework | `src/apps/comic_gen/api.py` |
| `uvicorn[standard]` | 0.30.0 | Web Framework | `main.py` → `run_server()` |
| `python-multipart` | 0.0.9 | Web Framework | FastAPI file upload routes |
| `dashscope` | 1.20.0 | AI/ML | `llm.py`, `image_gen.py`, `tts.py` |
| `pywebview` | 5.0.0 | Desktop | `main.py` → `open_webview()` |
| `pydantic` | 2.0.0 | Data Validation | `src/apps/comic_gen/models.py` |
| `pydantic-settings` | 2.0.0 | Data Validation | Settings classes |
| `defusedxml` | 0.7.1 | Data Processing | XML security |
| `python-dotenv` | 1.0.0 | Utilities | Startup env loading |
| `requests` | 2.31.0 | Utilities | `image_gen.py`, `video.py` |
| `pyyaml` | 6.0 | Utilities | Config and preset files |
| `PyJWT` | 2.8.0 | Utilities | Token handling |
| `alibabacloud-videoenhan20200320` | 1.0.0 | Cloud Services | `video.py` (R2V mode) |
| `alibabacloud-tea-openapi` | 0.3.0 | Cloud Services | Transitive (video SDK) |
| `alibabacloud-tea-util` | 0.3.0 | Cloud Services | Transitive (video SDK) |
| `oss2` | 2.18.0 | Cloud Services | `oss_utils.py` |
| `demucs` | 4.0.0 | Audio Processing | `audio.py` |
| `soundfile` | 0.12.0 | Audio Processing | `audio.py` |

Sources: [requirements.txt]()

### PyInstaller Hidden Imports

When the application is packaged for desktop distribution, PyInstaller must be told about packages that are loaded dynamically and would otherwise be missed by its static analysis. The following packages from `requirements.txt` appear as explicit `--hidden-import` entries in [build_mac.sh:120-150]() and [build_windows.ps1:120-150]():

- `webview` (pywebview)
- `fastapi`, `starlette`, `starlette.staticfiles`
- `pydantic`
- `dashscope`
- `oss2`
- `alibabacloud_videoenhan20200320`, `alibabacloud_tea_openapi`, `alibabacloud_tea_util`
- `yaml` (pyyaml)
- `dotenv` (python-dotenv)
- `requests`
- `multipart` (python-multipart)
- `uvicorn` (plus sub-modules: `uvicorn.logging`, `uvicorn.loops`, `uvicorn.protocols`, etc.)
- `httptools`, `uvloop` (installed via `uvicorn[standard]`)

Sources: [build_mac.sh:120-154](), [build_windows.ps1:120-150]()

---

## Frontend Dependencies and Build Configuration

This section details the frontend's `package.json` scripts, `next.config.mjs` for Next.js build configuration, `tsconfig.json` for TypeScript paths, and `tailwind.config.ts` for Tailwind CSS setup.

### `package.json` Scripts

The `frontend/package.json` file defines various scripts for development, building, linting, and testing the Next.js application.

| Script Name | Command | Purpose |
|---|---|---|
| `dev` | `node ./scripts/run-next-dev.mjs` | Starts the Next.js development server. |
| `build` | `next build` | Builds the Next.js application for production. |
| `start` | `next start` | Starts the Next.js production server after building. |
| `lint` | `next lint` | Runs ESLint to check for code quality issues. |
| `typecheck` | `node ./scripts/typecheck.mjs` | Runs TypeScript compiler to check for type errors. |
| `test` | `node ./scripts/run-vitest.mjs` | Runs Vitest unit tests. |
| `test:ui` | `node ./scripts/run-vitest.mjs --config vitest.ui.config.mts` | Runs Vitest tests with a UI for interactive debugging. |
| `test:all` | `npm run test && npm run test:ui` | Runs both unit and UI tests. |
| `check:colors` | `node ./scripts/check-playground-colors.mjs` | Custom script to check for hardcoded colors in the playground module. |

These scripts are invoked during development and CI/CD pipelines. For example, `npm run build` is called by the PyInstaller build scripts for macOS ([build_mac.sh:30]()) and Windows ([build_windows.ps1:27]()) to compile the frontend assets.

Sources: [frontend/package.json:5-14]()

### `next.config.mjs`

The `frontend/next.config.mjs` file configures Next.js for different deployment targets: development, production (static export), Docker, and Tauri desktop applications.

```mermaid
graph TD
    A[next.config.mjs] --> B{isProd?}
    B -- Yes --> C{isTauri?}
    C -- Yes --> D[output: 'export', distDir: 'out', basePath: undefined]
    C -- No --> E{isDocker?}
    E -- Yes --> F[output: 'export', distDir: 'out', basePath: undefined]
    E -- No --> G[output: 'export', distDir: '../static', basePath: '/static']
    B -- No --> H[output: undefined, distDir: undefined, basePath: undefined]

    A --> I[rewrites: Dev proxy to BACKEND_URL]
    A --> J[eslint: ignoreDuringBuilds]
    A --> K[typescript: ignoreBuildErrors]
    A --> L[images: unoptimized, remotePatterns]

    style L fill:#f9f,stroke:#333,stroke-width:2px
```
Next.js Configuration Logic
Sources: [frontend/next.config.mjs:1-45]()

#### Output and Path Configuration

The `output`, `distDir`, and `basePath` properties are dynamically set based on environment variables:

- `isProd`: `process.env.NODE_ENV === 'production'` [frontend/next.config.mjs:2]()
- `isDocker`: `process.env.DOCKER_BUILD === 'true'` [frontend/next.config.mjs:3]()
- `isTauri`: `process.env.TAURI_BUILD === 'true'` [frontend/next.config.mjs:4]()

| Scenario | `output` | `distDir` | `basePath` | `assetPrefix` | Notes |
|---|---|---|---|---|---|
| **Development** | `undefined` | `undefined` | `undefined` | `undefined` | Standard Next.js dev server. |
| **Production (Default)** | `'export'` | `'../static'` | `'/static'` | `'/static'` | For web deployment, assets are exported to `../static/` and served under `/static/`. |
| **Tauri Build** | `'export'` | `'out'` | `undefined` | `undefined` | Frontend assets are exported to `frontend/out/` and loaded via Tauri's custom protocol, so no `basePath` is needed. |
| **Docker Build** | `'export'` | `'out'` | `undefined` | `undefined` | Frontend assets are exported to `frontend/out/` and served by Nginx in the Docker container, so no `basePath` is needed. |

Sources: [frontend/next.config.mjs:12-14]()

#### Rewrites (Development Proxy)

In development mode (`isProd` is false), `next.config.mjs` configures a proxy rewrite rule:
- Requests to `/api-proxy/:path*` are redirected to the `BACKEND_URL` (default `http://localhost:17177`) [frontend/next.config.mjs:17-23](). This is crucial for avoiding CORS issues when the frontend and backend run on different ports during development.

#### ESLint and TypeScript

- `eslint.ignoreDuringBuilds: true`: Disables ESLint checks during the Next.js build process [frontend/next.config.mjs:25-27]().
- `typescript.ignoreBuildErrors: true`: Ignores TypeScript errors during the Next.js build process [frontend/next.config.mjs:28-30](). This allows for faster builds, but type checking should still be performed separately using `npm run typecheck`.

#### Image Configuration

- `images.unoptimized: true`: Disables Next.js Image Optimization, which is often not needed or desired for static exports or desktop apps [frontend/next.config.mjs:32]().
- `images.remotePatterns`: Defines allowed remote image sources [frontend/next.config.mjs:33-43]().
    - `https://placehold.co`: For placeholder images.
    - `http://localhost:17177`: Allows images served directly from the local backend API.

Sources: [frontend/next.config.mjs:25-43]()

### `tsconfig.json`

The `frontend/tsconfig.json` file configures the TypeScript compiler for the frontend project. Key configurations include:

- `paths`: Defines module alias mappings, simplifying imports. For example, `@/*` maps to `src/*` [frontend/tsconfig.json:10-11](). This allows imports like `import { useSettingsStore } from '@/store/settingsStore';` [frontend/src/components/Providers.tsx:5]() instead of relative paths.

Sources: [frontend/tsconfig.json]()

### `tailwind.config.ts`

The `frontend/tailwind.config.ts` file configures Tailwind CSS, defining custom themes, colors, fonts, and other utility classes.

#### Dark Mode

- `darkMode: 'class'`: Enables dark mode based on the presence of a `class="dark"` on the `<html>` element [frontend/tailwind.config.ts:4](). The theme is managed by `useSettingsStore` and applied to the `<html>` element in `frontend/src/components/Providers.tsx` [frontend/src/components/Providers.tsx:18-22]().

#### Content Paths

- `content`: Specifies files where Tailwind should look for class names to generate CSS [frontend/tailwind.config.ts:5-9](). This includes all pages, components, and app files.

#### Extended Theme

The `theme.extend` section customizes Tailwind's default theme:

- **Colors**: Defines a comprehensive set of CSS variables for colors, allowing for dynamic theming. These variables are set in `globals.css` per theme preset (e.g., `atelier-dark`, `brand-light`).
    - Semantic tokens like `background`, `foreground`, `primary`, `accent`, and `status-*` are defined [frontend/tailwind.config.ts:12-54]().
    - Status colors (`status-pending-fg`, `status-completed-bg`, etc.) provide a consistent visual language for pipeline stages [frontend/tailwind.config.ts:36-53]().
- **Font Families**: Custom fonts are defined using CSS variables:
    - `sans`: `var(--font-inter)`
    - `mono`: `var(--font-jetbrains-mono)`
    - `display`: `var(--font-display)`, `var(--font-space-grotesk)`
    These are loaded via Next.js Font optimization.
    Sources: [frontend/tailwind.config.ts:55-59]()
- **Font Sizes**: A 3-tier type scale is defined for consistency across the UI, especially in the Storyboard R2V workbench [frontend/tailwind.config.ts:60-77]().
    - `chrome-sm`, `chrome`: Terminal-aesthetic uppercase tracking for metadata.
    - `body-sm`, `body`: Inter regular for input values and general text.
    - `display-sm`, `display`: Space Grotesk semibold for primary CTAs and headings.
- **Transition Timing Functions**: Custom easing functions are defined:
    - `out-quart`: `cubic-bezier(0.22, 1, 0.36, 1)`
    - `out-expo`: `cubic-bezier(0.16, 1, 0.3, 1)`
    These provide consistent animation curves across the application [frontend/tailwind.config.ts:78-83]().
- **Transition Durations**: Three motion tokens are defined for consistent animation speeds:
    - `fast`: `150ms` (state feedback)
    - `base`: `250ms` (enter/exit)
    - `slow`: `400ms` (orchestrated reveals)
    Sources: [frontend/tailwind.config.ts:84-90]()
- **Keyframes and Animation**: A `shimmer` keyframe and animation are defined for loading states or visual effects [frontend/tailwind.config.ts:91-100]().
- **Background Images**: Extends default background image utilities [frontend/tailwind.config.ts:101-105]().

Sources: [frontend/tailwind.config.ts:10-105]()

#### Tailwind CSS Color Mapping
```mermaid
graph TD
    A[tailwind.config.ts] --> B{theme.extend.colors}
    B --> C[background: "var(--color-bg-base)"]
    B --> D[foreground: "var(--color-text-primary)"]
    B --> E[primary: "var(--color-primary)"]
    B --> F[status-pending-fg: "var(--color-status-pending-fg)"]
    B --> G[... many more semantic colors ...]

    H[globals.css] --> I{Theme Presets}
    I --> J[html.atelier-dark]
    J --> K[--color-bg-base: #050508;]
    J --> L[--color-text-primary: #E0E0E0;]
    J --> M[--color-primary: #646CFF;]
    J --> N[--color-status-pending-fg: #FFD700;]

    I --> O[html.brand-light]
    O --> P[--color-bg-base: #FFFFFF;]
    O --> Q[--color-text-primary: #333333;]
    O --> R[--color-primary: #007BFF;]
    O --> S[--color-status-pending-fg: #FFA500;]

    T[frontend/src/components/Providers.tsx] --> U[useSettingsStore]
    U --> V[theme state]
    V --> W[document.documentElement.classList.add(theme)]

    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style P fill:#ccf,stroke:#333,stroke-width:2px
    style Q fill:#ccf,stroke:#333,stroke-width:2px
    style R fill:#ccf,stroke:#333,stroke-width:2px
    style S fill:#ccf,stroke:#333,stroke-width:2px
```
Tailwind CSS Theming with CSS Variables
Sources: [frontend/tailwind.config.ts:12-54](), [frontend/src/components/Providers.tsx:18-22]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/backend-ci.yml
- dev.bat
- frontend/.gitignore
- frontend/next.config.mjs
- frontend/package-lock.json
- frontend/package.json
- frontend/scripts/run-vitest.mjs
- frontend/src/__tests__/endpoint-config.test.ts
- frontend/src/__tests__/interactive-polish.test.ts
- frontend/src/components/modules/ScriptEditor/extensions/ShotBlock.ts
- frontend/vitest.config.mts
- frontend/vitest.ui.config.mts
- scripts/dev-setup.js
- scripts/start-backend.js
- src/apps/comic_gen/test_shared_asset_channels.py
- src/apps/comic_gen/test_shared_asset_pool.py
- tests/test_cross_phase.py
- tests/test_model_catalog.py

</details>



This page details the testing infrastructure and Continuous Integration (CI) processes within the LumenX codebase. It covers the Python backend's pytest suite, the frontend's Vitest setup, and the GitHub Actions workflow that automates these tests. The goal is to ensure code quality, prevent regressions, and maintain a robust development pipeline.

## Backend Testing with Pytest

The Python backend utilizes `pytest` for its test suite, located primarily in the `tests/` directory. These tests cover various critical components and functionalities of the backend.

### Pytest Suite Overview

The `tests/` directory contains several modules, each focusing on a specific area of the backend:

*   **`tests/test_pipeline.py`**: This module likely contains tests for the core `ComicGenPipeline` [src/apps/comic_gen/pipeline.py]() and its orchestrating logic, including task recovery mechanisms.
*   **`tests/test_series.py`**: Tests related to the `Series` [src/apps/comic_gen/models.py]() and `Episode` [src/apps/comic_gen/models.py]() management, ensuring proper persistence and relationships.
*   **`tests/test_model_catalog.py`**: Validates the structure, content, and generation of the `model_catalog.json` [tests/test_model_catalog.py:15]() from the YAML definitions. It ensures that model definitions are consistent and correctly processed.
*   **`tests/test_provider_routing_media.py`**: Focuses on the `src/utils/provider_registry.py` [src/utils/provider_registry.py]() and `src/utils/provider_media.py` [src/utils/provider_media.py]() logic, verifying how different AI providers are selected, how media references are handled (e.g., URL vs. base64 vs. OSS), and credential resolution.
*   **`tests/test_ffmpeg_path_safety.py`**: Ensures that FFmpeg commands are constructed safely, preventing command injection vulnerabilities and handling file paths correctly.
*   **`tests/test_video_task_recovery.py`**: Verifies the backend's ability to recover and resume video generation tasks after unexpected interruptions.
*   **`tests/test_cross_phase.py`**: These are integration tests that span multiple development phases (Phase 1: core pipeline, Phase 2: interactive polish, Phase 3: Series architecture). They validate critical cross-cutting concerns like `PromptConfig` [src/apps/comic_gen/models.py]() fallback, asset resolution across `Series` and `Episode` [src/apps/comic_gen/models.py()](), and `ModelSettings` [src/apps/comic_gen/models.py()]() inheritance [tests/test_cross_phase.py:1-9]().

### In-Package Tests for Shared Asset Pools

Beyond the main `tests/` directory, specific modules within `src/apps/comic_gen/` contain their own focused tests for the shared asset pool functionality:

*   **`src/apps/comic_gen/test_shared_asset_channels.py`**: This module tests the "feeding channels" of the shared asset pool. It covers CRUD operations for library assets (`character`, `scene`, `prop`), the `promote_asset_to_library` function (which deep-copies assets from projects/series to the global pool), and the behavior of `create_project` when linked to a series [src/apps/comic_gen/test_shared_asset_channels.py:1-10](). These tests use a bare `ComicGenPipeline` instance to avoid real I/O side effects [src/apps/comic_gen/test_shared_asset_channels.py:10-12]().
*   **`src/apps/comic_gen/test_shared_asset_pool.py`**: This module focuses on the "global shared asset pool" foundation, specifically the three-layer asset resolution (Episode > Series > Global) and how assets are sourced. It verifies `resolve_episode_assets` correctly folds in the global library, `_find_asset_with_source` identifies global assets, and `_save_after_asset_mutation` persists changes only to `library_assets.json` for global assets. It also includes backward compatibility checks for an empty global library and an integration check for `GET /projects/{id}` via FastAPI's `TestClient` [src/apps/comic_gen/test_shared_asset_pool.py:1-26](). Similar to `test_shared_asset_channels.py`, these tests use a bare `ComicGenPipeline` to ensure hermeticity [src/apps/comic_gen/test_shared_asset_pool.py:90-105]().

#### Diagram: Shared Asset Pool Test Structure

```mermaid
graph TD
    subgraph "Backend Tests (Python)"
        A["tests/"]
        B["src/apps/comic_gen/"]
    end

    subgraph "Pytest Modules"
        A --> A1["test_pipeline.py"]
        A --> A2["test_series.py"]
        A --> A3["test_model_catalog.py"]
        A --> A4["test_provider_routing_media.py"]
        A --> A5["test_ffmpeg_path_safety.py"]
        A --> A6["test_video_task_recovery.py"]
        A --> A7["test_cross_phase.py"]
    end

    subgraph "In-Package Shared Asset Pool Tests"
        B --> B1["test_shared_asset_channels.py"]
        B --> B2["test_shared_asset_pool.py"]
    end

    A3 -- "Validates" --> C["config/model_catalog/"]
    A4 -- "Tests" --> D["src/utils/provider_registry.py"]
    A4 -- "Tests" --> E["src/utils/provider_media.py"]
    A7 -- "Integrates" --> F["src/apps/comic_gen/pipeline.py"]
    A7 -- "Integrates" --> G["src/apps/comic_gen/models.py"]

    B1 -- "Tests CRUD, Promote" --> H["ComicGenPipeline.create_library_asset()"]
    B1 -- "Tests CRUD, Promote" --> I["ComicGenPipeline.promote_asset_to_library()"]
    B2 -- "Tests Resolution Logic" --> J["ComicGenPipeline.resolve_episode_assets()"]
    B2 -- "Tests Resolution Logic" --> K["ComicGenPipeline._find_asset_with_source()"]
    B2 -- "Tests Persistence" --> L["ComicGenPipeline._save_after_asset_mutation()"]
    B2 -- "Tests Persistence" --> M["output/library_assets.json"]

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style A1 fill:#bbf,stroke:#333,stroke-width:2px
    style A2 fill:#bbf,stroke:#333,stroke-width:2px
    style A3 fill:#bbf,stroke:#333,stroke-width:2px
    style A4 fill:#bbf,stroke:#333,stroke-width:2px
    style A5 fill:#bbf,stroke:#333,stroke-width:2px
    style A6 fill:#bbf,stroke:#333,stroke-width:2px
    style A7 fill:#bbf,stroke:#333,stroke-width:2px
    style B1 fill:#bbf,stroke:#333,stroke-width:2px
    style B2 fill:#bbf,stroke:#333,stroke-width:2px
```
Sources: [tests/test_model_catalog.py:1-17](), [tests/test_cross_phase.py:1-9](), [src/apps/comic_gen/test_shared_asset_channels.py:1-12](), [src/apps/comic_gen/test_shared_asset_pool.py:1-26]()

## Frontend Testing with Vitest

The frontend uses `Vitest` for its unit and integration tests.

### Vitest Configuration

*   **`frontend/vitest.config.mts`**: This is the primary configuration file for Vitest. It defines the test environment (`node`), specifies the files to include in the test run (e.g., `src/__tests__/**/*.test.ts`, `src/__tests__/**/*.test.tsx`), and sets up `vitest.setup.ts` for any global test setup. It also configures path aliases, mapping `@` to `frontend/src` [frontend/vitest.config.mts:1-23]().
*   **`frontend/vitest.ui.config.mts`**: This configuration is specifically for running Vitest in UI mode, which provides an interactive interface to view test results. It likely extends or modifies the base `vitest.config.mts` for UI-specific settings.
*   **`frontend/scripts/run-vitest.mjs`**: This script is used to execute Vitest tests. It's referenced in `package.json` for the `test` and `test:ui` commands [frontend/package.json:11-12]().

### Frontend Test Files

Frontend tests are typically located in the `src/__tests__/` directory. An example is `frontend/src/__tests__/endpoint-config.test.ts`, which tests the logic for the `EnvConfig` dialog and settings. This includes:

*   Provider-mode aware validation of required fields.
*   Transformations of `endpoint_overrides` state.
*   Normalization of API responses.
*   Behavior of the `canClose` function for required dialogs [frontend/src/__tests__/endpoint-config.test.ts:1-7]().

#### Diagram: Frontend Testing Workflow

```mermaid
graph TD
    A["Developer runs 'npm run test' or 'npm run test:ui'"] --> B["frontend/scripts/run-vitest.mjs"]
    B -- "Executes Vitest" --> C["Vitest CLI"]
    C -- "Uses config" --> D["frontend/vitest.config.mts"]
    C -- "Uses config (for UI mode)" --> E["frontend/vitest.ui.config.mts"]
    D -- "Defines test environment, includes" --> F["src/__tests__/**/*.test.ts"]
    D -- "Defines test environment, includes" --> G["src/__tests__/**/*.test.tsx"]
    F -- "Example: Tests EnvConfig logic" --> H["frontend/src/__tests__/endpoint-config.test.ts"]
    G -- "Example: Tests UI components" --> I["frontend/src/__tests__/interactive-polish.test.ts"]
    H -- "Tests functions like" --> J["validateRequiredFields()"]
    H -- "Tests functions like" --> K["normalizeApiResponse()"]
    H -- "Tests functions like" --> L["computeCanClose()"]
```
Sources: [frontend/package.json:11-12](), [frontend/vitest.config.mts:1-23](), [frontend/src/__tests__/endpoint-config.test.ts:1-7]()

## Continuous Integration with GitHub Actions

The project uses GitHub Actions for Continuous Integration, specifically for the backend.

### `backend-ci.yml` Workflow

The `.github/workflows/backend-ci.yml` file defines the CI workflow for the backend.

*   **Trigger**: The workflow runs on `pull_request` events targeting the `main` branch and on `push` events to the `main` branch [backend-ci.yml:16-20](). This ensures that all proposed changes are validated before merging and that the `main` branch remains stable.
*   **Job**: A single job named `backend-tests` is defined, which runs on an `ubuntu-latest` runner with a timeout of 20 minutes [backend-ci.yml:23-25]().
*   **Steps**:
    1.  **Checkout**: Checks out the repository code [backend-ci.yml:27-28]().
    2.  **Set up Python 3.11**: Configures the environment with Python 3.11, caching `pip` dependencies based on `requirements-docker.txt` [backend-ci.yml:30-35]().
    3.  **Install dependencies**: Installs Python dependencies from `requirements-docker.txt` (a headless subset of `requirements.txt` suitable for testing) and `pytest` [backend-ci.yml:37-43]().
    4.  **Run Python test suite**: Executes all `pytest` tests [backend-ci.yml:45-46]().
    5.  **Validate model catalog**: Runs the `scripts/validate_model_catalog.py` script to ensure the model catalog's integrity [backend-ci.yml:48-49]().

This workflow acts as a "mechanical validation gate" to enforce code quality and consistency before changes are merged into `main` [backend-ci.yml:1-6]().

#### Diagram: Backend CI Workflow

```mermaid
graph TD
    A[".github/workflows/backend-ci.yml"] --> B{{"on: pull_request (main)"}}
    A --> C{{"on: push (main)"}}
    B --> D["Job: backend-tests"]
    C --> D
    D --> D1["Step 1: Checkout Code"]
    D1 --> D2["Step 2: Set up Python 3.11"]
    D2 --> D3["Step 3: Install Dependencies (requirements-docker.txt, pytest)"]
    D3 --> D4["Step 4: Run Python Test Suite (pytest)"]
    D4 --> D5["Step 5: Validate Model Catalog (scripts/validate_model_catalog.py)"]
    D5 --> F{{"Tests Pass / Fail"}}
    F -- "Pass" --> G["Merge to main / Main branch updated"]
    F -- "Fail" --> H["Block Merge / Notify Developer"]
```
Sources: [backend-ci.yml:1-49]()

---

# Page: Agent Workflows, Scripts and Git Hooks

# Agent Workflows, Scripts and Git Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/commands/lumenx-git-publish.md
- .claude/commands/lumenx-model-onboarding.md
- .codex/workflows/lumenx-git-publish.md
- .codex/workflows/lumenx-model-onboarding.md
- AGENTS.md
- HANDOFF.md
- scripts/check_workflow_parity.py
- scripts/git-hooks/install.sh
- scripts/git-hooks/pre-commit
- scripts/git-hooks/pre-push
- scripts/validate_model_catalog.py
- src/utils/media_refs.py
- src/utils/oss_utils.py
- tests/test_media_refs.py
- tests/test_pipeline.py

</details>



This page details the various agent workflows, utility scripts, and Git hooks implemented in the LumenX codebase. It covers the conventions defined in `AGENTS.md` for AI coding agents, the specific workflows for model onboarding and Git publishing, the purpose of the `scripts/` directory, and the functionality of the Git hooks.

## Agent Workflows (`.claude/commands` and `.codex/workflows`)

LumenX utilizes AI coding agents (like Claude Code, Codex, and Qoder) to streamline development tasks. To ensure consistent behavior across different agents and maintain a single source of truth, specific workflow definitions are provided in both `.claude/commands/` (for Claude) and `.codex/workflows/` (for Codex/Qoder). These files define structured processes for common development activities.

The `AGENTS.md` file serves as a guide for these AI agents, mirroring `CLAUDE.md` to ensure identical project rules. When discrepancies arise, `CLAUDE.md` is considered the authoritative source, and `AGENTS.md` should be re-synced [AGENTS.md:1-3]().

### Git Commit Rules for Agents

Agents are instructed to adhere to specific Git commit rules:
*   The Git author is pre-configured and should not be modified [AGENTS.md:7]().
*   `Co-Authored-By` lines must **never** be added to commit messages [AGENTS.md:8]().
*   Pushes should only target the `github` remote, ignoring `origin` (which is deprecated GitLab) [AGENTS.md:9]().
*   Commits must be atomic, meaning each independent functional point should be committed immediately rather than accumulating changes [AGENTS.md:10-11]().

Sources:
*   [AGENTS.md:1-11]()

### Defined Workflows

Three primary workflows are defined for agents:

1.  **LumenX Git Publish Workflow**: This workflow guides agents through the process of publishing changes to the LumenX GitHub mirror. It includes steps for safe commits, sensitive data scanning, and creating pull requests.
    *   Trigger phrases include: "publish to the LumenX GitHub mirror", "run the LumenX GitHub publish workflow", "follow the LumenX GitHub release or PR flow", "prepare a GitHub-safe branch, commit, push, or PR for LumenX", or using `/lumenx-git-publish` [AGENTS.md:13-22]().
    *   The workflow is defined in `.codex/workflows/lumenx-git-publish.md` [AGENTS.md:23]().
    *   The Claude equivalent is `.claude/commands/lumenx-git-publish.md` [AGENTS.md:55]().

2.  **LumenX Model Onboarding Workflow**: This workflow outlines the steps for integrating new AI models into LumenX, updating model documentation, and verifying changes.
    *   Trigger phrases include: "onboard a new model into LumenX", "update model docs, model versions, defaults, or parameters", "refresh Wan / Kling / Vidu / PixVerse model support", "run the LumenX model onboarding workflow", "review whether a model change is catalog-only or also needs runtime / UI work", or using `/lumenx-model-onboarding` [AGENTS.md:27-36]().
    *   The workflow is defined in `.codex/workflows/lumenx-model-onboarding.md` [AGENTS.md:37]().
    *   The Claude equivalent is `.claude/commands/lumenx-model-onboarding.md` [AGENTS.md:57]().

3.  **LumenX Desktop Build Workflow**: This workflow details the process for building and packaging the LumenX desktop application for macOS or Windows.
    *   Trigger phrases include: "build the LumenX desktop app", "package LumenX Studio for macOS or Windows", "create a DMG or EXE build", "run the LumenX desktop build workflow", or using `/lumenx-build` [AGENTS.md:41-49]().
    *   The workflow is defined in `.codex/workflows/lumenx-build.md` [AGENTS.md:50]().
    *   The Claude equivalent is `.claude/commands/lumenx-build.md` [AGENTS.md:56]().

These workflows are textual aliases and do not rely on native slash commands in Codex [AGENTS.md:51-52]().

### Workflow Parity

To ensure consistency, a script `scripts/check_workflow_parity.py` is used to verify behavioral parity between the Claude and Codex workflow mirrors [AGENTS.md:64](). This script compares fenced code blocks (commands to be run) and inline-code tokens (paths, field names, etc.) [scripts/check_workflow_parity.py:8-9](). Intentional divergences are recorded in the `WAIVERS` table within the script [scripts/check_workflow_parity.py:38-42]().

#### Workflow Parity Check Diagram
```mermaid
graph TD
    A[Start] --> B{Workflow Files Changed?};
    B -- Yes --> C[Run scripts/check_workflow_parity.py];
    C --> D{Extract Fenced Code Blocks};
    C --> E{Extract Inline Code Tokens};
    D --> F{Compare Claude vs Codex Blocks};
    E --> G{Compare Claude vs Codex Tokens};
    F -- Mismatch --> H[Report Code Block Drift];
    G -- Mismatch (not waived) --> I[Report Inline Token Drift];
    F -- Match --> J[Continue];
    G -- Match --> J[Continue];
    J --> K{All Checks Pass?};
    K -- Yes --> L[Parity Holds];
    K -- No --> M[Drift Detected, Exit 1];
    B -- No --> L;
```
Sources:
*   [AGENTS.md:13-64]()
*   [scripts/check_workflow_parity.py:1-165]()

### Model Onboarding Workflow Details

The `lumenx-model-onboarding` workflow provides a structured approach for integrating new models.

#### Supported Change Types
The workflow categorizes changes into:
*   **Doc refresh only**: Updates to documentation links, versions, or integration notes without runtime changes [codex/workflows/lumenx-model-onboarding.md:20]().
*   **Catalog-only**: Changes confined to `config/model_catalog/` for model definitions, defaults, parameters, and UI exposure [codex/workflows/lumenx-model-onboarding.md:21]().
*   **Catalog + frontend**: Catalog changes that also require adjustments to the frontend UI (e.g., settings page, video sidebar) [codex/workflows/lumenx-model-onboarding.md:22]().
*   **Catalog + runtime adapter**: Changes requiring modifications to provider routing, input transport, request/response handling, or authentication [codex/workflows/lumenx-model-onboarding.md:23]().
*   **New provider family**: Adding a completely new provider family, including routing, media transport, validation, and UI support [codex/workflows/lumenx-model-onboarding.md:24]().

#### Phases of Model Onboarding

1.  **Capture Documentation Evidence**: Obtain source documentation, preferably using a `url-to-markdown` tool, and store it in a canonical archive or locally in `docs/1-api-reference/` as a staging mirror [codex/workflows/lumenx-model-onboarding.md:75-87]().
2.  **Decide Scope Before Coding**: Classify the change into one of the supported types (catalog-only, frontend, runtime) to determine the necessary modifications [codex/workflows/lumenx-model-onboarding.md:96-115]().
3.  **Update the Catalog**: Modify `config/model_catalog/catalog.meta.yaml` and `config/model_catalog/families/*.yaml` with relevant fields such as `id`, `display_name`, `status`, `capabilities`, `docs` links, and UI visibility settings [codex/workflows/lumenx-model-onboarding.md:118-143]().
4.  **Extend Runtime or Frontend Only When Needed**: If the change is not catalog-only, update `src/utils/provider_registry.py`, `src/utils/provider_media.py`, `src/models/`, `src/apps/comic_gen/models.py`, or frontend components like `frontend/src/lib/modelCatalog.ts` and `frontend/src/store/projectStore.ts` [codex/workflows/lumenx-model-onboarding.md:155-167]().
5.  **Regenerate Artifacts**: Run `python scripts/build_model_catalog.py` to update `config/model_catalog/generated/model_catalog.json`, `frontend/src/generated/modelCatalog.json`, and `config/model_catalog/schema/model-catalog.schema.json` [codex/workflows/lumenx-model-onboarding.md:171-182]().
6.  **Validate the Catalog**: Execute `python scripts/validate_model_catalog.py` to ensure consistency between backend and frontend artifacts, valid defaults, and correct documentation linkages [codex/workflows/lumenx-model-onboarding.md:186-196]().
7.  **Run Verification**: Perform necessary tests, including `pytest -q`, `npm run typecheck`, `npm run test:all`, and `npm run build` [codex/workflows/lumenx-model-onboarding.md:203-209]().

#### Model Onboarding Workflow Diagram
```mermaid
graph TD
    A[Start Model Onboarding] --> B{Identify Change Type};
    B -- "Doc Refresh" --> C[Capture Doc Evidence];
    B -- "Catalog-only" --> D[Update Model Catalog YAML];
    B -- "Catalog + Frontend" --> D;
    B -- "Catalog + Runtime" --> D;
    B -- "New Provider Family" --> D;

    C --> D;
    D --> E{Regenerate Artifacts};
    E --> F[Run scripts/build_model_catalog.py];
    F --> G[Update model_catalog.json, modelCatalog.json, schema.json];
    G --> H{Validate Catalog};
    H --> I[Run scripts/validate_model_catalog.py];
    I --> J{Verify Artifacts Match, Defaults Valid, Docs Linked};
    J -- Valid --> K{Run Verification Tests};
    K --> L[pytest -q];
    K --> M[npm run typecheck];
    K --> N[npm run test:all];
    K --> O[npm run build];
    L & M & N & O --> P[End Model Onboarding];
    J -- Invalid --> Q[Stop and Ask User];
    K -- Fail --> Q;
```
Sources:
*   [codex/workflows/lumenx-model-onboarding.md:1-231]()
*   [.claude/commands/lumenx-model-onboarding.md:1-232]()

### Git Publish Workflow Details

The `lumenx-git-publish` workflow ensures safe and compliant publishing to the GitHub mirror.

#### Core Rules
*   Direct pushes to `main` are forbidden; feature branches and PRs must be used [codex/workflows/lumenx-git-publish.md:12]().
*   Only the `github` remote should be pushed to [codex/workflows/lumenx-git-publish.md:13]().
*   Sensitive data checks are mandatory before any push [codex/workflows/lumenx-git-publish.md:14]().
*   Commit messages must follow Conventional Commits [codex/workflows/lumenx-git-publish.md:15]().
*   The commit author for GitHub mirror submissions must be `Mike4Ellis <1007062267@qq.com>` [codex/workflows/lumenx-git-publish.md:16]().
*   GitHub PRs must be opened using the `Star-Lotus` GitHub account [codex/workflows/lumenx-git-publish.md:17]().

#### Phases of Git Publishing

1.  **Confirm Branch**: Ensure work is done on a `feature/`, `fix/`, or `docs/` branch [codex/workflows/lumenx-git-publish.md:26-37]().
2.  **Sensitive-Data Checks**: Perform `git grep` for hardcoded secrets, internal domains, API key patterns, and tracked sensitive files. Any findings must be resolved [codex/workflows/lumenx-git-publish.md:39-65]().
3.  **Check .gitignore Coverage**: Verify that `.gitignore` includes `.env`, `.agent/`, `CLAUDE.md`, and `output/` [codex/workflows/lumenx-git-publish.md:68-81]().
4.  **Workflow Mirror Parity Check**: If workflow mirror files (`.claude/commands/` or `.codex/workflows/`) were changed, run `python3 scripts/check_workflow_parity.py` [codex/workflows/lumenx-git-publish.md:83-91]().
5.  **Optional Quality Checks**: Run `black --check src/`, `flake8 src/`, and `npm run lint` as appropriate [codex/workflows/lumenx-git-publish.md:93-107]().
6.  **Stage Carefully**: Use `git add <specific-files>` instead of `git add .` [codex/workflows/lumenx-git-publish.md:110-115]().
7.  **Commit**: Create a Conventional Commit message and confirm the author identity [codex/workflows/lumenx-git-publish.md:117-143]().
8.  **Push to GitHub**: Push the current branch to the `github` remote using `git push -u github <branch-name>` [codex/workflows/lumenx-git-publish.md:145-151]().
9.  **Create a Pull Request**: Use `gh pr create` to open a PR, ensuring the correct GitHub account (`Star-Lotus`) is active [codex/workflows/lumenx-git-publish.md:153-170]().
10. **Post-Push Verification**: Confirm visibility on GitHub, README rendering, and absence of sensitive information [codex/workflows/lumenx-git-publish.md:172-178]().

#### Git Publish Workflow Diagram
```mermaid
graph TD
    A[Start Git Publish] --> B{Confirm Branch is not main};
    B -- No --> C[Create Feature Branch];
    B -- Yes --> D[Sensitive Data Checks];
    D --> E{Check .gitignore Coverage};
    E --> F{Workflow Parity Check (if applicable)};
    F --> G[Optional Quality Checks];
    G --> H[Stage Files Carefully];
    H --> I[Commit with Conventional Message];
    I --> J{Confirm Author Identity};
    J -- Match --> K[Push to GitHub Remote];
    K --> L[Create Pull Request];
    L --> M[Post-Push Verification];
    M --> N[End Git Publish];
    J -- Mismatch --> O[Stop and Ask User];
    D -- Fail --> O;
    E -- Fail --> O;
    F -- Fail --> O;
```
Sources:
*   [codex/workflows/lumenx-git-publish.md:1-188]()
*   [.claude/commands/lumenx-git-publish.md:1-163]()

## Scripts Directory (`scripts/`)

The `scripts/` directory contains various utility scripts that automate development, validation, and maintenance tasks.

### `build_model_catalog.py`

This script is responsible for generating the `model_catalog.json` files used by both the backend and frontend from the YAML definitions in `config/model_catalog/`. It ensures that the model catalog is consistently available across the application. This is a crucial step in the model onboarding workflow [codex/workflows/lumenx-model-onboarding.md:175]().

### `validate_model_catalog.py`

This script validates the generated model catalog. It checks for consistency between the backend's canonical artifact and the frontend's mirror, verifies that default models are visible on the correct UI surfaces, and ensures that all visible models have proper documentation linkages [scripts/check_workflow_parity.py:165](). This script is also part of the model onboarding workflow [codex/workflows/lumenx-model-onboarding.md:189]().

### `check_workflow_parity.py`

As discussed in the "Workflow Parity" section, this script compares the behavioral surface (fenced code blocks and inline-code tokens) of mirrored workflow documentation files between `.claude/commands/` and `.codex/workflows/` [scripts/check_workflow_parity.py:8-9](). It helps prevent silent drift in agent instructions [scripts/check_workflow_parity.py:11-12]().

### OSS Checks and Migration

While not explicitly detailed in the provided `scripts/` content, the `src/utils/oss_utils.py` module provides functionality for interacting with Alibaba Cloud OSS (Object Storage Service). This includes checking if OSS is configured and enabled [src/utils/oss_utils.py:18-42](), building object keys [src/utils/oss_utils.py:133-143](), and uploading files [src/utils/oss_utils.py:145-179](). It's likely that scripts related to OSS migration, cleanup, or bulk operations would reside in the `scripts/` directory, leveraging these utilities. The `OSSImageUploader` class implements a singleton pattern for managing OSS connections and supports dynamic signing of URLs [src/utils/oss_utils.py:75-85]().

#### OSS Uploader Flow
```mermaid
graph TD
    A[OSSImageUploader Instance] --> B{Is OSS Configured and Enabled?};
    B -- No --> C[Log Warning, Skip Upload, Fallback to Local];
    B -- Yes --> D[Receive Local File Path];
    D --> E{Validate Local Path is within 'output/' or temp dir};
    E -- Invalid --> C;
    E -- Valid --> F[Build Object Key];
    F --> G[Upload File to OSS Bucket];
    G --> H[Return Object Key];
    H --> I[Generate Signed URL (on demand)];
    I --> J[Return Signed URL];
```
Sources:
*   [src/utils/oss_utils.py:1-179]()
*   [src/utils/media_refs.py:1-123]()

### Dev Setup

The `scripts/` directory likely contains scripts for development environment setup, such as installing dependencies, configuring local services, or preparing the database. While specific setup scripts are not provided in the given content, the `start_backend.sh` and `dev-setup.js` mentioned in the overall TOC (1.1. Getting Started) indicate the presence of such utilities.

Sources:
*   [codex/workflows/lumenx-model-onboarding.md:175]()
*   [scripts/check_workflow_parity.py:1-165]()
*   [src/utils/oss_utils.py:1-179]()

## Git Hooks (`scripts/git-hooks/`)

LumenX employs Git hooks to enforce project standards and prevent common issues before commits and pushes. These hooks are installed using `scripts/git-hooks/install.sh` [scripts/git-hooks/install.sh:1-27]().

### `install.sh`

This script installs the `pre-commit` and `pre-push` Git hooks by creating symbolic links from `scripts/git-hooks/` to `.git/hooks/` [scripts/git-hooks/install.sh:15-24](). It is idempotent and will back up existing non-symlinked hooks [scripts/git-hooks/install.sh:19-21]().

### `pre-commit`

The `pre-commit` hook is executed before a commit is finalized. It performs checks to ensure code quality and adherence to project guidelines. While the content for `scripts/git-hooks/pre-commit` is not fully provided, typical checks include:
*   Linting and formatting checks (e.g., `black`, `flake8` for Python, `eslint` for JavaScript).
*   Security checks for sensitive information.
*   Ensuring necessary files are included or excluded.

### `pre-push`

The `pre-push` hook runs before pushing changes to a remote repository. It enforces critical rules to maintain repository integrity, especially for public mirrors.

#### `pre-push` Checks

1.  **Prohibit Direct Push to `main`/`master`**: This is a core rule to enforce a feature branch + PR workflow. If an agent attempts to push directly to `main` or `master`, the push is rejected [scripts/git-hooks/pre-push:27-37]().
2.  **Sensitive File Tracking**: The hook scans for tracked files that are likely sensitive (e.g., `.env`, `secret`, `credential`, `.key`, `.pem`). If such files are found and are not explicitly excluded (e.g., by `.example` or `.sample` suffixes), the push is blocked, and the agent is instructed to remove them from tracking and add them to `.gitignore` [scripts/git-hooks/pre-push:41-49]().

The `pre-push` hook can be bypassed in emergency situations by setting the `SKIP_SAFE_PUSH=1` environment variable [scripts/git-hooks/pre-push:13-15]().

#### Git Hooks Installation and Execution Flow
```mermaid
graph TD
    A[Developer/Agent] --> B[git commit];
    B --> C{pre-commit hook};
    C -- Pass --> D[Commit Created];
    C -- Fail --> E[Commit Rejected];
    D --> F[git push];
    F --> G{pre-push hook};
    G -- Pass --> H[Push to Remote];
    G -- Fail --> I[Push Rejected];
    subgraph Hook Installation
        J[scripts/git-hooks/install.sh] --> K[Create Symlinks in .git/hooks/];
        K --> L[chmod +x hooks];
    end
    J --> A;
```
Sources:
*   [scripts/git-hooks/install.sh:1-27]()
*   [scripts/git-hooks/pre-push:1-56]()

---

# Page: Design Docs and Contribution Guide

# Design Docs and Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CHANGELOG.md
- CONTRIBUTING.md
- LICENSE
- docs/6-visual-design-v0.2/03-review-hub/index.html
- docs/design/mock-02-storyboard-r2v.html
- docs/design/r2v-workflow-v3-unified.md
- docs/design/tasty-sam/HANDOFF-R2V-MOCKMATCH.md
- docs/design/tasty-sam/README.md
- docs/design/tasty-sam/theming/FRONTEND-ARCHITECTURE-AUDIT.md
- docs/design/tasty-sam/theming/FUNCTION-COVERAGE.md
- docs/design/tasty-sam/theming/HANDOFF.md
- docs/design/tasty-sam/theming/PHASE2-WHITE-ALPHA-MAPPING.md
- docs/design/tasty-sam/theming/PHASE3-LOGO-ACCEPTANCE.md
- docs/design/tasty-sam/theming/README.md
- docs/design/tasty-sam/theming/THEME-TOKENS.md
- docs/design/tasty-sam/theming/assets/char-detective.png
- docs/design/tasty-sam/theming/assets/logo-dark.png
- docs/design/tasty-sam/theming/assets/logo-light-teal.png
- docs/design/tasty-sam/theming/assets/logo-light.png
- docs/design/tasty-sam/theming/assets/scene-skyline.png
- docs/design/tasty-sam/theming/r2v-before-after.html
- docs/design/tasty-sam/theming/review-assets/r2v-rail-after.png
- docs/design/tasty-sam/theming/review-assets/r2v-rail-before.png
- docs/design/tasty-sam/theming/review-assets/r2v-sb-after.png
- docs/design/tasty-sam/theming/review-assets/r2v-sb-before.png
- docs/design/tasty-sam/theming/review-assets/r2v-storyboard-after.png
- docs/images/ArtDirection_example.jpg
- docs/images/Assembly_example.jpg
- docs/images/Assets_example.jpg
- [docs/images/LumenX Studio Banner.jpeg](docs/images/LumenX Studio Banner.jpeg)
- docs/images/LumenX-Studio-Banner-cybr.png
- docs/images/Motion_example.jpg
- docs/images/Script_example.jpg
- docs/images/StoryBoard_example.jpg
- docs/images/architecture.svg
- frontend/public/LumenX-cybr.png

</details>



This page provides an overview of the design documentation available in the LumenX Studio codebase and summarizes the key aspects of contributing to the project. It aims to help developers understand the architectural decisions, specific feature implementations, and the process for making contributions.

## Design Documentation Overview

The `docs/` directory contains various design documents that detail different aspects of the LumenX Studio. These documents range from high-level architectural plans to specific implementation details and research notes.

### API Reference

While a dedicated API reference document is not explicitly listed in the provided file structure, the backend's FastAPI endpoints are documented in the wiki page "2.3. REST API Endpoints". This section covers the available API routes, their functionalities, and how they handle background tasks and OSS URL signing.

Sources: `docs/design/r2v-workflow-v3-unified.md`()

### Model Catalog Design Plans

The model catalog is a crucial component for abstracting various AI providers and models. Design plans related to the model catalog are found under `docs/2-model-catalog-design/`. Specifically, `docs/2-model-catalog-design/model-onboarding-implementation.md` provides guidance for making large model-support changes. The model catalog itself is defined by YAML files under `config/model_catalog` and is built into `model_catalog.json` [CONTRIBUTING.md:93-93]().

Sources: `CONTRIBUTING.md`()

### R2V Workflow Exploration

The R2V (Reference-to-Video) workflow has undergone significant design and refactoring efforts. The document `docs/design/r2v-workflow-v3-unified.md` details the "R2V Workflow v3 · Unified Workflow + Audio Pipeline Design Plan" [docs/design/r2v-workflow-v3-unified.md:1-1](). This design aims to merge the legacy 9-step I2V workflow with the 5-step R2V workflow into a single unified process. It also outlines the integration of a complete audio pipeline, including dialogue TTS automation, BGM, and mixing.

Key decisions from this design include:
*   **Unified Workflow**: Consolidating `i2v_legacy` and R2V into a single 5-step unified workflow, with `i2v` functionality implemented via an in-shot tab [docs/design/r2v-workflow-v3-unified.md:39-41]().
*   **Audio Pipeline Integration**: Deleting the separate Voice, Mix, and Export steps and integrating their functionalities into Cast, Storyboard, and Assembly stages [docs/design/r2v-workflow-v3-unified.md:52-52](). Dialogue audio generation is triggered at the Storyboard frame-level, and BGM/Mixer/Export are sub-panels within the Assembly super-step [docs/design/r2v-workflow-v3-unified.md:53-53]().
*   **Backward Compatibility**: Old `i2v_legacy` projects will continue to use their original 9-step path without data migration [docs/design/r2v-workflow-v3-unified.md:8-8](). New projects can choose between unified (default) or legacy workflows [docs/design/r2v-workflow-v3-unified.md:93-93]().
*   **Shot Card UX Improvements**: Reorganizing the internal layout of `t2i_i2v` shot cards, ensuring prompts are always visible at the top, and improving the visibility of parameters and takes buttons [docs/design/r2v-workflow-v3-unified.md:101-117]().
*   **TTS Capabilities**: Incorporating CosyVoice and Qwen3-TTS models, supporting voice cloning and voice design, and providing both chip-based and free-text instruction control for TTS [docs/design/r2v-workflow-v3-unified.md:119-130]().

The frontend refactoring for the R2V workbench is detailed in `docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md`. This document highlights the "Before / After" visual changes, particularly for the Storyboard stage, where model selection transitioned from "pill-walls" to dropdowns [docs/design/tasty-sam/theming/r2v-before-after.html:88-98]().

#### R2V Workflow Refactor: Before vs After
```mermaid
graph TD
    subgraph "Before (pre-r2v-refactor)"
        B_Rail[("PipelineSidebar (No Status)")]
        B_SB[("Storyboard (Pill-wall Models)")]
    end

    subgraph "After (HEAD)"
        A_Rail[("PipelineSidebar (Status Dots/Labels)")]
        A_SB[("Storyboard (Dropdown Models)")]
    end

    B_Rail --> A_Rail
    B_SB --> A_SB

    style B_Rail fill:#f87171,stroke:#f87171,stroke-width:2px
    style B_SB fill:#f87171,stroke:#f87171,stroke-width:2px
    style A_Rail fill:#34d8c4,stroke:#34d8c4,stroke-width:2px
    style A_SB fill:#34d8c4,stroke:#34d8c4,stroke-width:2px
```
Sources: `docs/design/r2v-workflow-v3-unified.md`(), `docs/design/tasty-sam/theming/r2v-before-after.html`(), `docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md`()

### Script Editor Research

The script editor is a Tiptap-based component located under `frontend/src/components/modules/ScriptEditor`. Research and design considerations for the script editor are likely covered in documents such as `docs/design/script-editor-research.md` (not provided in full, but implied by the structure). The frontend wiki page "4.4. Script Editor" and its sub-pages detail the editor's core, extensions, panels, sidebar, persistence, and derivation mechanisms.

Sources: `docs/design/r2v-workflow-v3-unified.md`()

### Playground Roadmap

The Playground feature, introduced in version 1.2.0 [CHANGELOG.md:25-25](), provides an independent module for generating images and videos without creating a project. The roadmap and design for this feature would be found in documents like `docs/design/playground-roadmap.md` (not provided in full). The frontend wiki page "4.5. Playground (Freeform Studio)" describes its UI, including mode/model selectors, media input, prompt management, result gallery, and task queue.

Sources: `CHANGELOG.md`()

### Visual Design v0.2

General visual design principles and specific mockups are located under `docs/6-visual-design-v0.2/`. For instance, `docs/6-visual-design-v0.2/03-review-hub/index.html` would contain visual specifications for the review hub.

Sources: `docs/design/r2v-workflow-v3-unified.md`()

### Tasty-SAM Theming Handoffs

The `docs/design/tasty-sam/theming/` directory contains detailed handoff documents related to theming and visual refactoring, particularly for the R2V workbench.
*   `HANDOFF-R2V-MOCKMATCH.md`: This document serves as a handoff guide for aligning the R2V workbench frontend with a specific mockup (`docs/design/tasty-sam/storyboard-r2v-unified.html`). It outlines the goal, completed tasks, remaining gaps, rollback points, validation methods, and hard constraints [docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md:1-1](). It emphasizes the need for a visual overhaul of the `ShotCard` and related components to match the mock's layout, spacing, visual hierarchy, and specific styles [docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md:48-51]().
*   `THEME-TOKENS.md`, `HANDOFF.md`, `FUNCTION-COVERAGE.md`, `FRONTEND-ARCHITECTURE-AUDIT.md`, `PHASE2-WHITE-ALPHA-MAPPING.md`, `PHASE3-LOGO-ACCEPTANCE.md`: These documents likely cover broader theming guidelines, general handoff procedures, functional coverage during theming changes, architectural audits, and specific phases of visual design, such as logo acceptance and white alpha mapping.

The theming efforts ensure consistency across different themes (atelier-dark, bridge-dark, brand-dark, atelier-light, brand-light) and enforce the use of semantic tokens over hardcoded colors [docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md:67-68]().

#### Theming Handoff Process
```mermaid
graph TD
    A[("Design Mockup (storyboard-r2v-unified.html)")] --> B{{"Frontend Refactoring (ShotCard.tsx, StoryboardR2V.tsx)"}}
    B --> C[("Visual Alignment (Layout, Spacing, Hierarchy, Styles)")]
    C --> D{{"Validation (npm test, check:colors, manual review)"}}
    D --> E[("Hard Constraints Check (i18n, Multi-theming, Functionality)")]
    E --> F[("Acceptance (Mike4Ellis, Atomic Commits)")]

    subgraph "Theming Handoff Documents"
        H1["HANDOFF-R2V-MOCKMATCH.md"]
        H2["THEME-TOKENS.md"]
        H3["FUNCTION-COVERAGE.md"]
        H4["FRONTEND-ARCHITECTURE-AUDIT.md"]
    end

    H1 -- "Guides" --> B
    H2 -- "Defines" --> C
    H3 -- "Ensures" --> E
    H4 -- "Informs" --> B
```
Sources: `docs/design/tasty-sam/theming/HANDOFF-R2V-MOCKMATCH.md`(), `docs/design/tasty-sam/theming/r2v-before-after.html`()

## Contribution Guide Summary

The `CONTRIBUTING.md` file outlines the process and guidelines for contributing to LumenX Studio.

### Ways to Contribute
Contributions are welcome in several forms [CONTRIBUTING.md:5-12]():
*   **Bug Reports**: Detailed reports via GitHub Issues.
*   **Feature Requests**: Proposals through GitHub Issues.
*   **Code Contributions**: Pull requests for bug fixes or new features.
*   **Documentation**: Improvements to tutorials, examples, or existing documentation.
*   **Community Support**: Helping other users in GitHub Discussions.

### Getting Started
1.  **Fork and Clone**: Fork the repository on GitHub and clone your fork locally. Add the upstream remote for syncing [CONTRIBUTING.md:17-24]().
2.  **Development Environment Setup**: Follow instructions in `README_EN.md` for setting up the local environment [CONTRIBUTING.md:28-28]().
3.  **Create a Feature Branch**: Keep your `main` branch updated and create new branches following a naming convention (e.g., `feature/your-feature-name`, `fix/description`, `docs/description`, `refactor/description`, `test/description`) [CONTRIBUTING.md:31-47]().

### Media Storage & Provider Routing Rules
When contributing to media-related flows, specific invariants must be maintained [CONTRIBUTING.md:49-56]():
*   **Local-first storage**: Files are always written to `output/` first and serve as the durable project source.
*   **OSS is optional**: OSS acts as an optional mirror and signed-URL service, not a mandatory storage backend.
*   **DashScope-first backend**: For supported model families, DashScope is the default provider.
*   **Vendor-direct remains available**: Direct vendor APIs (e.g., Kling/Vidu) are supported if configured.

Consistent vocabulary should be used: `storage_mode` (`local_only` or `local_plus_oss`), `provider_backend` (`dashscope` or `vendor`), `media_ref` (stable project-side reference), and `resolved_media_input` (provider-ready payload) [CONTRIBUTING.md:58-63]().

### Model Onboarding Workflow
For changes related to model support, a specific workflow should be followed [CONTRIBUTING.md:65-72]():
*   Use the textual alias `/lumenx-model-onboarding` or refer to workflow docs in `.codex/workflows/lumenx-model-onboarding.md` and `.claude/commands/lumenx-model-onboarding.md`.
*   Typical use cases include onboarding new models, updating versions, changing defaults, modifying parameter metadata, adjusting UI visibility, and refreshing vendor-doc evidence.
*   After catalog changes, run `scripts/build_model_catalog.py`, `scripts/validate_model_catalog.py`, `pytest -q`, `npm run typecheck`, `npm run test:all`, and `npm run build` [CONTRIBUTING.md:84-90]().
*   Consult `docs/2-model-catalog-design/model-onboarding-implementation.md` for detailed guidance on model-support changes [CONTRIBUTING.md:93-93]().

### Code Style Guidelines
*   **Python (Backend)**: Follow PEP 8. Use `black src/` for formatting and `flake8 src/` for checking. Key points include 100-character line length, type hints, docstrings, and descriptive variable names [CONTRIBUTING.md:99-114]().
*   **TypeScript/React (Frontend)**: Use ESLint. Run `npm run lint` and `npm run type-check`. Key points include functional components with TypeScript, named exports, `async/await`, and meaningful comments [CONTRIBUTING.md:133-145]().

### Commit Message Convention
Use Conventional Commits format: `<type>(<scope>): <subject>` with optional body and footer [CONTRIBUTING.md:160-169]().
*   **Types**: `feat`, `fix`, `docs`, `style`, `refactor`, `test`, `chore` [CONTRIBUTING.md:172-178]().

### Pull Request Process
1.  **Ensure Quality**: Run all tests (`pytest`, `npm test`), linting (`black --check src/`, `flake8 src/`, `npm run lint`), and verify builds (`./build_mac.sh` or `build_windows.ps1`) [CONTRIBUTING.md:193-207]().
2.  **Update Documentation**: Update `README`, docstrings, comments, and `USER_MANUAL.md` as needed [CONTRIBUTING.md:209-213]().
3.  **Submit Pull Request**: Push your branch, open a PR on GitHub with a clear title, reference issues, provide a detailed description, and include screenshots/GIFs for UI changes [CONTRIBUTING.md:215-227]().
4.  **PR Review Checklist**: Ensure the PR follows style guidelines and includes tests [CONTRIBUTING.md:234-237]().

Sources: `CONTRIBUTING.md`()

## License

The project is licensed under the **MIT License** [LICENSE:1-1](). This permissive license allows users to freely use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the software, provided the original copyright notice and permission notice are included [LICENSE:5-10](). The software is provided "AS IS" without warranty [LICENSE:15-21]().

Sources: `LICENSE`()

## Changelog

The `CHANGELOG.md` file documents all notable changes to LumenX Studio, following the [Keep a Changelog](https://keepachangelog.com/) format [CHANGELOG.md:1-6](). It categorizes changes into `Added`, `Changed`, `Fixed`, and `Deprecated` sections for each version.

Recent significant changes include:
*   **Version 1.2.1 (2026-06-09)**: Added Qwen 3.7 Plus support, updated visual branding (logo, banner, sidebar), and fixed GPT-Image-2 edit mode parameters [CHANGELOG.md:9-21]().
*   **Version 1.2.0 (2026-06-08)**: Introduced the "Playground" standalone generation module with various modes, dynamic model parameters, concurrent task queues, prompt template management, and asset library integration. Also added a GlobalSidebar entry for Playground and extended GPT-Image-2 sizes [CHANGELOG.md:24-42](). Deprecated Wan 2.6, 2.5, and 2.2 series models [CHANGELOG.md:49-51]().
*   **Version 1.1.0 (2026-06-05)**: Integrated MuleRun/MuleRouter provider for Seedance 2.0 and GPT-Image-2. Made R2V models first-class citizens with a dedicated `selection_group: r2v`. Introduced `reference_sheet` generation type for R2V character images. Enhanced model catalog with `display_name` and grouped model display. Improved error propagation and model visibility filtering [CHANGELOG.md:61-89]().

Sources: `CHANGELOG.md`()

## User Manual

The `USER_MANUAL.md` (not provided in full) would contain user-facing documentation, guiding users on how to use LumenX Studio's features. Contributors are expected to update this manual if their changes introduce new user-facing functionalities or modify existing ones [CONTRIBUTING.md:213-213]().

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/model_catalog/catalog.meta.yaml
- config/model_catalog/families/happyhorse.yaml
- config/model_catalog/families/wan.yaml
- config/model_catalog/generated/model_catalog.json
- frontend/messages/en.json
- frontend/messages/zh.json
- frontend/src/__tests__/model-catalog.test.ts
- frontend/src/__tests__/video-params.test.ts
- frontend/src/components/layout/PipelineSidebar.tsx
- frontend/src/components/project/ProjectClient.tsx
- frontend/src/generated/modelCatalog.json
- frontend/src/lib/api.ts
- frontend/src/lib/modelCatalog.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/config.py
- src/utils/__init__.py
- src/utils/provider_media.py
- src/utils/provider_registry.py
- tests/test_local_only_flow.py
- tests/test_provider_media.py
- tests/test_provider_registry.py

</details>



This page defines key terms specific to the LumenX codebase, providing technical details, implementation notes, and code pointers for better understanding.

## AI Generation Modalities

LumenX supports various AI generation modalities, often referred to by acronyms indicating their input and output types.

### R2V (Reference-to-Video)
R2V refers to the process of generating a video from a reference image or video and a text prompt. This modality is central to the unified workflow in LumenX.
The `R2V` workflow is defined in the frontend as `workflow_mode: "r2v"` [frontend/src/store/projectStore.ts:243-243](). The backend handles R2V generation through the `VideoGenerator` class [src/apps/comic_gen/pipeline.py:78-78]() and specific model adapters that support this modality, such as those for `happyhorse` and `kling` [config/model_catalog/generated/model_catalog.json:135-136, 185-186](). The prompt polishing for R2V is handled by `DEFAULT_R2V_POLISH_PROMPT` [src/apps/comic_gen/llm.py:187-208]().

### I2V (Image-to-Video)
I2V is the process of generating a video from a static image and a text prompt. This is a core component of the legacy workflow.
The `I2V` workflow is part of the `LEGACY_STEPS` in the frontend [frontend/src/components/project/ProjectClient.tsx:35-42](). Backend models like `happyhorse-1.1-i2v` and `kling-v3-i2v` support this modality [config/model_catalog/generated/model_catalog.json:121-121, 170-170]().

### T2I (Text-to-Image)
T2I involves generating an image from a text prompt. This is used for generating character, scene, and prop assets.
Models supporting `T2I` include `wan2.7-image-pro` [config/model_catalog/generated/model_catalog.json:48-48](). The `AssetGenerator` class [src/apps/comic_gen/pipeline.py:76-76]() is responsible for orchestrating T2I generations.

### I2I (Image-to-Image)
I2I refers to generating a new image based on an existing image and a text prompt, often used for style transfer or variations.
Models like `wan2.7-image-pro` support `I2I` [config/model_catalog/generated/model_catalog.json:47-47]().

### T2V (Text-to-Video)
T2V is the process of generating a video directly from a text prompt.
Models such as `happyhorse-1.1-t2v` and `seedance-2.0-t2v` support this modality [config/model_catalog/generated/model_catalog.json:122-122, 20-20]().

### V2V (Video-to-Video)
V2V involves transforming an existing video based on a text prompt or other inputs.
The `happyhorse` family of models supports `V2V` [config/model_catalog/generated/model_catalog.json:136-136]().

Sources:
- [frontend/src/store/projectStore.ts:243-243]()
- [frontend/src/components/project/ProjectClient.tsx:35-42]()
- [src/apps/comic_gen/pipeline.py:76-78]()
- [src/apps/comic_gen/llm.py:187-208]()
- [config/model_catalog/generated/model_catalog.json:20-20]()
- [config/model_catalog/generated/model_catalog.json:47-48]()
- [config/model_catalog/generated/model_catalog.json:121-122]()
- [config/model_catalog/generated/model_catalog.json:135-136]()
- [config/model_catalog/generated/model_catalog.json:170-170]()
- [config/model_catalog/generated/model_catalog.json:185-186]()

## Core Data Structures

### ShotNode
A `ShotNode` is a frontend representation of a storyboard frame, used within the `StoryboardR2V` workbench. It encapsulates the visual and textual information for a single shot.
While not explicitly defined as a class in the provided snippets, its usage is implied in the `StoryboardR2V` module description [frontend/src/components/project/ProjectClient.tsx:23-23](). It likely corresponds to a structured object containing details like image, prompt, and video tasks for a specific frame.

### StoryboardFrame
A `StoryboardFrame` is a backend Pydantic model representing a single frame in a storyboard. It includes details like scene ID, image URLs, and generation status.
Defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:48-48]() and used in the frontend [frontend/src/store/projectStore.ts:132-142](). It can contain an `image_asset` and `rendered_image_asset` which are `ImageAsset` types.

### AssetUnit
An `AssetUnit` is a unified container for both static images and motion references (videos) related to a character, scene, or prop. It holds selected variants and a history of generated variants.
Defined as a Pydantic model in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:153-167]() and mirrored in the frontend [frontend/src/store/projectStore.ts:33-36](). It contains `image_variants` and `video_variants`.

### ImageVariant
An `ImageVariant` represents a single generated or uploaded image for an asset. It includes its URL, creation timestamp, prompt used, and a flag for whether it's favorited.
Defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:126-135]() and used in the frontend [frontend/src/store/projectStore.ts:18-23]().

### GlobalAssetLibrary
The `GlobalAssetLibrary` is a project-independent store for assets (characters, scenes, props) that can be shared across multiple projects or series. It acts as the lowest layer in asset resolution.
It is loaded and managed by the `ComicGenPipeline` [src/apps/comic_gen/pipeline.py:89-89]().

Sources:
- [frontend/src/components/project/ProjectClient.tsx:23-23]()
- [frontend/src/store/projectStore.ts:18-23]()
- [frontend/src/store/projectStore.ts:33-36]()
- [frontend/src/store/projectStore.ts:132-142]()
- [src/apps/comic_gen/models.py:48-48]()
- [src/apps/comic_gen/models.py:126-135]()
- [src/apps/comic_gen/models.py:153-167]()
- [src/apps/comic_gen/pipeline.py:89-89]()

## Project and Workflow Management

### Series/Episode
A `Series` represents a collection of related `Episodes` (projects). It allows for sharing assets, art direction, and model settings across multiple episodes, ensuring consistency.
The `Series` model is defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:234-244]() and managed by the `ComicGenPipeline` [src/apps/comic_gen/pipeline.py:87-87](). The frontend uses `EpisodeMiniList` to navigate between episodes within a series [frontend/src/components/project/ProjectClient.tsx:8-8]().

### workflow_mode
The `workflow_mode` defines the overall generation pipeline for a project. It can be either `"r2v"` for the unified workflow or `"i2v_legacy"` for the older, 9-step workflow.
This property is stored on the `Series` model [src/apps/comic_gen/models.py:243-243]() and determines which set of steps (`UNIFIED_STEPS` or `LEGACY_STEPS`) the frontend displays [frontend/src/components/project/ProjectClient.tsx:86-91]().

### content_mode
The `content_mode` specifies whether a series is `"scripted"` or `"freeform"`. In `"freeform"` mode, the initial "Script" step is skipped, allowing users to start directly from "Style Direction".
This mode is fetched from the series data in the frontend [frontend/src/components/project/ProjectClient.tsx:70-83]() and influences the displayed pipeline steps [frontend/src/components/project/ProjectClient.tsx:93-98]().

Sources:
- [frontend/src/components/project/ProjectClient.tsx:8-8]()
- [frontend/src/components/project/ProjectClient.tsx:35-56]()
- [frontend/src/components/project/ProjectClient.tsx:70-83]()
- [frontend/src/components/project/ProjectClient.tsx:86-98]()
- [src/apps/comic_gen/models.py:234-244]()
- [src/apps/comic_gen/pipeline.py:87-87]()

## Model Catalog and Provider Layer

### SelectionGroup
A `SelectionGroup` is a logical grouping of models in the frontend's model catalog UI, allowing users to choose from a curated set of options for a specific task (e.g., "Image Generation Models"). This helps simplify model selection.

### VisibilitySurface
A `VisibilitySurface` defines the context or UI area where certain models or features are visible. For example, a model might only be visible on the "Storyboard R2V Workbench" surface. This allows for dynamic UI adjustments based on the current workflow step.

### canonical mode ID vs legacy model ID
The model catalog uses a `canonical mode ID` (e.g., `wan/wan2.7-image-pro#image`) which uniquely identifies a model and its modality. Older projects or configurations might use a `legacy model ID` (e.g., `wan2.7-image-pro`). The system includes a compatibility layer to map legacy IDs to their canonical counterparts [config/model_catalog/generated/model_catalog.json:2-42]().

### gateway/backend
In the context of AI model providers, `gateway/backend` refers to the specific API endpoint or service through which a model is accessed. For example, a model might be available via `dashscope` (Alibaba Cloud's AI platform) or a `vendor`'s direct API. The `ProviderBackend` enum [src/apps/comic_gen/models.py:107-110]() defines these options.

### provider registry
The `provider registry` is a backend component (`src/utils/provider_registry.py`) responsible for resolving which AI provider and backend to use for a given model request. It handles credential management, endpoint overrides, and ensures the correct adapter is used.
The `resolve_provider_backend` function [src/apps/comic_gen/pipeline.py:20-20]() is a key part of this.

### media ref transport
`media ref transport` describes how image and video references (URLs) are handled when communicating with AI model providers. Options include direct URLs, base64 encoded data, or temporary file URLs specific to a provider (e.g., `dashscope_temp_file_url`, `kling_vendor_base64_image`) [config/model_catalog/generated/model_catalog.json:92-100, 140-148, 188-199](). This ensures compatibility with different provider APIs.

Sources:
- [config/model_catalog/generated/model_catalog.json:2-42]()
- [config/model_catalog/generated/model_catalog.json:92-100]()
- [config/model_catalog/generated/model_catalog.json:140-148]()
- [config/model_catalog/generated/model_catalog.json:188-199]()
- [src/apps/comic_gen/models.py:107-110]()
- [src/apps/comic_gen/pipeline.py:20-20]()

## Storage and Theming

### OSS Object Key vs signed URL
When storing assets in Object Storage Service (OSS), an `OSS Object Key` is the unique identifier for an object within a bucket (e.g., `lumenx/project_id/asset_id.png`). A `signed URL` is a temporary, time-limited URL generated by the OSS service that grants access to a private object without making it publicly readable. The backend uses `OSSImageUploader` to generate and sign URLs for frontend access [src/apps/comic_gen/api.py:144-144]().

### Atelier theme
The `Atelier theme` refers to the visual design system of the LumenX frontend. It uses a set of design tokens (e.g., colors, spacing, typography) defined in `globals.css` to ensure a consistent and aesthetically pleasing user interface.

Sources:
- [src/apps/comic_gen/api.py:144-144]()

## User Interface Components and Workflows

### Consistency Vault
The `Consistency Vault` is a legacy frontend module (`ConsistencyVault.tsx`) used in the older I2V workflow for managing character, scene, and prop assets. It has been largely superseded by the `Cast Workbench` in the unified R2V workflow.
It is listed as a legacy step in `ProjectClient.tsx` [frontend/src/components/project/ProjectClient.tsx:17-17]().

### Cast Workbench
The `Cast Workbench` is a frontend component (`Cast.tsx`) introduced in the unified R2V workflow. It provides a centralized interface for managing characters, scenes, and props, including asset generation, variant selection, and voice binding.
It is part of the `UNIFIED_STEPS` [frontend/src/components/project/ProjectClient.tsx:53-53]() and its functionality is described in the `castWorkbench` section of the localization files [frontend/messages/en.json:167-210]().

### Freeform Studio
The `Freeform Studio` refers to the playground UI (`PlaygroundPage.tsx`) where users can experiment with AI models in a less structured way, without being tied to a specific script or series. It allows for direct generation of images and videos with various models and parameters.
The backend service for the playground is located at `src/apps/playground` [src/apps/comic_gen/api.py:71-71]().

Sources:
- [frontend/messages/en.json:167-210]()
- [frontend/src/components/project/ProjectClient.tsx:17-17]()
- [frontend/src/components/project/ProjectClient.tsx:53-53]()
- [src/apps/comic_gen/api.py:71-71]()

## System Architecture

### sidecar
A `sidecar` refers to a secondary process that runs alongside the main application. In the context of the desktop application, the Python backend runs as a sidecar process to the Tauri frontend. This allows the frontend to communicate with the Python API locally.

### gateway/backend
(See above under "Model Catalog and Provider Layer")

## Error Handling and Task Management

### PolishError
`PolishError` is a custom exception class raised when prompt polishing by an LLM fails. It provides structured information about the failure reason (e.g., `api_error`, `json_parse_error`, `model_echo`) and localized messages, allowing the frontend to display specific error or warning UI.
Defined in `src/apps/comic_gen/llm.py` [src/apps/comic_gen/llm.py:22-53]().

### task queue/polling
`task queue/polling` describes the mechanism for handling asynchronous AI generation tasks. When a generation request is made, a task is added to a queue. The frontend then periodically `polls` the backend to check the status of this task until it is completed or fails.
The `ComicGenPipeline` manages `asset_generation_tasks` and `video_generation_tasks` [src/apps/comic_gen/pipeline.py:96-97](). The `VideoTask` model [frontend/src/lib/api.ts:125-166]() includes a `status` field for tracking progress.

Sources:
- [frontend/src/lib/api.ts:125-166]()
- [src/apps/comic_gen/llm.py:22-53]()
- [src/apps/comic_gen/pipeline.py:96-97]()

## Natural Language Space to Code Entity Space

### Diagram: Workflow Modes and Frontend Components

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        A[ProjectClient.tsx] --> B{workflow_mode?}
        B -- "r2v" --> C[UNIFIED_STEPS]
        B -- "i2v_legacy" --> D[LEGACY_STEPS]
        C --> E[StoryboardR2V.tsx]
        C --> F[Cast.tsx]
        D --> G[StoryboardComposer.tsx]
        D --> H[ConsistencyVault.tsx]
        E -- "Manages ShotNode" --> I[ShotNode]
        F -- "Uses castWorkbench" --> J[castWorkbench (messages/en.json)]
        H -- "Uses vaultTitle" --> K[vaultTitle (messages/en.json)]
    end

    subgraph "Backend (Python FastAPI)"
        L[models.py::Series] -- "workflow_mode" --> B
        L -- "content_mode" --> B
        M[pipeline.py::ComicGenPipeline] -- "Manages assets" --> F
        M -- "Manages assets" --> H
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style K fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [frontend/src/components/project/ProjectClient.tsx:35-56]()
- [frontend/src/components/project/ProjectClient.tsx:86-98]()
- [frontend/messages/en.json:13-14]()
- [frontend/messages/en.json:167-210]()
- [src/apps/comic_gen/models.py:234-244]()
- [src/apps/comic_gen/pipeline.py:73-90]()

### Diagram: Model Catalog and Provider Resolution

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        A[modelCatalog.json] -- "legacy_model_ids" --> B(Legacy Model ID)
        A -- "families" --> C(Canonical Model ID)
        D[Frontend UI] --> B
        D --> C
        D -- "SelectionGroup/VisibilitySurface" --> E[Model Selection Logic]
    end

    subgraph "Backend (Python FastAPI)"
        F[config/model_catalog/*.yaml] --> G[model_catalog.json]
        G -- "canonical_model_settings" --> H[models.py::ModelSettings]
        H -- "ProviderBackend enum" --> I[models.py::ProviderRoutingConfig]
        J[utils/provider_registry.py::resolve_provider_backend] -- "Uses I" --> K[Provider Adapter (e.g., wanx, kling)]
        K -- "media ref transport" --> L[utils/provider_media.py]
        L -- "OSS Object Key / signed URL" --> M[utils/oss_utils.py::OSSImageUploader]
    end

    B -- "resolves to" --> C
    C -- "used by" --> H
    H -- "configures" --> J
    J -- "dispatches to" --> K
    K -- "handles media via" --> L
    L -- "interacts with" --> M

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style C fill:#eee,stroke:#333,stroke-width:1px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [config/model_catalog/generated/model_catalog.json:2-42]()
- [config/model_catalog/generated/model_catalog.json:46-59]()
- [config/model_catalog/generated/model_catalog.json:92-100]()
- [config/model_catalog/generated/model_catalog.json:140-148]()
- [config/model_catalog/generated/model_catalog.json:188-199]()
- [src/apps/comic_gen/models.py:107-110]()
- [src/apps/comic_gen/pipeline.py:20-20]()
- [src/apps/comic_gen/api.py:144-144]()