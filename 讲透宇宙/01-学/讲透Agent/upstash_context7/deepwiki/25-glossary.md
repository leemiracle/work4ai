<!-- source: DeepWiki mcp.deepwiki.com · repo upstash/context7 · page 25 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.env.example](.env.example)
- [README.md](README.md)
- [docs/clients/pi.mdx](docs/clients/pi.mdx)
- [docs/resources/all-clients.mdx](docs/resources/all-clients.mdx)
- [i18n/README.ko.md](i18n/README.ko.md)
- [package.json](package.json)
- [packages/cli/README.md](packages/cli/README.md)
- [packages/cli/src/__tests__/agent-command-registry.test.ts](packages/cli/src/__tests__/agent-command-registry.test.ts)
- [packages/cli/src/__tests__/remove.test.ts](packages/cli/src/__tests__/remove.test.ts)
- [packages/cli/src/__tests__/setup.test.ts](packages/cli/src/__tests__/setup.test.ts)
- [packages/cli/src/commands/remove.ts](packages/cli/src/commands/remove.ts)
- [packages/cli/src/commands/setup.ts](packages/cli/src/commands/setup.ts)
- [packages/cli/src/setup/agents.ts](packages/cli/src/setup/agents.ts)
- [packages/cli/src/setup/mcp-writer.ts](packages/cli/src/setup/mcp-writer.ts)
- [packages/cli/src/setup/toml-editor.ts](packages/cli/src/setup/toml-editor.ts)
- [packages/mcp/README.md](packages/mcp/README.md)
- [packages/mcp/src/index.ts](packages/mcp/src/index.ts)
- [packages/mcp/src/lib/encryption.ts](packages/mcp/src/lib/encryption.ts)
- [packages/mcp/src/lib/mcp-body-error-handler.ts](packages/mcp/src/lib/mcp-body-error-handler.ts)
- [packages/mcp/src/lib/subscriptions.ts](packages/mcp/src/lib/subscriptions.ts)
- [packages/mcp/test/encryption.test.ts](packages/mcp/test/encryption.test.ts)
- [packages/mcp/test/integration.test.ts](packages/mcp/test/integration.test.ts)
- [packages/mcp/test/subscriptions.test.ts](packages/mcp/test/subscriptions.test.ts)
- [packages/sdk/README.md](packages/sdk/README.md)
- [packages/sdk/src/client.test.ts](packages/sdk/src/client.test.ts)
- [packages/sdk/src/client.ts](packages/sdk/src/client.ts)
- [packages/sdk/src/client.types.test.ts](packages/sdk/src/client.types.test.ts)
- [packages/sdk/src/commands/command.ts](packages/sdk/src/commands/command.ts)
- [packages/sdk/src/commands/index.ts](packages/sdk/src/commands/index.ts)
- [packages/sdk/src/commands/search/index.ts](packages/sdk/src/commands/search/index.ts)
- [packages/sdk/src/commands/types.ts](packages/sdk/src/commands/types.ts)
- [packages/sdk/src/http/index.ts](packages/sdk/src/http/index.ts)
- [packages/sdk/src/http/types.ts](packages/sdk/src/http/types.ts)

</details>



This glossary defines codebase-specific terms, jargon, and abbreviations used throughout the Context7 platform. It is intended to help onboarding engineers navigate the monorepo and understand the underlying data models and communication protocols.

## Core Concepts

### Library ID
A unique identifier for a documentation project within Context7.
- **Format**: Usually `/owner/repo` (GitHub repos), optionally with version `/owner/repo/version` or `/owner/repo@version`. Examples: `/vercel/next.js`, `/vercel/next.js@v15.1.8`.
- **Usage**: Serves as a primary key for retrieving documentation context in MCP tools and public API calls.
- **Implementation Detail**: The `libraryId` parameter is required in the `query-docs` MCP tool and Context7 public API endpoints such as `/v2/context`.
- **References**: [README.md:68-71](), [README.md:103-104]()

### Skill
An AI-focused package composed of prompts and configuration files that guide coding assistants on how to interact with Context7.
- **Purpose**: Skills automate documentation lookups, assist with query formulation, or enable commands via CLI and IDE integrations.
- **Installation Targets**: Skills can be installed per IDE under specific directories:
  - `.cursor/skills` (Cursor IDE)
  - `.claude/skills` (Claude Code IDE)
  - `.agents/skills` (Universal agents like Copilot, Gemini CLI, OpenCode)
  - `.agent/skills` (Antigravity)
- **Universal Skill Standard**: The `.agents/skills` directory serves as a universal installation point covering multiple agents.
- **CLI Relation**: The `ctx7 setup` command automatically installs the appropriate skill for the chosen agent.
- **References**: [README.md:41-42](), [packages/cli/src/setup/agents.ts:142-146](), [packages/cli/src/setup/agents.ts:171-175](), [packages/cli/src/setup/agents.ts:205-209]()

