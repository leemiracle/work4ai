<!-- source: DeepWiki mcp.deepwiki.com · repo rivet-dev/agentos · page 13 Documentation Website · fetched 2026-11-16 -->

# Documentation Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/resume](.agents/resume)
- [.agents/setup](.agents/setup)
- [.amp/services.yaml](.amp/services.yaml)
- [.dockerignore](.dockerignore)
- [website/.dockerignore](website/.dockerignore)
- [website/Dockerfile](website/Dockerfile)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/docs.config.mjs](website/docs.config.mjs)
- [website/public/docs/docs/frameworks/rivet.md](website/public/docs/docs/frameworks/rivet.md)
- [website/public/docs/docs/quickstart.md](website/public/docs/docs/quickstart.md)
- [website/public/images/frameworks/rivet.svg](website/public/images/frameworks/rivet.svg)
- [website/src/components/marketing/registry/RegistryPageClient.tsx](website/src/components/marketing/registry/RegistryPageClient.tsx)
- [website/src/components/marketing/solutions/AgentOSPage.tsx](website/src/components/marketing/solutions/AgentOSPage.tsx)
- [website/src/content/docs/docs/agents/claude.mdx](website/src/content/docs/docs/agents/claude.mdx)
- [website/src/content/docs/docs/agents/codex.mdx](website/src/content/docs/docs/agents/codex.mdx)
- [website/src/content/docs/docs/agents/opencode.mdx](website/src/content/docs/docs/agents/opencode.mdx)
- [website/src/content/docs/docs/agents/pi.mdx](website/src/content/docs/docs/agents/pi.mdx)
- [website/src/content/docs/docs/frameworks/rivet.mdx](website/src/content/docs/docs/frameworks/rivet.mdx)
- [website/src/content/docs/docs/quickstart.mdx](website/src/content/docs/docs/quickstart.mdx)
- [website/src/data/registry.ts](website/src/data/registry.ts)
- [website/src/pages/index.astro](website/src/pages/index.astro)
- [website/src/pages/internal/marketing-scratch.astro](website/src/pages/internal/marketing-scratch.astro)
- [website/src/pages/registry/[slug].astro](website/src/pages/registry/[slug].astro)
- [website/src/styles/global.css](website/src/styles/global.css)

</details>



