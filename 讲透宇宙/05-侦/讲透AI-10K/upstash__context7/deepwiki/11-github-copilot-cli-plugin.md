<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 11 GitHub Copilot CLI Plugin · fetched 2026-11-19 -->

# GitHub Copilot CLI Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/plugin/marketplace.json](.github/plugin/marketplace.json)
- [docs/clients/copilot-cli.mdx](docs/clients/copilot-cli.mdx)
- [plugins/copilot/context7/.mcp.json](plugins/copilot/context7/.mcp.json)
- [plugins/copilot/context7/README.md](plugins/copilot/context7/README.md)
- [plugins/copilot/context7/plugin.json](plugins/copilot/context7/plugin.json)

</details>



The Context7 GitHub Copilot CLI Plugin provides a comprehensive integration for accessing up-to-date documentation directly within the Copilot CLI environment. It addresses the common challenge of AI coding assistants relying on outdated training data by fetching current documentation from source repositories. This plugin includes an MCP server, skills for automated lookups, a dedicated agent for focused research, and commands for manual queries.

This page provides a high-level overview of the plugin's features and how it integrates with GitHub Copilot CLI. For detailed installation instructions, skill configurations, and command usage, please refer to the child pages.

Sources:
- [plugins/copilot/context7/README.md:1-13]()
- [plugins/copilot/context7/plugin.json:1-15]()

## Installation

Installing the Context7 plugin for GitHub Copilot CLI involves adding the Upstash marketplace and then installing the `context7` plugin. This process makes the Context7 MCP server, skills, agents, and commands available within your Copilot CLI environment. An API key is recommended for personalized usage and higher rate limits, which can be set as an environment variable `CONTEXT7_API_KEY`.

For detailed installation steps and API key configuration, see [Installation](#11.1).

Sources:
- [plugins/copilot/context7/README.md:14-33]()
- [.github/plugin/marketplace.json:1-18]()
- [plugins/copilot/context7/.mcp.json:1-11]()

## Skills and Agents

The Context7 plugin enhances GitHub Copilot CLI with intelligent skills and agents designed to streamline documentation retrieval. It includes an auto-triggering skill that automatically performs documentation lookups when you inquire about libraries. Additionally, a dedicated `docs-researcher` agent is provided for focused documentation queries, allowing you to keep your main conversation context clean.

### Context7 Plugin Architecture for Copilot CLI

```mermaid
graph TD
    User[("User in Copilot CLI")] --> CopilotCLI["GitHub Copilot CLI"]
    CopilotCLI --> |"Triggers"| Context7Plugin["Context7 Plugin"]
    Context7Plugin --> MCPServer["MCP Server (context7)"]
    MCPServer --> |"Uses tools"| Context7Service["Context7 Documentation Service"]

    subgraph Context7PluginComponents ["Context7 Plugin Components"]
        MCPServer
        Skills["context7-mcp (SKILL.md)"]
        Agents["docs-researcher (docs-researcher.agent.md)"]
        Commands["Commands (/context7:docs)"]
    end

    Skills --> |"Calls query-docs"| Context7Service
    Agents --> |"Calls resolve-library-id & query-docs"| Context7Service
    Commands --> |"Calls query-docs"| Context7Service

    Context7Service --> |"Returns documentation"| Agents
    Context7Service --> |"Returns documentation"| Skills
    Context7Service --> |"Returns documentation"| Commands

    Agents --> |"Presents focused answer"| CopilotCLI
    Skills --> |"Augments context"| CopilotCLI
    Commands --> |"Displays docs"| CopilotCLI
```
Sources:
- [plugins/copilot/context7/README.md:10-11]()
- [plugins/copilot/context7/plugin.json:11-12]()
- [docs/clients/copilot-cli.mdx:29-31]()

### `docs-researcher` Agent Workflow

The `docs-researcher` agent is a specialized component within the Context7 plugin. Its primary role is to fetch relevant library and framework documentation without cluttering the main conversation. It follows a structured process: identifying the library, resolving its Context7 ID using `resolve-library-id`, selecting the best match, fetching documentation with `query-docs`, and finally, returning a concise, actionable answer with code examples. This agent is particularly useful when you need to perform a focused lookup and want to keep the primary AI context clean.

```mermaid
graph TD
    UserQuery["User Query (e.g., 'Supabase auth methods')"] --> DocsResearcherAgent["docs-researcher agent"]

    DocsResearcherAgent --> |"1. Identify Library"| LibraryName[("Library Name (e.g., 'Supabase')")]
    DocsResearcherAgent --> |"2. Call resolve-library-id"| ResolveLibraryIdTool["resolve-library-id tool"]

    ResolveLibraryIdTool --> |"Input: libraryName, query"| Context7Backend["Context7 Backend"]
    Context7Backend --> |"Output: { id: '/supabase/supabase', ... }"| ResolvedLibraryId[("Resolved Library ID")]

    DocsResearcherAgent --> |"3. Select Best Match"| ResolvedLibraryId
    DocsResearcherAgent --> |"4. Call query-docs"| QueryDocsTool["query-docs tool"]

    QueryDocsTool --> |"Input: libraryId, query"| Context7Backend
    Context7Backend --> |"Output: Relevant documentation snippets"| DocumentationSnippets[("Documentation Snippets")]

    DocsResearcherAgent --> |"5. Summarize & Return"| FinalAnswer["Concise Answer with Code Examples"]
    FinalAnswer --> CopilotCLI["GitHub Copilot CLI"]
```
Sources:
- [plugins/copilot/context7/README.md:35-52]()
- [docs/clients/copilot-cli.mdx:79-84]()

For more details on the auto-trigger skill and the `docs-researcher` agent, see [Skills and Agents](#11.2).

## Commands

The Context7 plugin provides a `/context7:docs` command for manual documentation queries within the GitHub Copilot CLI. This command allows users to explicitly request documentation for a specific library and query, offering fine-grained control over documentation retrieval. It supports specifying library IDs, including version pinning (e.g., `/vercel/next.js/v15.1.8`), for precise results.

Example usage:
- `/context7:docs react hooks`
- `/context7:docs next.js authentication`
- `/context7:docs /vercel/next.js app router`

For detailed usage of the `/context7:docs` command, see [Commands](#11.3).

Sources:
- [plugins/copilot/context7/README.md:12]()
- [plugins/copilot/context7/README.md:63-66]()
- [plugins/copilot/context7/plugin.json:13]()
- [docs/clients/copilot-cli.mdx:93-119]()

---

