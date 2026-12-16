<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/open-computer-use · page 7 Skills and Agent Integration · fetched 2026-11-18 -->

# Skills and Agent Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md](docs/histories/2026-04/20260417-1639-document-codex-local-runtime-logs.md)
- [docs/histories/2026-04/20260420-1806-remove-python-from-installers.md](docs/histories/2026-04/20260420-1806-remove-python-from-installers.md)
- [docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md](docs/histories/2026-04/20260420-1834-remove-rsync-from-plugin-installer.md)
- [docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md](docs/histories/2026-04/20260422-1737-add-bgclick-free-research.md)
- [docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md](docs/histories/2026-04/20260422-1816-add-gemini-opencode-mcp-installers.md)
- [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md](docs/histories/2026-05/20260516-1117-open-computer-use-skill.md)
- [docs/references/README.md](docs/references/README.md)
- [scripts/install-claude-mcp.sh](scripts/install-claude-mcp.sh)
- [scripts/install-config-helper.mjs](scripts/install-config-helper.mjs)
- [scripts/install-gemini-mcp.sh](scripts/install-gemini-mcp.sh)
- [scripts/install-opencode-mcp.sh](scripts/install-opencode-mcp.sh)
- [scripts/package-skill.sh](scripts/package-skill.sh)
- [skills/open-computer-use/agents/openai.yaml](skills/open-computer-use/agents/openai.yaml)
- [skills/open-computer-use/references/installation.md](skills/open-computer-use/references/installation.md)
- [skills/open-computer-use/references/troubleshooting.md](skills/open-computer-use/references/troubleshooting.md)
- [skills/open-computer-use/references/usage.md](skills/open-computer-use/references/usage.md)

</details>



Open Computer Use is packaged as a high-level "skill" for AI agents, allowing them to interact with graphical user interfaces across different operating systems. This integration is achieved through a combination of structured documentation (SKILL.md), Model Context Protocol (MCP) installers, and agent-specific configuration files.

## Skill Packaging Structure

The codebase defines a skill in the `skills/open-computer-use/` directory. This structure follows a "progressive disclosure" model where the agent first reads a lightweight entry point and then fetches detailed reference files as needed for specific tasks [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:16-18]().

### Core Components
*   **SKILL.md**: The primary entry point and Table of Contents for the agent [skills/open-computer-use/SKILL.md](). It contains YAML frontmatter with the skill name and description [scripts/package-skill.sh:40-48]().
*   **Agent Metadata**: Located in `agents/openai.yaml`, this file provides display names (`Open Computer Use(OCU)`) and default system prompts for the agent [skills/open-computer-use/agents/openai.yaml:1-5]().
*   **Reference Documentation**: Specialized Markdown files located in `references/` that the agent can read on-demand:
    *   `installation.md`: Instructions for CLI setup, macOS permissions, and MCP configuration [skills/open-computer-use/references/installation.md:1-4]().
    *   `usage.md`: Guidance on choosing tool targets (app names vs. bundle IDs) and platform-specific behavior [skills/open-computer-use/references/usage.md:1-4]().
    *   `troubleshooting.md`: Recovery steps for "App Not Found" errors or missing accessibility permissions [skills/open-computer-use/references/troubleshooting.md:1-4]().

### Packaging Workflow
The `scripts/package-skill.sh` script automates the validation and creation of skill artifacts. It performs the following steps:
1.  **Validation**: Checks for the existence of `SKILL.md` and validates its frontmatter using a Node.js sub-process [scripts/package-skill.sh:28-56]().
2.  **Compression**: Zips the `skills/open-computer-use/` directory into `open-computer-use-skill.zip` [scripts/package-skill.sh:61-64]().
3.  **Manifest Generation**: Creates a `package-manifest.json` containing SHA256 hashes of the zip and `.skill` files, along with a UTC timestamp [scripts/package-skill.sh:67-96]().

**Sources:** [scripts/package-skill.sh:5-128](), [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:8-14]()

---

## Agent Integration and MCP Installers

Open Computer Use integrates with agents via the Model Context Protocol (MCP) using `stdio` transport. The CLI provides built-in idempotent installers for popular agent environments.

