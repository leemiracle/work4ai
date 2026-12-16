<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 9 Build, Test and Release · fetched 2026-11-13 -->

# Build, Test and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)

</details>



## Purpose and Scope
This page provides an overview of the CI/CD pipelines, verification scripts, and testing strategies implemented in `ds-harness-remote`. The repository utilizes GitHub Actions for continuous integration, automated plugin bundling checks, container image builds, and release workflows. 

For deep technical details, see the child pages:
- [CI/CD Pipelines and Release Process](#9.1)
- [Build and Verification Scripts](#9.2)
- [Testing Strategy](#9.3)

---

## CI/CD Pipelines and Overview
Continuous integration and release workflows are defined under `.github/workflows/`. The main CI workflow ([.github/workflows/ci.yml:1-306]()) manages dependency caching via `pnpm`, workspace builds, static type checks (`pnpm -r check`), and test suites (`pnpm -r test`). The release pipeline ([.github/workflows/release.yml:1-263]()) enforces version synchronization across the monorepo packages before publishing artifacts to npm, GitHub Packages, and GitHub Releases.

```mermaid
graph TD
    A[Push / PR] --> B[ci.yml: changes & quality]
    B --> C[pnpm install --frozen-lockfile]
    C --> D[pnpm --filter './packages/**' -r build]
    D --> E[Verify Plugin Bundles & scripts]
    E --> F[pnpm -r test]
    
    G[Tag v* Push] --> H[release.yml: Validate version tag]
    H --> I[Build Workspace & Package Assets]
    I --> J[Publish to npm & GitHub Packages]
    I --> K[Attach Android APK & Browser Extension]

    style A fill:none,stroke:#333,stroke-width:2px
    style G fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.1: CI/CD High-Level Pipeline Flow*

Sources:
- `.github/workflows/ci.yml:1-110`
- `.github/workflows/release.yml:1-90`

---

## Build and Verification Scripts
The `scripts/` directory contains automation utilities used locally and within CI pipelines to guarantee bundle integrity and host fallback closures. Key scripts verify packed WebRTC modules, check generated plugin distributions, and handle installation.

```mermaid
graph LR
    A[scripts/] --> B[verify-dsh-plugin.mjs]
    A --> C[verify-packed-webrtc.mjs]
    A --> D[install.sh]
    
    B --> E[Check Plugin Bundle Match]
    C --> D2[Verify Host WebRTC Fallback]

    style A fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.2: Verification Script Components*

For details on script execution, bundle targets, and Android renderer builds, see [Build and Verification Scripts](#9.2).

Sources:
- [.github/workflows/ci.yml:90-109`]()

---

## Testing Strategy
The testing architecture spans multiple packages, employing `Vitest` for unit and integration verification. Test suites cover protocol frame parsing, Noise IK cryptographic exchanges, WebRTC data channel behaviors, and Android state management.

```mermaid
graph TD
    A[pnpm -r test] --> B[packages/protocol/tests]
    A --> C[packages/crypto/tests]
    A --> D[packages/webrtc/tests]
    A --> E[packages/plugin/tests]
    A --> F[apps/android/tests]
    
    style A fill:none,stroke:#333,stroke-width:2px
```
*Figure 9.3: Vitest Workspace Testing Layout*

For details on conformance fixtures, test suites, and mock host smoke tests, see [Testing Strategy](#9.3).

Sources:
- [.github/workflows/ci.yml:94-95`]()
- [.github/workflows/release.yml:76-77`]()

---

