<!-- source: DeepWiki mcp.deepwiki.com · repo withastro/flue · page 9 Website & Documentation Sites · fetched 2026-11-16 -->

# Website & Documentation Sites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/ecosystem-catalog.ts](apps/ecosystem-catalog.ts)
- [apps/www/src/code-snippets.ts](apps/www/src/code-snippets.ts)
- [apps/www/src/pages/index.astro](apps/www/src/pages/index.astro)
- [apps/www/src/pages/start.md.ts](apps/www/src/pages/start.md.ts)
- [apps/www/src/styles/global.css](apps/www/src/styles/global.css)

</details>



The Flue repository includes two Astro-based applications located in `apps/`—the marketing website (`apps/www`) and the documentation portal (`apps/docs`)—alongside a shared ecosystem catalog (`apps/ecosystem-catalog.ts`) [apps/www/src/pages/index.astro:5-5](), [apps/ecosystem-catalog.ts:1-12](). Together, these applications provide developer guides, API references, LLM-assisted scaffolding, and component discovery.

This is a parent page providing a high-level overview. For deep technical details, see the child pages:
- [Marketing Site (apps/www)](#9.1) — Landing page, copy-prompt CTA, durability simulation, WebGL shaders, blog layout, `/start.md`, `/models.json`, and Cloudflare deployment.
- [Documentation Site (apps/docs)](#9.2) — Docs portal on Cloudflare Workers, content collections, navigation model, search, redirects, and ecosystem catalog page.

---

## Architecture & Ecosystem Catalog Overview

Both applications rely on shared ecosystem metadata and Astro build tooling to generate static and dynamic pages. The `apps/ecosystem-catalog.ts` file defines shared item interfaces (`EcosystemItem`) and metadata for channels, persistence adapters, deployment targets, and sandboxes.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        USER["Developer / User"]
        LLM["AI Coding Agent"]
    end

    subgraph "Code_Entity_Space"
        CATALOG["apps/ecosystem-catalog.ts"]
        WWW["apps/www/src/pages/index.astro"]
        DOCS["apps/docs/src/content.config.ts"]
        START_MD["apps/www/src/pages/start.md.ts"]
    end

    USER -->|Browses| WWW
    USER -->|Reads| DOCS
    LLM -->|Consumes| START_MD
    WWW -->|Imports| CATALOG
    DOCS -->|Imports| CATALOG
```

**Diagram: Ecosystem Catalog and Application Architecture**  
**Sources:** [apps/www/src/pages/index.astro:5-5](), [apps/ecosystem-catalog.ts:1-12](), [apps/docs/src/content.config.ts:1-33]()

---

## Marketing Site (`apps/www`)

The marketing website (`apps/www`) showcases the "Agent = Function + Hooks + Harness" formula using Astro, Tailwind CSS, and custom CSS animations [apps/www/src/pages/index.astro:64-66](), [apps/www/src/styles/global.css:1-5](), [apps/www/src/styles/global.css:238-265](). It supplies interactive code snippets (`code-snippets.ts`) and dynamic onboarding endpoints [apps/www/src/code-snippets.ts:1-9](), [apps/www/src/pages/start.md.ts:20-85]().

For complete details on its layout, components, WebGL shaders, and deployment, see [Marketing Site (apps/www)](#9.1).

**Sources:** [apps/www/src/pages/index.astro:64-66](), [apps/www/src/code-snippets.ts:1-9](), [apps/www/src/pages/start.md.ts:20-85]()

---

## Documentation Site (`apps/docs`)

The documentation site (`apps/docs`) is deployed on Cloudflare Workers and organizes guides, API references, CLI commands, SDK docs, and ecosystem integrations via Astro content collections [apps/docs/src/content.config.ts:1-33](). It features static search via `pagefind` and a sidebar navigation model driven by `DocsSectionLink.astro` [apps/docs/src/components/docs/DocsSectionLink.astro:1-22]().

For complete details on its configuration, content collections, and worker entry, see [Documentation Site (apps/docs)](#9.2).

**Sources:** [apps/docs/src/content.config.ts:1-33](), [apps/docs/src/components/docs/DocsSectionLink.astro:1-22]()

---

## LLM Onboarding (`/start.md`)

The `/start.md` endpoint (`apps/www/src/pages/start.md.ts`) generates dynamic Markdown instructions (`START_INSTRUCTIONS`) that allow AI coding agents to automatically scaffold and configure Flue projects [apps/www/src/pages/start.md.ts:20-85]().

```mermaid
graph TB
    subgraph "Natural_Language_Protocol"
        STEP1["Step 1: Gather Context"]
        STEP2["Step 2: Discover Requirements"]
        STEP3["Step 3: Scaffold & Customize"]
    end

    subgraph "Code_Entity_Implementation"
        INIT_CMD["npx @flue/cli init"]
        RUN_GUIDES["RUN_GUIDES list apps/www/src/pages/start.md.ts"]
        DEPLOY_GUIDES["DEPLOY_GUIDES list apps/www/src/pages/start.md.ts"]
        START_INSTR["START_INSTRUCTIONS apps/www/src/pages/start.md.ts"]
        MODELS_JSON["/models.json registry apps/www/src/pages/start.md.ts"]
    end

    STEP1 --> RUN_GUIDES
    STEP1 --> DEPLOY_GUIDES
    STEP2 --> START_INSTR
    STEP2 --> MODELS_JSON
    STEP3 --> INIT_CMD
```

**Diagram: Scaffolding Protocol to Code Entities**  
**Sources:** [apps/www/src/pages/start.md.ts:3-18](), [apps/www/src/pages/start.md.ts:20-30](), [apps/www/src/pages/start.md.ts:74-78]()

**Sources:** [apps/www/src/pages/start.md.ts:3-85]()

---

