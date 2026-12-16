<!-- source: DeepWiki mcp.deepwiki.com · repo anywhere-labs/dsh-desktop · page 8 Build Infrastructure & Patches · fetched 2026-11-19 -->

# Build Infrastructure & Patches

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.md)
- [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md](.agents/notes/implemented/architecture/2026-08-16-desktop-logging.zh.md)
- [dsh-community-market/package.json](dsh-community-market/package.json)
- [dsh-community-market/scripts/verify-client-loader.mjs](dsh-community-market/scripts/verify-client-loader.mjs)
- [dsh-plugin-desktop/package.json](dsh-plugin-desktop/package.json)
- [dsh-plugin-desktop/scripts/package-dir.mjs](dsh-plugin-desktop/scripts/package-dir.mjs)
- [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts](dsh-plugin-desktop/scripts/verify-packaged-runtime.ts)
- [dsh-plugin-desktop/tests/package.spec.ts](dsh-plugin-desktop/tests/package.spec.ts)
- [dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts](dsh-plugin-desktop/tests/verify-packaged-runtime.spec.ts)
- [dsh-plugin-desktop/tsdown.config.ts](dsh-plugin-desktop/tsdown.config.ts)
- [patches/app-builder-lib@26.15.7.patch](patches/app-builder-lib@26.15.7.patch)
- [patches/dsh-app-boot@0.1.1-rc.2.patch](patches/dsh-app-boot@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch](patches/dsh-client-ui-directory-picker-browse@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch](patches/dsh-client-ui-settings-models@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch](patches/dsh-client-ui-trajectory@0.1.1-rc.2.patch)
- [patches/dsh-client-ui-workspace@0.1.1-rc.2.patch](patches/dsh-client-ui-workspace@0.1.1-rc.2.patch)
- [patches/dsh-llm-deepseek@0.1.1-rc.2.patch](patches/dsh-llm-deepseek@0.1.1-rc.2.patch)
- [scripts/bilingual-docs.mjs](scripts/bilingual-docs.mjs)
- [scripts/bilingual-docs.test.mjs](scripts/bilingual-docs.test.mjs)
- [scripts/market-dependency-direction.mjs](scripts/market-dependency-direction.mjs)
- [scripts/market-dependency-direction.test.mjs](scripts/market-dependency-direction.test.mjs)
- [scripts/verify-bilingual-docs.mjs](scripts/verify-bilingual-docs.mjs)
- [scripts/verify-layout.mjs](scripts/verify-layout.mjs)
- [scripts/verify-market-dependency-direction.mjs](scripts/verify-market-dependency-direction.mjs)
- [yarn.lock](yarn.lock)

</details>



This page provides a high-level overview of the build pipeline and the patching strategy used to maintain compatibility between the DSH Desktop shell and the upstream DeepSeek Harness (DSH) core. The infrastructure is designed to handle multi-entrypoint builds for Electron, native UI bundling, and strict enforcement of repository layout invariants.

## Build Pipeline Overview

The project utilizes a hybrid build system centered around `tsdown` for Node.js logic and `vite` for native UI surfaces. The `dsh-plugin-desktop` workspace serves as the primary build target, generating artifacts for the Electron main process, preloads, and various CLI shims.

### Build Toolchain
*   **tsdown**: Used for the majority of the backend logic, including the main process, profile management, and diagnostics workers. It is configured with multiple entrypoints in `dsh-plugin-desktop/tsdown.config.ts` [dsh-plugin-desktop/tsdown.config.ts:5-106]().
*   **Vite**: Specifically handles the compilation of native UI components (like the recovery and profile creation windows) using `vite.native-ui.config.ts` [dsh-plugin-desktop/package.json:117]().
*   **TypeScript (tsc)**: Used for generating declaration files (`.d.ts`) and performing static type checking across the workspaces [dsh-plugin-desktop/package.json:117-118]().

