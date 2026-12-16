<!-- source: DeepWiki mcp.deepwiki.com · repo dsh-market/dsh-market · page 9 Build & Project Tooling · fetched 2026-11-13 -->

# Build & Project Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cordis.patch.yml](cordis.patch.yml)
- [data/registry-snapshot.json](data/registry-snapshot.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/normalize-client-banner.mjs](scripts/normalize-client-banner.mjs)
- [scripts/validate-registry.mjs](scripts/validate-registry.mjs)
- [src/client/globals.d.ts](src/client/globals.d.ts)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `dsh-market` project utilizes a specialized build pipeline to satisfy the requirements of the DeepSeek Harness (DSH) ecosystem. This includes a dual-target compilation strategy (Node.js host and Browser client), post-processing to ensure deterministic artifact generation, and rigorous registry validation.

## Build Pipeline Overview

The project is split into two primary build targets defined in `package.json`:
1.  **Host (Server):** Compiled via `tsc` for the Node.js runtime.
2.  **Client (Browser):** Bundled via `tsdown` into a DSH-compatible module loader format.

### Build Orchestration

The build process is managed via npm scripts that coordinate compilation, bundling, and normalization.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `build` | `tsc -p tsconfig.json && npm run build:client` | Full project build. [package.json:25-25]() |
| `build:client` | `tsdown && node scripts/normalize-client-banner.mjs` | Client bundling and header normalization. [package.json:26-26]() |
| `typecheck` | `tsc -p tsconfig.json --noEmit ...` | Validates types across host, client, and tests. [package.json:24-24]() |
| `prepack` | `npm run build && node scripts/preflight.mjs` | Ensures artifacts are ready for npm publishing. [package.json:30-30]() |

**Sources:** [package.json:23-35](), [tsconfig.json:1-29]()

---

## Client Bundling (tsdown)

The client bundle (`client/client.js`) is generated using `tsdown`. It must adhere to the DSH `__ModuleLoader__` contract, which requires the file to be wrapped in a closure factory.

### DSH Module Loader Integration
The `tsdown.config.ts` file configures the `outputOptions` to wrap the bundle in the required DSH loader syntax:
*   **Banner:** `window.__ModuleLoader__.load({ id: "dshmarket", factory: (require) => {` [tsdown.config.ts:103-103]()
*   **Footer:** `return module.exports; } });` [tsdown.config.ts:104-104]()

### CSS Modules & Inlining
The project uses a custom `dsh-css-modules-inline` plugin within `tsdown` to handle `.module.css` files:
1.  **Transformation:** Uses `lightningcss` to compile CSS modules into hashed class maps. [tsdown.config.ts:74-83]()
2.  **Inlining:** The resulting CSS text is embedded directly into the JavaScript bundle. [tsdown.config.ts:88-88]()
3.  **Injection:** At runtime, the bundle creates a `<style data-plugin="dshmarket">` tag in the document head. [tsdown.config.ts:90-96]()

### External Dependencies
To minimize bundle size and ensure compatibility, DSH platform primitives are treated as externals and resolved via the DSH loader's `require` at runtime:
*   `react`
*   `react/jsx-runtime`
*   `@deepseek-ai/dsh-client-ui-primitives`

**Sources:** [tsdown.config.ts:14-107](), [src/client/globals.d.ts:3-6]()

---

## Post-Processing (normalize-client-banner.mjs)

Because the `client/client.js` file is a committed and published artifact, it must be byte-identical regardless of the build environment. The `normalize-client-banner.mjs` script performs two critical tasks:

1.  **Header Flattening:** `tsdown` (via Rolldown) may pretty-print the banner into multiple lines. This script collapses the first three lines into a single line to satisfy DSH loader sniffing while maintaining sourcemap line alignment by leaving blank lines. [scripts/normalize-client-banner.mjs:28-44]()
2.  **Path Anonymization:** `tsdown` sometimes includes absolute filesystem paths in CSS virtual chunk IDs (e.g., `/Users/dev/dsh-market/...`). The script rewrites these to stable, repo-relative paths (`dsh-css:src/client/...`) to prevent CI diff churn and path leaking. [scripts/normalize-client-banner.mjs:46-63]()

