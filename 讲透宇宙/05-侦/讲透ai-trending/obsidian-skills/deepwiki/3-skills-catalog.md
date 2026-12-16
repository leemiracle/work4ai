<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · page 3 Skills Catalog · fetched 2026-12-07 -->

# Skills Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/obsidian/README.md](plugins/obsidian/README.md)
- [plugins/obsidian/skills/obsidian-markdown/SKILL.md](plugins/obsidian/skills/obsidian-markdown/SKILL.md)

</details>



This page provides an overview of the seven agent skills located in `plugins/obsidian/skills/` [plugins/obsidian/README.md:35-43]() and outlines the structural conventions used across `SKILL.md` files.

## Overview of Skills

The `obsidian-skills` plugin bundles seven distinct agent skills. They are broadly divided into format-descriptive skills that execute entirely within chat contexts, and tool-backed skills that interface with local runtimes, CLI binaries, or external packages [plugins/obsidian/README.md:27-34]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["UserRequest"] --> B["AgentSkillSelector"]
    end
    subgraph "Code Entity Space"
        B --> C["obsidian-markdown"]
        B --> D["obsidian-bases"]
        B --> E["json-canvas"]
        B --> F["obsidian-cli"]
        B --> G["obsidian-headless"]
        B --> H["defuddle"]
        B --> I["knap"]
    end
    C -.-> J["SKILL.md"]
    D -.-> K["SKILL.md"]
    E -.-> L["SKILL.md"]
    F -.-> M["obsidian-cli-binary"]
    G -.-> N["obsidian-headless-node"]
    H -.-> O["defuddle-cli"]
    I -.-> P["knap-node-package"]
```
Sources: [plugins/obsidian/README.md:35-44](), [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-4]()

## SKILL.md Authoring Conventions

Every skill is defined by a `SKILL.md` file [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-4](). The structure of these files adheres to specific authoring conventions:
- **YAML Frontmatter**: Contains mandatory `name` and `description` keys that inform the agent's semantic router when to load and execute the skill [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-4]().
- **Workflow Instructions**: Clear procedural steps guiding the agent on how to parse, create, or validate vault files [plugins/obsidian/skills/obsidian-markdown/SKILL.md:10-18]().
- **Reference Links**: Pointers to deep-dive documentation files stored in sub-directories (e.g., `references/PROPERTIES.md`, `references/CALLOUTS.md`) [plugins/obsidian/skills/obsidian-markdown/SKILL.md:12-16]().

Sources: [plugins/obsidian/skills/obsidian-markdown/SKILL.md:1-18]()

## Child Page Navigation

- For details on the chat-safe, format-descriptive skills (`obsidian-markdown`, `obsidian-bases`, `json-canvas`), see [File Format Skills](#3.1).
- For details on executable and tool-backed skills (`obsidian-cli`, `obsidian-headless`, `defuddle`, `knap`), see [Tool-Backed Skills](#3.2).

Sources: [plugins/obsidian/README.md:35-44]()

---

