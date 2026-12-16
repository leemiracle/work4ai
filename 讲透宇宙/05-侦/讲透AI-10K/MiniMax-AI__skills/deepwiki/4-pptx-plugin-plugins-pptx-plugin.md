<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/skills · page 4 PPTX Plugin (plugins/pptx-plugin) · fetched 2026-11-19 -->

# PPTX Plugin (plugins/pptx-plugin)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/pptx-plugin/.claude-plugin/marketplace.json](plugins/pptx-plugin/.claude-plugin/marketplace.json)
- [plugins/pptx-plugin/.claude-plugin/plugin.json](plugins/pptx-plugin/.claude-plugin/plugin.json)
- [plugins/pptx-plugin/README.md](plugins/pptx-plugin/README.md)

</details>



The `pptx-plugin` is a standalone, multi-agent orchestration system designed for professional PowerPoint generation and editing. Unlike the standard `pptx-generator` skill, this plugin is optimized for integration with AI agents (like Claude) using a specialized manifest and a distributed sub-agent architecture. It supports two primary workflows: **Generation from Scratch** using `PptxGenJS` code modules and **Template-based Editing** via XML manipulation [plugins/pptx-plugin/README.md:1-9]().

## Relationship to pptx-generator

While the `pptx-generator` skill provides the core logic for slide types and design recipes, the `pptx-plugin` serves as the deployment-ready package for external agents. It encapsulates the skills within a plugin manifest structure and introduces a high-level orchestration layer that coordinates multiple specialized agents to handle complex presentation structures [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5]().

## Plugin Manifests

The plugin is registered via standard manifest files that define its capabilities and metadata for agent discovery.

| File | Purpose |
|:---|:---|
| `.claude-plugin/plugin.json` | Defines the plugin name, version, and the text-only QA capability [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5](). |
| `.claude-plugin/marketplace.json` | Contains ownership information, versioning, and the internal skill path pointers [plugins/pptx-plugin/.claude-plugin/marketplace.json:1-22](). |

Sources: [plugins/pptx-plugin/.claude-plugin/plugin.json:1-5](), [plugins/pptx-plugin/.claude-plugin/marketplace.json:1-22]()

## Multi-Agent Orchestration Architecture

The `pptx-plugin` operates through a hierarchical orchestration model. Instead of a single agent attempting to generate an entire deck, the system delegates specific slide types to specialized sub-agents. This allows for concurrent generation (up to 5 agents) and ensures higher quality through focused prompts [plugins/pptx-plugin/README.md:38-48]().

### High-Level Workflow (Creation from Scratch)

Presentation generation follows a structured pipeline from requirement analysis to final compilation:

1.  **Requirements Analysis**: Search and understand user needs [plugins/pptx-plugin/README.md:35-35]().
2.  **Design Selection**: Use `color-font-skill` to define the visual identity [plugins/pptx-plugin/README.md:36-36]().
3.  **Outline Design**: Use `ppt-orchestra-skill` to create the PPT structure [plugins/pptx-plugin/README.md:37-37]().
4.  **Agent Spawning**: Trigger up to 5 concurrent sub-agents to write individual JavaScript slide modules [plugins/pptx-plugin/README.md:38-38]().
5.  **Compilation**: Aggregate all generated `.js` modules into a final `.pptx` file [plugins/pptx-plugin/README.md:39-39]().

### Code-to-Natural-Language Mapping

The following diagram bridges the agent prompt files (Natural Language Space) to the generated code artifacts and directory structure (Code Entity Space).

**Diagram: Multi-Agent to Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (Agent Prompts)"
        A1["cover-page-generator"]
        A2["table-of-contents-generator"]
        A3["section-divider-generator"]
        A4["content-page-generator"]
        A5["summary-page-generator"]
    end

    subgraph "CodeEntitySpace (File System)"
        D1["slides/slide-01.js"]
        D2["slides/slide-02.js"]
        D3["slides/imgs/"]
        D4["slides/output/presentation.pptx"]
    end

    A1 -- "Generates" --> D1
    A2 -- "Generates" --> D2
    A4 -- "Generates" --> D2
    D1 -- "ImportsImagesFrom" --> D3
    D2 -- "CompiledInto" --> D4
```
Sources: [plugins/pptx-plugin/README.md:41-65]()

## Specialized Slide Agents

The plugin utilizes five distinct agent types, each mapped to a specific slide role. These agents are responsible for generating `PptxGenJS` code that adheres to specific layout and branding rules, such as using `Microsoft YaHei` for Chinese and `Arial` for English [plugins/pptx-plugin/README.md:67-68]().

For details on the prompt engineering and context passing for these agents, see **[PPTX Plugin — Slide Agent Definitions](#4.1)**.

## Core Sub-Skills

The plugin's functionality is powered by five internal sub-skills that manage everything from the XML editing of existing files to the QA of generated content.

**Diagram: Sub-Skill Interaction Flow**
```mermaid
graph LR
    subgraph "OrchestrationAndLogic"
        SK1["ppt-orchestra-skill"]
        SK2["ppt-editing-skill"]
    end

    subgraph "DesignAndAssets"
        SK3["color-font-skill"]
        SK4["design-style-skill"]
    end

    subgraph "Execution"
        SK5["slide-making-skill"]
    end

    SK1 -- "Coordinates" --> SK5
    SK2 -- "Uses" --> SK4
    SK3 -- "ProvidesThemeTo" --> SK5
    SK4 -- "ProvidesLayoutTo" --> SK5
```
Sources: [plugins/pptx-plugin/README.md:24-39]()

### Creation vs. Editing
- **Creation**: Heavily relies on `slide-making-skill` and `ppt-orchestra-skill` to generate new JS-based slides [plugins/pptx-plugin/README.md:31-39]().
- **Editing**: Uses `python -m markitdown` for extraction and `ppt-editing-skill` for direct XML manipulation of templates [plugins/pptx-plugin/README.md:13-28]().

For details on how these skills interlock and the technical requirements for each, see **[PPTX Plugin — Sub-Skills](#4.2)**.

---

