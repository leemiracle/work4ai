<!-- source: DeepWiki mcp.deepwiki.com · repo YILS-LIN/short-video-factory · page 6 Build and Distribution System · fetched 2026-11-17 -->

# Build and Distribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [electron-builder.json5](electron-builder.json5)
- [package.json](package.json)
- [scripts/lipo-ffmpeg.js](scripts/lipo-ffmpeg.js)

</details>



This document explains the complete build pipeline, dependency management, CI/CD automation, and platform-specific packaging for the AI Short Video Factory application. The system orchestrates TypeScript compilation, Vite bundling, Electron packaging, and cross-platform distribution through GitHub Actions.

The build system consists of four interconnected subsystems: Build Configuration (section 6.1) defines compilation and packaging settings, Package Management (section 6.2) handles dependencies and scripts, CI/CD Pipeline (section 6.3) automates multi-platform releases, and FFmpeg Binary Management (section 6.4) ensures proper native binary distribution across architectures.

## Build Configuration

The build configuration is centralized in `electron-builder.json5`, which defines platform-specific packaging options, output directories, and asset inclusion patterns. The configuration uses Electron Builder's JSON5 format with schema validation.

### Electron Builder Configuration Structure

```mermaid
graph TB
    BuildConfig["electron-builder.json5"]
    
    subgraph "Core Settings"
        ProductName["productName: '短视频工厂'"]
        AppId["appId: com.yils.short-video-factory"]
        Asar["asar: true"]
        OutputDir["directories.output:<br/>release/${version}"]
    end
    
    subgraph "Files & Assets"
        Files["files:<br/>dist, dist-electron,<br/>dist-native, locales"]
        NpmRebuild["npmRebuild: false"]
        BeforePack["beforePack:<br/>scripts/before-pack.js"]
    end
    
    subgraph "Platform Targets"
        Mac["mac.target:<br/>dmg [universal]"]
        Win["win.target:<br/>nsis"]
        Linux["linux.target:<br/>AppImage"]
    end
    
    subgraph "Artifact Naming"
        MacArtifact["${name}-${version}-<br/>mac-${arch}-installer.${ext}"]
        WinArtifact["${name}-${version}-<br/>win-${arch}-setup.${ext}"]
        LinuxArtifact["${name}-${version}-<br/>linux-${arch}.${ext}"]
    end
    
    BuildConfig --> ProductName
    BuildConfig --> AppId
    BuildConfig --> Asar
    BuildConfig --> OutputDir
    BuildConfig --> Files
    BuildConfig --> NpmRebuild
    BuildConfig --> BeforePack
    BuildConfig --> Mac
    BuildConfig --> Win
    BuildConfig --> Linux
    Mac --> MacArtifact
    Win --> WinArtifact
    Linux --> LinuxArtifact
```

**Sources:** [electron-builder.json5:1-45]()

### Platform-Specific Build Targets

The configuration defines distinct packaging strategies for each operating system:

| Platform | Target Type | Architecture | Artifact Pattern |
|----------|-------------|--------------|------------------|
| macOS | `dmg` | `universal` | `${name}-${version}-mac-${arch}-installer.dmg` |
| Windows | `nsis` | Default | `${name}-${version}-win-${arch}-setup.exe` |
| Linux | `AppImage` | Default | `${name}-${version}-linux-${arch}.AppImage` |

The macOS build explicitly specifies `universal` architecture to create a single binary supporting both Intel (x64) and Apple Silicon (arm64). The Windows build uses NSIS installer with language code `0x0804` (Simplified Chinese) and allows installation directory customization [electron-builder.json5:32-37](). Linux builds produce AppImage packages for maximum distribution compatibility [electron-builder.json5:39-43]().

**Key Configuration Properties:**

- `asar: true` - Packages application into a single archive for performance and obfuscation [electron-builder.json5:6]()
- `npmRebuild: false` - Uses prebuilt native binaries instead of rebuilding during packaging [electron-builder.json5:11]()
- `beforePack: './scripts/before-pack.js'` - Executes custom script before packaging begins [electron-builder.json5:12]()
- `publish: null` - Disables automatic publishing to prevent duplicate releases [electron-builder.json5:44]()

**Sources:** [electron-builder.json5:1-45]()

### Output Directory Structure

