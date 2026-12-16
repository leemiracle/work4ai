<!-- source: DeepWiki mcp.deepwiki.com · repo ai-shifu/ChatALL · page 5 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy.yml](.github/workflows/deploy.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [vue.config.js](vue.config.js)

</details>



This document provides an overview of ChatALL's development process, build system, and key architectural considerations for contributors. It covers the essential information developers need to understand before working on ChatALL, including the development environment, build pipeline, and project structure.

For specific information about building and releasing the application, see [Building and Releasing](#5.1). For guidance on implementing new bot integrations, see [Adding New Bots](#5.2). For details about the application update mechanism, see [Application Updates](#5.3). For contribution guidelines and workflows, see [Contributing](#5.4).

## Development Environment Overview

ChatALL is built using Electron with Vue.js as the frontend framework. The application uses a hybrid architecture where the main process handles system-level operations while the renderer process manages the user interface and bot interactions.

### Technology Stack

| Component | Technology | Purpose |
|-----------|------------|---------|
| Desktop Framework | Electron | Cross-platform desktop application |
| Frontend Framework | Vue.js 3 | Reactive user interface |
| UI Library | Vuetify | Material Design components |
| State Management | Vuex | Centralized application state |
| Build Tool | Vue CLI | Development and build tooling |
| Package Manager | npm | Dependency management |

The development setup requires Node.js 20.x and Python 3.11 for building native dependencies. The build configuration is defined in `vue.config.js` which configures both Vue CLI and electron-builder settings.

**Sources:** [vue.config.js:1-50](), [.github/workflows/release.yml:16-18](), [.github/workflows/release.yml:74-76]()

## Build System Architecture

The build system uses electron-builder to create platform-specific packages and Vue CLI to compile the frontend application. The configuration supports multiple target platforms with specific optimizations for each.

### Build Configuration Flow

```mermaid
graph TD
    subgraph "Build Configuration"
        VueConfig["vue.config.js"]
        ElectronBuilder["electronBuilder options"]
        BuilderOptions["builderOptions"]
    end
    
    subgraph "Platform Targets"
        MacTarget["mac: { target: default, notarize: true }"]
        WinTarget["win: { target: nsis, arch: x64 }"]
        LinuxTarget["linux: { target: [AppImage, deb] }"]
    end
    
    subgraph "Build Artifacts"
        MacArtifact["ChatALL-version-mac-arch.dmg"]
        WinArtifact["ChatALL-version-win-x64.exe"]
        LinuxArtifact["ChatALL-version-linux.AppImage"]
        DebArtifact["ChatALL-version-linux.deb"]
    end
    
    VueConfig --> ElectronBuilder
    ElectronBuilder --> BuilderOptions
    BuilderOptions --> MacTarget
    BuilderOptions --> WinTarget
    BuilderOptions --> LinuxTarget
    
    MacTarget --> MacArtifact
    WinTarget --> WinArtifact
    LinuxTarget --> LinuxArtifact
    LinuxTarget --> DebArtifact
```

The build system includes several key configurations:
- **App Identity**: `appId: "ai.chatall"` and `productName: "ChatALL"`
- **Artifact Naming**: `"${productName}-${version}-${os}-${arch}.${ext}"`
- **Compression**: `compression: "maximum"` for smaller package sizes
- **Custom File Protocol**: `customFileProtocol: "./"` to resolve asset loading issues

**Sources:** [vue.config.js:6-50]()

## CI/CD Pipeline Architecture

The continuous integration and deployment system uses GitHub Actions to automate building and releasing across all supported platforms. The pipeline is triggered by version tags and runs parallel builds for each platform.

### Release Pipeline Flow

```mermaid
graph TB
    subgraph "Trigger"
        TagPush["git push tag v*.*.*"]
    end
    
    subgraph "Parallel Builds"
        MacOSJob["build-and-release-macos"]
        UbuntuJob["build-and-release-ubuntu"] 
        WindowsJob["build-and-release-windows"]
    end
    
    subgraph "Build Steps"
        Checkout["actions/checkout@v2"]
        NodeSetup["actions/setup-node@v3 (Node 20.x)"]
        PythonSetup["actions/setup-python@v4 (Python 3.11)"]
        NpmInstall["npm install"]
        BuildRelease["npm run release-{platform}"]
    end
    
    subgraph "Platform-Specific"
        MacSigning["CSC_LINK + CSC_KEY_PASSWORD"]
        MacNotarize["APPLE_ID + APPLE_APP_SPECIFIC_PASSWORD"]
        AllPlatforms["GH_TOKEN for release"]
    end
    
    subgraph "Outputs"
        GitHubRelease["GitHub Release"]
        Artifacts["Platform-specific packages"]
    end
    
    TagPush --> MacOSJob
    TagPush --> UbuntuJob
    TagPush --> WindowsJob
    
    MacOSJob --> Checkout
    UbuntuJob --> Checkout
    WindowsJob --> Checkout
    
    Checkout --> NodeSetup
    NodeSetup --> PythonSetup
    PythonSetup --> NpmInstall
    NpmInstall --> BuildRelease
    
    BuildRelease --> MacSigning
    BuildRelease --> MacNotarize
    BuildRelease --> AllPlatforms
    
    MacSigning --> GitHubRelease
    MacNotarize --> GitHubRelease
    AllPlatforms --> GitHubRelease
    
    GitHubRelease --> Artifacts
```

Each platform job includes:
- **Environment Setup**: Node.js 20.x and Python 3.11 installation
- **Dependency Installation**: `npm install` for all project dependencies
- **Platform-Specific Building**: Using dedicated npm scripts for each platform
- **Code Signing**: macOS builds include certificate signing and notarization
- **Release Publishing**: Automated upload to GitHub Releases

**Sources:** [.github/workflows/release.yml:1-86]()

## Development Workflow

### Local Development Setup

The development environment requires specific Node.js and Python versions to ensure compatibility with native dependencies. The build system automatically handles the compilation of both the Vue.js frontend and Electron main process.

### Development vs Production Builds

| Aspect | Development | Production |
|--------|-------------|------------|
| File Protocol | Standard web protocols | Custom file protocol (`./`) |
| Asset Loading | Hot reload enabled | Optimized bundling |
| Debugging | Vue DevTools enabled | DevTools disabled |
| Performance | Development optimizations | Maximum compression |

The `customFileProtocol: "./"` configuration in `vue.config.js` resolves asset loading issues specific to Electron production builds where CSS resources with `app://` URLs fail to load.

**Sources:** [vue.config.js:42-47]()

## Documentation Deployment

A separate CI/CD pipeline handles documentation deployment to GitHub Pages. This pipeline builds the project documentation and deploys it automatically when changes are pushed to the main branch.

### Documentation Pipeline

```mermaid
graph LR
    subgraph "Documentation Deploy"
        MainPush["Push to main branch"]
        BuildStep["npm run build"]
        DeployStep["github-pages-deploy-action"]
        GitHubPages["GitHub Pages (gh-pages branch)"]
    end
    
    MainPush --> BuildStep
    BuildStep --> DeployStep
    DeployStep --> GitHubPages
```

The documentation build uses the same Node.js 20 environment and deploys the `dist` folder contents to the `gh-pages` branch for GitHub Pages hosting.

**Sources:** [.github/workflows/deploy.yml:1-32]()

## Architecture Considerations for Developers

### Build System Integration Points

When working on ChatALL, developers should understand these key integration points:

1. **Electron Builder Configuration**: Platform-specific settings in `vue.config.js`
2. **Asset Management**: Icon files and build resources in `src/assets`
3. **Cross-Platform Compatibility**: Different target architectures and package formats
4. **Code Signing**: Certificate management for macOS and Windows distributions

### Development Environment Requirements

The build system dependencies include:
- **Node.js 20.x**: Required for modern JavaScript features and Vue 3 compatibility
- **Python 3.11**: Needed for native module compilation (particularly for bot integrations)
- **Platform-specific tools**: Xcode Command Line Tools (macOS), Visual Studio Build Tools (Windows)

Understanding these requirements is essential for successful local development and debugging build issues.

**Sources:** [vue.config.js:1-50](), [.github/workflows/release.yml:16-24](), [.github/workflows/release.yml:48-53](), [.github/workflows/release.yml:70-77]()

---

