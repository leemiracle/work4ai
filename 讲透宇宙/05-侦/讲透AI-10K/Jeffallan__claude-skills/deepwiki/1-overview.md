<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)

</details>



This document provides a high-level introduction to the `claude-skills` repository, a plugin system containing 66 specialized skills and 9 workflow commands designed for AI agents. The repository implements a progressive disclosure architecture that achieves 50% token reduction while maintaining deep domain expertise across 12 technical categories.

For detailed information on specific subsystems, see: [Skills System](#2) for skill architecture and activation patterns, [Workflow Commands](#3) for epic lifecycle management, [Common Ground System](#4) for context engineering, [Documentation Site](#6) for multi-format content generation, and [Quality Assurance](#7) for validation and release processes.

## Purpose and Scope

The `claude-skills` repository serves as a comprehensive plugin for AI coding assistants, providing:

- **66 specialized skills** across 12 domains (language experts, backend/frontend frameworks, infrastructure, testing, security)
- **365 reference files** organized in a two-tier progressive disclosure architecture
- **9 workflow commands** managing epic lifecycle from discovery through retrospectives
- **Context engineering** via the Common Ground system for surfacing and validating assumptions
- **Multi-format documentation** serving both human developers (HTML) and AI agents (Markdown, llms.txt)

The plugin is distributed via the GitHub Marketplace as `fullstack-dev-skills@jeffallan` and supports 15+ AI agents including Claude Code, GitHub Copilot, Cursor, and others.

**Sources:** [README.md:1-132](), [.claude-plugin/plugin.json:1-64](), [.claude-plugin/marketplace.json:1-87]()

## Repository Structure

The repository follows a modular structure optimized for plugin distribution and local development:

```mermaid
graph TB
    subgraph "Plugin Root (.claude-plugin/)"
        PLUGIN["plugin.json<br/>Plugin Definition"]
        MARKET["marketplace.json<br/>Marketplace Metadata"]
    end
    
    subgraph "Skills System (skills/)"
        DOMAINS["12 Domain Directories"]
        SKILLMD["66 SKILL.md Files<br/>(80-100 lines each)"]
        REFS["365 Reference Files<br/>references/*.md"]
    end
    
    subgraph "Workflow Commands (commands/)"
        CMDPROJECT["project/<br/>8 Epic Lifecycle Commands"]
        CMDCOMMON["common-ground/<br/>Context Engineering"]
        CMDMANIFEST["workflow-manifest.yaml<br/>Phase Dependencies"]
    end
    
    subgraph "Documentation (docs/ + site/)"
        GUIDES["docs/*.md<br/>Setup & Reference"]
        SITESRC["site/src/<br/>Astro Components"]
        SITEDIST["site/dist/<br/>Built HTML + MD Mirrors"]
    end
    
    subgraph "Quality Assurance (scripts/)"
        VERSION["version.json<br/>Single Source of Truth"]
        VALIDATE["validate-skills.py<br/>validate-markdown.py"]
        UPDATE["update-docs.py<br/>Sync to 7+ Files"]
    end
    
    subgraph "CI/CD (.github/workflows/)"
        RELEASE["release.yml<br/>Tag-Triggered Deploy"]
        VALIDATEWF["validate.yml<br/>Reusable Gate"]
    end
    
    PLUGIN --> SKILLMD
    PLUGIN --> CMDPROJECT
    MARKET --> PLUGIN
    
    DOMAINS --> SKILLMD
    SKILLMD --> REFS
    
    CMDPROJECT --> CMDMANIFEST
    
    VERSION --> VALIDATE
    VALIDATE --> UPDATE
    
    RELEASE --> VALIDATEWF
    VALIDATEWF --> VALIDATE
    
    style PLUGIN fill:#f9f9f9
    style VERSION fill:#f9f9f9
```

**Directory Layout:**

| Directory | Purpose | Key Files |
|-----------|---------|-----------|
| `.claude-plugin/` | Plugin definition files | `plugin.json`, `marketplace.json` |
| `skills/` | 66 skill definitions organized by domain | `*/SKILL.md`, `*/references/*.md` |
| `commands/` | 9 workflow commands with YAML definitions | `project/*.md`, `common-ground/*.md`, `workflow-manifest.yaml` |
| `docs/` | Setup guides and reference documentation | `WORKFLOW_COMMANDS.md`, `COMMON_GROUND.md`, `ATLASSIAN_MCP_SETUP.md` |
| `site/` | Astro documentation site source and build output | `src/`, `dist/`, `astro.config.mjs` |
| `scripts/` | Validation and synchronization scripts | `validate-skills.py`, `validate-markdown.py`, `update-docs.py`, `sync-content.mjs` |
| `.github/workflows/` | CI/CD automation | `release.yml`, `validate.yml` |

**Sources:** [README.md:92-93](), [.claude-plugin/plugin.json:62-63](), [.claude-plugin/marketplace.json:83-84]()

## Core Systems Overview

### Skills System with Progressive Disclosure

The skills system implements a two-tier architecture that loads only the necessary context for each request:

**Tier 1: Lean Core (SKILL.md)**
- 80-100 lines per skill file
- YAML frontmatter with `triggers`, `role`, `scope`, `output-format`, `domain`, `related-skills`
- Routing table mapping keywords to reference files
- Metadata validated by `validate-skills.py`

**Tier 2: Deep References**
- 100-600 lines per reference file
- Loaded on-demand based on keyword matching
- Domain-specific patterns, best practices, anti-patterns
- 365 total reference files across all skills

This architecture achieves 50% token reduction compared to loading full skill context upfront. When a user asks "Implement JWT authentication in NestJS", the system:
1. Matches triggers in `nestjs-expert/SKILL.md`
2. Activates the skill (loads lean core)
3. Routes "authentication" keyword to `references/authentication.md`
4. Loads only the relevant reference file

**Sources:** [README.md:39-69](), [CHANGELOG.md:298-308]()

### Workflow Commands for Epic Lifecycle

The repository includes 9 workflow commands organized into 4 phases:

**Phase Structure (workflow-manifest.yaml):**

| Phase | Commands | Purpose | Outputs |
|-------|----------|---------|---------|
| **Discovery** | `create-epic-discovery`, `synthesize-discovery`, `approve-synthesis` | User research, requirement gathering | Confluence documents, Jira tickets |
| **Planning** | `create-epic-plan`, `create-implementation-plan` | Codebase analysis, execution planning | Implementation docs, ticket details |
| **Execution** | `execute-ticket`, `complete-ticket` | Implementation, testing, status updates | Code, tests, ticket transitions |
| **Retrospectives** | `complete-epic`, `complete-sprint` | Reports, closure | 12-section reports, epic closure |

Each phase includes mandatory checkpoint gates requiring user approval before proceeding. Workflow commands integrate with Jira and Confluence via the Atlassian MCP server.

**Sources:** [README.md:75-81](), [.claude-plugin/plugin.json:54-60](), [CHANGELOG.md:243-265]()

### Common Ground Context Engineering

The Common Ground system (`commands/common-ground/`) surfaces and validates Claude's assumptions about projects:

**Assumption Types:**
- `stated`: Explicitly mentioned by user
- `inferred`: Logically derived from stated facts
- `assumed`: Filled gaps without explicit confirmation
- `uncertain`: Requires clarification

**Confidence Tiers:**
- `ESTABLISHED`: Validated, Claude won't re-ask
- `WORKING`: Flagged if contradicted
- `OPEN`: Claude asks before assuming

Ground files are stored in `~/.claude/common-ground/{project}/ground.index.json`. The system includes a `--graph` flag for generating Mermaid reasoning diagrams visualizing decision trees.

**Sources:** [README.md:72-73](), [CHANGELOG.md:183-209]()

### Documentation Site Multi-Format Pipeline

The documentation site (`site/`) implements dual-format serving:

```mermaid
graph LR
    subgraph "Source Content"
        REPODOCS["README.md<br/>QUICKSTART.md<br/>docs/*.md"]
        SKILLSRC["skills/*/SKILL.md<br/>skills/*/references/*.md"]
    end
    
    subgraph "Pre-Build Transform"
        SYNC["sync-content.mjs<br/>buildLinkMap()<br/>syncSkillPages()"]
        MANIFEST["pageManifest Array<br/>All Pages Metadata"]
    end
    
    subgraph "Astro Build"
        ASTRO["astro build<br/>Starlight Components"]
        DIST["site/dist/"]
    end
    
    subgraph "Outputs"
        HTML["index.html<br/>skills/*/index.html<br/>Human-Readable"]
        MDMIRRORS["index.html.md<br/>skills/*/index.html.md<br/>Agent-Consumable"]
        LLMSTXT["llms.txt<br/>Categorical TOC"]
        LLMSFULL["llms-full.txt<br/>Complete Corpus"]
    end
    
    REPODOCS --> SYNC
    SKILLSRC --> SYNC
    SYNC --> MANIFEST
    MANIFEST --> ASTRO
    ASTRO --> DIST
    DIST --> HTML
    MANIFEST --> MDMIRRORS
    MANIFEST --> LLMSTXT
    MANIFEST --> LLMSFULL
```

The `sync-content.mjs` script transforms repository Markdown into Starlight-compatible format, building a `pageManifest` that drives generation of:
- HTML for human consumption
- Markdown mirrors (`.html.md` files) for LLM consumption
- `llms.txt` categorized index
- `llms-full.txt` complete concatenated documentation

The site's `<head>` includes `<link rel="alternate" type="text/markdown">` pointing to `llms.txt`, advertising the LLM-consumable API.

**Sources:** [README.md:84-93](), [CHANGELOG.md:94-119]()

## Plugin Distribution and Installation

### Plugin Definition Files

The plugin is defined by two JSON files:

**plugin.json** (Plugin Layer):
- Direct plugin metadata consumed by AI agents
- Located at `.claude-plugin/plugin.json`
- Fields: `name`, `version`, `description`, `skills`, `commands`
- 62 keywords covering frameworks, languages, patterns

**marketplace.json** (Marketplace Layer):
- Wraps `plugin.json` with marketplace metadata
- Located at `.claude-plugin/marketplace.json`
- Fields: `owner`, `metadata`, `plugins[]` array
- References `plugin.json` via `"source": "./"`

Both files are synchronized by `update-docs.py` from `version.json` as the single source of truth.

**Sources:** [.claude-plugin/plugin.json:1-64](), [.claude-plugin/marketplace.json:1-87]()

### Installation Methods

```mermaid
graph TB
    subgraph "Method 1: Marketplace (Recommended)"
        M1A["/plugin marketplace add jeffallan/claude-skills"]
        M1B["/plugin install fullstack-dev-skills@jeffallan"]
    end
    
    subgraph "Method 2: GitHub URL"
        M2["/plugin install github.com/jeffallan/claude-skills"]
    end
    
    subgraph "Method 3: Local Development"
        M3A["make dev-link"]
        M3B["Symlinks ~/.claude/<br/>to local repo"]
    end
    
    subgraph "Plugin Installation Location"
        HOMEDIR["~/.claude/skills/<br/>~/.claude/commands/"]
    end
    
    M1A --> M1B
    M1B --> HOMEDIR
    M2 --> HOMEDIR
    M3A --> M3B
    M3B --> HOMEDIR
```

The plugin supports 15+ agents including Claude Code, GitHub Copilot, Cursor, Windsurf, Zed, Cline, Roo Code, and others adhering to the Agent Skills specification.

**Sources:** [README.md:25-35](), [CHANGELOG.md:87-90]()

## Version Management and Quality Assurance

### Centralized Version Control

`version.json` serves as the single source of truth:

```json
{
  "version": "0.4.7",
  "skill_count": 66,
  "workflow_count": 9,
  "reference_count": 365
}
```

The `update-docs.py` script synchronizes these values to 7+ files using HTML comment markers:

| File | Marker Pattern | Purpose |
|------|----------------|---------|
| `README.md` | `<!-- SKILL_COUNT -->...<!-- /SKILL_COUNT -->` | Header badges, stats |
| `QUICKSTART.md` | `<!-- VERSION -->...<!-- /VERSION -->` | Installation commands |
| `ROADMAP.md` | `<!-- VERSION -->...<!-- /VERSION -->` | Last updated timestamp |
| `plugin.json` | Direct field updates | Plugin metadata |
| `marketplace.json` | Direct field updates | Marketplace metadata |
| `social-preview.html` | Dynamic injection | Social media preview |

Running `update-docs.py --check` in CI validates synchronization without modification.

**Sources:** [CHANGELOG.md:126-145](), [README.md:6-14]()

### Validation Pipeline

```mermaid
graph TB
    subgraph "Validation Scripts"
        VALSKILL["validate-skills.py<br/>--check all"]
        VALMD["validate-markdown.py<br/>--check"]
        VALDOCS["update-docs.py<br/>--check"]
    end
    
    subgraph "validate-skills.py Checks"
        CHECK1["YamlFrontmatterChecker<br/>Valid YAML + Required Fields"]
        CHECK2["SkillNamingChecker<br/>File Name = Skill ID"]
        CHECK3["DescriptionTrapChecker<br/>Trigger-Only Descriptions"]
        CHECK4["MetadataEnumChecker<br/>Valid scope/output-format"]
        CHECK5["CrossRefChecker<br/>Bidirectional related-skills"]
        CHECK6["ReferenceFileChecker<br/>Files Exist in Routing Table"]
        CHECK7["CountConsistencyChecker<br/>Match version.json Counts"]
    end
    
    subgraph "validate-markdown.py Checks"
        MDCHECK1["HTML Comments Not in Tables"]
        MDCHECK2["Code Blocks Properly Closed"]
        MDCHECK3["Table Separator Lines Present"]
        MDCHECK4["Column Count Consistency"]
    end
    
    subgraph "CI Integration"
        PRPUSH["PR or Push to main"]
        VALIDATEWF["validate.yml<br/>Reusable Workflow"]
        RELEASEWF["release.yml<br/>Tag Trigger"]
    end
    
    VALSKILL --> CHECK1
    VALSKILL --> CHECK2
    VALSKILL --> CHECK3
    VALSKILL --> CHECK4
    VALSKILL --> CHECK5
    VALSKILL --> CHECK6
    VALSKILL --> CHECK7
    
    VALMD --> MDCHECK1
    VALMD --> MDCHECK2
    VALMD --> MDCHECK3
    VALMD --> MDCHECK4
    
    PRPUSH --> VALIDATEWF
    VALIDATEWF --> VALSKILL
    VALIDATEWF --> VALMD
    VALIDATEWF --> VALDOCS
    
    RELEASEWF --> VALIDATEWF
```

**Validation Checkers:**

The `validate-skills.py` script implements specialized checker classes:

- `YamlFrontmatterChecker`: Parses YAML using `_extract_frontmatter()`, validates required fields (`triggers`, `role`, `scope`)
- `SkillNamingChecker`: Ensures file name matches frontmatter `skill` ID
- `DescriptionTrapChecker`: Prevents overly broad descriptions that cause mis-activation
- `MetadataEnumChecker`: Base class for `ScopeChecker` and `OutputFormatChecker`, validates enum values
- `CrossRefChecker`: Builds graph using `_build_graph()`, warns on unidirectional references and orphaned skills
- `ReferenceFileChecker`: Verifies routing table references exist in filesystem
- `CountConsistencyChecker`: Compares actual counts to `version.json`

All checkers extend `BaseChecker` with standardized `check()` method and exit code handling (0=pass, 1=fail).

**Sources:** [CHANGELOG.md:27-35](), [CHANGELOG.md:54-67](), [CHANGELOG.md:76-89]()

### Release Pipeline

The CI/CD pipeline implements tag-triggered releases:

1. Developer updates `version.json`
2. Runs `update-docs.py` to sync all files
3. Commits changes
4. Pushes tag matching `v*` pattern
5. `release.yml` workflow triggers:
   - Extracts version from tag
   - Parses `CHANGELOG.md` for release notes
   - Runs `validate.yml` as quality gate
   - Builds documentation site with `npm run build`
   - Deploys to GitHub Pages
   - Creates GitHub Release with changelog

If validation fails at any point, the release is blocked and no artifacts are deployed.

**Sources:** [CHANGELOG.md:99-104](), [README.md:10]()

## Technology Stack

The repository uses the following technologies:

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Skills** | Markdown + YAML frontmatter | 66 skill definitions |
| **Documentation Site** | Astro + Starlight | Static site generation |
| **Content Transform** | Node.js (`sync-content.mjs`) | Pre-build Markdown processing |
| **Validation** | Python 3.11+ | Skill/Markdown validation |
| **CI/CD** | GitHub Actions | Automated validation and deployment |
| **Plugin Format** | JSON (plugin.json, marketplace.json) | Agent Skills specification compliance |
| **Version Control** | JSON (version.json) | Single source of truth |
| **MCP Integration** | Docker (Atlassian MCP server) | Jira/Confluence API access |

**Sources:** [CHANGELOG.md:76-85](), [README.md:84-93]()

## Current Status

**Version:** 0.4.7 (Released February 8, 2026)

**Statistics:**
- 66 specialized skills
- 9 workflow commands
- 365 reference files
- 12 domain categories
- 15+ compatible AI agents

**Recent Milestones:**
- Appeared on GitHub Weekly Trending (#8 overall)
- Featured in "Mentioned in Awesome Claude Code"
- Progressive disclosure architecture achieving 50% token reduction
- Multi-format documentation serving both humans and AI agents
- Automated CI/CD pipeline with quality gates

For upcoming features and planned improvements, see [Roadmap and Future Plans](#10).

**Sources:** [README.md:1-14](), [CHANGELOG.md:8-23](), [CHANGELOG.md:24-35]()

---

