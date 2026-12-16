<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 5 Methodology Modes · fetched 2026-11-19 -->

# Methodology Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bin/setup-mode.sh](bin/setup-mode.sh)
- [docs/methodology-modes-guide.md](docs/methodology-modes-guide.md)
- [scripts/wiki-mode.py](scripts/wiki-mode.py)
- [skills/wiki-mode/SKILL.md](skills/wiki-mode/SKILL.md)
- [tests/test_wiki_mode.py](tests/test_wiki_mode.py)

</details>



The `claude-obsidian` system implements four primary methodology modes (Generic, LYT, PARA, and Zettelkasten) that govern how the vault organizes knowledge. These modes act as a vault-local routing preference for new notes, determining where files are created without altering transaction safety or evidence rules [scripts/wiki-mode.py:2-13]().

## Overview of Methodology Modes

A methodology mode is the "single source of truth" for where new content of a specific type (source, entity, concept, session, or research) should be filed [scripts/wiki-mode.py:4-10](). The mode is persisted in `.vault-meta/mode.json` [scripts/wiki-mode.py:57-58](). If this configuration is absent, the vault defaults to `generic` mode, maintaining backward compatibility with earlier versions [scripts/wiki-mode.py:12-13]().

### Comparison of Modes

| Mode | Core Principle | Typical Routing Strategy |
| :--- | :--- | :--- |
| **Generic** | Typed folders | `wiki/sources/`, `wiki/entities/`, `wiki/concepts/` [scripts/wiki-mode.py:94-99]() |
| **LYT** | Maps of Content (MOCs) | Atomic notes flat under `wiki/notes/` [scripts/wiki-mode.py:79-82]() |
| **PARA** | Actionability | `projects/`, `areas/`, `resources/`, `archives/` [scripts/wiki-mode.py:83-88]() |
| **Zettelkasten** | Atomic IDs | Flat `wiki/` with timestamp-UUID prefixes [scripts/wiki-mode.py:89-93]() |

Sources: [scripts/wiki-mode.py:74-101](), [docs/methodology-modes-guide.md:8-14]()

---

## The Routing Engine

The `scripts/wiki-mode.py` script serves as the compatibility router. It provides a CLI for other skills—such as `wiki-ingest`, `save`, and `autoresearch`—to determine where to place a new note based on its type and name [scripts/wiki-mode.py:19-22]().

### Natural Language to Code Entity Routing
This diagram illustrates how the `wiki-mode.py` router maps abstract content types to specific filesystem paths based on the active mode configuration.

**Content Type to Filesystem Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Intent: 'Save a new concept'"]
    end

    subgraph "Code Entity Space: scripts/wiki-mode.py"
        Router["route_path(mode, type, name)"]
        Config["load_config() -> .vault-meta/mode.json"]
    end

    subgraph "Vault Filesystem Space"
        GenericPath["wiki/concepts/Name.md"]
        LYTPath["wiki/notes/Name.md"]
        PARAPath["wiki/resources/Name.md"]
        ZettelPath["wiki/ID-Slug.md"]
    end

    User --> Router
    Config -.-> Router
    Router -- "mode: generic" --> GenericPath
    Router -- "mode: lyt" --> LYTPath
    Router -- "mode: para" --> PARAPath
    Router -- "mode: zettelkasten" --> ZettelPath
```
Sources: [scripts/wiki-mode.py:175-230](), [tests/test_wiki_mode.py:117-200]()

---

## Configuration and Management

Changing a mode is a protected operation handled by the `claude_obsidian.transaction` core. It requires a two-step "dry-run then apply" workflow to ensure the user reviews the structural changes [bin/setup-mode.sh:22-26]().

*   **Mode Discovery:** The command `python3 scripts/claude-obsidian.py mode get` retrieves the current active mode [bin/setup-mode.sh:60-65]().
*   **Transactional Updates:** Mode changes are recorded as a configuration transaction, pinning a `generated-at` timestamp and an `approved-plan-sha256` [bin/setup-mode.sh:72-77]().
*   **Safety Invariants:** Switching modes only affects *future* notes. The system never automatically moves existing files or rewrites links as a side effect of a mode change [docs/methodology-modes-guide.md:77-79]().

For detailed configuration workflows and Zettelkasten ID formats, see **[Mode Configuration & wiki-mode.py](#5.1)**.

---

## Mode-Specific Templates

Each methodology mode utilizes specific templates to ensure the resulting notes adhere to the chosen philosophy's structural requirements. For example, LYT mode prioritizes `moc-template.md` for navigation, while PARA utilizes project-specific metadata [scripts/wiki-mode.py:22]().

### Mode Logic Integration
The following diagram shows how the `wiki-mode.py` helper integrates with the primary Python CLI to manage vault state.

**Vault Mode System Architecture**
```mermaid
graph LR
    CLI["scripts/claude-obsidian.py"] -- "calls" --> ModeHelper["scripts/wiki-mode.py"]
    ModeHelper -- "reads" --> MetaJSON[".vault-meta/mode.json"]
    
    subgraph "Core Logic: claude_obsidian/"
        ModeHelper -- "uses" --> Paths["paths.py: resolve_vault_root"]
        ModeHelper -- "uses" --> Trans["transaction.py: read_vault_regular"]
    end

    subgraph "Skills consumption"
        SaveSkill["skills/save/SKILL.md"] -- "queries route" --> ModeHelper
        IngestSkill["skills/wiki-ingest/SKILL.md"] -- "queries route" --> ModeHelper
    end
```
Sources: [scripts/wiki-mode.py:43-54](), [skills/wiki-mode/SKILL.md:14-22]()

For detailed schema definitions and template body structures, see **[Mode Templates (LYT, PARA, Zettelkasten)](#5.2)**.

---
**Sources:**
- [scripts/wiki-mode.py:1-101]()
- [bin/setup-mode.sh:1-78]()
- [docs/methodology-modes-guide.md:1-100]()
- [skills/wiki-mode/SKILL.md:1-91]()
- [tests/test_wiki_mode.py:49-200]()

---

