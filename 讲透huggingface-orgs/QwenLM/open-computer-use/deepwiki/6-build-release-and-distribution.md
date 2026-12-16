<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 6 Build, Release, and Distribution · fetched 2026-11-18 -->

# Build, Release, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [docs/CICD.md](docs/CICD.md)
- [docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md](docs/histories/2026-04/20260417-2218-fix-npm-auth-mode-selection.md)
- [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md](docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md)
- [docs/releases/RELEASE_GUIDE.md](docs/releases/RELEASE_GUIDE.md)
- [scripts/build-open-computer-use-app.sh](scripts/build-open-computer-use-app.sh)
- [scripts/npm/publish-packages.mjs](scripts/npm/publish-packages.mjs)
- [scripts/release-package.sh](scripts/release-package.sh)
- [skills/open-computer-use/SKILL.md](skills/open-computer-use/SKILL.md)

</details>



The Open Computer Use project employs a unified build and release pipeline designed to distribute a platform-neutral MCP server and CLI across macOS, Linux, and Windows. The primary distribution vehicle is the `@qwen-code/open-computer-use` npm package, which bundles native binaries for all three platforms.

### Pipeline Overview

The release process is driven by Git tags and managed via GitHub Actions. It bridges Swift (macOS), Go (Linux/Windows), and Node.js (Distribution) environments into a single cohesive artifact.

Title: Release Pipeline Flow
```mermaid
graph TD
    subgraph "Source Space"
        TAG["Git Tag (vX.Y.Z)"]
        MANIFEST["plugin.json (Version Source)"]
    end

    subgraph "Build Space (scripts/)"
        MACOS["build-open-computer-use-app.sh"]
        LINUX["build-open-computer-use-linux.sh"]
        WIN["build-open-computer-use-windows.sh"]
    end

    subgraph "Distribution Space (scripts/npm/)"
        STAGING["build-packages.mjs"]
        PUBLISH["publish-packages.mjs"]
    end

    TAG -->|Triggers| MACOS
    MANIFEST -->|Provides Version| STAGING
    MACOS --> STAGING
    LINUX --> STAGING
    WIN --> STAGING
    STAGING -->|Staged Directory| PUBLISH
    PUBLISH -->|npm publish| NPM["npmjs.org (@qwen-code)"]
```
Sources: [.github/workflows/release.yml:1-18](), [docs/releases/RELEASE_GUIDE.md:30-43](), [scripts/release-package.sh:1-17]()

### macOS Build and Code Signing
The macOS runtime is built as a universal binary (arm64/x86_64) and packaged into a `.app` bundle. Because the agent requires sensitive TCC permissions (Accessibility, Screen Recording), code signing is critical for identity stability. The pipeline supports both ad-hoc signing for local development and official `Developer ID Application` signing for distribution.

Key entities:
*   `build-open-computer-use-app.sh`: The main entry point for Swift compilation and bundle assembly.
*   `codesign_app_bundle`: A shell function that applies hardened runtime options and signatures.
*   `notarize_app_bundle`: Integrates with Apple's Notary Service to ensure Gatekeeper compatibility.

For details, see [macOS Build and Code Signing](#6.1).

Sources: [scripts/build-open-computer-use-app.sh:80-97](), [scripts/build-open-computer-use-app.sh:203-243](), [docs/CICD.md:7-10]()

### npm Distribution and Publishing
The distribution system uses a staging engine to prepare the scoped package `@qwen-code/open-computer-use`. Unlike typical JS packages, this package contains a `dist/` directory with platform-specific subdirectories for macOS (`.app`), Linux (Go binaries), and Windows (`.exe`).

The publishing logic is hardened to handle registry flakiness and authentication complexities:
*   **Trusted Publishing**: Prefers GitHub Actions OIDC over static tokens.
*   **Resilience**: Implements `publishWithRetry` with 3 attempts and pre-flight checks via `npmPackageVersionExists`.
*   **Staging**: `build-packages.mjs` organizes artifacts into the final layout before `npm pack`.

For details, see [npm Distribution and Publishing](#6.2).

Sources: [scripts/npm/publish-packages.mjs:10-15](), [scripts/npm/publish-packages.mjs:161-207](), [docs/histories/2026-04/20260422-1205-harden-npm-release-retry.md:9-16]()

### CI/CD Workflow
The project uses a GitHub Actions workflow (`release.yml`) to automate the end-to-end process. It orchestrates the environment setup (Node 24, Go 1.22, macOS keychain) and handles the secure injection of signing certificates.

Title: Release Workflow Entity Mapping
```mermaid
graph LR
    subgraph "GitHub Actions (release.yml)"
        STEP_SIGN["Prepare Signing Config"]
        STEP_BUILD["Build npm release artifacts"]
        STEP_PUB["Publish packages to npm"]
    end

    subgraph "Code Entities"
        SCRIPT_APP["build-open-computer-use-app.sh"]
        SCRIPT_PACK["build-packages.mjs"]
        SCRIPT_PUB["publish-packages.mjs"]
    end

    STEP_SIGN -->|Sets ENV| SCRIPT_APP
    STEP_BUILD -->|Calls npm:pack| SCRIPT_PACK
    STEP_PUB -->|Calls| SCRIPT_PUB
```
Sources: [.github/workflows/release.yml:25-138](), [docs/CICD.md:1-10]()

### Release Checklist and Versioning
To maintain consistency across the multi-language codebase, the `RELEASE_GUIDE.md` mandates a manual synchronization of version strings in several files before a tag is pushed.

| Component | File Path |
| :--- | :--- |
| **Plugin Manifest** | `plugins/open-computer-use/.codex-plugin/plugin.json` |
| **macOS Framework** | `packages/OpenComputerUseKit/Sources/OpenComputerUseKit/OpenComputerUseVersion.swift` |
| **Linux Runtime** | `apps/OpenComputerUseLinux/main.go` |
| **Windows Runtime** | `apps/OpenComputerUseWindows/main.go` |
| **CLI** | `scripts/computer-use-cli/main.go` |

For details, see [CI/CD Workflow](#6.3).

Sources: [docs/releases/RELEASE_GUIDE.md:46-61](), [docs/releases/RELEASE_GUIDE.md:87-106]()

---

