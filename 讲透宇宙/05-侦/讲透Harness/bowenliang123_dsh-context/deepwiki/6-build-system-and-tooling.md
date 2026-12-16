<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 6 Build System and Tooling · fetched 2026-11-13 -->

# Build System and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [cordis.patch.yml](cordis.patch.yml)
- [docs/social-preview/generate.ts](docs/social-preview/generate.ts)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/install-hooks.sh](scripts/install-hooks.sh)
- [tsconfig.json](tsconfig.json)
- [tsdown.config.ts](tsdown.config.ts)

</details>



The `dsh-context` plugin utilizes a sophisticated build pipeline designed to produce two distinct artifacts from a single TypeScript codebase: a **Host bundle** for the Node.js Cordis environment and a **Client bundle** for the browser environment. The system leverages `tsdown` for bundling, `lightningcss` for CSS processing, and a custom virtual channel system to handle UI styling and platform externals.

### Build Architecture Overview

The build process is orchestrated through `tsdown.config.ts`, which defines how source files in `src/` are transformed into the `lib/` distribution directory [package.json:15-28](). The project is managed as a standalone `pnpm` workspace to ensure dependency isolation and reproducible builds [pnpm-workspace.yaml:1-5]().

#### System Entity Mapping

The following diagram bridges the high-level build concepts to their specific implementation entities in the codebase.

**Build Entity Map**
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Build Command"]
        HC["Host Configuration"]
        CC["Client Configuration"]
        CP["CSS Pipeline"]
        DV["Define Variables"]
    end

    subgraph "Code Entity Space"
        B --> B_CMD["'pnpm run build'"]
        B_CMD --> TSD["tsdown"]
        TSD --> TCFG["tsdown.config.ts"]
        
        TCFG --> HC_CODE["productionPatterns / isProductionDependency"]
        TCFG --> CC_CODE["PLATFORM_MODULES / INLINE_SAFE"]
        TCFG --> CP_CODE["cssChannels / styleInjectionModule"]
        TCFG --> DV_CODE["__DSH_CTX_VERSION__"]
    end
    
    B_CMD -- "Defined in" --> PKG["package.json"]
    TCFG -- "Uses" --> LC["lightningcss"]
```
Sources: [package.json:34](), [tsdown.config.ts:6-51](), [tsdown.config.ts:88-143]().

### Bundle Configuration

The plugin is split into two halves with different bundling requirements:

*   **Host Half (ESM):** Built as a standard ECMAScript Module. It treats `dependencies` and `peerDependencies` (like `@deepseek-ai/cordis`) as externals to be resolved at runtime by the host environment [tsdown.config.ts:42-50]().
*   **Client Half (CJS/IIFE):** Built for the browser. It must inline most dependencies but strictly exclude `PLATFORM_MODULES` such as `react` and `@deepseek-ai/dsh-client-ui-primitives`, which are provided by the DSH shell [tsdown.config.ts:18-23]().

A custom **Purity Gate** ensures that only safe, type-only, or specifically allowed `@deepseek-ai/*` packages are inlined into the client bundle to prevent runtime collisions [tsdown.config.ts:25-31]().

For details, see [Bundle Configuration](#6.1).

### CSS Pipeline and Tooling

Styling is handled via a custom CSS injection pipeline within `tsdown`. It supports three virtual channels:
1.  **Standard CSS:** Injected into the document head with a `data-plugin` attribute for tracking [tsdown.config.ts:131-143]().
2.  **CSS Modules:** Processes `.module.css` files, generating hashed class names to prevent global namespace pollution [tsdown.config.ts:90-114]().
3.  **Inline CSS:** Allows importing CSS content as raw strings for specific UI components [tsdown.config.ts:115-129]().

All CSS is minified using `lightningcss` [tsdown.config.ts:5]().

Sources: [tsdown.config.ts:54-61](), [tsdown.config.ts:88-143]().

### CI/CD and Release Process

The project includes scripts for development and automated releases:
*   **Development:** `watch.sh` for live rebuilding and `register.sh` for local plugin registration [package.json:37-38]().
*   **Quality Assurance:** `oxlint` for linting and `vitest` for comprehensive testing [package.json:35-41]().
*   **Release:** A `publish.sh` script manages the versioning and NPM publishing flow [package.json:42]().

**Workflow Execution Path**
```mermaid
graph LR
    subgraph "Local Development"
        IH["install-hooks.sh"] --> PC["pre-commit hook"]
        PC --> TC["typecheck"]
    end

    subgraph "Release Pipeline"
        PS["publish.sh"] --> BLD["pnpm run build"]
        BLD --> PUB["npm publish"]
    end

    subgraph "Documentation"
        SP["social-preview/generate.ts"] --> PNG["social-preview.png"]
    end
```
Sources: [package.json:42-44](), [scripts/install-hooks.sh:11-14](), [docs/social-preview/generate.ts:1-5]().

For details, see [CI/CD and Release Process](#6.2).

### Workspace and Dependencies

The project uses `pnpm` with a strict `pnpm-lock.yaml` to manage a complex tree of DeepSeek-specific peer dependencies [pnpm-lock.yaml:1-32](). The `pnpm-workspace.yaml` ensures that the project remains isolated and specifically allows `esbuild` post-install scripts for the bundling engine [pnpm-workspace.yaml:6-8]().

Sources: [pnpm-lock.yaml:1-32](), [pnpm-workspace.yaml:1-22]().

---

