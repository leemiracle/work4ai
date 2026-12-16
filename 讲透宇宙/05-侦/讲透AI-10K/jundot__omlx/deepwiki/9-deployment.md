<!-- source: DeepWiki mcp.deepwiki.com · repo jundot/omlx · page 9 Deployment · fetched 2026-11-19 -->

# Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Formula/omlx.rb](Formula/omlx.rb)
- [apps/omlx-mac/Resources/Info.plist](apps/omlx-mac/Resources/Info.plist)
- [apps/omlx-mac/Scripts/build.sh](apps/omlx-mac/Scripts/build.sh)
- [apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py](apps/omlx-mac/Scripts/check_custom_kernel_python_abi.py)
- [apps/omlx-mac/Sources/App/AppDelegate.swift](apps/omlx-mac/Sources/App/AppDelegate.swift)
- [apps/omlx-mac/Sources/App/oMLXApp.swift](apps/omlx-mac/Sources/App/oMLXApp.swift)
- [apps/omlx-mac/Sources/Config/ShellEnvWriter.swift](apps/omlx-mac/Sources/Config/ShellEnvWriter.swift)
- [apps/omlx-mac/Sources/Server/PythonRuntime.swift](apps/omlx-mac/Sources/Server/PythonRuntime.swift)
- [apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift](apps/omlx-mac/Tests/oMLXTests/ShellEnvWriterTests.swift)
- [omlx/__init__.py](omlx/__init__.py)
- [omlx/_torch_stub.py](omlx/_torch_stub.py)
- [omlx/_version.py](omlx/_version.py)
- [omlx/utils/__init__.py](omlx/utils/__init__.py)
- [omlx/utils/install.py](omlx/utils/install.py)
- [packaging/README.md](packaging/README.md)
- [packaging/build.py](packaging/build.py)
- [packaging/venvstacks.toml](packaging/venvstacks.toml)
- [pyproject.toml](pyproject.toml)
- [tests/test_homebrew_formula.py](tests/test_homebrew_formula.py)
- [tests/test_install_detection.py](tests/test_install_detection.py)
- [tests/test_torch_stub.py](tests/test_torch_stub.py)

</details>



This page outlines the various deployment options for running oMLX in production and local development environments. It covers three main deployment paths: raw CLI usage via `pip`, Homebrew service management via `launchd`, and the native macOS menu bar application bundle. 

For detailed technical internals of each deployment method, refer to the respective child pages:
- Homebrew installation and service lifecycle: [Homebrew Service](#9.1)
- Native Swift/SwiftUI menu bar interface: [macOS Menu Bar Application](#9.2)
- In-app update mechanism: [Auto-Update System](#9.3)
- Venvstacks build pipeline and packaging: [macOS App Packaging and Distribution](#9.4)

---

## Deployment Modes Overview

oMLX can be initialized through different entry points depending on whether it runs as an interactive command, a system daemon, or a desktop application. All modes ultimately execute the FastAPI inference server in a dedicated Python environment.

| Mode | Entry Point | Supervision | Environment | Auto-Update |
|---|---|---|---|---|
| **CLI / pip** | `omlx serve` | None (user-managed) | User virtual environment | Manual (`pip install -U`) |
| **Homebrew Service** | `brew services start omlx` | `launchd` | Homebrew `libexec` venv [Formula/omlx.rb:55-56]() | Manual (`brew upgrade`) |
| **macOS Application** | `oMLX.app` | `ServerProcess` | Bundled `venvstacks` [apps/omlx-mac/Scripts/build.sh:15-19]() | Automatic via Sparkle |

**Deployment entry points and server process execution flow:**

```mermaid
flowchart TD
    cli["omlx/cli.py: main()"]
    formula["Formula/omlx.rb: Omlx"]
    entry["apps/omlx-mac/Sources/App/oMLXApp.swift: OMLXEntryPoint"]
    pythonRuntime["apps/omlx-mac/Sources/Server/PythonRuntime.swift: PythonRuntime"]
    serverProcess["apps/omlx-mac/Sources/Server/ServerProcess.swift: ServerProcess"]
    fastapiServer["omlx/server.py: app"]

    cli --> fastapiServer
    formula -->|"brew services"| cli
    entry --> pythonRuntime
    pythonRuntime --> serverProcess
    serverProcess -->|"Process.run()"| cli
```
Sources: [Formula/omlx.rb:42-53](), [apps/omlx-mac/Sources/App/oMLXApp.swift:21-36](), [apps/omlx-mac/Sources/Server/PythonRuntime.swift:70-95]()

---

## Homebrew Service

The Homebrew formula at `Formula/omlx.rb` automates installation for Apple Silicon systems running macOS Sequoia or newer [Formula/omlx.rb:14-18](). It provisions a dedicated Python virtual environment under `libexec` and integrates with `launchd` to maintain background daemon persistence via `brew services`.

For complete details on installation, service management, and platform-specific workarounds (such as macOS 27 binary alignments), see [Homebrew Service](#9.1).

Sources: [Formula/omlx.rb:1-56](), [tests/test_homebrew_formula.py:1-25]()

---

## macOS Menu Bar Application

The native macOS application is written in Swift and SwiftUI, packaged as `oMLX.app`. It coordinates server lifecycle execution via `ServerProcess` and embeds a pre-compiled Python runtime (`cpython-3.11`) managed through `venvstacks`.

For information regarding window management, background server status monitoring, and the menu bar controller, see [macOS Menu Bar Application](#9.2).

Sources: [apps/omlx-mac/Sources/App/AppDelegate.swift:1-38](), [apps/omlx-mac/Sources/App/oMLXApp.swift:1-37]()

---

## Auto-Update System

The desktop application includes an in-app update mechanism that monitors GitHub releases, stages updates securely, and executes background installation workers upon user approval.

For documentation on how update payloads are verified, downloaded, and swapped into place, see [Auto-Update System](#9.3).

Sources: [apps/omlx-mac/Sources/App/oMLXApp.swift:21-36]()

---

## macOS App Packaging and Distribution

The build pipeline for the desktop application relies on `venvstacks` to establish clean Python layers, embeds optional Metal-accelerated custom kernels, and applies ad-hoc code signatures to satisfy macOS runtime security requirements.

For details on the venvstacks configuration, DMG creation, and the lightweight `torch` stub used for packaging, see [macOS App Packaging and Distribution](#9.4).

Sources: [packaging/venvstacks.toml:1-46](), [packaging/build.py:1-43](), [omlx/_torch_stub.py:1-18]()

---

