<!-- source: DeepWiki mcp.deepwiki.com · repo comet-ml/opik · page 8 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/faq.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx](apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/use-cases.mdx)
- [apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx](apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx)
- [apps/opik-documentation/documentation/fern/docs.yml](apps/opik-documentation/documentation/fern/docs.yml)
- [apps/opik-documentation/documentation/fern/styles.css](apps/opik-documentation/documentation/fern/styles.css)
- [readme_CN.md](readme_CN.md)
- [readme_DE.md](readme_DE.md)
- [readme_ES.md](readme_ES.md)
- [readme_FR.md](readme_FR.md)

</details>



## Purpose and Scope

The Opik documentation system manages technical documentation, API specifications, and framework integration guides for the platform using the Fern documentation platform [apps/opik-documentation/documentation/fern/docs.yml:1-32](). This page provides a high-level overview of the documentation architecture, site organization, and AI assistant integrations. 

For detailed technical breakdowns, refer to the child pages:
- [Documentation Structure](#8.1) — Detailed breakdown of `docs.yml`, site tabs, and the `docs-v2` organization.
- [Integration Documentation and Cookbooks](#8.2) — Per-framework integration documentation patterns and cookbook test suites.
- [MCP Server and AI Assistant Integration](#8.3) — The Model Context Protocol (MCP) server architecture, hosted vs. local transports, and tool definitions.

---

## Documentation Architecture & Build Pipeline

The documentation site is statically generated using the Fern CLI, processing MDX documentation sources, OpenAPI specs, and navigation configurations [apps/opik-documentation/documentation/fern/docs.yml:1-22](). 

```mermaid
graph TB
    subgraph "Natural Language Space (Documentation Source)"
        docsyml["docs.yml<br/>(apps/opik-documentation/documentation/fern/docs.yml)"]
        mdx_v2["docs-v2/**/*.mdx<br/>(Opik 2.0 Content)"]
    end
    
    subgraph "Code Entity Space (Build & Deploy)"
        fern_cli["fern-api CLI<br/>(Generator Engine)"]
        api_spec["OpenAPI Spec<br/>(REST Reference)"]
    end
    
    subgraph "Output"
        site["www.comet.com/docs/opik/"]
    end

    docsyml --> fern_cli
    mdx_v2 --> fern_cli
    api_spec --> fern_cli
    fern_cli --> site
```

**Diagram: Documentation Build Pipeline**

Sources: [apps/opik-documentation/documentation/fern/docs.yml:1-32]()

---

## Site Organization and Tabs

The documentation portal is partitioned into specialized tabs defined in `docs.yml` [apps/opik-documentation/documentation/fern/docs.yml:76-96](). These organize content across core guides, framework integrations, self-hosting configurations, and API references.

For full details on the section hierarchy, `docs-v2` layout, and Sphinx Python SDK docs generation, see [Documentation Structure](#8.1).

Sources: [apps/opik-documentation/documentation/fern/docs.yml:76-96]()

---

## Integration Documentation and Cookbooks

Opik supports over 50 LLM framework integrations. The documentation maps abstract framework patterns to concrete Opik SDK code entities and decorators.

```mermaid
graph TD
    subgraph "Natural Language (Framework Concept)"
        LC["LangChain Tracing"]
        OA["OpenAI Chat Call"]
    end

    subgraph "Code Entity (Opik SDK)"
        Tracer["opik.integrations.langchain.OpikTracer"]
        TrackOA["opik.integrations.openai.track_openai"]
    end

    LC --> Tracer
    OA --> TrackOA
```

**Diagram: Framework to SDK Entity Mapping**

For details on integration guide authoring patterns and CI testing of cookbook notebooks, see [Integration Documentation and Cookbooks](#8.2).

Sources: [apps/opik-documentation/documentation/fern/docs.yml:76-96]()

---

## MCP Server and AI Assistant Integration

Opik includes an embedded Model Context Protocol (MCP) server that enables coding assistants (such as Cursor, Claude Code, and VS Code Copilot) to directly inspect traces, execute evaluations, and read project data via tools like `read`, `list`, `write`, and `schema` [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx:9-15](), [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx:11-19]().

```mermaid
graph TD
    subgraph "Natural Language Space (AI Assistant)"
        prompt["User Prompt: 'Debug failing traces'"]
    end

    subgraph "Code Entity Space (MCP Server & Backend)"
        mcp_cli["uvx opik mcp configure<br/>(CLI Configurator)"]
        mcp_server["opik-mcp<br/>(Stdio / HTTP Transport)"]
        mcp_endpoint["/api/v1/mcp<br/>(Backend OAuth & Routing)"]
    end

    prompt --> mcp_server
    mcp_cli --> mcp_server
    mcp_server --> mcp_endpoint
```

**Diagram: MCP Server and Client Integration**

- **Transports**: Supports hosted HTTP transports with OAuth authentication (`https://www.comet.com/opik/api/v1/mcp`) as well as local `stdio` execution (`uvx opik-mcp`) [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx:53-64]().
- **Configuration**: Setup is initialized via `uvx opik mcp configure` [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx:41-44]().
- **Backend Integration**: Self-hosted deployments can toggle MCP OAuth authorization via `mcpOAuth.enabled` and `MCP_OAUTH_ENABLED=true` [apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx:17-25]().

For complete installation instructions, tool references, and troubleshooting, see [MCP Server and AI Assistant Integration](#8.3).

Sources: [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server.mdx:9-44](), [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/advanced-setup.mdx:53-64](), [apps/opik-documentation/documentation/fern/docs-v2/prompt_engineering/mcp-server/tools.mdx:11-19](), [apps/opik-documentation/documentation/fern/docs-v2/self-host/configure/mcp-oauth.mdx:17-25]()

---

## Child Pages

- [Documentation Structure](#8.1) — Detailed breakdown of `docs.yml`, site tabs, section organization, build/preview workflows, `docs-v2` for Opik 2.0, and the Python SDK Sphinx site.
- [Integration Documentation and Cookbooks](#8.2) — Per-framework integration docs pattern, overview pages, cookbook notebooks, and their CI tests.
- [MCP Server and AI Assistant Integration](#8.3) — The Opik MCP server: hosted vs local transports, `uvx opik mcp configure`, MCP tools and skills, and backend MCP OAuth endpoints.

---

