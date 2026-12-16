<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 11 Reference · fetched 2026-11-19 -->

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

