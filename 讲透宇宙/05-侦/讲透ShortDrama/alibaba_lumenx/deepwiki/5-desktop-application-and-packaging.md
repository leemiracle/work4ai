<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 5 Desktop Application and Packaging · fetched 2026-11-12 -->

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

