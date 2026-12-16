<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/OpenAgentCore · page 8 Example Applications and Website · fetched 2026-12-14 -->

# Example Applications and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/website.yml](.github/workflows/website.yml)
- [example/parsar/README.md](example/parsar/README.md)
- [example/parsar/server.mjs](example/parsar/server.mjs)
- [example/parsar/server/product.mjs](example/parsar/server/product.mjs)
- [example/parsar/server/sessions.mjs](example/parsar/server/sessions.mjs)
- [example/parsar/src/Composer.tsx](example/parsar/src/Composer.tsx)
- [example/parsar/src/ConfigurationFields.tsx](example/parsar/src/ConfigurationFields.tsx)
- [example/parsar/src/NewSession.tsx](example/parsar/src/NewSession.tsx)
- [example/parsar/src/Resources.tsx](example/parsar/src/Resources.tsx)
- [example/parsar/src/SessionDetail.tsx](example/parsar/src/SessionDetail.tsx)
- [example/parsar/src/SessionPage.tsx](example/parsar/src/SessionPage.tsx)
- [example/parsar/src/lib/product.ts](example/parsar/src/lib/product.ts)
- [example/parsar/tests/fixture.mjs](example/parsar/tests/fixture.mjs)
- [example/parsar/tests/product.test.mjs](example/parsar/tests/product.test.mjs)
- [example/parsar/tests/server.test.mjs](example/parsar/tests/server.test.mjs)
- [example/parsar/tests/workflow.spec.ts](example/parsar/tests/workflow.spec.ts)
- [website/.vitepress/theme/components/Landing.vue](website/.vitepress/theme/components/Landing.vue)
- [website/.vitepress/theme/components/LaunchVideo.vue](website/.vitepress/theme/components/LaunchVideo.vue)
- [website/.vitepress/theme/components/SessionFlow.vue](website/.vitepress/theme/components/SessionFlow.vue)
- [website/.vitepress/theme/landing-content.ts](website/.vitepress/theme/landing-content.ts)
- [website/README.md](website/README.md)

</details>



This page provides a high-level overview of the Parsar sample product and the OpenAgentCore documentation website. These examples demonstrate how to interact with the OpenAgentCore system and provide comprehensive documentation for its features.

## Parsar Example Application

The Parsar Agent workbench, located in `example/parsar/`(), is a standalone application designed to showcase how a product can consume the OpenAgentCore Agents API. It allows users to manage models, skills, HTTP MCP services, and runtime configurations, compose reusable Agent configurations, and start independent sessions.

Parsar is built with Node.js (specifically Node 22.13+ for built-in SQLite) and pnpm. It requires a configured OpenAgentCore instance, a deployment model/provider, and a Project API key to run [example/parsar/README.md:6-7]().

### Architecture Overview

The Parsar application consists of a Node.js server (`example/parsar/server.mjs`()) and a React UI. The server acts as a loopback proxy for public Core resources and handles CRUD operations for product-owned configurations, storing them in a local SQLite database [example/parsar/README.md:31-32]().

```mermaid
graph TD
    A[Parsar React UI] -->|HTTP Requests| B(Parsar Node.js Server)
    B -->|CRUD Operations| C[SQLite Database]
    B -->|Agents API Calls| D[OpenAgentCore (Core Service)]
    D -->|Agent Execution| E[Sandbox / Runtime]

    subgraph Parsar Application
        A
        B
        C
    end

    subgraph OpenAgentCore System
        D
        E
    end
```
Sources:
- [example/parsar/README.md:31-32]()
- [example/parsar/server.mjs]()

### Key Features

Parsar demonstrates several core interactions with OpenAgentCore:

