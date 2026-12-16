<!-- source: DeepWiki mcp.deepwiki.com · repo anthropics/claude-plugins-official · page 6 External Plugins · fetched 2026-11-22 -->

# External Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [external_plugins/context7/.claude-plugin/plugin.json](external_plugins/context7/.claude-plugin/plugin.json)
- [external_plugins/context7/.mcp.json](external_plugins/context7/.mcp.json)
- [external_plugins/context7/README.md](external_plugins/context7/README.md)
- [external_plugins/firebase/.claude-plugin/plugin.json](external_plugins/firebase/.claude-plugin/plugin.json)
- [external_plugins/github/.claude-plugin/plugin.json](external_plugins/github/.claude-plugin/plugin.json)
- [external_plugins/gitlab/.claude-plugin/plugin.json](external_plugins/gitlab/.claude-plugin/plugin.json)
- [external_plugins/laravel-boost/.claude-plugin/plugin.json](external_plugins/laravel-boost/.claude-plugin/plugin.json)

</details>



## Purpose and Scope

This page introduces the external plugin ecosystem: plugins maintained by third parties that connect Claude Code to development tools and services. The examples in the available repository files include GitHub, GitLab, Firebase, Laravel Boost, and Context7. For category details, see [Overview and Categories](#6.1) and the linked child pages below. [external_plugins/github/.claude-plugin/plugin.json:1-7]()

Sources: [external_plugins/github/.claude-plugin/plugin.json:1-7](), [external_plugins/gitlab/.claude-plugin/plugin.json:1-7](), [external_plugins/firebase/.claude-plugin/plugin.json:1-7](), [external_plugins/laravel-boost/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/.claude-plugin/plugin.json:1-7]()

## Overview and Categories

The provided plugin manifests identify plugins by `name`, describe their purpose, and name their contributing organization through `author`. Examples include GitHub’s `github` plugin, Google’s `firebase` plugin, and Upstash’s `context7` plugin. These examples span development, project management, infrastructure and services, and database/backend use cases. [external_plugins/github/.claude-plugin/plugin.json:1-7]()

For details on submission, review, and categorization, see [Overview and Categories](#6.1).

Sources: [external_plugins/github/.claude-plugin/plugin.json:1-7](), [external_plugins/firebase/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/.claude-plugin/plugin.json:1-7]()

| Category | Examples in the provided files | Child page |
|---|---|---|
| Development tools | GitHub, GitLab, Laravel Boost, Context7 | [Development Tools](#6.2) |
| Project management | GitHub and GitLab issue and repository workflows | [Project Management](#6.3) |
| Infrastructure & services | Firebase hosting and cloud functions | [Infrastructure & Services](#6.4) |
| Databases & backend | Firebase Firestore | [Databases & Backend](#6.5) |

Sources: [external_plugins/github/.claude-plugin/plugin.json:1-7](), [external_plugins/gitlab/.claude-plugin/plugin.json:1-7](), [external_plugins/laravel-boost/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/.claude-plugin/plugin.json:1-7](), [external_plugins/firebase/.claude-plugin/plugin.json:1-7]()

## Development Tools

Development plugins connect Claude Code to repository platforms, framework-specific workflows, and documentation services. The listed examples include GitHub and GitLab integrations, Laravel Boost’s Laravel toolkit, and Context7’s hosted documentation lookup. [external_plugins/github/.claude-plugin/plugin.json:1-7]()

For details on these and other coding integrations, see [Development Tools](#6.2).

Sources: [external_plugins/github/.claude-plugin/plugin.json:1-7](), [external_plugins/gitlab/.claude-plugin/plugin.json:1-7](), [external_plugins/laravel-boost/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/README.md:7-11]()

## Project Management

Some development-platform integrations also support project work tracking. The GitHub and GitLab plugin descriptions include issue management alongside repository and code-review workflows. [external_plugins/github/.claude-plugin/plugin.json:1-7]()

For details on work-tracking integrations, see [Project Management](#6.3).

Sources: [external_plugins/github/.claude-plugin/plugin.json:1-7](), [external_plugins/gitlab/.claude-plugin/plugin.json:1-7]()

## Infrastructure & Services

External plugins also connect Claude Code to service platforms. The Firebase plugin description covers hosting and cloud functions as well as authentication, storage, and Firestore. [external_plugins/firebase/.claude-plugin/plugin.json:1-7]()

For details on deployment, monitoring, and other service integrations, see [Infrastructure & Services](#6.4).

Sources: [external_plugins/firebase/.claude-plugin/plugin.json:1-7]()

## Databases & Backend

Backend integrations give Claude Code access to service areas such as Firebase’s Firestore database, authentication, cloud functions, hosting, and storage. [external_plugins/firebase/.claude-plugin/plugin.json:1-7]()

For details on database and backend service plugins, see [Databases & Backend](#6.5).

Sources: [external_plugins/firebase/.claude-plugin/plugin.json:1-7]()

## Integration Architecture

The available examples show plugins using manifest metadata to identify the integration and, in Context7’s case, an `.mcp.json` configuration to connect to a remote MCP endpoint. Context7 documents two available tools, `resolve-library-id` and `query-docs`. [external_plugins/context7/.claude-plugin/plugin.json:1-7]()

Sources: [external_plugins/context7/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/.mcp.json:1-8](), [external_plugins/context7/README.md:7-11]()

### Natural Language to Code Entity Mapping: Context7

A request for current library documentation maps to the `context7` plugin and its documented tool names. The README describes `resolve-library-id` as finding library identifiers and versions, and `query-docs` as fetching relevant documentation. [external_plugins/context7/README.md:7-11]()

**Diagram: Context7 Documentation Lookup**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Request["Ask about a library or version"]
    end

    subgraph CodeEntities["Code Entity Space"]
        Plugin["external_plugins/context7/.claude-plugin/plugin.json"]
        MCPConfig["external_plugins/context7/.mcp.json"]
        Server["mcpServers.context7"]
        Resolve["resolve-library-id"]
        Query["query-docs"]
    end

    Request --> Plugin
    Plugin --> MCPConfig
    MCPConfig --> Server
    Server --> Resolve
    Server --> Query
```

Sources: [external_plugins/context7/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/.mcp.json:1-8](), [external_plugins/context7/README.md:7-11]()

### Natural Language to Code Entity Mapping: Remote MCP Endpoint

The Context7 configuration declares an HTTP MCP server named `context7` with a URL at `https://mcp.context7.com/mcp?client=claude-code-plugin`. Its README describes using the tools to retrieve documentation and code examples, with an optional `CONTEXT7_API_KEY` environment variable. [external_plugins/context7/.mcp.json:1-8]()

**Diagram: Context7 Remote Server Path**

```mermaid
flowchart LR
    subgraph NaturalLanguage["Natural Language Space"]
        Question["Request version-specific library documentation"]
    end

    subgraph CodeEntities["Code Entity Space"]
        Config["external_plugins/context7/.mcp.json"]
        Server["mcpServers.context7"]
        Type["type: http"]
        URL["url: mcp.context7.com/mcp"]
        Env["CONTEXT7_API_KEY"]
        Tools["resolve-library-id and query-docs"]
    end

    Question --> Config
    Config --> Server
    Server --> Type
    Server --> URL
    URL --> Tools
    Env -. "Optional authentication" .-> Server
```

Sources: [external_plugins/context7/.mcp.json:1-8](), [external_plugins/context7/README.md:7-21]()

## Trust and Security

Plugin manifests identify their authors, and the Context7 README describes optional authentication using `CONTEXT7_API_KEY`. It says the plugin can connect anonymously, with anonymous rate limits, or use the key from the environment when configured. [external_plugins/context7/.claude-plugin/plugin.json:1-7]()

Sources: [external_plugins/context7/.claude-plugin/plugin.json:1-7](), [external_plugins/context7/README.md:12-21]()

---

