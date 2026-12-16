<!-- source: DeepWiki mcp.deepwiki.com · repo ningbainb/deepseek-harness-desktop · page 3 Packaging, Installers & Release · fetched 2026-11-13 -->

# Packaging, Installers & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-preview.yml](.github/workflows/linux-preview.yml)
- [apps/dsh-desktop/electron-builder.yml](apps/dsh-desktop/electron-builder.yml)
- [apps/dsh-desktop/scripts/after-pack.cjs](apps/dsh-desktop/scripts/after-pack.cjs)
- [apps/dsh-desktop/scripts/package-linux.mjs](apps/dsh-desktop/scripts/package-linux.mjs)
- [apps/dsh-desktop/scripts/verify-package.mjs](apps/dsh-desktop/scripts/verify-package.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs](apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs)
- [apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs](apps/dsh-desktop/scripts/verify-packaged-smoke-linux.mjs)
- [apps/dsh-desktop/test/after-pack-darwin.test.mjs](apps/dsh-desktop/test/after-pack-darwin.test.mjs)
- [apps/dsh-desktop/test/electron-builder-linux.test.mjs](apps/dsh-desktop/test/electron-builder-linux.test.mjs)
- [apps/dsh-desktop/test/runtime-integrity.test.mjs](apps/dsh-desktop/test/runtime-integrity.test.mjs)
- [docs/launch/desktop-release-workflow.md](docs/launch/desktop-release-workflow.md)

</details>



This section offers a high-level overview of the processes and components involved in building, packaging, verifying, and releasing the DeepSeek Harness Desktop application across Windows, macOS, and Linux platforms. The packaging strategy ensures platform-specific conformity, runtime integrity, and smooth upgrade flows, while the release system leverages continuous integration and deployment to deliver stable and preview builds. Detailed technical implementations and platform-specific nuances are covered in dedicated child pages linked herein.

---

## Overview: Multi-Platform Packaging and Release Strategy

DeepSeek Harness Desktop is built and packaged as an Electron app targeting three primary platforms:
- **Windows (x64)**
- **macOS (arm64)**
- **Linux (x64)**

The Electron build configuration (`electron-builder.yml`) centrally defines packaging details for all platforms, including artifact naming, icons, executable names, signing requirements, and platform-specific installer targets. The build artifacts include platform-native installer formats such as NSIS for Windows, DMG/ZIP for macOS, and AppImage/DEB for Linux.

After packaging, multiple verification steps occur to validate the presence and integrity of necessary runtime components, native bindings, asar archives, and bundled assets. Specialized smoke tests run packaged Electron instances in isolated contexts to affirm runtime correctness and sandbox enforcement.

Releases are orchestrated through the CI/CD workflows that build, test, verify, sign, and publish installer artifacts simultaneously for all three platforms, guaranteeing consistent and synchronized delivery of stable and preview versions.

---

## Packaging Configuration and Post-Pack Processing

The core packaging configuration is located in the `apps/dsh-desktop/electron-builder.yml` file. It specifies details such as:

- **asar packaging** enabled with exceptions for unpacked native modules and resources.
- Platform-specific settings:
  - **Windows**: NSIS installer with versioned GUID, code signing enabled conditionally, desktop/start menu shortcut creation.
  - **macOS**: arm64 build targeting DMG and ZIP with unsigned preview support via `identity: null`.
  - **Linux**: x64 AppImage and DEB packaging, with specific maintainer and vendor metadata.

A custom `afterPack` script (`apps/dsh-desktop/scripts/after-pack.cjs`) prunes unnecessary files post-pack to reduce bundle size and recovers certain required native peers which might be omitted during build due to dependency resolution issues.

Native bindings for multiple architectures are selectively preserved to ensure runtime compatibility. For example, on macOS arm64, only the corresponding native versions of `sharp`, `koffi`, `ripgrep`, and others are retained, with foreign or unrelated prebuilds removed to avoid conflicts.

The `afterPack` logic also computes a pruning report that aids diagnostics.

```mermaid
flowchart TD
  E[Electron Builder] --> P[Packaging Process]
  P --> AP[AfterPack Script: prune runtime deps]
  AP --> RB[Runtime dependencies preserved]
  AP --> RF[Foreign native binaries pruned]

  subgraph PlatformConfigs
    W[Windows NSIS config]
    M[macOS DMG/ZIP config]
    L[Linux AppImage/DEB config]
  end
  P --> PlatformConfigs
```

