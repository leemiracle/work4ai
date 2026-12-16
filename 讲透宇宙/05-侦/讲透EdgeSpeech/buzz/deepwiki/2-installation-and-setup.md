<!-- source: DeepWiki mcp.deepwiki.com · repo chidiwilliams/buzz · page 2 Installation and Setup · fetched 2026-11-25 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/snapcraft.yml](.github/workflows/snapcraft.yml)
- [Buzz.desktop](Buzz.desktop)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [appimage/build-appimage.sh](appimage/build-appimage.sh)
- [buzz/cuda_setup.py](buzz/cuda_setup.py)
- [docs/docs/faq.md](docs/docs/faq.md)
- [docs/docs/installation.md](docs/docs/installation.md)
- [docs/i18n/zh/docusaurus-plugin-content-docs/current/index.md](docs/i18n/zh/docusaurus-plugin-content-docs/current/index.md)
- [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md](docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md)
- [readme/README.zh_CN.md](readme/README.zh_CN.md)
- [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml](share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml)
- [snap/snapcraft.yaml](snap/snapcraft.yaml)

</details>



This page provides comprehensive installation instructions for setting up Buzz on different platforms (Windows, macOS, and Linux) and through various package managers. It covers system requirements, platform-specific installation methods, initial configuration, and troubleshooting common setup issues.

## System Requirements

Before installing Buzz, ensure your system meets these requirements:

| Component | Requirement |
|-----------|-------------|
| Operating System | Windows 10+, macOS 11.7+, Linux (Ubuntu 20.04+ recommended) |
| Python Version | Python 3.12 (required for PyPI/Source installation) |
| Dependencies | `ffmpeg` (required for audio processing and video support) |
| Hardware Support | AVX2 support in CPU (required for modern Whisper implementations) |
| GPU (optional) | NVIDIA GPU (CUDA 12+) for Faster Whisper; Vulkan-compatible GPU for Whisper.cpp |

Sources: [README.md:67-69](), [docs/docs/faq.md:74-74](), [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md:8-8](), [CONTRIBUTING.md:62-62]()

## Installation by Platform

### macOS
Buzz supports both Intel and Apple Silicon Macs.