The build system outputs to a version-specific directory structure: `release/${version}/`. This pattern isolates each release version and is referenced in both the Electron Builder configuration [electron-builder.json5:8]() and the GitHub Actions workflow [.github/workflows/build.yml:79-84](). The structure contains platform-specific installers (.dmg, .exe, .deb, .rpm, .AppImage) along with metadata files.

**Sources:** [electron-builder.json5:7-9](), [.github/workflows/build.yml:79-84]()

## Package Management

Package management is handled through `pnpm` with strict version enforcement and specialized handling for native dependencies. The `package.json` file serves as the central configuration hub, defining scripts, dependencies, and build constraints.

### Package Scripts and Build Pipeline

```mermaid
flowchart LR
    subgraph "Development"
        Dev["npm run dev<br/>(cross-env + vite)"]
        Preview["npm run preview<br/>(vite preview)"]
    end
    
    subgraph "Build Pipeline"
        Build["npm run build"]
        VueTsc["vue-tsc<br/>(TypeScript compilation)"]
        ViteBuild["vite build<br/>(Bundle frontend + electron)"]
        ElectronBuilder["electron-builder<br/>(Package for platforms)"]
    end
    
    subgraph "Maintenance"
        Format["npm run format<br/>(prettier --write .)"]
        Preinstall["preinstall<br/>(npx only-allow pnpm)"]
        Postinstall["postinstall<br/>(scripts/post-install.js)"]
        LipoFFmpeg["lipo-ffmpeg<br/>(scripts/lipo-ffmpeg.js)"]
    end
    
    Build --> VueTsc
    VueTsc --> ViteBuild
    ViteBuild --> ElectronBuilder
    
    Dev -.->|Development mode| ViteBuild
```

**Sources:** [package.json:13-21]()

### Script Execution Order and Hooks

The build pipeline chains multiple commands in sequence through the `build` script [package.json:15]():

1. `vue-tsc` - Compiles TypeScript without emitting files (type checking only)
2. `vite build` - Bundles Vue.js frontend and Electron main process code
3. `electron-builder` - Packages the application for target platforms

The `postinstall` hook executes `scripts/post-install.js` automatically after dependency installation [package.json:19](), which handles FFmpeg binary setup. The `lipo-ffmpeg` script creates universal macOS binaries by merging x64 and arm64 architectures [package.json:20]().

**Sources:** [package.json:13-21]()

### Dependency Categories

The project segregates dependencies into runtime and development categories:

**Runtime Dependencies** (bundled with application):

| Package | Version | Purpose |
|---------|---------|---------|
| `axios` | ^1.11.0 | HTTP client for LLM API calls |
| `better-sqlite3` | 9.6.0 | Native SQLite database bindings |
| `ffmpeg-static` | ^5.2.0 | Static FFmpeg binary distribution |
| `i18next` | ^25.4.0 | Internationalization framework |
| `i18next-fs-backend` | ^2.3.2 | File system backend for main process |
| `music-metadata` | ^11.7.3 | Audio file metadata extraction |
| `subtitle` | 4.2.2-alpha.0 | Caption/subtitle file parsing |
| `ws` | ^8.18.3 | WebSocket library for TTS streaming |

**Development Dependencies** (build-time only):

- `electron` ^22.3.27 - Desktop application framework
- `electron-builder` ^24.13.3 - Cross-platform packaging
- `vite` ^7.0.3 - Development server and bundler
- `vue` ^3.5.17 - Frontend framework
- `vuetify` ^3.11.5 - Material Design component library
- `typescript` 5.6.2 - Type system and compiler
- `pinia` ^3.0.3 - State management

**Sources:** [package.json:22-64]()

### Native Module Configuration

The `pnpm` configuration block specifies custom handling for native modules:

```json
{
  "pnpm": {
    "ignoredBuiltDependencies": [
      "better-sqlite3",
      "ffmpeg-static"
    ],
    "onlyBuiltDependencies": [
      "@parcel/watcher",
      "bufferutil",
      "electron",
      "esbuild",
      "utf-8-validate",
      "vue-demi"
    ]
  }
}
```

The `ignoredBuiltDependencies` array prevents pnpm from rebuilding `better-sqlite3` and `ffmpeg-static`, relying on prebuilt binaries instead [package.json:66-69](). The `onlyBuiltDependencies` whitelist ensures critical native modules are properly built for the target platform [package.json:70-77]().

