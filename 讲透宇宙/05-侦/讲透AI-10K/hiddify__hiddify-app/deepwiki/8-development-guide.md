<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 8 Development Guide · fetched 2026-11-19 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitchangelog.rc](.gitchangelog.rc)
- [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop)
- [.github/help/mac-windows/Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url)
- [.github/release_message.md](.github/release_message.md)
- [.github/workflows/add_signed_microsft.yml](.github/workflows/add_signed_microsft.yml)
- [CHANGELOG.md](CHANGELOG.md)

</details>



This document provides resources and guidance for developers contributing to the Hiddify project. It covers development environment setup, project structure, key workflows, and testing practices. 

For detailed release history and version changes, see [Version History](#8.1). For contribution guidelines and coding standards, see [Contributing](#8.2). For information about the build system and CI/CD pipeline, see [Build System](#3). For platform-specific implementation details, see [Platform Integration](#5).

---

## Development Prerequisites

### Required Tools

The Hiddify project requires the following development tools:

| Tool | Version | Purpose |
|------|---------|---------|
| Flutter SDK | Latest stable | Cross-platform UI framework |
| Dart SDK | Included with Flutter | Primary programming language |
| Git | Latest | Version control |
| Make | Any | Build automation |

### Platform-Specific Requirements

**Android Development:**
- Android SDK 21+ (compile SDK 34)
- Android NDK
- Gradle 8.0+
- Kotlin 1.9+

**iOS Development:**
- Xcode 14+
- CocoaPods
- iOS 12.0+ deployment target
- macOS host machine required

**Desktop Development:**
- CMake 3.15+
- Ninja build system
- Platform-specific compilers:
  - Windows: Visual Studio 2019+ or MSVC
  - Linux: GCC or Clang with libc++
  - macOS: Xcode Command Line Tools

**Sources:** [CHANGELOG.md:180](), Platform build configurations

---

## Project Structure Overview

The codebase follows a modular architecture with clear separation of concerns:

```mermaid
graph TB
    Root["Repository Root"]
    Lib["lib/<br/>(Dart/Flutter Code)"]
    Android["android/<br/>(Android Native)"]
    iOS["ios/<br/>(iOS Native)"]
    Windows["windows/<br/>(Windows Native)"]
    MacOS["macos/<br/>(macOS Native)"]
    Linux["linux/<br/>(Linux Native)"]
    Assets["assets/<br/>(Resources)"]
    Workflows[".github/workflows/<br/>(CI/CD)"]
    
    Root --> Lib
    Root --> Android
    Root --> iOS
    Root --> Windows
    Root --> MacOS
    Root --> Linux
    Root --> Assets
    Root --> Workflows
    
    Lib --> Features["features/<br/>(Feature Modules)"]
    Lib --> Core["core/<br/>(Core Services)"]
    Lib --> Gen["gen/<br/>(Generated Code)"]
    
    Features --> Profile["profile/<br/>(Profile Management)"]
    Features --> Connection["connection/<br/>(Connection Control)"]
    Features --> Config["config_option/<br/>(Settings)"]
    Features --> Proxy["proxy/<br/>(Proxy Selection)"]
    
    Core --> HiddifyCore["hiddifycore/<br/>(Native Bridge)"]
    Core --> Common["common/<br/>(Shared Utilities)"]
    Core --> Prefs["preferences/<br/>(Storage)"]
    
    Android --> MainActivity["MainActivity.kt<br/>(Entry Point)"]
    Android --> VPNService["VPNService.kt<br/>(VPN Implementation)"]
    
    style Root fill:#e1f5ff
    style Lib fill:#fff3e0
    style Features fill:#f3e5f5
    style Core fill:#e8f5e9
```

### Key Directories

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `lib/` | Flutter/Dart application code | `main.dart`, feature modules |
| `lib/features/` | Feature-specific implementations | `profile/`, `connection/`, `config_option/` |
| `lib/core/` | Core services and utilities | `hiddifycore/`, `preferences/`, `router/` |
| `lib/gen/` | Generated code | Localization, assets, Drift tables |
| `android/app/src/` | Android platform code | `MainActivity.kt`, `VPNService.kt` |
| `ios/Runner/` | iOS platform code | Swift implementation files |
| `.github/workflows/` | CI/CD pipelines | Build and release workflows |

**Sources:** Repository structure, [Diagram 7: Feature Module Organization]()

---

## Development Workflow

### Setting Up Local Environment

```mermaid
flowchart LR
    Clone["Clone Repository"]
    FlutterPub["flutter pub get"]
    CoreBinaries["Download Core Binaries<br/>(make libs)"]
    CodeGen["Run Code Generation<br/>(dart run build_runner)"]
    PlatformSetup["Platform-Specific Setup"]
    Run["flutter run"]
    
    Clone --> FlutterPub
    FlutterPub --> CoreBinaries
    CoreBinaries --> CodeGen
    CodeGen --> PlatformSetup
    PlatformSetup --> Run
    
    PlatformSetup -.Android.-> AndroidSetup["Setup Android SDK<br/>Sync Gradle"]
    PlatformSetup -.iOS.-> iOSSetup["Pod Install<br/>Open Xcode"]
    PlatformSetup -.Desktop.-> DesktopSetup["Install Platform<br/>Dependencies"]
```

**Initial Setup Steps:**

1. **Clone and Install Dependencies:**
   ```bash
   git clone https://github.com/hiddify/hiddify-app
   cd hiddify-app
   flutter pub get
   ```

2. **Download Native Core Binaries:**
   The project uses pre-built `hiddify-core` binaries. Use the Makefile to download them:
   ```bash
   make libs-android  # For Android
   make libs-ios      # For iOS
   make libs-windows  # For Windows
   make libs-macos    # For macOS
   make libs-linux    # For Linux
   ```

3. **Run Code Generation:**
   The project uses code generation for localization, Drift database, and Riverpod providers:
   ```bash
   dart run build_runner build --delete-conflicting-outputs
   ```

4. **Platform-Specific Setup:**
   - **Android:** Open `android/` in Android Studio, sync Gradle
   - **iOS:** Run `pod install` in `ios/` directory
   - **Desktop:** Ensure platform toolchain is installed

5. **Run the Application:**
   ```bash
   flutter run -d <device>
   ```

**Sources:** [Build System](#3), [Dependencies and Tooling](#3.1)

---

## Code Generation

The project uses several code generation tools that must be run when modifying certain files:

| Tool | Trigger Files | Generated Output | Command |
|------|---------------|------------------|---------|
| `build_runner` | `*.drift`, `@riverpod`, `*.freezed.dart` | DAO classes, providers, data classes | `dart run build_runner build` |
| `inlang` | `lib/core/localization/translations/` | `strings.g.dart` | Automatic on file save |
| `flutter_gen` | `pubspec.yaml` assets | `lib/gen/assets.gen.dart` | `flutter pub get` |

### When to Run Code Generation

Run code generation in these scenarios:
- After modifying Drift database schema files (`*.drift`)
- After adding or modifying Riverpod providers with `@riverpod` annotation
- After adding or modifying `freezed` data classes
- After adding new translation strings
- After adding new assets to `pubspec.yaml`

**Watch Mode for Development:**
```bash
dart run build_runner watch --delete-conflicting-outputs
```

**Sources:** [State Management](#2.3), [Data Persistence](#2.4), [Internationalization](#7)

---

## Testing and Debugging

### Debugging Core Connection Issues

The native `hiddify-core` service communicates with Flutter through platform channels and gRPC:

```mermaid
graph LR
    FlutterApp["Flutter App<br/>(ConnectionNotifier)"]
    CoreService["HiddifyCoreService"]
    PlatformChannel["Platform Channel/<br/>FFI Bridge"]
    NativeService["Native Service<br/>(VPNService/PacketTunnel)"]
    LibboxCore["Libbox Core<br/>(sing-box)"]
    gRPC["gRPC Server<br/>(Status & Logs)"]
    
    FlutterApp -->|"start/stop"| CoreService
    CoreService -->|"Method Channel"| PlatformChannel
    PlatformChannel --> NativeService
    NativeService --> LibboxCore
    LibboxCore -.->|"Status Stream"| gRPC
    gRPC -.->|"StatusNotifier"| CoreService
    CoreService -.->|"Update State"| FlutterApp
    
    LogFiles["Log Files<br/>(box.log, app.log)"]
    LibboxCore -.->|"Write Logs"| LogFiles
    FlutterApp -.->|"Read Logs"| LogFiles
```

**Key Debug Points:**

1. **Flutter Layer:** `ConnectionNotifier` in `lib/features/connection/notifier/connection_notifier.dart`
2. **Service Layer:** `HiddifyCoreService` in `lib/core/hiddifycore/hiddify_core_service.dart`
3. **Platform Bridge:** Platform-specific implementations:
   - Android: `android/app/src/main/kotlin/com/hiddify/hiddify/`
   - iOS: `ios/Runner/`
4. **Native Logs:** 
   - Core logs: `box.log` in app documents directory
   - App logs: `app.log` in app documents directory

### Accessing Logs

**In-App Logs Viewer:**
The application includes a logs page that streams real-time logs from the core service. Access it through Settings → Logs.

**Log File Locations:**
- **Android:** `/data/data/com.hiddify.hiddify/files/`
- **iOS:** App Documents directory
- **Desktop:** Application data directory in user home

**Sources:** [Connection Management](#4.3), [Diagram 4: VPN/Proxy Core Architecture]()

---

## Build Process

### Local Development Builds

For development, use standard Flutter commands:

```bash
# Android
flutter build apk --debug
flutter build apk --release

# iOS
flutter build ios --debug
flutter build ios --release

# Desktop
flutter build windows --release
flutter build macos --release
flutter build linux --release
```

### Production Builds

Production builds are handled by CI/CD workflows but can be triggered locally:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as GitHub Actions
    participant Build as Build Matrix
    participant Release as GitHub Release
    
    Dev->>Git: Push tag (vX.Y.Z)
    Git->>CI: Trigger release workflow
    CI->>Build: Start build matrix (6 platforms)
    
    par Android Build
        Build->>Build: Build APK/AAB variants
    and iOS Build
        Build->>Build: Build IPA
    and Windows Build
        Build->>Build: Build MSIX/EXE/ZIP
    and macOS Build
        Build->>Build: Build DMG/PKG
    and Linux Build
        Build->>Build: Build AppImage/DEB/RPM
    end
    
    Build->>Release: Upload all artifacts
    Release->>Dev: Release published
```

**Build Workflow File:** [.github/workflows/release.yml]()

### Build Artifacts

Each platform produces specific artifacts:

| Platform | Artifacts | Distribution |
|----------|-----------|--------------|
| Android | Universal APK, ARM64 APK, ARMv7 APK, x86_64 APK, AAB | GitHub Releases, Google Play |
| iOS | IPA | GitHub Releases, TestFlight, App Store |
| Windows | MSIX, Setup EXE, Portable ZIP | GitHub Releases, Microsoft Store, WinGet |
| macOS | DMG, PKG | GitHub Releases |
| Linux | AppImage, DEB, RPM | GitHub Releases |

**Sources:** [.github/release_message.md:1-63](), [CI/CD Pipeline](#3.2), [Release Process](#3.4)

---

## Version Control and Releases

### Versioning Strategy

Hiddify follows semantic versioning (`vMAJOR.MINOR.PATCH`):

- **MAJOR:** Breaking changes to configuration or API
- **MINOR:** New features, platform additions
- **PATCH:** Bug fixes and minor improvements

Development versions are suffixed with `.dev` (e.g., `v0.16.0.dev`).

### Release Tagging

Releases are triggered by pushing version tags:

```bash
git tag v0.16.0
git push origin v0.16.0
```

This triggers the release workflow which:
1. Builds all platform variants in parallel
2. Creates a GitHub release
3. Uploads all artifacts
4. Generates release notes from changelog

### Changelog Management

The project uses a structured changelog format in `CHANGELOG.md`. Each release section includes:

- **New Features and Improvements:** User-facing additions
- **Bug Fixes:** Resolved issues
- **Contributor Acknowledgments:** Pull request credits

**Changelog Configuration:** [.gitchangelog.rc:1-17]()

**Example Changelog Entry Structure:**
```markdown
## [0.16.0.dev] - 2024-2-18

### New Features and Improvements
- Changed App name to **Hiddify**
- Added Mux (**Experimental**)
- Added Cloudflare WARP (**Experimental**)

### Bug Fixes
- Fixed TLS Tricks bugs
- Fixed logs on iOS. [PR#414]() by [Contributor]()
```

**Sources:** [CHANGELOG.md:1-298](), [Version History](#8.1)

---

## CI/CD Pipeline Overview

The project uses GitHub Actions for continuous integration and deployment:

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Push to main"]
        PR["Pull Request"]
        Tag["Version Tag"]
        Manual["Manual Dispatch"]
    end
    
    subgraph "Workflows"
        CI["CI Workflow<br/>(Test & Validate)"]
        Release["Release Workflow<br/>(Build & Deploy)"]
        StoreUpload["Microsoft Store<br/>Upload Workflow"]
    end
    
    subgraph "Build Jobs"
        Android["Android Build<br/>(4 APK variants + AAB)"]
        iOS["iOS Build<br/>(IPA)"]
        Windows["Windows Build<br/>(MSIX, EXE, ZIP)"]
        MacOS["macOS Build<br/>(DMG, PKG)"]
        Linux["Linux Build<br/>(AppImage, DEB, RPM)"]
    end
    
    subgraph "Outputs"
        Artifacts["Build Artifacts"]
        GitHubRelease["GitHub Release"]
        Stores["App Stores<br/>(Play, App Store, MS Store)"]
    end
    
    Push --> CI
    PR --> CI
    Tag --> Release
    Manual --> Release
    
    Release --> Android
    Release --> iOS
    Release --> Windows
    Release --> MacOS
    Release --> Linux
    
    Android --> Artifacts
    iOS --> Artifacts
    Windows --> Artifacts
    MacOS --> Artifacts
    Linux --> Artifacts
    
    Artifacts --> GitHubRelease
    GitHubRelease --> StoreUpload
    StoreUpload --> Stores
```

### Key Workflows

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| CI | `.github/workflows/ci.yml` | Push, PR | Run tests, validate builds |
| Release | `.github/workflows/release.yml` | Version tag | Build all platforms, create release |
| Microsoft Store Upload | `.github/workflows/add_signed_microsft.yml` | Release published | Upload signed MSIX to release |

**Microsoft Store Workflow Configuration:** [.github/workflows/add_signed_microsft.yml:1-25]()

### Build Matrix Strategy

The release workflow uses a matrix strategy to build all platforms in parallel, significantly reducing total build time. Each job runs on appropriate runners (Ubuntu for Android/Linux, macOS for iOS/macOS, Windows for Windows builds).

**Sources:** [Diagram 2: Build and Deployment Pipeline](), [CI/CD Pipeline](#3.2)

---

## Development Resources

### Documentation Links

The project wiki provides comprehensive documentation:

- **Installation Tutorials:** Links embedded in release packages point to installation guides
- **Desktop Tutorial:** [Tutorial_For_HiddifyNext.url](.github/help/mac-windows/Tutorial_For_HiddifyNext.url:1-3)
- **Linux Tutorial:** [Tutorial_For_HiddifyNext_Linux.desktop](.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop:1-8)
- **GitHub Wiki:** `https://github.com/hiddify/hiddify-app/wiki`

### Release Downloads Structure

The release message template provides structured download links for all platforms:

```mermaid
graph LR
    Release["GitHub Release<br/>(vX.Y.Z)"]
    
    Android["Android Downloads"]
    Windows["Windows Downloads"]
    MacOS["macOS Downloads"]
    Linux["Linux Downloads"]
    
    Release --> Android
    Release --> Windows
    Release --> MacOS
    Release --> Linux
    
    Android --> UniversalAPK["Universal APK"]
    Android --> ARM64APK["ARM64 APK"]
    Android --> ARM7APK["ARMv7 APK"]
    Android --> x64APK["x86_64 APK"]
    
    Windows --> MSIX["MSIX (Microsoft Store)"]
    Windows --> SetupEXE["Setup EXE"]
    Windows --> PortableZIP["Portable ZIP"]
    
    MacOS --> DMG["DMG"]
    MacOS --> PKG["PKG Installer"]
    
    Linux --> AppImage["AppImage"]
    Linux --> DEB["DEB Package"]
    Linux --> RPM["RPM Package"]
```

**Template File:** [.github/release_message.md:1-63]()

### Community and Support

- **GitHub Issues:** Bug reports and feature requests
- **Pull Requests:** Code contributions following [Contributing](#8.2) guidelines
- **Discussions:** Community support and questions

**Sources:** [.github/release_message.md:1-63](), [.github/help/linux/Tutorial_For_HiddifyNext_Linux.desktop:1-8](), [.github/help/mac-windows/Tutorial_For_HiddifyNext.url:1-3]()

---

## Development Best Practices

### Code Organization

- Follow the feature-based module structure in `lib/features/`
- Place shared utilities in `lib/core/common/`
- Keep platform-specific code in appropriate directories (android/, ios/, etc.)
- Use Riverpod providers for state management
- Implement repositories for data access abstraction

### State Management Patterns

- Use `AsyncNotifier` for asynchronous state
- Use `StateNotifier` for synchronous mutable state
- Use `FutureProvider` and `StreamProvider` for reactive data
- Keep business logic in notifiers, not in widgets
- Access state in widgets using `ConsumerWidget` or `HookConsumerWidget`

### Testing Strategy

- Write unit tests for business logic (notifiers, repositories)
- Write widget tests for UI components
- Use integration tests for critical user flows
- Mock external dependencies (core service, network)
- Run tests in CI pipeline before merging

### Platform Abstraction

- Define abstract interfaces for platform-specific features
- Use conditional imports for platform implementations
- Keep platform-specific code minimal and isolated
- Test on all target platforms before release

**Sources:** [Architecture](#2), [State Management](#2.3), [Cross-Platform Strategy](#2.1)

---

## Next Steps

- For detailed version history and release notes, see [Version History](#8.1)
- For contribution guidelines, coding standards, and pull request workflow, see [Contributing](#8.2)
- For detailed build system information, see [Build System](#3)
- For understanding the core architecture, start with [Architecture](#2)

**Sources:** All sections, table of contents

---

