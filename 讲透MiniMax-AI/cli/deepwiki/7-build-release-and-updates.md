<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/cli · page 7 Build, Release, and Updates · fetched 2026-12-14 -->

# Build, Release, and Updates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ai-pr-review.yml](.github/workflows/ai-pr-review.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [build.ts](build.ts)
- [docs/cli-design.md](docs/cli-design.md)
- [src/commands/update.ts](src/commands/update.ts)
- [src/update/checker.ts](src/update/checker.ts)
- [src/update/self-update.ts](src/update/self-update.ts)
- [src/version.ts](src/version.ts)
- [test/version.test.ts](test/version.test.ts)

</details>



This section describes the lifecycle of the `mmx-cli` codebase, from local compilation and bundling to automated GitHub releases and the self-update mechanism. The project leverages **Bun** as its primary toolkit for building and testing, while maintaining compatibility with **Node.js** for distribution via npm and standalone binaries.

### Build and Release Overview

The build process transforms TypeScript source files into a single, minified, and executable JavaScript file. This artifact is then distributed via two main channels:
1.  **npm**: A standard Node.js package (`mmx-cli`) containing the bundled script [package.json:2-13]().
2.  **GitHub Releases**: Triggered by version tags, providing automated release notes, npm publishing, and standalone binaries for various platforms [ .github/workflows/release.yml:1-39]().

**Build & Release Pipeline**

```mermaid
graph TD
    subgraph "Local Development"
        A["src/main.ts"] -->|"bun run build"| B["build.ts"]
    end

    subgraph "Build Pipeline (build.ts)"
        B --> C["Bun.build"]
        C -->|"Bundle & Minify"| D["dist/mmx.mjs"]
        D --> E["Inject Shebang"]
        E --> F["writeFileSync"]
    end

    subgraph "CI/CD (GitHub Actions)"
        G[".github/workflows/release.yml"] -->|"Triggers on v* tags"| H["npm publish"]
        G --> I["Create GitHub Release"]
        I --> J["Upload Binaries & manifest.json"]
    end

    F --> G
```

Sources: [build.ts:1-21](), [.github/workflows/release.yml:1-39](), [package.json:24-28]()

---

## 7.1 Build Pipeline

The build pipeline is orchestrated by `build.ts`. It uses the `Bun.build` API to compile the entrypoint `src/main.ts` into a target-compatible Node.js module [build.ts:10-18](). 

Key responsibilities of the pipeline include:
*   **CLI Bundling**: Collapsing the `src/` directory into `dist/mmx.mjs` [build.ts:6-13]().
*   **SDK Generation**: Compiling `src/sdk/index.ts` into `dist/sdk.mjs` with generated type definitions via `bun-plugin-dts` [build.ts:26-33]().
*   **Version Injection**: Using the `define` property to bake the current version string into `process.env.CLI_VERSION` [build.ts:17-17]().
*   **Shebang Injection**: Prepending `#!/usr/bin/env node\n` to the top of the generated CLI file to ensure it can be executed directly as a binary [build.ts:20-21]().
*   **Minification**: Reducing the file size for faster distribution, unless the `--dev` flag is used [build.ts:8-15]().

For details, see [Build Pipeline](#7.1).

Sources: [build.ts:1-37](), [src/version.ts:1-3]()

---

## 7.2 Self-Update Mechanism

The CLI includes a robust self-update mechanism that can detect new versions and perform atomic binary swaps. This is used both for the background update checker and the explicit update command.

### Update Checker
The `checkForUpdate` function runs in the background (throttled to once every 24 hours) to query the GitHub Releases API for the latest tag [src/update/checker.ts:53-76](). If a new version is found, a notification is stored and later displayed to the user during CLI execution.

### Update Execution
The `mmx update` command handles the update flow. While it currently suggests `npm update -g` [src/commands/update.ts:11-15](), the underlying engine in `src/update/self-update.ts` supports:
*   **Platform Detection**: Identifying OS (Darwin/Linux), Architecture (x64/arm64), and C-library (glibc/musl) [src/update/self-update.ts:28-52]().
*   **Manifest Verification**: Fetching a `manifest.json` from GitHub to retrieve the expected SHA-256 checksum [src/update/self-update.ts:85-90]().
*   **Atomic Swap**: Downloading the new binary to a temporary location, verifying the checksum, and then performing an atomic `renameSync` or a backup-and-replace to update the current executable [src/update/self-update.ts:149-186]().

**Update Subsystem Architecture**

```mermaid
graph TD
    subgraph "Update Engine (self-update.ts)"
        D1["detectPlatform()"] --> R1["resolveUpdateTarget()"]
        V1["resolveVersion(channel)"] --> R1
        R1 --> M1["fetchManifest()"]
        M1 --> A1["applySelfUpdate()"]
        A1 --> S1["verifySha256()"]
        S1 --> SW["Atomic Binary Swap"]
    end

    subgraph "Background Checker (checker.ts)"
        C1["checkForUpdate()"] --> F1["fetchLatestVersion()"]
        F1 --> ST["update-state.json"]
        ST --> P1["getPendingUpdateNotification()"]
    end

    subgraph "CLI Integration"
        U1["src/commands/update.ts"]
        M2["src/main.ts"] --> C1
    end
```

For details, see [Self-Update Mechanism](#7.2).

Sources: [src/update/self-update.ts:1-186](), [src/update/checker.ts:1-77](), [src/commands/update.ts:1-17]()

---

