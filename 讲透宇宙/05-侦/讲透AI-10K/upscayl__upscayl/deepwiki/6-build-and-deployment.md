<!-- source: DeepWiki mcp.deepwiki.com · repo upscayl/upscayl · page 6 Build and Deployment · fetched 2026-11-19 -->

# Build and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [common/feature-flags.ts](common/feature-flags.ts)
- [download.jpg](download.jpg)
- [mas.json](mas.json)
- [renderer/components/main-content/onboarding-dialog.tsx](renderer/components/main-content/onboarding-dialog.tsx)
- [resources/models/high-fidelity-4x.bin](resources/models/high-fidelity-4x.bin)
- [resources/models/high-fidelity-4x.param](resources/models/high-fidelity-4x.param)
- [screen1.png](screen1.png)

</details>



This document covers Upscayl's build system, packaging configuration, CI/CD pipeline, and deployment process across multiple platforms. It details how the Electron application is compiled, packaged, and distributed through various channels including GitHub Releases, Mac App Store, Flathub, and other package managers.

For information about platform-specific features and runtime considerations, see [Platform Support](#5). For development setup and local building, see [Setup Development Environment](#7.1).

## Build System Overview

Upscayl uses a multi-platform build system centered around Electron Builder with GitHub Actions for automated CI/CD. The build process handles cross-platform compilation, code signing, and distribution to multiple channels simultaneously.

### Build Architecture

```mermaid
graph TB
    subgraph "Source Control"
        SRC["Source Code"]
        TAG["Git Tag v*"]
    end
    
    subgraph "GitHub Actions"
        TRIGGER["main.yml workflow"]
        LINUX["linux job"]
        MACOS["macos job"] 
        WINDOWS["windows job"]
    end
    
    subgraph "Build Tools"
        ELECTRON["electron-builder"]
        NODE["Node.js 18"]
        SHARP["Sharp rebuild"]
    end
    
    subgraph "Packaging Configs"
        PACKAGE["package.json"]
        MAS["mas.json"]
        FLATPAK["flatpak config"]
    end
    
    subgraph "Artifacts"
        GITHUB_REL["GitHub Releases"]
        APP_STORE["Mac App Store"]
        FLATHUB["Flathub"]
        DEB["DEB packages"]
        RPM["RPM packages"]
        APPIMAGE["AppImage"]
    end
    
    TAG --> TRIGGER
    TRIGGER --> LINUX
    TRIGGER --> MACOS  
    TRIGGER --> WINDOWS
    
    LINUX --> ELECTRON
    MACOS --> ELECTRON
    WINDOWS --> ELECTRON
    
    ELECTRON --> PACKAGE
    MACOS --> MAS
    LINUX --> FLATPAK
    
    ELECTRON --> GITHUB_REL
    MAS --> APP_STORE
    FLATPAK --> FLATHUB
    LINUX --> DEB
    LINUX --> RPM
    LINUX --> APPIMAGE
```

Sources: [.github/workflows/main.yml:1-69](), [mas.json:1-52]()

### Key Build Components

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| `electron-builder` | Main packaging tool | `package.json` scripts |
| `mas.json` | Mac App Store builds | Code signing, entitlements |
| `main.yml` | CI/CD automation | Platform matrix, secrets |
| `Sharp` | Image processing library | Platform-specific rebuilds |
| Resource binaries | AI processing executables | `resources/*/bin/` |

Sources: [.github/workflows/main.yml:20-28](), [mas.json:4-51]()

## Build Configuration

### Electron Builder Setup

The build system uses npm scripts to orchestrate different build targets:

- `publish-linux-app` - Linux builds with multiple formats
- `publish-mac-universal-app` - Universal macOS builds  
- `publish-win-app` - Windows builds
- `publish-mas-app` - Mac App Store specific builds

```mermaid
graph LR
    subgraph "NPM Scripts"
        LINUX_SCRIPT["publish-linux-app"]
        MAC_SCRIPT["publish-mac-universal-app"] 
        WIN_SCRIPT["publish-win-app"]
        MAS_SCRIPT["publish-mas-app"]
    end
    
    subgraph "Electron Builder"
        BUILDER["electron-builder"]
        CONFIGS["Build configs"]
    end
    
    subgraph "Platform Outputs"
        LINUX_OUT["AppImage, DEB, RPM"]
        MAC_OUT["DMG, ZIP"]
        WIN_OUT["EXE, NSIS"]
        MAS_OUT["PKG for App Store"]
    end
    
    LINUX_SCRIPT --> BUILDER
    MAC_SCRIPT --> BUILDER
    WIN_SCRIPT --> BUILDER
    MAS_SCRIPT --> BUILDER
    
    BUILDER --> CONFIGS
    CONFIGS --> LINUX_OUT
    CONFIGS --> MAC_OUT  
    CONFIGS --> WIN_OUT
    CONFIGS --> MAS_OUT
```

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:52](), [.github/workflows/main.yml:68]()