**Sources:** [package.json:65-78]()

### Version Constraints and Package Manager

The project enforces strict version requirements to ensure build reproducibility:

- **Node.js**: `>=22.17.0` - Required for native module compatibility and ES module support
- **pnpm**: `>=10.12.4` - Specific package manager version for lock file stability
- **Package Manager**: `pnpm@10.12.4` - Enforced through package manager field

The `preinstall` script uses `npx only-allow pnpm` to prevent installation with npm or yarn [package.json:18](), ensuring consistent dependency resolution across development environments.

**Sources:** [package.json:18](), [package.json:79-83]()

## CI/CD Pipeline

The GitHub Actions workflow automates cross-platform building and releasing. The workflow file `.github/workflows/build.yml` defines a matrix strategy that builds for macOS, Windows, and Linux in parallel, then publishes artifacts as a unified GitHub Release.

### Build Workflow Trigger and Matrix Strategy

The workflow activates on Git tag pushes matching pattern `v*` [.github/workflows/build.yml:4-6](). The matrix strategy defines three OS targets:

```yaml
strategy:
  matrix:
    os: [macos-latest, windows-latest, ubuntu-latest]
```

Each matrix job executes independently on GitHub-hosted runners, producing platform-specific artifacts [.github/workflows/build.yml:12-14]().

**Sources:** [.github/workflows/build.yml:1-14]()

### Platform-Specific Build Steps

```mermaid
graph TB
    subgraph "Workflow: build.yml"
        Trigger["on.push.tags: 'v*'"]
        Matrix["strategy.matrix.os"]
    end
    
    subgraph "Common Steps"
        Checkout["actions/checkout@v4"]
        NodeSetup["actions/setup-node@v4<br/>node-version: 22.17.0"]
        PnpmInstall["npm install -g pnpm@10.12.4<br/>pnpm install"]
    end
    
    subgraph "macOS Build"
        MacEnv["env.ELECTRON_BUILDER_EXTRA_ARGS:<br/>--universal"]
        LipoFFmpeg["pnpm run lipo-ffmpeg"]
        MacBuild["pnpm run build"]
        MacDMG["Artifact:<br/>${name}-${version}-mac-universal-installer.dmg"]
    end
    
    subgraph "Windows Build"
        WinBuild["pnpm run build"]
        WinExe["Artifact:<br/>${name}-${version}-win-x64-setup.exe"]
    end
    
    subgraph "Linux Build"
        AptInstall["apt-get install:<br/>libgtk-3-dev, webkit2gtk-4.0,<br/>libappindicator3-dev, librsvg2-dev, patchelf"]
        LinuxBuild["pnpm run build"]
        LinuxAppImage["Artifact:<br/>${name}-${version}-linux-x64.AppImage"]
    end
    
    subgraph "Release Publication"
        GetVersion["Get version from tag:<br/>VERSION=${GITHUB_REF#refs/tags/v}"]
        ReadChangelog["Read release notes from CHANGELOG.md:<br/>awk pattern matching"]
        PublishRelease["softprops/action-gh-release@v2"]
    end
    
    Trigger --> Matrix
    Matrix --> Checkout
    Checkout --> NodeSetup
    NodeSetup --> PnpmInstall
    
    PnpmInstall --> MacEnv
    MacEnv --> LipoFFmpeg
    LipoFFmpeg --> MacBuild
    MacBuild --> MacDMG
    
    PnpmInstall --> WinBuild
    WinBuild --> WinExe
    
    PnpmInstall --> AptInstall
    AptInstall --> LinuxBuild
    LinuxBuild --> LinuxAppImage
    
    MacDMG --> GetVersion
    WinExe --> GetVersion
    LinuxAppImage --> GetVersion
    GetVersion --> ReadChangelog
    ReadChangelog --> PublishRelease
```

**Sources:** [.github/workflows/build.yml:1-89]()

### macOS Universal Binary Build

The macOS build requires special handling to create a universal binary supporting both Intel and Apple Silicon architectures:

1. Set environment variable: `ELECTRON_BUILDER_EXTRA_ARGS="--universal"` [.github/workflows/build.yml:34]()
2. Execute `pnpm run lipo-ffmpeg` to merge FFmpeg binaries [.github/workflows/build.yml:35]()
3. Run standard build command: `pnpm run build` [.github/workflows/build.yml:36]()
4. Disable code signing: `CSC_IDENTITY_AUTO_DISCOVERY: false` [.github/workflows/build.yml:39]()

