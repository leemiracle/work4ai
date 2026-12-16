<!-- source: DeepWiki mcp.deepwiki.com · repo holaboss-ai/holaOS · page 5 Build, Packaging & Release · fetched 2026-11-16 -->

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/publish-linux-runtime.yml](.github/workflows/publish-linux-runtime.yml)
- [apps/desktop/README.md](apps/desktop/README.md)
- [runtime/deploy/build_runtime_root.mjs](runtime/deploy/build_runtime_root.mjs)
- [runtime/deploy/package_runtime_node_bundle.test.mjs](runtime/deploy/package_runtime_node_bundle.test.mjs)
- [runtime/deploy/package_windows_runtime.mjs](runtime/deploy/package_windows_runtime.mjs)
- [runtime/deploy/private-linux-runtime-release-workflow.test.mjs](runtime/deploy/private-linux-runtime-release-workflow.test.mjs)

</details>



This page provides a high-level overview of the holaOS multi-platform build and release pipeline. The system is designed to produce two primary artifacts: a portable **Runtime Bundle** (containing the API server, Node.js, and Python environments) and a packaged **Electron Desktop Application** that embeds this runtime.

The pipeline is automated via GitHub Actions, handling everything from type-checking and unit testing to macOS notarization and Windows code-signing.

### Pipeline Overview

The release process follows a specific dependency graph:
1.  **Core Validation**: CI jobs verify the SDKs (`@holaboss/bridge`, `@holaboss/app-sdk`) and Runtime components.
2.  **Runtime Assembly**: Platform-specific bundles are created for Linux, macOS, and Windows.
3.  **Desktop Staging**: The Electron build process pulls the appropriate runtime bundle.
4.  **Packaging & Signing**: `electron-builder` packages the app, applying OS-specific signatures.
5.  **Distribution**: Artifacts are uploaded to GitHub Releases, and update manifests are generated.

#### System Flow: From Source to Release

The following diagram illustrates how the CI system interacts with the build scripts and configuration files to produce a release.

```mermaid
graph TD
    subgraph "CI Workflow [.github/workflows/ci.yml]"
        A["desktop-typecheck"] --> B["runtime-tests"]
        B --> C["ensure-release"]
        C --> D["publish-linux-runtime"]
        C --> E["release-macos-desktop"]
    end

    subgraph "Build Entity Space"
        D --> F["package_linux_runtime.sh"]
        E --> G["package_macos_runtime.sh"]
        G --> H["build_runtime_root.mjs"]
        H --> I["electron-builder.config.cjs"]
    end

    subgraph "Release Assets"
        F --> J["holaboss-runtime-linux-x64.tar.gz"]
        I --> K["holaOS.dmg / holaOS.exe"]
        I --> L["latest.yml / beta.yml"]
    end
```
**Sources:** [.github/workflows/ci.yml:47-165](), [.github/workflows/publish-linux-runtime.yml:135-145](), [runtime/deploy/build_runtime_root.mjs:1-20]()

---

### Runtime Bundle Packaging
The runtime is the engine of holaOS. It is packaged as a self-contained bundle to ensure that the Desktop application does not depend on the user's local Node.js or Python installations.

*   **Assembly**: The `build_runtime_root.mjs` script assembles `api-server`, `state-store`, and `harness-host` into a single directory structure [runtime/deploy/build_runtime_root.mjs:156-180]().
*   **Toolchains**: Platform scripts (e.g., `package_linux_runtime.sh`, `package_windows_runtime.mjs`) embed a managed Node.js runtime and a portable Python distribution via `stage_python_runtime.mjs` [runtime/deploy/package_linux_runtime.sh:116-122](), [runtime/deploy/package_windows_runtime.mjs:71-77]().
*   **Launchers**: On Windows, native launchers are generated using `buildWindowsRuntimeLauncherSource` to bootstrap the environment [runtime/deploy/package_windows_runtime.mjs:128-140]().
*   **Metadata**: Every bundle contains a `package-metadata.json` file defining the `toolchain_id` and versions of bundled runtimes [runtime/deploy/package_linux_runtime.sh:146-159](), [runtime/deploy/package_windows_runtime.mjs:240-250]().

For details, see [Runtime Bundle Packaging](#5.1).

**Sources:** [runtime/deploy/build_runtime_root.mjs:156-180](), [runtime/deploy/package_linux_runtime.sh:146-159](), [runtime/deploy/package_windows_runtime.mjs:128-140](), [apps/desktop/README.md:65-67]()

---

### Electron Build & Distribution
The Desktop application is built using Electron and React. The build process is orchestrated by `electron-builder`, which handles the embedding of the runtime bundle into the application's resources.

*   **Staging**: The `prepare:runtime` scripts fetch the correct runtime (via `HOLABOSS_RUNTIME_DIR`, `HOLABOSS_RUNTIME_TARBALL`, or local fallback) before packaging [apps/desktop/README.md:80-92]().
*   **Windows Packaging**: On Windows, the process involves staging native command launchers for Node and NPM within the bundle [runtime/deploy/package_windows_runtime.mjs:191-217]().
*   **Release Channels**: The system supports `latest` and `beta` channels. Releases on the `beta` channel must be marked as `prerelease` in the CI metadata [runtime/deploy/private-linux-runtime-release-workflow.test.mjs:26-27]().

For details, see [Electron Build & Distribution](#5.2).

**Sources:** [apps/desktop/README.md:108-113](), [runtime/deploy/package_windows_runtime.mjs:191-217](), [runtime/deploy/private-linux-runtime-release-workflow.test.mjs:26-27]()

---

### CI/CD Pipeline
The automation heart of holaOS is the GitHub Actions `ci.yml` workflow. It manages the lifecycle from pull request validation to the final production release.

| Job Name | Responsibility |
| :--- | :--- |
| `desktop-typecheck` | Validates TypeScript integrity of the Electron app [ci.yml:48-71](). |
| `runtime-tests` | Runs suites for `state-store` and `harness-host` [ci.yml:73-104](). |
| `sdk-app-sdk` | Builds and tests the `@holaboss/app-sdk` library [ci.yml:105-133](). |
| `runtime-api-server` | Performs type-checking and tests for the API server [ci.yml:134-165](). |
| `ensure-release` | Validates release tags (format: `holaOS-YYYY.MDD.R`) and computes metadata [ci.yml:166-218](). |
| `publish-linux-runtime` | Builds and uploads Linux x64 runtime bundles to GitHub [publish-linux-runtime.yml:63-181](). |

For details, see [CI/CD Pipeline](#5.3).

**Sources:** [.github/workflows/ci.yml:1-218](), [.github/workflows/publish-linux-runtime.yml:1-181]()

### Release Versioning Logic
Versions are validated against a strict temporal schema: `holaOS-YYYY.MDD.R`.

```mermaid
graph LR
    subgraph "CI Metadata Validation [.github/workflows/ci.yml]"
        Input["inputs.release_tag"] --> Regex["grep -Eq '^holaOS-[0-9]+\.[0-9]+\.[0-9]+$'"]
        Regex --> Success["release_version"]
        Success --> ChannelCheck["release_channel == 'beta' ? prerelease : latest"]
    end
```
**Sources:** [.github/workflows/ci.yml:187-210](), [.github/workflows/publish-linux-runtime.yml:78-102]()

---