Sources: `apps/dsh-desktop/electron-builder.yml` (lines 1-143), `apps/dsh-desktop/scripts/after-pack.cjs` (lines 1-193)

---

## Runtime and Package Verification

Post-packaging, the bundle undergoes rigorous verification:

- **Critical runtime files** are checked to ensure core runtime packages and native bindings are correctly included and matching expected versions. This guards against incomplete or corrupted installations.
- Verified runtime versions must match "known good" evidence declared in `runtime-support/known-good.json`.
- The integrity of the ASAR archive is validated to confirm no tampering or file corruption.
- Platform-specific verification includes the macOS bundled app layout, Linux sandbox enforcement checks (Landlock), and Windows updater metadata/signatures.
- The verification process validates that bundled native modules and integrations (e.g., `@tencent-connect/dsh-qqbot`, `node-pty`) are all present and correctly versioned.
- The `verify-package.mjs` script consolidates these checks and throws errors on mismatches or missing critical components.

```mermaid
graph TD
  VP[Verify Package Script] --> CRF[Check Runtime Critical Files]
  VP --> AV[Validate ASAR Integrity]
  VP --> PV[Platform Verification]
  PV --> MacV[macOS Bundle Layout]
  PV --> LinuxV[Linux Sandbox Enforcement]
  PV --> WinV[Windows Updater and Signature]
```

Sources: `apps/dsh-desktop/scripts/verify-package.mjs` (lines 1-191), `apps/dsh-desktop/test/runtime-integrity.test.mjs` (lines 1-147)

---

## Installer Systems and Upgrade Transactions (Windows Focus)

The Windows platform uses NSIS installer scripts with macros (in `build/installer.nsh`) to control installation, upgrade, rollback, and uninstallation behaviors.

Key Windows installer and upgrade concepts include:

- **Upgrade transactions** implemented with explicit begin, commit, and rollback phases to maintain installer atomicity and allow recovery from interrupted upgrades.
- **Cleanup scripts** like `cleanup-stale-processes.ps1` to safely terminate lingering processes during upgrade phases.
- Ability to bypass uninstaller execution under certain conditions to preserve user data or avoid conflicts.
- A robust **update shutdown protocol** ensures smooth handoffs between running app versions during seamless upgrades.

These mechanisms are central to the Windows release stability and quality, and are covered extensively in the dedicated Windows installer child page.

