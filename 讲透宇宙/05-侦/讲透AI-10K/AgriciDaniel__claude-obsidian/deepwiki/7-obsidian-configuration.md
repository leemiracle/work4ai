<!-- source: DeepWiki mcp.deepwiki.com · repo AgriciDaniel/claude-obsidian · page 7 Obsidian Configuration · fetched 2026-11-19 -->

# Obsidian Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/canvas/references/canvas-spec.md](skills/canvas/references/canvas-spec.md)
- [skills/wiki/references/css-snippets.md](skills/wiki/references/css-snippets.md)
- [skills/wiki/references/plugins.md](skills/wiki/references/plugins.md)

</details>



The `.obsidian/` directory contains the structural and visual configuration for the claude-obsidian vault. While the Python core and skills interact with Markdown files and JSON ledgers, the configuration files in `.obsidian/` define how a human user interacts with that data through the Obsidian interface. This includes UI layout, folder color-coding, plugin behavior, and graph visualization settings.

## Configuration Overview

The vault is configured to emphasize the hierarchical nature of the "LLM Wiki Pattern." It uses specific UI filters to hide implementation details (like skills and hooks) from the file explorer while highlighting the knowledge taxonomy through color-coded folders and custom callouts.

### System Layout to Code Entity Mapping

The following diagram bridges the high-level UI components to their respective configuration files and implementation scripts within the vault.

**Vault Configuration Map**
```mermaid
graph TD
    subgraph "Obsidian UI Layer"
        UI["Obsidian Interface"]
        FV["File Explorer"]
        GV["Graph View"]
        SN["CSS Snippets"]
        CNV["Canvas View"]
    end

    subgraph "Configuration Files (.obsidian/)"
        APP[".obsidian/app.json"]
        GRA[".obsidian/graph.json"]
        APPEAR[".obsidian/appearance.json"]
        SNIP[".obsidian/snippets/vault-colors.css"]
        WORK[".obsidian/workspace.json"]
    end

    subgraph "Skills & References"
        SK_CNV["skills/canvas/"]
        SPEC["canvas-spec.md"]
        PLUG["wiki/references/plugins.md"]
    end

    UI --> WORK
    FV --> APP
    GV --> GRA
    SN --> APPEAR
    APPEAR --> SNIP
    CNV --> SK_CNV
    SK_CNV --> SPEC
    UI -.-> PLUG
```
Sources: [skills/wiki/references/css-snippets.md:1-20](), [skills/canvas/references/canvas-spec.md:1-13](), [skills/wiki/references/plugins.md:1-10]()

---

## Appearance & CSS Snippets

The vault uses custom CSS to provide visual cues for the different types of knowledge stored in the wiki. This is managed via `appearance.json`, which enables specific snippets like `vault-colors.css`.

- **Vault Colors**: Implements a multi-color scheme to distinguish between `domains/`, `entities/`, `concepts/`, `sources/`, `questions/`, and `comparisons/` folders in the file explorer [skills/wiki/references/css-snippets.md:12-30]().
- **Custom Callouts**: Defines specific styling for `contradiction`, `gap`, `key-insight`, and `stale` callouts. These allow the LLM to flag data quality issues visually for the user [skills/wiki/references/css-snippets.md:33-49]().
- **Image Adjustments**: Support for `ITS-Image-Adjustments.css` allows for advanced image sizing via pipe syntax (e.g., `![[image.png|lp]]`).

For details, see [Appearance & CSS Snippets](#7.1).

## Community Plugins & Graph View

While claude-obsidian is designed to be "vanilla-first," specific plugins are recommended to enhance the knowledge loop.

- **Core Plugins**: Features like `Graph View`, `Canvas`, and `Properties` are central to the experience [skills/wiki/references/plugins.md:12-15]().
- **Community Plugins**: Recommended plugins include `Dataview` for dynamic indexing, `Templater` for note generation, and `Calendar` for temporal navigation [skills/wiki/references/plugins.md:31-33]().
- **Graph Groups**: The graph is configured with color groups that match the folder taxonomy (e.g., Blue for domains, Purple for entities, Yellow for concepts) [skills/wiki/references/css-snippets.md:59-71]().
- **CLI Transport**: The `wiki-cli` skill detects if the Obsidian CLI or Local REST API is available to perform UI-side actions like opening specific notes [skills/wiki/references/plugins.md:19-29]().

For details, see [Community Plugins & Graph View](#7.2).

---

## Canvas Integration

The `canvas` skill allows the agent to create and manipulate Obsidian Canvas files (`.canvas`). These are JSON files following the [JSON Canvas 1.0 specification](https://jsoncanvas.org/spec/1.0/).

**Canvas Entity Association**
```mermaid
graph LR
    subgraph "Canvas Logic"
        "Skill: /canvas" --> "ID Generator"
        "Skill: /canvas" --> "Auto-Positioning"
    end

    subgraph "Data Structures (JSON)"
        "ID Generator" --- HEX["16-char hex ID"]
        "Auto-Positioning" --- COORD["Coordinate System (x, y)"]
        HEX --- NODE["Node Type: text, file, group, link"]
        COORD --- EDGE["Edge: fromNode -> toNode"]
    end
```
Sources: [skills/canvas/references/canvas-spec.md:8-13](), [skills/canvas/references/canvas-spec.md:37-142](), [skills/canvas/references/canvas-spec.md:211-230]()

### Key Configuration Concepts
- **Coordinate System**: Canvas uses a system where `x` increases rightward and `y` increases downward. The origin `(0,0)` is the center of the viewport [skills/canvas/references/canvas-spec.md:17-32]().
- **Node Types**: Supports `text` (markdown), `file` (vault-relative paths), `group` (visual zones), and `link` (external URLs) [skills/canvas/references/canvas-spec.md:37-140]().
- **Color Palette**: Obsidian Canvas supports a fixed palette of 6 colors (Red, Orange, Yellow, Green, Blue, Purple) which the skill uses to categorize nodes [skills/canvas/references/canvas-spec.md:173-182]().

Sources: [skills/wiki/references/css-snippets.md:1-110](), [skills/wiki/references/plugins.md:1-48](), [skills/canvas/references/canvas-spec.md:1-232]()

---

