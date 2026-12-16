<!-- source: DeepWiki mcp.deepwiki.com · repo BehiSecc/awesome-claude-skills · page 3 Repository Ecosystem · fetched 2026-11-19 -->

# Repository Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the multi-tier structure of external repositories where actual Claude skill implementations are hosted. The `awesome-claude-skills` registry itself contains no executable code—it serves purely as a curated catalog with metadata and hyperlinks. This page details the organizational structure of the distributed ecosystem, the relationships between hosting tiers, and the mapping from registry entries to external codebases.

For information about how skills are categorized within the registry, see [Skill Categories](#2). For details about contributing new skills to the registry, see [Contributing to the Registry](#5).

Sources: [README.md:1-106]()

## Multi-Tier Architecture

The Claude skills ecosystem operates as a distributed network with the `BehiSecc/awesome-claude-skills` repository acting as a central registry that links to implementations hosted across multiple organizations. No skill code resides in the registry repository itself—only documentation entries in [README.md:1-106]().

```mermaid
graph TB
    registry["BehiSecc/awesome-claude-skills<br/>README.md<br/>(Registry Only)"]
    
    subgraph tier1["Tier 1: Official"]
        anthropic["anthropics/skills<br/>10 skills"]
    end
    
    subgraph tier2["Tier 2: Major Community Hubs"]
        obra["obra/superpowers<br/>7 skills"]
        composio["ComposioHQ/awesome-claude-skills<br/>6 skills"]
    end
    
    subgraph tier3["Tier 3: Specialized Collections"]
        kdense["K-Dense-AI/claude-scientific-skills<br/>4 scientific skills"]
        parkola["michalparkola/tapestry-skills-for-claude-code<br/>4 knowledge skills"]
    end
    
    subgraph tier4["Tier 4: Individual Contributors"]
        individual["omkamal/pypict-claude-skill<br/>zxkane/aws-skills<br/>1NickPappas/move-code-quality-skill<br/>coffeefuelbump/csv-data-summarizer<br/>emaynard/family-history-research<br/>smerchek/claude-epub-skill<br/>mhattingpete/claude-skills-marketplace<br/>jthack/ffuf_claude_skill<br/>(9 individual repos)"]
    end
    
    registry -.->|"links to"| anthropic
    registry -.->|"links to"| obra
    registry -.->|"links to"| composio
    registry -.->|"links to"| kdense
    registry -.->|"links to"| parkola
    registry -.->|"links to"| individual
```

**Architecture Characteristics:**
- **Registry Repository:** Single `README.md` file at `BehiSecc/awesome-claude-skills`
- **Total Skills:** ~40 skills distributed across 13+ external repositories
- **Hosting Model:** Each skill link in [README.md:18-91]() points to an external GitHub repository
- **Update Mechanism:** Registry updates via pull requests to [README.md](), actual skill code updates happen in external repos

Sources: [README.md:1-106]()

## Repository Distribution by Tier

The following table maps each external repository to the skills it hosts, organized by tier. Repository URLs and skill directory paths are extracted directly from the registry.

### Tier 1: Official Anthropic

| Repository | Skills Hosted | Lines in README |
|------------|---------------|-----------------|
| `anthropics/skills` | `docx`, `pdf`, `pptx`, `xlsx`, `artifacts-builder`, `internal-comms`, `webapp-testing`, `skill-creator`, `template-skill` | [README.md:18-21](), [README.md:26](), [README.md:53](), [README.md:82](), [README.md:90-91]() |

The official repository provides baseline implementations including:
- All 4 document processing skills in `document-skills/` subdirectory
- Development artifact builder in `artifacts-builder/`
- Meta-tools for skill creation in `skill-creator/` and `template-skill/`

### Tier 2: Major Community Hubs

| Repository | Skills Hosted | Lines in README |
|------------|---------------|-----------------|
| `obra/superpowers` | `test-driven-development`, `using-git-worktrees`, `finishing-a-development-branch`, `root-cause-tracing`, `brainstorming`, `defense-in-depth`, `systematic-debugging` | [README.md:27-29](), [README.md:37](), [README.md:54](), [README.md:81](), [README.md:83]() |
| `ComposioHQ/awesome-claude-skills` | `content-research-writer`, `video-downloader`, `image-enhancer`, `meeting-insights-analyzer`, `file-organizer`, `invoice-organizer` | [README.md:52](), [README.md:66-67](), [README.md:76](), [README.md:88-89]() |

**obra/superpowers** focuses on software development workflow with 7 skills spanning TDD, debugging, and security. All skills are located in the `skills/` subdirectory.

**ComposioHQ/awesome-claude-skills** emphasizes utility and automation with 6 skills for content creation, media processing, and file organization.

### Tier 3: Specialized Collections

| Repository | Skills Hosted | Lines in README |
|------------|---------------|-----------------|
| `K-Dense-AI/claude-scientific-skills` | `scientific-databases`, `scientific-integrations`, `scientific-packages`, `scientific-thinking` | [README.md:43-46]() |
| `michalparkola/tapestry-skills-for-claude-code` | `article-extractor`, `tapestry`, `ship-learn-next`, `youtube-transcript` | [README.md:51](), [README.md:59-60](), [README.md:65]() |

**K-Dense-AI/claude-scientific-skills** provides domain-specific scientific research tools with 26 database integrations, 58 Python packages, and lab automation platforms.

**michalparkola/tapestry-skills-for-claude-code** specializes in knowledge management and content extraction, with all skills in individual subdirectories.

### Tier 4: Individual Contributors

| Repository | Skill | Line in README |
|------------|-------|----------------|
| `omkamal/pypict-claude-skill` | `pypict-claude-skill` | [README.md:30]() |
| `zxkane/aws-skills` | `aws-skills` | [README.md:31]() |
| `1NickPappas/move-code-quality-skill` | `move-code-quality-skill` | [README.md:32]() |
| `coffeefuelbump/csv-data-summarizer-claude-skill` | `csv-data-summarizer-claude-skill` | [README.md:38]() |
| `emaynard/claude-family-history-research-skill` | `family-history-research` | [README.md:55]() |
| `smerchek/claude-epub-skill` | `claude-epub-skill` | [README.md:68]() |
| `mhattingpete/claude-skills-marketplace` | `git-pushing`, `review-implementing`, `test-fixing` | [README.md:73-75]() |
| `jthack/ffuf_claude_skill` | `ffuf_claude_skill` | [README.md:80]() |

Individual contributors typically host a single skill per repository, though `mhattingpete/claude-skills-marketplace` contains 3 skills in an `engineering-workflow-plugin/skills/` subdirectory.

Sources: [README.md:18-91]()

## Repository URL Patterns and Navigation

The registry links to external repositories following specific URL patterns that map to different hosting structures.

```mermaid
graph LR
    subgraph "URL Structure Patterns"
        pattern1["anthropics/skills/tree/main/{category}/{skill}"]
        pattern2["obra/superpowers/tree/main/skills/{skill}"]
        pattern3["ComposioHQ/awesome-claude-skills/tree/master/{skill}"]
        pattern4["K-Dense-AI/claude-scientific-skills/tree/main/{skill}"]
        pattern5["{owner}/{repo}"]
    end
    
    pattern1 -.->|"Example"| ex1["github.com/anthropics/skills/tree/main/document-skills/docx"]
    pattern2 -.->|"Example"| ex2["github.com/obra/superpowers/tree/main/skills/test-driven-development"]
    pattern3 -.->|"Example"| ex3["github.com/ComposioHQ/awesome-claude-skills/tree/master/file-organizer"]
    pattern4 -.->|"Example"| ex4["github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases"]
    pattern5 -.->|"Example"| ex5["github.com/omkamal/pypict-claude-skill"]
```

### URL Pattern Categories

**Multi-Skill Repositories with Subdirectories:**
- `anthropics/skills`: Uses `/tree/main/{category}/{skill}` structure ([README.md:18-21]())
- `obra/superpowers`: Uses `/tree/main/skills/{skill}` or `/blob/main/skills/{skill}` ([README.md:27-29]())
- `K-Dense-AI/claude-scientific-skills`: Uses `/tree/main/{skill}` ([README.md:43-46]())
- `mhattingpete/claude-skills-marketplace`: Uses `/tree/main/engineering-workflow-plugin/skills/{skill}` ([README.md:73-75]())

**Single-Skill Repositories:**
- Individual contributor repos link directly to the root repository URL without subdirectories ([README.md:30-32](), [README.md:38](), [README.md:55](), [README.md:68](), [README.md:80]())

**Mixed Patterns:**
- `ComposioHQ/awesome-claude-skills`: Some skills use `/tree/master/{skill}`, others use `/blob/master/{skill}/SKILL.md` ([README.md:52](), [README.md:66-67](), [README.md:88-89]())

Sources: [README.md:18-91]()

## Skill Distribution Across Tiers

The following diagram quantifies the distribution of the 40 skills across organizational tiers, highlighting the ecosystem's polyglot hosting strategy.

```mermaid
graph TB
    total["Total Skills: ~40<br/>Distributed Across 13+ Repositories"]
    
    t1["Tier 1: Official<br/>anthropics/skills<br/>10 skills (25%)"]
    t2["Tier 2: Community Hubs<br/>obra/superpowers: 7<br/>ComposioHQ: 6<br/>13 skills (33%)"]
    t3["Tier 3: Specialized<br/>K-Dense-AI: 4<br/>michalparkola: 4<br/>8 skills (20%)"]
    t4["Tier 4: Individual<br/>8 contributors<br/>9 skills (22%)"]
    
    total --> t1
    total --> t2
    total --> t3
    total --> t4
    
    t1 -.->|"includes"| meta["Meta-tools:<br/>skill-creator,<br/>template-skill"]
    t2 -.->|"focuses on"| dev["Development<br/>Workflow"]
    t3 -.->|"provides"| domain["Domain<br/>Expertise"]
    t4 -.->|"fills"| niche["Niche<br/>Needs"]
```

### Distribution Analysis

- **Official (25%):** Provides foundational document processing, meta-tools, and baseline development utilities
- **Community Hubs (33%):** Largest contribution tier, focused on extending development workflows and automation
- **Specialized (20%):** Domain-specific deep expertise in scientific research and knowledge management
- **Individual (22%):** Long tail of single-purpose tools filling specific use cases

Sources: [README.md:18-91]()

## Cross-Repository Relationships

Some skills reference or build upon others across repository boundaries, creating an implicit dependency graph.

```mermaid
graph TD
    subgraph "Meta-Layer"
        skill_creator["anthropics/skills/<br/>skill-creator"]
        template_skill["anthropics/skills/<br/>template-skill"]
    end
    
    subgraph "Development Workflow Chain"
        tdd["obra/superpowers/<br/>test-driven-development"]
        worktrees["obra/superpowers/<br/>using-git-worktrees"]
        finishing["obra/superpowers/<br/>finishing-a-development-branch"]
        review["mhattingpete/<br/>review-implementing"]
        test_fix["mhattingpete/<br/>test-fixing"]
        systematic["obra/superpowers/<br/>systematic-debugging"]
    end
    
    subgraph "Document Foundation"
        docx["anthropics/skills/<br/>document-skills/docx"]
        pdf["anthropics/skills/<br/>document-skills/pdf"]
        pptx["anthropics/skills/<br/>document-skills/pptx"]
        xlsx["anthropics/skills/<br/>document-skills/xlsx"]
    end
    
    subgraph "Knowledge Management Flow"
        extractor["michalparkola/<br/>article-extractor"]
        tapestry["michalparkola/<br/>tapestry"]
        ship_learn["michalparkola/<br/>ship-learn-next"]
    end
    
    skill_creator -.->|"generates"| template_skill
    template_skill -.->|"scaffolds"| tdd
    
    tdd -->|"precedes"| worktrees
    worktrees -->|"enables"| finishing
    finishing -->|"triggers"| review
    review -->|"may require"| test_fix
    test_fix -.->|"uses"| systematic
    
    extractor -->|"feeds"| tapestry
    tapestry -.->|"informs"| ship_learn
    
    docx -.->|"shared foundation with"| pdf
    pdf -.->|"shared foundation with"| pptx
    pptx -.->|"shared foundation with"| xlsx
```

### Relationship Types

**Sequential Dependencies:**
- Development workflow: TDD → Git worktrees → Branch finishing → Code review → Test fixing ([README.md:27-29](), [README.md:73-75]())
- Knowledge flow: Article extraction → Tapestry linking → Iterative learning ([README.md:51](), [README.md:59-60]())

**Foundational Dependencies:**
- Meta-tools (`skill-creator`, `template-skill`) enable creation of all other skills ([README.md:90-91]())
- Document skills share common libraries and patterns within `anthropics/skills` ([README.md:18-21]())

**Conceptual Dependencies:**
- Security skills (`defense-in-depth`, `ffuf_claude_skill`) complement development workflow ([README.md:80-81]())
- Scientific skills form an integrated toolchain within `K-Dense-AI/claude-scientific-skills` ([README.md:43-46]())

Sources: [README.md:18-91]()

## Repository Maintenance Models

Different repositories follow distinct maintenance and contribution patterns that affect skill stability and evolution.

| Repository | Maintenance Model | Update Frequency | Contribution Path |
|------------|-------------------|------------------|-------------------|
| `anthropics/skills` | Official, centralized | Periodic releases | Fork → PR to Anthropic |
| `obra/superpowers` | Active community hub | Frequent updates | Fork → PR to obra |
| `ComposioHQ/awesome-claude-skills` | Company-backed | Regular updates | Fork → PR to ComposioHQ |
| `K-Dense-AI/claude-scientific-skills` | Specialized maintainer | Domain-driven updates | Fork → PR to K-Dense-AI |
| `michalparkola/tapestry-skills-for-claude-code` | Individual maintainer | As-needed updates | Fork → PR to michalparkola |
| Individual repos | Single maintainer | Variable | Fork → PR to owner |

### Registry vs. Implementation Separation

The `BehiSecc/awesome-claude-skills` registry follows a distinct lifecycle from the skills it catalogs:

**Registry Updates ([README.md:94-101]()):**
1. Fork `BehiSecc/awesome-claude-skills`
2. Modify [README.md:1-106]() to add/update skill entries
3. Submit PR with new links/descriptions
4. No code review required—only metadata validation

**Skill Implementation Updates:**
1. Fork the specific external repository (e.g., `anthropics/skills`)
2. Modify skill code in that repository
3. Submit PR to that repository
4. Requires code review and testing by repository maintainers

This separation allows the registry to grow independently of skill implementation velocity.

Sources: [README.md:1-106]()

## Repository Health and Activity Indicators

When evaluating skills from different tiers, users should consider repository health metrics that indicate maintenance quality and community engagement.

### Evaluation Criteria

**Official Repositories (Tier 1):**
- Backed by Anthropic with professional maintenance
- Higher reliability and long-term support guarantees
- Examples: All skills in `anthropics/skills` ([README.md:18-21](), [README.md:26](), [README.md:53](), [README.md:82](), [README.md:90-91]())

**Community Hubs (Tier 2):**
- Multiple contributors and active issue tracking
- Regular updates and community feedback integration
- Examples: `obra/superpowers` (7 skills), `ComposioHQ/awesome-claude-skills` (6 skills)

**Specialized Collections (Tier 3):**
- Domain expertise but narrower contributor base
- Updates driven by domain-specific needs
- Examples: `K-Dense-AI/claude-scientific-skills` (scientific research), `michalparkola/tapestry-skills-for-claude-code` (knowledge management)

**Individual Contributors (Tier 4):**
- Single maintainer, variable support levels
- May have slower response to issues
- Higher risk of abandonment but often solve specific niches
- Examples: 9 individual repositories ([README.md:30-32](), [README.md:38](), [README.md:55](), [README.md:68](), [README.md:73-75](), [README.md:80]())

Sources: [README.md:18-91]()

## Ecosystem Growth Patterns

The registry's distributed architecture enables organic growth through multiple pathways.

```mermaid
graph TB
    subgraph "Growth Mechanisms"
        existing["Existing Skills<br/>in Registry"]
        meta["Meta-tools:<br/>skill-creator,<br/>template-skill"]
        developer["Skill Developer"]
    end
    
    subgraph "New Skill Pathways"
        pathway1["Path 1:<br/>Fork existing repo<br/>(e.g., anthropics/skills)<br/>Add new skill<br/>PR to original repo"]
        pathway2["Path 2:<br/>Use meta-tools<br/>Create new repo<br/>Implement skill<br/>PR to registry"]
        pathway3["Path 3:<br/>Independent creation<br/>New repo<br/>Request registry inclusion"]
    end
    
    subgraph "Registry Update"
        pr["PR to README.md"]
        merged["New Skill Listed"]
    end
    
    existing -->|"inspires"| developer
    meta -->|"scaffolds"| developer
    
    developer --> pathway1
    developer --> pathway2
    developer --> pathway3
    
    pathway1 -->|"then"| pr
    pathway2 --> pr
    pathway3 --> pr
    
    pr --> merged
    merged -.->|"becomes"| existing
```

### Growth Statistics

Based on the current registry structure ([README.md:1-106]()):

- **10 functional categories** spanning development, scientific research, content creation, and utilities
- **~40 total skills** distributed across 13+ repositories
- **4 meta-tools** that facilitate ecosystem expansion ([README.md:90-91]())
- **Multiple contribution tiers** enabling diverse participation models

The presence of `skill-creator` and `template-skill` in the official `anthropics/skills` repository creates a self-extending feedback loop where the ecosystem documents the tools needed to expand itself.

Sources: [README.md:1-106]()

---