Sources: Mentioned in linked child page [Windows Installer & Upgrade Transactions](#3.2).

---

## CI/CD Workflows and Release Artifacts

The DeepSeek Harness Desktop uses GitHub Actions workflows to coordinate continuous integration and delivery across all platforms:

- Builds for Windows x64, macOS arm64, and Linux x64 occur on native runners with platform-specific environment setup.
- Verification steps run node tests, packaged runtime checks, and Electron smoke tests to guarantee package correctness.
- Signed releases are produced when valid certificates are configured; otherwise, unsigned community preview builds are allowed.
- Release manifests, signed checksums (`SHA256SUMS.txt`), and public assets are published consistently, ensuring traceability and integrity verification.
- Artifact retention policies support audit and rollback capabilities.
- Separate workflows handle preview releases and gallery/pages deployment for user-facing distribution.

The CI pipeline is designed with strict channel contracts to differentiate stable and beta tracks with explicit tagging and metadata enforcement.

The full workflow and its exact verification phases are covered in the CI/CD child page.

Sources: Referenced from `.github/workflows/linux-preview.yml` (lines 1-133), `docs/launch/desktop-release-workflow.md`

---

## Platform Previews and Caveats (macOS & Linux)

macOS and Linux builds currently operate as **Preview** releases due to ongoing feature and platform support work:

- **macOS arm64** builds skip code signing (`identity: null`) during community preview cycles and provide unsigned DMG and ZIP bundles.
- **Linux x64** is packaged as AppImage and DEB with extra care to exclude bundled MinGit, enforcing use of system Git.
- Sandbox and permission enforcement are validated with native Landlock support on Linux.
- The Linux preview workflow ensures Chromium sandbox binaries have correct permissions and ownership to enable smooth graphical launches in CI.
- Native settings fixtures and platform-specific quirks are documented and tested in dedicated preview packaging scripts.

These platform-specific details and their operational constraints are addressed in the Platform Previews wiki page.

Sources: `.github/workflows/linux-preview.yml` (lines 1-133), `apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs`, `apps/dsh-desktop/scripts/package-linux.mjs`

---

## Linking Natural Language Concepts to Code Entities

### Packaging & Verification Ecosystem

```mermaid
graph TD
  "Desktop Application"["DeepSeek Harness Desktop"]
  "electron-builder.yml"["Electron Builder Config\n(apps/dsh-desktop/electron-builder.yml)"]
  "after-pack.cjs"["AfterPack Script\n(apps/dsh-desktop/scripts/after-pack.cjs)"]
  "verify-package.mjs"["Package Verification Script\n(apps/dsh-desktop/scripts/verify-package.mjs)"]
  "runtime-support"["Runtime Support Files\n(runtime-support/known-good.json)"]
  "native-bindings"["Native Bindings\n(@img/sharp-*, @koromix/koffi, etc.)"]

  Desktop Application --> electron-builder.yml
  electron-builder.yml --> after-pack.cjs
  electron-builder.yml --> native-bindings
  after-pack.cjs --> native-bindings
  after-pack.cjs --> verify-package.mjs
  verify-package.mjs --> runtime-support
  verify-package.mjs --> native-bindings
```

This diagram shows the main artifacts and code responsible for building and verifying the desktop app packages, mapping human concepts like "Native Bindings" and "Runtime Support" directly to their manifest and source file implementations.

---

### Release & CI/CD Workflow Relation with Packaging

```mermaid
flowchart LR
  CI_CD["CI/CD Workflow\n(GitHub Actions)"]
  Packaging["Packaging Processes\n(electron-builder, post-pack)"]
  Verification["Package Verification\n(verify-package.mjs, tests)"]
  ReleaseArtifacts["Release Artifacts\n(installers, checksums, manifests)"]
  Platforms["Platforms\nWindows, macOS, Linux"]

  CI_CD --> Packaging
  Packaging --> Verification
  Verification --> ReleaseArtifacts
  ReleaseArtifacts --> Platforms

  Platforms -- Windows --> [Windows Installer & Upgrade Transactions (#3.2)]
  Platforms -- macOS/Linux Previews --> [Platform Previews (macOS & Linux) (#3.4)]
  CI_CD --> [CI/CD Workflows & Release Artifacts (#3.3)]
  Packaging --> [Build & Package Verification (#3.1)]
```

This flow demonstrates how the packaging, verification, and release processes are integrated into the CI/CD pipelines delivering multi-platform installers and preview builds, with links to child documentation pages for full technical detail.

---

## Summary with Links to Child Pages

- **Build & Package Verification (#3.1):**  
  Detailed electron-builder configuration, after-pack runtime pruning, asar and runtime integrity verification, and per-platform packaging scripts.  
  For details, see [Build & Package Verification](#3.1).

- **Windows Installer & Upgrade Transactions (#3.2):**  
  Comprehensive NSIS macros, PowerShell cleanup scripts, upgrade transaction workflow with commit and rollback, uninstaller bypassing, and update shutdown procedures for Windows.  
  For details, see [Windows Installer & Upgrade Transactions](#3.2).

- **CI/CD Workflows & Release Artifacts (#3.3):**  
  GitHub Actions setups for continuous integration, stable and beta channel builds, artifact generation, deployment, and release manifest handling across all platforms.  
  For details, see [CI/CD Workflows & Release Artifacts](#3.3).

- **Platform Previews (macOS & Linux) (#3.4):**  
  Preview packaging flows for macOS unsigned bundles and Linux sandboxed AppImage/DEB builds, with native settings and known caveats.  
  For details, see [Platform Previews (macOS & Linux)](#3.4).

---

This page provides a cohesive introduction to the comprehensive packaging, installer, and release machinery behind DeepSeek Harness Desktop. Engineers and maintainers are encouraged to explore the linked child sections for deep technical understanding and contribution guidance.

---

**Sources:**  
`apps/dsh-desktop/electron-builder.yml` (1-143)  
`apps/dsh-desktop/scripts/after-pack.cjs` (1-193)  
`apps/dsh-desktop/scripts/verify-package.mjs` (1-191)  
`apps/dsh-desktop/test/runtime-integrity.test.mjs` (1-147)  
`docs/launch/desktop-release-workflow.md` (1-46)  
`.github/workflows/linux-preview.yml` (1-133)  
`apps/dsh-desktop/scripts/package-linux.mjs` (1-95)  
`apps/dsh-desktop/scripts/verify-packaged-linux-sandbox.mjs` (1-61)

---