1. **Direct Download**: Download the `.dmg` from [SourceForge](https://sourceforge.net/projects/buzz-captions/files/) or the latest [GitHub Release](https://github.com/chidiwilliams/buzz/releases/latest).
2. **Homebrew**: Install via Cask:
   ```shell
   brew install --cask buzz
   ```

Sources: [README.md:38-38](), [docs/i18n/zh/docusaurus-plugin-content-docs/current/installation.md:13-13](), [readme/README.zh_CN.md:33-33]()

### Windows
1. **Direct Download**: Get the `.exe` installer from [SourceForge](https://sourceforge.net/projects/buzz-captions/files/).
2. **Security Note**: The application is currently not signed. During installation, Windows SmartScreen may show a warning. Select **"More info"** and then **"Run anyway"**.

Sources: [README.md:42-44](), [docs/docs/installation.md:15-17]()

### Linux
Buzz is distributed via multiple package formats on Linux to ensure compatibility across distributions.

#### Snap (Recommended for Ubuntu)
The Snap package provides a confined environment with bundled dependencies.
```shell
sudo apt-get install libportaudio2 libcanberra-gtk-module libcanberra-gtk3-module
sudo snap install buzz
sudo snap connect buzz:password-manager-service
```
The `password-manager-service` connection is required for Buzz to store API keys (like OpenAI) in the system keyring [snap/snapcraft.yaml:195-195]().

#### Flatpak
Available on Flathub for distributions supporting Flatpak:
```shell
flatpak install flathub io.github.chidiwilliams.Buzz
```

#### AppImage
Recent versions include AppImage support for portability across Linux distributions [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml:73-73](). A build script is provided at [appimage/build-appimage.sh:1-137]().

Sources: [README.md:48-61](), [docs/docs/installation.md:31-35](), [snap/snapcraft.yaml:166-196]()

### PyPI (Python Package Index)
For users who prefer managing Buzz within a Python environment:
1. Install `ffmpeg` on your system.
2. Install the package:
   ```shell
   pip install buzz-captions
   python -m buzz
   ```

Sources: [README.md:65-76](), [docs/docs/installation.md:41-43]()

## Initial Configuration

### Model Storage and Management
Buzz downloads Whisper models on demand. These are stored in platform-specific cache directories.

| Platform | Model Cache Path |
|----------|------------------|
| **Linux** | `~/.cache/Buzz` |
| **macOS** | `~/Library/Caches/Buzz` |
| **Windows** | `%USERPROFILE%\AppData\Local\Buzz\Buzz\Cache` |

Users can view and manage these models via **Help -> Preferences -> Models**.

Sources: [docs/docs/faq.md:6-14]()

### GPU Acceleration Setup
To achieve faster transcription, Buzz can leverage GPU hardware.

*   **NVIDIA GPUs (Windows/Linux)**: Use the **Faster Whisper** backend. The Windows `.exe` installer includes CUDA 12 support. For PyPI installations, you must manually install the CUDA-enabled torch wheels:
    ```shell
    pip3 install -U torch torchaudio --index-url https://download.pytorch.org/whl/cu129
    ```
*   **Universal GPU (Vulkan)**: Use the **Whisper.cpp** backend. This supports most modern GPUs (including integrated ones) via the Vulkan SDK.
*   **Apple Silicon**: macOS users get native acceleration for Whisper models.

Sources: [README.md:25-27](), [README.md:80-85](), [docs/docs/faq.md:40-42](), [CONTRIBUTING.md:111-123]()

## Installation Architecture

The following diagram maps the installation and runtime environment setup to the codebase entities.

```mermaid
graph TD
    subgraph "Installation Artifacts"
        EXE["Buzz.exe / .dmg"]
        Snap["Snap / Flatpak"]
        PyPI["buzz-captions (pip)"]
    end

    subgraph "System Dependencies"
        FFMPEG["FFmpeg (Audio/Video)"]
        PortAudio["libportaudio2 (Mic)"]
        Vulkan["Vulkan SDK (Whisper.cpp)"]
    end

    subgraph "Code Entry Points"
        Main["buzz/__main__.py"]
        CudaSetup["buzz/cuda_setup.py"]
        Snapcraft["snap/snapcraft.yaml"]
    end

    EXE --> Main
    Snap --> Snapcraft
    Snapcraft --> PortAudio
    PyPI --> Main
    Main --> CudaSetup
    CudaSetup -->|"Detects"| CUDA["NVIDIA CUDA Libraries"]
    Main --> FFMPEG
```

Sources: [buzz/__main__.py:1-5](), [snap/snapcraft.yaml:76-116](), [buzz/cuda_setup.py:1-20](), [README.md:67-85]()

## Troubleshooting and Environment

### Common Setup Issues

| Issue | Cause | Resolution |
|-------|-------|------------|
| `PaErrorCode-9999` | Microphone Permissions | Verify Buzz has mic access in System Privacy settings [docs/docs/faq.md:52-61](). |
| Missing `libcudnn_ops_infer.so.8` | CUDA Path | Export `LD_LIBRARY_PATH` to include the `nvidia/cudnn/lib` directory in your venv [CONTRIBUTING.md:64-72](). |
| Slow Transcription | CPU Bottleneck | Switch to **Whisper.cpp** (Vulkan) or a smaller model size (e.g., `tiny` or `base`) [docs/docs/faq.md:16-21](). |
| Theme not applying (Linux) | Flatpak/Snap isolation | Ensure theme is in `~/.themes` and grant filesystem access [docs/docs/faq.md:89-99](). |

### Log Access
Logs are critical for debugging installation or runtime crashes.
*   **Windows**: `%USERPROFILE%\AppData\Local\Buzz\Buzz\Logs`
*   **macOS**: `~/Library/Logs/Buzz`
*   **Linux**: Run from terminal to see standard output.
*   **In-App**: Navigate to **Help -> About Buzz** and click **Show logs**.

Sources: [CONTRIBUTING.md:28-34](), [share/metainfo/io.github.chidiwilliams.Buzz.metainfo.xml:113-113]()

### Development/Edge Versions
To test the latest features (e.g., from the `main` branch):
*   **Linux (Snap)**: `sudo snap install buzz --channel latest/edge`
*   **Other Platforms**: Download artifacts from the latest successful [GitHub Actions CI run](https://github.com/chidiwilliams/buzz/actions/workflows/ci.yml).

Sources: [CONTRIBUTING.md:35-40](), [docs/docs/faq.md:76-87]()

---

