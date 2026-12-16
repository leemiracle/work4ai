<!-- source: DeepWiki mcp.deepwiki.com · repo Jeffallan/claude-skills · page 6 Documentation Site · fetched 2026-11-19 -->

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

