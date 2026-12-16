<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 3 Marketplace Architecture · fetched 2026-11-19 -->

# Marketplace Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)

</details>



This document describes the architecture and structure of the marketplace system in awesome-claude-skills. The marketplace is defined by a single manifest file (`.claude-plugin/marketplace.json`) that serves as the central registry for all 29 skills in the repository. This page covers the manifest schema, plugin registration format, category system, and the relationship between the marketplace definition and individual skill implementations.

For information about the internal structure of individual skills, see [Skill Structure](#5.2). For details on the five categories and their member skills, see [Skill Categories](#3.1).

## Marketplace Manifest File

The marketplace is defined by a JSON manifest located at `.claude-plugin/marketplace.json`. This file acts as the single source of truth for skill discovery, providing metadata and references to all skills available in the repository.

**Structure of `.claude-plugin/marketplace.json`:**

```mermaid
graph TB
    subgraph "marketplace.json Root"
        Schema["$schema<br/>Schema URL"]
        Name["name: 'awesome-claude-skills'"]
        Version["version: '1.0.0'"]
        Description["description<br/>Marketplace purpose"]
        Owner["owner<br/>ComposioHQ info"]
        Plugins["plugins[]<br/>Array of 29 skills"]
    end
    
    subgraph "Owner Object"
        OwnerName["name: 'ComposioHQ'"]
        OwnerEmail["email: 'tech@composio.dev'"]
    end
    
    subgraph "Plugin Entry Schema"
        PluginName["name<br/>skill-directory-name"]
        PluginDesc["description<br/>Skill purpose"]
        PluginSource["source<br/>./skill-directory-name"]
        PluginCategory["category<br/>Category identifier"]
    end
    
    Schema --> Name
    Name --> Version
    Version --> Description
    Description --> Owner
    Owner --> Plugins
    
    Owner --> OwnerName
    Owner --> OwnerEmail
    
    Plugins --> PluginName
    PluginName --> PluginDesc
    PluginDesc --> PluginSource
    PluginSource --> PluginCategory
```

Sources: [.claude-plugin/marketplace.json:1-186]()

## Schema and Root Metadata

The marketplace manifest references a JSON schema and contains top-level metadata about the marketplace itself.

| Field | Type | Purpose |
|-------|------|---------|
| `$schema` | string | References `https://anthropic.com/claude-code/marketplace.schema.json` |
| `name` | string | Marketplace identifier: `"awesome-claude-skills"` |
| `version` | string | Semantic version: `"1.0.0"` |
| `description` | string | Human-readable marketplace purpose |
| `owner` | object | Contains `name` and `email` fields for repository owner |
| `plugins` | array | Array of plugin objects, one per skill |

**Schema Reference:**

The `$schema` field points to Anthropic's official marketplace schema, which defines the structure and validation rules for marketplace manifests. This enables validation and IDE autocompletion when editing the file.

Sources: [.claude-plugin/marketplace.json:2-9]()

## Owner Configuration

The `owner` object identifies the entity responsible for maintaining the marketplace:

```json
{
  "owner": {
    "name": "ComposioHQ",
    "email": "tech@composio.dev"
  }
}
```

This information appears in marketplace listings and provides contact information for marketplace-level issues (as opposed to issues with individual skills).

Sources: [.claude-plugin/marketplace.json:6-9]()

## Plugin Registration Structure

Each skill in the repository is registered as a plugin entry within the `plugins` array. The array contains 29 entries, one for each skill.

**Plugin Entry Schema:**

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | string | Yes | Unique skill identifier matching the directory name |
| `description` | string | Yes | Brief explanation of skill purpose and capabilities |
| `source` | string | Yes | Relative path to skill directory (e.g., `"./brand-guidelines"`) |
| `category` | string | Yes | Category identifier (see Category System below) |

**Example Plugin Entry:**

```json
{
  "name": "brand-guidelines",
  "description": "Applies Anthropic's official brand colors and typography to artifacts for consistent visual identity and professional design standards.",
  "source": "./brand-guidelines",
  "category": "business-marketing"
}
```

Sources: [.claude-plugin/marketplace.json:12-16]()

## Category System

Skills are organized into five categories using standardized category identifiers. The category system enables filtering and organization in marketplace UIs.

**Category Identifiers and Distribution:**

```mermaid
graph TB
    Plugins["plugins[] Array<br/>27 total entries"]
    
    subgraph "Category: business-marketing"
        BM1["brand-guidelines"]
        BM2["competitive-ads-extractor"]
        BM3["domain-name-brainstormer"]
        BM4["internal-comms"]
        BM5["lead-research-assistant"]
    end
    
    subgraph "Category: communication-writing"
        CW1["content-research-writer"]
        CW2["meeting-insights-analyzer"]
        CW3["twitter-algorithm-optimizer"]
    end
    
    subgraph "Category: creative-media"
        CM1["canvas-design"]
        CM2["image-enhancer"]
        CM3["slack-gif-creator"]
        CM4["theme-factory"]
        CM5["video-downloader"]
        CM6["algorithmic-art"]
    end
    
    subgraph "Category: development"
        DEV1["artifacts-builder"]
        DEV2["changelog-generator"]
        DEV3["developer-growth-analysis"]
        DEV4["mcp-builder"]
        DEV5["skill-creator"]
        DEV6["webapp-testing"]
        DEV7["template-skill"]
    end
    
    subgraph "Category: productivity-organization"
        PO1["file-organizer"]
        PO2["invoice-organizer"]
        PO3["raffle-winner-picker"]
        PO4["tailored-resume-generator"]
        PO5["document-skills-docx"]
        PO6["document-skills-pdf"]
        PO7["document-skills-pptx"]
        PO8["document-skills-xlsx"]
    end
    
    Plugins --> BM1
    Plugins --> CW1
    Plugins --> CM1
    Plugins --> DEV1
    Plugins --> PO1
```

**Category Identifier Reference:**

| Category Identifier | Count | Purpose |
|---------------------|-------|---------|
| `business-marketing` | 5 | Brand identity, competitive analysis, lead generation |
| `communication-writing` | 3 | Content creation, meeting analysis, social media optimization |
| `creative-media` | 6 | Visual art, image processing, video operations |
| `development` | 7 | Code tools, testing, skill creation |
| `productivity-organization` | 8 | File management, document processing |

Sources: [.claude-plugin/marketplace.json:15-184]()

## Marketplace-to-Implementation Mapping

The marketplace manifest references individual skill implementations through the `source` field. This creates a one-to-one mapping between plugin entries and skill directories.

**Directory Resolution:**

```mermaid
graph LR
    subgraph "marketplace.json Plugin Entry"
        Entry["Plugin Object"]
        NameField["name: 'brand-guidelines'"]
        SourceField["source: './brand-guidelines'"]
    end
    
    subgraph "File System"
        Root["/awesome-claude-skills"]
        MarketplaceDir[".claude-plugin/"]
        SkillDir["brand-guidelines/"]
        SkillMD["SKILL.md"]
        Scripts["scripts/"]
        Templates["templates/"]
    end
    
    Entry --> NameField
    Entry --> SourceField
    
    SourceField -.->|"Resolves to"| SkillDir
    
    Root --> MarketplaceDir
    Root --> SkillDir
    SkillDir --> SkillMD
    SkillDir --> Scripts
    SkillDir --> Templates
```

**Path Resolution Rules:**

1. The `source` field uses relative paths from repository root
2. Path format: `"./skill-directory-name"`
3. The directory name matches the plugin `name` field
4. Each skill directory must contain a `SKILL.md` file
5. Optional subdirectories (`scripts/`, `templates/`, `resources/`) may exist

Sources: [.claude-plugin/marketplace.json:14-15](), [README.md:186-192]()

## Document Skills Family

Four document processing skills share a common parent directory but are registered as separate plugins:

```mermaid
graph TB
    subgraph "marketplace.json Entries"
        DocxEntry["name: 'document-skills-docx'<br/>source: './document-skills/docx'"]
        PdfEntry["name: 'document-skills-pdf'<br/>source: './document-skills/pdf'"]
        PptxEntry["name: 'document-skills-pptx'<br/>source: './document-skills/pptx'"]
        XlsxEntry["name: 'document-skills-xlsx'<br/>source: './document-skills/xlsx'"]
    end
    
    subgraph "File System Structure"
        DocRoot["document-skills/"]
        DocxDir["docx/<br/>SKILL.md"]
        PdfDir["pdf/<br/>SKILL.md"]
        PptxDir["pptx/<br/>SKILL.md"]
        XlsxDir["xlsx/<br/>SKILL.md"]
    end
    
    DocxEntry -.->|"Resolves to"| DocxDir
    PdfEntry -.->|"Resolves to"| PdfDir
    PptxEntry -.->|"Resolves to"| PptxDir
    XlsxEntry -.->|"Resolves to"| XlsxDir
    
    DocRoot --> DocxDir
    DocRoot --> PdfDir
    DocRoot --> PptxDir
    DocRoot --> XlsxDir
```

This demonstrates that skills can be organized in subdirectories while maintaining individual plugin entries. Each document format is treated as a separate skill with its own `SKILL.md` file.

Sources: [.claude-plugin/marketplace.json:162-184]()

## Skill Discovery Flow

Claude platforms use the marketplace manifest to discover and load skills. The discovery process follows a consistent pattern across Claude.ai, Claude Code, and the Claude API.

**Discovery and Loading Process:**

```mermaid
sequenceDiagram
    participant Platform as "Claude Platform"
    participant Manifest as "marketplace.json"
    participant SkillDir as "Skill Directory"
    participant SkillMD as "SKILL.md"
    
    Platform->>Manifest: "Read marketplace.json"
    Manifest->>Platform: "Return plugins[] array"
    
    Platform->>Platform: "Filter by category (optional)"
    Platform->>Platform: "Select skill by name"
    
    Platform->>Manifest: "Get source path"
    Manifest->>Platform: "Return './skill-name'"
    
    Platform->>SkillDir: "Resolve source path"
    SkillDir->>Platform: "Locate directory"
    
    Platform->>SkillMD: "Read SKILL.md"
    SkillMD->>Platform: "Return skill instructions"
    
    Platform->>Platform: "Load skill into context"
```

**Loading Mechanisms by Platform:**

| Platform | Manifest Location | Loading Behavior |
|----------|------------------|------------------|
| Claude.ai | Cloud-hosted marketplace | Skills loaded on-demand from UI |
| Claude Code | `~/.config/claude-code/skills/` | Local directory scan, no manifest required |
| Claude API | Passed via `skills` parameter | Skills referenced by identifier |

Sources: [README.md:136-178]()

## Plugin Array Order and Indexing

The `plugins` array in the marketplace manifest is ordered by category. Within each category, skills appear in alphabetical order by name.

**Category Grouping in plugins[] Array:**

| Array Indices | Category | Count |
|--------------|----------|-------|
| [0-4] | `business-marketing` | 5 skills |
| [5-7] | `communication-writing` | 3 skills |
| [8-13] | `creative-media` | 6 skills |
| [14-20] | `development` | 7 skills |
| [21-28] | `productivity-organization` | 8 skills |

This ordering enables efficient category-based filtering and maintains a logical structure for marketplace browsing interfaces.

Sources: [.claude-plugin/marketplace.json:10-185]()

## Description Field Guidelines

Each plugin's `description` field follows a consistent format to ensure clarity and discoverability:

**Description Structure:**
1. **Action verb**: Describes what the skill does (e.g., "Applies", "Creates", "Analyzes")
2. **Specific capability**: Details the skill's primary function
3. **Use cases**: Explains when or why to use the skill

**Examples from marketplace.json:**

```
"Applies Anthropic's official brand colors and typography to artifacts for consistent visual identity and professional design standards."

"Creates beautiful visual art in PNG and PDF documents using design philosophy and aesthetic principles for posters, designs, and static pieces."

"Analyzes meeting transcripts to uncover behavioral patterns including conflict avoidance, speaking ratios, filler words, and leadership style."
```

The description appears in marketplace listings, search results, and skill selection UIs, making it critical for skill discovery.

Sources: [.claude-plugin/marketplace.json:13-184]()

## Name Field Constraints

The `name` field serves as the unique identifier for each skill and must follow specific constraints:

**Naming Rules:**
- Use lowercase with hyphens (kebab-case)
- Match the skill directory name exactly
- Be unique across all plugins in the marketplace
- Be descriptive enough for command-line usage
- Avoid generic terms that could conflict with future skills

**Name-to-Directory Mapping:**

| Plugin Name | Source Path | Directory Name |
|------------|-------------|----------------|
| `brand-guidelines` | `./brand-guidelines` | `brand-guidelines/` |
| `artifacts-builder` | `./artifacts-builder` | `artifacts-builder/` |
| `document-skills-docx` | `./document-skills/docx` | `docx/` (nested) |

The one-to-one correspondence between name and source path ensures predictable skill loading and prevents conflicts.

Sources: [.claude-plugin/marketplace.json:12-183]()

## Marketplace Version Management

The marketplace uses semantic versioning in the `version` field to track changes to the marketplace structure or plugin collection.

**Version Format:** `"1.0.0"` (MAJOR.MINOR.PATCH)

**Version Increment Scenarios:**

| Change Type | Version Update | Example |
|------------|----------------|---------|
| Add new skill | MINOR | 1.0.0 → 1.1.0 |
| Remove skill | MAJOR | 1.0.0 → 2.0.0 |
| Update skill description | PATCH | 1.0.0 → 1.0.1 |
| Change category structure | MAJOR | 1.0.0 → 2.0.0 |
| Rename skill | MAJOR | 1.0.0 → 2.0.0 |

The current version is `"1.0.0"`, indicating the initial stable release of the marketplace.

Sources: [.claude-plugin/marketplace.json:4]()

## Relationship to README.md

The marketplace manifest and the repository README maintain parallel information about skills, but serve different purposes.

**Information Redundancy:**

```mermaid
graph TB
    subgraph "marketplace.json"
        ManifestPlugins["plugins[] array<br/>29 entries"]
        ManifestName["Plugin name field"]
        ManifestDesc["Plugin description field"]
        ManifestSource["Plugin source path"]
        ManifestCategory["Plugin category field"]
    end
    
    subgraph "README.md"
        ReadmeSkills["Skills sections<br/>5 categories"]
        ReadmeLinks["Skill links to directories"]
        ReadmeDesc["Skill descriptions"]
        ReadmeAttrib["Author attributions"]
    end
    
    ManifestPlugins -.->|"Parallel to"| ReadmeSkills
    ManifestName -.->|"Matches"| ReadmeLinks
    ManifestDesc -.->|"Similar to"| ReadmeDesc
    ManifestCategory -.->|"Groups"| ReadmeSkills
    
    ReadmeAttrib -.->|"Additional in README"| ReadmeDesc
```

**Key Differences:**

| Aspect | marketplace.json | README.md |
|--------|-----------------|-----------|
| Purpose | Machine-readable skill registry | Human-readable documentation |
| Categories | Identifier strings | Section headers with descriptions |
| Descriptions | Brief, standardized format | May include author attribution |
| External Skills | Not included | Listed with external GitHub links |
| Format | Strict JSON schema | Flexible Markdown |

The README includes community-contributed skills from external repositories, while the marketplace only lists skills within the awesome-claude-skills repository.

Sources: [.claude-plugin/marketplace.json:1-186](), [README.md:52-133]()

## Integration with Claude Platforms

The marketplace manifest format is designed for consumption by Claude's skill loading systems across all three platforms.

**Platform-Specific Loading:**

```mermaid
graph TB
    Manifest["marketplace.json<br/>Central Registry"]
    
    subgraph "Claude.ai Web Interface"
        WebUI["Skills Marketplace UI"]
        WebCache["Browser Storage"]
        WebActivation["Skill Activation"]
    end
    
    subgraph "Claude Code CLI"
        CodeDir["~/.config/claude-code/skills/"]
        CodeScan["Directory Scanner"]
        CodeLoad["Automatic Loading"]
    end
    
    subgraph "Claude API"
        APIParam["skills parameter"]
        APIValidation["Skill ID Resolution"]
        APIContext["Context Injection"]
    end
    
    Manifest -->|"Fetched on marketplace load"| WebUI
    WebUI --> WebCache
    WebCache --> WebActivation
    
    Manifest -.->|"Not directly used<br/>Local directory scan"| CodeScan
    CodeDir --> CodeScan
    CodeScan --> CodeLoad
    
    Manifest -.->|"Referenced by ID"| APIValidation
    APIParam --> APIValidation
    APIValidation --> APIContext
```

**Platform Behaviors:**

- **Claude.ai**: Fetches marketplace.json from a hosted source, displays skills in UI by category
- **Claude Code**: Does not require marketplace.json; scans local `~/.config/claude-code/skills/` directory
- **Claude API**: References skills by their `name` identifier via the `skills` parameter

Sources: [README.md:134-178](), [.claude-plugin/marketplace.json:1-174]()

---