The AgentOS documentation website, hosted at [agentos-sdk.dev](https://agentos-sdk.dev), is a static site built using the **Astro** framework [website/astro.config.mjs:1-10](). It utilizes a specialized Rivet documentation theme (`@rivet-dev/docs-theme`) that replaces standard Starlight with a custom implementation designed for the Rivet ecosystem, providing advanced features like interactive code snippets, registry catalogs, and visual consistency [website/docs.config.mjs:1-12]().

## Architecture & Framework

The site is configured as a static multi-page application [website/astro.config.mjs:10](). It leverages several integrations to handle UI components, styling, and technical content:

| Integration | Purpose |
| :--- | :--- |
| `docsTheme(siteConfig)` | The core Rivet documentation engine providing MDX, Shiki syntax highlighting (ayu-dark), and site navigation [website/astro.config.mjs:16](), [website/src/pages/registry/[slug].astro:9-11](). |
| `@astrojs/tailwind` | Utility-first styling with `applyBaseStyles: false` to avoid conflicts with the theme's base layers [website/astro.config.mjs:17](). |
| `vite.optimizeDeps` | Forces React island dependencies (e.g., `framer-motion`, `lucide-react`, `radix-ui`) into a single optimization pass to prevent hydration failures [website/astro.config.mjs:28-90](). |

### Configuration Data Flow

The site's structure is defined in `docs.config.mjs`, which maps AgentOS-specific identity and navigation onto the `SiteConfig` required by the theme [website/docs.config.mjs:1-12]().

```mermaid
graph TD
    subgraph "Configuration Space"
        DC["docs.config.mjs"]
        AC["astro.config.mjs"]
        SR["registry.ts"]
    end

    subgraph "Build Engine"
        DT["@rivet-dev/docs-theme"]
        ASTRO["Astro Static Generator"]
    end

    subgraph "Content Sources"
        MDX["src/content/docs/**/*.mdx"]
        GEN["src/generated/registry.json"]
        EX["/examples/ (Code Snippets)"]
    end

    DC -->|siteConfig| AC
    SR -->|Registry Data| DC
    GEN -->|Auto-generated Software| SR
    AC -->|docsTheme()| DT
    DT -->|Remark/Rehype/Shiki| ASTRO
    ASTRO -->|Renders| MDX
    EX -->|Embedded via CodeSnippet| MDX
```
**Sources:** [website/astro.config.mjs:13-16](), [website/docs.config.mjs:41-74](), [website/src/data/registry.ts:90-103]()

## Software & Capability Registry

The site includes a dynamic registry at `/registry` that catalogs available agents, software packages, and filesystem plugins [website/src/data/registry.ts:1-32]().

### Data Sources
The registry is a hybrid of curated and generated data:
*   **Generated**: Agent and software entries are automatically extracted from the monorepo's `software/` catalog by `scripts/gen-registry.mjs` and stored in `src/generated/registry.json` [website/src/data/registry.ts:84-90]().
*   **Curated**: Non-package capabilities like "Host Directory" mounts, "S3" plugins, and "Custom Agent" guides are manually defined in `src/data/registry.ts` [website/src/data/registry.ts:105-225]().

### Detail Page Generation
The registry uses Astro's `getStaticPaths` to generate individual detail pages for every entry that is not marked as `external` [website/src/pages/registry/[slug].astro:13-22](). These pages dynamically generate TypeScript usage examples based on the entry type (e.g., `isSoftware`, `isSandboxExt`, `isAvailableAgent`) [website/src/pages/registry/[slug].astro:78-146]().

**Sources:** [website/src/data/registry.ts:3-82](), [website/src/pages/registry/[slug].astro:35-58]()

## Content Structure

The documentation navigation is organized into logical groups within the `sitemap` to guide users from basic concepts to advanced orchestration [website/docs.config.mjs:74-200]().

*   **General**: Quickstart [website/src/content/docs/docs/quickstart.mdx:1-72](), Crash Course, and Inspector guides.
*   **Agent**: Deep dives into Pi, ClaudeCode, Codex, and OpenCode [website/src/content/docs/docs/agents/opencode.mdx:1-80](), plus session and approval lifecycle details.
*   **Orchestration**: AI-generated apps, multiplayer synchronization, and durable workflows [website/src/pages/index.astro:95-181]().
*   **Operating System**: Detailed reference for Filesystem, Networking (SSRF protection), and Permissions [website/docs.config.mjs:151-160]().

**Sources:** [website/docs.config.mjs:81-160](), [website/src/content/docs/docs/quickstart.mdx:63-98]()

## Deployment & Build Pipeline

The site is deployed via a multi-stage Dockerfile, optimized for minimal build context and static performance [website/Dockerfile:1-8]().

### Docker Build Stages
1.  **Build Stage (`node:22-alpine`)**:
    *   Clones the `@rivet-dev/docs-theme` at a pinned `DOCS_THEME_SHA` [website/Dockerfile:15-23]().
    *   Generates vendored icons and components [website/Dockerfile:25-27]().
    *   Copies the `website/` source and the `packages/agentos` source (required for TypeDoc API generation) [website/Dockerfile:29-32]().
    *   Copies the `examples/` directory so `<CodeSnippet>` components can embed real source code [website/Dockerfile:33-35](), [.dockerignore:23-26]().
2.  **Runtime Stage (`caddy:alpine`)**:
    *   Serves the static `/app/dist` directory [website/Dockerfile:46-47]().
    *   Uses a custom `Caddyfile` to canonicalize directory requests (e.g., `/api` -> `/api/`) to ensure relative asset resolution works correctly [website/Dockerfile:53-68]().

```mermaid
graph TD
    subgraph "Docker Build Context"
        WBS["website/"]
        AGS["packages/agentos/"]
        EXS["examples/"]
    end

    subgraph "Stage 1: Build"
        THEME["git clone docs-theme"]
        TYPEDOC["TypeDoc (API Gen)"]
        ASTRO_B["pnpm build"]
    end

    subgraph "Stage 2: Serve"
        CADDY["Caddy Server"]
        CONF["Caddyfile (Trailing Slash Logic)"]
    end

    WBS & AGS & EXS -->|COPY| THEME
    THEME --> TYPEDOC
    TYPEDOC --> ASTRO_B
    ASTRO_B -->|dist/| CADDY
    CONF --> CADDY
```

**Sources:** [website/Dockerfile:9-79](), [.dockerignore:1-31]()

---

