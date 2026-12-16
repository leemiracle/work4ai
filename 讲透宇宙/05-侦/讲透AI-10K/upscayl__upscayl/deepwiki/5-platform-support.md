<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 5 Platform Support · fetched 2026-11-19 -->

# Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [download.jpg](download.jpg)
- [resources/linux/bin/upscayl-bin](resources/linux/bin/upscayl-bin)
- [resources/mac/bin/upscayl-bin](resources/mac/bin/upscayl-bin)
- [resources/win/bin/upscayl-bin.exe](resources/win/bin/upscayl-bin.exe)
- [resources/win/bin/vcomp140.dll](resources/win/bin/vcomp140.dll)
- [resources/win/bin/vcomp140d.dll](resources/win/bin/vcomp140d.dll)
- [screen1.png](screen1.png)
- [update_upscayl_ncnn_binaries.sh](update_upscayl_ncnn_binaries.sh)

</details>



This document covers Upscayl's cross-platform architecture, build system, and platform-specific implementations. It details how the application supports Windows, macOS, and Linux through automated builds, platform-specific binary distribution, and multiple packaging formats.

For information about the overall application architecture, see [Application Architecture](#2). For details about the build and deployment processes, see [Build and Deployment](#6).

## Supported Platforms Overview

Upscayl provides native support for three major desktop platforms through a combination of Electron's cross-platform capabilities and platform-specific AI processing binaries.

```mermaid
graph TB
    subgraph "Platform Support Architecture"
        ELECTRON["Electron App<br/>Cross-platform UI"]
        
        subgraph "Platform Binaries"
            LINUX_BIN["upscayl-bin<br/>Linux x64"]
            MAC_BIN["upscayl-bin<br/>macOS Universal"]
            WIN_BIN["upscayl-bin.exe<br/>Windows x64"]
            WIN_DEPS["vcomp140.dll<br/>vcomp140d.dll"]
        end
        
        subgraph "Distribution Formats"
            LINUX_DIST["AppImage<br/>Flatpak<br/>deb/rpm"]
            MAC_DIST["dmg<br/>Mac App Store"]
            WIN_DIST["exe Installer<br/>Portable"]
        end
        
        ELECTRON --> LINUX_BIN
        ELECTRON --> MAC_BIN
        ELECTRON --> WIN_BIN
        WIN_BIN --> WIN_DEPS
        
        LINUX_BIN --> LINUX_DIST
        MAC_BIN --> MAC_DIST
        WIN_BIN --> WIN_DIST
    end
```

**Sources:** [.github/workflows/main.yml:11-69](), [resources/linux/bin/upscayl-bin](), [resources/mac/bin/upscayl-bin](), [resources/win/bin/upscayl-bin.exe]()

## Build System Architecture

The platform support is orchestrated through GitHub Actions workflows that handle cross-platform builds, dependency management, and distribution packaging.

```mermaid
graph LR
    subgraph "GitHub Actions Workflow"
        TRIGGER["Git Tag v*<br/>workflow_dispatch"]
        
        subgraph "Parallel Build Jobs"
            UBUNTU["ubuntu-20.04<br/>Linux Build"]
            MACOS["macos-13<br/>macOS Build"]  
            WINDOWS["windows-latest<br/>Windows Build"]
        end
        
        subgraph "Platform Dependencies"
            SHARP_LINUX["Sharp x64 glibc<br/>SHARP_IGNORE_GLOBAL_LIBVIPS=1"]
            SHARP_MAC["Sharp darwin x64/arm64<br/>Universal Binary"]
            SHARP_WIN["Sharp Windows<br/>Standard Build"]
        end
        
        subgraph "Build Outputs"
            LINUX_ARTIFACTS["Linux AppImage<br/>deb/rpm packages"]
            MAC_ARTIFACTS["macOS dmg<br/>Mac App Store build"]
            WIN_ARTIFACTS["Windows exe<br/>Portable build"]
        end
    end
    
    TRIGGER --> UBUNTU
    TRIGGER --> MACOS
    TRIGGER --> WINDOWS
    
    UBUNTU --> SHARP_LINUX
    MACOS --> SHARP_MAC
    WINDOWS --> SHARP_WIN
    
    SHARP_LINUX --> LINUX_ARTIFACTS
    SHARP_MAC --> MAC_ARTIFACTS
    SHARP_WIN --> WIN_ARTIFACTS
```

**Sources:** [.github/workflows/main.yml:4-8](), [.github/workflows/main.yml:11-28](), [.github/workflows/main.yml:30-52](), [.github/workflows/main.yml:54-68]()

### Platform-Specific Build Configuration

Each platform requires specific build configurations and dependencies:

| Platform | Runner | Node Version | Special Dependencies | Build Command |
|----------|---------|--------------|---------------------|---------------|
| Linux | `ubuntu-20.04` | 18 | `elfutils`, `rpm`, `node-gyp` | `npm run publish-linux-app` |
| macOS | `macos-13` | 18 | Code signing certificates, provisioning profile | `npm run publish-mac-universal-app` |
| Windows | `windows-latest` | 18 | None | `npm run publish-win-app` |

**Sources:** [.github/workflows/main.yml:12-13](), [.github/workflows/main.yml:31-32](), [.github/workflows/main.yml:55-56]()

## Platform-Specific Binary Management

The core AI processing functionality relies on platform-specific `upscayl-ncnn` binaries that are distributed through the `upscayl-ncnn` repository and integrated into the main application.

```mermaid
graph TB
    subgraph "Binary Distribution System"
        NCNN_REPO["upscayl-ncnn Repository<br/>GitHub Releases"]
        
        subgraph "Update Script Process"
            FETCH_API["curl GitHub API<br/>releases/latest"]
            DOWNLOAD["Download ZIP assets<br/>browser_download_url"]
            EXTRACT["Extract to extracted_files/"]
            ORGANIZE["Move to platform folders"]
        end
        
        subgraph "Platform Binaries"
            LINUX_PATH["resources/linux/bin/<br/>upscayl-bin"]
            MAC_PATH["resources/mac/bin/<br/>upscayl-bin"]  
            WIN_PATH["resources/win/bin/<br/>upscayl-bin.exe<br/>vcomp140.dll<br/>vcomp140d.dll"]
        end
        
        subgraph "Application Integration"
            SPAWN_PROCESS["spawn-upscayl.ts<br/>Process Spawning"]
            BINARY_SELECTION["Platform Detection<br/>Binary Selection"]
        end
    end
    
    NCNN_REPO --> FETCH_API
    FETCH_API --> DOWNLOAD
    DOWNLOAD --> EXTRACT
    EXTRACT --> ORGANIZE
    
    ORGANIZE --> LINUX_PATH
    ORGANIZE --> MAC_PATH
    ORGANIZE --> WIN_PATH
    
    LINUX_PATH --> BINARY_SELECTION
    MAC_PATH --> BINARY_SELECTION
    WIN_PATH --> BINARY_SELECTION
    
    BINARY_SELECTION --> SPAWN_PROCESS
```

**Sources:** [update_upscayl_ncnn_binaries.sh:3-11](), [update_upscayl_ncnn_binaries.sh:20-35]()

### Binary Update Automation

The `update_upscayl_ncnn_binaries.sh` script automates the process of fetching and organizing platform-specific binaries:

```bash
# Fetch latest release assets
assets_url=$(curl -s https://api.github.com/repos/upscayl/upscayl-ncnn/releases/latest | jq -r '.assets_url')

# Download and extract platform-specific binaries
curl -s $assets_url | jq -r '.[] | .browser_download_url' | while read -r download_url; do
    filename=$(basename $download_url)
    curl -LO $download_url
done
```

**Sources:** [update_upscayl_ncnn_binaries.sh:4](), [update_upscayl_ncnn_binaries.sh:7-11]()

## Windows-Specific Dependencies

Windows builds require additional Visual C++ runtime libraries for the `upscayl-ncnn` binary to function properly:

| File | Purpose | Location |
|------|---------|----------|
| `vcomp140.dll` | Visual C++ OpenMP Runtime (Release) | `resources/win/bin/` |
| `vcomp140d.dll` | Visual C++ OpenMP Runtime (Debug) | `resources/win/bin/` |
| `upscayl-bin.exe` | Main AI processing binary | `resources/win/bin/` |

These dependencies are automatically included during the binary update process and packaged with Windows distributions.

**Sources:** [update_upscayl_ncnn_binaries.sh:31-32](), [resources/win/bin/vcomp140.dll](), [resources/win/bin/vcomp140d.dll]()

## Build Environment Configuration

### Linux Build Environment

The Linux build process includes specific configurations for Sharp image processing library and package generation:

```bash
sudo apt-get install elfutils -y
sudo apt install rpm
npm install -g node-gyp
SHARP_IGNORE_GLOBAL_LIBVIPS=1 npm install --arch=x64 --platform=linux --libc=glibc --build-from-source sharp
```

**Sources:** [.github/workflows/main.yml:22-27]()

### macOS Build Environment

macOS builds require code signing and notarization with specific environment variables:

- `CSC_KEY_PASSWORD`: Code signing certificate password
- `CSC_LINK`: Code signing certificate
- `APPLEID`: Apple Developer ID
- `APPLEIDPASS`: App-specific password
- `TEAMID`: Apple Developer Team ID
- `PROVISION_PROFILE`: Provisioning profile for Mac App Store

**Sources:** [.github/workflows/main.yml:32-39](), [.github/workflows/main.yml:49]()

### Windows Build Environment

Windows builds use the standard Node.js environment without additional system dependencies, relying on the bundled Visual C++ runtime libraries.

**Sources:** [.github/workflows/main.yml:64-68]()

## Distribution Integration

The platform support system integrates with various distribution mechanisms to deliver the application across different platforms and package managers. Each platform supports multiple distribution formats to accommodate different user preferences and system requirements.

**Sources:** [.github/workflows/main.yml:28](), [.github/workflows/main.yml:52](), [.github/workflows/main.yml:68]()

---

