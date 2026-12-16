<!-- source: DeepWiki mcp.deepwiki.com · repo WhiteTowerAI/ohmygame · page 10 Build, Packaging & Release · fetched 2026-11-12 -->

# Build, Packaging & Release

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/release-desktop.yml
- CHANGELOG.md
- bun.lock
- docs/desktop-releases.md
- electron-builder.yml
- package.json
- scripts/check-packaged-desktop.mjs
- scripts/isolated-desktop-archive.mjs
- scripts/prepare-desktop-runtime.mjs
- src/shared/changelog.ts
- test/desktop-runtime-packaging.test.ts
- test/release-notes.test.ts

</details>



The build, packaging, and release subsystem provides the automation, compilation pipelines, desktop packaging configurations, and release workflows required to transform the `ohmygame` source code into production-ready desktop applications for macOS and Windows. This layer coordinates TypeScript compilation, Vite bundling, Node.js runtime embedding, ASAR packing, code signing, CI/CD pipeline automation via GitHub Actions, and strict changelog validation.

For detailed instructions and lower-level configuration, see the child pages:
- [Desktop Packaging & Updates](#10.1)
- [CI, Testing & Changelog](#10.2)

---

## Build & Packaging Overview

The build pipeline compiles the host/daemon processes, bundles the React renderer, embeds a minimal standalone Node.js runtime, and packages the entire application archive via `electron-builder`.

```mermaid
graph TD
    A["Bun Workspace"] --> B["build:host (TypeScript/esbuild)"]
    A --> C["build:renderer (Vite)"]
    A --> D["prepare:desktop-runtime (Node.js)"]
    B --> E["build:desktop-app"]
    C --> E
    D --> E
    E --> F["electron-builder.yml"]
    F --> G["checkPackagedDesktop (scripts/check-packaged-desktop.mjs)"]
    G --> H["Packed App / Installer (.dmg, .exe)"]
```
*Figure 1: High-level compilation and desktop packaging pipeline.*

Sources: [package.json:17-55](), [electron-builder.yml:1-88](), [scripts/check-packaged-desktop.mjs:12-97]()

---

## 10.1 Desktop Packaging & Updates

The desktop packaging layer takes the compiled distribution artifacts and bundles them into secure, self-contained desktop applications. Configuration is managed via `electron-builder.yml`, which dictates ASAR packing, file exclusions, unpacked native dependencies (such as `ffmpeg-static` and `sharp`), and extra resources like bundled plugins and skill markdown files [electron-builder.yml:1-57](). 

Runtime preparation scripts download and verify standalone Node.js binaries for target platforms (`darwin-arm64` and `win32-x64`) to ensure the background Fastify daemon functions independently of any host Node installation [scripts/prepare-desktop-runtime.mjs:8-69](). Post-pack validation scripts (`checkPackagedDesktop`) execute smoke tests against assembled application archives to verify authentication enforcement, MCP protocol handshakes, and asset integrity prior to publishing [scripts/check-packaged-desktop.mjs:12-97](). Auto-updates are driven by `electron-updater` querying a generic HTTPS update feed hosted on cloud storage [docs/desktop-releases.md:3-17]().

For deep technical details on builder settings, runtime isolation, installer scripts, and smoke check routines, see [Desktop Packaging & Updates](#10.1).

Sources: [electron-builder.yml:1-88](), [scripts/prepare-desktop-runtime.mjs:8-69](), [scripts/check-packaged-desktop.mjs:12-97](), [docs/desktop-releases.md:3-123]()

---

## 10.2 CI, Testing & Changelog

Release automation and quality assurance are governed by GitHub Actions workflow configurations, Vitest test suites, and strict changelog compliance protocols [/.github/workflows/release-desktop.yml:1-174](), [package.json:45-54](), [src/shared/changelog.ts:25-83]().

```mermaid
graph TD
    A["Push Tag v* or workflow_dispatch"] --> B["release-notes job (scripts/release-notes.mjs)"]
    B --> C["Windows Job (windows-latest)"]
    B --> D["Mac Job (macos-15)"]
    C --> E["package:win (electron-builder)"]
    D --> F["package:mac (electron-builder)"]
    E --> G["Upload Windows Artifacts"]
    F --> H["Upload macOS Artifacts"]
    G --> I["release Job (GitHub Release & R2 Sync)"]
    H --> I
```
*Figure 2: CI workflow execution graph for desktop builds and releases.*

Sources: [/.github/workflows/release-desktop.yml:1-174](), [package.json:39-40](), [src/shared/changelog.ts:25-83]()

The `release-desktop.yml` workflow enforces changelog validity before initiating platform-specific builds [/.github/workflows/release-desktop.yml:20-31](). The changelog parser (`parseChangelog`) validates release versions against semver specifications, ensures date formats are correct, and verifies that every pull request reference includes its contributing author (`by @login`) [src/shared/changelog.ts:7-101](). Unit and integration test suites run via Vitest to confirm codebase stability across core daemon APIs, publisher contracts, and node runtimes [package.json:45-54]().

For full details on workflow steps, test fixtures, patch files, and changelog verification rules, see [CI, Testing & Changelog](#10.2).

Sources: [/.github/workflows/release-desktop.yml:1-174](), [package.json:45-54](), [src/shared/changelog.ts:25-101](), [test/release-notes.test.ts:50-176]()

---