### Documentation Context (Context)
The assembled set of relevant documentation snippets delivered by Context7 in response to a query.
- **Components**:
  - `codeSnippets`: Code examples with metadata such as title, language, and tokens.
  - `infoSnippets`: Informational text snippets, sometimes breadcrumbed.
- **Data Flow**: The MCP server queries the public API `/v2/context` endpoint, which returns this structured context for LLM consumption.
- **Usage**: This context is injected directly into LLM prompts to enhance code completions and reduce hallucinations.
- **References**: [packages/mcp/src/index.ts:12-13](), [packages/mcp/src/index.ts:20](), [packages/mcp/src/index.ts:200-201]()

---

## Technical Terms & Components

### MCP (Model Context Protocol)
An open protocol enabling large language model (LLM) clients (agents) to communicate with external "tools" via a standard interface. Context7 implements MCP to provide native in-IDE code documentation lookup functionality.
- **Server Implementation**:
  - Uses `McpServer` class from the `@modelcontextprotocol/server` package.
  - Supports two core tools: `resolve-library-id` and `query-docs`.
- **Transports**: Supports both `stdio` (local) and `http` (remote) transports.
- **Request Context**: Uses Node.js `AsyncLocalStorage` to maintain client context (like API keys) across async calls.
- **References**: [packages/mcp/src/index.ts:6-10](), [packages/mcp/src/index.ts:114]()

### MCP Tools
- **resolve-library-id**: Resolves a natural language library name and user query into Context7-compatible library IDs, including metadata such as description, reputation, and benchmark scores.
- **query-docs**: Retrieves documentation context (code snippets and info snippets) for a provided `libraryId` and user query.
- **Invocation**: MCP clients call these tools in sequence for a two-phase workflow: first get the library ID, then fetch documentation.
- **References**: [README.md:107-114](), [packages/mcp/src/index.ts:31](), [packages/mcp/src/index.ts:183-184]()

### Transport Layer
Context7 MCP server supports two communication channels:
- **Stdio**: Uses standard input/output streams for local clients (e.g., `npx @upstash/context7-mcp`). It is initialized using `StdioServerTransport`.
- **HTTP**: Uses HTTP(s) for remote clients (e.g., `https://mcp.context7.com/mcp`). Implemented using `StreamableHTTPServerTransport` to stream responses.
- **Configuration**: Controlled via the `--transport` CLI flag.
- **References**: [packages/mcp/src/index.ts:4-5](), [packages/mcp/src/index.ts:68-70]()

### AsyncLocalStorage (Request Context)
Node.js `AsyncLocalStorage` is used to store and access client-specific context (like API key, client info, session ID) through asynchronous chains without explicitly passing them in function arguments.
- **Role**: Keeps the MCP tool handlers aware of the current request's client context.
- **Usage**: Instantiated as `requestContext` and accessed via `getClientContext()` function.
- **References**: [packages/mcp/src/index.ts:114](), [packages/mcp/src/index.ts:127-142]()

---

## Data Structures

| Term | Code Entity | Description |
| :--- | :--- | :--- |
| **CodeSnippet** | `CodeSnippet` | Block of code with metadata like `codeTitle`, `codeLanguage`, and a list of code examples. [packages/sdk/src/client.ts:100-106]() |
| **InfoSnippet** | `InfoSnippet` | Text snippet containing documentation with optional breadcrumb and token metadata. [packages/sdk/src/client.ts:108-112]() |
| **LibrarySearchResult** | `LibrarySearchResult` | Represents a search result for a library, with fields like `id`, `title`, `trustScore`, and `benchmarkScore`. [packages/sdk/src/client.ts:60-70]() |
| **ContextResponse** | `ContextResponse` | The full response structure containing arrays of code and info snippets. [packages/sdk/src/client.ts:114-117]()
| **AuthOptions** | `AuthOptions` | Defines authentication modes for CLI setup: `api-key`, `oauth`, or `none`. [packages/cli/src/setup/agents.ts:7-9]()

Sources:
- [packages/sdk/src/client.ts:60-117]()
- [packages/cli/src/setup/agents.ts:7-9]()

---

## System Architecture Mapping

This section provides visualization bridging the natural language concepts to concrete codebase entities.

### Documentation Retrieval Flow
Shows the processing path of a user's natural language query through the MCP server into Context7 backend APIs.