The universal binary creation is critical because `ffmpeg-static` provides separate x64 and arm64 binaries. The `lipo-ffmpeg` script merges these into a single fat binary that works on both architectures.

**Sources:** [.github/workflows/build.yml:30-40]()

### Linux System Dependencies

The Linux build step installs required system libraries before compilation [.github/workflows/build.yml:52-55]():

```bash
sudo apt-get update
sudo apt-get install -y libgtk-3-dev webkit2gtk-4.0 \
  libappindicator3-dev librsvg2-dev patchelf
```

These dependencies are necessary for:
- `libgtk-3-dev` - GTK+ 3 UI toolkit
- `webkit2gtk-4.0` - WebKit rendering engine
- `libappindicator3-dev` - System tray integration
- `librsvg2-dev` - SVG icon rendering
- `patchelf` - ELF binary patching for AppImage

**Sources:** [.github/workflows/build.yml:50-57]()

### Version Extraction and Changelog Parsing

The workflow extracts version information and release notes through shell scripting:

**Version Extraction** [.github/workflows/build.yml:60-63]():
```bash
echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_ENV
```
This removes the `refs/tags/v` prefix from the Git reference, leaving only the semantic version (e.g., `1.1.10`).

**Changelog Parsing** [.github/workflows/build.yml:66-73]():
```bash
NOTES=$(awk "/## \[v${{ env.VERSION }}\]/{p=1;print;next} /## \[v/{p=0}p" CHANGELOG.md)
```
The awk command extracts content between version headers in `CHANGELOG.md`, starting from `## [v$VERSION]` and ending at the next version header.

**Sources:** [.github/workflows/build.yml:59-73]()

### Artifact Publication

The final step uses `softprops/action-gh-release@v2` to create a GitHub Release [.github/workflows/build.yml:76-89]():

**Artifact Patterns**:
- `release/${{ env.VERSION }}/*.dmg` - macOS installer
- `release/${{ env.VERSION }}/*.exe` - Windows setup
- `release/${{ env.VERSION }}/*.deb` - Debian package
- `release/${{ env.VERSION }}/*.rpm` - RPM package
- `release/${{ env.VERSION }}/*.AppImage` - Linux AppImage

The action publishes all matching artifacts from the version-specific output directory [.github/workflows/build.yml:79-84](), attaches the parsed changelog as release notes [.github/workflows/build.yml:85](), and sets `draft: false` and `prerelease: false` to immediately publish the release [.github/workflows/build.yml:86-87]().

**Sources:** [.github/workflows/build.yml:76-89]()

## Build System Technology Stack

### Core Build Dependencies

The build system leverages several key technologies for different aspects of the development and packaging process:

| Technology | Purpose | Configuration |
|------------|---------|---------------|
| `electron-builder` | Cross-platform packaging | Configured via `package.json` |
| `vite` | Frontend bundling and dev server | Module-based bundling |
| `vue-tsc` | TypeScript compilation | Vue.js TypeScript support |
| `cross-env` | Environment variable management | Cross-platform compatibility |
| `pnpm` | Package manager | Workspace and dependency management |

**Sources:** [package.json:29-58]()

### Native Module Handling

The application includes native dependencies that require special handling during build:

- `better-sqlite3`: Native SQLite bindings, version pinned to `9.6.0`
- `ffmpeg-static`: Static FFmpeg binary distribution
- Platform-specific rebuild requirements during CI/CD

**Sources:** [package.json:21-27]()

## Environment and Version Constraints

The project enforces specific runtime and tooling versions to ensure build consistency:

### Engine Requirements

```json
{
  "engines": {
    "node": ">=22.17.0",
    "pnpm": ">=10.12.4"
  },
  "packageManager": "pnpm@10.12.4"
}
```

These constraints ensure:
- Node.js compatibility with native modules
- pnpm version consistency across development environments
- Reproducible builds in CI/CD environments

**Sources:** [package.json:60-64]()

### Development Environment Setup

The build system includes safeguards and automation:
- `preinstall` script enforces pnpm usage with `npx only-allow pnpm`
- `postinstall` script executes custom setup via `scripts/post-install.js`
- Cross-platform environment variable handling with `cross-env`

**Sources:** [package.json:18-19]()

---

