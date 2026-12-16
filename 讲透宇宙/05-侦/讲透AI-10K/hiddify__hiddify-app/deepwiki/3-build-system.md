<!-- source: DeepWiki mcp.deepwiki.com · repo hiddify/hiddify-app · page 3 Build System · fetched 2026-11-19 -->

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/change_version.sh](.github/change_version.sh)
- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/winget.yml](.github/workflows/winget.yml)
- [.vscode/extensions.json](.vscode/extensions.json)
- [HISTORY.md](HISTORY.md)
- [Makefile](Makefile)
- [dependencies.properties](dependencies.properties)
- [ios/Runner.xcodeproj/project.pbxproj](ios/Runner.xcodeproj/project.pbxproj)
- [pubspec.yaml](pubspec.yaml)
- [scripts/package_windows.ps1](scripts/package_windows.ps1)
- [windows/packaging/msix/make_config.yaml](windows/packaging/msix/make_config.yaml)

</details>



The build system encompasses the infrastructure, tools, and processes for compiling, packaging, and distributing the Hiddify application across six platforms (Android APK/AAB, iOS, Windows, macOS, Linux). This includes dependency management, native library integration, code generation, multi-platform build orchestration, and automated CI/CD pipelines.

For information about the application architecture and how components are organized, see [Architecture](#2). For details on platform-specific implementations, see [Platform Integration](#5).

---

## Overview

The build system is centered around three core components:

1. **Makefile** - Platform-specific build orchestration and native library management
2. **GitHub Actions** - Automated CI/CD pipelines for testing, building, and releasing
3. **fastforge** - Flutter packaging tool for generating platform-specific distribution formats

The system supports both local development builds and automated release builds, with separate workflows for draft builds (CI) and tagged releases (production).

Sources: [Makefile:1-543](), [.github/workflows/build.yml:1-523](), [pubspec.yaml:1-212]()

---

## Dependency Management

### Flutter and SDK Versions

The Flutter SDK version is strictly controlled and parsed by both the Makefile and GitHub Actions workflows:

```yaml
environment:
  sdk: ^3.10.4
  flutter: ^3.38.5
```

**Critical Note**: This SDK version must not be removed as it is parsed/grepped by the build system to configure the environment ([pubspec.yaml:6-12]()).

The version is extracted in the Makefile for Linux builds:

```makefile
REQUIRED_VER = $(shell sed -n '/environment:/,/flutter:/ s/.*flutter:[[:space:]]*//p' pubspec.yaml | tr -d " '^\"")
```

Sources: [pubspec.yaml:6-12](), [Makefile:180](), [.github/workflows/build.yml:18]()

### Runtime Dependencies

The application uses 100+ Flutter packages managed through `pubspec.yaml`, organized into categories:

| Category | Key Packages | Purpose |
|----------|-------------|---------|
| State Management | `hooks_riverpod`, `riverpod_annotation`, `flutter_hooks` | App state and reactive programming |
| Data Persistence | `drift`, `drift_flutter`, `shared_preferences` | Database and settings storage |
| Networking | `dio`, `grpc`, `cupertino_http` | HTTP/gRPC communication |
| Platform Integration | `window_manager`, `tray_manager`, `mobile_scanner` | Desktop/mobile features |
| Native Interop | `ffi`, `protobuf` | FFI bindings and protocol buffers |
| Analytics | `sentry_flutter`, `sentry_dart_plugin` | Error tracking |

Sources: [pubspec.yaml:14-137]()

### Development Dependencies

Code generation and build tooling dependencies:

```yaml
dev_dependencies:
  build_runner: ^2.4.13
  freezed: ^2.4.7
  riverpod_generator: ^2.4.3
  drift_dev: ^2.21.0
  ffigen: ^19.1.0
  slang_build_runner: ^4.4.0
```

Sources: [pubspec.yaml:138-153]()

### Native Core Versioning

The native hiddify-core version is tracked separately:

```properties
core.version=4.0.4
```

This version determines which native libraries are downloaded during the prepare phase ([dependencies.properties:1]()).

Sources: [dependencies.properties:1](), [Makefile:53]()

---

## Build Tooling and Makefile Architecture

### Build Tool Selection

The build system uses **fastforge** (a Flutter packaging tool) for all platform releases except local development:

```bash
dart pub global activate fastforge
```

The Makefile abstracts platform-specific complexity through a hierarchical target system.

Sources: [Makefile:148](), [Makefile:259]()

### Makefile Target Hierarchy

```mermaid
graph TB
    subgraph "Preparation Targets"
        common[common-prepare]
        android[android-prepare]
        ios[ios-prepare]
        windows[windows-prepare]
        macos[macos-prepare]
        linux[linux-amd64-prepare]
    end
    
    subgraph "Library Download Targets"
        androidLibs[android-libs]
        iosLibs[ios-libs]
        windowsLibs[windows-libs]
        macosLibs[macos-libs]
        linuxLibs[linux-amd64-libs]
    end
    
    subgraph "Release Targets"
        androidRelease[android-release]
        iosRelease[ios-release]
        windowsRelease[windows-release]
        macosRelease[macos-release]
        linuxRelease[linux-release]
    end
    
    common --> get[get]
    common --> gen[gen]
    common --> translate[translate]
    
    android --> common
    android --> androidLibs
    ios --> common
    ios --> iosLibs
    windows --> common
    windows --> windowsLibs
    macos --> common
    macos --> macosLibs
    linux --> common
    linux --> linuxLibs
    
    androidRelease --> androidApk[android-apk-release]
    androidRelease --> androidAab[android-aab-release]
    windowsRelease --> windowsZip[windows-zip-release]
    windowsRelease --> windowsExe[windows-exe-release]
    windowsRelease --> windowsMsix[windows-msix-release]
    linuxRelease --> linuxDeb[linux-deb-release]
    linuxRelease --> linuxAppImage[linux-appimage-release]
```

**Diagram: Makefile Target Dependency Tree**

Sources: [Makefile:80-110](), [Makefile:266-408]()

### Core Library Download Strategy

The Makefile downloads pre-built hiddify-core binaries from GitHub releases based on the `CHANNEL` variable:

```makefile
ifeq ($(CHANNEL),prod)
	CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/v$(core.version)
else
	CORE_URL=https://github.com/hiddify/hiddify-next-core/releases/download/draft
endif
```

Platform-specific library targets:

```makefile
android-libs:
	$(MKDIR) $(ANDROID_OUT) || echo Folder already exists. Skipping...
	curl -L $(CORE_URL)/$(CORE_NAME)-android.tar.gz | tar xz -C $(ANDROID_OUT)/

windows-libs:
	$(MKDIR) $(DESKTOP_OUT) || echo Folder already exists. Skipping...
	curl -L $(CORE_URL)/$(CORE_NAME)-windows-amd64.tar.gz | tar xz -C $(DESKTOP_OUT)/
```

**Library Output Directories:**
- Android: `android/app/libs/`
- iOS: `ios/Frameworks/`
- Desktop (Windows/macOS/Linux): `hiddify-core/bin/`

Sources: [Makefile:52-56](), [Makefile:468-506]()

### Cross-Platform Compatibility

The Makefile handles OS-specific differences:

```makefile
ifeq ($(OS),Windows_NT)
    ifeq ($(IS_GITHUB_ACTIONS),)
        RM := rmdir /s /q
    endif
endif

# Define sed command based on the OS
ifeq ($(OS),Windows_NT)
    SED := sed -i
else
    ifeq ($(shell uname),Darwin) # macOS
        SED :=sed -i ''
    else # Linux
        SED :=sed -i
    endif
endif
```

Sources: [Makefile:20-39]()

---

## Code Generation

### Generation Pipeline

The build system uses multiple code generators that must be run in sequence:

```mermaid
graph LR
    get["flutter pub get"] --> gen["build_runner build"]
    gen --> translate["dart run slang"]
    translate --> platformPrepare["Platform-specific prepare"]
```

**Diagram: Code Generation Pipeline**

Sources: [Makefile:69-77]()

### Build Runner Targets

The `gen` target invokes `build_runner` to generate code for:

1. **Riverpod providers** - `riverpod_generator` generates `*.g.dart` files for annotated providers
2. **Freezed models** - `freezed` generates immutable data classes with `*.freezed.dart` files
3. **JSON serialization** - `json_serializable` generates `*.g.dart` files for model serialization
4. **Drift database** - `drift_dev` generates database access code
5. **FFI bindings** - `ffigen` generates native library bindings

```makefile
gen:
	dart run build_runner build --delete-conflicting-outputs
```

Configuration in `pubspec.yaml`:

```yaml
ffigen:
  name: "HiddifyCoreNativeLibrary"
  description: "Bindings to Hiddify Core Library"
  output: "lib/gen/hiddify_core_generated_bindings.dart"
  headers:
    entry-points:
      - "hiddify-core/bin/desktop.h"
```

Sources: [Makefile:72-73](), [pubspec.yaml:198-204]()

### Protocol Buffer Generation

The system supports generating protobuf code for Dart, Kotlin, and Go:

```makefile
protos: generate_go_protoc generate_kotlin_protos generate_dart_protoc

generate_dart_protoc:
	mkdir -p lib/hiddifycore/generated
	protoc --dart_out=grpc:lib/hiddifycore/generated --proto_path=hiddify-core/  $(shell find hiddify-core/v2 hiddify-core/extension -name "*.proto") google/protobuf/timestamp.proto
```

Sources: [Makefile:132-140]()

### Localization Generation

Translation files are generated using `slang`:

```makefile
translate:
	dart run slang
```

This processes `*.i18n.json` files and generates type-safe translation classes.

Sources: [Makefile:75-76](), [pubspec.yaml:25-26]()

---

## Platform-Specific Build Processes

### Android Build Process

Android builds support two output formats through fastforge:

**APK (Direct Install)**
```makefile
android-apk-release:
	fastforge package \
	  --platform android \
	  --targets apk \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-target-platform=android-arm,android-arm64,android-x64 \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**AAB (Google Play)**
```makefile
android-aab-release:
	fastforge package \
	  --platform android \
	  --targets aab \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN) \
	  --build-dart-define=release=google-play