**Sources:** [scripts/normalize-client-banner.mjs:1-66]()

---

## Registry Tooling

The plugin market relies on a curated registry. Tooling is provided to ingest and validate this data.

### Snapshot Ingestion
The `snapshot` script fetches the latest plugin catalog from the official source and saves it to `data/registry-snapshot.json`. This serves as a local fallback if the remote registry is unreachable.
*   **Command:** `curl -sf https://awesome-dsh-plugin.com/plugins.json -o data/registry-snapshot.json` [package.json:33-33]()

### Registry Validation (validate-registry.mjs)
The `validate-registry.mjs` script acts as a gatekeeper for the `registry-snapshot.json` data. It performs offline validation of 12 critical error types (`E1` through `E12`):

| Error Code | Validation Rule |
| :--- | :--- |
| **E2** | Description must contain both "en" and "zh" keys. [scripts/validate-registry.mjs:84-91]() |
| **E5** | URL must be a valid GitHub repository or tree subpath. [scripts/validate-registry.mjs:105-111]() |
| **E10** | The `install` command must match the entry's NPM or GitHub identity. [scripts/validate-registry.mjs:137-151]() |
| **E11** | No duplicate install identities (prevents ambiguous entries). [scripts/validate-registry.mjs:172-172]() |
| **E12** | Screenshots must be hosted on approved GitHub domains to prevent tracking pixels. [scripts/validate-registry.mjs:153-170]() |

**Sources:** [scripts/validate-registry.mjs:1-173](), [data/registry-snapshot.json:1-191]()

---

## Build Data Flow

The following diagram illustrates how source files are transformed into the final DSH-compatible distribution.

### Build Artifact Generation
```mermaid
graph TD
    subgraph "Source Space"
        SRC_HOST["src/index.ts (Host)"]
        SRC_CLIENT["src/client/index.ts (Client)"]
        SRC_CSS["src/client/*.module.css"]
        REG_DATA["data/registry-snapshot.json"]
    end

    subgraph "Tooling Space"
        TSC["tsc (Host Compiler)"]
        TSDOWN["tsdown (Client Bundler)"]
        NORM["normalize-client-banner.mjs"]
        VALID["validate-registry.mjs"]
    end

    subgraph "Code Entity Space (Artifacts)"
        LIB_INDEX["lib/index.js (CommonJS)"]
        CLIENT_BUNDLE["client/client.js (DSH Module)"]
        PATCH_YML["cordis.patch.yml"]
    end

    SRC_HOST --> TSC
    TSC --> LIB_INDEX
    
    SRC_CLIENT --> TSDOWN
    SRC_CSS --> TSDOWN
    TSDOWN --> CLIENT_BUNDLE
    CLIENT_BUNDLE --> NORM
    
    REG_DATA --> VALID
    
    subgraph "DSH Integration"
        PATCH_YML -- "Defines ID: dsh-market" --> DSH_CORE["DSH Layer Stack"]
        CLIENT_BUNDLE -- "window.__ModuleLoader__.load" --> DSH_LOADER["DSH Browser Runtime"]
    end
```
**Sources:** [package.json:23-35](), [tsdown.config.ts:36-43](), [cordis.patch.yml:1-4]()

### Registry Validation Logic
This diagram associates registry validation rules with the code entities that enforce them.

```mermaid
graph LR
    subgraph "Natural Language Rules"
        R1["Bilingual Support"]
        R2["Security Image Hosting"]
        R3["Install Identity"]
    end

    subgraph "Code Entity Space (validate-registry.mjs)"
        E2["fail(errors, p, 'E2', ...)"]
        E12["SHOT_HOSTS = new Set([...])"]
        E10["INSTALL_RE = /^dsh plugin .../"]
        E11["identSeen = new Map()"]
    end

    R1 --> E2
    R2 --> E12
    R3 --> E10
    R3 --> E11
```
**Sources:** [scripts/validate-registry.mjs:32-173]()

---