### Resource Management

The build process includes platform-specific resources:

```mermaid
graph TB
    subgraph "Resource Structure"
        RESOURCES["resources/"]
        MODELS["models/"]
        LINUX_BIN["linux/bin/"]
        MAC_BIN["darwin/bin/"]
        WIN_BIN["win32/bin/"]
    end
    
    subgraph "AI Models"
        STANDARD["upscayl-standard-4x"]
        REMACRI["remacri-4x"] 
        HFA2K["high-fidelity-4x"]
        ULTRASHARP["ultrasharp-4x"]
    end
    
    subgraph "Platform Binaries"
        UPSCAYL_BIN["upscayl-bin"]
        VULKAN["Vulkan dependencies"]
    end
    
    RESOURCES --> MODELS
    RESOURCES --> LINUX_BIN
    RESOURCES --> MAC_BIN
    RESOURCES --> WIN_BIN
    
    MODELS --> STANDARD
    MODELS --> REMACRI
    MODELS --> HFA2K
    MODELS --> ULTRASHARP
    
    LINUX_BIN --> UPSCAYL_BIN
    MAC_BIN --> UPSCAYL_BIN
    WIN_BIN --> UPSCAYL_BIN
```

Sources: [mas.json:8-19](), [resources/models/high-fidelity-4x.param:1-10]()

## CI/CD Pipeline

### GitHub Actions Workflow

The main deployment workflow is triggered by version tags and handles parallel builds across platforms:

```mermaid
graph TB
    subgraph "Triggers"
        TAG_PUSH["push: tags: v*"]
        MANUAL["workflow_dispatch"]
    end
    
    subgraph "Build Matrix"
        UBUNTU["ubuntu-20.04"]
        MACOS13["macos-13"]
        WINDOWS["windows-latest"]
    end
    
    subgraph "Build Steps"
        CHECKOUT["actions/checkout@v3"]
        NODE_SETUP["actions/setup-node@v3.5.0"]
        DEPS["Install dependencies"]
        SHARP_REBUILD["Platform-specific Sharp"]
        BUILD["Electron build"]
        PUBLISH["GitHub release"]
    end
    
    subgraph "Secrets & Environment"
        GH_TOKEN["GITHUB_TOKEN"]
        CSC_KEY["CSC_KEY_PASSWORD"]
        APPLE_ID["APPLEID, APPLEIDPASS"]
        TEAM_ID["TEAMID"]
        PROVISION["PROVISION_PROFILE"]
    end
    
    TAG_PUSH --> UBUNTU
    TAG_PUSH --> MACOS13
    TAG_PUSH --> WINDOWS
    MANUAL --> UBUNTU
    MANUAL --> MACOS13
    MANUAL --> WINDOWS
    
    UBUNTU --> CHECKOUT
    MACOS13 --> CHECKOUT
    WINDOWS --> CHECKOUT
    
    CHECKOUT --> NODE_SETUP
    NODE_SETUP --> DEPS
    DEPS --> SHARP_REBUILD
    SHARP_REBUILD --> BUILD
    BUILD --> PUBLISH
    
    MACOS13 --> CSC_KEY
    MACOS13 --> APPLE_ID
    MACOS13 --> TEAM_ID
    MACOS13 --> PROVISION
    
    UBUNTU --> GH_TOKEN
    MACOS13 --> GH_TOKEN
    WINDOWS --> GH_TOKEN
```

Sources: [.github/workflows/main.yml:4-8](), [.github/workflows/main.yml:32-39](), [.github/workflows/main.yml:11-69]()

### Platform-Specific Build Steps

Each platform requires specific handling:

**Linux Build Process:**
- Install system dependencies (`elfutils`, `rpm`)
- Global `node-gyp` installation
- Sharp rebuild for `x64/linux/glibc`
- Multiple output formats (AppImage, DEB, RPM)

**macOS Build Process:**
- Code signing certificate setup (`CSC_LINK`, `CSC_KEY_PASSWORD`)
- Provisioning profile deployment
- Universal binary creation (x64 + arm64)
- Notarization with Apple ID credentials

**Windows Build Process:**
- Standard npm dependencies installation
- Windows-specific electron-builder configuration
- NSIS installer generation

Sources: [.github/workflows/main.yml:20-28](), [.github/workflows/main.yml:45-52](), [.github/workflows/main.yml:63-68]()

