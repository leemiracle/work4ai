<!-- source: DeepWiki mcp.deepwiki.com · repo dataelement/dsh-desktop · page 6 Build, Packaging, and Release · fetched 2026-11-13 -->

# Build, Packaging, and Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [package.json](package.json)
- [scripts/prepare-macos-signing-keychain.mjs](scripts/prepare-macos-signing-keychain.mjs)
- [test/release.test.ts](test/release.test.ts)

</details>



The DSH Desktop build pipeline transforms the TypeScript source code and patched upstream dependencies into signed, notarized, and auto-updatable installers for macOS (Intel/Silicon) and Windows (x64). The process integrates `electron-vite` for compilation, `electron-builder` for packaging, and GitHub Actions for secure CI/CD distribution.

### Build Pipeline Overview

The build process follows a structured sequence from local development to production-ready artifacts. It ensures that branding assets are correctly injected, security policies are applied, and platform-specific requirements (like macOS Notarization) are met before release.

#### Build Workflow
1.  **Post-install**: `patch-package` applies custom modifications to `@deepseek-ai/dsh` packages, and `install-brand-assets.mjs` sets up the visual identity [package.json:26-26]().
2.  **Compilation**: `electron-vite build` compiles the Main, Preload, and Renderer source into the `out/` directory [package.json:28-28]().
3.  **Packaging**: `electron-builder` bundles the compiled code, `node_modules`, and `extraResources` (like `splash.html` and `harness-node-entry.mjs`) into platform-specific formats [package.json:78-117]().
4.  **Verification**: The `verify-target.mjs` script ensures the build environment matches the intended target architecture [package.json:38-40]().

### CI/CD Release Pipeline
The production release is managed via the `.github/workflows/release.yml` workflow. This pipeline handles the complexity of cross-platform signing and metadata generation.

*   **Multi-Platform Jobs**: Separate jobs run for `macos-apple-silicon` (on `macos-15`), `macos-intel` (on `macos-15-intel`), and `windows-x64` (on `windows-latest`) [.github/workflows/release.yml:25-180]().
*   **macOS Security**: Uses `prepare-macos-signing-keychain.mjs` to dynamically create a temporary keychain for signing [.github/workflows/release.yml:75-75](). It also performs `notarytool` submission and `stapler` validation [.github/workflows/release.yml:97-103]().
*   **Metadata Merging**: Since macOS builds happen on separate runners, `merge-mac-update-metadata.mjs` combines the `latest-mac.yml` files to ensure auto-updates work for both architectures [.github/workflows/release.yml:257-257]().

For details, see [CI/CD Release Pipeline](#6.1).

### Packaging Configuration and Artifacts
Packaging is configured in `package.json` under the `build` key, with a separate `electron-builder.dev.cjs` for development-specific builds.

*   **Artifact Naming**: Production installers follow the pattern `dsh-desktop-${os}-${arch}.${ext}` [package.json:124-124]().
*   **Update System**: `electron-updater` is used for delta updates via `.blockmap` files [package.json:63-63](), targeting a generic provider at `dshdesktop.com` [package.json:121-121]().
*   **Development Channel**: A dedicated `io.dsh.desktop.dev` AppID allows side-by-side installation of development builds without interfering with production user data [test/release.test.ts:159-166]().

For details, see [Packaging Configuration and Artifacts](#6.2).

### System Component Mapping

The following diagram maps the logical build phases to the specific scripts and tools responsible for execution.

**Build Phase to Script Mapping**
```mermaid
graph TD
    subgraph "Preparation"
        A["npm install"] --> B["patch-package"]
        B --> C["install-brand-assets.mjs"]
    end

    subgraph "Compilation"
        C --> D["electron-vite build"]
        D --> E["/out directory"]
    end

    subgraph "Packaging (electron-builder)"
        E --> F["verify-target.mjs"]
        F --> G["electron-builder --mac/--win"]
        H["extraResources"] -.-> G
    end

    subgraph "Release (GitHub Actions)"
        G --> I["prepare-macos-signing-keychain.mjs"]
        I --> J["notarytool / stapler"]
        J --> K["merge-mac-update-metadata.mjs"]
        K --> L["Tencent COS Upload"]
    end

    style A stroke-dasharray: 5 5
    style L stroke-dasharray: 5 5
```
Sources: [package.json:26-40](), [.github/workflows/release.yml:75-257](), [test/release.test.ts:58-76]()

### Release Contract and Integrity
The project maintains a strict release contract verified by `test/release.test.ts`. This ensures that versions are aligned across `package.json` and `package-lock.json` [test/release.test.ts:14-24](), and that all required `@deepseek-ai` peer packages are included in the production bundle [test/release.test.ts:26-43]().

**Artifact and Resource Integrity**
| Artifact / Resource | Code Reference | Purpose |
| :--- | :--- | :--- |
| `dsh-desktop.patch.yml` | [package.json:110-112]() | Runtime patch configuration for Harness. |
| `harness-node-entry.mjs` | [package.json:106-108]() | Entry point for the Harness child process. |
| `splash.html` | [package.json:114-116]() | Native HTML splash screen shown during boot. |
| `latest.yml` | [test/release.test.ts:119-119]() | Update metadata for Windows. |
| `latest-mac.yml` | [test/release.test.ts:118-118]() | Merged update metadata for macOS (Universal). |

**Release Integrity Mapping**
```mermaid
graph LR
    subgraph "Integrity Checks (release.test.ts)"
        T1["keeps_package_and_lockfile_aligned"]
        T2["uses_stable_platform_specific_artifact_names"]
        T3["declares_required_DSH_peer_packages"]
    end

    subgraph "Code Entities"
        E1["package.json"]
        E2["package-lock.json"]
        E3["release.yml"]
    end

    T1 --> E1
    T1 --> E2
    T2 --> E1
    T3 --> E2
    T2 --> E3
```
Sources: [test/release.test.ts:14-76](), [.github/workflows/release.yml:1-20]()

---

