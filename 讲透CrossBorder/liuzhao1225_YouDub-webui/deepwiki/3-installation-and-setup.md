<!-- source: DeepWiki mcp.deepwiki.com · repo liuzhao1225/YouDub-webui · page 3 Installation and Setup · fetched 2026-11-17 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.en.md](README.en.md)
- [README.md](README.md)
- [apps/web/public/qq-group-618246010.jpg](apps/web/public/qq-group-618246010.jpg)
- [backend/app/devices.py](backend/app/devices.py)
- [backend/app/runtime_checks.py](backend/app/runtime_checks.py)
- [backend/tests/test_devices.py](backend/tests/test_devices.py)
- [backend/tests/test_openai_client.py](backend/tests/test_openai_client.py)
- [backend/tests/test_runtime_checks.py](backend/tests/test_runtime_checks.py)
- [package.json](package.json)
- [requirements.txt](requirements.txt)

</details>



This guide provides instructions for installing YouDub-webui, setting up the necessary dependencies for both the FastAPI backend and Next.js frontend, and configuring the environment for video processing.

## Prerequisites

Before beginning the installation, ensure your system meets the following requirements:

- **Python 3.12**: The backend logic is built for this version [[README.md:81]]().
- **Node.js 20+**: Required for the Next.js frontend [[README.md:82]]().
- **FFmpeg**: Must be installed and available in your system `PATH` [[README.md:83]]().
- **Git**: Required for cloning the repository and submodules.

## Installation Workflow

The following diagram maps the installation process to the system components:

### Setup and Code Entity Mapping
```mermaid
graph TD
    subgraph "Local Environment"
        REPO["YouDub-webui Repo"]
        SUB["Demucs Submodule"]
        VENV[".venv (Python 3.12)"]
        NODE["node_modules (Next.js)"]
    end

    subgraph "External Dependencies"
        PYPI["PyPI (requirements.txt)"]
        NPM["NPM (apps/web/package.json)"]
        TORCH["PyTorch CUDA (requirements-pytorch-cu128.txt)"]
    end

    REPO -->|"git submodule update"| SUB
    VENV -->|"pip install"| PYPI
    VENV -->|"pip install (Optional)"| TORCH
    NODE -->|"npm install"| NPM
```
Sources: [README.md:122-128](), [package.json:1-11]()

### 1. Clone the Repository
Clone the main repository and initialize the submodules. The `Demucs` audio separation engine is included as a source submodule and is required for the pipeline [[README.md:128]]().

```powershell
git clone https://github.com/liuzhao1225/YouDub-webui.git
cd YouDub-webui
git submodule update --init --recursive
```
Sources: [README.md:122-125]()

### 2. Python Backend Setup
Create a virtual environment and install the required Python packages.

**Windows PowerShell:**
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\pip.exe install -r requirements.txt
```

**macOS / Linux:**
```bash
python3.12 -m venv .venv
.venv/bin/pip install -r requirements.txt
```
Sources: [README.md:136-156]()

#### Optional: NVIDIA CUDA Support
If you have an NVIDIA GPU, it is highly recommended to install the CUDA-enabled PyTorch build to accelerate Whisper, Demucs, and VoxCPM components [[README.md:168]]().

```bash
# Example for CUDA 12.8
pip install -r requirements-pytorch-cu128.txt
```
Sources: [README.md:173-179](), [requirements-pytorch-cu128.txt:1-1]()

### 3. Frontend Setup
The frontend is located in `apps/web`. Install the dependencies using `npm`.

```bash
npm --prefix apps/web install
```
Sources: [README.md:145-161]()

## Environment Configuration

Configuration is managed via a `.env` file in the root directory. This file controls compute devices, API keys for translation, and storage paths.

1. Copy the example file: `cp env.txt.example .env` [[README.md:195-201]]().
2. Key variables include:
   - `DEVICE`: Set to `cuda`, `mps`, or `cpu` [[.env.example:9]]().
   - `OPENAI_API_KEY`: Required for the translation stage [[.env.example:22]]().
   - `WORKFOLDER`: Directory for task artifacts [[.env.example:2]]().

For a detailed breakdown of all available variables and how the system resolves hardware devices, see:
- **[Environment Configuration](#3.1)**: Detailed variable definitions and proxy settings.
- **[Runtime Device Management](#3.2)**: Logic for CUDA/MPS detection and Whisper/Demucs device overrides.

Sources: [.env.example:1-43](), [backend/app/devices.py:112-142]()

## Starting the Services

You must run both the backend FastAPI server and the frontend Next.js development server.

### Start Backend (Uvicorn)
The backend runs on port `8000` by default.
```bash
uvicorn backend.app.main:app --reload --host 0.0.0.0 --port 8000
```
Sources: [README.md:234](), [package.json:6]()

### Start Frontend (Next.js)
The frontend runs on port `3000` and proxies requests to the backend.
```bash
npm --prefix apps/web run dev
```
Sources: [README.md:240](), [package.json:7]()

### Service Interaction
```mermaid
sequenceDiagram
    participant Browser as "User Browser (Port 3000)"
    participant Next as "Next.js Frontend"
    participant FastAPI as "FastAPI Backend (Port 8000)"
    
    Browser->>Next: Load UI
    Next->>FastAPI: Proxy /api requests
    FastAPI-->>Next: Task Status / JSON
    Next-->>Browser: Render Dashboard
```
Sources: [README.md:257-261](), [package.json:6-7]()

---

