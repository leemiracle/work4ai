<!-- source: DeepWiki mcp.deepwiki.com · repo frida/frida · page 4 CI/CD Pipeline · fetched 2026-11-16 -->

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cirrus.yml](.cirrus.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)

</details>



This document describes the continuous integration and continuous delivery infrastructure for the Frida project. The CI/CD pipeline is the most complex system in the repository, orchestrating builds for over 30 platform/architecture combinations, managing dependencies, and publishing to multiple distribution channels.

For information about the build system that the CI/CD pipeline invokes, see [Building from Source](#2.1). For release management and version control, see [Release Process](#4.3).

## Overview

The CI/CD pipeline consists of two primary workflows: GitHub Actions for most platforms and Cirrus CI for FreeBSD. The GitHub Actions workflow is defined in `.github/workflows/ci.yml` and implements a multi-stage pipeline with distinct phases for toolchain preparation, SDK building, compilation, packaging, and publishing. The system triggers on every push, with special handling for tagged releases versus development builds.

The pipeline produces three categories of artifacts:
- **Development kits**: C/C++ headers and libraries for embedding Frida
- **Runtime components**: `frida-server`, `frida-portal`, `frida-inject`, `frida-gadget`
- **Language bindings**: Python wheels, Node.js prebuilds, .NET assemblies

Sources: [.github/workflows/ci.yml:1-10](), [.cirrus.yml:1-12]()

## Workflow Triggers and Publishing Strategy

The pipeline implements a dual-path publishing strategy based on the Git reference that triggers the build.

```mermaid
graph TB
    PUSH["Push Event<br/>(on: push)"]
    TAG_CHECK{"Git ref starts with<br/>'refs/tags/'?"}
    MAIN_CHECK{"Git ref equals<br/>'refs/heads/main'?"}
    
    PUBLISH_PROD["publish-prod job<br/>Production Release"]
    PUBLISH_DEV["publish-dev job<br/>Development Release"]
    NO_PUBLISH["No publish job<br/>Build only"]
    
    GH_REL["GitHub Releases"]
    PYPI_PROD["PyPI<br/>(pypi.org)"]
    NPM["npm Registry"]
    DEB_PROD["Debian Repository<br/>(production)"]
    EXTERNAL["External Triggers<br/>frida-node, magisk-frida"]
    
    PYPI_TEST["TestPyPI<br/>(test.pypi.org)"]
    DEB_DEV["Debian Repository<br/>(development)"]
    
    PUSH --> TAG_CHECK
    TAG_CHECK -->|"Yes<br/>(startsWith)"| PUBLISH_PROD
    TAG_CHECK -->|No| MAIN_CHECK
    MAIN_CHECK -->|"Yes<br/>(==)"| PUBLISH_DEV
    MAIN_CHECK -->|No| NO_PUBLISH
    
    PUBLISH_PROD --> GH_REL
    PUBLISH_PROD --> PYPI_PROD
    PUBLISH_PROD --> NPM
    PUBLISH_PROD --> DEB_PROD
    PUBLISH_PROD --> EXTERNAL
    
    PUBLISH_DEV --> PYPI_TEST
    PUBLISH_DEV --> DEB_DEV
```

**Production Release Path** (`publish-prod`): Triggered when a Git tag is pushed (condition: `startsWith(github.ref, 'refs/tags/')`). Publishes to all distribution channels including GitHub Releases, PyPI, npm, production Debian repository, and triggers downstream CI in `frida-node` and `magisk-frida` repositories.

**Development Release Path** (`publish-dev`): Triggered on pushes to the `main` branch (condition: `github.ref == 'refs/heads/main'`). Publishes to TestPyPI and development Debian repository for testing purposes.

**Build-Only Path**: All other pushes (e.g., feature branches, pull requests) execute the build pipeline but skip publishing entirely.

Sources: [.github/workflows/ci.yml:3](), [.github/workflows/ci.yml:10-11](), [.github/workflows/ci.yml:142-143]()

## Pipeline Architecture

The pipeline consists of five sequential stages, with each stage depending on the completion of the previous stage. The dependency graph is strictly enforced through GitHub Actions `needs` declarations.

```mermaid
graph TB
    subgraph "Stage 1: Toolchain Preparation"
        TC_WIN["toolchain-windows<br/>Matrix: x86, arm64"]
        TC_MAC["toolchain-macos<br/>Matrix: x86_64, arm64"]
        TC_LIN["toolchain-linux<br/>Matrix: 10 architectures"]
    end
    
    subgraph "Stage 2: SDK Building"
        SDK_WIN["sdk-windows<br/>Matrix: 3 arch × 4 config = 12"]
        SDK_MAC["sdk-macos<br/>Matrix: x86_64, arm64, arm64e"]
        SDK_IOS["sdk-ios<br/>Matrix: 4 variants"]
        SDK_WATCH["sdk-watchos<br/>Matrix: 2 variants"]
        SDK_TV["sdk-tvos<br/>Matrix: 2 variants"]
        SDK_LIN["sdk-linux<br/>Matrix: 14 architectures"]
        SDK_AND32["sdk-android-32<br/>Matrix: x86, arm"]
        SDK_AND64["sdk-android-64<br/>Matrix: x86_64, arm64"]
    end
    
    subgraph "Stage 3: Compilation"
        FRIDA_WIN["frida-windows<br/>x86, x86_64, arm64"]
        FRIDA_MAC["frida-macos<br/>x86_64, arm64, arm64e"]
        FRIDA_LIN["frida-linux<br/>13 architectures"]
        FRIDA_IOS["frida-ios<br/>4 variants"]
        FRIDA_WATCH["frida-watchos<br/>2 variants"]
        FRIDA_TV["frida-tvos<br/>2 variants"]
        FRIDA_AND["frida-android<br/>x86, x86_64, arm, arm64"]
        FRIDA_QNX["frida-qnx<br/>armeabi"]
    end
    
    subgraph "Stage 4: Packaging"
        PKG_WIN["package-windows<br/>package-windows-sfx"]
        PKG_MAC["package-macos"]
        PKG_LIN["package-linux"]
        PKG_IOS["package-ios"]
        PKG_WATCH["package-watchos"]
        PKG_TV["package-tvos"]
        PKG_AND["package-android"]
        PKG_QNX["package-qnx"]
        PKG_UNIV["package-apple-universal"]
        ASM_IOS["assemble-ios-assets"]
        ASM_TV["assemble-tvos-assets"]
    end
    
    subgraph "Stage 5: Publishing"
        PUB_PROD["publish-prod"]
        PUB_DEV["publish-dev"]
    end
    
    TC_WIN --> SDK_WIN
    TC_MAC --> SDK_MAC
    TC_MAC --> SDK_IOS
    TC_MAC --> SDK_WATCH
    TC_MAC --> SDK_TV
    TC_LIN --> SDK_LIN
    TC_LIN --> SDK_AND32
    TC_LIN --> SDK_AND64
    
    SDK_WIN --> FRIDA_WIN
    SDK_MAC --> FRIDA_MAC
    SDK_LIN --> FRIDA_LIN
    SDK_IOS --> FRIDA_IOS
    SDK_WATCH --> FRIDA_WATCH
    SDK_TV --> FRIDA_TV
    SDK_AND32 --> FRIDA_AND
    SDK_AND64 --> FRIDA_AND
    SDK_LIN --> FRIDA_QNX
    
    FRIDA_WIN --> PKG_WIN
    FRIDA_MAC --> PKG_MAC
    FRIDA_MAC --> PKG_UNIV
    FRIDA_LIN --> PKG_LIN
    FRIDA_IOS --> PKG_IOS
    FRIDA_IOS --> PKG_UNIV
    FRIDA_IOS --> ASM_IOS
    FRIDA_WATCH --> PKG_WATCH
    FRIDA_WATCH --> PKG_UNIV
    FRIDA_TV --> PKG_TV
    FRIDA_TV --> PKG_UNIV
    FRIDA_TV --> ASM_TV
    FRIDA_AND --> PKG_AND
    FRIDA_QNX --> PKG_QNX
    
    PKG_WIN --> PUB_PROD
    PKG_MAC --> PUB_PROD
    PKG_LIN --> PUB_PROD
    PKG_IOS --> PUB_PROD
    PKG_WATCH --> PUB_PROD
    PKG_TV --> PUB_PROD
    PKG_AND --> PUB_PROD
    PKG_QNX --> PUB_PROD
    PKG_UNIV --> PUB_PROD
    ASM_IOS --> PUB_PROD
    ASM_IOS --> PUB_DEV
    ASM_TV --> PUB_PROD
    ASM_TV --> PUB_DEV
    
    FRIDA_WIN --> PUB_DEV
    FRIDA_MAC --> PUB_DEV
    FRIDA_LIN --> PUB_DEV
```

Each stage is executed in parallel within its matrix dimensions, but stages execute sequentially. For example, all SDK jobs must complete before any build jobs begin.

Sources: [.github/workflows/ci.yml:10-25](), [.github/workflows/ci.yml:142-150](), [.github/workflows/ci.yml:760-2065]()

## Toolchain and SDK Preparation

The toolchain and SDK stages establish the build environment for each target platform. This is handled by the `releng/deps.py` script with the `roll` command.

### Toolchain Jobs

Toolchain jobs prepare cross-compilation toolchains:

| Job Name | Matrix | Runner | Container | Purpose |
|----------|--------|--------|-----------|---------|
| `toolchain-windows` | `x86`, `arm64` | `windows-latest` or `windows-11-arm` | None | Visual Studio toolchain setup |
| `toolchain-macos` | `x86_64`, `arm64` | `macos-latest` | None | Xcode toolchain setup |
| `toolchain-linux` | 10 architectures | `ubuntu-latest` | `ghcr.io/frida/x-tools-linux-*` | Cross-compilation toolchains |

The toolchain setup invokes `releng/deps.py roll toolchain <target>`, which downloads and caches pre-built toolchains.

Sources: [.github/workflows/ci.yml:1811-1829](), [.github/workflows/ci.yml:1851-1871](), [.github/workflows/ci.yml:1962-1980]()

### SDK Jobs

SDK jobs build platform-specific dependencies and libraries:

```mermaid
graph LR
    subgraph "Windows SDKs"
        SDK_WIN_X86["sdk-windows<br/>x86-{md,mdd,mt,mtd}"]
        SDK_WIN_X64["sdk-windows<br/>x86_64-{md,mdd,mt,mtd}"]
        SDK_WIN_ARM["sdk-windows<br/>arm64-{md,mdd,mt,mtd}"]
    end
    
    subgraph "Apple SDKs"
        SDK_MAC["sdk-macos<br/>x86_64, arm64, arm64e"]
        SDK_IOS["sdk-ios<br/>arm64, arm64e,<br/>x86_64-simulator,<br/>arm64-simulator"]
        SDK_WATCH["sdk-watchos<br/>arm64,<br/>arm64-simulator"]
        SDK_TV["sdk-tvos<br/>arm64,<br/>arm64-simulator"]
    end
    
    subgraph "Linux SDKs"
        SDK_LIN["sdk-linux<br/>14 architectures<br/>including musl variants"]
    end
    
    subgraph "Android SDKs"
        SDK_AND32["sdk-android-32<br/>x86, arm"]
        SDK_AND64["sdk-android-64<br/>x86_64, arm64"]
    end
```

Each SDK job executes `releng/deps.py roll sdk <target> --activate`, which builds third-party dependencies (like OpenSSL, GLib, V8) for the target platform and caches them for use by subsequent build jobs.

The Windows SDK matrix is particularly extensive, with 12 total configurations (3 architectures × 4 runtime library configurations: `/MD`, `/MDd`, `/MT`, `/MTd`).

Sources: [.github/workflows/ci.yml:1830-1849](), [.github/workflows/ci.yml:1873-1894](), [.github/workflows/ci.yml:1896-1916](), [.github/workflows/ci.yml:1982-2007](), [.github/workflows/ci.yml:2009-2036](), [.github/workflows/ci.yml:2038-2065]()

## Build Jobs

Build jobs compile Frida components for each platform/architecture combination. Each job follows a consistent pattern: checkout, environment setup, configure, compile, install, and artifact upload.

### Build Job Structure

```mermaid
graph TB
    CHECKOUT["actions/checkout@v4<br/>with fetch-depth: 0"]
    ENV_SETUP["Custom environment setup<br/>.github/actions/setup-*-env"]
    SUBMODULES["python tools/ensure-submodules.py<br/>frida-core"]
    GO_SETUP["actions/setup-go@v5<br/>Go toolchain for compiler backend"]
    CONFIGURE["./configure<br/>--prefix=... --host=..."]
    COMPILE["make or .\\make"]
    INSTALL["make install or .\\make install"]
    ARTIFACTS["actions/upload-artifact@v4<br/>Multiple artifacts per job"]
    
    CHECKOUT --> ENV_SETUP
    ENV_SETUP --> SUBMODULES
    SUBMODULES --> GO_SETUP
    GO_SETUP --> CONFIGURE
    CONFIGURE --> COMPILE
    COMPILE --> INSTALL
    INSTALL --> ARTIFACTS
```

### Platform-Specific Build Jobs

#### Windows Builds

Windows builds are split into two jobs to handle Intel and ARM architectures separately:

- **`frida-windows-intel`**: Builds `x86` and `x86_64` variants on `windows-latest` runners using MinGW toolchains for Go cgo support
- **`frida-windows`**: Builds `arm64` variant on `windows-11-arm` runners, using emulation components from the Intel build for x86/x86_64 process handling

Key configuration details:
- MinGW installed via `msys2/setup-msys2@v2` for cgo support
- Qt installed for x86_64 builds to enable QML bindings
- Configure flags: `--enable-gadget --enable-server --enable-portal --enable-inject`
- Meson options: `-Dfrida-gum:devkits=gum,gumjs`, `-Dfrida-core:compiler_backend=enabled`, `-Dfrida-core:devkits=core`

The ARM64 build requires special handling for x86 emulation support, downloading pre-built `frida-helper.exe` and `frida-agent.dll` from the Intel build:

Sources: [.github/workflows/ci.yml:760-942](), [.github/workflows/ci.yml:944-1082]()

#### macOS Builds

The `frida-macos` job builds three architecture variants:

| Architecture | Compiler Backend | QML Bindings | Special Features |
|--------------|------------------|--------------|------------------|
| `x86_64` | Enabled | Enabled | Full feature set, Node.js bindings |
| `arm64` | Enabled | Enabled | Full feature set, Node.js bindings |
| `arm64e` | Disabled | Disabled | Pointer authentication, limited features |

Qt is installed for non-`arm64e` builds to enable QML bindings. The `arm64e` variant uses pointer authentication codes (PAC) and has the compiler backend disabled due to V8 limitations.

Sources: [.github/workflows/ci.yml:1084-1228]()

#### Linux Builds

The `frida-linux` job builds 13 architecture variants using Docker containers with pre-built cross-compilation toolchains:

```mermaid
graph LR
    subgraph "Standard glibc"
        X86["x86"]
        X64["x86_64"]
        ARMHF["armhf"]
        ARM64["arm64"]
        MIPS["mips"]
        MIPSEL["mipsel"]
        MIPS64["mips64"]
        MIPS64EL["mips64el"]
    end
    
    subgraph "musl libc"
        X64_MUSL["x86_64-musl"]
        ARMHF_MUSL["armhf-musl"]
        ARM64_MUSL["arm64-musl"]
    end
    
    subgraph "Big Endian"
        ARMBE8["armbe8"]
        ARM64BE["arm64be"]
    end
```

Each variant runs in a container: `ghcr.io/frida/x-tools-linux-${{ matrix.arch }}:latest`, which includes the cross-compilation toolchain and QEMU for running host binaries.

Notable configuration:
- QEMU configured for non-x86 architectures via `FRIDA_QEMU_SYSROOT` environment variable
- Qt installed only for `x86_64` to enable QML bindings
- Compiler backend disabled for MIPS and big-endian variants due to V8 limitations
- Node.js bindings built only for architectures with compiler backend support

Sources: [.github/workflows/ci.yml:1230-1407]()

#### iOS Builds

The `frida-ios` job builds four variants:

| Variant | Purpose | Code Signing | Compiler Backend |
|---------|---------|--------------|------------------|
| `arm64` | Device (older, without PAC) | Required | Enabled |
| `arm64e` | Device (with pointer authentication) | Required | Disabled |
| `x86_64-simulator` | Simulator on Intel Macs | Required | Enabled |
| `arm64-simulator` | Simulator on Apple Silicon Macs | Required | Enabled |

iOS builds use a different prefix (`/usr`) and install to `DESTDIR` to match iOS filesystem layout. The `arm64` build is deprecated but maintained for compatibility with older devices.

Sources: [.github/workflows/ci.yml:1409-1505]()

#### Android Builds

The `frida-android` job builds four architecture variants using the Android NDK:

- `x86`, `x86_64`: Intel/AMD emulator and devices
- `arm`, `arm64`: ARM devices (most Android hardware)

The NDK version is specified by `ANDROID_NDK_VERSION` environment variable (currently `r25b`). The NDK is installed via `nttld/setup-ndk@v1` and exposed through `ANDROID_NDK_ROOT`.

Sources: [.github/workflows/ci.yml:1651-1740](), [.github/workflows/ci.yml:7]()

#### QNX Build

The `frida-qnx` job builds for QNX 6.5.0 on ARM using a custom Docker container with QNX toolchain:

- Target: `arm-unknown-nto-qnx6.5.0eabi`
- SDK rolled on-demand: `releng/deps.py roll sdk arm-unknown-nto-qnx6.5.0eabi`
- Compiler backend disabled (V8 not available for QNX)

Sources: [.github/workflows/ci.yml:1742-1809]()

#### FreeBSD Build

FreeBSD builds are handled separately via Cirrus CI due to GitHub Actions' lack of native FreeBSD support:

- Runs on FreeBSD 15.0 AMD64 UFS image
- Single architecture: `x86_64`
- Installs dependencies via `pkg install`
- Follows same pattern as other platforms: roll toolchain, roll SDK, configure, build, install
- Uploads artifacts back to Cirrus CI artifact storage (not GitHub Actions artifacts)

Sources: [.cirrus.yml:1-101]()

## Packaging and Assembly

After build jobs complete, packaging jobs compress and prepare artifacts for distribution. This stage is conditional on tag pushes only (production releases).

### Standard Packaging Jobs

Standard packaging jobs compress individual artifacts:

```mermaid
graph TB
    subgraph "Packaging Actions"
        TARBALL[".github/actions/package-artifact-files-as-tarball<br/>Creates .tar.xz archives"]
        FILE[".github/actions/package-artifact-file<br/>Creates .xz compressed files"]
        SFX[".github/actions/package-artifact-files-as-sfx<br/>Creates self-extracting .exe"]
    end
    
    subgraph "Artifact Types"
        DEVKIT["Development Kits<br/>frida-gum-devkit-*<br/>frida-gumjs-devkit-*<br/>frida-core-devkit-*"]
        RUNTIME["Runtime Components<br/>frida-server-*<br/>frida-portal-*<br/>frida-inject-*<br/>frida-gadget-*"]
        BINDINGS["Bindings<br/>frida-clr-*<br/>frida-qml-*"]
    end
    
    DEVKIT --> TARBALL
    RUNTIME --> FILE
    BINDINGS --> TARBALL
    BINDINGS --> SFX
```

Each packaging job matrix iterates over the architectures built in the corresponding build job. For example, `package-linux` has a matrix with 13 architectures matching the `frida-linux` build matrix.

Sources: [.github/workflows/ci.yml:447-758]()

### Apple Universal Binary Creation

The `package-apple-universal` job creates universal (fat) binaries by combining multiple architecture variants:

**macOS Gadget Universal Binary**:
```
lipo macos-x86_64/frida-gadget.dylib \
     macos-arm64e/frida-gadget.dylib \
     -create -output frida-gadget-macos-universal.dylib
```

**iOS Gadget Universal Binary**:
The iOS gadget is already a fat binary containing both `arm64` and `arm64e` slices. The job modifies the install name and re-signs it.

**iOS Simulator Universal Binary**:
```
lipo ios-x86_64-simulator/frida-gadget.dylib \
     ios-arm64-simulator/frida-gadget.dylib \
     -create -output frida-gadget-ios-simulator-universal.dylib
```

Each universal binary is code-signed with the appropriate certificate (stored in `$MACOS_CERTID`, `$IOS_CERTID`, etc.) and compressed with xz or gzip.

Sources: [.github/workflows/ci.yml:279-445]()

### iOS and tvOS Asset Assembly

The `assemble-ios-assets` and `assemble-tvos-assets` jobs create complete installation packages for jailbroken devices:

**iOS Assets Structure**:
```
ios-assets/
├── usr/
│   ├── bin/
│   │   └── frida-server (universal: arm64 + arm64e)
│   └── usr/lib/frida/
│       └── frida-agent.dylib (universal: arm64 + arm64e)
```

The assembly process:
1. Downloads universal `frida-server` (arm64e artifact)
2. Splits into separate `arm64` and `arm64e` slices using `lipo -thin`
3. Re-signs each slice to preserve entitlements: `codesign -f -s "-" --preserve-metadata=entitlements`
4. Creates new universal binary: `./releng/mkfatmacho.py frida-server-ios-universal arm64 arm64e`
5. Downloads and signs `frida-agent.dylib`
6. Packages into directory structure matching iOS filesystem layout

Sources: [.github/workflows/ci.yml:188-236](), [.github/workflows/ci.yml:238-277]()

## Publishing

Publishing jobs orchestrate the distribution of artifacts to multiple channels. The `publish-prod` and `publish-dev` jobs run after all packaging completes.

### Production Publishing Workflow

```mermaid
graph TB
    DOWNLOAD["Download all artifacts<br/>actions/download-artifact@v4<br/>Pattern: release-asset-*<br/>+ Node-API prebuilds"]
    
    PKG_IOS[".github/actions/package-ios-assets<br/>Create frida-gadget-ios.tar.gz"]
    PKG_TVOS[".github/actions/package-tvos-assets<br/>Create frida-gadget-tvos.tar.gz"]
    
    RENAME[".github/scripts/rename-release-assets.sh<br/>Add version to filenames"]
    
    GH_REL["softprops/action-gh-release@v1<br/>Publish to GitHub Releases"]
    
    PREP_PY[".github/actions/prepare-python-packages<br/>Prepare Python wheels"]
    PYPI["pypa/gh-action-pypi-publish@release/v1<br/>Publish to pypi.org"]
    
    DEB[".github/actions/publish-debs<br/>site: production<br/>Publish to Debian repo"]
    
    NPM["npm publish<br/>releng/modules/frida-gadget-ios<br/>Publish to npm registry"]
    
    TRIGGER_NODE["gh api repos/frida/frida-node/dispatches<br/>event_type: publish-prod-started"]
    TRIGGER_MAGISK["curl GitHub API<br/>repos/ViRb3/magisk-frida/dispatches<br/>event_type: build"]
    
    DOWNLOAD --> PKG_IOS
    DOWNLOAD --> PKG_TVOS
    PKG_IOS --> RENAME
    PKG_TVOS --> RENAME
    RENAME --> GH_REL
    
    DOWNLOAD --> PREP_PY
    PREP_PY --> PYPI
    
    DOWNLOAD --> DEB
    
    RENAME --> NPM
    
    GH_REL --> TRIGGER_NODE
    GH_REL --> TRIGGER_MAGISK
```

The `publish-prod` job dependencies:
```yaml
needs:
  - package-windows
  - package-windows-sfx
  - package-macos
  - package-linux
  - package-ios
  - package-watchos
  - package-tvos
  - package-android
  - package-qnx
  - package-apple-universal
  - assemble-ios-assets
  - assemble-tvos-assets
```

**GitHub Releases**: Published via `softprops/action-gh-release@v1` with release name "Frida ${{ env.FRIDA_VERSION }}" and body linking to https://frida.re/news/

**PyPI**: Python wheels published using trusted publisher authentication (OIDC token via `id-token: write` permission) to pypi.org

**npm**: Only `frida-gadget-ios` package published to npm registry from `releng/modules/frida-gadget-ios/`

**Debian Repository**: Published via custom action `.github/actions/publish-debs` with `site: production`

**External Triggers**: 
- `frida-node`: Triggers CI via GitHub API repository dispatch with event type `publish-prod-started` and payload containing Frida version
- `magisk-frida`: Triggers build via repository dispatch API

Sources: [.github/workflows/ci.yml:10-140]()

### Development Publishing Workflow

The `publish-dev` job publishes a subset of artifacts for testing:

```mermaid
graph TB
    DEV_NEEDS["Needs:<br/>frida-windows<br/>frida-macos<br/>frida-linux<br/>assemble-ios-assets<br/>assemble-tvos-assets"]
    
    PKG_IOS[".github/actions/package-ios-assets"]
    PKG_TVOS[".github/actions/package-tvos-assets"]
    PREP_PY[".github/actions/prepare-python-packages"]
    
    PYPI_TEST["pypa/gh-action-pypi-publish@release/v1<br/>repository-url: test.pypi.org"]
    DEB_DEV[".github/actions/publish-debs<br/>site: development"]
    
    DEV_NEEDS --> PKG_IOS
    DEV_NEEDS --> PKG_TVOS
    DEV_NEEDS --> PREP_PY
    
    PREP_PY --> PYPI_TEST
    PKG_IOS --> DEB_DEV
    PKG_TVOS --> DEB_DEV
```

Key differences from production:
- Only needs core build jobs (Windows, macOS, Linux) plus iOS/tvOS assets
- Publishes to TestPyPI instead of PyPI
- Publishes to development Debian repository
- No GitHub Releases, npm, or external triggers

Sources: [.github/workflows/ci.yml:142-186]()

## Custom Actions

The pipeline uses several custom GitHub Actions to encapsulate common operations. These actions are defined in `.github/actions/` subdirectories.

### Environment Setup Actions

| Action | Purpose | Platforms | Key Operations |
|--------|---------|-----------|----------------|
| `.github/actions/setup-windows-env` | Windows environment setup | Windows | Configures AWS, Cloudflare credentials, sets `FRIDA_PREFIX`, `FRIDA_VERSION` |
| `.github/actions/setup-macos-env` | macOS environment setup | macOS | Imports Apple certificates to keychain, configures AWS/Cloudflare, sets environment |
| `.github/actions/setup-linux-env` | Linux environment setup | Linux, containers | Configures AWS/Cloudflare, sets environment variables |

All setup actions configure:
- AWS CLI credentials for S3 access (CDN cache)
- Cloudflare CLI credentials for cache purging
- `FRIDA_PREFIX` environment variable (installation directory)
- `FRIDA_VERSION` environment variable (derived from `releng/frida_version.py`)

The macOS action additionally handles:
- Apple certificate import: Decodes `${{ secrets.APPLE_CERTIFICATES_P12 }}`, imports to keychain with password
- Certificate IDs exported: `MACOS_CERTID`, `IOS_CERTID`, `WATCHOS_CERTID`, `TVOS_CERTID`

### Packaging Actions

| Action | Purpose | Compression | Use Cases |
|--------|---------|-------------|-----------|
| `.github/actions/package-artifact-files-as-tarball` | Create tar.xz archive | xz | Development kits, QML bindings |
| `.github/actions/package-artifact-file` | Compress single file | xz | Runtime components (server, portal, inject, gadget) |
| `.github/actions/package-artifact-files-as-sfx` | Create self-extracting archive | SFX | Windows development kits (x86, x86_64 only) |

These actions download artifacts from previous jobs, compress them, and upload as release assets.

### Publishing Actions

| Action | Purpose | Output |
|--------|---------|--------|
| `.github/actions/package-ios-assets` | Package iOS installation files | `frida-gadget-ios.tar.gz` |
| `.github/actions/package-tvos-assets` | Package tvOS installation files | `frida-gadget-tvos.tar.gz` |
| `.github/actions/prepare-python-packages` | Prepare Python wheels | Organized wheel files for PyPI upload |
| `.github/actions/publish-debs` | Publish to Debian repository | Updates repo metadata, purges CDN cache |

Sources: References to custom actions throughout [.github/workflows/ci.yml]()

## Artifact Management

The pipeline generates hundreds of artifacts across build jobs. Artifact names follow consistent conventions for downstream consumption.

### Artifact Naming Conventions

**Development Kits**:
```
frida-gum-devkit-{platform}-{arch}
frida-gumjs-devkit-{platform}-{arch}
frida-core-devkit-{platform}-{arch}
```

**Runtime Components**:
```
frida-server-{platform}-{arch}
frida-portal-{platform}-{arch}
frida-inject-{platform}-{arch}
frida-gadget-{platform}-{arch}
frida-helper-{platform}-{arch}      (iOS/tvOS only)
frida-agent-{platform}-{arch}       (iOS/tvOS only)
```

**Language Bindings**:
```
frida-python-{platform}-{arch}      (.whl files)
frida-node-{platform}-{arch}        (.tar.gz prebuilds)
frida-clr-{platform}-{arch}         (Frida.dll)
frida-qml-{platform}-{arch}         (QML plugin)
```

**Release Assets**:
```
release-asset-{artifact-name}       (compressed for distribution)
```

### Artifact Content Examples

**Gum DevKit Artifact** (`frida-gum-devkit-linux-x86_64`):
```
$FRIDA_PREFIX/lib/frida/devkits/gum/
├── frida-gum.h
├── frida-gum-1.0.vapi
├── libfrida-gum-1.0.a
└── ... (other headers and static libraries)
```

**Server Artifact** (`frida-server-android-arm64`):
```
$FRIDA_PREFIX/bin/frida-server
```

**Python Bindings Artifact** (`frida-python-windows-x86_64`):
```
$FRIDA_PREFIX/wheels/frida-<version>-*.whl
```

### Artifact Flow

```mermaid
graph TB
    BUILD["Build Jobs<br/>Upload uncompressed artifacts"]
    PKG["Package Jobs<br/>Download, compress, upload"]
    ASSEMBLE["Assembly Jobs<br/>Combine multiple artifacts"]
    PUB["Publish Jobs<br/>Download all artifacts"]
    
    DIST_GH["GitHub Releases<br/>Compressed binaries"]
    DIST_PYPI["PyPI<br/>Python wheels"]
    DIST_NPM["npm<br/>frida-gadget-ios"]
    DIST_DEB["Debian Repository<br/>.deb packages"]
    
    BUILD --> PKG
    BUILD --> ASSEMBLE
    PKG --> PUB
    ASSEMBLE --> PUB
    
    PUB --> DIST_GH
    PUB --> DIST_PYPI
    PUB --> DIST_NPM
    PUB --> DIST_DEB
```

Artifacts are retained by GitHub Actions for 90 days by default but are downloaded and distributed during publishing, so the retention period primarily serves as a backup mechanism.

Sources: [.github/workflows/ci.yml:833-873]() (example upload patterns), [.github/workflows/ci.yml:48-93]() (download patterns)

## Build Environment Variables

The CI/CD pipeline uses several environment variables to coordinate builds and manage dependencies.

### Global Environment Variables

| Variable | Set In | Purpose | Example Value |
|----------|--------|---------|---------------|
| `FRIDA_COMPILER_MOD` | Workflow env | Path to Go module for compiler backend | `subprojects/frida-core/src/compiler/go.mod` |
| `ANDROID_NDK_VERSION` | Workflow env | Android NDK version | `r25b` |
| `FRIDA_PREFIX` | Setup actions | Installation prefix | `/home/runner/frida-prefix` |
| `FRIDA_VERSION` | Setup actions | Current version | From `releng/frida_version.py` |
| `FRIDA_EXTENSION` | Build scripts | Python extension path | `$FRIDA_PREFIX/lib/site-packages/frida/_frida.pyd` |

### Platform-Specific Variables

**Linux Cross-Compilation**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `XTOOLS_HOST` | Target triplet | `x86_64-linux-gnu`, `aarch64-linux-gnu` |
| `FRIDA_QEMU_SYSROOT` | QEMU sysroot for running binaries | `/opt/x-tools/$XTOOLS_HOST/$XTOOLS_HOST/sysroot` |
| `FRIDA_CAN_RUN_HOST_BINARIES` | Indicates native execution possible | `yes` (for x86 on x86_64) |

**Windows**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `MSYS2_LOCATION` | Path to MSYS2 installation | From `msys2/setup-msys2` action output |

**Apple Platforms**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `MACOS_CERTID` | macOS code signing certificate ID | From setup-macos-env |
| `IOS_CERTID` | iOS code signing certificate ID | From setup-macos-env |
| `WATCHOS_CERTID` | watchOS code signing certificate ID | From setup-macos-env |
| `TVOS_CERTID` | tvOS code signing certificate ID | From setup-macos-env |
| `XCODE11` | Path to Xcode 11 | `/Applications/Xcode_11.7.app` |

**Android**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `ANDROID_NDK_ROOT` | Path to Android NDK | From `nttld/setup-ndk` action output |

**QNX**:
| Variable | Purpose | Example |
|----------|---------|---------|
| `QNX_TARGET` | QNX target directory | Set by container |
| `CFLAGS` | Compiler flags | `--sysroot=$QNX_TARGET/armle-v7` |

Sources: [.github/workflows/ci.yml:5-7](), [.github/workflows/ci.yml:1259-1260](), [.github/workflows/ci.yml:1683-1684](), [.github/workflows/ci.yml:1758-1759]()

## Platform Build Matrix Summary

The following table summarizes all platform/architecture combinations built by the CI/CD pipeline:

| Platform | Architectures | Total Configs | Runner Type | Container |
|----------|---------------|---------------|-------------|-----------|
| Windows | x86, x86_64, arm64 | 3 | windows-latest, windows-11-arm | None |
| macOS | x86_64, arm64, arm64e | 3 | macos-latest | None |
| Linux (glibc) | x86, x86_64, armhf, arm64, mips, mipsel, mips64, mips64el | 8 | ubuntu-latest | x-tools-linux-* |
| Linux (musl) | x86_64-musl, armhf-musl, arm64-musl | 3 | ubuntu-latest | x-tools-linux-* |
| Linux (big-endian) | armbe8, arm64be | 2 | ubuntu-latest | x-tools-linux-* |
| iOS (device) | arm64, arm64e | 2 | macos-latest | None |
| iOS (simulator) | x86_64-simulator, arm64-simulator | 2 | macos-latest | None |
| watchOS | arm64, arm64-simulator | 2 | macos-latest | None |
| tvOS | arm64, arm64-simulator | 2 | macos-latest | None |
| Android | x86, x86_64, arm, arm64 | 4 | ubuntu-latest | None |
| QNX | armeabi | 1 | ubuntu-latest | qnx-tools |
| FreeBSD | x86_64 | 1 | Cirrus CI | None |

**Total: 33 platform/architecture combinations**

Additionally, the SDK stage builds 12 Windows SDK configurations (3 architectures × 4 runtime library types), bringing the total number of unique build configurations to over 40 when including toolchain and SDK preparation stages.

Sources: [.github/workflows/ci.yml:450-758]() (package jobs showing all platforms), [.cirrus.yml:1-4]()

## Configuration Patterns

Build jobs follow consistent configuration patterns with platform-specific variations.

### Common Configure Flags

All builds use similar base configuration:
```bash
./configure \
    --prefix=$FRIDA_PREFIX \
    --host=<platform>-<arch> \
    --enable-gadget \
    --enable-server \
    --enable-portal \
    --enable-inject \
    -- \
    -Dfrida-gum:devkits=gum,gumjs \
    -Dfrida-core:devkits=core \
    -Dfrida-core:compiler_backend=enabled
```

### Platform-Specific Variations

**macOS/iOS/tvOS**: Uses `--prefix=/usr` and `DESTDIR` install pattern for mobile platforms
```bash
./configure --prefix=/usr --host=ios-arm64e --enable-portal
make
DESTDIR="$FRIDA_PREFIX" make install
```

**Windows**: Uses `.bat` wrappers and backslashes
```powershell
.\configure `
    --prefix=$Env:FRIDA_PREFIX `
    --host=windows-x86_64 `
    --enable-gadget
.\make
.\make install
```

**Linux**: Uses `--host=$XTOOLS_HOST` from environment
```bash
./configure \
    --prefix=$FRIDA_PREFIX \
    --host=$XTOOLS_HOST \
    --enable-gadget
```

**QML Bindings**: Conditionally enabled based on Qt availability
```bash
-Dfrida_qml=enabled      # When Qt installed
-Dfrida_qml=disabled     # When Qt not installed
-Dfrida_qml=auto         # Auto-detect
```

**Compiler Backend**: Disabled for platforms without V8 support
```bash
-Dfrida-core:compiler_backend=disabled  # arm64e, mips*, big-endian, QNX
-Dfrida-core:compiler_backend=enabled   # Most other platforms
```

Sources: [.github/workflows/ci.yml:803-815]() (Windows), [.github/workflows/ci.yml:1121-1135]() (macOS), [.github/workflows/ci.yml:1273-1288]() (Linux), [.github/workflows/ci.yml:1440-1450]() (iOS)

## Performance and Optimization

The CI/CD pipeline implements several optimizations to improve build times and resource utilization.

### Parallel Execution

The pipeline maximizes parallelism through:
- **Matrix strategies**: All architectures within a platform build simultaneously
- **Stage isolation**: Independent platforms build in parallel (e.g., Windows, macOS, Linux all build concurrently)
- **Fail-fast disabled**: `fail-fast: false` ensures one architecture failure doesn't cancel others

### Caching Strategies

Multiple layers of caching reduce build times:

1. **GitHub Actions Cache**: Go modules cached via `actions/setup-go@v5` with `cache-dependency-path: ${{ env.FRIDA_COMPILER_MOD }}`
2. **Qt Cache**: Qt installations cached via `jurplel/install-qt-action@v4` with `cache: true`
3. **S3/CloudFlare CDN**: Toolchains and SDKs cached via `releng/deps.py` with CDN distribution
4. **Docker Container Images**: Pre-built cross-compilation toolchains in `ghcr.io/frida/x-tools-linux-*` containers

### Resource Allocation

GitHub Actions provides different runner types:
- **Linux**: `ubuntu-latest` with 7GB RAM, 2-core CPU
- **Windows**: `windows-latest` with 7GB RAM, 2-core CPU
- **Windows ARM**: `windows-11-arm` (dedicated ARM64 runners)
- **macOS**: `macos-latest` with 14GB RAM, 3-core CPU

Docker containers for Linux cross-compilation include pre-configured toolchains, eliminating compilation time for cross-compilers.

Sources: [.github/workflows/ci.yml:767]() (fail-fast), [.github/workflows/ci.yml:791-794]() (Go cache), [.github/workflows/ci.yml:1268-1272]() (Qt cache)

## Secrets Management

The pipeline uses GitHub Actions secrets for sensitive credentials. Secrets are passed to custom actions and jobs via workflow inputs.

### Required Secrets

| Secret Name | Purpose | Used By |
|-------------|---------|---------|
| `S3_ACCESS_KEY` | AWS S3 access for CDN cache | All platforms |
| `S3_SECRET_KEY` | AWS S3 secret for CDN cache | All platforms |
| `CF_EMAIL` | Cloudflare account email | All platforms |
| `CF_TOKEN` | Cloudflare API token for cache purging | All platforms |
| `APPLE_CERTIFICATES_P12` | Apple code signing certificates (P12 format) | macOS, iOS, watchOS, tvOS |
| `APPLE_CERTIFICATES_PASSWORD` | Password for P12 certificates | macOS, iOS, watchOS, tvOS |
| `APPLE_KEYCHAIN_PASSWORD` | Keychain password for certificate import | macOS, iOS, watchOS, tvOS |
| `FRIDA_NODE_BOT_PAT` | GitHub Personal Access Token for triggering frida-node CI | publish-prod |
| `MAGISK_FRIDA_TOKEN` | GitHub token for triggering magisk-frida CI | publish-prod |

### OIDC Token Authentication

The `publish-prod` and `publish-dev` jobs use GitHub's OpenID Connect (OIDC) token authentication for PyPI publishing:
```yaml
permissions:
  id-token: write
```

This enables trusted publisher authentication without storing PyPI API tokens as secrets.

Sources: [.github/workflows/ci.yml:27-28]() (permissions), [.github/workflows/ci.yml:36-40]() (secret usage), [.github/workflows/ci.yml:1099-1101]() (Apple secrets)

---

