<!-- source: DeepWiki mcp.deepwiki.com · repo github/awesome-copilot · page 10 Website and Discovery System · fetched 2026-11-13 -->

# Website and Discovery System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-website.yml](.github/workflows/build-website.yml)
- [.github/workflows/copilot-workshops-sync.lock.yml](.github/workflows/copilot-workshops-sync.lock.yml)
- [.github/workflows/copilot-workshops-sync.md](.github/workflows/copilot-workshops-sync.md)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [eng/constants.mjs](eng/constants.mjs)
- [eng/generate-website-data.mjs](eng/generate-website-data.mjs)
- [eng/update-readme.mjs](eng/update-readme.mjs)
- [eng/yaml-parser.mjs](eng/yaml-parser.mjs)
- [extensions/external.json](extensions/external.json)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [website/astro.config.mjs](website/astro.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)
- [website/scripts/a11y-audit.mjs](website/scripts/a11y-audit.mjs)
- [website/src/components/LanguageSelect.astro](website/src/components/LanguageSelect.astro)
- [website/src/content/docs/learning-hub/github-copilot-app.md](website/src/content/docs/learning-hub/github-copilot-app.md)
- [website/src/content/docs/learning-hub/index.md](website/src/content/docs/learning-hub/index.md)
- [website/src/content/docs/learning-hub/using-automations-in-copilot-app.md](website/src/content/docs/learning-hub/using-automations-in-copilot-app.md)
- [website/src/content/docs/learning-hub/working-with-canvas-extensions.md](website/src/content/docs/learning-hub/working-with-canvas-extensions.md)
- [website/src/pages/extension/[id].astro](website/src/pages/extension/[id].astro)
- [website/src/pages/extensions.astro](website/src/pages/extensions.astro)
- [website/src/scripts/pages/card-render.ts](website/src/scripts/pages/card-render.ts)
- [website/src/scripts/pages/extensions-render.ts](website/src/scripts/pages/extensions-render.ts)
- [website/src/scripts/pages/extensions.ts](website/src/scripts/pages/extensions.ts)
- [website/src/styles/starlight-overrides.css](website/src/styles/starlight-overrides.css)

</details>



The Website and Discovery System provides a searchable, filterable web interface for discovering and installing Copilot customizations. Built with **Astro** and **Starlight**, the system serves as a community hub for agents, instructions, skills, hooks, workflows, and canvas extensions. It leverages a static site architecture with client-side enhancements for real-time search, multi-dimensional filtering, and modal previews.

