<!-- source: DeepWiki mcp.deepwiki.com · repo strands-agents/harness-sdk · page 16 Documentation Site · fetched 2026-11-13 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/package-lock.json](site/package-lock.json)
- [site/package.json](site/package.json)
- [site/scripts/api-generation-python.py](site/scripts/api-generation-python.py)
- [site/src/pages/blog/og/[slug].png.ts](site/src/pages/blog/og/[slug].png.ts)
- [site/src/plugins/vite-plugin-sdk-setup.ts](site/src/plugins/vite-plugin-sdk-setup.ts)
- [site/src/util/github.ts](site/src/util/github.ts)
- [site/test-snippets/package.json](site/test-snippets/package.json)
- [site/typedoc-tsconfig.json](site/typedoc-tsconfig.json)

</details>



The Strands documentation site, located in the `site/` directory, is the central hub for technical guides, API references, and conceptual documentation for both the Python and TypeScript SDKs. It is built as a modern static site using the [Astro](https://astro.build/) framework and the [Starlight](https://starlight.astro.build/) theme, optimized for high-performance delivery and AI-assisted content authoring.

## System Architecture

The documentation system bridges the gap between the raw source code in the monorepo and the rendered user-facing guides. It utilizes a build pipeline that generates API references and verifies code snippets against the actual implementation.

### Documentation Data Flow

The following diagram illustrates how source code and content are transformed into the final documentation site.

**Docs Build and Deployment Pipeline**
```mermaid
graph TD
    subgraph "Source_Space"
        PY_SRC["strands-py/src"]
        TS_SRC["strands-ts/src"]
        MDX_FILES["site/src/content/docs/**/*.mdx"]
    end

    subgraph "Processing_Space"
        PY_GEN["api-generation-python.py"]
        TS_GEN["api-generation-typescript.ts"]
        SNIP_CHECK["npm run typecheck:snippets"]
    end

    subgraph "Static_Site_Generation"
        ASTRO["Astro / Starlight Engine"]
        NAV_CONFIG["navigation.yml"]
    end

    PY_SRC --> PY_GEN
    TS_SRC --> TS_GEN
    PY_GEN --> ASTRO
    TS_GEN --> ASTRO
    MDX_FILES --> ASTRO
    SNIP_CHECK -.-> MDX_FILES
    NAV_CONFIG --> ASTRO

    ASTRO --> GITHUB_PAGES["GitHub Pages Deployment"]
```
Sources: [site/package.json:5-24](), [site/astro.config.mjs:19-24]()

## Site Structure & Content

The site is organized into several distinct content collections. Content is primarily authored in MDX, allowing for interactive components and embedded Mermaid diagrams.

*   **User Guide**: Conceptual documentation and step-by-step tutorials located in `site/src/content/docs/user-guide/`.
*   **API Reference**: Automatically generated documentation for Python and TypeScript, symlinked from `.build/api-docs/` [site/astro.config.mjs:76-80]().
*   **Examples & Labs**: Practical implementation patterns and experimental features located in `site/src/content/docs/examples/` and `site/src/content/docs/labs/`.
*   **Community**: Hub for integrations, catalog entries, and learning materials.

The global navigation and sidebar hierarchy are managed centrally in `site/src/config/navigation.yml`, which is processed by `loadSidebarFromConfig` in `src/sidebar.ts` [site/astro.config.mjs:21-24]().

For details on authoring conventions, directory organization, components, styles, and endpoints, see [Site Structure & Content Authoring](#16.1).

## Automated API Generation & CI/CD

To ensure documentation never drifts from the implementation, the site employs automated generation scripts:
*   **Python**: Uses `scripts/api-generation-python.py` (via `pydoc-markdown`) to extract docstrings from `strands-py` [site/package.json:17-17]().
*   **TypeScript**: Uses `scripts/api-generation-typescript.ts` (via `TypeDoc`) to process `strands-ts` [site/package.json:18-18]().

The site uses a Vite plugin, `sdkSetupPlugin`, to automatically trigger API generation during development if the docs are missing [site/astro.config.mjs:7-7](), [site/package.json:19-20](), [site/src/plugins/vite-plugin-sdk-setup.ts:26-40]().

For details on the generation scripts, changelog syncing, docs CI, and deployment workflows, see [API Reference Generation & Docs CI](#16.2).

## Examples & Deployment Guides

In addition to core documentation and API references, the site hosts comprehensive guides and containerization/deployment recipes for running Strands agents in production. These cover AWS CDK deployments (Lambda, Fargate, App Runner, EC2), Bedrock AgentCore integrations, browser agents, and multi-agent graph/swarm topologies.

For details on these deployment recipes and example applications, see [Examples & Deployment Guides](#16.3).

## Customizations & Integration

The site includes several specialized Astro/Starlight customizations to handle the unique needs of a multi-language SDK:

| Feature | Implementation | Purpose |
| :--- | :--- | :--- |
| **Route Middleware** | `src/route-middleware.ts` | Scopes sidebars to specific sections and generates dynamic API sidebars [site/astro.config.mjs:88-88](). |
| **Snippet Injection** | `remark-mkdocs-snippets.ts` | Allows embedding code sections from the actual SDK source using `--8<--` syntax [site/astro.config.mjs:49-49](). |
| **Relative Links** | `PageLink.astro` | Automatically resolves MkDocs-style relative file links to Astro slugs [site/astro.config.mjs:139-139](). |
| **Language Sync** | `AutoSyncTabs.astro` | Globally syncs Python/TypeScript tabs across the site [site/astro.config.mjs:123-125](). |

## Code Verification

A critical feature of the documentation site is **Snippet Verification**. Code examples in the documentation are often verified against the SDK types during the CI process. The `typecheck:snippets` script runs `tsc` against the `test-snippets` directory (configured via [site/test-snippets/package.json]()) to ensure that any TypeScript code displayed to users is valid [site/package.json:11-11]().

**Code-to-Docs Association**
```mermaid
graph LR
    subgraph "Code_Entity_Space"
        TS_AGENT["Agent Class (strands-ts/src/agent.ts)"]
        PY_AGENT["Agent Class (strands-py/src/strands/agent/agent.py)"]
        PY_GEN_SCRIPT["api-generation-python.py"]
    end

    subgraph "Documentation_Space"
        API_PY_DOCS[".build/api-docs/python/strands.agent.agent.mdx"]
        SNIPPET_TEST["site/test-snippets/package.json"]
    end

    PY_AGENT -- "Processed by" --> PY_GEN_SCRIPT
    PY_GEN_SCRIPT -- "Generates" --> API_PY_DOCS
    TS_AGENT -- "Typechecked by" --> SNIPPET_TEST
```
Sources: [site/package.json:11-11](), [site/test-snippets/package.json:1-19](), [site/scripts/api-generation-python.py:142-181]()

---

