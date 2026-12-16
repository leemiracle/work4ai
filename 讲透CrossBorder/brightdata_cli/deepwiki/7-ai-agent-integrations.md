<!-- source: DeepWiki mcp.deepwiki.com · repo brightdata/cli · page 7 AI Agent Integrations · fetched 2026-11-17 -->

# AI Agent Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/__tests__/commands/add-mcp.test.ts](src/__tests__/commands/add-mcp.test.ts)
- [src/commands/add-mcp.ts](src/commands/add-mcp.ts)
- [src/commands/budget.ts](src/commands/budget.ts)
- [src/commands/skill-add.ts](src/commands/skill-add.ts)
- [src/commands/skill.ts](src/commands/skill.ts)
- [src/index.ts](src/index.ts)
- [src/utils/skill-installer/agents.ts](src/utils/skill-installer/agents.ts)
- [src/utils/skill-installer/brightdata-skills.ts](src/utils/skill-installer/brightdata-skills.ts)
- [src/utils/skill-installer/installer.ts](src/utils/skill-installer/installer.ts)
- [src/utils/skill-installer/prompts/search-multiselect.ts](src/utils/skill-installer/prompts/search-multiselect.ts)

</details>



The Bright Data CLI provides two distinct systems for integrating Bright Data capabilities into AI coding agents (such as Claude Code, Cursor, and Windsurf). These integrations allow AI agents to use Bright Data's scraping, search, and browser automation tools directly within their reasoning loops.

### Integration Systems

| System | Purpose | Primary Mechanism |
| :--- | :--- | :--- |
| **MCP Server** | Adds the Bright Data Model Context Protocol (MCP) server to an agent's configuration. | Injecting `mcpServers` JSON into agent config files. |
| **Skills Installer** | Installs specific Bright Data "skills" (sets of prompts and tool definitions) into agent-specific directories. | Symlinking or copying skill files from a central registry. |

---

## MCP Server Configuration (`add-mcp`)

The `brightdata add` command allows users to configure supported AI agents to use the Bright Data MCP server [src/index.ts:25-27](). This integration enables agents to call Bright Data tools for web scraping and search using the user's API credentials.

The implementation handles the complexities of finding agent-specific configuration files (e.g., `.claude/settings.json` or `.cursor/mcp.json`) and injecting the necessary `bright-data` server entry [src/commands/add-mcp.ts:210-246]().

### Key Features:
*   **Agent Support**: Supports `claude-code`, `cursor`, and `codex` [src/commands/add-mcp.ts:13]().
*   **Scope Management**: Allows for **Global** (home directory) or **Project** (current working directory) configuration injection [src/commands/add-mcp.ts:160-194]().
*   **JSON Recovery**: Automatically detects invalid JSON in existing config files and offers a recovery flow to overwrite or fix the file [src/commands/add-mcp.ts:219-245]().

For details on configuration paths and the injection schema, see **[MCP Server Configuration (add-mcp)](#7.1)**.

**Sources**: [src/commands/add-mcp.ts:1-208](), [src/__tests__/commands/add-mcp.test.ts:112-167]()

---

## Skills Installer

The `brightdata skill` command manages the installation of specialized Bright Data "Skills" [src/commands/skill.ts:24-40](). A skill is a curated set of instructions and tool schemas that teach an AI agent how to perform specific tasks, such as extracting design tokens or scraping with best practices.

The system uses a registry of available skills defined in `BRIGHTDATA_SKILLS` [src/utils/skill-installer/brightdata-skills.ts:9-91]() and matches them against a large database of supported AI agents defined in `Agent_config` [src/utils/skill-installer/agents.ts:48-55]().

### Workflow:
1.  **Discovery**: The CLI detects which AI agents are installed on the local machine [src/commands/skill-add.ts:191-198]().
2.  **Selection**: Users select skills (e.g., `search`, `scrape`, `scraper-builder`) via an interactive multiselect prompt [src/commands/skill-add.ts:180-189]().
3.  **Installation**: The CLI fetches skill files from GitHub and installs them into the agent's specific skills directory using `installSkillForAgent` [src/utils/skill-installer/installer.ts:175-230]().

For details on the agent registry and the symlink-based installation logic, see **[Skills Installer](#7.2)**.

**Sources**: [src/commands/skill-add.ts:153-230](), [src/utils/skill-installer/installer.ts:1-50](), [src/utils/skill-installer/agents.ts:77-221]()

---

## Integration Architecture

The following diagram illustrates how the CLI bridges the gap between high-level user requests and the underlying agent configuration files.

### Natural Language to Code Entity Space: MCP Setup
"Add Bright Data to my Claude Code settings"
```mermaid
graph TD
    User["User Request"] -- "brightdata add mcp" --> Command["run_add_mcp (src/commands/add-mcp.ts)"]
    Command -- "resolve_scope" --> Scope["Mcp_scope (global | project)"]
    Command -- "calls" --> Writer["write_claude_code_mcp (src/utils/mcp-config.ts)"]
    Writer -- "injects" --> JSON["mcpServers: { 'bright-data': ... }"]
    JSON -- "writes to" --> File[".claude/settings.json"]
```
**Sources**: [src/commands/add-mcp.ts:21-34](), [src/commands/add-mcp.ts:160-194]()

### Natural Language to Code Entity Space: Skill Installation
"Install the search skill for Windsurf and Cursor"
```mermaid
graph TD
    User["User Request"] -- "brightdata skill add" --> SkillCmd["run_skill_add (src/commands/skill-add.ts)"]
    SkillCmd -- "look up" --> Registry["BRIGHTDATA_SKILLS (brightdata-skills.ts)"]
    SkillCmd -- "check env" --> Detect["detectInstalledAgents (agents.ts)"]
    SkillCmd -- "install" --> Installer["installSkillForAgent (installer.ts)"]
    Installer -- "mode: symlink" --> FS["File System (agents[type].skillsDir)"]
```
**Sources**: [src/utils/skill-installer/brightdata-skills.ts:9-91](), [src/utils/skill-installer/agents.ts:77-221](), [src/utils/skill-installer/installer.ts:175-183]()

---

