<!-- source: DeepWiki mcp.deepwiki.com · repo getagentseal/codeburn · extra page macOS Installation and Updates · fetched 2026-11-19 -->

# macOS Installation and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release-menubar.yml](.github/workflows/release-menubar.yml)
- [SECURITY.md](SECURITY.md)
- [mac/Package.swift](mac/Package.swift)
- [mac/README.md](mac/README.md)
- [mac/Scripts/build-local.sh](mac/Scripts/build-local.sh)
- [mac/Scripts/package-app.sh](mac/Scripts/package-app.sh)
- [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift](mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift)
- [mac/Tests/CodeBurnMenubarTests/UpdateCheckerTests.swift](mac/Tests/CodeBurnMenubarTests/UpdateCheckerTests.swift)
- [src/menubar-installer.ts](src/menubar-installer.ts)
- [src/quota/codex.ts](src/quota/codex.ts)
- [src/quota/security.ts](src/quota/security.ts)
- [src/telemetry-snapshot.ts](src/telemetry-snapshot.ts)
- [tests/menubar-installer-windows.test.ts](tests/menubar-installer-windows.test.ts)
- [tests/menubar-installer.test.ts](tests/menubar-installer.test.ts)
- [tests/quota-codex-refresh.test.ts](tests/quota-codex-refresh.test.ts)
- [tests/telemetry-snapshot.test.ts](tests/telemetry-snapshot.test.ts)

</details>



The CodeBurn ecosystem provides a robust installation and update pipeline for both the Node.js CLI installer and the native Swift/SwiftUI macOS Menubar application. This page details the automation within `src/menubar-installer.ts`, the in-app update checking mechanism in `UpdateChecker.swift`, the build and packaging scripts (`package-app.sh`, `build-local.sh`), the SwiftPM configuration (`Package.swift`), and the release workflow.

## macOS Menubar Installer

The menubar application installation and updates are driven from the CLI via `codeburn menubar`, implemented in `src/menubar-installer.ts`.

### Platform Validation and Discovery
The installer ensures compatibility by verifying the operating system and environment before downloading assets:
- **Platform Check**: Restricts execution to `darwin` [src/menubar-installer.ts:25-25]().
- **Asset Resolution**: Resolves versioned release bundles matching `VERSIONED_ASSET_PATTERN` (`CodeBurnMenubar-v*.zip`) from GitHub Releases using direct asset URLs or falling back to the releases API [src/menubar-installer.ts:17-23]().
- **Proxy and Retry Support**: Handles enterprise proxies via `resolveProxyUrlForUrl` and provides transient error mitigation with exponential backoff (`ASSET_MAX_ATTEMPTS`, `ASSET_BASE_DELAY_MS`) [src/menubar-installer.ts:110-136]().

### Installation Workflow Steps
1. **Persistent CLI Tracking**: Records or looks up the persistent `codeburn` CLI path (`PERSISTED_CLI_PATH`) so background UI processes can reliably invoke data commands [src/menubar-installer.ts:38-40]().
2. **Download & Checksum**: Downloads the zip archive and its corresponding `.sha256` checksum, verifying integrity prior to extraction [src/menubar-installer.ts:47-47]().
3. **Quarantine Removal**: Executes `/usr/bin/xattr -dr com.apple.quarantine` on the unpacked `.app` bundle to prevent macOS Gatekeeper from blocking initial execution.
4. **Process Replacement**: Moves the bundle to `~/Applications`, terminating any running instances prior to replacement [src/menubar-installer.ts:21-24]().

### Installation Logic Flow

