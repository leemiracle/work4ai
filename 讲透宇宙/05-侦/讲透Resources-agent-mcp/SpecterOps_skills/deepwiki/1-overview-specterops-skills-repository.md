<!-- source: DeepWiki mcp.deepwiki.com · repo SpecterOps/skills · page 1 Overview — SpecterOps Skills Repository · fetched 2026-11-16 -->

# Overview — SpecterOps Skills Repository

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/plugins/marketplace.json](.agents/plugins/marketplace.json)
- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [tools/maintenance/catalog.toml](tools/maintenance/catalog.toml)

</details>



The SpecterOps Skills Repository is a centralized, modular collection of reusable offensive security capabilities, automated review pipelines, reporting utilities, and engineering workflows tailored for AI assistants such as OpenAI Codex and Claude Code [README.md:1-3](). The repository bridges advanced offensive tradecraft, adversary simulation frameworks (like Cobalt Strike, Mythic, and Outflank C2), and security engineering with agent-driven automation.

For comprehensive installation guides, environment bootstrapping, and configuration instructions, see [Getting Started — Installation and Setup](#1.1). For structural conventions, marketplace schemas, and directory layouts, see [Plugin and Skill Architecture](#1.2).

---

## Repository Structure and Core Components

The repository is organized around a modular plugin architecture where each capability is isolated within its own directory under `plugins/` [README.md:70](). These plugins expose standardized manifests for Codex (`.codex-plugin/plugin.json`) [README.md:7](), Claude Code (`.claude-plugin/plugin.json`) [README.md:70](), and agent marketplaces (`.agents/plugins/marketplace.json`) [.agents/plugins/marketplace.json:1-6](). Additionally, the centralized catalog manifest (`tools/maintenance/catalog.toml`) defines publication surfaces and protocol requirements [tools/maintenance/catalog.toml:1-104]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq[""User Intent / Natural Language Prompt""]
        Assistant[""AI Assistant (Codex / Claude Code)""]
    end

    subgraph "Code Entity Space"
        MarketplaceJSON[""Marketplace Manifest (.claude-plugin/marketplace.json)""]
        CatalogTOML[""Catalog Manifest (tools/maintenance/catalog.toml)""]
        PluginDir[""Plugin Directory (plugins/<name>/)""]
        CodexPlugin[""Codex Manifest (.codex-plugin/plugin.json)""]
        ClaudePlugin[""Claude Manifest (.claude-plugin/plugin.json)""]
        SkillDir[""Skill Instructions (skills/ or plugin skills)""]
        MCPConfig[""MCP Integration (stdio/HTTP bindings)""]
    end

    UserReq --> Assistant
    Assistant --> MarketplaceJSON
    MarketplaceJSON --> CatalogTOML
    CatalogTOML --> PluginDir
    PluginDir --> CodexPlugin
    PluginDir --> ClaudePlugin
    PluginDir --> SkillDir
    PluginDir --> MCPConfig

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:1-133](), [.claude-plugin/marketplace.json:1-152](), [.agents/plugins/marketplace.json:1-308](), [tools/maintenance/catalog.toml:1-104]()*

---

## Modular Plugin and Integration Architecture

The repository supports multiple consumption models depending on the target AI assistant or workflow runner:

1. **Full Plugins**: Complete packages containing agent definitions, commands, hooks, standalone skills, and Model Context Protocol (MCP) server configurations (e.g., BloodHound, Ghostwriter, Binary Ninja) [README.md:7-66, 107-133]().
2. **Standalone Skills**: Lightweight instruction files (`SKILL.md`) that can be installed independently via `npx skills` without deploying full plugin binaries or hook execution layers [README.md:86-93]().
3. **Agent Definitions**: Specialized subagent TOML configurations under `agents/` that define specific operational personas, sandbox policies, model parameters, and routing rules.
4. **MCP Integrations**: Declarative stdio and HTTP/websocket server bindings configured in environment files or assistant configuration files (e.g., `~/.codex/config.toml`) [README.md:31-66]().

```mermaid
graph TD
    subgraph "Execution Surface"
        CodexRunner[""Codex Runtime Engine""]
        ClaudeRunner[""Claude Code CLI""]
        NPXSkills[""Standalone npx skills""]
    end

    subgraph "Entity Implementation"
        CodexManifest[""Codex Plugin Manifest (.codex-plugin/plugin.json)""]
        ClaudeManifest[""Claude Plugin Manifest (.claude-plugin/plugin.json)""]
        SkillFile[""Skill Definition (SKILL.md)""]
        MCPServer[""MCP Server Stdio Binding (mcp_servers)""]
    end

    CodexRunner --> CodexManifest
    ClaudeRunner --> ClaudeManifest
    NPXSkills --> SkillFile
    CodexManifest --> MCPServer
    ClaudeManifest --> MCPServer

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Sources: [README.md:7-99](), [.claude-plugin/marketplace.json:1-152](), [tools/maintenance/catalog.toml:1-104]()*

---

## Child Pages

- **[Getting Started — Installation and Setup](#1.1)** — Covers marketplace registration for Codex and Claude Code, `npx skills` installation options, external MCP server setup (BloodHound, Ghostwriter, Binary Ninja, Ghidra), and contributor environment setup [README.md:5-105]().
- **[Plugin and Skill Architecture](#1.2)** — Details the structural conventions, directory layouts (`plugins/<name>/`), manifest schemas, `catalog.toml` publication surfaces, ownership tracking (`ownership.json`), and skill frontmatter standards [README.md:70](), [.claude-plugin/marketplace.json:1-152](), [tools/maintenance/catalog.toml:1-104]().

---

