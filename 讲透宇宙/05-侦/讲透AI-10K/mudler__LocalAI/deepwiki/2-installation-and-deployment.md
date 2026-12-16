<!-- source: DeepWiki mcp.deepwiki.com · repo mudler/LocalAI · page 2 Installation and Deployment · fetched 2026-11-19 -->

# Installation and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/preparing-a-release.md](.agents/preparing-a-release.md)
- [.github/workflows/launcher-electron-build.yaml](.github/workflows/launcher-electron-build.yaml)
- [.github/workflows/launcher-electron-dev.yaml](.github/workflows/launcher-electron-dev.yaml)
- [.github/workflows/launcher-electron-release.yaml](.github/workflows/launcher-electron-release.yaml)
- [.github/workflows/master-dev-binary.yml](.github/workflows/master-dev-binary.yml)
- [docs/content/_index.md](docs/content/_index.md)
- [docs/content/addons/tables-reference.md](docs/content/addons/tables-reference.md)
- [docs/content/administration/mlx-distributed.md](docs/content/administration/mlx-distributed.md)
- [docs/content/administration/troubleshooting.md](docs/content/administration/troubleshooting.md)
- [docs/content/contributing/style-guide.md](docs/content/contributing/style-guide.md)
- [docs/content/features/_index.en.md](docs/content/features/_index.en.md)
- [docs/content/features/chat-apps/_index.md](docs/content/features/chat-apps/_index.md)
- [docs/content/reference/binaries.md](docs/content/reference/binaries.md)
- [docs/content/start/_index.md](docs/content/start/_index.md)
- [docs/content/start/install/_index.md](docs/content/start/install/_index.md)
- [docs/content/start/install/desktop.md](docs/content/start/install/desktop.md)
- [docs/content/start/install/linux.md](docs/content/start/install/linux.md)
- [docs/content/start/install/macos.md](docs/content/start/install/macos.md)
- [docs/content/start/overview.md](docs/content/start/overview.md)
- [docs/content/start/quickstart.md](docs/content/start/quickstart.md)
- [docs/data/version.json](docs/data/version.json)
- [docs/layouts/partials/devbuild-note.html](docs/layouts/partials/devbuild-note.html)
- [launcher/README.md](launcher/README.md)
- [launcher/electron-builder.yml](launcher/electron-builder.yml)
- [launcher/scripts/sign-dmg.sh](launcher/scripts/sign-dmg.sh)
- [launcher/test/builderConfig.test.ts](launcher/test/builderConfig.test.ts)
- [website/content/_index.md](website/content/_index.md)
- [website/content/blog/localai-5-0.md](website/content/blog/localai-5-0.md)
- [website/content/download.md](website/content/download.md)
- [website/hugo.toml](website/hugo.toml)
- [website/layouts/_default/get-started.html](website/layouts/_default/get-started.html)
- [website/layouts/index.html](website/layouts/index.html)
- [website/layouts/partials/download-app.html](website/layouts/partials/download-app.html)
- [website/layouts/partials/download-buttons.html](website/layouts/partials/download-buttons.html)
- [website/layouts/partials/install.html](website/layouts/partials/install.html)
- [website/layouts/partials/os-sprite.html](website/layouts/partials/os-sprite.html)
- [website/static/css/localai.css](website/static/css/localai.css)
- [website/static/js/main.js](website/static/js/main.js)

</details>



## Purpose and Scope

This page summarizes the available ways to install and run LocalAI, from a local server to a container or desktop app. It is a parent-page overview; follow the child-page links for installation steps and platform-specific details. The install guide also covers Kubernetes/Helm and source builds, which do not have dedicated child pages in this section. [docs/content/start/install/_index.md:11-19]()

