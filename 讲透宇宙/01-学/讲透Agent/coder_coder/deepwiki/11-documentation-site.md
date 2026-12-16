<!-- source: DeepWiki mcp.deepwiki.com · repo coder/coder · page 11 Documentation Site · fetched 2026-11-13 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [coderd/mcp.go](coderd/mcp.go)
- [coderd/mcp_internal_test.go](coderd/mcp_internal_test.go)
- [coderd/mcp_test.go](coderd/mcp_test.go)
- [codersdk/mcp.go](codersdk/mcp.go)
- [docs/ai-coder/agents/architecture.md](docs/ai-coder/agents/architecture.md)
- [docs/ai-coder/agents/getting-started.md](docs/ai-coder/agents/getting-started.md)
- [docs/ai-coder/agents/index.md](docs/ai-coder/agents/index.md)
- [docs/ai-coder/agents/licensing-usage.md](docs/ai-coder/agents/licensing-usage.md)
- [docs/ai-coder/agents/models.md](docs/ai-coder/agents/models.md)
- [docs/ai-coder/agents/platform-controls/git-providers.md](docs/ai-coder/agents/platform-controls/git-providers.md)
- [docs/ai-coder/agents/platform-controls/index.md](docs/ai-coder/agents/platform-controls/index.md)
- [docs/ai-coder/agents/platform-controls/mcp-servers.md](docs/ai-coder/agents/platform-controls/mcp-servers.md)
- [docs/ai-coder/agents/platform-controls/template-optimization.md](docs/ai-coder/agents/platform-controls/template-optimization.md)
- [docs/ai-coder/agents/tasks-to-chats-migration.md](docs/ai-coder/agents/tasks-to-chats-migration.md)
- [docs/manifest.json](docs/manifest.json)

</details>



## Purpose and scope

