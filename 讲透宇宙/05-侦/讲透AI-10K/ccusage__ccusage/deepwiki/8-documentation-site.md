<!-- source: DeepWiki mcp.deepwiki.com · repo ccusage/ccusage · page 8 Documentation Site · fetched 2026-11-19 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/development/references/environment-and-validation.md](.agents/skills/development/references/environment-and-validation.md)
- [.agents/skills/testing/SKILL.md](.agents/skills/testing/SKILL.md)
- [.agents/skills/typescript/SKILL.md](.agents/skills/typescript/SKILL.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guide/all-reports.md](docs/guide/all-reports.md)
- [docs/guide/antigravity/index.md](docs/guide/antigravity/index.md)
- [docs/guide/source-support-qa.md](docs/guide/source-support-qa.md)
- [docs/guide/sponsors.md](docs/guide/sponsors.md)
- [docs/index.md](docs/index.md)
- [docs/justfile](docs/justfile)
- [docs/public/blacksmith.png](docs/public/blacksmith.png)
- [docs/public/ccusage_thumbnail.png](docs/public/ccusage_thumbnail.png)
- [docs/public/coderabbit-logo-dark.svg](docs/public/coderabbit-logo-dark.svg)
- [docs/public/coderabbit-logo.svg](docs/public/coderabbit-logo.svg)
- [docs/wrangler.jsonc](docs/wrangler.jsonc)
- [nix/cargo-artifacts.nix](nix/cargo-artifacts.nix)

</details>