### The Installation Helper
The logic for modifying agent configuration files resides in `scripts/install-config-helper.mjs`. This helper handles JSON manipulation for various config formats:
*   **Claude**: Modifies `~/.claude.json` to add the `open-computer-use` server under the current project root [scripts/install-config-helper.mjs:78-109]().
*   **Gemini**: Modifies the `mcpServers` object in the Gemini configuration file [scripts/install-config-helper.mjs:111-135]().
*   **OpenCode**: Manages primary and secondary configurations for the OpenCode environment [scripts/install-config-helper.mjs:137-209]().

### Data Flow: Agent to CLI
The following diagram illustrates how an agent (like Claude or Gemini) interacts with the system once the skill is installed.

**Agent-to-Tool Execution Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Request"] --> B["Agent (Claude/Gemini/Codex)"]
        B --> C["SKILL.md & references/"]
    end

    subgraph "Agent Integration Layer"
        B -- "JSON-RPC (stdio)" --> D["open-computer-use mcp"]
        E["install-config-helper.mjs"] -- "Configures" --> B
    end

    subgraph "Code Entity Space"
        D --> F["ComputerUseToolDispatcher"]
        F --> G["ComputerUseService"]
        G --> H["Platform Runtimes (macOS/Linux/Win)"]
    end
```
**Sources:** [scripts/install-config-helper.mjs:11-18](), [skills/open-computer-use/references/usage.md:7-40](), [docs/histories/2026-05/20260516-1117-open-computer-use-skill.md:16-18]()

---

## Installation and Verification

The skill provides clear paths for both global installation and agent-specific setup.

### Installation Methods
| Method | Command | Target |
| :--- | :--- | :--- |
| **NPM Global** | `npm install -g open-computer-use` | System-wide CLI [skills/open-computer-use/references/installation.md:10-11]() |
| **Claude MCP** | `open-computer-use install-claude-mcp` | `~/.claude.json` [skills/open-computer-use/references/installation.md:45]() |
| **Gemini MCP** | `open-computer-use install-gemini-mcp` | Gemini MCP config [skills/open-computer-use/references/installation.md:46]() |
| **Skill Add** | `npx skills add iFurySt/open-codex-computer-use` | Codex/Claude Code [skills/open-computer-use/references/installation.md:69-76]() |

### Verification Pipeline
The `open-computer-use doctor` command is the primary tool for verifying the integration state. On macOS, it specifically checks for TCC (Transparency, Consent, and Control) permissions [skills/open-computer-use/references/installation.md:33-36]().

**Verification Logic Flow**
```mermaid
graph LR
    subgraph "Diagnostic Entities"
        DOC["open-computer-use doctor"]
        CALL["open-computer-use call list_apps"]
    end

    subgraph "System Checks"
        DOC --> TCC["macOS Accessibility/ScreenRecording"]
        DOC --> SESS["Desktop Session Check (Win/Linux)"]
        CALL --> PROC["Process Enumeration"]
    end

    subgraph "Success State"
        TCC -- "Authorized" --> OK["Ready for Automation"]
        SESS -- "Active" --> OK
        PROC -- "Apps Found" --> OK
    end
```
**Sources:** [skills/open-computer-use/references/installation.md:26-38](), [skills/open-computer-use/references/troubleshooting.md:7-13](), [scripts/install-claude-mcp.sh:35]()

---

## Technical Constraints and Safety

When integrated as a skill, the agent is instructed to follow specific safety and operational constraints:
*   **Session Requirement**: Automation must run in a logged-in graphical session. SSH or detached service contexts will fail to access the GUI [skills/open-computer-use/references/troubleshooting.md:50-54]().
*   **Targeting Priority**: Agents are told to prefer `list_apps` and `get_app_state` for semantic targeting before falling back to raw coordinate-based actions [skills/open-computer-use/references/usage.md:68-74]().
*   **Safety Policy**: Agents must pause and request user confirmation before performing actions with external visibility (e.g., sending messages, deleting files, or interacting with password managers) [skills/open-computer-use/references/usage.md:89-92]().

**Sources:** [skills/open-computer-use/references/usage.md:89-92](), [skills/open-computer-use/references/troubleshooting.md:58-62]()

---