For details, see [Quick Start](#2.1), [Container Deployment](#2.2), [Binary Installation](#2.3), [GPU Acceleration Setup](#2.4), and [Desktop Launcher](#2.5).

Sources: [docs/content/start/install/_index.md:11-19]()

## Installation Methods Overview

Choose a method based on the target platform and how you want to manage the server. The install script supports Linux and Apple Silicon Macs; binaries are available for Linux and macOS; containers cover additional environments, including Windows via WSL2; and Helm is an option for clusters. The desktop app can manage a local server or connect to a remote one. [docs/content/start/install/_index.md:11-19]()[docs/content/start/install/_index.md:53-57]()[docs/content/start/install/desktop.md:75-82]()

| Method | Best fit | High-level notes |
|---|---|---|
| Install script | Linux or macOS with Apple Silicon | Downloads a release binary, checks it against release checksums when available, and installs it on `PATH`; it does not start the server. [docs/content/start/install/_index.md:21-43]() |
| Container | Servers, Windows via WSL2, Intel Macs, or GPU images | Run a LocalAI image with Docker; Podman also works for the CPU image. [docs/content/start/install/_index.md:13-18]()[docs/content/start/install/_index.md:45-51]() |
| Binary | Linux or macOS | Direct installation for users who want to select the binary themselves. [docs/content/start/install/_index.md:13-18]() |
| Desktop app | Linux or macOS with Apple Silicon | Installs and manages a local server, or connects to a remote LocalAI server. [docs/content/start/install/_index.md:53-57]()[docs/content/start/install/desktop.md:75-82]() |
| Helm / Kubernetes | Clusters | The install guide directs cluster deployments to the Kubernetes guide. [docs/content/start/install/_index.md:13-19]() |

### Deployment Decision Flow

```mermaid
flowchart TD
    Choice["Choose deployment"]
    Platform["Target platform"]
    Local["Local server"]
    Cluster["Cluster"]
    Script["Install script"]
    Binary["Direct binary"]
    Container["Container"]
    Desktop["Desktop app"]
    Helm["Helm / Kubernetes"]
    Choice --> Platform
    Platform --> Local
    Platform --> Cluster
    Local --> Script
    Local --> Binary
    Local --> Container
    Local --> Desktop
    Cluster --> Helm
```

Sources: [docs/content/start/install/_index.md:11-19]()[docs/content/start/install/_index.md:21-57]()

## Quick Start

The install script is the direct route for Linux and Apple Silicon macOS: it installs `local-ai` but does not start it. After installation, start the server and open its web interface to install a model. A container or desktop app is an alternative when the script does not fit the target environment. [docs/content/start/install/_index.md:21-29]()[docs/content/start/quickstart.md:15-33]()

For the first-run flow, command-line model installation, and basic configuration, see [Quick Start](#2.1). [docs/content/start/quickstart.md:15-33]()

Sources: [docs/content/start/install/_index.md:21-29]()[docs/content/start/quickstart.md:15-33]()

## Container Deployment

Containers provide a deployment option for servers and platforms without a matching native binary. The quickstart lists CPU, NVIDIA CUDA, AMD ROCm, Intel GPU, and Vulkan image variants; GPU deployments require hardware-appropriate container options. [docs/content/start/quickstart.md:27-46]()

For image variants, GPU options, and persistent storage, see [Container Deployment](#2.2). [docs/content/start/install/_index.md:45-51]()

### Container Image Selection

```mermaid
flowchart LR
    Deployment["Container deployment"]
    CPU["localai/localai:latest"]
    NVIDIA["localai/localai:latest-gpu-nvidia-cuda-12 or cuda-13"]
    AMD["localai/localai:latest-gpu-hipblas"]
    Intel["localai/localai:latest-gpu-intel"]
    Vulkan["localai/localai:latest-gpu-vulkan"]
    Deployment --> CPU
    Deployment --> NVIDIA
    Deployment --> AMD
    Deployment --> Intel
    Deployment --> Vulkan
```

Sources: [docs/content/start/quickstart.md:35-46]()

## Binary Installation

The install guide offers direct binary installation for Linux and macOS, alongside the install script. The script itself downloads a release binary for supported machines; users who want to choose the binary directly can follow the binary-installation guide. [docs/content/start/install/_index.md:13-18]()[docs/content/start/install/_index.md:21-43]()

For binary downloads and production service configuration, see [Binary Installation](#2.3). [docs/content/start/install/_index.md:13-18]()

Sources: [docs/content/start/install/_index.md:13-18]()[docs/content/start/install/_index.md:21-43]()

## GPU Acceleration Setup

LocalAI’s quickstart documents container images for NVIDIA CUDA, AMD ROCm, Intel GPU, and Vulkan, in addition to a CPU-only image. The overview documentation also describes use on NVIDIA, AMD, Intel, and Vulkan-capable GPUs, as well as CPU-only operation. [docs/content/start/quickstart.md:35-46]()[docs/content/start/overview.md:18-24]()

For hardware-specific configuration, including Apple Metal, see [GPU Acceleration Setup](#2.4). [docs/content/start/install/macos.md:9-19]()

Sources: [docs/content/start/quickstart.md:35-46]()[docs/content/start/overview.md:18-24]()[docs/content/start/install/macos.md:9-19]()

## Desktop Launcher

The Electron desktop app manages a local LocalAI server or connects to a remote server, and displays the web interface in its own window. The install guide lists Linux AppImages for x86-64 and ARM64 and a macOS DMG for Apple Silicon. [docs/content/start/install/desktop.md:11-13]()[docs/content/start/install/desktop.md:19-36]()[docs/content/start/install/desktop.md:60-82]()

For installation, configuration, release workflows, and launcher internals, see [Desktop Launcher](#2.5). The launcher’s Electron implementation is organized around `src/main`, `src/preload`, and `src/renderer`. [launcher/README.md:9-39]()

Sources: [docs/content/start/install/desktop.md:11-13]()[docs/content/start/install/desktop.md:19-36]()[docs/content/start/install/desktop.md:60-82]()[launcher/README.md:9-39]()

## Natural Language to Code Entity Space

The diagrams below map deployment choices to documented commands, image names, and launcher components. The install command and container variants appear in the quickstart and install guide; the desktop app’s main-process and renderer components are described in the launcher README. [docs/content/start/install/_index.md:21-29]()[docs/content/start/quickstart.md:27-46]()[launcher/README.md:9-39]()

### Deployment Choices and Installation Entities

```mermaid
flowchart LR
    User["Choose how to run LocalAI"]
    Script["curl install.sh"]
    Server["local-ai"]
    Container["docker run"]
    Image["localai/localai:latest"]
    Desktop["LocalAI Launcher"]
    Main["launcher/src/main"]
    Renderer["launcher/src/renderer"]
    User --> Script
    Script --> Server
    User --> Container
    Container --> Image
    User --> Desktop
    Desktop --> Main
    Desktop --> Renderer
```

Sources: [docs/content/start/install/_index.md:21-29]()[docs/content/start/quickstart.md:27-33]()[launcher/README.md:9-39]()

### Hardware Choices and Container Image Entities

```mermaid
flowchart TD
    Hardware["Select hardware path"]
    CPU["CPU"]
    NVIDIA["NVIDIA CUDA"]
    AMD["AMD ROCm"]
    Intel["Intel GPU"]
    Vulkan["Vulkan"]
    CoreImage["localai/localai:latest"]
    Cuda12["localai/localai:latest-gpu-nvidia-cuda-12"]
    Cuda13["localai/localai:latest-gpu-nvidia-cuda-13"]
    Hipblas["localai/localai:latest-gpu-hipblas"]
    IntelImage["localai/localai:latest-gpu-intel"]
    VulkanImage["localai/localai:latest-gpu-vulkan"]
    Hardware --> CPU --> CoreImage
    Hardware --> NVIDIA --> Cuda12
    NVIDIA --> Cuda13
    Hardware --> AMD --> Hipblas
    Hardware --> Intel --> IntelImage
    Hardware --> Vulkan --> VulkanImage
```

Sources: [docs/content/start/quickstart.md:35-46]()

## Next Steps

- [Quick Start](#2.1) — Get LocalAI running and start with a model.
- [Container Deployment](#2.2) — Choose container images and configure container storage and hardware.
- [Binary Installation](#2.3) — Install a binary directly and configure a production service.
- [GPU Acceleration Setup](#2.4) — Configure supported accelerators.
- [Desktop Launcher](#2.5) — Install and use the desktop app.

Sources: [docs/content/start/quickstart.md:15-33]()[docs/content/start/install/_index.md:13-18]()[docs/content/start/install/desktop.md:11-13]()[docs/content/start/quickstart.md:35-46]()

---