The `ccusage` documentation site is a [VitePress](https://vitepress.dev/) application located in the `docs/` directory. It provides a comprehensive guide for end-users, covering installation, supported agent sources, and advanced configuration. The site is designed to be high-performance, responsive, and easily deployable via Cloudflare Pages.

### Site Architecture and Technology Stack

The documentation infrastructure leverages modern web tooling to ensure a fast developer experience and a seamless user experience.

| Component | Technology | Role |
| :--- | :--- | :--- |
| **Framework** | VitePress | Static site generation with Vue-powered Markdown [docs/.vitepress/config.ts:2-2]() |
| **Deployment** | Cloudflare Pages | Global hosting and edge distribution [docs/wrangler.jsonc:1-12]() |
| **Task Runner** | `just` | Pipeline orchestration for builds and type-checking [docs/justfile:1-23]() |
| **Plugins** | `vitepress-plugin-llms` | Generates `llms.txt` for AI consumption [docs/.vitepress/config.ts:4-4]() |
| **Redirects** | `vite-plugin-cloudflare-redirect` | Manages vanity URLs and legacy path migrations [docs/.vitepress/config.ts:150-162]() |
| **Icons** | `vitepress-plugin-group-icons` | Displays brand icons in code blocks [docs/.vitepress/config.ts:3-3]() |

### Documentation Build Pipeline

The documentation build is integrated into the root `justfile` but managed primarily within the `docs/` subdirectory. The build process ensures that the static site is generated and redirects are prepared for Cloudflare.

**Documentation Site Data Flow**

```mermaid
graph TD
    subgraph "Natural Language Space (Source)"
        MD["Markdown Files (.md)"]
        TS["Config & Theme (.ts)"]
        ASSETS["Static Assets (public/)"]
    end

    subgraph "Code Entity Space (Build Pipeline)"
        JUST["just docs::build"]
        PNPM["pnpm run build"]
        VP["VitePress SSG"]
        PLUGIN_LLM["vitepress-plugin-llms"]
        PLUGIN_REDIR["cloudflareRedirect"]
    end

    subgraph "Deployment (Cloudflare)"
        DIST[".vitepress/dist/"]
        CFP["Cloudflare Pages (ccusage-guide)"]
        LLMS["llms.txt"]
        REDIR_FILE["_redirects"]
    end

    MD --> VP
    TS --> VP
    ASSETS --> DIST
    JUST --> PNPM
    PNPM --> VP
    VP --> PLUGIN_LLM
    VP --> PLUGIN_REDIR
    PLUGIN_LLM --> LLMS
    PLUGIN_REDIR --> REDIR_FILE
    LLMS --> DIST
    REDIR_FILE --> DIST
    DIST --> CFP
```
Sources: [docs/justfile:1-23](), [docs/wrangler.jsonc:1-12](), [docs/.vitepress/config.ts:148-166]()

### Navigation and Sidebar Structure

The site's structure is defined in `docs/.vitepress/config.ts`. It is organized into logical sections that mirror the CLI's capabilities:

*   **Introduction**: High-level overview, "Getting Started", and installation instructions [docs/.vitepress/config.ts:50-57]().
*   **Usage Views**: Documentation for the primary report types (`daily`, `weekly`, `monthly`, `session`) [docs/.vitepress/config.ts:58-67]().
*   **Data Sources**: Dedicated pages for each supported agent, such as Claude Code, Codex, and Antigravity [docs/.vitepress/config.ts:68-89]().
*   **Configuration**: Deep dives into CLI options, environment variables, and config files [docs/.vitepress/config.ts:90-99]().
*   **Integration**: Technical details on using the `--json` output [docs/.vitepress/config.ts:100-103]().

### Plugin Integrations

The site uses several specialized plugins to enhance functionality:
*   **vitepress-plugin-llms**: Automatically generates an `llms.txt` file via `llmstxt()`, allowing AI agents to easily parse the documentation for better assistance [docs/.vitepress/config.ts:4-4](), [docs/.vitepress/config.ts:164-164]().
*   **vitepress-plugin-group-icons**: Enables the use of brand icons within code groups and markdown content using `groupIconVitePlugin` and `groupIconMdPlugin` [docs/.vitepress/config.ts:3-3](), [docs/.vitepress/config.ts:163-163](), [docs/.vitepress/config.ts:171-171]().
*   **Cloudflare Redirects**: Handles status code 301/302 redirects at the edge via `cloudflareRedirect`. This is used for vanity links like `/gh`, `/npm`, and `/sponsor` [docs/.vitepress/config.ts:150-162]().

### Deployment via Cloudflare

The site is deployed using the Cloudflare Wrangler CLI. The configuration in `docs/wrangler.jsonc` specifies the project name and build settings.

**Deployment Configuration Mapping**

| Concept | Code Entity / Value | Source |
| :--- | :--- | :--- |
| **Project Name** | `ccusage-guide` | [docs/wrangler.jsonc:2-2]() |
| **Compatibility Date** | `2025-07-21` | [docs/wrangler.jsonc:3-3]() |
| **Build Command** | `pnpm run build` | [docs/wrangler.jsonc:6-6]() |
| **Output Directory** | `.vitepress/dist/` | [docs/wrangler.jsonc:9-9]() |
| **Fallback Page** | `404-page` | [docs/wrangler.jsonc:10-10]() |

**System Entity Mapping**

```mermaid
graph LR
    subgraph "VitePress Config"
        NAV["themeConfig.nav"]
        SIDE["themeConfig.sidebar"]
        VITE["vite.plugins"]
    end

    subgraph "Wrangler Config"
        NAME["name: ccusage-guide"]
        ASSETS_DIR["assets.directory"]
    end

    NAV --> |"Defines"| TOP_LINKS["Header Navigation"]
    SIDE --> |"Defines"| GUIDE_STRUCTURE["/guide/ Sidebar"]
    VITE --> |"Includes"| REDIRECTS["cloudflareRedirect"]
    ASSETS_DIR --> |"Points to"| DIST[".vitepress/dist/"]
    NAME --> |"Identifies"| PROJECT["Cloudflare Pages Project"]
```
Sources: [docs/.vitepress/config.ts:33-112](), [docs/wrangler.jsonc:2-11]()

## Agent Source Guides

The most critical part of the documentation for users is the `docs/guide/{agent}/` section. Each supported agent has a dedicated guide explaining how `ccusage` interacts with its local data, including default data locations and environment variables for custom paths [docs/guide/antigravity/index.md:21-38](). These guides clarify how `ccusage` detects data for specific agents and maps their specific log formats to standard token metrics [docs/guide/all-reports.md:37-45]().

The documentation covers a wide range of agents including Claude Code, Codex, OpenCode, Amp, Droid, Codebuff, Hermes Agent, pi-agent, Goose, OpenClaw, Kilo, Kimi, Qwen, GitHub Copilot CLI, Antigravity, and Gemini CLI [docs/index.md:7-7](). The criteria for supporting a source is documented in the Source Support Q&A, focusing on the availability of local token accounting rather than text-based estimation [docs/guide/source-support-qa.md:3-6]().

For details, see [Agent Source Guides](#8.1).

Sources: [docs/.vitepress/config.ts:69-88](), [docs/guide/all-reports.md:37-45](), [docs/guide/antigravity/index.md:21-38](), [docs/guide/source-support-qa.md:1-58]()

---

