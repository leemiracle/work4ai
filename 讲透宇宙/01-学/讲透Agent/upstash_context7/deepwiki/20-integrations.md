<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 20 Integrations · fetched 2026-11-13 -->

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/integrations/coderabbit/add-server-modal.png](docs/images/integrations/coderabbit/add-server-modal.png)
- [docs/images/integrations/coderabbit/integrations-tab.png](docs/images/integrations/coderabbit/integrations-tab.png)
- [docs/images/integrations/coderabbit/server-connected.png](docs/images/integrations/coderabbit/server-connected.png)
- [docs/images/integrations/coderabbit/update-mcp-settings.png](docs/images/integrations/coderabbit/update-mcp-settings.png)
- [docs/integrations/code-rabbit.mdx](docs/integrations/code-rabbit.mdx)

</details>



Context7 offers various third-party integrations that ensure AI-powered tools, CI/CD pipelines, and code review platforms constantly have access to the latest and most accurate documentation. These integrations automate documentation refresh workflows and embed Context7's knowledge base directly within third-party services, enabling enhanced developer experience and AI-assisted code quality checks.

## Overview of Integration Types

Integrations with Context7 fall broadly into two categories:

1.  **CI/CD Automation:** These integrations proactively maintain documentation freshness by triggering Context7 library re-parsing and context updates automatically as code changes occur. This keeps the knowledge base current without manual intervention.
2.  **AI Code Review & Agent Integrations:** Context7 acts as a Model Context Protocol (MCP) server allowing third-party AI tools and agents to query live documentation during their workflows, improving code reviews and AI-generated code comprehension.

Together, these integration methods support continuous documentation accuracy and thorough, context-aware code analysis.

## Supported Integrations

### GitHub Actions
The GitHub Actions integration automates documentation updates by invoking the Context7 `/v1/refresh` API endpoint. Upon a code push or merge event, workflows can trigger Context7 to re-parse the affected libraries, refreshing the documentation context available to all MCP clients and agents.

