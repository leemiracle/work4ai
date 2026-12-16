<!-- source: DeepWiki mcp.deepwiki.com · repo obra/superpowers · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/brainstorming/visual-companion.md](skills/brainstorming/visual-companion.md)
- [skills/executing-plans/SKILL.md](skills/executing-plans/SKILL.md)
- [skills/writing-skills/SKILL.md](skills/writing-skills/SKILL.md)

</details>



This page guides you through initial installation and setup of Superpowers across various AI coding agent platforms. Superpowers provides a complete software development methodology built on composable skills and bootstrap instructions that ensure your agent follows structured workflows [README.md:1-5](). Installation integrates the framework with your specific harness, enabling automated TDD, systematic debugging, and subagent-driven workflows [README.md:24-43]().

As a parent page, this section provides a high-level overview of platform installation methods. For detailed step-by-step instructions, marketplace configurations, and troubleshooting for specific harnesses, refer to the child pages:
- [Installing on Claude Code](#2.1)
- [Installing on Cursor](#2.2)
- [Installing on OpenCode](#2.3)
- [Installing on Codex](#2.4)
- [Installing on Gemini CLI](#2.5)
- [Installing on Additional Harnesses](#2.6)

---

## Platform Overview and Installation Methods

Superpowers supports a wide range of platforms via direct plugin installations, marketplace registrations, or native extension loaders [README.md:52-235](). 

| Platform | Install Method | Primary Config / Manifest | Detailed Guide |
|---|---|---|---|
| Claude Code | Official/Dev Marketplace | `plugin.json` | [Installing on Claude Code](#2.1) |
| Cursor | `/add-plugin` command | `hooks-cursor.json` | [Installing on Cursor](#2.2) |
| OpenCode | `opencode.json` install | `INSTALL.md` | [Installing on OpenCode](#2.3) |
| Codex | Native skill discovery | `.codex-plugin/` | [Installing on Codex](#2.4) |
| Gemini CLI | `gemini extensions install` | `gemini-extension.json` | [Installing on Gemini CLI](#2.5) |
| Devin CLI / Hermes / Pi / etc. | Repository / Plugin Manager | `plugin.json` / `plugin.yaml` / `index.ts` | [Installing on Additional Harnesses](#2.6) |

Sources: [README.md:52-235]()

---

## Installation Flow Across Harnesses

The following diagram bridges natural language harness interactions to concrete configuration files and code entities within the Superpowers repository structure:

```mermaid
flowchart TD
    subgraph NaturalLanguageSpace["Natural Language Space"]
        CL["Claude Code Plugin Request"]
        CU["Cursor Agent Chat Command"]
        OC["OpenCode Remote Bootstrap"]
        GEM["Gemini Extension Command"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CC_JSON[".claude-plugin/plugin.json"]
        CU_JSON["hooks-cursor.json"]
        OC_MD[".opencode/INSTALL.md"]
        GEM_JSON["gemini-extension.json"]
        BOOT["using-superpowers bootstrap"]
    end

    CL -->|"/plugin install"| CC_JSON
    CU -->|"/add-plugin"| CU_JSON
    OC -->|"Fetch instructions"| OC_MD
    GEM -->|"extensions install"| GEM_JSON

    CC_JSON --> BOOT
    CU_JSON --> BOOT
    OC_MD --> BOOT
    GEM_JSON --> BOOT
```
Sources: [README.md:52-235]()

---

## Skill Activation and Bootstrap Mapping

When a user initiates a session across any supported harness, the bootstrap system injects metadata, compelling the model to apply the "1% rule" to skill discovery [README.md:43]().

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        USER_REQ["User: 'Let's make a react todo list'"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BOOTSTRAP["using-superpowers skill check"]
        DISCOVER["find-skills resolution"]
        BRAINSTORM["skills/brainstorming/SKILL.md"]
    end

    USER_REQ --> BOOTSTRAP
    BOOTSTRAP -->|1% Rule Triggered| DISCOVER
    DISCOVER -->|Load Specification| BRAINSTORM
```
Sources: [README.md:3-47]()

---

## Updating Superpowers

Updating your Superpowers installation depends on the harness you use:
- **Claude Code**: `/plugin update superpowers`
- **Devin CLI**: `devin plugins update superpowers` [README.md:136-140]()
- **Gemini CLI**: `gemini extensions update superpowers` [README.md:164-168]()
- **Antigravity / Pi / Hermes / Qwen Code**: Re-run the respective install command to pull the latest repository state [README.md:89-90](), [README.md:217-219]().
- **Factory Droid / GitHub Copilot CLI**: Re-run marketplace add and plugin install commands [README.md:147-155](), [README.md:176-184]().

Sources: [README.md:89-90](), [README.md:136-140](), [README.md:147-155](), [README.md:164-168](), [README.md:176-184](), [README.md:217-219]()

---

