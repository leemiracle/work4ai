<!-- source: DeepWiki mcp.deepwiki.com · repo agentskills/agentskills · page 8 Repository Configuration · fetched 2026-11-19 -->

# Repository Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude/hooks/session-start.sh](.claude/hooks/session-start.sh)
- [.claude/settings.json](.claude/settings.json)
- [.gitignore](.gitignore)
- [docs/CLAUDE.md](docs/CLAUDE.md)
- [docs/README.md](docs/README.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document details the configuration files that govern the Agent Skills repository's development environment, version control behavior, and AI-assisted coding integration. It covers how the repository manages file exclusions to maintain a clean version history and how it leverages Claude Code hooks to automate environment checks and provide project-specific guidance.

For detailed technical breakdowns, see the following child pages:
- **Version Control Configuration**: [Version Control Configuration](#8.1) — Detailed explanation of `.gitignore` patterns at the root and subproject levels.
- **Claude Code Integration**: [Claude Code Integration](#8.2) — Documentation of `.claude/` settings, session-start automation hooks, and the `CLAUDE.md` guidance file.

---

## Overview

The repository configuration is designed to support a polyglot environment involving Python development (for `skills-ref`), Node.js/React development (for the Mintlify documentation site), and AI-assisted workflows. The configuration is split between standard version control rules and tool-specific settings that streamline the contributor experience.

**Sources:** [.gitignore:1-10](), [.claude/settings.json:1-15](), [docs/CLAUDE.md:1-24]()

---

## Configuration Architecture

The following diagram illustrates how different configuration files interact with the developer's environment and the repository's functional areas.

### System Configuration Map

```mermaid
graph TD
    subgraph "Local_Environment"
        ["SHELL"]
        ["IDE"]
        ["CLAUDE_CODE"]
    end

    subgraph "Repository_Config"
        [".gitignore"]
        [".claude/settings.json"]
        [".claude/hooks/session-start.sh"]
        ["docs/CLAUDE.md"]
        ["package.json"]
    end

    subgraph "Functional_Areas"
        ["docs/_(Mintlify)"]
        ["skills-ref/_(Python)"]
    end

    ["IDE"] --> [".gitignore"]
    [".gitignore"] -->|"Excludes .vscode, .idea"| ["docs/_(Mintlify)"]
    [".gitignore"] -->|"Excludes node_modules"| ["docs/_(Mintlify)"]
    
    ["CLAUDE_CODE"] --> [".claude/settings.json"]
    ["CLAUDE_CODE"] --> ["docs/CLAUDE.md"]
    [".claude/settings.json"] -->|"Triggers"| [".claude/hooks/session-start.sh"]
    [".claude/hooks/session-start.sh"] -->|"Checks for 'mint' CLI"| ["docs/_(Mintlify)"]
    ["package.json"] -->|"npm run dev"| ["docs/_(Mintlify)"]
    
    [".gitignore"] -->|"Global Exclusions"| ["skills-ref/_(Python)"]
```
**Diagram: Repository Configuration Interplay**

This diagram bridges the "Natural Language Space" of developer tools to the "Code Entity Space" by showing how specific files like `.claude/settings.json` and `.gitignore` mediate access to project areas.

**Sources:** [.gitignore:1-10](), [.claude/settings.json:1-14](), [.claude/hooks/session-start.sh:1-9](), [docs/CLAUDE.md:1-5](), [package.json:1-7]()

---

## Version Control Strategy

The repository utilizes a standard `.gitignore` file to prevent environment-specific and temporary files from being committed. Key exclusions include:

*   **Operating System Metadata**: Files like `.DS_Store` [[.gitignore:2]]().
*   **IDE Settings**: Directories for IntelliJ/PyCharm (`.idea/`) and VS Code (`.vscode/`) [[.gitignore:5-6]]().
*   **Web Dependencies**: The `node_modules/` directory used by the Mintlify documentation engine [[.gitignore:9]]().

For a full analysis of these exclusions and the layered ignore strategy used in the `skills-ref` subproject, see [Version Control Configuration](#8.1).

**Sources:** [.gitignore:1-10]()

---

## AI Development Integration

The repository includes a `.claude/` directory and a `CLAUDE.md` file to optimize the experience for developers using the Claude Code CLI. This configuration ensures that the AI agent is aware of the project's specific requirements upon starting a session.

### Claude Code Workflow

```mermaid
graph LR
    subgraph "Claude_Code_Session"
        ["SessionStart"]
        ["Read .claude/settings.json"]
        ["Read docs/CLAUDE.md"]
        ["Exec session-start.sh"]
    end

    subgraph "Validation_&_Guidance"
        ["command -v mint"]
        ["npm run dev"]
    end

    ["SessionStart"] --> ["Read .claude/settings.json"]
    ["SessionStart"] --> ["Read docs/CLAUDE.md"]
    ["Read .claude/settings.json"] --> ["Exec session-start.sh"]
    ["Exec session-start.sh"] --> ["command -v mint"]
    ["Read docs/CLAUDE.md"] --> ["npm run dev"]
```
**Diagram: Claude Code Initialization Logic**

The integration uses a `SessionStart` hook [[.claude/settings.json:3]]() to execute a bash script [[.claude/hooks/session-start.sh:1]]() that validates the presence of the Mintlify CLI (`mint`), which is essential for documentation development [[.claude/hooks/session-start.sh:6-8]](). Additionally, `docs/CLAUDE.md` provides Claude with the specific command `npm run dev` to start the local development server [[docs/CLAUDE.md:11-14]]().

For details on configuring these hooks and the underlying JSON schema, see [Claude Code Integration](#8.2).

**Sources:** [.claude/settings.json:1-14](), [.claude/hooks/session-start.sh:1-9](), [docs/CLAUDE.md:1-14]()

---

## Development Environment Settings

The repository configuration assumes a modern development stack:

| Component | Tooling | Configured In |
|-----------|---------|---------------|
| **Documentation** | Mintlify | `docs/CLAUDE.md`, `package.json`, `docs/README.md` |
| **Version Control** | Git | `.gitignore` |
| **AI Assistance** | Claude Code | `.claude/settings.json`, `docs/CLAUDE.md` |
| **Package Management** | npm / pip | `package.json`, root and subproject configs |

The `session-start.sh` hook specifically targets the documentation workflow, providing an asynchronous timeout of 15,000ms to ensure the environment check does not block the developer's start-up unnecessarily [[.claude/hooks/session-start.sh:3]](). Documentation development is further facilitated by a root-level `package.json` script that triggers the Mintlify development server via `npm run dev` [[package.json:4-6]](). Local documentation preview is typically served at `http://localhost:3000` [[docs/CLAUDE.md:16]]().

**Sources:** [.claude/hooks/session-start.sh:3-8](), [.gitignore:9](), [package.json:4-6](), [docs/CLAUDE.md:9-16](), [docs/README.md:7-13]()

---

