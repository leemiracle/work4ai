<!-- source: DeepWiki mcp.deepwiki.com · repo codexu/note-gen · page 8 Development and Deployment · fetched 2026-11-19 -->

# Development and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [README.md](README.md)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [src-tauri/Cargo.lock](src-tauri/Cargo.lock)
- [src-tauri/Cargo.toml](src-tauri/Cargo.toml)
- [src-tauri/capabilities/default.json](src-tauri/capabilities/default.json)
- [src-tauri/src/lib.rs](src-tauri/src/lib.rs)
- [src-tauri/src/main.rs](src-tauri/src/main.rs)
- [src-tauri/src/screenshot.rs](src-tauri/src/screenshot.rs)
- [src-tauri/tauri.conf.json](src-tauri/tauri.conf.json)

</details>



This document covers the build process, continuous integration/deployment pipeline, and cross-platform release management for NoteGen. It explains how the application is compiled for five target platforms (Android, macOS, Windows, Linux, iOS), the automation workflows used for releases, and the platform-specific considerations that enable cross-platform functionality.

For details on the build configuration and dependency management, see [Build System](#8.1). For information on the GitHub Actions automation, see [CI/CD Pipeline](#8.2). For platform-specific implementation details, see [Cross-Platform Support](#8.3).

---

## Build Configuration Architecture

NoteGen uses a multi-layered build configuration system that coordinates frontend (Next.js) and backend (Tauri/Rust) compilation across platforms.

```mermaid
graph TB
    subgraph "Configuration Files"
        PkgJSON["package.json<br/>Frontend Scripts & Deps"]
        TauriConf["tauri.conf.json<br/>App Metadata & Build Config"]
        CargoToml["Cargo.toml<br/>Rust Dependencies"]
        CargoLock["Cargo.lock<br/>Dependency Lock"]
        PnpmLock["pnpm-lock.yaml<br/>Frontend Lock"]
    end
    
    subgraph "Build Processes"
        DevServer["pnpm dev<br/>Next.js Dev Server<br/>Port 3456"]
        ProdBuild["pnpm build<br/>Next.js SSG Export"]
        TauriBuild["tauri build<br/>Rust + Bundle"]
    end
    
    subgraph "Build Outputs"
        FrontendDist["out/<br/>Static HTML/JS/CSS"]
        RustBinary["target/release/<br/>note-gen executable"]
        Installers["Platform Installers<br/>.dmg, .exe, .msi, .deb, .appimage"]
        AndroidAPK["Android APK/AAB"]
    end
    
    PkgJSON --> DevServer
    PkgJSON --> ProdBuild
    TauriConf --> DevServer
    TauriConf --> TauriBuild
    CargoToml --> TauriBuild
    
    DevServer --> FrontendDist
    ProdBuild --> FrontendDist
    FrontendDist --> TauriBuild
    TauriBuild --> RustBinary
    TauriBuild --> Installers
    TauriBuild --> AndroidAPK
    
    CargoLock -.locks.-> CargoToml
    PnpmLock -.locks.-> PkgJSON
```

**Sources:** [src-tauri/tauri.conf.json:1-69](), [package.json:1-161](), [src-tauri/Cargo.toml:1-73]()

The `tauri.conf.json` file serves as the central configuration hub, defining build commands such as `beforeDevCommand: "pnpm dev"` and `beforeBuildCommand: "pnpm build"` [src-tauri/tauri.conf.json:7-9](). It also specifies the static output directory `frontendDist: "../out"` used by the Next.js export [src-tauri/tauri.conf.json:10]().

For details, see [Build System](#8.1).

---

## CI/CD Pipeline Architecture

The release workflow is defined in `.github/workflows/release.yml` and orchestrates multi-platform builds through GitHub Actions when changes are pushed to the `release` branch [.github/workflows/release.yml:3-7]().

```mermaid
graph TB
    subgraph "Trigger"
        PushRelease["git push origin release<br/>Branch: release"]
    end
    
    subgraph "Jobs"
        Android["build-android<br/>ubuntu-latest"]
        MacOS["publish-tauri<br/>macos-latest"]
        Ubuntu["publish-tauri<br/>ubuntu-24.04"]
        Windows["publish-tauri<br/>windows-latest"]
        UpgradeLink["upgradeLink-upload<br/>ubuntu-latest"]
    end
    
    subgraph "Outputs"
        AndroidArtifacts["APK & AAB<br/>Signed"]
        MacDMG[".dmg & .app<br/>Signed"]
        WinInstaller[".exe & .msi"]
        LinuxPkg[".deb & .appimage"]
        LatestJSON["latest.json<br/>Update Manifest"]
    end
    
    PushRelease --> Android
    PushRelease --> MacOS
    PushRelease --> Ubuntu
    PushRelease --> Windows
    
    Android --> AndroidArtifacts
    MacOS --> MacDMG
    Ubuntu --> LinuxPkg
    Windows --> WinInstaller
    
    Android --> UpgradeLink
    MacOS --> UpgradeLink
    Ubuntu --> LatestJSON
    LatestJSON --> UpgradeLink
    
    UpgradeLink --> Release["GitHub Release<br/>NoteGen v0.27.8"]
```

**Sources:** [.github/workflows/release.yml:1-324](), [src-tauri/tauri.conf.json:4]()

The pipeline handles complex tasks such as Android NDK setup [.github/workflows/release.yml:39-44](), APK signing with `apksigner` [.github/workflows/release.yml:148-155](), and Apple certificate importing for macOS builds [.github/workflows/release.yml:247-271]().

For details, see [CI/CD Pipeline](#8.2).

---

## Cross-Platform Support

NoteGen implements platform-specific behavior through Tauri's capabilities system and conditional compilation in Rust.

### Native Command Registration
The backend `main.rs` registers platform-specific commands and handles OS events, such as the `Reopen` event on macOS [src-tauri/src/main.rs:86-89]().

```mermaid
graph LR
    subgraph "Rust Backend (main.rs)"
        Handler["invoke_handler!"]
        Setup["app_setup::setup_app"]
        Tray["tray::init"]
    end

    subgraph "Platform Commands"
        Screenshot["screenshot::screenshot<br/>(Desktop Only)"]
        Fuzzy["fuzzy_search::fuzzy_search"]
        Device["device::get_device_id"]
    end

    subgraph "OS Targets"
        Win["Windows<br/>msvc"]
        Mac["macOS<br/>darwin"]
        Droid["Android<br/>linux-android"]
    end

    Handler --> Screenshot
    Handler --> Fuzzy
    Handler --> Device
    Setup --> OS{OS Detection}
    OS --> Win
    OS --> Mac
    OS --> Droid
```

**Sources:** [src-tauri/src/main.rs:57-78](), [src-tauri/src/main.rs:86-89](), [src-tauri/Cargo.toml:49-73]()

### Feature Gating
Capabilities are divided between `default.json` (shared) and `desktop.json` (desktop-specific features like global shortcuts and clipboard monitoring) [src-tauri/capabilities/default.json:1-155](). Rust dependencies like `xcap` for screenshots or `tauri-plugin-updater` are gated to non-mobile targets [src-tauri/Cargo.toml:49-56]().

For details, see [Cross-Platform Support](#8.3).

---

## Update and Release Management

NoteGen uses an automated update delivery system. The `tauri.conf.json` defines updater endpoints including a primary UpgradeLink API and a fallback GitHub Release URL [src-tauri/tauri.conf.json:61-64]().

- **Version Synchronization**: Versions are kept consistent across `package.json`, `tauri.conf.json`, and `Cargo.toml` [src-tauri/tauri.conf.json:4](), [package.json:3]().
- **Code Signing**: Artifacts are signed using a Minisign public key for the updater [src-tauri/tauri.conf.json:60]() and platform-specific certificates (Apple, Android Keystore) in the CI pipeline [.github/workflows/release.yml:118-124]().
- **Distribution**: The `upgradeLink-upload` job notifies the update service of new releases once build jobs complete [.github/workflows/release.yml:311-324]().

**Sources:** [src-tauri/tauri.conf.json:58-67](), [.github/workflows/release.yml:311-324]()

---

