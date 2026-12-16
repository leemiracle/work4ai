<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · page 6 Reference · fetched 2026-11-19 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/LICENSE.txt](artifacts-builder/LICENSE.txt)
- [brand-guidelines/LICENSE.txt](brand-guidelines/LICENSE.txt)
- [canvas-design/LICENSE.txt](canvas-design/LICENSE.txt)

</details>



This section provides technical reference documentation for the Awesome Claude Skills repository, including licensing information, schema definitions, and structural conventions used throughout the codebase.

For information about creating and submitting new skills, see [Contributing](#5). For details about the marketplace architecture, see [Marketplace Architecture](#3).

---

## Scope

This reference documentation covers:

- **Licensing**: Apache License 2.0 terms applied to repository skills (detailed in [Licensing](#6.1))
- **Schema Definitions**: Structure of `marketplace.json` and `SKILL.md` frontmatter
- **Structural Conventions**: Directory layout and file naming patterns
- **Platform Constants**: File paths and configuration locations for different Claude platforms

This page serves as a technical specification for contributors and integrators working with the skills ecosystem.

---

## Schema Architecture

The following diagram illustrates how schema definitions interconnect across the repository:

### Schema Relationships Diagram

```mermaid
graph TB
    subgraph "Repository Root"
        MJ["marketplace.json<br/>Skills Registry"]
        README["README.md<br/>User Documentation"]
    end
    
    subgraph "Skill Directory Structure"
        SKILLDIR["skill-name/"]
        SKILLMD["SKILL.md<br/>with YAML frontmatter"]
        SCRIPTS["scripts/<br/>(optional)"]
        TEMPLATES["templates/<br/>(optional)"]
        RESOURCES["resources/<br/>(optional)"]
        LICENSE["LICENSE.txt<br/>(optional)"]
    end
    
    subgraph "YAML Frontmatter Schema"
        NAME["name: string"]
        DESC["description: string"]
        AUTH["author: string"]
        DATE["date: YYYY-MM-DD"]
        CATS["categories: array"]
        PLAT["platforms: array"]
        USAGE["usage_examples: array"]
    end
    
    subgraph "marketplace.json Schema"
        PLUGINS["plugins: array"]
        META["metadata: object"]
        VERSION["version: string"]
    end
    
    MJ --> PLUGINS
    MJ --> META
    MJ --> VERSION
    
    SKILLDIR --> SKILLMD
    SKILLDIR --> SCRIPTS
    SKILLDIR --> TEMPLATES
    SKILLDIR --> RESOURCES
    SKILLDIR --> LICENSE
    
    SKILLMD --> NAME
    SKILLMD --> DESC
    SKILLMD --> AUTH
    SKILLMD --> DATE
    SKILLMD --> CATS
    SKILLMD --> PLAT
    SKILLMD --> USAGE
    
    MJ -.references.-> SKILLMD
    README -.documents.-> MJ
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## marketplace.json Schema

The `marketplace.json` file serves as the central registry for all skills in the repository. It defines the canonical list of available skills and their metadata.

### marketplace.json Structure

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `plugins` | Array | Yes | List of skill plugin objects |
| `version` | String | Yes | Schema version (e.g., "1.0") |
| `metadata` | Object | No | Repository-level metadata |

### Plugin Object Schema

Each entry in the `plugins` array represents a single skill:

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `id` | String | Yes | Unique identifier (kebab-case, matches directory name) |
| `name` | String | Yes | Human-readable skill name |
| `description` | String | Yes | Brief description of skill functionality |
| `category` | String | Yes | One of: `business-marketing`, `communication-writing`, `creative-media`, `development`, `productivity-organization` |
| `author` | String | Yes | Skill creator's name or organization |
| `path` | String | Yes | Relative path to skill directory (e.g., `./skill-name/`) |
| `platforms` | Array | Yes | Supported platforms: `claude.ai`, `claude-code`, `api` |

### marketplace.json Validation Rules

```mermaid
graph LR
    subgraph "Validation Pipeline"
        INPUT["marketplace.json"]
        SCHEMA["JSON Schema<br/>Validation"]
        DIRCHECK["Directory<br/>Existence Check"]
        SKILLMD["SKILL.md<br/>Presence Check"]
        CATVALID["Category<br/>Validation"]
        IDUNIQ["ID Uniqueness<br/>Check"]
    end
    
    INPUT --> SCHEMA
    SCHEMA --> DIRCHECK
    DIRCHECK --> SKILLMD
    SKILLMD --> CATVALID
    CATVALID --> IDUNIQ
    
    SCHEMA -.fails.-> REJECT["Reject PR"]
    DIRCHECK -.fails.-> REJECT
    SKILLMD -.fails.-> REJECT
    CATVALID -.fails.-> REJECT
    IDUNIQ -.fails.-> REJECT
    
    IDUNIQ -.passes.-> ACCEPT["Accept PR"]
```

**Sources**: Repository structure inferred from high-level architecture diagrams

---

## SKILL.md Frontmatter Schema

Each skill's `SKILL.md` file begins with YAML frontmatter that defines skill metadata. This frontmatter must be enclosed in `---` delimiters.

### YAML Frontmatter Fields

| Field | Type | Required | Description |
|-------|------|----------|-------------|
| `name` | String | Yes | Skill name (must match `marketplace.json`) |
| `description` | String | Yes | Brief skill description |
| `author` | String | Yes | Skill creator's name |
| `date` | String | Yes | Creation/update date (format: `YYYY-MM-DD`) |
| `categories` | Array | Yes | List of applicable categories |
| `platforms` | Array | Yes | List of supported platforms |
| `usage_examples` | Array | No | Example usage scenarios |
| `dependencies` | Array | No | External dependencies or requirements |
| `attribution` | String | No | Original source attribution (see [Attribution Guidelines](#5.4)) |

### SKILL.md Structure Pattern

```mermaid
graph TD
    subgraph "SKILL.md File Structure"
        FRONT["---<br/>YAML Frontmatter<br/>---"]
        OVERVIEW["## Overview<br/>High-level description"]
        USAGE["## Usage<br/>Activation & invocation"]
        EXAMPLES["## Examples<br/>Concrete use cases"]
        CONFIG["## Configuration<br/>(optional)"]
        NOTES["## Notes<br/>Limitations & caveats"]
    end
    
    FRONT --> OVERVIEW
    OVERVIEW --> USAGE
    USAGE --> EXAMPLES
    EXAMPLES --> CONFIG
    CONFIG --> NOTES
```

**Sources**: Repository structure conventions inferred from contribution guidelines

---

## Directory Structure Conventions

### Standard Skill Directory Layout

Each skill follows a consistent directory structure:

```
skill-name/
├── SKILL.md              # Primary documentation with YAML frontmatter
├── LICENSE.txt           # Optional: Apache 2.0 or other license
├── scripts/              # Optional: Shell scripts, utilities
│   ├── init-artifact.sh
│   └── bundle-artifact.sh
├── templates/            # Optional: Template files
│   └── example.template
└── resources/            # Optional: Fonts, data files, assets
    └── assets.tar.gz
```

### Directory Naming Rules

| Component | Convention | Example |
|-----------|-----------|---------|
| Skill directories | `kebab-case` | `artifacts-builder/` |
| Script files | `kebab-case.sh` | `init-artifact.sh` |
| Template files | `lowercase.extension` | `component.template` |
| Resource archives | `descriptive-name.tar.gz` | `shadcn-components.tar.gz` |

### Skill Directory Examples

```mermaid
graph TB
    subgraph "artifacts-builder/"
        AB_SKILL["SKILL.md"]
        AB_LICENSE["LICENSE.txt"]
        AB_SCRIPTS["scripts/"]
        AB_RESOURCES["resources/"]
    end
    
    AB_SCRIPTS --> AB_INIT["init-artifact.sh"]
    AB_SCRIPTS --> AB_BUNDLE["bundle-artifact.sh"]
    AB_RESOURCES --> AB_COMP["shadcn-components.tar.gz"]
    
    subgraph "brand-guidelines/"
        BG_SKILL["SKILL.md"]
        BG_LICENSE["LICENSE.txt"]
    end
    
    subgraph "canvas-design/"
        CD_SKILL["SKILL.md"]
        CD_LICENSE["LICENSE.txt"]
        CD_RESOURCES["canvas-fonts/"]
    end
    
    CD_RESOURCES --> CD_FONTS["*.ttf files"]
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## Platform-Specific Constants

### File System Paths

The following table documents standard file system locations used by different Claude platforms:

| Platform | Path | Purpose |
|----------|------|---------|
| Claude Code | `~/.config/claude-code/skills/` | Skill installation directory (Linux/macOS) |
| Claude Code | `%APPDATA%\claude-code\skills\` | Skill installation directory (Windows) |
| Claude.ai | N/A | Skills loaded from marketplace, no local path |
| API | N/A | Skills referenced by `skill-id` parameter |

### Platform Capability Matrix

```mermaid
graph LR
    subgraph "Platform Support"
        CAI["claude.ai"]
        CC["claude-code"]
        API["api"]
    end
    
    subgraph "Capabilities"
        UI["UI Activation"]
        FS["File System Access"]
        PROG["Programmatic Control"]
        EXTERNAL["External Integrations"]
    end
    
    CAI --> UI
    CAI --> EXTERNAL
    
    CC --> UI
    CC --> FS
    CC --> EXTERNAL
    
    API --> PROG
    API --> EXTERNAL
```

**Sources**: Platform architecture described in high-level system diagrams

---

## Category Enumeration

Skills are classified into exactly five categories. This enumeration is normative for `marketplace.json` and `SKILL.md` frontmatter.

### Valid Category Values

| Category ID | Display Name | Skill Count |
|-------------|--------------|-------------|
| `business-marketing` | Business & Marketing | 5 skills (17%) |
| `communication-writing` | Communication & Writing | 3 skills (10%) |
| `creative-media` | Creative & Media | 6 skills (21%) |
| `development` | Development | 7 skills (24%) |
| `productivity-organization` | Productivity & Organization | 8 skills (28%) |

### Category Usage in Code

```mermaid
graph TD
    subgraph "Category References"
        MJ_CAT["marketplace.json<br/>category field"]
        SKILL_CAT["SKILL.md frontmatter<br/>categories array"]
        README_SEC["README.md<br/>category sections"]
    end
    
    ENUM["Category Enumeration:<br/>- business-marketing<br/>- communication-writing<br/>- creative-media<br/>- development<br/>- productivity-organization"]
    
    ENUM --> MJ_CAT
    ENUM --> SKILL_CAT
    ENUM --> README_SEC
    
    MJ_CAT -.must match.-> SKILL_CAT
    SKILL_CAT -.documented in.-> README_SEC
```

**Sources**: High-level architecture diagrams showing category distribution

---

## License Reference

Multiple skills in the repository are licensed under the Apache License, Version 2.0. The license files are identical across skills.

### Licensed Skills

The following skills include explicit Apache 2.0 license files:

- **artifacts-builder**: [artifacts-builder/LICENSE.txt:1-202]()
- **brand-guidelines**: [brand-guidelines/LICENSE.txt:1-202]()
- **canvas-design**: [canvas-design/LICENSE.txt:1-202]()

For complete licensing details, including permissions, conditions, and limitations, see [Licensing](#6.1).

### License Application Pattern

```mermaid
graph TB
    subgraph "Skills with LICENSE.txt"
        AB["artifacts-builder/"]
        BG["brand-guidelines/"]
        CD["canvas-design/"]
    end
    
    subgraph "Apache License 2.0"
        TERMS["Terms & Conditions"]
        PERMS["Permissions:<br/>- Commercial use<br/>- Modification<br/>- Distribution"]
        CONDS["Conditions:<br/>- License notice<br/>- State changes<br/>- Retain notices"]
        LIMIT["Limitations:<br/>- Liability<br/>- Warranty"]
    end
    
    AB --> TERMS
    BG --> TERMS
    CD --> TERMS
    
    TERMS --> PERMS
    TERMS --> CONDS
    TERMS --> LIMIT
```

**Sources**: [artifacts-builder/LICENSE.txt:1-202](), [brand-guidelines/LICENSE.txt:1-202](), [canvas-design/LICENSE.txt:1-202]()

---

## Metadata Standards

### Date Format

All dates in `SKILL.md` frontmatter must follow ISO 8601 format:

- **Format**: `YYYY-MM-DD`
- **Example**: `2024-01-15`

### Author Attribution Format

Author fields support two formats:

1. **Individual**: `"John Doe"` or `"Jane Smith (jane@example.com)"`
2. **Organization**: `"Acme Corporation"` or `"Anthropic"`

### Platform Identifier Values

Valid platform identifiers for the `platforms` array:

- `claude.ai` - Web interface at claude.ai
- `claude-code` - CLI tool for developers
- `api` - Claude API integration

**Sources**: Schema conventions inferred from marketplace architecture

---

