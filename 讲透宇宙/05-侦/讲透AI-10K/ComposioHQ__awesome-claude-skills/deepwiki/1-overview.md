<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the **awesome-claude-skills** repository, a curated marketplace of 27 practical Claude Skills that enhance productivity across Claude.ai, Claude Code, and the Claude API. This overview covers the repository structure, marketplace architecture, skill categories, and how skills integrate with Claude platforms.

For detailed instructions on using skills, see [Using Skills](#2.1). For information about creating new skills, see [Contributing](#5). For documentation of specific major skills, see [Core Skills](#4).

**Sources:** [README.md:1-23](), [.claude-plugin/marketplace.json:1-10]()

## Repository Purpose

The repository serves as both a marketplace catalog and implementation source for Claude Skills—customizable workflows that teach Claude how to perform specific tasks in a repeatable, standardized manner. The repository enables:

- **Discovery**: Central catalog of available skills through `.claude-plugin/marketplace.json`
- **Distribution**: Portable skill implementations that work across all Claude platforms
- **Contribution**: Structured process for community members to add new skills
- **Integration**: Reference implementations demonstrating external technology integrations (MCP, Composio, Playwright)

**Sources:** [README.md:48-50](), [.claude-plugin/marketplace.json:2-9]()

## Repository Structure

The repository follows a flat directory structure where each skill resides in its own folder at the root level:

```
awesome-claude-skills/
├── .claude-plugin/
│   └── marketplace.json          # Central skill registry
├── README.md                      # User documentation
├── CONTRIBUTING.md                # Contribution guidelines
├── artifacts-builder/             # Skill implementation
│   └── SKILL.md
├── brand-guidelines/              # Skill implementation
│   └── SKILL.md
├── canvas-design/                 # Skill implementation
│   └── SKILL.md
├── document-skills/               # Skill family
│   ├── docx/
│   ├── pdf/
│   ├── pptx/
│   └── xlsx/
└── [23 other skill directories]
```

**Sources:** [README.md:1-277](), [.claude-plugin/marketplace.json:10-174]()

### Marketplace Manifest Structure

The `.claude-plugin/marketplace.json` file serves as the single source of truth for skill registration. It defines the marketplace metadata and catalog:

```mermaid
graph TB
    ManifestRoot["marketplace.json"]
    Schema["$schema<br/>JSON Schema Validation"]
    Metadata["Marketplace Metadata"]
    PluginsArray["plugins[]<br/>27 Skill Entries"]
    
    MetaName["name: awesome-claude-skills"]
    MetaVersion["version: 1.0.0"]
    MetaDesc["description"]
    MetaOwner["owner: ComposioHQ"]
    
    PluginEntry["Plugin Entry"]
    PluginName["name"]
    PluginDesc["description"]
    PluginSource["source: ./skill-folder"]
    PluginCategory["category"]
    
    ManifestRoot --> Schema
    ManifestRoot --> Metadata
    ManifestRoot --> PluginsArray
    
    Metadata --> MetaName
    Metadata --> MetaVersion
    Metadata --> MetaDesc
    Metadata --> MetaOwner
    
    PluginsArray --> PluginEntry
    
    PluginEntry --> PluginName
    PluginEntry --> PluginDesc
    PluginEntry --> PluginSource
    PluginEntry --> PluginCategory
```

**Diagram: marketplace.json Schema Structure**

The manifest contains:
- **Schema reference**: `$schema` field pointing to `https://anthropic.com/claude-code/marketplace.schema.json`
- **Marketplace metadata**: `name`, `version`, `description`, `owner` fields
- **Plugin catalog**: `plugins` array with 27 entries, each containing `name`, `description`, `source`, and `category`

**Sources:** [.claude-plugin/marketplace.json:1-174]()

### Marketplace to Implementation Mapping

Each entry in the `plugins` array maps to a physical skill directory:

| marketplace.json Field | Example Value | Physical Location |
|------------------------|---------------|-------------------|
| `plugins[0].name` | `"brand-guidelines"` | `./brand-guidelines/` |
| `plugins[0].source` | `"./brand-guidelines"` | Root-level directory |
| `plugins[0].category` | `"business-marketing"` | Used for README organization |
| `plugins[0].description` | Skill summary | Duplicated in `SKILL.md` |

**Sources:** [.claude-plugin/marketplace.json:11-16]()

## Skill Categories

Skills are organized into five categories, with distribution as follows:

```mermaid
graph LR
    subgraph CategoryDistribution["Category Distribution (27 Skills)"]
        BM["business-marketing<br/>5 skills"]
        CW["communication-writing<br/>2 skills"]
        CM["creative-media<br/>6 skills"]
        DEV["development<br/>7 skills"]
        PO["productivity-organization<br/>7 skills"]
    end
```

**Diagram: Skill Category Distribution**

For detailed information about each category and complete skill listings, see [Skill Categories](#3.1).

**Sources:** [.claude-plugin/marketplace.json:10-174]()

### Category Breakdown

| Category | Count | Representative Skills | Primary Use Cases |
|----------|-------|----------------------|-------------------|
| `business-marketing` | 5 | `brand-guidelines`, `competitive-ads-extractor`, `lead-research-assistant` | Brand identity, marketing analysis, lead generation |
| `communication-writing` | 2 | `content-research-writer`, `meeting-insights-analyzer` | Content creation, communication analysis |
| `creative-media` | 6 | `canvas-design`, `image-enhancer`, `slack-gif-creator` | Visual art, media processing, design |
| `development` | 7 | `artifacts-builder`, `mcp-builder`, `skill-creator` | Web development, tool creation, testing |
| `productivity-organization` | 7 | `file-organizer`, `document-skills-*` | File management, document processing |

**Sources:** [.claude-plugin/marketplace.json:10-174](), [README.md:54-133]()

## Platform Integration Architecture

Skills integrate with three Claude platforms, each with different storage and activation mechanisms:

```mermaid
graph TB
    SkillSource["Skill Implementation<br/>skill-name/SKILL.md"]
    
    subgraph ClaudePlatforms["Claude Platforms"]
        ClaudeAI["Claude.ai Web Interface<br/>Skills Marketplace UI"]
        ClaudeCode["Claude Code CLI<br/>~/.config/claude-code/skills/"]
        ClaudeAPI["Claude API<br/>skills parameter"]
    end
    
    subgraph ActivationMethods["Activation Methods"]
        UIActivation["UI: Skill icon (🧩)<br/>Auto-activation"]
        CLIActivation["CLI: Auto-load on startup<br/>from skills directory"]
        APIActivation["API: skills=['skill-id']<br/>in messages.create()"]
    end
    
    SkillSource --> ClaudeAI
    SkillSource --> ClaudeCode
    SkillSource --> ClaudeAPI
    
    ClaudeAI --> UIActivation
    ClaudeCode --> CLIActivation
    ClaudeAPI --> APIActivation
```

**Diagram: Platform Integration Points**

### Platform-Specific Integration

**Claude.ai Web Interface:**
- Skills accessed through marketplace UI (skill icon 🧩)
- Automatic skill activation based on task context
- Skills can be uploaded as custom implementations

**Claude Code CLI:**
- Skills stored in `~/.config/claude-code/skills/` directory
- Each skill in its own subdirectory with `SKILL.md` file
- Auto-loaded on `claude` command execution
- Activation based on task relevance

**Claude API:**
- Skills passed as `skills` parameter in `client.messages.create()`
- Requires skill ID from marketplace
- Example: `skills=["skill-id-here"]`

**Sources:** [README.md:136-178]()

## Canonical Skill Structure

Every skill follows a standardized directory structure with required and optional components:

```mermaid
graph TB
    SkillDir["skill-name/"]
    
    RequiredFiles["Required Files"]
    SkillMD["SKILL.md<br/>Frontmatter + Instructions"]
    
    OptionalDirs["Optional Directories"]
    Scripts["scripts/<br/>Helper scripts"]
    Templates["templates/<br/>Document templates"]
    Resources["resources/<br/>Reference files"]
    License["LICENSE.txt<br/>Licensing info"]
    
    Frontmatter["YAML Frontmatter"]
    FrontName["name: skill-name"]
    FrontDesc["description: Summary"]
    
    Content["Markdown Content"]
    Purpose["## Purpose"]
    Instructions["## Instructions"]
    Examples["## Examples"]
    
    SkillDir --> RequiredFiles
    SkillDir --> OptionalDirs
    
    RequiredFiles --> SkillMD
    
    OptionalDirs --> Scripts
    OptionalDirs --> Templates
    OptionalDirs --> Resources
    OptionalDirs --> License
    
    SkillMD --> Frontmatter
    SkillMD --> Content
    
    Frontmatter --> FrontName
    Frontmatter --> FrontDesc
    
    Content --> Purpose
    Content --> Instructions
    Content --> Examples
```

**Diagram: Canonical Skill Structure**

For detailed documentation of skill structure requirements and the contribution process, see [Skill Structure](#5.2).

**Sources:** [README.md:182-219]()

## Key Skills Overview

Three skills represent the most complex implementations in the repository:

| Skill | Category | Primary Technology | Output Format |
|-------|----------|-------------------|---------------|
| `artifacts-builder` | `development` | React + TypeScript + Vite + Tailwind CSS + shadcn/ui | `bundle.html` |
| `brand-guidelines` | `business-marketing` | Anthropic brand system (colors, typography) | Branded artifacts |
| `canvas-design` | `creative-media` | Design philosophy + 10+ custom fonts | `.png`, `.pdf` |

These skills demonstrate advanced patterns:
- **Multi-file workflows**: Scripts for initialization and bundling (`artifacts-builder`)
- **Resource dependencies**: Font assets and design systems (`canvas-design`, `brand-guidelines`)
- **Complex integrations**: External tools and build pipelines (`artifacts-builder`)

For comprehensive documentation of these skills, see [Core Skills](#4).

**Sources:** [.claude-plugin/marketplace.json:11-16](), [.claude-plugin/marketplace.json:54-57](), [.claude-plugin/marketplace.json:90-93]()

## Integration Technologies

Skills leverage external technologies to extend Claude's capabilities:

```mermaid
graph LR
    subgraph SkillLayer["Skill Layer"]
        MCPSkills["mcp-builder<br/>MCP Server Creation"]
        WebSkills["webapp-testing<br/>Playwright Automation"]
        ComposioSkills["Business Skills<br/>Composio Integration"]
        ArtifactSkills["artifacts-builder<br/>React/Vite Pipeline"]
    end
    
    subgraph TechLayer["Integration Technologies"]
        MCP["Model Context Protocol<br/>LLM-API Bridge"]
        Playwright["Playwright<br/>Browser Automation"]
        Composio["Composio<br/>500+ App Connections"]
        Bundler["Parcel/Vite<br/>Frontend Build"]
    end
    
    MCPSkills --> MCP
    WebSkills --> Playwright
    ComposioSkills --> Composio
    ArtifactSkills --> Bundler
```

**Diagram: External Technology Integration Points**

### Integration Patterns

**Model Context Protocol (MCP):**
- `mcp-builder` skill guides creation of MCP servers
- Enables skills to integrate external APIs and services
- Supports Python and TypeScript implementations

**Composio Platform:**
- Provides connections to 500+ applications
- Used by business and marketing skills for external data access
- Documented at https://composio.dev

**Playwright:**
- Browser automation for testing and validation
- Used by `webapp-testing` skill
- Enables UI interaction and screenshot capture

**Frontend Build Tools:**
- Parcel and Vite for bundling React applications
- Used by `artifacts-builder` to create self-contained HTML artifacts
- Produces single-file `bundle.html` output

**Sources:** [README.md:26](), [.claude-plugin/marketplace.json:109-111](), [.claude-plugin/marketplace.json:120-123]()

## Skill Families

Several skills form cohesive families addressing related use cases:

### Document Skills Family

The `document-skills` directory contains four specialized skills for office document formats:

```mermaid
graph TB
    DocFamily["document-skills/"]
    
    DOCX["docx/<br/>document-skills-docx<br/>Word Documents"]
    PDF["pdf/<br/>document-skills-pdf<br/>PDF Documents"]
    PPTX["pptx/<br/>document-skills-pptx<br/>PowerPoint Slides"]
    XLSX["xlsx/<br/>document-skills-xlsx<br/>Excel Spreadsheets"]
    
    DocFamily --> DOCX
    DocFamily --> PDF
    DocFamily --> PPTX
    DocFamily --> XLSX
```

**Diagram: Document Skills Family Structure**

Each skill in the family:
- Handles a specific document format (`.docx`, `.pdf`, `.pptx`, `.xlsx`)
- Registered as separate plugin in `marketplace.json`
- Categorized under `productivity-organization`
- Shares the `document-skills` directory structure

**Sources:** [.claude-plugin/marketplace.json:149-172]()

### Meta-Skills

Skills for creating other skills:

| Skill | Purpose | Output |
|-------|---------|--------|
| `skill-creator` | Guides creation of new Claude Skills | Skill directory with `SKILL.md` |
| `template-skill` | Template demonstrating skill structure | Reusable skill skeleton |
| `mcp-builder` | Creates MCP server implementations | Python or TypeScript MCP server |

**Sources:** [.claude-plugin/marketplace.json:114-117](), [.claude-plugin/marketplace.json:126-129](), [.claude-plugin/marketplace.json:109-111]()

## Repository Maintenance

The repository maintains quality through standardized processes:

### Required Components

1. **Marketplace registration**: Entry in `.claude-plugin/marketplace.json` `plugins` array
2. **README listing**: Entry in appropriate category section of `README.md`
3. **Skill implementation**: Directory with `SKILL.md` file
4. **Contribution guidelines**: Adherence to `CONTRIBUTING.md` requirements

### Quality Standards

Skills must satisfy seven requirements before acceptance:
1. Solve real problems
2. Be well-documented
3. Be accessible to non-technical users
4. Include examples
5. Be tested across all three Claude platforms
6. Perform safe operations
7. Be portable across environments

For detailed contribution guidelines, see [Contributing](#5).

**Sources:** [README.md:230-245]()

## External Resources

The repository references official Anthropic documentation and community resources:

**Official Documentation:**
- Claude Skills Overview: https://www.anthropic.com/news/skills
- Skills User Guide: https://support.claude.com/en/articles/12512180-using-skills-in-claude
- Creating Custom Skills: https://support.claude.com/en/articles/12512198-creating-custom-skills
- Skills API Documentation: https://docs.claude.com/en/api/skills-guide

**Community Resources:**
- Anthropic Skills Repository: https://github.com/anthropics/skills
- Claude Community: https://community.anthropic.com
- Skills Marketplace: https://claude.ai/marketplace

**Sources:** [README.md:247-267]()

---