This page maps the documentation in `docs/`: how the navigation manifest points to Markdown pages, where to find user and administrator guides, and how the Coder Agents material relates to the codebase. It is a parent-page overview; for details, see [Docs Authoring and Checks](#11.1) and [Admin and User Guide Content](#11.2). [docs/manifest.json:1-29]()

Sources: [docs/manifest.json:1-29]()

---

## Documentation Structure and Manifest

`docs/manifest.json` describes site navigation as route entries with titles, descriptions, paths, and nested children. Some entries also specify icons. The visible beginning of the manifest includes “About,” “Quickstart,” and “Install,” with nested support, template-customization, and deployment topics. [docs/manifest.json:1-29]()[docs/manifest.json:55-69]()

| Manifest field | Role |
|---|---|
| `title` | Route name, such as “About” or “Quickstart.” [docs/manifest.json:5-7]()[docs/manifest.json:25-28]() |
| `description` | Short summary of the route. [docs/manifest.json:5-7]() |
| `path` | Relative path to the Markdown source. [docs/manifest.json:5-8]() |
| `icon_path` | Icon asset path, when present. [docs/manifest.json:5-8]() |
| `children` | Nested routes that organize related pages. [docs/manifest.json:9-21]() |

The manifest is the navigation-level map; the Markdown files provide the page content. Authoring checks and manifest conventions are covered in [Docs Authoring and Checks](#11.1). [docs/manifest.json:1-21]()

### Documentation Manifest Structure

```mermaid
graph TD
    Manifest["docs/manifest.json"] --> Routes["routes"]
    Routes --> Route["route entry"]
    Route --> Title["title"]
    Route --> Description["description"]
    Route --> Path["path"]
    Route --> IconPath["icon_path"]
    Route --> Children["children"]
    Children --> NestedRoute["nested route entry"]
```

Sources: [docs/manifest.json:1-21]()

---

## Docs Authoring and Checks

The manifest connects navigation entries to Markdown sources. The authoring and validation topics—including redirects, style guides, checks, previews, deployment, and offline rendering—are grouped in [Docs Authoring and Checks](#11.1). [docs/manifest.json:1-29]()

Sources: [docs/manifest.json:1-29]()

---

## Offline Documentation

The installation navigation includes an air-gapped deployments guide, which documents disconnected deployment scenarios. The offline documentation renderer and its workflow are covered in [Docs Authoring and Checks](#11.1). [docs/manifest.json:101-121]()

Sources: [docs/manifest.json:101-121]()

---

## Admin and User Guide Content

The manifest’s visible routes point readers to quickstart and installation material, including template customization, deployment planning, prerequisites, and control-plane installation. [docs/manifest.json:25-29]()[docs/manifest.json:55-69]()[docs/manifest.json:101-145]() The Coder Agents guides add user-facing workflow and architecture topics, alongside administrator controls for providers, models, templates, and MCP servers. [docs/ai-coder/agents/index.md:5-11]()[docs/ai-coder/agents/platform-controls/index.md:31-50]()[docs/ai-coder/agents/platform-controls/index.md:93-120]()

For a topic-by-topic map of administration, user workflows, AI coding, and generated references, see [Admin and User Guide Content](#11.2).

Sources: [docs/manifest.json:25-29](), [docs/manifest.json:55-69](), [docs/manifest.json:101-145](), [docs/ai-coder/agents/index.md:5-11](), [docs/ai-coder/agents/platform-controls/index.md:31-50](), [docs/ai-coder/agents/platform-controls/index.md:93-120]()

---

## AI-Related Documentation Structure

The Coder Agents documentation covers the agent’s control-plane architecture, setup, model configuration, and platform controls. [docs/ai-coder/agents/index.md:5-11]()[docs/ai-coder/agents/architecture.md:9-21]()[docs/ai-coder/agents/getting-started.md:29-55]()[docs/ai-coder/agents/models.md:5-10]()[docs/ai-coder/agents/platform-controls/index.md:31-50]() The guides also connect concepts to API surfaces: for example, the MCP server configuration guide describes organization-scoped administration, and `coderd/mcp.go` documents the corresponding list route and handler. [docs/ai-coder/agents/platform-controls/mcp-servers.md:5-19]()[coderd/mcp.go:147-159]()

### AI Documentation Hierarchy

```mermaid
graph TD
    Agents["Coder Agents guide"] --> Architecture["docs/ai-coder/agents/architecture.md"]
    Agents --> GettingStarted["docs/ai-coder/agents/getting-started.md"]
    Agents --> Models["docs/ai-coder/agents/models.md"]
    Agents --> Controls["docs/ai-coder/agents/platform-controls/index.md"]
    Controls --> TemplateOptimization["docs/ai-coder/agents/platform-controls/template-optimization.md"]
    Controls --> MCPServers["docs/ai-coder/agents/platform-controls/mcp-servers.md"]
    Agents --> Migration["docs/ai-coder/agents/tasks-to-chats-migration.md"]
```

Sources: [docs/ai-coder/agents/index.md:1-11](), [docs/ai-coder/agents/architecture.md:1-9](), [docs/ai-coder/agents/getting-started.md:1-7](), [docs/ai-coder/agents/models.md:1-10](), [docs/ai-coder/agents/platform-controls/index.md:1-16](), [docs/ai-coder/agents/platform-controls/template-optimization.md:1-11](), [docs/ai-coder/agents/platform-controls/mcp-servers.md:1-11](), [docs/ai-coder/agents/tasks-to-chats-migration.md:1-11]()

---

## Relation: Natural Language Concepts and Code Entities

These diagrams connect documentation topics to code paths and API symbols. They provide search starting points for moving from a guide’s terminology to implementation.

### Natural Language to Code Entity Bridge: Workspace Access

```mermaid
graph LR
    AgentWorkspaceAccess["agent reaches workspace"] --> ArchitectureGuide["docs/ai-coder/agents/architecture.md"]
    ArchitectureGuide --> SameConnection["same Tailnet tunnel"]
    SameConnection --> WorkspaceDaemon["workspace daemon HTTP API"]
    ArchitectureGuide --> ControlPlaneLoop["control plane agent loop"]
```

Sources: [docs/ai-coder/agents/architecture.md:25-45]()

### Natural Language to Code Entity Bridge: MCP Configuration

```mermaid
graph LR
    MCPAdministration["MCP server configuration"] --> MCPGuide["docs/ai-coder/agents/platform-controls/mcp-servers.md"]
    MCPGuide --> Route["GET /api/v2/organizations/{organization}/mcp-servers"]
    Route --> Handler["API.listMCPServerConfigs"]
    Handler --> SourceFile["coderd/mcp.go"]
    SDK["codersdk.Client.MCPServerOAuth2ConnectURL"] --> OAuthRoute["/api/v2/organizations/{organization}/mcp-servers/{id}/oauth2/connect"]
```

Sources: [docs/ai-coder/agents/platform-controls/mcp-servers.md:5-19](), [coderd/mcp.go:147-159](), [codersdk/mcp.go:12-20]()

---

## Summary

`docs/manifest.json` maps navigation routes to Markdown sources and nested pages; its visible top-level entries include introductory, quickstart, and installation material. [docs/manifest.json:1-29]()[docs/manifest.json:55-69]() The Coder Agents guides cover architecture and platform controls, with API links such as the MCP configuration route documented in `coderd/mcp.go`. [docs/ai-coder/agents/architecture.md:9-21]()[docs/ai-coder/agents/platform-controls/index.md:93-120]()[coderd/mcp.go:147-159]()

For details, see the child pages:

- [Docs Authoring and Checks](#11.1) — Manifest and redirects, style guides, checks, preview and deployment workflows, and offline docs.
- [Admin and User Guide Content](#11.2) — Administrator and user guides, AI coding agent documentation, and generated reference sections.

Sources: [docs/manifest.json:1-29](), [docs/manifest.json:55-69](), [docs/ai-coder/agents/architecture.md:9-21](), [docs/ai-coder/agents/platform-controls/index.md:93-120](), [coderd/mcp.go:147-159]()

---