```

**Output Files:**
- `build/app/outputs/flutter-apk/*arm64-v8a*.apk`
- `build/app/outputs/flutter-apk/*armeabi-v7a*.apk`
- `build/app/outputs/flutter-apk/*x86_64*.apk`
- `build/app/outputs/flutter-apk/app-release.apk` (universal)
- `build/app/outputs/bundle/release/app-release.aab`

Sources: [Makefile:268-286](), [.github/workflows/build.yml:297-312]()

### iOS Build Process

iOS builds require:
1. Apple codesigning certificates
2. Mobile provisioning profiles
3. Export options plist

```makefile
ios-release:
	fastforge package --platform ios --targets ipa --build-export-options-plist ios/exportOptions.plist $(DISTRIBUTOR_ARGS)
```

**iOS-specific preparation:**
```makefile
ios-prepare: common-prepare ios-libs 
	cd ios; pod repo update; pod install;echo "done ios prepare"
```

Sources: [Makefile:465-466](), [Makefile:91-92](), [.github/workflows/build.yml:115-133]()

### Windows Build Process

Windows produces three distribution formats:

```makefile
windows-release: windows-zip-release windows-exe-release windows-msix-release
```

**1. Portable ZIP**
```makefile
windows-zip-release:
	fastforge package \
	  --platform windows \
	  --targets zip \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN) \
	  --build-dart-define=portable=true
```

Post-processing extracts and repacks the ZIP with a proper directory structure ([Makefile:289-309]()).

**2. Inno Setup EXE**
```makefile
windows-exe-release:
	fastforge package \
	  --platform windows \
	  --targets exe \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**3. MSIX Package**
```makefile
windows-msix-release:
	fastforge package \
	  --platform windows \
	  --targets msix \
	  --skip-clean \
	  --build-target=$(TARGET) \
	  --build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

MSIX configuration is defined in `windows/packaging/msix/make_config.yaml`:

```yaml
display_name: Hiddify
identity_name: Hiddify.HiddifyNext
msix_version: 4.0.4.0
capabilities: internetClient, internetClientServer, privateNetworkClientServer
protocol_activation: hiddify, v2ray, v2rayn, v2rayng, clash, clashmeta, sing-box
```

Sources: [Makefile:287-326](), [windows/packaging/msix/make_config.yaml:1-17]()

### macOS Build Process

macOS builds produce DMG and PKG installers:

```makefile
macos-release:
	fastforge package --platform macos --targets dmg,pkg $(DISTRIBUTOR_ARGS)
```

**Preparation requirements:**
```makefile
macos-install-deps:
	brew install create-dmg tree 
	npm install -g appdmg
	dart pub global activate fastforge
```

Sources: [Makefile:462-463](), [Makefile:145-148]()

### Linux Build Process

Linux builds support multiple architectures and formats:

```mermaid
graph TB
    subgraph "Architectures"
        amd64[linux-amd64]
        arm64[linux-arm64]
        amd64musl[linux-amd64-musl]
        arm64musl[linux-arm64-musl]
    end
    
    subgraph "Formats"
        deb[DEB Package]
        appimage[AppImage]
    end
    
    amd64 --> deb
    amd64 --> appimage
    arm64 --> deb
    arm64 --> appimage
    amd64musl --> deb
    amd64musl --> appimage
    arm64musl --> deb
    arm64musl --> appimage
```

**Diagram: Linux Build Matrix**

**DEB Package:**
```makefile
linux-deb-release:
	fastforge package \
	--platform linux \
	--targets deb \
	--skip-clean \
	--build-target=$(TARGET) \
	--build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

**AppImage with Portable Data:**
```makefile
linux-appimage-release:
	fastforge package \
	--platform linux \
	--targets appimage \
	--skip-clean \
	--build-target=$(TARGET) \
	--build-dart-define=sentry_dsn=$(SENTRY_DSN)
```

The AppImage undergoes extensive post-processing ([Makefile:380-407]()) to:
1. Extract the AppImage
2. Replace `AppRun` script with custom version
3. Add `StartupWMClass` to desktop entry
4. Rebuild AppImage
5. Create portable package with `.home` directory
6. Compress to `.tar.gz`

Sources: [Makefile:335-407](), [.github/workflows/build.yml:80-98]()

### Linux Dependency Installation

The Makefile automates Linux development environment setup:

```makefile
linux-install-deps:
	@$(BLUE)Installing Debian/Ubuntu dependencies...$(DONE)
	sudo apt-get update -y
	sudo apt-get install -y $(LINUX_DEPS)
	# Install appimagetool
	# Clone Flutter SDK
	# Sync Flutter version
	# Install fastforge
```

Dependencies are tracked in `linux_deps.list` and include libraries for:
- GTK development (`libgtk-3-dev`)
- MPRIS media controls (`libmpv-dev`)
- Native compilation (`clang`, `cmake`, `ninja-build`)
- AppImage packaging (`libfuse2`)

Sources: [Makefile:187-235]()

### Dockerized Linux Builds

For building without a local Linux environment:

```makefile
linux-docker-release:
	docker build -t $(DOCKER_IMAGE_NAME) -f Dockerfile .
	docker run --rm \
		-v "$(CURDIR)://host" \
		-v $(DOCKER_FLUTTER_VOL)://root/develop/flutter \
		-v $(DOCKER_PUB_VOL)://root/.pub-cache \
		$(DOCKER_IMAGE_NAME)
```

Docker volumes cache Flutter SDK and pub cache for faster subsequent builds.

Sources: [Makefile:440-460]()

---

## CI/CD Pipeline Architecture

### Workflow Structure

```mermaid
graph TB
    subgraph "Triggers"
        pr[Pull Request]
        pushMain[Push to main/dev]
        tagPush[Tag Push v*]
    end
    
    subgraph "Workflows"
        ci[CI Workflow]
        build[Build Workflow]
        release[Release Workflow]
        winget[WinGet Workflow]
    end
    
    subgraph "Jobs"
        test[Test Job]
        buildMatrix[Build Job Matrix]
        updateDraft[Update Draft]
        uploadRelease[Upload Release]
        testflight[TestFlight Upload]
        googlePlay[Google Play Upload]
    end
    
    pr --> ci
    pushMain --> ci
    ci --> build
    
    tagPush --> release
    release --> build
    
    build --> test
    test --> buildMatrix
    buildMatrix --> updateDraft
    buildMatrix --> uploadRelease
    uploadRelease --> testflight
    uploadRelease --> googlePlay
    uploadRelease --> winget
```

**Diagram: CI/CD Workflow Architecture**

Sources: [.github/workflows/ci.yml:1-34](), [.github/workflows/build.yml:1-35](), [.github/workflows/release.yml:1-21]()

### Build Job Matrix

The build workflow uses a matrix strategy to build 6 platforms in parallel:

```yaml
strategy:
  fail-fast: false
  matrix:
    include:
      - platform: android-apk
        os: ubuntu-latest
        targets: apk
      - platform: android-aab
        os: ubuntu-latest
        targets: aab
      - platform: windows
        os: windows-latest
        aarch: amd64
        targets: exe,msix,zip
      - platform: linux-amd64
        os: ubuntu-22.04
        aarch: amd64
        targets: deb,gz
      - platform: macos
        os: macos-15
        aarch: universal
        targets: dmg,pkg
      - platform: ios
        os: macos-15
        aarch: universal
        targets: ipa
```

Sources: [.github/workflows/build.yml:63-109]()

### Build Step Sequence

For each platform in the matrix:

```mermaid
sequenceDiagram
    participant GH as GitHub Actions
    participant Setup as Setup Steps
    participant Make as Makefile
    participant Sign as Code Signing
    participant Upload as Artifact Upload
    
    GH->>Setup: Checkout code
    Setup->>Setup: Setup Flutter SDK
    Setup->>Setup: Setup platform tools (Java/NDK/etc)
    Setup->>Setup: Cache dependencies
    Setup->>Make: make platform-install-deps
    Make->>Make: Install platform dependencies
    Setup->>Sign: Setup signing certificates/keys
    GH->>Make: make platform-prepare
    Make->>Make: Download native libraries
    Make->>Make: Run code generation
    GH->>Make: make platform-release
    Make->>Make: Build platform artifacts
    Make->>Sign: Code sign artifacts
    Sign->>Upload: Upload to GitHub
```

**Diagram: Build Step Execution Sequence**

Sources: [.github/workflows/build.yml:111-352]()

### Environment Variables

Key environment variables controlling the build:

| Variable | Purpose | Example |
|----------|---------|---------|
| `CHANNEL` | Build channel (dev/prod) | `dev` |
| `FLUTTER_VERSION` | Flutter SDK version | `3.38.5` |
| `UPLOAD_ARTIFACT` | Whether to upload artifacts | `true` |
| `TAG_NAME` | Release tag name | `v4.0.4` |
| `SENTRY_DSN` | Sentry error tracking URL | (secret) |
| `IS_GITHUB_ACTIONS` | Running in CI flag | `1` |

Sources: [.github/workflows/build.yml:15-33](), [Makefile:16]()

### Code Signing Configuration

**Android:** Signing key and properties are injected from secrets:

```yaml
- name: Setup Android Signing Properties
  run: |
    echo "${{ secrets.ANDROID_SIGNING_KEY }}" | base64 --decode > android/key.jks
    echo "storeFile=$(pwd)/android/key.jks" > android/key.properties
    echo "storePassword=${{ secrets.ANDROID_SIGNING_STORE_PASSWORD }}" >> android/key.properties
```

**Windows:** PFX certificate for code signing:

```yaml
- name: Setup Windows Signing Properties
  run: |
    [IO.File]::WriteAllBytes("windows\sign.pfx", [Convert]::FromBase64String("${{ secrets.WINDOWS_SIGNING_KEY }}"))
```

**Apple (iOS/macOS):** P12 certificates and provisioning profiles:

```yaml
- name: Import Apple Codesign Certificates
  uses: apple-actions/import-codesign-certs@v3
  with: 
    p12-file-base64: "${{ secrets.APPLE_CERTIFICATE_P12 }}"
    p12-password: "${{ secrets.APPLE_CERTIFICATE_P12_PASSWORD }}"
```

Sources: [.github/workflows/build.yml:213-227](), [.github/workflows/build.yml:115-133]()

### Artifact Distribution

**Draft Builds (CI):**
- Uploaded to GitHub draft release
- Updated on every push to main/dev branches
- Artifacts retained for 1 day

```yaml
- name: Create or Update Draft Release
  uses: softprops/action-gh-release@v1
  with:
    files: ./out/*
    name: 'draft'
    tag_name: 'draft'
    prerelease: true
```

**Tagged Releases:**
- Uploaded to versioned GitHub release
- Deployed to app stores (Google Play, Apple App Store)
- Published to package managers (WinGet)

Sources: [.github/workflows/build.yml:359-424](), [.github/workflows/build.yml:425-475]()

### Sentry Integration

Debug symbols are uploaded to Sentry for crash reporting:

```yaml
- name: Upload Debug Symbols
  env:
    SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
    SENTRY_DIST: ${{ matrix.platform == 'android-aab' && 'google-play' || 'general' }}
  run: |
    dart pub global activate sentry_dart_plugin
    dart run sentry_dart_plugin
```

Configuration in `pubspec.yaml`:

```yaml
sentry:
  upload_debug_symbols: true
  upload_source_maps: true
  upload_sources: true
  log_level: info
  ignore_missing: true
```

Sources: [.github/workflows/build.yml:283-293](), [pubspec.yaml:206-211]()

---

## Version Management and Release Process

### Versioning Strategy

Hiddify uses semantic versioning with a build number encoding:

```
version: X.Y.Z+BBBBB
```

Where `BBBBB = X * 10000 + Y * 100 + Z`

Example: `4.0.4+40004`

Sources: [pubspec.yaml:4](), [.github/change_version.sh:21]()

### Automated Version Bumping

The `change_version.sh` script automates version updates:

```bash
#!/bin/bash
read -p "new Version? (provide the next x.y.z semver) : " TAG 
IFS="." read -r -a VERSION_ARRAY <<< "$TAG" 
VERSION_STR="${VERSION_ARRAY[0]}.${VERSION_ARRAY[1]}.${VERSION_ARRAY[2]}" 
BUILD_NUMBER=$(( ${VERSION_ARRAY[0]} * 10000 + ${VERSION_ARRAY[1]} * 100 + ${VERSION_ARRAY[2]} )) 
```

The script updates:
1. `pubspec.yaml` - Flutter version string
2. `windows/packaging/msix/make_config.yaml` - MSIX version
3. `ios/Runner.xcodeproj/project.pbxproj` - iOS build number and marketing version
4. `HISTORY.md` - Generated changelog using `gitchangelog`

Sources: [.github/change_version.sh:1-40](), [Makefile:533-534]()

### Release Trigger Flow

```mermaid
graph LR
    local["Local: bash change_version.sh"] --> commit["Git commit with version changes"]
    commit --> tag["Git tag v4.0.4"]
    tag --> push["Git push with tags"]
    push --> ghActions["GitHub Actions detects tag"]
    ghActions --> releaseWorkflow["release.yml workflow"]
    releaseWorkflow --> build["build.yml with tag-name param"]
    build --> artifacts["Build all platforms"]
    artifacts --> ghRelease["Create GitHub Release"]
    artifacts --> stores["Deploy to app stores"]
```

**Diagram: Release Creation Flow**

Sources: [.github/change_version.sh:35-39](), [.github/workflows/release.yml:1-21]()

### Distribution Channels

| Platform | Distribution Method | Automation |
|----------|---------------------|------------|
| Android | Google Play (beta track) | Automated via `r0adkll/upload-google-play@v1` |
| iOS | TestFlight | Automated via `Apple-Actions/upload-testflight-build@v1` |
| Windows | GitHub Releases, WinGet | Automated via `vedantmgoyal9/winget-releaser@2` |
| macOS | GitHub Releases | Manual App Store submission |
| Linux | GitHub Releases | Manual |

Sources: [.github/workflows/build.yml:467-475](), [.github/workflows/build.yml:477-522](), [.github/workflows/winget.yml:1-18]()

### Build Artifact Naming

Artifacts follow a consistent naming scheme defined in environment variables:

```yaml
TARGET_NAME_apk: "Hiddify-Android"
TARGET_NAME_aab: "Hiddify-Android"
TARGET_NAME_exe: "Hiddify-Windows-Setup-x64"
TARGET_NAME_msix: "Hiddify-Windows-x64"
TARGET_NAME_zip: "Hiddify-Windows-Portable-x64"
TARGET_NAME_dmg: "Hiddify-MacOS"
TARGET_NAME_pkg: "Hiddify-MacOS-Installer"
TARGET_NAME_ipa: "Hiddify-iOS"
TARGET_NAME_deb: "Hiddify-Debian-x64"
TARGET_NAME_gz: "Hiddify-Linux-x64-AppImage.tar"
```

Sources: [.github/workflows/build.yml:22-32]()

---

## Build Configuration Files

### Key Configuration Files

| File | Purpose | Platform |
|------|---------|----------|
| `pubspec.yaml` | Flutter dependencies and app metadata | All |
| `dependencies.properties` | Native core version tracking | All |
| `Makefile` | Build automation and orchestration | All |
| `android/key.properties` | Android signing configuration | Android |
| `ios/exportOptions.plist` | iOS export configuration | iOS |
| `windows/packaging/msix/make_config.yaml` | MSIX package configuration | Windows |
| `linux/packaging/appimage/AppRun` | AppImage launcher script | Linux |
| `build.yaml` | Drift/build_runner configuration | All |

Sources: [pubspec.yaml:1-212](), [dependencies.properties:1](), [windows/packaging/msix/make_config.yaml:1-21]()

### Platform-Specific Asset Embedding

**Flutter Assets:**
```yaml
flutter:
  assets:
    - assets/images/logo.svg
    - assets/images/tray_icon.ico
    - assets/images/tray_icon.png
    # ... platform-specific tray icons
```

**Platform-Specific:**
- **Android**: Native libraries in `android/app/libs/*.aar`
- **iOS**: Frameworks in `ios/Frameworks/HiddifyCore.xcframework`
- **Windows/macOS/Linux**: Shared libraries in `hiddify-core/bin/`

Sources: [pubspec.yaml:155-172](), [Makefile:42-46]()

---

## Local Development Workflow

### Initial Setup

For developers setting up a local build environment:

```bash
# 1. Clone repository
git clone https://github.com/hiddify/hiddify-app.git
cd hiddify-app

# 2. Install platform dependencies
make android-install-deps  # or windows-install-deps, linux-install-deps, etc.

# 3. Prepare for target platform
make android-prepare       # Downloads libs, runs codegen, etc.

# 4. Build release
make android-release       # Creates APK/AAB in dist/ folder
```

**For desktop development:**
```bash
# Quick dev build (no distribution packaging)
flutter run -d windows  # or macos, linux
```

Sources: [Makefile:80-86](), [Makefile:208-235]()

### Development Build vs Release Build

| Aspect | Development (`flutter run`) | Release (`make platform-release`) |
|--------|----------------------------|-----------------------------------|
| Entry Point | `lib/main.dart` | `lib/main.dart` or `lib/main_prod.dart` |
| Optimization | Debug mode, hot reload | AOT compilation, minification |
| Native Libs | Manually placed | Downloaded via Makefile |
| Signing | Debug keystore | Production certificates |
| Output | Runs directly | Distribution packages in `dist/` |

The `TARGET` variable in the Makefile determines the entry point:

```makefile
ifeq ($(CHANNEL),prod)
	TARGET=lib/main_prod.dart
else
	TARGET=lib/main.dart
endif
```

Sources: [Makefile:58-62](), [Makefile:64-65]()

---

## Build Performance Optimization

### Caching Strategy

**GitHub Actions:**
- Gradle cache for Android builds ([.github/workflows/build.yml:196-206]())
- Flutter SDK cache ([.github/workflows/build.yml:42-46]())
- Docker volumes for Linux builds ([Makefile:447-456]())

**Local Development:**
- Pub cache: `~/.pub-cache/`
- Flutter SDK: `~/develop/flutter/` (Linux)
- Build outputs: `build/` (ignored by git)

### Parallel Builds

The CI/CD pipeline builds all 6 platforms in parallel using GitHub Actions matrix strategy with `fail-fast: false`, allowing partial success if one platform fails.

### Disk Space Management

For resource-constrained CI runners:

```yaml
- name: Clean up disk space
  if: startsWith(matrix.platform,'android')
  run: |
    sudo rm -rf /usr/share/dotnet
    sudo rm -rf /opt/ghc
    sudo rm -rf /opt/hostedtoolcache/CodeQL
    rm -rf ~/.gradle/caches
```

Sources: [.github/workflows/build.yml:151-167]()

---

## Troubleshooting Common Build Issues

### Native Library Mismatch

**Symptom**: Build succeeds but app crashes on startup

**Solution**: Ensure `dependencies.properties` version matches the downloaded libraries:

```bash
# Verify downloaded version
cat dependencies.properties
# core.version=4.0.4

# Re-download libraries
make android-libs
```

### Code Generation Conflicts

**Symptom**: Build errors mentioning "conflicting outputs"

**Solution**: Use `--delete-conflicting-outputs` flag:

```bash
dart run build_runner build --delete-conflicting-outputs
```

This is already included in the `make gen` target ([Makefile:73]()).

### Flutter Version Mismatch

**Symptom**: "Your Flutter SDK version is X.Y.Z but requires ^A.B.C"

**Solution**: Use the exact version specified in `pubspec.yaml`:

```bash
# Linux/macOS
flutter channel stable
flutter upgrade --force 3.38.5

# Or use Makefile automation
make linux-flutter-sync
```

Sources: [Makefile:237-256]()

### Platform-Specific Dependency Issues

**Symptom**: Missing native dependencies during build

**Solution**: Run platform-specific installation script:

```bash
# Linux (installs system packages from linux_deps.list)
make linux-install-deps

# macOS (installs brew packages)
make macos-install-deps

# Windows (installs via chocolatey)
make windows-install-deps
```

Sources: [Makefile:145-260]()

---