"Installation Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Resolve Release Assets"]
        B["Download & Verify Checksum"]
        C["Clear Quarantine Attribute"]
        D["Install to Application Directory"]
    end

    subgraph "Code Entity Space (menubar-installer.ts)"
        A1["resolveVersionedMenubarReleaseAssets()"]
        B1["downloadToFile() & verifyChecksum()"]
        C1["runCommand('/usr/bin/xattr', ...)"]
        D1["installMenubarApp()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
```
Sources: [src/menubar-installer.ts:17-47](), [src/menubar-installer.ts:110-136]()

---

## In-App Update Checker

Once running, the native menubar app tracks updates independently through the `UpdateChecker` class defined in `mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift`.

### Version Comparison & CLI Compatibility
- **Polling Cadence**: Evaluates update status every 48 hours (`checkIntervalSeconds`), persisting timestamps and cached versions in `UserDefaults` [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:5-8]().
- **CLI Version Gate**: Ensures the installed CLI meets the minimum version requirement (`minCliVersionForUpdate = "0.9.9"`) required to properly support `menubar --force` updates [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:11-15]().
- **Failure Handling**: Tracks failure stages (`UpdateFailureStage`: `.check`, `.cliUpdate`, `.menubarUpdate`) to present clear badges and retry options in the UI [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:17-44]().

### Update Mechanism Interaction

"Update Mechanism Interaction"
```mermaid
sequenceDiagram
    participant UI as MenuBarContent.swift
    participant UC as UpdateChecker (Swift)
    participant CLI as menubar-installer.ts (Node)
    participant GH as GitHub Releases API

    UC->>GH: GET /releases
    GH-->>UC: Release JSON Array
    UC->>UC: cliTooOldForUpdate check
    UI->>UC: performUpdate()
    UC->>CLI: spawn("codeburn menubar --force")
    CLI->>GH: Download zip & checksum
    CLI->>CLI: verifyChecksum() & xattr remove
    CLI->>UC: Terminate existing process
    CLI->>CLI: Replace bundle in ~/Applications
    CLI->>UI: Launch updated app instance
```
Sources: [mac/Sources/CodeBurnMenubar/Data/UpdateChecker.swift:11-168](), [src/menubar-installer.ts:17-47]()

---

## Build, Packaging, and Local Tooling

The application relies on shell scripts and Swift Package Manager manifests to manage compilation targets and universal binaries.

### Package Configuration (`Package.swift`)
The SwiftPM manifest configures the executable target `CodeBurnMenubar`, linking SQLite3 and establishing a deployment target floor of macOS 14.0 (Sonoma) to match `Info.plist` requirements [mac/Package.swift:1-39]().

### Packaging Script (`package-app.sh`)
The universal packaging script (`mac/Scripts/package-app.sh`) performs the following steps:
1. **Universal Build**: Compiles dual-architecture binaries (`arm64` and `x86_64`) via `swift build -c release --arch arm64 --arch x86_64` [mac/Scripts/package-app.sh:34-35]().
2. **Bundle Construction**: Creates `CodeBurnMenubar.app`, populating `Contents/MacOS` and `Contents/Resources` with icons, licenses, Info.plist, and resource bundles [mac/Scripts/package-app.sh:44-115]().
3. **Signing & Verification**: Applies ad-hoc or identity-based codesigning (`codesign`), verifies deployment targets using `vtool`, and ensures no incompatible libraries (`libswift_errno.dylib`) are linked [mac/Scripts/package-app.sh:117-149]().
4. **Archive & Checksum**: Compresses the bundle using `ditto` and computes SHA-256 checksums [mac/Scripts/package-app.sh:151-160]().

### Local Build Alternatives (`build-local.sh`)
For contributors building on macOS 14 (Sonoma) without Xcode 16, `build-local.sh` targets standalone Swift 6 toolchains and handles SDK-specific `@MainActor` annotations [mac/README.md:33-54]().

### Build and Distribution Architecture

"Build and Release Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Compile Universal Binary"]
        B["Assemble App Bundle"]
        C["Sign & Verify Binary"]
        D["Zip & Compute Checksum"]
    end

    subgraph "Code Entity Space (package-app.sh)"
        A1["swift build --arch arm64 --arch x86_64"]
        B1["mkdir & cp Contents/MacOS & Resources"]
        C1["codesign --deep & vtool minos check"]
        D1["ditto -c -k & shasum -a 256"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1

    A1 --> B1
    B1 --> C1
    C1 --> D1
```
Sources: [mac/Scripts/package-app.sh:34-160](), [.github/workflows/release-menubar.yml:1-75]()

### Release Workflow
Automated GitHub Actions workflow (`.github/workflows/release-menubar.yml`) triggers on `mac-v*` tags, executing `package-app.sh` and publishing distributable artifacts to GitHub Releases [.github/workflows/release-menubar.yml:1-75]().

---