```mermaid
graph TD
    User["User Prompt"] -- "query" --> McpServer["McpServer (packages/mcp/src/index.ts)"]
    
    subgraph "MCP Tools"
        ResolveLibraryId["resolve-library-id (packages/mcp/src/lib/tool-names.ts)"]
        QueryDocs["query-docs (packages/mcp/src/lib/tool-names.ts)"]
    end
    
    McpServer -- "calls" --> ResolveLibraryId
    McpServer -- "calls" --> QueryDocs
    
    ResolveLibraryId -- "searchLibraries(query, libraryName)" --> ApiSearch["GET /v2/libs/search (packages/mcp/src/lib/api.ts)"]
    QueryDocs -- "fetchLibraryContext(libraryId, query)" --> ApiContext["GET /v2/context (packages/mcp/src/lib/api.ts)"]
    
    subgraph "Context7 Backend"
        ApiSearch --> LibrarySearchResult["LibrarySearchResult (packages/sdk/src/client.ts)"]
        ApiContext --> ContextResponse["ContextResponse (packages/sdk/src/client.ts)"]
    end

    LibrarySearchResult -- "returns" --> ResolveLibraryId
    ContextResponse -- "returns" --> QueryDocs
    QueryDocs -- "returns" --> McpServer
    McpServer -- "response" --> User
```
Sources:
- [packages/mcp/src/index.ts:12-13]()
- [packages/mcp/src/index.ts:31]()
- [packages/mcp/src/index.ts:183-184]()
- [packages/mcp/src/lib/api.js:12]()
- [packages/sdk/src/client.ts:60-70]()
- [packages/sdk/src/client.ts:114-117]()

### CLI Setup Workflow
Illustrates the `ctx7 setup` command's process for configuring Context7 for various AI coding agents.

```mermaid
graph TD
    CliSetup["ctx7 setup (packages/cli/src/commands/setup.ts)"]
    
    subgraph "CLI Setup Steps"
        PromptAgent["Prompt for Agent Selection (getSelectedAgents)"]
        ResolveAuth["Resolve Authentication (resolveAuth)"]
        ResolveDeployment["Resolve Deployment (resolveSetupDeployment)"]
        GetMcpUrl["Get MCP URL (getMcpUrl)"]
        GetRuleContent["Get Rule Content (getRuleContent)"]
        GetSkillFiles["Get Skill Files (getBundledMcpSkillFiles)"]
        CustomizeSkill["Customize Skill Files (customizeSkillFilesForAgent)"]
        InstallSkill["Install Skill Files (installSkillFiles)"]
        WriteMcpConfig["Write MCP Config (mergeServerEntry, writeJsonConfig)"]
    end

    CliSetup --> PromptAgent
    PromptAgent --> ResolveAuth
    ResolveAuth --> ResolveDeployment
    ResolveDeployment --> GetMcpUrl
    GetMcpUrl --> GetRuleContent
    GetRuleContent --> GetSkillFiles
    GetSkillFiles --> CustomizeSkill
    CustomizeSkill --> InstallSkill
    InstallSkill --> WriteMcpConfig

    subgraph "Agent Configuration"
        AgentConfig["AgentConfig (packages/cli/src/setup/agents.ts)"]
        AgentConfig -- "mcp.buildEntry" --> WriteMcpConfig
        AgentConfig -- "rule.dir, rule.filename" --> GetRuleContent
        AgentConfig -- "skill.dir" --> InstallSkill
    end

    WriteMcpConfig -- "updates" --> McpJson["mcp.json / .claude.json / etc."]
    InstallSkill -- "writes" --> SkillFiles["Agent Skill Files"]
    GetRuleContent -- "writes" --> RuleFiles["Agent Rule Files"]
```
Sources:
- [packages/cli/src/commands/setup.ts:80-82]()
- [packages/cli/src/commands/setup.ts:121-159]()
- [packages/cli/src/commands/setup.ts:188-196]()
- [packages/cli/src/setup/agents.ts:80-91]()
- [packages/cli/src/setup/templates.ts:28-30]()
- [packages/cli/src/setup/mcp-writer.ts:31-33]()
- [packages/cli/src/setup/deployment.ts:37-39]()

---

## Common Abbreviations and Terms

| Abbreviation | Explanation |
| :--- | :--- |
| **IDE** | Integrated Development Environment; refers to supported clients like Cursor, Claude Code, or VS Code. |
| **JWT** | JSON Web Token; used for authentication validation in MCP requests. [packages/mcp/src/lib/jwt.ts:1]() |
| **SDK** | Software Development Kit; refers to `@upstash/context7-sdk`. [packages/sdk/README.md:1]() |
| **MCP** | Model Context Protocol; open protocol implemented by Context7 for LLM-client tool interaction. [README.md:42]() |
| **API Key** | Authentication token with prefix `ctx7sk-` used to authenticate API and MCP clients. [packages/sdk/src/client.test.ts:13]() |
| **CLI** | Command Line Interface; refers to the `ctx7` command-line tool. [packages/cli/README.md:1]()
| **Stdio** | Standard Input/Output; a transport mechanism for local MCP server communication. [packages/mcp/src/index.ts:4-5]()
| **HTTP** | Hypertext Transfer Protocol; a transport mechanism for remote MCP server communication. [packages/mcp/src/index.ts:68-70]()

Sources:
- [README.md]()
- [packages/mcp/src/index.ts]()
- [packages/mcp/src/lib/jwt.ts]()
- [packages/sdk/README.md]()
- [packages/sdk/src/client.test.ts]()
- [packages/cli/README.md]()