For detailed technical deep-dives, see the child pages:
- [Website Architecture and Components](#10.1) — Details on `.astro` file structure and shared components.
- [Search and Filter System](#10.2) — Implementation of client-side fuzzy search and multi-select filters.
- [Data Generation Pipeline](#10.3) — How raw markdown is transformed into JSON manifests.
- [Learning Hub and Cookbook](#10.4) — Content structure for guides and multi-language examples.

## System Architecture

The system follows a **generate-once, query-many** architecture. During the build process, engineering scripts crawl the repository to produce optimized JSON manifests. The frontend then consumes these manifests to provide an instantaneous user experience without a backend database.

### Data Flow: From Code to Browser

The following diagram bridges the "Code Entity Space" (the files and scripts in the repo) to the "Natural Language Space" (the website features users see).

```mermaid
graph TB
    subgraph "Code Entity Space (Build Time)"
        Files["Resource Files<br/>(agents/*.agent.md, skills/*/SKILL.md, etc.)"]
        GenScript["generate-website-data.mjs"]
        AstroConfig["website/astro.config.mjs"]
        
        Files --> GenScript
        GenScript --> JSON["public/data/*.json<br/>(agents.json, skills.json, etc.)"]
    end
    
    subgraph "Natural Language Space (Website)"
        Index["Home Page<br/>(website/src/pages/index.astro)"]
        Discovery["Resource Discovery<br/>(Search & Filters)"]
        Preview["Modal Previews<br/>(Code & Install Links)"]
        Extensions["Canvas Extensions<br/>(Visual Marketplace)"]
    end
    
    JSON --> Discovery
    JSON --> Extensions
    Discovery --> Preview
    AstroConfig --> Index
```

**Sources:** [website/astro.config.mjs:1-48](), [eng/generate-website-data.mjs:1-29](), [package.json:20-22]()

## Core Components

The website is built on the **Starlight** documentation framework but uses custom Astro pages for the high-traffic discovery sections (Agents, Skills, Extensions, etc.).

### Navigation and Routing
The site structure is defined in the `starlight` integration config within `astro.config.mjs`. It organizes content into several main areas:
1.  **Fundamentals**: Core conceptual guides in the Learning Hub [website/astro.config.mjs:116-135]().
2.  **Copilot CLI for Beginners**: A structured course for CLI usage [website/astro.config.mjs:141-155]().
3.  **Hands-on**: The Cookbook for implementation patterns [website/astro.config.mjs:158-165]().
4.  **Browse Resources**: Dynamic listing pages for Agents, Instructions, Skills, Canvas Extensions, and Plugins [website/astro.config.mjs:167-177]().

### The Discovery Interface
Each resource page (e.g., `agents.astro`, `extensions.astro`) shares a common layout pattern:
- **PageHeader**: Displays the title, description, and icon.
- **Listing Toolbar**: Contains the results count and the "Sort & Filter" flyout using `Choices.js` for multi-select [website/package.json:26-26]().
- **Resource List**: A container where items are dynamically rendered via TypeScript (e.g., `extensions-render.ts`).
- **EmbeddedPageData**: A component that injects the raw JSON data (generated by `generate-website-data.mjs`) into the page for client-side scripts to consume.

**Sources:** [website/src/content/docs/learning-hub/index.md:1-37](), [website/astro.config.mjs:50-183](), [eng/generate-website-data.mjs:183-238]()

## Discovery and Interactivity

The discovery system relies on client-side TypeScript to handle user interactions without page reloads.

### Client-Side Execution Logic
The relationship between Astro components and their backing TypeScript logic is illustrated below:

```mermaid
graph LR
    subgraph "Astro Template"
        A_Page["agents.astro"]
        A_Ext["extensions.astro"]
    end

    subgraph "TypeScript Logic"
        T_Agent["scripts/pages/agents.ts"]
        T_Ext["scripts/pages/extensions.ts"]
        T_Render["scripts/pages/card-render.ts"]
        T_ExtRender["scripts/pages/extensions-render.ts"]
    end

    A_Page -- "mounts" --> T_Agent
    A_Ext -- "mounts" --> T_Ext
    T_Agent -- "calls" --> T_Render
    T_Ext -- "calls" --> T_ExtRender
```

**Sources:** [eng/generate-website-data.mjs:38-46](), [website/package.json:21-34]()

### Key Features
*   **Data Generation Pipeline**: `generate-website-data.mjs` extracts metadata from markdown frontmatter, including `model`, `tools`, and `mcp-servers` for agents [eng/generate-website-data.mjs:200-221](), and `applyTo` patterns for instructions [eng/generate-website-data.mjs:243-255]().
*   **Multi-Select Filtering**: Uses `Choices.js` to allow users to filter by multiple dimensions, such as filtering agents by specific AI models or tools [eng/generate-website-data.mjs:233-236]().
*   **Canvas Extensions Discovery**: A dedicated gallery for interactive UI extensions, sourcing metadata from `.github/plugin/plugin.json` within extension folders [CONTRIBUTING.md:145-150](), [eng/generate-website-data.mjs:38-46]().
*   **Internationalization**: The site supports multiple locales (English, Spanish, Japanese, Korean, Portuguese, Chinese) via Starlight's `locales` configuration [website/astro.config.mjs:102-109]().

## Theming and Visual Identity
The site uses a custom CSS system defined in `global.css` and `starlight-overrides.css`. It implements:
*   **Branding**: GitHub-specific styling and Copilot-themed visual elements [website/astro.config.mjs:92-95]().
*   **Admonitions**: A custom remark plugin `remark-github-admonitions-to-directives` maps GitHub-style callouts (`> [!NOTE]`) to Starlight aside components [website/astro.config.mjs:13-19]().
*   **Social Previews**: Centralized Open Graph and Twitter card configuration using a standard social image [website/astro.config.mjs:28-30]().

**Sources:** [website/astro.config.mjs:1-48](), [website/package.json:32-32](), [CONTRIBUTING.md:51-59]()

---

