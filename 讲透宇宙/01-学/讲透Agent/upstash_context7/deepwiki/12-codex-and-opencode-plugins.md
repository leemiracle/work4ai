<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 12 Codex and OpenCode Plugins · fetched 2026-11-13 -->

# Codex and OpenCode Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [docs/clients/codex.mdx](docs/clients/codex.mdx)
- [docs/clients/opencode.mdx](docs/clients/opencode.mdx)
- [packages/opencode/CHANGELOG.md](packages/opencode/CHANGELOG.md)
- [packages/opencode/README.md](packages/opencode/README.md)
- [packages/opencode/package.json](packages/opencode/package.json)
- [packages/opencode/src/index.ts](packages/opencode/src/index.ts)
- [plugins/codex/context7/.codex-plugin/plugin.json](plugins/codex/context7/.codex-plugin/plugin.json)
- [plugins/codex/context7/.mcp.json](plugins/codex/context7/.mcp.json)
- [plugins/codex/context7/README.md](plugins/codex/context7/README.md)
- [plugins/codex/context7/skills/context7-mcp/SKILL.md](plugins/codex/context7/skills/context7-mcp/SKILL.md)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This section provides a high-level overview of the integration of Context7 with OpenAI Codex and OpenCode coding environments. These plugins allow the Context7 system to supply up-to-date, version-specific library documentation and code examples directly into the LLM-powered coding assistants, significantly enhancing developer workflows by replacing outdated training data with current, authoritative content.

Context7’s approach uses plugin architectures and setup commands to seamlessly inject its documentation lookup capabilities into the Codex and OpenCode ecosystems. This ensures consistent access to precise library documentation across multiple usage surfaces.

---

## Integration with OpenAI Codex

The Context7 Codex plugin connects the popular OpenAI Codex ecosystem—comprising the Codex CLI, Codex Desktop, and Codex Cloud—to Context7’s documentation service through an MCP server. This plugin solves the critical issue of outdated AI assistant training data by fetching real-time library documentation directly from source repositories.

### Key Integration Points

- **Shared Configuration**: The Codex MCP configuration is shared among CLI, Desktop, and IDE extension environments via a common `~/.codex/config.toml` file [docs/clients/codex.mdx:8-10]().
- **Plugin Installation**: Context7 can be installed as a Codex plugin from the marketplace via `codex plugin marketplace add upstash/context7` [plugins/codex/context7/README.md:9-12]().
- **Setup Command**: Users can run `npx ctx7 setup --codex` to automate authentication via OAuth and write configuration to `~/.codex/config.toml` and `AGENTS.md` [docs/clients/codex.mdx:16-20]().
- **MCP Server Connection**: The plugin connects to the hosted MCP server at `https://mcp.context7.com/mcp` [plugins/codex/context7/.mcp.json:1-8]().
- **Skills for Documentation Lookup**: The `context7-mcp` skill activates for setup questions, code generation, or mentions of specific frameworks like React, Prisma, or Next.js [plugins/codex/context7/skills/context7-mcp/SKILL.md:1-4]().

### Codex Surfaces
Context7 integrates across the main Codex environments [docs/clients/codex.mdx:37-47]():
- **Codex CLI**: Local terminal agent configured via `codex mcp add`.
- **Codex Desktop**: Desktop application for macOS and Windows.
- **Codex Cloud**: Web-based agent with configurable internet access for documentation API reachability.