*   **Model Management**: Users can configure model providers, fetch available models, and select custom models. Provider API keys are stored securely in the local SQLite database and are never exposed to the browser [example/parsar/README.md:20-21]().
*   **Skill Management**: It supports creating and uploading `SKILL.md` resources or ZIP archives, managing different versions, and setting default versions [example/parsar/README.md:22]().
*   **MCP Configuration**: Anonymous HTTPS endpoints for MCP (Multi-Agent Communication Protocol) services can be saved and bound to Agents [example/parsar/README.md:23]().
*   **Runtime Selection**: Users can choose between Core-managed sandboxes, text-only environments, or self-hosted user machines (Linux, macOS, Windows) with specified workspace paths [example/parsar/README.md:24]().
*   **Agent Configuration**: Agents are composed by combining a model, harness, instructions, skills, and MCP services [example/parsar/README.md:25]().
*   **Session Interaction**: Users can start sessions with configured Agents, send messages, receive streaming replies, and observe tool activity. It also supports file uploads to the environment via Core's Environment Files API [example/parsar/README.md:26]().

For details, see [Parsar Example Application](#8.1).

### Testing

The Parsar application includes Playwright E2E tests to validate its workflows, such as resource creation (models, runtimes, MCPs, skills) and agent/session interactions [example/parsar/tests/workflow.spec.ts:1-74](). A fixture server (`example/parsar/tests/fixture.mjs`()) is used to mock the OpenAgentCore API for testing purposes, allowing for controlled responses and error scenarios [example/parsar/tests/fixture.mjs:42-56]().

Sources:
- [example/parsar/README.md:20-26]()
- [example/parsar/tests/workflow.spec.ts:1-74]()
- [example/parsar/tests/fixture.mjs:42-56]()

## Documentation Website

The OpenAgentCore documentation website, located in `website/`(), is built using [VitePress](https://vitepress.dev) and deployed to GitHub Pages [website/README.md:3](). It serves as the primary source for OpenAgentCore's landing page and published documentation.

### Structure and Content

The website directly uses the repository's existing `docs/` and `contracts/` directories, meaning no content is copied or rewritten [website/README.md:3](). Markdown files under `docs/**` and `contracts/**` maintain their paths as URLs on the site. The `docs.json` file dictates the page list and order, which in turn generates the sidebar navigation [website/README.md:17-18]().

The landing page (`website/.vitepress/theme/components/Landing.vue`()) features an interactive combination example, an architecture image, execution lifecycle diagrams, console screenshots, and installation instructions [website/README.md:28](). It also includes components like `LaunchVideo.vue`() for embedding the launch film and `LogoWall.vue`() for displaying ecosystem logos [website/README.md:31-36]().

```mermaid
graph TD
    A[Repository Root] --> B[docs/]
    A --> C[contracts/]
    A --> D[docs.json]
    A --> E[website/index.md]
    A --> F[website/zh/index.md]

    B --> G[Documentation Pages]
    C --> H[API Specifications]
    D --> I[Sidebar Navigation]
    D --> J[Page Order]
    E --> K[Landing Page (English)]
    F --> L[Landing Page (Chinese)]

    subgraph VitePress Website
        G
        H
        I
        J
        K
        L
    end
```
Sources:
- [website/README.md:3]()
- [website/README.md:17-18]()
- [website/README.md:28]()
- [website/README.md:31-36]()
- [website/.vitepress/theme/components/Landing.vue]()

### Build and Deployment

The website build process is managed by `pnpm` scripts within the `website/` directory [website/README.md:7-12](). The `make check-website` command builds and tests the site, while `make check-docs` validates repository Markdown links [website/README.md:50-51]().

Deployment to GitHub Pages is automated via the `.github/workflows/website.yml` workflow [website/README.md:52](). This workflow builds the site on `push` to `main` or `workflow_dispatch`, and then uploads the generated artifacts for deployment [website/.github/workflows/website.yml:7-19, 60-64](). The `WEBSITE_URL` environment variable is used to configure the base path for the site, supporting both default GitHub Pages URLs and custom domains [website/README.md:53-55]().

Sources:
- [website/README.md:7-12]()
- [website/README.md:50-51]()
- [website/README.md:52]()
- [website/README.md:53-55]()
- [website/.github/workflows/website.yml:7-19, 60-64]()

---

