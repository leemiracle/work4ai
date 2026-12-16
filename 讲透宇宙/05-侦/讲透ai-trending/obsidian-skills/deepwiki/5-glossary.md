<!-- source: DeepWiki mcp.deepwiki.com · repo obsidianmd/obsidian-skills · page 5 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [plugins/obsidian/plugin.json](plugins/obsidian/plugin.json)
- [plugins/obsidian/skills/obsidian-bases/SKILL.md](plugins/obsidian/skills/obsidian-bases/SKILL.md)

</details>



## Purpose and Scope

This page provides technical definitions and domain term explanations for key concepts, schemas, file formats, and execution mechanisms used across the `obsidian-skills` repository. It links high-level domain terminology directly to underlying manifests, configuration files, and skill specifications in the codebase.

---

## Core Domain & Agent Architecture Terms

### Agent Skills Specification
An open specification defining how AI agents discover and invoke local or packaged capabilities [README.md:3]. The skills in this repository comply with this standard, providing prompt-driven instructions via markdown files.
* Sources: [README.md:3-3]()

### SKILL.md
The primary instruction and metadata file required by the Agent Skills specification for each skill directory. It contains frontmatter specifying the skill name and description, followed by detailed workflow instructions, schemas, and rule references [plugins/obsidian/skills/obsidian-bases/SKILL.md:1-4].
* Sources: [plugins/obsidian/skills/obsidian-bases/SKILL.md:1-4]()

### Local Executor
An execution requirement flag (`"requires_local_executor": true`) specified in OpenAI and agent plugin extensions [plugins/obsidian/plugin.json:21-23]. It indicates that the plugin operations execute on the user's local machine via desktop applications or companion CLI tools rather than a remote cloud sandbox.
* Sources: [plugins/obsidian/plugin.json:21-23]()

### Model Context Protocol (MCP)
A protocol referenced in the plugin description as a planned architecture for remote vault interaction and mobile execution without requiring the local desktop CLI running continuously [plugins/obsidian/plugin.json:27].
* Sources: [plugins/obsidian/plugin.json:27-27]()

### Personal Knowledge Management (PKM)
A keyword category used in metadata manifests (`keywords`) to classify Obsidian as a tool for organizing personal notes, literature, and knowledge bases [plugins/obsidian/plugin.json:13-20].
* Sources: [plugins/obsidian/plugin.json:13-20]()

### Marketplace Manifest
A root-level registry or directory metadata file used by agent frameworks (such as Claude Code and Cursor) to discover, list, and install the Obsidian plugin bundle [README.md:16, README.md:61].
* Sources: [README.md:16-16](), [README.md:61-61]()

### Per-Host Plugin Manifest
Configuration files (such as `plugins/obsidian/plugin.json`) adhering to agent plugin schemas that define metadata, extensions (`com.openai`), review prompts, and release notes for specific agent hosts [plugins/obsidian/plugin.json:1-64].
* Sources: [plugins/obsidian/plugin.json:1-64]()

---

## Vault & Format Definitions

### Vault
A local or cloud-synced directory containing Markdown files, attachments, and metadata configurations managed by Obsidian [README.md:1, plugins/obsidian/plugin.json:5].
* Sources: [README.md:1-1](), [plugins/obsidian/plugin.json:5-5]()

### Frontmatter Properties
Structured YAML metadata blocks placed at the top of Markdown files that define custom attributes, status values, dates, and relationships for notes [plugins/obsidian/skills/obsidian-bases/SKILL.md:131-135].
* Sources: [plugins/obsidian/skills/obsidian-bases/SKILL.md:131-135]()

### Bases
An Obsidian feature and file format (`.base`) that provides database-like views over vault notes using a YAML-based schema supporting filters, formulas, properties, and summaries [README.md:104, plugins/obsidian/skills/obsidian-bases/SKILL.md:10-52].
* Sources: [README.md:104-104](), [plugins/obsidian/skills/obsidian-bases/SKILL.md:10-52]()

### Kanban View
One of the core view types (`kanban`) configurable within `.base` files to display notes across columns grouped by property values [plugins/obsidian/plugin.json:60, plugins/obsidian/skills/obsidian-bases/SKILL.md:51-51].
* Sources: [plugins/obsidian/plugin.json:60-60](), [plugins/obsidian/skills/obsidian-bases/SKILL.md:51-51]()

### Duration Type
A temporal data type produced by subtracting date/time properties (e.g., `now() - file.ctime`), exposing properties like `.days` for use in formulas [plugins/obsidian/skills/obsidian-bases/SKILL.md:180-181].
* Sources: [plugins/obsidian/skills/obsidian-bases/SKILL.md:180-181]()

### Canvas
A spatial note-taking format (`.canvas`) defined in JSON that organizes nodes, edges, groups, and visual connections [README.md:105].
* Sources: [README.md:105-105]()

### Defuddle
A specialized CLI tool embedded as a skill (`obsidian-skills/plugins/obsidian/skills/defuddle`) that extracts clean Markdown from web pages by stripping away clutter and boilerplate [README.md:108].
* Sources: [README.md:108-108]()

### Knap
A template rendering utility embedded as a skill (`obsidian-skills/plugins/obsidian/skills/knap`) that generates batch Markdown files from JSON or CSV structured data sources [README.md:109].
* Sources: [README.md:109-109]()

### Headless
An operational mode (`obsidian-headless`) that allows agents to sync and publish Obsidian vaults directly from the command line without requiring the graphical desktop application to be running [README.md:107, plugins/obsidian/plugin.json:27].
* Sources: [README.md:107-107](), [plugins/obsidian/plugin.json:27-27]()

---

## Architectural Mapping Diagrams

### Diagram 1: Domain Concept to Code Entity Bridge
This diagram connects natural language domain concepts to their corresponding configuration files and schemas in the codebase.

```mermaid
graph TD
    A["AgentSkillsSpec"] --> B["README.md"]
    C["SkillDefinition"] --> D["SKILL.md"]
    E["PluginManifest"] --> F["plugins/obsidian/plugin.json"]
    G["DatabaseViewSchema"] --> H["obsidian-bases/SKILL.md"]
    I["WebExtractionTool"] --> J["plugins/obsidian/skills/defuddle"]
    K["TemplateEngineTool"] --> L["plugins/obsidian/skills/knap"]

    subgraph "NaturalLanguageSpace"
        A
        C
        E
        G
        I
        K
    end

    subgraph "CodeEntitySpace"
        B
        D
        F
        H
        J
        L
    end
```
* Sources: [README.md:3-3](), [plugins/obsidian/plugin.json:1-64](), [plugins/obsidian/skills/obsidian-bases/SKILL.md:1-52]()

### Diagram 2: Execution Context and Tool Routing Bridge
This diagram illustrates how high-level agent prompts are routed through local executors, CLI wrappers, and specialized binary skills.

```mermaid
graph TD
    M["UserPrompt"] --> N["LocalExecutorFlag"]
    N --> O["obsidian-cli"]
    N --> P["obsidian-headless"]
    O --> Q["ObsidianDesktopApp"]
    P --> R["CloudSyncPublishAPI"]
    M --> S["FormattingSkill"]
    S --> T["obsidian-markdown"]
    S --> U["json-canvas"]

    subgraph "AgentExecutionSpace"
        M
        N
        S
    end

    subgraph "RuntimeCodeSpace"
        O
        P
        Q
        R
        T
        U
    end
```
* Sources: [README.md:103-107](), [plugins/obsidian/plugin.json:23-27]()