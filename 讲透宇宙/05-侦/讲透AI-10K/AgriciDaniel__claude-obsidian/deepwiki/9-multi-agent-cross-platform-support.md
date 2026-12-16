<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 9 Multi-Agent & Cross-Platform Support · fetched 2026-11-19 -->

# Multi-Agent & Cross-Platform Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.cursor/rules/claude-obsidian.mdc](.cursor/rules/claude-obsidian.mdc)
- [.github/copilot-instructions.md](.github/copilot-instructions.md)
- [.windsurf/rules/claude-obsidian.md](.windsurf/rules/claude-obsidian.md)
- [AGENTS.md](AGENTS.md)
- [ATTRIBUTION.md](ATTRIBUTION.md)
- [GEMINI.md](GEMINI.md)
- [LICENSE](LICENSE)

</details>



The `claude-obsidian` ecosystem is designed to be runtime-agnostic. While it ships as a **Claude Code** plugin, it implements the **Agent Skills** standard to provide identical functionality across various AI IDEs and CLI agents. This page provides a high-level overview of how these skills are shared across platforms and how the **Cross-Project Referencing** pattern allows a single Obsidian vault to serve as a persistent memory layer for multiple independent codebases.

### Multi-Agent Architecture

The core logic of the system resides in the `skills/` directory, where each capability (ingest, query, research) is defined in a `SKILL.md` file [AGENTS.md:39-42](). These files follow a standardized format that modern AI agents can parse to understand their own capabilities and trigger phrases. The standard-library `claude_obsidian/` core ensures that behavior remains consistent regardless of the host environment [AGENTS.md:3-6]().

#### System Entity Mapping: Agent Runtimes to Code Entities

The following diagram illustrates how different AI agents interact with the shared `skills/` and `hooks/` infrastructure.

**Agent-to-Skill Dispatch Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" ["Natural Language Space"]
        User["User Prompt"]
    end

    subgraph "AgentRuntimes" ["Agent Runtimes"]
        CC["Claude Code"]
        GC["Gemini CLI"]
        CU["Cursor / Windsurf"]
        CP["GitHub Copilot"]
    end

    subgraph "CodeEntitySpace" ["Code Entity Space (claude-obsidian)"]
        SK["skills/ directory"]
        HK["hooks/hooks.json"]
        BS["Bootstrap Files"]
        
        subgraph "CoreSkills" ["Core Skills"]
            W["skills/wiki/SKILL.md"]
            WI["skills/wiki-ingest/SKILL.md"]
            WQ["skills/wiki-query/SKILL.md"]
        end
    end

    User --> CC & GC & CU & CP
    
    CC -- "plugin.json" --> HK
    GC -- "setup-multi-agent.sh" --> SK
    CU -- ".cursorrules / rules.md" --> SK
    CP -- "copilot-instructions.md" --> BS
    
    SK --> W & WI & WQ
```
**Sources:** [AGENTS.md:37-48](), [GEMINI.md:1-11](), [.cursor/rules/claude-obsidian.mdc:1-30]()

---

### Gemini CLI & Other Agent Runtimes

For CLI-based agents like **Gemini CLI**, the system uses a symlink-based discovery pattern. By linking the `skills/` directory into the agent's local configuration folder (e.g., `~/.gemini/skills/`), the agent gains access to the full suite of operations including `wiki-ingest`, `wiki-query`, and `autoresearch` [GEMINI.md:6-11]().

A dedicated installer script, `bin/setup-multi-agent.sh`, automates this process by creating idempotent symlinks for supported platforms [GEMINI.md:8-11](). The `AGENTS.md` file serves as the canonical host-neutral contract that all these runtimes follow [AGENTS.md:1-7]().

For details, see [Gemini CLI & Other Agent Runtimes](#9.1).

**Sources:** [GEMINI.md:1-25](), [AGENTS.md:1-7]()

---

### Cursor, Windsurf & GitHub Copilot Configuration

IDE-based agents utilize specific "Rules" or "Instructions" files to understand the project context and available skills. These files serve as the entry point for the agent to discover the **LLM Wiki Pattern**.

| Agent | Configuration File | Discovery Mechanism |
|-------|-------------------|---------------------|
| **Cursor** | `.cursor/rules/claude-obsidian.mdc` | Global `.mdc` rule with `alwaysApply: true` [.cursor/rules/claude-obsidian.mdc:1-9]() |
| **Windsurf** | `.windsurf/rules/claude-obsidian.md` | Cascade rules file pointing to `AGENTS.md` [.windsurf/rules/claude-obsidian.md:1-7]() |
| **GitHub Copilot** | `.github/copilot-instructions.md` | Repository-level instructions for OFM and YAML [.github/copilot-instructions.md:1-20]() |

These files explicitly instruct the agent to resolve the user vault before reading context or mutating knowledge, ensuring that the product source and user data remain separate [.cursor/rules/claude-obsidian.mdc:13-18]().

For details, see [Cursor, Windsurf & GitHub Copilot Configuration](#9.2).

**Sources:** [.cursor/rules/claude-obsidian.mdc:1-33](), [.windsurf/rules/claude-obsidian.md:1-16](), [.github/copilot-instructions.md:1-20]()

---

### Windows & WSL Platform Guide

While `claude-obsidian` is portable, it has specific constraints on Windows. Native Windows environments are generally treated as read-only for knowledge mutations due to filesystem and symlink complexities; full write support and the `make test` suite require **WSL (Windows Subsystem for Linux)**. The system handles CRLF normalization and `O_BINARY` flags to ensure cross-platform compatibility.

For details, see [Windows & WSL Platform Guide](#9.3).

---

### Cross-Project Referencing

The "Force-Multiplier" pattern allows you to use `claude-obsidian` as a centralized knowledge base for multiple external projects. Instead of duplicating the vault, external projects point to the `claude-obsidian` directory to leverage its compounding memory [AGENTS.md:87-91]().

#### Data Flow: Cross-Project Context Injection

This diagram shows how an external project leverages the hierarchical read path to pull context from the central vault without exhausting token budgets.

**Hierarchical Read Path**
```mermaid
graph LR
    subgraph "ExternalProject" ["External Project"]
        CMD["CLAUDE.md"]
    end

    subgraph "VaultSpace" ["claude-obsidian Vault"]
        HOT["wiki/hot.md"]
        IDX["wiki/index.md"]
        DOM["Domain Index (e.g. entities/_index.md)"]
        PAGE["Target Wiki Page"]
    end

    CMD -- "Refers to" --> HOT
    HOT -- "If context insufficient" --> IDX
    IDX -- "Identify domain" --> DOM
    DOM -- "Fetch specific page" --> PAGE
```
**Sources:** [AGENTS.md:27-36](), [AGENTS.md:65-74]()

This pattern follows a strict hierarchical read path: starting with the `wiki/hot.md` cache for recent context [AGENTS.md:33-33](), moving to the `wiki/index.md` for navigation, and finally accessing specific wiki pages in the `wiki/` directory [AGENTS.md:69-72]().

For details, see [Cross-Project Referencing](#9.4).

**Sources:** [AGENTS.md:27-36](), [AGENTS.md:87-92]()

---