For detailed instructions and examples, see [Codex Plugin](#12.1).

### Codex Integration Architecture
```mermaid
flowchart TB
  subgraph "Natural Language Space"
    UserQuestions["User prompt: 'use context7 for Next.js middleware'"]
  end

  subgraph "OpenAI Codex System"
    CodexCLI["Codex CLI"]
    CodexDesktop["Codex Desktop"]
    CodexCloud["Codex Cloud"]
    CodexConfig["~/.codex/config.toml"]
    CodexPlugin["Context7 Codex Plugin"]
  end

  subgraph "Context7 Code Entity Space"
    MCPServer["@upstash/context7-mcp (MCP Server)"]
    Skills["context7-mcp skill (plugins/codex/context7/skills/)"]
    API["https://mcp.context7.com/mcp"]
  end

  UserQuestions --> CodexCLI
  UserQuestions --> CodexDesktop
  UserQuestions --> CodexCloud

  CodexCLI -. "reads" .-> CodexConfig
  CodexDesktop -. "reads" .-> CodexConfig
  CodexCloud -. "configured via portal" .-> CodexPlugin

  CodexConfig --> CodexPlugin
  CodexPlugin --> MCPServer
  MCPServer --> API
  MCPServer --> Skills
```
Sources: [docs/clients/codex.mdx:6-129](), [plugins/codex/context7/README.md:1-77](), [plugins/codex/context7/.mcp.json:1-8](), [plugins/codex/context7/skills/context7-mcp/SKILL.md:1-54](), [plugins/codex/context7/.codex-plugin/plugin.json:1-32]()

---

## Integration with OpenCode

Context7 integrates with OpenCode to supply fresh and accurate code examples during coding sessions, bypassing stale training data [docs/clients/opencode.mdx:6-7](). This integration is facilitated by the `@upstash/context7-opencode` package, which provides both v1 and v2 plugin entrypoints for OpenCode.

### Key Integration Points

- **Setup Command**: Run `npx ctx7 setup --opencode` to configure API keys and install skills [docs/clients/opencode.mdx:16-18]().
- **Plugin Installation**: The `@upstash/context7-opencode` package can be installed as an OpenCode plugin, bundling the MCP server and a `context7-mcp` skill [docs/clients/opencode.mdx:22-32]().
- **Skill Installation**: A skill is installed that triggers automatically when asking about libraries, or can be invoked with "use context7" [docs/clients/opencode.mdx:123-131]().
- **Config Files**: Supports project-level `opencode.json` for project-specific API keys and settings [docs/clients/opencode.mdx:73-89]().
- **Agent Rules**: Instructions can be added to `AGENTS.md` to ensure the agent uses Context7 for all documentation searches [docs/clients/opencode.mdx:141-145]().
- **API Key Resolution**: The plugin can resolve API keys from `CONTEXT7_API_KEY` environment variable or `apiKey` option in `opencode.json` [packages/opencode/src/index.ts:28-30]().

For more in-depth instructions, manual install options, and usage notes, see [OpenCode Integration](#12.2). Details on the plugin package internals are available in [@upstash/context7-opencode Package](#12.3).

### OpenCode Data Flow
```mermaid
flowchart TB
  subgraph "Natural Language Space"
    UserRequest["User prompt: 'use context7 for Supabase auth methods'"]
  end

  subgraph "OpenCode System"
    OpenCodeClient["OpenCode IDE/CLI"]
    OpencodeConfig["opencode.json (project-level config)"]
    AgentsMD["AGENTS.md (rules)"]
  end

  subgraph "Context7 Code Entity Space"
    OpencodePluginPackage["@upstash/context7-opencode"]
    MCPServer["MCP Server (mcpServerConfig)"]
    Skills["context7-mcp skill"]
    API["https://mcp.context7.com/mcp"]
  end

  UserRequest --> OpenCodeClient

  OpenCodeClient -->|Reads config| OpencodeConfig
  OpenCodeClient -->|Reads rules| AgentsMD
  OpencodeConfig --> OpencodePluginPackage
  OpencodePluginPackage --> MCPServer
  OpencodePluginPackage --> Skills
  MCPServer --> API
```
Sources: [docs/clients/opencode.mdx:1-77](), [packages/opencode/src/index.ts:32-41]()

---

## Summary

Both Codex and OpenCode leverage the MCP protocol to provide real-time, version-specific documentation [plugins/codex/context7/.codex-plugin/plugin.json:19-22]().

| Feature | Codex Plugin | OpenCode Integration |
| :--- | :--- | :--- |
| **Setup Command** | `npx ctx7 setup --codex` | `npx ctx7 setup --opencode` |
| **Auth** | OAuth Device Flow / API Key | OAuth / API Key |
| **Config File** | `~/.codex/config.toml` | `opencode.json` |
| **Skill Trigger** | Automatic & "use context7" | Automatic & "use context7" |
| **Surfaces** | CLI, Desktop, Cloud | IDE, CLI |

Sources: [docs/clients/codex.mdx:16-20](), [docs/clients/opencode.mdx:16-18](), [plugins/codex/context7/README.md:34-35]()

---

## Appendix: Tool Execution Workflow

This diagram illustrates how the natural language prompts are bridged to the specific code tools within the Context7 MCP server.

```mermaid
stateDiagram-v2
  [*] --> UserPrompt
  state "Natural Language Space" {
    UserPrompt: "Prompt: 'how to use Next.js 15 middleware'"
  }

  state "MCP Tool Execution (Code Entity Space)" {
    UserPrompt --> resolveLibraryId
    resolveLibraryId: resolve-library-id(libraryName="Next.js", query="...")
    
    resolveLibraryId --> queryDocs
    queryDocs: query-docs(libraryId="/vercel/next.js", query="middleware")
    
    queryDocs --> documentationResult
  }

  state "Result Integration" {
    documentationResult --> UserResponse: "Incorporates code snippets"
  }
```
Sources: [plugins/codex/context7/skills/context7-mcp/SKILL.md:19-43](), [plugins/codex/context7/README.md:38-55]()

---

