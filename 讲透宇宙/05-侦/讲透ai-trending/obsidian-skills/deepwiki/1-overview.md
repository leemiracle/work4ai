<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [plugins/obsidian/README.md](plugins/obsidian/README.md)

</details>



`obsidian-skills` is a collection of Agent Skills for Obsidian designed to interoperate with various AI agents through the [Agent Skills specification](https://agentskills.io/specification) [README.md:1-3]. The repository packages these skills into a unified plugin structure that supports clients such as Claude Code, ChatGPT, Cursor, Antigravity, Grok Bot, Muse, Hermes, Kiro, and GitHub Copilot [README.md:3, README.md:77-85].

Sources: [README.md:1-3](), [README.md:77-85]()

---

## Repository Layout and Skills Catalog

The repository organizes its core functionality under `plugins/obsidian/skills/`, housing seven specialized skills that cover file format editing, vault interaction, web extraction, and template rendering [README.md:101-110, plugins/obsidian/README.md:35-43].

| Skill | Category / Description | Source Path |
| :--- | :--- | :--- |
`obsidian-markdown` | Obsidian Flavored Markdown (wikilinks, embeds, callouts, properties) | `plugins/obsidian/skills/obsidian-markdown` [README.md:103]() |
`obsidian-bases` | Obsidian Bases (.base YAML schema, views, filters, formulas, summaries) | `plugins/obsidian/skills/obsidian-bases` [README.md:104]() |
`json-canvas` | JSON Canvas format (.canvas nodes, edges, groups, connections) | `plugins/obsidian/skills/json-canvas` [README.md:105]() |
`obsidian-cli` | Vault interaction via Obsidian CLI (search, read, create, manage) | `plugins/obsidian/skills/obsidian-cli` [README.md:106]() |
`obsidian-headless` | CLI vault sync and publishing without the desktop application | `plugins/obsidian/skills/obsidian-headless` [README.md:107]() |
`defuddle` | Web extraction tool converting pages to clean Markdown | `plugins/obsidian/skills/defuddle` [README.md:108]() |
`knap` | Template rendering engine for structured JSON/CSV data | `plugins/obsidian/skills/knap` [README.md:109]() |

Title: Ecosystem to Plugin Mapping
```mermaid
graph TD
    A["ClaudeCodeClient"] -->|plugin_marketplace_add| B[".claude-plugin/marketplace.json"]
    C["CursorClient"] -->|marketplace_install| D[".cursor-plugin/marketplace.json"]
    E["AntigravityClient"] -->|agy_plugin_install| F[".agents/plugins/marketplace.json"]
    G["ObsidianSkillsPlugin"] -->|bundles| H["plugins/obsidian/skills"]
```
Sources: [README.md:101-109](), [plugins/obsidian/README.md:35-43]()

---

## Installation Across Agents

Distribution is handled via agent-specific marketplaces, CLI commands, or manual directory copying [README.md:5-86]. Depending on the target environment, installation utilizes native plugin registries (such as Claude, ChatGPT, and Cursor) or direct repository fetching [README.md:7, README.md:61].

For detailed installation instructions across Claude Code, ChatGPT, Codex, Cursor, Antigravity, Hermes, Kiro, Grok, Muse, Gemini CLI, and manual Copilot copy methods, see [Installation Across Agents](#1.1).

Title: Installation Command Routing
```mermaid
graph TD
    I["ClaudeCodeInstall"] -->|cli_command| J["claude_plugin_install"]
    K["AntigravityInstall"] -->|agy_command| L["agy_plugin_install"]
    M["ManualCopyInstall"] -->|file_copy| N["copilot_skills_dir"]
    O["GeminiReleasePackaging"] -->|script| P["scripts/package-gemini.sh"]
```
Sources: [README.md:5-86](), [plugins/obsidian/README.md:5-26]()

---

## Requirements and Security Model

The runtime environment depends on the specific skill invoked [plugins/obsidian/README.md:27-34]. Format-descriptive skills operate entirely within chat contexts, while CLI and execution-backed skills require local system dependencies such as the Obsidian desktop application with CLI access, Node.js 20 or 22, and active Sync/Publish subscriptions for headless operations [plugins/obsidian/README.md:27-34]. 

The architecture is strictly plugin-based, containing no Model Context Protocol (MCP) servers, background hooks, or persistent daemons [plugins/obsidian/README.md:47]. Data accessed during skill execution is processed according to the host AI model's data handling policies [plugins/obsidian/README.md:47].

For detailed system requirements, dependency checks, and data security considerations, see [Requirements and Security Model](#1.2).

Sources: [plugins/obsidian/README.md:27-48]()

---