For details, see [tsdown Build System & Entrypoints](#8.1).

### Build Entrypoints Relationship
The following diagram illustrates how different source files are mapped to their respective build artifacts within the `lib/` directory.

**Source to Artifact Mapping**
```mermaid
graph TD
    subgraph "Source Space (src/)"
        S_Main["main.ts"]
        S_Bin["bin.ts"]
        S_Client["client/index.ts"]
        S_Diag["diagnostic-export-worker.ts"]
        S_ACL["windows-acl-runner.ts"]
    end

    subgraph "Build Artifacts (lib/)"
        A_Main["main.js (ESM)"]
        A_Bin["bin.js (ESM + Shebang)"]
        A_Client["client.js (CJS Wrapper)"]
        A_Diag["diagnostic-export-worker.js"]
        A_ACL["windows-acl-runner.js"]
    end

    S_Main -- "tsdown (node)" --> A_Main
    S_Bin -- "tsdown (banner)" --> A_Bin
    S_Client -- "tsdown (browser/cjs)" --> A_Client
    S_Diag -- "tsdown" --> A_Diag
    S_ACL -- "tsdown" --> A_ACL

    style A_Client stroke-dasharray: 5 5
```
Sources: [dsh-plugin-desktop/tsdown.config.ts:5-106]()

## Yarn Patches & Resolutions

To ensure the upstream DSH core functions correctly within a sandboxed Electron environment, several patches are applied during the `yarn install` process. These patches reside in the `patches/` directory and are managed via Yarn 4's `resolutions` block [dsh-plugin-desktop/tests/package.spec.ts:160-164]().

### Key Patched Packages
*   **app-builder-lib**: Modified to support `ManifestLongPathAware` in NSIS installers and to fix macOS keychain partition list issues during code signing [patches/app-builder-lib@26.15.7.patch:1-55]().
*   **dsh-app-boot**: Patched to handle empty patch layers gracefully during the boot sequence [dsh-plugin-desktop/tests/package.spec.ts:159-165]().
*   **dsh-web-app / dsh-client-ui-***: Various UI patches to ensure compatibility with the desktop's custom frame and presentation modes.
*   **dsh-sandbox-windows-acl**: Specific adjustments for the Windows privilege escalation runner.

For details, see [Yarn Patches & Dependency Resolutions](#8.2).

## Verification Systems

The codebase employs several "fail-loud" verification scripts to maintain repository health and consistency.

### Invariant Enforcement
| Script | Purpose |
| :--- | :--- |
| `verify-layout.mjs` | Ensures Yarn 4 is pinned, workspace members are correct, and submodules match `upstream.json` [scripts/verify-layout.mjs:21-112](). |
| `verify-packaged-runtime.ts` | Validates that all required files (e.g., `package.json`, `main.js`, `pnpm.mjs`) are present in the final `app.asar` [dsh-plugin-desktop/scripts/verify-packaged-runtime.ts:31-93](). |
| `verify-bilingual-docs.mjs` | Checks that English and Chinese documentation files remain in sync by comparing hashes recorded in `.i18n.yaml` files [.agents/notes/implemented/architecture/2026-08-16-desktop-logging.i18n.yaml:1-5](). |
| `verify-market-dependency-direction.mjs` | Enforces that `dsh-community-market` does not introduce illegal circular dependencies back into the desktop core. |

### Dependency Flow & Constraints
The following diagram shows the enforced dependency directions and the boundaries verified by `verify-layout.mjs`.

**System Dependency Constraints**
```mermaid
graph LR
    subgraph "Upstream (submodule)"
        DSH_Core["@deepseek-ai/dsh"]
    end

    subgraph "Desktop Workspace"
        DPD["dsh-plugin-desktop"]
        DCM["dsh-community-market"]
        DCF["dsh-community-fabric"]
    end

    DPD -- "pins runtime version" --> DSH_Core
    DCM -- "peerDependency" --> DPD
    DCM -- "restricted" --> DSH_Core
    
    DPD -. "verify-layout.mjs" .-> DSH_Core
    DCM -. "market-dependency-direction" .-> DPD
```
Sources: [scripts/verify-layout.mjs:106-110](), [dsh-community-market/package.json:81-113]()

---