## Platform-Specific Builds

### macOS Configuration

The Mac App Store build uses specialized configuration in `mas.json`:

```mermaid
graph TB
    subgraph "Mac Build Types"
        MAS_BUILD["mas (App Store)"]
        MAC_BUILD["mac (Direct)"]
    end
    
    subgraph "Code Signing"
        CERT["CSC_LINK certificate"]
        PASSWORD["CSC_KEY_PASSWORD"]
        PROVISION_PROF["embedded.provisionprofile"]
    end
    
    subgraph "Entitlements"
        MAS_ENTITLE["entitlements.mas.plist"]
        MAS_INHERIT["entitlements.mas.inherit.plist"]
        MAC_ENTITLE["entitlements.mac.plist"]
    end
    
    subgraph "App Properties"
        APP_ID["org.upscayl.Upscayl"]
        CATEGORY["public.app-category.photography"]
        MIN_VERSION["macOS 12.0.0"]
        UNIVERSAL["Universal (x64 + arm64)"]
    end
    
    MAS_BUILD --> CERT
    MAC_BUILD --> CERT
    CERT --> PASSWORD
    MAS_BUILD --> PROVISION_PROF
    
    MAS_BUILD --> MAS_ENTITLE
    MAS_BUILD --> MAS_INHERIT
    MAC_BUILD --> MAC_ENTITLE
    
    MAS_BUILD --> APP_ID
    MAC_BUILD --> APP_ID
    APP_ID --> CATEGORY
    APP_ID --> MIN_VERSION
    APP_ID --> UNIVERSAL
```

Sources: [mas.json:20-50](), [.github/workflows/main.yml:49-50]()

### Linux Distribution

Linux builds support multiple distribution formats and package managers:

| Format | Use Case | Generated By |
|--------|----------|--------------|
| AppImage | Universal Linux binary | electron-builder |
| DEB | Debian/Ubuntu packages | electron-builder |
| RPM | RedHat/Fedora packages | electron-builder |
| Flatpak | Sandboxed distribution | Separate workflow |

The build process installs distribution-specific tools like `rpm` package manager support.

Sources: [.github/workflows/main.yml:22-23]()

### Feature Flags in Builds

Build-time feature flags control certain functionality:

```mermaid
graph LR
    subgraph "Feature Flags"
        APP_STORE["APP_STORE_BUILD: false"]
        CLOUD_INFO["SHOW_UPSCAYL_CLOUD_INFO: false"]
    end
    
    subgraph "Build Impact"
        BEHAVIOR["Runtime behavior"]
        UI_ELEMENTS["UI components"]
        API_ACCESS["API endpoints"]
    end
    
    APP_STORE --> BEHAVIOR
    CLOUD_INFO --> UI_ELEMENTS
    CLOUD_INFO --> API_ACCESS
```

Sources: [common/feature-flags.ts:1-9]()

## Distribution Channels

### Automated Publishing

The build system automatically publishes to multiple channels upon successful builds:

```mermaid
graph TB
    subgraph "Source Builds"
        LINUX_BUILD["Linux build"]
        MAC_BUILD["macOS build"]
        WIN_BUILD["Windows build"]
    end
    
    subgraph "Primary Distribution"
        GITHUB_RELEASES["GitHub Releases"]
    end
    
    subgraph "Platform Stores"
        MAC_STORE["Mac App Store"]
        FLATHUB_STORE["Flathub"]
    end
    
    subgraph "Package Managers"
        HOMEBREW["Homebrew"]
        AUR["Arch AUR"]
        CHOCOLATEY["Chocolatey"]
    end
    
    LINUX_BUILD --> GITHUB_RELEASES
    MAC_BUILD --> GITHUB_RELEASES
    WIN_BUILD --> GITHUB_RELEASES
    
    MAC_BUILD --> MAC_STORE
    LINUX_BUILD --> FLATHUB_STORE
    
    GITHUB_RELEASES --> HOMEBREW
    GITHUB_RELEASES --> AUR
    GITHUB_RELEASES --> CHOCOLATEY
```

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:38](), [.github/workflows/main.yml:65]()

### Release Asset Management

Each platform build generates specific assets:

- **Linux**: `.AppImage`, `.deb`, `.rpm` files
- **macOS**: `.dmg`, `.zip` for direct distribution; `.pkg` for App Store
- **Windows**: `.exe` installer, portable builds

The GitHub token (`GH_TOKEN`) enables automatic release creation and asset uploads to the repository's releases page.

Sources: [.github/workflows/main.yml:28](), [.github/workflows/main.yml:38](), [.github/workflows/main.yml:65]()

---

