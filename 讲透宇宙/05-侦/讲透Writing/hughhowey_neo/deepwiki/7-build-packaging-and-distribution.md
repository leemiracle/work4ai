<!-- source: DeepWiki mcp.deepwiki.com · repo hughhowey/neo · page 7 Build, Packaging, and Distribution · fetched 2026-11-12 -->

# Build, Packaging, and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/build.yml
- package-lock.json
- package.json

</details>



NEO is a cross-platform Electron application designed for high-performance writing. To ensure a seamless experience for authors, the project utilizes a robust build and distribution pipeline that targets macOS, Windows, and Linux. The process is managed through `electron-builder` for local packaging and GitHub Actions for automated CI/CD, signing, and notarization.

### Build Architecture Overview

The build system transforms the source code (primarily `main.js`, `preload.js`, and `app.js`) into platform-specific installers. The configuration is centralized in `package.json`, defining how the application is identified, signed, and updated.

#### Key Distribution Components
*   **Auto-Updates**: Integrated via `electron-updater` [package.json:88](), utilizing GitHub as the release provider [package.json:17-21]().
*   **Multi-Arch Support**: macOS builds target both `arm64` (Apple Silicon) and `x64` (Intel) [package.json:27-30]().
*   **Installation Experience**: Windows uses a "OneClick" NSIS installer that preserves user data on uninstallation [package.json:75-78]().

Title: Build and Distribution Flow
```mermaid
graph TD
    subgraph "Source"
        Code["Source Code (JS/HTML/CSS)"]
        Pkg["package.json"]
    end

    subgraph "Build Engine (electron-builder)"
        Config["Build Configuration"]
        Sign["Signing & Notarization"]
    end

    subgraph "Distribution Targets"
        Mac["macOS (.dmg, .zip)"]
        Win["Windows (.exe, Portable)"]
        Lin["Linux (.AppImage)"]
    end

    Code --> Config
    Pkg --> Config
    Config --> Sign
    Sign --> Mac
    Sign --> Win
    Sign --> Lin
    
    Mac --> GH["GitHub Releases"]
    Win --> GH
    Lin --> GH
```
Sources: [package.json:14-79](), [.github/workflows/build.yml:1-117]()

---

### Packaging Configuration

The packaging logic is driven by `electron-builder`. It handles the creation of production-ready binaries, including the application metadata and system permissions.

*   **macOS**: Implements a Hardened Runtime with specific entitlements for productivity apps [package.json:40-43]().
*   **Windows**: Provides both a standard NSIS installer and a portable executable for users who prefer not to install software [package.json:46-60]().
*   **Linux**: Distributed as an `AppImage` to ensure compatibility across various distributions [package.json:62-70]().

For a deep dive into the specific build settings, provider configurations, and platform-specific metadata, see **[electron-builder Configuration (#7.1)](#)**.

Sources: [package.json:1-93]()

---

### CI/CD Pipeline

NEO uses GitHub Actions to automate the build process whenever a new version tag (e.g., `v0.4.3`) is pushed to the repository [.github/workflows/build.yml:7-9](). The pipeline ensures that every release is tested and correctly signed for its respective platform.

#### Pipeline Stages
1.  **Parallel Compilation**: Three separate jobs run for Windows, macOS, and Linux to speed up delivery [.github/workflows/build.yml:15-117]().
2.  **Automated Smoke Testing**: The Windows pipeline includes a unique "Smoke Test" that launches the built `.exe` and verifies that the `library.json` file is successfully created in the user's Documents folder [.github/workflows/build.yml:26-39]().
3.  **Notarization**: macOS builds are signed and notarized using Apple's notary service to bypass Gatekeeper warnings [.github/workflows/build.yml:67-74]().
4.  **Release Gating**: Successful builds are automatically attached to a "Draft" release on GitHub, allowing for final manual verification before public distribution [.github/workflows/build.yml:48-57]().

For details on the workflow triggers, environment secrets, and the automated verification steps, see **[CI/CD Pipeline (GitHub Actions) (#7.2)](#)**.

Title: CI/CD Pipeline to Code Entities
```mermaid
graph LR
    subgraph "GitHub Actions (.github/workflows/build.yml)"
        Trigger["Push Tag v*"]
        WinJob["Job: windows"]
        MacJob["Job: mac"]
        Smoke["Smoke Test (pwsh)"]
    end

    subgraph "Filesystem / Artifacts"
        LibFile["library.json"]
        LatestYml["latest.yml"]
        BlockMap[".blockmap"]
    end

    Trigger --> WinJob
    Trigger --> MacJob
    WinJob --> Smoke
    Smoke -- "Verifies" --> LibFile
    WinJob -- "Generates" --> LatestYml
    WinJob -- "Generates" --> BlockMap
```
Sources: [.github/workflows/build.yml:15-117](), [package.json:17-21]()

---

