<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 9 Architecture and Design · fetched 2026-11-19 -->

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

