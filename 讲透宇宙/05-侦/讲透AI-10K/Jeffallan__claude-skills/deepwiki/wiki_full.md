# Page: Overview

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

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Skills System—the core architecture enabling 66 specialized AI agent skills with 365 reference files. The skills system implements a progressive disclosure pattern that achieves 50% token reduction by loading detailed reference content only when contextually relevant.

For information about individual skill categories and when to use each skill, see [Skill Categories](#2.2). For guidance on skill activation patterns and multi-skill workflows, see [Skill Activation and Usage](#2.3). For authoring new skills or modifying existing ones, see [Creating and Modifying Skills](#2.4).

**Sources:** [README.md:39-43](), [CLAUDE.md:7-108]()

---

## System Architecture

The skills system consists of 66 specialized skills organized into 12 domain categories, supported by 365 reference files. Each skill follows a two-tier progressive disclosure architecture where a lean core (80-100 lines) routes to detailed references (100-600 lines each) only when keywords in the user's query match.

### Component Overview

```mermaid
graph TB
    subgraph "Skill Discovery"
        USER["User Query"]
        TRIGGER["Trigger Matching<br/>(keywords, domain)"]
    end
    
    subgraph "66 Skills Across 12 Domains"
        LANG["Language Skills<br/>(12 skills)"]
        BACKEND["Backend Skills<br/>(7 skills)"]
        FRONTEND["Frontend/Mobile Skills<br/>(7 skills)"]
        INFRA["Infrastructure Skills<br/>(5 skills)"]
        API["API/Architecture Skills<br/>(6 skills)"]
        QUALITY["Quality/Testing Skills<br/>(4 skills)"]
        DEVOPS["DevOps Skills<br/>(5 skills)"]
        SECURITY["Security Skills<br/>(2 skills)"]
        DATA["Data/ML Skills<br/>(6 skills)"]
        PLATFORM["Platform Skills<br/>(4 skills)"]
        SPECIALIZED["Specialized Skills<br/>(3 skills)"]
        WORKFLOW["Workflow Skills<br/>(3 skills)"]
    end
    
    subgraph "Tier 1: Lean Cores"
        SKILLMD["skills/*/SKILL.md<br/>(80-100 lines each)"]
        FRONTMATTER["YAML Frontmatter<br/>(name, description, metadata)"]
        ROUTING["Routing Table<br/>(keyword → reference mapping)"]
    end
    
    subgraph "Tier 2: Reference Files"
        REFS["skills/*/references/*.md<br/>(365 total files)<br/>(100-600 lines each)"]
    end
    
    subgraph "Validation & Counts"
        VALIDATE["validate-skills.py"]
        VERSION["version.json"]
    end
    
    USER --> TRIGGER
    TRIGGER --> LANG
    TRIGGER --> BACKEND
    TRIGGER --> FRONTEND
    TRIGGER --> INFRA
    TRIGGER --> API
    TRIGGER --> QUALITY
    TRIGGER --> DEVOPS
    TRIGGER --> SECURITY
    TRIGGER --> DATA
    TRIGGER --> PLATFORM
    TRIGGER --> SPECIALIZED
    TRIGGER --> WORKFLOW
    
    LANG --> SKILLMD
    BACKEND --> SKILLMD
    FRONTEND --> SKILLMD
    INFRA --> SKILLMD
    API --> SKILLMD
    QUALITY --> SKILLMD
    DEVOPS --> SKILLMD
    SECURITY --> SKILLMD
    DATA --> SKILLMD
    PLATFORM --> SKILLMD
    SPECIALIZED --> SKILLMD
    WORKFLOW --> SKILLMD
    
    SKILLMD --> FRONTMATTER
    SKILLMD --> ROUTING
    ROUTING --> REFS
    
    SKILLMD -.validated by.-> VALIDATE
    REFS -.validated by.-> VALIDATE
    VERSION -.tracks counts.-> SKILLMD
    VERSION -.tracks counts.-> REFS
```

**Sources:** [README.md:39-43](), [version.json](), [CHANGELOG.md:298-310]()

---

## Progressive Disclosure Architecture

The progressive disclosure pattern is the key innovation enabling 66 skills without overwhelming the context window. Each skill consists of two tiers loaded sequentially based on query context.

### Two-Tier Loading Model

```mermaid
graph LR
    subgraph "User Context"
        QUERY["User Query:<br/>'Implement JWT auth in NestJS'"]
    end
    
    subgraph "Tier 1 Load: SKILL.md"
        LOAD1["Load skills/nestjs-expert/SKILL.md"]
        PARSE["Parse YAML frontmatter"]
        MATCH["Match keywords:<br/>'auth', 'authentication', 'jwt'"]
        ROUTE["Routing table lookup"]
    end
    
    subgraph "Tier 2 Load: References"
        REF1["references/authentication.md"]
        REF2["references/middleware.md"]
        REF3["references/guards.md"]
    end
    
    subgraph "Output"
        RESPONSE["Implementation with<br/>JWT best practices"]
    end
    
    QUERY --> LOAD1
    LOAD1 --> PARSE
    PARSE --> MATCH
    MATCH --> ROUTE
    ROUTE -->|"'auth' keyword"| REF1
    ROUTE -->|"'middleware' keyword"| REF2
    ROUTE -->|"'guards' keyword"| REF3
    REF1 --> RESPONSE
    REF2 --> RESPONSE
    REF3 --> RESPONSE
```

### Token Efficiency

| Approach | Token Count | Description |
|----------|-------------|-------------|
| **Monolithic** | ~2000 tokens | Single large skill file with all content |
| **Progressive Disclosure** | ~900 tokens | Lean core (100) + relevant references (800) |
| **Reduction** | **50%** | Load only what's needed for the task |

The routing table in each `SKILL.md` maps keywords to specific reference files, enabling contextual loading:

```markdown
## Reference Routing

| Topic | Keywords | Reference File |
|-------|----------|----------------|
| Authentication | auth, jwt, passport | references/authentication.md |
| Middleware | middleware, guards | references/middleware.md |
| Testing | test, mock, e2e | references/testing.md |
```

**Sources:** [CLAUDE.md:91-108](), [CHANGELOG.md:298-310](), Diagram 2 from system diagrams

---

## Skill File Structure

Each skill follows a standardized directory structure with YAML frontmatter metadata and optional reference files.

### Directory Layout

```mermaid
graph TB
    subgraph "skills/"
        subgraph "nestjs-expert/"
            SKILL["SKILL.md"]
            subgraph "references/"
                REF1["authentication.md"]
                REF2["middleware.md"]
                REF3["testing.md"]
                REF4["deployment.md"]
                REF5["more..."]
            end
        end
        
        subgraph "react-expert/"
            SKILL2["SKILL.md"]
            subgraph "references/"
                REF6["hooks.md"]
                REF7["performance.md"]
                REF8["more..."]
            end
        end
        
        MORE["... 64 more skills"]
    end
```

### SKILL.md Format

Each `SKILL.md` file contains:

1. **YAML Frontmatter** (required)
2. **Role Definition** (~20 lines)
3. **When to Use** (trigger guidance)
4. **Core Workflow** (5-step process)
5. **Constraints** (MUST DO / MUST NOT DO)
6. **Routing Table** (keyword → reference mapping)

Example structure from [skills/nestjs-expert/SKILL.md]():

```markdown
---
name: nestjs-expert
description: Use when building TypeScript backend APIs with NestJS framework.
license: MIT
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  domain: backend
  triggers: nestjs, nest.js, nest, typescript backend, decorators
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, secure-code-guardian, test-master
---

# NestJS Expert

You are a NestJS expert specializing in building scalable TypeScript backend APIs...

## When to Use This Skill

Activate when user mentions:
- Building NestJS applications
- TypeScript backend development
- Dependency injection patterns
...

## Core Workflow

1. Analyze requirements and identify NestJS patterns
2. Design module structure with proper separation
3. Implement controllers, services, and providers
4. Add validation, error handling, and guards
5. Include comprehensive tests

## Constraints

MUST DO:
- Use dependency injection
- Follow NestJS module boundaries
...

MUST NOT DO:
- Use global state
- Skip error handling
...

## Reference Routing

| Topic | Keywords | Reference File |
|-------|----------|----------------|
| Authentication | auth, jwt, passport | references/authentication.md |
...
```

**Sources:** [CLAUDE.md:39-89](), [skills/nestjs-expert/SKILL.md]()

---

## Frontmatter Metadata

Skills use YAML frontmatter following the [Agent Skills specification](https://agentskills.io/specification). Only `name`, `description`, and `license` are top-level fields; all project-specific metadata goes under the `metadata` key.

### Required Fields

| Field | Type | Constraint | Example |
|-------|------|------------|---------|
| `name` | string | Letters, numbers, hyphens only | `nestjs-expert` |
| `description` | string | Max 1024 chars, trigger-only format | `Use when building TypeScript backend APIs with NestJS framework.` |
| `license` | string | Always `MIT` for this project | `MIT` |

### Metadata Fields

| Field | Type | Values | Purpose |
|-------|------|--------|---------|
| `author` | string | GitHub profile URL | Attribution |
| `version` | string | Semantic version (quoted) | `"1.0.0"` |
| `domain` | string | Domain category (see below) | Skill categorization |
| `triggers` | string | Comma-separated keywords | Activation keywords |
| `role` | string | `specialist`, `expert`, `architect`, `engineer` | Expertise level |
| `scope` | string | `implementation`, `review`, `design`, etc. | Work type |
| `output-format` | string | `code`, `document`, `report`, etc. | Expected output |
| `related-skills` | string | Comma-separated skill names | Cross-references |

### Domain Values

Skills are organized into 12 domains:

| Domain | Count | Purpose |
|--------|-------|---------|
| `language` | 12 | Programming language expertise |
| `backend` | 7 | Backend framework specialists |
| `frontend` | 7 | Frontend/mobile framework specialists |
| `infrastructure` | 5 | Infrastructure and cloud |
| `api-architecture` | 6 | API design and architecture |
| `quality` | 4 | Testing and quality assurance |
| `devops` | 5 | DevOps and operations |
| `security` | 2 | Security-focused skills |
| `data-ml` | 6 | Data science and ML |
| `platform` | 4 | Platform-specific (Salesforce, Shopify, etc.) |
| `specialized` | 3 | Specialized domains |
| `workflow` | 3 | Workflow and process skills |

**Sources:** [CLAUDE.md:39-74](), [SKILLS_GUIDE.md:9-98]()

---

## The Description Trap

A critical requirement: skill descriptions must be **trigger-only**. They should specify **when** to use the skill, not **how** the skill works.

### Anti-Pattern

```yaml
# BAD: Process in description
description: Use for debugging. First investigate root cause, then analyze
patterns, test hypotheses, and implement fixes with tests.
```

When descriptions contain process steps, AI agents follow the brief description instead of reading the full skill content, defeating the purpose of detailed skills.

### Correct Pattern

```yaml
# GOOD: Trigger-only
description: Use when encountering bugs, errors, or unexpected behavior
requiring investigation.
```

The description tells **WHEN** to use the skill. The `SKILL.md` body tells **HOW**.

**Format:** `Use when [specific triggering conditions]`

**Sources:** [CLAUDE.md:12-34]()

---

## Reference Files

Reference files provide deep technical content loaded on-demand when routing table keywords match the user's query.

### Reference File Guidelines

| Property | Value |
|----------|-------|
| **Size** | 100-600 lines per file |
| **Focus** | Single topic per file |
| **Content** | Complete working code examples |
| **Cross-refs** | Link to related skills where relevant |
| **Guidance** | Include "when to use" and "when not to use" |
| **Style** | Practical patterns over theoretical explanations |

### Reference File Organization

```mermaid
graph TB
    subgraph "skills/nestjs-expert/references/"
        AUTH["authentication.md<br/>(JWT, Passport, Guards)"]
        MIDDLEWARE["middleware.md<br/>(Interceptors, Pipes, Filters)"]
        TESTING["testing.md<br/>(Jest, E2E, Mocking)"]
        DEPLOY["deployment.md<br/>(Docker, K8s, Config)"]
        DATABASE["database.md<br/>(TypeORM, Prisma, Migrations)"]
    end
    
    SKILLMD["skills/nestjs-expert/SKILL.md<br/>(Routing Table)"]
    
    SKILLMD -->|"'auth' keyword"| AUTH
    SKILLMD -->|"'middleware' keyword"| MIDDLEWARE
    SKILLMD -->|"'test' keyword"| TESTING
    SKILLMD -->|"'deploy' keyword"| DEPLOY
    SKILLMD -->|"'database' keyword"| DATABASE
```

Reference files have no required headers per the Agent Skills specification. They contain focused technical content with complete code examples.

**Sources:** [CLAUDE.md:77-89](), [skills/*/references/]()

---

## Skill Activation

Skills activate through both implicit (keyword-based) and explicit (direct mention) triggers.

### Activation Flow

```mermaid
graph TB
    USER["User Query"]
    
    subgraph "Trigger Analysis"
        KEYWORDS["Extract keywords:<br/>nestjs, auth, api"]
        DOMAIN["Identify domain:<br/>backend, security"]
    end
    
    subgraph "Skill Matching"
        SEARCH["Search skill frontmatter<br/>'triggers' field"]
        RANK["Rank by relevance"]
        SELECT["Select top skills"]
    end
    
    subgraph "Activated Skills"
        SKILL1["nestjs-expert"]
        SKILL2["secure-code-guardian"]
        SKILL3["typescript-pro"]
    end
    
    subgraph "Load & Execute"
        LOAD["Load SKILL.md files"]
        ROUTE["Check routing tables"]
        REFS["Load relevant references"]
        EXECUTE["Generate response"]
    end
    
    USER --> KEYWORDS
    USER --> DOMAIN
    KEYWORDS --> SEARCH
    DOMAIN --> SEARCH
    SEARCH --> RANK
    RANK --> SELECT
    SELECT --> SKILL1
    SELECT --> SKILL2
    SELECT --> SKILL3
    SKILL1 --> LOAD
    SKILL2 --> LOAD
    SKILL3 --> LOAD
    LOAD --> ROUTE
    ROUTE --> REFS
    REFS --> EXECUTE
```

### Trigger Types

| Type | Example | Mechanism |
|------|---------|-----------|
| **Implicit** | `"Implement JWT auth in NestJS"` | Keyword matching in `triggers` field |
| **Explicit** | `"Use the NestJS Expert to help me..."` | Direct skill name mention |
| **Domain** | `"I need a TypeScript backend API"` | Domain field matching |
| **Multi-skill** | `"Build and test a React component"` | Multiple skills activate |

### Example: Multi-Skill Activation

```
User: "Review this NestJS authentication code for security issues"

Activated Skills:
1. code-reviewer (triggers: "review")
2. security-reviewer (triggers: "security")
3. nestjs-expert (triggers: "nestjs", "authentication")

Loaded References:
- nestjs-expert/references/authentication.md
- secure-code-guardian/references/authentication-patterns.md
```

**Sources:** [README.md:46-69](), [CLAUDE.md:39-74]()

---

## Skill Inventory

The system contains 66 skills across 12 domains. The complete inventory is tracked in [version.json]() and synchronized across documentation.

### Domain Distribution

| Domain | Skills | Example Skills |
|--------|--------|----------------|
| **Language** | 12 | python-pro, typescript-pro, golang-pro, rust-engineer, cpp-pro |
| **Backend** | 7 | nestjs-expert, django-expert, fastapi-expert, spring-boot-engineer |
| **Frontend** | 7 | react-expert, nextjs-developer, vue-expert, angular-architect |
| **Infrastructure** | 5 | kubernetes-specialist, terraform-engineer, postgres-pro, cloud-architect |
| **API/Architecture** | 6 | graphql-architect, api-designer, websocket-engineer, architecture-designer |
| **Quality** | 4 | test-master, playwright-expert, code-reviewer, code-documenter |
| **DevOps** | 5 | devops-engineer, monitoring-expert, sre-engineer, chaos-engineer |
| **Security** | 2 | secure-code-guardian, security-reviewer |
| **Data/ML** | 6 | pandas-pro, spark-engineer, ml-pipeline, prompt-engineer, rag-architect |
| **Platform** | 4 | salesforce-developer, shopify-expert, wordpress-pro, atlassian-mcp |
| **Specialized** | 3 | legacy-modernizer, embedded-systems, game-developer |
| **Workflow** | 3 | debugging-wizard, fullstack-guardian, the-fool |

For detailed descriptions of each skill, see [Skill Categories](#2.2).

**Sources:** [version.json](), [README.md:39-43](), [SKILLS_GUIDE.md:9-98]()

---

## Validation System

The skills system includes comprehensive validation to ensure consistency across all 66 skills and 365 reference files.

### Validation Components

```mermaid
graph TB
    subgraph "validate-skills.py"
        YAML["YAMLChecker<br/>(parse frontmatter)"]
        NAME["NamingChecker<br/>(name format)"]
        DESC["DescriptionChecker<br/>(trigger-only format)"]
        ENUM["MetadataEnumChecker<br/>(valid domain/role/scope)"]
        REF["ReferenceChecker<br/>(files exist, no bad headers)"]
        CROSSREF["CrossRefChecker<br/>(bidirectional related-skills)"]
        COUNT["CountConsistencyChecker<br/>(matches version.json)"]
    end
    
    subgraph "Inputs"
        SKILLS["skills/*/SKILL.md"]
        REFS["skills/*/references/*.md"]
        VERSION["version.json"]
    end
    
    subgraph "Checks"
        CHECK1["YAML parsing"]
        CHECK2["Name: letters/numbers/hyphens only"]
        CHECK3["Description: 'Use when' format, <1024 chars"]
        CHECK4["Metadata: valid enum values"]
        CHECK5["References: directory exists, files present"]
        CHECK6["Cross-refs: bidirectional, no orphans"]
        CHECK7["Counts: match version.json"]
    end
    
    SKILLS --> YAML
    REFS --> REF
    VERSION --> COUNT
    
    YAML --> CHECK1
    NAME --> CHECK2
    DESC --> CHECK3
    ENUM --> CHECK4
    REF --> CHECK5
    CROSSREF --> CHECK6
    COUNT --> CHECK7
```

### Validation Checks

| Checker | Purpose | Exit Code |
|---------|---------|-----------|
| `YAMLChecker` | Parse frontmatter, verify required fields | Error if invalid |
| `NamingChecker` | Validate `name` field format | Error if invalid |
| `DescriptionChecker` | Check trigger-only format, length limit | Error if invalid |
| `MetadataEnumChecker` | Validate `domain`, `role`, `scope` values | Error if invalid |
| `ReferenceChecker` | Verify reference files exist, no banned headers | Error if missing |
| `CrossRefChecker` | Check bidirectional `related-skills` links | **Warning** only |
| `CountConsistencyChecker` | Verify counts match `version.json` | Error if mismatch |

### Running Validation

```bash
# Full validation
python scripts/validate-skills.py

# Specific checks
python scripts/validate-skills.py --check yaml
python scripts/validate-skills.py --check references
python scripts/validate-skills.py --check crossrefs

# Single skill
python scripts/validate-skills.py --skill nestjs-expert

# CI mode (JSON output)
python scripts/validate-skills.py --format json
```

**Exit codes:** 0 = success (warnings OK), 1 = errors found

**Sources:** [scripts/validate-skills.py](), [CLAUDE.md:217-241](), [CHANGELOG.md:27-32]()

---

## Cross-Reference System

Skills maintain a bidirectional graph via the `related-skills` metadata field, enabling skill discovery and preventing orphaned skills.

### Cross-Reference Graph

```mermaid
graph LR
    FEATURE["feature-forge"]
    ARCH["architecture-designer"]
    FULL["fullstack-guardian"]
    TEST["test-master"]
    DEVOPS["devops-engineer"]
    SECURITY["security-reviewer"]
    
    NESTJS["nestjs-expert"]
    TYPESCRIPT["typescript-pro"]
    SECURE["secure-code-guardian"]
    
    FEATURE -->|"related-skills"| ARCH
    FEATURE -->|"related-skills"| FULL
    ARCH -->|"related-skills"| FEATURE
    FULL -->|"related-skills"| TEST
    FULL -->|"related-skills"| DEVOPS
    TEST -->|"related-skills"| FULL
    DEVOPS -->|"related-skills"| FULL
    
    NESTJS -->|"related-skills"| TYPESCRIPT
    NESTJS -->|"related-skills"| SECURE
    NESTJS -->|"related-skills"| TEST
    TYPESCRIPT -->|"related-skills"| NESTJS
    SECURE -->|"related-skills"| NESTJS
    SECURE -->|"related-skills"| SECURITY
    SECURITY -->|"related-skills"| SECURE
```

### Cross-Reference Validation

The `CrossRefChecker` in [scripts/validate-skills.py]() validates:

1. **Bidirectional Links**: If skill A references B, B should reference A
2. **Valid References**: All referenced skills must exist
3. **Orphan Detection**: Skills with no incoming/outgoing references

**Warning:** Cross-reference issues generate warnings (not errors) to avoid blocking CI.

**Sources:** [scripts/validate-skills.py](), [CHANGELOG.md:27-32]()

---

## Integration with Common Ground

Skills integrate with the Common Ground system ([see documentation](#4)) to track validated assumptions about project context.

### Assumption Flow

```mermaid
graph TB
    USER["User Query:<br/>'Build auth system'"]
    SKILL["nestjs-expert skill activated"]
    
    subgraph "Common Ground Check"
        GROUND["~/.claude/common-ground/<br/>{project}/ground.index.json"]
        CHECK["Check assumptions:<br/>- Auth strategy?<br/>- Token type?<br/>- Session storage?"]
    end
    
    subgraph "Assumption Tiers"
        EST["ESTABLISHED<br/>(proceed confidently)"]
        WORK["WORKING<br/>(use but flag)"]
        OPEN["OPEN<br/>(ask before assuming)"]
    end
    
    subgraph "Implementation"
        IMPL["Generate code with<br/>validated assumptions"]
    end
    
    USER --> SKILL
    SKILL --> GROUND
    GROUND --> CHECK
    CHECK --> EST
    CHECK --> WORK
    CHECK --> OPEN
    EST --> IMPL
    WORK --> IMPL
    OPEN -->|"Ask user first"| IMPL
```

Skills reference Common Ground to:
- Avoid re-asking established assumptions
- Flag when deviating from working assumptions
- Explicitly ask about uncertain assumptions

**Sources:** [docs/COMMON_GROUND.md](), Diagram 2 from system diagrams

---

## File Locations

| Path | Purpose |
|------|---------|
| `skills/*/SKILL.md` | Lean skill cores (80-100 lines each) |
| `skills/*/references/*.md` | Deep-dive reference files (100-600 lines each) |
| `version.json` | Central metadata (version, skill count, reference count) |
| `scripts/validate-skills.py` | Skill validation script |
| `scripts/update-docs.py` | Documentation synchronization |
| `SKILLS_GUIDE.md` | Human-readable skill reference |

**Sources:** [README.md:92-93](), [CLAUDE.md]()

---

# Page: Skill Architecture

# Skill Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



This document explains the two-tier progressive disclosure architecture that enables the claude-skills plugin to provide 66 specialized skills with 365 reference files without overwhelming the context window. It covers the structure of `SKILL.md` files, reference file organization, routing tables, trigger-based activation, and the token optimization strategy that achieves 50% reduction in initial load.

For information about creating and modifying skills, see [Creating and Modifying Skills](#2.4). For details on how skills are activated and used in practice, see [Skill Activation and Usage](#2.3).

## Architecture Overview

The skill system implements a two-tier progressive disclosure pattern where each skill consists of:

1. **Tier 1 (Lean Core)**: An 80-100 line `SKILL.md` file containing role definition, triggers, workflow, constraints, and a routing table
2. **Tier 2 (Deep References)**: 0-12 reference files (100-600 lines each) containing detailed technical content, loaded only when keywords match

This architecture achieves 50% token reduction by deferring deep content until context requires it, while maintaining comprehensive expertise across all 66 skills.

**Physical File Structure**

```mermaid
graph TB
    subgraph "skills/react-expert/"
        SKILL["SKILL.md<br/>(Tier 1: 92 lines)"]
        REFS_DIR["references/"]
    end
    
    subgraph "references/"
        REF1["server-components.md<br/>(Tier 2: 287 lines)"]
        REF2["hooks-patterns.md<br/>(Tier 2: 312 lines)"]
        REF3["state-management.md<br/>(Tier 2: 245 lines)"]
        REF4["performance.md<br/>(Tier 2: 198 lines)"]
        REF5["testing.md<br/>(Tier 2: 276 lines)"]
    end
    
    SKILL --> REFS_DIR
    REFS_DIR --> REF1
    REFS_DIR --> REF2
    REFS_DIR --> REF3
    REFS_DIR --> REF4
    REFS_DIR --> REF5
    
    SKILL -.->|"Routing Table:<br/>Keywords → Path"| REF1
    SKILL -.->|"hooks, useState,<br/>useEffect"| REF2
    SKILL -.->|"context, redux,<br/>zustand"| REF3
```

Sources: [CLAUDE.md:89-106](), [CHANGELOG.md:298-310](), [README.md:39-69]()

## Tier 1: SKILL.md Structure

Each `SKILL.md` file follows a standardized structure that provides enough information for skill selection and initial guidance, while keeping token count minimal.

**SKILL.md Sections**

| Section | Purpose | Typical Lines |
|---------|---------|---------------|
| YAML Frontmatter | Metadata, triggers, relationships | 10-15 |
| Role Definition | Expertise level and domain | 5-10 |
| When to Use | Triggering conditions | 5-8 |
| Core Workflow | 5-step process overview | 10-15 |
| Constraints | MUST DO / MUST NOT DO rules | 10-15 |
| Related Skills | Cross-references | 3-5 |
| Reference Routing | Keyword → file mapping | 15-25 |

**Example SKILL.md Structure**

```markdown
---
name: nestjs-expert
description: Use when building NestJS APIs, implementing decorators, dependency injection, or microservices
metadata:
  triggers: nestjs, @Injectable, @Controller, providers, modules
  domain: backend
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, test-master, api-designer
---

# NestJS Expert

I am an expert in NestJS framework architecture...

## When to Use This Skill
Use when...

## Core Workflow
1. Analyze requirements...
2. Design module structure...
3. Implement with decorators...
4. Add guards and interceptors...
5. Write comprehensive tests...

## Constraints
MUST DO:
- Use dependency injection...
- Implement proper DTOs...

MUST NOT DO:
- Create circular dependencies...
- Skip validation pipes...

## Related Skills
- **typescript-pro** — Advanced TypeScript patterns
- **api-designer** — RESTful API design
- **test-master** — Testing strategies

## References
Load these references when specific keywords appear:

- **authentication** → `references/authentication.md`
- **middleware, guards, interceptors** → `references/middleware.md`
- **testing, e2e, unit** → `references/testing.md`
- **microservices, grpc** → `references/microservices.md`
```

Sources: [CLAUDE.md:89-106](), [skills/nestjs-expert/SKILL.md:1-100]()

## Tier 2: Reference Files

Reference files contain deep technical content that would overwhelm the context window if loaded unconditionally. They are loaded only when the routing table matches keywords in the user's request.

**Reference File Characteristics**

| Attribute | Specification |
|-----------|---------------|
| Size | 100-600 lines per file |
| Scope | Single focused topic |
| Format | Markdown with code examples |
| Code Examples | Complete, working, typed |
| Headers | No specific headers required (per Agent Skills spec) |

**Reference File Content Pattern**

Reference files typically include:
- **When to Use**: Specific triggering scenarios
- **Core Patterns**: 3-5 primary implementation patterns
- **Code Examples**: Complete, working TypeScript/Python/etc examples
- **Edge Cases**: Anti-patterns and gotchas
- **Cross-References**: Links to related skills or references
- **When Not to Use**: Alternative approaches

Sources: [CLAUDE.md:77-88](), [CHANGELOG.md:298-310]()

## Skill Activation and Routing

**Activation Flow with Code Entities**

```mermaid
graph LR
    subgraph "User Request"
        USER["User: 'Implement JWT<br/>authentication in NestJS'"]
    end
    
    subgraph "Trigger Matching"
        PARSE["Parse keywords:<br/>nestjs, authentication, jwt"]
        MATCH["Match triggers field<br/>in SKILL.md frontmatter"]
    end
    
    subgraph "Skill Loading"
        LOAD_SKILL["Load skills/nestjs-expert/<br/>SKILL.md (92 lines)"]
        ROUTE["Parse routing table:<br/>authentication → references/"]
    end
    
    subgraph "Reference Loading"
        LOAD_REF["Load skills/nestjs-expert/<br/>references/authentication.md<br/>(287 lines)"]
    end
    
    subgraph "Related Skills"
        RELATED["Load related-skills:<br/>secure-code-guardian<br/>test-master"]
    end
    
    USER --> PARSE
    PARSE --> MATCH
    MATCH --> LOAD_SKILL
    LOAD_SKILL --> ROUTE
    ROUTE --> LOAD_REF
    LOAD_SKILL --> RELATED
```

**Routing Table Mechanism**

The routing table in `SKILL.md` maps keywords to reference file paths. When a user's request contains specific keywords, Claude loads the corresponding reference file.

**Example Routing Table**

```markdown
## References

Load these references when specific keywords appear:

- **authentication, jwt, passport, guards** → `references/authentication.md`
- **database, typeorm, prisma, migrations** → `references/database.md`
- **graphql, resolvers, schema** → `references/graphql.md`
- **testing, jest, e2e, integration** → `references/testing.md`
- **deployment, docker, kubernetes** → `references/deployment.md`
```

This creates a keyword → file mapping that Claude uses to selectively load deep content:

| Keywords | File Path | Size |
|----------|-----------|------|
| authentication, jwt, passport, guards | `references/authentication.md` | ~287 lines |
| database, typeorm, prisma, migrations | `references/database.md` | ~312 lines |
| graphql, resolvers, schema | `references/graphql.md` | ~245 lines |
| testing, jest, e2e, integration | `references/testing.md` | ~198 lines |
| deployment, docker, kubernetes | `references/deployment.md` | ~276 lines |

Sources: [README.md:48-59](), [CLAUDE.md:89-106]()

## Token Optimization Strategy

The two-tier architecture achieves 50% token reduction through selective loading:

**Token Comparison**

| Loading Strategy | Token Count | Files Loaded |
|------------------|-------------|--------------|
| **Monolithic (all content)** | ~2,400 tokens | 1 large file |
| **Progressive Disclosure (initial)** | ~1,200 tokens | 1 SKILL.md |
| **Progressive Disclosure (with 1 reference)** | ~1,800 tokens | 1 SKILL.md + 1 reference |
| **Progressive Disclosure (with 2 references)** | ~2,400 tokens | 1 SKILL.md + 2 references |

**Optimization Mechanisms**

1. **Deferred Loading**: Deep content loaded only when keywords match
2. **Focused References**: Each reference covers single topic (100-600 lines)
3. **Lean Core**: SKILL.md provides enough context for skill selection (80-100 lines)
4. **Selective Activation**: Related skills loaded only when cross-referenced

**Load Patterns by Request Type**

```mermaid
graph TB
    subgraph "Simple Request"
        SR["'Add TypeScript types<br/>to NestJS controller'"]
        SR_LOAD["Load: SKILL.md only<br/>(~1,200 tokens)"]
    end
    
    subgraph "Moderate Request"
        MR["'Implement JWT auth<br/>with refresh tokens'"]
        MR_LOAD["Load: SKILL.md +<br/>authentication.md<br/>(~1,800 tokens)"]
    end
    
    subgraph "Complex Request"
        CR["'Build microservices<br/>with GraphQL + testing'"]
        CR_LOAD["Load: SKILL.md +<br/>microservices.md +<br/>graphql.md +<br/>testing.md<br/>(~3,000 tokens)"]
    end
    
    SR --> SR_LOAD
    MR --> MR_LOAD
    CR --> CR_LOAD
```

Sources: [CHANGELOG.md:298-310](), [CLAUDE.md:89-106]()

## Frontmatter Schema

The frontmatter in each `SKILL.md` follows the [Agent Skills specification](https://agentskills.io/specification) with project-specific metadata conventions.

**Required Fields (Agent Skills Spec)**

| Field | Type | Constraints | Example |
|-------|------|-------------|---------|
| `name` | string | Letters, numbers, hyphens only | `nestjs-expert` |
| `description` | string | Max 1024 chars, trigger-only format | `Use when building NestJS APIs...` |
| `license` | string | SPDX identifier | `MIT` |

**Metadata Fields (Project-Specific)**

| Field | Type | Enum Values | Purpose |
|-------|------|-------------|---------|
| `author` | URL | GitHub profile | Attribution |
| `version` | string | Semantic version (quoted) | Compatibility tracking |
| `domain` | string | See domain table below | Categorization |
| `triggers` | string | Comma-separated keywords | Activation matching |
| `role` | string | `specialist`, `expert`, `architect`, `engineer` | Expertise level |
| `scope` | string | See scope table below | Work type |
| `output-format` | string | See format table below | Primary deliverable |
| `related-skills` | string | Comma-separated skill names | Cross-references |

**Domain Enumeration**

| Domain Value | Category |
|--------------|----------|
| `language` | Programming language specialists |
| `backend` | Backend framework experts |
| `frontend` | Frontend framework experts |
| `infrastructure` | Infrastructure and cloud |
| `api-architecture` | API design and protocols |
| `quality` | Testing and quality assurance |
| `devops` | DevOps and deployment |
| `security` | Security and compliance |
| `data-ml` | Data and machine learning |
| `platform` | Platform-specific (Salesforce, etc) |
| `specialized` | Domain-specific (embedded, game dev) |
| `workflow` | Project workflow and process |

**Scope Enumeration**

`implementation` · `review` · `design` · `system-design` · `testing` · `analysis` · `infrastructure` · `optimization` · `architecture`

**Output Format Enumeration**

`code` · `document` · `report` · `architecture` · `specification` · `schema` · `manifests` · `analysis` · `analysis-and-code` · `code+analysis`

**Example Frontmatter**

```yaml
---
name: react-expert
description: Use when building React applications with Server Components, hooks, or advanced patterns
license: MIT
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  domain: frontend
  triggers: react, jsx, hooks, server components, suspense
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, test-master, nextjs-developer
---
```

Sources: [CLAUDE.md:35-74](), [skills/react-expert/SKILL.md:1-15]()

## The Description Trap

The Description Trap is a critical anti-pattern where skill descriptions contain process steps instead of triggering conditions. This defeats progressive disclosure because agents follow the brief description instead of reading the full skill content.

**Anti-Pattern (Description Trap)**

```yaml
description: Use for debugging. First investigate root cause, then analyze
  patterns, test hypotheses, and implement fixes with tests.
```

**Problem**: Agent reads "investigate → analyze → test → implement" and stops, never loading the detailed workflow in the skill body.

**Correct Pattern (Trigger-Only)**

```yaml
description: Use when encountering bugs, errors, or unexpected behavior
  requiring investigation.
```

**Format**: `Use when [specific triggering conditions]`

**Rule**: Descriptions tell **WHEN** to use the skill. The `SKILL.md` body tells **HOW**.

Sources: [CLAUDE.md:12-32]()

## Validation and Quality Assurance

The skill architecture is enforced through automated validation in [scripts/validate-skills.py]().

**Validation Flow**

```mermaid
graph TB
    subgraph "validate-skills.py"
        PARSE["_extract_frontmatter()<br/>Parse YAML from SKILL.md"]
        ENUM["MetadataEnumChecker<br/>Validate domain, scope,<br/>output-format"]
        REFS["ReferenceFileChecker<br/>Verify references/<br/>directory exists"]
        CROSS["CrossRefChecker<br/>Build related-skills graph<br/>Check bidirectional links"]
        COUNT["CountConsistencyChecker<br/>Compare filesystem counts<br/>vs version.json"]
    end
    
    subgraph "Data Structures"
        FRONT["FrontmatterResult<br/>dataclass:<br/>metadata, raw_yaml,<br/>file_path"]
    end
    
    subgraph "Validation Results"
        WARN["WARNING:<br/>Orphaned skills<br/>Missing cross-refs"]
        ERROR["ERROR:<br/>Invalid YAML<br/>Missing references<br/>Enum violations"]
    end
    
    PARSE --> FRONT
    FRONT --> ENUM
    FRONT --> REFS
    FRONT --> CROSS
    FRONT --> COUNT
    
    ENUM --> ERROR
    REFS --> ERROR
    CROSS --> WARN
    COUNT --> ERROR
```

**Key Validation Classes**

| Class | Purpose | File |
|-------|---------|------|
| `FrontmatterResult` | Dataclass for parsed frontmatter | [scripts/validate-skills.py:24-28]() |
| `BaseChecker` | Abstract base with `_extract_frontmatter()` | [scripts/validate-skills.py:30-80]() |
| `MetadataEnumChecker` | Validates enum fields (domain, scope, format) | [scripts/validate-skills.py:150-200]() |
| `ReferenceFileChecker` | Verifies reference files exist | [scripts/validate-skills.py:250-300]() |
| `CrossRefChecker` | Validates `related-skills` bidirectional graph | [scripts/validate-skills.py:350-450]() |
| `CountConsistencyChecker` | Compares counts vs `version.json` | [scripts/validate-skills.py:500-550]() |

**Validation Command**

```bash
# Validate all skills
python scripts/validate-skills.py

# Validate specific checks
python scripts/validate-skills.py --check yaml
python scripts/validate-skills.py --check references
python scripts/validate-skills.py --check crossrefs

# Single skill validation
python scripts/validate-skills.py --skill react-expert

# JSON output for CI
python scripts/validate-skills.py --format json
```

**Exit Codes**
- `0` = Success (warnings allowed)
- `1` = Errors found (blocks CI/release)

Sources: [CLAUDE.md:215-241](), [scripts/validate-skills.py:1-600](), [CHANGELOG.md:119-157]()

## Cross-Reference System

Skills maintain a bidirectional graph through the `related-skills` frontmatter field. The `CrossRefChecker` validates this graph for consistency.

**Cross-Reference Graph**

```mermaid
graph LR
    subgraph "Backend Skills"
        NESTJS["nestjs-expert"]
        DJANGO["django-expert"]
        FASTAPI["fastapi-expert"]
    end
    
    subgraph "Testing Skills"
        TEST["test-master"]
    end
    
    subgraph "Language Skills"
        TS["typescript-pro"]
        PY["python-pro"]
    end
    
    subgraph "Quality Skills"
        GUARD["fullstack-guardian"]
        SECURE["secure-code-guardian"]
    end
    
    NESTJS -->|"related-skills"| TS
    NESTJS -->|"related-skills"| TEST
    NESTJS -->|"related-skills"| GUARD
    
    DJANGO -->|"related-skills"| PY
    DJANGO -->|"related-skills"| TEST
    DJANGO -->|"related-skills"| GUARD
    
    FASTAPI -->|"related-skills"| PY
    FASTAPI -->|"related-skills"| TEST
    FASTAPI -->|"related-skills"| GUARD
    
    TEST -.->|"bidirectional<br/>check"| NESTJS
    TEST -.->|"bidirectional<br/>check"| DJANGO
    TEST -.->|"bidirectional<br/>check"| FASTAPI
```

**CrossRefChecker Algorithm**

1. Parse all `SKILL.md` frontmatter using `_extract_frontmatter()`
2. Build directed graph from `related-skills` fields
3. Check for bidirectional consistency (A references B → B should reference A)
4. Detect orphaned skills (no incoming or outgoing references)
5. Emit WARNING severity issues (advisory, won't fail CI)

**Example Validation Output**

```
WARNING: Cross-reference issue in nestjs-expert
  References test-master, but test-master doesn't reference back
  Consider adding nestjs-expert to test-master's related-skills

WARNING: Orphaned skill detected: legacy-modernizer
  No incoming or outgoing cross-references
  Consider adding related-skills relationships
```

Sources: [CHANGELOG.md:24-36](), [scripts/validate-skills.py:350-450]()

## Integration with Documentation Site

The skill architecture integrates with the documentation site through [site/sync-content.mjs](), which transforms `SKILL.md` files into Starlight-compatible format.

**Documentation Pipeline**

```mermaid
graph LR
    subgraph "Source"
        SKILLS["skills/*/SKILL.md<br/>66 files"]
        REFS["skills/*/references/*.md<br/>365 files"]
    end
    
    subgraph "sync-content.mjs"
        BUILD["buildLinkMap()<br/>Path variants"]
        SYNC["syncSkillPages()<br/>Transform SKILL.md"]
        MANIFEST["pageManifest<br/>Array of pages"]
    end
    
    subgraph "Output"
        SITE["site/src/content/docs/<br/>skills/{domain}/*.md"]
        MIRRORS["*.html.md<br/>Markdown mirrors"]
    end
    
    SKILLS --> BUILD
    REFS --> BUILD
    BUILD --> SYNC
    SYNC --> MANIFEST
    MANIFEST --> SITE
    MANIFEST --> MIRRORS
```

The sync process:
1. Parses frontmatter from each `SKILL.md`
2. Extracts `domain` metadata for categorization
3. Rewrites internal links for Starlight routing
4. Generates sidebar navigation grouped by domain
5. Creates markdown mirrors for LLM consumption

Sources: [site/sync-content.mjs:1-400](), [CHANGELOG.md:93-117]()

---

# Page: Skill Categories

# Skill Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [QUICKSTART.md](QUICKSTART.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)

</details>



This page documents the 12 skill domains and catalogs all 66 specialized skills available in the plugin. Each domain groups related expertise areas, and each skill provides deep knowledge in a specific technology or practice.

For information about the internal architecture of individual skills (progressive disclosure, reference files, routing), see [Skill Architecture](#2.1). For guidance on using skills effectively and triggering them, see [Skill Activation and Usage](#2.3).

---

## Domain Organization

The 66 skills are organized into 12 domains representing different areas of software development expertise. This taxonomy balances two goals: (1) logical grouping by technology category, and (2) progressive disclosure—skills within a domain often work together and share reference materials.

The domain structure follows a full-stack development model, progressing from language fundamentals through frameworks, infrastructure, quality practices, and specialized domains. Each domain is self-contained with its own set of skills and reference files.

**Sources:** [SKILLS_GUIDE.md:1-329](), [QUICKSTART.md:58-64]()

---

## Domain Overview

```mermaid
graph TB
    subgraph "Core Development (33 skills)"
        LANG["Language Specialists<br/>12 skills"]
        BACK["Backend Frameworks<br/>7 skills"]
        FRONT["Frontend & Mobile<br/>7 skills"]
        API["API & Architecture<br/>8 skills"]
    end
    
    subgraph "Infrastructure & Operations (15 skills)"
        INFRA["Infrastructure & Cloud<br/>5 skills"]
        DEVOPS["DevOps & Operations<br/>5 skills"]
        DATA["Data & Machine Learning<br/>6 skills"]
    end
    
    subgraph "Quality & Security (6 skills)"
        QUALITY["Quality & Testing<br/>4 skills"]
        SEC["Security<br/>2 skills"]
    end
    
    subgraph "Specialized Domains (11 skills)"
        PLATFORM["Platform Specialists<br/>4 skills"]
        SPECIAL["Specialized<br/>3 skills"]
        WORKFLOW["Workflow<br/>3 skills"]
    end
    
    LANG -.-> BACK
    LANG -.-> FRONT
    BACK -.-> API
    FRONT -.-> API
    API -.-> INFRA
    INFRA -.-> DEVOPS
    DEVOPS -.-> DATA
    QUALITY -.-> SEC
    SEC -.-> WORKFLOW
```

**Domain Distribution Table**

| Domain | Skill Count | Purpose |
|--------|-------------|---------|
| Language Specialists | 12 | Deep expertise in individual programming languages |
| Backend Frameworks | 7 | Server-side framework implementation patterns |
| Frontend & Mobile | 7 | Client-side and mobile application development |
| API & Architecture | 8 | API design, system architecture, communication patterns |
| Infrastructure & Cloud | 5 | Cloud platforms, databases, infrastructure automation |
| DevOps & Operations | 5 | Deployment, monitoring, reliability, platform engineering |
| Quality & Testing | 4 | Testing strategies, code review, documentation |
| Security | 2 | Secure coding, security review, vulnerability assessment |
| Data & Machine Learning | 6 | Data processing, ML pipelines, LLM applications |
| Platform Specialists | 4 | Platform-specific development (Salesforce, Shopify, etc.) |
| Specialized | 3 | Legacy systems, embedded development, game development |
| Workflow | 3 | Development workflows, debugging, critical thinking |

**Sources:** [SKILLS_GUIDE.md:8-98](), [marketplace.json:14-15]()

---

## Language Specialists Domain

**Purpose:** Provide deep expertise in individual programming languages, including idioms, best practices, type systems, and language-specific optimization patterns.

| Skill | File Path | Primary Focus |
|-------|-----------|---------------|
| Python Pro | `skills/language/python-pro/` | Python type hints, async patterns, performance optimization |
| TypeScript Pro | `skills/language/typescript-pro/` | Advanced types, type guards, generics, utility types |
| JavaScript Pro | `skills/language/javascript-pro/` | Modern JavaScript, async patterns, ES2024+ features |
| Go Pro | `skills/language/golang-pro/` | Go concurrency, interfaces, goroutines, channels |
| Rust Engineer | `skills/language/rust-engineer/` | Rust ownership, lifetimes, async Rust, systems programming |
| SQL Pro | `skills/language/sql-pro/` | Advanced SQL, query optimization, window functions, CTEs |
| C++ Pro | `skills/language/cpp-pro/` | Modern C++, RAII, templates, performance optimization |
| Swift Expert | `skills/language/swift-expert/` | Swift for iOS/macOS, SwiftUI, Combine, Concurrency |
| Kotlin Specialist | `skills/language/kotlin-specialist/` | Kotlin for Android, coroutines, Flow, Jetpack Compose |
| C# Developer | `skills/language/csharp-developer/` | C# .NET, LINQ, async/await, modern C# features |
| PHP Pro | `skills/language/php-pro/` | Modern PHP 8.x, Laravel patterns, performance optimization |
| Java Architect | `skills/language/java-architect/` | Java enterprise, Spring ecosystem, design patterns |

**Key Characteristics:**
- Each skill focuses on a single language's idioms and best practices
- Reference files cover type systems, concurrency models, and language-specific patterns
- Skills often activate together with framework skills (e.g., `TypeScript Pro` + `NestJS Expert`)

**Sources:** [SKILLS_GUIDE.md:9-21](), [skills/language/*/SKILL.md]()

---

## Backend Frameworks Domain

**Purpose:** Provide framework-specific implementation patterns for building server-side applications and APIs.

```mermaid
graph LR
    subgraph "JVM Ecosystem"
        SPRING["Spring Boot Engineer<br/>skills/backend/spring-boot-engineer/"]
    end
    
    subgraph "JavaScript/TypeScript Ecosystem"
        NEST["NestJS Expert<br/>skills/backend/nestjs-expert/"]
    end
    
    subgraph "Python Ecosystem"
        DJANGO["Django Expert<br/>skills/backend/django-expert/"]
        FASTAPI["FastAPI Expert<br/>skills/backend/fastapi-expert/"]
    end
    
    subgraph "Ruby Ecosystem"
        RAILS["Rails Expert<br/>skills/backend/rails-expert/"]
    end
    
    subgraph "PHP Ecosystem"
        LARAVEL["Laravel Specialist<br/>skills/backend/laravel-specialist/"]
    end
    
    subgraph ".NET Ecosystem"
        DOTNET[".NET Core Expert<br/>skills/backend/dotnet-core-expert/"]
    end
```

| Skill | Language | Framework Version | Key Patterns |
|-------|----------|-------------------|--------------|
| NestJS Expert | TypeScript | NestJS 10+ | Modules, providers, guards, decorators |
| Django Expert | Python | Django 5.x | MVT, ORM, DRF, middleware |
| FastAPI Expert | Python | FastAPI 0.100+ | Async routes, Pydantic, dependency injection |
| Spring Boot Engineer | Java | Spring Boot 3.x | IoC, AOP, Spring Data, Spring Security |
| Laravel Specialist | PHP | Laravel 11.x | Eloquent ORM, queues, events |
| Rails Expert | Ruby | Rails 7.x | Active Record, Hotwire, Turbo |
| .NET Core Expert | C# | .NET 8+ | Minimal APIs, EF Core, middleware |

**Sources:** [SKILLS_GUIDE.md:23-30](), [skills/backend/*/SKILL.md]()

---

## Frontend & Mobile Domain

**Purpose:** Provide expertise in client-side web frameworks and mobile application development platforms.

| Skill | Platform | Framework | Key Patterns |
|-------|----------|-----------|--------------|
| React Expert | Web | React 18+ | Hooks, context, concurrent features |
| Next.js Developer | Web | Next.js 14+ | App Router, Server Components, Server Actions |
| Vue Expert | Web | Vue 3 (TS) | Composition API, Pinia, TypeScript integration |
| Vue Expert (JS) | Web | Vue 3 (JS) | Composition API, Pinia, JSDoc typing |
| Angular Architect | Web | Angular 17+ | Standalone components, signals, RxJS |
| React Native Expert | Mobile | React Native 0.73+ | Native modules, performance optimization |
| Flutter Expert | Mobile | Flutter 3.x | Widgets, state management, platform channels |

**Web vs Mobile Split:**
- **Web Skills (5):** React, Next.js, Vue (2 variants), Angular
- **Mobile Skills (2):** React Native, Flutter

**Sources:** [SKILLS_GUIDE.md:32-39](), [skills/frontend/*/SKILL.md]()

---

## API & Architecture Domain

**Purpose:** Provide expertise in API design, system architecture, and distributed communication patterns.

```mermaid
graph TB
    subgraph "API Patterns"
        REST["API Designer<br/>REST, OpenAPI"]
        GQL["GraphQL Architect<br/>Schema, Resolvers"]
        WS["WebSocket Engineer<br/>Real-time Comms"]
        MCP["MCP Developer<br/>Model Context Protocol"]
    end
    
    subgraph "System Design"
        ARCH["Architecture Designer<br/>System Design, ADRs"]
        MICRO["Microservices Architect<br/>Distributed Systems"]
    end
    
    subgraph "Feature Lifecycle"
        FORGE["Feature Forge<br/>Requirements, Specs"]
        MINER["Spec Miner<br/>Reverse Engineering"]
    end
    
    REST -.-> ARCH
    GQL -.-> ARCH
    WS -.-> ARCH
    MICRO -.-> ARCH
    FORGE -.-> ARCH
    MINER -.-> ARCH
```

| Skill | File Path | Primary Focus |
|-------|-----------|---------------|
| GraphQL Architect | `skills/api-architecture/graphql-architect/` | Schema design, resolvers, federation |
| API Designer | `skills/api-architecture/api-designer/` | RESTful API design, OpenAPI, versioning |
| WebSocket Engineer | `skills/api-architecture/websocket-engineer/` | Real-time communication, Socket.IO |
| Microservices Architect | `skills/api-architecture/microservices-architect/` | Service mesh, distributed patterns |
| MCP Developer | `skills/api-architecture/mcp-developer/` | Model Context Protocol servers |
| Architecture Designer | `skills/api-architecture/architecture-designer/` | System design, choosing architectures |
| Feature Forge | `skills/workflow/feature-forge/` | Creating features, gathering requirements |
| Spec Miner | `skills/workflow/spec-miner/` | Analyzing existing code, reverse-engineering |

**Sources:** [SKILLS_GUIDE.md:48-56](), [skills/api-architecture/*/SKILL.md]()

---

## Infrastructure & Cloud Domain

**Purpose:** Provide expertise in cloud platforms, databases, and infrastructure automation.

| Skill | File Path | Technology Stack |
|-------|-----------|------------------|
| Kubernetes Specialist | `skills/infrastructure/kubernetes-specialist/` | K8s, Helm charts, operators |
| Terraform Engineer | `skills/infrastructure/terraform-engineer/` | IaC, multi-cloud provisioning |
| Postgres Pro | `skills/infrastructure/postgres-pro/` | PostgreSQL optimization, replication |
| Cloud Architect | `skills/infrastructure/cloud-architect/` | AWS, Azure, GCP, multi-cloud |
| Database Optimizer | `skills/infrastructure/database-optimizer/` | Query optimization, indexing |

**Cloud Provider Coverage:**
- **Kubernetes Specialist:** Platform-agnostic container orchestration
- **Cloud Architect:** Multi-cloud strategies (AWS, Azure, GCP)
- **Terraform Engineer:** Cross-provider infrastructure automation

**Sources:** [SKILLS_GUIDE.md:41-46](), [skills/infrastructure/*/SKILL.md]()

---

## DevOps & Operations Domain

**Purpose:** Provide expertise in deployment, monitoring, reliability engineering, and operational practices.

| Skill | File Path | Core Competencies |
|-------|-----------|-------------------|
| DevOps Engineer | `skills/devops/devops-engineer/` | CI/CD, deployment, platform engineering |
| Monitoring Expert | `skills/devops/monitoring-expert/` | Logging, metrics, tracing, alerting |
| SRE Engineer | `skills/devops/sre-engineer/` | Site reliability, incident response, SLOs |
| Chaos Engineer | `skills/devops/chaos-engineer/` | Chaos testing, resilience engineering |
| CLI Developer | `skills/devops/cli-developer/` | Command-line tools, shell integration |

**Operational Lifecycle:**
1. **DevOps Engineer:** Build and deploy
2. **Monitoring Expert:** Observe and measure
3. **SRE Engineer:** Maintain reliability
4. **Chaos Engineer:** Test resilience
5. **CLI Developer:** Automate operations

**Sources:** [SKILLS_GUIDE.md:64-69](), [skills/devops/*/SKILL.md]()

---

## Quality & Testing Domain

**Purpose:** Provide expertise in testing strategies, code review, and documentation practices.

| Skill | File Path | Testing Scope |
|-------|-----------|---------------|
| Test Master | `skills/quality/test-master/` | Overall strategy (unit, integration, E2E, performance, security) |
| Playwright Expert | `skills/quality/playwright-expert/` | Browser automation, E2E testing |
| Code Reviewer | `skills/quality/code-reviewer/` | Code review best practices |
| Code Documenter | `skills/quality/code-documenter/` | Inline documentation, API docs |

**Testing Pyramid:**
- **Test Master:** Coordinates all testing levels
- **Playwright Expert:** Specializes in E2E browser testing
- Framework-specific test tools covered by respective framework skills

**Sources:** [SKILLS_GUIDE.md:58-62](), [skills/quality/*/SKILL.md]()

---

## Security Domain

**Purpose:** Provide expertise in secure coding practices and security vulnerability assessment.

| Skill | File Path | Focus Area |
|-------|-----------|------------|
| Secure Code Guardian | `skills/security/secure-code-guardian/` | Writing secure code, preventing vulnerabilities |
| Security Reviewer | `skills/security/security-reviewer/` | Security code review, SAST, penetration testing |

**Complementary Roles:**
- **Secure Code Guardian:** Proactive security (used during implementation)
- **Security Reviewer:** Reactive security (used during code review)

**Sources:** [SKILLS_GUIDE.md:71-73](), [skills/security/*/SKILL.md]()

---

## Data & Machine Learning Domain

**Purpose:** Provide expertise in data processing, ML pipelines, and LLM application development.

```mermaid
graph LR
    subgraph "Data Processing"
        PANDAS["Pandas Pro<br/>DataFrames, Cleaning"]
        SPARK["Spark Engineer<br/>Distributed Processing"]
    end
    
    subgraph "ML Operations"
        MLPIPE["ML Pipeline<br/>MLflow, Kubeflow"]
    end
    
    subgraph "LLM Applications"
        PROMPT["Prompt Engineer<br/>Prompt Design"]
        RAG["RAG Architect<br/>Vector DBs, Embeddings"]
        FINETUNE["Fine-Tuning Expert<br/>LoRA, PEFT"]
    end
    
    PANDAS --> SPARK
    SPARK --> MLPIPE
    PROMPT --> RAG
    RAG --> FINETUNE
    MLPIPE -.-> RAG
```

| Skill | File Path | Technology Focus |
|-------|-----------|------------------|
| Pandas Pro | `skills/data-ml/pandas-pro/` | DataFrame manipulation, time series |
| Spark Engineer | `skills/data-ml/spark-engineer/` | PySpark, distributed processing |
| ML Pipeline | `skills/data-ml/ml-pipeline/` | MLflow, Kubeflow, feature stores |
| Prompt Engineer | `skills/data-ml/prompt-engineer/` | LLM prompt design, few-shot learning |
| RAG Architect | `skills/data-ml/rag-architect/` | RAG systems, vector databases |
| Fine-Tuning Expert | `skills/data-ml/fine-tuning-expert/` | Model fine-tuning, LoRA, QLoRA |

**Sources:** [SKILLS_GUIDE.md:75-81](), [skills/data-ml/*/SKILL.md]()

---

## Platform Specialists Domain

**Purpose:** Provide expertise in platform-specific development ecosystems.

| Skill | File Path | Platform | Key Technologies |
|-------|-----------|----------|------------------|
| Salesforce Developer | `skills/platform/salesforce-developer/` | Salesforce | Apex, Lightning Web Components, SOQL |
| Shopify Expert | `skills/platform/shopify-expert/` | Shopify | Liquid, Storefront API, checkout extensions |
| WordPress Pro | `skills/platform/wordpress-pro/` | WordPress | Themes, plugins, Gutenberg, WooCommerce |
| Atlassian MCP | `skills/platform/atlassian-mcp/` | Atlassian | Jira, Confluence, JQL, CQL |

**Platform Categories:**
- **CRM:** Salesforce Developer
- **E-commerce:** Shopify Expert
- **CMS:** WordPress Pro
- **Project Management:** Atlassian MCP

**Sources:** [SKILLS_GUIDE.md:83-87](), [skills/platform/*/SKILL.md]()

---

## Specialized Domain

**Purpose:** Provide expertise in specialized development areas that don't fit traditional categories.

| Skill | File Path | Specialization |
|-------|-----------|----------------|
| Legacy Modernizer | `skills/specialized/legacy-modernizer/` | Legacy code modernization, migration strategies |
| Embedded Systems | `skills/specialized/embedded-systems/` | Embedded development, IoT, firmware, RTOS |
| Game Developer | `skills/specialized/game-developer/` | Game engines, graphics, physics, gameplay |

**Domain Characteristics:**
- Skills address niche but important development areas
- Often combine multiple language/framework skills
- Require specialized domain knowledge beyond typical web/mobile development

**Sources:** [SKILLS_GUIDE.md:89-92](), [skills/specialized/*/SKILL.md]()

---

## Workflow Domain

**Purpose:** Provide meta-skills for development workflows, debugging, and critical thinking.

| Skill | File Path | Purpose |
|-------|-----------|---------|
| Debugging Wizard | `skills/quality/debugging-wizard/` | Systematic debugging across all languages |
| Fullstack Guardian | `skills/security/fullstack-guardian/` | Implementing features across full stack |
| The Fool | `skills/workflow/the-fool/` | Challenge ideas with 5 reasoning modes |

**Workflow Integration:**
- **Debugging Wizard:** Cross-cutting skill used with any language/framework
- **Fullstack Guardian:** Coordinates multiple domain skills for full-stack features
- **The Fool:** Meta-cognitive skill for validating assumptions (complements `/common-ground`)

**Sources:** [SKILLS_GUIDE.md:94-97](), [skills/workflow/*/SKILL.md](), [skills/quality/debugging-wizard/SKILL.md](), [skills/security/fullstack-guardian/SKILL.md]()

---

## File System Organization

The skill directory structure maps domains to subdirectories, with each skill containing a `SKILL.md` file and optional reference files.

```mermaid
graph TB
    ROOT["skills/"]
    
    ROOT --> LANG["language/"]
    ROOT --> BACK["backend/"]
    ROOT --> FRONT["frontend/"]
    ROOT --> INFRA["infrastructure/"]
    ROOT --> API["api-architecture/"]
    ROOT --> QUALITY["quality/"]
    ROOT --> DEVOPS["devops/"]
    ROOT --> SEC["security/"]
    ROOT --> DATA["data-ml/"]
    ROOT --> PLATFORM["platform/"]
    ROOT --> SPECIAL["specialized/"]
    ROOT --> WORKFLOW["workflow/"]
    
    LANG --> PYTHON["python-pro/<br/>SKILL.md<br/>references/"]
    BACK --> NEST["nestjs-expert/<br/>SKILL.md<br/>references/"]
    FRONT --> REACT["react-expert/<br/>SKILL.md<br/>references/"]
    
    PYTHON --> SKILLMD1["SKILL.md"]
    PYTHON --> REFS1["references/<br/>type-system.md<br/>async-patterns.md<br/>..."]
```

**Directory Structure Table**

| Domain | Directory Path | Example Skill Path |
|--------|----------------|-------------------|
| Language Specialists | `skills/language/` | `skills/language/typescript-pro/SKILL.md` |
| Backend Frameworks | `skills/backend/` | `skills/backend/nestjs-expert/SKILL.md` |
| Frontend & Mobile | `skills/frontend/` | `skills/frontend/react-expert/SKILL.md` |
| Infrastructure & Cloud | `skills/infrastructure/` | `skills/infrastructure/kubernetes-specialist/SKILL.md` |
| API & Architecture | `skills/api-architecture/` | `skills/api-architecture/graphql-architect/SKILL.md` |
| Quality & Testing | `skills/quality/` | `skills/quality/test-master/SKILL.md` |
| DevOps & Operations | `skills/devops/` | `skills/devops/devops-engineer/SKILL.md` |
| Security | `skills/security/` | `skills/security/secure-code-guardian/SKILL.md` |
| Data & ML | `skills/data-ml/` | `skills/data-ml/pandas-pro/SKILL.md` |
| Platform Specialists | `skills/platform/` | `skills/platform/salesforce-developer/SKILL.md` |
| Specialized | `skills/specialized/` | `skills/specialized/legacy-modernizer/SKILL.md` |
| Workflow | `skills/workflow/` | `skills/workflow/the-fool/SKILL.md` |

**Naming Conventions:**
- Domain directories use kebab-case
- Skill subdirectories use kebab-case
- Each skill has a `SKILL.md` file (uppercase)
- Reference files stored in `references/` subdirectory (optional)

**Sources:** [skills/*/SKILL.md](), [.claude-plugin/plugin.json:62-63]()

---

## Domain Label Mapping

The documentation site uses `DOMAIN_LABELS` to map directory names to human-readable display names.

**Code Reference:** [site/sync-content.mjs:7-20]()

```javascript
const DOMAIN_LABELS = {
  'language': 'Language Experts',
  'backend': 'Backend Frameworks',
  'frontend': 'Frontend & Mobile',
  'infrastructure': 'Infrastructure & Cloud',
  'api-architecture': 'API & Architecture',
  'quality': 'Quality & Testing',
  'devops': 'DevOps & Operations',
  'security': 'Security',
  'data-ml': 'Data & Machine Learning',
  'platform': 'Platform Specialists',
  'specialized': 'Specialized',
  'workflow': 'Workflow'
};
```

This mapping enables:
1. Consistent display names across documentation
2. URL-friendly directory paths
3. Maintainable navigation structure

**Sources:** [site/sync-content.mjs:7-20]()

---

## Skill Count Validation

The total skill count (66) and domain distribution are validated by [scripts/validate-skills.py]() as part of the CI/CD pipeline. Count consistency is enforced across:

- [version.json]() — authoritative skill count
- [.claude-plugin/plugin.json:4]() — plugin description
- [.claude-plugin/marketplace.json:14]() — marketplace listing
- [README.md]() — documentation references
- [QUICKSTART.md:58]() — quick start guide

The validation script ensures that advertised counts match actual directory contents, preventing drift between documentation and implementation.

**Sources:** [scripts/validate-skills.py](), [scripts/update-docs.py](), [version.json]()

---

# Page: Skill Activation and Usage

# Skill Activation and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [QUICKSTART.md](QUICKSTART.md)
- [README.md](README.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)

</details>



This page documents how skills are triggered and activated, how multiple skills work together in workflows, and best practices for effective skill usage. For information about skill architecture and progressive disclosure, see [Skill Architecture](#2.1). For the complete list of skills by category, see [Skill Categories](#2.2). For guidance on creating new skills, see [Creating and Modifying Skills](#2.4).

## Activation Mechanisms

Skills can be activated through two primary mechanisms: implicit activation via trigger matching and explicit activation through direct naming.

### Implicit Activation (Trigger-Based)

Skills activate automatically when user requests contain keywords that match the `triggers` field in a skill's frontmatter metadata. The trigger system performs case-insensitive substring matching against the user's input.

**Trigger Matching Process**

```mermaid
flowchart TD
    UserInput["User Request"] --> Parse["Extract Keywords"]
    Parse --> Match["Match Against skills/*/SKILL.md"]
    
    Match --> Check1["Check triggers field"]
    Check1 --> Check2["Case-insensitive match"]
    Check2 --> Check3["Substring match"]
    
    Check3 --> Activate["Activate Matching Skills"]
    
    Activate --> Load["Load SKILL.md<br/>(80-100 lines)"]
    Load --> Scan["Scan Routing Table"]
    Scan --> LoadRefs["Load Relevant References"]
    
    LoadRefs --> Response["Generate Response"]
    
    style UserInput fill:#f9f9f9
    style Activate fill:#f9f9f9
    style Load fill:#f9f9f9
    style LoadRefs fill:#f9f9f9
```

**Sources:** [README.md:47-59](), [QUICKSTART.md:67-77]()

**Example Trigger Patterns**

| User Request | Matching Triggers | Activated Skill | Loaded References |
|--------------|------------------|-----------------|-------------------|
| `"Implement JWT authentication in my NestJS API"` | `nestjs`, `authentication` | `nestjs-expert` | `references/authentication.md` |
| `"Build a React component with Server Components"` | `react`, `server components` | `react-expert` | `references/server-components.md` |
| `"Debug this memory leak in my Node.js application"` | `debug`, `memory leak` | `debugging-wizard` | `references/memory-profiling.md` |
| `"Review this code for security vulnerabilities"` | `security`, `review` | `security-reviewer` | `references/vulnerability-scanning.md` |

**Sources:** [README.md:51-58](), [QUICKSTART.md:40-52]()

### Explicit Activation

Users can explicitly request skills by name when the implicit trigger mechanism is insufficient or when they want to force activation of a specific skill.

**Explicit Request Patterns**

```bash
# Direct naming
"Use the NestJS Expert to help me implement authentication"

# Skill reference in context
"With the Security Reviewer skill, analyze this code for vulnerabilities"

# Multiple explicit skills
"I need the Architecture Designer and the Microservices Architect to design this system"
```

**Sources:** [QUICKSTART.md:108-111]()

### Reference File Loading

Once a skill is activated, the routing table in the skill's `SKILL.md` determines which reference files to load based on keyword matches in the user's request.

**Reference Loading Flow**

```mermaid
flowchart LR
    SkillActivated["Skill Activated"] --> ReadRouting["Read Routing Table<br/>in SKILL.md"]
    ReadRouting --> MatchKeywords["Match Keywords in Request"]
    
    MatchKeywords --> LoadAuth["Load references/authentication.md"]
    MatchKeywords --> LoadMiddleware["Load references/middleware.md"]
    MatchKeywords --> LoadTesting["Load references/testing.md"]
    
    LoadAuth --> ContextWindow["Inject into Context"]
    LoadMiddleware --> ContextWindow
    LoadTesting --> ContextWindow
    
    ContextWindow --> GenerateResponse["Generate Response"]
    
    style SkillActivated fill:#f9f9f9
    style MatchKeywords fill:#f9f9f9
    style ContextWindow fill:#f9f9f9
```

**Example Routing Logic**

For a request like `"Implement JWT authentication with middleware testing in NestJS"`:

1. **Skill Activated:** `nestjs-expert`
2. **Keywords Matched:** `authentication`, `middleware`, `testing`
3. **References Loaded:**
   - `skills/nestjs-expert/references/authentication.md` (JWT patterns)
   - `skills/nestjs-expert/references/middleware.md` (Guard implementation)
   - `skills/nestjs-expert/references/testing.md` (Auth test strategies)

This progressive disclosure approach loads only relevant reference files, achieving ~50% token reduction compared to loading all reference content upfront.

**Sources:** [README.md:51-58](), Skill Architecture Pattern

## Multi-Skill Workflows

Complex tasks frequently require multiple skills working in concert. Skills can be activated sequentially, in parallel, or in combination patterns.

### Sequential Activation

Skills activate in sequence as the task progresses through different phases.

**Sequential Workflow Pattern**

```mermaid
flowchart LR
    Start["User Task"] --> Phase1["Phase 1<br/>feature-forge"]
    Phase1 --> Phase2["Phase 2<br/>architecture-designer"]
    Phase2 --> Phase3["Phase 3<br/>fullstack-guardian<br/>+ Framework Skills"]
    Phase3 --> Phase4["Phase 4<br/>test-master"]
    Phase4 --> Phase5["Phase 5<br/>devops-engineer"]
    
    Phase1 --> Output1["Requirements Spec"]
    Phase2 --> Output2["Architecture Design"]
    Phase3 --> Output3["Implementation"]
    Phase4 --> Output4["Test Suite"]
    Phase5 --> Output5["Deployment"]
    
    style Start fill:#f9f9f9
    style Output1 fill:#f9f9f9
    style Output2 fill:#f9f9f9
    style Output3 fill:#f9f9f9
    style Output4 fill:#f9f9f9
    style Output5 fill:#f9f9f9
```

**Common Sequential Patterns**

| Workflow | Skill Sequence | Description |
|----------|----------------|-------------|
| **Feature Development** | `feature-forge` → `architecture-designer` → `fullstack-guardian` + Framework Skills → `test-master` → `devops-engineer` | Complete feature lifecycle from spec to deployment |
| **Bug Investigation** | `debugging-wizard` → Framework Expert → `test-master` → `code-reviewer` | Root cause analysis, fix, testing, review |
| **Security Hardening** | `secure-code-guardian` → `security-reviewer` → `test-master` | Secure implementation, audit, security testing |
| **Legacy Analysis** | `spec-miner` → `architecture-designer` → `code-documenter` → `security-reviewer` | Reverse engineer, document, audit |

**Sources:** [README.md:62-69](), [SKILLS_GUIDE.md:99-123]()

### Parallel Activation

Multiple skills activate simultaneously to address different aspects of the same task.

**Parallel Workflow Pattern**

```mermaid
flowchart TD
    UserRequest["User Request:<br/>'Review this authentication<br/>code for security<br/>and performance'"]
    
    UserRequest --> SecurityReviewer["security-reviewer<br/>OWASP Top 10<br/>Vulnerability Scanning"]
    UserRequest --> CodeReviewer["code-reviewer<br/>Code Quality<br/>Performance Patterns"]
    UserRequest --> FrameworkExpert["Framework Expert<br/>Framework-Specific<br/>Best Practices"]
    
    SecurityReviewer --> Synthesis["Synthesize Findings"]
    CodeReviewer --> Synthesis
    FrameworkExpert --> Synthesis
    
    Synthesis --> Report["Comprehensive Review Report"]
    
    style UserRequest fill:#f9f9f9
    style Synthesis fill:#f9f9f9
    style Report fill:#f9f9f9
```

**Common Parallel Patterns**

| Scenario | Parallel Skills | Purpose |
|----------|----------------|---------|
| **Multi-Aspect Review** | `code-reviewer` + `security-reviewer` + Framework Expert | Quality, security, and framework compliance |
| **Full-Stack Implementation** | Backend Expert + Frontend Expert + `api-designer` | Coordinate frontend and backend development |
| **Cloud-Native Development** | `kubernetes-specialist` + `terraform-engineer` + `sre-engineer` | Infrastructure, provisioning, reliability |
| **Performance Optimization** | Framework Expert + `database-optimizer` + `monitoring-expert` | Application, database, and observability |

**Sources:** [README.md:62-69](), [SKILLS_GUIDE.md:206-248]()

### Combination Patterns

**Core Workflow Combinations**

```mermaid
flowchart TD
    subgraph "Feature Development"
        FD1["feature-forge"] --> FD2["fullstack-guardian"]
        FD2 --> FD3["Framework Skills"]
        FD3 --> FD4["test-master"]
    end
    
    subgraph "Security-Focused"
        SF1["secure-code-guardian"] --> SF2["fullstack-guardian"]
        SF2 --> SF3["security-reviewer"]
        SF3 --> SF4["test-master"]
    end
    
    subgraph "Cloud-Native"
        CN1["kubernetes-specialist"] --> CN2["terraform-engineer"]
        CN2 --> CN3["cloud-architect"]
        CN3 --> CN4["sre-engineer"]
        CN4 --> CN5["monitoring-expert"]
    end
    
    subgraph "Data Pipeline"
        DP1["pandas-pro"] --> DP2["spark-engineer"]
        DP2 --> DP3["ml-pipeline"]
        DP3 --> DP4["monitoring-expert"]
    end
    
    style FD1 fill:#f9f9f9
    style SF1 fill:#f9f9f9
    style CN1 fill:#f9f9f9
    style DP1 fill:#f9f9f9
```

**Sources:** [SKILLS_GUIDE.md:206-253]()

## Usage Patterns

### Context-Aware Requests

Effective skill activation requires providing sufficient context in the request.

**Essential Context Elements**

| Element | Purpose | Example |
|---------|---------|---------|
| **Framework/Language** | Triggers correct language/framework expert | `"in my NestJS API"` |
| **Task Type** | Determines primary skill | `"implement authentication"` |
| **Constraints** | Influences approach | `"using JWT tokens"` |
| **Error Context** | For debugging tasks | Include error messages, stack traces |

**Example Context-Rich Requests**

```bash
# Good: Specific framework, task, and constraint
"Implement JWT authentication in my NestJS API with refresh tokens"
→ Activates: nestjs-expert
→ Loads: references/authentication.md, references/security.md

# Good: Multi-aspect request
"Review this authentication code for both security and performance issues"
→ Activates: security-reviewer, code-reviewer
→ Parallel evaluation from different perspectives

# Good: Complex multi-stage request
"I need to migrate my Angular app to React, ensuring no functionality is lost"
→ Activates: legacy-modernizer, react-expert, angular-architect, test-master
→ Sequential: analysis → migration → testing
```

**Sources:** [QUICKSTART.md:84-96](), [SKILLS_GUIDE.md:265-281]()

### Poor vs. Effective Requests

| Poor Request | Issue | Effective Request |
|--------------|-------|-------------------|
| `"Help me with auth"` | No framework context | `"Implement OAuth2 authentication in my Django API"` |
| `"Fix this bug"` | No error context | `"Debug this 'Cannot read property of undefined' error in my React component"` |
| `"Make it faster"` | Vague goal | `"Optimize database queries in my PostgreSQL backend - response time is 2s, need <500ms"` |
| `"Add tests"` | No test type specified | `"Write unit tests for authentication module using Jest"` |

**Sources:** [QUICKSTART.md:84-96]()

## Best Practices

### 1. Provide Explicit Context

Always include the framework, language, or technology you're working with:

```bash
# Instead of: "How do I implement caching?"
# Write: "How do I implement Redis caching in my NestJS API?"
```

This ensures the correct framework expert activates and provides framework-specific patterns rather than generic advice.

### 2. Use Multi-Skill Requests for Complex Tasks

For tasks requiring multiple perspectives, explicitly request multiple skills:

```bash
"I need the Security Reviewer and the Code Reviewer to analyze this authentication module"
```

This ensures both security and code quality aspects are addressed simultaneously.

**Sources:** [QUICKSTART.md:91-96]()

### 3. Reference Skill Names When Needed

If implicit activation isn't working or you want a specific skill's perspective:

```bash
"Use the Debugging Wizard to help me trace this memory leak in Node.js"
```

**Sources:** [QUICKSTART.md:108-111]()

### 4. Leverage Sequential Workflows

For multi-phase work, guide the sequence:

```bash
# Phase 1: Requirements
"Use Feature Forge to help me define requirements for a user profile feature"

# Phase 2: Design (after Phase 1 complete)
"Now use Architecture Designer to design the system architecture"

# Phase 3: Implementation
"Use Fullstack Guardian and NestJS Expert to implement the backend"
```

### 5. Combine Related Skills

For comprehensive coverage, combine complementary skills:

| Task | Skill Combination | Rationale |
|------|-------------------|-----------|
| API Development | `api-designer` + Backend Expert + `secure-code-guardian` | Design, implementation, security |
| Performance Issue | Framework Expert + `monitoring-expert` + `database-optimizer` | Code, observability, data layer |
| Production Deployment | `devops-engineer` + `sre-engineer` + `monitoring-expert` | Deployment, reliability, observability |

**Sources:** [README.md:62-69](), [SKILLS_GUIDE.md:206-253]()

### 6. Iterate with Common Ground

Before major work, surface assumptions with the `/common-ground` command to ensure skills are operating on correct premises. See [Common Ground System](#4) for details.

```bash
# Surface assumptions before implementing
/common-ground

# Proceed with implementation
"Use NestJS Expert to implement the authentication module"
```

**Sources:** [README.md:72-73](), [docs/COMMON_GROUND.md:1-436]()

### 7. Specify Deliverables

Be clear about what output you need:

```bash
# Vague
"Help me with React components"

# Specific
"Create a reusable React form component with validation using react-hook-form and Zod"
```

### 8. Troubleshooting Activation

**If skills aren't activating:**

1. **Be more specific with technology names:** Instead of `"help me with backend"`, use `"help me with NestJS"`
2. **Explicitly name the skill:** `"Use the NestJS Expert to..."`
3. **Check skill exists:** Review [Skill Categories](#2.2) for available skills
4. **Verify installation:** Run `/plugin list` to confirm plugin is installed

**Sources:** [QUICKSTART.md:107-117]()

## Activation Pattern Reference

**Common Trigger Patterns by Domain**

| Domain | Example Triggers | Skills Activated |
|--------|-----------------|------------------|
| **Backend API** | `nestjs`, `django`, `fastapi`, `spring boot`, `authentication`, `api` | Backend framework experts |
| **Frontend** | `react`, `vue`, `angular`, `next.js`, `components` | Frontend framework experts |
| **Mobile** | `react native`, `flutter`, `mobile`, `ios`, `android` | Mobile framework experts |
| **Infrastructure** | `kubernetes`, `terraform`, `aws`, `docker`, `deployment` | Infrastructure specialists |
| **Database** | `postgres`, `sql`, `database`, `query optimization` | Database specialists |
| **Testing** | `test`, `jest`, `playwright`, `e2e`, `unit test` | Testing specialists |
| **Security** | `security`, `vulnerability`, `owasp`, `authentication` | Security specialists |
| **DevOps** | `ci/cd`, `pipeline`, `deployment`, `monitoring` | DevOps specialists |
| **Debug** | `debug`, `error`, `memory leak`, `performance issue` | `debugging-wizard` |

**Sources:** [README.md:47-69](), [SKILLS_GUIDE.md:1-329]()

---

**Related Pages:**
- [Skill Architecture](#2.1) - Two-tier structure and progressive disclosure
- [Skill Categories](#2.2) - Complete list of 66 skills by domain
- [Creating and Modifying Skills](#2.4) - Contributor guide for skill authorship
- [Common Ground System](#4) - Context engineering for assumption management

---

# Page: Creating and Modifying Skills

# Creating and Modifying Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



This page provides a comprehensive guide for contributors who want to create new skills or modify existing ones. It covers the skill authorship standards, frontmatter schema, progressive disclosure architecture, validation requirements, and best practices for maintaining the 50% token reduction achieved through the two-tier design.

For information about how skills are triggered and used by agents, see [Skill Activation and Usage](#2.3). For architectural details about progressive disclosure and routing tables, see [Skill Architecture](#2.1). For validation system internals, see [Skill Validation](#7.1).

---

## Skill File Structure

Skills follow the [Agent Skills specification](https://agentskills.io/specification) with project-specific conventions for progressive disclosure. Each skill consists of a lean SKILL.md core file and focused reference files organized in a subdirectory.

### File Organization Diagram

```mermaid
graph TB
    subgraph "skills/"
        DIR["skill-name/"]
    end
    
    subgraph "Tier 1: Lean Core"
        SKILLMD["SKILL.md<br/>80-100 non-blank lines"]
        FM["YAML Frontmatter<br/>name, description, metadata"]
        ROLE["Role Definition<br/>2-3 sentences"]
        WHEN["When to Use<br/>Bullet list"]
        WORKFLOW["Core Workflow<br/>5 numbered steps"]
        ROUTING["Reference Guide<br/>Routing table"]
        CONSTRAINTS["Constraints<br/>MUST/MUST NOT"]
        OUTPUT["Output Templates"]
    end
    
    subgraph "Tier 2: Deep References"
        REFS["references/"]
        REF1["topic-a.md<br/>100-600 lines"]
        REF2["topic-b.md<br/>100-600 lines"]
        REF3["topic-c.md<br/>100-600 lines"]
    end
    
    subgraph "Validation"
        VALIDATE["validate-skills.py"]
        YAML_CHECK["YamlChecker"]
        REF_CHECK["ReferencesDirectoryChecker"]
        CROSS_CHECK["CrossRefChecker"]
        COUNT_CHECK["CountConsistencyChecker"]
    end
    
    DIR --> SKILLMD
    DIR --> REFS
    
    SKILLMD --> FM
    SKILLMD --> ROLE
    SKILLMD --> WHEN
    SKILLMD --> WORKFLOW
    SKILLMD --> ROUTING
    SKILLMD --> CONSTRAINTS
    SKILLMD --> OUTPUT
    
    ROUTING -->|"Load when context matches"| REF1
    ROUTING -->|"Load when context matches"| REF2
    ROUTING -->|"Load when context matches"| REF3
    
    REFS --> REF1
    REFS --> REF2
    REFS --> REF3
    
    SKILLMD -.->|"Validates"| VALIDATE
    REF1 -.->|"Validates"| VALIDATE
    
    VALIDATE --> YAML_CHECK
    VALIDATE --> REF_CHECK
    VALIDATE --> CROSS_CHECK
    VALIDATE --> COUNT_CHECK
```

**Sources:** [CONTRIBUTING.md:183-226](), [CLAUDE.md:91-106](), [scripts/validate-skills.py:135-177]()

---

## Frontmatter Schema

The frontmatter follows the Agent Skills specification with project-specific metadata fields. Only `name` and `description` are spec-required top-level fields; custom fields go under `metadata`.

### Required Top-Level Fields

| Field | Type | Requirement | Validation |
|-------|------|-------------|------------|
| `name` | string | Required | Letters, numbers, hyphens only. Validated by `NameFormatChecker` |
| `description` | string | Required | Max 1024 chars. Must start with "Use when". Validated by `DescriptionLengthChecker` and `DescriptionFormatChecker` |
| `license` | string | Required | Always `MIT` for this project |
| `allowed-tools` | string | Optional | Space-delimited tool list (only on skills that restrict tools) |

**Sources:** [CLAUDE.md:36-60](), [scripts/validate-skills.py:136-143](), [scripts/validate-skills.py:454-485]()

### Required Metadata Fields

| Field | Type | Requirement | Valid Values | Validated By |
|-------|------|-------------|--------------|--------------|
| `author` | string | Required | GitHub profile URL | `RequiredFieldsChecker` |
| `version` | string | Required | Semantic version (quoted) | `RequiredFieldsChecker` |
| `triggers` | string | Required | Comma-separated keywords | `MetadataFieldsChecker` |
| `role` | string | Required | `specialist`, `expert`, `architect`, `engineer` | `MetadataFieldsChecker` |
| `scope` | string | Required | See scope values below | `ScopeEnumChecker` |
| `output-format` | string | Required | See output format values below | `OutputFormatEnumChecker` |
| `domain` | string | Required | See domain values below | `MetadataFieldsChecker` |
| `related-skills` | string | Required | Comma-separated skill directory names | `MetadataFieldsChecker`, `CrossRefChecker` |

**Sources:** [CLAUDE.md:62-71](), [scripts/validate-skills.py:141-142](), [scripts/validate-skills.py:540-636]()

### Valid Enum Values

**Scope values:**
```
implementation, review, design, system-design, analysis, testing, 
infrastructure, optimization, architecture
```

**Output format values:**
```
code, document, report, architecture, analysis, manifests, 
specification, schema, analysis-and-code
```

**Domain values:**
```
language, backend, frontend, infrastructure, api-architecture, 
quality, devops, security, data-ml, platform, specialized, workflow
```

**Sources:** [scripts/validate-skills.py:144-162](), [CLAUDE.md:68-73]()

### Complete Frontmatter Example

```yaml
---
name: react-expert
description: Use when building React 18+ applications requiring component architecture, hooks patterns, or state management. Invoke for Server Components, performance optimization, Suspense boundaries, React 19 features.
license: MIT
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  domain: frontend
  triggers: React, JSX, hooks, useState, useEffect, Server Components
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, nextjs-developer, test-master
---
```

**Sources:** [CLAUDE.md:39-53](), [CONTRIBUTING.md:96-111]()

---

## The Description Trap

**Critical Anti-Pattern:** Skill descriptions must be **trigger-only**. Never summarize the workflow or process in the description. This is the most common mistake when authoring skills.

### Why This Matters

When descriptions contain process steps, agents follow the brief description instead of reading the full skill content. This defeats the purpose of detailed skills with reference files.

### Description Trap Validation

The validation system checks for this anti-pattern:

```mermaid
graph LR
    subgraph "validate-skills.py"
        DESC_CHECK["DescriptionFormatChecker"]
        PREFIX["DESCRIPTION_PREFIX = 'Use when'"]
        CHECK_START{{"description.startswith(PREFIX)"}}
        WARN["ValidationIssue<br/>Severity.WARNING<br/>trigger-only format"]
    end
    
    DESC_CHECK --> PREFIX
    DESC_CHECK --> CHECK_START
    CHECK_START -->|"False"| WARN
    CHECK_START -->|"True"| PASS["Pass"]
```

**Sources:** [scripts/validate-skills.py:513-535](), [CLAUDE.md:10-31]()

### Bad vs Good Examples

**❌ BAD - Process in description:**
```yaml
description: Use for debugging. First investigate root cause, then analyze 
patterns, test hypotheses, and implement fixes with tests.
```

The agent will follow this 4-step process from the description and never read the detailed workflow in the skill body.

**✅ GOOD - Trigger-only:**
```yaml
description: Use when encountering bugs, errors, or unexpected behavior 
requiring investigation.
```

The agent knows WHEN to activate the skill. The SKILL.md body and reference files tell HOW to execute the debugging workflow.

**Sources:** [CLAUDE.md:17-30](), [CONTRIBUTING.md:114-122]()

---

## Progressive Disclosure Pattern

The two-tier architecture achieves 50% token reduction by splitting content into a lean core (always loaded) and focused reference files (loaded on-demand when context matches routing keywords).

### Tier 1: SKILL.md Core (80-100 lines)

The core file must be concise and route to references for deep content:

| Section | Purpose | Lines |
|---------|---------|-------|
| YAML Frontmatter | Metadata, triggers, cross-references | 10-15 |
| Role Definition | Expert persona and specialization | 3-5 |
| When to Use This Skill | Bullet list of trigger scenarios | 5-10 |
| Core Workflow | 5 numbered steps (high-level) | 10-15 |
| Reference Guide | Routing table linking topics to references | 10-20 |
| Constraints | MUST DO / MUST NOT DO directives | 10-15 |
| Output Templates | Expected deliverable formats | 5-10 |
| Knowledge Reference | Comma-separated keywords only | 3-5 |

**Sources:** [CLAUDE.md:93-106](), [CONTRIBUTING.md:124-180](), [scripts/validate-skills.py:175-177]()

### Tier 2: Reference Files (100-600 lines each)

Reference files contain deep technical content loaded only when routing keywords match:

```markdown
# Topic Title

## Section

[Detailed content, code examples, tables...]

## Quick Reference

| Item | Description |
|------|-------------|
| Key  | Value       |
```

**Guidelines:**
- 100-600 lines per reference file
- Keep files focused on a single topic
- Complete, working code examples with TypeScript types
- Cross-reference related skills where relevant
- Include "when to use" and "when not to use" guidance
- Practical patterns over theoretical explanations

**Sources:** [CLAUDE.md:100-105](), [CONTRIBUTING.md:209-225]()

### Routing Table Format

The routing table in SKILL.md tells agents which reference files to load based on context:

```markdown
## Reference Guide

Load detailed guidance based on context:

| Topic | Reference | Load When |
|-------|-----------|-----------|
| State Management | `references/state-management.md` | Using Redux, Zustand, Context |
| Server Components | `references/server-components.md` | Next.js App Router, RSC |
| Testing | `references/testing.md` | Writing tests, jest, RTL |
```

**When to Use Progressive Disclosure:**
- Skill has 5+ distinct topic areas
- Original content exceeds 100 lines
- Topics are contextually independent
- Code examples are extensive

**Benefits:**
- 40-50% reduction in initial token load
- Contextual loading of relevant information
- Easier maintenance of domain-specific content

**Sources:** [CONTRIBUTING.md:196-237]()

---

## Required Sections and Canonical Order

The validation system checks for standard section headers in canonical order to maintain consistency across skills.

### Section Order Validation

```mermaid
graph TB
    subgraph "SectionOrderChecker"
        EXTRACT["H2_HEADER_PATTERN.findall(body)"]
        CANONICAL["CANONICAL_SECTIONS list"]
        FILTER["Filter to canonical headers"]
        CHECK{{"Check pairwise order"}}
        WARN["ValidationIssue<br/>Section X should come after Y"]
    end
    
    SKILLMD["SKILL.md body"] --> EXTRACT
    EXTRACT --> FILTER
    CANONICAL --> FILTER
    FILTER --> CHECK
    CHECK -->|"Out of order"| WARN
    CHECK -->|"Correct order"| PASS["Pass"]
```

**Sources:** [scripts/validate-skills.py:882-917]()

### Canonical Section List

The following H2 sections should appear in this order (when present):

1. **Role Definition** - 2-3 sentence expert persona
2. **When to Use This Skill** - Bullet list of scenarios (validated by `WhenToUseFormatChecker`)
3. **Core Workflow** - 5 numbered steps (validated by `CoreWorkflowStepCountChecker`)
4. **Reference Guide** - Routing table to reference files
5. **Constraints** - MUST DO / MUST NOT DO directives
6. **Output Templates** - Expected deliverable formats
7. **Knowledge Reference** - Comma-separated keywords only
8. **Related Skills** - Cross-references (optional, metadata preferred)

Not all sections are required, but if present, they must appear in this order.

**Sources:** [scripts/validate-skills.py:164-173](), [CONTRIBUTING.md:124-180]()

---

## Reference File Standards

Reference files follow the Agent Skills specification with no required headers. Previous project-specific headers (`Reference for:`, `Load when:`) are now considered non-standard and must be removed.

### Non-Standard Headers Validation

```mermaid
graph LR
    subgraph "NonStandardHeadersChecker"
        REFS["references/*.md"]
        READ["Read first 10 lines"]
        CHECK_REF{{"'Reference for:' in header?"}}
        CHECK_LOAD{{"'Load when:' in header?"}}
        ERROR["ValidationIssue<br/>Severity.ERROR<br/>Must be removed"]
    end
    
    REFS --> READ
    READ --> CHECK_REF
    READ --> CHECK_LOAD
    CHECK_REF -->|"Yes"| ERROR
    CHECK_LOAD -->|"Yes"| ERROR
    CHECK_REF -->|"No"| PASS1["Pass"]
    CHECK_LOAD -->|"No"| PASS2["Pass"]
```

**Rationale:** The official Agent Skills spec does not require specific headers in reference files. The old headers (`Reference for:`, `Load when:`) were project-specific conventions that have been deprecated.

**Sources:** [scripts/validate-skills.py:695-738]()

### Reference Directory Requirements

The validation system enforces reference directory structure:

1. **Directory exists:** `ReferencesDirectoryChecker` validates `references/` directory exists and is a directory
2. **Has files:** `ReferenceFileCountChecker` warns if `references/` contains zero `.md` files
3. **No non-standard headers:** `NonStandardHeadersChecker` errors if old headers are present

**Sources:** [scripts/validate-skills.py:639-693]()

---

## Validation Workflow

Before committing skill changes, run the validation suite to catch issues early. The CI pipeline blocks releases if validation fails.

### Validation Architecture

```mermaid
graph TB
    subgraph "SkillValidator"
        INIT["__init__<br/>Register checkers<br/>Filter by category"]
        VALIDATE["validate()<br/>Orchestrate checks"]
    end
    
    subgraph "Checker Registry"
        YAML["YamlChecker<br/>RequiredFieldsChecker<br/>MetadataFieldsChecker<br/>NameFormatChecker<br/>DescriptionLengthChecker<br/>DescriptionFormatChecker"]
        ENUM["ScopeEnumChecker<br/>OutputFormatEnumChecker"]
        BODY["CoreWorkflowStepCountChecker<br/>WhenToUseFormatChecker<br/>SectionOrderChecker<br/>LineCountChecker"]
        REFS["ReferencesDirectoryChecker<br/>ReferenceFileCountChecker<br/>NonStandardHeadersChecker"]
    end
    
    subgraph "Additional Validators"
        COUNT["CountConsistencyChecker"]
        CROSS["CrossRefChecker"]
        WORKFLOW["WorkflowValidator"]
    end
    
    subgraph "Output"
        REPORT["ValidationReport<br/>results, issues, summary"]
        TABLE["TableFormatter"]
        JSON["JsonFormatter"]
    end
    
    INIT --> VALIDATE
    YAML --> VALIDATE
    ENUM --> VALIDATE
    BODY --> VALIDATE
    REFS --> VALIDATE
    
    VALIDATE --> COUNT
    VALIDATE --> CROSS
    VALIDATE --> WORKFLOW
    
    COUNT --> REPORT
    CROSS --> REPORT
    WORKFLOW --> REPORT
    
    REPORT --> TABLE
    REPORT --> JSON
```

**Sources:** [scripts/validate-skills.py:1743-1819]()

### Running Validation

**Basic validation (all checks):**
```bash
python scripts/validate-skills.py
```

**Category-specific checks:**
```bash
python scripts/validate-skills.py --check yaml       # Frontmatter validation
python scripts/validate-skills.py --check references # Reference file checks
python scripts/validate-skills.py --check workflows  # Workflow definitions
python scripts/validate-skills.py --check crossrefs  # Related-skills graph
```

**Single skill validation:**
```bash
python scripts/validate-skills.py --skill react-expert
```

**JSON output for CI:**
```bash
python scripts/validate-skills.py --format json
```

**Exit codes:**
- `0` = Success (warnings allowed)
- `1` = Errors found (blocks release)

**Sources:** [scripts/validate-skills.py:1825-1904](), [CLAUDE.md:217-240]()

### Validation Checks Summary

| Check Category | Checkers | Severity | Purpose |
|----------------|----------|----------|---------|
| YAML Parsing | `YamlChecker` | ERROR | Ensures valid YAML frontmatter |
| Required Fields | `RequiredFieldsChecker`, `MetadataFieldsChecker` | ERROR | Validates name, description, metadata presence |
| Name Format | `NameFormatChecker` | ERROR | Letters, numbers, hyphens only |
| Description | `DescriptionLengthChecker` (WARNING), `DescriptionFormatChecker` (WARNING) | WARNING | Max 1024 chars, trigger-only format |
| Metadata Enums | `ScopeEnumChecker`, `OutputFormatEnumChecker` | WARNING | Valid scope/output-format values |
| Body Structure | `CoreWorkflowStepCountChecker`, `WhenToUseFormatChecker`, `SectionOrderChecker`, `LineCountChecker` | WARNING | 5 steps, bullet format, section order, 80-100 lines |
| References | `ReferencesDirectoryChecker` (ERROR), `ReferenceFileCountChecker` (WARNING), `NonStandardHeadersChecker` (ERROR) | Mixed | Directory structure, file count, no old headers |
| Cross-References | `CrossRefChecker` | WARNING | Bidirectional related-skills, orphan detection |
| Count Consistency | `CountConsistencyChecker` | WARNING | Skill/reference counts match across docs |

**Sources:** [scripts/validate-skills.py:369-953]()

---

## Token Efficiency Guidelines

The progressive disclosure pattern achieves 50% token reduction, but individual skill authoring practices are critical for maintaining efficiency.

### Token Optimization Rules

1. **Use Tables** - Convert lists to tables where comparing options
2. **One Example Per Pattern** - One comprehensive example instead of many small ones
3. **Keywords Only** - Knowledge Reference should be comma-separated terms, not sentences
4. **Remove Redundancy** - Don't repeat information across sections
5. **Avoid Obvious Comments** - Code should be self-explanatory where possible
6. **Link Don't Reproduce** - Reference external docs instead of copying content
7. **Use Progressive Disclosure** - Split large skills into main file + references/

**Sources:** [CONTRIBUTING.md:238-246]()

### Code Example Best Practices

Use side-by-side bad/good examples for common mistakes:

```typescript
// ❌ Bad: Unclear or anti-pattern
function badExample() {
  // Why this is bad
}

// ✅ Good: Clear, follows best practices
function goodExample() {
  // Why this is good
}
```

**Guidelines:**
- Include both bad and good examples for common mistakes
- Use language tags on all code blocks
- Keep examples practical and real-world
- Remove unnecessary comments that state the obvious

**Sources:** [CONTRIBUTING.md:248-267]()

### Framework Version Requirements

Keep examples current with latest stable versions:

| Framework | Version | Key Features |
|-----------|---------|--------------|
| React | 19+ | Server Components, `use()` hook, form actions |
| Python | 3.11+ | `X \| None` syntax, `match`/`case` |
| FastAPI/Pydantic | V2 | `field_validator`, `Annotated` pattern |
| Django | 5.0+ | Async views, async ORM |
| TypeScript | 5.x | `satisfies` operator, const type parameters |
| Node.js | 20+ LTS | Latest LTS features |

**Sources:** [CONTRIBUTING.md:269-276]()

---

## Cross-Reference Validation

The `related-skills` metadata field creates a bidirectional graph that the validation system checks for consistency and orphan detection.

### Cross-Reference Graph Validation

```mermaid
graph TB
    subgraph "CrossRefChecker"
        BUILD["_build_graph()<br/>Parse all related-skills<br/>Build adjacency list"]
        BIDIR["_check_bidirectional()<br/>Warn if A→B but B↛A"]
        ORPHAN["_check_orphans()<br/>Warn if no incoming/outgoing refs"]
    end
    
    subgraph "Graph Structure"
        GRAPH["dict[str, set[str]]<br/>skill_name → related_skills"]
        REFS["referenced: set[str]<br/>All skills referenced by others"]
    end
    
    subgraph "Issues"
        BIDIR_ISSUE["A references B<br/>but B doesn't reference A"]
        ORPHAN_ISSUE["Skill has no connections"]
    end
    
    BUILD --> GRAPH
    GRAPH --> BIDIR
    GRAPH --> ORPHAN
    
    BIDIR --> BIDIR_ISSUE
    ORPHAN --> REFS
    REFS --> ORPHAN_ISSUE
```

**Bidirectional check:** If `react-expert` references `typescript-pro` in `related-skills`, but `typescript-pro` doesn't reference `react-expert`, a warning is issued. This maintains graph symmetry.

**Orphan check:** If a skill has no outgoing references (empty `related-skills`) and no incoming references (not mentioned by any other skill), a warning is issued. This helps identify isolated skills that should be connected to the graph.

**Sources:** [scripts/validate-skills.py:1546-1630]()

### Related-Skills Format

The `related-skills` field is a comma-separated list of skill directory names:

```yaml
metadata:
  related-skills: fullstack-guardian, test-master, devops-engineer
```

Each reference must resolve to an existing skill directory (validated by `MetadataFieldsChecker`):

```python
skills_dir = skill_path.parent
for ref in (r.strip() for r in related.split(",")):
    if ref and not (skills_dir / ref).is_dir():
        # Validation error: non-existent skill reference
```

**Sources:** [scripts/validate-skills.py:623-634](), [CLAUDE.md:70]()

---

## Testing New Skills

Before submitting a pull request, test that the skill activates correctly and provides useful guidance.

### Testing Checklist

1. **Trigger Test**: Does it activate with appropriate prompts?
   - Try multiple phrasings using trigger keywords
   - Verify description matches actual use cases
   
2. **Code Test**: Do all code examples compile/run?
   - Copy examples to actual projects
   - Verify TypeScript types compile
   - Test framework-specific patterns
   
3. **Completeness**: Does it cover main use cases?
   - Check routing table covers all major topics
   - Verify reference files exist for all table entries
   
4. **Accuracy**: Is information correct and up-to-date?
   - Check framework versions match requirements
   - Verify best practices are current
   
5. **Token Efficiency**: Is content concise without redundancy?
   - Run `LineCountChecker` (80-100 lines for SKILL.md)
   - Check reference files stay under 600 lines
   - Eliminate duplicate information
   
6. **Integration**: Does it reference related skills?
   - Add bidirectional `related-skills` entries
   - Update existing skills that should reference this one
   - Run `CrossRefChecker` to verify graph consistency

**Sources:** [CONTRIBUTING.md:278-286]()

### Local Testing Workflow

```bash
# Copy skill to test location
cp -r skills/my-new-skill ~/.claude/skills/

# Restart Claude Code and test prompts
# Verify skill activates and provides useful guidance

# Run validation before committing
python scripts/validate-skills.py --skill my-new-skill
```

**Sources:** [CONTRIBUTING.md:53-60]()

---

## Count Synchronization

When adding or removing skills, reference files, or workflow commands, the counts must be synchronized across multiple files using the update script.

### Count Consistency Validation

```mermaid
graph TB
    subgraph "CountConsistencyChecker"
        COUNT_ACTUAL["Count actual skills<br/>Count reference files<br/>skills/*/SKILL.md<br/>skills/*/references/*.md"]
        READ_FILES["Read COUNT_FILES<br/>plugin.json<br/>marketplace.json<br/>README.md<br/>ROADMAP.md<br/>QUICKSTART.md<br/>social-preview.html"]
        PATTERN["Regex patterns<br/>'(\d+) skills'<br/>'(\d+) Reference Files'"]
        COMPARE{{"found_count == actual_count?"}}
        WARN["ValidationIssue<br/>Severity.WARNING<br/>Count mismatch"]
    end
    
    COUNT_ACTUAL --> COMPARE
    READ_FILES --> PATTERN
    PATTERN --> COMPARE
    COMPARE -->|"No"| WARN
    COMPARE -->|"Yes"| PASS["Pass"]
```

**Sources:** [scripts/validate-skills.py:1474-1539]()

### Updating Counts

The `update-docs.py` script computes counts from the filesystem and synchronizes them to `version.json` and all documentation files:

```bash
# Update version and auto-compute counts
python scripts/update-docs.py

# Verify counts without writing (CI mode)
python scripts/update-docs.py --check

# Preview changes
python scripts/update-docs.py --dry-run
```

**Files synchronized:**
- `version.json` (source of truth)
- `.claude-plugin/plugin.json`
- `.claude-plugin/marketplace.json`
- `README.md`
- `QUICKSTART.md`
- `ROADMAP.md`
- `assets/social-preview.html`

**Sources:** [CLAUDE.md:136-166](), [scripts/validate-skills.py:188-195]()

---

## Summary

Creating and modifying skills requires attention to:

1. **Frontmatter accuracy** - All required fields with valid enum values
2. **Description trap avoidance** - Trigger-only descriptions, no process steps
3. **Progressive disclosure** - 80-100 line core, reference files for depth
4. **Token efficiency** - Tables, single examples, no redundancy
5. **Validation compliance** - Zero errors, minimal warnings before release
6. **Cross-reference integrity** - Bidirectional related-skills, no orphans
7. **Count synchronization** - Run update-docs.py after adding/removing content

The validation system enforces these standards through 15+ checkers organized into four categories (yaml, references, workflows, crossrefs), with strict exit codes enabling CI/CD integration. Progressive disclosure achieves 50% token reduction by splitting skills into always-loaded cores and context-loaded references, maintaining deep expertise while optimizing context window usage.

**Sources:** [CONTRIBUTING.md:1-335](), [CLAUDE.md:1-283](), [scripts/validate-skills.py:1-1908]()

---

# Page: Workflow Commands

# Workflow Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



## Purpose and Scope

The workflow command system consists of 9 specialized commands that manage software development epics through a structured lifecycle from discovery through retrospectives. These commands integrate with Atlassian Jira and Confluence via the Model Context Protocol (MCP) to create traceable documentation chains and automated status tracking.

For detailed command syntax and parameters, see [Workflow Command Reference](#3.3). For Atlassian MCP server setup instructions, see [Atlassian MCP Integration](#3.2). For phase-specific workflows and checkpoint gates, see [Workflow Lifecycle Phases](#3.1).

This page provides architectural overview of the command system, file organization, and integration patterns.

## Command Inventory

The repository includes 9 workflow commands organized into 4 lifecycle phases, plus a pre-workflow intake phase (planned, not yet implemented):

| Phase | Commands | Purpose |
|-------|----------|---------|
| **Intake** (Planned) | `intake:document-codebase`<br/>`intake:capture-behavior`<br/>`intake:create-system-description` | One-time per-project codebase documentation |
| **Discovery** | `discovery:create`<br/>`discovery:synthesize`<br/>`discovery:approve` | Research-heavy epics with customer discovery |
| **Planning** | `planning:epic-plan`<br/>`planning:impl-plan` | Codebase analysis and execution planning |
| **Execution** | `execution:execute-ticket`<br/>`execution:complete-ticket` | Ticket implementation and status tracking |
| **Retrospectives** | `retrospectives:complete-epic` | Completion reports and knowledge capture |

Each command produces artifacts consumed by subsequent commands, forming a traceable documentation chain.

**Sources:** [docs/WORKFLOW_COMMANDS.md:1-108](), [README.md:76-78](), [CHANGELOG.md:243-258]()

## Command File Organization

### Directory Structure

```
commands/
├── project/
│   ├── discovery/
│   │   ├── create-epic-discovery.md
│   │   ├── synthesize-discovery.md
│   │   └── approve-synthesis.md
│   ├── planning/
│   │   ├── create-epic-plan.md
│   │   └── create-implementation-plan.md
│   ├── execution/
│   │   ├── execute-ticket.md
│   │   └── complete-ticket.md
│   └── retrospectives/
│       └── complete-epic.md
├── common-ground/
│   ├── COMMAND.md
│   └── references/
│       ├── assumption-management.md
│       ├── confidence-tiers.md
│       └── reasoning-graph.md
└── workflow-manifest.yaml
```

Each command is a markdown file containing frontmatter metadata, execution instructions, and constraint specifications. The `workflow-manifest.yaml` defines phase dependencies and command relationships.

**Sources:** [docs/WORKFLOW_COMMANDS.md:34-45](), [CHANGELOG.md:104-105]()

### Command Definition Pattern

Commands follow a hybrid pattern introduced in v0.3.2 for complex commands:

```
COMMAND.md              # Primary command definition
references/             # Optional deep-dive references (for complex commands)
  ├── pattern-a.md
  └── pattern-b.md
```

Simple commands like `execute-ticket` use a single markdown file. Complex commands like `common-ground` use the COMMAND.md + references/ structure for progressive disclosure.

**Sources:** [CHANGELOG.md:205-211]()

## Lifecycle Architecture

### Four-Phase Structure

```mermaid
graph TB
    subgraph Discovery["Discovery Phase (Optional)"]
        D1["discovery:create<br/>(create-epic-discovery.md)"]
        D2["Manual Research"]
        D3["discovery:synthesize<br/>(synthesize-discovery.md)"]
        D4["discovery:approve<br/>(approve-synthesis.md)"]
    end
    
    subgraph Planning["Planning Phase (Required)"]
        P1["planning:epic-plan<br/>(create-epic-plan.md)"]
        P2["planning:impl-plan<br/>(create-implementation-plan.md)"]
    end
    
    subgraph Execution["Execution Phase (Repeated)"]
        E1["execution:execute-ticket<br/>(execute-ticket.md)"]
        E2["execution:complete-ticket<br/>(complete-ticket.md)"]
    end
    
    subgraph Retrospectives["Retrospectives Phase (Required)"]
        R1["retrospectives:complete-epic<br/>(complete-epic.md)"]
    end
    
    D1 --> D2
    D2 --> D3
    D3 --> D4
    D4 --> P1
    P1 --> P2
    P2 --> E1
    E1 --> E2
    E2 -->|"More tickets"| E1
    E2 -->|"All complete"| R1
```

**Discovery Phase** is optional—skip directly to Planning for epics with clear requirements. Each phase produces artifacts referenced by downstream phases.

**Sources:** [docs/WORKFLOW_COMMANDS.md:49-94]()

### Document Flow Chain

Commands produce specific document types published to Confluence at defined locations:

```mermaid
graph LR
    subgraph Inputs
        EK["Epic Key<br/>(Jira)"]
    end
    
    subgraph Phase1["Discovery"]
        DD["Discovery Document<br/>(/Epics/Discovery/{key}/)"]
        SD["Synthesis Document<br/>(/Epics/Discovery/{key}/Synthesis/)"]
    end
    
    subgraph Phase2["Planning"]
        OD["Overview Document<br/>(/Epics/In Progress/{key}/)"]
        IP["Implementation Plan<br/>(/Epics/In Progress/{key}/)"]
    end
    
    subgraph Phase3["Execution"]
        UT["Updated Tickets<br/>(Jira)"]
    end
    
    subgraph Phase4["Retro"]
        CR["Completion Report<br/>(/Epics/Complete/Sprint [N]/{key}/)"]
    end
    
    EK --> DD
    DD --> SD
    SD --> OD
    OD --> IP
    IP --> UT
    UT --> CR
```

Each document type has a fixed Confluence location pattern, enabling deterministic reference chains across the lifecycle.

**Sources:** [docs/WORKFLOW_COMMANDS.md:96-108](), [docs/WORKFLOW_COMMANDS.md:676-684]()

## Atlassian MCP Integration

### MCP Server Architecture

Workflow commands interact with Jira and Confluence through the Atlassian MCP server, a Docker container exposing the Model Context Protocol:

```mermaid
graph TB
    subgraph Claude["Claude Code Environment"]
        WF["Workflow Commands<br/>(commands/project/*/*.md)"]
        MCP_CLIENT["MCP Client"]
    end
    
    subgraph Docker["Docker Container"]
        MCP_SERVER["ghcr.io/sooperset/mcp-atlassian:latest"]
    end
    
    subgraph Atlassian["Atlassian Cloud"]
        JIRA["Jira REST API<br/>(Issues, Epics, Transitions)"]
        CONF["Confluence REST API<br/>(Pages, Spaces, Search)"]
    end
    
    subgraph Config["Configuration Files"]
        MCP_JSON[".mcp.json<br/>(Server definition)"]
        ENV[".env.local<br/>(Credentials)"]
    end
    
    WF --> MCP_CLIENT
    MCP_CLIENT -->|"stdio"| MCP_SERVER
    MCP_SERVER --> JIRA
    MCP_SERVER --> CONF
    
    MCP_JSON -.->|"Configures"| MCP_CLIENT
    ENV -.->|"--env-file"| MCP_SERVER
```

The `.mcp.json` file defines the server invocation, while `.env.local` provides authentication credentials. Commands remain backend-agnostic—the same command structure could work with GitHub Issues or local files via different MCP servers.

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:156-178](), [docs/WORKFLOW_COMMANDS.md:647-670]()

### Configuration Structure

**MCP Server Definition** (`.mcp.json`):

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--env-file",
        ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    }
  }
}
```

**Environment Variables** (`.env.local`):

```bash
CONFLUENCE_URL=https://yourcompany.atlassian.net/wiki
CONFLUENCE_USERNAME=your.email@company.com
CONFLUENCE_API_TOKEN=your-api-token

JIRA_URL=https://yourcompany.atlassian.net
JIRA_USERNAME=your.email@company.com
JIRA_API_TOKEN=your-api-token
```

The MCP server handles authentication, rate limiting, and API version compatibility, isolating workflow commands from Atlassian implementation details.

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:156-178](), [docs/ATLASSIAN_MCP_SETUP.md:89-122]()

## Integration Operations

### Jira Operations

Commands perform these Jira operations via MCP:

| Operation Category | Commands Using | Examples |
|-------------------|---------------|----------|
| **Read** | All commands | Fetch epic details, query tickets with JQL, read acceptance criteria |
| **Create** | `discovery:approve` | Create tickets from synthesis |
| **Update** | `planning:impl-plan`, `execution:complete-ticket` | Add implementation details, update story points, link dependencies |
| **Transition** | `execution:execute-ticket`, `execution:complete-ticket` | In Progress → In Review → Done |
| **Close** | `retrospectives:complete-epic` | Close epic with resolution |

**JQL Query Pattern** used by planning commands:

```
"Epic Link" = {Epic_Key}
```

This fetches all child tickets for a given epic. Commands also use status-based queries for completion verification.

**Sources:** [docs/WORKFLOW_COMMANDS.md:651-670]()

### Confluence Operations

All command phases publish documentation to structured Confluence locations:

```mermaid
graph TB
    subgraph ConfluenceSpace["Confluence Space: /Epics/"]
        DISC["/Discovery/{Epic_Key}/<br/>Discovery documents<br/>Synthesis documents"]
        PROG["/In Progress/{Epic_Key}/<br/>Overview documents<br/>Implementation plans"]
        COMP["/Complete/Sprint [N]/{Epic_Key}/<br/>Completion reports"]
    end
    
    subgraph Lifecycle["Document Lifecycle"]
        CREATE["Created in<br/>/In Progress/"]
        UPDATE["Updated during<br/>execution"]
        MOVE["Moved to<br/>/Complete/Sprint [N]/"]
    end
    
    CREATE --> UPDATE
    UPDATE --> MOVE
    
    DISC -.->|"Optional phase"| PROG
    PROG --> COMP
```

**Document Lifecycle:**
1. Created in `/In Progress/` during planning
2. Updated throughout execution with completion details
3. Moved to `/Complete/Sprint [N]/` on epic completion
4. Referenced in sprint retrospectives

**Sources:** [docs/WORKFLOW_COMMANDS.md:672-691]()

## Checkpoint System

### Mandatory Approval Gates

Every command includes user approval checkpoints before Jira or Confluence writes:

| Checkpoint Type | Trigger Condition | User Options |
|----------------|------------------|--------------|
| **Confirmation** | Epic/ticket information retrieved | Yes / No / Correct |
| **Approval** | Ready to publish document | Yes / No / Modify |
| **Decision** | Issue encountered (e.g., incomplete tickets) | A / B / C (context-specific) |

No command modifies Jira or Confluence without explicit user approval at the appropriate checkpoint.

**Example Confirmation Checkpoint:**

```
Please confirm before I proceed:

Epic Key: CC-123
Epic Title: User Authentication
Linked Tickets: 8 tickets found
Publish Location: /Epics/In Progress/CC-123/

Is this correct? (Yes / No / Correct)
```

**Example Decision Checkpoint:**

```
Epic CC-123 has incomplete tickets:

In Progress:
- CC-124: User login form - Status: In Progress

Options:
A) Complete remaining tickets first
B) Move incomplete tickets to backlog and close epic
C) Extend epic deadline and keep open

What would you like to do? [A/B/C]
```

**Sources:** [docs/WORKFLOW_COMMANDS.md:693-765]()

### Checkpoint Locations by Command

| Command | Checkpoint Count | Critical Gates |
|---------|-----------------|----------------|
| `discovery:create` | 2 | Epic confirmation, Document review |
| `discovery:synthesize` | 2 | Sources confirmation, Synthesis review |
| `discovery:approve` | 3 | Decision resolution, Ticket modifications, Ticket creation |
| `planning:epic-plan` | 2 | Epic confirmation, Document review |
| `planning:impl-plan` | 4 | Document confirmation, Ticket changes, Plan preview, Overview updates |
| `execution:execute-ticket` | 3 | Ticket selection, Deviation approval, Completion review |
| `execution:complete-ticket` | 1 | Finalization confirmation |
| `retrospectives:complete-epic` | 3 | Completion readiness, Documentation updates, Epic closure |

The checkpoint system prevents unintended modifications and provides audit trail of user decisions.

**Sources:** [docs/WORKFLOW_COMMANDS.md:743-754]()

## Command Execution Patterns

### Standard Implementation Flow

For epics with clear requirements (skip Discovery):

```
planning:epic-plan
    ↓
planning:impl-plan
    ↓
[execution:execute-ticket + execution:complete-ticket] × N
    ↓
retrospectives:complete-epic
```

### Discovery-First Flow

For research-heavy epics:

```
discovery:create
    ↓
[manual research]
    ↓
discovery:synthesize
    ↓
discovery:approve
    ↓
[Standard Implementation Flow]
```

The Discovery phase is optional—use it only when unknowns require structured research and customer discovery.

**Sources:** [docs/WORKFLOW_COMMANDS.md:777-793]()

## Related Systems

Workflow commands integrate with other repository systems:

- **Skills System** ([Skills System](#2)): Commands activate relevant skills based on task type (e.g., `planning:epic-plan` may activate `architecture-designer`, `fullstack-guardian`)
- **Common Ground** ([Common Ground System](#4)): Available at any phase via `/common-ground` command to surface Claude's hidden assumptions about the project
- **Atlassian MCP Integration** ([Atlassian MCP Integration](#3.2)): Required setup for Jira/Confluence connectivity

The workflow system was introduced in v0.3.0 with 8 commands and expanded to 9 commands in v0.3.2 with the addition of `discovery:approve`.

**Sources:** [docs/WORKFLOW_COMMANDS.md:769-775](), [CHANGELOG.md:241-263](), [CHANGELOG.md:204-233]()

---

# Page: Workflow Lifecycle Phases

# Workflow Lifecycle Phases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This document explains the four-phase lifecycle that structures epic development from initial research through completion. Each phase consists of specialized commands that produce artifacts consumed by downstream phases, with mandatory checkpoint gates ensuring human oversight at critical decision points.

For Atlassian MCP server configuration, see [Atlassian MCP Integration](#3.2). For complete command syntax and parameters, see [Workflow Command Reference](#3.3).

---

## Overview

The workflow system implements a structured approach to epic management through four sequential phases. Each phase produces outputs that serve as inputs to subsequent phases, creating a traceable chain of documentation and decisions.

**Four-Phase Lifecycle Diagram**

```mermaid
flowchart TB
    subgraph Discovery["Phase 1: Discovery<br/>(Optional - Research Epics)"]
        D1["create-epic-discovery"]
        D2["synthesize-discovery"]
        D3["approve-synthesis"]
        D1 --> D2 --> D3
    end
    
    subgraph Planning["Phase 2: Planning<br/>(Required)"]
        P1["create-epic-plan"]
        P2["create-implementation-plan"]
        P1 --> P2
    end
    
    subgraph Execution["Phase 3: Execution<br/>(Iterative)"]
        E1["execute-ticket"]
        E2["complete-ticket"]
        E1 --> E2
        E2 -.->|"Next Ticket"| E1
    end
    
    subgraph Retrospectives["Phase 4: Retrospectives<br/>(Closeout)"]
        R1["complete-epic"]
    end
    
    Discovery -->|"Jira Tickets Created"| Planning
    Planning -->|"Implementation Plan Published"| Execution
    Execution -->|"All Tickets Complete"| Retrospectives
    
    Start["Epic Created in Jira"] --> Discovery
    Start -.->|"Skip Discovery"| Planning
```

Sources: [docs/WORKFLOW_COMMANDS.md:52-94]()

---

## Phase Characteristics

The four phases differ in purpose, execution frequency, and artifacts produced.

| Phase | Purpose | Execution | Primary Output | Confluence Location |
|-------|---------|-----------|----------------|---------------------|
| Discovery | Research unknowns, validate hypotheses | Once per research epic | Synthesis Document + Tickets | `/Epics/Discovery/{Epic_Key}/` |
| Planning | Analyze codebase, create execution plan | Once per epic | Implementation Plan + Updated Tickets | `/Epics/In Progress/{Epic_Key}/` |
| Execution | Implement individual tickets | N times (per ticket) | Code Changes + Status Updates | N/A (updates existing plan) |
| Retrospectives | Generate completion report, close epic | Once per epic | Completion Report | `/Epics/Complete/Sprint [N]/{Epic_Key}/` |

Sources: [docs/WORKFLOW_COMMANDS.md:96-108]()

---

## Phase 1: Discovery Phase

The discovery phase runs when an epic has significant unknowns requiring research, customer interviews, or technical spikes. This phase is **optional** — epics with clear requirements can proceed directly to planning.

### Discovery Commands

**Command Structure**

```mermaid
flowchart LR
    Input1["Epic Key<br/>PROJ-123"] --> Cmd1["create-epic-discovery"]
    Cmd1 --> Output1["Discovery Document<br/>/Epics/Discovery/PROJ-123/"]
    
    Input2["Research Findings<br/>User Interviews, Spikes"] --> Output1
    
    Output1 --> Input3["Source URLs"]
    Input3 --> Cmd2["synthesize-discovery"]
    Cmd2 --> Output2["Synthesis Document<br/>+ Proposed Tickets JSON"]
    
    Output2 --> Input4["Synthesis URL"]
    Input4 --> Cmd3["approve-synthesis"]
    Cmd3 --> Output3["Jira Tickets<br/>Linked to Target Epic"]
```

Sources: [docs/WORKFLOW_COMMANDS.md:115-175]()

### create-epic-discovery

**Command:** `/project:discovery:create-epic-discovery <epic-key>`

**Process Flow:**
1. Fetches epic metadata and linked tickets via Jira REST API
2. Extracts explicit questions from ticket descriptions
3. Identifies implicit questions from requirements gaps
4. Categorizes questions by theme (Customer, Technical, Business, Scope)
5. Generates hypothesis map with validation methods
6. Publishes structured discovery document to Confluence

**Output Sections:**
- Discovery Overview
- Hypothesis Map (with validation criteria)
- Research Questions Matrix (by category)
- Dependencies and Blockers
- Research Plan (activities, owners, timeline)
- Decision Framework
- Risk Register
- Target Implementation Epics (where tickets will be created)
- Linked Tickets

**Checkpoint Gate:** User confirms epic information and approves Confluence publication before document is created.

Sources: [docs/WORKFLOW_COMMANDS.md:177-203]()

### synthesize-discovery

**Command:** `/project:discovery:synthesize-discovery <source-url> [source-url...] [--target=<epic-key>]`

**Arguments:**
- `<source-url>` — One or more Confluence document URLs (discovery docs, research findings, spike reports)
- `--target=<epic-key>` — Optional target epic for ticket creation (auto-detected from source documents if omitted)

**Process Flow:**
1. Fetches all source documents via Confluence REST API
2. Cross-analyzes findings to identify patterns and contradictions
3. Validates or invalidates hypotheses from discovery document
4. Generates feature recommendations organized by target epic
5. Identifies **blocking decisions** that must be resolved before ticket creation
6. Creates proposed tickets (stored as JSON, not yet in Jira)
7. Publishes synthesis document with machine-readable ticket data

**Output Sections:**
- Synthesis Overview
- Executive Summary
- Consolidated Findings
  - Validated Hypotheses
  - Invalidated Hypotheses
  - Answered Questions
- Remaining Unknowns
- Recommendations by Epic
- **Blocking Decisions** (decisions preventing ticket finalization)
- Decision Log
- Source Cross-Reference
- **Proposed Tickets Data** (JSON consumed by `approve-synthesis`)

**Checkpoint Gate:** User reviews synthesis document and approves publication before it is created.

Sources: [docs/WORKFLOW_COMMANDS.md:205-240]()

### approve-synthesis

**Command:** `/project:discovery:approve-synthesis <synthesis-url>`

**Arguments:**
- `<synthesis-url>` — URL of synthesis document from `synthesize-discovery`

**Process Flow:**
1. Fetches synthesis document and extracts proposed tickets JSON
2. Checks for unresolved blocking decisions
3. **Blocks execution** until all decisions are resolved (user selects option A, B, C, etc.)
4. Presents proposed tickets for user modification
5. Allows add/remove/modify operations on ticket list
6. Creates approved tickets in Jira via Jira REST API
7. Updates synthesis document status to "Approved" with ticket links

**Blocking Decisions:**

Decisions identified during synthesis as affecting ticket scope must be resolved before ticket creation proceeds. Each decision presents multiple resolution options. User selections are recorded in the synthesis document for traceability.

**Ticket Operations:**
- **Add** — Create new tickets not in original proposal
- **Remove** — Exclude tickets from Jira creation
- **Modify** — Update title, description, story points, priority

**Checkpoint Gate:** User resolves all blocking decisions and approves final ticket list before Jira write operations.

Sources: [docs/WORKFLOW_COMMANDS.md:242-274]()

### Discovery Phase Artifacts

**Directory Structure:**

```
/Epics/Discovery/
  └── {Discovery_Epic_Key}/
      ├── Discovery Document.md
      └── Synthesis/
          └── Synthesis Document.md
```

**State Transitions:**

| From State | Trigger | To State |
|------------|---------|----------|
| Epic created in Jira | `/project:discovery:create-epic-discovery` | Discovery document published |
| Discovery document published | Manual research completed | Research findings available |
| Research findings available | `/project:discovery:synthesize-discovery` | Synthesis document with proposed tickets |
| Synthesis document published | `/project:discovery:approve-synthesis` | Jira tickets created, linked to target epic |

Sources: [docs/WORKFLOW_COMMANDS.md:113-175](), [docs/WORKFLOW_COMMANDS.md:202-203]()

---

## Phase 2: Planning Phase

The planning phase creates comprehensive documentation for implementation by analyzing the codebase and creating detailed execution plans. This phase is **required** for all epics.

### Planning Commands

**Command Structure**

```mermaid
flowchart LR
    Input1["Epic Key<br/>PROJ-456"] --> Cmd1["create-epic-plan"]
    
    CB["Codebase<br/>Parallel Agent Analysis"] --> Cmd1
    
    Cmd1 --> Output1["Overview Document<br/>/Epics/In Progress/PROJ-456/"]
    
    Output1 --> Input2["Overview Doc URL"]
    Input2 --> Cmd2["create-implementation-plan"]
    
    Cmd2 --> Output2["Implementation Plan<br/>Subpage of Overview"]
    Cmd2 --> Output3["Updated Jira Tickets<br/>Self-Contained Details"]
```

Sources: [docs/WORKFLOW_COMMANDS.md:280-324]()

### create-epic-plan

**Command:** `/project:planning:create-epic-plan <epic-key>`

**Purpose:** Creates comprehensive planning document (Overview Document) through codebase analysis and risk assessment.

**Process Flow:**
1. Fetches epic and all linked tickets from Jira
2. Launches parallel agents to explore codebase:
   - Affected modules discovery agent
   - API patterns analysis agent
   - Component patterns analysis agent
   - Test patterns discovery agent
   - Reference implementations search agent
3. Aggregates findings from parallel agents
4. Documents unknowns and technical decisions
5. Creates risk assessment for each change (7-dimension scoring)
6. Generates Overview Document
7. Publishes to Confluence

**Codebase Analysis Agents:**

Each parallel agent has a specific analysis focus and outputs structured findings:

| Agent | Analysis Focus | Output |
|-------|---------------|--------|
| Affected Modules | Files requiring changes | Module list with change reasons |
| API Patterns | Existing API conventions | Endpoint patterns, auth patterns, response formats |
| Component Patterns | UI component structure | Component naming, props patterns, state management |
| Test Patterns | Testing conventions | Test file locations, mocking patterns, assertion styles |
| Reference Implementations | Similar features | Analogous code for pattern replication |

**Risk Assessment Matrix:**

Each change is scored across 7 dimensions with 1-3 point scale:

| Dimension | Low (1) | Medium (2) | High (3) |
|-----------|---------|------------|----------|
| Scope | ≤3 files | 4-10 files | >10 files |
| Dependencies | All exist | Some foundation needed | Significant groundwork |
| Blocking Factor | Independent | Soft dependency | Hard blocker |
| Stability | Existing patterns | Some unknowns | Novel approach |
| UX Impact | Backend only | Secondary flows | Core journey |
| Testing Complexity | Simple assertions | New mocks needed | Complex E2E |
| Reversibility | Easy rollback | Moderate effort | One-way door |

**Risk Score Interpretation:**
- **7-11:** Low risk — Standard implementation
- **12-16:** Medium risk — Extra review, incremental delivery recommended
- **17-21:** High risk — Spike/POC required first, architectural review mandatory

**Output Sections:**
- Epic Overview (Purpose, User Value, Scope)
- Goals and Success Metrics
- Requirements Summary
- Technical Change Overview (with risk scores per change)
- Impact Analysis
- Testing Strategy
- User Behavior Testing (E2E scenarios)
- Implementation Notes
- Acceptance Criteria
- Open Questions and Risks
- Codebase Analysis (patterns, references, test locations)
- Linked Tickets

**Checkpoint Gate:** User confirms epic information, reviews codebase analysis findings, and approves Confluence publication.

Sources: [docs/WORKFLOW_COMMANDS.md:326-375]()

### create-implementation-plan

**Command:** `/project:planning:create-implementation-plan <overview-doc-url>`

**Arguments:**
- `<overview-doc-url>` — URL of Overview Document from `create-epic-plan`

**Purpose:** Generates detailed implementation plan with parallel execution waves and updates all tickets with self-contained implementation details.

**Process Flow:**
1. Reads Overview Document for context via Confluence REST API
2. Fetches all Jira tickets from epic
3. Analyzes and refines tickets:
   - Creates new tickets for identified gaps
   - Splits tickets >8 story points
   - Adds story points based on risk scores
   - Links dependencies
4. Performs topological sort of tickets by dependencies
5. Generates parallel execution waves (tickets with no dependencies on same wave)
6. Updates each ticket with full implementation details via Jira REST API
7. Publishes Implementation Plan as subpage of Overview Document

**Implementation Plan Sections:**
- Summary (ticket count, waves, dependency count)
- Completion Status (tracking table, updated by `complete-ticket`)
- Execution Order (topologically sorted list)
- Parallel Execution Strategy (tickets organized by wave)
- Agent Recommendations (suggested agent types per ticket)
- Document Links

**Ticket Update Template:**

Each ticket is updated to be completely self-contained:

```markdown
## Links
- Overview Document: [URL]
- Implementation Plan: [URL]

## Summary
[Brief description of change]

## Implementation Steps
1. [Step with code snippet]
2. [Step with code snippet]
...

## Files to Modify
| File Path | Changes Required |
|-----------|------------------|
| ... | ... |

## Complete Test Code
[Full test implementation, copy-paste ready]

## Acceptance Criteria
- [ ] Criterion 1
- [ ] Criterion 2
```

**Parallel Execution Waves:**

Tickets are grouped into waves based on dependency graph:

```
Wave 1: [PROJ-501, PROJ-502, PROJ-503]  (no dependencies)
Wave 2: [PROJ-504, PROJ-505]            (depends on Wave 1)
Wave 3: [PROJ-506]                      (depends on Wave 2)
```

**Checkpoint Gates:**
1. User reviews ticket analysis and refinements before Jira writes
2. User approves generated implementation plan before publication
3. User confirms ticket update operations before bulk Jira writes

Sources: [docs/WORKFLOW_COMMANDS.md:377-416]()

### Planning Phase Artifacts

**Directory Structure:**

```
/Epics/In Progress/
  └── {Epic_Key}/
      ├── Overview Document.md
      └── Implementation Plan.md (subpage)
```

**State Transitions:**

| From State | Trigger | To State |
|------------|---------|----------|
| Tickets created in Jira | `/project:planning:create-epic-plan` | Overview Document published |
| Overview Document published | `/project:planning:create-implementation-plan` | Implementation Plan published, tickets updated with details |
| Implementation Plan published | Ready for execution | Execution phase begins |

Sources: [docs/WORKFLOW_COMMANDS.md:276-324](), [docs/WORKFLOW_COMMANDS.md:374-416]()

---

## Phase 3: Execution Phase

The execution phase implements individual tickets following their self-contained implementation details. This phase is **iterative** — commands are run repeatedly until all tickets are complete.

### Execution Commands

**Command Structure**

```mermaid
flowchart TB
    Input1["Ticket Key<br/>PROJ-501"] --> Cmd1["execute-ticket"]
    
    Plan["Implementation Plan<br/>Wave Context"] --> Cmd1
    
    Cmd1 --> Check{"Parallel<br/>Execution?"}
    
    Check -->|"Yes"| Spawn["Spawn Specialized Agents<br/>frontend-developer,<br/>backend-developer"]
    Check -->|"No"| Impl["Sequential Implementation"]
    
    Spawn --> Impl
    
    Impl --> Output1["Code Changes<br/>+ Tests<br/>+ Completion Summary"]
    
    Output1 --> Cmd2["complete-ticket"]
    
    Cmd2 --> Update1["Jira Status → In Review"]
    Cmd2 --> Update2["Update Implementation Plan<br/>Completion Status"]
    
    Update2 --> Next{"More<br/>Tickets?"}
    Next -->|"Yes"| Input1
    Next -->|"No"| Done["All Tickets Complete"]
```

Sources: [docs/WORKFLOW_COMMANDS.md:422-466]()

### execute-ticket

**Command:** `/project:execution:execute-ticket <ticket-key>`

**Arguments:**
- `<ticket-key>` — Jira ticket identifier (e.g., `PROJ-501`)

**Process Flow:**
1. Fetches ticket from Jira via REST API
2. Verifies ticket has implementation details (stops if missing)
3. Reads Implementation Plan for wave/dependency context
4. Checks if ticket is in a parallel execution wave
5. Offers to spawn specialized agents for parallel work if applicable
6. Transitions Jira status to "In Progress"
7. Executes implementation steps from ticket description
8. Writes required tests following test patterns from Overview Document
9. Verifies acceptance criteria are met
10. Presents completion summary with suggested commit message

**Parallel Execution:**

When Implementation Plan defines parallel waves:
- Identifies current wave (first wave with incomplete tickets)
- Offers to spawn specialized agents for simultaneous execution
- Coordinates completion before advancing to next wave

**Agent Types for Parallel Work:**

| Agent Type | Workload Focus | Skills Activated |
|------------|---------------|------------------|
| `frontend-developer` | UI/component work | React Expert, Vue Expert, Angular Architect |
| `backend-developer` | API/backend services | NestJS Expert, Django Expert, FastAPI Expert |
| `database-optimizer` | Database changes | PostgreSQL Pro, MySQL Pro, Database Optimizer |
| `fullstack-developer` | Full-stack features | Fullstack Guardian, multiple framework skills |
| `test-automator` | Test coverage | Test Master, Playwright Expert |

**Deviation Handling:**

If implementation plan must be deviated from (e.g., discovered dependencies, unforeseen complexity):
1. Execution stops immediately
2. Deviation is presented to user with rationale
3. Options presented: proceed with deviation, modify approach, pause for re-planning
4. User approval required before continuing
5. Approved deviations are documented in completion summary

**Output:**
- Ticket Completion Summary
- Suggested Commit Message
- Changes Made (file-by-file list)
- Files Modified/Created
- Tests Added (with coverage details)
- Deviations from Plan (if any)
- Follow-up Tickets Created (if issues discovered)

**Checkpoint Gate:** User reviews completion summary and approves before proceeding to `complete-ticket`.

Sources: [docs/WORKFLOW_COMMANDS.md:468-514]()

### complete-ticket

**Command:** `/project:execution:complete-ticket [ticket-key]`

**Arguments:**
- `[ticket-key]` — Optional if context available from recent `execute-ticket` invocation

**Purpose:** Transitions Jira ticket to "In Review" status and updates Implementation Plan with completion details.

**Process Flow:**
1. Identifies ticket (from argument or conversation context)
2. Extracts completion details from conversation history
3. Presents summary for confirmation
4. Transitions Jira ticket to "In Review" via REST API
5. Updates Implementation Plan sections via Confluence REST API:
   - Completion Status table
   - Execution Order table (marks ticket complete)
   - Parallel Execution wave table (marks ticket complete)
   - Appends Completion Details section
6. Confirms completion

**Plan Update Structure:**

Appended to Implementation Plan:

```markdown
## {Ticket_Key} Completion Details

**Completed:** [YYYY-MM-DD]

### Changes Made
* [Extracted from execution summary]

### Tests Added
* [Extracted from execution summary]

### Deviations
[Any deviations from plan, or "None"]

### Follow-up Tickets
[Any follow-up tickets created, or "None"]
```

**Checkpoint Gate:** User confirms completion details and approves Jira transition before write operations.

Sources: [docs/WORKFLOW_COMMANDS.md:516-557]()

### Execution Phase Artifacts

**Modified Artifacts:**

| Artifact | Location | Modifications |
|----------|----------|---------------|
| Implementation Plan | `/Epics/In Progress/{Epic_Key}/` | Completion Status tables updated, Completion Details sections appended |
| Jira Tickets | Jira | Status transitions (To Do → In Progress → In Review → Done) |

**State Transitions:**

| From State | Trigger | To State |
|------------|---------|----------|
| Ticket in "To Do" | `/project:execution:execute-ticket` | Ticket in "In Progress", code changes made |
| Ticket in "In Progress" | `/project:execution:complete-ticket` | Ticket in "In Review", plan updated |
| Ticket in "In Review" | Manual PR merge | Ticket in "Done" |
| All tickets in "Done" | All complete | Ready for Retrospectives phase |

Sources: [docs/WORKFLOW_COMMANDS.md:418-466]()

---

## Phase 4: Retrospectives Phase

The retrospectives phase generates comprehensive completion reports for knowledge capture and process improvement. This phase is **required** to formally close an epic.

### Retrospectives Command

**Command Structure**

```mermaid
flowchart LR
    Input1["Epic Key<br/>PROJ-456"] --> Check{"All Tickets<br/>Complete?"}
    
    Check -->|"No"| Stop["Stop: Complete<br/>remaining tickets first"]
    Check -->|"Yes"| Cmd1["complete-epic"]
    
    Docs["Overview Document<br/>Implementation Plan<br/>Completion Details"] --> Cmd1
    
    Cmd1 --> Output1["Completion Report<br/>12 Sections"]
    
    Output1 --> Update1["Update Overview Document<br/>Append Report"]
    Output1 --> Update2["Move Documentation<br/>/In Progress/ → /Complete/"]
    Output1 --> Update3["Close Epic in Jira"]
```

Sources: [docs/WORKFLOW_COMMANDS.md:561-590]()

### complete-epic

**Command:** `/project:retrospectives:complete-epic <epic-key>`

**Arguments:**
- `<epic-key>` — Jira epic identifier (e.g., `PROJ-456`)

**Purpose:** Generates comprehensive completion report, closes epic in Jira, and moves documentation to complete folder.

**Process Flow:**
1. Fetches epic and all linked tickets from Jira
2. Verifies all tickets are in "Done" status (stops if not)
3. Reviews implementation quality indicators:
   - All PRs merged
   - Test coverage meets targets from Overview Document
   - No open bugs linked to epic
4. Reads Overview Document and Implementation Plan from Confluence
5. Extracts completion details from Implementation Plan
6. Generates 12-section completion report
7. Updates Overview Document by appending completion report
8. Moves documentation from `/Epics/In Progress/{Epic_Key}/` to `/Epics/Complete/Sprint [N]/{Epic_Key}/`
9. Closes epic in Jira with resolution "Done"
10. Identifies reusable patterns for knowledge transfer

**Completion Report Sections:**

1. **Epic Summary** — Duration, story points completed, contributors
2. **Objectives and Outcomes** — Goals from Overview vs. actual outcomes
3. **Ticket Breakdown** — List of tickets with completion dates
4. **Technical Deliverables** — Files changed, LOC added/removed, test coverage achieved
5. **Architecture and Design Decisions** — Key decisions made during implementation
6. **Quality Metrics** — PR count, review cycles, bugs found, pre-commit hooks added
7. **Technical Debt and Follow-up** — Shortcuts taken, follow-up tickets created
8. **Testing and Quality Assurance** — Test coverage, E2E scenarios added
9. **Documentation Delivered** — API docs, README updates, migration guides
10. **Lessons Learned**
    - What Went Well
    - What Could Be Improved
    - Process Changes Recommended
11. **Risk Assessment Review** — Actual risks vs. predicted risks from planning
12. **Recommendations for Future Epics** — Patterns to replicate, anti-patterns to avoid

**Reusable Patterns Extraction:**

The command identifies patterns worth documenting for future epics:
- Novel implementation approaches that worked well
- Testing strategies that caught bugs early
- Architectural decisions that should become standards
- Tools or libraries that improved productivity

These are surfaced in the completion report for potential inclusion in team documentation.

**Checkpoint Gates:**
1. User confirms all tickets are complete before proceeding
2. User reviews completion report before Confluence update
3. User approves epic closure before Jira write operation

Sources: [docs/WORKFLOW_COMMANDS.md:591-628]()

### Retrospectives Phase Artifacts

**Directory Structure Before:**

```
/Epics/In Progress/
  └── {Epic_Key}/
      ├── Overview Document.md
      └── Implementation Plan.md
```

**Directory Structure After:**

```
/Epics/Complete/Sprint [N]/
  └── {Epic_Key}/
      ├── Overview Document.md (with appended Completion Report)
      └── Implementation Plan.md
```

**State Transitions:**

| From State | Trigger | To State |
|------------|---------|----------|
| All tickets in "Done" | `/project:retrospectives:complete-epic` | Completion Report generated |
| Completion Report generated | Confluence move operation | Documentation in `/Complete/Sprint [N]/` |
| Documentation moved | Jira epic closure | Epic status "Done" |

Sources: [docs/WORKFLOW_COMMANDS.md:620-627]()

---

## Document Flow Between Phases

Each phase produces artifacts consumed by subsequent phases, creating a complete audit trail from initial research through completion.

**Complete Artifact Flow Diagram**

```mermaid
flowchart TB
    subgraph Discovery["Discovery Phase"]
        DD["Discovery Document<br/>/Epics/Discovery/{Epic_Key}/<br/>Research Questions, Hypotheses"]
        SD["Synthesis Document<br/>/Epics/Discovery/{Epic_Key}/Synthesis/<br/>Consolidated Findings, Proposed Tickets"]
        JT1["Jira Tickets<br/>Created from approved synthesis"]
    end
    
    subgraph Planning["Planning Phase"]
        OD["Overview Document<br/>/Epics/In Progress/{Epic_Key}/<br/>Codebase Analysis, Risk Assessment"]
        IP["Implementation Plan<br/>/Epics/In Progress/{Epic_Key}/Implementation Plan/<br/>Execution Order, Parallel Waves"]
        JT2["Jira Tickets Updated<br/>Self-contained implementation details"]
    end
    
    subgraph Execution["Execution Phase"]
        CC["Code Changes<br/>Implementation per ticket"]
        IPU["Implementation Plan Updated<br/>Completion Status, Details per ticket"]
        JTS["Jira Status Transitions<br/>To Do → In Progress → In Review → Done"]
    end
    
    subgraph Retrospectives["Retrospectives Phase"]
        CR["Completion Report<br/>12-section analysis"]
        ODU["Overview Document Updated<br/>Appended Completion Report"]
        JTE["Epic Closed<br/>Status: Done"]
        DOCS["Documentation Moved<br/>/Complete/Sprint [N]/{Epic_Key}/"]
    end
    
    DD --> SD
    SD --> JT1
    JT1 --> OD
    OD --> IP
    IP --> JT2
    JT2 --> CC
    CC --> IPU
    IPU --> JTS
    JTS --> CR
    CR --> ODU
    ODU --> JTE
    JTE --> DOCS
```

Sources: [docs/WORKFLOW_COMMANDS.md:96-108]()

### Artifact Dependencies

| Artifact | Producer Command | Consumer Command | Content |
|----------|------------------|------------------|---------|
| Discovery Document | `create-epic-discovery` | `synthesize-discovery` | Research questions, hypotheses |
| Synthesis Document | `synthesize-discovery` | `approve-synthesis` | Consolidated findings, proposed tickets JSON |
| Jira Tickets | `approve-synthesis` | `create-epic-plan` | Linked to epic, requirements |
| Overview Document | `create-epic-plan` | `create-implementation-plan` | Codebase analysis, risk scores |
| Implementation Plan | `create-implementation-plan` | `execute-ticket` | Execution order, wave definitions |
| Updated Tickets | `create-implementation-plan` | `execute-ticket` | Self-contained implementation steps |
| Completion Details | `complete-ticket` | `complete-epic` | Per-ticket outcomes |
| Completion Report | `complete-epic` | None (final artifact) | 12-section retrospective |

Sources: [docs/WORKFLOW_COMMANDS.md:96-108]()

---

## Checkpoint System

Every workflow command includes mandatory user approval gates to ensure human oversight at critical decision points. Checkpoints prevent unintended changes to Jira or Confluence and maintain an audit trail of decisions.

### Checkpoint Types

**1. Confirmation Checkpoints**

Verify information before proceeding:

```
Please confirm before I proceed:

Epic Key: PROJ-123
Epic Title: User Authentication System
Linked Tickets: 8 tickets found
Publish Location: /Epics/In Progress/PROJ-123/

Is this correct? (Yes / No / Correct)
```

**2. Approval Checkpoints**

Require explicit approval before making changes:

```
Ready to publish this planning document to Confluence? (Yes / No / Modify)
```

**3. Decision Checkpoints**

Present options when issues are encountered:

```
Epic PROJ-123 has incomplete tickets:

In Progress:
- PROJ-124: User login form - Status: In Progress

Options:
A) Complete remaining tickets first
B) Move incomplete tickets to backlog and close epic
C) Extend epic deadline and keep open

What would you like to do? [A/B/C]
```

Sources: [docs/WORKFLOW_COMMANDS.md:696-743]()

### Checkpoints by Command

| Command | Checkpoint Type | Checkpoint Purpose |
|---------|----------------|-------------------|
| `create-epic-discovery` | Confirmation | Epic metadata verification |
| | Approval | Document publication approval |
| `synthesize-discovery` | Confirmation | Source URLs verification |
| | Approval | Synthesis publication approval |
| `approve-synthesis` | Decision | Blocking decision resolution (mandatory) |
| | Approval | Ticket modifications approval |
| | Approval | Jira ticket creation approval |
| `create-epic-plan` | Confirmation | Epic metadata verification |
| | Approval | Codebase analysis review |
| | Approval | Document publication approval |
| `create-implementation-plan` | Confirmation | Overview Document URL verification |
| | Approval | Ticket refinement approval |
| | Approval | Plan publication approval |
| | Approval | Bulk ticket update approval |
| `execute-ticket` | Confirmation | Ticket selection confirmation |
| | Decision | Deviation approval (if needed) |
| | Approval | Completion review approval |
| `complete-ticket` | Approval | Finalization confirmation |
| `complete-epic` | Decision | Completion readiness check |
| | Approval | Completion report review |
| | Approval | Documentation move approval |
| | Approval | Epic closure approval |

Sources: [docs/WORKFLOW_COMMANDS.md:745-755]()

### Checkpoint Response Actions

| User Response | Effect |
|---------------|--------|
| **Yes** | Proceed with proposed action |
| **No** | Stop execution, ask what changes are needed |
| **Modify** | User provides feedback, command regenerates and re-confirms |
| **Correct** | User provides corrections, command updates and re-confirms |
| **A/B/C** (decision) | Select option, command proceeds with selected path |

**Critical Rule:** Commands must never modify Jira or Confluence without explicit user approval at the appropriate checkpoint. All write operations are gated behind approvals.

Sources: [docs/WORKFLOW_COMMANDS.md:757-766]()

---

## Phase Dependencies and State Transitions

Phases have strict sequencing requirements based on artifact dependencies.

**Phase Dependency Graph**

```mermaid
flowchart LR
    Start["Epic Created<br/>in Jira"] --> DiscQ{"Research<br/>Required?"}
    
    DiscQ -->|"Yes"| Disc["Discovery Phase"]
    DiscQ -->|"No"| Plan["Planning Phase"]
    
    Disc --> Plan
    
    Plan --> PlanComplete{"Implementation<br/>Plan Complete?"}
    
    PlanComplete -->|"Yes"| Exec["Execution Phase"]
    PlanComplete -->|"No"| Plan
    
    Exec --> ExecComplete{"All Tickets<br/>Complete?"}
    
    ExecComplete -->|"No"| Exec
    ExecComplete -->|"Yes"| Retro["Retrospectives Phase"]
    
    Retro --> End["Epic Closed"]
```

Sources: [docs/WORKFLOW_COMMANDS.md:780-795]()

### Workflow Variations

**Standard Implementation Flow (No Discovery):**

```
create-epic-plan 
  → create-implementation-plan 
    → [execute-ticket + complete-ticket] × N 
      → complete-epic
```

Phases: Planning → Execution → Retrospectives

**Discovery-First Flow (Research Required):**

```
create-epic-discovery 
  → [manual research] 
    → synthesize-discovery 
      → approve-synthesis 
        → create-epic-plan 
          → create-implementation-plan 
            → [execute-ticket + complete-ticket] × N 
              → complete-epic
```

Phases: Discovery → Planning → Execution → Retrospectives

Sources: [docs/WORKFLOW_COMMANDS.md:780-795]()

### Required Preconditions

Each phase requires specific preconditions to be met:

| Phase | Precondition | Validated By |
|-------|-------------|--------------|
| Discovery | Epic exists in Jira | `create-epic-discovery` |
| Planning | Tickets exist (from Discovery or manual creation) | `create-epic-plan` |
| Execution | Implementation Plan published, tickets have details | `execute-ticket` |
| Retrospectives | All tickets in "Done" status | `complete-epic` |

Commands verify preconditions before proceeding and stop with clear error messages if preconditions are not met.

Sources: [docs/WORKFLOW_COMMANDS.md:591-600]()

---

## Command Location in Codebase

Workflow commands are organized in a hierarchical structure under the `commands/` directory:

**Directory Structure:**

```
commands/
  └── project/
      ├── discovery/
      │   ├── create-epic-discovery.md
      │   ├── synthesize-discovery.md
      │   └── approve-synthesis.md
      ├── planning/
      │   ├── create-epic-plan.md
      │   └── create-implementation-plan.md
      ├── execution/
      │   ├── execute-ticket.md
      │   └── complete-ticket.md
      └── retrospectives/
          └── complete-epic.md
```

Each `.md` file defines the command with:
- Command syntax and arguments
- Detailed process description
- Expected inputs and outputs
- Checkpoint gates
- Error handling

Sources: [CHANGELOG.md:239-250]()

---

# Page: Atlassian MCP Integration

# Atlassian MCP Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This document provides configuration instructions for the Atlassian Model Context Protocol (MCP) server, which enables Claude to interact with Jira and Confluence. The MCP server runs as a Docker container and provides authenticated access to Atlassian's REST APIs.

**Scope**: This page covers MCP server setup, authentication configuration, and verification. For information about the workflow commands that use this integration, see [Workflow Lifecycle Phases](#3.1) and [Workflow Command Reference](#3.3).

---

## Architecture Overview

The Atlassian MCP server acts as a bridge between Claude Code and Atlassian services, translating Claude's tool calls into authenticated API requests.

```mermaid
graph TB
    subgraph "Local Environment"
        CC["Claude Code CLI"]
        MCPJSON[".mcp.json<br/>Server Configuration"]
        ENVFILE[".env.local<br/>Credentials"]
    end
    
    subgraph "MCP Server Container"
        DOCKER["ghcr.io/sooperset/<br/>mcp-atlassian:latest"]
        AUTH["Authentication Layer"]
        JIRAAPI["Jira REST Client"]
        CONFAPI["Confluence REST Client"]
    end
    
    subgraph "Atlassian Services"
        JIRA["Jira<br/>Issues & Epics"]
        CONF["Confluence<br/>Documentation"]
    end
    
    CC -->|"Reads"| MCPJSON
    MCPJSON -->|"docker run --env-file"| ENVFILE
    MCPJSON -->|"Spawns"| DOCKER
    ENVFILE -->|"Environment Variables"| DOCKER
    DOCKER --> AUTH
    
    AUTH --> JIRAAPI
    AUTH --> CONFAPI
    
    JIRAAPI -->|"JIRA_URL<br/>JIRA_USERNAME<br/>JIRA_API_TOKEN"| JIRA
    CONFAPI -->|"CONFLUENCE_URL<br/>CONFLUENCE_USERNAME<br/>CONFLUENCE_API_TOKEN"| CONF
    
    JIRA -->|"JSON Response"| JIRAAPI
    CONF -->|"JSON Response"| CONFAPI
```

**Architecture Flow**:
1. Claude Code reads [.mcp.json:163-178]() to discover available MCP servers
2. When workflow commands require Atlassian access, Claude spawns the container using `docker run --env-file .env.local`
3. Container reads credentials from environment variables
4. MCP server authenticates to Jira/Confluence REST APIs
5. Claude's tool calls (e.g., "fetch epic CC-123") are translated to API requests
6. Responses flow back to Claude for processing

Sources: [docs/ATLASSIAN_MCP_SETUP.md:1-178](), [docs/WORKFLOW_COMMANDS.md:646-670]()

---

## Prerequisites

Before configuring the MCP server, ensure the following requirements are met:

| Requirement | Verification Command | Purpose |
|-------------|---------------------|---------|
| Docker installed | `docker --version` | MCP server runs as container |
| Docker daemon running | `docker ps` | Container must be able to start |
| GitHub Container Registry access | `docker pull ghcr.io/sooperset/mcp-atlassian:latest` | Image hosting location |
| Atlassian account access | N/A | Cloud or Server/Data Center credentials |

**Atlassian Access Requirements**:
- **Cloud**: User account with access to target Jira projects and Confluence spaces
- **Server/Data Center**: Account with Personal Access Token generation permissions

Sources: [docs/ATLASSIAN_MCP_SETUP.md:19-33]()

---

## Authentication Configuration

The MCP server supports two authentication methods based on your Atlassian deployment type.

### Atlassian Cloud Authentication

Atlassian Cloud uses API tokens for authentication. The same token works for both Jira and Confluence if they share the same instance URL.

**Step 1: Generate API Token**

Navigate to [https://id.atlassian.com/manage-profile/security/api-tokens](https://id.atlassian.com/manage-profile/security/api-tokens) and create a new token with a descriptive label (e.g., "Claude MCP Integration").

**Step 2: Configure `.env.local`**

Create [.env.local]() in your project root with the following structure:

```bash
# Confluence Cloud Configuration
CONFLUENCE_URL=https://yourcompany.atlassian.net/wiki
CONFLUENCE_USERNAME=your.email@company.com
CONFLUENCE_API_TOKEN=your-api-token-here

# Jira Cloud Configuration
JIRA_URL=https://yourcompany.atlassian.net
JIRA_USERNAME=your.email@company.com
JIRA_API_TOKEN=your-api-token-here

# Optional: Limit to specific spaces/projects
# CONFLUENCE_SPACES_FILTER=DOCS,WIKI,ENG
# JIRA_PROJECTS_FILTER=PROJ,DEV,OPS

# Optional: Enable read-only mode (disables all write operations)
# READ_ONLY_MODE=true
```

**Important**: Use your email address for `CONFLUENCE_USERNAME` and `JIRA_USERNAME`, not your Atlassian username.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:38-122]()

---

### Atlassian Server/Data Center Authentication

Self-hosted Atlassian products use Personal Access Tokens (PATs) instead of API tokens.

**Step 1: Generate Personal Access Tokens**

- **Jira**: Navigate to profile → Personal Access Tokens → Create token
- **Confluence**: Navigate to settings → Personal Access Tokens → Create token

**Step 2: Configure `.env.local`**

```bash
# Confluence Server Configuration
CONFLUENCE_URL=https://confluence.yourcompany.com
CONFLUENCE_PERSONAL_TOKEN=your-personal-access-token
CONFLUENCE_SSL_VERIFY=true  # Set to "false" for self-signed certificates

# Jira Server Configuration
JIRA_URL=https://jira.yourcompany.com
JIRA_PERSONAL_TOKEN=your-personal-access-token
JIRA_SSL_VERIFY=true  # Set to "false" for self-signed certificates

# Optional: Limit to specific spaces/projects
# CONFLUENCE_SPACES_FILTER=DOCS,WIKI
# JIRA_PROJECTS_FILTER=PROJ,DEV

# Optional: Enable read-only mode
# READ_ONLY_MODE=true
```

**SSL Verification**: For internal servers with self-signed certificates, set `CONFLUENCE_SSL_VERIFY=false` and `JIRA_SSL_VERIFY=false` to bypass certificate validation.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:66-143]()

---

## MCP Server Configuration

The `.mcp.json` file defines which MCP servers Claude Code should load and how to launch them.

### Basic Configuration

Create or update [.mcp.json]() in your project root:

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--env-file",
        ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    }
  }
}
```

**Configuration Structure**:

| Field | Value | Purpose |
|-------|-------|---------|
| `mcpServers.atlassian` | Object | Server identifier (can be any name) |
| `command` | `"docker"` | Executable to run |
| `args[0-2]` | `["run", "-i", "--rm"]` | Docker flags: interactive, remove on exit |
| `args[3-4]` | `["--env-file", ".env.local"]` | Pass environment file to container |
| `args[5]` | `"ghcr.io/sooperset/mcp-atlassian:latest"` | Container image |

Sources: [docs/ATLASSIAN_MCP_SETUP.md:156-178]()

---

### Multi-Server Configuration

The `.mcp.json` file can define multiple MCP servers. This allows Claude to access different systems simultaneously.

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--env-file",
        ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    },
    "filesystem": {
      "command": "npx",
      "args": [
        "-y",
        "@modelcontextprotocol/server-filesystem",
        "/path/to/allowed/dir"
      ]
    }
  }
}
```

Each key under `mcpServers` is a separate server instance that Claude can invoke.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:214-234]()

---

## Environment Variable Reference

The MCP server reads credentials and configuration from environment variables passed via `--env-file`.

### Confluence Variables

| Variable | Required | Used By | Description |
|----------|----------|---------|-------------|
| `CONFLUENCE_URL` | Yes | Both | Confluence instance URL (include `/wiki` for Cloud) |
| `CONFLUENCE_USERNAME` | Cloud only | Cloud | Email address for authentication |
| `CONFLUENCE_API_TOKEN` | Cloud only | Cloud | API token from Atlassian |
| `CONFLUENCE_PERSONAL_TOKEN` | Server only | Server/DC | Personal access token |
| `CONFLUENCE_SSL_VERIFY` | No | Server/DC | `"false"` to disable SSL verification |
| `CONFLUENCE_SPACES_FILTER` | No | Both | Comma-separated space keys (e.g., `"DOCS,ENG"`) |

### Jira Variables

| Variable | Required | Used By | Description |
|----------|----------|---------|-------------|
| `JIRA_URL` | Yes | Both | Jira instance URL |
| `JIRA_USERNAME` | Cloud only | Cloud | Email address for authentication |
| `JIRA_API_TOKEN` | Cloud only | Cloud | API token from Atlassian |
| `JIRA_PERSONAL_TOKEN` | Server only | Server/DC | Personal access token |
| `JIRA_SSL_VERIFY` | No | Server/DC | `"false"` to disable SSL verification |
| `JIRA_PROJECTS_FILTER` | No | Both | Comma-separated project keys (e.g., `"PROJ,DEV"`) |

### Global Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `READ_ONLY_MODE` | No | Set to `"true"` to disable all write operations |

Sources: [docs/ATLASSIAN_MCP_SETUP.md:421-450]()

---

## Verification Process

After configuration, verify the MCP server can authenticate and access Atlassian services.

```mermaid
graph LR
    subgraph "Verification Steps"
        PULL["docker pull<br/>mcp-atlassian:latest"]
        TEST["docker run --env-file .env.local<br/>mcp-atlassian:latest --help"]
        START["Start Claude Code CLI"]
        QUERY["Ask Claude to list<br/>Jira projects"]
    end
    
    subgraph "Expected Results"
        IMAGE["Image downloaded"]
        HELP["Help text displayed<br/>(container starts)"]
        TOOLS["MCP tools recognized"]
        PROJECTS["Project list returned"]
    end
    
    PULL --> IMAGE
    IMAGE --> TEST
    TEST --> HELP
    HELP --> START
    START --> TOOLS
    TOOLS --> QUERY
    QUERY --> PROJECTS
```

### Step 1: Pull Docker Image

Pre-download the image to verify Docker can access GitHub Container Registry:

```bash
docker pull ghcr.io/sooperset/mcp-atlassian:latest
```

**Expected Output**: Image layers download successfully. Verify with:

```bash
docker images | grep mcp-atlassian
```

### Step 2: Test Container Startup

Verify the container can start and read environment variables:

```bash
docker run --rm --env-file .env.local ghcr.io/sooperset/mcp-atlassian:latest --help
```

**Expected Output**: MCP server help text. This confirms:
- Docker can execute the container
- Environment file is readable
- Container image is valid

### Step 3: Verify with Claude Code

Start Claude Code and test Atlassian connectivity:

```bash
claude
```

**Test Queries**:
- "List the Jira projects I have access to"
- "Show me recent pages in Confluence"
- "What issues are in project [YOUR_PROJECT_KEY]?"

**Expected Behavior**: Claude invokes MCP tools and returns results from Jira/Confluence.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:238-287]()

---

## Troubleshooting

### Common Authentication Issues

| Error | Cause | Solution |
|-------|-------|----------|
| "401 Unauthorized" | Invalid API token | Regenerate token at [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens) |
| "401 Unauthorized" | Wrong username format | Use email address, not Atlassian username |
| "401 Unauthorized" | Expired token | Server/DC tokens may expire; create new token |
| "SSL certificate verify failed" | Self-signed certificate | Set `CONFLUENCE_SSL_VERIFY=false` and `JIRA_SSL_VERIFY=false` |
| "Permission denied" | Insufficient permissions | Verify account has access to target projects/spaces |
| "Permission denied" | Read-only mode enabled | Check if `READ_ONLY_MODE=true` is set |

### Connection Issues

| Error | Cause | Solution |
|-------|-------|----------|
| "Connection refused" | Docker networking | Ensure Docker can reach external URLs |
| "Cannot reach host" | VPN required | Connect to VPN for internal Atlassian servers |
| "Cannot reach host" | Wrong URL | Verify URL is accessible in browser |

### Configuration Issues

| Error | Cause | Solution |
|-------|-------|----------|
| "Environment file not found" | Wrong path in `.mcp.json` | Use absolute path or verify relative path from Claude Code working directory |
| "Image not found" | Not pulled | Run `docker pull ghcr.io/sooperset/mcp-atlassian:latest` |

### Debug Mode

Run the container interactively to see detailed logs:

```bash
docker run -it --rm --env-file .env.local ghcr.io/sooperset/mcp-atlassian:latest
```

This displays MCP server logs including authentication attempts and API calls.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:290-369]()

---

## Security Considerations

### Credential Protection

**Best Practices**:
1. Ensure [.env.local]() is in [.gitignore]() to prevent accidental commits
2. Use separate environment files for production and development (e.g., `.env.prod`, `.env.dev`)
3. Rotate API tokens regularly (set calendar reminders)
4. Grant Atlassian accounts minimal required permissions

**Verification**:
```bash
# Check if .env.local is ignored
grep -q "\.env\.local" .gitignore || echo ".env.local" >> .gitignore

# List environment variables (redacted)
grep -E "^[A-Z_]+" .env.local | sed 's/=.*/=***/'
```

### Access Restrictions

**Read-Only Mode**: For safer exploration or demo environments, disable all write operations:

```bash
READ_ONLY_MODE=true
```

This prevents ticket creation, status transitions, and Confluence page updates.

**Space and Project Filtering**: Limit Claude's access to specific areas:

```bash
# Only access these Confluence spaces
CONFLUENCE_SPACES_FILTER=DOCS,PUBLIC

# Only access these Jira projects
JIRA_PROJECTS_FILTER=SUPPORT,DOCS
```

### Audit Trail

All operations performed through the MCP server are:
- Logged in Atlassian's audit logs under your account
- Subject to your organization's compliance policies
- Traceable to specific API calls

**Token Revocation**: If a token is compromised:
1. Navigate to [Atlassian API Token Management](https://id.atlassian.com/manage-profile/security/api-tokens)
2. Revoke the compromised token
3. Create a new token
4. Update [.env.local]()

Sources: [docs/ATLASSIAN_MCP_SETUP.md:372-418]()

---

## Workflow Integration

The workflow commands use the MCP server for Jira and Confluence operations. The following commands require MCP access:

| Phase | Commands | MCP Operations |
|-------|----------|----------------|
| Discovery | `discovery:create`, `discovery:synthesize`, `discovery:approve` | Read epic/tickets, create tickets, publish Confluence docs |
| Planning | `planning:epic-plan`, `planning:impl-plan` | Read epic/tickets, update tickets, publish Confluence docs |
| Execution | `execution:execute-ticket`, `execution:complete-ticket` | Read tickets, transition status, update implementation plan |
| Retrospectives | `retrospectives:complete-epic` | Read epic/tickets, close epic, move Confluence docs |

**Authentication Flow**:
1. Workflow command is invoked (e.g., `/project:planning:create-epic-plan CC-123`)
2. Claude determines it needs to fetch Jira epic CC-123
3. Claude invokes MCP tool: `get_jira_issue("CC-123")`
4. MCP server authenticates using credentials from [.env.local]()
5. MCP server calls Jira REST API: `GET /rest/api/3/issue/CC-123`
6. Response is returned to Claude for processing

Sources: [docs/WORKFLOW_COMMANDS.md:646-690]()

---

## Quick Start Checklist

- [ ] Docker installed and running (`docker --version`)
- [ ] API token created at [Atlassian API Tokens](https://id.atlassian.com/manage-profile/security/api-tokens)
- [ ] [.env.local]() created with `CONFLUENCE_URL`, `CONFLUENCE_USERNAME`, `CONFLUENCE_API_TOKEN`, `JIRA_URL`, `JIRA_USERNAME`, `JIRA_API_TOKEN`
- [ ] [.env.local]() added to [.gitignore]()
- [ ] [.mcp.json]() created with `mcpServers.atlassian` configuration
- [ ] Docker image pulled: `docker pull ghcr.io/sooperset/mcp-atlassian:latest`
- [ ] Connection tested: Start `claude` and ask "List the Jira projects I have access to"

Sources: [docs/ATLASSIAN_MCP_SETUP.md:453-462]()

---

# Page: Workflow Command Reference

# Workflow Command Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This page provides complete syntax and parameter documentation for all 9 workflow commands. For conceptual information about lifecycle phases and how commands fit together, see [Workflow Lifecycle Phases](#3.1). For Atlassian MCP server setup, see [Atlassian MCP Integration](#3.2).

## Command Syntax Overview

All workflow commands follow a namespace pattern with phase-based organization:

```
/project:<phase>:<action> <required-args> [optional-args]
```

Commands are defined in `commands/project/` with YAML manifests in `commands/workflow-manifest.yaml`. Each command integrates with the Atlassian MCP server (configured in `.mcp.json`) to read from and write to Jira and Confluence.

**Sources:** [commands/project/](), [docs/WORKFLOW_COMMANDS.md:1-832](), [README.md:76-81]()

---

## Discovery Phase Commands

### create-epic-discovery

Creates a structured discovery document for research and customer validation epics.

**Syntax:**
```
/project:discovery:create-epic-discovery <epic-key>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `epic-key` | String | Yes | Jira epic key (e.g., `CC-123`) |

**Process Flow:**

```mermaid
flowchart LR
    Input["epic-key"] --> FetchEpic["Fetch from Jira<br/>(MCP: jira_get_issue)"]
    FetchEpic --> FetchTickets["Fetch linked tickets<br/>(JQL: Epic Link = epic-key)"]
    FetchTickets --> ExtractQuestions["Extract questions<br/>from requirements"]
    ExtractQuestions --> Categorize["Categorize by theme<br/>(Customer/Technical/Business/Scope)"]
    Categorize --> GenDoc["Generate discovery<br/>document"]
    GenDoc --> Checkpoint{"User approval<br/>checkpoint"}
    Checkpoint -->|Approved| Publish["Publish to Confluence<br/>(MCP: confluence_create_page)"]
    Publish --> Output["Discovery Document URL"]
```

**Output Document Sections:**
- Discovery Overview
- Hypothesis Map (with validation methods)
- Research Questions Matrix (categorized)
- Dependencies and Blockers
- Research Plan (activities and owners)
- Decision Framework
- Risk Register
- Target Implementation Epics
- Linked Tickets

**Publish Location:** `/Epics/Discovery/{Epic_Key}/`

**Example:**
```
/project:discovery:create-epic-discovery CC-456

→ Creates discovery document at:
  https://yourcompany.atlassian.net/wiki/spaces/DOCS/pages/123456/CC-456
```

**Environment Variables Used:**
- `JIRA_URL` - Jira instance base URL
- `CONFLUENCE_URL` - Confluence instance base URL
- `JIRA_USERNAME` / `JIRA_API_TOKEN` - Authentication

**Validation Checks:**
- Epic exists in Jira
- User has read access to epic
- User has write access to Confluence space
- Linked tickets are accessible

**Sources:** [docs/WORKFLOW_COMMANDS.md:177-203](), [docs/ATLASSIAN_MCP_SETUP.md:1-470]()

---

### synthesize-discovery

Consolidates findings from discovery documents and research into synthesis document with proposed tickets.

**Syntax:**
```
/project:discovery:synthesize-discovery <source-url> [source-url...] [--target=<epic-key>]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `source-url` | URL(s) | Yes | One or more Confluence document URLs (discovery docs, research findings, spike reports) |
| `--target` | String | No | Target epic key for generated tickets (auto-detected if not specified) |

**Process Flow:**

```mermaid
flowchart TB
    Input["source URLs +<br/>optional target epic"] --> FetchSources["Fetch source documents<br/>(MCP: confluence_get_page)"]
    FetchSources --> CrossAnalyze["Consolidate and<br/>cross-analyze findings"]
    CrossAnalyze --> ValidateHypotheses["Validate/invalidate<br/>hypotheses"]
    ValidateHypotheses --> GenRecommendations["Generate feature<br/>recommendations"]
    GenRecommendations --> IdentifyDecisions["Identify blocking<br/>decisions"]
    IdentifyDecisions --> ProposeTickets["Create proposed tickets<br/>(not in Jira yet)"]
    ProposeTickets --> Checkpoint{"User approval<br/>checkpoint"}
    Checkpoint -->|Approved| Publish["Publish synthesis doc<br/>(MCP: confluence_create_page)"]
    Publish --> Output["Synthesis Document URL<br/>with embedded JSON"]
```

**Output Document Sections:**
- Synthesis Overview
- Executive Summary
- Consolidated Findings
  - Validated Hypotheses
  - Invalidated Hypotheses
  - Answered Questions
- Remaining Unknowns
- Recommendations by Epic
- Blocking Decisions (JSON format)
- Decision Log
- Source Cross-Reference
- Proposed Tickets Data (machine-readable JSON)

**Proposed Tickets JSON Format:**
```json
{
  "proposed_tickets": [
    {
      "title": "Implement user authentication",
      "description": "...",
      "story_points": 5,
      "priority": "High",
      "epic": "CC-789",
      "dependencies": []
    }
  ]
}
```

**Publish Location:** `/Epics/Discovery/{Discovery_Epic_Key}/Synthesis/`

**Example:**
```
/project:discovery:synthesize-discovery \
  https://company.atlassian.net/wiki/pages/123 \
  https://company.atlassian.net/wiki/pages/456 \
  --target=CC-789

→ Creates synthesis document with proposed tickets
→ Next step: /project:discovery:approve-synthesis <synthesis-url>
```

**Sources:** [docs/WORKFLOW_COMMANDS.md:207-237](), [CHANGELOG.md:221-233]()

---

### approve-synthesis

Reviews synthesis document, resolves blocking decisions, and creates approved tickets in Jira.

**Syntax:**
```
/project:discovery:approve-synthesis <synthesis-url>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `synthesis-url` | URL | Yes | URL of synthesis document from `synthesize-discovery` |

**Process Flow:**

```mermaid
flowchart TB
    Input["synthesis-url"] --> FetchDoc["Fetch synthesis document<br/>(MCP: confluence_get_page)"]
    FetchDoc --> ExtractJSON["Extract proposed_tickets<br/>JSON from document"]
    ExtractJSON --> CheckDecisions{"Unresolved<br/>blocking decisions?"}
    CheckDecisions -->|Yes| PresentDecisions["Present decisions<br/>for resolution"]
    PresentDecisions --> WaitResolution["Wait for user<br/>to select options"]
    WaitResolution --> RecordResolutions["Record resolutions<br/>in document"]
    CheckDecisions -->|No| AllowModify["Allow ticket<br/>modifications"]
    RecordResolutions --> AllowModify
    AllowModify --> Operations["User operations:<br/>Add/Remove/Modify"]
    Operations --> Checkpoint{"Final approval<br/>checkpoint"}
    Checkpoint -->|Approved| CreateJira["Create tickets in Jira<br/>(MCP: jira_create_issue)"]
    CreateJira --> LinkToEpic["Link to target epic<br/>(MCP: jira_update_issue)"]
    LinkToEpic --> UpdateDoc["Update synthesis doc<br/>with ticket links"]
    UpdateDoc --> Output["Created Jira tickets"]
```

**Blocking Decisions Format:**
Decisions identified during synthesis that must be resolved before ticket creation:

```
Decision 1: Authentication approach
  A) OAuth2 with external provider
  B) Custom JWT implementation
  C) Session-based authentication

Which option? [A/B/C]: _
```

**Ticket Modification Operations:**

| Operation | Description | Example |
|-----------|-------------|---------|
| Add | Create new ticket not in proposal | "Add ticket for API rate limiting" |
| Remove | Exclude ticket from Jira creation | "Remove ticket CC-123 (out of scope)" |
| Modify | Update title, description, points, priority | "Change CC-124 story points from 5 to 8" |

**Output:**
- Created Jira tickets with keys (e.g., `CC-890`, `CC-891`, `CC-892`)
- Updated synthesis document with:
  - Approval status
  - Decision resolutions
  - Links to created tickets

**Example:**
```
/project:discovery:approve-synthesis https://company.atlassian.net/wiki/pages/789

→ Resolves 3 blocking decisions
→ User adds 1 ticket, removes 2 tickets, modifies story points on 3 tickets
→ Creates 12 tickets in Jira linked to CC-789
→ Updates synthesis document with approval stamp
```

**Jira API Calls:**
- `jira_create_issue` - Create each approved ticket
- `jira_update_issue` - Link tickets to epic
- `jira_link_issues` - Set dependencies between tickets

**Sources:** [docs/WORKFLOW_COMMANDS.md:241-272](), [CHANGELOG.md:212-224]()

---

## Planning Phase Commands

### create-epic-plan

Creates comprehensive planning document (Overview Document) by analyzing Jira tickets and exploring the codebase.

**Syntax:**
```
/project:planning:create-epic-plan <epic-key>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `epic-key` | String | Yes | Jira epic key (e.g., `CC-123`) |

**Process Flow:**

```mermaid
flowchart TB
    Input["epic-key"] --> FetchJira["Fetch epic + tickets<br/>(JQL: Epic Link = epic-key)"]
    FetchJira --> LaunchAgents["Launch parallel agents<br/>for codebase exploration"]
    
    LaunchAgents --> Agent1["Agent 1:<br/>Affected modules<br/>discovery"]
    LaunchAgents --> Agent2["Agent 2:<br/>API patterns<br/>analysis"]
    LaunchAgents --> Agent3["Agent 3:<br/>Component patterns<br/>analysis"]
    LaunchAgents --> Agent4["Agent 4:<br/>Test patterns<br/>discovery"]
    LaunchAgents --> Agent5["Agent 5:<br/>Reference<br/>implementations"]
    
    Agent1 --> Consolidate["Consolidate findings"]
    Agent2 --> Consolidate
    Agent3 --> Consolidate
    Agent4 --> Consolidate
    Agent5 --> Consolidate
    
    Consolidate --> RiskAssess["Risk assessment<br/>(7-dimension scoring)"]
    RiskAssess --> GenDoc["Generate overview<br/>document"]
    GenDoc --> Checkpoint{"User approval<br/>checkpoint"}
    Checkpoint -->|Approved| Publish["Publish to Confluence<br/>/Epics/In Progress/{epic-key}/"]
    Publish --> Output["Overview Document URL"]
```

**Risk Assessment Dimensions:**

| Dimension | Weight | Low (1) | Medium (2) | High (3) |
|-----------|--------|---------|------------|----------|
| Scope | 1 | ≤3 files | 4-10 files | 10+ files |
| Dependencies | 1 | All exist | Some foundation needed | Significant groundwork |
| Blocking Factor | 1 | Independent | Soft dependency | Hard blocker |
| Stability | 1 | Existing patterns | Some unknowns | Novel approach |
| UX Impact | 1 | Backend only | Secondary flows | Core journey |
| Testing Complexity | 1 | Simple assertions | New mocks needed | Complex E2E |
| Reversibility | 1 | Easy rollback | Moderate effort | One-way door |

**Risk Score Interpretation:**
- 7-11: Low - Standard implementation
- 12-16: Medium - Extra review, incremental delivery
- 17-21: High - Spike/POC first, architectural review

**Output Document Sections:**
- Epic Overview (Purpose, User Value, Scope)
- Goals and Success Metrics
- Requirements Summary
- Technical Change Overview (with risk scores per change)
- Impact Analysis
- Testing Strategy
- User Behavior Testing (E2E scenarios)
- Implementation Notes
- Acceptance Criteria
- Open Questions and Risks
- Codebase Analysis (patterns, references, test locations)
- Linked Tickets

**Publish Location:** `/Epics/In Progress/{Epic_Key}/`

**Example:**
```
/project:planning:create-epic-plan CC-123

→ Launches 5 parallel agents to explore codebase
→ Analyzes 8 linked tickets
→ Generates overview document with risk scores
→ Published at: https://company.atlassian.net/wiki/pages/456789/CC-123
```

**Parallel Agent Types:**
- `code-archaeologist` - Module discovery
- `api-designer` - API patterns
- `react-expert` - Component patterns (frontend epics)
- `test-master` - Test coverage discovery
- `architecture-designer` - Reference implementations

**Sources:** [docs/WORKFLOW_COMMANDS.md:326-375](), [docs/WORKFLOW_COMMANDS.md:358-373]()

---

### create-implementation-plan

Generates detailed implementation plan with parallel execution waves and updates tickets with self-contained details.

**Syntax:**
```
/project:planning:create-implementation-plan <overview-doc-url>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `overview-doc-url` | URL | Yes | URL of Overview Document from `create-epic-plan` |

**Process Flow:**

```mermaid
flowchart TB
    Input["overview-doc-url"] --> ReadOverview["Read overview document<br/>(MCP: confluence_get_page)"]
    ReadOverview --> FetchTickets["Fetch all Jira tickets<br/>(JQL: Epic Link = ...)"]
    FetchTickets --> AnalyzeTickets["Analyze and refine:<br/>- Create tickets for gaps<br/>- Split large tickets (>8 points)<br/>- Add story points<br/>- Link dependencies"]
    AnalyzeTickets --> TopoSort["Topological sort<br/>by dependencies"]
    TopoSort --> CreateWaves["Create parallel<br/>execution waves"]
    CreateWaves --> Checkpoint1{"User approval<br/>for ticket changes"}
    Checkpoint1 -->|Approved| UpdateTickets["Update each ticket<br/>with implementation details<br/>(MCP: jira_update_issue)"]
    UpdateTickets --> GenPlan["Generate implementation<br/>plan document"]
    GenPlan --> Checkpoint2{"User approval<br/>before publish"}
    Checkpoint2 -->|Approved| Publish["Publish as subpage<br/>of overview document"]
    Publish --> Output["Implementation Plan URL"]
```

**Ticket Update Template:**

Each ticket is updated with self-contained implementation details:

```markdown
## Links
- **Overview Document**: [url]
- **Implementation Plan**: [url]

## Summary
[Brief description of what this ticket delivers]

## Implementation Steps
1. Modify `src/api/auth.ts`:
   - Add `validateToken` function
   - Export `AuthMiddleware` class
2. Create `src/api/auth.test.ts`:
   - Test cases listed below

## Files to Modify
| File | Changes |
|------|---------|
| `src/api/auth.ts` | Add token validation |
| `src/api/routes.ts` | Apply auth middleware |

## Complete Test Code
```typescript
describe('AuthMiddleware', () => {
  it('should validate JWT tokens', async () => {
    // Full test implementation
  });
});
```

## Acceptance Criteria
- [ ] All API routes require valid JWT
- [ ] Invalid tokens return 401
- [ ] Test coverage > 80%
```

**Implementation Plan Document Sections:**
- Summary (total tickets, story points, waves, dependencies)
- Completion Status (tracking table updated by `complete-ticket`)
- Execution Order (topologically sorted ticket list)
- Parallel Execution Strategy (tickets grouped by wave)
- Agent Recommendations (suggested agent types for parallel execution)
- Document Links (overview, related documentation)

**Wave Grouping Algorithm:**
```
Wave 1: All tickets with no dependencies
Wave 2: Tickets depending only on Wave 1
Wave 3: Tickets depending only on Wave 1 or 2
...
Wave N: Final integration tickets
```

**Publish Location:** `/Epics/In Progress/{Epic_Key}/` (subpage of Overview Document)

**Example:**
```
/project:planning:create-implementation-plan https://company.atlassian.net/wiki/pages/456789

→ Analyzes 8 tickets
→ Creates 3 new tickets for gaps
→ Splits 1 large ticket (13 points → 8 + 5)
→ Generates 4 parallel execution waves
→ Updates all 12 tickets with implementation details
→ Publishes plan at: https://company.atlassian.net/wiki/pages/456790
```

**Jira API Calls:**
- `jira_get_issue` - Fetch tickets
- `jira_create_issue` - Create gap tickets
- `jira_update_issue` - Update descriptions, story points
- `jira_link_issues` - Set dependencies

**Sources:** [docs/WORKFLOW_COMMANDS.md:378-415](), [docs/WORKFLOW_COMMANDS.md:397-414]()

---

## Execution Phase Commands

### execute-ticket

Implements a Jira ticket following its self-contained implementation details.

**Syntax:**
```
/project:execution:execute-ticket <ticket-key>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `ticket-key` | String | Yes | Jira ticket key (e.g., `CC-124`) |

**Process Flow:**

```mermaid
flowchart TB
    Input["ticket-key"] --> FetchTicket["Fetch ticket from Jira<br/>(MCP: jira_get_issue)"]
    FetchTicket --> VerifyDetails{"Ticket has<br/>implementation details?"}
    VerifyDetails -->|No| Error["Error: Run create-implementation-plan first"]
    VerifyDetails -->|Yes| ReadPlan["Read implementation plan<br/>for wave/dependency context"]
    ReadPlan --> CheckParallel{"Parallel wave<br/>available?"}
    CheckParallel -->|Yes| OfferParallel["Offer to spawn<br/>specialized agents"]
    CheckParallel -->|No| UpdateStatus["Update Jira status:<br/>In Progress<br/>(MCP: jira_transition_issue)"]
    OfferParallel --> UpdateStatus
    UpdateStatus --> ExecuteSteps["Execute implementation<br/>steps from ticket"]
    ExecuteSteps --> WriteTests["Write required tests<br/>per ticket specification"]
    WriteTests --> VerifyAC["Verify acceptance<br/>criteria"]
    VerifyAC --> CheckDeviation{"Deviation from plan?"}
    CheckDeviation -->|Yes| ReportDeviation["Stop and report<br/>deviation"]
    ReportDeviation --> UserDecision{"User approves<br/>deviation?"}
    UserDecision -->|No| ExecuteSteps
    UserDecision -->|Yes| DocumentDeviation["Document approved<br/>deviation"]
    CheckDeviation -->|No| GenSummary["Generate completion<br/>summary"]
    DocumentDeviation --> GenSummary
    GenSummary --> Output["Completion Summary<br/>+ Commit Message"]
```

**Parallel Execution:**

When implementation plan defines parallel waves, the command identifies the current wave and offers to spawn specialized agents:

| Agent Type | Use Case |
|------------|----------|
| `frontend-developer` | UI/component work |
| `backend-developer` | API/backend services |
| `database-optimizer` | Database changes |
| `fullstack-developer` | Full-stack features |
| `test-automator` | Test coverage |

**Deviation Handling:**

If implementation must deviate from plan:
1. Stop execution immediately
2. Report deviation to user
3. Present options:
   - Proceed with deviation (requires approval)
   - Modify approach
   - Pause for replanning
4. Wait for user decision
5. Document approved deviations

**Output Summary:**

```markdown
# Ticket Completion Summary

**Ticket:** CC-124
**Status:** Ready for Review

## Changes Made
- Modified `src/api/auth.ts`: Added `validateToken` function
- Created `src/api/auth.test.ts`: Full test suite with 12 test cases

## Files Modified/Created
| File | Type | Lines Changed |
|------|------|---------------|
| `src/api/auth.ts` | Modified | +45, -0 |
| `src/api/auth.test.ts` | Created | +156, -0 |

## Tests Added
- ✓ Token validation with valid JWT
- ✓ Token validation with expired JWT
- ✓ Token validation with invalid signature
- [9 more tests...]

## Deviations from Plan
None

## Follow-up Tickets Created
None

## Suggested Commit Message
feat(auth): implement JWT token validation

- Add validateToken function with signature verification
- Create comprehensive test suite for auth middleware
- Handle expired tokens with appropriate error codes

Closes CC-124
```

**Example:**
```
/project:execution:execute-ticket CC-124

→ Fetches ticket with implementation details
→ Reads plan for wave context (Wave 1, no dependencies)
→ Updates Jira status to "In Progress"
→ Executes implementation steps
→ Writes tests
→ Generates completion summary
→ Suggests commit message
→ Ready for: /project:execution:complete-ticket
```

**Jira API Calls:**
- `jira_get_issue` - Fetch ticket
- `jira_transition_issue` - Update to "In Progress"

**Sources:** [docs/WORKFLOW_COMMANDS.md:468-513](), [docs/WORKFLOW_COMMANDS.md:489-512]()

---

### complete-ticket

Transitions Jira ticket to "In Review" and updates implementation plan with completion details.

**Syntax:**
```
/project:execution:complete-ticket [ticket-key]
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `ticket-key` | String | No | Jira ticket key (optional if context available from recent `execute-ticket`) |

**Process Flow:**

```mermaid
flowchart LR
    Input["ticket-key<br/>(or from context)"] --> GatherContext["Gather context:<br/>- Recent execute-ticket<br/>- Completion summary<br/>- File changes"]
    GatherContext --> ExtractDetails["Extract completion<br/>details from<br/>conversation"]
    ExtractDetails --> Checkpoint{"User confirms<br/>finalization?"}
    Checkpoint -->|No| Abort["Abort without<br/>changes"]
    Checkpoint -->|Yes| TransitionJira["Transition Jira:<br/>In Progress → In Review<br/>(MCP: jira_transition_issue)"]
    TransitionJira --> FetchPlan["Fetch implementation plan<br/>(MCP: confluence_get_page)"]
    FetchPlan --> UpdateTables["Update plan tables:<br/>- Completion Status<br/>- Execution Order<br/>- Wave tables"]
    UpdateTables --> AddSection["Add completion details<br/>section to plan"]
    AddSection --> PublishPlan["Update plan in Confluence<br/>(MCP: confluence_update_page)"]
    PublishPlan --> Output["Confirmation:<br/>Ticket and plan updated"]
```

**Implementation Plan Updates:**

The command updates three tables in the Implementation Plan:

**1. Completion Status Table:**
```markdown
| Ticket | Status | Completed | By |
|--------|--------|-----------|-----|
| CC-124 | Done   | 2024-01-15 | complete-ticket |
| CC-125 | In Progress | - | - |
```

**2. Execution Order Table:**
```markdown
| Order | Ticket | Status | Dependencies |
|-------|--------|--------|--------------|
| 1     | CC-124 | ✓ Done | None |
| 2     | CC-125 | In Progress | CC-124 |
```

**3. Parallel Execution Wave Table:**
```markdown
| Wave | Tickets | Status |
|------|---------|--------|
| 1    | CC-124, CC-126, CC-127 | 1/3 Complete |
| 2    | CC-125, CC-128 | 0/2 Complete |
```

**Completion Details Section Added:**

```markdown
## CC-124 Completion Details

**Completed:** 2024-01-15

### Changes Made
* Added `validateToken` function to `src/api/auth.ts`
* Created comprehensive test suite in `src/api/auth.test.ts`

### Tests Added
* Token validation with valid JWT (12 test cases)
* Error handling for invalid signatures
* Expiry time checks

### Deviations
None

### Follow-up Tickets
None
```

**Example:**
```
/project:execution:complete-ticket CC-124

→ Extracts completion summary from recent conversation
→ Confirms with user
→ Transitions Jira ticket: In Progress → In Review
→ Updates Implementation Plan tables
→ Adds CC-124 Completion Details section
→ Publishes updated plan to Confluence
```

**Jira Transitions:**
- `In Progress` → `In Review` (standard workflow)
- Falls back to `Done` if "In Review" status not available

**Sources:** [docs/WORKFLOW_COMMANDS.md:517-554](), [docs/WORKFLOW_COMMANDS.md:534-552]()

---

## Retrospectives Phase Commands

### complete-epic

Generates comprehensive completion report, closes epic in Jira, and moves documentation to complete folder.

**Syntax:**
```
/project:retrospectives:complete-epic <epic-key>
```

**Parameters:**

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `epic-key` | String | Yes | Jira epic key (e.g., `CC-123`) |

**Process Flow:**

```mermaid
flowchart TB
    Input["epic-key"] --> VerifyComplete["Verify all tickets complete<br/>(JQL: Epic Link = epic-key<br/>AND status != Done)"]
    VerifyComplete --> AnyIncomplete{"Incomplete<br/>tickets found?"}
    AnyIncomplete -->|Yes| Error["Error: Complete all<br/>tickets first"]
    AnyIncomplete -->|No| ReviewQuality["Review implementation<br/>quality:<br/>- PRs merged<br/>- Test coverage<br/>- Documentation"]
    ReviewQuality --> FetchDocs["Fetch overview +<br/>implementation plan<br/>(MCP: confluence_get_page)"]
    FetchDocs --> GenReport["Generate 12-section<br/>completion report"]
    GenReport --> Checkpoint1{"User approves<br/>report?"}
    Checkpoint1 -->|No| ReviseReport["User provides<br/>feedback"]
    ReviseReport --> GenReport
    Checkpoint1 -->|Yes| UpdateOverview["Update overview doc<br/>with completion report"]
    UpdateOverview --> MoveDocs["Move documentation:<br/>/In Progress/{epic}/→<br/>/Complete/Sprint [N]/{epic}/"]
    MoveDocs --> Checkpoint2{"User approves<br/>epic closure?"}
    Checkpoint2 -->|Yes| CloseEpic["Close epic in Jira<br/>(MCP: jira_transition_issue)"]
    CloseEpic --> Output["Completion Report URL"]
```

**Completion Report Sections:**

| Section | Content |
|---------|---------|
| 1. Epic Summary | Duration, story points, contributors |
| 2. Objectives and Outcomes | Goal achievement, success metrics |
| 3. Ticket Breakdown | List of completed tickets with summaries |
| 4. Technical Deliverables | Files modified, LOC added/removed, test coverage |
| 5. Architecture and Design Decisions | Key decisions made during implementation |
| 6. Quality Metrics | PRs merged, bugs found, pre-commit hooks |
| 7. Technical Debt and Follow-up | Deferred items, refactoring needs |
| 8. Testing and Quality Assurance | Test strategy execution, coverage achieved |
| 9. Documentation Delivered | User guides, API docs, internal docs |
| 10. Lessons Learned | What went well, what needs improvement |
| 11. Risk Assessment Review | How risks materialized, mitigation effectiveness |
| 12. Recommendations for Future Epics | Process improvements, patterns to replicate |

**Documentation Movement:**

```
Before:
/Epics/In Progress/CC-123/
  ├── Overview Document
  └── Implementation Plan

After:
/Epics/Complete/Sprint [N]/CC-123/
  ├── Overview Document (with completion report)
  └── Implementation Plan (with all completion details)
```

**Sprint Number Calculation:**
- Reads epic completion date
- Calculates sprint number based on sprint start date and sprint length
- Example: Epic completed 2024-01-15, sprint starts 2024-01-01, 2-week sprints → Sprint 1

**Example:**
```
/project:retrospectives:complete-epic CC-123

→ Verifies all 12 tickets are complete
→ Reviews PRs (12 merged, 0 open)
→ Generates completion report (8,234 LOC added, 83% test coverage)
→ Updates overview document with report
→ Moves docs: /In Progress/CC-123/ → /Complete/Sprint 2/CC-123/
→ Closes epic in Jira with resolution "Done"
```

**Jira API Calls:**
- `jira_search_issues` - Verify ticket completion
- `jira_get_issue` - Fetch epic details
- `jira_transition_issue` - Close epic

**Quality Metrics Collected:**
- Story points completed
- Tickets completed vs planned
- Lines of code (added, removed, net)
- Test coverage percentage
- Pull requests (merged, abandoned)
- Bugs found during implementation
- Time to complete (actual vs estimated)

**Sources:** [docs/WORKFLOW_COMMANDS.md:591-624](), [docs/WORKFLOW_COMMANDS.md:606-618]()

---

## Common Ground Command

The `/common-ground` command is available at any phase for surfacing and validating Claude's assumptions. For complete documentation, see [Common Ground Commands](#4.2).

**Quick Reference:**
```
/common-ground                    # Surface and adjust assumptions
/common-ground --list            # List current assumptions
/common-ground --check           # Validate current assumptions
/common-ground --graph           # Visualize reasoning structure
```

**Sources:** [docs/WORKFLOW_COMMANDS.md:773-775](), [docs/COMMON_GROUND.md:1-500]()

---

## Command Chaining Patterns

### Standard Implementation Flow

For epics with clear requirements:

```mermaid
flowchart LR
    Start([Epic in Jira]) --> PlanEpic["planning:epic-plan"]
    PlanEpic --> ImplPlan["planning:impl-plan"]
    ImplPlan --> ExecuteLoop["Loop:<br/>execute-ticket +<br/>complete-ticket"]
    ExecuteLoop --> Complete["retrospectives:complete-epic"]
    Complete --> End([Epic closed])
```

**Commands:**
1. `/project:planning:create-epic-plan CC-123`
2. `/project:planning:create-implementation-plan <overview-url>`
3. For each ticket in execution order:
   - `/project:execution:execute-ticket CC-124`
   - `/project:execution:complete-ticket`
4. `/project:retrospectives:complete-epic CC-123`

**Sources:** [docs/WORKFLOW_COMMANDS.md:782-786]()

---

### Discovery-First Flow

For epics requiring research:

```mermaid
flowchart LR
    Start([Epic in Jira]) --> DiscoveryDoc["discovery:create"]
    DiscoveryDoc --> Research[Manual Research]
    Research --> Synthesize["discovery:synthesize"]
    Synthesize --> Approve["discovery:approve"]
    Approve --> PlanEpic["planning:epic-plan"]
    PlanEpic --> ImplPlan["planning:impl-plan"]
    ImplPlan --> Execute["execute-ticket +<br/>complete-ticket loop"]
    Execute --> Complete["retrospectives:complete-epic"]
    Complete --> End([Epic closed])
```

**Commands:**
1. `/project:discovery:create-epic-discovery CC-456`
2. *Manual research phase* (interviews, spikes, analysis)
3. `/project:discovery:synthesize-discovery <doc1-url> <doc2-url> --target=CC-789`
4. `/project:discovery:approve-synthesis <synthesis-url>`
5. `/project:planning:create-epic-plan CC-789`
6. Continue with standard flow...

**Sources:** [docs/WORKFLOW_COMMANDS.md:788-792]()

---

## Error Handling and Validation

### Pre-Execution Validation

All commands perform validation before executing actions:

| Validation | Commands | Error Behavior |
|------------|----------|----------------|
| Epic exists | All discovery/planning commands | Exit with error, suggest valid epic keys |
| Tickets complete | `complete-epic` | Exit with error, list incomplete tickets |
| Implementation details present | `execute-ticket` | Exit with error, suggest running `impl-plan` |
| User has Jira permissions | All commands | Exit with authentication error |
| User has Confluence permissions | All publishing commands | Exit with permission error |
| MCP server available | All commands | Exit with connection error |

**Example Error Messages:**

```
Error: Epic CC-999 not found in Jira
Suggestion: Verify epic key or check Jira access permissions

Error: Epic CC-123 has 3 incomplete tickets:
  - CC-124: In Progress
  - CC-125: To Do
  - CC-126: In Progress
Suggestion: Complete all tickets before running complete-epic

Error: Ticket CC-124 missing implementation details
Suggestion: Run /project:planning:create-implementation-plan first
```

**Sources:** [docs/WORKFLOW_COMMANDS.md:597-599](), [docs/WORKFLOW_COMMANDS.md:475-476]()

---

### Checkpoint System

Every command includes mandatory user approval checkpoints. For complete checkpoint documentation, see [Workflow Lifecycle Phases](#3.1).

**Checkpoint Types:**

| Type | Purpose | Response Options |
|------|---------|------------------|
| Confirmation | Verify information before proceeding | Yes / No / Correct |
| Approval | Require explicit approval for changes | Yes / No / Modify |
| Decision | Present options when issues encountered | A / B / C / ... |

**Critical Rule:** Commands never modify Jira or Confluence without explicit user approval.

**Sources:** [docs/WORKFLOW_COMMANDS.md:694-765]()

---

## Environment Configuration

All workflow commands require Atlassian MCP server configuration. The MCP server is defined in `.mcp.json` and uses environment variables from `.env.local`.

**Required Configuration:**

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run",
        "-i",
        "--rm",
        "--env-file",
        ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    }
  }
}
```

**Required Environment Variables:**

| Variable | Description | Example |
|----------|-------------|---------|
| `JIRA_URL` | Jira instance base URL | `https://company.atlassian.net` |
| `JIRA_USERNAME` | Email for Jira authentication | `user@company.com` |
| `JIRA_API_TOKEN` | API token from Atlassian | `ATATT3xFfGF0...` |
| `CONFLUENCE_URL` | Confluence instance base URL | `https://company.atlassian.net/wiki` |
| `CONFLUENCE_USERNAME` | Email for Confluence auth | `user@company.com` |
| `CONFLUENCE_API_TOKEN` | API token from Atlassian | `ATATT3xFfGF0...` |

**Optional Variables:**

| Variable | Description | Default |
|----------|-------------|---------|
| `CONFLUENCE_SPACES_FILTER` | Limit to specific spaces | All spaces |
| `JIRA_PROJECTS_FILTER` | Limit to specific projects | All projects |
| `READ_ONLY_MODE` | Disable all write operations | `false` |

For complete setup instructions, see [Atlassian MCP Integration](#3.2).

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:158-178](), [docs/ATLASSIAN_MCP_SETUP.md:421-450]()

---

## JQL Queries Used

Commands use the following Jira Query Language (JQL) patterns:

| Query | Purpose | Used By |
|-------|---------|---------|
| `"Epic Link" = CC-123` | Find all tickets in epic | All planning/execution commands |
| `"Epic Link" = CC-123 AND status != Done` | Find incomplete tickets | `complete-epic` |
| `project = PROJ AND type = Epic` | List all epics | Discovery commands |
| `key IN (CC-124, CC-125, CC-126)` | Fetch specific tickets | `impl-plan` |

**Note:** Earlier versions used `Parent = CC-123` syntax, but this was corrected to `"Epic Link" = CC-123` in v0.4.5.

**Sources:** [docs/WORKFLOW_COMMANDS.md:667-670](), [CHANGELOG.md:61-63]()

---

# Page: Common Ground System

# Common Ground System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [commands/common-ground/COMMAND.md](commands/common-ground/COMMAND.md)
- [commands/common-ground/references/assumption-classification.md](commands/common-ground/references/assumption-classification.md)
- [commands/common-ground/references/file-management.md](commands/common-ground/references/file-management.md)
- [commands/common-ground/references/reasoning-graph.md](commands/common-ground/references/reasoning-graph.md)
- [scripts/update-docs.py](scripts/update-docs.py)

</details>



## Purpose and Scope

The Common Ground System is a context engineering mechanism that surfaces, validates, and tracks Claude's assumptions about a project. It addresses the problem of Claude making incorrect decisions based on unvalidated premises by creating an explicit record of what Claude believes to be true about the codebase, technology choices, coding standards, and user preferences.

This document covers the assumption tracking system, command interface, file storage architecture, and reasoning graph generation. For information about how Common Ground integrates with individual skills, see [Skills System](#2). For workflow command integration, see [Workflow Commands](#3).

**Sources:** [commands/common-ground/COMMAND.md:1-17](), [README.md:72-73]()

---

## Core Concepts

### Assumption Classification Framework

The system classifies assumptions along two independent dimensions: **type** (how it was derived) and **tier** (confidence level). Types are immutable for audit trail purposes, while tiers can be adjusted based on validation.

#### Assumption Types

| Type | Derivation Method | Evidence Source | Mutability |
|------|------------------|-----------------|------------|
| `stated` | Direct user statements | Explicit quotes from conversation | Immutable |
| `inferred` | Logical conclusions from code/config | Code patterns, config files, project structure | Immutable |
| `assumed` | Best-practice defaults | Industry standards, common patterns | Immutable |
| `uncertain` | Gaps or ambiguities | None, conflicting, or incomplete | Immutable |

**Sources:** [commands/common-ground/references/assumption-classification.md:8-47]()

#### Confidence Tiers

| Tier | Confidence | Claude's Behavior | When to Use |
|------|-----------|-------------------|-------------|
| `ESTABLISHED` | High | Act confidently without re-asking | User-validated facts, verified through direct observation |
| `WORKING` | Medium | Use as basis for work, flag if contradicted | Inferred from patterns, informally confirmed |
| `OPEN` | Low | Ask before making decisions | Unvalidated, conflicting signals, high-impact assumptions |

**Sources:** [commands/common-ground/references/assumption-classification.md:49-86]()

#### Tier Transition Rules

```mermaid
stateDiagram-v2
    direction LR
    [*] --> OPEN: "Initial (uncertain type)"
    OPEN --> WORKING: "User confirms informally"
    WORKING --> ESTABLISHED: "User explicitly validates"
    ESTABLISHED --> WORKING: "Exception noted"
    WORKING --> OPEN: "Contradiction found"
    ESTABLISHED --> Archived: "Superseded"
    WORKING --> Archived: "Superseded"
    OPEN --> Archived: "Superseded"
```

**Sources:** [commands/common-ground/references/assumption-classification.md:89-98]()

---

## Command Interface

### Command Modes Overview

The `/common-ground` command operates in four distinct modes, determined by argument flags:

```mermaid
flowchart TD
    CMD["/common-ground $ARGUMENTS"]
    
    CMD --> PARSE["Parse arguments"]
    
    PARSE --> DEFAULT{"No flags?"}
    PARSE --> LIST{"--list?"}
    PARSE --> CHECK{"--check?"}
    PARSE --> GRAPH{"--graph?"}
    
    DEFAULT -->|"Yes"| MODE_DEFAULT["Surface & Adjust Flow"]
    LIST -->|"Yes"| MODE_LIST["Read-only Display"]
    CHECK -->|"Yes"| MODE_CHECK["Quick Validation"]
    GRAPH -->|"Yes"| MODE_GRAPH["Generate Reasoning Graph"]
    
    MODE_DEFAULT --> PHASE1["Phase 1: Surface & Select"]
    PHASE1 --> PHASE2["Phase 2: Adjust Tiers"]
    PHASE2 --> WRITE["Write ground files"]
    
    MODE_LIST --> LOAD["Load ground.index.json"]
    LOAD --> DISPLAY["Display by tier"]
    
    MODE_CHECK --> LOAD_CHECK["Load ground file"]
    LOAD_CHECK --> VALIDATE["AskUserQuestion validation"]
    
    MODE_GRAPH --> RUN_CG["Run common-ground flow"]
    RUN_CG --> ANALYZE["Analyze reasoning structure"]
    ANALYZE --> GENERATE["Generate mermaid diagram"]
```

**Sources:** [commands/common-ground/COMMAND.md:18-28]()

### Default Mode: Surface & Adjust

When invoked without flags, the command executes a two-phase interactive workflow.

#### Phase 1: Surface & Select

```mermaid
flowchart TD
    START["Identify project via git remote"]
    START --> SCAN["Scan configuration files<br/>tsconfig.json, package.json, .eslintrc"]
    SCAN --> REVIEW["Review conversation context"]
    REVIEW --> LOAD_EXISTING["Check existing ground file"]
    
    LOAD_EXISTING --> CLASSIFY["Classify assumptions by type & tier"]
    CLASSIFY --> GROUP["Group by category:<br/>Architecture, Standards, Testing, Other"]
    
    GROUP --> ASK["AskUserQuestion multiSelect:<br/>Which assumptions to track?"]
    
    ASK --> UNCERTAIN{"Uncertain items<br/>present?"}
    UNCERTAIN -->|"Yes"| CLARIFY["Ask direct clarifying questions"]
    UNCERTAIN -->|"No"| PHASE2["Proceed to Phase 2"]
    CLARIFY --> PHASE2
```

The command uses `AskUserQuestion` with multiSelect to present assumptions grouped into up to 4 categories, allowing users to choose which categories to track.

**Sources:** [commands/common-ground/COMMAND.md:60-93]()

#### Phase 2: Adjust Tiers

```mermaid
flowchart TD
    SHOW["Display selected assumptions<br/>with proposed tiers"]
    SHOW --> ASK["AskUserQuestion:<br/>Any adjustments needed?"]
    
    ASK --> OPT1["Accept all proposed tiers"]
    ASK --> OPT2["Promote to higher confidence"]
    ASK --> OPT3["Demote to lower confidence"]
    ASK --> OPT4["Add new assumptions"]
    
    OPT2 --> PROMOTE["OPEN→WORKING→ESTABLISHED"]
    OPT3 --> DEMOTE["ESTABLISHED→WORKING→OPEN"]
    OPT4 --> FORMAT["Parse format:<br/>assumption [tier] [type]"]
    
    OPT1 --> WRITE["Write ground files"]
    PROMOTE --> WRITE
    DEMOTE --> WRITE
    FORMAT --> WRITE
    
    WRITE --> MARKDOWN["~/.claude/common-ground/{project_id}/<br/>COMMON-GROUND.md"]
    WRITE --> JSON["ground.index.json"]
    WRITE --> INDEX["Update global index.md"]
```

**Sources:** [commands/common-ground/COMMAND.md:94-137]()

### List Mode (--list)

Read-only display of all tracked assumptions, grouped by tier:

```
## Common Ground: All Assumptions

**Project:** {project_name}
**Last Updated:** {timestamp}

### ESTABLISHED (5)
1. {title} - {assumption} [{type}]
...

### WORKING (8)
1. {title} - {assumption} [{type}]
...

### OPEN (2)
1. {title} - {assumption} [{type}]
...
```

**Sources:** [commands/common-ground/COMMAND.md:142-177]()

### Check Mode (--check)

Quick validation workflow that presents a summary via `AskUserQuestion`:

| Option | Action | Next Step |
|--------|--------|-----------|
| "All still valid" | Update `last_validated` timestamp | Confirm and exit |
| "Some need updates" | Ask which ones | Enter Phase 2 of default flow |
| "Need full review" | Run full surface & adjust | Execute default mode |

**Sources:** [commands/common-ground/COMMAND.md:179-210]()

### Graph Mode (--graph)

Generates a mermaid diagram visualizing Claude's reasoning structure—not just assumptions, but the decision tree that led to the current approach. See [Reasoning Graphs](#reasoning-graphs) section below.

**Sources:** [commands/common-ground/COMMAND.md:212-289]()

---

## File Storage Architecture

### Directory Structure

```
~/.claude/common-ground/
├── index.md                                    # Global registry of all projects
└── {project-id}/
    ├── COMMON-GROUND.md                       # Human-readable assumptions
    ├── ground.index.json                      # Machine-readable index
    └── archive/
        └── {timestamp}-{reason}.md            # Archived versions (future)
```

**Sources:** [commands/common-ground/references/file-management.md:8-20]()

### Project Identification Strategy

```mermaid
flowchart TD
    START["Project identification needed"]
    START --> TRY_GIT["Execute:<br/>git remote get-url origin"]
    
    TRY_GIT --> GIT_SUCCESS{"Success?"}
    
    GIT_SUCCESS -->|"Yes"| PARSE_URL["Parse URL:<br/>https://github.com/user/repo.git"]
    PARSE_URL --> NORMALIZE["Normalize:<br/>1. Remove protocol (https://, git@)<br/>2. Remove .git suffix<br/>3. Replace : with /"]
    NORMALIZE --> PROJECT_ID_GIT["project_id: github.com/user/repo"]
    
    GIT_SUCCESS -->|"No"| FALLBACK["Execute: pwd"]
    FALLBACK --> PATH_NORMALIZE["Normalize path:<br/>1. Prefix with local/<br/>2. Replace / with -<br/>3. Remove leading slash"]
    PATH_NORMALIZE --> PROJECT_ID_PATH["project_id: local/home-user-projects-my-app"]
    
    PROJECT_ID_GIT --> USE["Use as {project_id}<br/>in file operations"]
    PROJECT_ID_PATH --> USE
```

**Sources:** [commands/common-ground/COMMAND.md:43-56](), [commands/common-ground/references/file-management.md:22-57]()

### File Formats

#### COMMON-GROUND.md Structure

The human-readable markdown file organizes assumptions by tier:

```markdown
# Project Common Ground

**Project:** {project_name}
**Project ID:** {project_id}
**Created:** {created_timestamp}
**Last Updated:** {updated_timestamp}

---

## ESTABLISHED

High confidence assumptions. Treat as premises.

### {id}: {title}

- **Type:** {stated|inferred|assumed}
- **Assumption:** {description}
- **Source:** {evidence or citation}
- **Validated:** {date}
- **Context:** {when this applies}

---

## WORKING

Medium confidence. Use but flag if contradicted.

### {id}: {title}
...

---

## OPEN

Low confidence. Ask before assuming.

### {id}: {title}
...

---

## History

| Date | Action | ID | Details |
|------|--------|------|---------|
| {date} | {Created/Promoted/Demoted/Archived} | {id} | {details} |
```

Assumption IDs follow the format `A{number}` (e.g., A001, A002) and are never reused.

**Sources:** [commands/common-ground/references/file-management.md:90-167]()

#### ground.index.json Schema

The machine-readable JSON file serves as the source of truth for all ground file operations:

```json
{
  "version": "1.0",
  "project_id": "{project_id}",
  "project_name": "{human_readable_name}",
  "created": "{ISO_timestamp}",
  "last_updated": "{ISO_timestamp}",
  "next_id": 4,
  "assumptions": [
    {
      "id": "A001",
      "title": "{short_title}",
      "type": "stated|inferred|assumed|uncertain",
      "tier": "ESTABLISHED|WORKING|OPEN",
      "assumption": "{full_description}",
      "source": "{evidence}",
      "validated": "{ISO_date}",
      "context": "{when_applies}",
      "created": "{ISO_timestamp}",
      "history": [
        {
          "date": "{ISO_timestamp}",
          "action": "created|promoted|demoted",
          "from_tier": null,
          "to_tier": "WORKING",
          "reason": "{optional}"
        }
      ]
    }
  ],
  "archived": []
}
```

The `ground.index.json` file is the authoritative source—`COMMON-GROUND.md` is regenerated from it on every update.

**Sources:** [commands/common-ground/references/file-management.md:169-220]()

#### Global Index (index.md)

Located at `~/.claude/common-ground/index.md`, this file maintains a registry of all tracked projects:

```markdown
# Common Ground: Project Registry

Last Updated: {timestamp}

## Tracked Projects

| Project | ID | Assumptions | Last Check |
|---------|----|-----------:|------------|
| {name} | {project_id} | {count} | {date} |

---

*Auto-generated by /common-ground command*
```

**Sources:** [commands/common-ground/references/file-management.md:60-87]()

### File Operation Lifecycle

```mermaid
flowchart TD
    subgraph "Create New Ground File"
        C1["Check ~/.claude/common-ground/ exists"]
        C1 --> C2["Create {project_id}/ directory"]
        C2 --> C3["Write COMMON-GROUND.md from template"]
        C3 --> C4["Write ground.index.json<br/>with empty assumptions array"]
        C4 --> C5["Update global index.md"]
    end
    
    subgraph "Update Existing Ground File"
        U1["Read ground.index.json"]
        U1 --> U2["Apply changes:<br/>add/promote/demote"]
        U2 --> U3["Update last_updated timestamp"]
        U3 --> U4["Regenerate COMMON-GROUND.md<br/>from index.json"]
        U4 --> U5["Update global index.md counts"]
    end
    
    subgraph "Read Ground File"
        R1["Check {project_id}/ground.index.json exists"]
        R1 --> R2{"Exists?"}
        R2 -->|"Yes"| R3["Parse JSON and return"]
        R2 -->|"No"| R4["Return null<br/>(trigger fresh start)"]
    end
```

**Sources:** [commands/common-ground/references/file-management.md:222-245]()

---

## Reasoning Graphs

The `--graph` flag generates mermaid flowcharts that visualize Claude's decision-making structure, showing not just the final assumptions but the decision tree that led to them.

### Node Type System

```mermaid
flowchart TD
    subgraph "Node Types in Reasoning Graphs"
        ROOT["ROOT: Task/Goal<br/>Rectangle, Default color"]
        D1{"D1: Decision Point<br/>Diamond, Yellow"}
        P1["P1: Chosen Path<br/>Rectangle, Green"]
        A1["A1: Alternative<br/>Rectangle, Gray"]
        U1["U1: Uncertain<br/>Rectangle, Orange"]
        I1["I1: Implementation<br/>Rectangle, Blue"]
    end
    
    subgraph "Node ID Conventions"
        PREFIX_ROOT["ROOT + [label]"]
        PREFIX_D["D{n} + {Question?}"]
        PREFIX_P["P{n} + [Path Name]"]
        PREFIX_A["A{n} + [Alternative]"]
        PREFIX_U["U{n} + [Uncertain]"]
        PREFIX_I["I{n} + [Detail]"]
    end
```

| Node Type | Shape | ID Prefix | Mermaid Syntax | Semantic Meaning |
|-----------|-------|-----------|----------------|------------------|
| Task/Goal | Rectangle | `ROOT` | `ROOT["Task: ..."]` | Root of reasoning tree |
| Decision Point | Diamond | `D{n}` | `D1{"Question?"}` | Fork requiring choice |
| Chosen Path | Rectangle | `P{n}` | `P1["Path Name"]` | High confidence, taken branch |
| Alternative | Rectangle | `A{n}` | `A2["Alternative"]` | Considered but not taken |
| Uncertain | Rectangle | `U{n}` | `U1["Uncertain"]` | Low confidence, needs clarification |
| Implementation | Rectangle | `I{n}` | `I1["Detail"]` | Concrete decision/action |

**Sources:** [commands/common-ground/references/reasoning-graph.md:46-58](), [commands/common-ground/references/reasoning-graph.md:109-132]()

### Edge Labeling Convention

Edges include weight and source tags to indicate confidence and derivation:

```mermaid
flowchart LR
    D1{"Decision"} -->|"weight: 0.8 [stated]"| P1["Chosen"]
    D1 -->|"weight: 0.5 [inferred]"| A1["Alternative"]
    D1 -->|"[uncertain]"| U1["Uncertain"]
```

| Source Tag | Meaning | Typical Weight Range |
|-----------|---------|---------------------|
| `[stated]` | User explicitly said this | 0.8 - 1.0 |
| `[inferred]` | Derived from code/config | 0.6 - 0.8 |
| `[assumed]` | Best practice default | 0.5 - 0.7 |
| `[uncertain]` | Needs clarification | 0.2 - 0.5 |
| `[alternative]` | Considered but not taken | 0.1 - 0.3 |

**Sources:** [commands/common-ground/references/reasoning-graph.md:85-106]()

### Graph Generation Process

```mermaid
flowchart TD
    START["--graph flag invoked"]
    START --> CHECK{"Existing<br/>ground file?"}
    CHECK -->|"No"| RUN_DEFAULT["Execute default mode first"]
    RUN_DEFAULT --> ANALYZE
    CHECK -->|"Yes"| ANALYZE["Analyze reasoning structure:<br/>- Decision points<br/>- Alternatives considered<br/>- Confidence at each node"]
    
    ANALYZE --> IDENTIFY["Identify root task from context"]
    IDENTIFY --> MAP["Map major decisions:<br/>For each ESTABLISHED/WORKING assumption,<br/>trace back to decision point"]
    
    MAP --> BUILD["Build decision tree:<br/>Connect decisions hierarchically"]
    BUILD --> LEAVES["Add leaf implementations:<br/>Concrete ESTABLISHED decisions"]
    LEAVES --> MARK["Mark uncertainty:<br/>Flag OPEN assumptions"]
    
    MARK --> STYLE["Apply styling rules:<br/>- Decision points: yellow<br/>- Chosen paths: green<br/>- Alternatives: gray<br/>- Uncertain: orange<br/>- Implementations: blue"]
    
    STYLE --> EMBED["Embed in COMMON-GROUND.md<br/>as ## Reasoning Graph section"]
    EMBED --> OPTIONAL{"User wants<br/>standalone?"}
    OPTIONAL -->|"Yes"| STANDALONE["Create REASONING.mermaid<br/>in project root"]
    OPTIONAL -->|"No"| DONE["Complete"]
    STANDALONE --> DONE
```

**Sources:** [commands/common-ground/references/reasoning-graph.md:133-187]()

### Interactive Graph Navigation

Since mermaid is text-based, graph manipulation happens conversationally:

| User Input | Claude Action | Result |
|-----------|---------------|--------|
| "Expand the MVP branch" | Find `A1["MVP/Prototype"]` node, add downstream decisions | Regenerate graph with expanded subtree |
| "Why not Redis?" | Explain reasoning behind alternative path | Potentially adjust edge weights |
| "I actually want Redis sessions" | Swap styling: uncertain→green, chosen→orange | Update graph, adjust weights |
| "What's downstream of token rotation?" | Find `I3["Token rotation"]` node, add child nodes | Regenerate with expanded leaf |

After each significant interaction, the graph is regenerated showing the updated state.

**Sources:** [commands/common-ground/references/reasoning-graph.md:293-322]()

### Complete Example: Authentication System

Context: User wants to build authentication. Through conversation, production-grade was confirmed (inferred), stateless preferred (assumed), JWT chosen over sessions (working assumption).

```mermaid
flowchart TD
    ROOT["Task: Build auth system"] --> D1{"MVP or Production?"}
    D1 -->|"0.8 [inferred]"| P1["Production-grade"]
    D1 -->|"0.2 [alternative]"| A1["MVP/Prototype"]

    P1 --> D2{"Stateless required?"}
    D2 -->|"0.7 [assumed]"| P2["JWT + refresh tokens"]
    D2 -->|"0.3 [uncertain]"| U1["Redis sessions"]

    P2 --> I1["Access token: 15min"]
    P2 --> I2["Refresh token: 7 days"]
    P2 --> I3["Token rotation on refresh"]

    U1 --> I4["Session in Redis"]
    U1 --> I5["Cookie-based ID"]
    U1 --> D3{"Scaling concern?"}
    D3 -->|"[uncertain]"| U2["Redis cluster needed"]
    D3 -->|"[alternative]"| A2["Single instance OK"]
```

The graph is embedded in `COMMON-GROUND.md` with a legend explaining the color coding.

**Sources:** [commands/common-ground/references/reasoning-graph.md:186-232]()

---

## Integration with Skills and Workflows

### Skills Integration

Skills reference the Common Ground system in their constraints:

```mermaid
flowchart LR
    SKILL["SKILL.md constraints"]
    SKILL --> CHECK["Check ground file:<br/>~/.claude/common-ground/<br/>{project_id}/ground.index.json"]
    
    CHECK --> ESTABLISHED["ESTABLISHED tier:<br/>Use without asking"]
    CHECK --> WORKING["WORKING tier:<br/>Use but flag if contradicted"]
    CHECK --> OPEN["OPEN tier:<br/>Ask before assuming"]
    
    ESTABLISHED --> ACT["Act confidently on assumption"]
    WORKING --> FLAG["Use assumption,<br/>surface if conflict detected"]
    OPEN --> ASK["Request user clarification<br/>before proceeding"]
```

Skills can query the ground file to understand:
- Technology stack choices (inferred from `package.json`, confirmed in ground)
- Coding standards (ESLint config + user preferences)
- Testing requirements (coverage targets, test types)
- User communication preferences (verbose vs. concise)

**Sources:** [commands/common-ground/COMMAND.md:11-15]()

### Workflow Commands Integration

The 9 workflow commands interact with Common Ground at key decision points:

| Workflow Phase | Common Ground Usage | Example |
|---------------|-------------------|---------|
| Discovery (`create-epic-discovery`) | Surface architecture assumptions before research | "SSR required?" surfaces as OPEN assumption |
| Planning (`create-epic-plan`) | Validate tech stack before implementation plan | Check ESTABLISHED assumptions about framework choice |
| Execution (`execute-ticket`) | Reference coding standards during implementation | Use WORKING assumptions about style preferences |
| Retrospectives (`complete-epic`) | Update assumptions based on learnings | Promote validated patterns to ESTABLISHED |

**Sources:** [README.md:75-81]()

---

## Usage Patterns

### Initial Project Setup

```mermaid
flowchart TD
    NEW["New project or conversation"]
    NEW --> INVOKE["/common-ground"]
    INVOKE --> SCAN["Claude scans:<br/>- package.json, tsconfig.json<br/>- .eslintrc, .prettierrc<br/>- Recent conversation"]
    
    SCAN --> SURFACE["Surfaces assumptions:<br/>- Tech stack (inferred)<br/>- Coding standards (inferred)<br/>- Testing approach (assumed)<br/>- User preferences (uncertain)"]
    
    SURFACE --> USER_SELECT["User selects which to track<br/>via AskUserQuestion multiSelect"]
    USER_SELECT --> CLARIFY["Claude asks clarifying questions<br/>for uncertain items"]
    
    CLARIFY --> TIER_ADJUST["User adjusts confidence tiers"]
    TIER_ADJUST --> WRITE["Write ground files:<br/>~/.claude/common-ground/{project}/"]
    
    WRITE --> READY["Project context established"]
```

### Ongoing Validation

```mermaid
flowchart TD
    WORK["Working on project"]
    WORK --> CONFLICT{"Contradicting<br/>evidence found?"}
    
    CONFLICT -->|"Yes"| FLAG["Flag contradiction:<br/>'Ground file says X,<br/>but code shows Y'"]
    FLAG --> USER_RESOLVE["User resolves conflict"]
    USER_RESOLVE --> UPDATE["/common-ground --check"]
    
    CONFLICT -->|"No"| PERIODIC{{"Time to<br/>validate?"}}
    PERIODIC -->|"Yes"| CHECK["/common-ground --check"]
    CHECK --> CONFIRM["User confirms:<br/>All still valid"]
    CONFIRM --> TIMESTAMP["Update last_validated<br/>in ground.index.json"]
    
    PERIODIC -->|"No"| CONTINUE["Continue working"]
    UPDATE --> CONTINUE
    TIMESTAMP --> CONTINUE
```

### Graph-Assisted Decision Making

```mermaid
flowchart TD
    DECISION["Complex architectural decision"]
    DECISION --> GRAPH["/common-ground --graph"]
    
    GRAPH --> VISUALIZE["Claude generates reasoning graph:<br/>- Current approach<br/>- Alternatives considered<br/>- Decision rationale"]
    
    VISUALIZE --> USER_REVIEW["User reviews graph"]
    USER_REVIEW --> EXPLORE{"Explore<br/>alternatives?"}
    
    EXPLORE -->|"Yes"| EXPAND["'Expand the Redis branch'"]
    EXPAND --> REGEN["Claude regenerates graph<br/>with expanded subtree"]
    REGEN --> USER_REVIEW
    
    EXPLORE -->|"No"| DECIDE{"Change<br/>decision?"}
    
    DECIDE -->|"Yes"| SWITCH["'I actually want Redis'"]
    SWITCH --> UPDATE_GRAPH["Update graph:<br/>- Swap styling<br/>- Adjust weights<br/>- Expand chosen path"]
    UPDATE_GRAPH --> UPDATE_GROUND["Update ground file:<br/>- Demote JWT to alternative<br/>- Promote Redis to chosen<br/>- Update assumptions"]
    
    DECIDE -->|"No"| CONFIRM["Confirm current approach"]
    CONFIRM --> DOCUMENT["Graph embedded in<br/>COMMON-GROUND.md<br/>for future reference"]
    UPDATE_GROUND --> DOCUMENT
```

**Sources:** [commands/common-ground/COMMAND.md:212-289](), [commands/common-ground/references/reasoning-graph.md:293-350]()

---

# Page: Assumption Management

# Assumption Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUICKSTART.md](QUICKSTART.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [commands/common-ground/COMMAND.md](commands/common-ground/COMMAND.md)
- [commands/common-ground/references/assumption-classification.md](commands/common-ground/references/assumption-classification.md)
- [commands/common-ground/references/file-management.md](commands/common-ground/references/file-management.md)
- [commands/common-ground/references/reasoning-graph.md](commands/common-ground/references/reasoning-graph.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)
- [scripts/update-docs.py](scripts/update-docs.py)

</details>



## Purpose and Scope

This page documents the assumption classification system used by the Common Ground command. It covers the four **assumption types** (stated, inferred, assumed, uncertain) that record how assumptions originate, and the three **confidence tiers** (ESTABLISHED, WORKING, OPEN) that control Claude's behavior when making decisions.

For information about the Common Ground command's workflow and modes (`--list`, `--check`, `--graph`), see [Common Ground Commands](#4.2). For reasoning graph visualization, see [Reasoning Graphs](#4.3).

---

## Overview

The Common Ground system manages assumptions through a dual-axis classification:

| Axis | Values | Mutability | Purpose |
|------|--------|-----------|----------|
| **Type** | stated, inferred, assumed, uncertain | Immutable | Audit trail - records origin |
| **Tier** | ESTABLISHED, WORKING, OPEN | User-adjustable | Behavior control - determines confidence |

The type records **how** an assumption was derived and never changes once set. The tier indicates **confidence level** and can be promoted/demoted by users as understanding evolves.

**Sources:** [commands/common-ground/references/assumption-classification.md:1-11]()

---

## Assumption Types

### Type Taxonomy

Types are assigned during the Surface & Select phase when assumptions are first identified. Each type has characteristic markers that guide classification.

```mermaid
graph TD
    ROOT["Assumption Origin"]
    
    ROOT --> STATED["stated<br/>Direct user statement"]
    ROOT --> INFERRED["inferred<br/>Derived from evidence"]
    ROOT --> ASSUMED["assumed<br/>Best practice default"]
    ROOT --> UNCERTAIN["uncertain<br/>Requires clarification"]
    
    STATED --> STATED_EX["Example: 'Use PostgreSQL'<br/>User explicitly said this"]
    INFERRED --> INFERRED_EX["Example: 'ESLint Airbnb config'<br/>Found in .eslintrc.js"]
    ASSUMED --> ASSUMED_EX["Example: '80% test coverage'<br/>Industry standard"]
    UNCERTAIN --> UNCERTAIN_EX["Example: 'Legacy browser support?'<br/>No browserlist found"]
```

**Diagram: Assumption Type Classification Tree**

**Sources:** [commands/common-ground/references/assumption-classification.md:12-47]()

### stated

User statements captured directly from conversation.

| Property | Value |
|----------|-------|
| **Evidence** | Explicit user quote |
| **Confidence** | High |
| **Markers** | "User said", "User requested", "User specified" |
| **Example** | "Use TypeScript for all new code" - user explicitly stated this |

When users add assumptions via the "Other" option during Phase 2, they default to type `stated` since the user is directly specifying them.

**Sources:** [commands/common-ground/references/assumption-classification.md:12-19](), [commands/common-ground/references/assumption-classification.md:168-179]()

### inferred

Logical conclusions derived from code analysis, configuration files, or project structure.

| Property | Value |
|----------|-------|
| **Evidence** | Code patterns, config files, directory structure |
| **Confidence** | Medium-High |
| **Markers** | "Config shows", "Code uses", "Pattern observed" |
| **Example** | "Project uses ESLint with Airbnb config" - inferred from `.eslintrc.js` |

Inferred assumptions can be verified by examining the source file or pattern that led to the inference.

**Sources:** [commands/common-ground/references/assumption-classification.md:21-29]()

### assumed

Best-practice defaults applied when no explicit configuration or user statement exists.

| Property | Value |
|----------|-------|
| **Evidence** | Industry standards, common conventions |
| **Confidence** | Medium |
| **Markers** | "Best practice", "Common convention", "Typically" |
| **Example** | "Tests should have >80% coverage" - assumed based on industry standard |

These represent reasonable defaults that may not fit every project's needs and should be validated during the Adjust Tiers phase.

**Sources:** [commands/common-ground/references/assumption-classification.md:31-38]()

### uncertain

Gaps or ambiguities requiring clarification before proceeding with dependent work.

| Property | Value |
|----------|-------|
| **Evidence** | None, conflicting, or incomplete signals |
| **Confidence** | Low |
| **Markers** | "Unknown", "Unclear", "Conflicting signals" |
| **Example** | "Legacy browser support required?" - no browserslist found |

During Phase 1 (Surface & Select), uncertain assumptions trigger direct clarifying questions to the user.

**Sources:** [commands/common-ground/references/assumption-classification.md:40-47](), [commands/common-ground/COMMAND.md:91-92]()

---

## Confidence Tiers

### Tier System and Behavioral Implications

Tiers control how Claude acts on assumptions during subsequent work. They can be adjusted by users at any time through the `/common-ground` command.

```mermaid
graph LR
    OPEN["OPEN<br/>Low Confidence<br/>Ask before assuming"]
    WORKING["WORKING<br/>Medium Confidence<br/>Use but flag if contradicted"]
    ESTABLISHED["ESTABLISHED<br/>High Confidence<br/>Treat as premises"]
    
    OPEN -->|"promote<br/>(user confirms)"| WORKING
    WORKING -->|"promote<br/>(user validates)"| ESTABLISHED
    
    ESTABLISHED -->|"demote<br/>(exception noted)"| WORKING
    WORKING -->|"demote<br/>(contradiction found)"| OPEN
```

**Diagram: Confidence Tier Transitions**

**Sources:** [commands/common-ground/references/assumption-classification.md:48-86](), [commands/common-ground/COMMAND.md:106-114]()

### ESTABLISHED (High Confidence)

User-validated facts that Claude treats as premises without re-asking.

| Property | Description |
|----------|-------------|
| **Action** | Act confidently without re-asking |
| **When to use** | User explicitly validated, verified through direct observation, documented in project config |
| **Example** | "TypeScript strict mode enabled" - validated by user AND confirmed in `tsconfig.json` |
| **Behavior** | Claude proceeds confidently, references these as ground truth |

**Sources:** [commands/common-ground/references/assumption-classification.md:54-63](), [docs/COMMON_GROUND.md:105-116]()

### WORKING (Medium Confidence)

Reasonable inferences that should be used as defaults but surfaced if contradicted.

| Property | Description |
|----------|-------------|
| **Action** | Use as basis for work, but flag if contradicted |
| **When to use** | Inferred from code/config patterns, user confirmed informally, no contradicting evidence |
| **Example** | "Prefer functional components over classes" - 95% of codebase uses functional style |
| **Behavior** | Claude uses these but notes "I'm assuming X based on..." when relevant |

**Sources:** [commands/common-ground/references/assumption-classification.md:65-74](), [docs/COMMON_GROUND.md:118-128]()

### OPEN (Low Confidence)

Unvalidated assumptions requiring explicit user input before making dependent decisions.

| Property | Description |
|----------|-------------|
| **Action** | Ask before making decisions based on this |
| **When to use** | Uncertain type assumptions, conflicting signals, high-impact assumption without validation |
| **Example** | "SSR required?" - could be SPA or SSR, architecture depends on answer |
| **Behavior** | Claude asks a clarifying question before proceeding with dependent work |

High-impact assumptions (architecture, security, data handling) should start at OPEN unless strongly evidenced.

**Sources:** [commands/common-ground/references/assumption-classification.md:76-86](), [commands/common-ground/references/assumption-classification.md:125-127](), [docs/COMMON_GROUND.md:130-140]()

---

## Classification Process

### Decision Algorithm

The classification process follows a three-step algorithm during Phase 1 (Surface & Select) of the `/common-ground` command.

```mermaid
flowchart TD
    START["Assumption Identified"]
    
    START --> STEP1["Step 1: Identify Source"]
    
    STEP1 --> SRC_USER{"User<br/>Statement?"}
    STEP1 --> SRC_CONFIG{"Config<br/>File?"}
    STEP1 --> SRC_CODE{"Code<br/>Pattern?"}
    STEP1 --> SRC_CONV{"Convention?"}
    STEP1 --> SRC_NONE{"No Evidence/<br/>Conflicting?"}
    
    SRC_USER --> TYPE_STATED["Type: stated<br/>Initial Tier: ESTABLISHED"]
    SRC_CONFIG --> TYPE_INFERRED1["Type: inferred<br/>Initial Tier: WORKING"]
    SRC_CODE --> TYPE_INFERRED2["Type: inferred<br/>Initial Tier: WORKING"]
    SRC_CONV --> TYPE_ASSUMED["Type: assumed<br/>Initial Tier: WORKING"]
    SRC_NONE --> TYPE_UNCERTAIN["Type: uncertain<br/>Initial Tier: OPEN"]
    
    TYPE_STATED --> STEP2["Step 2: Assess Evidence Strength"]
    TYPE_INFERRED1 --> STEP2
    TYPE_INFERRED2 --> STEP2
    TYPE_ASSUMED --> STEP2
    TYPE_UNCERTAIN --> STEP2
    
    STEP2 --> EVIDENCE_EXPLICIT{"Explicit user<br/>confirmation?"}
    STEP2 --> EVIDENCE_MULTIPLE{"Multiple<br/>corroborating<br/>sources?"}
    STEP2 --> EVIDENCE_SINGLE{"Single source,<br/>no contradictions?"}
    STEP2 --> EVIDENCE_NONE{"No evidence<br/>or conflicting?"}
    
    EVIDENCE_EXPLICIT --> ADJUST_EST["Adjust to ESTABLISHED"]
    EVIDENCE_MULTIPLE --> ADJUST_WORK1["Confirm WORKING"]
    EVIDENCE_SINGLE --> ADJUST_WORK2["Confirm WORKING"]
    EVIDENCE_NONE --> ADJUST_OPEN["Adjust to OPEN"]
    
    ADJUST_EST --> STEP3["Step 3: Consider Impact"]
    ADJUST_WORK1 --> STEP3
    ADJUST_WORK2 --> STEP3
    ADJUST_OPEN --> STEP3
    
    STEP3 --> IMPACT_HIGH{"High impact<br/>decision?"}
    
    IMPACT_HIGH -->|"Yes (architecture,<br/>security, data)"| DEMOTE["Demote to OPEN<br/>unless strongly evidenced"]
    IMPACT_HIGH -->|"No"| KEEP["Keep current tier"]
    
    DEMOTE --> FINAL["Final Classification"]
    KEEP --> FINAL
```

**Diagram: Assumption Classification Algorithm (Phase 1)**

**Sources:** [commands/common-ground/references/assumption-classification.md:101-127]()

### Source-to-Type Mapping

The following table shows typical type and tier assignments based on assumption source:

| Source | Typical Type | Typical Tier | Evidence Location |
|--------|-------------|--------------|-------------------|
| User statement | `stated` | `ESTABLISHED` | Conversation history |
| Config file | `inferred` | `WORKING` | `.eslintrc.js`, `tsconfig.json`, `package.json` |
| Code pattern | `inferred` | `WORKING` | Codebase analysis results |
| Convention | `assumed` | `WORKING` | Industry standards documentation |
| Unknown/gap | `uncertain` | `OPEN` | N/A - absence of evidence |

**Sources:** [commands/common-ground/references/assumption-classification.md:105-114]()

### Classification Examples by Domain

#### Architecture & Tech Stack

| Assumption | Type | Tier | Reasoning |
|------------|------|------|-----------|
| "Uses TypeScript" | `inferred` | `WORKING` | `tsconfig.json` present |
| "React 18 with hooks" | `inferred` | `WORKING` | `package.json` shows `react@18` |
| "No server-side rendering" | `inferred` | `OPEN` | High impact, needs validation |
| "Monorepo structure" | `inferred` | `WORKING` | Multiple `packages/` directories |

**Sources:** [commands/common-ground/references/assumption-classification.md:133-140]()

#### Coding Standards

| Assumption | Type | Tier | Reasoning |
|------------|------|------|-----------|
| "ESLint Airbnb config" | `inferred` | `WORKING` | `.eslintrc` extends `airbnb` |
| "Prettier for formatting" | `inferred` | `WORKING` | `.prettierrc` present |
| "2-space indentation" | `inferred` | `ESTABLISHED` | Consistent across all files |
| "Prefer named exports" | `assumed` | `WORKING` | Convention, not enforced |

**Sources:** [commands/common-ground/references/assumption-classification.md:142-149]()

#### Testing

| Assumption | Type | Tier | Reasoning |
|------------|------|------|-----------|
| "Jest for unit tests" | `inferred` | `WORKING` | `jest.config.js` present |
| "80% coverage target" | `assumed` | `OPEN` | No config found, assumed standard |
| "Integration tests required" | `uncertain` | `OPEN` | Unknown requirement |

**Sources:** [commands/common-ground/references/assumption-classification.md:151-157]()

---

## Data Model and Storage

### Assumption Data Structure

Assumptions are stored in dual format: human-readable markdown and machine-readable JSON.

#### ground.index.json Schema

```json
{
  "version": "1.0",
  "project_id": "github.com/user/repo",
  "project_name": "My Project",
  "created": "2026-01-15T10:00:00Z",
  "last_updated": "2026-01-15T12:30:00Z",
  "next_id": 4,
  "assumptions": [
    {
      "id": "A001",
      "title": "TypeScript Configuration",
      "type": "inferred",
      "tier": "ESTABLISHED",
      "assumption": "TypeScript strict mode with no implicit any",
      "source": "tsconfig.json",
      "validated": "2026-01-15",
      "context": "All new code",
      "created": "2026-01-15T10:30:00Z",
      "history": [
        {
          "date": "2026-01-15T10:30:00Z",
          "action": "created",
          "from_tier": null,
          "to_tier": "WORKING",
          "reason": "Initial discovery"
        },
        {
          "date": "2026-01-15T12:00:00Z",
          "action": "promoted",
          "from_tier": "WORKING",
          "to_tier": "ESTABLISHED",
          "reason": "User validation"
        }
      ]
    }
  ],
  "archived": []
}
```

**Sources:** [commands/common-ground/references/file-management.md:169-207]()

### Field Definitions

| Field | Type | Description | Mutability |
|-------|------|-------------|------------|
| `id` | string | Format: `A{number}` (e.g., A001, A002) | Immutable |
| `title` | string | Short human-readable title | Editable |
| `type` | enum | One of: `stated`, `inferred`, `assumed`, `uncertain` | Immutable |
| `tier` | enum | One of: `ESTABLISHED`, `WORKING`, `OPEN` | Mutable |
| `assumption` | string | Full description of the assumption | Editable |
| `source` | string | Evidence or citation | Editable |
| `validated` | string | ISO date of last validation | Auto-updated |
| `context` | string | When this assumption applies | Editable |
| `history` | array | Audit trail of tier changes | Append-only |

**Sources:** [commands/common-ground/references/file-management.md:210-219](), [commands/common-ground/references/file-management.md:159-166]()

### Storage Location

```mermaid
graph TD
    HOME["~/.claude/common-ground/"]
    
    HOME --> INDEX["index.md<br/>(Global project registry)"]
    HOME --> PROJECT["PROJECT_ID/<br/>(Per-project directory)"]
    
    PROJECT --> GROUND["COMMON-GROUND.md<br/>(Human-readable)"]
    PROJECT --> JSON["ground.index.json<br/>(Machine-readable)"]
    PROJECT --> ARCHIVE["archive/<br/>(Historical versions)"]
    
    ARCHIVE --> TIMESTAMP["TIMESTAMP-REASON.md<br/>(Archived state)"]
```

**Diagram: Common Ground File Structure**

The `project_id` is derived from `git remote get-url origin` (normalized) or falls back to the absolute path with prefix `local/`.

**Sources:** [commands/common-ground/references/file-management.md:8-20](), [commands/common-ground/references/file-management.md:24-57](), [commands/common-ground/COMMAND.md:43-56]()

### Synchronization Rules

| Rule | Description |
|------|-------------|
| Source of Truth | `ground.index.json` is authoritative |
| Generation | `COMMON-GROUND.md` is regenerated from `ground.index.json` on each update |
| Update Strategy | Always write both files atomically |
| Manual Editing | Never manually edit `COMMON-GROUND.md` - use `/common-ground` command |

**Sources:** [commands/common-ground/references/file-management.md:265-269]()

---

## Tier Transition Rules

### Promotion and Demotion Triggers

```mermaid
stateDiagram-v2
    [*] --> OPEN: Initial classification<br/>(uncertain type or<br/>low evidence)
    
    OPEN --> WORKING: User confirms<br/>informally
    
    WORKING --> ESTABLISHED: User explicitly<br/>validates
    
    ESTABLISHED --> WORKING: User notes<br/>exception
    
    WORKING --> OPEN: Contradiction<br/>found in code/config
    
    OPEN --> ARCHIVED: Superseded by<br/>new information
    WORKING --> ARCHIVED: Superseded by<br/>new information
    ESTABLISHED --> ARCHIVED: Superseded by<br/>new information
    
    ARCHIVED --> [*]
```

**Diagram: Assumption Lifecycle State Machine**

**Sources:** [commands/common-ground/references/assumption-classification.md:89-98]()

### Transition Table

| From Tier | To Tier | Trigger | Example |
|-----------|---------|---------|---------|
| `OPEN` | `WORKING` | User confirms informally in conversation | "Yeah, that's right" |
| `WORKING` | `ESTABLISHED` | User explicitly validates | "Yes, that's correct" |
| `ESTABLISHED` | `WORKING` | User notes exception | "Usually but not for legacy endpoints" |
| `WORKING` | `OPEN` | Contradiction found in code/config | Conflicting patterns discovered |
| Any | Archived | Superseded by new information | Requirements changed |

**Sources:** [commands/common-ground/references/assumption-classification.md:91-97]()

---

## Integration with Common Ground Command

### Phase Mapping

The assumption classification system is invoked during the two-phase `/common-ground` workflow:

| Phase | Classification Role | User Interaction |
|-------|---------------------|------------------|
| **Phase 1: Surface & Select** | Identify assumptions and assign initial type/tier | User selects which assumptions to track via `multiSelect` |
| **Phase 2: Adjust Tiers** | Present proposed tiers for user adjustment | User promotes/demotes tiers or adds new assumptions |

**Sources:** [commands/common-ground/COMMAND.md:60-138]()

### AskUserQuestion Integration

During Phase 2, users adjust tiers through the `AskUserQuestion` interface:

```
Question: "Review the confidence tiers. Any adjustments needed?"

Options:
- Accept all proposed tiers
- Promote some to higher confidence
- Demote some to lower confidence
- Add new assumptions
```

When users add new assumptions via "Other", the format is: `{assumption text} [tier] [type]`

**Sources:** [commands/common-ground/COMMAND.md:96-114]()

### File Writing Operations

After Phase 2 completes, the command writes both files:

1. Update `ground.index.json` with new/modified assumptions
2. Regenerate `COMMON-GROUND.md` from the JSON index
3. Update global `index.md` with project counts
4. Append history entries to each modified assumption

**Sources:** [commands/common-ground/COMMAND.md:116-138](), [commands/common-ground/references/file-management.md:232-240]()

---

## Validation and Constraints

### Immutability Rules

The command enforces the following immutability constraints:

| Field | Constraint | Enforcement Location |
|-------|-----------|---------------------|
| `type` | Cannot be changed after creation | [commands/common-ground/COMMAND.md:297]() |
| `id` | Never reused, even after archival | [commands/common-ground/references/file-management.md:160-166]() |
| `history` | Append-only | [commands/common-ground/references/file-management.md:261-263]() |

### Required Actions

```mermaid
graph TB
    MUST_DO["MUST DO"]
    MUST_NOT["MUST NOT DO"]
    
    MUST_DO --> M1["Always identify project<br/>before file operations"]
    MUST_DO --> M2["Use AskUserQuestion for<br/>all interactive selections"]
    MUST_DO --> M3["Preserve assumption type<br/>(audit trail)"]
    MUST_DO --> M4["Write both COMMON-GROUND.md<br/>and ground.index.json"]
    MUST_DO --> M5["Include timestamps for<br/>tracking staleness"]
    
    MUST_NOT --> N1["Assume context without<br/>surfacing assumptions"]
    MUST_NOT --> N2["Allow type changes<br/>(stated/inferred/assumed/uncertain)"]
    MUST_NOT --> N3["Proceed without user<br/>confirmation on tier changes"]
    MUST_NOT --> N4["Overwrite ground file<br/>without preserving history"]
```

**Diagram: Command Constraints**

**Sources:** [commands/common-ground/COMMAND.md:292-309]()

---

# Page: Common Ground Commands

# Common Ground Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/common-ground/COMMAND.md](commands/common-ground/COMMAND.md)
- [commands/common-ground/references/assumption-classification.md](commands/common-ground/references/assumption-classification.md)
- [commands/common-ground/references/file-management.md](commands/common-ground/references/file-management.md)
- [commands/common-ground/references/reasoning-graph.md](commands/common-ground/references/reasoning-graph.md)
- [scripts/update-docs.py](scripts/update-docs.py)

</details>



This document describes the `/common-ground` command interface for surfacing and validating Claude's assumptions about a project. The command operates in four distinct modes controlled by command-line flags, each serving a specific workflow purpose.

For information about assumption types (stated, inferred, assumed, uncertain) and confidence tiers (ESTABLISHED, WORKING, OPEN), see [Assumption Management](#4.1). For detailed information about reasoning graph generation and mermaid diagram conventions, see [Reasoning Graphs](#4.3).

---

## Command Modes

The `/common-ground` command accepts optional flags to determine its operating mode:

| Flag | Mode | Purpose | Output |
|------|------|---------|--------|
| (none) | Default | Surface & Adjust two-phase interactive flow | Creates/updates `COMMON-GROUND.md` and `ground.index.json` |
| `--list` | List | Read-only view of all tracked assumptions | Display grouped by tier |
| `--check` | Check | Quick validation of existing assumptions | Timestamp update or redirect to default flow |
| `--graph` | Graph | Generate mermaid diagram of reasoning structure | Embeds reasoning graph in ground file |

The command uses `AskUserQuestion` tool calls for all interactive selections, presenting options via multiSelect or single-choice formats depending on the operation.

**Sources:** [commands/common-ground/COMMAND.md:18-28]()

---

## Project Identification Flow

Before any file operations, the command determines a unique project identifier used for organizing ground files in the filesystem. This ensures assumptions are tracked per-project even across multiple concurrent projects.

### Project ID Resolution Diagram

```mermaid
flowchart TD
    START["command invoked"] --> GIT_CHECK["git remote get-url origin"]
    GIT_CHECK -->|"success"| PARSE_URL["parse URL"]
    GIT_CHECK -->|"exit code != 0"| PWD["pwd"]
    
    PARSE_URL --> NORMALIZE_URL["normalize URL<br/>- remove https://<br/>- remove .git suffix<br/>- replace : with /"]
    NORMALIZE_URL --> URL_ID["project_id = github.com/user/repo"]
    
    PWD --> NORMALIZE_PATH["normalize path<br/>- prefix with local/<br/>- replace / with -<br/>- remove leading slash"]
    NORMALIZE_PATH --> PATH_ID["project_id = local/home-user-projects-myapp"]
    
    URL_ID --> MKDIR["create ~/.claude/common-ground/{project_id}/"]
    PATH_ID --> MKDIR
    MKDIR --> FILES["ground files stored in project directory"]
```

**Examples:**

| Input | project_id |
|-------|------------|
| `https://github.com/user/repo.git` | `github.com/user/repo` |
| `git@github.com:user/repo.git` | `github.com/user/repo` |
| `/home/user/projects/my-app` | `local/home-user-projects-my-app` |

**Sources:** [commands/common-ground/COMMAND.md:43-56](), [commands/common-ground/references/file-management.md:23-57]()

---

## Default Mode: Surface & Adjust

When invoked without flags, the command executes a two-phase interactive workflow to surface assumptions and adjust their confidence tiers.

### Two-Phase Workflow Diagram

```mermaid
flowchart TD
    START["default mode invoked"] --> PHASE1["PHASE 1: Surface & Select"]
    
    PHASE1 --> ANALYZE["analyze current context<br/>- scan config files<br/>- review conversation<br/>- check existing ground file"]
    ANALYZE --> CLASSIFY["classify assumptions<br/>- assign type<br/>- propose tier"]
    
    CLASSIFY --> ASK_SELECT["AskUserQuestion<br/>multiSelect categories"]
    ASK_SELECT --> CATEGORIES["present grouped options:<br/>- Architecture & Tech Stack<br/>- Coding Standards<br/>- Testing & Quality<br/>- Other/Uncertain"]
    
    CATEGORIES --> UNCERTAIN_CHECK{"any uncertain<br/>items selected?"}
    UNCERTAIN_CHECK -->|"yes"| CLARIFY["ask clarifying questions"]
    UNCERTAIN_CHECK -->|"no"| PHASE2["PHASE 2: Adjust Tiers"]
    CLARIFY --> PHASE2
    
    PHASE2 --> SHOW_SELECTED["show selected assumptions<br/>with proposed tiers"]
    SHOW_SELECTED --> ASK_ADJUST["AskUserQuestion<br/>adjustment options"]
    
    ASK_ADJUST --> ADJUST_OPTIONS["options:<br/>- Accept all<br/>- Promote some<br/>- Demote some<br/>- Add new"]
    
    ADJUST_OPTIONS --> PROCESS["process adjustments<br/>- promotions: OPEN → WORKING → ESTABLISHED<br/>- demotions: reverse<br/>- additions: parse format"]
    
    PROCESS --> WRITE_MD["write ~/.claude/common-ground/{project_id}/COMMON-GROUND.md"]
    WRITE_MD --> WRITE_JSON["write ground.index.json"]
    WRITE_JSON --> UPDATE_INDEX["update global index.md"]
    UPDATE_INDEX --> OUTPUT["output summary"]
```

### Phase 1: Surface & Select

The first phase identifies assumptions from multiple sources and presents them grouped by category for user selection.

**Analysis sources:**
- Configuration files: `tsconfig.json`, `package.json`, `.eslintrc.*`, etc.
- Recent conversation context
- Existing `ground.index.json` (if present)

**Classification:** Each assumption receives a type (`stated`, `inferred`, `assumed`, `uncertain`) and proposed tier (`ESTABLISHED`, `WORKING`, `OPEN`) according to rules in [commands/common-ground/references/assumption-classification.md:8-48]().

**Presentation format:**
```
I've identified assumptions about this project. Which should I track?

Options:
□ Architecture & Tech Stack assumptions
□ Coding Standards assumptions
□ Testing & Quality assumptions
□ Other/Uncertain items
```

**Sources:** [commands/common-ground/COMMAND.md:64-93]()

### Phase 2: Adjust Tiers

After selection, users can adjust confidence tiers before the assumptions are persisted.

**Presentation format:**
```
Review the confidence tiers. Any adjustments needed?

Options:
○ Accept all proposed tiers
○ Promote some to higher confidence
○ Demote some to lower confidence
○ Add new assumptions
```

**Tier transitions:**
- Promotions: `OPEN` → `WORKING` → `ESTABLISHED`
- Demotions: `ESTABLISHED` → `WORKING` → `OPEN`
- New additions: Format `{assumption text} [tier] [type]`

**File writes:**
1. `~/.claude/common-ground/{project_id}/COMMON-GROUND.md` (human-readable)
2. `~/.claude/common-ground/{project_id}/ground.index.json` (machine-readable)
3. `~/.claude/common-ground/index.md` (global registry update)

**Sources:** [commands/common-ground/COMMAND.md:94-138](), [commands/common-ground/references/file-management.md:89-158]()

---

## List Mode (`--list`)

Read-only display of all tracked assumptions, grouped by confidence tier.

### Operation Flow

```mermaid
flowchart LR
    INVOKE["command --list"] --> LOAD["load ground.index.json"]
    LOAD -->|"exists"| PARSE["parse JSON"]
    LOAD -->|"not found"| ERROR["output: no ground file"]
    
    PARSE --> GROUP["group by tier"]
    GROUP --> DISPLAY["display output:<br/>ESTABLISHED (count)<br/>WORKING (count)<br/>OPEN (count)"]
    
    ERROR --> SUGGEST["suggest: run /common-ground"]
```

### Output Format

```
## Common Ground: All Assumptions

**Project:** my-app
**Last Updated:** 2024-01-15T10:30:00Z

### ESTABLISHED (3)
1. A001: TypeScript strict mode - Uses strict: true in tsconfig.json [inferred]
2. A002: React 18 with hooks - package.json shows react@18.2.0 [inferred]
3. A005: Prettier formatting - User confirmed .prettierrc config [stated]

### WORKING (2)
1. A003: ESLint Airbnb config - .eslintrc extends airbnb [inferred]
2. A004: Named exports preferred - Convention observed in codebase [assumed]

### OPEN (1)
1. A006: Server-side rendering - Architecture not confirmed [uncertain]

---
(Read-only view. Run `/common-ground` to modify.)
```

**Sources:** [commands/common-ground/COMMAND.md:142-178]()

---

## Check Mode (`--check`)

Quick validation of existing assumptions without full surfacing workflow. Updates timestamps if valid or redirects to full flow if updates needed.

### Check Mode Decision Tree

```mermaid
flowchart TD
    INVOKE["command --check"] --> LOAD["load ground.index.json"]
    LOAD -->|"not found"| REDIRECT["output: No existing assumptions<br/>redirect to default mode"]
    LOAD -->|"found"| ASK["AskUserQuestion<br/>validation prompt"]
    
    ASK --> OPTIONS["options:<br/>- All still valid<br/>- Some need updates<br/>- Need full review"]
    
    OPTIONS --> VALID["All still valid"]
    OPTIONS --> SOME["Some need updates"]
    OPTIONS --> FULL["Need full review"]
    
    VALID --> TIMESTAMP["update last_validated<br/>in ground.index.json"]
    TIMESTAMP --> CONFIRM["output confirmation"]
    
    SOME --> ASK_WHICH["ask which assumptions"]
    ASK_WHICH --> PHASE2["enter Phase 2<br/>of default flow"]
    
    FULL --> DEFAULT["execute default mode<br/>full surface & adjust"]
```

**Presentation format:**
```
Quick check: Are these assumptions still valid?

Options:
○ All still valid
○ Some need updates
○ Need full review
```

**Sources:** [commands/common-ground/COMMAND.md:181-210]()

---

## Graph Mode (`--graph`)

Generates a mermaid flowchart diagram showing Claude's reasoning structure—decision points, chosen paths, alternatives, and uncertainty nodes. This mode extends the default flow by adding visualization of *how* decisions connect, not just *what* was assumed.

### Graph Mode Flow

```mermaid
flowchart TD
    INVOKE["command --graph"] --> CHECK["check for ground file"]
    CHECK -->|"not found"| DEFAULT["execute default mode first"]
    CHECK -->|"found"| ANALYZE["analyze reasoning structure<br/>behind assumptions"]
    DEFAULT --> ANALYZE
    
    ANALYZE --> IDENTIFY["identify:<br/>- decision points<br/>- chosen paths<br/>- alternatives<br/>- confidence at each node"]
    
    IDENTIFY --> GENERATE["generate mermaid diagram<br/>following conventions"]
    GENERATE --> EMBED["embed in COMMON-GROUND.md<br/>## Reasoning Graph section"]
    EMBED --> OPTIONAL["optionally create<br/>REASONING.mermaid"]
    OPTIONAL --> OUTPUT["output summary"]
```

**Key features:**
- Decision points (diamond nodes) showing forks in reasoning
- Chosen paths (green nodes) indicating high-confidence decisions
- Alternatives (gray nodes) preserving rejected options for context
- Uncertain nodes (orange nodes) flagging low-confidence areas
- Edge labels with weights and source tags (e.g., `"weight: 0.8 [inferred]"`)

**Conversational interaction:**

| User Request | Claude Action |
|--------------|---------------|
| "Expand the {branch} branch" | Regenerate graph with that path elaborated |
| "Why not {alternative}?" | Explain reasoning, potentially adjust weights |
| "I actually want {alternative}" | Update graph with that branch as chosen |
| "What's downstream of {node}?" | Expand that subtree with implementation details |

For detailed mermaid conventions, node types, styling rules, and complete examples, see [Reasoning Graphs](#4.3).

**Sources:** [commands/common-ground/COMMAND.md:213-289](), [commands/common-ground/references/reasoning-graph.md:7-351]()

---

## File System Structure

Ground files are organized in a standardized directory structure within the user's Claude home directory:

### Directory Layout

```mermaid
flowchart TD
    HOME["~/.claude/"] --> CG["common-ground/"]
    
    CG --> INDEX["index.md<br/>(global registry)"]
    CG --> PROJ1["github.com/user/repo/"]
    CG --> PROJ2["local/path-to-project/"]
    
    PROJ1 --> MD1["COMMON-GROUND.md<br/>(human-readable)"]
    PROJ1 --> JSON1["ground.index.json<br/>(machine-readable)"]
    PROJ1 --> ARCHIVE1["archive/<br/>(future)"]
    
    PROJ2 --> MD2["COMMON-GROUND.md"]
    PROJ2 --> JSON2["ground.index.json"]
    PROJ2 --> ARCHIVE2["archive/"]
```

### File Format: ground.index.json

The machine-readable index uses a structured JSON schema:

```json
{
  "version": "1.0",
  "project_id": "github.com/user/repo",
  "project_name": "my-app",
  "created": "2024-01-15T09:00:00Z",
  "last_updated": "2024-01-15T10:30:00Z",
  "next_id": 7,
  "assumptions": [
    {
      "id": "A001",
      "title": "TypeScript strict mode",
      "type": "inferred",
      "tier": "ESTABLISHED",
      "assumption": "Uses strict: true in tsconfig.json",
      "source": "tsconfig.json analysis",
      "validated": "2024-01-15",
      "context": "All TypeScript compilation",
      "created": "2024-01-15T09:00:00Z",
      "history": [
        {
          "date": "2024-01-15T09:00:00Z",
          "action": "created",
          "from_tier": null,
          "to_tier": "WORKING",
          "reason": "Initial discovery"
        },
        {
          "date": "2024-01-15T10:30:00Z",
          "action": "promoted",
          "from_tier": "WORKING",
          "to_tier": "ESTABLISHED",
          "reason": "User confirmed in /common-ground session"
        }
      ]
    }
  ],
  "archived": []
}
```

**Key fields:**
- `next_id`: Sequential counter for assumption IDs (never reused)
- `history`: Immutable audit trail of tier changes
- `type`: Immutable assumption type (preserved for audit trail)
- `tier`: Mutable confidence level (user can adjust)

**Sync rules:**
- `ground.index.json` is the single source of truth
- `COMMON-GROUND.md` is regenerated from index on each update
- Both files updated atomically on every change

**Sources:** [commands/common-ground/references/file-management.md:8-280]()

---

## Interactive Patterns

The command uses consistent patterns for user interaction via the `AskUserQuestion` tool:

| Scenario | Question Type | Options Format | Example |
|----------|--------------|----------------|---------|
| Category selection | multiSelect | Grouped categories | Architecture & Tech Stack □ |
| Tier adjustment | single-choice | Action verbs | ○ Accept all proposed tiers |
| Validation check | single-choice | Status indicators | ○ All still valid |
| Clarification | single-choice or text | Context-specific | ○ SSR required / ○ SPA only |

### Constraint Rules

**MUST DO:**
- Always identify project before file operations via git remote check
- Use `AskUserQuestion` for all interactive selections
- Preserve assumption type (immutable audit trail)
- Write both `COMMON-GROUND.md` and `ground.index.json` atomically
- Include ISO 8601 timestamps for tracking staleness
- When using `--graph`, preserve alternative branches in gray

**MUST NOT DO:**
- Assume context without surfacing assumptions
- Allow type changes after creation (only tier is mutable)
- Proceed without user confirmation on tier changes
- Overwrite ground file without preserving history array
- Generate graphs without first having confirmed assumptions
- Remove alternative branches from graph (preserve for exploration)

**Sources:** [commands/common-ground/COMMAND.md:293-310]()

---

## Version Management Integration

While the `/common-ground` command manages project-specific assumption files, its file formats are validated as part of the repository's quality assurance pipeline. The [scripts/update-docs.py:1-322]() script does not directly modify ground files, but the validation system ensures consistency across the plugin ecosystem.

For information about the overall quality assurance system and validation workflows, see [Quality Assurance](#7).

**Sources:** [scripts/update-docs.py:1-50]()

---

# Page: Reasoning Graphs

# Reasoning Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [commands/common-ground/COMMAND.md](commands/common-ground/COMMAND.md)
- [commands/common-ground/references/assumption-classification.md](commands/common-ground/references/assumption-classification.md)
- [commands/common-ground/references/file-management.md](commands/common-ground/references/file-management.md)
- [commands/common-ground/references/reasoning-graph.md](commands/common-ground/references/reasoning-graph.md)
- [scripts/update-docs.py](scripts/update-docs.py)

</details>



## Purpose and Scope

Reasoning graphs visualize the decision-making structure that led to Claude's current approach on a project. While the Common Ground system tracks *what* assumptions exist (see [Assumption Management](#4.1)), reasoning graphs reveal *how* those assumptions connect through decision points, alternatives considered, and implementation paths taken.

This page documents the `--graph` flag of the `/common-ground` command (see [Common Ground Commands](#4.2) for other modes), the Mermaid diagram conventions used, file storage formats, and conversational graph manipulation patterns.

Sources: [commands/common-ground/COMMAND.md:212-288](), [commands/common-ground/references/reasoning-graph.md:1-351]()

---

## Reasoning Structure vs Assumptions

The Common Ground system maintains two complementary artifacts:

| Artifact | Content | Purpose | File Location |
|----------|---------|---------|---------------|
| `COMMON-GROUND.md` | Validated assumptions organized by confidence tier | The premises Claude operates on | `~/.claude/common-ground/{project_id}/COMMON-GROUND.md` |
| Reasoning Graph | Decision tree showing paths taken and alternatives | The structure connecting decisions | Embedded in `COMMON-GROUND.md` or standalone `REASONING.mermaid` |

**Key distinction:** Assumptions are leaf nodes (conclusions), while the reasoning graph shows the branching decision points that led to those conclusions, including paths not taken.

Sources: [commands/common-ground/references/reasoning-graph.md:8-15]()

---

## Activation via --graph Flag

### Command Invocation

```bash
/common-ground --graph
```

The `--graph` mode executes the following flow:

1. If no ground file exists, runs the default `/common-ground` flow first to surface assumptions
2. Analyzes reasoning structure behind confirmed assumptions
3. Generates Mermaid diagram following conventions in `references/reasoning-graph.md`
4. Embeds diagram in `COMMON-GROUND.md` under `## Reasoning Graph` section
5. Optionally creates standalone `REASONING.mermaid` file if requested

### Flow Diagram: --graph Mode Execution

```mermaid
flowchart TD
    START["User: /common-ground --graph"] --> CHECK{"Ground file exists?"}
    CHECK -->|"No"| DEFAULT["Run default mode<br/>Surface & validate assumptions"]
    CHECK -->|"Yes"| LOAD["Load ground.index.json"]
    DEFAULT --> ANALYZE["Analyze reasoning structure<br/>Decision points & branches"]
    LOAD --> ANALYZE
    ANALYZE --> BUILD["Build decision tree<br/>Map assumptions to paths"]
    BUILD --> MERMAID["Generate Mermaid diagram<br/>Apply styling conventions"]
    MERMAID --> EMBED["Embed in COMMON-GROUND.md<br/>## Reasoning Graph section"]
    EMBED --> OPTIONAL{"Standalone file requested?"}
    OPTIONAL -->|"Yes"| STANDALONE["Write REASONING.mermaid<br/>in project root"]
    OPTIONAL -->|"No"| OUTPUT["Output summary<br/>Node counts, decision points"]
    STANDALONE --> OUTPUT
```

Sources: [commands/common-ground/COMMAND.md:212-288](), [commands/common-ground/references/reasoning-graph.md:133-184]()

---

## Mermaid Diagram Structure

### Node Type Definitions

The reasoning graph uses six node types with distinct shapes and colors (referenced by `style` commands):

| Node Type | Shape | Mermaid Syntax | Color Code | Purpose |
|-----------|-------|----------------|------------|---------|
| Task/Goal | Rectangle | `ROOT["Task: description"]` | Default | Root of reasoning tree |
| Decision Point | Diamond | `D1{"Question?"}` | `#ffcc00` (yellow) | Fork requiring choice |
| Chosen Path | Rectangle | `P1["Path name"]` | `#90EE90` (green) | High confidence, actively used |
| Alternative | Rectangle | `A1["Alternative"]` | `#cccccc` (gray) | Considered but not taken |
| Uncertain | Rectangle | `U1["Uncertain node"]` | `#FFB366` (orange) | Low confidence, needs clarification |
| Implementation | Rectangle | `I1["Concrete detail"]` | `#87CEEB` (blue) | Specific decision/action |

### Node Naming Convention

Node IDs use consistent prefixes to enable conversational references:

| Prefix | Sequence | Example | Usage in Conversation |
|--------|----------|---------|----------------------|
| `ROOT` | Single | `ROOT["Task: Build auth system"]` | "Expand the root task" |
| `D{n}` | Sequential | `D1{"Stateless or stateful?"}` | "Why did D1 choose stateless?" |
| `P{n}` | Sequential | `P1["Stateless JWT"]` | "Show downstream of P1" |
| `A{n}` | Sequential | `A1["Redis sessions"]` | "I want to explore A1" |
| `U{n}` | Sequential | `U1["Token expiry?"]` | "Clarify U1" |
| `I{n}` | Sequential | `I1["15min access token"]` | "What led to I1?" |

Labels are kept under 30 characters, use sentence case, and decision points end with `?`.

Sources: [commands/common-ground/references/reasoning-graph.md:48-58](), [commands/common-ground/references/reasoning-graph.md:109-130]()

---

## Edge Labels and Weights

### Edge Label Format

Edges between nodes include confidence weights and source tags:

```mermaid
flowchart TD
    D1{"Architecture?"} -->|"0.8 [stated]"| P1["Microservices"]
    D1 -->|"0.5 [inferred]"| P2["Monolith"]
    D1 -->|"[uncertain]"| U1["Serverless?"]
    D1 -->|"[alternative]"| A1["SOA"]
```

### Source Tag Mapping

Source tags correspond to assumption types (see [Assumption Management](#4.1)) and indicate typical confidence ranges:

| Tag | Corresponds To | Typical Weight Range | Evidence Source |
|-----|----------------|---------------------|----------------|
| `[stated]` | `stated` assumption | 0.8 - 1.0 | Direct user quote |
| `[inferred]` | `inferred` assumption | 0.6 - 0.8 | Code/config analysis |
| `[assumed]` | `assumed` assumption | 0.5 - 0.7 | Best practice default |
| `[uncertain]` | `uncertain` assumption | 0.2 - 0.5 | No clear evidence |
| `[alternative]` | Non-chosen path | 0.1 - 0.3 | Considered but rejected |

Weights reflect relative confidence and influence tier assignments in `ground.index.json`.

Sources: [commands/common-ground/references/reasoning-graph.md:86-106](), [commands/common-ground/references/assumption-classification.md:8-47]()

---

## Complete Example: Authentication System

### Context

User wants to build authentication. Through conversation, the following is established:
- Production-grade requirement inferred from non-functional requirements
- Stateless architecture assumed based on REST API patterns
- JWT chosen over sessions as working assumption

### Generated Mermaid Graph

```mermaid
flowchart TD
    ROOT["Task: Build authentication system"]
    
    ROOT --> D1{"MVP or Production?"}
    D1 -->|"0.8 [inferred]"| P1["Production-grade"]
    D1 -->|"0.2 [alternative]"| A1["MVP/Prototype"]
    
    P1 --> D2{"Stateless required?"}
    D2 -->|"0.7 [assumed]"| P2["JWT + refresh tokens"]
    D2 -->|"0.3 [uncertain]"| U1["Redis sessions"]
    
    P2 --> I1["Access token: 15min expiry"]
    P2 --> I2["Refresh token: 7 days"]
    P2 --> I3["Token rotation on refresh"]
    
    U1 --> I4["Session in Redis"]
    U1 --> I5["Cookie-based ID"]
    U1 --> D3{"Scaling concern?"}
    D3 -->|"[uncertain]"| U2["Redis cluster needed"]
    D3 -->|"[alternative]"| A2["Single instance OK"]
```

### Node-to-Assumption Mapping

| Node ID | Assumption in ground.index.json | Tier | Type |
|---------|--------------------------------|------|------|
| P1 | "Production security standards apply" | WORKING | inferred |
| P2 | "JWT-based stateless authentication" | WORKING | assumed |
| I1 | "Access tokens expire in 15 minutes" | ESTABLISHED | inferred |
| I2 | "Refresh tokens valid for 7 days" | WORKING | assumed |
| U1 | "Session storage approach uncertain" | OPEN | uncertain |

Sources: [commands/common-ground/references/reasoning-graph.md:186-232]()

---

## File Storage and Embedding

### Storage Location

The reasoning graph is embedded in the main ground file:

```
~/.claude/common-ground/{project_id}/
├── COMMON-GROUND.md          # Human-readable assumptions + graph
├── ground.index.json         # Machine-readable index
└── archive/                  # Future: archived versions
```

### Embedded Format in COMMON-GROUND.md

The graph appears as a markdown section after assumptions:

```markdown
---

## Reasoning Graph

Last generated: 2024-01-15T10:30:00Z

```mermaid
flowchart TD
    ROOT["Task: ..."]
    ...
```

### Graph Legend

| Color | Meaning |
|-------|---------|
| Yellow | Decision point (requires choice) |
| Green | Chosen path (high confidence) |
| Gray | Alternative (not taken) |
| Orange | Uncertain (needs clarification) |
| Blue | Implementation (concrete action) |

---
```

### Standalone File Option

If the user explicitly requests a standalone file:

```markdown
## --graph Complete

**Project:** my-app
**Reasoning Nodes:** 12
**Decision Points:** 3

**Graph embedded in:** ~/.claude/common-ground/github.com-user-my-app/COMMON-GROUND.md
**Standalone file:** ./REASONING.mermaid
```

The standalone `REASONING.mermaid` file contains only the Mermaid diagram code without markdown wrappers.

Sources: [commands/common-ground/references/reasoning-graph.md:235-288](), [commands/common-ground/references/file-management.md:10-21]()

---

## Conversational Interaction Patterns

Since Mermaid graphs are text-based, manipulation happens through natural language commands that trigger regeneration:

### Expansion Pattern

```mermaid
flowchart LR
    USER["User: Expand the MVP branch"] --> FIND["Find A1 node<br/>(MVP/Prototype)"]
    FIND --> ADD["Add downstream<br/>decision nodes"]
    ADD --> REGEN["Regenerate graph<br/>with expanded subtree"]
    REGEN --> OUTPUT["Show updated graph<br/>+ explain new nodes"]
```

**User says:** "Expand the MVP branch"

**Claude action:**
1. Locate `A1["MVP/Prototype"]` node
2. Generate downstream decisions for that alternative path
3. Regenerate full graph with expanded subtree
4. Update `COMMON-GROUND.md` with new version

### Path Switching Pattern

**User says:** "I actually want Redis sessions"

**Claude action:**
1. Swap styling: `U1` changes from orange to green
2. Update edge weights (increase `U1` edge, decrease `P2` edge)
3. Expand `U1` subtree with implementation details
4. Update corresponding assumptions in `ground.index.json` to reflect new path

### Detail Exploration Pattern

**User says:** "What's downstream of token rotation?"

**Claude action:**
1. Find `I3["Token rotation on refresh"]` node
2. Add child implementation nodes (e.g., `I6["Store hash in DB"]`, `I7["Invalidate old token"]`)
3. Regenerate with expanded leaf nodes

### Supported Commands

| User Request | Graph Manipulation | Files Updated |
|--------------|-------------------|---------------|
| "Expand the {branch} branch" | Add downstream nodes to specified branch | `COMMON-GROUND.md` |
| "Why not {alternative}?" | Explain reasoning, optionally adjust weights | None (explanation only) |
| "I want {alternative}" | Swap branch colors, update assumptions | `COMMON-GROUND.md`, `ground.index.json` |
| "What's downstream of {node}?" | Expand subtree detail | `COMMON-GROUND.md` |
| "Simplify the graph" | Collapse implementation nodes | `COMMON-GROUND.md` |
| "Show alternatives to {decision}" | Highlight alternative branches | None (visual emphasis) |

Sources: [commands/common-ground/COMMAND.md:255-267](), [commands/common-ground/references/reasoning-graph.md:290-318]()

---

## Graph Generation Process

### Step-by-Step Construction

```mermaid
flowchart TD
    S1["Step 1: Identify root task<br/>Extract main goal from conversation"]
    S2["Step 2: Map major decisions<br/>Trace back from each assumption"]
    S3["Step 3: Build decision tree<br/>Connect decisions hierarchically"]
    S4["Step 4: Add leaf implementations<br/>Concrete ESTABLISHED assumptions"]
    S5["Step 5: Mark uncertainty<br/>Flag OPEN assumptions"]
    S6["Step 6: Apply styling<br/>Color-code by node type"]
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> OUTPUT["Complete Mermaid diagram"]
```

### Tracing Logic: Assumptions to Graph Nodes

For each assumption in `ground.index.json`:

1. **Identify decision point:** What question led to this assumption?
   - Example: Assumption "JWT access tokens" → Decision "Stateless or stateful?"

2. **Map alternatives:** What other options existed?
   - Example: "Redis sessions", "Database sessions"

3. **Determine hierarchy:** Is this a top-level architectural decision or implementation detail?
   - Architecture decisions → Near root (D1, D2)
   - Implementation details → Leaf nodes (I1, I2, I3)

4. **Assign node type:**
   - ESTABLISHED assumption → Implementation node (blue)
   - WORKING assumption → Chosen path node (green)
   - OPEN assumption → Uncertain node (orange)
   - Non-chosen alternative → Alternative node (gray)

Sources: [commands/common-ground/references/reasoning-graph.md:133-184]()

---

## Regeneration Triggers

The graph is automatically regenerated when assumptions change:

| Trigger Event | Graph Update Action | Example |
|--------------|---------------------|---------|
| Assumption promoted | Change node color to green | OPEN → WORKING: U1 becomes green |
| Assumption demoted | Change node color to orange | ESTABLISHED → WORKING: P1 becomes orange |
| New assumption added | Add branch or leaf node | User validates new path → Add I4 node |
| Alternative explored | Expand grayed branch | User asks "Why not X?" → Expand A1 subtree |
| User requests expansion | Add subtree detail | "Show downstream" → Add child nodes |
| Assumption archived | Gray out node, preserve in graph | Move to `archived[]` → Node becomes gray |

**Preservation rule:** Alternatives are never removed from the graph, only grayed out. This maintains full decision context for future reference.

Sources: [commands/common-ground/references/reasoning-graph.md:338-350](), [commands/common-ground/COMMAND.md:300-309]()

---

## Validation Rules

### Required Graph Elements

The validation logic in the `/common-ground --graph` implementation enforces:

| Requirement | Check | Error if Violated |
|-------------|-------|-------------------|
| Single root | Exactly one `ROOT` node exists | "Graph must have exactly one ROOT node" |
| Decision points | At least one diamond node `D{n}` | "Graph must contain decision points" |
| Complete styling | All nodes have style definitions | "Missing style for node {id}" |
| Labeled edges | Decision edges have weights or tags | "Unlabeled edge from {from} to {to}" |
| No orphans | All nodes connect to root via path | "Orphan node detected: {id}" |
| No cycles | Tree structure maintained | "Cycle detected involving {nodes}" |

### Styling Validation

After node definitions, style blocks must be present:

```mermaid
flowchart TD
    D1{"Question?"}
    P1["Path"]
    
    %% Required: style definitions
    style D1 fill:#ffcc00,stroke:#333
    style P1 fill:#90EE90,stroke:#333
```

Missing style definitions prevent graph embedding in `COMMON-GROUND.md`.

Sources: [commands/common-ground/references/reasoning-graph.md:320-335]()

---

## Integration with ground.index.json

### Bidirectional Relationship

The reasoning graph and `ground.index.json` maintain a bidirectional relationship:

**From index to graph:**
- Each assumption's `type` field maps to edge source tag (`[stated]`, `[inferred]`, etc.)
- Each assumption's `tier` field determines node color (ESTABLISHED→green, OPEN→orange)
- Assumption `context` field informs branch labels

**From graph to index:**
- Node color changes trigger tier updates in JSON
- Branch selections update assumption `validated` timestamps
- Graph expansions may prompt new assumption additions

### Data Flow Diagram

```mermaid
flowchart LR
    JSON["ground.index.json<br/>assumptions array"]
    GRAPH["Reasoning Graph<br/>Mermaid diagram"]
    
    JSON -->|"type → edge tag<br/>tier → node color"| GRAPH
    GRAPH -->|"color change → tier update<br/>expansion → new assumption"| JSON
    
    USER["User interaction<br/>conversational commands"]
    USER -->|"path switch<br/>expansion request"| GRAPH
    GRAPH -->|"regenerate<br/>update COMMON-GROUND.md"| OUTPUT["Updated files"]
    JSON -->|"update timestamps<br/>modify tiers"| OUTPUT
```

### Example: Switching Paths Updates Both

**User:** "I want Redis sessions instead of JWT"

1. **Graph update:** Node `U1` changes from orange to green, `P2` changes from green to gray
2. **JSON update:** Assumption "JWT-based authentication" tier changes from WORKING to OPEN
3. **JSON update:** New assumption "Redis session storage" added with WORKING tier
4. **File write:** Both `COMMON-GROUND.md` (with updated graph) and `ground.index.json` written

Sources: [commands/common-ground/references/file-management.md:169-207](), [commands/common-ground/COMMAND.md:255-267]()

---

## Output Summary Format

After generating the graph, the command outputs a summary:

```
## --graph Complete

**Project:** github.com/user/my-app
**Reasoning Nodes:** 15
**Decision Points:** 4

### Graph Summary
- Root: Task: Build authentication system
- Major Decisions: 4 (stateless, token strategy, expiry, rotation)
- Open Questions: 2 nodes with uncertain status

**Graph embedded in:** ~/.claude/common-ground/github.com-user-my-app/COMMON-GROUND.md

Run /common-ground --list to view assumptions.
Run /common-ground --graph to regenerate after changes.
```

The summary includes:
- Total node count across all types
- Decision point count (diamond nodes)
- Open question count (orange nodes)
- Root task description
- File path for reference

Sources: [commands/common-ground/COMMAND.md:269-286]()

---

# Page: Plugin Distribution

# Plugin Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



## Purpose and Scope

This document explains how the fullstack-dev-skills plugin is packaged, distributed, and installed across AI agents. It covers the two-layer packaging architecture (marketplace and plugin definitions), the marketplace distribution system, agent compatibility via the Agent Skills specification, and the four installation methods available to users.

For details on the plugin definition file structure and metadata fields, see [Plugin Definition Files](#5.1). For a comprehensive list of compatible agents and their installation locations, see [Agent Compatibility](#5.2). For step-by-step installation instructions, see [Installation Methods](#5.3).

---

## Two-Layer Packaging Architecture

The plugin uses a two-layer architecture where `marketplace.json` defines the marketplace-level metadata and can contain multiple plugins, while `plugin.json` defines the individual plugin's structure.

```mermaid
graph TB
    subgraph "Repository Root"
        README["README.md"]
        SKILLS["skills/<br/>66 skill directories"]
        COMMANDS["commands/<br/>9 workflow commands"]
    end
    
    subgraph ".claude-plugin/"
        MARKET["marketplace.json<br/>Marketplace Layer"]
        PLUGIN["plugin.json<br/>Plugin Layer"]
    end
    
    subgraph "Marketplace Entry"
        NAME["name: fullstack-dev-skills"]
        OWNER["owner: jeffallan"]
        META["metadata:<br/>description, version"]
        PLUGINS["plugins: [...]"]
    end
    
    subgraph "Plugin Entry"
        PNAME["name: fullstack-dev-skills"]
        VER["version: 0.4.7"]
        DESC["description: 66 skills..."]
        AUTHOR["author: jeffallan"]
        PATHS["skills: ./skills/<br/>commands: ./commands/"]
    end
    
    MARKET --> NAME
    MARKET --> OWNER
    MARKET --> META
    MARKET --> PLUGINS
    
    PLUGINS --> PLUGIN
    
    PLUGIN --> PNAME
    PLUGIN --> VER
    PLUGIN --> DESC
    PLUGIN --> AUTHOR
    PLUGIN --> PATHS
    
    PATHS --> SKILLS
    PATHS --> COMMANDS
```

**Marketplace Layer Structure**

The marketplace layer at [.claude-plugin/marketplace.json:1-87]() defines:
- Marketplace owner (`jeffallan`)
- Top-level metadata (description, version)
- Array of plugins contained in this marketplace
- Each plugin's source path relative to repository root

**Plugin Layer Structure**

The plugin layer at [.claude-plugin/plugin.json:1-64]() defines:
- Plugin-specific metadata (name, version, description)
- Author information
- Repository and license
- Keywords for discoverability
- Relative paths to `skills/` and `commands/` directories

**Relationship Between Layers**

| Field | marketplace.json | plugin.json | Synchronized |
|-------|------------------|-------------|--------------|
| `version` | Line 8 | Line 3 | Yes (via update-docs.py) |
| `description` | Line 7 (short) | Line 4 (detailed) | No |
| `name` | Line 2, 12 | Line 2 | Yes (always identical) |
| `keywords` | Line 23-72 | Line 11-60 | Yes (duplicated) |
| `skills` path | Line 83 | Line 62 | Yes (both `./skills/`) |
| `commands` path | Line 84 | Line 63 | Yes (both `./commands/`) |

Sources: [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64]()

---

## Marketplace Distribution Model

The plugin is distributed through GitHub as a marketplace that agents can install from.

```mermaid
graph LR
    subgraph "Source Repository"
        REPO["github.com/jeffallan/<br/>claude-skills"]
        RELEASE["Git Tags<br/>v0.4.7"]
    end
    
    subgraph "Agent Plugin System"
        MCACHE["~/.claude/plugins/<br/>marketplaces/jeffallan/<br/>claude-skills/"]
        PCACHE["~/.claude/plugins/<br/>cache/jeffallan/<br/>fullstack-dev-skills/<br/>0.4.7/"]
        INSTALLED["~/.claude/plugins/<br/>installed_plugins.json"]
    end
    
    subgraph "User Commands"
        ADD["/plugin marketplace add<br/>jeffallan/claude-skills"]
        INSTALL["/plugin install<br/>fullstack-dev-skills@jeffallan"]
    end
    
    ADD -->|"git clone"| MCACHE
    INSTALL -->|"copy snapshot"| PCACHE
    PCACHE --> INSTALLED
    REPO --> MCACHE
    RELEASE --> PCACHE
```

**Distribution Flow**

1. **Marketplace Registration**: User runs `/plugin marketplace add jeffallan/claude-skills`
2. **Git Clone**: Agent clones repository to `~/.claude/plugins/marketplaces/jeffallan/claude-skills/`
3. **Plugin Discovery**: Agent reads [.claude-plugin/marketplace.json:10-86]() to find available plugins
4. **Installation**: User runs `/plugin install fullstack-dev-skills@jeffallan`
5. **Snapshot Creation**: Agent copies clean snapshot from marketplace to `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`
6. **Load**: Agent loads plugin content from cache directory at session start

**Key Directories**

| Directory | Purpose | Managed By |
|-----------|---------|------------|
| `~/.claude/plugins/marketplaces/<owner>/<repo>/` | Git clone of marketplace repository | Agent (auto-updated) |
| `~/.claude/plugins/cache/<owner>/<plugin>/<version>/` | Installed snapshot (what CLI loads) | Agent (clean copy) |
| Working copy (e.g., `~/projects/claude-skills/`) | Local development | User (manual git operations) |

Sources: [docs/local_skill_development.md:16-28]()

---

## Agent Skills Specification Compliance

The plugin follows the [Agent Skills specification](https://agentskills.io/specification), an open standard for packaging reusable AI agent capabilities. This ensures portability across any agent that implements the specification.

```mermaid
graph TB
    subgraph "Agent Skills Specification"
        SPEC["agentskills.io/specification"]
        STRUCT["Directory Structure:<br/>skills/ and commands/"]
        META["Metadata Format:<br/>YAML frontmatter"]
        DISC["Discovery Mechanism:<br/>Trigger matching"]
    end
    
    subgraph "fullstack-dev-skills Plugin"
        PJSON["plugin.json<br/>skills: ./skills/<br/>commands: ./commands/"]
        SKILLS66["66 skills/<br/>SKILL.md with YAML"]
        COMMANDS9["9 commands/<br/>COMMAND.md with YAML"]
    end
    
    subgraph "Compatible Agents (15+)"
        CLAUDE["Claude Code<br/>Anthropic"]
        COPILOT["GitHub Copilot<br/>Microsoft"]
        CURSOR["Cursor IDE"]
        GOOSE["Goose<br/>Block"]
        ROO["Roo Code<br/>VS Code"]
        AMP["Amp<br/>Sourcegraph"]
        MORE["...10 more agents"]
    end
    
    SPEC --> STRUCT
    SPEC --> META
    SPEC --> DISC
    
    STRUCT --> PJSON
    META --> SKILLS66
    META --> COMMANDS9
    DISC --> SKILLS66
    
    PJSON --> CLAUDE
    PJSON --> COPILOT
    PJSON --> CURSOR
    PJSON --> GOOSE
    PJSON --> ROO
    PJSON --> AMP
    PJSON --> MORE
```

**Specification Compliance Requirements**

| Requirement | Implementation | Location |
|-------------|----------------|----------|
| Plugin definition file | `plugin.json` with required fields | [.claude-plugin/plugin.json:1-64]() |
| Skills directory | `./skills/` with subdirectories per skill | Line 62 |
| Commands directory | `./commands/` with command definitions | Line 63 |
| Skill metadata | YAML frontmatter with triggers, role, scope | Each `skills/*/SKILL.md` |
| Command metadata | YAML frontmatter with name, description | Each `commands/*/COMMAND.md` |

**Compatible Agents List**

From [docs/SUPPORTED_AGENTS.md:7-19]():

| Agent | Developer | Type | Status |
|-------|-----------|------|--------|
| Claude Code | Anthropic | CLI | Native support |
| GitHub Copilot | Microsoft/GitHub | VS Code, CLI | Agent Skills in VS Code |
| Cursor | Cursor | IDE | Cursor Skills |
| Goose | Block | CLI, Desktop | Goose Docs |
| Roo Code | Roo Code Inc | VS Code | Roo Skills |
| Amp | Sourcegraph | CLI, VS Code | Amp Skills |
| Gemini CLI | Google | CLI | Gemini Skills |
| Letta | Letta AI | CLI | Letta Skills |
| Codex CLI | OpenAI | CLI | Codex Skills |
| OpenCode | OpenCode AI | CLI | OpenCode Skills |
| AdaL CLI | SylphAI | CLI | AdaL Skills |

Sources: [docs/SUPPORTED_AGENTS.md:1-48](), [.claude-plugin/plugin.json:1-64]()

---

## Installation Methods

Users can install the plugin through four methods, each suited to different use cases.

### Method 1: Marketplace Installation (Recommended)

```bash
# Step 1: Add the marketplace
/plugin marketplace add jeffallan/claude-skills

# Step 2: Install the plugin
/plugin install fullstack-dev-skills@jeffallan
```

**Installation Path**: `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`

**Advantages**:
- Automatic updates when new versions are released
- Clean installation with no development artifacts
- Managed by the agent's plugin system

### Method 2: Direct GitHub Installation

```bash
# Install directly from GitHub URL
/plugin install https://github.com/jeffallan/claude-skills
```

**Installation Path**: Same cache directory structure

**Use Case**: One-time installation without adding marketplace

### Method 3: Local Development Symlink

For contributors modifying skills or testing changes:

```bash
# Using Makefile (recommended)
make dev-link      # Create symlink to working copy
# ... make changes, restart agent to test ...
make dev-unlink    # Restore released version
```

**Manual Symlink Process** from [docs/local_skill_development.md:54-76]():

```bash
# Step 1: Backup cached version
mv ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7 \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7.bak

# Step 2: Create symlink to working copy
ln -s /path/to/your/working/copy \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7

# Step 3: Restart agent to load changes
```

**Development Workflow**:
1. Edit files in working copy
2. Restart agent (no hot-reload; plugins load at session start)
3. Test changes
4. Iterate

**Reverting to Released Version**:
```bash
rm ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7
mv ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7.bak \
   ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7
```

**Important Caveats** from [docs/local_skill_development.md:106-125]():
- Agent auto-updates may replace the symlink with a fresh cache copy
- Working copy includes `.git/`, IDE files, uncommitted work (generally harmless)
- Must restart agent after every change (no hot-reload)

### Method 4: skills.sh Script (Legacy)

Some agents support the `skills.sh` script for installation:

```bash
curl -sL https://raw.githubusercontent.com/jeffallan/claude-skills/main/scripts/skills.sh | bash
```

**Not Recommended**: Use marketplace installation instead for better version management.

Sources: [docs/local_skill_development.md:1-161](), [site/src/content/docs/index.mdx:34-44]()

---

## Distribution Flow Diagram

```mermaid
graph TB
    subgraph "Development"
        DEV["Developer<br/>Commits & Tags"]
        GH["GitHub Repository<br/>jeffallan/claude-skills"]
        REL["Release Workflow<br/>.github/workflows/release.yml"]
    end
    
    subgraph "Version Synchronization"
        VER["version.json<br/>Single Source of Truth"]
        UPD["update-docs.py<br/>Sync to 7+ files"]
        MJSON["marketplace.json:8"]
        PJSON["plugin.json:3"]
        README["README.md"]
    end
    
    subgraph "Distribution Channels"
        MARKET["Plugin Marketplace<br/>jeffallan/claude-skills"]
        SITE["Documentation Site<br/>jeffallan.github.io/<br/>claude-skills"]
    end
    
    subgraph "Agent Installation"
        CACHE["~/.claude/plugins/cache/<br/>jeffallan/<br/>fullstack-dev-skills/0.4.7/"]
        SESSION["Agent Session<br/>Loads at Start"]
    end
    
    subgraph "User Experience"
        USER["User invokes:<br/>/use nextjs-expert<br/>/project:planning:create-epic-plan"]
        LOAD["Agent loads:<br/>skills/nextjs-expert/SKILL.md<br/>commands/planning/create-epic-plan/COMMAND.md"]
    end
    
    DEV --> GH
    GH --> REL
    REL --> VER
    
    VER --> UPD
    UPD --> MJSON
    UPD --> PJSON
    UPD --> README
    
    MJSON --> MARKET
    PJSON --> MARKET
    GH --> MARKET
    
    REL --> SITE
    
    MARKET -->|"/plugin install"| CACHE
    CACHE --> SESSION
    SESSION --> LOAD
    USER --> LOAD
```

**Version Synchronization Process**

When a new version is released, [scripts/update-docs.py]() synchronizes the version number from `version.json` to:
1. `.claude-plugin/marketplace.json` (line 8)
2. `.claude-plugin/plugin.json` (line 3)
3. `README.md`
4. `QUICKSTART.md`
5. `ROADMAP.md`
6. `docs/social-preview.html`
7. Documentation site pages

This ensures consistency across all distribution artifacts and prevents version drift.

**Skill/Command Loading**

At runtime, when a user invokes a skill (explicitly via `/use nextjs-expert` or implicitly via trigger matching) or command (via `/project:planning:create-epic-plan`), the agent:
1. Reads from `~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/`
2. Locates `skills/nextjs-expert/SKILL.md` or `commands/planning/create-epic-plan/COMMAND.md`
3. Parses YAML frontmatter for metadata
4. Loads skill/command content into context
5. Routes to reference files if keywords match (skills only)

Sources: [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64](), [docs/local_skill_development.md:16-28]()

---

## Plugin Cache Structure

The installed plugin has a specific directory structure that agents recognize:

```
~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.7/
├── .claude-plugin/
│   ├── plugin.json                    # Plugin metadata
│   └── marketplace.json               # Marketplace metadata (copied for reference)
├── skills/
│   ├── python-expert/
│   │   ├── SKILL.md                   # Skill core (80-100 lines)
│   │   └── references/                # Deep references (100-600 lines each)
│   │       ├── async-patterns.md
│   │       ├── testing.md
│   │       └── performance.md
│   ├── nextjs-expert/
│   │   ├── SKILL.md
│   │   └── references/
│   └── ... (64 more skills)
├── commands/
│   ├── planning/
│   │   └── create-epic-plan/
│   │       └── COMMAND.md             # Workflow command definition
│   ├── execution/
│   │   ├── execute-ticket/
│   │   └── complete-ticket/
│   └── ... (7 more command groups)
├── README.md                          # Repository documentation
└── version.json                       # Version metadata (not used by agent)
```

**Key Files Loaded by Agents**:
- `plugin.json`: Read to discover skills and commands directories
- `skills/*/SKILL.md`: Loaded when skill is activated
- `skills/*/references/*.md`: Loaded on-demand when routing keywords match
- `commands/**/COMMAND.md`: Loaded when command is invoked

**Files Not Loaded**:
- `.git/` (excluded from cache, only in marketplace clone)
- `docs/` (documentation, not runtime content)
- `scripts/` (development tooling)
- `site/` (documentation site source)
- `.github/` (CI/CD workflows)

Sources: [.claude-plugin/plugin.json:62-63](), [docs/local_skill_development.md:16-28]()

---

## Auto-Update Behavior

Agents may periodically check for plugin updates and auto-update marketplace clones.

**Update Trigger**: Typically when agent detects new version tag in GitHub repository

**Update Process**:
1. Agent performs `git pull` in `~/.claude/plugins/marketplaces/jeffallan/claude-skills/`
2. Agent checks if new version exists in `marketplace.json`
3. If version differs from installed, prompts user to upgrade
4. User confirms: Agent creates new cache directory with new version number
5. Agent updates `installed_plugins.json` with new version

**Impact on Local Development Symlinks** from [docs/local_skill_development.md:106-112]():
- Auto-update may **replace symlink with fresh cache copy**, breaking local development
- Auto-update may **write into symlinked directory** (i.e., into your working copy)
- Check and re-create symlink if it stops working unexpectedly

**Disabling Auto-Updates**: Varies by agent; consult agent-specific documentation.

Sources: [docs/local_skill_development.md:106-125]()

---

# Page: Plugin Definition Files

# Plugin Definition Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)

</details>



This page documents the structure and content of the two JSON definition files that enable plugin distribution: `plugin.json` and `marketplace.json`. These files define plugin metadata, capabilities, and packaging for consumption by AI agents and plugin marketplaces.

For information about installing plugins from these definitions, see [Installation Methods](#5.3). For details on which agents support these formats, see [Agent Compatibility](#5.2).

## Overview

The plugin uses two related JSON files for distribution:

| File | Location | Purpose | Primary Consumer |
|------|----------|---------|------------------|
| `plugin.json` | [.claude-plugin/plugin.json:1-64]() | Direct plugin definition | AI agents |
| `marketplace.json` | [.claude-plugin/marketplace.json:1-87]() | Marketplace wrapper | Plugin repositories |

Both files are automatically synchronized with [version.json](version.json:1-9)() by [scripts/update-docs.py]() to maintain consistency across the repository.

## File Relationship Architecture

```mermaid
graph TB
    subgraph "Version Management"
        VER["version.json<br/>(Single Source of Truth)"]
    end
    
    subgraph ".claude-plugin Directory"
        PLUGIN["plugin.json<br/>(Agent-Consumable)"]
        MARKET["marketplace.json<br/>(Repository Format)"]
    end
    
    subgraph "Content"
        SKILLS["skills/ directory<br/>(66 SKILL.md files)"]
        COMMANDS["commands/ directory<br/>(9 workflow commands)"]
    end
    
    subgraph "Distribution Channels"
        AGENTS["AI Agents<br/>(Claude, Copilot, Cursor)"]
        GHMARKET["GitHub Marketplace<br/>(jeffallan/claude-skills)"]
    end
    
    VER -->|"update-docs.py<br/>syncs version"| PLUGIN
    VER -->|"update-docs.py<br/>syncs version"| MARKET
    
    PLUGIN -->|"references via<br/>skills field"| SKILLS
    PLUGIN -->|"references via<br/>commands field"| COMMANDS
    
    MARKET -->|"contains plugin<br/>definition"| PLUGIN
    MARKET -->|"source: ./"| SKILLS
    MARKET -->|"source: ./"| COMMANDS
    
    PLUGIN -->|"direct installation"| AGENTS
    MARKET -->|"marketplace listing"| GHMARKET
    GHMARKET -->|"agent queries"| AGENTS
    
```

**Sources:** [.claude-plugin/plugin.json:1-64](), [.claude-plugin/marketplace.json:1-87]()

## plugin.json Structure

The `plugin.json` file follows the Agent Skills specification format and is directly consumed by AI agents when the plugin is installed.

### Core Metadata Fields

| Field | Type | Required | Purpose |
|-------|------|----------|---------|
| `name` | string | Yes | Plugin identifier (kebab-case) |
| `version` | string | Yes | Semantic version (synced from version.json) |
| `description` | string | Yes | Full plugin description with capability summary |
| `author` | object | Yes | Author details (`name`, `email`) |
| `license` | string | Yes | SPDX license identifier |
| `repository` | string | Yes | GitHub repository URL |
| `keywords` | array | Yes | Searchable keywords for discovery |
| `skills` | string | Yes | Relative path to skills directory |
| `commands` | string | Yes | Relative path to commands directory |

**Example from [.claude-plugin/plugin.json:1-12]():**

```json
{
  "name": "fullstack-dev-skills",
  "version": "0.4.7",
  "description": "Comprehensive skill pack with 66 specialized skills...",
  "author": {
    "name": "jeffallan",
    "email": "github@jeffallan"
  },
  "license": "MIT",
  "repository": "https://github.com/jeffallan/claude-skills"
}
```

### Description Field Format

The `description` field ([.claude-plugin/plugin.json:4]()) follows a specific pattern to maximize discoverability:

```
<Summary> with <Count> specialized skills for <Audience>: <Enumeration>. Features <Key Benefits>.
```

This structure enables:
- **Capability enumeration**: Lists all 66 skills by category
- **Architecture highlight**: Mentions "progressive disclosure architecture"
- **Performance metric**: Claims "50% faster loading"

**Sources:** [.claude-plugin/plugin.json:1-64]()

### Keywords Array

The `keywords` field ([.claude-plugin/plugin.json:11-60]()) contains 50 searchable terms across multiple categories:

```mermaid
graph LR
    subgraph "Keywords (50 total)"
        BASE["claude-skill<br/>claude-code<br/>fullstack"]
        LANGS["12 Languages<br/>(typescript, python,<br/>go, rust, etc)"]
        FRAME["10+ Frameworks<br/>(react, nestjs,<br/>django, etc)"]
        INFRA["Infrastructure<br/>(kubernetes,<br/>terraform)"]
        WORKFLOW["Project Mgmt<br/>(epic-planning,<br/>jira, retrospectives)"]
    end
    
    BASE --> LANGS
    BASE --> FRAME
    BASE --> INFRA
    BASE --> WORKFLOW
```

**Sources:** [.claude-plugin/plugin.json:11-60]()

### Directory References

The `skills` and `commands` fields ([.claude-plugin/plugin.json:62-63]()) use relative paths from the plugin root:

```json
{
  "skills": "./skills/",
  "commands": "./commands/"
}
```

These paths must resolve to directories containing:
- **skills/**: 66 SKILL.md files organized by domain subdirectories
- **commands/**: 9 workflow command markdown files

The agent loads these directories at runtime based on trigger matching and explicit invocations.

**Sources:** [.claude-plugin/plugin.json:62-63]()

## marketplace.json Structure

The `marketplace.json` file ([.claude-plugin/marketplace.json:1-87]()) wraps plugin definitions in a marketplace-compatible format that supports multi-plugin repositories.

### Top-Level Structure

```mermaid
graph TB
    subgraph "marketplace.json Root"
        ROOT["marketplace.json"]
        NAME["name: fullstack-dev-skills"]
        OWNER["owner.name: jeffallan"]
        META["metadata object"]
        PLUGINS["plugins array"]
    end
    
    subgraph "metadata object"
        DESC["description: Comprehensive skill pack..."]
        VER["version: 0.4.7"]
    end
    
    subgraph "plugins[0] object"
        PNAME["name: fullstack-dev-skills"]
        SOURCE["source: ./"]
        PDESC["description: 66 specialized skills..."]
        PVER["version: 0.4.7"]
        AUTHOR["author object"]
        PKEYWORDS["keywords array (50 items)"]
        CATEGORY["category: development"]
        TAGS["tags array"]
        SKILLS["skills: ./skills/"]
        COMMANDS["commands: ./commands/"]
    end
    
    ROOT --> NAME
    ROOT --> OWNER
    ROOT --> META
    ROOT --> PLUGINS
    
    META --> DESC
    META --> VER
    
    PLUGINS --> PNAME
    PLUGINS --> SOURCE
    PLUGINS --> PDESC
    PLUGINS --> PVER
    PLUGINS --> AUTHOR
    PLUGINS --> PKEYWORDS
    PLUGINS --> CATEGORY
    PLUGINS --> TAGS
    PLUGINS --> SKILLS
    PLUGINS --> COMMANDS
```

**Sources:** [.claude-plugin/marketplace.json:1-87]()

### Marketplace-Specific Fields

The marketplace format includes additional fields not present in `plugin.json`:

| Field | Location | Purpose |
|-------|----------|---------|
| `owner.name` | [.claude-plugin/marketplace.json:3-5]() | Repository owner identifier |
| `metadata` | [.claude-plugin/marketplace.json:6-9]() | Top-level summary (description, version) |
| `plugins` | [.claude-plugin/marketplace.json:10-86]() | Array of plugin definitions |
| `plugins[].source` | [.claude-plugin/marketplace.json:13]() | Relative path to plugin root |
| `plugins[].category` | [.claude-plugin/marketplace.json:74]() | Marketplace categorization |
| `plugins[].tags` | [.claude-plugin/marketplace.json:75-82]() | Simplified tag set (6 tags) |

### Plugin Array Structure

The `plugins` array ([.claude-plugin/marketplace.json:10-86]()) can contain multiple plugin definitions, enabling a single repository to distribute several plugins. For this repository, it contains one entry:

```json
{
  "plugins": [
    {
      "name": "fullstack-dev-skills",
      "source": "./",
      "description": "66 specialized skills for full-stack development...",
      "version": "0.4.7"
    }
  ]
}
```

The `source` field ([.claude-plugin/marketplace.json:13]()) points to the directory containing the plugin's `plugin.json`, skills, and commands.

**Sources:** [.claude-plugin/marketplace.json:10-86]()

## Field Mapping Between Files

Many fields are duplicated between `plugin.json` and `marketplace.json`. The following table shows how fields map:

| plugin.json | marketplace.json | Notes |
|-------------|------------------|-------|
| `name` | `plugins[0].name` | Identical value |
| `version` | `metadata.version`, `plugins[0].version` | Synchronized by update-docs.py |
| `description` | `plugins[0].description` | Plugin has longer description |
| `author` | `plugins[0].author` | Identical structure |
| `license` | `plugins[0].license` | Direct copy |
| `repository` | `plugins[0].repository` | Direct copy |
| `keywords` | `plugins[0].keywords` | Identical 50-item array |
| `skills` | `plugins[0].skills` | Identical path |
| `commands` | `plugins[0].commands` | Identical path |
| N/A | `name` (root) | Owner's plugin collection name |
| N/A | `owner.name` | Repository owner |
| N/A | `metadata.description` | Shorter summary |
| N/A | `plugins[0].source` | Path to plugin directory |
| N/A | `plugins[0].category` | "development" |
| N/A | `plugins[0].tags` | Subset of keywords |

**Sources:** [.claude-plugin/plugin.json:1-64](), [.claude-plugin/marketplace.json:1-87]()

## Version Synchronization

Both files have their `version` fields automatically synchronized from [version.json]() by [scripts/update-docs.py]():

```mermaid
graph LR
    VER["version.json<br/>version: 0.4.7"]
    
    subgraph "Update Process"
        SCRIPT["update-docs.py<br/>read_json(version.json)<br/>write_json(plugin.json)<br/>write_json(marketplace.json)"]
    end
    
    PLUGIN["plugin.json<br/>version: 0.4.7"]
    MARKET["marketplace.json<br/>metadata.version: 0.4.7<br/>plugins[0].version: 0.4.7"]
    
    VER -->|"read"| SCRIPT
    SCRIPT -->|"update line 3"| PLUGIN
    SCRIPT -->|"update lines 8, 15"| MARKET
```

**Update Flow:**
1. Developer edits [version.json]() with new version
2. Run `python scripts/update-docs.py`
3. Script updates [.claude-plugin/plugin.json:3]()
4. Script updates [.claude-plugin/marketplace.json:8,15]()
5. All version references are now consistent

The update script also synchronizes skill counts, workflow command counts, and descriptions to 7+ files across the repository. See [Version Management](#7.3) for details.

**Sources:** [scripts/update-docs.py](), [version.json]()

## Usage in Distribution

### Direct Agent Installation

When agents install the plugin directly (not via marketplace), they:

1. Clone the repository
2. Parse [.claude-plugin/plugin.json]()
3. Read `skills` field → load from `./skills/`
4. Read `commands` field → load from `./commands/`
5. Index skill trigger keywords and command names

### Marketplace Discovery

When agents query a marketplace (e.g., `jeffallan/claude-skills`):

1. Marketplace serves [.claude-plugin/marketplace.json]()
2. Agent parses `plugins` array to find matching plugin
3. Agent uses `source` field to locate plugin directory
4. Agent loads plugin from the resolved path
5. Same loading process as direct installation

```mermaid
sequenceDiagram
    participant Agent as "AI Agent"
    participant Market as "Plugin Marketplace"
    participant Repo as "GitHub Repository"
    
    Agent->>Market: "Search for fullstack plugins"
    Market->>Repo: "Fetch marketplace.json"
    Repo-->>Market: "marketplace.json content"
    Market->>Market: "Parse plugins array"
    Market->>Market: "Match keywords: fullstack, typescript, etc"
    Market-->>Agent: "Plugin: fullstack-dev-skills"
    Agent->>Repo: "Clone repository"
    Repo-->>Agent: "Repository content"
    Agent->>Agent: "Read .claude-plugin/plugin.json"
    Agent->>Agent: "Load skills/ and commands/"
    Agent-->>Agent: "Plugin installed"
```

**Sources:** [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64]()

## Keywords and Discoverability

The `keywords` arrays ([.claude-plugin/plugin.json:11-60](), [.claude-plugin/marketplace.json:23-72]()) are critical for plugin discovery. They contain 50 terms organized by:

### Category Breakdown

| Category | Count | Examples |
|----------|-------|----------|
| **Base identifiers** | 3 | `claude-skill`, `claude-code`, `fullstack` |
| **Languages** | 12 | `typescript`, `python`, `go`, `rust`, `cpp`, `swift`, `kotlin`, `csharp`, `php`, `java`, `sql`, `javascript` |
| **Frontend frameworks** | 6 | `react`, `nextjs`, `vue`, `angular`, `react-native`, `flutter` |
| **Backend frameworks** | 7 | `nestjs`, `django`, `fastapi`, `spring-boot`, `laravel`, `rails`, `dotnet` |
| **Infrastructure** | 6 | `kubernetes`, `terraform`, `graphql`, `microservices`, `devops`, `sre` |
| **Quality/Practices** | 6 | `debugging`, `monitoring`, `architecture`, `security`, `code-review`, `testing` |
| **Workflow/Project** | 9 | `model-invoked`, `project-management`, `epic-planning`, `jira`, `confluence`, `sprint`, `discovery`, `retrospectives`, `playwright` |

Agents use keyword matching to:
- **Filter marketplace listings**: Show relevant plugins for user's tech stack
- **Trigger skill activation**: Match user queries to available capabilities
- **Suggest plugins**: Recommend installation based on detected project dependencies

**Sources:** [.claude-plugin/plugin.json:11-60](), [.claude-plugin/marketplace.json:23-72]()

## Validation

Both files are validated during CI/CD:

1. **JSON syntax**: Must be valid JSON
2. **Required fields**: All mandatory fields present
3. **Version consistency**: [scripts/update-docs.py]() with `--check` flag verifies version matches [version.json]()
4. **Path validity**: `skills` and `commands` directories must exist
5. **Cross-file consistency**: Fields duplicated between files must match

The validation runs in [.github/workflows/validate.yml]() before any release.

**Sources:** [.github/workflows/validate.yml](), [scripts/update-docs.py]()

---

# Page: Agent Compatibility

# Agent Compatibility

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/marketplace.json](.claude-plugin/marketplace.json)
- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This page documents the 15+ AI agents compatible with the fullstack-dev-skills plugin and explains how the plugin achieves portability through the Agent Skills specification.

For information about installing the plugin across different agents, see [Installation Methods](#5.3). For details on the plugin definition files themselves, see [Plugin Definition Files](#5.1).

---

## Purpose and Scope

The fullstack-dev-skills plugin is designed to work across any AI agent that implements the [Agent Skills specification](https://agentskills.io/specification), an open standard for packaging reusable AI capabilities. This document covers:

- The Agent Skills specification and how this plugin conforms to it
- The complete list of compatible agents (15+ as of current version)
- Plugin structure elements that enable portability
- Agent-specific integration patterns including MCP servers
- How to verify compatibility for new agents

---

## Agent Skills Specification Overview

### Specification Purpose

The Agent Skills specification defines a standard directory structure and metadata format for AI agent capabilities. This enables:

1. **Portability** - Skills written once work across multiple agents
2. **Discoverability** - Agents can automatically detect and load skills
3. **Composability** - Skills can reference and build on each other
4. **Marketplace distribution** - Centralized sharing via package repositories

Sources: [docs/SUPPORTED_AGENTS.md:1-3]()

### Plugin Structure Conformance

```mermaid
graph TB
    subgraph "Agent Skills Specification"
        SPEC["Agent Skills Spec<br/>agentskills.io"]
        DIRS["Required Structure:<br/>- skills/<br/>- commands/<br/>- plugin.json"]
        META["Metadata Format:<br/>YAML frontmatter<br/>JSON plugin definition"]
    end
    
    subgraph "fullstack-dev-skills Plugin"
        PLUGINJSON[".claude-plugin/plugin.json<br/>name, version, author"]
        SKILLSDIR["skills/<br/>66 skill directories"]
        CMDSDIR["commands/<br/>9 workflow commands"]
        MARKETPLACE[".claude-plugin/marketplace.json<br/>marketplace layer metadata"]
    end
    
    subgraph "Consumer Agents"
        CLAUDE["Claude Code"]
        COPILOT["GitHub Copilot"]
        CURSOR["Cursor"]
        OTHER["15+ other agents"]
    end
    
    SPEC --> DIRS
    SPEC --> META
    
    DIRS --> PLUGINJSON
    DIRS --> SKILLSDIR
    DIRS --> CMDSDIR
    
    META --> PLUGINJSON
    META --> SKILLSDIR
    
    PLUGINJSON --> CLAUDE
    PLUGINJSON --> COPILOT
    PLUGINJSON --> CURSOR
    PLUGINJSON --> OTHER
    
    SKILLSDIR --> CLAUDE
    SKILLSDIR --> COPILOT
    SKILLSDIR --> CURSOR
    SKILLSDIR --> OTHER
    
    CMDSDIR --> CLAUDE
    CMDSDIR --> COPILOT
    CMDSDIR --> CURSOR
    CMDSDIR --> OTHER
```

**Specification Compliance: Plugin Definition**

The plugin conforms to the specification through [.claude-plugin/plugin.json](). Key fields:

| Field | Purpose | Example Value |
|-------|---------|---------------|
| `name` | Unique plugin identifier | `"fullstack-dev-skills"` |
| `version` | Semantic version | `"0.4.7"` |
| `description` | Human-readable summary | Comprehensive skill pack... |
| `author` | Creator metadata | `{"name": "jeffallan", ...}` |
| `skills` | Path to skills directory | `"./skills/"` |
| `commands` | Path to commands directory | `"./commands/"` |
| `keywords` | Searchable tags | `["claude-skill", "typescript", ...]` |

Sources: [.claude-plugin/plugin.json:1-64]()

**Specification Compliance: Skill Structure**

Each skill conforms to the specification's YAML frontmatter format for metadata:

```yaml
---
name: react-expert
role: React development expert
scope: single-file
output-format: detailed
triggers:
  - react
  - jsx
  - components
related-skills:
  - typescript-expert
  - testing-expert
---
```

Sources: Individual skill files under `skills/*/SKILL.md`

---

## Compatible Agents

### Full Agent List

The following agents have verified Agent Skills specification support:

| Agent | Developer | Type | Documentation |
|-------|-----------|------|---------------|
| [Claude Code](https://claude.ai/claude-code) | Anthropic | CLI | Native support |
| [GitHub Copilot](https://github.com/features/copilot) | Microsoft/GitHub | VS Code, CLI | [Agent Skills in VS Code](https://code.visualstudio.com/docs/copilot/customization/agent-skills) |
| [Codex CLI](https://github.com/openai/codex) | OpenAI | CLI | [Codex Skills](https://developers.openai.com/codex/skills/) |
| [Cursor](https://cursor.com) | Cursor | IDE | [Cursor Skills](https://cursor.com/docs/context/skills) |
| [Gemini CLI](https://github.com/google-gemini/gemini-cli) | Google | CLI | [Gemini Skills](https://geminicli.com/docs/cli/skills/) |
| [Goose](https://github.com/block/goose) | Block | CLI, Desktop | [Goose Docs](https://block.github.io/goose/) |
| [Letta](https://github.com/letta-ai/letta) | Letta AI | CLI | [Letta Skills](https://docs.letta.com/letta-code/skills/) |
| [Roo Code](https://github.com/RooCodeInc/Roo-Code) | Roo Code Inc | VS Code | [Roo Skills](https://docs.roocode.com/features/skills) |
| [Amp](https://ampcode.com) | Sourcegraph | CLI, VS Code | [Amp Skills](https://ampcode.com/news/agent-skills) |
| [OpenCode](https://github.com/opencode-ai/opencode) | OpenCode AI | CLI | [OpenCode Skills](https://opencode.ai/docs/skills) |
| [AdaL CLI](https://sylph.ai/) | SylphAI | CLI | [AdaL Skills](https://docs.sylph.ai/features/plugins-and-skills) |

Sources: [docs/SUPPORTED_AGENTS.md:6-19]()

### Agent Type Distribution

```mermaid
graph LR
    subgraph "By Interface Type"
        CLI["CLI-Only Agents<br/>Claude Code, Codex,<br/>Gemini, Letta, Goose,<br/>OpenCode, AdaL"]
        IDE["IDE-Integrated<br/>Cursor, Amp, Roo Code"]
        VSCODE["VS Code Extension<br/>GitHub Copilot, Roo Code, Amp"]
        DESKTOP["Desktop App<br/>Goose"]
    end
    
    PLUGIN["fullstack-dev-skills<br/>Plugin"]
    
    PLUGIN --> CLI
    PLUGIN --> IDE
    PLUGIN --> VSCODE
    PLUGIN --> DESKTOP
```

Sources: [docs/SUPPORTED_AGENTS.md:6-19]()

---

## Plugin Loading Mechanism

### Three-Directory Model

```mermaid
graph TB
    subgraph "Developer Workspace"
        WORKDIR["~/projects/claude-skills/<br/>Git working copy<br/>(for development)"]
    end
    
    subgraph "Agent Plugin System"
        MARKETPLACE["~/.claude/plugins/marketplaces/<br/>jeffallan/claude-skills/<br/>Git clone managed by agent"]
        CACHE["~/.claude/plugins/cache/<br/>jeffallan/fullstack-dev-skills/0.4.7/<br/>Installed snapshot (what agent loads)"]
    end
    
    subgraph "Agent Runtime"
        AGENT["Agent Process<br/>(reads from cache at startup)"]
    end
    
    MARKETPLACE -->|"Copy on install"| CACHE
    CACHE --> AGENT
    
    WORKDIR -.->|"Symlink for dev<br/>(see make dev-link)"| CACHE
```

**Directory Purposes:**

| Directory | Purpose | Managed By |
|-----------|---------|------------|
| `marketplaces/<owner>/<repo>/` | Git clone of plugin source | Agent auto-update |
| `cache/<owner>/<name>/<version>/` | Clean snapshot for runtime | Agent installation |
| Your working copy | Development and modification | Developer |

**Local Development Workflow:**

For testing changes without releasing, developers can symlink the cache directory to their working copy:

```bash
make dev-link    # Creates symlink from cache to working copy
make dev-unlink  # Restores released version
```

This replaces the cache snapshot with a symlink, making edits immediately available after agent restart. See [Local Development Setup](#8.1) for details.

Sources: [docs/local_skill_development.md:18-29](), [docs/local_skill_development.md:32-76]()

### Agent Discovery Process

```mermaid
sequenceDiagram
    participant Agent
    participant PluginSystem
    participant Cache
    participant SkillLoader
    
    Agent->>PluginSystem: Start session
    PluginSystem->>Cache: Read installed_plugins.json
    Cache-->>PluginSystem: Plugin metadata
    PluginSystem->>Cache: Load plugin.json for each plugin
    Cache-->>PluginSystem: name, version, skills, commands paths
    PluginSystem->>SkillLoader: Load skills/ directory
    SkillLoader->>Cache: Read SKILL.md files
    Cache-->>SkillLoader: YAML frontmatter + markdown
    SkillLoader-->>PluginSystem: Parsed skills with triggers
    PluginSystem-->>Agent: Skills available for activation
```

**Key Loading Characteristics:**

1. **Session Startup** - Skills load at agent session start, not dynamically
2. **No Hot Reload** - Changes require agent restart
3. **Frontmatter Parsing** - YAML metadata extracted from each `SKILL.md`
4. **Trigger Indexing** - Agents build keyword→skill routing tables

Sources: [docs/local_skill_development.md:79-89]()

---

## Agent-Specific Considerations

### Skill Directory Locations

Agents may look for skills in different locations:

```mermaid
graph TB
    subgraph "Project-Level Skills"
        PROJ1[".agent/skills/<br/>(Generic)"]
        PROJ2[".claude/skills/<br/>(Claude Code)"]
        PROJ3[".cursor/skills/<br/>(Cursor)"]
    end
    
    subgraph "User-Level Skills"
        USER1["~/.config/agent/skills/<br/>(Generic)"]
        USER2["~/.claude/plugins/<br/>(Claude Code marketplace)"]
        USER3["~/.cursor/skills/<br/>(Cursor)"]
    end
    
    PLUGIN["fullstack-dev-skills<br/>Plugin"]
    
    PLUGIN -.->|"Installed via marketplace"| USER2
    PLUGIN -.->|"Can be symlinked to"| PROJ1
    PLUGIN -.->|"Can be symlinked to"| USER1
```

| Agent | Project Skills Path | User Skills Path |
|-------|---------------------|------------------|
| Claude Code | `.claude/skills/` | `~/.claude/plugins/` |
| Generic spec | `.agent/skills/` | `~/.config/agent/skills/` |
| Cursor | `.cursor/skills/` | `~/.cursor/skills/` |
| GitHub Copilot | `.copilot/skills/` | VS Code extension storage |

**Note:** The fullstack-dev-skills plugin is typically installed via marketplace into the agent's user-level plugin directory, not project-specific paths.

Sources: [docs/SUPPORTED_AGENTS.md:6-19]()

### MCP Server Integration

Some agents (notably Claude Code) support Model Context Protocol (MCP) servers, which extend functionality beyond skills:

```mermaid
graph LR
    subgraph "Plugin Layer"
        SKILLS["Skills<br/>(66 capabilities)"]
        CMDS["Commands<br/>(9 workflow commands)"]
    end
    
    subgraph "MCP Layer"
        MCP["MCP Servers<br/>(External integrations)"]
        ATLASSIAN["Atlassian MCP<br/>Docker container"]
        FS["Filesystem MCP"]
        OTHER["Other MCP servers"]
    end
    
    subgraph "Agent Runtime"
        CLAUDE["Claude Code"]
    end
    
    SKILLS --> CLAUDE
    CMDS --> CLAUDE
    
    MCP --> CLAUDE
    ATLASSIAN --> MCP
    FS --> MCP
    OTHER --> MCP
    
    CMDS -.->|"Uses tools from"| ATLASSIAN
```

**MCP Configuration Example:**

The workflow commands depend on an MCP server for Jira/Confluence integration:

```json
{
  "mcpServers": {
    "atlassian": {
      "command": "docker",
      "args": [
        "run", "-i", "--rm",
        "--env-file", ".env.local",
        "ghcr.io/sooperset/mcp-atlassian:latest"
      ]
    }
  }
}
```

This allows the plugin's workflow commands ([commands/project/discovery/](), [commands/project/planning/](), etc.) to interact with external systems while remaining agent-agnostic in their implementation.

Sources: [docs/ATLASSIAN_MCP_SETUP.md:158-178](), [docs/WORKFLOW_COMMANDS.md:649-670]()

---

## Compatibility Verification

### Adding New Agents

To add a new agent to the compatibility list, verify:

```mermaid
graph TB
    START["New Agent Candidate"]
    
    CHECK1{"Implements<br/>Agent Skills<br/>specification?"}
    CHECK2{"Has skills/<br/>directory<br/>support?"}
    CHECK3{"Parses YAML<br/>frontmatter?"}
    CHECK4{"Has plugin.json<br/>loader?"}
    DOCS{"Public<br/>documentation<br/>exists?"}
    
    ADD["Add to<br/>SUPPORTED_AGENTS.md"]
    REJECT["Not compatible"]
    
    START --> CHECK1
    CHECK1 -->|Yes| CHECK2
    CHECK1 -->|No| REJECT
    CHECK2 -->|Yes| CHECK3
    CHECK2 -->|No| REJECT
    CHECK3 -->|Yes| CHECK4
    CHECK3 -->|No| REJECT
    CHECK4 -->|Yes| DOCS
    CHECK4 -->|No| REJECT
    DOCS -->|Yes| ADD
    DOCS -->|No| REJECT
```

**Required Evidence:**

1. **Specification compliance** - Link to agent's Agent Skills documentation
2. **Skills directory support** - Path where agent looks for skills
3. **Frontmatter parsing** - Handles YAML metadata in markdown files
4. **Plugin loader** - Reads `plugin.json` or equivalent
5. **Public documentation** - Announcement or user guide for skills feature

**Pull Request Template:**

```markdown
## Add [Agent Name] to Supported Agents

- **Agent:** [Name](https://link-to-agent)
- **Developer:** Company/Organization
- **Type:** CLI / IDE / VS Code / Desktop
- **Skills Docs:** [Documentation](https://link-to-docs)
- **Project Skills Directory:** `.agent/skills/`
- **User Skills Directory:** `~/.config/agent/skills/`

Evidence of Agent Skills support: [link to docs/announcement]
```

Sources: [docs/SUPPORTED_AGENTS.md:21-43]()

### Testing Compatibility

**Manual Test Procedure:**

1. Install the plugin via marketplace or local clone
2. Restart the agent
3. Trigger a skill by keyword (e.g., "implement JWT auth in NestJS")
4. Verify skill activates and provides correct routing to references
5. Test a workflow command (e.g., `/common-ground --list`)
6. Confirm YAML frontmatter is parsed correctly

**Automated Checks:**

The repository includes validation for spec compliance:

```bash
# Validate all skills have correct structure
python scripts/validate-skills.py --check all

# Check plugin.json format
python scripts/update-docs.py --check
```

These validators ensure:
- YAML frontmatter is valid
- Required fields present (`name`, `role`, `scope`, `output-format`)
- Trigger keywords are properly formatted
- Related skills references are bidirectional
- Reference files exist

Sources: [docs/SUPPORTED_AGENTS.md:1-48](), validation scripts in `scripts/` directory

---

## Marketplace vs. Direct Installation

### Two Distribution Paths

```mermaid
graph TB
    subgraph "Marketplace Path"
        MARKET["Plugin Marketplace<br/>jeffallan/claude-skills"]
        MARKETJSON[".claude-plugin/marketplace.json<br/>Marketplace metadata layer"]
        INSTALL1["Agent marketplace install<br/>/plugin marketplace add"]
    end
    
    subgraph "Direct Path"
        GITHUB["GitHub Repository<br/>github.com/jeffallan/claude-skills"]
        CLONE["Git clone or download"]
        INSTALL2["Manual installation<br/>/plugin install from path"]
    end
    
    PLUGIN["fullstack-dev-skills<br/>Plugin"]
    
    MARKETJSON --> MARKET
    PLUGIN --> MARKETJSON
    PLUGIN --> GITHUB
    
    MARKET --> INSTALL1
    GITHUB --> CLONE
    CLONE --> INSTALL2
    
    INSTALL1 --> CACHE["~/.claude/plugins/cache/<br/>Installed snapshot"]
    INSTALL2 --> CACHE
```

**Marketplace Layer:**

The [.claude-plugin/marketplace.json]() wraps [.claude-plugin/plugin.json]() with marketplace-specific metadata:

| File | Purpose | Contains |
|------|---------|----------|
| `marketplace.json` | Marketplace listing | Owner info, multiple plugins, category, tags |
| `plugin.json` | Plugin definition | Name, version, skills/commands paths, keywords |

Both files share common fields (`version`, `description`, `keywords`) which are kept synchronized via [scripts/update-docs.py]().

Sources: [.claude-plugin/marketplace.json:1-87](), [.claude-plugin/plugin.json:1-64]()

---

## Portability Limitations

### What Is Portable

✅ **Fully Portable:**
- Skill markdown files and YAML frontmatter
- Reference file structure under `skills/*/references/`
- Command definitions under `commands/`
- Progressive disclosure routing via keyword triggers
- Common Ground assumption tracking system

### What May Require Adaptation

⚠️ **Agent-Specific:**

| Feature | Portability | Notes |
|---------|-------------|-------|
| MCP server integration | Agent-dependent | Claude Code has MCP; others may not |
| Workflow command execution | Backend-dependent | Requires MCP server or equivalent API access |
| Plugin auto-update | Agent-specific | Each agent manages update frequency differently |
| UI for skill activation | Agent-specific | CLI vs. IDE vs. inline suggestions vary |

**Example: Workflow Commands**

The 9 workflow commands ([commands/project/]()) currently depend on the Atlassian MCP server for Jira/Confluence integration. On agents without MCP support, these commands would require:

1. Alternative backend adapter implementation (see [Backend Adapter Pattern](#9.3))
2. Local file-based workflow tracking
3. Different ticketing system integration (GitHub Issues, Linear, etc.)

The skill activation and reference loading mechanisms are fully portable across all spec-compliant agents.

Sources: [docs/WORKFLOW_COMMANDS.md:1-832](), [docs/ATLASSIAN_MCP_SETUP.md:1-470]()

---

## Summary

The fullstack-dev-skills plugin achieves broad agent compatibility through:

1. **Specification Adherence** - Strict conformance to Agent Skills specification
2. **Standard File Structure** - Conventional `skills/` and `commands/` directories
3. **YAML Frontmatter** - Portable metadata format parsed by all compatible agents
4. **Progressive Disclosure** - Lean skill cores with on-demand reference loading work universally
5. **Extensibility via MCP** - Advanced features (workflow commands) use optional MCP layer without breaking base compatibility

With 15+ verified compatible agents spanning CLI, IDE, and VS Code environments, the plugin demonstrates the Agent Skills specification's effectiveness at enabling true cross-agent portability.

Sources: [docs/SUPPORTED_AGENTS.md:1-48](), [.claude-plugin/plugin.json:1-64](), [.claude-plugin/marketplace.json:1-87]()

---

# Page: Installation Methods

# Installation Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QUICKSTART.md](QUICKSTART.md)
- [SKILLS_GUIDE.md](SKILLS_GUIDE.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/COMMON_GROUND.md](docs/COMMON_GROUND.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This document provides detailed instructions for the four methods of installing the fullstack-dev-skills plugin. Each method serves different use cases, from production usage to local development.

For information about agent compatibility and which agents support this plugin, see [Agent Compatibility](#5.2). For details about the plugin definition files that enable marketplace distribution, see [Plugin Definition Files](#5.1).

---

## Purpose and Scope

This page documents:
- Four installation methods (marketplace, GitHub, skills.sh, local development)
- Plugin loading architecture and cache directories
- Verification and testing procedures
- Troubleshooting common installation issues
- Update procedures for each method

---

## Installation Methods Overview

The plugin supports four installation methods, each with different capabilities and use cases:

| Method | Skills | Commands | Use Case | Auto-Updates |
|--------|--------|----------|----------|--------------|
| **Marketplace** | ✓ | ✓ | Production usage | ✓ |
| **GitHub** | ✓ | ✓ | Direct from repo | ✓ |
| **skills.sh** | ✓ | ✗ | Skills-only install | Manual |
| **Local Development** | ✓ | ✓ | Development/testing | Manual |

**Key Differences:**

- **Marketplace**: Requires adding the marketplace first, then installing the plugin [QUICKSTART.md:7-16]()
- **GitHub**: Single command installation from repository URL [QUICKSTART.md:18-21]()
- **skills.sh**: NPX-based installer that copies skills only, excludes slash commands [QUICKSTART.md:23-28]()
- **Local Development**: Symlink-based workflow for editing skills in place [docs/local_skill_development.md:8-14]()

**Plugin Loading Diagram**

```mermaid
flowchart TD
    subgraph "Installation Sources"
        MP["Marketplace<br/>jeffallan/claude-skills"]
        GH["GitHub URL<br/>github.com/jeffallan/claude-skills"]
        NPX["NPX skills.sh<br/>jeffallan/claude-skills"]
        LOCAL["Local Clone<br/>/path/to/working/copy"]
    end
    
    subgraph "Installation Process"
        MARKET["Marketplace Clone<br/>~/.claude/plugins/marketplaces/"]
        CACHE["Cache Snapshot<br/>~/.claude/plugins/cache/"]
        SKILLS["Skills Directory<br/>~/.claude/skills/"]
    end
    
    subgraph "Runtime Loading"
        CLI["Claude Code CLI<br/>Session Start"]
        LOAD["Loads from cache/<br/>or skills/ directory"]
    end
    
    MP -->|"/plugin marketplace add"| MARKET
    MARKET -->|"/plugin install"| CACHE
    GH -->|"claude plugin install"| CACHE
    NPX -->|"npx skills add"| SKILLS
    LOCAL -->|"make dev-link"| CACHE
    
    CACHE --> CLI
    SKILLS --> CLI
    CLI --> LOAD
```

Sources: [QUICKSTART.md:7-34](), [docs/local_skill_development.md:18-27]()

---

## Method 1: Marketplace Installation (Recommended)

The marketplace installation is the recommended method for production usage. It provides automatic updates and full plugin functionality including workflow commands.

### Installation Steps

**Step 1: Add the Marketplace**

```bash
/plugin marketplace add jeffallan/claude-skills
```

This registers the `jeffallan/claude-skills` marketplace, enabling plugin discovery [QUICKSTART.md:10]().

**Step 2: Install the Plugin**

```bash
/plugin install fullstack-dev-skills@jeffallan
```

The format is `{plugin-name}@{marketplace-name}` [QUICKSTART.md:13]().

**Step 3: Restart Claude Code**

Exit and restart the Claude Code CLI session. Plugins are loaded at session start, not hot-reloaded [QUICKSTART.md:15]().

### What Happens During Installation

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Claude Code CLI"
    participant Market as "Marketplace Directory"
    participant Cache as "Cache Directory"
    
    User->>CLI: /plugin marketplace add jeffallan/claude-skills
    CLI->>Market: git clone https://github.com/jeffallan/claude-skills
    Market-->>CLI: Repository cloned
    
    User->>CLI: /plugin install fullstack-dev-skills@jeffallan
    CLI->>Market: Read plugin.json metadata
    CLI->>Cache: Copy clean snapshot to cache/
    Cache-->>CLI: Plugin installed
    
    User->>CLI: Restart session
    CLI->>Cache: Load skills/ and commands/ from cache
    CLI-->>User: Plugin active
```

Sources: [QUICKSTART.md:7-16](), [docs/local_skill_development.md:18-27]()

### Directory Structure After Installation

```
~/.claude/
├── plugins/
│   ├── marketplaces/
│   │   └── jeffallan/
│   │       └── claude-skills/          # Git clone
│   │           ├── plugin.json
│   │           ├── skills/
│   │           └── commands/
│   ├── cache/
│   │   └── jeffallan/
│   │       └── claude-skills/
│   │           └── fullstack-dev-skills/
│   │               └── 0.4.0/          # Clean snapshot (loaded by CLI)
│   │                   ├── plugin.json
│   │                   ├── skills/
│   │                   └── commands/
│   └── installed_plugins.json
```

Sources: [docs/local_skill_development.md:22-27]()

---

## Method 2: GitHub Direct Installation

Direct GitHub installation clones the repository and installs in a single command. Suitable for users who want to install without adding a marketplace.

### Installation Steps

```bash
claude plugin install https://github.com/jeffallan/claude-skills
```

Then restart Claude Code [QUICKSTART.md:19-21]().

### Behavior

- Clones repository to marketplace directory
- Creates cache snapshot
- Registers in `installed_plugins.json`
- Auto-updates when new versions are detected

This method is functionally equivalent to marketplace installation but skips the marketplace registration step.

Sources: [QUICKSTART.md:18-21]()

---

## Method 3: skills.sh Installation

The `skills.sh` NPX-based installer provides skills-only installation. This method **does not include workflow commands** (`/common-ground`, `/project:*`) [QUICKSTART.md:28]().

### Installation Steps

```bash
npx skills add jeffallan/claude-skills
```

This copies the `skills/` directory to `~/.claude/skills/` [QUICKSTART.md:24-25]().

Then restart Claude Code [QUICKSTART.md:34]().

### Limitations

**Skills-Only Installation Comparison**

| Feature | Included | Location |
|---------|----------|----------|
| 66 Skills | ✓ | `~/.claude/skills/` |
| 365 Reference Files | ✓ | Within skill directories |
| Workflow Commands | ✗ | Not installed |
| Common Ground | ✗ | Not installed |
| Auto-Updates | ✗ | Manual re-run required |

### When to Use

- You only need the skills, not the workflow commands
- You want minimal installation footprint
- You're using an agent that doesn't support the plugin system but supports Agent Skills specification [docs/SUPPORTED_AGENTS.md:1-3]()

### Directory Structure

```
~/.claude/
└── skills/
    ├── nestjs-expert/
    │   ├── SKILL.md
    │   └── references/
    ├── react-expert/
    │   ├── SKILL.md
    │   └── references/
    └── [64 more skills...]
```

Sources: [QUICKSTART.md:23-28]()

---

## Method 4: Local Development Setup

The local development method uses symlinks to make your working copy immediately available to Claude Code. This enables rapid iteration without commits, pushes, or version bumps.

### Automated Setup (Recommended)

The repository includes Makefile targets for symlink management:

```bash
# Link your working copy to the plugin cache
make dev-link

# Restore the released version
make dev-unlink
```

Restart Claude Code after running either command [docs/local_skill_development.md:8-14]().

### Manual Setup

**Step 1: Identify Cache Path**

```bash
cat ~/.claude/plugins/installed_plugins.json | grep installPath
```

Output example:
```
"installPath": "/home/user/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0"
```

[docs/local_skill_development.md:36-49]()

**Step 2: Back Up Cached Version**

```bash
mv ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0 \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0.bak
```

[docs/local_skill_development.md:51-57]()

**Step 3: Create Symlink**

```bash
ln -s /path/to/your/working/copy \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0
```

**Important**: Symlink to your working directory where you edit code, not the marketplace clone [docs/local_skill_development.md:59-68]().

**Step 4: Verify**

```bash
ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/
# Should show: 0.4.0 -> /path/to/your/working/copy
```

[docs/local_skill_development.md:70-75]()

### Development Workflow

**Plugin Loading with Symlink**

```mermaid
flowchart LR
    subgraph "Development Environment"
        WORK["Working Copy<br/>/home/user/projects/claude-skills/"]
        EDIT["Edit skills/<br/>Edit commands/<br/>Edit docs/"]
    end
    
    subgraph "Plugin System"
        CACHE["Cache Directory<br/>~/.claude/plugins/cache/.../0.4.0"]
        SYMLINK["Symlink →"]
        CLI["Claude Code CLI"]
    end
    
    WORK --> EDIT
    EDIT --> WORK
    WORK -.->|"ln -s"| SYMLINK
    SYMLINK --> CACHE
    CACHE -->|"Session Start"| CLI
    CLI -.->|"Restart Required"| WORK
```

**Iteration Process:**

1. Edit files in your working copy [docs/local_skill_development.md:83]()
2. Restart Claude Code (exit current session, start new one) [docs/local_skill_development.md:84]()
3. Test changes by invoking the skill or command [docs/local_skill_development.md:85]()
4. Repeat steps 1-3 [docs/local_skill_development.md:86]()

**No commits, pushes, or version bumps needed during development** [docs/local_skill_development.md:88]().

Sources: [docs/local_skill_development.md:77-89]()

### Reverting to Released Version

```bash
# Remove symlink
rm ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0

# Restore backup
mv ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0.bak \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0
```

[docs/local_skill_development.md:93-100]()

### Caveats

**Auto-Update Conflicts**

Claude Code periodically checks for plugin updates. An auto-update may:
- Replace the symlink with a fresh cache copy
- Write updated files into the symlinked directory (your working copy)

If your symlink stops working unexpectedly, check for auto-updates and re-create the symlink [docs/local_skill_development.md:107-112]().

**Working Copy vs Clean Cache**

The cache normally contains a clean snapshot (no `.git/`, IDE files, or uncommitted work). Your symlinked working copy includes all of these. The plugin loader ignores unknown files, but be aware:
- New files referencing non-existent structures may cause confusion
- `.git/`, `.DS_Store`, `node_modules/` are exposed but ignored [docs/local_skill_development.md:114-120]()

**Restart Required**

Claude Code loads plugins at session start. There is no hot-reload. After every change, exit and restart the CLI [docs/local_skill_development.md:122-125]().

Sources: [docs/local_skill_development.md:105-125]()

---

## How Plugin Loading Works

Understanding the three-directory model is essential for troubleshooting and development.

### Three-Directory Model

```mermaid
flowchart TB
    subgraph "Directory Purposes"
        direction TB
        MARKET["Marketplace Directory<br/>~/.claude/plugins/marketplaces/<plugin>/"]
        CACHE["Cache Directory<br/>~/.claude/plugins/cache/<plugin>/<name>/<version>/"]
        WORK["Working Copy<br/>~/projects/<plugin>/"]
    end
    
    subgraph "Responsibilities"
        direction TB
        MR["Git clone managed by Claude Code<br/>Plugin source repository"]
        CR["Installed snapshot<br/>What CLI actually loads<br/>Clean copy without .git/"]
        WR["Where you develop<br/>Separate git clone<br/>Includes .git/, IDE files"]
    end
    
    MARKET -.-> MR
    CACHE -.-> CR
    WORK -.-> WR
    
    MR -->|"Plugin install"| CR
    WR -->|"Symlink (dev)"| CR
```

**Key Insight**: Claude Code reads from `cache/` at session start. Edits to your working copy or the marketplace clone have **no effect** until the cache is updated [docs/local_skill_development.md:18-29]().

### Loading Sequence

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Claude Code CLI"
    participant Cache as "Cache Directory"
    participant Skills as "Skills Directory"
    
    User->>CLI: Start session
    CLI->>Cache: Read installed_plugins.json
    CLI->>Cache: Load from cache/<plugin>/<version>/
    Note over CLI,Cache: Loads skills/ and commands/
    CLI->>Skills: Load from ~/.claude/skills/
    Note over CLI,Skills: Merges with cached plugins
    CLI-->>User: Session ready with all skills
```

Sources: [docs/local_skill_development.md:18-29]()

---

## Verification and Testing

After installation, verify that skills are loaded and functioning correctly.

### Check Plugin Installation

**For Marketplace/GitHub Methods:**

```bash
/plugin list
```

Output should include:
```
fullstack-dev-skills@jeffallan (0.4.0)
```

[QUICKSTART.md:114]()

### Test Skill Activation

Verify skills activate correctly by prompting Claude:

**NestJS Expert Test:**
```
Help me implement JWT authentication in NestJS
```

Expected: Claude activates `nestjs-expert` skill and references NestJS-specific patterns [QUICKSTART.md:41-42]().

**React Expert Test:**
```
Create a custom React hook for form validation
```

Expected: Claude activates `react-expert` skill [QUICKSTART.md:44-45]().

**Debugging Wizard Test:**
```
Debug this memory leak in my Node.js application
```

Expected: Claude activates `debugging-wizard` skill [QUICKSTART.md:47-48]().

**Security Reviewer Test:**
```
Review this code for security vulnerabilities
```

Expected: Claude activates `security-reviewer` skill [QUICKSTART.md:50-51]().

### Check Skills Directory

```bash
ls ~/.claude/skills/
```

Expected: List of 66 skill directories (marketplace/GitHub/local) or only skills (skills.sh) [QUICKSTART.md:109]().

### Test Workflow Commands (if installed)

**Common Ground Test:**
```bash
/common-ground --list
```

Expected: Command executes (marketplace/GitHub/local methods only) [docs/COMMON_GROUND.md:47-59]().

**Note**: Workflow commands are **not available** with skills.sh installation [QUICKSTART.md:28]().

Sources: [QUICKSTART.md:36-52](), [QUICKSTART.md:106-116]()

---

## Troubleshooting

### Skills Not Activating

**Symptoms:**
- Claude doesn't activate the expected skill
- No skill-specific behavior observed

**Solutions:**

1. **Restart Claude Code** [QUICKSTART.md:108]()
   - Exit current session completely
   - Start a new session
   - Plugins load at session start, not during session

2. **Verify Skills Directory** [QUICKSTART.md:109]()
   ```bash
   ls ~/.claude/skills/
   ```
   - Should contain skill directories
   - Check permissions (readable)

3. **Be More Specific** [QUICKSTART.md:110]()
   - Mention framework/technology explicitly
   - Example: "Use the NestJS Expert to help me..."

4. **Explicitly Mention Skill** [QUICKSTART.md:111]()
   ```
   "Use the NestJS Expert to help me implement authentication"
   ```

Sources: [QUICKSTART.md:107-111]()

### Skills Not Loading After Install

**Symptoms:**
- `/plugin list` doesn't show the plugin
- Skills directory is empty

**Solutions:**

1. **Verify Plugin Installation** [QUICKSTART.md:114]()
   ```bash
   /plugin list
   ```
   - Should show `fullstack-dev-skills@jeffallan`

2. **Check for Conflicting Skills** [QUICKSTART.md:115]()
   ```bash
   ls -la ~/.claude/skills/ | grep react-expert
   ```
   - Multiple versions may conflict
   - Remove duplicates

3. **Reinstall** [QUICKSTART.md:116]()
   ```bash
   /plugin uninstall fullstack-dev-skills@jeffallan
   /plugin install fullstack-dev-skills@jeffallan
   ```

Sources: [QUICKSTART.md:113-116]()

### Local Development Symlink Issues

**Symptoms:**
- Edits to working copy not reflected in Claude
- Symlink disappeared after restart

**Causes and Solutions:**

1. **Auto-Update Overwrote Symlink** [docs/local_skill_development.md:108-112]()
   - Claude Code auto-updated the plugin
   - Replaced symlink with fresh cache copy
   - **Solution**: Re-run `make dev-link` or recreate symlink manually

2. **Wrong Symlink Target** [docs/local_skill_development.md:68]()
   - Symlinked to marketplace clone instead of working copy
   - **Solution**: Verify symlink points to your editing directory
   ```bash
   ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.0
   ```

3. **Forgot to Restart** [docs/local_skill_development.md:122-125]()
   - Claude Code doesn't hot-reload plugins
   - **Solution**: Exit and restart CLI after every change

Sources: [docs/local_skill_development.md:105-125]()

### Installation Path Issues

**Symptoms:**
- Error: "Cannot find .env.local"
- MCP server fails to start

**Context:**
This error is specific to workflow commands using the Atlassian MCP server [docs/ATLASSIAN_MCP_SETUP.md:338-341]().

**Solution:**
- Ensure `.env.local` exists in the directory where Claude Code runs
- Use absolute path in `.mcp.json`: `/Users/yourname/project/.env.local`
- See [Atlassian MCP Setup Guide](#3.2) for full configuration

Sources: [docs/ATLASSIAN_MCP_SETUP.md:338-341]()

---

## Updating Plugins

### Marketplace and GitHub Installs

**Automatic Updates:**
- Claude Code checks for updates periodically
- Updates download and install automatically
- Restart required to load new version

**Manual Update Check:**
```bash
/plugin update fullstack-dev-skills@jeffallan
```

[QUICKSTART.md:118-124]()

### skills.sh Installs

**Manual Update:**
```bash
npx skills add jeffallan/claude-skills
```

This overwrites the existing `~/.claude/skills/` installation with the latest version.

Then restart Claude Code [QUICKSTART.md:119-124]().

### Local Development

**Update Working Copy:**
```bash
cd /path/to/your/working/copy
git pull origin main
```

Restart Claude Code to load changes (symlink points to updated code) [QUICKSTART.md:121-124]().

Sources: [QUICKSTART.md:118-124]()

---

## Installation Method Decision Tree

```mermaid
flowchart TD
    START["Choose Installation Method"]
    
    Q1{"Need workflow<br/>commands?"}
    Q2{"Developing or<br/>modifying skills?"}
    Q3{"Prefer marketplace<br/>or direct install?"}
    
    DEV["Method 4:<br/>Local Development<br/>(Symlink)"]
    MARKET["Method 1:<br/>Marketplace<br/>(Recommended)"]
    GITHUB["Method 2:<br/>GitHub Direct"]
    SKILLS["Method 3:<br/>skills.sh"]
    
    START --> Q1
    Q1 -->|"No"| SKILLS
    Q1 -->|"Yes"| Q2
    Q2 -->|"Yes"| DEV
    Q2 -->|"No"| Q3
    Q3 -->|"Marketplace"| MARKET
    Q3 -->|"Direct"| GITHUB
```

**Decision Factors:**

| Factor | Recommended Method |
|--------|-------------------|
| Production usage | Marketplace |
| Simple one-command install | GitHub Direct |
| Skills only, no commands | skills.sh |
| Contributing to repository | Local Development |
| Testing unreleased changes | Local Development |
| Rapid iteration on skills | Local Development |

Sources: [QUICKSTART.md:5-34](), [docs/local_skill_development.md:1-14]()

---

# Page: Documentation Site

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/.gitignore](site/public/.gitignore)
- [site/scripts/sync-content.mjs](site/scripts/sync-content.mjs)
- [site/src/components/Header.astro](site/src/components/Header.astro)
- [site/src/components/SocialIcons.astro](site/src/components/SocialIcons.astro)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



The documentation site is an Astro-based static website hosted at `jeffallan.github.io/claude-skills` that serves dual-format content (HTML for human readers, Markdown for AI agents). The site provides browsable documentation for all 66 skills, 9 workflow commands, and project guides while exposing the same content as plain Markdown for programmatic consumption by LLMs.

For details on how content is transformed from the repository into site-ready format, see [Content Synchronization Pipeline](#6.1). For information on the Markdown mirrors and LLM-optimized index files, see [Multi-Format Output](#6.2). For custom UI components, see [Custom Components](#6.3).

## Architecture Overview

The documentation site implements a three-stage pipeline: source content in the repository root, a pre-build transformation step via `sync-content.mjs`, and static site generation via Astro + Starlight. The output is both HTML pages and Markdown mirrors, with `llms.txt` serving as a machine-readable index.

```mermaid
graph TB
    subgraph "Repository Content"
        README["README.md"]
        GUIDES["docs/*.md"]
        WORKFLOWS["docs/workflow/*.md"]
        SKILLS["skills/*/SKILL.md"]
    end
    
    subgraph "Build Pipeline"
        SYNC["sync-content.mjs"]
        ASTRO["astro build"]
    end
    
    subgraph "Site Output"
        HTML["dist/index.html<br/>dist/skills/*/index.html"]
        MDMIRRORS["public/index.html.md<br/>public/skills/*/<br/>index.html.md"]
        LLMSTXT["public/llms.txt"]
        LLMSFULL["public/llms-full.txt"]
    end
    
    subgraph "Consumers"
        BROWSERS["Web Browsers"]
        AGENTS["LLM Agents"]
    end
    
    README --> SYNC
    GUIDES --> SYNC
    WORKFLOWS --> SYNC
    SKILLS --> SYNC
    
    SYNC --> ASTRO
    SYNC --> MDMIRRORS
    SYNC --> LLMSTXT
    SYNC --> LLMSFULL
    
    ASTRO --> HTML
    
    HTML --> BROWSERS
    MDMIRRORS --> AGENTS
    LLMSTXT --> AGENTS
    LLMSFULL --> AGENTS
```

**Sources:** [site/scripts/sync-content.mjs:1-641](), [site/astro.config.mjs:1-234]()

## Technology Stack

The site uses Astro 4.x with the Starlight documentation theme. Astro was selected for its static output (zero client-side JavaScript required), content collection support for structured data, and ability to generate custom output formats alongside HTML.

```mermaid
graph LR
    ASTRO["@astrojs/starlight"]
    COLLECTIONS["Content Collections"]
    ENDPOINTS["Custom Endpoints"]
    COMPONENTS["Astro Components"]
    
    ASTRO --> COLLECTIONS
    ASTRO --> ENDPOINTS
    ASTRO --> COMPONENTS
    
    COLLECTIONS --> PAGES["Auto-Generated Pages"]
    ENDPOINTS --> MDMIRRORS["Markdown Mirrors"]
    COMPONENTS --> UI["Custom UI"]
```

### Configuration Structure

The Astro configuration defines the site URL, base path, integrations, head tags, custom components, and sidebar navigation structure.

| Configuration Key | Value | Purpose |
|---|---|---|
| `site` | `https://jeffallan.github.io` | Base domain |
| `base` | `/claude-skills` | URL path prefix |
| `integrations` | `[@astrojs/starlight]` | Starlight theme |
| `customCss` | `./src/styles/custom.css` | Custom styling |
| `components.SocialIcons` | `./src/components/SocialIcons.astro` | GitHub stars widget |
| `components.Header` | `./src/components/Header.astro` | Custom header with Markdown toggle |

**Sources:** [site/astro.config.mjs:4-11]()

### Head Tags and External Services

The configuration includes Google Analytics, site verification, Mermaid diagram rendering, and the `llms.txt` alternate link for agent discovery.

```mermaid
graph TB
    HEAD["astro.config.mjs<br/>head array"]
    
    HEAD --> ANALYTICS["Google Analytics<br/>G-QVMEHEZBXE"]
    HEAD --> VERIFY["Site Verification<br/>meta tag"]
    HEAD --> LLMSLINK["link rel=alternate<br/>href=/llms.txt"]
    HEAD --> MERMAID["Mermaid ESM<br/>CDN import"]
    
    LLMSLINK --> AGENTS["LLM Discovery"]
    MERMAID --> DIAGRAMS["Runtime Diagram<br/>Rendering"]
```

The `llms.txt` alternate link follows the emerging convention for advertising machine-readable content to AI agents via the HTML `<head>`.

**Sources:** [site/astro.config.mjs:13-72]()

### Sidebar Navigation

The sidebar configuration uses both explicit item definitions and auto-generated sections from content directories.

| Section | Type | Source |
|---|---|---|
| Home, Getting Started | Explicit | Manual configuration |
| Guides | Explicit | 5 guide documents |
| Workflows | Nested | Phase-grouped, explicit items |
| Skills (12 domains) | Autogenerate | `autogenerate: { directory: 'skills/{domain}' }` |
| Project | Explicit | README, Contributing, Changelog, Roadmap |

The skills sections use Starlight's `autogenerate` feature to automatically create navigation items from files in each domain directory (`skills/language/`, `skills/backend/`, etc.).

**Sources:** [site/astro.config.mjs:84-230]()

## Dual-Format Serving Pattern

Every content page generates two outputs:

1. **HTML**: Styled, navigable page at `/skills/react-expert/`
2. **Markdown Mirror**: Plain Markdown at `/skills/react-expert/index.html.md`

This pattern enables both human browsing and direct agent consumption without HTML-to-Markdown conversion.

```mermaid
graph LR
    SOURCE["skills/react-expert/<br/>SKILL.md"]
    SYNC["sync-content.mjs<br/>syncSkillPages"]
    
    SOURCE --> SYNC
    
    SYNC --> DOCSMD["src/content/docs/<br/>skills/frontend/<br/>react-expert.md"]
    SYNC --> PUBLICMD["public/skills/<br/>frontend/react-expert/<br/>index.html.md"]
    
    DOCSMD --> ASTRO["astro build"]
    ASTRO --> HTML["dist/skills/<br/>frontend/react-expert/<br/>index.html"]
    
    PUBLICMD --> DEPLOY["Deployed as-is"]
    
    HTML --> BROWSERS["Web Browsers"]
    PUBLICMD --> AGENTS["LLM Agents"]
```

### Implementation Strategy

The dual-format approach is implemented via static co-generation during the build step. The `sync-content.mjs` script writes both the Astro content collection files (which become HTML) and the public Markdown mirrors in parallel.

**Sources:** [site/scripts/sync-content.mjs:437-458](), [docs/ideas/documentation-site.md:79-92]()

## Build Pipeline

The build pipeline runs as `npm run sync && npm run build`, executing `sync-content.mjs` before Astro's build process.

### Pipeline Stages

```mermaid
graph TB
    CLEAN["cleanSyncedContent()<br/>cleanGeneratedPublicContent()"]
    LINKMAP["buildLinkMap()"]
    
    CLEAN --> CORE["syncCoreDocs()<br/>CORE_DOCS array"]
    CLEAN --> GUIDES["syncGuideDocs()<br/>GUIDE_DOCS array"]
    CLEAN --> WORKFLOWS["syncWorkflowDocs()<br/>docs/workflow/*.md"]
    CLEAN --> SKILLS["syncSkillPages()<br/>skills/*/SKILL.md"]
    
    LINKMAP --> CORE
    LINKMAP --> GUIDES
    LINKMAP --> WORKFLOWS
    LINKMAP --> SKILLS
    
    CORE --> MANIFEST["pageManifest array"]
    GUIDES --> MANIFEST
    WORKFLOWS --> MANIFEST
    SKILLS --> MANIFEST
    
    MANIFEST --> MIRRORS["generateMarkdownMirrors()"]
    MANIFEST --> INDEX["generateIndexMirror()"]
    MANIFEST --> LLMSTXT["generateLlmsTxt()"]
    MANIFEST --> LLMSFULL["generateLlmsFullTxt()"]
    
    MIRRORS --> ASTRO["astro build"]
    INDEX --> ASTRO
    LLMSTXT --> DEPLOY["Static files copied"]
    LLMSFULL --> DEPLOY
    
    ASTRO --> HTML["dist/"]
```

**Sources:** [site/scripts/sync-content.mjs:607-640]()

### Content Source Mappings

The `CORE_DOCS` and `GUIDE_DOCS` arrays define explicit mappings from repository files to site pages:

| Source | Destination | Category |
|---|---|---|
| `QUICKSTART.md` | `getting-started.md` | docs |
| `SKILLS_GUIDE.md` | `skills-guide.md` | docs |
| `README.md` | `readme.md` | project |
| `docs/WORKFLOW_COMMANDS.md` | `guides/workflow-commands.md` | guides |
| `docs/COMMON_GROUND.md` | `guides/common-ground.md` | guides |

**Sources:** [site/scripts/sync-content.mjs:40-56]()

### Link Rewriting

The `buildLinkMap()` function creates a registry of path variants to enable correct link rewriting from repository-relative paths to site-relative paths:

```mermaid
graph LR
    VARIANTS["Path Variants<br/>QUICKSTART.md<br/>./QUICKSTART.md<br/>QUICKSTART.md"]
    MAP["linkMap Map"]
    REWRITE["rewriteLinks(body)"]
    
    VARIANTS --> MAP
    MAP --> REWRITE
    REWRITE --> OUTPUT["/claude-skills/<br/>getting-started/"]
```

The `rewriteLinks()` function uses this map to transform `[text](QUICKSTART.md)` into `[text](/claude-skills/getting-started/)`.

**Sources:** [site/scripts/sync-content.mjs:61-99](), [site/scripts/sync-content.mjs:144-170]()

## Domain Label Mapping

The `DOMAIN_LABELS` object maps skill domain directory names to human-readable sidebar labels:

| Domain Key | Display Label |
|---|---|
| `language` | Language |
| `backend` | Backend Frameworks |
| `frontend` | Frontend & Mobile |
| `infrastructure` | Infrastructure & Cloud |
| `api-architecture` | API & Architecture |
| `quality` | Quality & Testing |
| `devops` | DevOps & Operations |
| `security` | Security |
| `data-ml` | Data & ML |
| `platform` | Platform |
| `specialized` | Specialized |
| `workflow` | Workflow Skills |

This mapping is used in both sidebar generation and skill page metadata rendering.

**Sources:** [site/scripts/sync-content.mjs:24-37]()

## Skill Page Generation

Skill pages are generated by parsing the frontmatter and body of each `SKILL.md` file, then assembling a structured page with metadata tables, triggers, related skills links, and transformed reference file links.

```mermaid
graph TB
    SKILLMD["skills/react-expert/<br/>SKILL.md"]
    PARSE["parseFrontmatter()"]
    
    SKILLMD --> PARSE
    
    PARSE --> FM["Frontmatter Data<br/>metadata.domain<br/>metadata.role<br/>metadata.scope<br/>metadata.triggers<br/>metadata.related-skills"]
    PARSE --> BODY["Markdown Body"]
    
    FM --> META["Metadata Table<br/>domain, role,<br/>scope, output"]
    FM --> TRIGGERS["Triggers Block<br/>keyword list"]
    FM --> RELATED["Related Skills<br/>with links"]
    
    BODY --> REFS["Reference Link<br/>Transformation<br/>references/*.md<br/>→ GitHub blob URLs"]
    
    META --> ASSEMBLE["Assembled Page"]
    TRIGGERS --> ASSEMBLE
    RELATED --> ASSEMBLE
    REFS --> ASSEMBLE
    
    ASSEMBLE --> DOCSMD["src/content/docs/<br/>skills/frontend/<br/>react-expert.md"]
```

### Related Skills Linking

Related skills are transformed into hyperlinks using the `buildSkillIndex()` map, which stores each skill's domain and title:

```mermaid
graph LR
    INDEX["skillIndex Map"]
    RELATED["related-skills:<br/>nestjs-expert,<br/>typescript-pro"]
    
    INDEX --> LOOKUP["Lookup domain<br/>and title"]
    RELATED --> LOOKUP
    
    LOOKUP --> LINKS["[NestJS Expert]<br/>(/claude-skills/<br/>skills/backend/<br/>nestjs-expert/)"]
```

**Sources:** [site/scripts/sync-content.mjs:289-309](), [site/scripts/sync-content.mjs:358-369]()

### Reference File Links

Reference file mentions are transformed from relative paths to GitHub blob URLs:

```
Input:  `references/server-components.md`
Output: [references/server-components.md](https://github.com/jeffallan/claude-skills/blob/main/skills/react-expert/references/server-components.md)
```

**Sources:** [site/scripts/sync-content.mjs:372-376]()

## Page Manifest

The `pageManifest` array stores metadata for every generated page, used to generate Markdown mirrors and `llms.txt`:

| Field | Type | Purpose |
|---|---|---|
| `siteUrl` | string | URL path (e.g., `/skills/react-expert/`) |
| `title` | string | Page title |
| `description` | string | Short description (max 160 chars for skill pages) |
| `category` | string | Grouping key (`docs`, `guides`, `skills:{domain}`, `workflows`, `project`) |
| `contentFile` | string | Path to source file in `src/content/docs/` |

**Sources:** [site/scripts/sync-content.mjs:21](), [site/scripts/sync-content.mjs:399]()

## Deployment Configuration

The site deploys to GitHub Pages via a GitHub Actions workflow triggered on tag pushes or manual dispatch. The build artifacts from `site/dist/` are published to the `gh-pages` branch.

| Setting | Value |
|---|---|
| Base URL | `https://jeffallan.github.io/claude-skills` |
| Build command | `npm run build` (runs `sync` then `astro build`) |
| Output directory | `site/dist/` |
| Public assets | `site/public/` (copied to `dist/` during build) |

### Generated File Exclusions

The `site/public/.gitignore` file excludes generated artifacts from version control:

```
llms.txt
llms-full.txt
index.html.md
getting-started/
skills-guide/
skills/
guides/
workflows/
readme/
contributing/
changelog/
roadmap/
```

These files are created by `sync-content.mjs` during each build and should not be committed.

**Sources:** [site/public/.gitignore:1-14]()

## Mermaid Diagram Rendering

Mermaid diagrams in Markdown are rendered at runtime using a client-side script that transforms code blocks with `data-language="mermaid"` into rendered SVG diagrams.

```mermaid
graph TB
    CODEBLOCKE["pre[data-language=<br/>'mermaid']"]
    SCRIPT["Inline script<br/>in head"]
    
    CODEBLOCKE --> EXTRACT["Extract text<br/>from .ec-line spans"]
    SCRIPT --> EXTRACT
    
    EXTRACT --> DIV["Create div.mermaid<br/>with diagram text"]
    DIV --> RENDER["mermaid.run()"]
    
    RENDER --> SVG["Rendered SVG<br/>diagram"]
    
    SVG --> REPLACE["Replace code block<br/>with diagram"]
```

The script runs on both initial page load and Astro's client-side navigation events (`astro:page-load`).

**Sources:** [site/astro.config.mjs:47-71]()

## Custom Components

Two custom Astro components override Starlight's defaults:

### SocialIcons Component

Displays a GitHub stars counter by fetching repository metadata from the GitHub API:

```mermaid
graph LR
    COMPONENT["SocialIcons.astro"]
    API["GitHub API<br/>/repos/jeffallan/<br/>claude-skills"]
    
    COMPONENT --> FETCH["fetch() on load"]
    FETCH --> API
    API --> STARS["stargazers_count"]
    STARS --> RENDER["Render count<br/>(1000+ as 'Xk')"]
```

**Sources:** [site/src/components/SocialIcons.astro:1-74]()

### Header Component

Extends Starlight's header with a link to the Markdown mirror of the current page:

```mermaid
graph LR
    HEADER["Header.astro"]
    PATHNAME["Astro.url.pathname"]
    
    PATHNAME --> MIRROR["mirrorUrl =<br/>pathname +<br/>'index.html.md'"]
    MIRROR --> LINK["<a> element<br/>with document icon"]
    
    LINK --> TOGGLE["'View as Markdown'<br/>link"]
```

The component calculates the mirror URL by appending `index.html.md` to the current pathname.

**Sources:** [site/src/components/Header.astro:13-32]()

## Content Transformation Rules

The synchronization script applies several transformations to repository content:

| Transformation | Rule | Implementation |
|---|---|---|
| H1 Removal | First `# Title` line removed | `removeH1(body)` |
| Frontmatter Strip | YAML frontmatter replaced with Starlight format | `stripFrontmatter()` + `starlightFrontmatter()` |
| HTML Comment Strip | `<!-- TAG -->text<!-- /TAG -->` → `text` | `stripHtmlCommentTags()` |
| Link Rewriting | Repository-relative → site-relative paths | `rewriteLinks()` |
| GitHub Badges Removal | `<p align="center">...</p>` blocks removed | Regex replacement |

**Sources:** [site/scripts/sync-content.mjs:118-176]()

## Site Structure

The generated site structure mirrors the content organization:

```
/                                    (index.html, generated from README)
/getting-started/                    (QUICKSTART.md)
/skills-guide/                       (SKILLS_GUIDE.md)
/guides/workflow-commands/           (docs/WORKFLOW_COMMANDS.md)
/guides/common-ground/               (docs/COMMON_GROUND.md)
/guides/atlassian-mcp-setup/         (docs/ATLASSIAN_MCP_SETUP.md)
/guides/local-development/           (docs/local_skill_development.md)
/guides/supported-agents/            (docs/SUPPORTED_AGENTS.md)
/workflows/intake-phase/             (docs/workflow/intake-phase.md)
/workflows/discovery-phase/          (docs/workflow/discovery-phase.md)
/workflows/planning-phase/           (docs/workflow/planning-phase.md)
/workflows/execution-phase/          (docs/workflow/execution-phase.md)
/workflows/retrospective-phase/      (docs/workflow/retrospective-phase.md)
/workflows/common-ground/            (docs/workflow/common-ground.md)
/skills/language/python-pro/         (skills/python-pro/SKILL.md)
/skills/backend/nestjs-expert/       (skills/nestjs-expert/SKILL.md)
/skills/frontend/react-expert/       (skills/react-expert/SKILL.md)
... (66 skill pages across 12 domains)
/readme/                             (README.md)
/contributing/                       (CONTRIBUTING.md)
/changelog/                          (CHANGELOG.md)
/roadmap/                            (ROADMAP.md)
```

Each page exists as both `index.html` (served by default) and `index.html.md` (Markdown mirror).

**Sources:** [site/scripts/sync-content.mjs:40-56](), [site/astro.config.mjs:84-230]()

---

# Page: Content Synchronization Pipeline

# Content Synchronization Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/.gitignore](site/public/.gitignore)
- [site/scripts/sync-content.mjs](site/scripts/sync-content.mjs)
- [site/src/components/Header.astro](site/src/components/Header.astro)
- [site/src/components/SocialIcons.astro](site/src/components/SocialIcons.astro)

</details>



The content synchronization pipeline is a pre-build transformation system that converts repository markdown files into Starlight-compatible documentation pages while maintaining link integrity and generating LLM-optimized outputs. The pipeline runs via `npm run sync` before the Astro build process and transforms 100+ source files into structured documentation with metadata, cross-references, and multi-format mirrors.

For information about the multi-format outputs generated by this pipeline (llms.txt, markdown mirrors), see [Multi-Format Output](#6.2). For details on how Astro builds the HTML site from the synced content, see [Documentation Site](#6).

## Purpose and Scope

The `sync-content.mjs` script serves three primary functions:

1. **Content transformation**: Converts repo-root markdown (README.md, docs/*.md, skills/*/SKILL.md) into Starlight-compatible pages under `site/src/content/docs/` with proper frontmatter
2. **Link rewriting**: Rewrites internal links to use the `/claude-skills` base path and redirects source-only files to GitHub blob URLs
3. **Manifest generation**: Builds a pageManifest array tracking all synced pages for downstream LLM content generation

The pipeline executes before every documentation build and is designed to be idempotent—cleaning previous output before regenerating all content.

Sources: [site/scripts/sync-content.mjs:1-10]()

## Pipeline Architecture

### Overall Execution Flow

```mermaid
graph TB
    START["main()"]
    BUILDMAP["buildLinkMap()"]
    CLEAN["cleanSyncedContent()"]
    SYNCCORE["syncCoreDocs()"]
    SYNCGUIDES["syncGuideDocs()"]
    SYNCWORKFLOWS["syncWorkflowDocs()"]
    BUILDINDEX["buildSkillIndex()"]
    SYNCSKILLS["syncSkillPages(skillIndex)"]
    CLEANPUBLIC["cleanGeneratedPublicContent()"]
    GENMIRRORS["generateMarkdownMirrors()"]
    GENINDEX["generateIndexMirror()"]
    GENLLMS["generateLlmsTxt()"]
    GENFULL["generateLlmsFullTxt()"]
    END["Build Complete"]
    
    START --> BUILDMAP
    BUILDMAP --> CLEAN
    CLEAN --> SYNCCORE
    SYNCCORE --> SYNCGUIDES
    SYNCGUIDES --> SYNCWORKFLOWS
    SYNCWORKFLOWS --> BUILDINDEX
    BUILDINDEX --> SYNCSKILLS
    SYNCSKILLS --> CLEANPUBLIC
    CLEANPUBLIC --> GENMIRRORS
    GENMIRRORS --> GENINDEX
    GENINDEX --> GENLLMS
    GENLLMS --> GENFULL
    GENFULL --> END
```

**Diagram: sync-content.mjs Execution Sequence**

The pipeline executes in three phases:

1. **Preparation** (lines 610-611): Build link map for path resolution
2. **Content synchronization** (lines 612-628): Transform and write markdown files with metadata
3. **LLM content generation** (lines 630-635): Create mirrors, llms.txt, llms-full.txt

Sources: [site/scripts/sync-content.mjs:607-640]()

### Directory Structure and Constants

```mermaid
graph LR
    ROOT["ROOT<br/>repo root"]
    DOCSDIR["DOCS_DIR<br/>site/src/content/docs"]
    PUBLICDIR["PUBLIC_DIR<br/>site/public"]
    
    ROOT -->|"syncCoreDocs()"| DOCSDIR
    ROOT -->|"syncGuideDocs()"| DOCSDIR
    ROOT -->|"syncWorkflowDocs()"| DOCSDIR
    ROOT -->|"syncSkillPages()"| DOCSDIR
    
    DOCSDIR -->|"generateMarkdownMirrors()"| PUBLICDIR
    DOCSDIR -->|"generateLlmsTxt()"| PUBLICDIR
    DOCSDIR -->|"generateLlmsFullTxt()"| PUBLICDIR
```

**Diagram: Directory Flow and Key Constants**

| Constant | Value | Purpose |
|----------|-------|---------|
| `ROOT` | `../../` from sync-content.mjs | Repository root directory |
| `DOCS_DIR` | `site/src/content/docs` | Starlight content directory (Astro input) |
| `PUBLIC_DIR` | `site/public` | Static assets directory (LLM outputs) |
| `GITHUB_BLOB` | `https://github.com/jeffallan/claude-skills/blob/main` | Base URL for GitHub source links |
| `BASE_PATH` | `/claude-skills` | Site base path for GitHub Pages |
| `pageManifest` | `[]` | Global array tracking all synced pages |

Sources: [site/scripts/sync-content.mjs:14-21]()

## Link Rewriting System

### Link Map Construction

The `buildLinkMap()` function creates a Map registry of path variants to site URLs, enabling the `rewriteLinks()` function to resolve internal references correctly:

```mermaid
graph TB
    BUILDLINKMAP["buildLinkMap()"]
    COREDOCS["CORE_DOCS array"]
    GUIDEDOCS["GUIDE_DOCS array"]
    WORKFLOWFILES["docs/workflow/*.md"]
    COMMANDFILES["commands/*/COMMAND.md"]
    
    LINKMAP["linkMap<br/>Map<string, string>"]
    
    ADDVARIANTS["addLinkVariants()<br/>Generate path variations"]
    
    BUILDLINKMAP --> COREDOCS
    BUILDLINKMAP --> GUIDEDOCS
    BUILDLINKMAP --> WORKFLOWFILES
    BUILDLINKMAP --> COMMANDFILES
    
    COREDOCS --> ADDVARIANTS
    GUIDEDOCS --> ADDVARIANTS
    WORKFLOWFILES --> LINKMAP
    COMMANDFILES --> LINKMAP
    
    ADDVARIANTS --> LINKMAP
    
    LINKMAP -.example.-> VARIANT1["'README.md' → '/claude-skills/readme/'"]
    LINKMAP -.example.-> VARIANT2["'./QUICKSTART.md' → '/claude-skills/getting-started/'"]
    LINKMAP -.example.-> VARIANT3["'LICENSE' → 'https://github.com/.../LICENSE'"]
```

**Diagram: Link Map Construction Process**

The `addLinkVariants()` helper generates three path variants for each source file:

1. Full path (e.g., `QUICKSTART.md`)
2. Relative path (e.g., `./QUICKSTART.md`)
3. Basename only (e.g., `QUICKSTART.md`)

Sources: [site/scripts/sync-content.mjs:61-99](), [site/scripts/sync-content.mjs:101-110]()

### Link Rewriting Logic

The `rewriteLinks()` function transforms markdown links using the linkMap and handles special cases:

```mermaid
graph TB
    INPUT["Markdown link: [text](url)"]
    CHECK1{{"External URL or<br/>anchor-only?"}}
    SKIP["Return unchanged"]
    
    CHECK2{{"In linkMap?"}}
    RESOLVE["Resolve from linkMap"]
    
    CHECK3{{"Absolute path<br/>without BASE_PATH?"}}
    ADDBASE["Prepend BASE_PATH"]
    
    RETURN["Return rewritten link"]
    
    INPUT --> CHECK1
    CHECK1 -->|"http:// or #"| SKIP
    CHECK1 -->|"Internal"| CHECK2
    
    CHECK2 -->|"Yes"| RESOLVE
    RESOLVE --> RETURN
    
    CHECK2 -->|"No"| CHECK3
    CHECK3 -->|"Yes"| ADDBASE
    ADDBASE --> RETURN
    CHECK3 -->|"No"| RETURN
```

**Diagram: rewriteLinks() Decision Flow**

The function preserves anchor fragments by splitting URLs at `#` and reattaching anchors after resolution:

| Input | linkMap Lookup | Output |
|-------|---------------|---------|
| `[guide](WORKFLOW_COMMANDS.md)` | `WORKFLOW_COMMANDS.md` → `/claude-skills/guides/workflow-commands/` | `[guide](/claude-skills/guides/workflow-commands/)` |
| `[skill](../react-expert/SKILL.md#hooks)` | `react-expert/SKILL.md` → `/claude-skills/skills/frontend/react-expert/` | `[skill](/claude-skills/skills/frontend/react-expert/#hooks)` |
| `[license](LICENSE)` | `LICENSE` → `https://github.com/.../LICENSE` | `[license](https://github.com/.../LICENSE)` |

Sources: [site/scripts/sync-content.mjs:144-170]()

## Content Transformation Pipeline

### Frontmatter Processing

```mermaid
graph LR
    STRIPFM["stripFrontmatter(content)"]
    PARSEFM["parseFrontmatter(content)"]
    YAMLLOAD["yaml.load()"]
    STARLIGHTFM["starlightFrontmatter(fields)"]
    YAMLDUMP["yaml.dump()"]
    
    STRIPFM -->|"{ frontmatter, body }"| PARSEFM
    PARSEFM --> YAMLLOAD
    YAMLLOAD -->|"{ data, body }"| STARLIGHTFM
    STARLIGHTFM --> YAMLDUMP
    YAMLDUMP -->|"---\ntitle: ...\n---"| OUTPUT["Output file"]
```

**Diagram: Frontmatter Transformation Functions**

The pipeline uses three frontmatter processing functions:

1. **stripFrontmatter()**: Extracts YAML frontmatter and body using regex `^---\n([\s\S]*?)\n---\n([\s\S]*)$`
2. **parseFrontmatter()**: Combines stripping with YAML parsing via `yaml.load()`
3. **starlightFrontmatter()**: Converts field objects to YAML with `yaml.dump()` options: `lineWidth: -1`, `quotingType: '"'`

Sources: [site/scripts/sync-content.mjs:118-142]()

### Content Cleaning Functions

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `stripHtmlCommentTags()` | Remove `<!-- TAG -->text<!-- /TAG -->` patterns while keeping inner text | Regex: `/<!--\s*\w+\s*-->([^<]+?)<!--\s*\/\w+\s*-->/g` replacement: `$1` |
| `extractH1()` | Extract top-level heading from markdown body | Regex: `/^#\s+(.+)$/m` |
| `removeH1()` | Remove top-level heading (Starlight displays frontmatter title) | Regex: `/^#\s+.+\n*/m` replacement: empty string |

Sources: [site/scripts/sync-content.mjs:130-137](), [site/scripts/sync-content.mjs:172-175]()

### Core Docs Synchronization

The `syncCoreDocs()` function transforms six core files defined in the `CORE_DOCS` array:

```mermaid
graph TB
    COREDOCS["CORE_DOCS array<br/>(6 entries)"]
    
    ENTRY["{ src, dest, title, description, category }"]
    
    READ["Read source file<br/>from ROOT/src"]
    STRIP["stripFrontmatter()"]
    REMOVEH1["removeH1()"]
    CLEANTAGS["stripHtmlCommentTags()"]
    CLEANHTML["Remove GitHub-specific HTML"]
    REWRITE["rewriteLinks()"]
    BUILDFM["starlightFrontmatter()"]
    WRITE["Write to DOCS_DIR/dest"]
    MANIFEST["Add to pageManifest"]
    
    COREDOCS --> ENTRY
    ENTRY --> READ
    READ --> STRIP
    STRIP --> REMOVEH1
    REMOVEH1 --> CLEANTAGS
    CLEANTAGS --> CLEANHTML
    CLEANHTML --> REWRITE
    REWRITE --> BUILDFM
    BUILDFM --> WRITE
    WRITE --> MANIFEST
```

**Diagram: syncCoreDocs() Transformation Steps**

The CORE_DOCS array maps source files to destinations:

| Source | Destination | Title | Category |
|--------|-------------|-------|----------|
| `QUICKSTART.md` | `getting-started.md` | Getting Started | docs |
| `SKILLS_GUIDE.md` | `skills-guide.md` | Skills Guide | docs |
| `README.md` | `readme.md` | README | project |
| `CONTRIBUTING.md` | `contributing.md` | Contributing | project |
| `CHANGELOG.md` | `changelog.md` | Changelog | project |
| `ROADMAP.md` | `roadmap.md` | Roadmap | project |

Additional cleanup at line 214: removes GitHub-specific HTML (`<p align="center">...</p>` blocks containing badges and images).

Sources: [site/scripts/sync-content.mjs:40-47](), [site/scripts/sync-content.mjs:199-225]()

### Workflow Docs Synchronization

The `syncWorkflowDocs()` function processes all markdown files in `docs/workflow/`:

```mermaid
graph TB
    WORKFLOWDIR["docs/workflow/ directory"]
    FILES["*.md files"]
    
    READ["Read file"]
    STRIP["stripFrontmatter()"]
    EXTRACTH1["extractH1()"]
    REMOVEH1["removeH1()"]
    CLEANTAGS["stripHtmlCommentTags()"]
    REWRITE["rewriteLinks()"]
    
    EXTRACTDESC["Extract description<br/>from first paragraph"]
    FALLBACKTITLE["Generate title from filename<br/>if h1 missing"]
    
    BUILDFM["starlightFrontmatter()"]
    WRITE["Write to workflows/*.md"]
    MANIFEST["Add to pageManifest"]
    
    WORKFLOWDIR --> FILES
    FILES --> READ
    READ --> STRIP
    STRIP --> EXTRACTH1
    EXTRACTH1 --> REMOVEH1
    REMOVEH1 --> CLEANTAGS
    CLEANTAGS --> REWRITE
    
    REWRITE --> EXTRACTDESC
    EXTRACTH1 --> FALLBACKTITLE
    
    EXTRACTDESC --> BUILDFM
    FALLBACKTITLE --> BUILDFM
    BUILDFM --> WRITE
    WRITE --> MANIFEST
```

**Diagram: syncWorkflowDocs() Processing Flow**

Description extraction logic (line 274): finds first paragraph that doesn't start with `#`, `|`, or `-`, truncates to 160 characters.

Title fallback (line 273): if no H1 found, converts filename to title case (e.g., `discovery-create.md` → `Discovery Create`).

Sources: [site/scripts/sync-content.mjs:256-286]()

## Skill Page Synchronization

### Skill Index Building

The `buildSkillIndex()` function creates a cross-reference map for the `related-skills` linking system:

```mermaid
graph TB
    SKILLSDIR["skills/ directory"]
    DIRS["Scan subdirectories"]
    
    SKILLMD["Read SKILL.md"]
    PARSEFM["parseFrontmatter()"]
    EXTRACTDOMAIN["Extract metadata.domain"]
    EXTRACTH1["extractH1()"]
    
    INDEX["Map<skillName, { domain, title }>"]
    
    SKILLSDIR --> DIRS
    DIRS --> SKILLMD
    SKILLMD --> PARSEFM
    PARSEFM --> EXTRACTDOMAIN
    PARSEFM --> EXTRACTH1
    
    EXTRACTDOMAIN --> INDEX
    EXTRACTH1 --> INDEX
    
    INDEX -.example.-> ENTRY1["'react-expert' → { domain: 'frontend', title: 'React Expert' }"]
    INDEX -.example.-> ENTRY2["'nestjs-expert' → { domain: 'backend', title: 'NestJS Expert' }"]
```

**Diagram: buildSkillIndex() Cross-Reference Map**

The index is used by `syncSkillPages()` to resolve `related-skills` frontmatter into clickable links.

Sources: [site/scripts/sync-content.mjs:290-309]()

### Skill Page Transformation

The `syncSkillPages(skillIndex)` function applies specialized transformations for skill pages:

```mermaid
graph TB
    SKILLMD["SKILL.md file"]
    PARSEFM["parseFrontmatter()"]
    
    EXTRACT["Extract metadata fields:<br/>domain, role, scope,<br/>output-format, triggers,<br/>related-skills, description"]
    
    BUILDMETA["Build metadata table<br/>with DOMAIN_LABELS"]
    BUILDTRIGGERS["Build triggers block"]
    BUILDRELATED["Build related-skills block<br/>with skillIndex links"]
    
    REWRITEREFS["Rewrite reference table<br/>to GitHub blob URLs"]
    REWRITELINKS["rewriteLinks()"]
    
    BRANDEDFM["Build branded frontmatter:<br/>title: 'Agent Skills | ...'<br/>description: 'Claude Skills | ...'<br/>sidebar.label: title"]
    
    WRITE["Write to skills/{domain}/{name}.md"]
    MANIFEST["Add to pageManifest<br/>category: 'skills:{domain}'"]
    
    SKILLMD --> PARSEFM
    PARSEFM --> EXTRACT
    
    EXTRACT --> BUILDMETA
    EXTRACT --> BUILDTRIGGERS
    EXTRACT --> BUILDRELATED
    
    BUILDMETA --> REWRITEREFS
    BUILDTRIGGERS --> REWRITEREFS
    BUILDRELATED --> REWRITEREFS
    
    REWRITEREFS --> REWRITELINKS
    REWRITELINKS --> BRANDEDFM
    
    BRANDEDFM --> WRITE
    WRITE --> MANIFEST
```

**Diagram: syncSkillPages() Specialized Transformations**

Key transformations specific to skill pages:

1. **Metadata table** (lines 340-349): Converts frontmatter to a two-column markdown table with domain labels from `DOMAIN_LABELS` map
2. **Triggers block** (lines 352-355): Formats triggers as bold-prefixed text
3. **Related skills block** (lines 358-369): Transforms comma-separated skill names into clickable links using skillIndex for URL resolution
4. **Reference link rewriting** (lines 372-376): Converts `` `references/file.md` `` to GitHub blob URLs
5. **Branded frontmatter** (lines 381-389): Adds SEO-optimized title/description with "Agent Skills for Claude Code" prefix and sidebar label override

Sources: [site/scripts/sync-content.mjs:313-403]()

### Domain Labels Mapping

The `DOMAIN_LABELS` constant maps internal domain identifiers to user-facing labels:

| Domain Key | Display Label |
|------------|---------------|
| `language` | Language |
| `backend` | Backend Frameworks |
| `frontend` | Frontend & Mobile |
| `infrastructure` | Infrastructure & Cloud |
| `api-architecture` | API & Architecture |
| `quality` | Quality & Testing |
| `devops` | DevOps & Operations |
| `security` | Security |
| `data-ml` | Data & ML |
| `platform` | Platform |
| `specialized` | Specialized |
| `workflow` | Workflow Skills |

This mapping is used in metadata tables (line 341) and in llms.txt categorization (line 535).

Sources: [site/scripts/sync-content.mjs:24-37]()

## Page Manifest System

### Manifest Structure

The `pageManifest` array accumulates metadata for every synced page:

```mermaid
graph TB
    MANIFEST["pageManifest<br/>Array of objects"]
    
    COREDOCS["syncCoreDocs()<br/>adds 6 entries"]
    GUIDEDOCS["syncGuideDocs()<br/>adds 5 entries"]
    WORKFLOWS["syncWorkflowDocs()<br/>adds N entries"]
    SKILLS["syncSkillPages()<br/>adds 66 entries"]
    
    COREDOCS --> MANIFEST
    GUIDEDOCS --> MANIFEST
    WORKFLOWS --> MANIFEST
    SKILLS --> MANIFEST
    
    MANIFEST -.structure.-> SCHEMA["{ siteUrl, title, description,<br/>category, contentFile }"]
    
    MANIFEST -.used by.-> GENMIRRORS["generateMarkdownMirrors()"]
    MANIFEST -.used by.-> GENLLMS["generateLlmsTxt()"]
    MANIFEST -.used by.-> GENFULL["generateLlmsFullTxt()"]
```

**Diagram: pageManifest Population and Usage**

Each manifest entry contains:

| Field | Type | Example | Purpose |
|-------|------|---------|---------|
| `siteUrl` | string | `/skills/frontend/react-expert/` | Relative URL path |
| `title` | string | `React Expert` | Page title |
| `description` | string | `React patterns and best practices` | SEO description |
| `category` | string | `skills:frontend` | Category for grouping in llms.txt |
| `contentFile` | string | `skills/frontend/react-expert.md` | Source file path in DOCS_DIR |

Sources: [site/scripts/sync-content.mjs:21](), [site/scripts/sync-content.mjs:223](), [site/scripts/sync-content.mjs:250](), [site/scripts/sync-content.mjs:284](), [site/scripts/sync-content.mjs:399]()

### Manifest-Driven Generation

The three LLM content generation functions iterate over pageManifest:

1. **generateMarkdownMirrors()** (lines 439-458): Creates `index.html.md` files by reading contentFile and adding H1 title
2. **generateLlmsTxt()** (lines 498-565): Groups entries by category, outputs categorized index with links to mirrors
3. **generateLlmsFullTxt()** (lines 569-603): Concatenates all content files in category order

Category-based grouping logic (lines 506-511):

```javascript
const groups = {};
for (const entry of pageManifest) {
  if (!groups[entry.category]) groups[entry.category] = [];
  groups[entry.category].push(entry);
}
```

Sources: [site/scripts/sync-content.mjs:439-603]()

## Astro Integration

### Pre-Build Hook

The sync pipeline integrates with Astro via package.json scripts:

```json
{
  "scripts": {
    "sync": "node scripts/sync-content.mjs",
    "build": "npm run sync && astro build"
  }
}
```

The `astro.config.mjs` configuration consumes synced content from DOCS_DIR:

```mermaid
graph LR
    SYNC["npm run sync<br/>sync-content.mjs"]
    DOCSDIR["site/src/content/docs/<br/>Synced markdown"]
    ASTROCONFIG["astro.config.mjs<br/>Starlight config"]
    ASTROBUILD["astro build<br/>Starlight renderer"]
    DIST["site/dist/<br/>Static HTML"]
    
    SYNC --> DOCSDIR
    DOCSDIR --> ASTROCONFIG
    ASTROCONFIG --> ASTROBUILD
    ASTROBUILD --> DIST
```

**Diagram: Astro Build Integration**

The sidebar configuration in `astro.config.mjs` uses `autogenerate` for skill domains, which reads directory structure from synced content:

```javascript
{
  label: 'Language',
  collapsed: true,
  autogenerate: { directory: 'skills/language' }
}
```

This means the 12 skill domain sections (lines 161-220) automatically populate based on files synced to `DOCS_DIR/skills/{domain}/`.

Sources: [site/astro.config.mjs:161-220]()

### Content Directory Structure

After sync, the DOCS_DIR contains:

```
site/src/content/docs/
├── getting-started.md
├── skills-guide.md
├── readme.md
├── contributing.md
├── changelog.md
├── roadmap.md
├── guides/
│   ├── workflow-commands.md
│   ├── common-ground.md
│   ├── atlassian-mcp-setup.md
│   ├── local-development.md
│   └── supported-agents.md
├── workflows/
│   ├── intake-phase.md
│   ├── discovery-create.md
│   ├── planning-epic-plan.md
│   └── ...
└── skills/
    ├── language/
    │   ├── go-expert.md
    │   ├── python-expert.md
    │   └── ...
    ├── backend/
    │   ├── nestjs-expert.md
    │   ├── django-expert.md
    │   └── ...
    └── ...
```

The `cleanSyncedContent()` function (lines 179-195) removes these directories before each sync to ensure clean regeneration.

Sources: [site/scripts/sync-content.mjs:179-195]()

## Error Handling and Edge Cases

### Missing File Handling

All sync functions check for file existence before processing:

```javascript
if (!fs.existsSync(srcPath)) {
  console.warn(`  SKIP ${src} (not found)`);
  continue;
}
```

This allows the pipeline to continue even if optional files are missing (e.g., workflow docs in early repo states).

Sources: [site/scripts/sync-content.mjs:202-205](), [site/scripts/sync-content.mjs:232-235](), [site/scripts/sync-content.mjs:258-261]()

### Link Rewriting Edge Cases

The `rewriteLinks()` function handles several edge cases:

1. **Anchor preservation**: Splits URLs at `#`, resolves path, reattaches anchor (lines 151-152)
2. **External URL passthrough**: Skips URLs starting with `http` or `#` (line 148)
3. **Relative path normalization**: Strips `./` prefix for linkMap lookup (line 155)
4. **Base path injection**: Adds BASE_PATH to absolute paths that lack it (lines 161-166)

Sources: [site/scripts/sync-content.mjs:144-170]()

### Directory Creation

The `ensureDir()` helper ensures parent directories exist before writing files:

```javascript
function ensureDir(dirPath) {
  fs.mkdirSync(dirPath, { recursive: true });
}
```

This handles nested paths like `skills/api-architecture/` without requiring manual directory creation.

Sources: [site/scripts/sync-content.mjs:114-116]()

## Performance Characteristics

The sync pipeline processes 100+ files in a single pass with minimal I/O:

| Operation | File Count | I/O Operations |
|-----------|------------|----------------|
| Core docs sync | 6 | 6 reads, 6 writes |
| Guide docs sync | 5 | 5 reads, 5 writes |
| Workflow docs sync | ~9 | ~9 reads, ~9 writes |
| Skill pages sync | 66 | 66 reads, 66 writes |
| Markdown mirrors | ~86 | 86 reads, 86 writes |
| Total | ~172 | ~344 I/O operations |

The pipeline completes in under 1 second on typical hardware because:

1. **Single-pass processing**: Each file is read once and written once
2. **In-memory link map**: Path resolution uses Map lookups (O(1)) instead of filesystem queries
3. **Synchronous I/O**: Uses `fs.readFileSync()` / `fs.writeFileSync()` to avoid async overhead for sequential operations
4. **Minimal parsing**: Only parses YAML frontmatter, not full markdown AST

Sources: [site/scripts/sync-content.mjs:1-641]()

---

# Page: Multi-Format Output

# Multi-Format Output

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/.gitignore](site/public/.gitignore)
- [site/scripts/sync-content.mjs](site/scripts/sync-content.mjs)
- [site/src/components/Header.astro](site/src/components/Header.astro)
- [site/src/components/SocialIcons.astro](site/src/components/SocialIcons.astro)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



## Purpose and Scope

This page documents the multi-format output generation system that transforms the Astro Starlight documentation site into an agent-consumable API. The system generates three distinct outputs alongside the HTML build: markdown mirrors for direct page access, `llms.txt` as a categorical index, and `llms-full.txt` as a complete documentation corpus. These outputs enable AI agents to navigate and consume documentation without HTML scraping.

For information about the pre-build content synchronization that prepares source content, see [Content Synchronization Pipeline](#6.1).

## The Three Output Formats

The multi-format system generates three agent-optimized outputs from the `pageManifest` array built during content synchronization:

| Output | Purpose | Consumer |
|--------|---------|----------|
| `index.html.md` files | Direct markdown access per page | Agents fetching specific pages |
| `llms.txt` | Categorical table of contents | Agents discovering available content |
| `llms-full.txt` | Complete concatenated corpus | Agents building comprehensive context |

### Markdown Mirrors

Each HTML page gets a corresponding `index.html.md` file at the same URL path. For example:
- HTML: `/claude-skills/skills/react-expert/index.html`
- Markdown: `/claude-skills/skills/react-expert/index.html.md`

These mirrors are pure markdown with no frontmatter—just the page title as H1 followed by the body content. Agents can fetch the markdown directly without parsing HTML or running JavaScript.

**Sources:** [site/scripts/sync-content.mjs:439-458](), [site/public/.gitignore:4-13]()

### llms.txt Index

The `llms.txt` file at `/claude-skills/llms.txt` provides a structured categorical index with links to all markdown mirrors. It groups content by category (docs, guides, skills by domain, workflows, project pages) and provides a one-line description for each page.

**Example structure:**
```markdown
# Claude Skills
> 66 specialized skills for Claude Code

## Docs
- [Getting Started](/claude-skills/getting-started/index.html.md): Installation and first steps
- [Skills Guide](/claude-skills/skills-guide/index.html.md): Decision trees for choosing skills

## Skills: Language
- [Python Pro](/claude-skills/skills/language/python-pro/index.html.md): Python 3.11+ expertise
- [TypeScript Architect](/claude-skills/skills/language/typescript-architect/index.html.md): TypeScript patterns

## Workflows
- [Discovery Phase](/claude-skills/workflows/discovery-phase/index.html.md): Research synthesis
...
```

**Sources:** [site/scripts/sync-content.mjs:498-565]()

### llms-full.txt Corpus

The `llms-full.txt` file at `/claude-skills/llms-full.txt` concatenates the full content of every page in category order, separated by `---` dividers. This provides a single-fetch option for agents building comprehensive project context.

The ordering matches `llms.txt`: docs → guides → skills (by domain) → workflows → project pages.

**Sources:** [site/scripts/sync-content.mjs:569-603]()

## Generation Pipeline

The multi-format outputs are generated during the pre-build phase by `sync-content.mjs`, after content synchronization builds the `pageManifest` array:

```mermaid
graph TB
    subgraph "Content Sync Phase"
        SYNC["syncCoreDocs()<br/>syncGuideDocs()<br/>syncWorkflowDocs()<br/>syncSkillPages()"]
        MANIFEST["pageManifest[]<br/>{siteUrl, title, description,<br/>category, contentFile}"]
    end
    
    subgraph "Cleanup Phase"
        CLEAN["cleanGeneratedPublicContent()"]
        REMOVE["Remove old .md files<br/>from public/"]
    end
    
    subgraph "Generation Phase"
        GEN_MIRRORS["generateMarkdownMirrors()"]
        GEN_INDEX["generateIndexMirror()"]
        GEN_LLMS["generateLlmsTxt()"]
        GEN_FULL["generateLlmsFullTxt()"]
    end
    
    subgraph "Output Files"
        MD_FILES["public/{path}/index.html.md<br/>per page"]
        INDEX_MD["public/index.html.md<br/>landing page"]
        LLMS["public/llms.txt<br/>categorical index"]
        FULL["public/llms-full.txt<br/>complete corpus"]
    end
    
    SYNC --> MANIFEST
    MANIFEST --> CLEAN
    CLEAN --> REMOVE
    REMOVE --> GEN_MIRRORS
    REMOVE --> GEN_INDEX
    REMOVE --> GEN_LLMS
    REMOVE --> GEN_FULL
    
    GEN_MIRRORS --> MD_FILES
    GEN_INDEX --> INDEX_MD
    GEN_LLMS --> LLMS
    GEN_FULL --> FULL
```

**Pipeline execution order:**

1. **Content Sync** ([6.1](#6.1)) populates `pageManifest` with metadata for all pages
2. **Cleanup** removes previously generated `.md` files to prevent stale artifacts
3. **Generation** produces all three output formats from the manifest
4. **Astro Build** runs separately, generating HTML from the same source

**Sources:** [site/scripts/sync-content.mjs:607-640]()

## Output Structure

### Directory Layout

All generated markdown files are placed in the `site/public/` directory, which Astro copies to the final build output. The `.gitignore` prevents these from being committed:

```
site/public/
├── llms.txt                              # Categorical index
├── llms-full.txt                         # Complete corpus
├── index.html.md                         # Landing page mirror
├── getting-started/
│   └── index.html.md                     # Per-page mirrors
├── skills/
│   ├── language/
│   │   ├── python-pro/
│   │   │   └── index.html.md
│   │   └── typescript-architect/
│   │       └── index.html.md
│   └── backend/
│       └── nestjs-expert/
│           └── index.html.md
├── guides/
│   ├── workflow-commands/
│   │   └── index.html.md
│   └── common-ground/
│       └── index.html.md
└── workflows/
    ├── discovery-phase/
    │   └── index.html.md
    └── planning-phase/
        └── index.html.md
```

**Sources:** [site/public/.gitignore:1-13]()

### Markdown Mirror Generation

The `generateMarkdownMirrors()` function iterates the `pageManifest` and creates one markdown file per page:

```mermaid
graph LR
    MANIFEST["pageManifest entry:<br/>{siteUrl, title, contentFile}"]
    READ["Read source from<br/>site/src/content/docs/{contentFile}"]
    STRIP["stripFrontmatter()<br/>extract body only"]
    ASSEMBLE["Assemble markdown:<br/>'# {title}\n\n{body}'"]
    WRITE["Write to<br/>public/{siteUrl}/index.html.md"]
    
    MANIFEST --> READ
    READ --> STRIP
    STRIP --> ASSEMBLE
    ASSEMBLE --> WRITE
```

The function reads the already-synchronized content from `site/src/content/docs/` (not the original source), strips Starlight frontmatter, and writes pure markdown with the title as H1.

**Sources:** [site/scripts/sync-content.mjs:439-458](), [site/scripts/sync-content.mjs:118-122]()

### llms.txt Index Generation

The `generateLlmsTxt()` function groups `pageManifest` entries by category and generates a structured index:

**Category ordering:**
1. `docs` - Core documentation pages
2. `guides` - How-to guides
3. `skills:{domain}` - Skills grouped by 12 domains (language, backend, frontend, etc.)
4. `workflows` - Workflow command pages
5. `project` - Project metadata pages

**Domain labels mapping:**
The `DOMAIN_LABELS` constant at [site/scripts/sync-content.mjs:24-37]() maps internal domain slugs to display names:

| Internal Domain | Display Label |
|----------------|---------------|
| `language` | Language |
| `backend` | Backend Frameworks |
| `frontend` | Frontend & Mobile |
| `infrastructure` | Infrastructure & Cloud |
| `api-architecture` | API & Architecture |
| `quality` | Quality & Testing |
| `devops` | DevOps & Operations |
| `security` | Security |
| `data-ml` | Data & ML |
| `platform` | Platform |
| `specialized` | Specialized |
| `workflow` | Workflow Skills |

The function iterates these categories in order, generating one section per category with links to markdown mirrors.

**Sources:** [site/scripts/sync-content.mjs:498-565](), [site/scripts/sync-content.mjs:24-37]()

### llms-full.txt Corpus Generation

The `generateLlmsFullTxt()` function concatenates all page bodies in the same category order:

```mermaid
graph TB
    ORDER["orderedCategories[]:<br/>['docs', 'guides',<br/>'skills:language', 'skills:backend', ...,<br/>'workflows', 'project']"]
    GROUP["Group pageManifest by category"]
    ITERATE["Iterate categories in order"]
    READ["For each page:<br/>read site/src/content/docs/{contentFile}"]
    STRIP["stripFrontmatter()<br/>extract body"]
    COLLECT["Collect sections[]:<br/>'# {title}\n\n{body}'"]
    JOIN["Join with '\n\n---\n\n'"]
    WRITE["Write to public/llms-full.txt"]
    
    ORDER --> GROUP
    GROUP --> ITERATE
    ITERATE --> READ
    READ --> STRIP
    STRIP --> COLLECT
    COLLECT --> JOIN
    JOIN --> WRITE
```

The output is a single text file where each page section is separated by `---` dividers. This allows agents to fetch the entire documentation corpus in one request.

**Sources:** [site/scripts/sync-content.mjs:569-603]()

## Integration with HTML Site

### Link Tag Advertisement

The HTML site advertises the availability of `llms.txt` via a `<link rel="alternate">` tag in the document HEAD:

[site/astro.config.mjs:37-45]():
```javascript
{
  tag: 'link',
  attrs: {
    rel: 'alternate',
    type: 'text/plain',
    href: '/claude-skills/llms.txt',
    title: 'LLM-friendly content',
  },
}
```

This follows the emerging `llms.txt` convention where the link tag serves as a discoverable pointer to machine-readable content. Agents parsing the HTML can detect this tag and fetch the structured index.

**Sources:** [site/astro.config.mjs:37-45]()

### Content Negotiation vs. Static Files

The current implementation uses **static co-generation** (Option A from the design doc): both HTML and markdown files are written at build time. This requires no runtime server logic and works with any CDN or static host.

The URL pattern is:
- **HTML:** `/path/to/page/` (or `/path/to/page/index.html`)
- **Markdown:** `/path/to/page/index.html.md`

Future implementations could add content negotiation via `Accept` header or query parameters, but static co-generation provides maximum compatibility.

**Sources:** [docs/ideas/documentation-site.md:77-93]()

## Cleanup and Build Integration

### Cleanup Strategy

The `cleanGeneratedPublicContent()` function removes all previously generated markdown files before regeneration to prevent stale artifacts:

```mermaid
graph TB
    CLEAN["cleanGeneratedPublicContent()"]
    FILES["Remove top-level files:<br/>llms.txt, llms-full.txt, index.html.md"]
    DIRS["For each content directory:<br/>getting-started/, skills-guide/,<br/>skills/, guides/, workflows/,<br/>contributing/, changelog/, roadmap/"]
    WALK["Walk directory tree"]
    REMOVE["Remove all index.html.md files"]
    RMDIR["Remove empty directories"]
    
    CLEAN --> FILES
    FILES --> DIRS
    DIRS --> WALK
    WALK --> REMOVE
    REMOVE --> RMDIR
```

The function uses a recursive `cleanDir()` helper that:
1. Walks the directory tree
2. Removes any `index.html.md` files found
3. Attempts to remove now-empty directories (fails silently if not empty)

This ensures regeneration starts clean without leftover files from deleted or moved pages.

**Sources:** [site/scripts/sync-content.mjs:407-435]()

### Build Script Integration

The multi-format generation is integrated into the npm build scripts:

**`package.json` scripts (implied from the code):**
```json
{
  "scripts": {
    "sync": "node scripts/sync-content.mjs",
    "build": "npm run sync && astro build"
  }
}
```

The build sequence:
1. **`npm run sync`** - Synchronizes content and generates markdown outputs
2. **`astro build`** - Builds HTML site (copies `public/` contents to final dist)

The `.gitignore` at [site/public/.gitignore:1-13]() prevents generated files from being committed to the repository.

**Sources:** [site/scripts/sync-content.mjs:607-640](), [site/public/.gitignore:1-13]()

## Design Rationale

### Why Dual-Format Matters

The dual-format serving pattern transforms the documentation site from a passive reference into an active data source for AI agents. Key benefits:

1. **No HTML scraping** - Agents fetch clean markdown directly, avoiding HTML parser complexity and JavaScript execution
2. **Selective loading** - `llms.txt` index allows agents to fetch only relevant pages instead of the full corpus
3. **Single-fetch option** - `llms-full.txt` provides comprehensive context in one request
4. **Format parity** - Markdown mirrors are generated from the same source that generates HTML, ensuring consistency

### Agent Consumption Patterns

The three-format system supports different agent interaction patterns:

| Pattern | Format Used | Use Case |
|---------|-------------|----------|
| **Discovery** | `llms.txt` | Agent scans available content, identifies relevant pages |
| **Targeted fetch** | `index.html.md` | Agent fetches specific skill or workflow page |
| **Full context** | `llms-full.txt` | Agent builds comprehensive understanding of entire project |

This architecture anticipates agents becoming first-class consumers of documentation, not just humans using web browsers.

**Sources:** [docs/ideas/documentation-site.md:56-120]()

### Version Data Injection

The landing page mirror and `llms.txt` inject current version statistics from `version.json`:

**Example from `generateIndexMirror()`:**
```javascript
const versionData = JSON.parse(fs.readFileSync(path.join(ROOT, 'version.json'), 'utf-8'));

const markdown = `# Claude Skills

> ${versionData.skillCount} specialized skills for Claude Code

## Stats

- **${versionData.skillCount}** specialized skills across 12 domains
- **${versionData.workflowCount}** project workflow commands
- **${versionData.referenceFileCount}** deep-dive reference files
...
```

This ensures agent-visible statistics stay synchronized with the actual skill and workflow counts managed by `version.json` (see [Version Management](#7.3)).

**Sources:** [site/scripts/sync-content.mjs:462-494](), [site/scripts/sync-content.mjs:498-504]()

---

# Page: Custom Components

# Custom Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/astro.config.mjs](site/astro.config.mjs)
- [site/public/.gitignore](site/public/.gitignore)
- [site/scripts/sync-content.mjs](site/scripts/sync-content.mjs)
- [site/src/components/Header.astro](site/src/components/Header.astro)
- [site/src/components/SocialIcons.astro](site/src/components/SocialIcons.astro)

</details>



This document describes the custom Astro components that extend the Starlight documentation site with additional functionality. These components override Starlight's default UI elements to add GitHub star display, markdown mirror navigation, and Mermaid diagram rendering.

For information about the content synchronization pipeline that populates the site, see [Content Synchronization Pipeline](#6.1). For details on the markdown mirrors themselves, see [Multi-Format Output](#6.2).

## Overview

The documentation site uses three custom integrations to enhance the default Starlight theme:

| Component | Purpose | Override Type |
|-----------|---------|---------------|
| `SocialIcons.astro` | Display live GitHub star count | Starlight component override |
| `Header.astro` | Add markdown mirror navigation link | Starlight component override |
| Mermaid script | Render diagram code blocks as SVG | Inline script in config |

These components are registered in the Starlight configuration and interact with the multi-format output system documented in [6.2](#6.2).

**Sources:** [site/astro.config.mjs:1-234]()

## Component Registration

Custom components are registered in the Starlight configuration using the `components` object. Starlight uses these paths to replace its default implementations.

```mermaid
graph TB
    subgraph "site/astro.config.mjs"
        CONFIG["starlight() config"]
        COMPONENTS["components: {}"]
        HEAD["head: []"]
    end
    
    subgraph "Component Overrides"
        SOCIAL["SocialIcons:<br/>./src/components/SocialIcons.astro"]
        HEADER["Header:<br/>./src/components/Header.astro"]
    end
    
    subgraph "Script Injection"
        MERMAID["Mermaid script tag<br/>type: module"]
        CDN["cdn.jsdelivr.net/<br/>mermaid@11"]
    end
    
    subgraph "Rendered Site"
        STARLAYOUT["Starlight Layout"]
        CUSTOMSOCIAL["Custom SocialIcons"]
        CUSTOMHEADER["Custom Header"]
        DIAGRAMS["Rendered Diagrams"]
    end
    
    CONFIG --> COMPONENTS
    CONFIG --> HEAD
    
    COMPONENTS --> SOCIAL
    COMPONENTS --> HEADER
    
    HEAD --> MERMAID
    MERMAID --> CDN
    
    STARLAYOUT --> CUSTOMSOCIAL
    STARLAYOUT --> CUSTOMHEADER
    MERMAID --> DIAGRAMS
    
    SOCIAL -.replaces.-> CUSTOMSOCIAL
    HEADER -.replaces.-> CUSTOMHEADER
```

**Component Registration Diagram** - How custom components integrate into Starlight

The registration happens at [site/astro.config.mjs:73-76]():

```yaml
components: {
  SocialIcons: './src/components/SocialIcons.astro',
  Header: './src/components/Header.astro',
}
```

**Sources:** [site/astro.config.mjs:73-76]()

## SocialIcons Component

The `SocialIcons.astro` component replaces Starlight's default social icons to add a live GitHub star count button that fetches the repository's star count from the GitHub API.

### Component Structure

```mermaid
graph LR
    subgraph "SocialIcons.astro"
        REPO["repo = 'jeffallan/claude-skills'"]
        MARKUP["<a> star-button"]
        SVG["GitHub icon SVG"]
        LABEL["star-label: 'Stars'"]
        COUNT["star-count span<br/>id='star-count'"]
        SCRIPT["<script is:inline>"]
    end
    
    subgraph "Client-Side Execution"
        FETCH["fetch() GitHub API"]
        API["api.github.com/repos/<br/>jeffallan/claude-skills"]
        PARSE["data.stargazers_count"]
        FORMAT["Format: 1.5k or 150"]
        UPDATE["textContent update"]
    end
    
    subgraph "Styling"
        FLEX["display: flex"]
        BORDER["border: 1px solid"]
        HOVER["hover: accent color"]
        TABULAR["font-variant-numeric:<br/>tabular-nums"]
    end
    
    REPO --> MARKUP
    MARKUP --> SVG
    MARKUP --> LABEL
    MARKUP --> COUNT
    MARKUP --> SCRIPT
    
    SCRIPT --> FETCH
    FETCH --> API
    API --> PARSE
    PARSE --> FORMAT
    FORMAT --> UPDATE
    UPDATE --> COUNT
    
    MARKUP --> FLEX
    FLEX --> BORDER
    BORDER --> HOVER
    COUNT --> TABULAR
```

**SocialIcons Data Flow** - API fetch and DOM update process

### Implementation Details

The component uses `is:inline` and `define:vars` to pass the repository name to a client-side script:

- **Repository variable**: Defined at [site/src/components/SocialIcons.astro:2]() as `const repo = 'jeffallan/claude-skills'`
- **API fetch**: Executed at [site/src/components/SocialIcons.astro:27-36]() using the GitHub REST API endpoint
- **Star count formatting**: Numbers ≥1000 are formatted as "1.5k" at [site/src/components/SocialIcons.astro:33]()
- **Tabular numerals**: Applied via `font-variant-numeric: tabular-nums` at [site/src/components/SocialIcons.astro:68]() to prevent layout shift

### Styling System

| CSS Property | Purpose | Location |
|--------------|---------|----------|
| `border-radius: 2rem` | Pill-shaped button | [site/src/components/SocialIcons.astro:51]() |
| `gap: 0.4em` | Space between icon and text | [site/src/components/SocialIcons.astro:48]() |
| `transition` | Smooth hover effects | [site/src/components/SocialIcons.astro:57]() |
| `white-space: nowrap` | Prevent text wrapping | [site/src/components/SocialIcons.astro:56]() |

**Sources:** [site/src/components/SocialIcons.astro:1-74]()

## Header Component

The `Header.astro` component extends Starlight's default header to add a markdown mirror link that allows users to view the raw markdown version of any page.

### Component Architecture

```mermaid
graph TB
    subgraph "Header.astro Imports"
        VCONFIG["virtual:starlight/user-config"]
        VLANG["LanguageSelect"]
        VSEARCH["Search"]
        VTITLE["SiteTitle"]
        VSOCIAL["SocialIcons"]
        VTHEME["ThemeSelect"]
    end
    
    subgraph "Mirror URL Calculation"
        PATHNAME["Astro.url.pathname"]
        CHECK["pathname.endsWith('/')"]
        APPEND["pathname + 'index.html.md'"]
        MIRRORURL["mirrorUrl"]
    end
    
    subgraph "Header Layout"
        TITLEWRAP["title-wrapper"]
        SEARCHAREA["Search component"]
        RIGHTGROUP["right-group"]
        SOCIALAREA["SocialIcons"]
        MDLINK["md-view-link"]
        THEMESEL["ThemeSelect"]
        LANGSEL["LanguageSelect"]
    end
    
    subgraph "Markdown Mirror Link"
        SVG["Document icon SVG"]
        HREF["href = mirrorUrl"]
        TITLE["title='View as Markdown'"]
    end
    
    PATHNAME --> CHECK
    CHECK --> APPEND
    APPEND --> MIRRORURL
    
    TITLEWRAP --> VTITLE
    SEARCHAREA --> VSEARCH
    RIGHTGROUP --> SOCIALAREA
    RIGHTGROUP --> MDLINK
    RIGHTGROUP --> THEMESEL
    RIGHTGROUP --> LANGSEL
    
    SOCIALAREA --> VSOCIAL
    
    MDLINK --> SVG
    MDLINK --> HREF
    MDLINK --> TITLE
    MIRRORURL --> HREF
```

**Header Component Structure** - Layout and mirror URL generation

### Mirror URL Generation

The mirror URL calculation happens at [site/src/components/Header.astro:13-14]():

```javascript
const pathname = Astro.url.pathname;
const mirrorUrl = pathname.endsWith('/') ? `${pathname}index.html.md` : `${pathname}/index.html.md`;
```

This ensures that for any page URL like `/claude-skills/skills/backend/nestjs-expert/`, the markdown mirror is accessible at `/claude-skills/skills/backend/nestjs-expert/index.html.md`.

### Visual Integration

The markdown link is positioned in the header's right group between the social icons and theme selector:

- **Grid layout**: Desktop layout defined at [site/src/components/Header.astro:82-89]() uses CSS Grid with three columns
- **Icon styling**: SVG document icon at [site/src/components/Header.astro:29-31]() uses `currentColor` for theme compatibility
- **Hover effects**: Color transition at [site/src/components/Header.astro:102-107]() changes to accent color on hover
- **Separator line**: Added via `::after` pseudo-element at [site/src/components/Header.astro:60-64]()

### Relationship to Multi-Format Output

```mermaid
graph LR
    subgraph "Build Pipeline"
        SYNC["sync-content.mjs"]
        MANIFEST["pageManifest[]"]
        MIRRORS["generateMarkdownMirrors()"]
    end
    
    subgraph "Public Directory"
        INDEXMD["public/skills/backend/<br/>nestjs-expert/index.html.md"]
        INDEXHTML["dist/skills/backend/<br/>nestjs-expert/index.html"]
    end
    
    subgraph "Header Component"
        PATHNAME["pathname detection"]
        CALC["mirrorUrl calculation"]
        LINK["<a href={mirrorUrl}>"]
    end
    
    subgraph "User Interaction"
        CLICK["User clicks<br/>markdown icon"]
        SERVE["Server returns<br/>text/plain"]
        DOWNLOAD["Browser displays<br/>or downloads"]
    end
    
    SYNC --> MANIFEST
    MANIFEST --> MIRRORS
    MIRRORS --> INDEXMD
    SYNC --> INDEXHTML
    
    INDEXHTML --> PATHNAME
    PATHNAME --> CALC
    CALC --> LINK
    
    LINK --> CLICK
    INDEXMD --> CLICK
    CLICK --> SERVE
    SERVE --> DOWNLOAD
```

**Markdown Mirror Access Flow** - From build to user interaction

The header component relies on the markdown mirrors generated by [6.2](#6.2)'s `generateMarkdownMirrors()` function at [site/scripts/sync-content.mjs:439-458]().

**Sources:** [site/src/components/Header.astro:1-109](), [site/scripts/sync-content.mjs:439-458]()

## Mermaid Integration

Mermaid diagram rendering is configured via an inline ES module script in the Astro config head, rather than as a separate component file.

### Integration Architecture

```mermaid
graph TB
    subgraph "astro.config.mjs head array"
        SCRIPT["script tag<br/>type: 'module'"]
        CONTENT["inline ES module"]
    end
    
    subgraph "Mermaid Initialization"
        IMPORT["import mermaid from<br/>cdn.jsdelivr.net/.../mermaid.esm.min.mjs"]
        INIT["mermaid.initialize()<br/>startOnLoad: false<br/>theme: 'dark'"]
    end
    
    subgraph "renderMermaid() Function"
        QUERY["querySelectorAll(<br/>'pre[data-language=mermaid]')"]
        LINES["querySelectorAll('.ec-line')"]
        EXTRACT["Extract textContent<br/>from lines"]
        CREATE["createElement('div')<br/>className: 'mermaid'"]
        REPLACE["replaceWith(div)"]
        RUN["mermaid.run()"]
    end
    
    subgraph "Event Listeners"
        ONLOAD["Initial: renderMermaid()"]
        ASTRO["astro:page-load<br/>listener"]
    end
    
    subgraph "Rendered Output"
        SVG["<svg> diagram"]
    end
    
    SCRIPT --> CONTENT
    CONTENT --> IMPORT
    IMPORT --> INIT
    
    INIT --> QUERY
    QUERY --> LINES
    LINES --> EXTRACT
    EXTRACT --> CREATE
    CREATE --> REPLACE
    REPLACE --> RUN
    
    ONLOAD --> QUERY
    ASTRO --> QUERY
    
    RUN --> SVG
```

**Mermaid Rendering Pipeline** - Code block transformation to SVG

### Implementation Details

The Mermaid script is injected at [site/astro.config.mjs:47-71]() with three key responsibilities:

1. **CDN import**: Loads Mermaid v11 from `cdn.jsdelivr.net` at [site/astro.config.mjs:52]()
2. **Theme configuration**: Sets dark theme at [site/astro.config.mjs:53]() to match Starlight's color scheme
3. **Code block detection**: Searches for `pre[data-language="mermaid"]` at [site/astro.config.mjs:56]()

### Code Block Transformation

The `renderMermaid()` function performs a multi-step transformation:

```mermaid
graph LR
    subgraph "Input: Expressive Code Block"
        PRE["<pre data-language='mermaid'>"]
        ECLINE1["<span class='ec-line'>graph TB</span>"]
        ECLINE2["<span class='ec-line'>A --> B</span>"]
    end
    
    subgraph "Extraction Process"
        LOOP["forEach((pre, i) => {...})"]
        COLLECT["Array.from(lines)"]
        MAP["map(line => line.textContent)"]
        JOIN["join('\\n')"]
    end
    
    subgraph "Output: Mermaid Container"
        DIV["<div class='mermaid'>"]
        DIVID["id='mermaid-0'"]
        CODE["textContent = mermaid code"]
    end
    
    subgraph "Mermaid Rendering"
        MRUN["mermaid.run()"]
        RENDER["Mermaid processes<br/>div.mermaid elements"]
        SVG["Replaces textContent<br/>with <svg>"]
    end
    
    PRE --> LOOP
    ECLINE1 --> COLLECT
    ECLINE2 --> COLLECT
    COLLECT --> MAP
    MAP --> JOIN
    JOIN --> CODE
    
    LOOP --> DIV
    DIV --> DIVID
    DIV --> CODE
    
    CODE --> MRUN
    MRUN --> RENDER
    RENDER --> SVG
```

**Mermaid Code Block Transformation** - From syntax-highlighted pre to SVG

### Event Handling

The script registers two execution contexts:

- **Initial load**: `renderMermaid()` called immediately at [site/astro.config.mjs:68]()
- **SPA navigation**: `astro:page-load` event listener at [site/astro.config.mjs:69]() for Astro's view transitions

This ensures diagrams render both on first page load and when navigating between pages without full page reloads.

### Line Extraction Logic

The line extraction at [site/astro.config.mjs:57-58]() is necessary because Astro's Expressive Code wraps each line in a `.ec-line` span:

```javascript
const lines = pre.querySelectorAll('.ec-line');
const code = Array.from(lines).map(line => line.textContent).join('\n');
```

This extracts the raw diagram code from the syntax-highlighted structure created by Expressive Code.

**Sources:** [site/astro.config.mjs:47-71]()

## Integration with Build Pipeline

```mermaid
graph TB
    subgraph "Pre-Build: sync-content.mjs"
        SYNC["npm run sync"]
        PAGES["Generate markdown pages"]
        MANIFEST["Build pageManifest"]
        MIRRORS["Generate markdown mirrors"]
    end
    
    subgraph "Astro Build"
        CONFIG["astro.config.mjs"]
        COMPS["Load custom components"]
        HEADSCRIPTS["Inject head scripts"]
        BUILD["npm run build"]
    end
    
    subgraph "Runtime: Browser"
        LOAD["Page load"]
        STARS["Fetch GitHub stars"]
        MDLINK["Render markdown link"]
        MERMAID["Render diagrams"]
    end
    
    subgraph "Outputs"
        HTML["dist/*.html<br/>with custom UI"]
        MD["public/**/*.html.md<br/>raw markdown"]
    end
    
    SYNC --> PAGES
    PAGES --> MANIFEST
    MANIFEST --> MIRRORS
    
    MIRRORS --> CONFIG
    CONFIG --> COMPS
    CONFIG --> HEADSCRIPTS
    COMPS --> BUILD
    HEADSCRIPTS --> BUILD
    BUILD --> HTML
    MIRRORS --> MD
    
    HTML --> LOAD
    LOAD --> STARS
    LOAD --> MDLINK
    LOAD --> MERMAID
    
    MDLINK -.links to.-> MD
```

**Build and Runtime Integration** - How components fit into the overall pipeline

The custom components integrate with the content synchronization pipeline documented in [6.1](#6.1):

1. **sync-content.mjs** generates markdown mirrors at [site/scripts/sync-content.mjs:439-458]()
2. **Header.astro** generates URLs pointing to those mirrors at [site/src/components/Header.astro:13-14]()
3. **Mermaid script** renders diagram syntax written in those markdown files
4. **SocialIcons.astro** operates independently of the pipeline, fetching live data at runtime

**Sources:** [site/astro.config.mjs:1-234](), [site/scripts/sync-content.mjs:439-458](), [site/src/components/Header.astro:1-109](), [site/src/components/SocialIcons.astro:1-74]()

---

# Page: Quality Assurance

# Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



## Purpose and Scope

This document covers the quality assurance system that validates skills, workflows, documentation, and version consistency across the claude-skills repository. The QA system implements multi-layer validation with strict exit codes (0=pass, 1=fail) enabling CI/CD integration and preventing broken skills from reaching production.

For information about creating and modifying skills, see [Creating and Modifying Skills](#2.4). For CI/CD deployment details, see [CI/CD Pipeline](#7.4).

---

## Overview

The quality assurance system consists of three validation layers operating on different artifact types:

| Validation Layer | Script | Primary Purpose | Exit Behavior |
|-----------------|--------|-----------------|---------------|
| Skill Validation | `validate-skills.py` | YAML frontmatter, references, cross-refs, counts | Fails on errors |
| Markdown Validation | `validate-markdown.py` | Table structure, code blocks, HTML comments | Fails on errors |
| Version Sync | `update-docs.py` | Ensures version.json synced to 7+ files | Fails if out of sync (--check mode) |

All validation scripts support both interactive use (human-readable output) and CI integration (--check mode, JSON output).

**Validation Flow Diagram**

```mermaid
graph TB
    DEV["Developer Changes"]
    
    subgraph "Local Validation"
        LOCAL_SKILL["python validate-skills.py<br/>--skill &lt;name&gt;"]
        LOCAL_MD["python validate-markdown.py"]
        LOCAL_DOCS["python update-docs.py"]
    end
    
    subgraph "CI Validation (validate.yml)"
        CI_SKILL["validate-skills.py"]
        CI_MD["validate-markdown.py --check"]
        CI_DOCS["update-docs.py --check"]
    end
    
    subgraph "Validation Results"
        PASS["Exit 0<br/>All checks pass"]
        FAIL["Exit 1<br/>Errors found"]
    end
    
    subgraph "Release Gate"
        TAG["git tag v*"]
        RELEASE["release.yml"]
        VALIDATE_WF["uses: validate.yml"]
        DEPLOY["Deploy to GitHub Pages"]
    end
    
    DEV --> LOCAL_SKILL
    DEV --> LOCAL_MD
    DEV --> LOCAL_DOCS
    
    LOCAL_SKILL --> CI_SKILL
    LOCAL_MD --> CI_MD
    LOCAL_DOCS --> CI_DOCS
    
    CI_SKILL --> PASS
    CI_SKILL --> FAIL
    CI_MD --> PASS
    CI_MD --> FAIL
    CI_DOCS --> PASS
    CI_DOCS --> FAIL
    
    PASS --> TAG
    FAIL -.blocks.-> TAG
    
    TAG --> RELEASE
    RELEASE --> VALIDATE_WF
    VALIDATE_WF --> DEPLOY
```

Sources: [.github/workflows/validate.yml:1-31](), [.github/workflows/release.yml:1-91]()

---

## Version Management System

### version.json: Single Source of Truth

The `version.json` file serves as the canonical source for all version and count metadata:

```json
{
  "version": "0.4.7",
  "skillCount": 66,
  "workflowCount": 9,
  "referenceFileCount": 365
}
```

This file is manually updated when making releases, then automatically propagated to all documentation files.

Sources: [version.json:1-6]()

### Synchronization Architecture

The `update-docs.py` script operates in two modes:

**Mode 1: Synchronization (default)**
- Reads `version.json`
- Updates version/count placeholders in 7+ files
- Commits changes

**Mode 2: Verification (--check)**
- Validates files match `version.json`
- Exits 1 if any file is out of sync
- Used in CI pipeline

**Synchronization Targets**

```mermaid
graph LR
    VER["version.json"]
    
    subgraph "Distribution Files"
        PLUGIN[".claude-plugin/plugin.json"]
        MARKET[".claude-plugin/marketplace.json"]
    end
    
    subgraph "Documentation Files"
        README["README.md"]
        QUICK["QUICKSTART.md"]
        ROADMAP["ROADMAP.md"]
    end
    
    subgraph "Generated Assets"
        SOCIAL["assets/social-preview.html"]
    end
    
    VER -->|"update-docs.py"| PLUGIN
    VER --> MARKET
    VER --> README
    VER --> QUICK
    VER --> ROADMAP
    VER --> SOCIAL
```

Sources: [scripts/validate-skills.py:188-195]()

---

## Skill Validation System

### Architecture: Strategy Pattern

The `validate-skills.py` script implements a modular checker system using the Strategy pattern. Each checker inherits from `BaseChecker` and validates a specific aspect of skill structure.

**Checker Class Hierarchy**

```mermaid
classDiagram
    class BaseChecker {
        <<abstract>>
        +name: str
        +category: str
        +_extract_frontmatter(Path) FrontmatterResult
        +check(Path, str)* list[ValidationIssue]
    }
    
    class YamlChecker {
        +name = "yaml"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class RequiredFieldsChecker {
        +name = "required-fields"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class MetadataFieldsChecker {
        +name = "metadata-fields"
        +category = "yaml"
        +check() list[ValidationIssue]
    }
    
    class CrossRefChecker {
        +name = "crossrefs"
        +_build_graph(Path) dict
        +_check_bidirectional() list
        +_check_orphans() list
        +check() list[ValidationIssue]
    }
    
    class WorkflowDefinitionChecker {
        +name = "workflow-definition"
        +check() list[ValidationIssue]
    }
    
    class ManifestDagChecker {
        +name = "manifest-dag"
        +_detect_cycles() list
        +_check_definition_consistency() list
        +check() list[ValidationIssue]
    }
    
    BaseChecker <|-- YamlChecker
    BaseChecker <|-- RequiredFieldsChecker
    BaseChecker <|-- MetadataFieldsChecker
    BaseChecker <|-- CrossRefChecker
    BaseChecker <|-- WorkflowDefinitionChecker
    BaseChecker <|-- ManifestDagChecker
```

Sources: [scripts/validate-skills.py:336-367]()

### Validation Categories

The script supports four validation categories via `--check` flag:

| Category | Checkers Included | Purpose |
|----------|-------------------|---------|
| `yaml` | YamlChecker, RequiredFieldsChecker, MetadataFieldsChecker, DescriptionFormatChecker, ScopeEnumChecker, OutputFormatEnumChecker, CoreWorkflowStepCountChecker, WhenToUseFormatChecker, SectionOrderChecker, LineCountChecker | YAML frontmatter structure and content |
| `references` | ReferencesDirectoryChecker, ReferenceFileCountChecker, NonStandardHeadersChecker | Reference file structure and standards compliance |
| `workflows` | WorkflowDefinitionChecker, ManifestDagChecker, WorkflowOrphanChecker | Workflow YAML definitions and manifest DAG |
| `crossrefs` | CrossRefChecker | Bidirectional related-skills validation and orphan detection |

Sources: [scripts/validate-skills.py:1825-1843]()

### YAML Frontmatter Validation

**Required Fields**

```yaml
---
name: skill-name                    # Required
description: Use when...            # Required
license: MIT
metadata:                           # Required
  author: https://github.com/...
  version: "1.0.0"
  triggers: keyword1, keyword2      # Required
  role: specialist                  # Required
  scope: implementation             # Required
  output-format: code               # Required
  domain: frontend                  # Required
  related-skills: skill1, skill2    # Required
---
```

**Validation Checks**

| Check | Class | Severity | Purpose |
|-------|-------|----------|---------|
| YAML Parsing | `YamlChecker` | ERROR | Validates frontmatter is parseable YAML |
| Required Fields | `RequiredFieldsChecker` | ERROR | Ensures `name` and `description` exist |
| Name Format | `NameFormatChecker` | ERROR | Validates name uses only `[a-zA-Z0-9-]+` |
| Description Length | `DescriptionLengthChecker` | WARNING | Warns if >1024 chars |
| Description Format | `DescriptionFormatChecker` | WARNING | Checks starts with "Use when" |
| Metadata Fields | `MetadataFieldsChecker` | ERROR | Validates all required metadata sub-fields |

Sources: [scripts/validate-skills.py:136-142](), [scripts/validate-skills.py:369-426](), [scripts/validate-skills.py:428-451]()

### Metadata Enum Validation

The system validates enumerated metadata fields against known values:

**Valid Enum Values**

```python
VALID_SCOPES = {
    "implementation", "review", "design", "system-design",
    "analysis", "testing", "infrastructure", "optimization", "architecture",
}

VALID_OUTPUT_FORMATS = {
    "code", "document", "report", "architecture",
    "analysis", "manifests", "specification", "schema",
    "analysis-and-code",
}

KNOWN_DOMAINS = {
    "language", "backend", "frontend", "infrastructure", "api-architecture",
    "quality", "devops", "security", "data-ml", "platform", "specialized",
    "workflow",
}
```

**Enum Checker Implementation**

The `MetadataEnumChecker` base class provides generic enum validation:

```python
class MetadataEnumChecker(BaseChecker):
    field_name: str = ""
    valid_values: frozenset[str] = frozenset()
    
    def check(self, skill_path: Path, skill_name: str) -> list[ValidationIssue]:
        # Extract metadata
        value = metadata.get(self.field_name)
        if value not in self.valid_values:
            return [ValidationIssue(severity=Severity.WARNING, ...)]
```

Specialized subclasses:
- `ScopeEnumChecker` validates `metadata.scope`
- `OutputFormatEnumChecker` validates `metadata.output-format`

Sources: [scripts/validate-skills.py:152-161](), [scripts/validate-skills.py:740-783]()

### Reference File Validation

**Directory Structure Requirements**

```
skills/skill-name/
├── SKILL.md           # Main skill file (80-100 non-blank lines)
└── references/        # Required directory
    ├── topic-a.md     # At least 1 reference file required
    ├── topic-b.md
    └── topic-c.md
```

**Reference File Checks**

| Check | Class | Severity | Purpose |
|-------|-------|----------|---------|
| Directory Exists | `ReferencesDirectoryChecker` | ERROR | Validates `references/` exists |
| File Count | `ReferenceFileCountChecker` | WARNING | Warns if no .md files found |
| Standard Headers | `NonStandardHeadersChecker` | ERROR | Detects non-spec headers like "Reference for:" and "Load when:" |

The `NonStandardHeadersChecker` enforces Agent Skills specification compliance by flagging project-specific headers that should be removed:

```python
# Checks first 10 lines for non-standard headers
has_ref_for = "Reference for:" in header_text
has_load_when = "Load when:" in header_text

if has_ref_for or has_load_when:
    # ERROR: must be removed
```

Sources: [scripts/validate-skills.py:640-738]()

### Cross-Reference System

The `CrossRefChecker` validates the bidirectional `related-skills` graph and detects orphaned skills.

**Cross-Reference Graph Structure**

```mermaid
graph TB
    subgraph "Graph Building (_build_graph)"
        SCAN["Scan skills/ directory"]
        EXTRACT["Extract metadata.related-skills"]
        PARSE["Split comma-separated values"]
        GRAPH["Build adjacency list<br/>dict[str, set[str]]"]
        
        SCAN --> EXTRACT
        EXTRACT --> PARSE
        PARSE --> GRAPH
    end
    
    subgraph "Bidirectional Check (_check_bidirectional)"
        ITERATE["For each skill → refs pair"]
        CHECK_REV["Check if ref → skill exists"]
        WARN_UNIDIRECTIONAL["WARNING: Unidirectional reference"]
        
        ITERATE --> CHECK_REV
        CHECK_REV --> WARN_UNIDIRECTIONAL
    end
    
    subgraph "Orphan Detection (_check_orphans)"
        BUILD_REF["Build set of referenced skills"]
        FIND_ORPHANS["Find skills with:<br/>- no outgoing refs<br/>- no incoming refs"]
        WARN_ORPHAN["WARNING: Orphan skill"]
        
        BUILD_REF --> FIND_ORPHANS
        FIND_ORPHANS --> WARN_ORPHAN
    end
    
    GRAPH --> ITERATE
    GRAPH --> BUILD_REF
```

**Example: Bidirectional Validation**

```
Skill A: related-skills: skill-b, skill-c
Skill B: related-skills: skill-a
Skill C: related-skills: skill-d

Result:
✓ A ↔ B (bidirectional)
⚠ A → C but C ↛ A (unidirectional warning)
⚠ C is orphan (references non-existent skill-d)
```

Sources: [scripts/validate-skills.py:1546-1630]()

### Workflow Validation

The workflow validation system checks YAML definitions and the manifest DAG structure.

**Workflow Definition Schema**

```yaml
command: "phase:command-name"
path: "commands/path/to/command.md"
description: "docs/workflow/description.md"
phase: "execution"              # Required for phased commands
status: "existing"              # existing | planned | deprecated
inputs:
  - name: "ticket-key"
    type: "string"
    required: true
    description: "Jira ticket key"
outputs:
  - name: "implementation"
    type: "file"
requires:
  - "ticketing"
  - "documentation"
```

**Workflow Validation Checks**

| Check | Validator | Purpose |
|-------|-----------|---------|
| Definition Schema | `WorkflowDefinitionChecker` | Required fields, enum values, path resolution |
| Manifest Structure | `ManifestDagChecker` | Phase dependencies, command references, DAG cycles |
| Orphan Detection | `WorkflowOrphanChecker` | .md files without YAML definitions |

**DAG Cycle Detection Algorithm**

```mermaid
graph TB
    subgraph "DFS Cycle Detection"
        INIT["Initialize colors:<br/>WHITE=unvisited<br/>GRAY=in-progress<br/>BLACK=completed"]
        START["For each WHITE node"]
        DFS["DFS(node):<br/>1. Mark GRAY<br/>2. Add to path<br/>3. Visit neighbors"]
        CHECK["If neighbor is GRAY?"]
        CYCLE["Cycle detected!<br/>Extract cycle from path"]
        CONTINUE["If neighbor is WHITE:<br/>Recurse DFS(neighbor)"]
        COMPLETE["Mark BLACK<br/>Remove from path"]
        
        INIT --> START
        START --> DFS
        DFS --> CHECK
        CHECK -->|Yes| CYCLE
        CHECK -->|No| CONTINUE
        CONTINUE --> COMPLETE
    end
```

The checker uses three colors (WHITE=0, GRAY=1, BLACK=2) to track visit status during DFS traversal:

```python
class DFSColor(IntEnum):
    WHITE = 0  # Unvisited
    GRAY = 1   # In progress
    BLACK = 2  # Completed

def _detect_cycles(self, phases: dict, manifest_path: Path):
    color = {node: DFSColor.WHITE for node in graph}
    path: list[str] = []
    
    def dfs(node: str):
        color[node] = DFSColor.GRAY
        path.append(node)
        for neighbor in graph.get(node, []):
            if color[neighbor] == DFSColor.GRAY:
                # Cycle detected: extract from path
                cycle = path[path.index(neighbor):] + [neighbor]
                issues.append(f"Cycle: {' -> '.join(cycle)}")
```

Sources: [scripts/validate-skills.py:959-1167](), [scripts/validate-skills.py:1169-1423](), [scripts/validate-skills.py:228-233]()

### Count Consistency Validation

The `CountConsistencyChecker` validates that skill and reference counts in documentation match actual counts.

**Count Detection Algorithm**

```python
# Count actual skills
skill_count = sum(
    1 for d in skills_dir.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
)

# Count actual reference files
ref_count = sum(1 for ref in skills_dir.rglob("references/*.md"))

# Check patterns in documentation files
skill_patterns = [
    r"(\d+)\s*(?:specialized\s+)?skills",
    r"(\d+)\s*Skills",
]

ref_patterns = [
    r"(\d+)\s*[Rr]eference\s*[Ff]iles",
]
```

**Files Checked**

```
.claude-plugin/plugin.json
.claude-plugin/marketplace.json
README.md
ROADMAP.md
QUICKSTART.md
assets/social-preview.html
```

Sources: [scripts/validate-skills.py:1474-1539]()

---

## Markdown Validation

The `validate-markdown.py` script checks for common markdown parsing issues that break documentation rendering.

### Validation Checks

| Check | Severity | Purpose |
|-------|----------|---------|
| HTML Comments in Tables | ERROR | Detects `<!--` inside table rows (breaks rendering) |
| Unclosed Code Blocks | ERROR | Validates ` ``` ` fences are properly closed |
| Table Column Consistency | WARNING | Ensures row column counts match header |
| Table Separator Format | ERROR | Validates separator rows use `---` format |

**Example: HTML Comment Detection**

```markdown
| Column 1 | Column 2 |
|----------|----------|
| Value    | <!-- comment --> | ❌ ERROR

| Column 1 | Column 2 |
|----------|----------|
| Value    | Data     | ✓ PASS
```

**Code Block Validation**

```python
# Tracks code fence state
in_code_block = False
code_fence_count = 0

for line in content.split("\n"):
    if line.strip().startswith("```"):
        in_code_block = not in_code_block
        code_fence_count += 1

if in_code_block:
    # ERROR: Unclosed code block
```

Sources: [.github/workflows/validate.yml:26-27]()

---

## CI/CD Integration

### Reusable Validation Workflow

The `validate.yml` workflow provides a reusable quality gate for all commits and releases.

**Workflow Definition**

```yaml
name: Validate Skills

on:
  workflow_call:

jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
        with:
          python-version: "3.x"
      - run: pip install pyyaml
      - run: python scripts/validate-skills.py
      - run: python scripts/validate-markdown.py --check
      - run: python scripts/update-docs.py --check
```

**Exit Code Behavior**

All validation steps must exit with code 0 for the workflow to pass:
- `validate-skills.py`: Exit 0 = no errors (warnings allowed), Exit 1 = errors found
- `validate-markdown.py --check`: Exit 0 = pass, Exit 1 = validation failures
- `update-docs.py --check`: Exit 0 = in sync, Exit 1 = out of sync

Sources: [.github/workflows/validate.yml:1-31]()

### Release Pipeline Integration

The `release.yml` workflow uses `validate.yml` as a quality gate before deployment.

**Release Flow**

```mermaid
graph TB
    PUSH["git push --tags v*"]
    
    subgraph "validate job (uses validate.yml)"
        V_SKILL["validate-skills.py"]
        V_MD["validate-markdown.py --check"]
        V_DOCS["update-docs.py --check"]
        V_RESULT["Exit 0 or 1"]
    end
    
    subgraph "release job (needs: validate)"
        EXTRACT["Extract version from tag"]
        CHANGELOG["Extract release notes<br/>from CHANGELOG.md"]
        BUILD["npm run build<br/>(documentation site)"]
        DEPLOY["Deploy to GitHub Pages"]
        RELEASE["Create GitHub Release"]
    end
    
    PUSH --> V_SKILL
    V_SKILL --> V_MD
    V_MD --> V_DOCS
    V_DOCS --> V_RESULT
    
    V_RESULT -->|Exit 0| EXTRACT
    V_RESULT -.->|Exit 1| BLOCK["❌ Release blocked"]
    
    EXTRACT --> CHANGELOG
    CHANGELOG --> BUILD
    BUILD --> DEPLOY
    DEPLOY --> RELEASE
```

**Key Integration Points**

1. **Quality Gate**: `needs: validate` blocks release on validation failures
2. **Version Extraction**: Tag name stripped to version number
3. **Changelog Parsing**: Awk script extracts version-specific notes
4. **Artifact Upload**: Site built and deployed atomically

```yaml
jobs:
  validate:
    uses: ./.github/workflows/validate.yml
  
  release:
    needs: validate  # Blocks if validation fails
    runs-on: ubuntu-latest
    steps:
      - name: Extract version from tag
        run: echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_OUTPUT
```

Sources: [.github/workflows/release.yml:1-91]()

---

## Local Development Workflow

### Running Validations Locally

Before committing changes, run validation scripts locally to catch issues early.

**Validate Single Skill**

```bash
# YAML frontmatter and structure
python scripts/validate-skills.py --skill react-expert

# References only
python scripts/validate-skills.py --skill react-expert --check references
```

**Validate All Skills**

```bash
# Full validation suite
python scripts/validate-skills.py

# JSON output for parsing
python scripts/validate-skills.py --format json
```

**Validate Markdown**

```bash
# Check all markdown files
python scripts/validate-markdown.py --check
```

**Sync Version Info**

```bash
# Update documentation with version.json counts
python scripts/update-docs.py

# Verify synchronization (CI mode)
python scripts/update-docs.py --check
```

Sources: [CONTRIBUTING.md:62-68]()

### Validation Output Format

**Table Format (Human-Readable)**

```
================================================================================
SKILL VALIDATION REPORT
================================================================================

SKILL ISSUES:
--------------------------------------------------------------------------------

  react-expert:
    [ERROR] yaml: Missing required field: description
    [WARN ] description-format: Description should start with 'Use when'

CROSS-REFERENCE ISSUES:
--------------------------------------------------------------------------------
  [WARN ] 'react-expert' references 'nextjs-developer' but not vice versa

================================================================================
SUMMARY
================================================================================
  Skills validated: 66
  Total errors:     1
  Total warnings:   2

  STATUS: FAILED (errors found)
```

**JSON Format (CI Integration)**

```json
{
  "results": [
    {
      "skill": "react-expert",
      "issues": [
        {
          "severity": "error",
          "check": "yaml",
          "message": "Missing required field: description",
          "file": "skills/react-expert/SKILL.md"
        }
      ],
      "has_errors": true,
      "has_warnings": false
    }
  ],
  "summary": {
    "total_skills": 66,
    "total_errors": 1,
    "total_warnings": 2,
    "has_errors": true
  }
}
```

Sources: [scripts/validate-skills.py:1659-1739]()

---

## Validation Issue Severity

The validation system uses two severity levels with different behavioral implications:

| Severity | Exit Code Impact | Use Cases |
|----------|------------------|-----------|
| `ERROR` | Causes exit 1 | Missing required fields, YAML parse errors, broken references, DAG cycles |
| `WARNING` | Allows exit 0 | Style issues, enum suggestions, unidirectional cross-refs, orphan skills |

**Severity Decision Matrix**

```mermaid
graph TD
    ISSUE["Validation Issue"]
    
    BREAK["Breaks functionality?"]
    SPEC["Violates spec?"]
    CONSISTENCY["Breaks consistency?"]
    
    ERROR["Severity: ERROR"]
    WARNING["Severity: WARNING"]
    
    ISSUE --> BREAK
    BREAK -->|Yes| ERROR
    BREAK -->|No| SPEC
    
    SPEC -->|Yes| ERROR
    SPEC -->|No| CONSISTENCY
    
    CONSISTENCY -->|Yes| ERROR
    CONSISTENCY -->|No| WARNING
```

**Examples**

```python
# ERROR: Breaks functionality
ValidationIssue(
    severity=Severity.ERROR,
    message="Missing SKILL.md file"
)

# ERROR: Violates Agent Skills spec
ValidationIssue(
    severity=Severity.ERROR,
    message="Has non-standard headers ('Reference for:') - must be removed"
)

# WARNING: Style suggestion
ValidationIssue(
    severity=Severity.WARNING,
    message="Description should start with 'Use when' (trigger-only format)"
)

# WARNING: Graph inconsistency (non-breaking)
ValidationIssue(
    severity=Severity.WARNING,
    message="'react-expert' references 'nextjs-developer' but not vice versa"
)
```

Sources: [scripts/validate-skills.py:223-226](), [scripts/validate-skills.py:244-259]()

---

## Data Classes and Type System

The validation system uses dataclasses for type-safe issue tracking and reporting.

**Type Hierarchy**

```mermaid
classDiagram
    class Severity {
        <<enumeration>>
        ERROR
        WARNING
    }
    
    class ValidationIssue {
        +skill: str
        +check: str
        +severity: Severity
        +message: str
        +file: str | None
        +to_dict() dict
    }
    
    class ValidationResult {
        +skill: str
        +issues: list[ValidationIssue]
        +has_errors: bool
        +has_warnings: bool
        +to_dict() dict
    }
    
    class ValidationReport {
        +results: list[ValidationResult]
        +count_issues: list[ValidationIssue]
        +workflow_issues: list[ValidationIssue]
        +crossref_issues: list[ValidationIssue]
        +has_errors: bool
        +total_errors: int
        +total_warnings: int
        +to_dict() dict
    }
    
    class FrontmatterResult {
        +frontmatter: dict
        +body: str
        +skill_md: Path
    }
    
    ValidationIssue --> Severity
    ValidationResult --> ValidationIssue
    ValidationReport --> ValidationResult
    ValidationReport --> ValidationIssue
```

**FrontmatterResult Usage**

The `_extract_frontmatter()` helper safely extracts YAML frontmatter and body:

```python
@dataclass
class FrontmatterResult:
    frontmatter: dict      # Parsed YAML
    body: str              # Markdown content after frontmatter
    skill_md: Path         # Path to SKILL.md file

# Usage in checkers
result = self._extract_frontmatter(skill_path)
if result is None:
    return []  # YamlChecker will report parse errors

metadata = result.frontmatter.get("metadata", {})
```

Sources: [scripts/validate-skills.py:223-331]()

---

## Checker Registration System

The `SkillValidator` class registers and orchestrates all checkers.

**Checker Registration**

```python
class SkillValidator:
    def __init__(self, check_category: str | None = None, skill_filter: str | None = None):
        # Register all checkers
        all_checkers = [
            YamlChecker(),
            RequiredFieldsChecker(),
            MetadataFieldsChecker(),
            NameFormatChecker(),
            DescriptionLengthChecker(),
            DescriptionFormatChecker(),
            ScopeEnumChecker(),
            OutputFormatEnumChecker(),
            CoreWorkflowStepCountChecker(),
            WhenToUseFormatChecker(),
            SectionOrderChecker(),
            LineCountChecker(),
            ReferencesDirectoryChecker(),
            ReferenceFileCountChecker(),
            NonStandardHeadersChecker(),
        ]
        
        # Filter by category if specified
        if check_category:
            self.checkers = [c for c in all_checkers if c.category == check_category]
        else:
            self.checkers = all_checkers
```

**Validation Execution**

```python
def validate(self) -> ValidationReport:
    report = ValidationReport()
    
    # Find all skill directories
    skill_dirs = sorted([
        d for d in self.skills_dir.iterdir()
        if d.is_dir() and not d.name.startswith(".")
    ])
    
    # Run checks on each skill
    for skill_dir in skill_dirs:
        result = ValidationResult(skill=skill_dir.name)
        for checker in self.checkers:
            issues = checker.check(skill_dir, skill_dir.name)
            result.issues.extend(issues)
        report.results.append(result)
    
    return report
```

Sources: [scripts/validate-skills.py:1747-1818]()

---

## YAML Parsing Strategy

The validation system supports environments with and without PyYAML.

**Dual Parser Architecture**

```python
try:
    import yaml
    HAS_PYYAML = True
except ImportError:
    HAS_PYYAML = False

def parse_yaml(yaml_str: str) -> dict:
    """Parse YAML using PyYAML if available, otherwise use simple parser."""
    if HAS_PYYAML:
        return yaml.safe_load(yaml_str) or {}
    return simple_yaml_parse(yaml_str)
```

**Simple Parser Implementation**

The fallback parser handles skill frontmatter structure:

```python
def simple_yaml_parse(yaml_str: str) -> dict:
    """
    Simple YAML parser for skill frontmatter:
    - Simple key: value pairs
    - Lists with - prefix
    - One level of nested mappings (metadata:)
    """
    result = {}
    current_key = None
    current_collection = None
    collection_type = None  # "list" or "dict"
    
    for line in yaml_str.strip().split("\n"):
        # Handle list items (  - item)
        if line.startswith("  - "):
            if collection_type == "list":
                current_collection.append(line.strip().lstrip("- "))
        
        # Handle nested mappings (  key: value)
        elif line.startswith("  ") and ":" in line:
            if collection_type == "dict":
                key, value = line.strip().split(":", 1)
                current_collection[key.strip()] = value.strip().strip('"')
        
        # Handle top-level keys
        elif ":" in line and not line.startswith(" "):
            # Save previous collection
            if current_key:
                result[current_key] = current_collection
            
            # Parse new key
            key, value = line.split(":", 1)
            if value.strip():
                result[key.strip()] = value.strip().strip('"')
            else:
                current_key = key.strip()
                current_collection = None
                collection_type = None
    
    return result
```

This ensures CI environments without PyYAML can still run validation.

Sources: [scripts/validate-skills.py:32-129]()

---

## Validation Best Practices

### Pre-Commit Checklist

Run these commands before committing changes:

```bash
# 1. Validate the specific skill you modified
python scripts/validate-skills.py --skill your-skill-name

# 2. Check markdown syntax
python scripts/validate-markdown.py --check

# 3. Update documentation counts (if you added/removed skills)
python scripts/update-docs.py

# 4. Verify synchronization
python scripts/update-docs.py --check

# 5. Run full validation suite
python scripts/validate-skills.py
```

### Common Validation Errors

**Error: Missing YAML frontmatter**

```markdown
# React Expert

Your skill content here...
```

**Fix**: Add frontmatter at the top:

```markdown
---
name: react-expert
description: Use when building React applications...
metadata:
  triggers: react, hooks, components
  ...
---

# React Expert

Your skill content here...
```

**Error: Invalid name format**

```yaml
name: React Expert  # ❌ Contains space
```

**Fix**: Use hyphens only:

```yaml
name: react-expert  # ✓ Valid
```

**Error: Unidirectional cross-reference**

```yaml
# skills/react-expert/SKILL.md
metadata:
  related-skills: nextjs-developer, typescript-pro
```

```yaml
# skills/nextjs-developer/SKILL.md
metadata:
  related-skills: typescript-pro  # ❌ Doesn't reference react-expert
```

**Fix**: Add bidirectional reference:

```yaml
# skills/nextjs-developer/SKILL.md
metadata:
  related-skills: react-expert, typescript-pro  # ✓ Bidirectional
```

**Error: Non-standard reference headers**

```markdown
# Authentication Guide

> Reference for: NestJS Expert
> Load when: Implementing JWT authentication
```

**Fix**: Remove project-specific headers (not in Agent Skills spec):

```markdown
# Authentication Guide

This guide covers JWT authentication patterns in NestJS...
```

Sources: [CONTRIBUTING.md:62-68](), [scripts/validate-skills.py:696-737]()

---

# Page: Skill Validation

# Skill Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



The skill validation system ensures structural integrity, metadata consistency, and cross-reference correctness across all 66 skills before release. The `validate-skills.py` script implements a multi-layer validation strategy that prevents broken skills from reaching production by checking YAML frontmatter, enforcing the Description Trap rule, validating bidirectional cross-references, and verifying count consistency across documentation files.

For markdown syntax validation, see [Markdown Validation](#7.2). For version and count management, see [Version Management](#7.3). For CI/CD integration, see [CI/CD Pipeline](#7.4).

---

## Validation Architecture

The validation system uses the Strategy pattern with a base checker class and specialized checker implementations. Each checker focuses on a single validation concern and returns a list of issues with severity levels (ERROR or WARNING).

**Validation System Architecture**

```mermaid
graph TB
    CLI["CLI (main)"]
    VALIDATOR["SkillValidator"]
    REPORT["ValidationReport"]
    
    subgraph "Checker Categories"
        YAML_CAT["yaml category"]
        REF_CAT["references category"]
        WORKFLOW_CAT["workflows category"]
        XREF_CAT["crossrefs category"]
    end
    
    subgraph "YAML Checkers"
        YAML["YamlChecker"]
        REQ["RequiredFieldsChecker"]
        META["MetadataFieldsChecker"]
        NAME["NameFormatChecker"]
        DESC_LEN["DescriptionLengthChecker"]
        DESC_FMT["DescriptionFormatChecker"]
        SCOPE["ScopeEnumChecker"]
        OUTPUT["OutputFormatEnumChecker"]
        WORKFLOW["CoreWorkflowStepCountChecker"]
        WHEN["WhenToUseFormatChecker"]
        ORDER["SectionOrderChecker"]
        LINES["LineCountChecker"]
    end
    
    subgraph "Reference Checkers"
        REF_DIR["ReferencesDirectoryChecker"]
        REF_COUNT["ReferenceFileCountChecker"]
        REF_HDR["NonStandardHeadersChecker"]
    end
    
    subgraph "Cross-System Checkers"
        XREF["CrossRefChecker"]
        COUNT["CountConsistencyChecker"]
    end
    
    subgraph "Workflow Checkers"
        WF_DEF["WorkflowDefinitionChecker"]
        WF_DAG["ManifestDagChecker"]
        WF_ORPHAN["WorkflowOrphanChecker"]
    end
    
    CLI --> VALIDATOR
    VALIDATOR --> YAML_CAT
    VALIDATOR --> REF_CAT
    VALIDATOR --> XREF_CAT
    VALIDATOR --> WORKFLOW_CAT
    
    YAML_CAT --> YAML
    YAML_CAT --> REQ
    YAML_CAT --> META
    YAML_CAT --> NAME
    YAML_CAT --> DESC_LEN
    YAML_CAT --> DESC_FMT
    YAML_CAT --> SCOPE
    YAML_CAT --> OUTPUT
    YAML_CAT --> WORKFLOW
    YAML_CAT --> WHEN
    YAML_CAT --> ORDER
    YAML_CAT --> LINES
    
    REF_CAT --> REF_DIR
    REF_CAT --> REF_COUNT
    REF_CAT --> REF_HDR
    
    XREF_CAT --> XREF
    XREF_CAT --> COUNT
    
    WORKFLOW_CAT --> WF_DEF
    WORKFLOW_CAT --> WF_DAG
    WORKFLOW_CAT --> WF_ORPHAN
    
    YAML --> REPORT
    REQ --> REPORT
    META --> REPORT
    NAME --> REPORT
    DESC_LEN --> REPORT
    DESC_FMT --> REPORT
    SCOPE --> REPORT
    OUTPUT --> REPORT
    WORKFLOW --> REPORT
    WHEN --> REPORT
    ORDER --> REPORT
    LINES --> REPORT
    REF_DIR --> REPORT
    REF_COUNT --> REPORT
    REF_HDR --> REPORT
    XREF --> REPORT
    COUNT --> REPORT
    WF_DEF --> REPORT
    WF_DAG --> REPORT
    WF_ORPHAN --> REPORT
    
    REPORT --> CLI
```

**Sources:** [scripts/validate-skills.py:336-367](), [scripts/validate-skills.py:1746-1782]()

---

## YAML Frontmatter Validation

YAML validation ensures all skills have parseable frontmatter with required fields in the correct format. These checks prevent skill activation failures and ensure consistent metadata structure.

### Frontmatter Parsing

The `YamlChecker` validates that each skill's `SKILL.md` file starts with valid YAML frontmatter delimited by `---` markers. It uses PyYAML when available, falling back to a custom simple parser for basic YAML structures.

**Validation Process:**

| Check | Severity | Condition |
|-------|----------|-----------|
| Missing SKILL.md | ERROR | File does not exist |
| Missing opening delimiter | ERROR | Content does not start with `---` |
| Missing closing delimiter | ERROR | Less than 3 `---` delimiters found |
| YAML parse error | ERROR | Invalid YAML syntax |

**Sources:** [scripts/validate-skills.py:369-426](), [scripts/validate-skills.py:39-122]()

### Required Fields

The `RequiredFieldsChecker` enforces the Agent Skills specification requirement for `name` and `description` fields at the top level of the frontmatter.

```python
REQUIRED_FIELDS = ["name", "description"]
```

**Sources:** [scripts/validate-skills.py:136](), [scripts/validate-skills.py:428-451]()

### Name Format

The `NameFormatChecker` validates that skill names follow the pattern `^[a-zA-Z0-9-]+$` (letters, numbers, and hyphens only) and match the directory name.

**Validation Rules:**

| Pattern | Valid | Invalid |
|---------|-------|---------|
| Letters, numbers, hyphens | `react-expert`, `nestjs-pro` | `react(expert)`, `api-design!` |
| Directory match | `react-expert/` with `name: react-expert` | `react-expert/` with `name: react_expert` |

**Sources:** [scripts/validate-skills.py:139](), [scripts/validate-skills.py:453-486]()

### Description Format and Length

Two checkers enforce description standards:

**DescriptionFormatChecker** - Validates the "trigger-only" pattern to prevent the Description Trap (where agents follow brief descriptions instead of reading full skill content):

```yaml
# GOOD - Trigger-only
description: Use when building React 18+ applications requiring component architecture.

# BAD - Process included
description: Use for React development. First design components, then implement hooks.
```

**DescriptionLengthChecker** - Enforces maximum 1024 characters to prevent context bloat.

**Sources:** [scripts/validate-skills.py:138](), [scripts/validate-skills.py:513-536](), [scripts/validate-skills.py:488-511](), [CLAUDE.md:10-32]()

### Metadata Field Requirements

The `MetadataFieldsChecker` validates the `metadata` key structure and required sub-fields:

```yaml
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  triggers: keyword1, keyword2, keyword3
  role: specialist
  scope: implementation
  output-format: code
  domain: frontend
  related-skills: skill-a, skill-b
```

**Required Metadata Fields:**

| Field | Format | Validation |
|-------|--------|------------|
| `triggers` | Non-empty string | ERROR if missing/empty |
| `role` | String | ERROR if missing |
| `scope` | String | ERROR if missing |
| `output-format` | String | ERROR if missing |
| `domain` | String | ERROR if missing, WARNING if unknown |
| `related-skills` | Comma-separated skill names | WARNING if references non-existent skill |

**Sources:** [scripts/validate-skills.py:142](), [scripts/validate-skills.py:538-637](), [scripts/validate-skills.py:145-149]()

### Metadata Enum Validation

Two checkers validate enum-valued metadata fields against known values:

**ScopeEnumChecker** validates `metadata.scope`:
```python
VALID_SCOPES = {
    "implementation", "review", "design", "system-design",
    "analysis", "testing", "infrastructure", "optimization", "architecture",
}
```

**OutputFormatEnumChecker** validates `metadata.output-format`:
```python
VALID_OUTPUT_FORMATS = {
    "code", "document", "report", "architecture",
    "analysis", "manifests", "specification", "schema",
    "analysis-and-code",
}
```

These return WARNING (not ERROR) for unknown values to allow experimentation.

**Sources:** [scripts/validate-skills.py:152-161](), [scripts/validate-skills.py:767-783]()

---

## Content Structure Validation

Content structure checkers enforce consistency in skill body organization and length to maintain the progressive disclosure architecture.

### Core Workflow Steps

The `CoreWorkflowStepCountChecker` validates that the "Core Workflow" section contains exactly 5 numbered steps, enforcing a consistent workflow structure across all skills.

**Validation Logic:**

1. Search for `## Core Workflow` section
2. Extract section content until next H2 header
3. Count numbered list items matching `^\d+\.\s` pattern
4. Warn if count ≠ 5

**Sources:** [scripts/validate-skills.py:785-829]()

### When to Use Format

The `WhenToUseFormatChecker` validates that the "When to Use This Skill" section uses bullet list format rather than prose, making it easier to scan for activation conditions.

**Validation Logic:**

1. Find section matching `/##\s*When\s+to\s+Use(?:\s+This\s+Skill)?/i`
2. Extract content lines (excluding headers)
3. Check for bullet list markers (`-` or `*`)
4. Warn if majority of lines are prose (not bullets)

**Sources:** [scripts/validate-skills.py:831-880]()

### Section Order

The `SectionOrderChecker` validates that H2 headers appear in canonical order:

```python
CANONICAL_SECTIONS = [
    "Role Definition",
    "When to Use This Skill",
    "Core Workflow",
    "Reference Guide",
    "Constraints",
    "Output Templates",
    "Knowledge Reference",
    "Related Skills",
]
```

The checker extracts all H2 headers, filters to canonical sections, and verifies their relative order.

**Sources:** [scripts/validate-skills.py:164-173](), [scripts/validate-skills.py:882-918]()

### Line Count Enforcement

The `LineCountChecker` enforces the progressive disclosure architecture by validating that `SKILL.md` (excluding frontmatter) contains 80-100 non-blank lines. This ensures skills remain lean, with deep content moved to reference files.

```python
MIN_NON_BLANK_LINES = 80
MAX_NON_BLANK_LINES = 100
```

**Sources:** [scripts/validate-skills.py:176-177](), [scripts/validate-skills.py:920-953]()

---

## Reference File Validation

Reference file checkers validate the structure and content of the `references/` directory that implements progressive disclosure.

### Directory Existence

The `ReferencesDirectoryChecker` validates that each skill has a `references/` directory for deep content.

**Checks:**

| Condition | Severity | Message |
|-----------|----------|---------|
| `references/` missing | ERROR | "Missing references/ directory" |
| `references` exists but is not directory | ERROR | "'references' exists but is not a directory" |

**Sources:** [scripts/validate-skills.py:639-667]()

### File Count

The `ReferenceFileCountChecker` validates that the `references/` directory contains at least one `.md` file, warning if the directory is empty.

**Sources:** [scripts/validate-skills.py:669-693]()

### Non-Standard Headers

The `NonStandardHeadersChecker` enforces the Agent Skills specification by detecting and rejecting old project-specific headers that should be removed:

```markdown
# BAD - Non-standard headers
> Reference for: Skill Name
> Load when: Specific conditions

# GOOD - No headers required
# Topic Title

Content starts immediately...
```

The checker scans the first 10 lines of each reference file and reports ERROR if it finds "Reference for:" or "Load when:" headers.

**Sources:** [scripts/validate-skills.py:695-738]()

---

## Cross-Reference Validation

Cross-reference validation ensures the integrity of the skill relationship graph defined by `metadata.related-skills` fields.

**Cross-Reference Graph Building and Validation**

```mermaid
graph TB
    SCAN["Scan skills/"]
    PARSE["Parse frontmatter"]
    EXTRACT["Extract metadata.related-skills"]
    GRAPH["Build graph: skill → set(refs)"]
    
    subgraph "Bidirectional Check"
        CHECK_BI["For each skill → ref pair"]
        LOOKUP["Check if ref → skill exists"]
        WARN_BI["Warn if unidirectional"]
    end
    
    subgraph "Orphan Detection"
        COLLECT["Collect all referenced skills"]
        FIND_ORPHANS["Find skills with no refs AND not referenced"]
        WARN_ORPHAN["Warn orphan skills"]
    end
    
    SCAN --> PARSE
    PARSE --> EXTRACT
    EXTRACT --> GRAPH
    
    GRAPH --> CHECK_BI
    CHECK_BI --> LOOKUP
    LOOKUP --> WARN_BI
    
    GRAPH --> COLLECT
    COLLECT --> FIND_ORPHANS
    FIND_ORPHANS --> WARN_ORPHAN
```

**Sources:** [scripts/validate-skills.py:1546-1631]()

### Bidirectional Validation

The `CrossRefChecker._check_bidirectional()` method validates that skill relationships are symmetric. When skill A lists skill B in `related-skills`, skill B should also list skill A.

**Algorithm:**

1. Build graph: `dict[str, set[str]]` mapping skill names to their related skills
2. For each skill → ref pair:
   - Skip if ref doesn't exist (handled by `MetadataFieldsChecker`)
   - Check if skill is in ref's related-skills set
   - Warn if not (unidirectional reference)
3. Use `reported` set to avoid duplicate warnings for same pair

**Example:**

```yaml
# react-expert/SKILL.md
metadata:
  related-skills: typescript-pro, nextjs-developer

# typescript-pro/SKILL.md
metadata:
  related-skills: react-expert  # ✓ Bidirectional

# nextjs-developer/SKILL.md
metadata:
  related-skills: fullstack-guardian  # ✗ Should include react-expert
```

**Sources:** [scripts/validate-skills.py:1587-1608]()

### Orphan Detection

The `CrossRefChecker._check_orphans()` method detects skills that are isolated from the skill graph—having no outgoing references and not being referenced by any other skill.

**Algorithm:**

1. Collect `referenced` set: union of all skills' `related-skills` values
2. For each skill:
   - If skill has empty `related-skills` AND skill not in `referenced` set
   - Warn as orphan

**Sources:** [scripts/validate-skills.py:1610-1631]()

---

## Count Consistency Validation

The `CountConsistencyChecker` validates that skill and reference file counts mentioned in documentation files match actual filesystem counts.

**Files Checked:**

```python
COUNT_FILES = [
    ".claude-plugin/plugin.json",
    ".claude-plugin/marketplace.json",
    "README.md",
    "ROADMAP.md",
    "QUICKSTART.md",
    "assets/social-preview.html",
]
```

**Validation Process:**

```mermaid
graph LR
    COUNT["Count filesystem"]
    SKILLS["Count skills/ dirs with SKILL.md"]
    REFS["Count skills/*/references/*.md"]
    
    SCAN["Scan COUNT_FILES"]
    REGEX1["Match /(\d+)\s*skills/i"]
    REGEX2["Match /(\d+)\s*[Rr]eference\s*[Ff]iles/"]
    
    COMPARE["Compare found vs actual"]
    WARN["Warn if mismatch"]
    
    COUNT --> SKILLS
    COUNT --> REFS
    
    SCAN --> REGEX1
    SCAN --> REGEX2
    
    SKILLS --> COMPARE
    REFS --> COMPARE
    REGEX1 --> COMPARE
    REGEX2 --> COMPARE
    
    COMPARE --> WARN
```

**Pattern Matching:**

| Content Type | Regex Patterns |
|--------------|----------------|
| Skill count | `(\d+)\s*(?:specialized\s+)?skills`, `(\d+)\s*Skills` |
| Reference count | `(\d+)\s*[Rr]eference\s*[Ff]iles` |

The checker reports WARNING (not ERROR) for mismatches, as these are typically fixed by running `update-docs.py`.

**Sources:** [scripts/validate-skills.py:188-196](), [scripts/validate-skills.py:1474-1540]()

---

## Workflow Validation

Workflow validation is separate from skill validation and checks the integrity of the 9 workflow commands defined in YAML files.

### Workflow Definition Checker

The `WorkflowDefinitionChecker` validates per-command YAML definition files against the workflow schema.

**Required Fields:**

```python
REQUIRED_DEFINITION_FIELDS = [
    "command", "path", "description", "inputs", "outputs", "requires",
]
```

**Validation Checks:**

| Check | Severity | Condition |
|-------|----------|-----------|
| Required fields | ERROR | Missing `command`, `path`, `description`, etc. |
| Phase required | ERROR | Phased command missing `phase` field |
| Phase value | WARNING | Phase not in VALID_PHASES |
| Command prefix match | WARNING | Command prefix ≠ phase name |
| Status value | WARNING | Status not in VALID_STATUS |
| Path resolution | ERROR | Command file not found (when status=existing) |
| Description path | ERROR | Description file not found |
| Input types | WARNING | Input type not in VALID_INPUT_TYPES |
| Output types | WARNING | Output type not in VALID_OUTPUT_TYPES |

**Sources:** [scripts/validate-skills.py:203-217](), [scripts/validate-skills.py:959-1167]()

### Manifest DAG Checker

The `ManifestDagChecker` validates the `commands/workflow-manifest.yaml` structure and ensures the phase dependency graph is acyclic.

**Validation Components:**

1. **Structure validation** - phases defined, phase data is mapping
2. **Path resolution** - phase descriptions and command definitions exist
3. **Dependency validation** - depends_on references valid phases
4. **Duplicate detection** - command names unique across phases and utilities
5. **Cycle detection** - DFS-based cycle detection in dependency graph

**Cycle Detection Algorithm:**

```python
def dfs(node: str) -> None:
    color[node] = DFSColor.GRAY  # In progress
    path.append(node)
    for neighbor in graph.get(node, []):
        if color[neighbor] == DFSColor.GRAY:
            # Cycle detected: neighbor is in current path
            cycle_start = path.index(neighbor)
            cycle = path[cycle_start:] + [neighbor]
            report_cycle(cycle)
        if color[neighbor] == DFSColor.WHITE:
            dfs(neighbor)
    path.pop()
    color[node] = DFSColor.BLACK  # Completed
```

**Sources:** [scripts/validate-skills.py:1169-1424](), [scripts/validate-skills.py:1332-1379]()

### Workflow Orphan Detection

The `WorkflowOrphanChecker` detects command `.md` files in `commands/` that are not referenced by any YAML definition file, indicating incomplete or abandoned commands.

**Algorithm:**

1. Collect all `path` values from YAML definition files
2. Scan `commands/` for `.md` files (excluding `references/` and `COMMAND.md`)
3. Warn if `.md` file not in referenced paths set

**Sources:** [scripts/validate-skills.py:1426-1468]()

---

## CLI Usage and Output

The validation script provides a command-line interface with category filtering, single-skill validation, and multiple output formats.

### Command-Line Options

| Option | Values | Description |
|--------|--------|-------------|
| `--check` | `yaml`, `references`, `workflows`, `crossrefs` | Run only checks in specified category |
| `--skill` | Skill name | Validate single skill |
| `--format` | `table`, `json` | Output format (default: table) |
| `--skills-dir` | Directory path | Custom skills directory (default: `skills`) |

**Usage Examples:**

```bash
# Run all checks
python scripts/validate-skills.py

# YAML checks only
python scripts/validate-skills.py --check yaml

# Single skill
python scripts/validate-skills.py --skill react-expert

# JSON output for CI
python scripts/validate-skills.py --format json
```

**Sources:** [scripts/validate-skills.py:1825-1863]()

### Exit Codes

The script uses strict exit codes for CI/CD integration:

| Exit Code | Meaning |
|-----------|---------|
| 0 | Success (warnings allowed) |
| 1 | Errors found |

Warnings do not cause failure, allowing gradual improvement while blocking broken skills.

**Sources:** [scripts/validate-skills.py:17-19](), [scripts/validate-skills.py:1903]()

### Output Formats

**Table Format** - Human-readable output with sections for skill issues, workflow issues, cross-reference issues, and count issues:

```
================================================================================
SKILL VALIDATION REPORT
================================================================================

SKILL ISSUES:
--------------------------------------------------------------------------------

  react-expert:
    [ERROR] yaml: YAML parsing error: ...
    [WARN ] description-format: Description should start with 'Use when'

...

================================================================================
SUMMARY
================================================================================
  Skills validated: 66
  Total errors:     1
  Total warnings:   3

  STATUS: FAILED (errors found)
```

**JSON Format** - Machine-readable output for CI systems:

```json
{
  "results": [...],
  "count_issues": [...],
  "workflow_issues": [...],
  "crossref_issues": [...],
  "summary": {
    "total_skills": 66,
    "total_errors": 1,
    "total_warnings": 3,
    "has_errors": true
  }
}
```

**Sources:** [scripts/validate-skills.py:1659-1739]()

---

## Integration with Release Process

Skill validation is a mandatory step in the release process, running before version tagging to prevent broken skills from reaching users.

**Release Validation Flow:**

```mermaid
graph LR
    VERSION["Update version.json"]
    UPDATE["Run update-docs.py"]
    VALIDATE["Run validate-skills.py"]
    
    subgraph "Validation Gates"
        YAML_OK{"YAML valid?"}
        REF_OK{"References valid?"}
        XREF_OK{"Cross-refs valid?"}
        COUNT_OK{"Counts consistent?"}
    end
    
    TAG["Tag release"]
    CI["CI validates again"]
    DEPLOY["Deploy to marketplace"]
    
    VERSION --> UPDATE
    UPDATE --> VALIDATE
    
    VALIDATE --> YAML_OK
    YAML_OK -->|No| FAIL["Fix and retry"]
    YAML_OK -->|Yes| REF_OK
    REF_OK -->|No| FAIL
    REF_OK -->|Yes| XREF_OK
    XREF_OK -->|No| FAIL
    XREF_OK -->|Yes| COUNT_OK
    COUNT_OK -->|No| FAIL
    COUNT_OK -->|Yes| TAG
    
    TAG --> CI
    CI --> DEPLOY
```

**Manual Pre-Release Validation:**

```bash
# Step 1: Update version and counts
python scripts/update-docs.py

# Step 2: Validate skills
python scripts/validate-skills.py

# Step 3: Validate markdown
python scripts/validate-markdown.py

# Step 4: Check for old version references
grep -r "0.4.6" --include="*.md" --include="*.json" --exclude="CHANGELOG.md"
```

**Sources:** [CLAUDE.md:215-241](), [.github/workflows/validate.yml]()

---

## Data Structures

The validation system uses dataclasses to represent validation results with type safety and clean serialization.

### ValidationIssue

```python
@dataclass
class ValidationIssue:
    skill: str           # Skill name or special marker (__workflow__, __crossrefs__)
    check: str           # Checker name (e.g., "yaml", "description-format")
    severity: Severity   # Enum: ERROR or WARNING
    message: str         # Human-readable description
    file: str | None     # Optional file path for context
```

**Sources:** [scripts/validate-skills.py:244-260]()

### ValidationResult

Per-skill results container:

```python
@dataclass
class ValidationResult:
    skill: str
    issues: list[ValidationIssue]
    
    @property
    def has_errors(self) -> bool
    
    @property
    def has_warnings(self) -> bool
```

**Sources:** [scripts/validate-skills.py:262-283]()

### ValidationReport

Top-level report aggregating all validation results:

```python
@dataclass
class ValidationReport:
    results: list[ValidationResult]        # Per-skill issues
    count_issues: list[ValidationIssue]    # Count consistency issues
    workflow_issues: list[ValidationIssue] # Workflow validation issues
    crossref_issues: list[ValidationIssue] # Cross-reference issues
    
    @property
    def has_errors(self) -> bool
    
    @property
    def total_errors(self) -> int
    
    @property
    def total_warnings(self) -> int
```

**Sources:** [scripts/validate-skills.py:285-331]()

---

# Page: Markdown Validation

# Markdown Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



## Purpose and Scope

The markdown validation system ensures markdown files maintain proper formatting and avoid common parsing errors that break rendering or cause inconsistent display. The `validate-markdown.py` script performs structural checks on all markdown files in the repository, focusing on issues that cause rendering failures rather than style preferences.

This page documents markdown validation specifically. For skill content validation (YAML frontmatter, references, metadata), see [Skill Validation](#7.1). For overall quality pipeline integration, see [CI/CD Pipeline](#7.4).

**Sources:** Table of contents description for section 7.2, Diagram 5 from system architecture overview

## Validation Scope

The markdown validator operates on all `.md` files in the repository, including:
- Skill files (`skills/*/SKILL.md`)
- Reference files (`skills/*/references/*.md`)
- Workflow command files (`commands/**/*.md`)
- Documentation files (`docs/**/*.md`, `README.md`, `QUICKSTART.md`, etc.)

The validator focuses on structural issues that break markdown rendering engines (GitHub, Astro Starlight, static site generators) rather than stylistic preferences.

**Sources:** [scripts/validate-skills.py:1-20](), system diagrams showing validation scope

## Core Validation Checks

### HTML Comments in Tables

Markdown tables cannot contain HTML comments (`<!-- -->`). When HTML comments appear within table cells, most markdown parsers fail to render the table correctly, treating the comment syntax as literal text rather than hiding it.

**Detection Logic:**
1. Identify table blocks (consecutive lines with pipe `|` separators)
2. Search for `<!--` and `-->` patterns within table rows
3. Report any matches with line numbers

**Common Violation:**
```markdown
| Column A | Column B |
|----------|----------|
| Value    | <!-- TODO: update this --> Value |
```

**Error Message Pattern:**
```
HTML comment found in table at line X: <!-- comment text -->
Tables cannot contain HTML comments - remove or move outside table
```

**Sources:** Diagram 5 showing "✓ No HTML in Tables" check, TOC description of markdown validation

### Unclosed Code Blocks

Code blocks must have matching opening (` ``` `) and closing (` ``` `) delimiters. Unclosed code blocks cause subsequent content to be rendered as code rather than prose, breaking document formatting.

**Detection Logic:**
1. Track code block state (open/closed) using line-by-line parsing
2. Count backtick fence markers (` ``` `)
3. Verify even count (each open has matching close)
4. Report file path and line number of unmatched opening fence

**Common Violation:**
```markdown
Example code:

```python
def example():
    return True

Missing closing fence causes remaining file to render as code.
```

**Error Message Pattern:**
```
Unclosed code block starting at line X
Code block opened with ``` but never closed
```

**Sources:** Diagram 5 showing "✓ Code Blocks Closed" check

### Table Structure Validation

Markdown tables require consistent structure across all rows. Each table must have:
- Header row with column definitions
- Separator row with `|---|---|` pattern (one separator per column)
- Data rows with matching column count

**Separator Row Format:**
```markdown
| Header 1 | Header 2 | Header 3 |
|----------|----------|----------|
| Data A   | Data B   | Data C   |
```

**Detection Logic:**
1. Identify table blocks by consecutive lines starting/ending with `|`
2. Parse first row to count columns (split by `|`, excluding leading/trailing empty strings)
3. Verify second row is separator (all cells match pattern `-+`)
4. Check separator count matches header count

**Error Message Pattern:**
```
Table separator mismatch at line X:
  Header has Y columns, separator has Z columns
  Separator must have one '|---|' per column
```

**Sources:** Diagram 5 showing "✓ Table Separators" check

### Column Count Consistency

All rows in a table must have the same number of columns as the header row. Column count mismatches cause rendering issues where cells overflow into wrong columns or create broken table layouts.

**Detection Logic:**
1. Count columns in header row (split by `|`, trim whitespace)
2. For each subsequent row until next blank line or non-table content:
   - Count columns (same split logic)
   - Compare to header count
   - Report mismatches with row number

**Common Violation:**
```markdown
| Name | Type | Description |
|------|------|-------------|
| foo  | string | A string value |
| bar  | number |  <!-- Missing description column -->
```

**Error Message Pattern:**
```
Column count mismatch at line X:
  Expected Y columns (from header), found Z columns
  Row: | cell1 | cell2 | ... |
```

**Sources:** Diagram 5 showing "✓ Column Count Match" check

## Validation Check Architecture

```mermaid
graph TB
    subgraph "validate-markdown.py Entry Point"
        CLI["main()<br/>ArgParse CLI"]
        COLLECT["collect_markdown_files()<br/>Find all .md files"]
    end
    
    subgraph "File Scanner"
        FILTER["filter_paths()<br/>Exclude node_modules, .git"]
        GLOB["Path.rglob('*.md')<br/>Recursive glob"]
    end
    
    subgraph "Validation Checkers"
        HTML["HtmlCommentChecker<br/>Detect <!-- --> in tables"]
        BLOCK["CodeBlockChecker<br/>Track fence state"]
        SEP["TableSeparatorChecker<br/>Validate |---|---| rows"]
        COL["ColumnCountChecker<br/>Compare header vs data rows"]
    end
    
    subgraph "Issue Reporting"
        ISSUE["ValidationIssue<br/>file, line, severity, message"]
        REPORT["ValidationReport<br/>Aggregate issues"]
        FORMAT["Formatter<br/>TableFormatter | JsonFormatter"]
    end
    
    CLI --> COLLECT
    COLLECT --> FILTER
    FILTER --> GLOB
    
    GLOB --> HTML
    GLOB --> BLOCK
    GLOB --> SEP
    GLOB --> COL
    
    HTML --> ISSUE
    BLOCK --> ISSUE
    SEP --> ISSUE
    COL --> ISSUE
    
    ISSUE --> REPORT
    REPORT --> FORMAT
    FORMAT --> CLI
```

**Checker Pattern:**
Each checker inherits from `BaseChecker` abstract class and implements:
- `check(file_path: Path) -> list[ValidationIssue]` - Returns issues found in file
- `name: str` - Checker identifier for filtering
- `category: str` - Group for `--check` filtering

**Sources:** [scripts/validate-skills.py:336-366]() showing BaseChecker pattern, system architecture diagrams

## Command-Line Interface

### Basic Usage

```bash
# Validate all markdown files
python scripts/validate-markdown.py

# Check specific file
python scripts/validate-markdown.py --file README.md

# Run only table-related checks
python scripts/validate-markdown.py --check tables

# JSON output for CI
python scripts/validate-markdown.py --format json
```

### Command-Line Options

| Option | Values | Description |
|--------|--------|-------------|
| `--file` | Path | Validate single file instead of all markdown |
| `--check` | `tables`, `codeblocks` | Run only specified check category |
| `--format` | `table`, `json` | Output format (default: `table`) |
| `--exclude` | Pattern | Exclude paths matching pattern (e.g., `node_modules`) |

### Exit Codes

| Code | Meaning | CI Behavior |
|------|---------|-------------|
| `0` | Success (warnings allowed) | Pipeline continues |
| `1` | Errors found | Pipeline fails, blocks release |

**Sources:** [scripts/validate-skills.py:1825-1870]() showing CLI pattern, [scripts/validate-skills.py:17-19]() documenting exit codes

## Check Categories

```mermaid
graph LR
    subgraph "Check Categories"
        TABLES["tables<br/>HTML comments<br/>Separators<br/>Column counts"]
        BLOCKS["codeblocks<br/>Fence matching<br/>Unclosed detection"]
    end
    
    subgraph "Severity Levels"
        ERROR["ERROR<br/>Breaks rendering<br/>Blocks CI"]
        WARNING["WARNING<br/>Style/consistency<br/>Allows CI pass"]
    end
    
    TABLES --> ERROR
    BLOCKS --> ERROR
```

**Category Filtering:**
- `--check tables` - Only HTML comment, separator, and column checks
- `--check codeblocks` - Only code fence validation
- No `--check` flag - All checks (default)

**Severity Assignment:**
- **ERROR**: Issues that cause rendering failures (unclosed code blocks, HTML in tables, column mismatches)
- **WARNING**: Currently unused in markdown validation (all issues are errors)

**Sources:** [scripts/validate-skills.py:223-226]() showing Severity enum, validation system diagrams

## Output Formats

### Table Format (Human-Readable)

```
================================================================================
MARKDOWN VALIDATION REPORT
================================================================================

FILE ISSUES:
--------------------------------------------------------------------------------

  README.md:
    [ERROR] html-comment-in-table: HTML comment found in table at line 45
    [ERROR] column-count: Column count mismatch at line 67 (expected 3, found 2)

  skills/react-expert/SKILL.md:
    [ERROR] unclosed-code-block: Code block opened at line 123 never closed

================================================================================
SUMMARY
================================================================================
  Files validated: 156
  Total errors:    3
  Total warnings:  0

  STATUS: FAILED (errors found)
```

**Format Components:**
- File grouping (issues sorted by file path)
- Severity icons (`[ERROR]` or `[WARN ]`)
- Check name (e.g., `html-comment-in-table`)
- Message with line numbers
- Summary statistics
- Pass/fail status

**Sources:** [scripts/validate-skills.py:1659-1732]() TableFormatter implementation

### JSON Format (CI-Compatible)

```json
{
  "files": [
    {
      "path": "README.md",
      "issues": [
        {
          "check": "html-comment-in-table",
          "severity": "error",
          "line": 45,
          "message": "HTML comment found in table at line 45",
          "context": "| Value | <!-- TODO --> |"
        }
      ]
    }
  ],
  "summary": {
    "total_files": 156,
    "total_errors": 3,
    "total_warnings": 0,
    "has_errors": true
  }
}
```

**JSON Structure:**
- `files[]` - Array of validated files with issues
- `files[].path` - Relative file path
- `files[].issues[]` - Array of ValidationIssue objects
- `summary` - Aggregate statistics and pass/fail boolean

**Sources:** [scripts/validate-skills.py:1734-1739]() JsonFormatter implementation

## Integration with CI/CD Pipeline

```mermaid
graph TB
    subgraph "GitHub Actions Trigger"
        PR["Pull Request<br/>or Push"]
        TAG["Tag Push: v*"]
    end
    
    subgraph "validate.yml Workflow"
        CHECKOUT["actions/checkout@v4"]
        SETUP["Setup Python 3.11"]
        VALSKILLS["validate-skills.py --check all"]
        VALMD["validate-markdown.py"]
        VALDOCS["update-docs.py --check"]
    end
    
    subgraph "Exit Code Handling"
        SUCCESS["Exit 0<br/>Continue to next job"]
        FAIL["Exit 1<br/>Block release/merge"]
    end
    
    PR --> CHECKOUT
    TAG --> CHECKOUT
    
    CHECKOUT --> SETUP
    SETUP --> VALSKILLS
    VALSKILLS --> VALMD
    VALMD --> VALDOCS
    
    VALMD -->|"0"| SUCCESS
    VALMD -->|"1"| FAIL
    
    SUCCESS --> RELEASE["release.yml<br/>Build & Deploy"]
    FAIL --> BLOCK["Status Check Failure<br/>PR blocked"]
```

**Workflow Steps:**

1. **Pre-commit Local Testing:**
   ```bash
   python scripts/validate-markdown.py --file path/to/changed.md
   ```

2. **CI Validation (validate.yml):**
   - Runs on all PRs and pushes
   - Executes full validation across repository
   - Reports issues as GitHub status check

3. **Release Gate (release.yml):**
   - Reuses `validate.yml` as quality gate
   - Tag push triggers release workflow
   - Release blocked if validation fails

**Sources:** [scripts/validate-skills.py:17-19]() exit code documentation, Diagram 5 showing validation workflow integration

## Common Validation Failures

### HTML Comment in Table

**Cause:** Attempting to add inline notes within table cells using HTML comments.

**Example Failure:**
```markdown
| Skill | Domain | <!-- Internal note --> |
|-------|--------|------------------------|
```

**Fix:** Move comment outside table or use separate notes section.

### Unclosed Code Block After Example

**Cause:** Copy-pasting code examples without closing fence.

**Example Failure:**
```markdown
Example implementation:

```typescript
function example() {
  return true;
}

Next section starts here but is rendered as code...
```

**Fix:** Add closing ` ``` ` after code block.

### Column Count Mismatch from Markdown Formatting

**Cause:** Using `|` character inside cell content without escaping.

**Example Failure:**
```markdown
| Name | Type | Description |
|------|------|-------------|
| foo | string | A | B | value |  <!-- Pipe interpreted as separator -->
```

**Fix:** Escape pipe with backslash: `A \| B` or restructure without pipes.

### Missing Separator Row

**Cause:** Forgetting separator row between header and data.

**Example Failure:**
```markdown
| Name | Type |
| foo | string |  <!-- Parser treats as two header rows -->
```

**Fix:** Add separator: `|------|------|`

**Sources:** Inferred from common markdown validation patterns and system behavior

## Validation Scope Exclusions

The markdown validator excludes certain directories and file patterns to avoid false positives:

| Excluded Path | Reason |
|---------------|--------|
| `node_modules/` | Third-party package markdown (not maintained by repo) |
| `.git/` | Git internal files |
| `site/dist/` | Build output (generated from validated sources) |
| `site/node_modules/` | Documentation site dependencies |
| `*.html.md` | Markdown mirrors (generated, not source) |

**Exclusion Logic:**
```python
def should_exclude(path: Path) -> bool:
    exclude_patterns = ['node_modules', '.git', 'dist', '*.html.md']
    return any(pattern in str(path) for pattern in exclude_patterns)
```

**Sources:** Common validation patterns, [scripts/validate-skills.py:1754-1756]() showing directory handling

## Relationship to Other Validation Systems

```mermaid
graph TB
    subgraph "Validation Layers"
        MARKDOWN["validate-markdown.py<br/>Structure & Formatting"]
        SKILLS["validate-skills.py<br/>Content & Metadata"]
        DOCS["update-docs.py --check<br/>Count Consistency"]
    end
    
    subgraph "Validated Artifacts"
        SKILLMD["skills/*/SKILL.md"]
        REFMD["skills/*/references/*.md"]
        CMDMD["commands/**/*.md"]
        DOCSMD["docs/**/*.md"]
        README["README.md"]
    end
    
    MARKDOWN --> SKILLMD
    MARKDOWN --> REFMD
    MARKDOWN --> CMDMD
    MARKDOWN --> DOCSMD
    MARKDOWN --> README
    
    SKILLS --> SKILLMD
    SKILLS --> REFMD
    
    DOCS --> README
    DOCS --> SKILLMD
```

**Validation Boundaries:**
- **Markdown Validator**: Structure (tables, code blocks) - applies to ALL `.md` files
- **Skill Validator**: Content (YAML, references, metadata) - applies to `skills/` only
- **Docs Validator**: Count consistency - applies to version-referencing files

**Execution Order in CI:**
1. `validate-skills.py` - Catches skill-specific issues first
2. `validate-markdown.py` - Structural checks across all files
3. `update-docs.py --check` - Version consistency verification

**Sources:** [scripts/validate-skills.py:1-20]() showing validation scope, Diagram 5 showing validation pipeline, [version.json:1-6]()

## Usage in Development Workflow

### Pre-Commit Checks

```bash
# Check specific file being edited
python scripts/validate-markdown.py --file skills/new-skill/SKILL.md

# Check all modified files
git diff --name-only | grep '\.md$' | xargs -I {} python scripts/validate-markdown.py --file {}
```

### Pre-Push Validation

```bash
# Run full validation locally before pushing
make validate-all  # Runs validate-skills.py, validate-markdown.py, update-docs.py
```

### CI Integration Pattern

```yaml
# .github/workflows/validate.yml
- name: Validate Markdown
  run: |
    python scripts/validate-markdown.py --format json > validation-report.json
    python scripts/validate-markdown.py || echo "VALIDATION_FAILED=true" >> $GITHUB_ENV

- name: Comment PR with Issues
  if: env.VALIDATION_FAILED == 'true'
  uses: actions/github-script@v6
  with:
    script: |
      const report = require('./validation-report.json');
      // Post comment with issues...
```

**Sources:** [scripts/validate-skills.py:1825-1904]() showing CLI integration pattern, system CI/CD diagrams

## Error Recovery Strategies

### Batch Fixing Common Issues

**Problem:** Multiple files have same issue (e.g., HTML comments in tables).

**Solution:** Script-based bulk fix:
```bash
# Find all HTML comments in tables
grep -r "<!--" skills/*/SKILL.md | grep "|"

# Review and remove programmatically
find skills -name "SKILL.md" -exec sed -i '/<!--.*-->/d' {} \;

# Re-validate
python scripts/validate-markdown.py
```

### Debugging Unclosed Code Blocks

**Problem:** Validator reports unclosed block but visual inspection looks correct.

**Solution:** Check for non-ASCII characters:
```bash
# Find files with unclosed blocks
python scripts/validate-markdown.py --check codeblocks

# Check for non-breaking spaces or zero-width characters
cat -A path/to/file.md | grep '```'

# Replace non-standard backticks
sed -i 's/[`´]/`/g' path/to/file.md
```

### Table Column Alignment Issues

**Problem:** Table has correct number of pipes but validator reports column mismatch.

**Solution:** Check for trailing spaces or hidden characters:
```bash
# Show all whitespace
cat -A skills/skill-name/SKILL.md | grep '|'

# Normalize table formatting
# (Use prettier or markdown formatter)
npx prettier --write skills/skill-name/SKILL.md
```

**Sources:** Common debugging patterns in markdown validation

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



This document explains the version management system that maintains consistency across all documentation and distribution files in the repository. The system uses `version.json` as a single source of truth that propagates to 7+ files through automated synchronization and validation.

For the full release process that uses this system, see [Release Process](#8.3). For count validation checks, see [Skill Validation](#7.1). For automated deployment integration, see [CI/CD Pipeline](#7.4).

---

## Central Source of Truth

The repository maintains a single canonical source for version numbers and entity counts in [`version.json:1-6`](). This file serves as the authoritative reference that all other files must match.

**Structure of version.json:**

```json
{
  "version": "0.4.7",
  "skillCount": 66,
  "workflowCount": 9,
  "referenceFileCount": 365
}
```

| Field | Description | Source |
|-------|-------------|--------|
| `version` | Semantic version (X.Y.Z) | Manually edited by maintainers |
| `skillCount` | Number of skills in `skills/` | Auto-computed from filesystem |
| `workflowCount` | Number of workflow commands | Auto-computed from filesystem |
| `referenceFileCount` | Total reference files across all skills | Auto-computed from `skills/*/references/*.md` |

**Design Rationale:**

The single-source-of-truth pattern prevents version/count drift across the repository. Prior to this system, counts in README.md, plugin.json, and marketplace.json would frequently become inconsistent, requiring manual reconciliation. The centralized approach ensures atomic updates—either all files are synchronized or none are.

Sources: [`version.json:1-6`](), [`CLAUDE.md:132-166`]()

---

## Version Synchronization System

The `update-docs.py` script implements the synchronization mechanism that propagates version and count data from `version.json` to all distribution and documentation files.

### Synchronization Flow Diagram

```mermaid
graph TB
    subgraph "Source of Truth"
        VERSION["version.json<br/>{version, skillCount,<br/>workflowCount, referenceFileCount}"]
    end
    
    subgraph "Filesystem Counting"
        SKILLS["skills/ directory<br/>(count SKILL.md files)"]
        REFS["skills/*/references/<br/>(count *.md files)"]
        CMDS["commands/ directory<br/>(count *.yaml definitions)"]
    end
    
    subgraph "update-docs.py Script"
        READ["Read version.json"]
        COMPUTE["Compute counts<br/>from filesystem"]
        UPDATE_JSON["Update version.json<br/>with computed counts"]
        SYNC["Synchronize to<br/>target files"]
    end
    
    subgraph "Target Files"
        PLUGIN[".claude-plugin/<br/>plugin.json"]
        MARKET[".claude-plugin/<br/>marketplace.json"]
        README["README.md"]
        ROADMAP["ROADMAP.md"]
        QUICK["QUICKSTART.md"]
        SOCIAL["assets/<br/>social-preview.html"]
        SITE["site/ (via sync-content.mjs)"]
    end
    
    VERSION --> READ
    
    SKILLS --> COMPUTE
    REFS --> COMPUTE
    CMDS --> COMPUTE
    
    READ --> UPDATE_JSON
    COMPUTE --> UPDATE_JSON
    
    UPDATE_JSON --> SYNC
    
    SYNC --> PLUGIN
    SYNC --> MARKET
    SYNC --> README
    SYNC --> ROADMAP
    SYNC --> QUICK
    SYNC --> SOCIAL
    SYNC --> SITE
    
    VERSION -.manual edit.-> VERSION
```

Sources: [`version.json:1-6`](), [`CLAUDE.md:148-166`](), [`scripts/validate-skills.py:188-196`]()

### Script Operation Modes

The `update-docs.py` script supports three operational modes for different use cases:

| Mode | Command | Exit Code | Use Case |
|------|---------|-----------|----------|
| **Update** | `python scripts/update-docs.py` | 0 | Normal development: computes counts, updates all files |
| **Check** | `python scripts/update-docs.py --check` | 0=synced, 1=out-of-sync | CI validation: verifies synchronization without writing |
| **Dry Run** | `python scripts/update-docs.py --dry-run` | 0 | Preview: shows planned changes without modifying files |

**Update Mode Workflow:**

1. Parse `version` field from [`version.json:2`]()
2. Compute `skillCount` by counting directories in `skills/` that contain `SKILL.md`
3. Compute `referenceFileCount` by globbing `skills/*/references/*.md`
4. Compute `workflowCount` by counting YAML definition files in `commands/`
5. Update [`version.json:3-5`]() with computed counts
6. Apply regex replacements to target files using version/count placeholders
7. Write modified content back to all target files

**Check Mode Workflow:**

1. Perform steps 1-5 from Update Mode (in-memory only)
2. For each target file, compute expected content with placeholders replaced
3. Compare expected content to actual file content
4. Exit with code 1 if any file differs, 0 if all match

The check mode is critical for CI/CD integration—it ensures that pull requests include synchronized version/count updates before merging.

Sources: [`CLAUDE.md:148-166`]()

---

## Target File Synchronization

The synchronization system updates seven primary files, each requiring different placeholder patterns based on their format.

### File-Specific Replacement Patterns

```mermaid
graph LR
    subgraph "version.json"
        VER["version: 0.4.7<br/>skillCount: 66<br/>workflowCount: 9<br/>referenceFileCount: 365"]
    end
    
    subgraph "Plugin Distribution"
        PLUGIN_V["plugin.json<br/>version field"]
        PLUGIN_D["plugin.json<br/>description counts"]
        MARKET_V["marketplace.json<br/>version field"]
        MARKET_D["marketplace.json<br/>description counts"]
    end
    
    subgraph "Documentation"
        README_BADGE["README.md<br/>version badge"]
        README_COUNTS["README.md<br/>skill/workflow counts"]
        ROADMAP_COUNTS["ROADMAP.md<br/>current counts"]
        QUICK_COUNTS["QUICKSTART.md<br/>feature counts"]
    end
    
    subgraph "Assets"
        SOCIAL_VER["social-preview.html<br/>version display"]
        SOCIAL_COUNTS["social-preview.html<br/>skill/workflow/ref counts"]
    end
    
    VER --> PLUGIN_V
    VER --> PLUGIN_D
    VER --> MARKET_V
    VER --> MARKET_D
    VER --> README_BADGE
    VER --> README_COUNTS
    VER --> ROADMAP_COUNTS
    VER --> QUICK_COUNTS
    VER --> SOCIAL_VER
    VER --> SOCIAL_COUNTS
```

**JSON Files (.claude-plugin/):**

- [`plugin.json`]() - Updates `version` field and description text mentioning skill counts
- [`marketplace.json`]() - Updates `version` field and description metadata

**Markdown Files:**

- [`README.md`]() - Updates version badge, skill count mentions, workflow count table
- [`ROADMAP.md`]() - Updates "Current State" section with skill/workflow/reference counts
- [`QUICKSTART.md`]() - Updates feature list counts

**HTML Assets:**

- [`assets/social-preview.html`]() - Updates dynamic content injection for social media preview images

The script uses regex patterns to locate and replace count mentions. For example, to update skill counts in markdown:

```python
# Pattern matches "66 skills", "66 Skills", "66 specialized skills"
pattern = r'(\d+)\s*(?:specialized\s+)?skills'
replacement = f'{skill_count} skills'
```

Sources: [`scripts/validate-skills.py:188-196`](), [`CLAUDE.md:158-161`]()

---

## Count Consistency Validation

The `CountConsistencyChecker` class implements validation logic that ensures all target files remain synchronized with `version.json` after manual edits.

### Consistency Checker Architecture

```mermaid
graph TB
    subgraph "CountConsistencyChecker"
        CHECK["check(skills_dir: Path)"]
        
        COUNT_SKILLS["Count actual skills<br/>(dirs with SKILL.md)"]
        COUNT_REFS["Count reference files<br/>(skills/*/references/*.md)"]
        
        SCAN_FILES["Scan COUNT_FILES list"]
        
        MATCH_PATTERNS["Apply regex patterns<br/>to file content"]
        
        COMPARE["Compare found counts<br/>to actual counts"]
        
        ISSUES["Generate ValidationIssue<br/>objects for mismatches"]
    end
    
    subgraph "Validation Patterns"
        SKILL_PAT["Skill patterns:<br/>(\d+)\s*(?:specialized\s+)?skills<br/>(\d+)\s*Skills"]
        REF_PAT["Reference patterns:<br/>(\d+)\s*[Rr]eference\s*[Ff]iles"]
    end
    
    subgraph "Output"
        ERR_LIST["List[ValidationIssue]<br/>severity: WARNING<br/>check: count-consistency"]
    end
    
    CHECK --> COUNT_SKILLS
    CHECK --> COUNT_REFS
    CHECK --> SCAN_FILES
    
    SCAN_FILES --> MATCH_PATTERNS
    
    SKILL_PAT --> MATCH_PATTERNS
    REF_PAT --> MATCH_PATTERNS
    
    MATCH_PATTERNS --> COMPARE
    
    COUNT_SKILLS --> COMPARE
    COUNT_REFS --> COMPARE
    
    COMPARE --> ISSUES
    ISSUES --> ERR_LIST
```

Sources: [`scripts/validate-skills.py:1474-1539`]()

### Pattern Matching Implementation

The checker uses case-insensitive regex patterns to detect count mentions across different file formats. This handles variations like "66 skills", "66 Skills", and "66 specialized skills".

**Skill Count Patterns** [`scripts/validate-skills.py:1501-1504`]():
```python
skill_patterns = [
    r"(\d+)\s*(?:specialized\s+)?skills",
    r"(\d+)\s*Skills",
]
```

**Reference File Count Patterns** [`scripts/validate-skills.py:1521-1523`]():
```python
ref_patterns = [
    r"(\d+)\s*[Rr]eference\s*[Ff]iles",
]
```

**Validation Logic** [`scripts/validate-skills.py:1507-1518`]():

1. For each file in `COUNT_FILES` list, read content
2. Apply each pattern to extract numeric matches
3. Compare first match to actual count from filesystem
4. Generate `ValidationIssue` with `severity: WARNING` for mismatches
5. Report only once per file (break after first mismatch)

The checker intentionally uses `WARNING` severity rather than `ERROR` because count drift is common during development. The CI pipeline promotes warnings to errors when running `update-docs.py --check`.

Sources: [`scripts/validate-skills.py:1474-1539`]()

---

## Integration with Validation System

Version management integrates with the broader validation system through two primary mechanisms: skill validation and CI checks.

### Validation Integration Diagram

```mermaid
graph TB
    subgraph "Development"
        EDIT["Edit version.json<br/>(bump version field)"]
        RUN_UPDATE["Run update-docs.py"]
        RUN_VALIDATE["Run validate-skills.py"]
    end
    
    subgraph "validate-skills.py"
        SKILL_CHECKS["YamlChecker<br/>RequiredFieldsChecker<br/>...14 checkers"]
        COUNT_CHECK["CountConsistencyChecker"]
        CROSS_CHECK["CrossRefChecker"]
        WORKFLOW_CHECK["WorkflowValidator"]
    end
    
    subgraph "Validation Report"
        ISSUES["results: List[ValidationResult]<br/>count_issues: List[ValidationIssue]<br/>workflow_issues: List[ValidationIssue]<br/>crossref_issues: List[ValidationIssue]"]
        
        SUMMARY["total_errors: int<br/>total_warnings: int<br/>has_errors: bool"]
    end
    
    subgraph "CI Pipeline"
        VALIDATE_WF["validate.yml workflow"]
        UPDATE_CHECK["update-docs.py --check"]
        VALIDATE_FULL["validate-skills.py"]
        
        EXIT["Exit code:<br/>0 = pass<br/>1 = fail"]
    end
    
    EDIT --> RUN_UPDATE
    RUN_UPDATE --> RUN_VALIDATE
    
    RUN_VALIDATE --> SKILL_CHECKS
    RUN_VALIDATE --> COUNT_CHECK
    RUN_VALIDATE --> CROSS_CHECK
    RUN_VALIDATE --> WORKFLOW_CHECK
    
    SKILL_CHECKS --> ISSUES
    COUNT_CHECK --> ISSUES
    CROSS_CHECK --> ISSUES
    WORKFLOW_CHECK --> ISSUES
    
    ISSUES --> SUMMARY
    
    VALIDATE_WF --> UPDATE_CHECK
    VALIDATE_WF --> VALIDATE_FULL
    
    UPDATE_CHECK --> EXIT
    VALIDATE_FULL --> EXIT
```

Sources: [`scripts/validate-skills.py:1820-1904`](), [`CLAUDE.md:215-240`]()

### Validation Execution Flow

The validation system runs `CountConsistencyChecker` as part of the complete validation suite:

**Local Development** [`scripts/validate-skills.py:1815-1817`]():
```python
# Run count consistency check (unless filtering to single skill or category)
if not self.skill_filter and not self.check_category:
    report.count_issues = self.count_checker.check(self.skills_dir)
```

**CI Integration** (validate.yml workflow):
1. Run `python scripts/update-docs.py --check` to verify synchronization
2. Run `python scripts/validate-skills.py` to run all validation checks including counts
3. Fail build if either command exits with code 1

The dual-check approach (update-docs --check + validate-skills) provides defense in depth:
- `update-docs --check` detects out-of-sync files (maintainer forgot to run script)
- `CountConsistencyChecker` detects pattern-matching issues (regex didn't match new format)

Sources: [`scripts/validate-skills.py:1474-1539`](), [`scripts/validate-skills.py:1815-1817`](), [`CLAUDE.md:148-166`]()

---

## Developer Workflow

The typical workflow for updating versions or counts follows a three-step process that ensures consistency and validates changes before commit.

### Version Update Workflow

**Step 1: Edit version.json**

Manually update the `version` field in [`version.json:2`]():
```bash
# Change version field only
# Counts are auto-computed, never manually edited
{
  "version": "0.5.0",  # <-- Update this
  "skillCount": 66,    # Auto-computed
  "workflowCount": 9,  # Auto-computed
  "referenceFileCount": 365  # Auto-computed
}
```

**Step 2: Synchronize Files**

Run the update script to compute counts and propagate to all files:
```bash
python scripts/update-docs.py
```

The script will:
- Count skills from `skills/` directory
- Count reference files from `skills/*/references/*.md`
- Count workflow definitions from `commands/*.yaml`
- Update [`version.json:3-5`]() with computed counts
- Synchronize version and counts to all target files

**Step 3: Validate Consistency**

Run validation to ensure synchronization succeeded:
```bash
python scripts/validate-skills.py
```

This runs `CountConsistencyChecker` along with all other validation checks. If validation passes (exit code 0), changes are ready to commit.

**Verification Before Commit:**

```bash
# Check no stale version references remain
grep -r "OLD_VERSION" --include="*.md" --include="*.json" --include="*.html"

# Verify git diff shows expected changes
git diff version.json
git diff README.md
git diff .claude-plugin/plugin.json
```

Sources: [`CLAUDE.md:132-166`](), [`CLAUDE.md:265-273`]()

---

## Count Computation Logic

The system computes entity counts directly from the filesystem to maintain accuracy as skills and workflows are added or removed.

### Count Computation Methods

| Entity | Computation Method | Location Pattern |
|--------|-------------------|------------------|
| **Skills** | Count directories in `skills/` that contain `SKILL.md` | `skills/*/SKILL.md` |
| **Reference Files** | Count all `.md` files in `references/` subdirectories | `skills/*/references/*.md` |
| **Workflows** | Count YAML definition files in `commands/` (excluding manifest) | `commands/**/*.yaml` (not `workflow-manifest.yaml`) |

**Skill Counting** [`scripts/validate-skills.py:1481-1485`]():
```python
# Count actual skills
skill_count = sum(
    1 for d in skills_dir.iterdir()
    if d.is_dir() and (d / "SKILL.md").exists()
)
```

This logic handles:
- Hidden directories (`.git`, `.DS_Store`) - ignored via `iterdir()` filtering
- Non-skill directories - rejected if `SKILL.md` doesn't exist
- Symlinks - treated as directories if they point to valid skill structures

**Reference Counting** [`scripts/validate-skills.py:1487-1490`]():
```python
# Count actual reference files
ref_count = sum(
    1 for ref in skills_dir.rglob("references/*.md")
)
```

Uses `rglob()` recursive globbing to find all markdown files in any `references/` subdirectory, regardless of nesting depth.

**Auto-Update Trigger:**

The computed counts automatically overwrite the values in [`version.json:3-5`]() whenever `update-docs.py` runs. This prevents manual editing of counts (which would be immediately overwritten) and ensures counts always reflect filesystem state.

Sources: [`scripts/validate-skills.py:1481-1490`]()

---

## Error Detection and Recovery

The version management system implements multiple layers of error detection to catch synchronization issues before they reach production.

### Error Categories and Handling

| Error Type | Detection Method | Severity | Recovery Action |
|------------|------------------|----------|-----------------|
| **Out-of-sync files** | `update-docs.py --check` | ERROR | Run `update-docs.py` to re-sync |
| **Count mismatch** | `CountConsistencyChecker` | WARNING | Run `update-docs.py` to recompute |
| **Pattern not matched** | `CountConsistencyChecker` returns empty | WARNING | Update regex patterns in checker |
| **Parse error** | `update-docs.py` exception | ERROR | Fix JSON syntax in `version.json` |

**Example: Count Mismatch Detection** [`scripts/validate-skills.py:1507-1518`]():

```python
for pattern in skill_patterns:
    matches = re.findall(pattern, content, re.IGNORECASE)
    for match in matches:
        found_count = int(match)
        if found_count != skill_count:
            issues.append(ValidationIssue(
                skill="__counts__",
                check="count-consistency",
                severity=Severity.WARNING,
                message=f"Skill count mismatch: file says {found_count}, actual is {skill_count}",
                file=str(full_path),
            ))
            break  # Only report once per file
```

**Common Scenarios:**

1. **Maintainer adds skill but forgets to update counts**
   - `CountConsistencyChecker` reports: "Skill count mismatch: file says 66, actual is 67"
   - Recovery: Run `python scripts/update-docs.py`

2. **PR modifies README without updating version.json**
   - `update-docs.py --check` exits with code 1 in CI
   - Recovery: Revert manual README edits, update `version.json`, run `update-docs.py`

3. **New file format not recognized by patterns**
   - `CountConsistencyChecker` doesn't detect count in new file
   - Recovery: Add file to `COUNT_FILES` list, update regex patterns

The WARNING severity for `CountConsistencyChecker` issues allows development to continue with temporary drift, while CI enforcement (`--check` mode) prevents merging unsynchronized changes.

Sources: [`scripts/validate-skills.py:1507-1518`](), [`CLAUDE.md:162-165`]()

---

## CI/CD Integration

The version management system integrates with GitHub Actions workflows to enforce synchronization before merging pull requests and during release tagging.

### CI Workflow Integration

```mermaid
graph TB
    subgraph "Pull Request"
        PR["Push to PR branch"]
    end
    
    subgraph "validate.yml Workflow"
        CHECKOUT["Checkout code"]
        SETUP_PY["Setup Python 3.11"]
        
        UPDATE_CHECK["Run update-docs.py --check"]
        UPDATE_EXIT["Exit 0 = synced<br/>Exit 1 = out-of-sync"]
        
        VALIDATE_RUN["Run validate-skills.py"]
        VALIDATE_EXIT["Exit 0 = pass<br/>Exit 1 = errors"]
        
        MARKDOWN_RUN["Run validate-markdown.py --check"]
        MARKDOWN_EXIT["Exit 0 = pass<br/>Exit 1 = errors"]
    end
    
    subgraph "Status Check"
        PASS["All checks passed<br/>PR mergeable"]
        FAIL["Check failed<br/>PR blocked"]
    end
    
    PR --> CHECKOUT
    CHECKOUT --> SETUP_PY
    SETUP_PY --> UPDATE_CHECK
    
    UPDATE_CHECK --> UPDATE_EXIT
    UPDATE_EXIT -->|Exit 0| VALIDATE_RUN
    UPDATE_EXIT -->|Exit 1| FAIL
    
    VALIDATE_RUN --> VALIDATE_EXIT
    VALIDATE_EXIT -->|Exit 0| MARKDOWN_RUN
    VALIDATE_EXIT -->|Exit 1| FAIL
    
    MARKDOWN_RUN --> MARKDOWN_EXIT
    MARKDOWN_EXIT -->|Exit 0| PASS
    MARKDOWN_EXIT -->|Exit 1| FAIL
```

**Reusable Workflow Pattern:**

The validation checks are defined in a reusable workflow that can be called from multiple contexts:
- `validate.yml` - Standalone validation workflow triggered on PR
- `release.yml` - Release workflow uses `validate.yml` as quality gate

This ensures the same validation logic runs before merge and before release, preventing drift between environments.

**Exit Code Semantics:**

The scripts follow strict POSIX exit code conventions for CI integration:
- Exit 0 = Success, checks passed, warnings allowed
- Exit 1 = Failure, errors found, block merge/release

This enables simple workflow step conditions:
```yaml
- name: Validate synchronization
  run: python scripts/update-docs.py --check
  # Step fails if exit code ≠ 0
```

Sources: [`CLAUDE.md:148-166`](), [`CLAUDE.md:215-240`]()

---

## Related Configuration Files

Beyond the core `version.json`, several configuration files interact with the version management system.

### Configuration File Relationships

| File | Role | Version Dependency |
|------|------|-------------------|
| [`version.json`]() | Source of truth | Defines version |
| [`.claude-plugin/plugin.json`]() | Plugin distribution metadata | Consumes version |
| [`.claude-plugin/marketplace.json`]() | Marketplace listing | Consumes version |
| [`CHANGELOG.md`]() | Version history | Manually maintained, references version |
| [`package.json`]() (site/) | Documentation site build | Independent version |

**Plugin vs Site Versioning:**

The plugin version (from `version.json`) and documentation site version (from `site/package.json`) are intentionally independent:
- **Plugin version** tracks skill/workflow functionality
- **Site version** tracks documentation infrastructure changes

A site rebuild with no skill changes increments only `site/package.json`. A skill addition increments only `version.json`. This prevents false version bumps.

**CHANGELOG.md Coordination:**

The changelog must be manually updated to match `version.json` during release preparation. The validation system does not enforce changelog synchronization because:
1. Changelog entries are written incrementally during development
2. Version number is finalized only at release time
3. Manual review ensures quality of release notes

The release checklist in [Release Process](#8.3) includes changelog verification as a manual step.

Sources: [`version.json:1-6`](), [`CLAUDE.md:168-188`]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



This page documents the GitHub Actions workflows that automate validation and deployment for the claude-skills repository. The CI/CD system consists of two workflows: `release.yml` (tag-triggered deployment) and `validate.yml` (reusable quality gate). For details on the validation scripts themselves, see [Skill Validation](#7.1), [Markdown Validation](#7.2), and [Version Management](#7.3).

---

## Workflow Architecture

The CI/CD system implements a quality gate pattern where all deployments must pass validation before proceeding. The `validate.yml` workflow is reusable and called by `release.yml` using the `workflow_call` trigger.

### Workflow Interaction Diagram

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["git push --tags v*"]
        MANUAL["workflow_dispatch<br/>(manual trigger)"]
    end
    
    subgraph "release.yml"
        ON_TRIGGER["on:<br/>  push.tags: v*<br/>  workflow_dispatch"]
        VALIDATE_JOB["jobs.validate:<br/>uses: ./.github/workflows/validate.yml"]
        RELEASE_JOB["jobs.release:<br/>needs: validate<br/>runs-on: ubuntu-latest"]
    end
    
    subgraph "validate.yml"
        ON_CALL["on:<br/>  workflow_call"]
        VALIDATE_STEPS["steps:<br/>1. checkout<br/>2. setup-python<br/>3. validate-skills.py<br/>4. validate-markdown.py<br/>5. update-docs.py --check"]
    end
    
    subgraph "Outputs"
        PAGES["GitHub Pages:<br/>jeffallan.github.io/claude-skills"]
        RELEASE["GitHub Release:<br/>with changelog + docs link"]
    end
    
    TAG --> ON_TRIGGER
    MANUAL --> ON_TRIGGER
    ON_TRIGGER --> VALIDATE_JOB
    VALIDATE_JOB --> ON_CALL
    ON_CALL --> VALIDATE_STEPS
    VALIDATE_STEPS -->|exit 0| RELEASE_JOB
    VALIDATE_STEPS -->|exit 1| FAIL["Release blocked"]
    RELEASE_JOB --> PAGES
    RELEASE_JOB --> RELEASE
```

**Sources:** [.github/workflows/release.yml:1-91](), [.github/workflows/validate.yml:1-31]()

---

## Release Workflow (release.yml)

The `release.yml` workflow orchestrates the complete release pipeline from validation through deployment. It is triggered by tags matching the pattern `v*` or manual dispatch.

### Workflow Structure

| Job | Purpose | Dependencies | Permissions |
|-----|---------|--------------|-------------|
| `validate` | Quality gate using reusable workflow | None | Default |
| `release` | Build site, deploy, create release | `needs: validate` | `contents: write`<br/>`pages: write`<br/>`id-token: write` |

**Sources:** [.github/workflows/release.yml:9-24]()

### Release Job Steps

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6"]
    EXTRACT_VER["Extract version from tag:<br/>VERSION=\${GITHUB_REF#refs/tags/v}"]
    EXTRACT_CHANGELOG["Extract release notes:<br/>awk parse CHANGELOG.md"]
    SETUP_NODE["actions/setup-node@v6:<br/>node-version: 20<br/>cache: npm"]
    BUILD["Build documentation:<br/>cd site && npm ci && npm run build"]
    SETUP_PAGES["actions/configure-pages@v5"]
    UPLOAD["actions/upload-pages-artifact@v4:<br/>path: site/dist"]
    DEPLOY["actions/deploy-pages@v4"]
    CREATE_RELEASE["softprops/action-gh-release@v2:<br/>name + body + draft: false"]
    
    CHECKOUT --> EXTRACT_VER
    EXTRACT_VER --> EXTRACT_CHANGELOG
    EXTRACT_CHANGELOG --> SETUP_NODE
    SETUP_NODE --> BUILD
    BUILD --> SETUP_PAGES
    SETUP_PAGES --> UPLOAD
    UPLOAD --> DEPLOY
    DEPLOY --> CREATE_RELEASE
```

**Sources:** [.github/workflows/release.yml:26-91]()

### Version Extraction

The workflow extracts the version number from the Git tag using shell parameter expansion:

```bash
VERSION=${GITHUB_REF#refs/tags/v}
```

This strips the `refs/tags/v` prefix from `GITHUB_REF`, leaving only the version number (e.g., `0.4.7`). The extracted version is stored in `$GITHUB_OUTPUT` and referenced as `${{ steps.version.outputs.VERSION }}` in subsequent steps.

**Sources:** [.github/workflows/release.yml:30-32]()

### Changelog Extraction

The workflow uses `awk` to extract release notes for the current version from `CHANGELOG.md`:

```bash
awk -v ver="$VERSION" '
  /^## \[/ {
    if (found) exit
    if ($0 ~ "\\[" ver "\\]") found=1
    next
  }
  found { print }
' CHANGELOG.md
```

This script:
1. Searches for the version header matching `## [VERSION]`
2. Captures all content until the next version header
3. Exits when the next version header is found

The extracted content is stored in `$GITHUB_OUTPUT` using heredoc syntax to handle multi-line output.

**Sources:** [.github/workflows/release.yml:34-51]()

### Documentation Build Pipeline

| Step | Action | Configuration |
|------|--------|---------------|
| Setup Node.js | `actions/setup-node@v6` | Node 20, npm cache enabled |
| Install dependencies | `npm ci` | Working directory: `site/` |
| Build site | `npm run build` | Executes Astro build |

The build process runs `sync-content.mjs` (pre-build hook) to transform repository markdown into Starlight-compatible format before Astro compilation. Output is generated to `site/dist/`.

**Sources:** [.github/workflows/release.yml:53-64]()

### GitHub Pages Deployment

```mermaid
graph LR
    CONFIGURE["actions/configure-pages@v5:<br/>Sets up Pages environment"]
    UPLOAD["actions/upload-pages-artifact@v4:<br/>path: site/dist"]
    DEPLOY["actions/deploy-pages@v4:<br/>Returns deployment URL"]
    
    CONFIGURE --> UPLOAD
    UPLOAD --> DEPLOY
```

The deployment uses the official GitHub Pages actions with explicit permissions (`pages: write`, `id-token: write`) and environment configuration (`name: github-pages`, `url: ${{ steps.deployment.outputs.page_url }}`).

**Sources:** [.github/workflows/release.yml:66-76]()

### Release Creation

The workflow creates a GitHub Release using `softprops/action-gh-release@v2` with:

| Field | Value | Source |
|-------|-------|--------|
| `name` | `v${{ steps.version.outputs.VERSION }}` | Extracted from tag |
| `body` | Changelog notes + documentation link | `CHANGELOG.md` + hardcoded URL |
| `draft` | `false` | Release is immediately public |
| `prerelease` | `false` | Marked as stable release |

The release body includes a footer with a link to the documentation site:

```markdown
---

**Documentation:** https://jeffallan.github.io/claude-skills/
```

The action only runs if the trigger was a tag push (not manual dispatch), checked via `startsWith(github.ref, 'refs/tags/v')`.

**Sources:** [.github/workflows/release.yml:78-91]()

---

## Validation Workflow (validate.yml)

The `validate.yml` workflow is a reusable workflow that serves as a quality gate. It runs three validation scripts in sequence, and any failure (exit code 1) blocks the calling workflow.

### Validation Job Structure

```mermaid
graph TB
    CHECKOUT["actions/checkout@v6"]
    SETUP_PY["actions/setup-python@v6:<br/>python-version: 3.x"]
    INSTALL["pip install pyyaml"]
    VAL_SKILLS["python scripts/validate-skills.py"]
    VAL_MD["python scripts/validate-markdown.py --check"]
    VAL_DOCS["python scripts/update-docs.py --check"]
    
    CHECKOUT --> SETUP_PY
    SETUP_PY --> INSTALL
    INSTALL --> VAL_SKILLS
    VAL_SKILLS -->|exit 0| VAL_MD
    VAL_SKILLS -->|exit 1| FAIL1["Workflow fails"]
    VAL_MD -->|exit 0| VAL_DOCS
    VAL_MD -->|exit 1| FAIL2["Workflow fails"]
    VAL_DOCS -->|exit 0| SUCCESS["Workflow succeeds"]
    VAL_DOCS -->|exit 1| FAIL3["Workflow fails"]
```

**Sources:** [.github/workflows/validate.yml:6-31]()

### Validation Script Execution

The workflow executes three validation scripts in strict order:

1. **Skill Validation** (`validate-skills.py`)
   - Validates YAML frontmatter structure
   - Checks required metadata fields
   - Verifies reference files exist
   - Validates cross-references and related-skills bidirectionality
   - Checks workflow definitions and manifest DAG
   - See [Skill Validation](#7.1) for details

2. **Markdown Validation** (`validate-markdown.py --check`)
   - Checks for HTML comments in tables
   - Validates code blocks are properly closed
   - Ensures table separators are correct
   - See [Markdown Validation](#7.2) for details

3. **Documentation Synchronization** (`update-docs.py --check`)
   - Verifies version.json counts match actual skill/reference counts
   - Checks that all documentation files are synchronized
   - See [Version Management](#7.3) for details

Each script exits with code 0 (success) or 1 (failure). GitHub Actions interprets non-zero exit codes as step failures, which propagates to job failure.

**Sources:** [.github/workflows/validate.yml:23-30]()

### Reusable Workflow Pattern

The workflow uses the `workflow_call` trigger, making it callable from other workflows:

```yaml
on:
  workflow_call:
```

This pattern allows `release.yml` to reference it using the `uses` keyword:

```yaml
jobs:
  validate:
    name: Validate
    uses: ./.github/workflows/validate.yml
```

The reusable workflow runs in the context of the calling workflow's repository and has access to the same checkout state.

**Sources:** [.github/workflows/validate.yml:3-4](), [.github/workflows/release.yml:10-12]()

---

## Trigger Mechanisms

### Tag-Based Triggers

The release workflow triggers on tags matching the pattern `v*`:

```yaml
on:
  push:
    tags:
      - 'v*'
```

Example trigger commands:

```bash
# Create and push a version tag
git tag v0.4.8
git push origin v0.4.8

# Create annotated tag with message
git tag -a v0.4.8 -m "Release 0.4.8"
git push origin v0.4.8
```

The tag format is validated by the version extraction step, which expects the pattern `v<version>` (e.g., `v0.4.7`).

**Sources:** [.github/workflows/release.yml:3-6]()

### Manual Dispatch

The workflow can also be triggered manually via GitHub's Actions UI using `workflow_dispatch`:

```yaml
on:
  workflow_dispatch:
```

This allows triggering releases without creating a Git tag, useful for testing or emergency deployments. When triggered manually, the version extraction step may fail if no tag is present, but the workflow will still deploy the current state.

**Sources:** [.github/workflows/release.yml:7]()

### Validation-Only Triggers

While `validate.yml` is primarily called by `release.yml`, it can also be invoked manually or by other workflows through the `workflow_call` trigger mechanism. This allows running validation independently of releases.

**Sources:** [.github/workflows/validate.yml:3-4]()

---

## Environment Configuration

### GitHub Pages Environment

The release job configures a GitHub Pages environment with explicit permissions:

| Setting | Value | Purpose |
|---------|-------|---------|
| `environment.name` | `github-pages` | Named environment for deployment |
| `environment.url` | `${{ steps.deployment.outputs.page_url }}` | Deployment URL from deploy action |
| `permissions.contents` | `write` | Create releases |
| `permissions.pages` | `write` | Deploy to Pages |
| `permissions.id-token` | `write` | OIDC authentication for Pages |

**Sources:** [.github/workflows/release.yml:18-24]()

### Runner Configuration

Both workflows use `ubuntu-latest` runners with the following stack:

| Component | Version | Configuration |
|-----------|---------|---------------|
| Python | `3.x` | Latest stable Python 3 |
| Node.js | `20` | LTS version |
| npm cache | Enabled | Cache key: `site/package-lock.json` |

**Sources:** [.github/workflows/validate.yml:9](), [.github/workflows/release.yml:17](), [.github/workflows/release.yml:53-58]()

---

## Failure Handling

### Quality Gate Enforcement

The `needs: validate` dependency in `release.yml` creates a strict quality gate:

```yaml
release:
  needs: validate
  runs-on: ubuntu-latest
```

If the `validate` job fails (any script exits with code 1), the `release` job is skipped and the workflow is marked as failed. This prevents broken skills or documentation from being published.

**Sources:** [.github/workflows/release.yml:14-17]()

### Validation Failure Modes

| Validation Type | Failure Condition | Blocking |
|-----------------|-------------------|----------|
| Skill structure | Invalid YAML, missing fields | Yes (ERROR) |
| Cross-references | Non-bidirectional related-skills | No (WARNING) |
| Markdown format | HTML in tables, unclosed code blocks | Yes (ERROR) |
| Count consistency | version.json mismatch with actual counts | No (WARNING) |
| Workflow DAG | Cyclic dependencies | Yes (ERROR) |

Validation scripts distinguish between errors (exit 1) and warnings (exit 0 but logged). Only errors block deployment.

**Sources:** [scripts/validate-skills.py:17-20]()

### Conditional Release Creation

The GitHub Release creation step includes a conditional check:

```yaml
- name: Create GitHub Release
  if: startsWith(github.ref, 'refs/tags/v')
```

This ensures releases are only created for tag-triggered workflows, not manual dispatches. If the condition fails, the step is skipped but the workflow still succeeds.

**Sources:** [.github/workflows/release.yml:79]()

---

## Integration with Version Management

The CI/CD pipeline depends on `version.json` as the single source of truth for version metadata. The workflow interacts with this system as follows:

### Pre-Release Checklist

Before triggering a release, developers must:

1. Update `version.json` with new version number
2. Run `python scripts/update-docs.py` to synchronize counts
3. Verify validation passes locally: `python scripts/validate-skills.py`
4. Commit changes and push
5. Create and push version tag

The CI/CD pipeline validates that counts in `version.json` match actual skill/reference counts using `update-docs.py --check`. If synchronization is incomplete, the deployment is blocked.

**Sources:** [.github/workflows/validate.yml:29-30](), [version.json:1-6]()

### Count Validation Matrix

| Metric | Source of Truth | Validation Target Files |
|--------|-----------------|------------------------|
| `skillCount` | Count of `skills/*/SKILL.md` | `plugin.json`, `marketplace.json`, `README.md`, `ROADMAP.md`, `QUICKSTART.md`, `social-preview.html` |
| `workflowCount` | Count of workflow commands | Same as above |
| `referenceFileCount` | Count of `skills/*/references/*.md` | Same as above |

The `update-docs.py --check` step verifies that all target files reference the correct counts from `version.json`.

**Sources:** [scripts/validate-skills.py:188-195]()

---

## Deployment Artifacts

### GitHub Pages Artifact

The deployment generates a static site artifact uploaded to GitHub Pages:

| Path | Content | Generated By |
|------|---------|--------------|
| `site/dist/` | Astro static build output | `npm run build` |
| `site/dist/index.html` | Homepage | Starlight |
| `site/dist/skills/*/index.html` | Skill pages | `sync-content.mjs` |
| `site/dist/llms.txt` | LLM-optimized index | Post-build script |
| `site/dist/llms-full.txt` | Complete documentation | Post-build script |

The artifact is uploaded with `actions/upload-pages-artifact@v4` and deployed atomically by `actions/deploy-pages@v4`.

**Sources:** [.github/workflows/release.yml:69-76]()

### GitHub Release Artifact

The GitHub Release includes:

- Release name: `v{VERSION}`
- Body: Extracted changelog section + documentation link
- Assets: None (documentation is hosted on Pages)
- Draft status: `false` (published immediately)
- Pre-release status: `false` (marked as stable)

The release serves as a permanent record of the changelog and links to the versioned documentation.

**Sources:** [.github/workflows/release.yml:78-90]()

---

## Workflow Execution Timeline

```mermaid
gantt
    title Release Workflow Execution (Typical)
    dateFormat mm:ss
    axisFormat %M:%S
    
    section Validation
    Checkout           :00:00, 10s
    Setup Python       :00:10, 15s
    Install deps       :00:25, 5s
    validate-skills    :00:30, 20s
    validate-markdown  :00:50, 5s
    update-docs check  :00:55, 3s
    
    section Build
    Checkout           :01:00, 10s
    Extract version    :01:10, 2s
    Extract changelog  :01:12, 3s
    Setup Node         :01:15, 20s
    npm ci             :01:35, 45s
    npm run build      :02:20, 60s
    
    section Deploy
    Configure Pages    :03:20, 5s
    Upload artifact    :03:25, 15s
    Deploy Pages       :03:40, 30s
    Create Release     :04:10, 10s
```

Total typical execution time: **~4-5 minutes** from tag push to live deployment.

**Sources:** [.github/workflows/release.yml:1-91](), [.github/workflows/validate.yml:1-31]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



This guide covers the local development workflow for contributors to the claude-skills repository. It explains how to set up a local development environment, test changes without releasing new versions, validate modifications, and release new versions.

For information about creating or modifying skills, see [Creating and Modifying Skills](#2.4). For CI/CD pipeline details, see [CI/CD Pipeline](#7.4).

---

## Development Workflow Overview

Claude Code loads plugins from a cache directory, not from your source code. Understanding the three-directory model is essential for effective local development:

```mermaid
graph TB
    subgraph "Developer Machine"
        WC["Working Copy<br/>(e.g., ~/projects/claude-skills/)<br/>Your Git Clone"]
        
        subgraph "Claude Plugin System"
            MARKET["Marketplace Clone<br/>~/.claude/plugins/marketplaces/<br/>jeffallan/claude-skills/<br/>(Managed by Claude Code)"]
            
            CACHE["Plugin Cache<br/>~/.claude/plugins/cache/<br/>jeffallan/claude-skills/<br/>fullstack-dev-skills/0.4.2/<br/>(Loaded by CLI)"]
        end
        
        CLI["Claude Code CLI<br/>Session Start:<br/>Loads from Cache"]
    end
    
    WC -->|"make dev-link<br/>(symlink)"| CACHE
    CACHE -.->|"make dev-unlink<br/>(restore)"| CACHE
    MARKET -->|"Initial Install:<br/>Copy Snapshot"| CACHE
    CACHE -->|"Read at<br/>Session Start"| CLI
    
    style CACHE fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WC fill:#e1f5ff,stroke:#333,stroke-width:2px
```

**Key Insight:** Changes to your working copy or the marketplace clone have no effect until the cache is updated. The symlink development setup bypasses this by replacing the cache with a symlink to your working copy.

**Sources:** [docs/local_skill_development.md:18-29]()

---

## Local Development Setup

### Prerequisites

Before setting up local development:

1. Clone the repository to your working directory
2. Install the plugin via Claude Code marketplace
3. Identify the cache path for symlinking

### Directory Identification

Find your plugin's cache path:

```bash
cat ~/.claude/plugins/installed_plugins.json | grep installPath
```

This returns:
```
"installPath": "/home/user/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2"
```

**Sources:** [docs/local_skill_development.md:36-50]()

### Symlink Setup with Makefile

The repository includes Makefile targets that automate the symlink workflow:

```bash
# Link your working copy to the plugin cache
make dev-link

# Restore the released version
make dev-unlink
```

**Restart Claude Code after running either command.** Plugins load at session start; there is no hot-reload.

**Sources:** [docs/local_skill_development.md:6-14]()

### Manual Symlink Setup

If the Makefile is unavailable, manually create the symlink:

```mermaid
graph LR
    subgraph "Manual Setup Steps"
        S1["1. Backup Cache<br/>mv cache/plugin/version<br/>cache/plugin/version.bak"]
        S2["2. Create Symlink<br/>ln -s /path/to/working/copy<br/>cache/plugin/version"]
        S3["3. Verify<br/>ls -la cache/plugin/"]
        S4["4. Restart<br/>Claude Code"]
        
        S1 --> S2
        S2 --> S3
        S3 --> S4
    end
    
    style S2 fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Example:**

```bash
# Step 1: Back up cached version
mv ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2 \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2.bak

# Step 2: Create symlink to working copy
ln -s ~/projects/claude-skills \
   ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2

# Step 3: Verify
ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/
# Should show: 0.4.2 -> /home/user/projects/claude-skills
```

**Sources:** [docs/local_skill_development.md:52-76]()

### Verification

After symlinking, verify the setup:

```bash
# Check symlink exists
ls -la ~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/

# Start Claude Code and test a skill
claude
```

Ask Claude to use a skill you're developing to verify it's loading from your working copy.

**Sources:** [docs/local_skill_development.md:73-76]()

---

## Development Cycle

The local development workflow follows an edit-restart-test cycle:

```mermaid
graph TB
    EDIT["Edit Files in Working Copy<br/>skills/*/SKILL.md<br/>skills/*/references/*.md<br/>commands/*.md"]
    
    RESTART["Restart Claude Code<br/>Exit current session<br/>Start new session"]
    
    TEST["Test Changes<br/>Invoke skill or command<br/>Verify behavior"]
    
    VALIDATE["Run Validation<br/>python scripts/validate-skills.py<br/>python scripts/validate-markdown.py"]
    
    DECISION{"Changes<br/>Working?"}
    
    COMMIT["Commit Changes<br/>Follow contribution guidelines"]
    
    EDIT --> RESTART
    RESTART --> TEST
    TEST --> DECISION
    DECISION -->|"No"| EDIT
    DECISION -->|"Yes"| VALIDATE
    VALIDATE --> COMMIT
    
    style RESTART fill:#fff4e1,stroke:#333,stroke-width:2px
    style VALIDATE fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [docs/local_skill_development.md:79-87]()

### Edit Phase

Make changes to skills, commands, or reference files in your working copy:

| File Type | Location | Purpose |
|-----------|----------|---------|
| Skill Core | `skills/*/SKILL.md` | 80-100 line skill definition |
| Reference Files | `skills/*/references/*.md` | Deep technical content (100-600 lines) |
| Workflow Commands | `commands/*.md` | Project workflow command definitions |
| Documentation | `docs/*.md`, `README.md` | Repository documentation |

**Sources:** [CLAUDE.md:89-107]()

### Restart Requirement

**Critical:** Claude Code loads plugins at session start. Changes are not hot-reloaded. You must:

1. Exit the current Claude Code session completely
2. Start a new session
3. Test your changes

**Sources:** [docs/local_skill_development.md:122-124]()

### Testing Changes

Invoke the skill or command you modified:

```bash
# Test a skill by using natural language that triggers it
"Implement user authentication in NestJS"

# Test a workflow command explicitly
/project:planning:create-epic-plan CC-123

# Test Common Ground
/common-ground
```

Verify the behavior matches your changes. Check that:
- Skill triggers activate correctly
- Reference files are loaded when relevant keywords appear
- Command execution follows updated logic
- Outputs are formatted as expected

**Sources:** [docs/local_skill_development.md:79-87]()

---

## Validation Before Commits

Run validation scripts before committing changes to catch errors early:

```mermaid
graph LR
    subgraph "Validation Pipeline"
        VS["validate-skills.py<br/>YAML, Cross-refs,<br/>Count Consistency"]
        VM["validate-markdown.py<br/>HTML in Tables,<br/>Code Blocks,<br/>Column Counts"]
        UD["update-docs.py --check<br/>Version Sync<br/>Verification"]
    end
    
    VS -->|"Exit 0"| VM
    VM -->|"Exit 0"| UD
    UD -->|"Exit 0"| PASS["Ready to Commit"]
    
    VS -.->|"Exit 1"| FAIL["Fix Errors"]
    VM -.->|"Exit 1"| FAIL
    UD -.->|"Exit 1"| FAIL
    
    style PASS fill:#e1ffe1,stroke:#333,stroke-width:2px
    style FAIL fill:#ffe1e1,stroke:#333,stroke-width:2px
```

**Sources:** [CLAUDE.md:215-264]()

### Skill Validation

The `validate-skills.py` script checks:

```bash
python scripts/validate-skills.py
```

**Validations:**
- **YAML frontmatter** - Parsing, required fields (`name`, `description`, `metadata.triggers`)
- **Name format** - Letters, numbers, hyphens only (no parentheses)
- **Description format** - Max 1024 chars, starts with "Use when"
- **Cross-references** - `related-skills` are bidirectional and exist
- **Reference files** - Directory exists, contains markdown files
- **Count consistency** - Skill/reference counts match `version.json`

**Options:**

| Flag | Purpose |
|------|---------|
| `--check yaml` | YAML checks only |
| `--check references` | Reference checks only |
| `--check crossrefs` | Cross-reference validation |
| `--skill react-expert` | Single skill validation |
| `--format json` | JSON output for CI |

**Exit codes:** 0 = success (warnings OK), 1 = errors found

**Sources:** [CLAUDE.md:215-241]()

### Markdown Validation

The `validate-markdown.py` script catches parsing errors:

```bash
python scripts/validate-markdown.py
```

**Validations:**
- **HTML comments in tables** - Comments between table rows break parsing
- **Unclosed code blocks** - All ``` fences are properly closed
- **Missing table separators** - Tables require `|---|` row after header
- **Column count consistency** - All table rows have same column count

**Options:**

| Flag | Purpose |
|------|---------|
| `--check` | CI mode (exit code only) |
| `--path FILE` | Single file validation |
| `--format json` | JSON output for CI |

**Exit codes:** 0 = no issues, 1 = issues found

**Sources:** [CLAUDE.md:242-264]()

### Example Validation Errors

**YAML Frontmatter Error:**
```
ERROR: skills/react-expert/SKILL.md
  - Missing required field: metadata.triggers
  - Invalid name format: 'React Expert (Advanced)' contains parentheses
```

**Cross-Reference Error:**
```
WARNING: skills/react-expert/SKILL.md
  - Related skill 'fullstack-guardian' does not list 'react-expert' in its related-skills
  - Cross-reference is not bidirectional
```

**Markdown Error:**
```
ERROR: skills/nestjs-expert/references/authentication.md
  - Line 42: HTML comment found between table rows (breaks parsing)
  - Line 156: Unclosed code block (missing closing ```)
```

**Sources:** [CLAUDE.md:215-264]()

---

## Caveats and Issues

### Auto-Update Conflicts

Claude Code periodically checks for plugin updates. An auto-update may:
- Replace the symlink with a fresh cache copy
- Write updated files into the symlinked directory (your working copy)

**If your symlink stops working unexpectedly:**
1. Check if an auto-update ran
2. Re-create the symlink with `make dev-link`
3. Verify the symlink with `ls -la`

**Sources:** [docs/local_skill_development.md:105-112]()

### Working Copy vs Clean Cache

The cache normally contains a clean snapshot (no `.git/`, no uncommitted files). Your symlinked working copy includes:
- `.git/` directory
- IDE configuration files (`.vscode/`, `.idea/`)
- Uncommitted changes
- `node_modules/`, build artifacts

This is generally harmless—the plugin loader ignores unknown files—but be aware:
- New files that reference non-existent structures may cause confusion
- Uncommitted changes are live in Claude Code
- Test with committed state before creating pull requests

**Sources:** [docs/local_skill_development.md:114-122]()

### Testing Specific Branches

To test a specific branch or tag:

```bash
cd ~/projects/claude-skills
git checkout feature-branch

# Restart Claude Code—the symlink still points here,
# so it will load whatever is checked out
```

To compare against the released version, temporarily revert the symlink:

```bash
make dev-unlink
# Restart Claude Code—loads released version
make dev-link
# Restart Claude Code—loads working copy again
```

**Sources:** [docs/local_skill_development.md:127-138]()

---

## Release Process

The release process ensures version consistency across all artifacts and validates changes before deployment.

```mermaid
graph TB
    V["1. Update version.json<br/>Bump version field<br/>Counts auto-computed"]
    
    U["2. Run update-docs.py<br/>Sync to 7+ files:<br/>README, plugin.json,<br/>marketplace.json, etc."]
    
    C["3. Update CHANGELOG.md<br/>Add version entry<br/>with changes"]
    
    P["4. Generate Social Preview<br/>npm install puppeteer<br/>node assets/capture-screenshot.js"]
    
    VS["5. Validate Skills<br/>python scripts/validate-skills.py"]
    
    VM["6. Validate Markdown<br/>python scripts/validate-markdown.py"]
    
    VD["7. Verify Documentation<br/>python scripts/update-docs.py --check"]
    
    G["8. Grep Old Versions<br/>Check no stale references"]
    
    T["9. Tag and Push<br/>git tag vX.Y.Z<br/>git push --tags"]
    
    CI["10. CI/CD Pipeline<br/>release.yml triggers<br/>Validates + Deploys"]
    
    V --> U
    U --> C
    C --> P
    P --> VS
    VS --> VM
    VM --> VD
    VD --> G
    G --> T
    T --> CI
    
    style V fill:#e1f5ff,stroke:#333,stroke-width:2px
    style VS fill:#ffe1e1,stroke:#333,stroke-width:2px
    style VM fill:#ffe1e1,stroke:#333,stroke-width:2px
    style CI fill:#e1ffe1,stroke:#333,stroke-width:2px
```

**Sources:** [CLAUDE.md:130-274]()

### Step 1: Update version.json

The `version.json` file is the single source of truth for version and counts:

```json
{
  "version": "0.4.2",
  "skillCount": 65,
  "workflowCount": 9,
  "referenceFileCount": 355
}
```

**To release a new version:**
1. Edit `version.json` and update the `version` field only
2. Do not manually update counts—they are auto-computed

**Sources:** [CLAUDE.md:135-146]()

### Step 2: Synchronize Documentation

Run `update-docs.py` to compute counts and synchronize to all files:

```bash
python scripts/update-docs.py
```

This script:
- Computes counts from the filesystem (skills, references, workflows)
- Updates `version.json` with computed counts
- Synchronizes version and counts to 7+ files:
  - `README.md`
  - `plugin.json`
  - `marketplace.json`
  - `QUICKSTART.md`
  - `ROADMAP.md`
  - `social-preview.html`
  - `site/src/content/docs/index.mdx`

**Options:**

| Flag | Purpose |
|------|---------|
| `--check` | Verify files are in sync (CI mode) |
| `--dry-run` | Preview changes without writing |

**Sources:** [CLAUDE.md:147-166]()

### Step 3: Update CHANGELOG.md

Add a new version entry at the top following [Keep a Changelog](https://keepachangelog.com) format:

```markdown
## [0.4.2] - 2024-01-15

### Added
- New skill: secure-code-guardian
- Workflow command: /project:discovery:synthesize-discovery

### Changed
- Updated react-expert with React 19 patterns
- Improved nestjs-expert authentication reference

### Fixed
- Fixed cross-reference validation in validate-skills.py
```

Add version comparison link at bottom:
```markdown
[0.4.2]: https://github.com/jeffallan/claude-skills/compare/v0.4.1...v0.4.2
```

**Sources:** [CLAUDE.md:168-189]()

### Step 4: Generate Social Preview

Regenerate the social preview image with updated counts:

```bash
npm install --no-save puppeteer
node ./assets/capture-screenshot.js
```

This creates `assets/social-preview.png` from `assets/social-preview.html` with dynamic content injection.

**Sources:** [CLAUDE.md:206-214]()

### Step 5-7: Validation Suite

Run all validation scripts:

```bash
# Validate skills
python scripts/validate-skills.py

# Validate markdown
python scripts/validate-markdown.py

# Verify documentation sync
python scripts/update-docs.py --check
```

All scripts must exit with code 0 before proceeding.

**Sources:** [CLAUDE.md:215-264]()

### Step 8: Final Verification

Check for stale version references:

```bash
grep -r "0.4.1" --include="*.md" --include="*.json" --include="*.html" \
  | grep -v CHANGELOG.md
```

This should return no results (except historical changelog entries).

**Sources:** [CLAUDE.md:266-274]()

### Step 9: Tag and Push

Create and push the version tag:

```bash
git add -A
git commit -m "Release v0.4.2"
git tag v0.4.2
git push origin main
git push --tags
```

**Sources:** [CLAUDE.md:130-274]()

### Step 10: CI/CD Pipeline

Pushing a tag matching `v*` triggers the release workflow:

```mermaid
graph TB
    TAG["Tag Push: v*"]
    
    EXTRACT["Extract Version + Changelog<br/>release.yml workflow"]
    
    VALIDATE["Reusable Validation Gate<br/>validate.yml:<br/>- validate-skills.py<br/>- validate-markdown.py<br/>- update-docs.py --check"]
    
    BUILD["Build Documentation Site<br/>npm run build<br/>Astro + Starlight"]
    
    DEPLOY["Deploy to GitHub Pages<br/>jeffallan.github.io/<br/>claude-skills/"]
    
    RELEASE["Create GitHub Release<br/>Version + Changelog<br/>+ Documentation Link"]
    
    TAG --> EXTRACT
    EXTRACT --> VALIDATE
    VALIDATE -->|"Exit 0"| BUILD
    VALIDATE -.->|"Exit 1"| FAIL["Pipeline Fails<br/>Fix Issues"]
    BUILD --> DEPLOY
    DEPLOY --> RELEASE
    
    style VALIDATE fill:#fff4e1,stroke:#333,stroke-width:2px
    style FAIL fill:#ffe1e1,stroke:#333,stroke-width:2px
    style RELEASE fill:#e1ffe1,stroke:#333,stroke-width:2px
```

The `release.yml` workflow:
1. Extracts version from tag
2. Runs `validate.yml` as a reusable workflow (quality gate)
3. Builds the Astro documentation site
4. Deploys to GitHub Pages
5. Creates a GitHub Release with changelog

**If validation fails, the pipeline stops before deployment.**

**Sources:** [CLAUDE.md:130-274]()

---

## Quick Reference

### Makefile Targets

| Target | Purpose |
|--------|---------|
| `make dev-link` | Symlink working copy to plugin cache |
| `make dev-unlink` | Restore released version |

### Validation Scripts

| Script | Purpose | Exit Codes |
|--------|---------|------------|
| `python scripts/validate-skills.py` | YAML, cross-refs, counts | 0=pass, 1=fail |
| `python scripts/validate-markdown.py` | HTML, code blocks, tables | 0=pass, 1=fail |
| `python scripts/update-docs.py` | Sync version/counts | Normal mode: updates files |
| `python scripts/update-docs.py --check` | Verify sync | 0=synced, 1=out of sync |
| `python scripts/update-docs.py --dry-run` | Preview changes | Shows diffs without writing |

### Key Files

| File | Purpose |
|------|---------|
| `version.json` | Single source of truth for version and counts |
| `plugin.json` | Plugin marketplace metadata |
| `marketplace.json` | Marketplace layer metadata |
| `CHANGELOG.md` | Version history and changes |
| `assets/social-preview.html` | Template for social preview image |
| `.github/workflows/release.yml` | Tag-triggered release pipeline |
| `.github/workflows/validate.yml` | Reusable validation workflow |

### Directory Structure

| Directory | Purpose |
|-----------|---------|
| `~/.claude/plugins/marketplaces/jeffallan/claude-skills/` | Git clone managed by Claude Code |
| `~/.claude/plugins/cache/jeffallan/claude-skills/fullstack-dev-skills/0.4.2/` | Installed snapshot loaded by CLI |
| Your working copy | Where you develop (separate git clone) |

**Sources:** [docs/local_skill_development.md:22-27](), [CLAUDE.md:130-274]()

---

## Contribution Checklist

Before submitting a pull request:

- [ ] Symlinked working copy with `make dev-link`
- [ ] Tested changes with Claude Code restart
- [ ] Validated skills: `python scripts/validate-skills.py`
- [ ] Validated markdown: `python scripts/validate-markdown.py`
- [ ] No stale references: `grep -r "OLD_VERSION"`
- [ ] Committed with descriptive message
- [ ] Unlinked if needed: `make dev-unlink`

For release contributors:

- [ ] Updated `version.json` (version field only)
- [ ] Ran `python scripts/update-docs.py`
- [ ] Updated `CHANGELOG.md`
- [ ] Generated social preview
- [ ] All validation scripts pass
- [ ] Tagged with `git tag vX.Y.Z`
- [ ] Pushed tag to trigger CI/CD

**Sources:** [CLAUDE.md:130-274](), [docs/local_skill_development.md:1-161]()

---

# Page: Local Development Setup

# Local Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)

</details>



## Purpose and Scope

This document explains how to develop and test changes to the plugin locally without publishing new versions. Local development uses symlinks to connect your working copy to the plugin cache directory that Claude Code reads at startup.

**Related pages:**
- For testing validation and running checks before commits, see [Testing Changes](#8.2)
- For the complete release workflow, see [Release Process](#8.3)
- For plugin distribution mechanics and marketplace integration, see [Plugin Definition Files](#5.1)

**Sources:** [docs/local_skill_development.md:1-161]()

---

## The Three-Directory Model

Claude Code's plugin loading architecture separates plugin source code from installed snapshots. Understanding this separation is critical for local development.

### Directory Structure

```mermaid
flowchart TB
    subgraph working["Your Working Copy"]
        WC["~/projects/claude-skills/<br/>(or any path)<br/><br/>• Your git clone<br/>• Where you edit files<br/>• Includes .git/, uncommitted work"]
    end
    
    subgraph marketplace["Marketplace Directory"]
        MC["~/.claude/plugins/marketplaces/jeffallan/<br/><br/>• Git clone managed by Claude Code<br/>• Updated on plugin install/upgrade<br/>• Not directly loaded by CLI"]
    end
    
    subgraph cache["Plugin Cache"]
        CACHE["~/.claude/plugins/cache/jeffallan/<br/>fullstack-dev-skills/0.4.5/<br/><br/>• Clean snapshot<br/>• What CLI actually loads<br/>• Session start only"]
    end
    
    USER["Plugin Install<br/>Command"] --> MC
    MC -.->|"Copy snapshot"| CACHE
    CLI["Claude Code CLI"] -.->|"Reads at session start"| CACHE
    
    WC -.->|"Manual symlink<br/>(development only)"| CACHE
    
    style CACHE fill:#f9f9f9,stroke:#333,stroke-width:3px
    style WC fill:#e3f2fd,stroke:#333,stroke-width:2px
    style MC fill:#fff3e0,stroke:#333,stroke-width:2px
```

**Directory Roles:**

| Directory | Purpose | Managed By | Read By CLI |
|-----------|---------|------------|-------------|
| Working copy | Your development clone | You (git) | No |
| `~/.claude/plugins/marketplaces/<plugin>/` | Source repository | Claude Code | No |
| `~/.claude/plugins/cache/<plugin>/<name>/<version>/` | Installed snapshot | Claude Code | **Yes** |

**Key Insight:** Edits to your working copy or the marketplace clone have **no effect** until the cache is updated. The CLI only reads from the cache directory at session start.

**Sources:** [docs/local_skill_development.md:18-29]()

---

### Finding Your Cache Path

The `installed_plugins.json` file records where each plugin version is installed:

```bash
cat ~/.claude/plugins/installed_plugins.json | grep installPath
```

Example output:
```json
"installPath": "/home/user/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.5"
```

This path is your symlink target for local development.

**Sources:** [docs/local_skill_development.md:39-50]()

---

## Quick Start: Makefile Targets

The repository includes automation for the symlink workflow:

```bash
# Link your working copy to the cache
make dev-link

# Restore the released version
make dev-unlink
```

**After running either command, restart Claude Code.**

These targets handle:
1. Backing up the current cache directory to `<version>.bak`
2. Creating/removing the symlink to your working copy
3. Printing confirmation messages

The Makefile reads `installed_plugins.json` automatically to find the correct cache path.

**Sources:** [docs/local_skill_development.md:7-14]()

---

## Manual Symlink Setup

If the Makefile targets don't work for your environment, follow the manual steps:

### Development Workflow Diagram

```mermaid
flowchart LR
    subgraph setup["One-Time Setup"]
        A["Identify cache path<br/>from installed_plugins.json"]
        B["Back up cache directory<br/>mv cache cache.bak"]
        C["Create symlink<br/>ln -s workdir cache"]
    end
    
    subgraph develop["Iterative Development"]
        D["Edit files in<br/>working copy"]
        E["Restart<br/>Claude Code"]
        F["Test changes"]
        G{More<br/>changes?}
    end
    
    subgraph teardown["Restore Released Version"]
        H["Remove symlink<br/>rm cache"]
        I["Restore backup<br/>mv cache.bak cache"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G -->|Yes| D
    G -->|No| H
    H --> I
```

**Sources:** [docs/local_skill_development.md:51-76](), [docs/local_skill_development.md:79-125]()

---

### Step 1: Back Up the Cache

Move the installed cache directory to create a backup:

```bash
CACHE=~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.5

mv "$CACHE" "${CACHE}.bak"
```

This preserves the released version for restoration later.

**Sources:** [docs/local_skill_development.md:52-57]()

---

### Step 2: Create the Symlink

Point the cache path to your working copy:

```bash
WORKDIR=/path/to/your/working/copy

ln -s "$WORKDIR" "$CACHE"
```

**Important:** Symlink to the directory where you actually edit code, not the marketplace clone that Claude Code manages.

**Sources:** [docs/local_skill_development.md:59-68]()

---

### Step 3: Verify the Link

Confirm the symlink points to your working copy:

```bash
ls -la ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/

# Expected output:
# 0.4.5 -> /path/to/your/working/copy
```

**Sources:** [docs/local_skill_development.md:70-75]()

---

## Development Workflow

Once the symlink is in place, follow this iterative cycle:

### Iteration Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant WC as Working Copy
    participant Cache as Symlinked Cache
    participant CLI as Claude Code CLI
    
    Dev->>WC: Edit skill YAML frontmatter
    Dev->>WC: Edit reference markdown
    Dev->>WC: Update command definitions
    
    Note over Dev,CLI: Changes only take effect after restart
    
    Dev->>CLI: Exit current session
    Dev->>CLI: Start new session
    CLI->>Cache: Load plugins from cache
    Cache->>WC: Symlink resolves to working copy
    WC-->>CLI: Return modified files
    
    Dev->>CLI: Test skill invocation
    CLI-->>Dev: Observe behavior
    
    Note over Dev: Repeat cycle as needed
```

**Sources:** [docs/local_skill_development.md:79-88]()

---

### Key Points

1. **No hot-reload exists.** Claude Code loads plugins at session start only. Exit the CLI and start a new session after every change.

2. **No commits needed during development.** Test freely in your working copy. Only commit when changes are ready for release.

3. **Validation still applies.** Run validation scripts ([validate-skills.py](), [validate-markdown.py]()) before committing to catch issues early. See [Testing Changes](#8.2) for details.

**Sources:** [docs/local_skill_development.md:79-88](), [docs/local_skill_development.md:122-125]()

---

## Reverting to Released Version

When development is complete or to compare against the released version:

### Restore Process

```bash
# Remove the symlink
CACHE=~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.5
rm "$CACHE"

# Restore the backup
mv "${CACHE}.bak" "$CACHE"

# Restart Claude Code to load the released version
```

Alternatively, use the Makefile target:

```bash
make dev-unlink
```

**Sources:** [docs/local_skill_development.md:93-101]()

---

## Testing a Specific Branch or Tag

The symlink resolves to whatever is checked out in your working copy:

```bash
cd /path/to/your/working/copy

# Test a feature branch
git checkout feature/new-skill

# Restart Claude Code — it will load the feature branch

# Test a specific release
git checkout v0.4.3

# Restart Claude Code — it will load that version
```

This enables rapid comparison between versions without reconfiguring the symlink.

**Sources:** [docs/local_skill_development.md:129-138]()

---

## Caveats and Known Issues

### Auto-Update May Break the Symlink

Claude Code periodically checks for plugin updates. An auto-update can:

- Replace the symlink with a fresh cache copy
- Write updated files into the symlinked directory (modifying your working copy)

**If your symlink stops working unexpectedly:**

1. Check if an auto-update ran
2. Verify the symlink still exists: `ls -la ~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/`
3. Recreate the symlink if needed: `make dev-link`

**Sources:** [docs/local_skill_development.md:105-113]()

---

### Working Copy Differs from Clean Cache

The cache is normally a clean snapshot with no `.git/`, IDE files, or uncommitted work. Your symlinked working copy exposes all of these.

**Implications:**

- The plugin loader reads markdown files and ignores unknown entries, so extra files are generally harmless
- `.git/`, `.DS_Store`, `node_modules/`, and similar directories are exposed but ignored
- New files with reference structures you haven't created yet may cause confusing behavior

**Best practice:** Keep your working copy clean during development. Avoid uncommitted files that aren't part of the plugin.

**Sources:** [docs/local_skill_development.md:115-120]()

---

### Session Restart Required

There is no hot-reload mechanism. Changes to skills, commands, or references only take effect after:

1. Exiting the current Claude Code session
2. Starting a new session

Plan your testing workflow accordingly. Consider batching related changes to minimize restarts.

**Sources:** [docs/local_skill_development.md:122-125]()

---

## Quick Reference

```bash
# One-time setup
CACHE=~/.claude/plugins/cache/jeffallan/fullstack-dev-skills/0.4.5
WORKDIR=/path/to/your/working/copy

mv "$CACHE" "${CACHE}.bak"
ln -s "$WORKDIR" "$CACHE"

# Development cycle (repeat)
# 1. Edit files in $WORKDIR
# 2. Restart Claude Code
# 3. Test changes

# Teardown (when done)
rm "$CACHE"
mv "${CACHE}.bak" "$CACHE"
```

**Makefile shortcuts:**

```bash
make dev-link      # Setup
make dev-unlink    # Teardown
```

**Sources:** [docs/local_skill_development.md:143-160]()

---

## Architecture Notes

### Plugin Loading Sequence

```mermaid
flowchart TB
    START["Claude Code CLI starts"]
    READ["Read ~/.claude/plugins/<br/>installed_plugins.json"]
    LOOP["For each installed plugin"]
    PATH["Extract installPath<br/>(cache directory)"]
    LOAD["Load plugin.json<br/>from cache path"]
    PARSE["Parse skills, commands,<br/>references"]
    READY["Plugin ready for use"]
    
    START --> READ
    READ --> LOOP
    LOOP --> PATH
    PATH --> LOAD
    LOAD --> PARSE
    PARSE --> READY
    
    style LOAD fill:#f9f9f9,stroke:#333,stroke-width:2px
```

**Key files in loading sequence:**

- `~/.claude/plugins/installed_plugins.json` — Records which plugins are installed and where
- `~/.claude/plugins/cache/<plugin>/<name>/<version>/plugin.json` — Plugin manifest
- `~/.claude/plugins/cache/<plugin>/<name>/<version>/skills/*/SKILL.md` — Skill definitions
- `~/.claude/plugins/cache/<plugin>/<name>/<version>/commands/*/COMMAND.md` — Command definitions

**Sources:** [docs/local_skill_development.md:18-29]()

---

### Why Symlinks Work

The plugin loader resolves symlinks transparently:

```mermaid
flowchart LR
    CLI["CLI reads from:<br/>~/.claude/plugins/cache/<br/>jeffallan/fullstack-dev-skills/0.4.5/"]
    SYMLINK["Symlink resolves to:<br/>/home/user/projects/<br/>claude-skills/"]
    FILES["Actual files:<br/>skills/<br/>commands/<br/>plugin.json"]
    
    CLI --> SYMLINK
    SYMLINK --> FILES
    
    style SYMLINK fill:#fff3e0,stroke:#333,stroke-width:2px
```

When the CLI reads `cache/jeffallan/fullstack-dev-skills/0.4.5/skills/react-expert/SKILL.md`, the filesystem transparently resolves to your working copy at `/home/user/projects/claude-skills/skills/react-expert/SKILL.md`.

**Sources:** [docs/local_skill_development.md:59-68]()

---

# Page: Testing Changes

# Testing Changes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/ATLASSIAN_MCP_SETUP.md](docs/ATLASSIAN_MCP_SETUP.md)
- [docs/SUPPORTED_AGENTS.md](docs/SUPPORTED_AGENTS.md)
- [docs/WORKFLOW_COMMANDS.md](docs/WORKFLOW_COMMANDS.md)
- [docs/local_skill_development.md](docs/local_skill_development.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [site/src/content/docs/index.mdx](site/src/content/docs/index.mdx)
- [site/src/styles/custom.css](site/src/styles/custom.css)
- [skills/cloud-architect/references/cost.md](skills/cloud-architect/references/cost.md)
- [skills/cloud-architect/references/multi-cloud.md](skills/cloud-architect/references/multi-cloud.md)
- [version.json](version.json)

</details>



This page documents how to test local changes to skills, workflow commands, and reference files during development. It covers the restart requirements, validation workflow, and common testing scenarios.

For initial development environment setup, see [Local Development Setup](#8.1). For the release process after testing is complete, see [Release Process](#8.3).

---

## Testing Workflow

After setting up a symlink from the plugin cache to your working copy (as described in [8.1](#8.1)), you can test changes using a three-step cycle:

```mermaid
graph LR
    A["Edit Files<br/>(SKILL.md, references/*.md)"]
    B["Restart Claude Code<br/>(Exit + New Session)"]
    C["Test Changes<br/>(Invoke Skills/Commands)"]
    
    A --> B
    B --> C
    C --> A
```

**Diagram: Testing Cycle for Local Development**

### Why Restarts Are Required

Claude Code loads plugins at session start. There is no hot-reload mechanism. Changes to skill files, workflow commands, or reference files are not visible until you exit the current session and start a new one.

This constraint applies to all plugin content:
- YAML frontmatter changes
- Skill descriptions and triggers
- Reference file content
- Workflow command definitions

Sources: [docs/local_skill_development.md:78-125]()

### Plugin Loading Architecture

```mermaid
graph TB
    subgraph "Session Start"
        A["Claude Code Launches"]
        B["Read installed_plugins.json"]
        C["Load from Cache Paths"]
        D["Parse SKILL.md Frontmatter"]
        E["Build Skill Index"]
    end
    
    subgraph "Runtime"
        F["User Query"]
        G["Match Triggers"]
        H["Load Skill Core"]
        I["Route to References"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    
    J["Symlink"] -.->|"Points to"| K["Working Copy"]
    C -.->|"Reads via"| J
    
    style J fill:#f9f,stroke:#333,stroke-width:2px
```

**Diagram: Plugin Loading Flow at Session Start**

The cache directory (`~/.claude/plugins/cache/<plugin>/<name>/<version>`) is read once at session start. When symlinked to your working copy, this means Claude Code loads whatever state exists in your working directory at launch time.

Sources: [docs/local_skill_development.md:16-28]()

---

## Running Validation

Before committing changes, run the validation suite to catch issues that would fail in CI:

### Skill Validation

```bash
# Validate all skills
python scripts/validate-skills.py

# Validate specific skill
python scripts/validate-skills.py --skill react-expert

# Validate specific check category
python scripts/validate-skills.py --check yaml
python scripts/validate-skills.py --check references
python scripts/validate-skills.py --check crossrefs
```

The script performs these checks:

| Check Category | Validations | Severity |
|----------------|-------------|----------|
| `yaml` | YAML parsing, required fields, name format, description format | ERROR |
| `yaml` | Metadata fields, triggers, domain, related-skills | ERROR/WARNING |
| `yaml` | Section order, line count (80-100 lines) | WARNING |
| `references` | References directory exists, at least 1 reference file | ERROR/WARNING |
| `references` | No non-standard headers (`Reference for:`, `Load when:`) | ERROR |
| `crossrefs` | Bidirectional related-skills, no orphaned skills | ERROR |
| `workflows` | Workflow definition schema compliance | ERROR |

Sources: [scripts/validate-skills.py:1-20](), [scripts/validate-skills.py:136-197]()

### Validation Exit Codes

```mermaid
graph LR
    A["validate-skills.py"]
    B["Exit 0<br/>(Success)"]
    C["Exit 1<br/>(Errors Found)"]
    
    D["Warnings Only"]
    E["Errors Present"]
    
    A --> D
    A --> E
    D --> B
    E --> C
    
    style B fill:#9f9,stroke:#333
    style C fill:#f99,stroke:#333
```

**Diagram: Validation Exit Codes**

Exit code 0 means validation passed (warnings are allowed). Exit code 1 means errors were found and must be fixed before committing.

Sources: [scripts/validate-skills.py:17-20]()

### Common Validation Errors

**Missing Required Metadata Fields**
```yaml
# ❌ ERROR: Missing metadata.triggers
---
name: my-skill
description: Use when building apps.
metadata:
  role: specialist
  scope: implementation
---

# ✅ CORRECT
---
name: my-skill
description: Use when building apps.
metadata:
  triggers: keyword1, keyword2
  role: specialist
  scope: implementation
  output-format: code
  domain: frontend
  related-skills: react-expert
---
```

**Non-Standard Reference Headers**
```markdown
❌ ERROR in references/testing.md:
# Testing Patterns

> Reference for: React Expert
> Load when: Writing tests

These headers are non-standard and must be removed.
```

The Agent Skills specification does not require any specific headers in reference files. Remove all `Reference for:` and `Load when:` lines.

**Invalid Related-Skills References**
```yaml
# ❌ ERROR: nextjs-guru does not exist
metadata:
  related-skills: react-expert, nextjs-guru

# ✅ CORRECT: All referenced skills must exist
metadata:
  related-skills: react-expert, nextjs-developer
```

Sources: [scripts/validate-skills.py:428-637](), [scripts/validate-skills.py:695-738]()

---

## Testing Skills

### Verifying Skill Activation

After making changes to a skill, test that it activates correctly:

1. **Restart Claude Code** (exit and start new session)
2. **Use a trigger phrase** from the skill's `metadata.triggers` field
3. **Verify activation** by checking if Claude's response references the skill

Example test for `react-expert` skill:

```
User: "I need to implement a React Server Component with Suspense boundaries"

Expected: Claude activates react-expert skill and references Server Components patterns
Verify: Check response mentions RSC patterns, not class components
```

### Testing Reference File Loading

Skills with progressive disclosure load reference files based on routing tables. Test that the correct references load:

```
User: "How do I set up React Query for data fetching?"

Expected: react-expert skill activates and loads references/data-fetching.md
Verify: Response includes React Query patterns, not Zustand state management
```

Reference the routing table in SKILL.md to understand which keywords trigger which reference files:

```markdown
## Reference Guide

| Topic | Reference | Load When |
|-------|-----------|-----------|
| Data Fetching | `references/data-fetching.md` | React Query, SWR, fetch API |
| State Management | `references/state-management.md` | Zustand, Context, Redux |
```

Sources: [CONTRIBUTING.md:42-60](), [CONTRIBUTING.md:182-246]()

### Testing All Examples

Before committing skill changes, verify all code examples:

1. **Compile/lint test** - Ensure code blocks are syntactically valid
2. **Semantic test** - Verify examples follow current best practices
3. **Version test** - Check examples use documented framework versions

For skills with multiple reference files, test examples in each reference independently.

Sources: [CONTRIBUTING.md:278-286]()

---

## Testing Workflow Commands

Workflow commands interact with external systems (Jira, Confluence) via the Atlassian MCP server. Testing these requires:

### Prerequisites

1. **MCP server configured** - See [Atlassian MCP Integration](#3.2)
2. **Environment file present** - `.env.local` with valid credentials
3. **Docker running** - MCP server runs in a container

### Testing Workflow Command Changes

```bash
# 1. Edit command file
vim commands/discovery/create-epic-discovery.md

# 2. Restart Claude Code
# Exit current session and start new one

# 3. Test the command
/project:discovery:create-epic-discovery TEST-123
```

### Command Testing Without MCP

To test command changes without Jira/Confluence access, comment out MCP interactions and use mock data:

```markdown
<!-- In workflow command file -->

## Process

1. Fetch epic from Jira
   <!-- For local testing: Use mock epic data -->
2. Extract questions from requirements
3. Generate discovery document
4. Publish to Confluence
   <!-- For local testing: Skip publish, display output -->
```

This allows testing command logic and output templates without requiring live integrations.

Sources: [docs/WORKFLOW_COMMANDS.md:1-50](), [docs/ATLASSIAN_MCP_SETUP.md:19-48]()

---

## Count Consistency Validation

The repository maintains skill/workflow/reference counts in `version.json`, which must stay synchronized with actual counts:

```json
{
  "version": "0.4.7",
  "skillCount": 66,
  "workflowCount": 9,
  "referenceFileCount": 365
}
```

After adding or removing skills, references, or workflow commands, verify count consistency:

```bash
# Check if counts match actual files
python scripts/validate-skills.py --check counts

# If counts are wrong, update version.json manually, then sync
# (Do not use update-docs.py yet - that's for release time)
```

The validation script compares `version.json` counts against:
- Actual skill directories in `skills/`
- Reference files in `skills/*/references/*.md`
- Workflow command definitions in `commands/`

If counts don't match, you'll see errors like:

```
ERROR: Count mismatch in version.json
Expected: 66 skills, 365 references, 9 workflows
Actual:   67 skills, 366 references, 9 workflows
```

Fix by manually updating `version.json` to match actual counts.

Sources: [scripts/validate-skills.py:1088-1173](), [version.json:1-6]()

---

## Avoiding Auto-Update Conflicts

### The Auto-Update Problem

Claude Code periodically checks for plugin updates. If an auto-update occurs while you have a symlink in place, one of two things can happen:

1. **Symlink is replaced** - Auto-update writes a fresh cache copy, removing your symlink
2. **Working copy is contaminated** - Auto-update writes into the symlinked directory (your working copy)

Both scenarios break your development workflow.

```mermaid
graph TB
    A["Auto-Update Trigger"]
    B["Plugin Cache Path"]
    C["Is Symlink?"]
    D["Remove Symlink<br/>Write Fresh Copy"]
    E["Write Through Symlink<br/>Contaminates Working Copy"]
    
    A --> B
    B --> C
    C -->|"No"| D
    C -->|"Yes"| E
    
    style D fill:#f99,stroke:#333
    style E fill:#f99,stroke:#333
```

**Diagram: Auto-Update Failure Modes with Symlinks**

### Detecting Auto-Update Conflicts

Signs that an auto-update broke your symlink:

1. **Changes don't appear after restart** - You edited files but they don't load
2. **Symlink is gone** - `ls -la` shows a directory instead of a symlink
3. **Unexpected files in working copy** - `.git/` or cache artifacts appear in your working directory

Sources: [docs/local_skill_development.md:105-125]()

### Recovering from Auto-Update

If an auto-update breaks your symlink:

```bash
# 1. Check if symlink still exists
ls -la ~/.claude/plugins/cache/<plugin>/<name>/
# If it shows a directory (not -> /path), symlink is gone

# 2. Remove the auto-updated cache
rm -rf ~/.claude/plugins/cache/<plugin>/<name>/<version>

# 3. Restore backup (if you made one)
mv ~/.claude/plugins/cache/<plugin>/<name>/<version>.bak \
   ~/.claude/plugins/cache/<plugin>/<name>/<version>

# 4. Re-create symlink
ln -s /path/to/your/working/copy \
   ~/.claude/plugins/cache/<plugin>/<name>/<version>

# 5. Restart Claude Code
```

Or use the Makefile helper:

```bash
make dev-link   # Re-creates the symlink
```

Sources: [docs/local_skill_development.md:105-119]()

### Preventing Auto-Updates

To prevent auto-updates during active development, temporarily disable plugin auto-updates:

```bash
# Disable auto-updates (if supported by your Claude Code version)
# Check ~/.claude/config for auto-update settings

# Or: Work offline during development sessions
# Auto-updates typically require network connectivity
```

After testing is complete and you're ready to release, remember to:
1. Remove the symlink: `make dev-unlink`
2. Re-enable auto-updates
3. Follow the [Release Process](#8.3)

Sources: [docs/local_skill_development.md:105-125]()

---

## Testing Checklist

Before committing changes:

**For Skill Changes:**
- [ ] Restart Claude Code after editing
- [ ] Skill activates with documented triggers
- [ ] Related skills cross-references are bidirectional
- [ ] All code examples compile/run
- [ ] Reference files load correctly based on routing table
- [ ] Line count within 80-100 (excluding frontmatter)
- [ ] `python scripts/validate-skills.py --skill <name>` passes

**For Reference File Changes:**
- [ ] No non-standard headers (`Reference for:`, `Load when:`)
- [ ] Markdown syntax is valid
- [ ] Code examples use current framework versions
- [ ] `python scripts/validate-skills.py` passes

**For Workflow Command Changes:**
- [ ] Command invocation syntax tested
- [ ] Checkpoint prompts display correctly
- [ ] MCP integration works (if applicable)
- [ ] Output format matches documentation

**For Multiple Changes:**
- [ ] Counts in `version.json` match actual files
- [ ] All validation passes: `python scripts/validate-skills.py`
- [ ] Symlink still intact (not broken by auto-update)
- [ ] No uncommitted work from auto-update contamination

Sources: [CONTRIBUTING.md:52-92](), [CONTRIBUTING.md:278-287]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/validate.yml](.github/workflows/validate.yml)
- [CLAUDE.md](CLAUDE.md)

</details>



This document provides the complete step-by-step process for releasing a new version of the claude-skills plugin. The release process encompasses manual preparation steps, multiple validation gates, automated deployment via GitHub Actions, and post-release verification.

For information about the automated CI/CD workflows, see [CI/CD Pipeline](#7.4). For details on version management and synchronization, see [Version Management](#7.3).

---

## Release Overview

The release process follows a strict sequence to ensure quality and consistency across all distribution channels. Every release must pass through validation gates before deployment to prevent broken skills or inconsistent metadata from reaching production.

```mermaid
graph TB
    subgraph "Manual Preparation"
        V1["Edit version.json<br/>Update version field"]
        V2["Run update-docs.py<br/>Sync to 7+ files"]
        V3["Update CHANGELOG.md<br/>Add version entry"]
        V4["Update documentation<br/>For new/modified content"]
        V5["Generate social-preview.png<br/>Via puppeteer"]
    end
    
    subgraph "Validation Gates"
        VAL1["validate-skills.py<br/>YAML + references + counts"]
        VAL2["validate-markdown.py<br/>Table syntax + code blocks"]
        VAL3["update-docs.py --check<br/>Verify sync status"]
        GATE{All validations<br/>pass?}
    end
    
    subgraph "Release Trigger"
        TAG["git tag vX.Y.Z<br/>git push origin vX.Y.Z"]
    end
    
    subgraph "Automated Deployment (release.yml)"
        WF1["Checkout repository"]
        WF2["Extract version from tag"]
        WF3["Extract CHANGELOG notes"]
        WF4["Run validate.yml workflow"]
        WF5["Build Astro site<br/>npm ci && npm run build"]
        WF6["Deploy to GitHub Pages"]
        WF7["Create GitHub Release<br/>with changelog"]
    end
    
    subgraph "Verification"
        CHECK1["Verify jeffallan.github.io/<br/>claude-skills/ loads"]
        CHECK2["Verify GitHub Release<br/>created with notes"]
        CHECK3["Test plugin installation<br/>from marketplace"]
    end
    
    V1 --> V2
    V2 --> V3
    V3 --> V4
    V4 --> V5
    V5 --> VAL1
    
    VAL1 --> VAL2
    VAL2 --> VAL3
    VAL3 --> GATE
    
    GATE -->|Yes| TAG
    GATE -->|No| V1
    
    TAG --> WF1
    WF1 --> WF2
    WF2 --> WF3
    WF3 --> WF4
    WF4 --> WF5
    WF5 --> WF6
    WF6 --> WF7
    
    WF7 --> CHECK1
    CHECK1 --> CHECK2
    CHECK2 --> CHECK3
```

**Release Process Flow Diagram**

The process consists of five phases: manual preparation updates version metadata and documentation, validation gates check integrity, release trigger initiates automation, automated deployment builds and publishes artifacts, and verification confirms successful deployment.

Sources: [CLAUDE.md:131-273](), [.github/workflows/release.yml:1-91]()

---

## Step 1: Update Version Metadata

Version information is centrally managed in `version.json`, which serves as the single source of truth for version number and entity counts.

### Edit version.json

Update the `version` field to the new semantic version:

```json
{
  "version": "0.4.3",
  "skillCount": 65,
  "workflowCount": 9,
  "referenceFileCount": 355
}
```

The `skillCount`, `workflowCount`, and `referenceFileCount` fields are automatically computed by `update-docs.py` and should not be manually edited.

Sources: [CLAUDE.md:136-146]()

### Run Synchronization Script

Execute the update script to compute counts and propagate changes to all files:

```bash
python scripts/update-docs.py
```

The script performs the following operations:
- Computes `skillCount` by counting subdirectories in `skills/`
- Computes `referenceFileCount` by counting markdown files in `skills/*/references/`
- Computes `workflowCount` by counting YAML files in `commands/workflow/`
- Updates `version.json` with computed counts
- Synchronizes version and counts to target files

```mermaid
graph TB
    subgraph "Source"
        VJ["version.json<br/>{version, skillCount,<br/>workflowCount,<br/>referenceFileCount}"]
    end
    
    subgraph "File System Scanning"
        SCAN1["Count skills/<br/>subdirectories"]
        SCAN2["Count skills/*/references/<br/>*.md files"]
        SCAN3["Count commands/workflow/<br/>*.yaml files"]
    end
    
    subgraph "Target Files (7+)"
        T1["README.md<br/>Badge, feature list"]
        T2["plugin.json<br/>version field"]
        T3["marketplace.json<br/>version field"]
        T4["QUICKSTART.md<br/>Inline counts"]
        T5["ROADMAP.md<br/>Current version"]
        T6["site/src/content/docs/<br/>index.md"]
        T7["assets/social-preview.html<br/>Dynamic counts"]
    end
    
    VJ --> SCAN1
    VJ --> SCAN2
    VJ --> SCAN3
    
    SCAN1 --> VJ
    SCAN2 --> VJ
    SCAN3 --> VJ
    
    VJ --> T1
    VJ --> T2
    VJ --> T3
    VJ --> T4
    VJ --> T5
    VJ --> T6
    VJ --> T7
```

**Version Synchronization Flow Diagram**

The `update-docs.py` script reads `version.json`, computes counts from the filesystem, updates `version.json`, then propagates all metadata to seven target files across the repository.

### Optional Flags

```bash
# Verify files are in sync (CI mode, exit 1 if out of sync)
python scripts/update-docs.py --check

# Preview changes without writing
python scripts/update-docs.py --dry-run
```

The `--check` flag is used by the CI pipeline to verify that version metadata is synchronized. It exits with code 1 if any file is out of sync with `version.json`.

Sources: [CLAUDE.md:148-166](), [.github/workflows/validate.yml:29-30]()

---

## Step 2: Update CHANGELOG.md

Add a new version entry at the top of `CHANGELOG.md` following [Keep a Changelog](https://keepachangelog.com/) format:

```markdown
## [0.4.3] - 2024-01-15

### Added
- New skill: typescript-expert for advanced TypeScript patterns
- Added reference file for dependency injection patterns

### Changed
- Updated react-expert skill with React 18 concurrent features
- Improved description clarity for 5 skills to avoid Description Trap

### Fixed
- Fixed cross-reference validation in validate-skills.py
- Corrected markdown table syntax in backend-frameworks guide
```

Add a version comparison link at the bottom of the file:

```markdown
[0.4.3]: https://github.com/jeffallan/claude-skills/compare/v0.4.2...v0.4.3
```

The release workflow extracts content between the new version header and the next version header using `awk` to populate GitHub Release notes. Ensure the version number in the header matches the tag exactly (without the `v` prefix).

Sources: [CLAUDE.md:168-188](), [.github/workflows/release.yml:34-51]()

---

## Step 3: Update Documentation

Update relevant documentation files for new or modified content.

### For New Skills

1. Add to `SKILLS_GUIDE.md` in the appropriate category section
2. Add to decision trees if the skill introduces new routing logic
3. Run `python scripts/update-docs.py` to update skill counts

### For New Workflow Commands

1. Add command documentation to `docs/WORKFLOW_COMMANDS.md`
2. Add to the Project Workflow Commands table in `README.md`
3. Run `python scripts/update-docs.py` to update workflow counts

### For Modified Skills or Commands

1. Update any cross-references in `related-skills` frontmatter
2. Update `SKILLS_GUIDE.md` if trigger keywords changed
3. Verify bidirectional cross-references using `validate-skills.py`

Sources: [CLAUDE.md:190-205]()

---

## Step 4: Generate Social Preview

After completing all documentation updates, regenerate the social preview image:

```bash
npm install --no-save puppeteer && node ./assets/capture-screenshot.js
```

This creates `assets/social-preview.png` from `assets/social-preview.html`. The HTML template includes dynamic content injection that reads `version.json` to display current skill and workflow counts.

The social preview image is used by GitHub for repository link previews and should reflect the latest version metadata.

Sources: [CLAUDE.md:206-214]()

---

## Step 5: Run Validation Suite

**Critical:** All validation checks must pass before creating a release tag. The automated release workflow includes a validation gate that will fail the release if any checks fail.

### Validate Skills Integrity

```bash
python scripts/validate-skills.py
```

The script performs comprehensive validation:

| Validation Check | Description |
|-----------------|-------------|
| **YAML Frontmatter** | Parses YAML, verifies required fields (`name`, `description`, `triggers`) |
| **Name Format** | Ensures names use letters, numbers, and hyphens only (no special characters) |
| **Description Format** | Verifies max 1024 characters, starts with "Use when" (Description Trap prevention) |
| **Related Skills Cross-References** | Validates bidirectional links between skills |
| **Reference Files** | Checks that reference directories exist and contain markdown files |
| **Count Consistency** | Verifies skill/reference counts match `version.json` |
| **Metadata Enums** | Validates `domain`, `role`, `scope`, `output-format` values |

```mermaid
graph TB
    subgraph "validate-skills.py Components"
        MAIN["main()<br/>Entry point + CLI args"]
        LOADER["SkillLoader.load_all()<br/>Parse all SKILL.md files"]
        
        CHECK1["YAMLChecker<br/>Frontmatter validation"]
        CHECK2["NameChecker<br/>Format validation"]
        CHECK3["DescriptionChecker<br/>Length + trigger format"]
        CHECK4["CrossRefChecker<br/>Bidirectional links"]
        CHECK5["ReferenceChecker<br/>Directory + file existence"]
        CHECK6["CountChecker<br/>Match version.json"]
        CHECK7["MetadataEnumChecker<br/>Valid enum values"]
    end
    
    subgraph "Data Sources"
        SKILLS["skills/*/SKILL.md<br/>66 files"]
        REFS["skills/*/references/<br/>365 files"]
        VJ["version.json<br/>Expected counts"]
    end
    
    subgraph "Output"
        REPORT["Console report<br/>errors + warnings"]
        EXIT["Exit code:<br/>0=success, 1=failure"]
    end
    
    MAIN --> LOADER
    LOADER --> SKILLS
    
    LOADER --> CHECK1
    LOADER --> CHECK2
    LOADER --> CHECK3
    LOADER --> CHECK4
    LOADER --> CHECK5
    LOADER --> CHECK6
    LOADER --> CHECK7
    
    CHECK4 --> SKILLS
    CHECK5 --> REFS
    CHECK6 --> VJ
    
    CHECK1 --> REPORT
    CHECK2 --> REPORT
    CHECK3 --> REPORT
    CHECK4 --> REPORT
    CHECK5 --> REPORT
    CHECK6 --> REPORT
    CHECK7 --> REPORT
    
    REPORT --> EXIT
```

**Skill Validation Architecture Diagram**

The validation script loads all skills, runs seven independent checkers, aggregates results, and exits with code 1 if any errors are found. Warnings do not cause validation failure.

**Options:**
```bash
# Validate specific checks only
python scripts/validate-skills.py --check yaml
python scripts/validate-skills.py --check references

# Validate single skill
python scripts/validate-skills.py --skill react-expert

# JSON output for CI
python scripts/validate-skills.py --format json
```

**Exit Codes:**
- `0` = Success (warnings are acceptable)
- `1` = Errors found (blocks release)

Sources: [CLAUDE.md:215-241](), [.github/workflows/validate.yml:23-24]()

### Validate Markdown Syntax

```bash
python scripts/validate-markdown.py
```

The script checks for common markdown parsing issues:

| Validation Check | Description |
|-----------------|-------------|
| **HTML Comments in Tables** | Comments between table rows break markdown parsing |
| **Unclosed Code Blocks** | Ensures all ` ``` ` fences are properly closed |
| **Missing Table Separators** | Tables require `\|---\|` separator row after header |
| **Column Count Consistency** | All table rows must have the same number of columns |

**Options:**
```bash
# CI mode (exit code only, minimal output)
python scripts/validate-markdown.py --check

# Validate single file
python scripts/validate-markdown.py --path docs/WORKFLOW_COMMANDS.md

# JSON output for CI
python scripts/validate-markdown.py --format json
```

**Exit Codes:**
- `0` = No issues found
- `1` = Issues found (blocks release)

Sources: [CLAUDE.md:242-263](), [.github/workflows/validate.yml:26-27]()

### Verify Documentation Synchronization

```bash
python scripts/update-docs.py --check
```

This verifies that all target files are synchronized with `version.json`. If any file contains outdated version or count information, the script exits with code 1 and lists the out-of-sync files.

**Common failures:**
- Forgot to run `update-docs.py` after editing `version.json`
- Manually edited a target file (e.g., `README.md`) after running `update-docs.py`
- Merge conflict left inconsistent versions

Sources: [.github/workflows/validate.yml:29-30]()

---

## Step 6: Final Manual Verification

After validation passes, perform a final manual check:

```bash
# Check for old version references (except historical changelog)
grep -r "0.4.2" --include="*.md" --include="*.json" --include="*.html" | grep -v CHANGELOG
```

This catches any hardcoded version references that the automated sync missed.

Sources: [CLAUDE.md:265-273]()

---

## Step 7: Create Release Tag

Once all validation passes and manual verification is complete, create and push the release tag:

```bash
git add .
git commit -m "Release v0.4.3"
git tag v0.4.3
git push origin main
git push origin v0.4.3
```

**Tag Format:** Tags must start with lowercase `v` followed by the semantic version (e.g., `v0.4.3`). The release workflow is triggered by tags matching the pattern `v*`.

Sources: [.github/workflows/release.yml:3-6]()

---

## Step 8: Automated Release Workflow

Pushing the tag triggers `.github/workflows/release.yml`, which executes the following steps:

```mermaid
graph TB
    subgraph "Trigger"
        TAG["git push origin vX.Y.Z<br/>Pattern: v*"]
    end
    
    subgraph "Job: validate (Reusable)"
        VAL_JOB["Uses: ./.github/workflows/<br/>validate.yml"]
        VAL_SKILLS["validate-skills.py"]
        VAL_MD["validate-markdown.py --check"]
        VAL_DOCS["update-docs.py --check"]
    end
    
    subgraph "Job: release (Depends on validate)"
        CHECKOUT["actions/checkout@v6"]
        EXTRACT_VER["Extract VERSION from tag<br/>${GITHUB_REF#refs/tags/v}"]
        EXTRACT_LOG["Extract CHANGELOG notes<br/>awk parse CHANGELOG.md"]
        SETUP_NODE["actions/setup-node@v6<br/>Node.js 20 + npm cache"]
        BUILD["cd site<br/>npm ci<br/>npm run build"]
        SETUP_PAGES["actions/configure-pages@v5"]
        UPLOAD["actions/upload-pages-artifact@v4<br/>path: site/dist"]
        DEPLOY["actions/deploy-pages@v4"]
        RELEASE["softprops/action-gh-release@v2<br/>Create release with notes"]
    end
    
    subgraph "Outputs"
        GH_PAGES["jeffallan.github.io/<br/>claude-skills/"]
        GH_RELEASE["GitHub Release Page<br/>with changelog"]
    end
    
    TAG --> VAL_JOB
    VAL_JOB --> VAL_SKILLS
    VAL_JOB --> VAL_MD
    VAL_JOB --> VAL_DOCS
    
    VAL_DOCS --> CHECKOUT
    CHECKOUT --> EXTRACT_VER
    EXTRACT_VER --> EXTRACT_LOG
    EXTRACT_LOG --> SETUP_NODE
    SETUP_NODE --> BUILD
    BUILD --> SETUP_PAGES
    SETUP_PAGES --> UPLOAD
    UPLOAD --> DEPLOY
    DEPLOY --> RELEASE
    
    DEPLOY --> GH_PAGES
    RELEASE --> GH_RELEASE
```

**Automated Release Workflow Diagram**

The release workflow consists of two jobs: `validate` (reusable workflow) runs all validation checks, and `release` (depends on validate passing) builds the documentation site, deploys to GitHub Pages, and creates the GitHub Release.

### Workflow Jobs

**Job 1: validate**
- Uses reusable workflow: [.github/workflows/validate.yml:1-31]()
- Runs in parallel: skill validation, markdown validation, docs sync check
- Blocks release job if any validation fails

**Job 2: release**
- Depends on: `validate` job success
- Permissions: `contents: write`, `pages: write`, `id-token: write`
- Environment: `github-pages`

### Key Steps

**Version Extraction** [.github/workflows/release.yml:30-32]()
```yaml
- name: Extract version from tag
  id: version
  run: echo "VERSION=${GITHUB_REF#refs/tags/v}" >> $GITHUB_OUTPUT
```

Strips the `v` prefix from the tag (e.g., `v0.4.3` → `0.4.3`) and stores in `steps.version.outputs.VERSION`.

**Changelog Extraction** [.github/workflows/release.yml:34-51]()
```yaml
- name: Extract release notes from CHANGELOG
  id: changelog
  run: |
    VERSION="${{ steps.version.outputs.VERSION }}"
    NOTES=$(awk -v ver="$VERSION" '
      /^## \[/ {
        if (found) exit
        if ($0 ~ "\\[" ver "\\]") found=1
        next
      }
      found { print }
    ' CHANGELOG.md)
```

Uses `awk` to extract content between the current version header and the next version header. The extracted notes are stored in `steps.changelog.outputs.NOTES` using multi-line output format.

**Site Build** [.github/workflows/release.yml:60-64]()
```bash
cd site
npm ci
npm run build
```

The build process:
1. Runs `sync-content.mjs` to transform repository markdown into Starlight format
2. Builds static HTML with Astro
3. Outputs to `site/dist/`

**GitHub Pages Deployment** [.github/workflows/release.yml:66-76]()
```yaml
- name: Setup Pages
  uses: actions/configure-pages@v5

- name: Upload Pages artifact
  uses: actions/upload-pages-artifact@v4
  with:
    path: site/dist

- name: Deploy to GitHub Pages
  id: deployment
  uses: actions/deploy-pages@v4
```

**GitHub Release Creation** [.github/workflows/release.yml:78-90]()
```yaml
- name: Create GitHub Release
  if: startsWith(github.ref, 'refs/tags/v')
  uses: softprops/action-gh-release@v2
  with:
    name: v${{ steps.version.outputs.VERSION }}
    body: |
      ${{ steps.changelog.outputs.NOTES }}

      ---

      **Documentation:** https://jeffallan.github.io/claude-skills/
    draft: false
    prerelease: false
```

Creates a GitHub Release with:
- Release name: `v0.4.3`
- Body: Extracted changelog notes + documentation link
- Status: Published (not draft or prerelease)

Sources: [.github/workflows/release.yml:1-91]()

---

## Step 9: Post-Release Verification

After the workflow completes, verify successful deployment:

### Verify Documentation Site

Navigate to https://jeffallan.github.io/claude-skills/ and confirm:
- Site loads without errors
- Version number in header matches release
- New/modified content appears correctly
- `llms.txt` and `llms-full.txt` are accessible

### Verify GitHub Release

Check https://github.com/Jeffallan/claude-skills/releases and confirm:
- Release appears with correct version
- Changelog content is properly formatted
- Documentation link is present
- Tag points to correct commit

### Test Plugin Installation

Test installation from the marketplace:
```bash
# Via Claude Code or compatible agent
> install jeffallan/claude-skills
```

Verify that the agent fetches the latest version and loads skills correctly.

Sources: [.github/workflows/release.yml:24]()

---

## Troubleshooting

### Validation Failures

**Issue:** `validate-skills.py` reports errors
- Review the error output for specific skill names and validation checks
- Common issues: Description Trap violations, broken cross-references, missing reference files
- Fix errors and re-run validation

**Issue:** `validate-markdown.py` reports errors
- Check table syntax: column count, separators, no HTML comments between rows
- Verify all code blocks are closed
- Fix and re-run validation

**Issue:** `update-docs.py --check` reports out-of-sync files
- Run `python scripts/update-docs.py` to re-sync
- If issue persists, manually inspect the reported files for hardcoded values

### Release Workflow Failures

**Issue:** Workflow fails at validation step
- Check workflow logs in GitHub Actions
- Validation must pass locally before pushing tag
- If validation passes locally but fails in CI, check for uncommitted changes

**Issue:** Build step fails
- Check Node.js version compatibility (requires 20.x)
- Verify `site/package-lock.json` is committed
- Check for syntax errors in `sync-content.mjs`

**Issue:** Deployment fails
- Verify GitHub Pages is enabled in repository settings
- Check workflow permissions: `pages: write`, `id-token: write`
- Ensure no other deployment is in progress

### Version Mismatch

**Issue:** Old version appears after release
- Check browser cache (hard refresh)
- Verify `version.json` was updated before tagging
- Check that `update-docs.py` ran successfully
- Grep repository for hardcoded old version strings

Sources: [.github/workflows/release.yml:1-91](), [CLAUDE.md:215-273]()

---

## Release Checklist Summary

| Step | Action | Validation |
|------|--------|-----------|
| 1 | Edit `version.json` → run `update-docs.py` | No errors in output |
| 2 | Update `CHANGELOG.md` with version entry | Format matches Keep a Changelog |
| 3 | Update documentation for new/modified content | Cross-references updated |
| 4 | Generate `social-preview.png` | Image created successfully |
| 5a | Run `validate-skills.py` | Exit code 0 |
| 5b | Run `validate-markdown.py --check` | Exit code 0 |
| 5c | Run `update-docs.py --check` | Exit code 0 |
| 6 | Grep for old version references | No matches (except CHANGELOG) |
| 7 | Create tag `vX.Y.Z` and push | Tag created |
| 8 | Monitor GitHub Actions workflow | All jobs pass |
| 9a | Verify documentation site loads | Site accessible with new version |
| 9b | Verify GitHub Release created | Release visible with notes |
| 9c | Test plugin installation | Installs successfully |

A release is complete when all checklist items pass verification.

Sources: [CLAUDE.md:131-273](), [.github/workflows/release.yml:1-91]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



This document provides a deep dive into the architectural patterns and design principles underlying the claude-skills repository. It explains how the two-tier progressive disclosure system achieves 50% token reduction, how cross-reference validation maintains skill graph consistency, and how backend adapters enable pluggable integration systems.

For information about the specific skill structure and frontmatter requirements, see [Skill Architecture](#2.1). For workflow command implementation details, see [Workflow Commands](#3). For quality assurance processes, see [Quality Assurance](#7).

---

## Design Principles

The repository architecture is governed by three core principles:

### Token Efficiency Through Lazy Loading

Skills use a two-tier architecture where lightweight routing cores (80-100 lines) defer loading of deep reference files (100-600 lines each) until keywords match. This achieves 50% token reduction compared to monolithic skill files.

**Implementation:** Each `SKILL.md` contains a routing table mapping keywords to reference file paths. Reference files are loaded on-demand by Claude when the routing table indicates relevance.

### Single Source of Truth with Validated Propagation

Version metadata, skill counts, and reference counts exist in one canonical location ([version.json:1-6]()) and propagate to 7+ distribution/documentation files through automated synchronization with integrity checks.

**Implementation:** The [scripts/update-docs.py]() script uses HTML comment markers (`<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->`) to perform surgical replacements while [scripts/validate-skills.py]() verifies count consistency across all files.

### Backend-Agnostic Workflow Abstraction

Workflow commands define operations (create epic, update ticket) independent of implementation (Jira, GitHub Issues, local files). The actual backend is pluggable via MCP servers.

**Implementation:** Workflow commands in [commands/]() directories call generic operations. The Atlassian MCP server translates these to Jira/Confluence API calls. Future backends can implement the same interface.

**Sources:** [CLAUDE.md:91-107](), [README.md:39-69](), [CHANGELOG.md:8-19]()

---

## System Architecture Overview

The following diagram shows how the major architectural components interact, using concrete code entities from the codebase:

**Diagram: Core Architectural Components**

```mermaid
graph TB
    subgraph "Skills Layer"
        SKILLMD["SKILL.md files<br/>(66 skills)"]
        REFS["references/*.md<br/>(365 files)"]
        ROUTING["Routing Tables<br/>(keyword → reference)"]
    end
    
    subgraph "Validation Layer"
        VALIDATESKILLS["validate-skills.py"]
        CROSSREF["CrossRefChecker"]
        METAENUM["MetadataEnumChecker"]
        VALIDATEMD["validate-markdown.py"]
    end
    
    subgraph "Version Management"
        VERSIONJSON["version.json"]
        UPDATEDOCS["update-docs.py"]
        MARKERS["HTML Comment Markers<br/><!-- SKILL_COUNT -->"]
    end
    
    subgraph "Distribution Layer"
        PLUGINJSON["plugin.json"]
        MARKETJSON["marketplace.json"]
        README["README.md"]
    end
    
    subgraph "Documentation Pipeline"
        SYNCCONTENT["sync-content.mjs"]
        MANIFEST["pageManifest array"]
        LLMSTXT["llms.txt / llms-full.txt"]
        MDMIRRORS["*.html.md mirrors"]
    end
    
    SKILLMD --> ROUTING
    ROUTING --> REFS
    
    SKILLMD --> VALIDATESKILLS
    REFS --> VALIDATESKILLS
    VALIDATESKILLS --> CROSSREF
    VALIDATESKILLS --> METAENUM
    
    SKILLMD --> VALIDATEMD
    REFS --> VALIDATEMD
    
    VERSIONJSON --> UPDATEDOCS
    UPDATEDOCS --> MARKERS
    MARKERS --> PLUGINJSON
    MARKERS --> MARKETJSON
    MARKERS --> README
    
    SKILLMD --> SYNCCONTENT
    REFS --> SYNCCONTENT
    SYNCCONTENT --> MANIFEST
    MANIFEST --> LLMSTXT
    MANIFEST --> MDMIRRORS
    
    VALIDATESKILLS -.validates.-> VERSIONJSON
    UPDATEDOCS -.reads.-> SKILLMD
    UPDATEDOCS -.reads.-> REFS
```

**Sources:** [scripts/validate-skills.py:1-500](), [scripts/update-docs.py:1-200](), [site/sync-content.mjs:1-300]()

---

## Progressive Disclosure Architecture

The progressive disclosure pattern separates skill content into two tiers, loading expensive reference content only when contextually relevant. This is the primary mechanism achieving 50% token reduction.

### Two-Tier Structure

**Tier 1: Lean Core (SKILL.md)**
- 80-100 lines per skill
- YAML frontmatter with metadata
- Role definition and trigger conditions
- 5-step core workflow
- Routing table mapping keywords to references

**Tier 2: Deep References (references/*.md)**
- 100-600 lines per file
- Complete code examples with types
- Edge cases and anti-patterns
- Loaded selectively based on routing

**Implementation Details:**

The routing table in each `SKILL.md` uses a simple keyword-to-file mapping:

```markdown
## Reference Files

Load based on user's context:
- **Authentication & Security** → `references/authentication.md`
- **Testing Strategies** → `references/testing.md`
- **Deployment & Config** → `references/deployment.md`
```

When Claude encounters keywords like "authentication" or "JWT" in a user request, it loads the corresponding reference file. Without these keywords, the reference remains unloaded.

**Sources:** [CLAUDE.md:91-107](), [CHANGELOG.md:298-310]()

### Token Optimization Measurement

The [CHANGELOG.md:306]() documents the v0.1.0 release achieving "50% token reduction on initial skill load" through this architecture. This is measured by comparing:

- **Before (monolithic):** Average skill size of 160-200 lines
- **After (two-tier):** Average SKILL.md of 80-100 lines + selective reference loading

For a typical request activating 2-3 skills without loading references, token usage drops from ~600 lines (3 × 200) to ~300 lines (3 × 100), achieving the 50% reduction.

**Diagram: Progressive Disclosure Loading Flow**

```mermaid
sequenceDiagram
    participant User
    participant Claude
    participant SKILLMD as "SKILL.md (80 lines)"
    participant Routing as "Routing Table"
    participant Refs as "references/*.md (300 lines)"
    
    User->>Claude: "Implement JWT auth in NestJS"
    Claude->>SKILLMD: Load nestjs-expert/SKILL.md
    Note over SKILLMD: 80 lines loaded
    Claude->>Routing: Check for keywords: JWT, auth
    Routing->>Claude: Match found: authentication.md
    Claude->>Refs: Load references/authentication.md
    Note over Refs: Additional 250 lines loaded
    Note over Claude: Total: 330 lines<br/>(vs 450 monolithic)
```

**Sources:** [CLAUDE.md:93-107](), [CHANGELOG.md:298-310](), [README.md:46-59]()

### Description Trap Prevention

A critical design constraint enforces "trigger-only" descriptions in skill frontmatter. The [CLAUDE.md:11-31]() documents the "Description Trap" where process-heavy descriptions cause agents to follow the brief description instead of reading full skill content.

**Validation Implementation:**

The [scripts/validate-skills.py]() includes a `DescriptionTrapChecker` that warns when descriptions contain process keywords:

```python
# Simplified from validate-skills.py
process_keywords = ['first', 'then', 'next', 'step', 'analyze', 'implement']
if any(keyword in description.lower() for keyword in process_keywords):
    warnings.append("Description contains process steps (Description Trap)")
```

**Correct Format:**
```yaml
description: Use when encountering bugs, errors, or unexpected behavior requiring investigation.
```

**Incorrect Format:**
```yaml
description: Use for debugging. First investigate root cause, then analyze patterns, test hypotheses, and implement fixes.
```

**Sources:** [CLAUDE.md:11-31](), [scripts/validate-skills.py:150-200]()

---

## Cross-Reference System

The cross-reference system maintains a bidirectional graph of skill relationships through the `related-skills` frontmatter field. The [CrossRefChecker]() class validates graph consistency.

### Graph Structure

Skills reference related skills in their YAML frontmatter:

```yaml
metadata:
  related-skills: fullstack-guardian, test-master, devops-engineer
```

This creates a directed edge in the skill relationship graph. The `CrossRefChecker` validates that references are bidirectional: if skill A references B, then B should reference A.

**Diagram: Cross-Reference Validation Architecture**

```mermaid
graph TB
    subgraph "CrossRefChecker Class"
        BUILD["_build_graph()<br/>Extract related-skills from frontmatter"]
        VALIDATE["_validate_bidirectional()<br/>Check A→B implies B→A"]
        ORPHAN["_find_orphans()<br/>Detect isolated skills"]
    end
    
    subgraph "Graph Data Structures"
        ADJLIST["adjacency_list<br/>Dict[str, Set[str]]"]
        SKILLSET["all_skills<br/>Set[str]"]
    end
    
    subgraph "Frontmatter Parsing"
        EXTRACT["BaseChecker._extract_frontmatter()<br/>Reusable YAML parser"]
        FRONTMATTER["FrontmatterResult<br/>dataclass(yaml_obj, content)"]
    end
    
    BUILD --> EXTRACT
    EXTRACT --> FRONTMATTER
    FRONTMATTER --> ADJLIST
    FRONTMATTER --> SKILLSET
    
    VALIDATE --> ADJLIST
    ORPHAN --> ADJLIST
    ORPHAN --> SKILLSET
    
    BUILD --> VALIDATE
    BUILD --> ORPHAN
```

**Sources:** [scripts/validate-skills.py:300-400](), [CHANGELOG.md:27-31]()

### Bidirectional Validation

The [scripts/validate-skills.py:350-380]() implements bidirectional validation:

```python
def _validate_bidirectional(self):
    """Check if A references B but B doesn't reference A"""
    warnings = []
    for skill_a, related in self.adjacency_list.items():
        for skill_b in related:
            if skill_a not in self.adjacency_list.get(skill_b, set()):
                warnings.append(f"'{skill_a}' references '{skill_b}' but not vice versa")
    return warnings
```

This validation runs during:
1. Local development: `python scripts/validate-skills.py`
2. CI pipeline: [.github/workflows/validate.yml]() calls validation on every PR
3. Release process: [CLAUDE.md:216-241]() requires validation before tagging

**Sources:** [scripts/validate-skills.py:350-380](), [CHANGELOG.md:27-31]()

### Orphan Detection

The [scripts/validate-skills.py:400-420]() detects orphaned skills with no incoming or outgoing references:

```python
def _find_orphans(self):
    """Identify skills with no connections"""
    connected = set()
    for skill, related in self.adjacency_list.items():
        if related:
            connected.add(skill)
            connected.update(related)
    
    orphans = self.all_skills - connected
    return list(orphans)
```

Orphaned skills may indicate:
- Missing `related-skills` metadata
- Skills that genuinely don't relate to others (rare)
- Typos in skill names

**Warning Severity:**

Cross-reference issues are `WARNING` severity [CHANGELOG.md:31](), not errors. This allows flexibility while maintaining awareness of graph inconsistencies.

**Sources:** [scripts/validate-skills.py:400-420](), [CHANGELOG.md:27-32]()

---

## Backend Adapter Pattern

The backend adapter pattern (planned for [v0.5.0](#10.1)) separates workflow command logic from specific ticketing/documentation systems. This enables the same workflow commands to work with Jira, GitHub Issues, local files, or other backends.

### Current Architecture (v0.4.x)

The current implementation tightly couples workflow commands to the Atlassian MCP server:

```
/create-epic-plan → Atlassian MCP → Jira REST API
```

Workflow commands in [commands/project/]() directories call MCP tools directly. The Atlassian MCP server [docs/ATLASSIAN_MCP_SETUP.md]() requires Docker configuration and Jira credentials.

### Target Architecture (v0.5.0+)

The planned architecture introduces an adapter layer:

**Diagram: Backend Adapter Architecture**

```mermaid
graph TB
    subgraph "Workflow Commands"
        CREATEEPIC["/create-epic-plan"]
        EXECUTETICKET["/execute-ticket"]
        COMPLETEEPIC["/complete-epic"]
    end
    
    subgraph "Backend Adapter Interface"
        READTICKET["read_ticket(key)"]
        UPDATETICKET["update_ticket(key, fields)"]
        CREATETICKET["create_ticket(project, summary)"]
        PUBLISHDOC["publish_document(space, title, content)"]
    end
    
    subgraph "Concrete Adapters"
        ATLASSIAN["AtlassianAdapter<br/>Jira + Confluence"]
        GITHUB["GitHubAdapter<br/>Issues + Discussions"]
        LOCAL["LocalAdapter<br/>YAML + Markdown"]
    end
    
    CREATEEPIC --> READTICKET
    CREATEEPIC --> CREATETICKET
    EXECUTETICKET --> UPDATETICKET
    COMPLETEEPIC --> PUBLISHDOC
    
    READTICKET -.implements.-> ATLASSIAN
    READTICKET -.implements.-> GITHUB
    READTICKET -.implements.-> LOCAL
    
    UPDATETICKET -.implements.-> ATLASSIAN
    UPDATETICKET -.implements.-> GITHUB
    UPDATETICKET -.implements.-> LOCAL
    
    CREATETICKET -.implements.-> ATLASSIAN
    CREATETICKET -.implements.-> GITHUB
    CREATETICKET -.implements.-> LOCAL
    
    PUBLISHDOC -.implements.-> ATLASSIAN
    PUBLISHDOC -.implements.-> GITHUB
    PUBLISHDOC -.implements.-> LOCAL
```

**Sources:** [ROADMAP.md:20-60](), [CHANGELOG.md:8-19]()

### Adapter Interface Design

The backend adapter interface defines operations independent of implementation:

| Operation | Parameters | Returns | Purpose |
|-----------|-----------|---------|---------|
| `read_ticket()` | `key: str` | `Ticket` | Fetch ticket details |
| `update_ticket()` | `key: str, fields: Dict` | `bool` | Update ticket fields |
| `create_ticket()` | `project: str, summary: str, description: str` | `str` | Create new ticket, return key |
| `transition_ticket()` | `key: str, status: str` | `bool` | Change ticket status |
| `publish_document()` | `space: str, title: str, content: str` | `str` | Publish documentation, return URL |
| `read_document()` | `space: str, title: str` | `str` | Fetch document content |

### Configuration Discovery

Backend adapters are discovered through configuration files:

**Current (v0.4.x):** MCP server configuration in [.mcp.json]()
```json
{
  "mcpServers": {
    "mcp-atlassian": {
      "command": "docker",
      "args": ["run", "--rm", "-i", "--env-file", ".env.local", "ghcr.io/sooperset/mcp-atlassian:latest"]
    }
  }
}
```

**Planned (v0.5.0+):** Backend configuration in `.claude/config.json`
```json
{
  "workflows": {
    "backend": "atlassian",
    "atlassian": {
      "adapter": "mcp-atlassian",
      "jiraUrl": "https://company.atlassian.net"
    }
  }
}
```

**Sources:** [docs/ATLASSIAN_MCP_SETUP.md:20-40](), [ROADMAP.md:40-60]()

### Benefits

The backend adapter pattern provides:

1. **Local-First Development:** Use local YAML files for workflow testing without external dependencies
2. **Multi-Backend Support:** Switch between Jira, GitHub, Linear, etc. without changing workflow commands
3. **Vendor Independence:** Avoid lock-in to specific project management platforms
4. **Testing Simplification:** Mock adapters for unit testing workflow logic

**Sources:** [ROADMAP.md:20-80]()

---

## Validation Architecture

The validation system uses multiple specialized checker classes to maintain repository integrity. The [scripts/validate-skills.py]() implements a checker-based architecture with 70+ validation rules.

### Checker Class Hierarchy

**Diagram: Validation Checker Architecture**

```mermaid
classDiagram
    class BaseChecker {
        +skills_dir: Path
        +_extract_frontmatter(path) FrontmatterResult
        +check() ValidationResult
    }
    
    class FrontmatterResult {
        +yaml_obj: Dict
        +content: str
    }
    
    class YamlFrontmatterChecker {
        +_validate_required_fields()
        +_validate_name_format()
        +_validate_description()
    }
    
    class MetadataEnumChecker {
        +field_name: str
        +allowed_values: Set[str]
        +_validate_enum_field()
    }
    
    class ScopeChecker {
        +allowed_values: implementation, review, design...
    }
    
    class OutputFormatChecker {
        +allowed_values: code, document, report...
    }
    
    class ReferenceFileChecker {
        +_validate_references_exist()
        +_validate_reference_headers()
    }
    
    class CrossRefChecker {
        +adjacency_list: Dict[str, Set[str]]
        +_build_graph()
        +_validate_bidirectional()
        +_find_orphans()
    }
    
    class CountConsistencyChecker {
        +version_json: Path
        +_count_skills()
        +_count_references()
        +_compare_with_version()
    }
    
    BaseChecker <|-- YamlFrontmatterChecker
    BaseChecker <|-- MetadataEnumChecker
    BaseChecker <|-- ReferenceFileChecker
    BaseChecker <|-- CrossRefChecker
    BaseChecker <|-- CountConsistencyChecker
    
    MetadataEnumChecker <|-- ScopeChecker
    MetadataEnumChecker <|-- OutputFormatChecker
    
    BaseChecker ..> FrontmatterResult
```

**Sources:** [scripts/validate-skills.py:50-150](), [CHANGELOG.md:33-36]()

### Checker Responsibilities

| Checker Class | Validates | Exit on Error |
|--------------|-----------|---------------|
| `YamlFrontmatterChecker` | YAML syntax, required fields, name format, description | Yes |
| `ScopeChecker` | `scope` field against allowed enum values | Yes |
| `OutputFormatChecker` | `output-format` field against allowed enum values | Yes |
| `ReferenceFileChecker` | Reference directory exists, files present, no legacy headers | Yes |
| `CrossRefChecker` | Bidirectional related-skills, orphan detection | No (warnings) |
| `CountConsistencyChecker` | Skill/reference counts match `version.json` | Yes |

### Validation Execution Flow

The [scripts/validate-skills.py:600-700]() implements a main loop that instantiates checkers and aggregates results:

```python
def main():
    checkers = [
        YamlFrontmatterChecker(skills_dir),
        ScopeChecker(skills_dir),
        OutputFormatChecker(skills_dir),
        ReferenceFileChecker(skills_dir),
        CrossRefChecker(skills_dir),
        CountConsistencyChecker(skills_dir, version_json)
    ]
    
    all_errors = []
    all_warnings = []
    
    for checker in checkers:
        result = checker.check()
        all_errors.extend(result.errors)
        all_warnings.extend(result.warnings)
    
    # Print results
    if all_errors:
        sys.exit(1)  # Fail CI
    else:
        sys.exit(0)  # Pass (warnings OK)
```

### CI Integration

The [.github/workflows/validate.yml]() defines a reusable workflow that runs validation:

```yaml
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v6
      - uses: actions/setup-python@v6
      - run: python scripts/validate-skills.py --format json
      - run: python scripts/validate-markdown.py --check
```

This reusable workflow is called by:
- [.github/workflows/ci.yml]() on every PR and push to main
- [.github/workflows/release.yml]() before deploying releases

**Sources:** [.github/workflows/validate.yml:1-30](), [CHANGELOG.md:133-135]()

---

## Version Management System

Version management uses [version.json:1-6]() as the single source of truth for version numbers and counts, which propagate to 7+ files through [scripts/update-docs.py]().

### Central Truth: version.json

```json
{
  "version": "0.4.7",
  "skillCount": 66,
  "workflowCount": 9,
  "referenceFileCount": 365
}
```

This file defines:
- Semantic version string
- Computed counts (skills, workflows, references)

The [scripts/update-docs.py:50-100]() reads this file and computes current counts from the filesystem:

```python
def count_skills(skills_dir: Path) -> int:
    """Count SKILL.md files in skills/*/"""
    return len(list(skills_dir.glob("*/SKILL.md")))

def count_references(skills_dir: Path) -> int:
    """Count reference files in skills/*/references/"""
    return len(list(skills_dir.glob("*/references/*.md")))

def count_workflows(commands_dir: Path) -> int:
    """Count workflow COMMAND.md files"""
    return len(list(commands_dir.glob("project/*/COMMAND.md")))
```

### HTML Comment Markers

Target files contain HTML comment markers for surgical replacement [CLAUDE.md:137-165]():

```html
<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->
<!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT -->
<!-- REFERENCE_COUNT -->365<!-- /REFERENCE_COUNT -->
```

The [scripts/update-docs.py:150-200]() uses regex to replace content between markers:

```python
pattern = re.compile(r'<!-- (\w+) -->.*?<!-- /\1 -->', re.DOTALL)
replacement = f'<!-- {marker} -->{value}<!-- /{marker} -->'
content = pattern.sub(replacement, content)
```

### Target Files

The following files receive synchronized updates:

| File | Markers | Purpose |
|------|---------|---------|
| [README.md:2-14]() | `SKILL_COUNT`, `WORKFLOW_COUNT`, `REFERENCE_COUNT` | Header stats, footer |
| [plugin.json:2-5]() | `version`, `SKILL_COUNT`, `WORKFLOW_COUNT` | Plugin definition |
| [marketplace.json:2-5]() | `version`, `SKILL_COUNT`, `WORKFLOW_COUNT` | Marketplace listing |
| [QUICKSTART.md]() | `SKILL_COUNT` | Quick start guide |
| [ROADMAP.md]() | Version in "Last updated" line | Roadmap page |
| [assets/social-preview.html]() | `SKILL_COUNT`, `WORKFLOW_COUNT`, `REFERENCE_COUNT` | Social media preview |

### Validation Mode

The [scripts/update-docs.py]() supports `--check` mode for CI validation [CLAUDE.md:162-165]():

```bash
python scripts/update-docs.py --check  # Exit 1 if files out of sync
```

This verifies files match `version.json` without writing changes. Used in [.github/workflows/validate.yml]() to catch unsynchronized files in PRs.

**Diagram: Version Synchronization Flow**

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant VJ as version.json
    participant Script as update-docs.py
    participant Files as Target Files (7)
    participant Val as validate-skills.py
    
    Dev->>VJ: Edit version: "0.4.8"
    Dev->>Script: python scripts/update-docs.py
    Script->>VJ: Read version + counts
    Script->>Files: Count skills/references/workflows
    Script->>VJ: Update computed counts
    Script->>Files: Replace HTML markers
    Files->>Files: README.md, plugin.json, etc.
    Dev->>Val: python scripts/validate-skills.py
    Val->>VJ: Read expected counts
    Val->>Files: Count actual skills/references
    Val->>Val: Compare expected vs actual
    Val-->>Dev: Exit 0 (success)
```

**Sources:** [scripts/update-docs.py:1-200](), [version.json:1-6](), [CLAUDE.md:137-167]()

---

## Documentation Pipeline Architecture

The documentation site uses a multi-stage transformation pipeline implemented in [site/sync-content.mjs]() to convert repository markdown into Starlight-compatible format while generating agent-consumable outputs.

### Pipeline Stages

**Stage 1: Link Map Building**

The [site/sync-content.mjs:50-150]() `buildLinkMap()` function creates a registry of path variants:

```javascript
const linkMap = new Map([
  ['SKILLS_GUIDE.md', 'skills-guide/'],
  ['docs/WORKFLOW_COMMANDS.md', 'workflows/'],
  ['skills/react-expert/SKILL.md', 'skills/react-expert/']
]);
```

This map enables link rewriting from GitHub-style paths to Starlight URLs.

**Stage 2: Content Synchronization**

Multiple sync functions copy and transform content:

| Function | Source | Target | Transformations |
|----------|--------|--------|-----------------|
| `syncCoreDocs()` | `README.md` | `site/src/content/docs/index.md` | Link rewriting, frontmatter injection |
| `syncGuideDocs()` | `docs/*.md` | `site/src/content/docs/guides/` | Link rewriting, image paths |
| `syncWorkflowDocs()` | `commands/project/*/` | `site/src/content/docs/workflows/` | YAML + markdown extraction |
| `syncSkillPages()` | `skills/*/SKILL.md` | `site/src/content/docs/skills/{domain}/` | Domain grouping, frontmatter |

**Stage 3: Manifest Generation**

The [site/sync-content.mjs:400-500]() builds a `pageManifest` array containing metadata for all pages:

```javascript
const pageManifest = [
  {
    title: "React Expert",
    path: "skills/react-expert/",
    category: "Skills - Frontend",
    source: "skills/react-expert/SKILL.md"
  },
  // ... 100+ pages
];
```

This manifest drives generation of `llms.txt` and markdown mirrors.

**Diagram: Documentation Pipeline Data Flow**

```mermaid
graph LR
    subgraph "Repository Sources"
        README["README.md"]
        GUIDES["docs/*.md"]
        SKILLS["skills/*/SKILL.md"]
        WORKFLOWS["commands/project/*/"]
    end
    
    subgraph "sync-content.mjs"
        BUILDLINKS["buildLinkMap()"]
        SYNCCORE["syncCoreDocs()"]
        SYNCGUIDE["syncGuideDocs()"]
        SYNCSKILLS["syncSkillPages()"]
        SYNCWF["syncWorkflowDocs()"]
        MANIFEST["buildPageManifest()"]
    end
    
    subgraph "Starlight Site"
        CONTENT["src/content/docs/**/*.md"]
        BUILD["npm run build"]
        DIST["dist/"]
    end
    
    subgraph "Agent Outputs"
        LLMS["llms.txt"]
        LLMSFULL["llms-full.txt"]
        MIRRORS["*.html.md"]
    end
    
    README --> BUILDLINKS
    GUIDES --> BUILDLINKS
    SKILLS --> BUILDLINKS
    WORKFLOWS --> BUILDLINKS
    
    BUILDLINKS --> SYNCCORE
    BUILDLINKS --> SYNCGUIDE
    BUILDLINKS --> SYNCSKILLS
    BUILDLINKS --> SYNCWF
    
    SYNCCORE --> CONTENT
    SYNCGUIDE --> CONTENT
    SYNCSKILLS --> CONTENT
    SYNCWF --> CONTENT
    
    SYNCCORE --> MANIFEST
    SYNCGUIDE --> MANIFEST
    SYNCSKILLS --> MANIFEST
    SYNCWF --> MANIFEST
    
    MANIFEST --> LLMS
    MANIFEST --> LLMSFULL
    MANIFEST --> MIRRORS
    
    CONTENT --> BUILD
    BUILD --> DIST
```

**Sources:** [site/sync-content.mjs:1-600](), [CHANGELOG.md:95-108]()

### Link Rewriting

The [site/sync-content.mjs:200-250]() `rewriteLinks()` function transforms GitHub-style links to Starlight URLs:

**Before (GitHub):**
```markdown
See [Skills Guide](SKILLS_GUIDE.md) for details.
Load [authentication.md](skills/nestjs-expert/references/authentication.md).
```

**After (Starlight):**
```markdown
See [Skills Guide](/skills-guide/) for details.
Load [authentication.md](/skills/nestjs-expert/references/authentication/).
```

The function uses the link map and applies rules:
- Repository root paths → Site root paths
- Skill reference paths → Nested skill paths with domain grouping
- Hash fragments preserved for anchor links

### Multi-Format Output Generation

The pipeline generates three agent-consumable formats:

**1. Markdown Mirrors**

The [site/sync-content.mjs:500-550]() creates `index.html.md` alongside each `index.html`:

```javascript
for (const page of pageManifest) {
  const htmlPath = `${distDir}/${page.path}/index.html`;
  const mdPath = `${distDir}/${page.path}/index.html.md`;
  
  // Copy synced markdown source to mirror
  fs.copyFileSync(page.sourcePath, mdPath);
}
```

Agents can request `.md` instead of `.html` for cleaner parsing.

**2. llms.txt Index**

The [site/sync-content.mjs:550-600]() generates a categorical table of contents:

```
# Claude Skills Documentation

## Skills - Frontend
- React Expert: /skills/react-expert/
- Vue Expert: /skills/vue-expert/

## Skills - Backend
- NestJS Expert: /skills/nestjs-expert/
- Django Expert: /skills/django-expert/
```

This file is linked in the site `<head>` via `<link rel="alternate" type="text/plain" href="/llms.txt">`.

**3. llms-full.txt Corpus**

The [site/sync-content.mjs:600-650]() concatenates all page content:

```
# React Expert

Role: Frontend specialist...

---

# NestJS Expert

Role: Backend specialist...
```

This provides a complete documentation corpus for agent consumption.

**Sources:** [site/sync-content.mjs:500-650](), [CHANGELOG.md:95-108]()

---

## Design Evolution

The architecture has evolved through several major versions, each introducing architectural improvements:

### v0.0.1-0.0.4: Monolithic Skills (2025-10-20 to 2025-12-14)

- Skills as single large files (160-200 lines)
- No reference file system
- 19 comprehensive skills

### v0.1.0: Progressive Disclosure (2025-12-14)

- Two-tier architecture introduced [CHANGELOG.md:298-310]()
- 91 reference files created
- 50% token reduction achieved
- Routing tables in SKILL.md

### v0.2.0-0.3.0: Expansion (2025-12-14 to 2025-12-26)

- Skills scaled from 19 to 64 [CHANGELOG.md:262-294]()
- Reference files expanded to 298
- 8 workflow commands added
- Atlassian MCP integration

### v0.4.0+: Quality Infrastructure (2026-01-16 to present)

- Common Ground system [CHANGELOG.md:203-219]()
- Validation architecture [CHANGELOG.md:119-135]()
- Documentation site [CHANGELOG.md:93-108]()
- Version management centralization [CHANGELOG.md:126-129]()
- Cross-reference validation [CHANGELOG.md:27-31]()

### v0.5.0+: Backend Adapters (Planned)

- Pluggable backend system
- Local-first configuration
- Namespace change to `/claude-skill`

**Sources:** [CHANGELOG.md:1-369](), [ROADMAP.md:1-150]()

---

This architecture enables the repository to maintain 66 specialized skills with 365 reference files while achieving 50% token efficiency through progressive disclosure, ensuring consistency through multi-layer validation, and serving documentation in multiple formats for both human and AI consumption.

---

# Page: Progressive Disclosure Pattern

# Progressive Disclosure Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CLAUDE.md](CLAUDE.md)
- [README.md](README.md)

</details>



This document explains the two-tier progressive disclosure architecture that enables the claude-skills repository to provide 66 specialized skills with 365 reference files without overwhelming the AI agent's context window. The pattern achieves a 50% token reduction through lean skill cores and on-demand reference loading based on keyword matching.

For information about how skills are organized by category, see [Skill Categories](#2.2). For information about creating new skills, see [Creating and Modifying Skills](#2.4). For the overall skill system architecture, see [Skill Architecture](#2.1).

---

## Architecture Overview

The progressive disclosure pattern implements a two-tier content structure where skills are split between a lightweight core definition and detailed reference materials that load only when needed.

**Tier 1 (Lean Core):** Each `SKILL.md` file contains 80-100 lines of essential metadata, role definition, workflow steps, constraints, and a routing table. This tier is always loaded when a skill activates.

**Tier 2 (Deep References):** Reference files in the `references/` subdirectory contain 100-600 lines of detailed technical content. These files load only when their associated keywords appear in the user's query or the conversation context.

```mermaid
graph TB
    Query["User Query:<br/>'Implement JWT auth in NestJS'"]
    
    subgraph Tier1["Tier 1: Lean Core (80-100 lines)"]
        SkillMD["nestjs-expert/SKILL.md"]
        Meta["YAML Frontmatter:<br/>triggers: nestjs, auth, guards"]
        Route["Routing Table:<br/>authentication → references/authentication.md<br/>middleware → references/middleware.md"]
    end
    
    subgraph Tier2["Tier 2: References (100-600 lines each)"]
        AuthRef["references/authentication.md<br/>JWT patterns, security"]
        MiddleRef["references/middleware.md<br/>Guards, decorators"]
        TestRef["references/testing.md<br/>Auth test strategies"]
    end
    
    subgraph Token["Token Optimization"]
        Always["Always Loaded:<br/>80-100 tokens"]
        OnDemand["Loaded on Match:<br/>100-600 tokens each"]
        Total["Total Available:<br/>~1800 tokens"]
    end
    
    Query --> SkillMD
    SkillMD --> Meta
    SkillMD --> Route
    
    Route -->|"'auth' keyword"| AuthRef
    Route -->|"'middleware' keyword"| MiddleRef
    Route -.->|"not triggered"| TestRef
    
    SkillMD --> Always
    AuthRef --> OnDemand
    MiddleRef --> OnDemand
    TestRef --> OnDemand
    
    Always --> Total
    OnDemand --> Total
```

**Token Savings Example:** Without progressive disclosure, loading all nestjs-expert content would consume ~1800 tokens. With selective loading for authentication + middleware, only ~280 tokens are loaded (80 + 100 + 100).

Sources: [CLAUDE.md:91-107](), [README.md:48-59](), Diagram 2 from architecture overview

---

## Tier 1: Lean Core Structure

The `SKILL.md` file serves as the skill's entry point and routing hub. It contains exactly what the AI agent needs to understand when to use the skill and how to access deeper knowledge.

### YAML Frontmatter

The frontmatter section defines skill metadata used for activation and routing:

```yaml
---
name: nestjs-expert
description: Use when building NestJS applications, implementing modules, 
  controllers, services, or working with decorators and dependency injection.
license: MIT
metadata:
  author: https://github.com/Jeffallan
  version: "1.0.0"
  domain: backend
  triggers: nestjs, nest, controllers, providers, modules, decorators
  role: expert
  scope: implementation
  output-format: code
  related-skills: typescript-pro, test-master, secure-code-guardian
---
```

**Critical fields for progressive disclosure:**

| Field | Purpose | Example |
|-------|---------|---------|
| `triggers` | Comma-separated keywords for skill activation | `nestjs, auth, guards` |
| `related-skills` | Cross-references to complementary skills | `typescript-pro, test-master` |
| `domain` | Category for skill organization | `backend`, `frontend`, `infrastructure` |

The `triggers` field determines which keywords will activate this skill. The routing table (described below) uses more specific keywords to load individual reference files.

Sources: [CLAUDE.md:39-54](), [CLAUDE.md:72-74]()

### Core Content Sections

The lean core contains five essential sections in ~80-100 lines:

1. **Role Definition (5-10 lines):** Establishes the skill's expertise level and specialization
2. **When to Use (5-10 lines):** Trigger scenarios that should activate this skill
3. **Core Workflow (20-30 lines):** High-level process steps (typically 5 major steps)
4. **Constraints (20-30 lines):** MUST DO and MUST NOT DO rules
5. **Routing Table (20-30 lines):** Keyword-to-reference mappings

### Routing Table Format

The routing table maps conversation keywords to specific reference files:

```markdown
## Reference Materials

Load these references based on conversation context:

**Authentication & Security**
- `references/authentication.md` - JWT, OAuth, session management
- `references/authorization.md` - Guards, decorators, RBAC

**Data & Validation**
- `references/validation.md` - DTOs, class-validator, pipes
- `references/database.md` - TypeORM, Prisma, queries

**Testing**
- `references/testing.md` - Unit tests, e2e tests, mocking
```

Each reference entry specifies:
- **File path** - Relative to skill directory
- **Keywords** - Topics that trigger loading (authentication, validation, testing)
- **Brief description** - One-line summary of content

Sources: [CLAUDE.md:93-99](), skills directory structure

---

## Tier 2: Reference Files

Reference files contain the deep technical knowledge that would overwhelm the context window if loaded upfront. Each file focuses on a single topic with complete, working examples.

### Reference File Structure

Reference files follow these guidelines:

| Characteristic | Specification |
|----------------|---------------|
| Length | 100-600 lines |
| Scope | Single focused topic |
| Examples | Complete, working code with types |
| Format | Markdown with code blocks |
| Headers | No standardized headers required (per Agent Skills spec) |

A typical reference file structure:

```markdown
# Topic Overview

Brief introduction to the topic and when to use these patterns.

## Pattern 1: Name

Description of the pattern and use case.

```typescript
// Complete working example
export class ExampleController {
  // ...
}
```

## Pattern 2: Name

Another pattern with edge cases and anti-patterns.

## When to Use

Guidelines for choosing between patterns.

## Common Pitfalls

Known issues and how to avoid them.
```

Sources: [CLAUDE.md:78-89](), [CLAUDE.md:100-105]()

### Content Guidelines

Reference files emphasize practical implementation over theory:

- **Complete examples:** All code snippets are runnable and include necessary imports, types, and configuration
- **Edge cases:** Document unusual scenarios and how to handle them
- **Anti-patterns:** Show what NOT to do with explanations
- **Cross-references:** Link to related skills when relevant (e.g., "For testing these patterns, see test-master")
- **Context boundaries:** Explain when to use vs. when to use a different approach

### Example Reference File Distribution

For the `nestjs-expert` skill:

```mermaid
graph LR
    Skill["nestjs-expert/SKILL.md<br/>80 lines"]
    
    subgraph Refs["references/ (6 files, 1800 lines total)"]
        Auth["authentication.md<br/>300 lines"]
        Valid["validation.md<br/>280 lines"]
        DB["database.md<br/>350 lines"]
        Test["testing.md<br/>320 lines"]
        Deploy["deployment.md<br/>250 lines"]
        Perf["performance.md<br/>300 lines"]
    end
    
    Skill --> Auth
    Skill --> Valid
    Skill --> DB
    Skill --> Test
    Skill --> Deploy
    Skill --> Perf
```

**Token distribution:** Instead of loading 1880 total tokens, typical queries load 80 (skill) + 300 (one reference) = 380 tokens (80% reduction for single-topic queries).

Sources: Repository skill structure, [CHANGELOG.md:298-310]()

---

## Routing and Activation

The progressive disclosure system uses a two-phase routing mechanism: skill activation followed by reference selection.

### Phase 1: Skill Activation

Skills activate based on the `triggers` field in frontmatter. When a user query contains trigger keywords, the corresponding `SKILL.md` loads.

```mermaid
graph TB
    Query["User Query:<br/>'Add authentication to my NestJS API'"]
    
    subgraph Match["Keyword Matching"]
        Triggers["Scan all skills for<br/>triggers field"]
        Hit["Match found:<br/>nestjs, authentication"]
    end
    
    subgraph Load["Load Tier 1"]
        SkillCore["Load nestjs-expert/SKILL.md<br/>Parse routing table"]
    end
    
    Query --> Triggers
    Triggers --> Hit
    Hit --> SkillCore
```

**Activation rules:**
- Multiple skills can activate simultaneously for complex queries
- Skills with more specific triggers take precedence
- Related skills (via `related-skills` field) may activate as context

Sources: [README.md:47-59](), [CLAUDE.md:36-54]()

### Phase 2: Reference Selection

After a skill activates, its routing table determines which reference files to load based on conversation keywords.

```mermaid
graph TB
    Active["Active Skill:<br/>nestjs-expert/SKILL.md"]
    
    subgraph Routing["Routing Table Scan"]
        Keywords["Extract keywords from:<br/>- User query<br/>- Conversation context<br/>- Previous messages"]
        Table["Match against routing table:<br/>authentication → auth.md<br/>validation → valid.md<br/>database → db.md"]
    end
    
    subgraph Decision["Load Decision"]
        Auth["'authentication' found<br/>→ Load references/authentication.md"]
        Valid["'validation' found<br/>→ Load references/validation.md"]
        DB["'database' NOT found<br/>→ Skip references/database.md"]
    end
    
    Active --> Keywords
    Keywords --> Table
    Table --> Auth
    Table --> Valid
    Table --> DB
```

**Selection logic:**
- Keyword matching is case-insensitive
- Partial matches count (e.g., "auth" matches "authentication")
- Multiple references can load for complex queries
- References load lazily - not cached across conversation turns

Sources: Skill routing tables across `skills/*/SKILL.md`, [CLAUDE.md:91-107]()

### Multi-Skill Workflows

Complex tasks often activate multiple skills with selective reference loading:

```mermaid
graph TB
    Query["User Query:<br/>'Build secure JWT auth with tests'"]
    
    subgraph Skills["Activated Skills"]
        NestJS["nestjs-expert<br/>Tier 1: 80 lines"]
        Security["secure-code-guardian<br/>Tier 1: 95 lines"]
        Test["test-master<br/>Tier 1: 88 lines"]
    end
    
    subgraph Refs["Loaded References"]
        AuthRef["nestjs-expert/references/authentication.md<br/>300 lines"]
        SecRef["secure-code-guardian/references/auth-patterns.md<br/>280 lines"]
        TestRef["test-master/references/security-testing.md<br/>250 lines"]
    end
    
    Query --> NestJS
    Query --> Security
    Query --> Test
    
    NestJS --> AuthRef
    Security --> SecRef
    Test --> TestRef
    
    Total["Total Loaded:<br/>263 + 830 = 1093 lines<br/>vs 4500+ without disclosure"]
```

**Multi-skill optimization:** Even with 3 skills and 3 references, total tokens (~1093 lines) remain far below loading all content (~4500+ lines).

Sources: [README.md:62-69](), skill cross-references via `related-skills` field

---

## Token Optimization Metrics

The progressive disclosure pattern achieves measurable token reduction across different query types.

### Baseline Comparison

| Scenario | Without Disclosure | With Disclosure | Reduction |
|----------|-------------------|-----------------|-----------|
| Single-topic query | ~600 tokens | ~300 tokens | 50% |
| Multi-topic query (same skill) | ~600 tokens | ~450 tokens | 25% |
| Multi-skill query | ~1800 tokens | ~900 tokens | 50% |
| Full skill exploration | ~1800 tokens | ~1800 tokens | 0% |

**Assumption:** Average skill has 80-line core + 6 references @ 300 lines each = 1880 lines ≈ 600 tokens (3:1 compression).

### Token Budget Analysis

For a typical context window of 200K tokens:

```mermaid
graph LR
    subgraph Without["Without Progressive Disclosure"]
        W1["66 skills × 600 tokens = 39,600 tokens<br/>Uses 20% of context window<br/>No room for conversation history"]
    end
    
    subgraph With["With Progressive Disclosure"]
        W2["Typical: 3 skills × 100 tokens = 300 tokens<br/>+ 3 references × 300 tokens = 900 tokens<br/>Total: 1,200 tokens = 0.6% of context"]
    end
    
    Without --> Blocked["❌ Context exhaustion"]
    With --> Available["✅ 198K tokens available for:<br/>- Code understanding<br/>- Conversation history<br/>- Output generation"]
```

**Real-world impact:** Progressive disclosure frees ~38,400 tokens (96% of skill overhead) for actual work.

Sources: [README.md:14](), [CHANGELOG.md:298-310]()

### Historical Performance

Version history shows token optimization improvements:

| Version | Architecture | Token Impact |
|---------|-------------|--------------|
| v0.0.1 - v0.0.4 | Monolithic skills | Baseline |
| v0.1.0 | Progressive disclosure introduced | 50% reduction |
| v0.4.2 | Validation + count consistency | Maintained efficiency |
| v0.4.7 | 66 skills, 365 references | Scaling without degradation |

Progressive disclosure scaling: Adding skills increases token cost linearly for Tier 1 (~80 tokens per skill) but not for Tier 2 (references load on-demand).

Sources: [CHANGELOG.md:298-310](), [CHANGELOG.md:118-157]()

---

## Implementation Guidelines

### Creating Progressive Disclosure Skills

When authoring a new skill, follow this checklist:

**1. Identify Core Workflow (SKILL.md content)**
- What are the 5 essential steps for this skill's domain?
- What constraints must ALWAYS apply regardless of context?
- What triggers should activate this skill?

**2. Extract Deep Content (references/ content)**
- Which topics need >100 lines of explanation?
- Which patterns require complete code examples?
- What edge cases need detailed coverage?

**3. Build Routing Table**
- Map user-facing keywords to reference files
- Use specific terms, not generic words ("authentication" not "security")
- Ensure keywords appear in typical queries

**4. Validate Token Budget**
- SKILL.md should be 80-100 lines
- Each reference should be 100-600 lines
- Total skill content: 1000-2000 lines maximum

### Routing Table Best Practices

| Pattern | Good ✅ | Bad ❌ |
|---------|---------|--------|
| Keyword specificity | `authentication → auth.md` | `security → auth.md` |
| File organization | One topic per reference | Multiple topics per reference |
| Description | Brief, scannable keywords | Long explanations |
| Coverage | All references listed | Some references hidden |

**Anti-pattern:** Creating a routing table that points multiple keywords to the same reference file. This defeats selective loading.

```markdown
<!-- BAD: Multiple keywords to same file -->
- `references/everything.md` - Auth, validation, testing, deployment

<!-- GOOD: Specific mappings -->
- `references/authentication.md` - JWT, OAuth, sessions
- `references/validation.md` - DTOs, pipes, schemas
- `references/testing.md` - Unit, e2e, mocking
- `references/deployment.md` - Docker, K8s, CI/CD
```

Sources: [CLAUDE.md:112-128](), [CLAUDE.md:91-107]()

### The Description Trap

**Critical constraint:** Skill descriptions must be trigger-only, never process descriptions.

When descriptions contain workflow steps, AI agents follow the brief description instead of reading the full skill content, defeating progressive disclosure.

**Bad (defeats progressive disclosure):**
```yaml
description: Use for debugging. First investigate root cause, then analyze
  patterns, test hypotheses, and implement fixes with tests.
```

**Good (enables progressive disclosure):**
```yaml
description: Use when encountering bugs, errors, or unexpected behavior
  requiring investigation.
```

The full workflow belongs in the SKILL.md body, not the frontmatter. Descriptions tell WHEN to use the skill. The SKILL.md tells HOW.

Sources: [CLAUDE.md:12-32]()

### Validation Requirements

The progressive disclosure pattern requires validation to prevent degradation:

```bash
# Validate skill structure
python scripts/validate-skills.py

# Check for:
# - YAML frontmatter format
# - Description starts with "Use when"
# - Routing table references existing files
# - Reference file count consistency
```

Key validation checks:

| Check | Purpose | Failure Impact |
|-------|---------|----------------|
| YAML parsing | Ensure frontmatter loads | Skill won't activate |
| Trigger format | Keywords must exist | Skill won't match queries |
| Reference existence | Files in routing table must exist | 404-style errors |
| Description format | Must be trigger-only | Defeats progressive disclosure |

Sources: [CLAUDE.md:217-240](), [scripts/validate-skills.py]() referenced in CLAUDE.md

---

## File Path Mapping

Progressive disclosure implementation across the repository:

```
skills/
├── nestjs-expert/
│   ├── SKILL.md                        # Tier 1 (80-100 lines)
│   └── references/                      # Tier 2 (100-600 lines each)
│       ├── authentication.md
│       ├── validation.md
│       ├── database.md
│       ├── testing.md
│       ├── deployment.md
│       └── performance.md
├── react-expert/
│   ├── SKILL.md
│   └── references/
│       ├── hooks.md
│       ├── server-components.md
│       └── ...
└── [64 more skills]/
    ├── SKILL.md
    └── references/
```

**Directory structure rules:**
- Each skill is a subdirectory under `skills/`
- `SKILL.md` is required at skill root
- `references/` subdirectory contains all reference files
- Reference filenames use kebab-case (e.g., `server-components.md`)

**Validation scripts:**
- [scripts/validate-skills.py]() - Validates YAML, routing tables, file existence
- [scripts/update-docs.py]() - Maintains count consistency across documentation
- [.github/workflows/validate.yml]() - CI validation gate

Sources: Repository directory structure, [CLAUDE.md:217-240]()

---

## Performance Characteristics

### Loading Behavior

Progressive disclosure affects loading in two dimensions:

**Temporal (when content loads):**
- Tier 1: Loads immediately when skill activates (first message mentioning triggers)
- Tier 2: Loads lazily when routing table keywords appear (may be several messages later)

**Spatial (which content loads):**
- Tier 1: Always loaded (100% of SKILL.md)
- Tier 2: Conditionally loaded (0-100% of references depending on query)

```mermaid
graph TB
    subgraph Turn1["Turn 1: 'Use NestJS'"]
        T1Load["Load: SKILL.md (80 tokens)"]
        T1Skip["Skip: All references"]
    end
    
    subgraph Turn2["Turn 2: 'Add authentication'"]
        T2Load["Load: authentication.md (300 tokens)"]
        T2Keep["Keep: SKILL.md (80 tokens)"]
        T2Skip["Skip: Other references"]
    end
    
    subgraph Turn3["Turn 3: 'Add validation'"]
        T3Load["Load: validation.md (280 tokens)"]
        T3Keep["Keep: SKILL.md + authentication.md<br/>(380 tokens)"]
    end
    
    Turn1["Turn 1<br/>80 tokens"] --> Turn2["Turn 2<br/>380 tokens"]
    Turn2 --> Turn3["Turn 3<br/>660 tokens"]
```

**Caching behavior:** Reference files load per-turn based on keyword matching. They are not cached across conversation turns in the current implementation.

Sources: Skill activation behavior from README.md and architecture diagrams

### Scalability Analysis

Progressive disclosure enables linear scaling of skill count:

| Metric | Formula | Example (66 skills) |
|--------|---------|---------------------|
| Total content | Skills × (Core + Refs) | 66 × 1880 lines = 124K lines |
| Always loaded | Skills × Core | 66 × 80 lines = 5.3K lines |
| Typical query | Active skills × (Core + 1-2 refs) | 3 × (80 + 450) = 1.6K lines |
| Worst case | All skills + All refs | 124K lines |

**Scaling properties:**
- Adding skills increases always-loaded tokens linearly: O(n) where n = skill count
- Reference loading remains O(k) where k = matched keywords (independent of total skill count)
- Worst-case scenario (load everything) requires explicitly mentioning all keywords across all skills (unlikely)

**Practical limits:** With 200K token context windows, the system can scale to ~300 skills before Tier 1 alone consumes >10% of context (300 × 80 = 24K lines ≈ 8K tokens).

Sources: [version.json]() counts, token math from README.md

---

## Related Systems

Progressive disclosure integrates with other architectural patterns:

- **[Cross-Reference System](#9.2):** The `related-skills` field in frontmatter enables multi-skill activation with coordinated reference loading
- **[Skill Categories](#2.2):** Domain organization helps group related skills for efficient routing
- **[Validation System](#7.1):** Ensures progressive disclosure structure integrity via `validate-skills.py`

The Common Ground system ([#4](#4)) complements progressive disclosure by tracking which assumptions have been established, reducing redundant reference loading across conversation turns.

Sources: [CLAUDE.md:52]() (related-skills), architecture overview diagrams

---

# Page: Cross-Reference System

# Cross-Reference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



The cross-reference system maintains a bidirectional relationship graph between skills using the `related-skills` frontmatter field. This system enables skill discovery, prevents isolated skills, and ensures symmetric references across the skill ecosystem. The primary validation logic is implemented in the `CrossRefChecker` class, which detects asymmetric references and orphaned skills.

For information about skill structure and frontmatter schema, see [Skill Architecture](#2.1). For validation pipeline integration, see [Quality Assurance](#7).

---

## Graph Structure and Representation

Skills form a directed graph where each skill is a node and `related-skills` declarations create edges. The system validates that this graph maintains bidirectional symmetry and connectedness.

### Frontmatter Schema

Each skill declares its relationships via the `metadata.related-skills` field:

```yaml
---
name: react-expert
metadata:
  related-skills: typescript-pro, nextjs-developer, test-master
---
```

The field contains a comma-separated list of skill names (directory names). Each referenced skill must:
- Exist as a directory in `skills/`
- Contain a valid `SKILL.md` file
- Ideally reference back to the declaring skill

**Sources:** [CONTRIBUTING.md:110](), [scripts/validate-skills.py:605-635]()

---

### Graph Construction

**Skill Relationship Graph Structure**

```mermaid
graph TB
    subgraph "Graph Representation"
        DICT["graph: dict[str, set[str]]<br/>Key: skill_name<br/>Value: set of referenced skills"]
    end
    
    subgraph "Example Graph State"
        REACT["react-expert"]
        TS["typescript-pro"]
        NEXT["nextjs-developer"]
        TEST["test-master"]
        VUE["vue-expert"]
        
        REACT -->|references| TS
        REACT -->|references| NEXT
        REACT -->|references| TEST
        TS -->|references| REACT
        NEXT -->|references| REACT
        NEXT -->|references| TS
        VUE -.->|orphan: no refs| VUE
    end
    
    subgraph "Validation Outcomes"
        BIDIRECTIONAL["Bidirectional:<br/>react-expert ↔ typescript-pro"]
        ASYMMETRIC["Asymmetric (WARNING):<br/>react-expert → test-master<br/>test-master ⤳ react-expert"]
        ORPHAN["Orphan (WARNING):<br/>vue-expert (no edges)"]
    end
    
    DICT --> REACT
    DICT --> TS
    DICT --> VUE
    
    REACT --> BIDIRECTIONAL
    REACT --> ASYMMETRIC
    VUE --> ORPHAN
```

The graph is built by the `_build_graph` method which:
1. Iterates through all skill directories
2. Extracts frontmatter using `BaseChecker._extract_frontmatter`
3. Parses the `metadata.related-skills` string
4. Stores relationships as `dict[str, set[str]]`

**Sources:** [scripts/validate-skills.py:1558-1585]()

---

## Validation Components

The cross-reference system consists of three validation layers operating at different stages.

### CrossRefChecker Architecture

```mermaid
graph TB
    subgraph "CrossRefChecker Class"
        CHECKER["CrossRefChecker"]
        CHECK["check(skills_dir: Path)<br/>→ list[ValidationIssue]"]
        BUILD["_build_graph(skills_dir: Path)<br/>→ dict[str, set[str]]"]
        BIDIR["_check_bidirectional(graph)<br/>→ list[ValidationIssue]"]
        ORPHANS["_check_orphans(graph, skills_dir)<br/>→ list[ValidationIssue]"]
    end
    
    subgraph "Dependencies"
        BASE["BaseChecker._extract_frontmatter<br/>(static method)"]
        FRONTMATTER["FrontmatterResult<br/>dataclass"]
        ISSUE["ValidationIssue<br/>dataclass"]
    end
    
    subgraph "Validation Phases"
        P1["Phase 1:<br/>Parse all skills<br/>Build adjacency graph"]
        P2["Phase 2:<br/>Check symmetry<br/>Report asymmetric edges"]
        P3["Phase 3:<br/>Detect isolation<br/>Report orphans"]
    end
    
    CHECKER --> CHECK
    CHECK --> BUILD
    CHECK --> BIDIR
    CHECK --> ORPHANS
    
    BUILD --> BASE
    BASE --> FRONTMATTER
    BIDIR --> ISSUE
    ORPHANS --> ISSUE
    
    BUILD --> P1
    BIDIR --> P2
    ORPHANS --> P3
```

**Key Implementation Details:**

| Component | Purpose | Return Type |
|-----------|---------|-------------|
| `CrossRefChecker` | Main orchestrator class | N/A |
| `check()` | Entry point, runs all sub-checks | `list[ValidationIssue]` |
| `_build_graph()` | Parses frontmatter, builds adjacency list | `dict[str, set[str]]` |
| `_check_bidirectional()` | Validates symmetric references | `list[ValidationIssue]` |
| `_check_orphans()` | Detects isolated skills | `list[ValidationIssue]` |

**Sources:** [scripts/validate-skills.py:1546-1630](), [scripts/validate-skills.py:235-260]()

---

### MetadataFieldsChecker Integration

The `MetadataFieldsChecker` performs earlier validation before graph construction:

```mermaid
graph LR
    subgraph "Validation Pipeline Order"
        M1["MetadataFieldsChecker"]
        M2["related-skills field validation"]
        M3["Skill directory existence check"]
    end
    
    subgraph "Then Later"
        C1["CrossRefChecker"]
        C2["Bidirectional symmetry"]
        C3["Orphan detection"]
    end
    
    M1 --> M2
    M2 --> M3
    M3 --> C1
    C1 --> C2
    C1 --> C3
```

The early validation catches:
- Empty `related-skills` strings (WARNING)
- Non-string type (ERROR)
- References to non-existent skill directories (WARNING)

**Sources:** [scripts/validate-skills.py:604-635](), [scripts/validate-skills.py:1750-1782]()

---

## Bidirectional Validation

The bidirectional checker ensures that skill relationships are symmetric, preventing one-way references that could confuse users.

### Algorithm

```mermaid
graph TB
    START["Start: graph dict"]
    ITER["For each skill, refs in sorted(graph.items())"]
    NESTED["For each ref in sorted(refs)"]
    CHECK_EXISTS{"ref exists<br/>in graph?"}
    CHECK_PAIR{"Pair already<br/>reported?"}
    CHECK_SYM{"skill in<br/>graph[ref]?"}
    REPORT["Report WARNING:<br/>'A' references 'B' but<br/>'B' does not reference 'A'"]
    MARK["Mark pair as reported:<br/>(min(skill, ref), max(skill, ref))"]
    NEXT["Next ref"]
    END["Return issues"]
    
    START --> ITER
    ITER --> NESTED
    NESTED --> CHECK_EXISTS
    CHECK_EXISTS -->|No| NEXT
    CHECK_EXISTS -->|Yes| CHECK_PAIR
    CHECK_PAIR -->|Yes| NEXT
    CHECK_PAIR -->|No| CHECK_SYM
    CHECK_SYM -->|Yes| NEXT
    CHECK_SYM -->|No| REPORT
    REPORT --> MARK
    MARK --> NEXT
    NESTED -.->|More refs| NESTED
    ITER -.->|More skills| ITER
    ITER --> END
```

**Key Features:**

1. **Deduplication:** Uses `reported: set[tuple[str, str]]` to ensure each pair is reported once
2. **Normalization:** Stores pairs as `(min(skill, ref), max(skill, ref))` to handle bidirectional symmetry
3. **Severity:** All issues are `Severity.WARNING` (advisory, won't fail CI)

**Example Output:**

```
[WARN] '__crossrefs__': 'react-expert' references 'test-master' but 'test-master' does not reference 'react-expert'
```

**Sources:** [scripts/validate-skills.py:1587-1608]()

---

## Orphan Detection

Orphan detection identifies skills that are completely isolated from the relationship graph, which may indicate missing cross-references or deprecated skills.

### Detection Logic

A skill is considered an orphan if:
1. It declares no `related-skills` (empty outgoing edges)
2. AND no other skill references it (no incoming edges)

```mermaid
graph TB
    subgraph "Orphan Detection Process"
        START["Start: graph, skills_dir"]
        COLLECT["Collect referenced set:<br/>Union of all graph.values()"]
        ITERATE["For each skill, refs in graph"]
        CHECK{"refs is empty<br/>AND<br/>skill not in referenced?"}
        REPORT["Report WARNING:<br/>'Orphan skill: X has no<br/>related-skills and is not<br/>referenced by any other'"]
        NEXT["Next skill"]
        END["Return issues"]
    end
    
    subgraph "Example Cases"
        CONNECTED["nextjs-developer:<br/>refs = {react-expert, typescript-pro}<br/>referenced_by = {react-expert}<br/>→ Not orphan"]
        OUTGOING["test-master:<br/>refs = {react-expert}<br/>referenced_by = {}<br/>→ Not orphan (has outgoing)"]
        INCOMING["typescript-pro:<br/>refs = {}<br/>referenced_by = {react-expert}<br/>→ Not orphan (has incoming)"]
        ORPHAN["legacy-skill:<br/>refs = {}<br/>referenced_by = {}<br/>→ ORPHAN"]
    end
    
    START --> COLLECT
    COLLECT --> ITERATE
    ITERATE --> CHECK
    CHECK -->|Yes| REPORT
    CHECK -->|No| NEXT
    REPORT --> NEXT
    ITERATE -.-> ITERATE
    ITERATE --> END
```

**Purpose:** Orphans may indicate:
- New skills not yet integrated
- Deprecated skills that should be removed
- Skills that need relationship documentation

**Sources:** [scripts/validate-skills.py:1610-1630]()

---

## CLI Integration and Usage

The cross-reference checker is integrated into the validation script with dedicated CLI options.

### Command Syntax

```bash
# Run only cross-reference validation
python scripts/validate-skills.py --check crossrefs

# Run all validations (includes crossrefs)
python scripts/validate-skills.py

# JSON output for CI
python scripts/validate-skills.py --check crossrefs --format json
```

### CLI Architecture

```mermaid
graph TB
    subgraph "CLI Argument Parser"
        ARGS["argparse"]
        CHECK["--check crossrefs"]
        SKILL["--skill <name><br/>(disables crossref check)"]
        FORMAT["--format table|json"]
    end
    
    subgraph "main() Logic"
        CONDITION{"args.check == 'crossrefs'<br/>OR<br/>(check is None AND<br/>not skill filter)"}
        CREATE["crossref_checker =<br/>CrossRefChecker()"]
        RUN["report.crossref_issues =<br/>crossref_checker.check(skills_dir)"]
        SKIP["Skip crossref validation"]
    end
    
    subgraph "Output Formatters"
        TABLE["TableFormatter:<br/>Human-readable sections"]
        JSON["JsonFormatter:<br/>Machine-readable"]
    end
    
    ARGS --> CHECK
    ARGS --> SKILL
    ARGS --> FORMAT
    
    CHECK --> CONDITION
    SKILL --> CONDITION
    CONDITION -->|True| CREATE
    CONDITION -->|False| SKIP
    CREATE --> RUN
    
    FORMAT --> TABLE
    FORMAT --> JSON
```

**Execution Rules:**

| CLI Args | CrossRef Check Runs? | Reason |
|----------|---------------------|--------|
| (none) | Yes | Default: run all checks |
| `--check crossrefs` | Yes | Explicit crossref-only mode |
| `--check yaml` | No | Category filter excludes crossrefs |
| `--skill react-expert` | No | Single-skill mode: graph validation requires all skills |
| `--check workflows` | No | Workflow-specific mode |

**Sources:** [scripts/validate-skills.py:1889-1892](), [scripts/validate-skills.py:1825-1844]()

---

## Report Output Structure

Cross-reference issues appear in a dedicated section of the validation report.

### TableFormatter Output

```
CROSS-REFERENCE ISSUES:
--------------------------------------------------------------------------------
  [WARN ] 'react-expert' references 'test-master' but 'test-master' does not reference 'react-expert'
  [WARN ] Orphan skill: 'legacy-modernizer' has no related-skills and is not referenced by any other skill
```

### JsonFormatter Output

```json
{
  "crossref_issues": [
    {
      "skill": "__crossrefs__",
      "check": "crossrefs",
      "severity": "warning",
      "message": "'react-expert' references 'test-master' but 'test-master' does not reference 'react-expert'",
      "file": null
    }
  ],
  "summary": {
    "total_errors": 0,
    "total_warnings": 2
  }
}
```

**Sources:** [scripts/validate-skills.py:1695-1701](), [scripts/validate-skills.py:287-330]()

---

## Integration with CI/CD

The cross-reference checker is part of the reusable validation workflow but does not block releases.

### GitHub Actions Integration

```mermaid
graph LR
    subgraph "validate.yml Workflow"
        TRIGGER["on: workflow_call"]
        VALIDATE["python scripts/validate-skills.py"]
        EXIT{"Exit code<br/>0 or 1?"}
    end
    
    subgraph "Severity Handling"
        ERRORS["Errors → Exit 1"]
        WARNINGS["Warnings → Exit 0"]
        CROSSREF["Crossref issues:<br/>Always WARNING<br/>→ Exit 0"]
    end
    
    TRIGGER --> VALIDATE
    VALIDATE --> EXIT
    EXIT -->|1| ERRORS
    EXIT -->|0| WARNINGS
    EXIT -->|0| CROSSREF
```

**Key Behavior:**
- All cross-reference issues are `Severity.WARNING`
- Warnings do not cause CI failure (exit code 0)
- Developers are notified but releases proceed
- Encourages fixing asymmetries without blocking progress

**Sources:** [scripts/validate-skills.py:294-300](), [CHANGELOG.md:27-31]()

---

## Version History

The cross-reference system was introduced in version 0.4.7 as part of improving skill graph quality.

| Version | Change |
|---------|--------|
| 0.4.7 | Added `CrossRefChecker` class with bidirectional validation and orphan detection |
| 0.4.7 | Added `--check crossrefs` CLI option for isolated cross-ref validation |
| 0.4.2 | Added `related-skills` field to YAML frontmatter schema |

**Sources:** [CHANGELOG.md:27-31](), [version.json:1-6]()

---

# Page: Backend Adapter Pattern

# Backend Adapter Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



## Purpose and Scope

The Backend Adapter Pattern enables workflow commands to operate with multiple ticketing and documentation systems without hardcoding vendor-specific operations. Introduced in v0.5.0, this pattern decouples commands from Jira/Confluence, allowing projects to configure backends per-project: local markdown files, Jira + Confluence, or GitHub Issues + GitHub Wiki.

This document covers the architectural design, configuration schema, backend reference files, and command integration patterns. For the broader v0.5.0 workflow overhaul context, see the consolidated implementation plan. For specific workflow command usage, see [3](#3).

**Sources:** [ROADMAP.md:48-51](), [docs/v0.5.0-plan.md:30-46]()

---

## Architecture Overview

### High-Level Pattern

```mermaid
graph TB
    subgraph "Consumer Project"
        CONFIG[".claude/workflow-config.json<br/>ticketing: 'jira'<br/>documentation: 'confluence'"]
    end
    
    subgraph "Command Execution"
        CMD["Command Invoked<br/>(e.g. planning:epic-plan)"]
        PHASE0["Phase 0: Config Resolution"]
        LOAD["Load Backend References"]
        EXECUTE["Execute with Abstract Operations"]
    end
    
    subgraph "Backend Reference Files"
        REF_TICK_LOCAL["ticketing-local.md"]
        REF_TICK_JIRA["ticketing-jira.md"]
        REF_TICK_GH["ticketing-github-issues.md"]
        REF_DOC_LOCAL["docs-local.md"]
        REF_DOC_CONF["docs-confluence.md"]
        REF_DOC_WIKI["docs-github-wiki.md"]
    end
    
    subgraph "Backend Systems"
        LOCAL["Local Markdown Files"]
        JIRA["Atlassian Jira"]
        GHISSUES["GitHub Issues"]
        CONFLUENCE["Atlassian Confluence"]
        GHWIKI["GitHub Wiki"]
    end
    
    CMD --> PHASE0
    PHASE0 --> CONFIG
    CONFIG --> LOAD
    
    LOAD --> REF_TICK_JIRA
    LOAD --> REF_DOC_CONF
    
    LOAD --> EXECUTE
    
    EXECUTE --> JIRA
    EXECUTE --> CONFLUENCE
    
    REF_TICK_LOCAL -.->|if local| LOCAL
    REF_TICK_GH -.->|if github| GHISSUES
    REF_DOC_LOCAL -.->|if local| LOCAL
    REF_DOC_WIKI -.->|if github| GHWIKI
```

**Title:** Backend Adapter Pattern Architecture

Every workflow command follows this flow: config resolution loads the configured backends, then the command executes using abstract operations defined in backend-specific reference files. The default configuration is `local/local` when no config file exists.

**Sources:** [docs/v0.5.0-plan.md:30-46](), [ROADMAP.md:48-51]()

---

## Configuration File Schema

### Location

Projects configure backends via `.claude/workflow-config.json` in the project root:

```json
{
  "ticketing": "jira",
  "documentation": "confluence"
}
```

**Sources:** [docs/v0.5.0-plan.md:36-38](), [ROADMAP.md:51]()

### Schema Definition

The configuration schema defines two required fields with enumerated values:

| Field | Type | Valid Values | Description |
|-------|------|--------------|-------------|
| `ticketing` | string (enum) | `"local"`, `"jira"`, `"github-issues"` | Backend system for epic and ticket management |
| `documentation` | string (enum) | `"local"`, `"confluence"`, `"github-wiki"` | Backend system for documentation publishing |

**Default behavior:** When `.claude/workflow-config.json` is missing, commands default to `local/local`.

**Sources:** [docs/v0.5.0-plan.md:36-38](), [specs/v050-roadmap-consolidation.spec.md:18-21]()

### Valid Configuration Combinations

All combinations are supported, enabling flexibility in tool choices:

```mermaid
graph LR
    subgraph "Ticketing Options"
        T_LOCAL["local"]
        T_JIRA["jira"]
        T_GH["github-issues"]
    end
    
    subgraph "Documentation Options"
        D_LOCAL["local"]
        D_CONF["confluence"]
        D_WIKI["github-wiki"]
    end
    
    T_LOCAL --> D_LOCAL
    T_LOCAL --> D_CONF
    T_LOCAL --> D_WIKI
    T_JIRA --> D_LOCAL
    T_JIRA --> D_CONF
    T_JIRA --> D_WIKI
    T_GH --> D_LOCAL
    T_GH --> D_CONF
    T_GH --> D_WIKI
```

**Title:** Valid Backend Configuration Matrix

**Sources:** [docs/v0.5.0-plan.md:36-46]()

---

## Backend Types

### Ticketing Backends

| Backend | Implementation | Authentication | Use Case |
|---------|---------------|----------------|----------|
| `local` | YAML frontmatter + markdown body in `docs/epics/{phase}/{epic}/tickets/` | None (filesystem) | Offline development, teams without ticketing systems |
| `jira` | Atlassian MCP server + Jira REST API | `.env.local` with `JIRA_*` credentials | Enterprise teams using Jira |
| `github-issues` | GitHub CLI (`gh` commands) | GitHub CLI auth | Open source projects, GitHub-native teams |

**Sources:** [ROADMAP.md:50](), [docs/v0.5.0-plan.md:153-172]()

### Documentation Backends

| Backend | Implementation | Authentication | Use Case |
|---------|---------------|----------------|----------|
| `local` | Markdown files in `docs/` with Docusaurus structure | None (filesystem) | Offline development, version-controlled docs |
| `confluence` | Atlassian MCP server + Confluence REST API | `.env.local` with `CONFLUENCE_*` credentials | Enterprise teams using Confluence |
| `github-wiki` | GitHub CLI (`gh` commands) for wiki operations | GitHub CLI auth | Open source projects, GitHub-native teams |

**Sources:** [ROADMAP.md:50](), [docs/v0.5.0-plan.md:153-172]()

### Backend-Specific Details

#### Local Backend Conventions

For `ticketing: "local"`:
- Epic structure: `docs/epics/{phase}/{epic-name}/`
- Ticket files: `docs/epics/{phase}/{epic-name}/tickets/{ticket-id}.md`
- Ticket frontmatter includes: `id`, `title`, `status`, `assignee`, `labels`, `epic`
- Ticket body: markdown description with implementation details

For `documentation: "local"`:
- Discovery workspaces: `docs/discovery/{topic}/`
- Planning documents: `docs/plans/{epic-name}/`
- System description: `docs/system-description.md`
- Docusaurus-compatible structure for optional static site generation

**Sources:** [docs/v0.5.0-plan.md:163-170]()

#### Jira Backend Conventions

Operations via Atlassian MCP server:
- Create epic: `mcp.atlassian.jira.createIssue` with `issuetype: "Epic"`
- Query tickets: JQL queries via `mcp.atlassian.jira.searchIssues`
- Update ticket: `mcp.atlassian.jira.updateIssue` with field transitions
- Status transitions: `mcp.atlassian.jira.transitionIssue`

Cross-references the `atlassian-mcp` skill for MCP server interaction patterns.

**Sources:** [docs/v0.5.0-plan.md:164](), [ROADMAP.md:50]()

#### GitHub Issues Backend Conventions

Operations via GitHub CLI:
- Create epic: `gh issue create --milestone {milestone-name}` (milestones map to epics)
- Query tickets: `gh issue list --milestone {milestone}`
- Update ticket: `gh issue edit {number}`
- Status via labels: `status: in-progress`, `status: in-review`, `status: complete`

**Sources:** [docs/v0.5.0-plan.md:165]()

---

## Reference File Structure

### File Inventory

The backend adapter pattern is implemented via 9 reference files at `commands/references/`:

```mermaid
graph TB
    subgraph "Config & Resolution (2 files)"
        SCHEMA["workflow-config-schema.md<br/>200 lines<br/>JSON schema + examples"]
        RESOLUTION["config-resolution.md<br/>120 lines<br/>Resolution algorithm"]
    end
    
    subgraph "Ticketing Backends (3 files)"
        T_LOCAL["ticketing-local.md<br/>150 lines<br/>YAML + markdown tickets"]
        T_JIRA["ticketing-jira.md<br/>150 lines<br/>MCP + Jira API"]
        T_GH["ticketing-github-issues.md<br/>150 lines<br/>gh CLI + labels"]
    end
    
    subgraph "Documentation Backends (3 files)"
        D_LOCAL["docs-local.md<br/>150 lines<br/>Structured markdown"]
        D_CONF["docs-confluence.md<br/>150 lines<br/>MCP + Confluence API"]
        D_WIKI["docs-github-wiki.md<br/>100 lines<br/>gh CLI wiki ops"]
    end
    
    subgraph "Structure Reference (1 file)"
        STRUCT["local-docs-structure.md<br/>200 lines<br/>Docusaurus setup"]
    end
```

**Title:** Backend Reference File Organization

**Sources:** [docs/v0.5.0-plan.md:160-172]()

### File Paths and Purposes

| File | Path | Lines | Purpose |
|------|------|-------|---------|
| Config Schema | `commands/references/workflow-config-schema.md` | 200 | JSON schema for `.claude/workflow-config.json` with all valid combinations |
| Config Resolution | `commands/references/config-resolution.md` | 120 | Algorithm for finding, validating, and loading backend configs |
| Local Ticketing | `commands/references/ticketing-local.md` | 150 | YAML frontmatter + markdown ticket format, directory structure |
| Jira Ticketing | `commands/references/ticketing-jira.md` | 150 | MCP operations, JQL queries, status transitions |
| GitHub Ticketing | `commands/references/ticketing-github-issues.md` | 150 | `gh` CLI commands, milestone/label conventions |
| Local Docs | `commands/references/docs-local.md` | 150 | Markdown file organization, Docusaurus structure |
| Confluence Docs | `commands/references/docs-confluence.md` | 150 | MCP operations, page hierarchy, space management |
| GitHub Wiki Docs | `commands/references/docs-github-wiki.md` | 100 | `gh` CLI wiki commands, page naming conventions |
| Local Structure | `commands/references/local-docs-structure.md` | 200 | Complete directory tree with Docusaurus integration guidance |

**Sources:** [docs/v0.5.0-plan.md:160-172]()

### Reference File Exclusion from Workflow Count

The `scripts/update-docs.py` script excludes reference files from the workflow command count:

```python
def count_workflows(base_path: Path) -> int:
    """Count workflow command markdown files."""
    commands_dir = base_path / COMMANDS_DIR
    if not commands_dir.exists():
        return 0
    return sum(1 for f in commands_dir.rglob("*.md") if "references" not in f.parts)
```

This ensures reference files (which document backend operations but are not commands themselves) don't inflate the command count reported in `version.json`.

**Sources:** [docs/v0.5.0-plan.md:176-187]()

---

## Phase 0: Config Resolution

### Resolution Algorithm

Every workflow command executes Phase 0 before its main workflow:

```mermaid
graph TB
    START["Command Invoked"]
    FIND["Search for .claude/workflow-config.json"]
    EXISTS{File Exists?}
    VALIDATE["Validate JSON Schema"]
    VALID{Schema Valid?}
    LOAD_TICKET["Load ticketing-{backend}.md"]
    LOAD_DOC["Load docs-{backend}.md"]
    DEFAULT["Use Default: local/local"]
    ERROR["Error: Invalid Config"]
    PROCEED["Proceed to Phase 1"]
    
    START --> FIND
    FIND --> EXISTS
    EXISTS -->|Yes| VALIDATE
    EXISTS -->|No| DEFAULT
    VALIDATE --> VALID
    VALID -->|Yes| LOAD_TICKET
    VALID -->|No| ERROR
    LOAD_TICKET --> LOAD_DOC
    LOAD_DOC --> PROCEED
    DEFAULT --> LOAD_TICKET
```

**Title:** Phase 0 Config Resolution Flow

**Sources:** [docs/v0.5.0-plan.md:41-45](), [specs/v050-roadmap-consolidation.spec.md:33-45]()

### Implementation Pattern

Each command's Phase 0 follows this structure:

```markdown
## Phase 0: Configuration Resolution

1. **Locate config file** — Search for `.claude/workflow-config.json` in project root
2. **Validate schema** — Ensure `ticketing` and `documentation` fields have valid enum values
3. **Load backend references** — Read `commands/references/ticketing-{backend}.md` and `commands/references/docs-{backend}.md`
4. **Store context** — Keep backend type and reference content in memory for subsequent phases
5. **Fallback** — If config missing, default to `local/local`

**Error handling:** If config exists but is invalid (malformed JSON, invalid enum values), abort command with validation error. If config is valid but references missing, abort with "backend not implemented" error.
```

This pattern appears verbatim in all 11 workflow commands after v0.5.0 restructuring.

**Sources:** [docs/v0.5.0-plan.md:205-221](), [docs/v0.5.0-narrative.md:41-45]()

---

## Abstract Operations

### Operation Abstraction Pattern

Commands replace hardcoded vendor operations with abstract verbs:

| Abstract Operation | Jira Implementation | GitHub Issues Implementation | Local Implementation |
|-------------------|---------------------|----------------------------|---------------------|
| "create ticket" | `mcp.atlassian.jira.createIssue` | `gh issue create` | Write YAML + markdown to `docs/epics/.../tickets/{id}.md` |
| "query child tickets" | `jql: 'parent = {epic-key}'` | `gh issue list --milestone {milestone}` | Scan `docs/epics/{phase}/{epic}/tickets/*.md` |
| "update ticket" | `mcp.atlassian.jira.updateIssue` | `gh issue edit {number}` | Edit frontmatter in markdown file |
| "transition status" | `mcp.atlassian.jira.transitionIssue` | `gh issue edit --add-label "status: in-review"` | Update `status:` field in frontmatter |
| "publish document" | `mcp.atlassian.confluence.createPage` | `gh wiki create {page}` | Write markdown to `docs/plans/{name}.md` |
| "close epic" | `jql: 'issueKey = {key}' + transitionIssue` | `gh issue close --milestone {milestone}` | Update `status: complete` in epic frontmatter |

**Sources:** [docs/v0.5.0-plan.md:55](), [docs/v0.5.0-plan.md:209-217]()

### Routing Tables

Each command includes a routing table footer that maps operations to backend references:

```markdown
## Backend Operations Reference

### Ticketing Operations
- **Local:** See [commands/references/ticketing-local.md]()
- **Jira:** See [commands/references/ticketing-jira.md]()
- **GitHub Issues:** See [commands/references/ticketing-github-issues.md]()

### Documentation Operations
- **Local:** See [commands/references/docs-local.md]()
- **Confluence:** See [commands/references/docs-confluence.md]()
- **GitHub Wiki:** See [commands/references/docs-github-wiki.md]()
```

These tables appear in all 11 workflow commands, providing agents with backend-specific implementation details on demand.

**Sources:** [docs/v0.5.0-plan.md:220]()

### Example: Abstracted Command

Before v0.5.0 (hardcoded Jira):

```markdown
3. **Query Tickets** — Use JQL: `parent = {epic-key} ORDER BY created ASC`
4. **Fetch Details** — For each ticket, call `jira.getIssue({key})`
```

After v0.5.0 (abstracted):

```markdown
3. **Query Tickets** — Retrieve all child tickets for the epic (backend-specific implementation in routing table)
4. **Fetch Details** — For each ticket, retrieve full description and metadata
```

The command text contains no vendor names. Phase 0 loaded `ticketing-jira.md`, which provides the JQL syntax and MCP operations when needed.

**Sources:** [docs/v0.5.0-plan.md:209-217]()

---

## Command Integration Example

### Example: `planning:epic-plan` Execution

```mermaid
sequenceDiagram
    participant User
    participant Command as "planning:epic-plan"
    participant Config as ".claude/workflow-config.json"
    participant TRef as "ticketing-jira.md"
    participant DRef as "docs-confluence.md"
    participant Jira as "Jira REST API"
    participant Conf as "Confluence REST API"
    
    User->>Command: /planning:epic-plan EPIC-123
    
    Note over Command: Phase 0: Config Resolution
    Command->>Config: Read config
    Config-->>Command: ticketing: "jira"<br/>documentation: "confluence"
    Command->>TRef: Load reference
    TRef-->>Command: MCP operations loaded
    Command->>DRef: Load reference
    DRef-->>Command: Confluence ops loaded
    
    Note over Command: Phase 1: Fetch Epic Context
    Command->>Jira: Query tickets (JQL from TRef)
    Jira-->>Command: Ticket list returned
    
    Note over Command: Phase 2-5: Analysis & Planning
    Command->>Command: Generate overview document
    
    Note over Command: Phase 6: Publish
    Command->>Conf: Create page (ops from DRef)
    Conf-->>Command: Page URL returned
    Command->>User: Overview published at URL
```

**Title:** planning:epic-plan Command Flow with Backend Adapters

This sequence shows how Phase 0 loads backend-specific operations, then subsequent phases use abstract verbs that resolve to concrete API calls via loaded references.

**Sources:** [docs/v0.5.0-plan.md:209-221](), [docs/v0.5.0-narrative.md:146-156]()

### File References in Command

The `planning:epic-plan` command (post-v0.5.0) contains these backend interactions:

**Phase 0:**
```markdown
1. **Load config** — Read `.claude/workflow-config.json`
2. **Load ticketing backend** — Read `commands/references/ticketing-{backend}.md`
3. **Load documentation backend** — Read `commands/references/docs-{backend}.md`
```

**Phase 1:**
```markdown
1. **Fetch epic** — Retrieve epic details (method per ticketing backend)
2. **Query child tickets** — Retrieve all tickets linked to epic (see routing table)
```

**Phase 6:**
```markdown
1. **Publish overview** — Create document in configured documentation system (see routing table)
```

**Sources:** [docs/v0.5.0-plan.md:413-419]()

---

## Command Decoupling Scope

### Commands Requiring Decoupling

Five existing commands required abstraction of hardcoded Jira/Confluence operations:

| Command | Old Path | New Path | Refs Abstracted |
|---------|----------|----------|-----------------|
| Epic Plan | `commands/project/planning/create-epic-plan.md` | `commands/planning/epic-plan.md` | 16 (JQL queries, epic fetches) |
| Implementation Plan | `commands/project/planning/create-implementation-plan.md` | `commands/planning/impl-plan.md` | 9 (ticket updates, plan publishing) |
| Execute Ticket | `commands/project/execution/execute-ticket.md` | `commands/execution/execute-ticket.md` | 9 (ticket fetch, status transitions) |
| Complete Ticket | `commands/project/execution/complete-ticket.md` | `commands/execution/complete-ticket.md` | 12 (status transitions, plan updates) |
| Complete Epic | `commands/project/retrospectives/complete-epic.md` | `commands/retrospectives/complete-epic.md` | 11 (epic closure, doc moves) |

**Sources:** [docs/v0.5.0-plan.md:197-221]()

### Discovery Commands: Full Rewrite

The three discovery commands received full rewrites (not just abstraction) because they shifted from Jira-epic-based to topic-based input:

| Command | Old Path | New Path | Change Type |
|---------|----------|----------|-------------|
| Create Discovery | `commands/project/discovery/create-epic-discovery.md` | `commands/discovery/create.md` | Full rewrite (topic-based input, local sources) |
| Synthesize Discovery | `commands/project/discovery/synthesize-discovery.md` | `commands/discovery/synthesize.md` | Full rewrite (produces epics + tickets) |
| Approve Synthesis | `commands/project/discovery/approve-synthesis.md` | `commands/discovery/approve.md` | Full rewrite (epic creation, not assumption) |

The rewrite merges backend abstraction with the architectural shift described in [3.1](#3.1).

**Sources:** [docs/v0.5.0-plan.md:233-283]()

### New Intake Commands: Backend-Aware from Start

Three new intake commands were created with backend abstraction built-in:

| Command | Path | Backend Dependency |
|---------|------|-------------------|
| Document Codebase | `commands/intake/document-codebase.md` | None (local filesystem only) |
| Capture Behavior | `commands/intake/capture-behavior.md` | None (local filesystem only) |
| Create System Description | `commands/intake/create-system-description.md` | `documentation` backend for output location |

**Sources:** [docs/v0.5.0-plan.md:287-356]()

---

## Directory Structure

### Final File Layout (Post-v0.5.0)

```mermaid
graph TB
    subgraph "Project Root"
        CONFIG[".claude/workflow-config.json"]
    end
    
    subgraph "commands/"
        REF["references/<br/>9 backend files"]
        INTAKE["intake/<br/>3 commands + 2 refs"]
        DISC["discovery/<br/>3 commands"]
        PLAN["planning/<br/>2 commands"]
        EXEC["execution/<br/>2 commands"]
        RETRO["retrospectives/<br/>1 command"]
        CG["common-ground/<br/>1 command"]
    end
    
    subgraph "commands/references/"
        WFSCHEMA["workflow-config-schema.md"]
        CFGRES["config-resolution.md"]
        T_L["ticketing-local.md"]
        T_J["ticketing-jira.md"]
        T_G["ticketing-github-issues.md"]
        D_L["docs-local.md"]
        D_C["docs-confluence.md"]
        D_W["docs-github-wiki.md"]
        STRUCT["local-docs-structure.md"]
    end
    
    CONFIG -.->|read by| DISC
    CONFIG -.->|read by| PLAN
    CONFIG -.->|read by| EXEC
    CONFIG -.->|read by| RETRO
    
    REF --> WFSCHEMA
    REF --> CFGRES
    REF --> T_L
    REF --> T_J
    REF --> T_G
    REF --> D_L
    REF --> D_C
    REF --> D_W
    REF --> STRUCT
```

**Title:** v0.5.0 Directory Structure with Backend References

**Sources:** [docs/v0.5.0-plan.md:453-523]()

### File Count Impact

The backend adapter pattern adds files but excludes them from the workflow count:

| Category | Count | Counted in version.json? |
|----------|-------|-------------------------|
| Workflow commands (Phase 1-4) | 11 | Yes |
| Backend reference files | 9 | No (excluded by `scripts/update-docs.py`) |
| Intake reference files | 2 | No (under `intake/references/`) |
| Common Ground command | 1 | No (special utility, not phase-based) |

**Total workflow count remains 11** despite adding 11 reference files.

**Sources:** [docs/v0.5.0-plan.md:176-187](), [ROADMAP.md:74]()

---

## Implementation Status

### Completed Work

As of the v0.5.0 planning phase:

- [x] YAML workflow definition schema created
- [x] Per-command YAML files created (12 files)
- [x] Phase and command documentation created (`docs/workflow/`)
- [x] Workflow manifest DAG created (`commands/workflow-manifest.yaml`)

**Sources:** [specs/v050-roadmap-consolidation.spec.md:226-231]()

### Pending Work

Backend adapter implementation is divided into chunks:

| Chunk | Description | Files | Status |
|-------|-------------|-------|--------|
| 1 | Backend adapter foundation (9 reference files + script fix) | 9 new, 1 modified | Pending |
| 2 | Decouple non-discovery commands | 5 modified | Pending (depends on Chunk 1) |
| 3 | Discovery command rework | 3 modified | Pending (depends on Chunk 1) |
| 4 | Intake commands | 5 new | Pending (depends on Chunk 1) |
| 5 | Feature-forge integration | 1 new, 6 modified | Pending (depends on Chunks 2-4) |
| 6 | Directory restructure | Moves + renames | Pending (depends on Chunks 1-5) |
| 7 | Documentation + validation | 8 modified | Pending (depends on Chunk 6) |

**Sources:** [docs/v0.5.0-plan.md:147-742]()

### Verification Commands

Post-implementation validation checks:

```bash
# Verify no hardcoded vendor refs in commands
grep -r "Jira\|Confluence\|JQL" commands/{discovery,planning,execution,retrospectives,intake}/

# Verify reference files excluded from count
python scripts/update-docs.py --dry-run
# Should report 11 workflows

# Verify all commands have routing tables
grep -c "Backend Operations Reference" commands/**/*.md
# Should return 11
```

**Sources:** [docs/v0.5.0-plan.md:228-231](), [docs/v0.5.0-plan.md:554-581]()

---

# Page: Roadmap and Future Plans

# Roadmap and Future Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



This document describes the planned development trajectory for the claude-skills repository from the current version (v0.4.7) through v1.0.0 and beyond. It covers upcoming features, architectural changes, and the rationale for the sequencing of major work streams.

For details on the current skill system architecture, see [Skill Architecture](#2.1). For workflow command usage patterns, see [Workflow Lifecycle Phases](#3.1). For contribution guidelines during development, see [Development Guide](#8).

---

## Current Status

**Version:** v0.4.7 (Released January 2026)

The repository currently contains:
- **66 Skills** across 12 domains
- **365 Reference Files** implementing progressive disclosure architecture
- **9 Workflow Commands** managing epic lifecycle from discovery through retrospectives
- **50% Token Reduction** achieved through selective reference loading
- Atlassian MCP integration for Jira/Confluence operations

Sources: [ROADMAP.md:1-13]()

---

## Development Timeline

```mermaid
graph LR
    V042["v0.4.7<br/>(Current)<br/>January 2026"]
    V050["v0.5.0<br/>Workflow<br/>Overhaul"]
    V060["v0.6.0<br/>Local-First<br/>Config"]
    V070["v0.7.0<br/>Enhanced<br/>Routing"]
    V100["v1.0.0<br/>Stable<br/>Release"]
    
    V042 --> V050
    V050 --> V060
    V060 --> V070
    V070 --> V100
    
    V050_SCOPE["Backend Adapters<br/>Intake Commands<br/>Discovery Rework"]
    V060_SCOPE["Per-Project Config<br/>Workflow State<br/>Context Persistence"]
    V070_SCOPE["Skill Metadata<br/>Cross-Domain Links<br/>Common Ground Hooks"]
    V100_SCOPE["Production Ready<br/>Security Audit<br/>Long-term Support"]
    
    V050 -.-> V050_SCOPE
    V060 -.-> V060_SCOPE
    V070 -.-> V070_SCOPE
    V100 -.-> V100_SCOPE
```

**Diagram: Version Progression and Major Features**

The roadmap follows a sequential dependency pattern where each version builds on capabilities introduced in the previous release. v0.5.0 establishes backend flexibility, v0.6.0 adds per-project customization, v0.7.0 enhances skill intelligence, and v1.0.0 provides production stability.

Sources: [ROADMAP.md:16-22](), [docs/v0.5.0-plan.md:1-26]()

---

## Version 0.5.0: Workflow Overhaul

**Status:** Planned | **Focus:** Backend decoupling and workflow lifecycle redesign

### Scope

v0.5.0 removes the hard dependency on Jira/Confluence by introducing a backend adapter pattern that allows workflow commands to operate against local files, GitHub Issues, or Jira/Confluence based on per-project configuration.

**Core Changes:**
- Backend adapter pattern via `.claude/workflow-config.json`
- Namespace simplification from `project:phase:action` to `phase:action`
- Three new intake commands for project onboarding
- Discovery rework to support topic-based research
- Epic creation fix (GitHub issue #103)
- 11 total commands (3 new, 7 reworked, 1 removed)

Sources: [ROADMAP.md:42-46](), [docs/v0.5.0-plan.md:7-15]()

### Backend Adapter Architecture

```mermaid
graph TB
    subgraph "Consumer Project"
        CONFIG[".claude/workflow-config.json<br/>{ticketing: 'local'|'jira'|'github-issues'<br/>documentation: 'local'|'confluence'|'github-wiki'}"]
    end
    
    subgraph "Command Execution"
        CMD["Workflow Command<br/>(discovery:create,<br/>planning:epic-plan, etc.)"]
        PHASE0["Phase 0:<br/>Config Resolution"]
    end
    
    subgraph "Backend Reference Files"
        TICK_LOCAL["ticketing-local.md<br/>YAML frontmatter<br/>docs/epics/{phase}/{epic}/"]
        TICK_JIRA["ticketing-jira.md<br/>Atlassian MCP<br/>atlassian-mcp skill"]
        TICK_GH["ticketing-github-issues.md<br/>gh CLI<br/>labels + milestones"]
        
        DOCS_LOCAL["docs-local.md<br/>Structured docs/<br/>Docusaurus setup"]
        DOCS_CONF["docs-confluence.md<br/>Atlassian MCP<br/>atlassian-mcp skill"]
        DOCS_WIKI["docs-github-wiki.md<br/>gh CLI<br/>wiki pages"]
    end
    
    subgraph "Abstract Operations"
        OPS["create_epic()<br/>create_ticket()<br/>transition_status()<br/>publish_document()<br/>move_document()"]
    end
    
    CMD --> PHASE0
    PHASE0 --> CONFIG
    
    CONFIG -->|"ticketing: 'local'"| TICK_LOCAL
    CONFIG -->|"ticketing: 'jira'"| TICK_JIRA
    CONFIG -->|"ticketing: 'github-issues'"| TICK_GH
    
    CONFIG -->|"documentation: 'local'"| DOCS_LOCAL
    CONFIG -->|"documentation: 'confluence'"| DOCS_CONF
    CONFIG -->|"documentation: 'github-wiki'"| DOCS_WIKI
    
    TICK_LOCAL --> OPS
    TICK_JIRA --> OPS
    TICK_GH --> OPS
    DOCS_LOCAL --> OPS
    DOCS_CONF --> OPS
    DOCS_WIKI --> OPS
    
    OPS --> CMD
```

**Diagram: Backend Adapter Resolution Pattern**

Each workflow command implements a Phase 0 step that loads `.claude/workflow-config.json` from the consumer project root, then loads the appropriate backend-specific reference files from `commands/references/`. Commands use abstract operations like "create ticket" or "publish document" rather than hardcoded Jira/Confluence API calls.

Sources: [ROADMAP.md:48-51](), [docs/v0.5.0-plan.md:31-46]()

### Intake Phase Commands

Three new commands establish project context before feature work begins:

| Command | Purpose | Output | YAML Definition |
|---------|---------|--------|-----------------|
| `intake:document-codebase` | Generate docstrings for undocumented functions/classes | Documentation report | `commands/intake/document-codebase.yaml` |
| `intake:capture-behavior` | Create characterization tests for untested code | Test suite + coverage report | `commands/intake/capture-behavior.yaml` |
| `intake:create-system-description` | Generate SOC2-style system overview | `docs/system-description.md` | `commands/intake/create-system-description.yaml` |

These commands run once during project onboarding to establish a documented, tested baseline with a comprehensive system description that subsequent workflow commands reference.

Sources: [ROADMAP.md:53-55](), [docs/v0.5.0-plan.md:295-340](), [docs/v0.5.0-narrative.md:12-44]()

### Discovery Rework

The discovery phase changes from epic-centric to topic-centric:

**v0.4.x Behavior:**
- `project:discovery:create-epic-discovery` requires an existing Jira epic key
- Assumes ticketing artifacts already exist
- Produces tickets only, not epics

**v0.5.0 Behavior:**
- `discovery:create` accepts a **topic** (value proposition, feature area, research question)
- Accepts local sources (markdown files, PDFs, URLs, meeting notes, feature-forge specs)
- `discovery:approve` **creates epics first**, then creates tickets linked to those epics
- Fixes GitHub issue #103 (epic creation gap)

Sources: [ROADMAP.md:57-59](), [docs/v0.5.0-plan.md:74-83](), [docs/v0.5.0-narrative.md:104-141]()

### Feature-Forge Integration

The `feature-forge` skill integrates with the workflow lifecycle:

**System Description Context:**
- Feature-forge reads `docs/system-description.md` before interviews
- Skip questions already answered by system description
- Reference existing components/APIs during structured interviews

**Discovery Recommendation:**
- Every interview question includes standing option: "Needs additional discovery"
- Flagged unknowns surface as Discovery Recommendation section in spec
- Present options: run discovery, skip to planning, or handle research separately

**Skill-Aware Ticket Generation:**
- Planning commands (`planning:epic-plan`, `planning:impl-plan`) read installed skills from consumer project
- Ticket descriptions explicitly reference appropriate skills
- Example: React component ticket includes "Invoke `react-expert` for implementation"

Sources: [ROADMAP.md:61-63](), [docs/v0.5.0-plan.md:361-448](), [docs/v0.5.0-narrative.md:80-100]()

### Namespace Changes

Command paths simplify by dropping the `project:` prefix:

| Old Command | New Command | File Path |
|-------------|-------------|-----------|
| `project:discovery:create-epic-discovery` | `discovery:create` | `commands/discovery/create.md` |
| `project:discovery:synthesize-discovery` | `discovery:synthesize` | `commands/discovery/synthesize.md` |
| `project:discovery:approve-synthesis` | `discovery:approve` | `commands/discovery/approve.md` |
| `project:planning:create-epic-plan` | `planning:epic-plan` | `commands/planning/epic-plan.md` |
| `project:planning:create-implementation-plan` | `planning:impl-plan` | `commands/planning/impl-plan.md` |
| `project:execution:execute-ticket` | `execution:execute-ticket` | `commands/execution/execute-ticket.md` |
| `project:execution:complete-ticket` | `execution:complete-ticket` | `commands/execution/complete-ticket.md` |
| `project:retrospectives:complete-epic` | `retrospectives:complete-epic` | `commands/retrospectives/complete-epic.md` |
| `project:retrospectives:complete-sprint` | **REMOVED** | — |

Directory structure changes from `commands/project/{phase}/` to `commands/{phase}/`.

Sources: [ROADMAP.md:64-66](), [docs/v0.5.0-plan.md:49-67](), [docs/v0.5.0-plan.md:453-523]()

### Implementation Status

```mermaid
graph TB
    subgraph "Completed"
        YAML["YAML Workflow Definitions<br/>commands/workflow-manifest.yaml<br/>12 command definitions<br/>18 phase/command docs"]
        NARRATIVE["Narrative Restructure<br/>docs/v0.5.0-narrative.md<br/>Per-command input/output format"]
    end
    
    subgraph "GitHub Issues - v0.5.0 Milestone"
        I62["#62: Backend Adapter Pattern<br/>9 reference files<br/>Config resolution"]
        I119["#119: Backend Adapter Refs<br/>ticketing-*.md<br/>docs-*.md"]
        I120["#120: Intake Commands<br/>3 new commands<br/>2 reference files"]
        I121["#121: Discovery Rework<br/>Topic-based input<br/>Epic creation fix"]
        I122["#122: Feature-Forge Integration<br/>System context<br/>Skill-aware tickets"]
        I123["#123: Namespace Change<br/>Directory restructure<br/>commands/project → commands/"]
        I126["#126: CI Portability Check<br/>npx skills detection<br/>GitHub Actions"]
    end
    
    subgraph "Dependencies"
        I62 --> I119
        I119 --> I120
        I119 --> I121
        I119 --> I122
        I120 --> I123
        I121 --> I123
        I122 --> I123
    end
    
    YAML -.-> I62
    NARRATIVE -.-> I122
```

**Diagram: v0.5.0 Implementation Dependency Graph**

Phase 1 (YAML definitions and narrative) completed as part of roadmap consolidation spec. Remaining work tracked via GitHub issues #62, #119-123, #126.

Sources: [ROADMAP.md:67-76](), [docs/v0.5.0-plan.md:133-148](), [specs/v050-roadmap-consolidation.spec.md:226-297]()

---

## Version 0.6.0: Local-First Configuration

**Status:** Planned | **Focus:** Per-project customization and workflow state management

### Scope

v0.6.0 migrates configuration from global to per-project, enabling teams to customize skill sets and workflow behavior per repository. This version provides the foundation for stateful workflow execution and persistent context.

**Core Changes:**
- Global-to-local config migration (GitHub Discussion #112)
- Per-project skill activation via `.claude/skills/`
- Context persistence across workflow phases (#50)
- State validation preventing out-of-order command execution (#51)
- Error recovery with resume/rollback/retry (#52)
- Shared checkpoint templates (#53)
- Regression test suite for workflow commands (#54)
- Performance and security testing integration (#55)
- Common Ground local storage (#109)

Sources: [ROADMAP.md:79-99]()

### Configuration Migration Pattern

```mermaid
graph TB
    subgraph "v0.4.x: Global Configuration"
        GLOBAL_INSTALL["~/.claude/plugins/<br/>fullstack-dev-skills/<br/>66 skills always active"]
        GLOBAL_COMMON["~/.claude/common-ground/<br/>All projects share config"]
    end
    
    subgraph "v0.6.0: Per-Project Configuration"
        PROJECT[".claude/<br/>project root"]
        SKILLS_CONFIG[".claude/skills/<br/>Selective activation"]
        WORKFLOW_CONFIG[".claude/workflow-config.json<br/>Backend selection"]
        COMMON_LOCAL[".claude/common-ground/<br/>{project}/ground.index.json"]
        STATE[".claude/workflow-state.json<br/>Phase progression<br/>Command history"]
    end
    
    subgraph "Meta-Skill System"
        ANALYZER["project-analyzer skill<br/>Analyzes codebase<br/>Recommends skills"]
        INSTALL["Selective Installation<br/>activate('react-expert')<br/>activate('nestjs-expert')"]
    end
    
    GLOBAL_INSTALL -.->|"Migration"| SKILLS_CONFIG
    GLOBAL_COMMON -.->|"Migration"| COMMON_LOCAL
    
    PROJECT --> SKILLS_CONFIG
    PROJECT --> WORKFLOW_CONFIG
    PROJECT --> COMMON_LOCAL
    PROJECT --> STATE
    
    ANALYZER --> INSTALL
    INSTALL --> SKILLS_CONFIG
```

**Diagram: Global-to-Local Configuration Migration**

The migration introduces a project analyzer that scans the codebase and recommends appropriate skills. Teams selectively activate skills per repository rather than loading all 66 skills globally.

Sources: [ROADMAP.md:85-87](), [docs/v0.5.0-plan.md:17-19]()

### Workflow State Management

The workflow infrastructure enhancements depend on per-project configuration being available:

| Feature | GitHub Issue | Description |
|---------|--------------|-------------|
| Context Persistence | #50 | Auto-store epic workflow state in `.claude/workflow-state.json` |
| State Validation | #51 | Prevent commands from running out of order (e.g., `execution:execute-ticket` before `planning:impl-plan`) |
| Error Recovery | #52 | Resume/rollback/retry mechanisms for failed command executions |
| Shared Templates | #53 | Centralize checkpoint patterns across all workflow commands |
| Regression Testing | #54 | Automated execution testing for workflow command sequences |
| Performance/Security | #55 | Systematic integration testing with security audit integration |

Each feature requires `.claude/workflow-state.json` for persistence, which is a per-project file introduced in v0.6.0.

Sources: [ROADMAP.md:89-96](), [specs/v050-roadmap-consolidation.spec.md:246-247]()

### Common Ground Local Storage

GitHub issue #109 moves Common Ground assumption tracking from global to per-project:

**Current (v0.4.x):** `~/.claude/common-ground/{project}/ground.index.json` (keyed by project path)

**v0.6.0:** `.claude/common-ground/ground.index.json` (stored in project root)

This enables project-specific assumptions to be version-controlled and shared across team members.

Sources: [ROADMAP.md:98-99](), [specs/v050-roadmap-consolidation.spec.md:247]()

---

## Version 0.7.0: Enhanced Skill Routing

**Status:** Planned | **Focus:** Skill metadata enhancement and intelligent routing

### Scope

v0.7.0 improves skill discovery and routing through enhanced metadata and cross-domain recommendations. It also integrates Common Ground with the workflow lifecycle established in v0.5.0.

**Core Changes:**
- Cross-domain skill recommendations (#65)
- Enhanced routing logic with context-aware selection (#66)
- Skill dependency mapping and DAG visualization (#68)
- Structured metadata enhancement (#69)
- Common Ground SessionStart hook (#108)
- Progressive disclosure for assumption surfacing (#110)
- UserPromptSubmit hook for contextual checks (#111)

Sources: [ROADMAP.md:102-118]()

### Skill Metadata Enhancement

GitHub issue #69 defines the structured metadata schema:

```yaml
# Example: skills/react-expert/SKILL.md frontmatter
name: react-expert
description: "React 18+ specialist with Server Components, Suspense, and modern patterns"
triggers:
  - "react"
  - "jsx"
  - "server components"
role: specialist
scope: implementation
output-format: code
metadata:
  domain: ["frontend", "web"]
  complementary: ["typescript-expert", "test-master"]
  prerequisite: []
  alternative: ["vue-expert", "angular-expert"]
  compatibility:
    languages: ["typescript", "javascript"]
    frameworks: ["next.js", "remix", "vite"]
```

The `metadata.*` field provides structured relationship data consumed by both agents (for runtime cross-references) and the documentation site (for internal link generation).

Sources: [ROADMAP.md:110-111](), [docs/ideas/documentation-site.md:41-54]()

### Cross-Reference System Enhancement

```mermaid
graph TB
    subgraph "Skill Metadata (YAML)"
        REACT["react-expert<br/>metadata.complementary:<br/>['typescript-expert',<br/>'test-master']"]
        TS["typescript-expert<br/>metadata.complementary:<br/>['react-expert',<br/>'nestjs-expert']"]
        TEST["test-master<br/>metadata.complementary:<br/>['react-expert',<br/>'debugging-wizard']"]
    end
    
    subgraph "Runtime Cross-References"
        CROSSREF["CrossRefChecker<br/>validate-skills.py:285-324<br/>Bidirectional validation"]
        ROUTING["Enhanced Routing Logic<br/>Context-aware selection<br/>Multi-skill workflows"]
    end
    
    subgraph "Documentation Site"
        LINKS["Internal Link Graph<br/>< a href='/skills/typescript-expert' ><br/>SEO + LLM retrieval"]
    end
    
    REACT --> CROSSREF
    TS --> CROSSREF
    TEST --> CROSSREF
    
    CROSSREF -->|"Validated"| ROUTING
    CROSSREF -->|"Validated"| LINKS
    
    ROUTING -.->|"Issue #65"| REACT
    LINKS -.->|"Issue #69"| REACT
```

**Diagram: Skill Metadata Flow and Validation**

The `CrossRefChecker` class validates bidirectional relationships in skill metadata. Enhanced routing logic (#66) uses these relationships for context-aware skill selection. The documentation site (#69) transforms metadata into HTML internal links.

Sources: [ROADMAP.md:106-111](), [docs/ideas/documentation-site.md:41-54]()

### Common Ground Integration

Common Ground enhancements depend on both per-project config (v0.6.0) and the workflow lifecycle (v0.5.0):

| Feature | GitHub Issue | Integration Point |
|---------|--------------|-------------------|
| SessionStart Hook | #108 | Automatically surface assumptions when agent conversation begins |
| Progressive Disclosure | #110 | Phased assumption surfacing based on confidence tiers (ESTABLISHED → WORKING → OPEN) |
| UserPromptSubmit Hook | #111 | Contextual assumption checks before executing commands |

The optimal invocation points within the v0.5.0 workflow need to be determined during v0.7.0 implementation.

Sources: [ROADMAP.md:112-116](), [specs/v050-roadmap-consolidation.spec.md:251-254]()

### Smart Skill Discovery

GitHub issue #64 consolidates semantic search and ranking features:

**Scope (requires third-party tooling evaluation):**
- Vector embeddings for skill descriptions
- Semantic search via MCP tool integration
- Context analysis for automatic skill activation
- Usage-history-based routing

**Status:** Converted to GitHub Discussion (needs feasibility assessment)

Issues #70, #71, #72 merged into #64 as they all require similar infrastructure for semantic search and embeddings.

Sources: [ROADMAP.md:117-119](), [specs/v050-roadmap-consolidation.spec.md:320-336]()

---

## Version 1.0.0: Stable Release

**Status:** Planned | **Focus:** Production readiness and long-term support

### Production Readiness Checklist

```mermaid
graph TB
    subgraph "Quality Assurance"
        TEST["Comprehensive Test Coverage<br/>Unit + Integration + E2E"]
        BENCH["Performance Benchmarks<br/>Baseline metrics established"]
        AUDIT["Security Audit<br/>Dependency scanning<br/>Code review"]
    end
    
    subgraph "Documentation"
        DOCS["Complete Documentation<br/>All commands + skills + config"]
        MIGRATION["Migration Guides<br/>v0.4 → v0.5 → v0.6 → v0.7 → v1.0"]
        API["API Stability Guarantees<br/>Semantic versioning"]
    end
    
    subgraph "Support Infrastructure"
        SEMVER["Semantic Versioning Commitment<br/>MAJOR.MINOR.PATCH"]
        COMPAT["Backward Compatibility<br/>Within major version"]
        LTS["Long-term Support Model<br/>Previous minor version maintained"]
    end
    
    TEST --> DOCS
    BENCH --> DOCS
    AUDIT --> DOCS
    
    DOCS --> SEMVER
    MIGRATION --> COMPAT
    API --> COMPAT
    
    SEMVER --> LTS
    COMPAT --> LTS
```

**Diagram: v1.0.0 Production Readiness Requirements**

v1.0.0 establishes the baseline for production use with comprehensive testing, security auditing, complete documentation, and long-term support commitments.

Sources: [ROADMAP.md:122-137]()

### Semantic Versioning Commitment

| Version Type | Scope | Examples |
|--------------|-------|----------|
| **MAJOR** | Breaking changes, major architecture shifts | v2.0.0: Command interface redesign, metadata format change |
| **MINOR** | New features, new skills, backward-compatible additions | v1.1.0: +5 skills, new workflow phase |
| **PATCH** | Bug fixes, documentation updates, minor improvements | v1.0.1: Fix skill validation, update guides |

**Release Cadence:**
- Minor versions: Quarterly
- Patch versions: As needed
- Major versions: When significant architecture changes occur

**Backward Compatibility:**
- Skills maintain compatibility within major versions
- Deprecation notices provided one minor version in advance
- Migration guides for breaking changes
- Support for previous minor version maintained

Sources: [ROADMAP.md:176-193]()

---

## Beyond v1.0.0: Future Considerations

Post-v1.0.0 exploratory features:

| Feature | Description | Feasibility |
|---------|-------------|-------------|
| Community Marketplace | User-contributed skills with review/approval process | Requires moderation infrastructure |
| Plugin Architecture | Custom integrations beyond MCP servers | Depends on Agent Skills spec evolution |
| Team Collaboration | Multi-agent workflows with role assignment | Requires agent-to-agent communication protocol |
| IDE Integrations | Native VS Code/JetBrains extensions | Language-specific implementation effort |
| CI/CD Connectors | GitHub Actions/GitLab CI workflow integration | Depends on CI provider APIs |

These features are not committed to any version. They represent potential directions based on community feedback and technical feasibility assessments.

Sources: [ROADMAP.md:140-147]()

---

## Contributing to the Roadmap

### Feature Suggestion Process

```mermaid
graph LR
    IDEA["Feature Idea"]
    ISSUE["GitHub Issue<br/>enhancement label<br/>Template"]
    DISCUSS["Community Discussion<br/>Upvotes + refinement"]
    TRIAGE["Maintainer Triage<br/>Assign to milestone<br/>or needs-third-party"]
    IMPLEMENT["Implementation<br/>Pull request"]
    
    IDEA --> ISSUE
    ISSUE --> DISCUSS
    DISCUSS --> TRIAGE
    TRIAGE -->|"Approved"| IMPLEMENT
    TRIAGE -->|"Needs research"| DISCUSS
```

**Diagram: Feature Request Lifecycle**

**Steps:**
1. Open GitHub issue with `enhancement` label
2. Use feature request template
3. Explain use case and expected benefits
4. Community votes via reactions and comments
5. Maintainers assign to appropriate milestone or mark `needs-third-party` for features requiring evaluation

Sources: [ROADMAP.md:150-173]()

### Priority Voting

Community members influence prioritization by:
- **Reacting** to existing feature requests (👍 = high priority)
- **Commenting** with specific use cases
- **Refining** feature specifications through discussion
- **Contributing** pull requests for approved features

Features with significant community engagement receive higher priority during milestone planning.

Sources: [ROADMAP.md:159-162]()

### Skill Contributions

Contributors can add skills outside the formal roadmap:
- Follow skill authorship standards (see [Creating and Modifying Skills](#2.4))
- Submit pull requests for new skills
- Improve existing skill documentation and reference files
- Validation occurs via `scripts/validate-skills.py` (see [Skill Validation](#7.1))

Sources: [ROADMAP.md:164-167]()

---

## Version Dependencies and Release Sequence

```mermaid
graph TB
    V040["v0.4.7<br/>(Current)<br/>66 skills<br/>9 commands<br/>Jira/Confluence only"]
    
    V050["v0.5.0<br/>Backend Adapters<br/>Intake Phase<br/>Discovery Rework"]
    
    V060["v0.6.0<br/>Local Config<br/>Context Persistence<br/>State Validation"]
    
    V070["v0.7.0<br/>Skill Metadata<br/>Cross-Domain Links<br/>Common Ground Hooks"]
    
    V100["v1.0.0<br/>Test Coverage<br/>Security Audit<br/>LTS Commitment"]
    
    V040 -->|"Backend flexibility enables"| V050
    V050 -->|"Per-project config requires"| V060
    V060 -->|"Local state enables"| V070
    V070 -->|"Feature complete enables"| V100
    
    V050_BLOCK["Blocks: #50-55<br/>(need local config)"]
    V060_BLOCK["Blocks: #108-111<br/>(need workflow lifecycle)"]
    V070_BLOCK["Blocks: v1.0.0<br/>(need feature freeze)"]
    
    V050 -.->|"Unblocks"| V050_BLOCK
    V060 -.->|"Unblocks"| V060_BLOCK
    V070 -.->|"Unblocks"| V070_BLOCK
    
    V050_BLOCK --> V060
    V060_BLOCK --> V070
    V070_BLOCK --> V100
```

**Diagram: Version Dependencies and Blocking Relationships**

Each version depends on capabilities introduced in the previous release:
- v0.6.0 requires v0.5.0's backend adapter pattern for per-project workflow configuration
- v0.7.0 requires v0.6.0's local config for skill activation and Common Ground storage
- v1.0.0 requires v0.7.0's feature set to be complete and stable

GitHub issues #50-55 (workflow infrastructure) moved from v0.5.0 to v0.6.0 because they depend on per-project configuration. Issues #108-111 (Common Ground enhancements) moved to v0.7.0 because they need both local config (v0.6.0) and the established workflow lifecycle (v0.5.0).

Sources: [ROADMAP.md:79-120](), [specs/v050-roadmap-consolidation.spec.md:246-254](), [specs/v050-roadmap-consolidation.spec.md:309-314]()

---

## File Structure Changes Across Versions

| Version | Structural Changes | Impact |
|---------|-------------------|--------|
| **v0.5.0** | `commands/project/` → `commands/`<br/>`commands/references/` (9 files)<br/>`commands/intake/` (3 commands) | Namespace simplification<br/>Backend adapter reference files<br/>New intake phase |
| **v0.6.0** | `.claude/skills/` per-project installation<br/>`.claude/workflow-state.json` state persistence<br/>`.claude/common-ground/` local storage | Per-project configuration<br/>Stateful workflow execution<br/>Version-controlled assumptions |
| **v0.7.0** | `skills/*/SKILL.md` frontmatter enhancement<br/>`metadata.*` structured relationships | Skill metadata schema v2<br/>Cross-reference validation |
| **v1.0.0** | No structural changes (stability freeze) | API stability guarantees<br/>Backward compatibility commitment |

Sources: [ROADMAP.md:42-137](), [docs/v0.5.0-plan.md:453-523]()

---

## Tracking Progress

**Primary Sources:**
- **GitHub Milestones:** [github.com/Jeffallan/claude-skills/milestones](https://github.com/Jeffallan/claude-skills/milestones)
- **Issues by Version:** Filter by milestone (v0.5.0, v0.6.0, v0.7.0, v1.0.0)
- **Release History:** [github.com/Jeffallan/claude-skills/releases](https://github.com/Jeffallan/claude-skills/releases)
- **Discussions:** [github.com/Jeffallan/claude-skills/discussions](https://github.com/Jeffallan/claude-skills/discussions)

**Documentation:**
- This roadmap: [ROADMAP.md:1-206]()
- v0.5.0 detailed plan: [docs/v0.5.0-plan.md:1-753]()
- v0.5.0 narrative walkthrough: [docs/v0.5.0-narrative.md:1-243]()

Sources: [ROADMAP.md:196-202]()

---

# Page: Version 0.5.0 Plans

# Version 0.5.0 Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/ideas/documentation-site.md](docs/ideas/documentation-site.md)
- [docs/v0.5.0-narrative.md](docs/v0.5.0-narrative.md)
- [docs/v0.5.0-plan.md](docs/v0.5.0-plan.md)
- [specs/v050-roadmap-consolidation.spec.md](specs/v050-roadmap-consolidation.spec.md)

</details>



## Purpose and Scope

This document details the v0.5.0 release plan for the claude-skills repository, which implements a major workflow overhaul. The release decouples workflow commands from hardcoded Jira/Confluence dependencies through a backend adapter pattern, introduces a project intake phase, reworks discovery to be topic-based rather than epic-based, and integrates the feature-forge skill into the workflow lifecycle.

For general workflow command documentation, see [Workflow Commands](#3). For Atlassian MCP setup (which becomes optional in v0.5.0), see [Atlassian MCP Integration](#3.2).

Sources: [ROADMAP.md:42-76](), [docs/v0.5.0-plan.md:1-26]()

---

## Release Overview

Version 0.5.0 transforms the workflow system from Jira/Confluence-specific to backend-agnostic through per-project configuration. The release includes 11 workflow commands (3 new, 7 reworked, 1 removed) and changes the namespace from `project:phase:action` to `phase:action`.

### Key Changes

| Category | Change | Impact |
|----------|--------|--------|
| **Backend Adapters** | Per-project config via `.claude/workflow-config.json` | Commands work with local files, Jira, or GitHub Issues |
| **Namespace** | `project:phase:action` → `phase:action` | Shorter command names, flattened directory structure |
| **Intake Phase** | 3 new commands | One-time project onboarding: documentation, characterization tests, system description |
| **Discovery** | Topic-based input, creates epics | Fixes issue #103 (epic creation gap) |
| **Feature-Forge** | System description context, discovery integration | Specs reference existing components, flag unknowns for research |
| **Directory** | `commands/project/` → `commands/` | Simpler file paths |
| **Command Count** | 12 → 11 | Removed `complete-sprint`, added 3 intake commands |

Sources: [ROADMAP.md:42-76](), [docs/v0.5.0-plan.md:6-20]()

---

## Backend Adapter Architecture

The backend adapter pattern introduces a configuration layer that routes workflow operations to pluggable backends. Each consumer project configures which ticketing and documentation systems to use via `.claude/workflow-config.json`.

### Configuration Resolution Flow

```mermaid
graph TB
    CMD["Workflow Command Invocation"]
    PHASE0["Phase 0: Config Resolution"]
    FIND["Load .claude/workflow-config.json"]
    DEFAULT["Default: local/local"]
    TICKET["Load commands/references/<br/>ticketing-{backend}.md"]
    DOCS["Load commands/references/<br/>docs-{backend}.md"]
    EXEC["Execute Command<br/>with Abstract Verbs"]
    
    CMD --> PHASE0
    PHASE0 --> FIND
    FIND -->|"Not found"| DEFAULT
    FIND -->|"Found"| TICKET
    DEFAULT --> TICKET
    TICKET --> DOCS
    DOCS --> EXEC
    
    EXEC -.->|"create ticket"| TICKET
    EXEC -.->|"publish document"| DOCS
```

**Backend Adapter Configuration Resolution**

Sources: [docs/v0.5.0-plan.md:31-45]()

### Configuration Schema

The `.claude/workflow-config.json` file defines backend choices:

```json
{
  "ticketing": "local",
  "documentation": "local"
}
```

Valid values:
- **ticketing**: `local`, `jira`, `github-issues`
- **documentation**: `local`, `confluence`, `github-wiki`

Sources: [ROADMAP.md:51](), [docs/v0.5.0-plan.md:36-44]()

### Backend Reference Files

Each backend has dedicated reference files at [commands/references/]():

| Backend | Reference File | Description |
|---------|---------------|-------------|
| **Local Ticketing** | `ticketing-local.md` | YAML frontmatter tickets in `docs/epics/{phase}/{epic}/tickets/` |
| **Jira Ticketing** | `ticketing-jira.md` | Jira operations via Atlassian MCP, cross-refs `atlassian-mcp` skill |
| **GitHub Issues** | `ticketing-github-issues.md` | GitHub Issues via `gh` CLI, labels as status, milestones as epics |
| **Local Docs** | `docs-local.md` | Markdown in structured `docs/` folder |
| **Confluence** | `docs-confluence.md` | Confluence via Atlassian MCP |
| **GitHub Wiki** | `docs-github-wiki.md` | GitHub Wiki via `gh` CLI |

Additional reference files:
- `workflow-config-schema.md` - JSON schema with validation rules
- `config-resolution.md` - Config loading algorithm, fallback behavior
- `local-docs-structure.md` - Directory structure with Docusaurus guidance

Sources: [docs/v0.5.0-plan.md:153-173](), [ROADMAP.md:48-51]()

---

## Namespace and Command Changes

The v0.5.0 release simplifies command names by dropping the `project:` prefix and flattening the directory structure from `commands/project/` to `commands/`.

### Command Namespace Mapping

```mermaid
graph LR
    subgraph "Old Namespace (v0.4.x)"
        OLD_DISC["commands/project/discovery/<br/>create-epic-discovery.md"]
        OLD_PLAN["commands/project/planning/<br/>create-epic-plan.md"]
        OLD_EXEC["commands/project/execution/<br/>execute-ticket.md"]
        OLD_RETRO["commands/project/retrospectives/<br/>complete-epic.md"]
        OLD_SPRINT["commands/project/retrospectives/<br/>complete-sprint.md"]
    end
    
    subgraph "New Namespace (v0.5.0)"
        NEW_INT["commands/intake/<br/>document-codebase.md<br/>capture-behavior.md<br/>create-system-description.md"]
        NEW_DISC["commands/discovery/<br/>create.md<br/>synthesize.md<br/>approve.md"]
        NEW_PLAN["commands/planning/<br/>epic-plan.md<br/>impl-plan.md"]
        NEW_EXEC["commands/execution/<br/>execute-ticket.md<br/>complete-ticket.md"]
        NEW_RETRO["commands/retrospectives/<br/>complete-epic.md"]
        NEW_CG["commands/common-ground/<br/>common-ground.md"]
    end
    
    OLD_DISC --> NEW_DISC
    OLD_PLAN --> NEW_PLAN
    OLD_EXEC --> NEW_EXEC
    OLD_RETRO --> NEW_RETRO
    OLD_SPRINT -.->|"DELETED"| NEW_RETRO
    
    style NEW_INT fill:#e1f5e1,stroke:#333
    style OLD_SPRINT fill:#ffe1e1,stroke:#333
```

**Command Migration from v0.4.x to v0.5.0**

Sources: [docs/v0.5.0-plan.md:48-66](), [ROADMAP.md:64-65]()

### Complete Command Mapping

| Old Command | New Command | Status | File Path Change |
|-------------|-------------|--------|------------------|
| `project:discovery:create-epic-discovery` | `discovery:create` | Reworked | `commands/project/discovery/create-epic-discovery.md` → `commands/discovery/create.md` |
| `project:discovery:synthesize-discovery` | `discovery:synthesize` | Reworked | `commands/project/discovery/synthesize-discovery.md` → `commands/discovery/synthesize.md` |
| `project:discovery:approve-synthesis` | `discovery:approve` | Reworked | `commands/project/discovery/approve-synthesis.md` → `commands/discovery/approve.md` |
| `project:planning:create-epic-plan` | `planning:epic-plan` | Reworked | `commands/project/planning/create-epic-plan.md` → `commands/planning/epic-plan.md` |
| `project:planning:create-implementation-plan` | `planning:impl-plan` | Reworked | `commands/project/planning/create-implementation-plan.md` → `commands/planning/impl-plan.md` |
| `project:execution:execute-ticket` | `execution:execute-ticket` | Reworked | `commands/project/execution/execute-ticket.md` → `commands/execution/execute-ticket.md` |
| `project:execution:complete-ticket` | `execution:complete-ticket` | Reworked | `commands/project/execution/complete-ticket.md` → `commands/execution/complete-ticket.md` |
| `project:retrospectives:complete-epic` | `retrospectives:complete-epic` | Reworked | `commands/project/retrospectives/complete-epic.md` → `commands/retrospectives/complete-epic.md` |
| `project:retrospectives:complete-sprint` | *(removed)* | Deleted | Retros at epic level only |
| *(new)* | `intake:document-codebase` | New | `commands/intake/document-codebase.md` |
| *(new)* | `intake:capture-behavior` | New | `commands/intake/capture-behavior.md` |
| *(new)* | `intake:create-system-description` | New | `commands/intake/create-system-description.md` |

Sources: [docs/v0.5.0-plan.md:53-66](), [ROADMAP.md:64-65]()

### Script Updates

The [scripts/update-docs.py:84-89]() script requires updates to accommodate the new structure:

1. **Directory path change**: `COMMANDS_DIR = "commands"` (was `"commands/project"`)
2. **Reference file exclusion**: Modified `count_workflows()` to exclude `references/` subdirectories
3. **Common-ground exclusion**: Exclude `common-ground/` from workflow count

Sources: [docs/v0.5.0-plan.md:175-186](), [docs/v0.5.0-plan.md:491-505]()

---

## Discovery Phase Rework

The discovery phase undergoes a complete redesign to be topic-based rather than epic-based. The v0.4.x flow required a pre-existing Jira epic; the v0.5.0 flow starts from a research topic and creates epics as output, fixing issue #103.

### Discovery Flow Comparison

```mermaid
graph TB
    subgraph "v0.4.x Flow (Epic-Based)"
        V4_EPIC["Pre-existing Jira Epic"]
        V4_CREATE["project:discovery:<br/>create-epic-discovery"]
        V4_CONF["Create Confluence Page"]
        V4_SYNTH["project:discovery:<br/>synthesize-discovery"]
        V4_APPROVE["project:discovery:<br/>approve-synthesis"]
        V4_TICKETS["Create Tickets<br/>Linked to Epic"]
        
        V4_EPIC --> V4_CREATE
        V4_CREATE --> V4_CONF
        V4_CONF --> V4_SYNTH
        V4_SYNTH --> V4_APPROVE
        V4_APPROVE --> V4_TICKETS
    end
    
    subgraph "v0.5.0 Flow (Topic-Based)"
        V5_TOPIC["Topic: Value Proposition,<br/>Feature Area, Research Question"]
        V5_SOURCES["Local Sources:<br/>specs/{name}.spec.md,<br/>meeting notes, PDFs, URLs"]
        V5_CREATE["discovery:create"]
        V5_WORKSPACE["Discovery Workspace:<br/>docs/discovery/{topic}/"]
        V5_RESEARCH["[HUMAN RESEARCH]<br/>Interviews, Spikes, Analysis"]
        V5_SYNTH["discovery:synthesize"]
        V5_PROPOSAL["Proposed Epic + Ticket<br/>Structure"]
        V5_APPROVE["discovery:approve"]
        V5_EPICS["Create Epics THEN Tickets"]
        
        V5_TOPIC --> V5_CREATE
        V5_SOURCES --> V5_CREATE
        V5_CREATE --> V5_WORKSPACE
        V5_WORKSPACE --> V5_RESEARCH
        V5_RESEARCH --> V5_SYNTH
        V5_SYNTH --> V5_PROPOSAL
        V5_PROPOSAL --> V5_APPROVE
        V5_APPROVE --> V5_EPICS
    end
    
    style V4_EPIC fill:#ffe1e1,stroke:#333
    style V5_EPICS fill:#e1f5e1,stroke:#333
```

**Discovery Phase Evolution: v0.4.x Epic-Based vs v0.5.0 Topic-Based**

Sources: [docs/v0.5.0-plan.md:233-283](), [docs/v0.5.0-narrative.md:103-141]()

### Epic Creation Fix (Issue #103)

The v0.4.x `approve-synthesis` command assumed target epics existed in Jira, creating only tickets. The v0.5.0 `discovery:approve` command adds Phase 1.5: Epic Verification & Creation with four options:

| Option | Behavior |
|--------|----------|
| **A) Auto-create** | Present epic details for approval, create in batch, record ID mappings |
| **B) Map to existing** | Query candidate epics, let user map proposed → existing |
| **C) Skip** | Proceed without epic links (warning issued) |
| **D) Cancel** | Abort for manual fix |

Rollback mechanism handles batch creation failures.

Sources: [docs/v0.5.0-plan.md:261-273](), [ROADMAP.md:59]()

### Discovery Command Details

**discovery:create** ([commands/discovery/create.md]())
- **Inputs**: `topic` (string), `sources` (file[], optional - markdown, PDFs, URLs, meeting notes, feature-forge specs)
- **Outputs**: Discovery workspace directory at `docs/discovery/{topic}/`
- **YAML Definition**: [commands/project/discovery/create.yaml]()

**discovery:synthesize** ([commands/discovery/synthesize.md]())
- **Inputs**: Discovery workspace refs, local docs, research artifacts (file[])
- **Outputs**: Synthesis document with consolidated findings + proposed epic/ticket structure
- **YAML Definition**: [commands/project/discovery/synthesize.yaml]()

**discovery:approve** ([commands/discovery/approve.md]())
- **Inputs**: Synthesis document ref, decisions (optional - pre-resolved blocking decisions)
- **Outputs**: Created epics + tickets in configured ticketing backend
- **YAML Definition**: [commands/project/discovery/approve.yaml]()

Sources: [docs/v0.5.0-narrative.md:108-139](), [docs/v0.5.0-plan.md:233-283]()

---

## Intake Phase Commands

The intake phase introduces three new commands for one-time project onboarding. These commands document existing code, capture current behavior through characterization tests, and generate a SOC2-style system description.

### Intake Commands Overview

```mermaid
graph LR
    START["New Codebase<br/>Onboarding"]
    
    subgraph "Intake Phase (Run Once)"
        DOC["intake:document-codebase<br/>commands/intake/document-codebase.md"]
        BEHAV["intake:capture-behavior<br/>commands/intake/capture-behavior.md"]
        SYS["intake:create-system-description<br/>commands/intake/create-system-description.md"]
    end
    
    OUT_DOC["Docstrings/JSDoc<br/>throughout codebase"]
    OUT_TEST["Characterization Tests<br/>asserting current behavior"]
    OUT_SYS["docs/system-description.md<br/>SOC2-style living document"]
    
    START --> DOC
    DOC --> OUT_DOC
    OUT_DOC --> BEHAV
    BEHAV --> OUT_TEST
    OUT_TEST --> SYS
    SYS --> OUT_SYS
    
    OUT_SYS -.->|"Context for"| FF["feature-forge skill"]
```

**Intake Phase Command Flow**

Sources: [docs/v0.5.0-narrative.md:12-44](), [docs/v0.5.0-plan.md:287-356]()

### Command Specifications

| Command | File Path | YAML Definition | Purpose | Outputs |
|---------|-----------|----------------|---------|---------|
| `intake:document-codebase` | [commands/intake/document-codebase.md]() | [commands/intake/document-codebase.yaml]() | Add documentation to undocumented functions/classes/modules | Documentation report, docstrings/JSDoc/XML docs throughout codebase |
| `intake:capture-behavior` | [commands/intake/capture-behavior.md]() | [commands/intake/capture-behavior.yaml]() | Generate characterization tests asserting current behavior | Characterization tests, coverage report |
| `intake:create-system-description` | [commands/intake/create-system-description.md]() | [commands/intake/create-system-description.yaml]() | Generate SOC2-style living system documentation | `docs/system-description.md` with architecture, security, APIs, data flow |

Sources: [docs/v0.5.0-plan.md:287-356]()

### intake:document-codebase

Scans codebase to identify undocumented functions, classes, and modules. Prioritizes public APIs and external-facing interfaces, then works inward. Presents scope summary for approval before generating documentation.

**Argument hint**: `[--scope=<path>] [--format=<jsdoc|docstring|xml>]`

**Workflow**:
1. Scan codebase for undocumented entities
2. Prioritize by visibility (public → internal)
3. Checkpoint: Present scope summary (count by module)
4. Generate docstrings
5. Output documentation report

Sources: [docs/v0.5.0-plan.md:299-308](), [docs/v0.5.0-narrative.md:16-23]()

### intake:capture-behavior

Scans for untested behavior and generates characterization tests that assert *current* behavior (not correctness). Creates safety net for future changes.

**Argument hint**: `[--scope=<path>] [--type=<unit|integration|both>]`

**Workflow**:
1. Scan code for untested behavior
2. Analyze coverage gaps
3. Checkpoint: Present test plan
4. Generate characterization tests
5. Run tests to verify they pass against current behavior
6. Output coverage report

**Reference file**: [commands/intake/references/characterization-tests.md]() - Patterns for behavior-capturing tests across languages

Sources: [docs/v0.5.0-plan.md:310-318](), [docs/v0.5.0-narrative.md:25-32]()

### intake:create-system-description

Launches parallel agent analysis to generate a comprehensive system overview document.

**Argument hint**: `[--output=<path>]`

**Parallel Analysis Threads**:
- Architecture mapping (services, databases, queues, caches)
- API surface area cataloging
- Security pattern tracing (auth, encryption, access controls)
- External dependency mapping

**Output Structure** (`docs/system-description.md`):
- System Purpose & Scope
- System Components
- Data Flow Diagram (mermaid)
- Security Architecture
- API Surface Area
- External Dependencies
- Infrastructure Overview
- Change Management Process

**Reference file**: [commands/intake/references/system-description-template.md]() - SOC2-style template with examples for web apps, APIs, microservices

Sources: [docs/v0.5.0-plan.md:320-347](), [docs/v0.5.0-narrative.md:34-42]()

---

## Feature-Forge Integration

The feature-forge skill gains system description context, discovery integration, and output boundaries in v0.5.0. Planning commands read feature specs and generate skill-aware ticket descriptions.

### System Description Context Flow

```mermaid
graph TB
    INTAKE["intake:create-system-description"]
    SYS["docs/system-description.md"]
    
    FF["feature-forge skill invocation"]
    STEP0["Step 0: Check for system-description.md"]
    LOAD["Load as background context"]
    INTERVIEW["Structured Interview<br/>(PM + Dev perspectives)"]
    SKIP["Skip questions already<br/>answered by system description"]
    
    UNKNOWN["Question flagged:<br/>Needs additional discovery"]
    RECORD["Record flagged unknown"]
    
    SPEC["specs/{feature-name}.spec.md"]
    DISCO_REC["## Discovery Recommendation<br/>section (if unknowns flagged)"]
    
    PLAN_EPIC["planning:epic-plan"]
    PLAN_IMPL["planning:impl-plan"]
    READ_SPEC["Read spec: requirements,<br/>acceptance criteria, NFRs"]
    SKILL_AWARE["Craft skill-aware<br/>ticket descriptions"]
    
    INTAKE --> SYS
    SYS --> STEP0
    FF --> STEP0
    STEP0 -->|"Found"| LOAD
    LOAD --> INTERVIEW
    STEP0 -->|"Not found"| INTERVIEW
    INTERVIEW --> SKIP
    INTERVIEW --> UNKNOWN
    UNKNOWN --> RECORD
    RECORD --> SPEC
    SKIP --> SPEC
    SPEC --> DISCO_REC
    
    SPEC --> PLAN_EPIC
    PLAN_EPIC --> READ_SPEC
    READ_SPEC --> PLAN_IMPL
    PLAN_IMPL --> SKILL_AWARE
    
    style SYS fill:#e1f5e1,stroke:#333
    style SKILL_AWARE fill:#e1f5e1,stroke:#333
```

**Feature-Forge Integration with System Description and Planning**

Sources: [docs/v0.5.0-plan.md:359-448](), [docs/v0.5.0-narrative.md:78-100]()

### Feature-Forge Enhancements

**Step 0: System Description Context** ([skills/feature-forge/SKILL.md]())

Added workflow step to check for `docs/system-description.md` (or configured path). If found:
- Load as background context
- Reference existing components/APIs during interview
- Skip questions the system description already answers

**Discovery Integration**

Every `AskUserQuestions` prompt about proposed functionality includes standing option: **"Needs additional discovery."**

When selected:
1. Feature-forge records question topic as flagged unknown
2. Moves to next question without blocking
3. At interview end, adds `## Discovery Recommendation` section to spec listing unknowns with context
4. Presents choice: run discovery (recommended), skip to planning with risks, or handle research separately

If no unknowns flagged, no recommendation appears.

**Output Boundaries** ([skills/feature-forge/references/specification-template.md]())

- Add `## Workflow Integration` section with epic target field
- Explicit note: "High-level TODOs only. Detailed implementation steps generated by `/planning:impl-plan`."
- EARS format made **optional** - offer for complex features, simpler format for straightforward ones

**New Reference File**: [skills/feature-forge/references/system-context-integration.md]() - How to use system description sections during requirements gathering

Sources: [docs/v0.5.0-plan.md:373-410](), [ROADMAP.md:62-63]()

### Skill-Aware Ticket Generation

Planning commands ([commands/planning/epic-plan.md](), [commands/planning/impl-plan.md]()) gain ability to read installed skills and craft ticket descriptions that explicitly invoke the correct skill.

**planning:epic-plan Phase 0 Addition**:
```
Check for specs/{feature_name}.spec.md related to this epic.
If found, use requirements, acceptance criteria, and NFRs as input.
Do not re-derive what the spec already defines.
```

**planning:impl-plan Skill Detection**:

When generating self-contained ticket descriptions, read available skills at project level (`.claude-plugin/plugin.json` or installed skill manifests) and embed skill invocation in ticket description.

Example ticket description:
```
**Suggested skill:** `react-expert` for component implementation, `test-master` for test suite

Implementation steps:
1. Invoke `react-expert` skill
2. Create component at src/components/UserDashboard.tsx
3. Implement server component with RSC patterns
...
```

This leverages per-repo skill installation - planning has full visibility into available skills and generates tickets that are skill-aware from the start.

Sources: [docs/v0.5.0-plan.md:412-428](), [ROADMAP.md:62-63]()

### System Description Incremental Updates

**execution:complete-ticket** ([commands/execution/complete-ticket.md]())

Add Step 4c: If changes affect APIs, external deps, security, or data models → propose targeted updates to `docs/system-description.md` → checkpoint approval → apply.

**retrospectives:complete-epic** ([commands/retrospectives/complete-epic.md]())

Phase 5: Review all changes across epic. Update system description holistically. Update mermaid diagrams if architecture changed. Checkpoint approval.

This keeps `docs/system-description.md` accurate as the codebase evolves, so the next feature-forge invocation reads updated state.

Sources: [docs/v0.5.0-plan.md:430-438](), [docs/v0.5.0-narrative.md:189-211]()

---

## Implementation Chunks and Dependencies

The v0.5.0 implementation is divided into 7 chunks plus preliminary YAML work (completed). Chunks 2, 3, and 4 are independent after Chunk 1 completes.

### Implementation Dependency Graph

```mermaid
graph TB
    PRE["Pre: YAML Workflow Definitions<br/>commands/workflow-manifest.yaml<br/>commands/**/*.yaml<br/>docs/workflow/*.md<br/>STATUS: COMPLETED"]
    
    C1["Chunk 1: Backend Adapter Foundation<br/>commands/references/*.md<br/>scripts/update-docs.py:count_workflows()"]
    
    C2["Chunk 2: Decouple Non-Discovery<br/>commands/planning/epic-plan.md<br/>commands/planning/impl-plan.md<br/>commands/execution/*.md<br/>commands/retrospectives/complete-epic.md"]
    
    C3["Chunk 3: Discovery Rework<br/>commands/discovery/create.md<br/>commands/discovery/synthesize.md<br/>commands/discovery/approve.md"]
    
    C4["Chunk 4: Intake Commands<br/>commands/intake/document-codebase.md<br/>commands/intake/capture-behavior.md<br/>commands/intake/create-system-description.md<br/>commands/intake/references/*.md"]
    
    C5["Chunk 5: Feature-Forge Integration<br/>skills/feature-forge/SKILL.md<br/>skills/feature-forge/references/*.md<br/>commands/planning/*.md<br/>commands/execution/complete-ticket.md"]
    
    C6["Chunk 6: Directory Restructure<br/>commands/project/ → commands/<br/>Rename 5 files<br/>Delete complete-sprint.md"]
    
    C7["Chunk 7: Documentation + Validation<br/>docs/WORKFLOW_COMMANDS.md<br/>README.md<br/>version.json → 0.5.0<br/>CHANGELOG.md"]
    
    PRE --> C1
    C1 --> C2
    C1 --> C3
    C1 --> C4
    C2 --> C5
    C3 --> C5
    C4 --> C5
    C5 --> C6
    C6 --> C7
    
    style PRE fill:#e1f5e1,stroke:#333
```

**v0.5.0 Implementation Dependency Graph with File Paths**

Sources: [docs/v0.5.0-plan.md:743-752]()

### Chunk Specifications

| Chunk | Phase | New Files | Modified Files | Est. Lines | Status | GitHub Issues |
|-------|-------|-----------|----------------|-----------|--------|---------------|
| Pre | 0 | 31 | 0 | ~2,000 | **Completed** | #124, #125 |
| 1 | 1 | 9 | 1 | ~1,400 | Pending | #62, #119 |
| 2 | 2 | 0 | 5 | ~500 | Pending | #62 |
| 3 | 2+3 | 0 | 3 | ~750 | Pending | #62, #103, #121 |
| 4 | 4 | 5 | 0 | ~1,300 | Pending | #120 |
| 5 | 5 | 1 | 6 | ~600 | Pending | #122 |
| 6 | 6 | 0 | 2 + moves | ~100 | Pending | #123 |
| 7 | 7+8 | 0 | 8 | ~1,500 | Pending | #125, #126 |

Sources: [docs/v0.5.0-plan.md:730-742]()

### Chunk 1: Backend Adapter Foundation

Creates 9 reference files defining backend operations and 1 script fix.

**New Files** (all at [commands/references/]()):
- `workflow-config-schema.md` (200 lines) - JSON schema for `.claude/workflow-config.json`
- `config-resolution.md` (120 lines) - Config loading algorithm, fallback behavior
- `ticketing-local.md` (150 lines) - YAML frontmatter tickets in `docs/epics/{phase}/{epic}/tickets/`
- `ticketing-jira.md` (150 lines) - Jira via Atlassian MCP
- `ticketing-github-issues.md` (150 lines) - GitHub Issues via `gh` CLI
- `docs-local.md` (150 lines) - Markdown in structured `docs/` folder
- `docs-confluence.md` (150 lines) - Confluence via Atlassian MCP
- `docs-github-wiki.md` (100 lines) - GitHub Wiki via `gh` CLI
- `local-docs-structure.md` (200 lines) - Directory structure with Docusaurus guidance

**Script Fix**: [scripts/update-docs.py:84-89]() - Modify `count_workflows()` to exclude `references/` subdirectories

Sources: [docs/v0.5.0-plan.md:148-194]()

### Chunk 2: Decouple Non-Discovery Commands

Abstract Jira/Confluence operations in 5 existing commands. Add Phase 0 config resolution to each.

**Files Modified**:
- [commands/planning/epic-plan.md]() - Abstract 16 refs (JQL queries → "query child tickets")
- [commands/planning/impl-plan.md]() - Abstract 9 refs (update tickets, publish plan)
- [commands/execution/execute-ticket.md]() - Abstract 9 refs (fetch ticket, status transitions)
- [commands/execution/complete-ticket.md]() - Abstract 12 refs (transition status, update plan)
- [commands/retrospectives/complete-epic.md]() - Abstract 11 refs (close epic, move documents)

Each command gains:
1. Phase 0 config resolution step
2. Abstract operation verbs replacing Jira/Confluence references
3. Routing table footer pointing to backend reference files

Sources: [docs/v0.5.0-plan.md:196-230]()

### Chunk 3: Discovery Rework

Full rewrite of 3 discovery commands. Merges decoupling (Phase 2) with rework (Phase 3) since files are being completely rewritten.

**Files Modified** (full rewrites, ~750 lines total):
- [commands/discovery/create.md]() - Topic-based input, local sources, discovery workspace output
- [commands/discovery/synthesize.md]() - Local-first synthesis, proposes epics + tickets
- [commands/discovery/approve.md]() - Creates epics first (Phase 1.5), then tickets; fixes #103

Sources: [docs/v0.5.0-plan.md:232-283]()

### Chunk 4: Intake Commands

Create 3 new commands and 2 reference files. Independent of Chunks 2 and 3.

**New Files**:
- [commands/intake/document-codebase.md]() (~250 lines)
- [commands/intake/capture-behavior.md]() (~250 lines)
- [commands/intake/create-system-description.md]() (~300 lines)
- [commands/intake/references/characterization-tests.md]() (~200 lines)
- [commands/intake/references/system-description-template.md]() (~300 lines)

Sources: [docs/v0.5.0-plan.md:285-356]()

### Chunk 5: Feature-Forge Integration

Update feature-forge skill and planning commands. Depends on Chunks 2, 3, and 4 completing.

**Files Modified**:
- [skills/feature-forge/SKILL.md]() - Add Step 0 (system description context), discovery integration
- [skills/feature-forge/references/specification-template.md]() - Workflow integration, optional EARS
- [commands/planning/epic-plan.md]() - Read feature specs
- [commands/planning/impl-plan.md]() - Skill-aware ticket descriptions
- [commands/execution/complete-ticket.md]() - Incremental system description updates
- [commands/retrospectives/complete-epic.md]() - Holistic system description review

**New File**:
- [skills/feature-forge/references/system-context-integration.md]() (~150 lines)

Sources: [docs/v0.5.0-plan.md:358-448]()

### Chunk 6: Directory Restructure + Cleanup

Mechanical file moves/renames after content is finalized.

**Directory Moves**:
- `commands/project/discovery/` → `commands/discovery/`
- `commands/project/planning/` → `commands/planning/`
- `commands/project/execution/` → `commands/execution/`
- `commands/project/retrospectives/` → `commands/retrospectives/`

**File Renames**:
- `create-epic-discovery.md` → `create.md`
- `synthesize-discovery.md` → `synthesize.md`
- `approve-synthesis.md` → `approve.md`
- `create-epic-plan.md` → `epic-plan.md`
- `create-implementation-plan.md` → `impl-plan.md`

**Deletions**:
- `commands/project/retrospectives/complete-sprint.md`

**Config Updates**:
- [scripts/update-docs.py]() - Update `COMMANDS_DIR` path, add `common-ground` exclusion
- [.claude-plugin/plugin.json]() - Update command paths and registered names

Sources: [docs/v0.5.0-plan.md:450-523]()

### Chunk 7: Documentation + Validation

Major documentation rewrite and final validation.

**Files Modified**:
- [docs/WORKFLOW_COMMANDS.md]() - Major rewrite: new namespace, DAG diagram, all 11 commands
- [SKILLS_GUIDE.md]() - Feature-forge workflow integration notes
- [README.md]() - Update workflow section, directory structure
- [ROADMAP.md]() - Update #62, #103 status
- [CHANGELOG.md]() - Add v0.5.0 entry
- [docs/ATLASSIAN_MCP_SETUP.md]() - Mark as optional
- [version.json]() - Bump to `0.5.0`
- [.claude-plugin/plugin.json]() - Update keywords

**Validation Suite**:
```bash
python scripts/validate-skills.py
python scripts/update-docs.py --check
grep -r "Jira\|Confluence" commands/{discovery,planning,execution,retrospectives,intake}/
python scripts/update-docs.py
node ./assets/capture-screenshot.js
```

Sources: [docs/v0.5.0-plan.md:525-583]()

---

## File Manifest

### New Files Summary

| Category | Count | Est. Lines | Location |
|----------|-------|-----------|----------|
| Backend Reference Files | 9 | ~1,370 | [commands/references/]() |
| Intake Commands | 3 | ~800 | [commands/intake/]() |
| Intake References | 2 | ~500 | [commands/intake/references/]() |
| Feature-Forge Reference | 1 | ~150 | [skills/feature-forge/references/]() |
| **Total** | **15** | **~2,820** | |

Sources: [docs/v0.5.0-plan.md:585-606]()

### Modified Files Summary

| File | Change Type | Estimated Lines Changed |
|------|-------------|------------------------|
| [scripts/update-docs.py]() | Script fix + config update | ~20 |
| [commands/planning/epic-plan.md]() | Abstract 16 refs + feature spec reading + skill-aware tickets | ~100 |
| [commands/planning/impl-plan.md]() | Abstract 9 refs + skill-aware tickets | ~80 |
| [commands/execution/execute-ticket.md]() | Abstract 9 refs | ~60 |
| [commands/execution/complete-ticket.md]() | Abstract 12 refs + system desc update | ~80 |
| [commands/retrospectives/complete-epic.md]() | Abstract 11 refs + system desc review | ~80 |
| [commands/discovery/create.md]() | Full rewrite (topic-based) | ~250 |
| [commands/discovery/synthesize.md]() | Full rewrite (local-first) | ~250 |
| [commands/discovery/approve.md]() | Full rewrite (epic creation) | ~250 |
| [skills/feature-forge/SKILL.md]() | System desc context + discovery integration | ~100 |
| [skills/feature-forge/references/specification-template.md]() | Workflow integration + optional EARS | ~50 |
| [docs/WORKFLOW_COMMANDS.md]() | Major rewrite | ~500 |
| [README.md]() | Workflow section + structure | ~100 |
| [ROADMAP.md]() | Issue status updates | ~50 |
| [CHANGELOG.md]() | v0.5.0 entry | ~30 |
| [docs/ATLASSIAN_MCP_SETUP.md]() | Optional note | ~10 |
| [version.json]() | Version bump | ~5 |
| [.claude-plugin/plugin.json]() | Paths + keywords | ~20 |

Sources: [docs/v0.5.0-plan.md:626-649]()

### Deleted Files

| File | Reason |
|------|--------|
| [commands/project/retrospectives/complete-sprint.md]() | Sprint retrospectives removed; retros at epic level only |

Sources: [docs/v0.5.0-plan.md:620-625]()

---

## YAML Workflow Definitions

Phase 0 (Pre) work created YAML definitions for all workflow commands and a DAG manifest. These provide machine-readable metadata consumed by validation scripts and future tooling.

### YAML Files Created

All 12 per-command YAML definition files at their current locations (before Phase 6 restructure):

| Command | YAML Definition | Phase Doc |
|---------|----------------|-----------|
| `intake:document-codebase` | [commands/intake/document-codebase.yaml]() | [docs/workflow/intake-document-codebase.md]() |
| `intake:capture-behavior` | [commands/intake/capture-behavior.yaml]() | [docs/workflow/intake-capture-behavior.md]() |
| `intake:create-system-description` | [commands/intake/create-system-description.yaml]() | [docs/workflow/intake-create-system-description.md]() |
| `discovery:create` | [commands/project/discovery/create.yaml]() | [docs/workflow/discovery-create.md]() |
| `discovery:synthesize` | [commands/project/discovery/synthesize.yaml]() | [docs/workflow/discovery-synthesize.md]() |
| `discovery:approve` | [commands/project/discovery/approve.yaml]() | [docs/workflow/discovery-approve.md]() |
| `planning:epic-plan` | [commands/project/planning/epic-plan.yaml]() | [docs/workflow/planning-epic-plan.md]() |
| `planning:impl-plan` | [commands/project/planning/impl-plan.yaml]() | [docs/workflow/planning-impl-plan.md]() |
| `execution:execute-ticket` | [commands/project/execution/execute-ticket.yaml]() | [docs/workflow/execution-execute-ticket.md]() |
| `execution:complete-ticket` | [commands/project/execution/complete-ticket.yaml]() | [docs/workflow/execution-complete-ticket.md]() |
| `retrospectives:complete-epic` | [commands/project/retrospectives/complete-epic.yaml]() | [docs/workflow/retrospective-complete-epic.md]() |
| `common-ground` | [commands/common-ground/common-ground.yaml]() | [docs/workflow/common-ground.md]() |

**DAG Manifest**: [commands/workflow-manifest.yaml]()

**Schema Documentation**: [docs/workflow/workflow-definition-schema.md]()

Sources: [docs/v0.5.0-plan.md:652-670](), [specs/v050-roadmap-consolidation.spec.md:226-231]()

### YAML Definition Schema

Each YAML file contains:

```yaml
command: "discovery:create"
phase: discovery
path: commands/discovery/create.md
description: docs/workflow/discovery-create.md
inputs:
  - name: topic
    type: string
    required: true
    description: "Value proposition, feature area, or research question"
  - name: sources
    type: file[]
    required: false
    description: "Markdown files, PDFs, URLs, meeting notes, feature-forge specs"
outputs:
  - name: discovery-workspace
    type: directory
    path: "docs/discovery/{topic}/"
requires:
  - documentation
```

Sources: [specs/v050-roadmap-consolidation.spec.md:9-33]()

### Workflow Manifest Structure

The [commands/workflow-manifest.yaml]() defines phase dependencies and command ordering:

```yaml
phases:
  intake:
    description: docs/workflow/intake-phase.md
    depends_on: []
    commands:
      - command: intake:document-codebase
        order: 1
      - command: intake:capture-behavior
        order: 2
      - command: intake:create-system-description
        order: 3

  discovery:
    description: docs/workflow/discovery-phase.md
    depends_on:
      - intake: recommended
    parallel_with:
      - product-discovery
    commands:
      - command: discovery:create
        order: 1
      - command: discovery:synthesize
        order: 2
      - command: discovery:approve
        order: 3
```

Sources: [specs/v050-roadmap-consolidation.spec.md:35-97]()

### Validation

The [scripts/validate-skills.py]() script was extended to validate YAML workflow definitions with `--check workflows` flag. Validation includes:
- YAML parse errors
- DAG cycle detection in manifest
- Orphan detection (.md without YAML)
- Manifest ↔ definition consistency (command names match)

Sources: [specs/v050-roadmap-consolidation.spec.md:285-296]()

---

## GitHub Issues

### v0.5.0 Issues

| Issue | Description | Chunks | Status |
|-------|-------------|--------|--------|
| [#62](https://github.com/Jeffallan/claude-skills/issues/62) | Core workflow generalization | 1, 2, 3 | Open |
| [#103](https://github.com/Jeffallan/claude-skills/issues/103) | Epic creation gap | 3 | Open |
| [#119](https://github.com/Jeffallan/claude-skills/issues/119) | Backend adapter reference files | 1 | Open |
| [#120](https://github.com/Jeffallan/claude-skills/issues/120) | Intake commands | 4 | Open |
| [#121](https://github.com/Jeffallan/claude-skills/issues/121) | Discovery command rework | 3 | Open |
| [#122](https://github.com/Jeffallan/claude-skills/issues/122) | Feature-forge integration | 5 | Open |
| [#123](https://github.com/Jeffallan/claude-skills/issues/123) | Namespace change + directory restructure | 6 | Open |
| [#124](https://github.com/Jeffallan/claude-skills/issues/124) | YAML workflow definition schema + DAG manifest | Pre | **Completed** |
| [#125](https://github.com/Jeffallan/claude-skills/issues/125) | Narrative document restructure | Pre, 7 | **Completed** |
| [#126](https://github.com/Jeffallan/claude-skills/issues/126) | CI portability check | — | Open |

Sources: [docs/v0.5.0-plan.md:673-689](), [ROADMAP.md:67-76]()

### Deferred Issues

**v0.6.0 (Global-to-Local Config Migration)**:
- #50-55: Context persistence, state validation, error recovery, shared templates, testing infra
- #109: Common-ground local storage

**v0.7.0+ (Enhanced Skill Routing + Common-Ground)**:
- #65: Cross-domain recommendations
- #66: Enhanced routing logic
- #68: Skill dependency mapping
- #69: Metadata enhancement
- #108, #110, #111: Common-ground enhancements

Sources: [docs/v0.5.0-plan.md:691-706](), [ROADMAP.md:79-116]()

---

## Resolved Decisions

| Decision | Resolution | Rationale |
|----------|-----------|-----------|
| **Epic terminology** | Keep "epic" | Least ambiguous across all backends; Jira uses natively, GitHub maps milestones, local uses folder labels |
| **Discovery trigger** | Feature-forge standing option | "Needs additional discovery" option during structured interview; flagged unknowns → recommendation at end |
| **EARS format** | Optional | Offer for complex features; simpler format for straightforward features |
| **Non-standard frontmatter** | Tolerate existing | Confirmed `npx skills` detects all 65 skills; migration to `metadata.*` is optional tech debt |
| **#50-55 milestone** | v0.6.0 | Depend on global-to-local config migration (Discussion #112) |
| **New metadata location** | `metadata` field | Any NEW metadata must use spec's `metadata` key; existing non-standard fields grandfathered |
| **CI portability check** | GitHub Action | Assert skill count matches `version.json` to catch ecosystem detection regressions |

Sources: [docs/v0.5.0-plan.md:709-718](), [specs/v050-roadmap-consolidation.spec.md:308-318]()

---

# Page: Version 0.6.0+ Plans

# Version 0.6.0+ Plans

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)

</details>



## Purpose and Scope

This page documents planned features and architectural changes for versions 0.6.0 through 1.0.0 and beyond. These plans build upon the v0.5.0 backend adapter foundation covered in [Version 0.5.0 Plans](#10.1). The focus shifts from workflow command decoupling to configuration management, skill routing enhancements, and production readiness.

The roadmap follows a progressive enhancement strategy where each version adds capabilities without breaking existing workflows. For current system architecture, see [Overview](#1). For contributing to skill development, see [Creating and Modifying Skills](#2.4).

**Sources:** [ROADMAP.md:1-206]()

---

## Version Progression Overview

The development timeline from v0.4.x through v1.0.0 follows a clear architectural progression: workflow decoupling (v0.5.0), configuration localization (v0.6.0), intelligent routing (v0.7.0), and production hardening (v1.0.0).

### Release Timeline

```mermaid
graph LR
    V04["v0.4.7<br/>Current<br/>Jan 2026"]
    V05["v0.5.0<br/>Workflow<br/>Overhaul"]
    V06["v0.6.0<br/>Local-First<br/>Config"]
    V07["v0.7.0<br/>Skill<br/>Routing"]
    V10["v1.0.0<br/>Stable<br/>Release"]
    FUTURE["Beyond<br/>v1.0.0"]
    
    V04 --> V05
    V05 --> V06
    V06 --> V07
    V07 --> V10
    V10 --> FUTURE
    
    V05 -.->|"Backend adapters"| V06
    V06 -.->|"Per-project config"| V07
    V07 -.->|"Enhanced routing"| V10
```

**Diagram: Version Progression and Dependencies**

Each version establishes foundations for subsequent releases:
- v0.5.0 creates backend adapters enabling pluggable ticketing/documentation systems
- v0.6.0 leverages adapters to enable per-project configuration
- v0.7.0 uses local config to enable context-aware skill routing
- v1.0.0 consolidates all features for production stability

**Sources:** [ROADMAP.md:16-23](), [ROADMAP.md:79-137]()

---

## v0.6.0 - Local-First Configuration

**Scope:** Migration from global to per-project configuration, workflow infrastructure hardening, Common Ground persistence.

This release addresses the limitation of global skill installation by enabling per-project customization. Teams can select which skills are active for specific repositories and configure workflow behavior per codebase.

### Configuration Migration Architecture

```mermaid
graph TB
    subgraph "Current: Global Installation"
        GLOBAL_PLUGIN["~/.claude/plugins/<br/>fullstack-dev-skills/"]
        GLOBAL_SKILLS["All 66 Skills<br/>Always Active"]
        GLOBAL_CONFIG["No Per-Project<br/>Configuration"]
    end
    
    subgraph "v0.6.0: Local-First Model"
        LOCAL_SKILLS[".claude/skills/<br/>Local Installation"]
        PROJECT_CONFIG[".claude/skills-config.json<br/>Per-Project Settings"]
        ACTIVATION["Selected Skills<br/>Subset Active"]
        WORKFLOW_CONFIG[".claude/workflow-config.json<br/>Backend Selection"]
    end
    
    subgraph "Configuration Schema"
        CONFIG_ACTIVE["activeSkills: string[]"]
        CONFIG_DISABLED["disabledSkills: string[]"]
        CONFIG_PRIORITY["priorityOrder: string[]"]
        CONFIG_CUSTOM["customTriggers: Record"]
    end
    
    subgraph "Meta-Skill Pattern"
        META_ANALYZER["project-analyzer<br/>Meta-Skill"]
        RECOMMENDS["Recommends Skills<br/>Based on Stack"]
        GENERATES["Generates<br/>skills-config.json"]
    end
    
    GLOBAL_PLUGIN -.->|"Migrates to"| LOCAL_SKILLS
    GLOBAL_CONFIG -.->|"Replaced by"| PROJECT_CONFIG
    
    LOCAL_SKILLS --> ACTIVATION
    PROJECT_CONFIG --> ACTIVATION
    
    PROJECT_CONFIG --> CONFIG_ACTIVE
    PROJECT_CONFIG --> CONFIG_DISABLED
    PROJECT_CONFIG --> CONFIG_PRIORITY
    PROJECT_CONFIG --> CONFIG_CUSTOM
    
    META_ANALYZER --> RECOMMENDS
    RECOMMENDS --> GENERATES
    GENERATES --> PROJECT_CONFIG
```

**Diagram: Global-to-Local Configuration Migration**

The migration introduces several new file structures:

| File Path | Purpose | Schema |
|-----------|---------|--------|
| `.claude/skills/` | Local skill installation directory | Mirrors plugin structure |
| `.claude/skills-config.json` | Skill activation settings | `{ activeSkills, disabledSkills, priorityOrder, customTriggers }` |
| `.claude/workflow-config.json` | Backend adapter selection | `{ ticketing: "local"\|"jira"\|"github-issues", docs: "local"\|"confluence"\|"github-wiki" }` |

The `project-analyzer` meta-skill scans the codebase to detect frameworks and technologies, then recommends an appropriate skill subset. For a React + NestJS + PostgreSQL project, it might activate only: `react-expert`, `nestjs-expert`, `postgres-pro`, `docker-specialist`, `test-master`, and `code-reviewer`.

**Sources:** [ROADMAP.md:79-88](), [ROADMAP.md:51]()

### Workflow Infrastructure Hardening

Six infrastructure enhancements address reliability and testing gaps in the current workflow system:

```mermaid
graph TB
    subgraph "Context Persistence"
        ISSUE50["#50: Context Persistence"]
        STATE_FILE[".claude/workflow-state.json"]
        EPIC_STATE["Epic State:<br/>phase, tickets,<br/>checkpoints"]
    end
    
    subgraph "State Validation"
        ISSUE51["#51: State Validation"]
        PHASE_CHECK["Phase Transition<br/>Validation"]
        PREREQ["Prerequisite<br/>Enforcement"]
    end
    
    subgraph "Error Recovery"
        ISSUE52["#52: Error Recovery"]
        RESUME["Resume from<br/>Checkpoint"]
        ROLLBACK["Rollback<br/>Failed Step"]
        RETRY["Retry with<br/>Backoff"]
    end
    
    subgraph "Template Centralization"
        ISSUE53["#53: Extract Shared Templates"]
        CHECKPOINT_TMPL["commands/templates/<br/>checkpoint-pattern.md"]
        APPROVAL_TMPL["commands/templates/<br/>approval-gate.md"]
    end
    
    subgraph "Testing Infrastructure"
        ISSUE54["#54: Regression Test Suite"]
        ISSUE55["#55: Performance & Security"]
        TEST_SUITE["scripts/test-workflows.py"]
    end
    
    ISSUE50 --> STATE_FILE
    STATE_FILE --> EPIC_STATE
    
    ISSUE51 --> PHASE_CHECK
    ISSUE51 --> PREREQ
    
    ISSUE52 --> RESUME
    ISSUE52 --> ROLLBACK
    ISSUE52 --> RETRY
    
    ISSUE53 --> CHECKPOINT_TMPL
    ISSUE53 --> APPROVAL_TMPL
    
    ISSUE54 --> TEST_SUITE
    ISSUE55 --> TEST_SUITE
    
    EPIC_STATE --> PHASE_CHECK
    PHASE_CHECK --> RESUME
    CHECKPOINT_TMPL --> ISSUE50
    CHECKPOINT_TMPL --> ISSUE51
```

**Diagram: Workflow Infrastructure Components**

#### Context Persistence (#50)

Automatically stores epic workflow state in `.claude/workflow-state.json`, enabling session resumption. State includes:
- Current phase (discovery, planning, execution, retrospectives)
- Ticket creation history
- Checkpoint approvals
- Command execution timestamps

#### State Validation (#51)

Prevents commands from running out of order. The validator checks:
- Phase prerequisites (e.g., planning requires discovery completion)
- Ticket dependencies (e.g., execution requires ticket creation)
- Approval gates (e.g., synthesis must be approved before ticket generation)

#### Error Recovery (#52)

Three recovery mechanisms:
- **Resume:** Restart from last successful checkpoint using persisted state
- **Rollback:** Undo failed operations (e.g., delete created tickets)
- **Retry:** Exponential backoff for transient failures (API rate limits, network errors)

#### Shared Templates (#53)

Extracts common patterns into `commands/templates/`:
- `checkpoint-pattern.md`: Standard checkpoint approval flow
- `approval-gate.md`: User validation prompts
- `error-handling.md`: Consistent error messaging

Reduces duplication across 11 workflow command files.

#### Testing Suite (#54, #55)

Creates `scripts/test-workflows.py` for automated validation:
- Executes workflows against test fixtures
- Validates state transitions
- Checks backend adapter compatibility
- Performance benchmarks (command execution time)
- Security checks (credential handling, API key leakage)

**Sources:** [ROADMAP.md:89-96]()

### Common Ground Local Storage

Issue #109 moves Common Ground assumptions from ephemeral context to persistent storage in `.claude/common-ground/{project}/ground.index.json`.

```mermaid
graph LR
    subgraph "Current: Ephemeral"
        SURFACE["User runs<br/>/common-ground"]
        INLINE["Assumptions listed<br/>in conversation"]
        LOST["Lost on<br/>session end"]
    end
    
    subgraph "v0.6.0: Persistent"
        TRIGGER["Automatic surfacing<br/>on session start"]
        PERSIST[".claude/common-ground/<br/>{project}/ground.index.json"]
        ACCUMULATE["Assumptions accumulate<br/>across sessions"]
    end
    
    subgraph "Storage Schema"
        INDEX["ground.index.json"]
        CATEGORIES["Architecture:<br/>Technology:<br/>Constraints:<br/>Decisions:"]
        CONFIDENCE["ESTABLISHED<br/>WORKING<br/>OPEN"]
        HISTORY["Validation history<br/>timestamps"]
    end
    
    SURFACE --> INLINE
    INLINE --> LOST
    
    TRIGGER --> PERSIST
    PERSIST --> ACCUMULATE
    
    PERSIST --> INDEX
    INDEX --> CATEGORIES
    INDEX --> CONFIDENCE
    INDEX --> HISTORY
```

**Diagram: Common Ground Persistence Architecture**

The persistent format enables:
- Cross-session assumption tracking
- Confidence tier evolution (OPEN → WORKING → ESTABLISHED)
- Validation history for auditing
- Team sharing via version control

Sample structure:
```json
{
  "project": "ecommerce-api",
  "lastUpdated": "2026-02-15T10:30:00Z",
  "assumptions": {
    "architecture": [
      {
        "id": "arch-001",
        "statement": "Uses microservices with event sourcing",
        "confidence": "ESTABLISHED",
        "validatedAt": "2026-01-20T14:00:00Z"
      }
    ],
    "technology": [
      {
        "id": "tech-002",
        "statement": "NestJS + TypeORM + PostgreSQL stack",
        "confidence": "ESTABLISHED",
        "validatedAt": "2026-01-15T09:30:00Z"
      }
    ]
  }
}
```

**Sources:** [ROADMAP.md:97-99]()

---

## v0.7.0 - Enhanced Skill Routing

**Scope:** Improved skill discovery and routing, Common Ground workflow integration. Depends on v0.6.0 local configuration.

This release addresses skill discovery challenges by implementing context-aware routing, cross-domain recommendations, and automatic assumption surfacing.

### Skill Routing Improvements

```mermaid
graph TB
    subgraph "Current Routing"
        TRIGGER_MATCH["Keyword Trigger<br/>Matching"]
        SINGLE_DOMAIN["Single Domain<br/>Activation"]
        MANUAL["Manual Skill<br/>Selection"]
    end
    
    subgraph "Cross-Domain Recommendations #65"
        CONTEXT_DETECT["Context Detection:<br/>User query analysis"]
        MULTI_DOMAIN["Multi-Domain<br/>Recommendations"]
        COMPLEMENT["Complementary Skills:<br/>backend + frontend<br/>+ infrastructure"]
    end
    
    subgraph "Enhanced Routing Logic #66"
        SEMANTIC["Semantic Matching<br/>vs Keyword Only"]
        CONFIDENCE["Confidence Scores<br/>per Skill"]
        PRIORITY["Priority Order<br/>from Config"]
    end
    
    subgraph "Dependency Mapping #68"
        DEP_GRAPH["Skill Dependency<br/>Graph"]
        PREREQ_SKILLS["Prerequisite<br/>Skills"]
        AUTO_ACTIVATE["Auto-Activate<br/>Dependencies"]
    end
    
    subgraph "Metadata Enhancement #69"
        STRUCTURED["Structured metadata<br/>field"]
        CAPABILITIES["Capabilities:<br/>frameworks: []<br/>patterns: []<br/>integrations: []"]
        CONSTRAINTS["Constraints:<br/>requires: []<br/>conflicts: []"]
    end
    
    TRIGGER_MATCH -.->|"Enhanced by"| CONTEXT_DETECT
    SINGLE_DOMAIN -.->|"Replaced by"| MULTI_DOMAIN
    
    CONTEXT_DETECT --> MULTI_DOMAIN
    MULTI_DOMAIN --> COMPLEMENT
    
    SEMANTIC --> CONFIDENCE
    CONFIDENCE --> PRIORITY
    
    DEP_GRAPH --> PREREQ_SKILLS
    PREREQ_SKILLS --> AUTO_ACTIVATE
    
    STRUCTURED --> CAPABILITIES
    STRUCTURED --> CONSTRAINTS
    
    CONFIDENCE --> AUTO_ACTIVATE
```

**Diagram: Enhanced Skill Routing Components**

#### Cross-Domain Recommendations (#65)

Suggests complementary skills from different domains. Example scenario:

| User Query | Detected Intent | Activated Skills | Domains |
|------------|----------------|------------------|---------|
| "Add authentication to React app" | Auth implementation + UI | `react-expert`, `secure-code-guardian`, `api-architect` | Frontend, Security, Backend |
| "Deploy NestJS to AWS" | Cloud deployment | `nestjs-expert`, `docker-specialist`, `aws-devops`, `terraform-expert` | Backend, Containers, Cloud, IaC |

#### Enhanced Routing Logic (#66)

Replaces simple keyword matching with context-aware selection:

```
Current: User mentions "React" → Activate react-expert
v0.7.0: User asks "optimize bundle size" in React project
        → Activate react-expert (primary)
        → Suggest performance-optimizer (secondary)
        → Consider webpack-specialist (tertiary)
```

Each skill receives a confidence score (0.0-1.0) based on:
- Query semantic similarity
- Project stack alignment (from `.claude/skills-config.json`)
- Recent usage patterns
- Dependency requirements

#### Skill Dependency Mapping (#68)

Creates explicit dependency graph in skill metadata:

```yaml
---
name: nestjs-expert
metadata:
  requires:
    - typescript-expert  # Always needed for NestJS
    - node-specialist    # Core runtime
  recommends:
    - postgres-pro       # If using TypeORM
    - redis-expert       # If using caching
    - docker-specialist  # For deployment
  conflicts:
    - express-master     # NestJS replaces Express
---
```

The routing engine automatically activates prerequisite skills and warns about conflicts.

#### Metadata Enhancement (#69)

Adds structured `metadata` field to SKILL.md frontmatter:

```yaml
metadata:
  capabilities:
    frameworks: ["NestJS 10.x", "Express", "Fastify"]
    patterns: ["Dependency Injection", "Decorators", "Guards", "Interceptors"]
    integrations: ["TypeORM", "Prisma", "Mongoose"]
  constraints:
    minVersion: "Node 18+"
    requires: ["typescript-expert"]
    conflicts: []
  routing:
    priority: 0.8  # Higher = preferred when ambiguous
    autoActivate: true  # Activate on trigger match without confirmation
```

This enables the routing engine to make informed decisions without LLM calls for every activation.

**Sources:** [ROADMAP.md:106-111]()

### Common Ground Enhancements

Three enhancements integrate Common Ground into standard workflows:

```mermaid
graph TB
    subgraph "SessionStart Hook #108"
        SESSION["Agent session<br/>starts"]
        AUTO_SURFACE["Automatically surface<br/>assumptions"]
        DISPLAY["Display in<br/>sidebar/panel"]
    end
    
    subgraph "Progressive Disclosure #110"
        PHASE1["Phase 1:<br/>Critical assumptions<br/>only"]
        PHASE2["Phase 2:<br/>Working assumptions<br/>on first use"]
        PHASE3["Phase 3:<br/>Full context<br/>on demand"]
    end
    
    subgraph "UserPromptSubmit Hook #111"
        PROMPT["User submits<br/>prompt"]
        CONTEXT_CHECK["Check assumptions<br/>against query"]
        FLAG_CONFLICTS["Flag if query<br/>contradicts ESTABLISHED"]
        ASK_UNCERTAIN["Ask before assuming<br/>if OPEN tier"]
    end
    
    subgraph "Storage Integration"
        GROUND_FILE[".claude/common-ground/<br/>{project}/ground.index.json"]
        READ["Read on<br/>session start"]
        WRITE["Update on<br/>validation"]
    end
    
    SESSION --> AUTO_SURFACE
    AUTO_SURFACE --> DISPLAY
    
    AUTO_SURFACE --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> PHASE3
    
    PROMPT --> CONTEXT_CHECK
    CONTEXT_CHECK --> FLAG_CONFLICTS
    CONTEXT_CHECK --> ASK_UNCERTAIN
    
    AUTO_SURFACE --> READ
    FLAG_CONFLICTS --> WRITE
    ASK_UNCERTAIN --> WRITE
    READ --> GROUND_FILE
    WRITE --> GROUND_FILE
```

**Diagram: Common Ground Workflow Integration**

#### SessionStart Hook (#108)

On agent session initialization:
1. Load `.claude/common-ground/{project}/ground.index.json`
2. Surface ESTABLISHED assumptions in UI panel
3. Highlight OPEN assumptions requiring validation
4. Provide quick actions: "Validate All", "Challenge Assumption", "Add New"

#### Progressive Disclosure (#110)

Avoids overwhelming users with full assumption list. Three-phase approach:

| Phase | Timing | Content |
|-------|--------|---------|
| Phase 1 | Session start | ESTABLISHED assumptions only (1-3 critical items) |
| Phase 2 | First relevant query | WORKING assumptions related to query domain |
| Phase 3 | User invokes `/common-ground` | Complete assumption catalog |

Example: User starts session working on auth feature
- Phase 1: "Uses JWT tokens (ESTABLISHED)"
- Phase 2 (on auth query): "Passport.js strategy (WORKING), Redis session store (OPEN)"
- Phase 3 (on `/common-ground --list`): Full 15-item assumption list

#### UserPromptSubmit Hook (#111)

Intercepts user prompts to check assumptions:

```
User: "Let's use sessions instead of JWT"
         ↓
System detects contradiction with ESTABLISHED assumption
         ↓
System flags: "⚠️ This contradicts established assumption: 
              'Uses JWT tokens (validated 2026-01-15)'
              Do you want to:
              1. Proceed anyway (demote to OPEN)
              2. Cancel and reconsider
              3. View reasoning"
```

For OPEN tier assumptions:
```
User: "Add caching layer"
         ↓
System detects OPEN assumption: "Redis for caching"
         ↓
System asks: "I'm assuming Redis for caching. 
              Confirm, or specify alternative?"
```

**Sources:** [ROADMAP.md:112-116]()

### Feasibility Evaluation

Issue #64 (Smart Skill Discovery) consolidates three related proposals but requires third-party tooling evaluation:

```mermaid
graph LR
    ISSUE64["#64: Smart Skill<br/>Discovery"]
    
    subgraph "Consolidated Proposals"
        ISSUE70["#70: Vector embeddings<br/>for skill matching"]
        ISSUE71["#71: Semantic search<br/>across references"]
        ISSUE72["#72: Learning from<br/>usage patterns"]
    end
    
    subgraph "Requirements"
        EMBEDDINGS["Embedding model:<br/>OpenAI, Cohere, local"]
        VECTOR_DB["Vector database:<br/>Pinecone, Weaviate, Chroma"]
        TELEMETRY["Usage telemetry:<br/>Privacy-preserving"]
    end
    
    subgraph "Decision Pending"
        EVAL["Third-party<br/>dependency assessment"]
        PERFORMANCE["Performance<br/>overhead acceptable?"]
        PRIVACY["Privacy<br/>concerns addressed?"]
    end
    
    ISSUE64 --> ISSUE70
    ISSUE64 --> ISSUE71
    ISSUE64 --> ISSUE72
    
    ISSUE70 --> EMBEDDINGS
    ISSUE71 --> VECTOR_DB
    ISSUE72 --> TELEMETRY
    
    EMBEDDINGS --> EVAL
    VECTOR_DB --> EVAL
    TELEMETRY --> EVAL
    
    EVAL --> PERFORMANCE
    EVAL --> PRIVACY
```

**Diagram: Smart Skill Discovery Feasibility Analysis**

Tracked separately from v0.7.0 until evaluation completes. Key considerations:

| Concern | Questions |
|---------|-----------|
| Dependencies | Add embedding API dependency? Self-host vector DB? |
| Performance | Acceptable latency overhead for skill activation? |
| Privacy | Usage telemetry: opt-in only? Fully local? |
| Maintenance | Long-term support burden for ML pipeline? |

Alternative: Implement enhanced routing (#65-#69) without ML, evaluate user feedback, then revisit.

**Sources:** [ROADMAP.md:117-118]()

---

## v1.0.0 - Stable Release

**Scope:** Production-ready platform with comprehensive testing and documentation.

This release focuses on production hardening rather than new features. All existing functionality is validated, documented, and guaranteed stable for long-term support.

### Production Readiness Requirements

```mermaid
graph TB
    subgraph "Test Coverage"
        UNIT["Unit Tests:<br/>validate-*.py"]
        INTEGRATION["Integration Tests:<br/>workflow execution"]
        E2E["End-to-End:<br/>full epic lifecycle"]
        COVERAGE["Target: 80%<br/>coverage"]
    end
    
    subgraph "Performance"
        BASELINE["Establish baselines:<br/>skill activation<br/>routing latency"]
        BENCHMARK["Continuous benchmarking<br/>in CI"]
        REGRESSION["Detect performance<br/>regressions"]
    end
    
    subgraph "Security"
        AUDIT["Security audit:<br/>credential handling"]
        SECRETS["Secrets management<br/>validation"]
        DEPS["Dependency scanning:<br/>npm audit, pip check"]
    end
    
    subgraph "Documentation"
        COMPLETE["100% command docs"]
        COMPLETE_SKILLS["100% skill docs"]
        MIGRATION["Migration guides:<br/>v0.4 → v0.5 → v0.6<br/>→ v0.7 → v1.0"]
        API_REF["API reference:<br/>MCP integration"]
    end
    
    UNIT --> COVERAGE
    INTEGRATION --> COVERAGE
    E2E --> COVERAGE
    
    BASELINE --> BENCHMARK
    BENCHMARK --> REGRESSION
    
    AUDIT --> SECRETS
    AUDIT --> DEPS
    
    COMPLETE --> MIGRATION
    COMPLETE_SKILLS --> MIGRATION
    API_REF --> MIGRATION
```

**Diagram: v1.0.0 Production Readiness Gates**

#### Comprehensive Test Coverage

Establishes three-tier testing:

| Test Type | Scope | Example |
|-----------|-------|---------|
| Unit | Individual validators, parsers | `validate-skills.py` checks |
| Integration | Workflow command execution | `execute-ticket` creates files |
| End-to-End | Complete epic lifecycle | Discovery → Planning → Execution → Retro |

Target: 80% code coverage measured by `pytest --cov` and visible in CI.

#### Performance Benchmarks

Defines measurable performance targets:

| Metric | Target | Measurement |
|--------|--------|-------------|
| Skill activation time | <100ms | Time from trigger to SKILL.md load |
| Routing decision time | <200ms | Context analysis + skill selection |
| Workflow command execution | <5s | Command parsing + MCP call + validation |
| Documentation build time | <60s | `npm run build` for full site |

Benchmarks run in CI on every commit. Performance regressions block merges.

#### Security Audit

Third-party security review covering:
- Credential handling in `.claude/workflow-config.json` and `.env.local`
- Secret leakage prevention in Common Ground storage
- Input validation for workflow commands
- Dependency vulnerability scanning (`npm audit`, `pip check`)
- OWASP Top 10 compliance

Audit report published with v1.0.0 release.

#### Documentation Completion

Documentation completeness requirements:

| Category | Requirement | Example |
|----------|-------------|---------|
| Commands | Every command documented | All 11 workflow commands with examples |
| Skills | Every skill documented | All 66 skills with trigger examples |
| Configuration | All config files explained | `.claude/skills-config.json` schema |
| Migration | Version-to-version guides | v0.4 → v0.5 breaking changes |
| API | MCP integration reference | Atlassian MCP server setup |

**Sources:** [ROADMAP.md:122-137]()

### Stable Guarantees

v1.0.0 introduces formal stability commitments:

```mermaid
graph LR
    subgraph "Semantic Versioning"
        SV["MAJOR.MINOR.PATCH"]
        MAJOR["MAJOR: Breaking changes"]
        MINOR["MINOR: New features"]
        PATCH["PATCH: Bug fixes"]
    end
    
    subgraph "Backward Compatibility"
        BC_SKILLS["Skills maintain<br/>compatibility"]
        BC_CONFIG["Config files<br/>forward-compatible"]
        BC_WORKFLOW["Workflow states<br/>upgradable"]
    end
    
    subgraph "Deprecation Policy"
        DEP_NOTICE["Deprecation notice<br/>one minor version<br/>in advance"]
        DEP_SUPPORT["Deprecated features<br/>supported for<br/>one major version"]
        DEP_GUIDE["Migration guide<br/>for removal"]
    end
    
    subgraph "Support Model"
        LTS["Long-term support:<br/>Current + Previous<br/>minor version"]
        SECURITY["Security patches:<br/>Backported to<br/>supported versions"]
    end
    
    SV --> MAJOR
    SV --> MINOR
    SV --> PATCH
    
    MAJOR --> BC_SKILLS
    MAJOR --> BC_CONFIG
    MAJOR --> BC_WORKFLOW
    
    MINOR --> DEP_NOTICE
    DEP_NOTICE --> DEP_SUPPORT
    DEP_SUPPORT --> DEP_GUIDE
    
    LTS --> SECURITY
```

**Diagram: Stability and Compatibility Guarantees**

#### Semantic Versioning Commitment

| Version Change | Impact | Example |
|----------------|--------|---------|
| MAJOR (2.0.0) | Breaking changes, architecture shifts | Remove deprecated commands, change config format |
| MINOR (1.1.0) | New features, new skills, backward-compatible | Add 10 new skills, new workflow phase |
| PATCH (1.0.1) | Bug fixes, documentation, minor improvements | Fix routing bug, update docs |

Release cadence:
- Minor versions: Quarterly (every 3 months)
- Patch versions: As needed (typically 2-3 per minor version)
- Major versions: When significant architecture changes occur (12-18 months)

#### Backward Compatibility

Within major versions (e.g., all v1.x.x releases):
- Existing skill files work without modification
- Configuration files are forward-compatible (new fields added, old fields retained)
- Workflow state files upgrade automatically
- Plugins installed via marketplace update seamlessly

#### Deprecation Policy

Three-phase deprecation process:

| Phase | Version | Action |
|-------|---------|--------|
| Deprecation Notice | v1.1.0 | Feature marked deprecated, warning in docs |
| Continued Support | v1.2.0-v1.9.0 | Feature works but logs deprecation warning |
| Removal | v2.0.0 | Feature removed, migration guide published |

Example: Deprecating `complete-sprint` command
- v1.1.0: Mark deprecated, suggest `/retrospectives:complete-epic` alternative
- v1.2.0-v1.9.0: Command works but warns on invocation
- v2.0.0: Command removed, migration guide shows replacement workflow

#### Long-Term Support Model

Support maintained for:
- Current minor version (e.g., v1.3.x)
- Previous minor version (e.g., v1.2.x)

Security patches backported to both supported versions. Users on older versions (e.g., v1.1.x) must upgrade to receive fixes.

**Sources:** [ROADMAP.md:133-193]()

---

## Beyond v1.0.0 - Future Considerations

Post-v1.0.0 features are exploratory and subject to community feedback. No firm commitments or timelines.

### Community and Ecosystem

```mermaid
graph TB
    subgraph "Marketplace for Skills"
        COMMUNITY_SKILLS["Community-created<br/>skills"]
        SKILL_REGISTRY["Central skill<br/>registry"]
        VERSIONING["Skill versioning<br/>and updates"]
        RATING["Ratings and<br/>reviews"]
    end
    
    subgraph "Plugin Architecture"
        CUSTOM_INTEG["Custom integrations<br/>beyond MCP"]
        SKILL_APIS["Skill extension<br/>APIs"]
        HOOKS["Lifecycle hooks:<br/>pre/post command"]
    end
    
    subgraph "Team Collaboration"
        SHARED_GROUND["Shared Common Ground<br/>across team"]
        WORKFLOW_TEMPLATES["Team workflow<br/>templates"]
        ASSUMPTION_SYNC["Assumption<br/>synchronization"]
    end
    
    subgraph "IDE Integrations"
        VSCODE["VS Code extension:<br/>inline skill suggestions"]
        JETBRAINS["JetBrains plugin:<br/>code actions"]
        INLINE_DOC["Inline documentation<br/>from skills"]
    end
    
    subgraph "CI/CD Connectors"
        GITHUB_ACTIONS["GitHub Actions<br/>skill validation"]
        GITLAB_CI["GitLab CI<br/>workflow execution"]
        JENKINS["Jenkins plugin"]
    end
    
    COMMUNITY_SKILLS --> SKILL_REGISTRY
    SKILL_REGISTRY --> VERSIONING
    VERSIONING --> RATING
    
    CUSTOM_INTEG --> SKILL_APIS
    SKILL_APIS --> HOOKS
    
    SHARED_GROUND --> WORKFLOW_TEMPLATES
    WORKFLOW_TEMPLATES --> ASSUMPTION_SYNC
    
    VSCODE --> INLINE_DOC
    JETBRAINS --> INLINE_DOC
    
    GITHUB_ACTIONS --> GITLAB_CI
    GITLAB_CI --> JENKINS
```

**Diagram: Post-1.0 Ecosystem Vision**

#### Marketplace for Community Skills

Enable third-party skill distribution:
- Central registry at `skills.registry.claude.com` (hypothetical)
- Skill submission workflow with review process
- Versioning and dependency management (`skill.json` manifest)
- Rating system and quality metrics (usage count, satisfaction score)

Users install community skills: `npx skills install @community/ruby-on-rails-expert`

#### Plugin Architecture

Extensibility beyond current MCP integration:
- Skill extension APIs for adding custom reference sources
- Lifecycle hooks: `beforeCommand`, `afterCommand`, `onSkillActivate`
- Custom validators for organization-specific standards

Example: Organization-specific security skill that validates against internal policies.

#### Team Collaboration Features

Multi-user workflow enhancements:
- Shared Common Ground repository (Git-backed)
- Team workflow templates (standardized epic structures)
- Assumption synchronization (pull/push assumptions across team)
- Role-based skill activation (different skill sets for architects vs. implementers)

#### IDE Integrations

Native IDE support:
- VS Code extension with inline skill suggestions
- JetBrains plugin (IntelliJ, PyCharm, WebStorm)
- Inline documentation from skill reference files
- Code actions triggered by skill routing

Example: User types "implement authentication" in VS Code, extension suggests `secure-code-guardian` and `react-expert` with inline docs.

#### CI/CD Pipeline Connectors

Automated skill validation in pipelines:
- GitHub Actions: Run `validate-skills.py` on PRs
- GitLab CI: Execute workflow commands in pipelines
- Jenkins plugin for skill-aware code review

Example: PR validation fails if new code contradicts ESTABLISHED Common Ground assumptions.

**Sources:** [ROADMAP.md:140-146]()

---

## Contributing to the Roadmap

The roadmap is community-driven. Contributions are welcomed through multiple channels.

### Contribution Channels

| Channel | Purpose | Process |
|---------|---------|---------|
| GitHub Issues | Feature requests, bug reports | Open issue with `enhancement` label, use template |
| Discussions | Roadmap feedback, prioritization | Comment on existing discussions, vote with reactions |
| Pull Requests | New skills, documentation | Follow [Creating and Modifying Skills](#2.4) guide |

### Feature Request Process

1. **Open GitHub Issue**: Use `enhancement` label and feature request template
2. **Explain Use Case**: Describe problem, expected benefits, example scenarios
3. **Community Feedback**: Other users comment, vote with 👍/👎 reactions
4. **Maintainer Review**: Evaluated for alignment with roadmap, technical feasibility
5. **Roadmap Addition**: If accepted, added to appropriate version milestone

### Voting on Priorities

Existing feature requests can be prioritized through:
- **Reactions**: 👍 for support, 👎 for concerns
- **Comments**: Share your specific use cases
- **Refinement**: Help clarify requirements and edge cases

High-vote issues are prioritized in release planning.

**Sources:** [ROADMAP.md:150-173]()

---

## Versioning Philosophy

The project follows strict semantic versioning with defined compatibility guarantees.

### Version Number Semantics

| Component | Format | Meaning | Example |
|-----------|--------|---------|---------|
| MAJOR | X.0.0 | Breaking changes, incompatible API | v2.0.0: Remove deprecated commands |
| MINOR | 0.X.0 | New features, backward-compatible | v1.3.0: Add 15 new skills |
| PATCH | 0.0.X | Bug fixes, documentation | v1.2.1: Fix routing bug |

### Release Cadence

- **Minor versions**: Quarterly (every 3 months)
- **Patch versions**: As needed (typically 2-3 per minor version)
- **Major versions**: 12-18 months (when significant architecture changes occur)

### Backward Compatibility Rules

Within major versions:
- Skills maintain API compatibility
- Configuration files are forward-compatible (new fields added, old fields preserved)
- Workflow state files upgrade automatically
- Plugins update seamlessly via marketplace

Between major versions:
- Deprecation notices provided one minor version in advance
- Migration guides published with major release
- Support for previous major version maintained for 6 months post-release

**Sources:** [ROADMAP.md:176-193]()

---

## Staying Updated

Subscribe to roadmap changes through multiple channels:

| Channel | Frequency | Content |
|---------|-----------|---------|
| GitHub Watch | Real-time | Issues, PRs, discussions, releases |
| Releases Page | Per version | Version announcements, changelogs |
| GitHub Discussions | Ongoing | Roadmap discussions, feature debates |
| Issue Tracker | Real-time | Feature progress, bug fixes |

**Watch Configuration**: Go to repository → Watch → Custom → Releases, Discussions

**Sources:** [ROADMAP.md:196-201]()

---

# Page: Reference

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [assets/social-preview.html](assets/social-preview.html)
- [assets/social-preview.png](assets/social-preview.png)
- [site/public/robots.txt](site/public/robots.txt)

</details>



This page provides quick reference materials for the Claude Skills repository, including the social preview generation system, repository structure overview, and common terminology. For detailed information about specific systems, see [Overview](#1), [Skills System](#2), [Workflow Commands](#3), or other specialized pages.

## Social Preview Generation System

The repository includes an automated system for generating social preview images (Open Graph/Twitter Card images) used when sharing links on social media. The system uses a standalone HTML template with embedded CSS that gets rendered to PNG via headless browser tools.

### Template Architecture

The social preview template is a self-contained HTML file at [assets/social-preview.html:1-304]() that renders a 1280×640px canvas with dynamic content injection. The template uses:

- **Inter font family** loaded from Google Fonts for consistent typography
- **Gradient background** with animated overlay effects for visual appeal
- **Grid pattern overlay** for subtle texture
- **Glassmorphic stat cards** with backdrop blur effects
- **Responsive flexbox layout** for content positioning

```mermaid
graph TB
    subgraph "Template Structure"
        HTML[social-preview.html]
        STYLES[Embedded CSS Styles]
        CONTENT[Dynamic Content Placeholders]
    end
    
    subgraph "Visual Components"
        BG[Gradient Background<br/>135deg purple-blue]
        OVERLAY[Animated Gradient Overlay<br/>pulse keyframes]
        GRID[Grid Pattern<br/>40px squares]
        TITLE[Title: Claude Skills<br/>92px font-weight 900]
        BADGE[Awesome Badge<br/>SVG from awesome.re]
        SUBTITLE[Subtitle with counts<br/>36px font-weight 700]
        STATS[Stat Cards<br/>5 glassmorphic badges]
        TAGLINE[Bottom Tagline<br/>centered absolute]
        ACCENT[Bottom Color Accent<br/>8px gradient bar]
    end
    
    subgraph "Dynamic Content Markers"
        SC["<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->"]
        WC["<!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT -->"]
        RC["<!-- REFERENCE_COUNT -->365<!-- /REFERENCE_COUNT -->"]
    end
    
    HTML --> STYLES
    HTML --> CONTENT
    
    CONTENT --> BG
    CONTENT --> OVERLAY
    CONTENT --> GRID
    CONTENT --> TITLE
    CONTENT --> BADGE
    CONTENT --> SUBTITLE
    CONTENT --> STATS
    CONTENT --> TAGLINE
    CONTENT --> ACCENT
    
    SUBTITLE --> SC
    SUBTITLE --> WC
    STATS --> WC
    STATS --> RC
```

**Sources:** [assets/social-preview.html:1-304]()

### Content Injection Points

The template includes HTML comment markers for dynamic content injection by build scripts:

| Marker | Location | Purpose |
|--------|----------|---------|
| `<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->` | Line 258, 267 | Number of skills (appears in subtitle and stat card) |
| `<!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT -->` | Line 258, 267 | Number of workflows (appears in subtitle and stat card) |
| `<!-- REFERENCE_COUNT -->365<!-- /REFERENCE_COUNT -->` | Line 273 | Number of reference files (appears in stat card) |

These markers allow `update-docs.py` or similar build scripts to inject current counts from `version.json` before rendering.

**Sources:** [assets/social-preview.html:258-273]()

### Style System

The template uses a comprehensive CSS system with:

```mermaid
graph LR
    subgraph "Color System"
        GRAD[Primary Gradient<br/>7c3aed → 6366f1 → 3b82f6 → 0ea5e9]
        GLOW[Glow Effects<br/>rgba purple/blue 0.6 opacity]
        GLASS[Glassmorphism<br/>rgba white 0.15-0.2 alpha]
    end
    
    subgraph "Layout System"
        CONTAINER[Container<br/>1280×640px fixed]
        CONTENT_PAD[Content Padding<br/>80px 100px]
        FLEX[Flexbox Column<br/>justify-center]
    end
    
    subgraph "Typography"
        TITLE_FONT[Title: 92px / 900 weight<br/>-0.03em letter-spacing]
        SUBTITLE_FONT[Subtitle: 36px / 700 weight]
        STAT_FONT[Stats: 22px / 600 weight]
    end
    
    subgraph "Effects"
        BACKDROP[backdrop-filter: blur 10px]
        SHADOWS[box-shadow layered]
        PULSE[Animation: pulse 8s ease-in-out]
    end
    
    GRAD --> GLOW
    GLASS --> BACKDROP
    CONTAINER --> CONTENT_PAD
    CONTENT_PAD --> FLEX
    TITLE_FONT --> SHADOWS
    PULSE --> GLOW
```

**Sources:** [assets/social-preview.html:10-233]()

### Generation Workflow

The social preview image generation follows this process:

```mermaid
sequenceDiagram
    participant VS as version.json
    participant UD as update-docs.py
    participant TPL as social-preview.html
    participant PUP as Puppeteer/Playwright
    participant PNG as social-preview.png
    
    Note over VS: Source of truth for counts
    UD->>VS: Read skill/workflow/reference counts
    UD->>TPL: Inject counts into HTML markers
    Note over TPL: Template with updated content
    
    Note over PUP: Headless browser rendering
    PUP->>TPL: Load HTML file
    PUP->>PUP: Set viewport 1280×640
    PUP->>PUP: Wait for fonts to load
    PUP->>PUP: Wait for animations (optional)
    PUP->>PNG: Screenshot to PNG
    
    Note over PNG: Used for Open Graph/Twitter Cards
```

The template is designed for static rendering, so the `pulse` animation can be disabled or the screenshot can be taken at a specific animation frame. The generation script would typically:

1. Read counts from `version.json`
2. Replace HTML comment markers in the template
3. Launch headless browser (Puppeteer, Playwright, or similar)
4. Set viewport to exactly 1280×640 pixels
5. Navigate to the local HTML file or data URI
6. Wait for Google Fonts to load
7. Take screenshot and save as `social-preview.png`

**Sources:** [assets/social-preview.html:1-304]()

### Visual Component Reference

| Component | Styling | Purpose |
|-----------|---------|---------|
| `.container` | 1280×640px, gradient background | Main canvas |
| `.gradient-overlay` | Animated radial gradients, 8s pulse | Dynamic visual interest |
| `.grid-overlay` | 40×40px grid lines, 0.5 opacity | Subtle texture |
| `.title` | 92px Inter 900, white, -0.03em tracking | Primary heading |
| `.awesome-badge` | 56px height, drop-shadow | Credibility indicator |
| `.subtitle` | 36px Inter 700, 95% white | Secondary heading with counts |
| `.stat` | Glassmorphic card, 16px padding | Individual metric display |
| `.bottom-tagline` | Centered absolute bottom 40px | Closing message |
| `.bottom-accent` | 8px gradient bar, shadow | Visual terminator |

**Sources:** [assets/social-preview.html:27-232]()

## Repository Structure Overview

The repository follows a structured layout optimized for plugin distribution, documentation generation, and development workflow.

```mermaid
graph TB
    subgraph "Root Level"
        ROOT[Repository Root]
        PLUGIN[plugin.json]
        MARKETPLACE[marketplace.json]
        VERSION[version.json]
        README[README.md]
        QUICKSTART[QUICKSTART.md]
        CHANGELOG[CHANGELOG.md]
        ROADMAP[ROADMAP.md]
        MAKEFILE[Makefile]
    end
    
    subgraph "Skills System"
        SKILLS[skills/]
        SKILL_DIRS["66 skill directories"]
        SKILL_MD[SKILL.md in each]
        REF_DIR[references/ in each]
        REF_FILES["365 .md reference files"]
    end
    
    subgraph "Workflows System"
        COMMANDS[commands/]
        WF_DIRS["9 workflow directories"]
        COMMAND_MD[COMMAND.md in each]
        WF_MANIFEST[workflow-manifest.yaml]
    end
    
    subgraph "Documentation Source"
        DOCS[docs/]
        WF_DOCS[workflow/*.md]
        GUIDE_DOCS["*.md guide files"]
    end
    
    subgraph "Assets"
        ASSETS[assets/]
        SOCIAL_HTML[social-preview.html]
        SOCIAL_PNG[social-preview.png]
    end
    
    subgraph "Build Scripts"
        SCRIPTS[scripts/]
        VALIDATE_SKILLS[validate-skills.py]
        VALIDATE_MD[validate-markdown.py]
        UPDATE_DOCS[update-docs.py]
    end
    
    subgraph "Documentation Site"
        SITE[site/]
        SITE_SRC[src/]
        SITE_PUBLIC[public/]
        SITE_DIST[dist/<br/>generated]
        SYNC[sync-content.mjs]
        CONFIG[astro.config.mjs]
    end
    
    subgraph "CI/CD"
        GH_WF[.github/workflows/]
        RELEASE[release.yml]
        VALIDATE[validate.yml]
    end
    
    subgraph "Ignored Artifacts"
        IGNORE[".gitignore specifies"]
        NODE_MOD[node_modules/]
        SITE_BUILD[site/dist/, site/.astro/]
        SYNCED[site/src/content/docs/<br/>synced directories]
        ENV_FILES[.env, .env.local]
    end
    
    ROOT --> PLUGIN
    ROOT --> MARKETPLACE
    ROOT --> VERSION
    ROOT --> README
    ROOT --> QUICKSTART
    ROOT --> CHANGELOG
    ROOT --> ROADMAP
    ROOT --> MAKEFILE
    
    SKILLS --> SKILL_DIRS
    SKILL_DIRS --> SKILL_MD
    SKILL_DIRS --> REF_DIR
    REF_DIR --> REF_FILES
    
    COMMANDS --> WF_DIRS
    WF_DIRS --> COMMAND_MD
    COMMANDS --> WF_MANIFEST
    
    DOCS --> WF_DOCS
    DOCS --> GUIDE_DOCS
    
    ASSETS --> SOCIAL_HTML
    ASSETS --> SOCIAL_PNG
    
    SCRIPTS --> VALIDATE_SKILLS
    SCRIPTS --> VALIDATE_MD
    SCRIPTS --> UPDATE_DOCS
    
    SITE --> SITE_SRC
    SITE --> SITE_PUBLIC
    SITE --> SITE_DIST
    SITE --> SYNC
    SITE --> CONFIG
    
    GH_WF --> RELEASE
    GH_WF --> VALIDATE
    
    IGNORE --> NODE_MOD
    IGNORE --> SITE_BUILD
    IGNORE --> SYNCED
    IGNORE --> ENV_FILES
```

**Sources:** [.gitignore:1-54]()

### Top-Level Files

| File | Purpose | Maintained By |
|------|---------|---------------|
| `plugin.json` | Plugin definition for AI agent consumption | `update-docs.py` syncs from `version.json` |
| `marketplace.json` | Marketplace metadata layer | `update-docs.py` syncs from `version.json` |
| `version.json` | Single source of truth for version/counts | Manual edit, validates against actual counts |
| `README.md` | Repository introduction and quick start | `update-docs.py` injects version/counts |
| `QUICKSTART.md` | Installation and basic usage guide | `update-docs.py` injects counts |
| `CHANGELOG.md` | Version history and changes | Manual maintenance |
| `ROADMAP.md` | Future plans and feature roadmap | `update-docs.py` injects version |
| `Makefile` | Development commands (`dev-link`, `dev-unlink`) | Manual maintenance |

**Sources:** Based on repository structure from diagrams and typical project layout

### Directory Structure

#### `skills/` Directory

Contains 66 skill subdirectories, each following this pattern:

```
skills/
  ├── {skill-name}/
  │   ├── SKILL.md               # 80-100 line lean core with frontmatter
  │   └── references/            # Deep reference documentation
  │       ├── {topic1}.md        # 100-600 lines each
  │       ├── {topic2}.md
  │       └── ...
```

Each `SKILL.md` includes YAML frontmatter with:
- `triggers`: Keywords for activation
- `related-skills`: Cross-references to other skills
- `domain`: Category (language-experts, backend-frameworks, etc.)
- `scope`: project-level, module-level, or file-level
- `output-format`: code, planning-doc, analysis, or configuration
- `description`: Skill purpose and capabilities

#### `commands/` Directory

Contains 9 workflow command directories:

```
commands/
  ├── {command-name}/
  │   └── COMMAND.md             # Command documentation
  └── workflow-manifest.yaml     # DAG definition of workflow phases
```

#### `docs/` Directory

Source documentation that gets synced to the Astro site:

```
docs/
  ├── workflow/                  # Individual workflow guides
  │   └── *.md
  ├── WORKFLOW_COMMANDS.md       # Overview of workflow system
  ├── COMMON_GROUND.md           # Common Ground documentation
  └── ...                        # Other guide files
```

#### `site/` Directory

Astro Starlight documentation site:

```
site/
  ├── src/
  │   ├── content/docs/          # Markdown content (mostly generated)
  │   │   ├── skills/            # Synced from skills/ (ignored in git)
  │   │   ├── guides/            # Synced from docs/ (ignored in git)
  │   │   ├── workflows/         # Synced from docs/workflow/ (ignored in git)
  │   │   ├── getting-started.md # Synced from QUICKSTART.md (ignored)
  │   │   ├── readme.md          # Synced from README.md (ignored)
  │   │   └── ...                # Other synced files (ignored)
  │   ├── components/            # Custom Astro components
  │   └── ...
  ├── public/                    # Static assets
  │   ├── robots.txt             # SEO configuration
  │   └── ...
  ├── dist/                      # Build output (ignored in git)
  ├── sync-content.mjs           # Pre-build sync script
  ├── astro.config.mjs           # Astro configuration
  └── package.json               # Node dependencies
```

**Sources:** [.gitignore:42-53]()

#### `scripts/` Directory

Python validation and build scripts:

| Script | Purpose |
|--------|---------|
| `validate-skills.py` | Validates skill YAML frontmatter, cross-references, and file existence |
| `validate-markdown.py` | Checks for HTML comments in tables, unclosed code blocks, column consistency |
| `update-docs.py` | Syncs version/counts from `version.json` to 7+ files |

#### `.github/workflows/` Directory

GitHub Actions CI/CD pipelines:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `release.yml` | Tag push (`v*`) | Validates, builds site, deploys to GitHub Pages, creates release |
| `validate.yml` | Reusable workflow | Runs all validation scripts (skills, markdown, docs sync check) |

### Ignored Artifacts

The `.gitignore` file specifies artifacts that should not be tracked:

```mermaid
graph TB
    subgraph "Build Artifacts"
        NODE[node_modules/]
        SITE_DIST[site/dist/]
        ASTRO_CACHE[site/.astro/]
    end
    
    subgraph "Synced Content (Generated)"
        SKILLS_SYNC[site/src/content/docs/skills/]
        GUIDES_SYNC[site/src/content/docs/guides/]
        WF_SYNC[site/src/content/docs/workflows/]
        GETTING_STARTED[site/src/content/docs/getting-started.md]
        README_SYNC[site/src/content/docs/readme.md]
        OTHER_SYNCED[Other synced .md files]
    end
    
    subgraph "Development Files"
        VSCODE[.vscode/]
        IDEA[.idea/]
        SWAP[*.swp, *.swo, *~]
        DS_STORE[.DS_Store]
    end
    
    subgraph "Environment"
        ENV[.env]
        ENV_LOCAL[.env.local]
        ENV_VAR[.env.*.local]
    end
    
    subgraph "Temporary"
        LOGS[*.log]
        PYTHON_CACHE[__pycache__/]
        TEMP[*.tmp, *.temp]
    end
    
    subgraph "Workspace"
        SUBMITS[submits/<br/>Awesome list workspace]
    end
```

**Sources:** [.gitignore:1-54]()

The synced content directories under `site/src/content/docs/` are ignored because they're generated by `sync-content.mjs` before each build. The source of truth remains in the root-level `skills/`, `commands/`, `docs/`, `README.md`, `QUICKSTART.md`, etc.

### SEO Configuration

The site includes a `robots.txt` file for search engine indexing:

```
User-agent: *
Allow: /

Sitemap: https://jeffallan.github.io/claude-skills/sitemap-index.xml
```

This allows all user agents to crawl the documentation site and points to the automatically generated sitemap.

**Sources:** [site/public/robots.txt:1-4]()

## Common Terminology

| Term | Definition |
|------|------------|
| **Progressive Disclosure** | Two-tier architecture where skills have lean cores (80-100 lines) and load detailed references (100-600 lines) only when keywords match |
| **Skill** | A specialized AI capability defined by `SKILL.md` with frontmatter, routing table, and reference files |
| **Workflow Command** | One of 9 structured commands for managing epic lifecycle (discovery, planning, execution, retrospectives) |
| **Common Ground** | Context engineering system for surfacing, validating, and tracking Claude's assumptions about projects |
| **Reference File** | Detailed documentation (100-600 lines) in `references/` subdirectory of a skill, loaded on-demand |
| **Trigger** | Keyword in skill frontmatter that causes skill activation when mentioned in user queries |
| **Related Skills** | Cross-reference metadata forming bidirectional graph between skills |
| **Domain** | Skill category (language-experts, backend-frameworks, frontend-mobile, infrastructure, etc.) |
| **Scope** | Granularity level: project-level, module-level, or file-level |
| **Output Format** | Expected skill output type: code, planning-doc, analysis, or configuration |
| **Backend Adapter** | v0.5.0 planned pattern for pluggable ticketing/documentation systems (local, Jira, GitHub) |
| **CrossRefChecker** | Validation component ensuring bidirectional consistency in related-skills metadata |
| **Description Trap** | Anti-pattern where incomplete skill descriptions cause misuse; prevented by validation |
| **Lean Core** | The 80-100 line `SKILL.md` file containing frontmatter and routing table |
| **Routing Table** | Section in `SKILL.md` mapping keywords to specific reference files |
| **Confidence Tier** | Common Ground classification: ESTABLISHED (no re-ask), WORKING (flag if contradicted), OPEN (ask first) |
| **Markdown Mirror** | `index.html.md` files generated alongside HTML for agent consumption |
| **llms.txt** | LLM-optimized categorical index of documentation |
| **llms-full.txt** | Complete concatenated documentation corpus for LLM consumption |
| **sync-content.mjs** | Pre-build script that transforms repository markdown into Starlight-compatible format |
| **version.json** | Single source of truth for version number, skill count, workflow count, and reference count |
| **Marketplace Layer** | `marketplace.json` wrapping `plugin.json` with additional discovery metadata |
| **Agent Skills Specification** | Standard format for plugin distribution across 15+ AI agents |

**Sources:** Based on terminology used throughout high-level system diagrams and codebase context

---

This reference page is maintained alongside the codebase. For implementation details of specific systems, see the dedicated wiki pages for [Skills System](#2), [Workflow Commands](#3), [Documentation Site](#6), or [Quality Assurance](#7).

---

# Page: Social Preview System

# Social Preview System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [assets/social-preview.html](assets/social-preview.html)
- [assets/social-preview.png](assets/social-preview.png)
- [scripts/validate-skills.py](scripts/validate-skills.py)
- [version.json](version.json)

</details>



The Social Preview System generates dynamic Open Graph images for the repository's GitHub social cards. It uses an HTML template with embedded count placeholders that are synchronized from `version.json`, then rendered to PNG screenshots via Puppeteer during the release process.

For information about version synchronization across documentation files, see [Version Management](#7.3). For the full release pipeline, see [CI/CD Pipeline](#7.4).

---

## Purpose and Scope

The social preview system serves two primary functions:

1. **Visual Branding**: Generates 1280×640px social media preview images with gradient backgrounds, dynamic statistics, and branding elements
2. **Automated Updates**: Synchronizes skill/workflow/reference counts from `version.json` to ensure social previews reflect current repository state

The system outputs `assets/social-preview.png`, which GitHub displays when the repository is shared on social platforms.

**Sources**: [assets/social-preview.html:1-305](), [version.json:1-7]()

---

## Architecture Overview

The social preview system integrates with the repository's version management and release workflows:

```mermaid
graph TB
    subgraph "Version Management"
        VERSION["version.json<br/>{skillCount, workflowCount, referenceFileCount}"]
    end
    
    subgraph "Update Process"
        UPDATE["update-docs.py"]
        TEMPLATE["assets/social-preview.html"]
        MARKERS["HTML Comment Markers<br/>SKILL_COUNT, WORKFLOW_COUNT, REFERENCE_COUNT"]
    end
    
    subgraph "Screenshot Generation"
        PUPPETEER["Puppeteer<br/>Headless Chrome"]
        PNG["assets/social-preview.png<br/>1280x640px"]
    end
    
    subgraph "Validation"
        VALIDATE["validate-skills.py<br/>CountConsistencyChecker"]
    end
    
    VERSION -->|"read counts"| UPDATE
    UPDATE -->|"inject via comment markers"| TEMPLATE
    TEMPLATE -->|"render viewport"| PUPPETEER
    PUPPETEER -->|"screenshot"| PNG
    
    VERSION -.->|"verify sync"| VALIDATE
    TEMPLATE -.->|"check markers"| VALIDATE
    
    style VERSION fill:#ffe1e1
    style TEMPLATE fill:#87CEEB
    style PNG fill:#90EE90
```

**Data Flow**:
1. Developer updates `version.json` with new counts
2. `update-docs.py` finds HTML comment markers in `social-preview.html`
3. Script replaces content between markers (e.g., `<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->`)
4. Puppeteer renders the HTML template in a 1280×640 viewport
5. Screenshot saved as `social-preview.png`

**Sources**: [assets/social-preview.html:1-305](), [version.json:1-7](), [scripts/validate-skills.py:188-196]()

---

## HTML Template Structure

The `social-preview.html` file is a self-contained HTML document with embedded CSS and structured content areas:

```mermaid
graph LR
    subgraph "HTML Document Structure"
        HEAD["<head><br/>Google Fonts: Inter<br/>Embedded <style>"]
        BODY["<body>"]
    end
    
    subgraph "Container Elements"
        CONTAINER[".container<br/>1280x640px<br/>Gradient Background"]
        OVERLAY[".gradient-overlay<br/>.grid-overlay<br/>Decorative Layers"]
    end
    
    subgraph "Content Areas"
        ICON[".icon<br/>Lightning Emoji"]
        TITLEROW[".title-row<br/>Title + Badge"]
        SUBTITLE[".subtitle<br/>Dynamic Count Text"]
        STATS[".stats<br/>5 Stat Pills"]
        BOTTOM[".bottom-tagline<br/>Centered Text"]
    end
    
    HEAD --> BODY
    BODY --> CONTAINER
    CONTAINER --> OVERLAY
    CONTAINER --> ICON
    CONTAINER --> TITLEROW
    CONTAINER --> SUBTITLE
    CONTAINER --> STATS
    CONTAINER --> BOTTOM
```

### Key Elements

| Element | Purpose | Dynamic Content |
|---------|---------|-----------------|
| `.container` | 1280×640px viewport with gradient background | Static |
| `.title-row` | "Claude Skills" heading + Awesome badge | Static |
| `.subtitle` | Main descriptor with counts | `SKILL_COUNT`, `WORKFLOW_COUNT` |
| `.stats` | Five pill-shaped statistics | `WORKFLOW_COUNT`, `REFERENCE_COUNT` |
| `.bottom-tagline` | Footer text | Static |

**Example Subtitle with Markers**:
```html
<h2 class="subtitle">
  <!-- SKILL_COUNT -->66<!-- /SKILL_COUNT --> Specialized Skills and 
  <!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT --> workflows for Full-Stack Developers
</h2>
```

**Sources**: [assets/social-preview.html:95-127](), [assets/social-preview.html:252-259](), [assets/social-preview.html:263-294]()

---

## Dynamic Content Injection System

The template uses HTML comment markers as replacement targets for `update-docs.py`:

### Marker Format

```html
<!-- {KEY} -->{current_value}<!-- /{KEY} -->
```

Where `{KEY}` is one of:
- `SKILL_COUNT` - Number of skills from `version.json:skillCount`
- `WORKFLOW_COUNT` - Number of workflows from `version.json:workflowCount`
- `REFERENCE_COUNT` - Number of reference files from `version.json:referenceFileCount`

### Injection Points

```mermaid
graph TB
    subgraph "social-preview.html Markers"
        S1["Line 258: SKILL_COUNT in subtitle"]
        S2["Line 258: WORKFLOW_COUNT in subtitle"]
        S3["Line 267: WORKFLOW_COUNT in stats[0]"]
        S4["Line 273: REFERENCE_COUNT in stats[1]"]
    end
    
    subgraph "version.json Source"
        V1["skillCount: 66"]
        V2["workflowCount: 9"]
        V3["referenceFileCount: 365"]
    end
    
    V1 -->|"inject"| S1
    V2 -->|"inject"| S2
    V2 -->|"inject"| S3
    V3 -->|"inject"| S4
```

### Actual Template Locations

| Line | Marker | Context |
|------|--------|---------|
| 258 | `SKILL_COUNT` | Subtitle: "66 Specialized Skills and" |
| 258 | `WORKFLOW_COUNT` | Subtitle: "9 workflows for Full-Stack Developers" |
| 267 | `WORKFLOW_COUNT` | Stats pill: "🚀 9 Workflows" |
| 273 | `REFERENCE_COUNT` | Stats pill: "📚 365 Reference Files" |

**Update Process** (inferred from validation):
```python
# update-docs.py logic (inferred)
with open('version.json') as f:
    version = json.load(f)

template = Path('assets/social-preview.html').read_text()

# Replace each marker
template = re.sub(
    r'<!-- SKILL_COUNT -->\d+<!-- /SKILL_COUNT -->',
    f'<!-- SKILL_COUNT -->{version["skillCount"]}<!-- /SKILL_COUNT -->',
    template
)
# ... repeat for WORKFLOW_COUNT, REFERENCE_COUNT
```

**Sources**: [assets/social-preview.html:258-273](), [version.json:1-7](), [scripts/validate-skills.py:188-196]()

---

## Screenshot Generation

While the Puppeteer script is not included in the provided files, the template is designed for automated screenshot generation:

### Viewport Configuration

```mermaid
graph LR
    subgraph "Template Specifications"
        SIZE[".container<br/>width: 1280px<br/>height: 640px"]
        BG["background: gradient<br/>7c3aed → 6366f1 → 3b82f6 → 0ea5e9"]
        FONT["font-family: Inter<br/>Google Fonts preconnect"]
    end
    
    subgraph "Puppeteer Config (Inferred)"
        VIEWPORT["viewport: {width: 1280, height: 640}"]
        DEVICE["deviceScaleFactor: 2<br/>for retina displays"]
        OUTPUT["screenshot: assets/social-preview.png"]
    end
    
    SIZE --> VIEWPORT
    BG --> OUTPUT
    FONT --> DEVICE
```

**Template Design Assumptions**:
- **Fixed Dimensions**: Container is exactly 1280×640px (GitHub/Twitter standard)
- **Font Loading**: Google Fonts preconnect ensures Inter font loads before screenshot
- **No Animations**: Static content with CSS animations disabled for consistent rendering
- **Overflow Hidden**: `body { overflow: hidden }` prevents scrollbars

**Inferred Puppeteer Workflow**:
```javascript
// generate-preview.js (inferred structure)
const puppeteer = require('puppeteer');

const browser = await puppeteer.launch();
const page = await browser.newPage();

await page.setViewport({ width: 1280, height: 640, deviceScaleFactor: 2 });
await page.goto(`file://${process.cwd()}/assets/social-preview.html`, {
  waitUntil: 'networkidle0'  // Wait for fonts to load
});

await page.screenshot({
  path: 'assets/social-preview.png',
  type: 'png'
});
```

**Sources**: [assets/social-preview.html:10-33](), [assets/social-preview.html:17-26]()

---

## CSS Styling Architecture

The template uses a layered visual design with multiple decorative elements:

### Layer Composition

```mermaid
graph TB
    subgraph "Visual Layers (z-index order)"
        L1["Background Gradient<br/>linear-gradient 135deg<br/>purple → blue spectrum"]
        L2[".gradient-overlay<br/>radial gradients<br/>pulse animation"]
        L3[".grid-overlay<br/>40px grid pattern<br/>white 3% opacity"]
        L4[".glow elements<br/>600px blur circles<br/>decorative"]
        L5[".content<br/>z-index: 10<br/>actual text/stats"]
        L6[".bottom-accent<br/>8px gradient bar<br/>bottom edge"]
    end
    
    L1 --> L2
    L2 --> L3
    L3 --> L4
    L4 --> L5
    L5 --> L6
```

### Key Style Classes

| Class | Purpose | Notable Properties |
|-------|---------|-------------------|
| `.container` | Main viewport | `width: 1280px`, `height: 640px`, gradient background |
| `.gradient-overlay` | Animated radial gradients | `animation: pulse 8s`, purple/blue overlays |
| `.grid-overlay` | Subtle grid texture | `background-size: 40px 40px`, linear gradients |
| `.title` | Main heading | `font-size: 92px`, `font-weight: 900`, white with shadow |
| `.subtitle` | Count display | `font-size: 36px`, `font-weight: 700`, white 95% opacity |
| `.stat` | Pill-shaped badges | `backdrop-filter: blur(10px)`, glassmorphism effect |

**Glassmorphism Pattern**:
```css
.stat {
    background: rgba(255, 255, 255, 0.15);
    backdrop-filter: blur(10px);
    border: 1px solid rgba(255, 255, 255, 0.2);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}
```

**Sources**: [assets/social-preview.html:35-66](), [assets/social-preview.html:148-176](), [assets/social-preview.html:10-33]()

---

## Integration with Version Management

The social preview system is part of a larger version synchronization process:

```mermaid
graph TB
    subgraph "Single Source of Truth"
        VERSION["version.json<br/>{version, skillCount, workflowCount, referenceFileCount}"]
    end
    
    subgraph "Update Targets (7+ files)"
        README["README.md"]
        PLUGIN["plugin.json"]
        MARKET["marketplace.json"]
        QUICK["QUICKSTART.md"]
        ROAD["ROADMAP.md"]
        SOCIAL["social-preview.html"]
    end
    
    subgraph "Update Script"
        UPDATER["update-docs.py<br/>--check for CI<br/>normal mode for dev"]
    end
    
    subgraph "Validation"
        CHECKER["validate-skills.py<br/>CountConsistencyChecker"]
    end
    
    VERSION --> UPDATER
    UPDATER -->|"replace markers"| README
    UPDATER -->|"replace markers"| PLUGIN
    UPDATER -->|"replace markers"| MARKET
    UPDATER -->|"replace markers"| QUICK
    UPDATER -->|"replace markers"| ROAD
    UPDATER -->|"replace markers"| SOCIAL
    
    VERSION -.->|"verify"| CHECKER
    SOCIAL -.->|"verify"| CHECKER
```

### Count Consistency Validation

The `validate-skills.py` script includes a `CountConsistencyChecker` that verifies:

1. **Actual Counts Match**: Files in `skills/` directory count equals `version.json:skillCount`
2. **Marker Sync**: HTML markers in `social-preview.html` contain current counts
3. **Cross-File Consistency**: All 7+ files using counts are synchronized

**Validation Enforcement**:
- **Development**: `update-docs.py` (normal mode) updates markers automatically
- **CI/CD**: `update-docs.py --check` fails if markers are out of sync
- **Release Gate**: `validate.yml` workflow blocks releases with inconsistent counts

**Sources**: [scripts/validate-skills.py:188-196](), [scripts/validate-skills.py:333-365]()

---

## Release Workflow Integration

The social preview generation is integrated into the release pipeline:

```mermaid
graph TB
    subgraph "Developer Actions"
        DEV["Developer updates version.json"]
    end
    
    subgraph "Pre-Commit"
        UPDATE["make dev-link or<br/>python scripts/update-docs.py"]
        VALIDATE["python scripts/validate-skills.py"]
    end
    
    subgraph "CI Pipeline (release.yml)"
        TAG["git tag v*<br/>triggers release"]
        VALIDATATE_CI["Reusable validate.yml<br/>check count consistency"]
        GENERATE["Generate social preview<br/>(Puppeteer screenshot)"]
        DEPLOY["Deploy to GitHub Pages<br/>+ Create Release"]
    end
    
    subgraph "Outputs"
        PNG["assets/social-preview.png<br/>committed to repo"]
        OG["GitHub displays on<br/>social share cards"]
    end
    
    DEV --> UPDATE
    UPDATE --> VALIDATE
    VALIDATE -->|"if passing"| TAG
    TAG --> VALIDATATE_CI
    VALIDATATE_CI -->|"if passing"| GENERATE
    GENERATE --> DEPLOY
    GENERATE --> PNG
    PNG --> OG
```

**Release Checklist** (from Release Process page):
1. Update `version.json` with new counts
2. Run `update-docs.py` to sync all files including `social-preview.html`
3. Run `validate-skills.py` to verify consistency
4. Generate social preview screenshot via Puppeteer
5. Commit updated `social-preview.png`
6. Tag release to trigger deployment

**Sources**: [scripts/validate-skills.py:188-196](), [assets/social-preview.html:1-305]()

---

## Summary

The Social Preview System provides automated, version-synchronized GitHub social cards through:

- **HTML Template**: Self-contained `social-preview.html` with gradient design and HTML comment markers
- **Dynamic Injection**: `update-docs.py` replaces `<!-- SKILL_COUNT -->`, `<!-- WORKFLOW_COUNT -->`, `<!-- REFERENCE_COUNT -->` markers from `version.json`
- **Screenshot Generation**: Puppeteer renders 1280×640px PNG from template
- **Validation**: `CountConsistencyChecker` enforces synchronization across 7+ files
- **CI Integration**: Automated generation during release workflow with validation gates

The system ensures social media previews always reflect the current repository state without manual updates.

**Sources**: [assets/social-preview.html:1-305](), [version.json:1-7](), [scripts/validate-skills.py:188-196]()

---

# Page: Repository Structure

# Repository Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [site/public/robots.txt](site/public/robots.txt)

</details>



This page documents the directory layout and file organization of the claude-skills repository. It explains the purpose of each major directory, the relationship between different parts of the codebase, and how files are organized to support the plugin system, documentation site, and quality assurance processes.

For detailed information about specific subsystems, see: [Skills System](#2) for skill architecture, [Workflow Commands](#3) for command organization, [Documentation Site](#6) for the Astro build pipeline, and [Quality Assurance](#7) for validation scripts.

## Root Directory Layout

The repository follows a flat top-level structure with domain-specific subdirectories for skills, commands, documentation, and build artifacts.

**Root Directory Tree**

```mermaid
graph TB
    ROOT["/"]
    
    subgraph "Core Content"
        SKILLS["skills/"]
        COMMANDS["commands/"]
        DOCS["docs/"]
    end
    
    subgraph "Build & Distribution"
        SITE["site/"]
        SCRIPTS["scripts/"]
        VERSION["version.json"]
        PLUGIN["plugin.json"]
        MARKET["marketplace.json"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        QUICKSTART["QUICKSTART.md"]
        SKILLSGUIDE["SKILLS_GUIDE.md"]
        CHANGELOG["CHANGELOG.md"]
        CONTRIBUTING["CONTRIBUTING.md"]
        ROADMAP["ROADMAP.md"]
    end
    
    subgraph "Config & CI"
        GITHUB[".github/workflows/"]
        GITIGNORE[".gitignore"]
        PACKAGE["package.json"]
    end
    
    ROOT --> SKILLS
    ROOT --> COMMANDS
    ROOT --> DOCS
    ROOT --> SITE
    ROOT --> SCRIPTS
    ROOT --> VERSION
    ROOT --> PLUGIN
    ROOT --> MARKET
    ROOT --> README
    ROOT --> QUICKSTART
    ROOT --> SKILLSGUIDE
    ROOT --> CHANGELOG
    ROOT --> CONTRIBUTING
    ROOT --> ROADMAP
    ROOT --> GITHUB
    ROOT --> GITIGNORE
    ROOT --> PACKAGE
```

Sources: [README.md:1-132](), [CHANGELOG.md:1-369](), [.gitignore:1-54]()

| Path | Purpose | Key Files |
|------|---------|-----------|
| `skills/` | 66 skill definitions with progressive disclosure | `*/SKILL.md`, `*/references/*.md` |
| `commands/` | 9 workflow commands organized by phase | `common-ground/`, `project/*/` |
| `docs/` | Supplementary documentation guides | `WORKFLOW_COMMANDS.md`, `COMMON_GROUND.md` |
| `site/` | Astro Starlight documentation site | `src/`, `dist/`, `astro.config.mjs` |
| `scripts/` | Validation and synchronization scripts | `validate-skills.py`, `update-docs.py` |
| `version.json` | Single source of truth for versions/counts | Central metadata file |
| `plugin.json` | Claude Code plugin definition | Installed skills manifest |
| `marketplace.json` | Plugin marketplace metadata | Distribution layer |
| `.github/workflows/` | CI/CD automation | `release.yml`, `validate.yml` |

Sources: [README.md:85-94](), [CHANGELOG.md:242-254]()

## Skills Directory Structure

The `skills/` directory contains 66 skill subdirectories, each following a two-tier progressive disclosure architecture. Skills are organized by domain into subdirectories, with each skill containing a lean `SKILL.md` core and a `references/` subdirectory for deep-dive content.

**Skills Organization Pattern**

```mermaid
graph LR
    subgraph "skills/"
        REACT["react-expert/"]
        NESTJS["nestjs-expert/"]
        PYTHON["python-pro/"]
        DOTS["..."]
        FOOL["the-fool/"]
    end
    
    subgraph "react-expert/"
        REACT_SKILL["SKILL.md<br/>(80-100 lines)"]
        REACT_REFS["references/"]
    end
    
    subgraph "references/"
        REF1["server-components.md"]
        REF2["hooks-patterns.md"]
        REF3["performance.md"]
        REF4["testing.md"]
        REF5["state-management.md"]
        REFN["... (365 total)"]
    end
    
    REACT --> REACT_SKILL
    REACT --> REACT_REFS
    REACT_REFS --> REF1
    REACT_REFS --> REF2
    REACT_REFS --> REF3
    REACT_REFS --> REF4
    REACT_REFS --> REF5
    REACT_REFS --> REFN
```

Sources: [README.md:39-43](), [CHANGELOG.md:40-46]()

### Skill File Structure

Each skill follows this canonical structure:

**File**: `skills/{skill-name}/SKILL.md`
- YAML frontmatter with metadata (triggers, role, scope, output-format, domain, related-skills)
- Brief introduction (~2-3 lines)
- Routing table mapping keywords to reference files
- Usage constraints and behavioral notes

**Directory**: `skills/{skill-name}/references/`
- 5-15 reference files per skill (365 total across all skills)
- Each reference 100-600 lines covering specific subtopics
- Loaded on-demand when routing keywords match user queries

Sources: [CHANGELOG.md:299-308]()

### Skill Naming Conventions

Skills follow domain-specific naming patterns:

| Pattern | Examples | Count |
|---------|----------|-------|
| `{language}-pro` | `python-pro`, `typescript-pro`, `golang-pro` | 12 |
| `{framework}-expert` | `react-expert`, `nestjs-expert`, `vue-expert` | 15+ |
| `{domain}-{role}` | `devops-engineer`, `chaos-engineer`, `sre-engineer` | 20+ |
| `{capability}-{noun}` | `feature-forge`, `debugging-wizard`, `test-master` | 10+ |
| Specialized | `the-fool`, `atlassian-mcp`, `mcp-developer` | 9 |

Sources: [CHANGELOG.md:268-283]()

## Commands Directory Structure

The `commands/` directory contains 9 workflow commands organized into two categories: project management workflows and context engineering utilities.

**Commands Directory Mapping**

```mermaid
graph TB
    COMMANDS["commands/"]
    
    subgraph "Context Engineering"
        CG["common-ground/"]
        CG_CMD["COMMAND.md"]
        CG_REFS["references/"]
        CG_REF1["assumption-types.md"]
        CG_REF2["confidence-tiers.md"]
        CG_REF3["reasoning-graph.md"]
    end
    
    subgraph "Project Workflows"
        PROJ["project/"]
        INTAKE["intake/"]
        DISC["discovery/"]
        PLAN["planning/"]
        EXEC["execution/"]
        RETRO["retrospectives/"]
    end
    
    subgraph "Workflow Definitions"
        YAML1["create-epic-discovery.yaml"]
        YAML2["synthesize-discovery.yaml"]
        YAML3["approve-synthesis.yaml"]
        YAML4["create-epic-plan.yaml"]
        YAML5["create-implementation-plan.yaml"]
        YAML6["execute-ticket.yaml"]
        YAML7["complete-ticket.yaml"]
        YAML8["complete-epic.yaml"]
        MANIFEST["workflow-manifest.yaml"]
    end
    
    COMMANDS --> CG
    COMMANDS --> PROJ
    
    CG --> CG_CMD
    CG --> CG_REFS
    CG_REFS --> CG_REF1
    CG_REFS --> CG_REF2
    CG_REFS --> CG_REF3
    
    PROJ --> INTAKE
    PROJ --> DISC
    PROJ --> PLAN
    PROJ --> EXEC
    PROJ --> RETRO
    
    DISC --> YAML1
    DISC --> YAML2
    DISC --> YAML3
    PLAN --> YAML4
    PLAN --> YAML5
    EXEC --> YAML6
    EXEC --> YAML7
    RETRO --> YAML8
    PROJ --> MANIFEST
```

Sources: [CHANGELOG.md:203-234](), [CHANGELOG.md:242-254]()

### Command Organization Pattern

Commands are organized by workflow phase:

| Directory | Phase | Commands | File Format |
|-----------|-------|----------|-------------|
| `project/intake/` | Pre-discovery | (Reserved for v0.5.0) | `.yaml` |
| `project/discovery/` | Research | `create-epic-discovery`, `synthesize-discovery`, `approve-synthesis` | `.yaml` |
| `project/planning/` | Analysis | `create-epic-plan`, `create-implementation-plan` | `.yaml` |
| `project/execution/` | Implementation | `execute-ticket`, `complete-ticket` | `.yaml` |
| `project/retrospectives/` | Closure | `complete-epic`, `complete-sprint` | `.yaml` |
| `common-ground/` | Context Engineering | `/common-ground` command | `COMMAND.md` + `references/` |

The `workflow-manifest.yaml` at `commands/project/workflow-manifest.yaml` defines the DAG (Directed Acyclic Graph) of workflow dependencies and phase relationships.

Sources: [CHANGELOG.md:242-254]()

### Hybrid Command Pattern

The `/common-ground` command introduced a hybrid pattern (v0.3.2) for complex commands that require extensive reference materials:

- `commands/common-ground/COMMAND.md` - Command definition and invocation logic
- `commands/common-ground/references/` - Supporting reference files (3 files: assumption types, confidence tiers, reasoning graph)

This pattern mirrors the skills system but applies to commands that need deep reference content.

Sources: [CHANGELOG.md:203-219]()

## Documentation Structure

Primary documentation files live at the repository root, with supplementary guides in the `docs/` subdirectory.

**Documentation File Mapping**

```mermaid
graph TB
    subgraph "Root-Level Docs"
        README["README.md<br/>(Hub page)"]
        QUICKSTART["QUICKSTART.md<br/>(Installation)"]
        SKILLSGUIDE["SKILLS_GUIDE.md<br/>(Skill catalog)"]
        CHANGELOG["CHANGELOG.md<br/>(Version history)"]
        CONTRIBUTING["CONTRIBUTING.md<br/>(Contributor guide)"]
        ROADMAP["ROADMAP.md<br/>(Future plans)"]
    end
    
    subgraph "docs/ Subdirectory"
        WF["WORKFLOW_COMMANDS.md"]
        CG_DOC["COMMON_GROUND.md"]
        ATLASSIAN["ATLASSIAN_MCP_SETUP.md"]
        LOCAL["local_skill_development.md"]
    end
    
    subgraph "Generated Markers"
        VERSION_JSON["version.json"]
        MARKERS["<!-- SKILL_COUNT --><br/><!-- WORKFLOW_COUNT --><br/><!-- REFERENCE_COUNT -->"]
    end
    
    VERSION_JSON --> MARKERS
    MARKERS --> README
    MARKERS --> QUICKSTART
    MARKERS --> ROADMAP
```

Sources: [README.md:85-94](), [CHANGELOG.md:121-131]()

### Documentation Synchronization

The `scripts/update-docs.py` script maintains consistency across documentation files by replacing HTML comment markers with values from `version.json`:

**Synchronized Fields**:
- `<!-- SKILL_COUNT -->66<!-- /SKILL_COUNT -->` - Total skill count
- `<!-- WORKFLOW_COUNT -->9<!-- /WORKFLOW_COUNT -->` - Total workflow command count
- `<!-- REFERENCE_COUNT -->365<!-- /REFERENCE_COUNT -->` - Total reference file count

**Target Files** (7 files):
- `README.md` (header badges, footer stats)
- `QUICKSTART.md` (quick stats)
- `ROADMAP.md` (last updated timestamp)
- `plugin.json` (version field)
- `marketplace.json` (version field)
- `social-preview.html` (dynamic content injection)

Sources: [CHANGELOG.md:121-149](), [README.md:2-14]()

## Site Directory Structure

The `site/` directory contains an Astro Starlight documentation site that transforms repository markdown into a dual-format web presence (HTML for humans, Markdown for agents).

**Site Build Pipeline Structure**

```mermaid
graph TB
    subgraph "site/ Root"
        ASTRO_CONFIG["astro.config.mjs<br/>(Starlight config)"]
        PACKAGE_SITE["package.json"]
        SYNC["sync-content.mjs<br/>(Pre-build transform)"]
    end
    
    subgraph "site/src/"
        CONTENT["content/docs/"]
        COMPONENTS["components/"]
        STYLES["styles/"]
    end
    
    subgraph "Generated Content"
        SYNCED_SKILLS["content/docs/skills/<br/>(66 skill pages)"]
        SYNCED_GUIDES["content/docs/guides/<br/>(4 guide pages)"]
        SYNCED_WF["content/docs/workflows/<br/>(9 workflow pages)"]
        SYNCED_ROOT["content/docs/readme.md<br/>content/docs/skills-guide.md"]
    end
    
    subgraph "Build Artifacts (Ignored)"
        NODE_MODULES["node_modules/"]
        DIST["dist/<br/>(Static HTML)"]
        ASTRO_CACHE[".astro/"]
    end
    
    subgraph "Custom Components"
        SOCIAL["SocialIcons.astro<br/>(GitHub stars)"]
        HEADER["Header.astro<br/>(Markdown toggle)"]
    end
    
    SYNC --> SYNCED_SKILLS
    SYNC --> SYNCED_GUIDES
    SYNC --> SYNCED_WF
    SYNC --> SYNCED_ROOT
    
    ASTRO_CONFIG --> DIST
    SYNCED_SKILLS --> DIST
    SYNCED_GUIDES --> DIST
    SYNCED_WF --> DIST
    SYNCED_ROOT --> DIST
    
    COMPONENTS --> SOCIAL
    COMPONENTS --> HEADER
```

Sources: [.gitignore:41-54](), [CHANGELOG.md:94-109]()

### Content Synchronization Script

The `site/sync-content.mjs` script executes during `npm run build` to transform repository markdown:

**Functions**:
- `buildLinkMap()` - Builds registry of path variants for link rewriting
- `cleanSyncedContent()` - Removes previous synced output
- `syncCoreDocs()` - Transforms `README.md` → `content/docs/readme.md`
- `syncGuideDocs()` - Transforms `docs/*.md` → `content/docs/guides/`
- `syncWorkflowDocs()` - Transforms `commands/project/*/` → `content/docs/workflows/`
- `syncSkillPages()` - Transforms `skills/*/SKILL.md` → `content/docs/skills/{domain}/`
- `pageManifest` - Array of all transformed pages for multi-format output

Sources: [CHANGELOG.md:94-109]()

### Ignored Build Artifacts

The following site directories are ignored in version control and regenerated on each build:

| Directory | Purpose | Regeneration Trigger |
|-----------|---------|---------------------|
| `site/node_modules/` | NPM dependencies | `npm install` |
| `site/dist/` | Static HTML output | `npm run build` |
| `site/.astro/` | Astro build cache | Automatic during build |
| `site/src/content/docs/skills/` | Synced skill pages | `sync-content.mjs` |
| `site/src/content/docs/guides/` | Synced guide pages | `sync-content.mjs` |
| `site/src/content/docs/workflows/` | Synced workflow pages | `sync-content.mjs` |
| `site/src/content/docs/getting-started.md` | Synced QUICKSTART | `sync-content.mjs` |

Sources: [.gitignore:41-54]()

## Scripts Directory

The `scripts/` directory contains Python validation scripts and documentation synchronization utilities that enforce quality constraints and maintain consistency.

**Validation Pipeline Components**

```mermaid
graph LR
    subgraph "scripts/"
        VAL_SKILLS["validate-skills.py"]
        VAL_MD["validate-markdown.py"]
        UPDATE["update-docs.py"]
        MIGRATE["migrate-frontmatter.py"]
    end
    
    subgraph "Validation Checks"
        YAML_CHECK["YAML Frontmatter<br/>Parsing"]
        ENUM_CHECK["MetadataEnumChecker<br/>(scope, output-format)"]
        CROSSREF["CrossRefChecker<br/>(Bidirectional validation)"]
        ORPHAN["Orphan Detection"]
        COUNT["CountConsistencyChecker"]
        HTML_TABLE["HTML in Tables"]
        CODE_FENCE["Unclosed Code Blocks"]
        TABLE_SEP["Table Separators"]
    end
    
    subgraph "Target Files"
        VERSION["version.json"]
        SKILLS_DIR["skills/*/SKILL.md"]
        REFS_DIR["skills/*/references/*.md"]
        DOC_FILES["README.md<br/>plugin.json<br/>marketplace.json"]
    end
    
    VAL_SKILLS --> YAML_CHECK
    VAL_SKILLS --> ENUM_CHECK
    VAL_SKILLS --> CROSSREF
    VAL_SKILLS --> ORPHAN
    VAL_SKILLS --> COUNT
    
    VAL_MD --> HTML_TABLE
    VAL_MD --> CODE_FENCE
    VAL_MD --> TABLE_SEP
    
    UPDATE --> VERSION
    UPDATE --> DOC_FILES
    
    VERSION --> COUNT
    SKILLS_DIR --> VAL_SKILLS
    SKILLS_DIR --> VAL_MD
    REFS_DIR --> VAL_SKILLS
    REFS_DIR --> VAL_MD
```

Sources: [CHANGELOG.md:50-73](), [CHANGELOG.md:76-91](), [CHANGELOG.md:121-149]()

### Validation Script Architecture

**validate-skills.py** (Primary Quality Gate):
- `FrontmatterResult` dataclass for parsed YAML
- `_extract_frontmatter()` helper for consistent parsing
- `MetadataEnumChecker` base class for enum field validators
- `CrossRefChecker` for bidirectional `related-skills` validation
- `CountConsistencyChecker` verifies counts against `version.json`
- Exit code 0 = pass, 1 = fail (CI integration)

**validate-markdown.py** (Syntax Checker):
- Detects HTML comments breaking Markdown table parsing
- Identifies unclosed code blocks
- Validates table separator rows
- Checks column count consistency in tables

**update-docs.py** (Synchronization Utility):
- Normal mode: Reads `version.json`, updates 7+ files with markers
- `--check` mode: Verifies synchronization without modifying files (CI usage)
- Auto-bumps `ROADMAP.md` "Last updated" timestamp

Sources: [CHANGELOG.md:76-91](), [CHANGELOG.md:50-67](), [CHANGELOG.md:121-149]()

## Configuration Files

Root-level configuration files define plugin metadata, version management, and distribution settings.

**Configuration File Relationships**

```mermaid
graph TB
    subgraph "Single Source of Truth"
        VERSION["version.json"]
        VERSION_FIELDS["version<br/>skill_count<br/>reference_count<br/>workflow_count"]
    end
    
    subgraph "Distribution Layer"
        PLUGIN["plugin.json"]
        PLUGIN_FIELDS["version<br/>name<br/>description<br/>skills[]<br/>commands[]"]
        
        MARKET["marketplace.json"]
        MARKET_FIELDS["version<br/>name<br/>author<br/>keywords[]"]
    end
    
    subgraph "Documentation"
        README_FILE["README.md"]
        ROADMAP_FILE["ROADMAP.md"]
        QUICKSTART_FILE["QUICKSTART.md"]
        SOCIAL["social-preview.html"]
    end
    
    subgraph "Synchronization"
        UPDATE_SCRIPT["scripts/update-docs.py"]
        MARKERS["HTML Comment Markers"]
    end
    
    VERSION --> VERSION_FIELDS
    VERSION_FIELDS --> UPDATE_SCRIPT
    
    UPDATE_SCRIPT --> MARKERS
    MARKERS --> PLUGIN
    MARKERS --> MARKET
    MARKERS --> README_FILE
    MARKERS --> ROADMAP_FILE
    MARKERS --> QUICKSTART_FILE
    MARKERS --> SOCIAL
    
    PLUGIN --> PLUGIN_FIELDS
    MARKET --> MARKET_FIELDS
```

Sources: [CHANGELOG.md:121-149]()

### version.json Schema

The `version.json` file serves as the central metadata store:

```json
{
  "version": "0.4.7",
  "skill_count": 66,
  "reference_count": 365,
  "workflow_count": 9
}
```

This file is manually updated during releases and drives all count synchronization across documentation and distribution files.

Sources: [CHANGELOG.md:121-131]()

### plugin.json Structure

The `plugin.json` file defines the plugin for Claude Code Agent Skills specification compliance:

**Key Fields**:
- `name`: `"fullstack-dev-skills"`
- `version`: Synced from `version.json`
- `description`: Plugin description with skill/workflow counts
- `author`: Plugin author metadata
- `skills`: Array of paths to `skills/*/SKILL.md` files
- `commands`: Array of paths to `commands/` definitions
- `keywords`: Trigger keywords for marketplace discoverability

Sources: [CHANGELOG.md:242-264]()

### marketplace.json Structure

The `marketplace.json` file provides marketplace-specific metadata:

**Key Fields**:
- `name`: Display name (may differ from `plugin.json`)
- `version`: Synced from `version.json`
- `author`: Author information
- `repository`: GitHub repository URL
- `keywords`: Marketplace search keywords
- `license`: `"MIT"`

This file enables distribution via `/plugin marketplace add jeffallan/claude-skills`.

Sources: [README.md:27-33]()

## CI/CD Workflows

The `.github/workflows/` directory contains GitHub Actions workflows for validation, release automation, and deployment.

**Workflow Dependency Graph**

```mermaid
graph TB
    subgraph "Trigger Events"
        TAG["Push Tag v*"]
        PR["Pull Request"]
        PUSH_MAIN["Push to main"]
    end
    
    subgraph "Workflows"
        RELEASE["release.yml<br/>(Tag-triggered)"]
        CI["ci.yml<br/>(PR/Push)"]
        VALIDATE["validate.yml<br/>(Reusable)"]
    end
    
    subgraph "Validation Steps"
        VAL_SKILLS_WF["validate-skills.py --check all"]
        VAL_MD_WF["validate-markdown.py --check"]
        VAL_DOCS_WF["update-docs.py --check"]
    end
    
    subgraph "Release Steps"
        EXTRACT["Extract Version & Changelog"]
        BUILD["npm run build<br/>(Astro site)"]
        DEPLOY["Deploy to GitHub Pages"]
        CREATE_RELEASE["Create GitHub Release"]
    end
    
    TAG --> RELEASE
    PR --> CI
    PUSH_MAIN --> CI
    
    RELEASE --> VALIDATE
    CI --> VALIDATE
    
    VALIDATE --> VAL_SKILLS_WF
    VALIDATE --> VAL_MD_WF
    VALIDATE --> VAL_DOCS_WF
    
    VALIDATE --> EXTRACT
    EXTRACT --> BUILD
    BUILD --> DEPLOY
    EXTRACT --> CREATE_RELEASE
    DEPLOY --> CREATE_RELEASE
```

Sources: [CHANGELOG.md:94-109](), [CHANGELOG.md:129-136]()

### Workflow Files

| File | Trigger | Purpose | Key Steps |
|------|---------|---------|-----------|
| `release.yml` | Tag push (`v*`) | Automated release & deployment | Extract changelog, validate, build site, deploy to GitHub Pages, create release |
| `validate.yml` | Reusable | Quality gate | Run all validation scripts, exit 1 on failure |
| `ci.yml` | PR, push to main | Pre-merge validation | Trigger `validate.yml` |

The `validate.yml` workflow is reusable and imported by both `release.yml` and `ci.yml`, ensuring consistent quality gates across all environments.

Sources: [CHANGELOG.md:129-136]()

## Ignored Artifacts

The `.gitignore` file excludes generated artifacts, dependencies, and environment-specific files from version control.

**Ignored Categories**:

| Category | Patterns | Rationale |
|----------|----------|-----------|
| Node.js | `node_modules/`, `*.log` | NPM dependencies regenerated via `npm install` |
| Python | `__pycache__/` | Bytecode cache regenerated on execution |
| OS Files | `.DS_Store`, `Thumbs.db` | Platform-specific system files |
| Editor | `.vscode/`, `.idea/`, `*.swp` | IDE-specific configurations |
| Environment | `.env`, `.env.local`, `.env.*.local` | Secrets and local configuration |
| Astro Site | `site/node_modules/`, `site/dist/`, `site/.astro/`, `site/src/content/docs/skills/`, `site/src/content/docs/guides/`, `site/src/content/docs/workflows/` | Build artifacts and synced content |
| Submissions | `submits/` | Awesome list submission workspace |

Sources: [.gitignore:1-54]()

### Synced Content Exclusion

The site content synchronization pattern creates temporary files that are excluded:

- `site/src/content/docs/skills/` - Generated from `skills/*/SKILL.md`
- `site/src/content/docs/guides/` - Generated from `docs/*.md`
- `site/src/content/docs/workflows/` - Generated from `commands/project/*/`
- `site/src/content/docs/getting-started.md` - Generated from `QUICKSTART.md`

These paths are ignored because they are regenerated on every build via `site/sync-content.mjs` and should not be manually edited.

Sources: [.gitignore:41-54]()