-   **Use Case:** Automate periodic or event-driven synchronization of Context7 documentation with rapidly evolving repository branches.
-   **Capabilities:** Supports private repo refreshes by supplying a `gitToken`.
-   **Invocation:** REST API POST request to `https://context7.com/api/v1/refresh` with appropriate parameters.
-   **Reference:** For detailed setup and examples, see [GitHub Actions](#20.1).

### CodeRabbit
[CodeRabbit](https://coderabbit.ai) is an AI-powered code review platform that integrates Context7 as an MCP server [docs/integrations/code-rabbit.mdx:7-7](). By configuring Context7 within CodeRabbit's integrations dashboard with an API key (`CONTEXT7_API_KEY`), CodeRabbit can access up-to-date library documentation during reviews [docs/integrations/code-rabbit.mdx:20-30]().

-   **Use Case:** Context-aware automated code reviews validating implementation correctness and API usage against official documentation [docs/integrations/code-rabbit.mdx:57-62]().
-   **Capabilities:** Detects deprecated usage, suggests best practices, and reduces hallucinations in AI code reviewers by grounding them in current library docs.
-   **Setup:** Managed through the CodeRabbit user interface under *Integrations → MCP Servers* [docs/integrations/code-rabbit.mdx:13-16]().
-   **Reference:** For a step-by-step setup and usage guide, see [CodeRabbit](#20.2).

### Other Integrations
Context7 supports integrations with several other AI agent orchestration and development platforms, further enabling rich documentation access:

-   **Mastra:** A TypeScript framework for AI agents, which connects to Context7 via its `MCPClient` class for up-to-date library references.
-   **Tembo:** An orchestration layer for AI engineering workflows with built-in Context7 MCP integration available in the dashboard.
-   **Factory AI:** A coding agent platform using "Droids" to automate development tasks, configurable to query Context7 via CLI or configuration files.

These integrations empower agents and automated systems to base their coding outputs and decisions on certified and current documentation.

-   **Reference:** For setup instructions and operational details, see [Other Integrations](#20.3).

## Integrations Workflow Architecture

The diagram below illustrates how these third-party integrations interface with the Context7 system, bridging repository events and automated AI code reviews to the underlying Context7 API and MCP server infrastructure.

### Integration Interaction Flow

```mermaid
graph TD
    subgraph "CI/CD Platforms"
        GitHubActions["GitHub Actions"]
    end

    subgraph "AI Code Review Platforms"
        CodeRabbit["CodeRabbit"]
        Mastra["Mastra"]
        Tembo["Tembo"]
        FactoryAI["Factory AI"]
    end

    subgraph "Context7 Core Services"
        RefreshAPI["/v1/refresh API"]
        MCPServer["MCP Server"]
        LibraryManagement["Library Management"]
        DocumentationQueryEngine["Documentation Query Engine"]
    end

    GitHubActions -- "POST /v1/refresh" --> RefreshAPI
    RefreshAPI -- "Triggers Re-parse" --> LibraryManagement
    CodeRabbit -- "MCP Tool Calls" --> MCPServer
    Mastra -- "MCP Tool Calls" --> MCPServer
    Tembo -- "MCP Tool Calls" --> MCPServer
    FactoryAI -- "MCP Tool Calls" --> MCPServer
    MCPServer -- "query-docs" --> DocumentationQueryEngine
    LibraryManagement -- "Updates Context" --> DocumentationQueryEngine
```

**Sources:**
- [docs/integrations/code-rabbit.mdx:7-43]()

## Authentication in Integrations

All Context7 integrations utilize the `CONTEXT7_API_KEY` secret for authentication. This key is typically provided as a header in MCP requests or as a configuration variable in the third-party dashboard.

### Authentication Flow Diagram

```mermaid
graph LR
    subgraph "Third-Party Environment"
        Context7APIKey["CONTEXT7_API_KEY Secret"]
    end

    subgraph "Request Transport"
        HTTPHeader["HTTP Header: CONTEXT7_API_KEY"]
    end

    subgraph "Context7 Backend"
        AuthValidator["Auth Validator"]
        QuotaManager["Quota Manager"]
    end

    Context7APIKey --> HTTPHeader
    HTTPHeader --> AuthValidator
    AuthValidator --> QuotaManager
```

**Key Points:**

-   **CodeRabbit:** Requires adding the `CONTEXT7_API_KEY` in the MCP server modal [docs/integrations/code-rabbit.mdx:20-30]().
-   **Mastra:** Injected via `requestInit` headers in the `MCPClient` constructor.
-   **Factory AI:** Configured via `--header` flag in CLI or the `headers` object in `mcp.json`.

**Sources:**
- [docs/integrations/code-rabbit.mdx:20-30]()

## Summary Comparison of Integration Methods

| Aspect | GitHub Actions | CodeRabbit (MCP) | Mastra/Tembo/Factory AI (MCP) |
| :--- | :--- | :--- | :--- |
| **Integration Type** | Push-triggered refresh | Pull-based reviews | Pull-based AI agents |
| **Primary Goal** | Maintain data freshness | Grounded code reviews | Doc-aware coding agents |
| **Method** | REST API POST | MCP HTTP Transport | MCP HTTP Transport |
| **Authentication** | API Key Header | API Key Header | API Key Header |
| **Reference** | [GitHub Actions](#20.1) | [CodeRabbit](#20.2) | [Other Integrations](#20.3) |

---

For detailed step-by-step integration guides and code samples, please refer to the respective child pages:

-   [GitHub Actions](#20.1) — Automate documentation refresh on code push via API
-   [CodeRabbit](#20.2) — Documentation-aware AI code review integration
-   [Other Integrations](#20.3) — Connecting Mastra, Tembo, Factory AI, and others via MCP

**Sources:**
- [docs/integrations/code-rabbit.mdx:7-62]()

---

