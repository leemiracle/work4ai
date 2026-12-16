<!-- source: DeepWiki mcp.deepwiki.com · repo rehan-remade/universal-modder · page 2 Plugin Packaging and Agent Integration · fetched 2026-11-16 -->

# Plugin Packaging and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/fal-assets/SKILL.md](.agents/skills/fal-assets/SKILL.md)
- [.claude/skills/fal-assets/SKILL.md](.claude/skills/fal-assets/SKILL.md)
- [.codex/config.toml](.codex/config.toml)
- [AGENTS.md](AGENTS.md)
- [CLAUDE.md](CLAUDE.md)
- [SECURITY.md](SECURITY.md)
- [examples/aoe2-de-civ/README.md](examples/aoe2-de-civ/README.md)
- [examples/aoe2-de-civ/assets/gen.sh](examples/aoe2-de-civ/assets/gen.sh)
- [examples/terraria-tmodloader/README.md](examples/terraria-tmodloader/README.md)
- [examples/terraria-tmodloader/assets/make_art.sh](examples/terraria-tmodloader/assets/make_art.sh)
- [skills/fal-assets/SKILL.md](skills/fal-assets/SKILL.md)

</details>



This section explains how the `universal-modder` repository presents itself to diverse AI coding agent hosts through standardized plugin manifests, skill directory copies, model control protocol (MCP) configurations, and multi-agent coordination teams [AGENTS.md:30-40](), [CLAUDE.md:4-13](). These mechanisms enable agents such as Claude Code, Codex, Cursor, Gemini, Copilot, and OpenCode to interact with the repository's skills, commands, and knowledge base securely and consistently [AGENTS.md:3-5]().

As a parent page, this section provides a high-level summary of the packaging and integration points. For deep technical details, configuration fields, and file references, see the child pages:
- [Plugin Manifests and Marketplaces](#2.1)
- [MCP Configuration (fal server)](#2.2)
- [Session Hooks and Agent Instruction Files](#2.3)
- [OpenCode Plugin and Sub-agents](#2.4)

---

## 2.1. Plugin Manifests and Marketplaces

The repository exports multiple plugin manifest files tailored to different agent ecosystems [AGENTS.md:38-40](), [CLAUDE.md:4-10](). These manifests define interface metadata, plugin versions, descriptive keywords, and available skills or commands that allow agent hosts to discover and load `universal-modder` into their respective execution environments.

For details on manifest fields, version numbers, interface metadata, and marketplace entries, see [Plugin Manifests and Marketplaces](#2.1).

Sources:
[AGENTS.md:38-40]()
[CLAUDE.md:4-10]()

---

## 2.2. MCP Configuration (fal server)

The fal Model Control Protocol (MCP) server provides a REST-based control plane used by agents to execute asset generation and modding commands [AGENTS.md:30-37](), [skills/fal-assets/SKILL.md:18-25](). The repository wires the fal MCP server across multiple agent configuration files, handling critical authentication details such as the `FAL_KEY` bearer token required for secure authorized communication [AGENTS.md:30-37](), [skills/fal-assets/SKILL.md:12-39]().

For full MCP server wiring details, configuration files (`.mcp.json`, `.codex/config.toml`, `.cursor/mcp.json`, `.vscode/mcp.json`), and token handling, see [MCP Configuration (fal server)](#2.2).

Sources:
[AGENTS.md:30-37]()
[skills/fal-assets/SKILL.md:12-39]()

---

## 2.3. Session Hooks and Agent Instruction Files

To prepare the environment for modding sessions, session-level hooks and instruction files configure environment paths, initialize shell wrappers, and guide agent workflows [AGENTS.md:38-40](), [CLAUDE.md:4-10](). Instruction files like `AGENTS.md`, `CLAUDE.md`, and `GEMINI.md` establish an instruction chain that directs agents on repository structure, safety rules, and skill usage [AGENTS.md:1-40](), [CLAUDE.md:1-2]().

For a deep dive into session start hooks, PATH adjustments, instruction chains, and skill directory copies, see [Session Hooks and Agent Instruction Files](#2.3).

Sources:
[AGENTS.md:1-40]()
[CLAUDE.md:1-10]()

---

## 2.4. OpenCode Plugin and Sub-agents

The repository supports advanced agent orchestration via dedicated plugin directories and multi-agent role definitions [CLAUDE.md:11-13](). Specifically, `plugins/opencode` provides OpenCode integration (`index.ts`, `package.json`), while the `agents/` directory defines specialized sub-agents such as `mod-orchestrator`, `mod-game-worker`, and `mod-offline-worker` that divide complex modding workloads across multiple concurrent sessions [CLAUDE.md:11-13]().

For details on the OpenCode plugin layout and sub-agent division of labor, see [OpenCode Plugin and Sub-agents](#2.4).

Sources:
[CLAUDE.md:11-13]()

---

# Integration Architecture Overview

The diagram below bridges the AI "Natural Language Space" of agent hosts to the concrete "Code Entity Space" within the `universal-modder` repository.

```mermaid
flowchart TB
  NL["NaturalLanguageSpace"]
  CE["CodeEntitySpace"]

  NL -->|ManifestsAndMarketplaces| Plugins[[".claude-plugin/plugin.json", ".codex-plugin", ".agents"]]
  NL -->|MCPConfiguration| MCPConfigs[[".mcp.json", ".codex/config.toml", ".cursor/mcp.json", ".vscode/mcp.json"]]
  NL -->|SessionHooksAndInstructions| Hooks[[".claude/settings.json", "hooks/add-to-path.sh", "AGENTS.md", "CLAUDE.md"]]
  NL -->|OpenCodeAndSubAgents| OpenCodePlugins[["plugins/opencode", "agents/mod-orchestrator.ts"]]

  Plugins --> CE
  MCPConfigs --> CE
  Hooks --> CE
  OpenCodePlugins --> CE
```

Sources:
[AGENTS.md:30-40]()
[CLAUDE.md:4-13]()

---

# Summary

The `universal-modder` repository utilizes layered integration manifests, agent-specific MCP configurations, session hooks, instruction chains, and sub-agent definitions to present a unified interface across multiple AI agent hosts [AGENTS.md:30-40](), [CLAUDE.md:4-13]().

For specific technical details, refer to the respective child pages:
- [Plugin Manifests and Marketplaces](#2.1)
- [MCP Configuration (fal server)](#2.2)
- [Session Hooks and Agent Instruction Files](#2.3)
- [OpenCode Plugin and Sub-agents](#2.4)

---

# Additional Diagram: Plugin Packaging to Code Bindings

This diagram details how high-level plugin packaging constructs map to code components and directories in the repository.

```mermaid
flowchart LR
  Manifest["PluginManifests"]
  Config["MCPConfigs"]
  Skills["SkillsAndAgentsDirectory"]

  Manifest -->|DefinesMetadata| RepoMetadata[["repo metadata & marketplace"]]
  Config -->|ConnectsTo| FalServer[["https://mcp.fal.ai/mcp"]]
  Skills -->|Populates| TargetAgentDirs[[".claude/skills & .agents/skills"]]

  RepoMetadata --> TargetAgentDirs
  FalServer --> TargetAgentDirs
```

Sources:
[AGENTS.md:30-40]()
[skills/fal-assets/SKILL.md:18-25]()

---

