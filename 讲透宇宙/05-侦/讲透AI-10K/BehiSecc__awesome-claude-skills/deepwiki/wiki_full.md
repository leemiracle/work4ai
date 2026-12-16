# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a technical overview of the **Awesome Claude Skills** registry, a centralized directory that catalogs external tools and capabilities (called "skills") for extending Claude AI's functionality. This registry operates as a single-file index ([README.md:1-106]()) that links to approximately 40 distributed skill implementations across 10 functional categories.

This overview covers the registry's architecture, its role as a hub in a distributed ecosystem, and how users interact with it. For detailed information about individual skill categories, see [Skill Categories](#2). For the contribution process, see [Contributing to the Registry](#5). For information about the external repositories where skill implementations reside, see [Repository Ecosystem](#3).

**Sources:** [README.md:1-106]()

---

## Single-File Registry Architecture

The Awesome Claude Skills registry consists entirely of a single Markdown file with no executable code. The complete codebase structure is:

```
awesome-claude-skills/
└── README.md  (~106 lines)
```

This file contains:
- Table of Contents with anchor links ([README.md:3-13]())
- 10 categorized sections ([README.md:17-91]())
- ~40 skill entries with descriptions and external GitHub links
- Contribution guidelines ([README.md:93-101]())

Each skill entry follows a consistent format:
```markdown
- [skill-name](https://github.com/org/repo/path) - Description of capabilities
```

This documentation-only approach means the registry serves as a **catalog** rather than a **distribution mechanism**. Users discover skills here but obtain implementations from external repositories.

**Registry Information Density:**

| Component | Count | Lines |
|-----------|-------|-------|
| Total Categories | 10 | ~75 |
| Skill Entries | ~40 | ~40 |
| Table of Contents | 1 | 10 |
| Contribution Guide | 1 | 8 |
| Contact Info | 1 | 3 |

**Sources:** [README.md:1-106]()

---

## Hub-and-Spoke Architecture

### Architecture Overview Diagram

```mermaid
graph TB
    subgraph registry["Registry Core"]
        readme["README.md<br/>Single Source of Truth"]
        toc["Table of Contents<br/>(Lines 3-13)"]
        categories["10 Category Sections<br/>(Lines 17-91)"]
        contrib["Contribution Guidelines<br/>(Lines 93-101)"]
    end
    
    subgraph external["External Repositories"]
        anthropic["anthropics/skills<br/>Official baseline"]
        obra["obra/superpowers<br/>Community hub"]
        composio["ComposioHQ/awesome-claude-skills<br/>Utility focus"]
        kdense["K-Dense-AI/claude-scientific-skills<br/>Scientific domain"]
        individual["Individual repos<br/>Specialized skills"]
    end
    
    readme --> toc
    readme --> categories
    readme --> contrib
    
    categories -.->|"links via hypertext"| anthropic
    categories -.->|"links via hypertext"| obra
    categories -.->|"links via hypertext"| composio
    categories -.->|"links via hypertext"| kdense
    categories -.->|"links via hypertext"| individual
    
    contrib -.->|"references meta-tools from"| anthropic
```

The registry implements a **hub-and-spoke** pattern where:
- **Hub:** [README.md:1-106]() serves as the central index
- **Spokes:** External GitHub repositories host actual skill implementations
- **Connections:** Hyperlinks in skill entries ([README.md:18-91]())

**Sources:** [README.md:1-106]()

---

## Category Distribution

The 10 categories exhibit uneven distribution of skills:

**Category Distribution Table:**

| Category | Line Range | Skill Count | Example Skills |
|----------|------------|-------------|----------------|
| Development & Code Tools | [README.md:25-32]() | 7 | `artifacts-builder`, `test-driven-development`, `git-worktrees` |
| Document Skills | [README.md:17-21]() | 4 | `docx`, `pdf`, `pptx`, `xlsx` |
| Writing & Research | [README.md:50-55]() | 5 | `article-extractor`, `content-research-writer`, `brainstorming` |
| Scientific & Research Tools | [README.md:42-46]() | 4 | `scientific-databases`, `scientific-packages` |
| Media & Content | [README.md:64-68]() | 4 | `youtube-transcript`, `video-downloader`, `image-enhancer` |
| Collaboration & Project Mgmt | [README.md:72-76]() | 4 | `git-pushing`, `review-implementing`, `test-fixing` |
| Security & Web Testing | [README.md:79-83]() | 4 | `ffuf_claude_skill`, `webapp-testing`, `systematic-debugging` |
| Utility & Automation | [README.md:87-91]() | 4 | `file-organizer`, `skill-creator`, `template-skill` |
| Data & Analysis | [README.md:36-38]() | 2 | `root-cause-tracing`, `csv-data-summarizer-claude-skill` |
| Learning & Knowledge | [README.md:58-60]() | 2 | `tapestry`, `ship-learn-next` |

### Category Distribution Diagram

```mermaid
graph LR
    subgraph high_volume["High-Volume Categories (4-7 skills)"]
        dev["Development & Code Tools<br/>7 skills<br/>(Lines 25-32)"]
        write["Writing & Research<br/>5 skills<br/>(Lines 50-55)"]
        doc["Document Skills<br/>4 skills<br/>(Lines 17-21)"]
        sci["Scientific Tools<br/>4 skills<br/>(Lines 42-46)"]
    end
    
    subgraph low_volume["Low-Volume Categories (2 skills)"]
        data["Data & Analysis<br/>2 skills<br/>(Lines 36-38)"]
        learn["Learning & Knowledge<br/>2 skills<br/>(Lines 58-60)"]
    end
    
    registry["README.md"] --> high_volume
    registry --> low_volume
```

Development & Code Tools dominates with 7 skills, indicating the ecosystem's primary orientation toward software development workflows. Data & Analysis and Learning & Knowledge represent emerging areas with limited coverage.

**Sources:** [README.md:3-13](), [README.md:17-91]()

---

## Registry vs Implementation Separation

The registry maintains strict separation between **documentation** and **implementation**:

### Responsibility Matrix

| Aspect | Registry (This Repo) | External Repositories |
|--------|---------------------|----------------------|
| **Content** | Skill metadata, descriptions, links | Actual skill code, configuration files |
| **Files** | [README.md:1-106]() only | Multiple files per skill |
| **Maintenance** | Curating entries, category organization | Implementing features, bug fixes |
| **User Action** | Browse, discover, evaluate | Clone, install, execute |
| **Updates** | Add/remove links, edit descriptions | Develop skill functionality |

### Cross-Repository Reference Pattern

```mermaid
graph TB
    subgraph readme_structure["README.md Structure"]
        line18["Line 18: docx entry"]
        line27["Line 27: test-driven-development entry"]
        line43["Line 43: scientific-databases entry"]
    end
    
    subgraph external_targets["External GitHub URLs"]
        docx_repo["github.com/anthropics/skills/tree/main/<br/>document-skills/docx"]
        tdd_repo["github.com/obra/superpowers/tree/main/<br/>skills/test-driven-development"]
        scidb_repo["github.com/K-Dense-AI/claude-scientific-skills/<br/>tree/main/scientific-databases"]
    end
    
    line18 -.->|"hyperlink"| docx_repo
    line27 -.->|"hyperlink"| tdd_repo
    line43 -.->|"hyperlink"| scidb_repo
    
    docx_repo --> docx_impl["Actual .py files<br/>skill.py, requirements.txt"]
    tdd_repo --> tdd_impl["Actual skill files<br/>SKILL.md, examples/"]
    scidb_repo --> scidb_impl["Actual databases.md<br/>26 database integrations"]
```

Each skill entry in [README.md:18-91]() contains:
1. **Skill identifier** (e.g., `docx`, `test-driven-development`)
2. **External URL** pointing to implementation repository
3. **Brief description** of capabilities

**Example Skill Entry Pattern:**
```markdown
- [skill-name](https://github.com/org/repo/path) - Capability description
```

**Sources:** [README.md:18-91]()

---

## User Interaction Flow

Users interact with the registry through a three-phase discovery-to-implementation pipeline:

### Complete User Journey Diagram

```mermaid
graph TB
    subgraph discovery["Phase 1: Discovery"]
        user_need["User has specific need"]
        browse_toc["Browse Table of Contents<br/>(Lines 3-13)"]
        select_category["Select relevant category<br/>e.g., Development & Code Tools"]
        read_skills["Read skill descriptions<br/>(Lines 25-32 for Dev Tools)"]
    end
    
    subgraph evaluation["Phase 2: Evaluation"]
        evaluate["Evaluate skill description"]
        click_link["Click external GitHub link"]
        view_repo["View external repository"]
        review_impl["Review implementation details"]
    end
    
    subgraph implementation["Phase 3: Implementation"]
        decision{"Suitable for<br/>use case?"}
        clone["Clone/download skill"]
        integrate["Integrate with Claude"]
        use_skill["Use skill"]
    end
    
    subgraph feedback["Phase 4: Feedback Loop"]
        issue["Encounter issue<br/>or improvement"]
        report_choice{"Report to<br/>registry or impl?"}
        pr_registry["Submit PR to<br/>awesome-claude-skills"]
        pr_impl["Submit PR to<br/>external repo"]
    end
    
    user_need --> browse_toc
    browse_toc --> select_category
    select_category --> read_skills
    
    read_skills --> evaluate
    evaluate --> click_link
    click_link --> view_repo
    view_repo --> review_impl
    
    review_impl --> decision
    decision -->|"Yes"| clone
    decision -->|"No"| read_skills
    clone --> integrate
    integrate --> use_skill
    
    use_skill --> issue
    issue --> report_choice
    report_choice -->|"Registry metadata"| pr_registry
    report_choice -->|"Skill functionality"| pr_impl
    
    pr_registry -.->|"Updates"| browse_toc
```

**Phase 1 Entry Points:**
- Direct navigation to category sections ([README.md:3-13]())
- Search/Ctrl+F for keywords in [README.md:1-106]()

**Phase 2 External Links:**
All skill entries ([README.md:18-91]()) link to external repositories using pattern:
```
https://github.com/{org}/{repo}/tree/{branch}/{path}
```

**Phase 4 Contribution Paths:**
- Registry PRs: Fork → Modify [README.md:1-106]() → Submit PR ([README.md:93-99]())
- Issue reporting: [README.md:101]()

**Sources:** [README.md:1-106]()

---

## Ecosystem Positioning

The registry occupies a specific role in the broader Claude skills ecosystem:

### Multi-Tier Ecosystem Structure

```mermaid
graph TB
    subgraph tier_official["Tier 1: Official Baseline"]
        anthropic_skills["anthropics/skills<br/>Official Anthropic repository"]
    end
    
    subgraph tier_community["Tier 2: Community Hubs"]
        obra_hub["obra/superpowers"]
        composio_hub["ComposioHQ/awesome-claude-skills"]
    end
    
    subgraph tier_specialized["Tier 3: Specialized Collections"]
        kdense["K-Dense-AI/claude-scientific-skills"]
        mcp_servers["Individual MCP servers"]
    end
    
    subgraph tier_individual["Tier 4: Individual Contributors"]
        single_skills["Single-purpose skill repos"]
    end
    
    subgraph registry_layer["Registry Aggregation Layer"]
        awesome["BehiSecc/awesome-claude-skills<br/>README.md<br/>Curated directory"]
    end
    
    anthropic_skills -.->|"provides 8 skills"| awesome
    obra_hub -.->|"provides 7 skills"| awesome
    composio_hub -.->|"provides 7 skills"| awesome
    kdense -.->|"provides 4 skills"| awesome
    mcp_servers -.->|"provides individual skills"| awesome
    single_skills -.->|"provides individual skills"| awesome
```

**Registry's Unique Role:**

| Role | Description | Evidence |
|------|-------------|----------|
| **Aggregator** | Collects skills from multiple organizations | Links to 6+ different GitHub orgs in [README.md:18-91]() |
| **Curator** | Organizes skills into functional categories | 10 categories defined in [README.md:3-13]() |
| **Discovery Layer** | Provides single entry point for skill search | Table of Contents enables quick navigation |
| **Quality Filter** | Implicitly validates skills through inclusion | ~40 skills selected from larger ecosystem |

**Key Architectural Characteristic:**
Unlike package registries (npm, PyPI) that **distribute** code, this registry only **references** code. The actual skill implementations remain at their source repositories.

**Sources:** [README.md:1-106]()

---

## Self-Extending Meta-System

The registry includes a self-referential capability: it catalogs meta-tools that facilitate creating more skills to add back to the registry.

### Meta-Tool Feedback Loop

```mermaid
graph LR
    subgraph current["Current Registry State"]
        readme_now["README.md<br/>~40 skills documented"]
        meta_tools["Meta-tools section<br/>(Lines 87-91)"]
    end
    
    subgraph meta_skills["Meta-Skills"]
        skill_creator["skill-creator<br/>Template/helper<br/>github.com/anthropics/skills"]
        template_skill["template-skill<br/>Minimal skeleton<br/>github.com/anthropics/skills"]
    end
    
    subgraph creation["Skill Creation Process"]
        developer["Developer"]
        new_skill_impl["New skill implementation"]
        pr_to_registry["PR to add entry to README.md"]
    end
    
    subgraph future["Future Registry State"]
        readme_future["README.md<br/>40+ skills documented"]
    end
    
    readme_now --> meta_tools
    meta_tools --> skill_creator
    meta_tools --> template_skill
    
    skill_creator --> developer
    template_skill --> developer
    developer --> new_skill_impl
    new_skill_impl --> pr_to_registry
    pr_to_registry --> readme_future
    
    readme_future -.->|"improves"| skill_creator
    readme_future -.->|"improves"| template_skill
```

**Meta-Tools Referenced in Registry:**
- `skill-creator` ([README.md:90]()) - Template/helper for building new Claude skills
- `template-skill` ([README.md:91]()) - Minimal skeleton for new skill project structure

These tools enable the ecosystem to **self-extend**: developers use meta-tools documented in the registry to create new skills, which are then added back to the registry via the contribution process ([README.md:93-101]()).

**Sources:** [README.md:87-91](), [README.md:93-101]()

---

## Summary: Registry Characteristics

| Characteristic | Implementation | Location |
|----------------|----------------|----------|
| **File Count** | 1 (README.md only) | Root directory |
| **Lines of Code** | 0 (documentation only) | N/A |
| **Lines of Documentation** | 106 | [README.md:1-106]() |
| **Total Skills Cataloged** | ~40 | [README.md:18-91]() |
| **Categories** | 10 functional domains | [README.md:3-13]() |
| **External Organizations** | 6+ different GitHub orgs | Throughout skill entries |
| **Contribution Method** | Fork/PR workflow | [README.md:93-99]() |
| **Update Frequency** | Community-driven | Via pull requests |

The Awesome Claude Skills registry functions as a **lightweight discovery layer** in a distributed ecosystem. Its single-file architecture minimizes maintenance overhead while providing structured access to skills hosted across multiple external repositories.

**Sources:** [README.md:1-106]()

---

# Page: Architecture and Design

# Architecture and Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document explains the architectural design of the Awesome Claude Skills registry, focusing on its documentation-only structure, the hub-and-spoke linking model, the categorization system, and the relationship between the central registry file and distributed external skill repositories. 

For guidance on navigating and using the registry as an end user, see [How to Use This Registry](#1.2). For details on contributing new skills or improvements, see [Contributing to the Registry](#5).

**Sources:** [README.md:1-106]()

---

## Single-File Registry Architecture

The entire registry is implemented as a single Markdown file (`README.md`) with no executable code, scripts, or configuration files. This architectural decision creates a minimal-maintenance, human-readable directory that serves purely as a discovery and navigation layer.

### File Structure

```mermaid
graph TB
    readme["README.md<br/>(106 lines)"]
    
    subgraph "Document Structure"
        header["Title + TOC<br/>Lines 1-14"]
        cat1["Document Skills<br/>Lines 17-22"]
        cat2["Development & Code<br/>Lines 25-33"]
        cat3["Data & Analysis<br/>Lines 36-39"]
        cat4["Scientific Tools<br/>Lines 42-47"]
        cat5["Writing & Research<br/>Lines 50-56"]
        cat6["Learning & Knowledge<br/>Lines 58-61"]
        cat7["Media & Content<br/>Lines 64-69"]
        cat8["Collaboration<br/>Lines 72-77"]
        cat9["Security & Testing<br/>Lines 79-84"]
        cat10["Utility & Automation<br/>Lines 87-92"]
        footer["Contribution + Contact<br/>Lines 93-106"]
    end
    
    readme --> header
    readme --> cat1
    readme --> cat2
    readme --> cat3
    readme --> cat4
    readme --> cat5
    readme --> cat6
    readme --> cat7
    readme --> cat8
    readme --> cat9
    readme --> cat10
    readme --> footer
```

**Sources:** [README.md:1-106]()

### Registry Components

The registry contains exactly three types of information, with no code or configuration:

| Component | Line Range | Purpose |
|-----------|------------|---------|
| Table of Contents | 3-13 | Jump links to category sections using Markdown anchors |
| Category Sections | 17-92 | 10 grouped skill listings with descriptions |
| Metadata | 93-106 | Contribution workflow and contact information |

Each skill entry follows a consistent pattern:
```
- [skill-name](external-github-url) - Brief capability description.
```

**Sources:** [README.md:18-91]()

---

## Hub-and-Spoke Linking Model

The registry implements a pure directory pattern where the central README acts as a hub linking to external repositories (spokes). No skill implementations exist within this repository.

### Link Distribution Architecture

```mermaid
graph LR
    subgraph "Central Hub"
        toc["Table of Contents<br/>Lines 3-13"]
        categories["10 Category Sections<br/>Lines 17-92"]
    end
    
    subgraph "External Repositories"
        anthropic["github.com/anthropics/skills<br/>Official baseline"]
        obra["github.com/obra/superpowers<br/>Development tools"]
        composio["github.com/ComposioHQ/...<br/>Automation utilities"]
        kdense["github.com/K-Dense-AI/...<br/>Scientific domain"]
        individual["Various individual repos<br/>Specialized skills"]
    end
    
    toc -.->|"anchor links"| categories
    categories -.->|"18 external links"| anthropic
    categories -.->|"9 external links"| obra
    categories -.->|"5 external links"| composio
    categories -.->|"4 external links"| kdense
    categories -.->|"4 external links"| individual
```

**Sources:** [README.md:18-91]()

### Repository Tier Distribution

The registry links to a multi-tier ecosystem of external repositories:

| Repository Source | Skill Count | Examples | Line References |
|------------------|-------------|----------|-----------------|
| anthropics/skills | 8 | docx, pdf, pptx, xlsx, artifacts-builder, internal-comms, skill-creator, template-skill | 18-21, 26, 53, 82, 90-91 |
| obra/superpowers | 6 | test-driven-development, using-git-worktrees, finishing-a-development-branch, root-cause-tracing, brainstorming, defense-in-depth, systematic-debugging | 27-29, 37, 54, 81, 84 |
| ComposioHQ/awesome-claude-skills | 5 | content-research-writer, video-downloader, image-enhancer, file-organizer, invoice-organizer, meeting-insights-analyzer | 52, 66-67, 76, 88-89 |
| K-Dense-AI/claude-scientific-skills | 4 | scientific-databases, scientific-integrations, scientific-packages, scientific-thinking | 43-46 |
| Individual Contributors | 7 | pypict-claude-skill, aws-skills, move-code-quality-skill, csv-data-summarizer, article-extractor, tapestry, ship-learn-next, youtube-transcript, claude-epub-skill, ffuf_claude_skill, git-pushing, review-implementing, test-fixing, family-history-research | Various lines |

**Sources:** [README.md:18-91]()

---

## Category Hierarchy System

Skills are organized into 10 functional categories with uneven distribution, reflecting the current ecosystem's emphasis on development workflows.

### Category Size Distribution

```mermaid
graph TB
    subgraph "High-Volume Categories"
        dev["Development & Code Tools<br/>7 skills<br/>Lines 25-33"]
        write["Writing & Research<br/>5 skills<br/>Lines 50-56"]
        doc["Document Skills<br/>4 skills<br/>Lines 17-22"]
        sci["Scientific Tools<br/>4 skills<br/>Lines 42-47"]
        media["Media & Content<br/>4 skills<br/>Lines 64-69"]
        collab["Collaboration<br/>4 skills<br/>Lines 72-77"]
        security["Security & Testing<br/>4 skills<br/>Lines 79-84"]
        util["Utility & Automation<br/>4 skills<br/>Lines 87-92"]
    end
    
    subgraph "Low-Volume Categories"
        data["Data & Analysis<br/>2 skills<br/>Lines 36-39"]
        learn["Learning & Knowledge<br/>2 skills<br/>Lines 58-61"]
    end
```

**Sources:** [README.md:17-92]()

### Category Structure in README.md

Each category section follows an identical Markdown structure:

| Element | Syntax | Line Example |
|---------|--------|--------------|
| Category Header | `## 🔬 [Category Name]` | Lines 17, 25, 36, 42, 50, 58, 64, 72, 79, 87 |
| Skill Entry | `- [skill-name](url) - Description.` | Lines 18-21, 26-32, etc. |
| Section Separator | Empty lines | Lines 22-24, 33-35, etc. |

The Table of Contents uses Markdown anchor links that match category headers:

```
Lines 3-13: Table of Contents
Line 4: - [Document Skills](#-document-skills)
Line 17: ## 📄 Document Skills

Line 5: - [Development & Code Tools](#-development--code-tools)
Line 25: ## 🛠 Development & Code Tools
```

**Sources:** [README.md:3-13](), [README.md:17-92]()

---

## External Repository Network

The registry maintains zero code dependencies but creates semantic dependencies through hyperlinks. Each external repository operates independently with its own:
- Implementation code
- Installation instructions
- Usage examples
- Maintenance schedule

### Link Pattern Analysis

```mermaid
graph TB
    subgraph "Registry Entry Format"
        entry_format["skill-name + github-url + description"]
    end
    
    subgraph "URL Patterns"
        anthro_pattern["anthropics/skills/tree/main/<skill-dir>"]
        obra_pattern["obra/superpowers/tree/main/skills/<skill-name>"]
        composio_pattern["ComposioHQ/.../tree/master/<skill-name>"]
        kdense_pattern["K-Dense-AI/.../tree/main/<skill-name>"]
        individual_pattern["<user>/<repo>/tree/<branch>/<path>"]
    end
    
    entry_format --> anthro_pattern
    entry_format --> obra_pattern
    entry_format --> composio_pattern
    entry_format --> kdense_pattern
    entry_format --> individual_pattern
    
    anthro_pattern -.->|"Example: line 18"| docx["docx skill"]
    obra_pattern -.->|"Example: line 27"| tdd["test-driven-development"]
    composio_pattern -.->|"Example: line 52"| research["content-research-writer"]
    kdense_pattern -.->|"Example: line 43"| scidb["scientific-databases"]
```

**Sources:** [README.md:18-91]()

### Repository Hosting Patterns

All skills are hosted on GitHub, using standard Git repository conventions:

| URL Component | Purpose | Variability |
|---------------|---------|-------------|
| Organization/User | Repository owner | High (10+ different owners) |
| Repository Name | Project container | Medium (sometimes generic like "skills", sometimes specific) |
| Branch | Version reference | Low (mostly "main" or "master") |
| Path | Skill subdirectory | High (varies by repository structure) |

**Sources:** [README.md:18-91]()

---

## The Self-Extending Meta-Architecture

The registry exhibits a self-referential property where it documents tools for creating additional skills that can be added back to itself.

### Meta-Tool Bootstrap Cycle

```mermaid
graph LR
    subgraph "Current Registry State"
        current["README.md<br/>Current Entries<br/>Lines 1-106"]
    end
    
    subgraph "Meta-Tool Skills"
        skill_creator["skill-creator<br/>Line 90<br/>anthropics/skills"]
        template_skill["template-skill<br/>Line 91<br/>anthropics/skills"]
    end
    
    subgraph "Skill Development Process"
        developer["Developer"]
        new_impl["New Skill<br/>Implementation"]
        external_repo["External Repo"]
    end
    
    subgraph "Registry Update"
        pr["Pull Request<br/>Lines 93-99"]
        updated["README.md<br/>Updated with<br/>New Entry"]
    end
    
    current --> skill_creator
    current --> template_skill
    
    skill_creator -.->|"provides guidance"| developer
    template_skill -.->|"provides structure"| developer
    
    developer --> new_impl
    new_impl --> external_repo
    external_repo -.->|"skill URL"| pr
    pr --> updated
    
    updated -.->|"evolves into"| current
```

**Sources:** [README.md:90-91](), [README.md:93-99]()

### Meta-Tool Entries in Registry

The two meta-tools are categorized under "Utility & Automation" and point to official Anthropic repositories:

```
Line 90: - [skill-creator](https://github.com/anthropics/skills/tree/main/skill-creator)
         Template / helper to build new Claude skills.

Line 91: - [template-skill](https://github.com/anthropics/skills/tree/main/template-skill)
         Minimal skeleton for a new skill project structure.
```

These entries create a bootstrap loop: the registry documents tools that facilitate its own expansion by lowering the barrier to creating new skills.

**Sources:** [README.md:90-91]()

---

## Contribution Mechanism

The registry uses standard GitHub collaboration patterns with no custom tooling or automation.

### Contribution Workflow

```mermaid
graph TB
    subgraph "Contributor Actions"
        fork["Fork Repository<br/>Line 97"]
        edit["Edit README.md<br/>Lines 18-91"]
        pr["Submit Pull Request<br/>Line 99"]
    end
    
    subgraph "Alternative Path"
        issue["Open Issue<br/>Line 101"]
    end
    
    subgraph "Registry Changes"
        add_skill["Add New Skill Entry<br/>One Line Addition"]
        update_desc["Update Description<br/>Modify Existing Line"]
        add_category["Add New Category<br/>Multi-line Addition"]
    end
    
    fork --> edit
    edit --> add_skill
    edit --> update_desc
    edit --> add_category
    add_skill --> pr
    update_desc --> pr
    add_category --> pr
    
    issue -.->|"alternative to PR"| pr
```

**Sources:** [README.md:93-101]()

### Contribution Instructions Format

The contribution section is minimal (lines 93-99), providing only:
1. Fork repository instruction (line 97)
2. Make changes instruction (line 98)
3. Submit PR instruction (line 99)
4. Issue reporting alternative (line 101)

No contribution guidelines document exists. No templates for skill entries are provided. No validation scripts enforce formatting. The simplicity reflects the documentation-only architecture.

**Sources:** [README.md:93-101]()

---

## Architectural Trade-offs

The single-file, documentation-only design creates specific trade-offs:

| Advantage | Disadvantage |
|-----------|--------------|
| Zero maintenance overhead (no dependencies, no builds) | No automated link validation |
| Human-readable without tooling | No programmatic API |
| Easy to fork and modify | No versioning of external skills |
| Minimal barrier to contribution | No standardized skill metadata |
| Works in any text editor | Scalability limited to ~100 entries before overwhelming users |
| Git history tracks all changes | No search beyond browser Ctrl+F |

The architecture optimizes for simplicity and accessibility over feature richness.

**Sources:** [README.md:1-106]()

---

# Page: How to Use This Registry

# How to Use This Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides technical guidance for navigating and utilizing the Awesome Claude Skills registry located in [README.md:1-106](). The registry functions as a centralized directory that links to external skill implementations hosted across multiple GitHub organizations. This page covers the discovery-to-integration workflow: locating relevant skills via categorical navigation, evaluating skill descriptions and metadata, following hyperlinks to external repositories, and integrating skill code with Claude AI. 

For information about the registry's architectural design and why it operates as a documentation-only hub, see [Architecture and Design](#1.1). For details on contributing new skills or improvements, see [Contributing to the Registry](#5).

Sources: [README.md:1-106]()

---

## Navigation Structure

### Table of Contents Entry Point

The registry implements a flat, single-file navigation structure anchored by a table of contents at [README.md:3-13](). The TOC consists of 10 category anchor links that enable direct section jumps within the README file.

**TOC Link Structure:**
```markdown
- [Category Name](#-category-anchor)
```

| Line Range | Category | Anchor Format |
|------------|----------|---------------|
| 4 | Document Skills | `#-document-skills` |
| 5 | Development & Code Tools | `#-development--code-tools` |
| 6 | Data & Analysis | `#-data--analysis` |
| 7 | Scientific & Research Tools | `#-scientific--research-tools` |
| 8 | Writing & Research | `#-writing--research` |
| 9 | Learning & Knowledge | `#-learning--knowledge` |
| 10 | Media & Content | `#-media--content` |
| 11 | Collaboration & Project Management | `#-collaboration--project-management` |
| 12 | Security & Web Testing | `#-security--web-testing` |
| 13 | Utility & Automation | `#-utility--automation` |

**Navigation Workflow:**

```mermaid
graph TB
    user["User Opens README.md"]
    toc["Table of Contents<br/>(Lines 3-13)"]
    scan["Scan 10 Category Names"]
    select["Click Category Anchor Link"]
    jump["Jump to Category Section<br/>(e.g., Line 17 for Documents)"]
    view["View Skill List<br/>(Bulleted entries with links)"]
    
    user --> toc
    toc --> scan
    scan --> select
    select --> jump
    jump --> view
    
    scan -.->|"Alternative"| search["Browser Ctrl+F Search"]
    search --> view
```

Sources: [README.md:3-13]()

---

## Skill Entry Format

### Anatomy of a Skill Entry

Each skill entry in the registry follows a standardized three-component format at [README.md:18-91]():

```markdown
- [skill-name](external-repository-url) - Description of functionality.
```

**Component Breakdown:**

| Component | Example | Purpose |
|-----------|---------|---------|
| **Markdown List Item** | `- ` | Category membership indicator |
| **Skill Name** | `[docx]` | Human-readable identifier (becomes hyperlink text) |
| **External URL** | `(https://github.com/anthropics/skills/tree/main/document-skills/docx)` | Direct link to implementation repository |
| **Description** | `- Create, edit, analyze Word docs with tracked changes, comments, formatting.` | Brief capability summary |

### URL Pattern Analysis

```mermaid
graph LR
    entry["Skill Entry in README.md"]
    link["External URL Component"]
    
    subgraph "URL Structure"
        protocol["https://github.com/"]
        org["Organization<br/>(anthropics, obra, ComposioHQ, etc.)"]
        repo["Repository Name<br/>(skills, superpowers, awesome-claude-skills)"]
        path["Path to Skill<br/>(tree/main/skill-folder)"]
    end
    
    entry --> link
    link --> protocol
    protocol --> org
    org --> repo
    repo --> path
    
    path --> impl["Skill Implementation<br/>(README.md + code files)"]
```

**External Repository Patterns:**

| Organization | Repository Pattern | Example |
|--------------|-------------------|---------|
| `anthropics` | `/skills/tree/main/{skill-name}` | [Line 18]() - docx skill |
| `obra` | `/superpowers/tree/main/skills/{skill-name}` | [Line 27]() - test-driven-development |
| `ComposioHQ` | `/awesome-claude-skills/tree/master/{skill-name}` | [Line 52]() - content-research-writer |
| Individual Contributors | `/{repo-name}` (skill-specific repo) | [Line 30]() - pypict-claude-skill |

Sources: [README.md:18-91]()

---

## Discovery Workflow

### Method 1: Category-Based Discovery

```mermaid
graph TB
    start["User Has Task:<br/>'I need to process Excel files'"]
    
    hypothesis["Hypothesis:<br/>This belongs in<br/>Document Skills category"]
    
    navigate["Navigate via TOC<br/>Click 'Document Skills'<br/>Jump to Line 17"]
    
    scan["Scan Skill List:<br/>- docx (Line 18)<br/>- pdf (Line 19)<br/>- pptx (Line 20)<br/>- xlsx (Line 21)"]
    
    match["Match Found:<br/>xlsx entry"]
    
    read_desc["Read Description:<br/>'Spreadsheet manipulation:<br/>formulas, charts,<br/>data transformations'"]
    
    decision{{"Matches<br/>Requirements?"}}
    
    click_link["Click External Link:<br/>github.com/anthropics/skills<br/>/tree/main/document-skills/xlsx"]
    
    start --> hypothesis
    hypothesis --> navigate
    navigate --> scan
    scan --> match
    match --> read_desc
    read_desc --> decision
    decision -->|"Yes"| click_link
    decision -->|"No"| scan
```

### Method 2: Text Search Discovery

For users with specific keywords (e.g., "fuzzing", "transcript", "invoice"):

1. Open [README.md:1-106]()
2. Use browser search (`Ctrl+F` or `Cmd+F`)
3. Enter keyword
4. Navigate through matches using search interface
5. Evaluate matching skill descriptions
6. Follow external link if match is found

**Search Hit Distribution:**

| Keyword | Expected Section | Line Range |
|---------|-----------------|------------|
| "test" | Development & Code Tools | 25-32 |
| "security" | Security & Web Testing | 79-84 |
| "transcript" | Media & Content | 64-68 |
| "pdf" | Document Skills | 17-21 |

Sources: [README.md:3-106]()

---

## Evaluation Process

### Reading Skill Descriptions

Skill descriptions at [README.md:18-91]() follow a terse, capability-focused format designed for rapid evaluation:

**Description Pattern Analysis:**

```markdown
[skill-name](url) - {Action verbs} {objects/formats} {optional: technical details}.
```

**Example Decomposition:**

| Skill | Action Verbs | Objects/Formats | Technical Details |
|-------|-------------|-----------------|-------------------|
| docx (Line 18) | Create, edit, analyze | Word docs | tracked changes, comments, formatting |
| xlsx (Line 21) | manipulation | Spreadsheets | formulas, charts, data transformations |
| test-driven-development (Line 27) | Use | feature or bugfix | before writing implementation code |
| pypict-claude-skill (Line 30) | Design, generating | test cases | pairwise coverage |

### Multi-Skill Comparison

When multiple skills appear relevant, create a comparison matrix:

```mermaid
graph TB
    scenario["Scenario:<br/>Need to process<br/>research documents"]
    
    subgraph "Candidate Skills"
        pdf["pdf skill<br/>(Line 19)"]
        article["article-extractor<br/>(Line 51)"]
        epub["claude-epub-skill<br/>(Line 68)"]
    end
    
    subgraph "Evaluation Criteria"
        format{{"What format<br/>is the source?"}}
        extraction{{"Need metadata<br/>extraction?"}}
        scope{{"Single doc or<br/>web scraping?"}}
    end
    
    scenario --> pdf
    scenario --> article
    scenario --> epub
    
    pdf --> format
    article --> format
    epub --> format
    
    format --> extraction
    extraction --> scope
```

Sources: [README.md:18-91]()

---

## External Link Resolution

### Following Links to Implementation Repositories

When a skill entry is selected, clicking the hyperlink at [README.md:18-91]() performs an HTTP redirect to the external repository:

**Link Resolution Flow:**

```mermaid
graph LR
    click["User Clicks<br/>[docx] Link<br/>(Line 18)"]
    
    browser["Browser Resolves:<br/>https://github.com/<br/>anthropics/skills/<br/>tree/main/document-skills/docx"]
    
    github["GitHub Renders:<br/>Folder View"]
    
    subgraph "External Repository Structure"
        folder_readme["README.md<br/>(Skill documentation)"]
        code_files["*.py, *.js, etc.<br/>(Implementation files)"]
        examples["examples/<br/>(Usage samples)"]
        tests["tests/<br/>(Test suites)"]
    end
    
    click --> browser
    browser --> github
    github --> folder_readme
    github --> code_files
    github --> examples
    github --> tests
```

### Repository Organization Patterns

External skill repositories follow one of three organizational patterns:

| Pattern | Structure | Example |
|---------|-----------|---------|
| **Monorepo Collection** | Multiple skills in subdirectories | `anthropics/skills` contains `/document-skills/docx/`, `/webapp-testing/`, etc. |
| **Community Hub** | Categorical organization with skills under `/skills/` | `obra/superpowers/skills/test-driven-development/` |
| **Standalone Repository** | Entire repo dedicated to single skill | `jthack/ffuf_claude_skill` |

Sources: [README.md:18-91]()

---

## Integration with Claude

### Reading Skill Documentation

Once at the external repository, locate the skill's README.md file (typically in the skill's subdirectory or repository root). Skill documentation follows the pattern:

1. **Purpose Statement** - What the skill does
2. **Prerequisites** - Required tools, API keys, dependencies
3. **Installation Instructions** - Clone commands, package installation
4. **Usage Examples** - Prompt templates, command invocations
5. **Configuration** - Environment variables, config files
6. **Troubleshooting** - Common issues and solutions

### Claude Integration Methods

Skills integrate with Claude through three primary mechanisms:

```mermaid
graph TB
    skill["Skill Implementation<br/>(External Repository)"]
    
    subgraph "Integration Methods"
        prompt["Method 1:<br/>Prompt Templates<br/>(Markdown files)"]
        mcp["Method 2:<br/>MCP Servers<br/>(Python/Node.js servers)"]
        tools["Method 3:<br/>Custom Tools<br/>(Executable scripts)"]
    end
    
    subgraph "Claude Interfaces"
        web["claude.ai<br/>(Web Interface)"]
        api["Claude API<br/>(SDK Integration)"]
        desktop["Claude Desktop<br/>(MCP Native Support)"]
    end
    
    skill --> prompt
    skill --> mcp
    skill --> tools
    
    prompt --> web
    prompt --> api
    
    mcp --> desktop
    mcp --> api
    
    tools --> api
    tools --> desktop
```

**Integration Pattern Examples:**

| Skill Type | Integration Method | Typical Setup |
|------------|-------------------|---------------|
| Document Skills (Lines 18-21) | MCP Server | Install Python package, configure MCP |
| Test-Driven-Development (Line 27) | Prompt Template | Copy markdown to Claude prompt |
| AWS Skills (Line 31) | MCP Server + CDK | Install CDK, configure AWS credentials |
| Brainstorming (Line 54) | Prompt Template | Copy structured questioning framework |

### Acquisition Checklist

**Pre-Integration Verification:**

- [ ] Confirm external repository is accessible (not private/deleted)
- [ ] Read skill README.md for prerequisites
- [ ] Verify compatible with Claude model version (3.5 Sonnet, Opus, etc.)
- [ ] Check for API key requirements (e.g., AWS skills need AWS credentials)
- [ ] Review example usage in skill documentation
- [ ] Clone or download skill code if needed

**Integration Steps:**

1. **For Prompt Templates:**
   - Copy markdown content from skill repository
   - Paste into Claude conversation
   - Follow template structure for prompts

2. **For MCP Servers:**
   - Install server dependencies (`npm install` or `pip install`)
   - Configure Claude Desktop's `claude_desktop_config.json`
   - Restart Claude Desktop application
   - Verify skill appears in Claude's tool list

3. **For Custom Tools:**
   - Install tool dependencies
   - Configure environment variables
   - Test tool independently before Claude integration
   - Provide tool documentation to Claude in prompts

Sources: [README.md:18-91]()

---

## Feedback and Contribution Path

### Issue Reporting Workflow

If a skill link is broken, description is inaccurate, or categorization is incorrect:

```mermaid
graph TB
    problem["Identify Problem:<br/>- Broken link<br/>- Inaccurate description<br/>- Wrong category"]
    
    navigate_repo["Navigate to:<br/>github.com/BehiSecc/<br/>awesome-claude-skills"]
    
    issues_tab["Click 'Issues' Tab"]
    
    new_issue["Click 'New Issue'"]
    
    template["Provide Details:<br/>- Skill name (line number)<br/>- Problem description<br/>- Suggested fix"]
    
    submit["Submit Issue"]
    
    maintainer["Maintainer Reviews<br/>and Updates README.md"]
    
    problem --> navigate_repo
    navigate_repo --> issues_tab
    issues_tab --> new_issue
    new_issue --> template
    template --> submit
    submit --> maintainer
```

**Issue Template Example:**

```markdown
**Skill Entry:** [skill-name] at line X
**Problem:** [Broken link / Inaccurate description / Wrong category]
**Details:** [Specific issue description]
**Suggested Fix:** [Proposed correction]
```

### Adding New Skills

For contributing new skill entries to the registry, see [Contribution Guidelines](#5.2) for the complete fork/PR workflow. The high-level process:

1. Fork `BehiSecc/awesome-claude-skills`
2. Locate appropriate category in [README.md:17-91]()
3. Add new entry following format: `- [skill-name](url) - Description.`
4. Ensure URL points to valid external repository
5. Submit Pull Request with justification

Sources: [README.md:93-101]()

---

## Usage Patterns and Best Practices

### Efficient Discovery Strategies

**Strategy 1: Category-First Navigation**
- Use when you know the general domain (e.g., "I need something for documents")
- Navigate via TOC links at [README.md:3-13]()
- Scan 2-7 skills per category

**Strategy 2: Keyword Search**
- Use when you have specific technical terms (e.g., "pytest", "fuzzing", "Excel")
- Browser find function (`Ctrl+F`)
- Faster for precise matches

**Strategy 3: Cross-Category Exploration**
- Some tasks span multiple categories
- Example: Automated testing workflow might use:
  - Development & Code Tools → test-driven-development (Line 27)
  - Security & Web Testing → webapp-testing (Line 82)
  - Collaboration & Project Management → test-fixing (Line 75)

### Common Navigation Pitfalls

| Pitfall | Cause | Solution |
|---------|-------|----------|
| Overlooking relevant skills | Only checking one category | Review related categories (e.g., check both "Data & Analysis" and "Scientific & Research Tools" for data work) |
| Broken external links | External repository moved/deleted | Report issue at [README.md:95-101]() |
| Mismatched skill expectations | Description doesn't match implementation | Check external repository README before integration |
| Duplicate functionality | Multiple skills solve same problem | Compare descriptions and check external repos for differentiation |

### Multi-Skill Workflows

Many workflows require combining skills from different categories. Example workflow mapping:

```mermaid
graph TB
    subgraph "Content Research Workflow"
        extract["article-extractor<br/>(Line 51)<br/>Extract web content"]
        youtube["youtube-transcript<br/>(Line 65)<br/>Get video transcripts"]
        research["content-research-writer<br/>(Line 52)<br/>Write with citations"]
        tapestry["tapestry<br/>(Line 59)<br/>Build knowledge network"]
    end
    
    subgraph "Categories Involved"
        writing["Writing & Research<br/>(Lines 50-55)"]
        media["Media & Content<br/>(Lines 64-68)"]
        learning["Learning & Knowledge<br/>(Lines 58-60)"]
    end
    
    extract --> research
    youtube --> research
    research --> tapestry
    
    extract -.-> writing
    youtube -.-> media
    tapestry -.-> learning
```

**Cross-Category Workflow Table:**

| Workflow Type | Primary Category | Supporting Categories | Skill Combination |
|---------------|------------------|----------------------|-------------------|
| Development Lifecycle | Development & Code Tools (25-32) | Security & Web Testing (79-84), Collaboration (72-76) | TDD → AWS → webapp-testing → review-implementing |
| Scientific Research | Scientific & Research Tools (42-46) | Document Skills (17-21), Data & Analysis (36-38) | scientific-databases → scientific-packages → xlsx |
| Content Production | Writing & Research (50-55) | Media & Content (64-68), Learning & Knowledge (58-60) | article-extractor → content-research-writer → tapestry |

Sources: [README.md:3-106]()

---

## Summary: Discovery to Integration Pipeline

The complete user journey through the registry follows a six-stage pipeline:

```mermaid
graph LR
    discovery["1. Discovery<br/>Browse TOC or<br/>Search keywords<br/>(Lines 3-13)"]
    
    evaluation["2. Evaluation<br/>Read descriptions<br/>Compare options<br/>(Lines 18-91)"]
    
    selection["3. Selection<br/>Choose skill<br/>Click external link"]
    
    acquisition["4. Acquisition<br/>Navigate to repo<br/>Read documentation<br/>Clone/download"]
    
    integration["5. Integration<br/>Install dependencies<br/>Configure Claude<br/>Test functionality"]
    
    feedback["6. Feedback<br/>Report issues or<br/>Contribute improvements<br/>(Lines 93-101)"]
    
    discovery --> evaluation
    evaluation --> selection
    selection --> acquisition
    acquisition --> integration
    integration --> feedback
    feedback -.->|"Improves registry"| discovery
```

**Key Takeaways:**

1. **Registry = Directory Only**: [README.md:1-106]() contains zero executable code; all implementations live externally
2. **Navigation Options**: TOC links for categorical browsing, or text search for keyword matching
3. **Standard Entry Format**: `[name](url) - description` at lines 18-91
4. **External Repositories**: Multi-tier ecosystem (Official, Community Hubs, Specialized, Individual)
5. **Integration Varies**: Skills use prompt templates, MCP servers, or custom tools depending on implementation
6. **Feedback Loop**: Issue reporting and PRs at lines 93-101 enable registry improvement

Sources: [README.md:1-106]()

---

# Page: Skill Categories

# Skill Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the 10 functional categories that organize the Claude Skills registry, analyzing their distribution patterns, coverage areas, and mapping to common use cases. Each category groups related skills that serve similar purposes or address similar problem domains.

For detailed information about individual skills within each category, see sections [2.1](#2.1) through [2.10](#2.10). For information about how skills from different categories integrate into complete workflows, see [Cross-Cutting Workflows](#4).

**Sources:** [README.md:3-13]()

---

## Category Overview

The registry organizes approximately 40 skills across 10 functional categories. The distribution is notably uneven, reflecting the ecosystem's current priorities and maturity levels.

| Category | Skill Count | Primary Focus | Maturity Level |
|----------|-------------|---------------|----------------|
| Development & Code Tools | 7 | Software development lifecycle | High |
| Writing & Research | 5 | Content creation and ideation | Medium |
| Document Skills | 4 | Document format manipulation | High |
| Scientific & Research Tools | 4 | Scientific computing and data access | Medium |
| Media & Content | 4 | Media processing and analysis | Medium |
| Collaboration & Project Management | 4 | Team workflows and coordination | Medium |
| Security & Web Testing | 4 | Application security and testing | Medium |
| Utility & Automation | 4 | System utilities and meta-tools | Medium |
| Data & Analysis | 2 | Data processing and diagnostics | Emerging |
| Learning & Knowledge | 2 | Knowledge management | Emerging |

**Sources:** [README.md:1-106]()

---

## Distribution Analysis

### Category Distribution by Skill Count

```mermaid
graph TB
    subgraph high["High Coverage (7 skills)"]
        dev["Development & Code Tools<br/>7 skills"]
    end
    
    subgraph medium["Medium Coverage (4-5 skills)"]
        writing["Writing & Research<br/>5 skills"]
        doc["Document Skills<br/>4 skills"]
        sci["Scientific & Research Tools<br/>4 skills"]
        media["Media & Content<br/>4 skills"]
        collab["Collaboration & Project Management<br/>4 skills"]
        security["Security & Web Testing<br/>4 skills"]
        util["Utility & Automation<br/>4 skills"]
    end
    
    subgraph emerging["Emerging Coverage (2 skills)"]
        data["Data & Analysis<br/>2 skills"]
        learn["Learning & Knowledge<br/>2 skills"]
    end
    
    dev --> writing
    writing --> doc
    doc --> sci
    sci --> media
    media --> collab
    collab --> security
    security --> util
    util --> data
    data --> learn
```

**Distribution Pattern:** Development & Code Tools dominates with 7 skills (17.5% of total), while Data & Analysis and Learning & Knowledge are emerging categories with only 2 skills each (5% each). The mid-tier categories (4-5 skills) represent stable, mature domains with balanced coverage.

**Sources:** [README.md:17-91]()

---

## Category Taxonomy and Structure

### Hierarchical Category Organization

```mermaid
graph TB
    registry["README.md<br/>Central Registry"]
    
    subgraph production["Production Categories"]
        doc_cat["Document Skills<br/>Line 17"]
        dev_cat["Development & Code Tools<br/>Line 25"]
        sci_cat["Scientific & Research Tools<br/>Line 42"]
        write_cat["Writing & Research<br/>Line 50"]
        media_cat["Media & Content<br/>Line 64"]
    end
    
    subgraph operations["Operations Categories"]
        collab_cat["Collaboration & Project Management<br/>Line 72"]
        security_cat["Security & Web Testing<br/>Line 79"]
        util_cat["Utility & Automation<br/>Line 87"]
    end
    
    subgraph analytical["Analytical Categories"]
        data_cat["Data & Analysis<br/>Line 36"]
        learn_cat["Learning & Knowledge<br/>Line 58"]
    end
    
    registry --> production
    registry --> operations
    registry --> analytical
    
    doc_cat --> doc_skills["docx, pdf, pptx, xlsx"]
    dev_cat --> dev_skills["artifacts-builder<br/>test-driven-development<br/>git-worktrees<br/>pypict-claude-skill<br/>aws-skills<br/>move-code-quality-skill<br/>finishing-a-development-branch"]
    sci_cat --> sci_skills["scientific-databases<br/>scientific-integrations<br/>scientific-packages<br/>scientific-thinking"]
    write_cat --> write_skills["article-extractor<br/>content-research-writer<br/>internal-comms<br/>brainstorming<br/>family-history-research"]
    media_cat --> media_skills["youtube-transcript<br/>video-downloader<br/>image-enhancer<br/>claude-epub-skill"]
    collab_cat --> collab_skills["git-pushing<br/>review-implementing<br/>test-fixing<br/>meeting-insights-analyzer"]
    security_cat --> security_skills["ffuf_claude_skill<br/>defense-in-depth<br/>webapp-testing<br/>systematic-debugging"]
    util_cat --> util_skills["file-organizer<br/>invoice-organizer<br/>skill-creator<br/>template-skill"]
    data_cat --> data_skills["root-cause-tracing<br/>csv-data-summarizer-claude-skill"]
    learn_cat --> learn_skills["tapestry<br/>ship-learn-next"]
```

**Structural Pattern:** Categories are organized into three meta-groups:
- **Production Categories** (5): Skills that generate outputs (documents, code, content, research)
- **Operations Categories** (3): Skills that manage processes (collaboration, security, utilities)
- **Analytical Categories** (2): Skills that process and understand information (data analysis, knowledge management)

**Sources:** [README.md:3-91]()

---

## Category-to-Repository Mapping

The skills within each category are distributed across multiple external repositories, creating a multi-tier organizational structure.

```mermaid
graph LR
    subgraph categories["README.md Categories"]
        doc_cat["Document Skills<br/>Line 17-21"]
        dev_cat["Development & Code Tools<br/>Line 25-32"]
        data_cat["Data & Analysis<br/>Line 36-38"]
        sci_cat["Scientific & Research Tools<br/>Line 42-46"]
    end
    
    subgraph repos["External Repositories"]
        anthropic["github.com/anthropics/skills"]
        obra["github.com/obra/superpowers"]
        composio["github.com/ComposioHQ/awesome-claude-skills"]
        kdense["github.com/K-Dense-AI/claude-scientific-skills"]
        individual["Individual contributor repos"]
    end
    
    doc_cat -->|"4 skills"| anthropic
    dev_cat -->|"2 skills"| anthropic
    dev_cat -->|"3 skills"| obra
    dev_cat -->|"2 skills"| individual
    data_cat -->|"1 skill"| obra
    data_cat -->|"1 skill"| individual
    sci_cat -->|"4 skills"| kdense
```

**Repository Distribution Pattern:**
- **Official Skills** (`anthropics/skills`): Primarily document skills and core development utilities
- **Community Hubs** (`obra/superpowers`, `ComposioHQ`): Extended development workflows and automation
- **Specialized Collections** (`K-Dense-AI`): Domain-specific expertise (scientific research)
- **Individual Contributors**: Niche tools and emerging capabilities

**Sources:** [README.md:18-91]()

---

## Category Use Case Mapping

### Primary Use Cases by Category

| Category | Primary Use Cases | Cross-Cutting Concerns |
|----------|------------------|------------------------|
| **Document Skills** | Report generation, data export, presentation creation, spreadsheet analysis | All workflows require document output |
| **Development & Code Tools** | Feature implementation, CI/CD, infrastructure as code, code quality | Testing and security validation |
| **Data & Analysis** | Error diagnosis, statistical analysis, data exploration | Debugging in all technical workflows |
| **Scientific & Research Tools** | Literature review, data acquisition, lab automation, computational analysis | Research methodology in content workflows |
| **Writing & Research** | Content creation, internal communications, idea generation, historical research | Documentation in all workflows |
| **Learning & Knowledge** | Knowledge graph construction, iterative learning, feedback loops | Knowledge management across domains |
| **Media & Content** | Video analysis, image processing, ebook analysis, transcript extraction | Content enhancement in writing workflows |
| **Collaboration & Project Management** | Code review, git operations, test resolution, meeting analysis | Team coordination in development |
| **Security & Web Testing** | Vulnerability scanning, application testing, systematic debugging | Security validation in development |
| **Utility & Automation** | File management, invoice processing, skill creation | System maintenance and ecosystem expansion |

**Sources:** [README.md:17-91]()

---

## Category Density Analysis

### Skills per Category (Detailed Breakdown)

```mermaid
graph TB
    subgraph analysis["Skill Density"]
        dev_density["Development & Code Tools<br/>7 skills (17.5%)<br/>Lines 25-32"]
        write_density["Writing & Research<br/>5 skills (12.5%)<br/>Lines 50-55"]
        tier2_density["6 Categories<br/>4 skills each (60%)<br/>Lines 17-91"]
        emerge_density["2 Categories<br/>2 skills each (10%)<br/>Lines 36-60"]
    end
    
    dev_density --> dev_detail["artifacts-builder<br/>test-driven-development<br/>using-git-worktrees<br/>finishing-a-development-branch<br/>pypict-claude-skill<br/>aws-skills<br/>move-code-quality-skill"]
    
    write_density --> write_detail["article-extractor<br/>content-research-writer<br/>internal-comms<br/>brainstorming<br/>family-history-research"]
    
    tier2_density --> tier2_detail["Document Skills (4)<br/>Scientific & Research Tools (4)<br/>Media & Content (4)<br/>Collaboration & Project Management (4)<br/>Security & Web Testing (4)<br/>Utility & Automation (4)"]
    
    emerge_density --> emerge_detail["Data & Analysis (2)<br/>Learning & Knowledge (2)"]
```

**Density Insights:**
- **High Density** (Development): Reflects ecosystem's software-centric origins
- **Medium Density** (6 categories with 4 skills): Represents mature, stable domains
- **Low Density** (2 categories with 2 skills): Emerging areas with growth potential

The uneven distribution suggests that Development & Code Tools is the most mature category, while Data & Analysis and Learning & Knowledge represent opportunities for ecosystem expansion.

**Sources:** [README.md:25-60]()

---

## Category Interdependencies

### Cross-Category Skill Dependencies

```mermaid
graph TB
    subgraph core["Core Categories"]
        dev["Development & Code Tools"]
        doc["Document Skills"]
    end
    
    subgraph specialized["Specialized Categories"]
        sci["Scientific & Research Tools"]
        write["Writing & Research"]
        media["Media & Content"]
    end
    
    subgraph support["Support Categories"]
        data["Data & Analysis"]
        security["Security & Web Testing"]
        collab["Collaboration & Project Management"]
        util["Utility & Automation"]
        learn["Learning & Knowledge"]
    end
    
    dev -->|"requires"| doc
    dev -->|"requires"| security
    dev -->|"requires"| data
    dev -->|"requires"| collab
    
    sci -->|"requires"| doc
    sci -->|"requires"| data
    
    write -->|"requires"| doc
    write -->|"requires"| media
    write -->|"requires"| learn
    
    util -->|"enables"| dev
    util -->|"enables"| sci
    util -->|"enables"| write
    
    learn -->|"enhances"| sci
    learn -->|"enhances"| write
```

**Dependency Pattern:** Core categories (Development, Document) are depended upon by specialized categories (Scientific, Writing, Media), while support categories (Data, Security, Collaboration, Utility, Learning) provide cross-cutting functionality.

**Sources:** [README.md:17-91]()

---

## Meta-Category: Utility & Automation

The Utility & Automation category deserves special attention as it contains meta-tools that enable ecosystem self-extension:

| Skill | Purpose | Impact on Ecosystem |
|-------|---------|-------------------|
| `skill-creator` | Template/helper for building new skills | Facilitates contribution workflow |
| `template-skill` | Minimal skeleton for skill projects | Standardizes skill structure |
| `file-organizer` | Intelligent file/folder organization | System maintenance automation |
| `invoice-organizer` | Invoice/receipt processing | Business automation |

The presence of `skill-creator` and `template-skill` in the registry creates a **self-referential feedback loop**: the registry documents tools for creating new skills that can be added back to the registry.

**Sources:** [README.md:87-91]()

---

## Category Coverage Gaps

### Identified Gaps and Opportunities

Based on the current distribution, the following areas show limited coverage:

1. **Data & Analysis** (2 skills): Limited to error tracing and CSV analysis
   - Gaps: Advanced analytics, data visualization, statistical modeling, time-series analysis
   
2. **Learning & Knowledge** (2 skills): Limited to document linking and feedback loops
   - Gaps: Concept extraction, semantic search, citation management, learning path generation

3. **Emerging Domains** (0 skills):
   - Machine Learning Operations (MLOps)
   - Database Administration
   - Network/Infrastructure Management
   - Design and UX Tools
   - Financial Analysis and Modeling

**Growth Opportunity:** The meta-tools in Utility & Automation (`skill-creator`, `template-skill`) provide the infrastructure for community members to address these gaps through contributions.

**Sources:** [README.md:36-60](), [README.md:87-91]()

---

## Summary

The 10 skill categories exhibit a **power-law distribution** where Development & Code Tools dominates with 7 skills, six categories maintain stable coverage with 4-5 skills each, and two emerging categories have minimal coverage with 2 skills. This distribution reflects the ecosystem's software development origins while indicating growth potential in data analysis and knowledge management domains.

Categories are not isolated silos but form an **interdependent network** where core categories (Development, Document) provide foundational capabilities, specialized categories (Scientific, Writing, Media) address specific domains, and support categories (Data, Security, Collaboration, Utility, Learning) offer cross-cutting functionality.

The inclusion of meta-tools (`skill-creator`, `template-skill`) in the Utility & Automation category enables **ecosystem self-extension**, allowing the community to address coverage gaps through standardized contribution workflows.

**Sources:** [README.md:1-106]()

---

# Page: Document Skills

# Document Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Document Skills** category, which comprises 4 skills that enable Claude to create, modify, and analyze structured document formats. These skills provide programmatic access to Microsoft Office file formats (DOCX, PPTX, XLSX) and PDF documents through external tool integrations.

All document skills are hosted in the official Anthropic skills repository and are referenced from [README.md:17-21](). For information about how these skills integrate into development, scientific, or content creation workflows, see [Cross-Cutting Workflows](#4). For details on the external repository structure, see [Official Anthropic Skills](#3.1).

**Sources:** [README.md:17-21]()

---

## Category Overview

The Document Skills category represents one of four core categories with exactly 4 skills each in the registry. These skills form a complete suite for handling the most common document formats in business and academic environments.

### Document Skills in the Registry

```mermaid
graph TB
    registry["README.md"]
    
    subgraph doc_category["Document Skills Category"]
        docx_entry["docx<br/>Lines 18"]
        pdf_entry["pdf<br/>Lines 19"]
        pptx_entry["pptx<br/>Lines 20"]
        xlsx_entry["xlsx<br/>Lines 21"]
    end
    
    subgraph external["anthropics/skills Repository"]
        docx_impl["document-skills/docx/"]
        pdf_impl["document-skills/pdf/"]
        pptx_impl["document-skills/pptx/"]
        xlsx_impl["document-skills/xlsx/"]
    end
    
    registry --> doc_category
    
    docx_entry -.->|"external link"| docx_impl
    pdf_entry -.->|"external link"| pdf_impl
    pptx_entry -.->|"external link"| pptx_impl
    xlsx_entry -.->|"external link"| xlsx_impl
```

**Registry Entry Structure**

Each skill entry in [README.md:17-21]() follows a consistent format:

| Component | Purpose | Example |
|-----------|---------|---------|
| Skill Name | Identifier linking to implementation | `docx` |
| External Link | GitHub path to implementation | `github.com/anthropics/skills/tree/main/document-skills/docx` |
| Description | Capabilities summary | "Create, edit, analyze Word docs with tracked changes, comments, formatting" |

**Sources:** [README.md:17-21]()

---

## Skill Implementations

### docx - Word Document Processing

The `docx` skill provides comprehensive Microsoft Word document manipulation capabilities. This is the most feature-rich of the document skills, supporting both content modification and document structure analysis.

**Capabilities:**
- **Creation:** Generate new Word documents from scratch
- **Editing:** Modify existing document content and structure
- **Analysis:** Extract and analyze document components
- **Tracked Changes:** Read and write revision tracking information
- **Comments:** Add, modify, and retrieve document comments
- **Formatting:** Apply and inspect character, paragraph, and section formatting

**Registry Entry:** [README.md:18]()

**Implementation Location:** `github.com/anthropics/skills/tree/main/document-skills/docx`

### pdf - PDF Document Operations

The `pdf` skill enables extraction and manipulation of PDF documents, focusing primarily on read operations with limited annotation capabilities.

**Capabilities:**
- **Text Extraction:** Pull text content from PDF pages
- **Table Extraction:** Parse tabular data structures
- **Metadata Retrieval:** Access document properties (author, creation date, etc.)
- **Merging:** Combine multiple PDF files
- **Annotation:** Add comments and markup to existing PDFs

**Registry Entry:** [README.md:19]()

**Implementation Location:** `github.com/anthropics/skills/tree/main/document-skills/pdf`

### pptx - PowerPoint Presentation Management

The `pptx` skill handles Microsoft PowerPoint presentation files, supporting both read and write operations for slides and layouts.

**Capabilities:**
- **Reading:** Parse existing presentations to extract content
- **Generation:** Create new presentations programmatically
- **Slide Adjustment:** Modify individual slides
- **Layout Management:** Work with master slides and templates
- **Template Application:** Use and modify presentation templates

**Registry Entry:** [README.md:20]()

**Implementation Location:** `github.com/anthropics/skills/tree/main/document-skills/pptx`

### xlsx - Excel Spreadsheet Manipulation

The `xlsx` skill provides tools for working with Microsoft Excel spreadsheets, including both data manipulation and computational features.

**Capabilities:**
- **Data Manipulation:** Read and write cell values
- **Formula Operations:** Create and evaluate spreadsheet formulas
- **Chart Generation:** Produce visualizations within spreadsheets
- **Data Transformations:** Reshape and process tabular data

**Registry Entry:** [README.md:21]()

**Implementation Location:** `github.com/anthropics/skills/tree/main/document-skills/xlsx`

**Sources:** [README.md:18-21]()

---

## Capability Matrix

### Format Support Comparison

```mermaid
graph LR
    subgraph formats["Document Formats"]
        docx["DOCX<br/>(Word)"]
        pdf["PDF"]
        pptx["PPTX<br/>(PowerPoint)"]
        xlsx["XLSX<br/>(Excel)"]
    end
    
    subgraph operations["Operations"]
        create["Create New"]
        read["Read/Extract"]
        modify["Modify Existing"]
        analyze["Analyze Structure"]
    end
    
    subgraph special["Format-Specific Features"]
        tracking["Tracked Changes"]
        comments["Comments"]
        tables["Table Extraction"]
        merging["File Merging"]
        slides["Slide Layouts"]
        templates["Templates"]
        formulas["Formulas"]
        charts["Charts"]
    end
    
    docx --> create
    docx --> read
    docx --> modify
    docx --> analyze
    docx --> tracking
    docx --> comments
    
    pdf --> read
    pdf --> tables
    pdf --> merging
    
    pptx --> create
    pptx --> read
    pptx --> modify
    pptx --> slides
    pptx --> templates
    
    xlsx --> create
    xlsx --> read
    xlsx --> modify
    xlsx --> formulas
    xlsx --> charts
```

| Skill | Create | Read | Modify | Analyze | Special Features |
|-------|--------|------|--------|---------|------------------|
| `docx` | ✓ | ✓ | ✓ | ✓ | Tracked changes, comments, formatting |
| `pdf` | ✗ | ✓ | Limited | ✓ | Merge, annotate, table extraction |
| `pptx` | ✓ | ✓ | ✓ | ✗ | Layouts, templates, slide manipulation |
| `xlsx` | ✓ | ✓ | ✓ | ✗ | Formulas, charts, transformations |

**Sources:** [README.md:18-21]()

---

## Cross-Workflow Integration

Document skills serve as **output generation tools** across multiple workflow domains. They are shared cross-cutting concerns used in development, scientific research, and content creation workflows.

### Workflow Usage Patterns

```mermaid
graph TB
    subgraph dev_workflow["Development Workflow"]
        dev_docs["Documentation<br/>Generation"]
        dev_reports["Status Reports"]
    end
    
    subgraph sci_workflow["Scientific Workflow"]
        sci_papers["Paper Writing"]
        sci_data["Data Reports"]
        sci_presentations["Conference Slides"]
    end
    
    subgraph content_workflow["Content Workflow"]
        content_articles["Article Creation"]
        content_internal["Internal Comms"]
    end
    
    subgraph doc_skills["Document Skills"]
        docx_skill["docx"]
        pdf_skill["pdf"]
        pptx_skill["pptx"]
        xlsx_skill["xlsx"]
    end
    
    dev_docs --> docx_skill
    dev_reports --> xlsx_skill
    
    sci_papers --> docx_skill
    sci_papers --> pdf_skill
    sci_data --> xlsx_skill
    sci_presentations --> pptx_skill
    
    content_articles --> docx_skill
    content_internal --> docx_skill
```

### Integration with Specific Skills

| Workflow Skill | Uses Document Skill | Purpose |
|---------------|---------------------|---------|
| `internal-comms` | `docx`, `pdf` | Generate status reports and leadership updates |
| `scientific-thinking` | `docx`, `pdf`, `pptx` | Create scientific papers and presentations |
| `content-research-writer` | `docx` | Output polished articles with citations |
| `test-driven-development` | `docx` | Document test specifications |
| `brainstorming` | `docx`, `pptx` | Create design documents and pitch decks |

**Sources:** [README.md:17-21](), [README.md:25-56]()

---

## Integration Architecture

### External Repository Relationship

```mermaid
graph TB
    subgraph registry_repo["BehiSecc/awesome-claude-skills"]
        readme["README.md"]
        doc_section["Document Skills Section<br/>Lines 17-21"]
    end
    
    subgraph anthropic_repo["anthropics/skills"]
        doc_dir["document-skills/"]
        
        subgraph implementations["Skill Implementations"]
            docx_dir["docx/<br/>- skill.md<br/>- examples/<br/>- tests/"]
            pdf_dir["pdf/<br/>- skill.md<br/>- examples/<br/>- tests/"]
            pptx_dir["pptx/<br/>- skill.md<br/>- examples/<br/>- tests/"]
            xlsx_dir["xlsx/<br/>- skill.md<br/>- examples/<br/>- tests/"]
        end
    end
    
    subgraph user_interaction["User Workflow"]
        discover["Discover Skill<br/>in Registry"]
        navigate["Follow External Link"]
        access["Clone/Download<br/>Implementation"]
        integrate["Integrate with Claude"]
    end
    
    readme --> doc_section
    doc_section --> doc_dir
    doc_dir --> docx_dir
    doc_dir --> pdf_dir
    doc_dir --> pptx_dir
    doc_dir --> xlsx_dir
    
    discover --> navigate
    navigate --> access
    access --> integrate
```

The registry at [README.md:17-21]() contains **no executable code**. Each skill entry is a hyperlink to an external GitHub repository where the actual implementation resides. Users must:

1. Locate the skill in the registry
2. Follow the external link to `anthropics/skills`
3. Clone or download the specific skill directory
4. Follow that skill's integration instructions

**Sources:** [README.md:17-21](), [README.md:1-106]()

---

## Common Use Cases

### Use Case Taxonomy

```mermaid
graph TB
    subgraph business["Business Applications"]
        reports["Report Generation"]
        presentations["Client Presentations"]
        invoices["Invoice Processing"]
    end
    
    subgraph academic["Academic Applications"]
        papers["Research Papers"]
        thesis["Thesis Writing"]
        slides["Lecture Slides"]
    end
    
    subgraph technical["Technical Documentation"]
        specs["Specifications"]
        api_docs["API Documentation"]
        diagrams["Architecture Diagrams"]
    end
    
    subgraph analysis["Data Analysis"]
        extraction["Data Extraction"]
        transformation["Data Transformation"]
        visualization["Chart Generation"]
    end
    
    reports --> xlsx_use["xlsx"]
    reports --> docx_use["docx"]
    presentations --> pptx_use["pptx"]
    invoices --> pdf_use_extract["pdf"]
    
    papers --> docx_use
    papers --> pdf_use_generate["pdf"]
    thesis --> docx_use
    slides --> pptx_use
    
    specs --> docx_use
    api_docs --> docx_use
    api_docs --> pdf_use_generate
    
    extraction --> pdf_use_extract
    extraction --> xlsx_use
    transformation --> xlsx_use
    visualization --> xlsx_use
```

### Example Integration Scenarios

**Scenario 1: Scientific Paper Workflow**
1. Use `scientific-thinking` skill to draft paper content
2. Use `docx` skill to format with proper citations and structure
3. Use `pdf` skill to generate final publication-ready PDF

**Scenario 2: Business Reporting**
1. Use `csv-data-summarizer-claude-skill` to analyze data
2. Use `xlsx` skill to generate formatted spreadsheets with charts
3. Use `pptx` skill to create executive summary presentation

**Scenario 3: Internal Documentation**
1. Use `internal-comms` skill to draft status update
2. Use `docx` skill to apply company template and formatting
3. Use `pdf` skill to distribute as read-only document

**Sources:** [README.md:17-21](), [README.md:42-56]()

---

## Technical Characteristics

### Format Specifications

| Format | Standard | Extension | Primary Use Case |
|--------|----------|-----------|------------------|
| DOCX | Office Open XML | `.docx` | Text-heavy documents with complex formatting |
| PDF | ISO 32000 | `.pdf` | Read-only distribution, archival |
| PPTX | Office Open XML | `.pptx` | Visual presentations with slides |
| XLSX | Office Open XML | `.xlsx` | Tabular data with computations |

### Underlying Technology

All document skills rely on format-specific parsing and generation libraries. While the registry does not contain implementation code, typical approaches include:

- **DOCX/PPTX/XLSX:** Python libraries like `python-docx`, `python-pptx`, `openpyxl`
- **PDF:** PyPDF2, pdfplumber, or similar extraction tools

The actual implementations are located in the external `anthropics/skills` repository.

**Sources:** [README.md:18-21]()

---

## Registry Maintenance

### Entry Format Specification

Each document skill entry in [README.md:17-21]() adheres to this structure:

```markdown
- [skill-name](external-github-url) - Brief description of capabilities.
```

Example from [README.md:18]():
```markdown
- [docx](https://github.com/anthropics/skills/tree/main/document-skills/docx) - Create, edit, analyze Word docs with tracked changes, comments, formatting.
```

### Adding New Document Skills

To propose a new document skill:

1. Implement the skill in an external repository
2. Fork `BehiSecc/awesome-claude-skills`
3. Add entry to [README.md:17-21]() following the existing format
4. Submit pull request with justification for inclusion

For meta-tools that facilitate skill creation, see [Meta-Tools for Skill Creation](#5.1).

**Sources:** [README.md:17-21](), [README.md:93-101]()

---

## Related Categories

Document skills frequently pair with skills from other categories:

- **[Writing & Research](#2.5):** The `content-research-writer` and `internal-comms` skills produce output that requires document formatting
- **[Scientific & Research Tools](#2.4):** The `scientific-thinking` skill generates papers formatted using document skills
- **[Development & Code Tools](#2.2):** Development documentation often uses `docx` for specifications and `pptx` for architecture presentations
- **[Utility & Automation](#2.10):** The `invoice-organizer` skill processes PDFs for tax preparation

**Sources:** [README.md:17-21](), [README.md:25-91]()

---

# Page: Development & Code Tools

# Development & Code Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **Development & Code Tools** category, which contains 7 skills that support the complete software development lifecycle from initial implementation through testing, deployment, and quality assurance. These skills are distributed across external repositories maintained by Anthropic, the obra/superpowers community hub, and individual contributors.

This category focuses on **development-time tooling** and **code quality practices**. For runtime security testing, see [Security & Web Testing](#2.9). For git-based collaboration workflows, see [Collaboration & Project Management](#2.8). For the end-to-end development workflow integration, see [Development Workflow](#4.1).

**Sources:** [README.md:25-32]()

---

## Skill Inventory

The Development & Code Tools category contains 7 skills, making it the largest category in the registry. The following table summarizes each skill's purpose and external repository location:

| Skill Name | Repository | Primary Function | Development Phase |
|------------|-----------|------------------|-------------------|
| `artifacts-builder` | anthropics/skills | Frontend artifact creation with React/Tailwind | Implementation |
| `test-driven-development` | obra/superpowers | TDD workflow guidance | Pre-implementation |
| `using-git-worktrees` | obra/superpowers | Isolated development branches | Version control |
| `finishing-a-development-branch` | obra/superpowers | Branch completion workflow | Integration |
| `pypict-claude-skill` | omkamal/pypict-claude-skill | Combinatorial test case generation | Testing |
| `aws-skills` | zxkane/aws-skills | AWS infrastructure patterns | Deployment |
| `move-code-quality-skill` | 1NickPappas/move-code-quality-skill | Move language quality checks | Quality assurance |

**Sources:** [README.md:26-32]()

---

## Development Lifecycle Mapping

The following diagram shows how the 7 development skills map to specific phases of the software development lifecycle:

### Diagram: Development Phase Coverage

```mermaid
graph TB
    subgraph PreImplementation["Pre-Implementation Phase"]
        tdd["test-driven-development<br/>obra/superpowers/skills/"]
    end
    
    subgraph Implementation["Implementation Phase"]
        artifacts["artifacts-builder<br/>anthropics/skills/"]
        worktrees["using-git-worktrees<br/>obra/superpowers/skills/"]
        move["move-code-quality-skill<br/>1NickPappas/move-code-quality-skill"]
    end
    
    subgraph Testing["Testing Phase"]
        pypict["pypict-claude-skill<br/>omkamal/pypict-claude-skill"]
    end
    
    subgraph Integration["Integration Phase"]
        finishing["finishing-a-development-branch<br/>obra/superpowers/skills/"]
    end
    
    subgraph Deployment["Deployment Phase"]
        aws["aws-skills<br/>zxkane/aws-skills"]
    end
    
    tdd --> Implementation
    Implementation --> Testing
    Testing --> Integration
    Integration --> Deployment
    
    worktrees -.->|"supports"| tdd
    worktrees -.->|"supports"| finishing
    move -.->|"validates"| artifacts
```

**Sources:** [README.md:26-32]()

---

## Skills by Development Domain

### Frontend Development

#### artifacts-builder

**Repository:** `github.com/anthropics/skills/tree/main/artifacts-builder`

The `artifacts-builder` skill provides tooling for creating multi-component HTML artifacts on claude.ai using modern frontend technologies. It supports:

- **React components** for interactive UI elements
- **Tailwind CSS** for utility-first styling
- **shadcn/ui** for pre-built component libraries
- Multi-file artifact orchestration

This skill is particularly useful for rapid prototyping and building demonstration interfaces directly within Claude conversations.

**Sources:** [README.md:26]()

---

### Development Workflow Management

#### test-driven-development

**Repository:** `github.com/obra/superpowers/tree/main/skills/test-driven-development`

The TDD skill enforces test-first development practices by guiding users to write tests before implementation code. The skill's description specifies: "Use when implementing any feature or bugfix, before writing implementation code."

This skill establishes the development workflow foundation that other skills build upon.

**Sources:** [README.md:27]()

#### using-git-worktrees

**Repository:** `github.com/obra/superpowers/blob/main/skills/using-git-worktrees/`

The worktree skill creates isolated git worktrees with smart directory selection and safety verification. Git worktrees allow multiple working directories from a single repository, enabling:

- Parallel development on multiple branches
- Context switching without stashing changes
- Isolated testing environments
- Safe experimentation without affecting main development

**Sources:** [README.md:28]()

#### finishing-a-development-branch

**Repository:** `github.com/obra/superpowers/tree/main/skills/finishing-a-development-branch`

This skill guides the completion of development work by presenting clear workflow options and handling the chosen path. It manages the transition from active development to integration, including:

- Branch cleanup decisions
- Merge vs. rebase strategy selection
- Final validation checkpoints
- Integration preparation

**Sources:** [README.md:29]()

---

### Testing and Quality Assurance

#### pypict-claude-skill

**Repository:** `github.com/omkamal/pypict-claude-skill`

The PICT (Pairwise Independent Combinatorial Testing) skill generates comprehensive test case suites using combinatorial testing techniques. It analyzes requirements or code to produce optimized test suites that achieve pairwise coverage of all parameter combinations, reducing the total number of tests needed while maintaining thorough coverage.

**Key capabilities:**
- Pairwise parameter coverage optimization
- Test case suite generation from requirements
- Test case suite generation from code analysis
- Reduced test count with maintained coverage

**Sources:** [README.md:30]()

#### move-code-quality-skill

**Repository:** `github.com/1NickPappas/move-code-quality-skill`

This specialized skill analyzes Move language packages against the official Move Book Code Quality Checklist for Move 2024 Edition. It validates compliance with Move-specific best practices and coding standards.

**Target audience:** Move blockchain developers using the Move 2024 Edition language specification.

**Sources:** [README.md:32]()

---

### Infrastructure and Deployment

#### aws-skills

**Repository:** `github.com/zxkane/aws-skills`

The AWS skills collection provides:

- **CDK best practices** for infrastructure-as-code
- **Cost optimization** through MCP servers
- **Serverless patterns** for event-driven architectures
- **Architecture patterns** for AWS service integration

This skill bridges development and operations by providing deployment guidance and cloud infrastructure patterns.

**Sources:** [README.md:31]()

---

## Repository Source Distribution

The following diagram shows how the 7 development skills are distributed across external repositories:

### Diagram: External Repository Architecture

```mermaid
graph TB
    subgraph Registry["awesome-claude-skills<br/>README.md:25-32"]
        devtools["Development & Code Tools<br/>7 skills"]
    end
    
    subgraph AnthropicOfficial["Anthropic Official<br/>github.com/anthropics/skills"]
        artifacts_impl["artifacts-builder/<br/>Frontend artifacts"]
    end
    
    subgraph ObraSuperpowers["Community Hub<br/>github.com/obra/superpowers"]
        tdd_impl["skills/test-driven-development/"]
        worktrees_impl["skills/using-git-worktrees/"]
        finishing_impl["skills/finishing-a-development-branch/"]
    end
    
    subgraph IndividualRepos["Individual Contributors"]
        pypict_impl["omkamal/pypict-claude-skill"]
        aws_impl["zxkane/aws-skills"]
        move_impl["1NickPappas/move-code-quality-skill"]
    end
    
    devtools -.->|"links to"| artifacts_impl
    devtools -.->|"links to"| tdd_impl
    devtools -.->|"links to"| worktrees_impl
    devtools -.->|"links to"| finishing_impl
    devtools -.->|"links to"| pypict_impl
    devtools -.->|"links to"| aws_impl
    devtools -.->|"links to"| move_impl
```

**Distribution breakdown:**
- **Anthropic Official:** 1 skill (14%)
- **obra/superpowers hub:** 3 skills (43%)
- **Individual contributors:** 3 skills (43%)

This distribution shows strong community contribution, with the obra/superpowers hub providing the core development workflow skills (`test-driven-development`, `using-git-worktrees`, `finishing-a-development-branch`).

**Sources:** [README.md:26-32]()

---

## Technology Stack Coverage

The development skills span multiple technology domains:

### Frontend Technologies

| Technology | Skill | Repository Path |
|-----------|-------|----------------|
| React | `artifacts-builder` | anthropics/skills/artifacts-builder |
| Tailwind CSS | `artifacts-builder` | anthropics/skills/artifacts-builder |
| shadcn/ui | `artifacts-builder` | anthropics/skills/artifacts-builder |

### Development Practices

| Practice | Skill | Repository Path |
|----------|-------|----------------|
| Test-Driven Development | `test-driven-development` | obra/superpowers/skills/test-driven-development |
| Git workflow isolation | `using-git-worktrees` | obra/superpowers/skills/using-git-worktrees |
| Branch completion | `finishing-a-development-branch` | obra/superpowers/skills/finishing-a-development-branch |

### Testing Methodologies

| Methodology | Skill | Repository Path |
|------------|-------|----------------|
| Combinatorial testing | `pypict-claude-skill` | omkamal/pypict-claude-skill |
| PICT pairwise coverage | `pypict-claude-skill` | omkamal/pypict-claude-skill |

### Cloud Infrastructure

| Platform | Skill | Repository Path |
|----------|-------|----------------|
| AWS CDK | `aws-skills` | zxkane/aws-skills |
| AWS Serverless | `aws-skills` | zxkane/aws-skills |
| AWS Event-driven | `aws-skills` | zxkane/aws-skills |

### Language-Specific Quality

| Language | Skill | Repository Path |
|----------|-------|----------------|
| Move (2024 Edition) | `move-code-quality-skill` | 1NickPappas/move-code-quality-skill |

**Sources:** [README.md:26-32]()

---

## Workflow Integration Patterns

### Sequential Development Flow

The following diagram illustrates how skills combine to support a complete development cycle:

```mermaid
graph LR
    Start["Feature Request"] --> TDD["test-driven-development<br/>Write tests first"]
    TDD --> Worktree["using-git-worktrees<br/>Create isolated branch"]
    Worktree --> Implement["Implementation<br/>artifacts-builder (frontend)<br/>move-code-quality-skill (Move)"]
    Implement --> Test["pypict-claude-skill<br/>Generate test cases"]
    Test --> Validate{Tests Pass?}
    Validate -->|No| Debug["Debugging<br/>See: root-cause-tracing"]
    Debug --> Implement
    Validate -->|Yes| Finish["finishing-a-development-branch<br/>Complete branch workflow"]
    Finish --> Deploy["aws-skills<br/>Deploy to infrastructure"]
    Deploy --> Done["Feature Complete"]
```

**Sources:** [README.md:26-32]()

### Parallel Development Support

The `using-git-worktrees` skill enables parallel development workflows:

```mermaid
graph TB
    MainRepo["Main Repository<br/>single .git directory"]
    
    Worktree1["Worktree 1<br/>feature/frontend-ui<br/>artifacts-builder"]
    Worktree2["Worktree 2<br/>feature/backend-api<br/>test-driven-development"]
    Worktree3["Worktree 3<br/>fix/security-patch<br/>defense-in-depth"]
    
    MainRepo --> Worktree1
    MainRepo --> Worktree2
    MainRepo --> Worktree3
    
    Worktree1 --> Test1["pypict-claude-skill<br/>UI test cases"]
    Worktree2 --> Test2["test-driven-development<br/>API tests"]
    Worktree3 --> Test3["webapp-testing<br/>Security validation"]
```

Each worktree operates independently, allowing simultaneous development of multiple features without context switching overhead.

**Sources:** [README.md:27-28]()

---

## Cross-Category Integration

Development skills integrate with skills from other categories:

### Testing Integration

- **pypict-claude-skill** complements [webapp-testing](#2.9) for comprehensive coverage
- **test-driven-development** workflow connects with [systematic-debugging](#2.9)

### Collaboration Integration

- **using-git-worktrees** extends [git-pushing](#2.8) capabilities
- **finishing-a-development-branch** precedes [review-implementing](#2.8)

### Documentation Integration

- **artifacts-builder** output may be documented using [docx](#2.1) or [pptx](#2.1) skills
- **aws-skills** deployment documentation can utilize [internal-comms](#2.5)

**Sources:** [README.md:25-84]()

---

## Skill Usage Recommendations

The skill descriptions include explicit usage guidance:

### Pre-Implementation Requirements

From [README.md:27]():
> "Use when implementing any feature or bugfix, before writing implementation code"

This indicates that `test-driven-development` should be invoked **before** any implementation skills like `artifacts-builder` or `aws-skills`.

### Workflow Sequencing

Recommended skill invocation order:

1. **test-driven-development** - Establish test harness
2. **using-git-worktrees** - Create isolated environment
3. **Implementation skills** - Build features (artifacts-builder, etc.)
4. **pypict-claude-skill** - Generate comprehensive test cases
5. **Quality checks** - Run move-code-quality-skill (if applicable)
6. **finishing-a-development-branch** - Complete integration
7. **aws-skills** - Deploy infrastructure

**Sources:** [README.md:26-32]()

---

## Language and Platform Specificity

### General-Purpose Skills (6/7)

Most development skills are language-agnostic:
- `artifacts-builder` (HTML/React/Tailwind)
- `test-driven-development` (methodology)
- `using-git-worktrees` (git)
- `finishing-a-development-branch` (git)
- `pypict-claude-skill` (testing methodology)
- `aws-skills` (cloud platform)

### Specialized Skills (1/7)

One skill targets a specific language:
- `move-code-quality-skill` - Move language (blockchain development)

This 86%/14% split indicates the category prioritizes broad applicability while accommodating domain-specific needs.

**Sources:** [README.md:26-32]()

---

## External Repository Access

To use any development skill:

1. **Navigate to README.md** in this registry
2. **Locate skill** in the Development & Code Tools section ([README.md:25-32]())
3. **Click external link** to implementation repository
4. **Follow repository-specific** installation and integration instructions

The registry serves as a **discovery layer** only. Actual skill implementations, documentation, and usage instructions reside in the external repositories listed above.

**Sources:** [README.md:26-32]()

---

## Comparison to Other Categories

Development & Code Tools (7 skills) is the **largest** category in the registry:

- **Document Skills** - 4 skills
- **Data & Analysis** - 2 skills  
- **Scientific & Research Tools** - 4 skills
- **Writing & Research** - 5 skills
- **Learning & Knowledge** - 2 skills
- **Media & Content** - 4 skills
- **Collaboration & Project Management** - 4 skills
- **Security & Web Testing** - 4 skills
- **Utility & Automation** - 4 skills

This 17.5% share of total skills (7 out of ~40) indicates strong ecosystem focus on software development workflows.

**Sources:** [README.md:17-91]()

---

# Page: Data & Analysis

# Data & Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the **Data & Analysis** category within the Awesome Claude Skills registry. This category contains 2 skills focused on diagnostic analysis and data processing workflows: error tracing and CSV data summarization. 

This is one of the smallest categories in the registry, representing an emerging area with limited coverage. For scientific data analysis involving databases and computational packages, see [Scientific & Research Tools](#2.4). For systematic debugging approaches during development, see [Security & Web Testing](#2.9).

**Sources:** [README.md:1-39]()

---

## Category Overview

The Data & Analysis category addresses two distinct analytical needs:

| Skill | Repository Source | Primary Use Case |
|-------|------------------|------------------|
| `root-cause-tracing` | obra/superpowers | Error diagnosis and execution trace analysis |
| `csv-data-summarizer-claude-skill` | coffeefuelbump | Statistical analysis and data profiling |

These skills provide complementary capabilities: one focuses on **diagnostic analysis** (tracing errors back to their origin), while the other focuses on **descriptive statistics** (understanding dataset characteristics).

**Distribution Note:** With only 2 skills, Data & Analysis represents 5% of the total registry (compared to Development & Code Tools with 7 skills at 17.5%). This suggests opportunities for expansion in areas like time series analysis, data transformation pipelines, and exploratory data analysis.

```mermaid
graph TB
    subgraph "Data & Analysis Category"
        category["📊 Data & Analysis<br/>(2 skills)"]
    end
    
    subgraph "Diagnostic Analysis"
        root_cause["root-cause-tracing<br/>obra/superpowers"]
        root_desc["Error diagnosis<br/>Execution trace analysis<br/>Root cause identification"]
        root_cause --> root_desc
    end
    
    subgraph "Statistical Analysis"
        csv_skill["csv-data-summarizer-claude-skill<br/>coffeefuelbump"]
        csv_desc["Column analysis<br/>Distribution profiling<br/>Correlation detection<br/>Missing data assessment"]
        csv_skill --> csv_desc
    end
    
    category --> root_cause
    category --> csv_skill
    
    root_desc -.->|"complements"| csv_desc
```

**Diagram: Data & Analysis Skill Distribution**

**Sources:** [README.md:36-39]()

---

## Root Cause Tracing

### Overview

The `root-cause-tracing` skill provides a systematic approach to diagnosing errors that occur deep within execution stacks. Rather than addressing symptoms, it guides the user through a process of tracing back through the execution flow to identify the original trigger or root cause.

**Repository:** `github.com/obra/superpowers/tree/main/skills/root-cause-tracing`

**When to Use:** When errors occur deep in execution and you need to trace back to find the original trigger.

### Core Capabilities

The skill focuses on **backwards tracing methodology**:
- Starting from an error symptom (exception, unexpected output, test failure)
- Traversing the call stack and execution history
- Identifying state changes and decision points
- Locating the earliest point where the system diverged from expected behavior

### Typical Workflow

```mermaid
flowchart LR
    error["Error Observed<br/>(symptom)"]
    invoke["Invoke root-cause-tracing"]
    stack["Analyze Call Stack"]
    state["Examine State Changes"]
    trace["Trace Backwards"]
    root["Identify Root Cause"]
    fix["Apply Fix at Origin"]
    
    error --> invoke
    invoke --> stack
    stack --> state
    state --> trace
    trace --> root
    root --> fix
    
    trace -.->|"iterate if needed"| stack
```

**Diagram: Root Cause Tracing Process Flow**

### Integration with Development Tools

The `root-cause-tracing` skill complements other diagnostic tools in the registry:

| Relationship | Skill | Category |
|--------------|-------|----------|
| Precedes | `systematic-debugging` | Security & Web Testing |
| Works with | `test-driven-development` | Development & Code Tools |
| Feeds into | `test-fixing` | Collaboration & Project Management |

**Analysis Pattern:** Use `root-cause-tracing` to identify the origin of an error, then apply `systematic-debugging` to develop a fix, and finally employ `test-driven-development` to prevent regression.

**Sources:** [README.md:37]()

---

## CSV Data Summarizer

### Overview

The `csv-data-summarizer-claude-skill` provides automated statistical analysis and data profiling for CSV datasets. It performs comprehensive exploratory data analysis (EDA) without requiring manual specification of analysis parameters.

**Repository:** `github.com/coffeefuelbump/csv-data-summarizer-claude-skill`

**Automatic Analysis Features:**
- Column identification and type inference
- Distribution analysis (mean, median, mode, standard deviation)
- Missing data detection and quantification
- Correlation analysis between variables

### Analysis Components

The skill performs four categories of analysis:

```mermaid
graph TB
    csv["CSV File Input"]
    
    subgraph "Automated Analysis Pipeline"
        columns["Column Analysis<br/>- Type detection<br/>- Cardinality<br/>- Unique values"]
        
        distributions["Distribution Analysis<br/>- Central tendency<br/>- Spread measures<br/>- Outlier detection"]
        
        missing["Missing Data Assessment<br/>- Null count per column<br/>- Pattern identification<br/>- Completeness ratio"]
        
        correlations["Correlation Analysis<br/>- Pairwise relationships<br/>- Strength quantification<br/>- Significance testing"]
    end
    
    summary["Comprehensive Summary Report"]
    
    csv --> columns
    csv --> distributions
    csv --> missing
    csv --> correlations
    
    columns --> summary
    distributions --> summary
    missing --> summary
    correlations --> summary
```

**Diagram: CSV Data Summarizer Analysis Pipeline**

### Use Cases

| Scenario | Application |
|----------|-------------|
| **Data validation** | Verify expected column types and ranges before processing |
| **Quality assessment** | Identify missing data patterns and data quality issues |
| **Feature selection** | Use correlation analysis to identify redundant or relevant features |
| **Dataset profiling** | Generate comprehensive overview for documentation or handoff |

### Integration with Scientific Workflows

The CSV summarizer bridges into scientific data processing:

```mermaid
graph LR
    subgraph "Data & Analysis"
        csv_summarizer["csv-data-summarizer-claude-skill"]
    end
    
    subgraph "Scientific & Research Tools"
        sci_packages["scientific-packages<br/>(58 Python packages)"]
        sci_data["scientific-databases<br/>(26 databases)"]
    end
    
    subgraph "Document Skills"
        xlsx["xlsx<br/>(spreadsheet manipulation)"]
    end
    
    csv_summarizer -.->|"feeds insights to"| sci_packages
    sci_data -.->|"exports CSVs to"| csv_summarizer
    csv_summarizer -.->|"complements"| xlsx
```

**Diagram: CSV Summarizer Cross-Category Integration**

**Workflow Pattern:** Export data from `scientific-databases` → Analyze with `csv-data-summarizer-claude-skill` → Process with `scientific-packages` → Generate reports with `xlsx`

**Sources:** [README.md:38]()

---

## Comparison: Diagnostic vs. Statistical Analysis

The two skills in this category serve fundamentally different analytical purposes:

| Dimension | root-cause-tracing | csv-data-summarizer-claude-skill |
|-----------|-------------------|----------------------------------|
| **Analysis Type** | Diagnostic/Causal | Descriptive/Statistical |
| **Input Data** | Execution traces, error logs | Structured tabular data (CSV) |
| **Output** | Root cause identification | Statistical summary |
| **Temporal Focus** | Retrospective (why did this happen?) | Snapshot (what does this contain?) |
| **Domain** | Software debugging | Data science/analytics |
| **Automation Level** | Guided/interactive | Fully automated |

```mermaid
graph LR
    subgraph "Diagnostic Analysis"
        errors["Errors/Failures"]
        trace["root-cause-tracing"]
        cause["Root Cause<br/>Identification"]
        errors --> trace
        trace --> cause
    end
    
    subgraph "Statistical Analysis"
        datasets["CSV Datasets"]
        summarize["csv-data-summarizer-claude-skill"]
        insights["Statistical<br/>Insights"]
        datasets --> summarize
        summarize --> insights
    end
    
    cause -.->|"different paradigm"| insights
```

**Diagram: Dual Analytical Paradigms**

**Sources:** [README.md:36-39]()

---

## Cross-Workflow Integration

### Development Workflow Integration

The Data & Analysis skills intersect with development workflows at key diagnostic points:

```mermaid
flowchart TB
    subgraph "Development Lifecycle"
        implement["Implementation<br/>(test-driven-development)"]
        test["Testing<br/>(webapp-testing)"]
        failure["Test Failure"]
    end
    
    subgraph "Data & Analysis"
        root_cause["root-cause-tracing"]
        analyze["Error Analysis"]
    end
    
    subgraph "Resolution"
        debug["systematic-debugging"]
        fix["test-fixing"]
        commit["Commit Fix"]
    end
    
    implement --> test
    test --> failure
    failure --> root_cause
    root_cause --> analyze
    analyze --> debug
    debug --> fix
    fix --> commit
    commit -.->|"regression prevention"| implement
```

**Diagram: Root Cause Tracing in Development Workflow**

**Sources:** [README.md:25-39](), [README.md:79-84]()

### Scientific Data Pipeline

The CSV summarizer fits into scientific research workflows:

```mermaid
flowchart LR
    subgraph "Data Acquisition"
        databases["scientific-databases<br/>(26 databases)"]
        export["Export to CSV"]
    end
    
    subgraph "Data & Analysis"
        profile["csv-data-summarizer-claude-skill<br/>Profile dataset"]
    end
    
    subgraph "Processing"
        validate["Validate quality"]
        transform["Data transformation"]
        compute["scientific-packages<br/>(58 packages)"]
    end
    
    databases --> export
    export --> profile
    profile --> validate
    validate --> transform
    transform --> compute
    
    profile -.->|"quality metrics"| validate
```

**Diagram: CSV Analysis in Scientific Workflow**

**Sources:** [README.md:36-47]()

---

## Repository Architecture

Both skills are hosted in external repositories following the registry's hub-and-spoke pattern:

```mermaid
graph TB
    subgraph "Awesome Claude Skills Registry"
        readme["README.md:36-39<br/>Data & Analysis Section"]
    end
    
    subgraph "External Repository: obra/superpowers"
        obra_repo["github.com/obra/superpowers"]
        root_impl["skills/root-cause-tracing/<br/>Implementation"]
        obra_repo --> root_impl
    end
    
    subgraph "External Repository: coffeefuelbump"
        coffee_repo["github.com/coffeefuelbump/<br/>csv-data-summarizer-claude-skill"]
        csv_impl["Skill Implementation"]
        coffee_repo --> csv_impl
    end
    
    readme -.->|"links to"| obra_repo
    readme -.->|"links to"| coffee_repo
```

**Diagram: Data & Analysis Skills External Repository Mapping**

**Registry Entry:** The registry contains only metadata (descriptions and links) at [README.md:36-39](). Actual skill implementations are maintained in their respective external repositories.

**Sources:** [README.md:36-39]()

---

## Category Expansion Opportunities

Given the limited coverage (2 skills), potential areas for expansion include:

| Gap Area | Potential Skill | Example Use Case |
|----------|-----------------|------------------|
| Time series analysis | `time-series-analyzer` | Trend detection, seasonality analysis |
| Data transformation | `data-pipeline-builder` | ETL workflows, data cleaning |
| Exploratory visualization | `quick-plot-generator` | Automatic chart generation from data |
| Data validation | `schema-validator` | Enforce data contracts and types |
| Log analysis | `log-pattern-detector` | Identify anomalies in application logs |

These opportunities align with cross-cutting needs identified in other categories, particularly [Scientific & Research Tools](#2.4) and [Development & Code Tools](#2.2).

**Sources:** [README.md:1-106]()

---

## Summary

The Data & Analysis category provides foundational capabilities for two distinct analytical needs:

- **`root-cause-tracing`**: Diagnostic analysis for error investigation, enabling developers to trace execution flows backwards from symptoms to root causes
- **`csv-data-summarizer-claude-skill`**: Statistical profiling for tabular data, providing automated exploratory data analysis

With only 2 skills (5% of registry), this category represents an emerging area with significant expansion potential. Current skills complement workflows in [Development & Code Tools](#2.2), [Scientific & Research Tools](#2.4), and [Security & Web Testing](#2.9).

For skill implementations, users must navigate to external repositories at `github.com/obra/superpowers` and `github.com/coffeefuelbump/csv-data-summarizer-claude-skill` as documented in [README.md:36-39]().

**Sources:** [README.md:1-106]()

---

# Page: Scientific & Research Tools

# Scientific & Research Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the four scientific research skills available in the Awesome Claude Skills registry. These skills provide access to scientific databases, laboratory automation platforms, computational analysis packages, and research methodology tools. All four skills are hosted in the external repository K-Dense-AI/claude-scientific-skills and represent a specialized domain-focused collection within the broader registry ecosystem.

For general data analysis tools such as CSV processing and error tracing, see [Data & Analysis](#2.3). For document processing capabilities that may support scientific writing, see [Document Skills](#2.1).

**Sources:** [README.md:1-106]()

---

## Registry Entry Structure

The Scientific & Research Tools category in the registry contains exactly four skill entries, each linking to a specific subdirectory in the K-Dense-AI/claude-scientific-skills repository.

| Skill Name | Registry Line | External Repository Path |
|------------|---------------|-------------------------|
| `scientific-databases` | [README.md:43]() | K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases |
| `scientific-integrations` | [README.md:44]() | K-Dense-AI/claude-scientific-skills/tree/main/scientific-integrations |
| `scientific-packages` | [README.md:45]() | K-Dense-AI/claude-scientific-skills/tree/main/scientific-packages |
| `scientific-thinking` | [README.md:46]() | K-Dense-AI/claude-scientific-skills/tree/main/scientific-thinking |

Each entry follows the registry's standard format: a markdown list item with a link to an external GitHub repository, followed by a brief description of the skill's capabilities.

**Sources:** [README.md:42-46]()

---

## Skill Architecture Overview

### Scientific Research Workflow Mapping

```mermaid
graph TB
    subgraph "External Repository: K-Dense-AI/claude-scientific-skills"
        scientific_databases["scientific-databases/<br/>Access to 26 databases"]
        scientific_packages["scientific-packages/<br/>58 Python packages"]
        scientific_integrations["scientific-integrations/<br/>Lab automation platforms"]
        scientific_thinking["scientific-thinking/<br/>Analysis and methodology"]
    end
    
    subgraph "Research Workflow Stages"
        data_acquisition["Data Acquisition"]
        computational_analysis["Computational Analysis"]
        lab_execution["Laboratory Execution"]
        documentation["Documentation & Review"]
    end
    
    scientific_databases --> data_acquisition
    scientific_packages --> computational_analysis
    scientific_integrations --> lab_execution
    scientific_thinking --> documentation
    
    data_acquisition --> computational_analysis
    computational_analysis --> lab_execution
    lab_execution --> documentation
    documentation -.->|feedback loop| data_acquisition
```

This diagram shows how the four scientific skills map to distinct stages of a typical research workflow. Each skill targets a specific phase, from initial data gathering through analysis, laboratory execution, and final documentation.

**Sources:** [README.md:42-46]()

---

## Skill Detailed Specifications

### scientific-databases

**Registry Entry:** [README.md:43]()  
**Description:** "Access to 26 scientific databases including PubMed, PubChem, UniProt, ChEMBL, and AlphaFold DB."  
**External Repository:** `K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases`

This skill provides query and retrieval capabilities across 26 distinct scientific databases. The explicitly mentioned databases in the registry description are:

| Database | Domain |
|----------|--------|
| PubMed | Biomedical literature |
| PubChem | Chemical compounds |
| UniProt | Protein sequences and functional information |
| ChEMBL | Bioactive molecules with drug-like properties |
| AlphaFold DB | Protein structure predictions |

The skill centralizes access to multiple data sources, eliminating the need for researchers to manage separate API integrations or authentication mechanisms for each database.

**Sources:** [README.md:43]()

---

### scientific-integrations

**Registry Entry:** [README.md:44]()  
**Description:** "Platform integrations for lab automation and workflow management (Benchling, DNAnexus, Opentrons, and more)."  
**External Repository:** `K-Dense-AI/claude-scientific-skills/tree/main/scientific-integrations`

This skill connects to laboratory automation and workflow management platforms. Explicitly mentioned platforms include:

| Platform | Functionality |
|----------|---------------|
| Benchling | Laboratory information management, ELN |
| DNAnexus | Genomic data analysis and management |
| Opentrons | Laboratory robotics and automation |

The phrase "and more" indicates additional platform integrations beyond these three. This skill bridges computational analysis with physical laboratory execution, enabling automated protocol execution and data capture.

**Sources:** [README.md:44]()

---

### scientific-packages

**Registry Entry:** [README.md:45]()  
**Description:** "58 specialized Python packages for bioinformatics, cheminformatics, machine learning, and data analysis."  
**External Repository:** `K-Dense-AI/claude-scientific-skills/tree/main/scientific-packages`

This skill provides access to 58 Python packages organized across four computational domains:

| Domain | Purpose |
|--------|---------|
| Bioinformatics | Genomic sequence analysis, phylogenetics, structural biology |
| Cheminformatics | Molecular modeling, chemical structure analysis |
| Machine Learning | Statistical modeling, prediction algorithms |
| Data Analysis | General-purpose scientific computation |

The skill aggregates packages that would typically require individual installation and configuration, providing a consolidated computational environment for scientific computing tasks.

**Sources:** [README.md:45]()

---

### scientific-thinking

**Registry Entry:** [README.md:46]()  
**Description:** "Analysis tools and document processing for scientific writing, visualization, and methodology."  
**External Repository:** `K-Dense-AI/claude-scientific-skills/tree/main/scientific-thinking`

This skill provides capabilities in three areas:

| Capability | Function |
|------------|----------|
| Scientific writing | Document analysis and composition support |
| Visualization | Data plotting and figure generation |
| Methodology | Experimental design and statistical methods |

Unlike the other three skills which focus on data access or computational tools, `scientific-thinking` addresses the meta-level concerns of scientific communication and experimental rigor.

**Sources:** [README.md:46]()

---

## Cross-Skill Integration Patterns

### Unified Scientific Research Pipeline

```mermaid
graph LR
    subgraph "Data Layer"
        pubmed["PubMed"]
        pubchem["PubChem"]
        uniprot["UniProt"]
        chembl["ChEMBL"]
        alphafold["AlphaFold DB"]
        other_dbs["21 other databases"]
    end
    
    subgraph "scientific-databases skill"
        db_access["Database Query Interface"]
    end
    
    subgraph "scientific-packages skill"
        bioinformatics["Bioinformatics packages"]
        cheminformatics["Cheminformatics packages"]
        ml["ML packages"]
        analysis["Analysis packages"]
    end
    
    subgraph "scientific-integrations skill"
        benchling["Benchling"]
        dnanexus["DNAnexus"]
        opentrons["Opentrons"]
        other_platforms["Other platforms"]
    end
    
    subgraph "scientific-thinking skill"
        writing["Scientific writing analysis"]
        viz["Visualization tools"]
        methods["Methodology guidance"]
    end
    
    pubmed --> db_access
    pubchem --> db_access
    uniprot --> db_access
    chembl --> db_access
    alphafold --> db_access
    other_dbs --> db_access
    
    db_access --> bioinformatics
    db_access --> cheminformatics
    
    bioinformatics --> ml
    cheminformatics --> ml
    ml --> analysis
    
    analysis --> benchling
    analysis --> dnanexus
    analysis --> opentrons
    analysis --> other_platforms
    
    benchling --> writing
    dnanexus --> writing
    opentrons --> writing
    other_platforms --> writing
    
    writing --> viz
    viz --> methods
```

This diagram illustrates how data flows from the 26 databases through computational analysis using the 58 Python packages, connects to laboratory automation platforms, and culminates in scientific documentation and methodology review.

**Sources:** [README.md:43-46]()

---

## Specialized Repository Architecture

All four scientific skills originate from a single specialized repository: `K-Dense-AI/claude-scientific-skills`. This represents a domain-focused collection pattern within the broader Awesome Claude Skills ecosystem.

### Repository Organization Pattern

```mermaid
graph TB
    subgraph "Awesome Claude Skills Registry"
        registry_root["README.md"]
        scientific_section["Lines 42-46:<br/>Scientific & Research Tools"]
    end
    
    subgraph "K-Dense-AI/claude-scientific-skills Repository"
        repo_root["Repository Root"]
        
        subgraph "Skill Subdirectories"
            databases_dir["scientific-databases/"]
            integrations_dir["scientific-integrations/"]
            packages_dir["scientific-packages/"]
            thinking_dir["scientific-thinking/"]
        end
    end
    
    registry_root --> scientific_section
    
    scientific_section -.->|"Link: line 43"| databases_dir
    scientific_section -.->|"Link: line 44"| integrations_dir
    scientific_section -.->|"Link: line 45"| packages_dir
    scientific_section -.->|"Link: line 46"| thinking_dir
    
    repo_root --> databases_dir
    repo_root --> integrations_dir
    repo_root --> packages_dir
    repo_root --> thinking_dir
```

Unlike skill categories that aggregate from multiple repositories (e.g., Development & Code Tools pulls from both `anthropics/skills` and `obra/superpowers`), the Scientific & Research Tools category draws exclusively from K-Dense-AI's specialized collection. This concentrated ownership facilitates coordinated updates and ensures interoperability between the four skills.

**Sources:** [README.md:42-46]()

---

## Quantitative Resource Inventory

The Scientific & Research Tools category provides access to a substantial inventory of external resources:

| Resource Type | Count | Skill | Registry Location |
|---------------|-------|-------|-------------------|
| Databases | 26 | `scientific-databases` | [README.md:43]() |
| Python Packages | 58 | `scientific-packages` | [README.md:45]() |
| Platform Integrations | 3+ | `scientific-integrations` | [README.md:44]() |
| Analysis Tools | Unspecified | `scientific-thinking` | [README.md:46]() |

The explicit quantification of databases (26) and packages (58) in the registry descriptions provides users with immediate scale assessment without requiring navigation to external repositories.

**Sources:** [README.md:43-46]()

---

## Relationship to Other Registry Categories

### Scientific Workflow Cross-Category Dependencies

```mermaid
graph TB
    subgraph "Scientific & Research Tools (2.4)"
        sci_databases["scientific-databases<br/>(26 DBs)"]
        sci_packages["scientific-packages<br/>(58 packages)"]
        sci_integrations["scientific-integrations<br/>(platforms)"]
        sci_thinking["scientific-thinking<br/>(methodology)"]
    end
    
    subgraph "Document Skills (2.1)"
        xlsx["xlsx skill"]
        pdf["pdf skill"]
        docx["docx skill"]
        pptx["pptx skill"]
    end
    
    subgraph "Data & Analysis (2.3)"
        csv_analyzer["csv-data-summarizer"]
    end
    
    subgraph "Development & Code Tools (2.2)"
        tdd["test-driven-development"]
    end
    
    sci_databases --> sci_packages
    sci_packages --> sci_integrations
    sci_integrations --> sci_thinking
    
    sci_packages -.->|"exports data"| xlsx
    sci_packages -.->|"exports data"| csv_analyzer
    sci_thinking -.->|"generates figures"| pptx
    sci_thinking -.->|"generates papers"| pdf
    sci_thinking -.->|"generates reports"| docx
    
    sci_packages -.->|"applies TDD to"| tdd
```

Scientific workflows frequently require document generation capabilities from category [2.1](#2.1) for publishing results, data analysis tools from category [2.3](#2.3) for processing exported datasets, and development practices from category [2.2](#2.2) for maintaining computational pipelines.

**Sources:** [README.md:17-46]()

---

## Usage Pattern: Discovery to Implementation

Users seeking scientific research capabilities follow this interaction pattern with the registry:

1. **Discovery**: Navigate to "Scientific & Research Tools" section via table of contents [README.md:7]()
2. **Evaluation**: Read the four skill descriptions [README.md:43-46]()
3. **Selection**: Identify relevant skill(s) based on research phase (data acquisition, computation, lab automation, or documentation)
4. **Access**: Click external link to K-Dense-AI/claude-scientific-skills repository
5. **Implementation**: Follow skill-specific instructions in the external repository

The registry provides only the discovery and evaluation layers; actual skill implementation details, installation procedures, and usage examples reside in the external repository.

**Sources:** [README.md:1-106]()

---

## Registry Maintenance Surface

The Scientific & Research Tools section occupies exactly 5 lines in the registry [README.md:42-46]():

- Line 42: Section header with emoji
- Lines 43-46: Four skill entries (one per line)

Changes to this category require modifications to these five lines. The concentration of all four skills in a single external repository simplifies link maintenance, as the base URL (`github.com/K-Dense-AI/claude-scientific-skills/tree/main/`) is consistent across all entries.

**Sources:** [README.md:42-46]()

---

## Contribution Pathways

### Adding New Scientific Skills

To add a new scientific skill to this category, contributors must:

1. Create the skill implementation in an appropriate repository (preferably K-Dense-AI/claude-scientific-skills to maintain collection cohesion)
2. Fork the BehiSecc/awesome-claude-skills repository
3. Insert a new line in the range [README.md:43-46]() following the format:
   ```markdown
   - [skill-name](repository-url) - Brief description of capabilities.
   ```
4. Submit a pull request as described in [README.md:93-101]()

The tight coupling of this category to a single external repository suggests that coordinating with K-Dense-AI maintainers may be beneficial before proposing new registry entries.

**Sources:** [README.md:42-46](), [README.md:93-101]()

---

## Category Characteristics

### Comparative Metrics

| Metric | Value | Registry Context |
|--------|-------|------------------|
| Number of skills | 4 | Tied for median category size (with Document Skills, Media & Content, etc.) |
| External repositories | 1 | Lowest diversity; highest concentration |
| Total external resources | 87+ (26 DBs + 58 packages + 3+ platforms) | Highest quantified resource count |
| Repository ownership | K-Dense-AI | Specialized domain focus |

The Scientific & Research Tools category exemplifies a **domain-specialized collection pattern**: a small number of skills (4) providing access to a large number of external resources (87+), all maintained by a single organization focused exclusively on scientific research capabilities.

**Sources:** [README.md:1-106]()

---

# Page: Writing & Research

# Writing & Research

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This section documents the **Writing & Research** category, which contains 5 skills focused on content creation, research workflows, and communication. These skills support the content pipeline from information gathering through ideation, drafting, and publication of various written materials.

**Related Pages:**
- For document format manipulation (DOCX, PDF, PPTX), see [Document Skills](#2.1)
- For media content extraction (YouTube, EPUB), see [Media & Content](#2.7)
- For knowledge network building, see [Learning & Knowledge](#2.6)
- For the complete content creation workflow, see [Content Creation Workflow](#4.3)

**Scope:** This page covers skills that extract web content, assist with research writing, generate internal communications, facilitate ideation, and support genealogy research. It does not cover document format manipulation or media processing, which are documented separately.

Sources: [README.md:50-55]()

---

## Skills Overview

The Writing & Research category contains 5 skills distributed across 4 external repositories. Unlike some categories with concentrated ownership (e.g., Document Skills are entirely from Anthropic), this category draws from diverse sources.

| Skill Name | Repository | Primary Function | Key Capabilities |
|------------|-----------|------------------|------------------|
| `article-extractor` | `michalparkola/tapestry-skills-for-claude-code` | Web content extraction | Text extraction, metadata parsing |
| `content-research-writer` | `ComposioHQ/awesome-claude-skills` | Research-backed writing | Citation integration, outline iteration, section feedback |
| `internal-comms` | `anthropics/skills` | Corporate communications | Status reports, leadership updates |
| `brainstorming` | `obra/superpowers` | Idea development | Structured questioning, alternative exploration |
| `family-history-research` | `emaynard/claude-family-history-research-skill` | Genealogy planning | Research project structuring |

Sources: [README.md:51-55]()

---

## Repository Distribution Architecture

The following diagram maps each skill to its external repository location, showing the distributed nature of this category across the ecosystem.

**Diagram: External Repository Locations for Writing & Research Skills**

```mermaid
graph TB
    subgraph registry["awesome-claude-skills Registry"]
        writing_category["Writing & Research Category<br/>(README.md:50-55)"]
    end
    
    subgraph tapestry_repo["michalparkola/tapestry-skills-for-claude-code"]
        article_extractor["article-extractor/<br/>Extract web article text + metadata"]
    end
    
    subgraph composio_repo["ComposioHQ/awesome-claude-skills"]
        content_writer["content-research-writer/<br/>Research writing with citations"]
    end
    
    subgraph anthropic_repo["anthropics/skills"]
        internal_comms["internal-comms/<br/>Corporate status reports"]
    end
    
    subgraph obra_repo["obra/superpowers"]
        brainstorm["skills/brainstorming/<br/>Structured idea development"]
    end
    
    subgraph individual_repo["emaynard/claude-family-history-research-skill"]
        genealogy["family-history-research/<br/>Genealogy project planning"]
    end
    
    writing_category -->|"links to"| article_extractor
    writing_category -->|"links to"| content_writer
    writing_category -->|"links to"| internal_comms
    writing_category -->|"links to"| brainstorm
    writing_category -->|"links to"| genealogy
```

**Key Observations:**
- **No repository concentration:** All 5 skills come from different repositories
- **Community-driven:** Only 1 skill (`internal-comms`) is from the official Anthropic repository
- **Specialized contributors:** Individual contributor (`emaynard`) provides domain-specific genealogy skill
- **Hub diversity:** Skills span community hubs (`obra`, `ComposioHQ`), specialized collections (`tapestry`), and individual repos

Sources: [README.md:51-55]()

---

## Content Extraction and Research

### article-extractor

The `article-extractor` skill provides web scraping capabilities specifically designed for extracting article content from web pages.

**Capabilities:**
- Full article text extraction from HTML pages
- Metadata parsing (author, publication date, tags)
- Content cleaning (removes navigation, ads, footers)
- Structured data output

**Repository Location:** `github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/article-extractor`

**Integration Point:** This skill feeds extracted content to other writing tools or knowledge management systems like `tapestry` (see [Learning & Knowledge](#2.6)).

Sources: [README.md:51]()

### content-research-writer

The `content-research-writer` skill provides end-to-end assistance for creating research-backed written content with academic-style citations and iterative refinement.

**Core Functions:**

| Function | Description |
|----------|-------------|
| Research Conductor | Gathers information from multiple sources |
| Citation Manager | Adds properly formatted citations |
| Hook Improver | Enhances opening paragraphs for engagement |
| Outline Iterator | Refines document structure through feedback |
| Section Feedback | Provides real-time critique on each written section |

**Repository Location:** `github.com/ComposioHQ/awesome-claude-skills/tree/master/content-research-writer`

**Workflow Integration:** Operates in an iterative loop where research → draft → feedback → revision cycles continue until content meets quality standards.

Sources: [README.md:52]()

---

## Structured Communication

### internal-comms

The `internal-comms` skill specializes in generating corporate internal communications with appropriate tone and structure.

**Communication Types:**
- Status reports (project updates, milestones)
- Leadership updates (executive summaries)
- Team announcements
- Policy communications

**Repository Location:** `github.com/anthropics/skills/tree/main/internal-comms`

**Official Anthropic Skill:** This is one of the few Writing & Research skills maintained in the official Anthropic repository, suggesting its broad applicability across organizations.

Sources: [README.md:53]()

### brainstorming

The `brainstorming` skill transforms incomplete ideas into structured designs through systematic questioning.

**Methodology:**
- **Structured questioning:** Asks clarifying questions to expand initial concepts
- **Alternative exploration:** Generates multiple approaches to the same problem
- **Design refinement:** Iteratively improves ideas through dialogue

**Repository Location:** `github.com/obra/superpowers/tree/main/skills/brainstorming`

**Use Case:** Primarily used at the beginning of content creation workflows or development projects to clarify objectives before implementation.

Sources: [README.md:54]()

---

## Specialized Research: Genealogy

The `family-history-research` skill provides domain-specific assistance for genealogy and family history research projects.

**Capabilities:**
- Research project planning
- Source identification strategies
- Document organization recommendations
- Family tree structuring guidance

**Repository Location:** `github.com/emaynard/claude-family-history-research-skill`

**Domain Specificity:** This represents a pattern in the ecosystem where individual contributors create narrow-purpose skills for specialized domains not covered by broader collections.

Sources: [README.md:55]()

---

## Skill Interaction Patterns

This diagram shows how Writing & Research skills interact with each other and with skills from other categories to form complete workflows.

**Diagram: Cross-Skill Integration Patterns**

```mermaid
graph TB
    subgraph input_sources["Input Sources"]
        web["Web Pages"]
        ideas["Rough Ideas"]
        meeting["Meeting Notes"]
        family_docs["Family Documents"]
    end
    
    subgraph writing_research["Writing & Research Skills"]
        article_ext["article-extractor"]
        brainstorm_skill["brainstorming"]
        content_writer["content-research-writer"]
        internal_comm["internal-comms"]
        genealogy["family-history-research"]
    end
    
    subgraph other_categories["Skills from Other Categories"]
        tapestry_kb["tapestry<br/>(Learning & Knowledge)"]
        youtube_trans["youtube-transcript<br/>(Media & Content)"]
        docx_skill["docx<br/>(Document Skills)"]
        meeting_insights["meeting-insights-analyzer<br/>(Collaboration)"]
    end
    
    subgraph outputs["Output Artifacts"]
        research_doc["Research Articles<br/>with Citations"]
        status_report["Status Reports"]
        design_doc["Design Documents"]
        family_tree["Genealogy Records"]
        knowledge_network["Knowledge Network"]
    end
    
    web --> article_ext
    ideas --> brainstorm_skill
    meeting --> meeting_insights
    family_docs --> genealogy
    
    article_ext --> tapestry_kb
    article_ext --> content_writer
    
    youtube_trans --> content_writer
    brainstorm_skill --> content_writer
    meeting_insights --> internal_comm
    
    content_writer --> research_doc
    internal_comm --> status_report
    brainstorm_skill --> design_doc
    genealogy --> family_tree
    
    tapestry_kb --> knowledge_network
    
    research_doc --> docx_skill
    status_report --> docx_skill
    design_doc --> docx_skill
```

**Integration Patterns:**

1. **Extraction → Organization → Writing:** `article-extractor` feeds `tapestry` knowledge networks, which inform `content-research-writer` output
2. **Ideation → Documentation:** `brainstorming` structures ideas that become inputs to `content-research-writer` or `internal-comms`
3. **Cross-category dependencies:** Writing skills depend on Media & Content skills (YouTube transcripts), Document Skills (final formatting), and Collaboration skills (meeting analysis)

Sources: [README.md:50-77]()

---

## Common Use Cases

### Use Case 1: Research Article Creation

**Workflow:**
1. Use `article-extractor` to gather content from 10-15 web sources
2. Use `youtube-transcript` (see [Media & Content](#2.7)) to extract video content
3. Feed extracted content to `brainstorming` to develop article structure
4. Use `content-research-writer` to draft sections with citations
5. Export to `docx` (see [Document Skills](#2.1)) for final formatting

**Skills Involved:** `article-extractor`, `brainstorming`, `content-research-writer`

### Use Case 2: Corporate Status Report

**Workflow:**
1. Use `meeting-insights-analyzer` to extract action items from meeting transcripts
2. Feed insights to `internal-comms` to generate executive summary
3. Structure as status report with milestones and blockers
4. Export to `docx` or `pptx` for distribution

**Skills Involved:** `internal-comms`

### Use Case 3: Genealogy Research Project

**Workflow:**
1. Use `family-history-research` to plan research strategy
2. Use `article-extractor` to gather historical records from online databases
3. Organize findings using `tapestry` knowledge networks
4. Generate family history narrative using `content-research-writer`

**Skills Involved:** `family-history-research`, `article-extractor`

Sources: [README.md:50-55]()

---

## Capability Comparison Matrix

This table compares the functional capabilities across all 5 Writing & Research skills.

| Capability | article-extractor | content-research-writer | internal-comms | brainstorming | family-history-research |
|------------|-------------------|-------------------------|----------------|---------------|-------------------------|
| **Web Scraping** | ✓ | Partial | ✗ | ✗ | ✗ |
| **Citation Management** | ✗ | ✓ | ✗ | ✗ | ✗ |
| **Iterative Feedback** | ✗ | ✓ | ✗ | ✓ | ✗ |
| **Structured Questioning** | ✗ | ✗ | ✗ | ✓ | ✗ |
| **Corporate Tone** | ✗ | ✗ | ✓ | ✗ | ✗ |
| **Domain Expertise** | General Web | General Writing | Corporate Comms | General Ideation | Genealogy |
| **Output Format** | Text + Metadata | Markdown/Text | Text | Design Docs | Project Plans |
| **Primary Stage** | Research | Drafting | Publishing | Ideation | Planning |

**Insights:**
- **No overlap in core capabilities:** Each skill serves a distinct function
- **Pipeline distribution:** Skills map to different stages of content creation (ideation → research → drafting → publishing)
- **Specialization trend:** Skills are highly focused rather than attempting general-purpose writing assistance

Sources: [README.md:51-55]()

---

## Data Flow Architecture

This diagram shows how data flows from raw sources through Writing & Research skills to final outputs.

**Diagram: Data Flow Through Writing & Research Skills**

```mermaid
graph LR
    subgraph raw_data["Raw Data Sources"]
        html["HTML Pages"]
        api["Web APIs"]
        user_input["User Input<br/>(Ideas, Requirements)"]
        historical["Historical Records"]
    end
    
    subgraph extraction_layer["Extraction Layer"]
        article_ext_process["article-extractor<br/>Parse HTML → Extract Text"]
    end
    
    subgraph ideation_layer["Ideation Layer"]
        brainstorm_process["brainstorming<br/>Questions → Alternatives"]
        genealogy_process["family-history-research<br/>Plan → Strategy"]
    end
    
    subgraph composition_layer["Composition Layer"]
        content_process["content-research-writer<br/>Research → Citations → Draft"]
        comms_process["internal-comms<br/>Facts → Corporate Narrative"]
    end
    
    subgraph output_formats["Output Formats"]
        structured_text["Structured Text<br/>(Markdown, Plain)"]
        metadata_json["Metadata<br/>(JSON)"]
        formatted_docs["Formatted Documents<br/>(via docx/pptx skills)"]
    end
    
    html --> article_ext_process
    api --> article_ext_process
    user_input --> brainstorm_process
    user_input --> comms_process
    historical --> genealogy_process
    
    article_ext_process --> content_process
    brainstorm_process --> content_process
    genealogy_process --> content_process
    
    article_ext_process --> metadata_json
    content_process --> structured_text
    comms_process --> structured_text
    brainstorm_process --> structured_text
    
    structured_text --> formatted_docs
```

**Data Transformation Stages:**

1. **Raw Data → Structured Data:** `article-extractor` transforms unstructured HTML into clean text + metadata
2. **User Input → Structured Ideas:** `brainstorming` and `family-history-research` transform vague concepts into actionable plans
3. **Structured Data → Narrative:** `content-research-writer` and `internal-comms` transform facts into coherent written narratives
4. **Narrative → Published Documents:** Integration with Document Skills (see [Document Skills](#2.1)) produces final formatted outputs

Sources: [README.md:50-55]()

---

## Comparison with Other Content Categories

The Writing & Research category overlaps functionally with other categories but maintains distinct focus areas.

| Aspect | Writing & Research (2.5) | Document Skills (2.1) | Media & Content (2.7) | Learning & Knowledge (2.6) |
|--------|--------------------------|----------------------|----------------------|---------------------------|
| **Primary Focus** | Content creation | Format manipulation | Media processing | Knowledge organization |
| **Input Types** | Web pages, ideas | Existing documents | Videos, images, books | Multiple documents |
| **Output Types** | Research articles, reports | DOCX, PDF, PPTX, XLSX | Transcripts, enhanced media | Knowledge networks |
| **Skill Count** | 5 | 4 | 4 | 2 |
| **Main Repositories** | Mixed (4 different repos) | Anthropic (official) | Mixed | Tapestry project |
| **Use Case Stage** | Ideation → Drafting | Final formatting | Content extraction | Long-term organization |

**Key Distinction:** Writing & Research skills focus on the *creation* and *ideation* phases of content production, while Document Skills handle *formatting*, Media & Content handles *extraction*, and Learning & Knowledge handles *organization* of existing content.

Sources: [README.md:17-61]()

---

## Integration with Content Creation Workflow

Writing & Research skills form the core of the Content Creation Workflow (see [Content Creation Workflow](#4.3)). The following table maps each skill to its position in the workflow.

| Workflow Stage | Writing & Research Skills | Supporting Skills from Other Categories |
|----------------|---------------------------|----------------------------------------|
| **Research** | `article-extractor` | `youtube-transcript` (Media), `claude-epub-skill` (Media) |
| **Ideation** | `brainstorming`, `family-history-research` | `ship-learn-next` (Learning) |
| **Drafting** | `content-research-writer`, `internal-comms` | N/A |
| **Enhancement** | N/A | `image-enhancer` (Media) |
| **Formatting** | N/A | `docx`, `pptx` (Document Skills) |
| **Organization** | N/A | `tapestry` (Learning) |

**Workflow Gaps:** 
- No skills for peer review or collaborative editing (handled by Collaboration & Project Management category, see [Collaboration & Project Management](#2.8))
- No skills for version control of written content (use `git-pushing` from Collaboration category)
- No skills for translation or localization

Sources: [README.md:50-77]()

---

## Selection Criteria

When choosing which Writing & Research skill to use, consider the following decision matrix:

```mermaid
graph TD
    start["Need: Writing or Research Assistance"]
    
    web_extract{"Extracting content<br/>from web pages?"}
    structured_comm{"Creating corporate<br/>communications?"}
    ideation{"Need help structuring<br/>rough ideas?"}
    research_article{"Writing research-backed<br/>content with citations?"}
    genealogy_focus{"Genealogy research<br/>project?"}
    
    use_article["Use: article-extractor"]
    use_comms["Use: internal-comms"]
    use_brainstorm["Use: brainstorming"]
    use_content["Use: content-research-writer"]
    use_genealogy["Use: family-history-research"]
    none["Consider skills from<br/>other categories"]
    
    start --> web_extract
    web_extract -->|Yes| use_article
    web_extract -->|No| structured_comm
    
    structured_comm -->|Yes| use_comms
    structured_comm -->|No| ideation
    
    ideation -->|Yes| use_brainstorm
    ideation -->|No| research_article
    
    research_article -->|Yes| use_content
    research_article -->|No| genealogy_focus
    
    genealogy_focus -->|Yes| use_genealogy
    genealogy_focus -->|No| none
```

**Decision Factors:**
- **Content source:** Web pages → `article-extractor`; User input → `brainstorming`
- **Audience:** Corporate internal → `internal-comms`; Academic/research → `content-research-writer`
- **Stage:** Early ideation → `brainstorming`; Late-stage drafting → `content-research-writer` or `internal-comms`
- **Domain:** General → most skills; Genealogy → `family-history-research`

Sources: [README.md:51-55]()

---

## Limitations and Constraints

| Skill | Primary Limitations |
|-------|---------------------|
| `article-extractor` | • Requires publicly accessible web pages<br/>• May fail on JavaScript-heavy sites<br/>• No authentication support for paywalled content |
| `content-research-writer` | • Dependent on user providing research sources<br/>• Citation format may need manual adjustment<br/>• Iterative feedback requires multiple Claude interactions |
| `internal-comms` | • Generic corporate tone may need customization<br/>• No integration with email/Slack platforms<br/>• Requires user to define organizational context |
| `brainstorming` | • Requires user engagement to answer clarifying questions<br/>• May generate alternatives that are out of scope<br/>• No automated evaluation of ideas |
| `family-history-research` | • Planning-focused, does not perform actual research<br/>• No integration with genealogy databases<br/>• Requires domain knowledge to evaluate suggestions |

**General Constraints Across Category:**
- All skills require Claude AI interaction (no standalone executables)
- No skills provide multi-user collaboration features
- No skills handle version control or change tracking of written content
- Integration with external systems (CMS, email) requires manual copy-paste

Sources: [README.md:51-55]()

---

## Future Expansion Opportunities

Based on gaps in the current Writing & Research skill set, potential areas for community contribution include:

**Missing Capabilities:**
1. **Peer Review Automation:** Skill to simulate expert review of written content
2. **Multi-language Translation:** Skill to translate research content while preserving citations
3. **Content Optimization:** SEO and readability analysis for web content
4. **Academic Citation Standards:** Support for APA, MLA, Chicago formats in `content-research-writer`
5. **Collaborative Editing:** Track changes and comments integration
6. **Research Database Integration:** Direct API access to academic databases (PubMed, IEEE Xplore)

**Contribution Path:** Use `skill-creator` and `template-skill` (see [Utility & Automation](#2.10)) to develop new Writing & Research skills addressing these gaps.

Sources: [README.md:50-92]()

---

# Page: Learning & Knowledge

# Learning & Knowledge

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the **Learning & Knowledge** category, which contains 2 skills focused on knowledge management and iterative learning processes. These skills enable document interlinking, knowledge network construction, and feedback-driven prioritization. This category represents one of the smaller domains in the registry but addresses critical needs in knowledge capture and continuous improvement workflows.

For document creation and editing capabilities, see [Document Skills](#2.1). For research and writing workflows, see [Writing & Research](#2.5). For scientific research tooling, see [Scientific & Research Tools](#2.4).

**Sources:** [README.md:58-60]()

## Category Overview

The Learning & Knowledge category contains two complementary skills maintained in the `michalparkola/tapestry-skills-for-claude-code` repository:

| Skill | External Repository | Primary Function |
|-------|-------------------|------------------|
| `tapestry` | [michalparkola/tapestry-skills-for-claude-code/tree/main/tapestry](https://github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/tapestry) | Document interlinking and knowledge network construction |
| `ship-learn-next` | [michalparkola/tapestry-skills-for-claude-code/tree/main/ship-learn-next](https://github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/ship-learn-next) | Feedback-driven iteration and prioritization |

Both skills implement meta-cognitive patterns: `tapestry` builds connections between existing knowledge, while `ship-learn-next` determines what knowledge to acquire or build next based on feedback loops.

**Sources:** [README.md:59-60]()

## Skill Relationship Architecture

```mermaid
graph TB
    subgraph "External Repository"
        repo["michalparkola/tapestry-skills-for-claude-code"]
        tapestry_dir["tapestry/"]
        ship_dir["ship-learn-next/"]
        repo --> tapestry_dir
        repo --> ship_dir
    end
    
    subgraph "tapestry Skill"
        tapestry_skill["tapestry"]
        interlink["Document Interlinking"]
        summarize["Summarization"]
        network["Knowledge Network"]
        tapestry_skill --> interlink
        tapestry_skill --> summarize
        tapestry_skill --> network
    end
    
    subgraph "ship-learn-next Skill"
        ship_skill["ship-learn-next"]
        feedback["Feedback Loop Processing"]
        prioritize["Priority Determination"]
        iterate["Iteration Planning"]
        ship_skill --> feedback
        ship_skill --> prioritize
        ship_skill --> iterate
    end
    
    tapestry_dir -.->|"implements"| tapestry_skill
    ship_dir -.->|"implements"| ship_skill
    
    network -.->|"informs"| feedback
    iterate -.->|"generates new content for"| interlink
    
    style repo fill:#f9f9f9
    style tapestry_skill fill:#f9f9f9
    style ship_skill fill:#f9f9f9
```

**Sources:** [README.md:59-60]()

## tapestry: Knowledge Network Builder

### Functionality

The `tapestry` skill enables construction of interconnected knowledge networks from disparate documents. It performs three primary operations:

1. **Document Interlinking** - Identifies semantic relationships between documents and creates bidirectional links
2. **Summarization** - Generates concise summaries that preserve key concepts and relationships
3. **Network Construction** - Builds graph structures representing knowledge domains

### Integration Points

The `tapestry` skill integrates with multiple document processing skills:

```mermaid
graph LR
    subgraph "Input Sources"
        web["article-extractor"]
        youtube["youtube-transcript"]
        epub["claude-epub-skill"]
        pdf["pdf skill"]
        docx["docx skill"]
    end
    
    subgraph "tapestry Processing"
        extract["Content Extraction"]
        analyze["Semantic Analysis"]
        link["Relationship Mapping"]
        summarize["Summary Generation"]
        
        extract --> analyze
        analyze --> link
        link --> summarize
    end
    
    subgraph "Output Network"
        graph_nodes["Graph Nodes"]
        edges["Semantic Edges"]
        summaries["Node Summaries"]
        
        graph_nodes --- edges
        graph_nodes --- summaries
    end
    
    web --> extract
    youtube --> extract
    epub --> extract
    pdf --> extract
    docx --> extract
    
    summarize --> graph_nodes
    summarize --> summaries
    link --> edges
```

**Sources:** [README.md:59](), [README.md:51](), [README.md:65](), [README.md:68](), [README.md:19](), [README.md:18]()

### Repository Structure Mapping

The skill is hosted at the external repository path:
- Repository: `michalparkola/tapestry-skills-for-claude-code`
- Skill Directory: `tapestry/`
- Full Path: `github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/tapestry`

This skill shares its repository with other document processing utilities including `article-extractor` and `youtube-transcript`, suggesting a unified document ingestion and knowledge extraction ecosystem.

**Sources:** [README.md:59](), [README.md:51](), [README.md:65]()

## ship-learn-next: Feedback Loop Engine

### Functionality

The `ship-learn-next` skill implements an iterative decision-making framework for prioritizing learning and building activities. It operates on feedback data to determine optimal next actions.

Core capabilities:
- **Feedback Analysis** - Processes results from previous iterations
- **Priority Calculation** - Ranks potential next activities based on impact and dependencies
- **Iteration Planning** - Structures next learning or building cycle

### Feedback Loop Pattern

```mermaid
graph TB
    subgraph "Iteration Cycle"
        current_state["Current State"]
        action["Build/Learn Action"]
        outcome["Outcome/Feedback"]
        analysis["ship-learn-next Analysis"]
        next_priority["Next Priority"]
        
        current_state --> action
        action --> outcome
        outcome --> analysis
        analysis --> next_priority
        next_priority --> current_state
    end
    
    subgraph "Knowledge Integration"
        tapestry_network["tapestry Knowledge Network"]
        context["Contextual Knowledge"]
        
        tapestry_network --> context
        context --> analysis
        next_priority -.->|"new content"| tapestry_network
    end
    
    subgraph "External Workflows"
        dev_workflow["Development Workflow"]
        research_workflow["Research Workflow"]
        content_workflow["Content Workflow"]
        
        next_priority --> dev_workflow
        next_priority --> research_workflow
        next_priority --> content_workflow
    end
```

**Sources:** [README.md:60](), [README.md:59]()

### Decision Framework

The `ship-learn-next` skill evaluates multiple dimensions when determining next steps:

| Evaluation Dimension | Input Source | Output |
|---------------------|--------------|--------|
| Historical Performance | Previous iteration outcomes | Success/failure patterns |
| Knowledge Gaps | `tapestry` network analysis | Missing connections requiring learning |
| Dependency Resolution | Current project state | Prerequisite activities |
| Impact Assessment | Feedback quality metrics | Prioritized action list |

**Sources:** [README.md:60]()

## Cross-Category Integration

### Integration with Writing & Research

The Learning & Knowledge skills serve as meta-layers for the Writing & Research category:

```mermaid
graph TB
    subgraph "Research Phase"
        article_extract["article-extractor"]
        family_research["family-history-research"]
        research_writer["content-research-writer"]
    end
    
    subgraph "Knowledge Layer"
        tapestry_build["tapestry Network Building"]
        knowledge_graph["Knowledge Graph"]
    end
    
    subgraph "Iteration Layer"
        ship_evaluate["ship-learn-next Evaluation"]
        next_research["Next Research Topic"]
    end
    
    article_extract --> tapestry_build
    family_research --> tapestry_build
    research_writer --> tapestry_build
    
    tapestry_build --> knowledge_graph
    knowledge_graph --> ship_evaluate
    
    ship_evaluate --> next_research
    next_research -.->|"informs"| article_extract
    next_research -.->|"informs"| family_research
```

**Sources:** [README.md:51](), [README.md:55](), [README.md:52](), [README.md:59-60]()

### Integration with Scientific Research

For scientific workflows, these skills provide research direction and knowledge synthesis:

```mermaid
graph LR
    subgraph "Scientific Data Sources"
        sci_db["scientific-databases"]
        sci_packages["scientific-packages"]
        sci_integrations["scientific-integrations"]
    end
    
    subgraph "Knowledge Processing"
        tapestry_sci["tapestry Processing"]
        sci_network["Scientific Knowledge Network"]
    end
    
    subgraph "Research Planning"
        ship_sci["ship-learn-next"]
        next_experiment["Next Experiment Priority"]
        next_analysis["Next Analysis Priority"]
    end
    
    sci_db --> tapestry_sci
    sci_packages --> tapestry_sci
    sci_integrations --> tapestry_sci
    
    tapestry_sci --> sci_network
    sci_network --> ship_sci
    
    ship_sci --> next_experiment
    ship_sci --> next_analysis
```

**Sources:** [README.md:43-46](), [README.md:59-60]()

## Use Cases

### Case 1: Research Project Knowledge Base

A researcher uses `tapestry` to build a knowledge network from multiple paper sources:

1. Extract articles using `article-extractor` from [Writing & Research](#2.5)
2. Process PDFs using `pdf` skill from [Document Skills](#2.1)
3. Fetch video content via `youtube-transcript` from [Media & Content](#2.7)
4. Build interconnected network with `tapestry`
5. Use `ship-learn-next` to identify knowledge gaps and prioritize next papers to read

**Sources:** [README.md:59-60](), [README.md:51](), [README.md:19](), [README.md:65]()

### Case 2: Iterative Software Development

A development team uses `ship-learn-next` for continuous improvement:

1. Complete sprint using skills from [Development & Code Tools](#2.2)
2. Collect feedback from testing and deployment
3. Document lessons learned
4. Feed outcomes to `ship-learn-next` for next sprint prioritization
5. Use `tapestry` to link technical decisions across sprints

**Sources:** [README.md:60](), [README.md:25-32]()

### Case 3: Content Strategy Planning

A content creator builds a knowledge-driven content calendar:

1. Create content using `content-research-writer` from [Writing & Research](#2.5)
2. Build content relationship network with `tapestry`
3. Analyze audience feedback and engagement metrics
4. Use `ship-learn-next` to determine next content topics based on gaps and engagement
5. Repeat cycle with improved targeting

**Sources:** [README.md:52](), [README.md:59-60]()

## Repository and Maintenance

Both skills are maintained by the same contributor (michalparkola) in a unified repository:

| Property | Value |
|----------|-------|
| Repository Owner | michalparkola |
| Repository Name | tapestry-skills-for-claude-code |
| Base URL | github.com/michalparkola/tapestry-skills-for-claude-code |
| Related Skills | `article-extractor`, `youtube-transcript` |
| Skill Count | 4+ skills in same repository |

The repository appears to specialize in document ingestion and knowledge management workflows, providing a cohesive ecosystem of related capabilities.

**Sources:** [README.md:59-60](), [README.md:51](), [README.md:65]()

## Workflow Position

Within the three parallel workflow streams identified in the registry architecture:

```mermaid
graph TB
    subgraph "Development Workflow"
        dev["TDD → Implementation → Testing"]
        dev_feedback["Feedback Collection"]
        dev --> dev_feedback
    end
    
    subgraph "Scientific Workflow"
        sci["Data → Computation → Lab"]
        sci_doc["Documentation"]
        sci --> sci_doc
    end
    
    subgraph "Content Workflow"
        content["Research → Create → Enhance"]
        content_manage["Knowledge Management"]
        content --> content_manage
    end
    
    subgraph "Learning & Knowledge Meta-Layer"
        tapestry["tapestry Network Builder"]
        ship["ship-learn-next Prioritizer"]
        
        tapestry --> ship
    end
    
    dev_feedback --> tapestry
    sci_doc --> tapestry
    content_manage --> tapestry
    
    ship -.->|"next iteration"| dev
    ship -.->|"next experiment"| sci
    ship -.->|"next content"| content
```

The Learning & Knowledge skills function as a **meta-layer** that spans all three primary workflows, extracting patterns and informing future iterations.

**Sources:** [README.md:59-60]()

## Ecosystem Limitations

As one of the low-volume categories (2 skills), this domain has notable gaps:

| Missing Capability | Potential Impact |
|-------------------|------------------|
| Spaced repetition systems | Limited long-term retention tooling |
| Concept mapping tools | No visual knowledge structure generation |
| Learning analytics | No quantitative progress tracking |
| Multi-modal learning support | Text-only focus, no image/audio knowledge graphs |
| Collaborative knowledge bases | Single-user oriented |

These gaps represent opportunities for ecosystem expansion through contributions (see [Contributing to the Registry](#5)).

**Sources:** [README.md:58-60]()

---

# Page: Media & Content

# Media & Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the 4 media and content processing skills in the registry that enable Claude to work with multimedia formats: video transcripts, video downloads, image enhancement, and electronic book analysis. These skills provide capabilities for extracting information from YouTube videos, downloading media for offline use, improving image quality, and parsing EPUB format ebooks.

For text-based content creation and research workflows, see [Writing & Research](#2.5). For document format manipulation (PDF, DOCX, PPTX, XLSX), see [Document Skills](#2.1).

Sources: [README.md:64-68]()

## Skill Registry Overview

The registry links to 4 external repositories providing media processing capabilities:

| Skill | Repository | Primary Function | Format Support |
|-------|-----------|------------------|----------------|
| `youtube-transcript` | michalparkola/tapestry-skills-for-claude-code | Fetch video transcripts | YouTube |
| `video-downloader` | ComposioHQ/awesome-claude-skills | Download videos | YouTube, multiple platforms |
| `image-enhancer` | ComposioHQ/awesome-claude-skills | Improve image quality | Images, screenshots |
| `claude-epub-skill` | smerchek/claude-epub-skill | Parse ebook contents | EPUB format |

Sources: [README.md:64-68]()

## Architecture: Media Processing Pipeline

```mermaid
graph TB
    subgraph "Media & Content Skills"
        youtube_transcript["youtube-transcript<br/>(michalparkola/tapestry-skills-for-claude-code)"]
        video_downloader["video-downloader<br/>(ComposioHQ/awesome-claude-skills)"]
        image_enhancer["image-enhancer<br/>(ComposioHQ/awesome-claude-skills)"]
        epub_skill["claude-epub-skill<br/>(smerchek/claude-epub-skill)"]
    end
    
    subgraph "Input Sources"
        youtube["YouTube Videos"]
        video_platforms["Video Platforms"]
        images["Images/Screenshots"]
        epub_files["EPUB Files"]
    end
    
    subgraph "Processing Outputs"
        transcripts["Transcripts + Summaries"]
        downloaded_videos["Offline Video Files"]
        enhanced_images["Enhanced Images"]
        parsed_ebooks["Parsed Book Content"]
    end
    
    subgraph "Downstream Integration"
        research["Research Workflows"]
        content_creation["Content Creation"]
        knowledge_mgmt["Knowledge Management"]
    end
    
    youtube --> youtube_transcript
    youtube --> video_downloader
    video_platforms --> video_downloader
    images --> image_enhancer
    epub_files --> epub_skill
    
    youtube_transcript --> transcripts
    video_downloader --> downloaded_videos
    image_enhancer --> enhanced_images
    epub_skill --> parsed_ebooks
    
    transcripts --> research
    transcripts --> knowledge_mgmt
    enhanced_images --> content_creation
    parsed_ebooks --> research
    parsed_ebooks --> knowledge_mgmt
```

Sources: [README.md:64-68]()

## Video Processing Skills

### youtube-transcript

The `youtube-transcript` skill fetches transcripts from YouTube videos and prepares summaries. This skill is hosted in the `michalparkola/tapestry-skills-for-claude-code` repository under the `youtube-transcript` directory.

**Key Capabilities:**
- Extract full transcripts from YouTube videos
- Generate video summaries
- Process video metadata

**External Repository:** `github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/youtube-transcript`

Sources: [README.md:65]()

### video-downloader

The `video-downloader` skill downloads videos from YouTube and other platforms for offline viewing, editing, or archival purposes. Located in the `ComposioHQ/awesome-claude-skills` repository.

**Key Capabilities:**
- Download videos from multiple platforms
- Support offline viewing workflows
- Enable video archival
- Facilitate video editing pipelines

**External Repository:** `github.com/ComposioHQ/awesome-claude-skills/tree/master/video-downloader`

Sources: [README.md:66]()

## Image Processing Skills

### image-enhancer

The `image-enhancer` skill improves image quality with particular focus on screenshots. Hosted in the `ComposioHQ/awesome-claude-skills` repository.

**Key Capabilities:**
- Enhance image quality
- Optimize screenshots
- Improve visual clarity
- Process images for documentation

**External Repository:** `github.com/ComposioHQ/awesome-claude-skills/tree/master/image-enhancer`

Sources: [README.md:67]()

## Document Content Skills

### claude-epub-skill

The `claude-epub-skill` parses and analyzes EPUB ebook contents for querying or summarizing. Maintained in the `smerchek/claude-epub-skill` repository.

**Key Capabilities:**
- Parse EPUB file structure
- Extract ebook text content
- Analyze book metadata
- Query book contents
- Generate book summaries

**External Repository:** `github.com/smerchek/claude-epub-skill`

Sources: [README.md:68]()

## Registry-to-Repository Mapping

```mermaid
graph LR
    subgraph "README.md Registry"
        media_section["Media & Content Section<br/>(README.md:64-68)"]
        yt_entry["youtube-transcript link"]
        vd_entry["video-downloader link"]
        ie_entry["image-enhancer link"]
        epub_entry["claude-epub-skill link"]
    end
    
    subgraph "External Repository: michalparkola"
        tapestry_repo["tapestry-skills-for-claude-code"]
        yt_impl["youtube-transcript/<br/>implementation"]
    end
    
    subgraph "External Repository: ComposioHQ"
        composio_repo["awesome-claude-skills"]
        vd_impl["video-downloader/<br/>implementation"]
        ie_impl["image-enhancer/<br/>implementation"]
    end
    
    subgraph "External Repository: smerchek"
        epub_repo["claude-epub-skill"]
        epub_impl["EPUB parsing<br/>implementation"]
    end
    
    media_section --> yt_entry
    media_section --> vd_entry
    media_section --> ie_entry
    media_section --> epub_entry
    
    yt_entry -.->|links to| yt_impl
    vd_entry -.->|links to| vd_impl
    ie_entry -.->|links to| ie_impl
    epub_entry -.->|links to| epub_impl
    
    tapestry_repo --> yt_impl
    composio_repo --> vd_impl
    composio_repo --> ie_impl
    epub_repo --> epub_impl
```

Sources: [README.md:64-68]()

## Cross-Category Integration Patterns

Media & Content skills frequently integrate with other skill categories:

| Integration Pattern | Media Skill | Integrated Category | Use Case |
|---------------------|------------|---------------------|----------|
| **Research Pipeline** | `youtube-transcript` | Writing & Research ([2.5](#2.5)) | Extract video content for research articles |
| **Knowledge Building** | `youtube-transcript`, `claude-epub-skill` | Learning & Knowledge ([2.6](#2.6)) | Build knowledge networks from multimedia sources |
| **Content Production** | `image-enhancer` | Writing & Research ([2.5](#2.5)) | Enhance visuals for content creation |
| **Documentation** | `image-enhancer` | Document Skills ([2.1](#2.1)) | Improve screenshot quality for technical docs |
| **Archival Workflows** | `video-downloader` | Utility & Automation ([2.10](#2.10)) | Organize downloaded media files |

Sources: [README.md:64-68](), [README.md:50-56](), [README.md:58-60](), [README.md:87-91]()

## Workflow: Content Research with Media Skills

```mermaid
graph TB
    subgraph "Content Source Discovery"
        find_video["Identify YouTube Video"]
        find_book["Identify EPUB Book"]
        find_images["Gather Screenshots"]
    end
    
    subgraph "Media Extraction"
        yt_transcript["youtube-transcript<br/>Extract transcript"]
        yt_download["video-downloader<br/>Download for offline"]
        epub_parse["claude-epub-skill<br/>Parse book"]
        img_enhance["image-enhancer<br/>Improve quality"]
    end
    
    subgraph "Content Processing"
        summarize["Generate Summaries"]
        analyze["Analyze Content"]
        interlink["Create Knowledge Links"]
    end
    
    subgraph "Output Generation"
        research_doc["Research Document"]
        knowledge_network["Knowledge Network"]
        enhanced_content["Enhanced Content"]
    end
    
    find_video --> yt_transcript
    find_video --> yt_download
    find_book --> epub_parse
    find_images --> img_enhance
    
    yt_transcript --> summarize
    epub_parse --> summarize
    
    summarize --> analyze
    analyze --> interlink
    
    interlink --> research_doc
    interlink --> knowledge_network
    img_enhance --> enhanced_content
```

Sources: [README.md:64-68]()

## Repository Distribution

The 4 media skills are distributed across 3 external repository organizations:

**michalparkola/tapestry-skills-for-claude-code:**
- `youtube-transcript` - Video transcript extraction

**ComposioHQ/awesome-claude-skills:**
- `video-downloader` - Multi-platform video downloads
- `image-enhancer` - Image quality improvement

**smerchek/claude-epub-skill:**
- `claude-epub-skill` - EPUB book parsing

This distribution reflects specialization: the Tapestry collection focuses on knowledge management workflows (including video transcript integration), ComposioHQ provides utility automation tools (including media downloads and enhancement), and individual contributors provide format-specific parsers (EPUB).

Sources: [README.md:64-68]()

## Implementation Access Pattern

All media skills follow the registry's hub-and-spoke architecture:

1. **Discovery:** Users browse [README.md:64-68]() to find relevant media skills
2. **Navigation:** Click external repository links to access implementation code
3. **Integration:** Clone/download skill from external repository
4. **Usage:** Integrate skill with Claude according to repository instructions

The registry itself contains no executable code - it serves purely as a directory service for discovering and accessing externally-hosted skill implementations.

Sources: [README.md:1-106]()

## Use Cases by Media Type

| Media Type | Skills Available | Common Workflows |
|------------|------------------|------------------|
| **YouTube Videos** | `youtube-transcript`, `video-downloader` | Research extraction, content archival, transcript analysis |
| **General Videos** | `video-downloader` | Multi-platform downloads, offline viewing |
| **Images** | `image-enhancer` | Documentation screenshots, visual content improvement |
| **Ebooks** | `claude-epub-skill` | Book analysis, content querying, summarization |

Sources: [README.md:64-68]()

## Related Skill Categories

Media & Content skills complement other categories in content workflows:

- **[Writing & Research](#2.5):** Media skills provide source material (video transcripts, book content) for research writing
- **[Learning & Knowledge](#2.6):** `tapestry` skill can interlink content extracted by `youtube-transcript` and `claude-epub-skill`
- **[Document Skills](#2.1):** Enhanced images from `image-enhancer` can be incorporated into DOCX, PDF, or PPTX documents
- **[Utility & Automation](#2.10):** File organization skills can manage downloaded videos and processed media files

Sources: [README.md:64-68](), [README.md:50-60](), [README.md:17-21](), [README.md:87-91]()

---

# Page: Collaboration & Project Management

# Collaboration & Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the 4 skills in the Collaboration & Project Management category, which facilitate team-based software development workflows. These skills automate common collaboration tasks including version control operations, code review processes, test failure resolution, and meeting analysis.

For development lifecycle tools (TDD, debugging, artifacts), see [Development & Code Tools](#2.2). For broader workflow patterns that incorporate these collaboration skills, see [Development Workflow](#4.1).

**Sources:** [README.md:72-76]()

---

## Skill Inventory

The Collaboration & Project Management category contains 4 skills distributed across two primary domains:

| Skill | External Repository | Primary Function |
|-------|-------------------|------------------|
| `git-pushing` | github.com/mhattingpete/claude-skills-marketplace | Automate git operations and repository interactions |
| `review-implementing` | github.com/mhattingpete/claude-skills-marketplace | Evaluate code implementation plans and align with specs |
| `test-fixing` | github.com/mhattingpete/claude-skills-marketplace | Detect failing tests and propose patches or fixes |
| `meeting-insights-analyzer` | github.com/ComposioHQ/awesome-claude-skills | Transform meeting transcripts into actionable insights |

**Sources:** [README.md:73-76]()

---

## Skill Architecture

The following diagram maps registry entries to their external implementation locations, showing the organizational structure of collaboration skills:

```mermaid
graph TB
    subgraph Registry["README.md Registry"]
        section["Collaboration & Project Management<br/>Lines 72-76"]
    end
    
    subgraph EngineeringWorkflow["mhattingpete/claude-skills-marketplace<br/>engineering-workflow-plugin"]
        git_push["git-pushing/<br/>Skill Implementation"]
        review_impl["review-implementing/<br/>Skill Implementation"]
        test_fix["test-fixing/<br/>Skill Implementation"]
    end
    
    subgraph ComposioRepo["ComposioHQ/awesome-claude-skills"]
        meeting_insights["meeting-insights-analyzer/<br/>Skill Implementation"]
    end
    
    section -->|"Line 73: github.com/mhattingpete/.../git-pushing"| git_push
    section -->|"Line 74: github.com/mhattingpete/.../review-implementing"| review_impl
    section -->|"Line 75: github.com/mhattingpete/.../test-fixing"| test_fix
    section -->|"Line 76: github.com/ComposioHQ/.../meeting-insights-analyzer"| meeting_insights
    
    git_push -.->|"Part of"| EngineeringWorkflow
    review_impl -.->|"Part of"| EngineeringWorkflow
    test_fix -.->|"Part of"| EngineeringWorkflow
```

**Key Observations:**
- 3 of 4 skills originate from a single cohesive collection: `engineering-workflow-plugin` within the `mhattingpete/claude-skills-marketplace` repository
- These three skills (git-pushing, review-implementing, test-fixing) form an integrated workflow plugin designed to work together
- `meeting-insights-analyzer` is independently maintained in the ComposioHQ collection
- The registry [README.md:72-76]() serves as a discovery layer for these distributed implementations

**Sources:** [README.md:73-76]()

---

## Git Operations: git-pushing

The `git-pushing` skill automates version control operations and repository interactions. It handles the mechanical aspects of pushing code changes to remote repositories.

### Capabilities

- Automated git command execution
- Repository state validation before operations
- Remote interaction handling
- Branch and commit management

### Typical Use Cases

1. **Automated Push Workflows:** Execute git push operations after code changes
2. **Repository Synchronization:** Keep local and remote branches in sync
3. **Integration with CI/CD:** Trigger repository updates that initiate automated pipelines

### Integration Points

This skill typically operates downstream from development activities and upstream from review processes. It bridges the gap between local development work and team-visible repository state.

**Sources:** [README.md:73]()

---

## Code Review: review-implementing

The `review-implementing` skill evaluates code implementation plans and ensures alignment with specifications. It automates portions of the code review process by checking whether implementations match intended designs.

### Capabilities

- Implementation plan analysis
- Specification alignment verification
- Code-to-design mapping
- Review checklist generation

### Typical Use Cases

1. **Pre-Review Validation:** Verify implementation matches plan before requesting human review
2. **Specification Compliance:** Check that code adheres to documented requirements
3. **Architecture Alignment:** Ensure implementation follows established patterns

### Integration Points

This skill operates between implementation completion and formal code review. It can be used with `test-driven-development` from [Development & Code Tools](#2.2) to ensure both tests and implementation align with specifications.

**Sources:** [README.md:74]()

---

## Test Failure Resolution: test-fixing

The `test-fixing` skill detects failing tests and proposes patches or fixes. It automates the diagnosis and resolution of test failures in continuous integration environments.

### Capabilities

- Test failure detection and analysis
- Root cause identification for test failures
- Patch generation for failing tests
- Fix proposal with rationale

### Typical Use Cases

1. **CI/CD Pipeline Recovery:** Automatically diagnose and fix broken builds
2. **Flaky Test Resolution:** Identify and stabilize intermittent test failures
3. **Regression Analysis:** Understand why previously passing tests now fail

### Integration Points

This skill complements `systematic-debugging` and `root-cause-tracing` from other categories ([Security & Web Testing](#2.9) and [Data & Analysis](#2.3) respectively). It specifically targets test suite failures rather than general application bugs.

**Sources:** [README.md:75]()

---

## Meeting Analysis: meeting-insights-analyzer

The `meeting-insights-analyzer` skill transforms meeting transcripts into actionable insights about communication patterns. Unlike the engineering-focused skills above, it addresses organizational communication analysis.

### Capabilities

- Transcript parsing and analysis
- Communication pattern identification
- Action item extraction
- Insight generation from discussion content

### Typical Use Cases

1. **Post-Meeting Summaries:** Generate structured summaries with action items
2. **Communication Analytics:** Identify patterns in team discussions
3. **Decision Documentation:** Extract and document decisions made during meetings

### Integration Points

This skill operates independently from the code-focused collaboration skills. Its output may inform project planning but does not directly interface with version control or testing workflows.

**Sources:** [README.md:76]()

---

## Workflow Integration Patterns

The following diagram illustrates how collaboration skills integrate into a typical development workflow:

```mermaid
graph LR
    subgraph Development["Development Phase"]
        implement["Code Implementation"]
        local_test["Local Testing"]
    end
    
    subgraph VersionControl["Version Control"]
        git_push_skill["git-pushing<br/>README.md:73"]
        repo_state["Remote Repository<br/>Updated"]
    end
    
    subgraph Review["Review Phase"]
        review_impl_skill["review-implementing<br/>README.md:74"]
        spec_check["Specification<br/>Alignment Check"]
        human_review["Human Code Review"]
    end
    
    subgraph Testing["Continuous Integration"]
        ci_run["CI Pipeline Execution"]
        test_fix_skill["test-fixing<br/>README.md:75"]
        tests_pass["Tests Pass"]
    end
    
    subgraph Communication["Team Communication"]
        meetings["Team Meetings"]
        meeting_insights_skill["meeting-insights-analyzer<br/>README.md:76"]
        insights["Communication<br/>Insights & Actions"]
    end
    
    implement --> local_test
    local_test --> git_push_skill
    git_push_skill --> repo_state
    
    repo_state --> review_impl_skill
    review_impl_skill --> spec_check
    spec_check --> human_review
    
    repo_state --> ci_run
    ci_run -->|"Failures Detected"| test_fix_skill
    test_fix_skill --> tests_pass
    
    meetings --> meeting_insights_skill
    meeting_insights_skill --> insights
    insights -.->|"Informs"| implement
```

**Workflow Description:**

1. **Development to Version Control:** After local implementation and testing, `git-pushing` automates repository operations
2. **Version Control to Review:** Changes in the repository trigger `review-implementing` to validate specification alignment before human review
3. **Parallel CI Path:** Repository updates also trigger CI pipelines; `test-fixing` intervenes when tests fail
4. **Independent Communication Loop:** `meeting-insights-analyzer` operates separately, processing meeting transcripts and feeding insights back to development planning

**Sources:** [README.md:73-76]()

---

## Relationship to Other Skill Categories

### Coordination with Development Tools

The collaboration skills in this category work in tandem with skills from [Development & Code Tools](#2.2):

| Collaboration Skill | Related Development Tool | Integration Pattern |
|-------------------|------------------------|-------------------|
| `git-pushing` | `using-git-worktrees` | Git operations across isolated worktrees |
| `review-implementing` | `test-driven-development` | Align implementation with TDD-generated specs |
| `test-fixing` | `systematic-debugging` | Test failure analysis feeds into broader debugging |

### Coordination with Security & Testing

Skills from [Security & Web Testing](#2.9) extend the testing capabilities:

- `test-fixing` resolves failures detected by `webapp-testing` (Playwright-based tests)
- `systematic-debugging` provides deeper analysis when `test-fixing` encounters complex failures

### Cross-Category Workflow Example

```mermaid
graph TB
    subgraph CategoryDevCode["Development & Code Tools<br/>Category 2.2"]
        tdd["test-driven-development<br/>README.md:27"]
        worktrees["using-git-worktrees<br/>README.md:28"]
    end
    
    subgraph CategoryCollab["Collaboration & Project Management<br/>Category 2.8"]
        review["review-implementing<br/>README.md:74"]
        git_push["git-pushing<br/>README.md:73"]
        test_fix["test-fixing<br/>README.md:75"]
    end
    
    subgraph CategorySecurity["Security & Web Testing<br/>Category 2.9"]
        webapp["webapp-testing<br/>README.md:82"]
        debug["systematic-debugging<br/>README.md:83"]
    end
    
    tdd -->|"Generate specs"| review
    worktrees -->|"Isolated branches"| git_push
    git_push -->|"Push triggers CI"| webapp
    webapp -->|"Test failures"| test_fix
    test_fix -->|"Complex issues"| debug
    review -->|"Validation passes"| git_push
```

**Integration Flow:**
1. `test-driven-development` generates specifications that `review-implementing` validates
2. `using-git-worktrees` creates isolated branches that `git-pushing` synchronizes
3. `git-pushing` triggers CI pipelines running `webapp-testing`
4. Test failures from `webapp-testing` are addressed by `test-fixing`
5. Complex issues escalate from `test-fixing` to `systematic-debugging`

**Sources:** [README.md:27-28](), [README.md:73-75](), [README.md:82-83]()

---

## Engineering Workflow Plugin Analysis

Three of the four collaboration skills originate from the `engineering-workflow-plugin` within the `mhattingpete/claude-skills-marketplace` repository. This cohesive collection indicates intentional design for integrated workflows.

### Plugin Architecture

```mermaid
graph TB
    subgraph PluginRepo["mhattingpete/claude-skills-marketplace"]
        subgraph Plugin["engineering-workflow-plugin/"]
            skills_dir["skills/"]
            
            subgraph SkillImplementations["Individual Skills"]
                git_dir["git-pushing/<br/>README.md:73"]
                review_dir["review-implementing/<br/>README.md:74"]
                test_dir["test-fixing/<br/>README.md:75"]
            end
            
            skills_dir --> git_dir
            skills_dir --> review_dir
            skills_dir --> test_dir
        end
    end
    
    subgraph Registry["BehiSecc/awesome-claude-skills"]
        readme_collab["README.md:72-76<br/>Collaboration & Project Management"]
    end
    
    readme_collab -.->|"Links to"| git_dir
    readme_collab -.->|"Links to"| review_dir
    readme_collab -.->|"Links to"| test_dir
```

### Design Implications

The plugin structure suggests:
1. **Sequential Workflow:** Skills designed to be used in sequence (push → review → test)
2. **Shared Context:** Likely share common configuration or state
3. **Cohesive Tooling:** Part of a broader engineering workflow automation system

This contrasts with `meeting-insights-analyzer`, which is independently maintained and addresses a separate concern (communication analysis vs. code workflow automation).

**Sources:** [README.md:73-75]()

---

## Comparison with Other Registries

The registry documents two distinct sources for collaboration skills:

### mhattingpete Engineering Focus

The `mhattingpete/claude-skills-marketplace` repository provides:
- Code-centric workflow automation
- Git and testing integration
- Sequential process support

### ComposioHQ Utility Focus

The `ComposioHQ/awesome-claude-skills` repository provides:
- Communication and meeting analysis
- Standalone utility tools
- Broader organizational concerns

This dual-source structure reflects the registry's role as an aggregation layer across multiple external collections, as described in [Repository Ecosystem](#3).

**Sources:** [README.md:73-76]()

---

## Usage Recommendations

### When to Use Collaboration Skills

| Scenario | Recommended Skill(s) | Rationale |
|----------|---------------------|-----------|
| Pushing completed work | `git-pushing` | Automates repository synchronization |
| Pre-review validation | `review-implementing` | Catches spec misalignment early |
| CI failures after merge | `test-fixing` | Rapid diagnosis and fix proposals |
| Post-meeting action items | `meeting-insights-analyzer` | Extracts decisions and tasks |
| Cross-branch development | `git-pushing` + `using-git-worktrees` | Coordinates isolated workspaces |

### Workflow Sequences

**Complete Development Cycle:**
1. Implement with `test-driven-development` (category [2.2](#2.2))
2. Validate with `review-implementing` ([README.md:74]())
3. Push with `git-pushing` ([README.md:73]())
4. Address CI failures with `test-fixing` ([README.md:75]())
5. Debug complex issues with `systematic-debugging` (category [2.9](#2.9))

**Team Communication Cycle:**
1. Record team meeting
2. Analyze with `meeting-insights-analyzer` ([README.md:76]())
3. Extract action items
4. Feed into development planning

**Sources:** [README.md:73-76]()

---

## Summary

The Collaboration & Project Management category provides 4 skills split between two functional domains:

1. **Engineering Workflow (3 skills):** Git operations, review validation, test fixing
2. **Communication Analysis (1 skill):** Meeting transcript analysis

The engineering workflow skills form a cohesive plugin designed for sequential use, while the communication skill addresses organizational-level concerns. Together, these skills automate routine collaboration tasks in software development teams.

For skill implementation details, users must follow the external links at [README.md:73-76]() to the respective GitHub repositories where actual code resides.

**Sources:** [README.md:72-76]()

---

# Page: Security & Web Testing

# Security & Web Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the **Security & Web Testing** category, which contains 4 skills that provide vulnerability assessment, defensive security practices, web application testing automation, and systematic debugging methodologies. These skills enable comprehensive security validation and quality assurance workflows for web applications and systems.

This category focuses on proactive security testing and reactive debugging. For development-focused testing like TDD and PICT combinatorial testing, see [Development & Code Tools](#2.2). For data analysis and root cause tracing, see [Data & Analysis](#2.3).

**Sources:** [README.md:79-84]()

## Category Overview

The Security & Web Testing category is distributed across three external repository sources:

| Skill | Repository | Primary Function |
|-------|-----------|------------------|
| `ffuf_claude_skill` | github.com/jthack/ffuf_claude_skill | Web fuzzing and vulnerability scanning |
| `defense-in-depth` | github.com/obra/superpowers | Multi-layered security testing strategies |
| `webapp-testing` | github.com/anthropics/skills | Playwright-based browser automation |
| `systematic-debugging` | github.com/obra/superpowers | Structured bug diagnosis methodology |

This category contains 4 skills, placing it in the mid-range of category sizes. It represents a complete security testing pipeline from fuzzing (offensive testing) through defensive validation to debugging failures when issues are discovered.

**Sources:** [README.md:79-84]()

## Security Testing Architecture

```mermaid
graph TB
    subgraph "README.md:79-84"
        security_category["🛡 Security & Web Testing<br/>Category Section"]
    end
    
    subgraph "Offensive Testing"
        ffuf["ffuf_claude_skill<br/>github.com/jthack/ffuf_claude_skill"]
        ffuf_desc["FFUF fuzzing integration<br/>Vulnerability analysis"]
    end
    
    subgraph "Defensive Testing"
        defense["defense-in-depth<br/>github.com/obra/superpowers"]
        defense_desc["Multi-layered testing<br/>Security best practices"]
    end
    
    subgraph "Functional Testing"
        playwright["webapp-testing<br/>github.com/anthropics/skills"]
        playwright_desc["Playwright toolkit<br/>Browser automation"]
    end
    
    subgraph "Diagnosis"
        debug["systematic-debugging<br/>github.com/obra/superpowers"]
        debug_desc["Bug diagnosis<br/>Before proposing fixes"]
    end
    
    security_category --> ffuf
    security_category --> defense
    security_category --> playwright
    security_category --> debug
    
    ffuf --> ffuf_desc
    defense --> defense_desc
    playwright --> playwright_desc
    debug --> debug_desc
    
    ffuf_desc -.->|"finds vulnerabilities"| debug
    playwright_desc -.->|"test failures"| debug
    defense_desc -.->|"validates layers"| playwright_desc
```

**Diagram: Security Testing Skill Distribution**

This diagram shows how the four skills map from the README.md category section to their external repository locations and primary functions. The dotted arrows indicate workflow relationships where one skill's outputs feed into another's inputs.

**Sources:** [README.md:79-84]()

## Testing Workflow Integration

```mermaid
graph LR
    subgraph "Discovery Phase"
        ffuf_skill["ffuf_claude_skill"]
        scan["Web fuzzing scan<br/>Parameter testing"]
    end
    
    subgraph "Validation Phase"
        defense_skill["defense-in-depth"]
        layers["Layer 1: Input validation<br/>Layer 2: Authentication<br/>Layer 3: Authorization<br/>Layer N: Output encoding"]
    end
    
    subgraph "Automation Phase"
        webapp_skill["webapp-testing"]
        playwright_tests["Playwright test suite<br/>Browser interactions<br/>Assertion validation"]
    end
    
    subgraph "Resolution Phase"
        debug_skill["systematic-debugging"]
        investigation["Root cause analysis<br/>Hypothesis testing<br/>Fix validation"]
    end
    
    ffuf_skill --> scan
    scan --> defense_skill
    defense_skill --> layers
    layers --> webapp_skill
    webapp_skill --> playwright_tests
    
    playwright_tests -.->|"test failure"| debug_skill
    scan -.->|"vulnerability found"| debug_skill
    
    debug_skill --> investigation
    investigation -.->|"patch ready"| webapp_skill
```

**Diagram: Security Testing Pipeline Flow**

This diagram illustrates how the four skills form a complete testing lifecycle. The solid arrows represent the typical forward flow through discovery, validation, and automation. The dotted arrows show feedback loops when issues are detected.

**Sources:** [README.md:79-84]()

## Skill Details

### ffuf_claude_skill

**Location:** github.com/jthack/ffuf_claude_skill  
**Repository Type:** Individual contributor  
**Primary Function:** Web application fuzzing and vulnerability analysis

This skill integrates Claude with FFUF (Fuzz Faster U Fool), a high-performance web fuzzing tool. It enables:

- HTTP parameter fuzzing to discover hidden endpoints
- Directory and file enumeration
- Virtual host discovery
- POST data fuzzing
- Automated analysis of FFUF output for security implications

**Use Case Pattern:**
1. User provides target URL and fuzzing parameters
2. Skill executes FFUF with appropriate wordlists
3. Claude analyzes results to identify potential vulnerabilities
4. Output includes prioritized findings with exploitation context

**Integration Points:**
- Feeds discovered vulnerabilities to `systematic-debugging` for investigation
- Complements `defense-in-depth` by identifying gaps in security layers
- Can trigger `webapp-testing` automation for confirmed vulnerabilities

**Sources:** [README.md:80]()

### defense-in-depth

**Location:** github.com/obra/superpowers/blob/main/skills/defense-in-depth  
**Repository Type:** Community hub (obra/superpowers)  
**Primary Function:** Multi-layered security testing framework

This skill implements defense-in-depth principles by guiding the creation of security test suites that validate multiple layers of protection. It enforces:

- Input validation at all entry points
- Authentication mechanism testing
- Authorization boundary verification
- Session management security
- Output encoding and sanitization
- Error handling and information disclosure prevention

**Use Case Pattern:**
1. User describes application security requirements
2. Skill identifies security layers to implement
3. For each layer, generates test scenarios
4. Validates that failures in one layer are caught by subsequent layers

**Integration Points:**
- Uses `webapp-testing` to execute layer validation tests
- Coordinates with `systematic-debugging` when layer breaches occur
- Validates findings from `ffuf_claude_skill` against defense layers

**Sources:** [README.md:81]()

### webapp-testing

**Location:** github.com/anthropics/skills/tree/main/webapp-testing  
**Repository Type:** Official Anthropic  
**Primary Function:** Playwright-based web application testing automation

This is an official Anthropic skill that provides a comprehensive toolkit for local web application testing using Playwright. Capabilities include:

- Browser automation (Chromium, Firefox, WebKit)
- Element interaction (clicks, form fills, navigation)
- Assertion validation (text content, visibility, network requests)
- Screenshot capture for visual verification
- Network request interception and mocking
- Test scenario recording and playback

**Use Case Pattern:**
1. User describes desired web application interaction
2. Skill generates Playwright test code
3. Test executes against local or accessible web application
4. Results include pass/fail status, screenshots, and logs

**Integration Points:**
- Executes test scenarios from `defense-in-depth` security layers
- Automates vulnerability verification from `ffuf_claude_skill` findings
- Triggers `systematic-debugging` when tests fail unexpectedly

**Technical Implementation:**
The skill provides a Playwright environment preconfigured with common selectors, wait strategies, and assertion patterns. It abstracts browser automation complexity while preserving fine-grained control when needed.

**Sources:** [README.md:82]()

### systematic-debugging

**Location:** github.com/obra/superpowers/blob/main/skills/systematic-debugging  
**Repository Type:** Community hub (obra/superpowers)  
**Primary Function:** Structured debugging methodology before proposing fixes

This skill implements a disciplined approach to debugging that prevents premature fix attempts. The methodology includes:

- Symptom documentation (what, when, where)
- Hypothesis generation (multiple potential causes)
- Evidence collection (logs, traces, reproducers)
- Hypothesis testing (one at a time)
- Root cause identification
- Fix validation strategy

**Use Case Pattern:**
1. User encounters bug, test failure, or unexpected behavior
2. Skill prompts for symptom description without assumptions
3. Multiple hypotheses are generated
4. Evidence is collected to test each hypothesis
5. Root cause is confirmed before fix is proposed
6. Fix includes validation test to prevent regression

**Integration Points:**
- Entry point for all failures from other security skills
- Works with `root-cause-tracing` from Data & Analysis category for deep stack traces
- Coordinates with `test-fixing` from Collaboration & Project Management for CI/CD failures

**Key Principle:** This skill enforces "understand before fixing" to prevent Band-Aid solutions that mask underlying issues.

**Sources:** [README.md:83]()

## Cross-Domain Security Integration

```mermaid
graph TB
    subgraph "Development Workflow (2.2)"
        tdd["test-driven-development"]
        git_worktree["using-git-worktrees"]
    end
    
    subgraph "Security & Web Testing (2.9)"
        ffuf["ffuf_claude_skill"]
        defense["defense-in-depth"]
        webapp["webapp-testing"]
        debug["systematic-debugging"]
    end
    
    subgraph "Data & Analysis (2.3)"
        root_cause["root-cause-tracing"]
    end
    
    subgraph "Collaboration (2.8)"
        test_fixing["test-fixing"]
    end
    
    tdd -.->|"generates tests"| webapp
    webapp -.->|"test failures"| debug
    ffuf -.->|"vulnerability found"| defense
    defense -.->|"layer validation"| webapp
    
    debug --> root_cause
    debug --> test_fixing
    
    git_worktree -.->|"isolated environment"| ffuf
    git_worktree -.->|"isolated environment"| webapp
```

**Diagram: Security Skills in Development Lifecycle**

This diagram shows how security testing skills integrate with skills from other categories. The Development Workflow feeds test requirements into security validation, while Data & Analysis and Collaboration skills receive debugging outputs.

**Sources:** [README.md:25-33](), [README.md:36-38](), [README.md:72-76](), [README.md:79-84]()

## Repository Distribution Analysis

| Repository | Skills Hosted | Category Focus |
|-----------|---------------|----------------|
| github.com/anthropics/skills | webapp-testing | Official baseline Playwright toolkit |
| github.com/obra/superpowers | defense-in-depth, systematic-debugging | Community methodologies and frameworks |
| github.com/jthack/ffuf_claude_skill | ffuf_claude_skill | Individual specialized tool integration |

The Security & Web Testing category exhibits the typical **multi-tier repository structure** of the awesome-claude-skills ecosystem:

1. **Official Tier:** Anthropic provides the foundational `webapp-testing` skill with Playwright automation
2. **Community Hub Tier:** obra/superpowers contributes methodological frameworks (`defense-in-depth`, `systematic-debugging`)
3. **Individual Tier:** Specialized tools like FFUF integration from domain experts

This distribution ensures that core automation capabilities come from official sources, while advanced techniques and specialized integrations come from community expertise.

**Sources:** [README.md:79-84]()

## Common Security Testing Scenarios

### Scenario 1: New Feature Security Validation

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Defense as defense-in-depth
    participant Webapp as webapp-testing
    participant Debug as systematic-debugging
    
    Dev->>Defense: "Validate login form security"
    Defense->>Defense: Identify security layers:<br/>1. Input validation<br/>2. Rate limiting<br/>3. Password hashing<br/>4. Session management
    Defense->>Webapp: Generate test suite for each layer
    Webapp->>Webapp: Execute Playwright tests
    alt Tests Pass
        Webapp->>Dev: All layers validated
    else Tests Fail
        Webapp->>Debug: Test failure at Layer 2 (rate limiting)
        Debug->>Debug: Hypothesis: Rate limit not configured
        Debug->>Dev: Root cause + fix recommendation
    end
```

**Diagram: Security Validation Sequence**

This sequence diagram shows a typical workflow where defense-in-depth identifies security layers, webapp-testing validates them, and systematic-debugging handles any failures.

**Sources:** [README.md:79-84]()

### Scenario 2: Vulnerability Discovery to Remediation

```mermaid
graph LR
    Start["Developer runs security scan"]
    FFUF["ffuf_claude_skill<br/>Fuzzes /api/* endpoints"]
    Analysis["Claude analyzes results:<br/>- 200 OK on /api/admin/users<br/>- No auth required"]
    
    Defense["defense-in-depth<br/>Check auth layer exists"]
    Webapp["webapp-testing<br/>Write test: /api/admin/users<br/>returns 401 without token"]
    
    Fail["Test fails<br/>(returns 200)"]
    Debug["systematic-debugging<br/>Hypothesis: Missing auth middleware"]
    
    Fix["Apply auth middleware"]
    Retest["webapp-testing<br/>Re-run test"]
    Pass["Test passes<br/>(returns 401)"]
    
    Start --> FFUF
    FFUF --> Analysis
    Analysis --> Defense
    Defense --> Webapp
    Webapp --> Fail
    Fail --> Debug
    Debug --> Fix
    Fix --> Retest
    Retest --> Pass
```

**Diagram: Vulnerability Remediation Flow**

This flow diagram demonstrates the complete cycle from fuzzing discovery through systematic debugging to validated fix. Each skill plays a specific role in the security lifecycle.

**Sources:** [README.md:79-84]()

## Skill Selection Guide

| User Goal | Recommended Skill | Reason |
|-----------|------------------|--------|
| Discover hidden endpoints | `ffuf_claude_skill` | Automated fuzzing with intelligent wordlists |
| Design security test strategy | `defense-in-depth` | Multi-layer framework ensures comprehensive coverage |
| Automate web UI/API testing | `webapp-testing` | Official Playwright toolkit with assertion support |
| Diagnose test failure | `systematic-debugging` | Prevents premature fixes through structured investigation |
| Validate authentication | `defense-in-depth` + `webapp-testing` | Defense identifies auth layer, webapp-testing validates it |
| Security regression testing | `webapp-testing` | Automates security test suite execution |

**Sources:** [README.md:79-84]()

## Limitations and Complementary Skills

The Security & Web Testing category has specific scope limitations:

**Not Covered:**
- Static code analysis (consider adding SAST tool integrations)
- Container/infrastructure security scanning
- Dependency vulnerability scanning
- Penetration testing beyond web fuzzing

**Complementary Skills from Other Categories:**
- `root-cause-tracing` (Data & Analysis): Deep stack trace analysis for complex security bugs
- `test-driven-development` (Development & Code): Write security tests before implementing features
- `test-fixing` (Collaboration): Handle security test failures in CI/CD pipelines
- `systematic-debugging` (this category): General debugging methodology applicable beyond security

**Sources:** [README.md:79-84](), [README.md:36-38](), [README.md:25-33](), [README.md:72-76]()

## Integration with Development Workflow

Security skills integrate at multiple points in the development lifecycle:

**Pre-Implementation:**
1. `defense-in-depth` identifies required security layers
2. `test-driven-development` creates security test cases
3. `webapp-testing` implements tests in Playwright

**During Implementation:**
1. `using-git-worktrees` provides isolated test environments
2. `webapp-testing` runs security tests continuously

**Post-Implementation:**
1. `ffuf_claude_skill` performs exploratory security testing
2. `systematic-debugging` investigates any findings
3. `test-fixing` handles CI/CD security test failures

This integration ensures security is validated throughout development rather than as an afterthought.

**Sources:** [README.md:25-33](), [README.md:79-84](), [README.md:72-76]()

## External Repository Structure

All four skills in this category are hosted externally. The registry entry in README.md provides:

1. **Skill identifier:** Exact name for reference (e.g., `ffuf_claude_skill`)
2. **Repository link:** Full GitHub URL to skill implementation
3. **Description:** One-line summary of functionality
4. **Usage context:** When/how to apply the skill

Users must navigate to the external repository to:
- Clone skill implementation files
- Read detailed documentation
- Access example usage and configuration
- Report issues or contribute improvements

The registry serves as a **discovery layer** only—it does not contain executable code or detailed configuration instructions.

**Sources:** [README.md:79-84]()

---

# Page: Utility & Automation

# Utility & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document covers the **Utility & Automation** category, which contains 4 skills that fall into two distinct subcategories: general-purpose automation utilities for file management and document processing, and meta-tools that enable the creation of new skills. The meta-tools are particularly significant because they create a self-referential feedback loop where the registry documents tools that facilitate adding new entries to itself.

For information about development automation workflows, see [Development & Code Tools](#2.2). For collaboration and project management automation, see [Collaboration & Project Management](#2.8). For the contribution process that uses these meta-tools, see [Contributing to the Registry](#5).

**Sources:** [README.md:87-91](), [README.md:1-13]()

---

## Category Structure in Registry

The Utility & Automation section is defined in the registry as a markdown section with 4 skill entries, split between automation utilities and meta-tools.

### Registry Entry Structure

```mermaid
graph TB
    section["## 🔧 Utility & Automation<br/>[README.md:87]"]
    
    subgraph "General Automation"
        file_org["file-organizer<br/>[README.md:88]<br/>ComposioHQ repository"]
        invoice_org["invoice-organizer<br/>[README.md:89]<br/>ComposioHQ repository"]
    end
    
    subgraph "Meta-Tools"
        skill_creator["skill-creator<br/>[README.md:90]<br/>anthropics/skills"]
        template_skill["template-skill<br/>[README.md:91]<br/>anthropics/skills"]
    end
    
    section --> file_org
    section --> invoice_org
    section --> skill_creator
    section --> template_skill
    
    file_org -.->|"external link"| composio_repo["github.com/ComposioHQ/<br/>awesome-claude-skills"]
    invoice_org -.->|"external link"| composio_repo
    skill_creator -.->|"external link"| anthropic_repo["github.com/anthropics/skills"]
    template_skill -.->|"external link"| anthropic_repo
```

**Diagram: Utility & Automation Section Structure**

The category is defined at [README.md:87-91]() with a clear separation between two types of utilities: those that automate user tasks (file and invoice organization) and those that automate skill creation itself.

**Sources:** [README.md:87-91]()

---

## General Automation Utilities

These skills provide task automation for common file management and document processing operations.

### File Organization

**Registry Entry:** [README.md:88]()

```markdown
[file-organizer](https://github.com/ComposioHQ/awesome-claude-skills/tree/master/file-organizer) - Intelligently organizes your files and folders across your computer.
```

**Capability:** Provides intelligent file system organization across directories, applying pattern recognition and categorization logic to automatically structure file hierarchies.

**Repository:** `github.com/ComposioHQ/awesome-claude-skills/tree/master/file-organizer`

**Use Cases:**
- Organizing download directories by file type, date, or content
- Restructuring project directories according to conventions
- Cleaning up desktop or document folders
- Batch renaming and moving files based on metadata

### Invoice Processing

**Registry Entry:** [README.md:89]()

```markdown
[invoice-organizer](https://github.com/ComposioHQ/awesome-claude-skills/blob/master/invoice-organizer/SKILL.md) - Automatically organizes invoices and receipts for tax preparation
```

**Capability:** Automates the extraction, categorization, and filing of invoice and receipt documents for accounting and tax preparation workflows.

**Repository:** `github.com/ComposioHQ/awesome-claude-skills/blob/master/invoice-organizer/SKILL.md`

**Use Cases:**
- Extracting invoice data (dates, amounts, vendors)
- Categorizing expenses by type
- Organizing receipts chronologically or by tax category
- Preparing document sets for accountants

**Sources:** [README.md:88-89]()

---

## Meta-Tools for Ecosystem Expansion

These two skills are unique within the registry because they facilitate the creation of new skills that can subsequently be added to the registry, creating a self-extending system.

### Skill Creator

**Registry Entry:** [README.md:90]()

```markdown
[skill-creator](https://github.com/anthropics/skills/tree/main/skill-creator) - Template / helper to build new Claude skills.
```

**Capability:** Provides templates and guidance for creating new Claude skills, including directory structure conventions, documentation formats, and integration patterns.

**Repository:** `github.com/anthropics/skills/tree/main/skill-creator`

**Functionality:**
- Defines skill structure conventions
- Provides example implementations
- Documents integration patterns with Claude
- Guides naming and organization standards

### Template Skill

**Registry Entry:** [README.md:91]()

```markdown
[template-skill](https://github.com/anthropics/skills/tree/main/template-skill) - Minimal skeleton for a new skill project structure.
```

**Capability:** Provides a minimal boilerplate project structure that can be cloned and modified to create new skills quickly.

**Repository:** `github.com/anthropics/skills/tree/main/template-skill`

**Functionality:**
- Minimal directory structure
- Basic README template
- Placeholder files for skill implementation
- Standard configuration files

**Sources:** [README.md:90-91]()

---

## Self-Referential Feedback Loop

The meta-tools create a unique architectural pattern where the registry documents tools that enable its own expansion.

```mermaid
graph LR
    subgraph "Current Registry State"
        readme_current["README.md<br/>[Lines 1-106]<br/>10 categories<br/>~40 skills"]
        util_section_current["## 🔧 Utility & Automation<br/>[Lines 87-91]"]
        skill_creator_entry["skill-creator entry<br/>[Line 90]"]
        template_skill_entry["template-skill entry<br/>[Line 91]"]
    end
    
    subgraph "External Repositories"
        anthropic_skills["github.com/anthropics/skills"]
        skill_creator_impl["skill-creator/<br/>implementation"]
        template_skill_impl["template-skill/<br/>implementation"]
    end
    
    subgraph "Developer Workflow"
        developer["Skill Developer"]
        uses_template["Clone template-skill"]
        uses_creator["Follow skill-creator<br/>guidelines"]
        new_skill_repo["New Skill Repository"]
    end
    
    subgraph "Contribution Flow"
        pr_creation["Create PR to Registry"]
        readme_update["Update README.md"]
        new_entry["Add new skill entry"]
    end
    
    subgraph "Updated Registry State"
        readme_updated["README.md<br/>10+ categories<br/>40+ skills"]
    end
    
    readme_current --> util_section_current
    util_section_current --> skill_creator_entry
    util_section_current --> template_skill_entry
    
    skill_creator_entry -.->|"links to"| anthropic_skills
    template_skill_entry -.->|"links to"| anthropic_skills
    
    anthropic_skills --> skill_creator_impl
    anthropic_skills --> template_skill_impl
    
    developer --> uses_template
    developer --> uses_creator
    
    skill_creator_impl --> uses_creator
    template_skill_impl --> uses_template
    
    uses_template --> new_skill_repo
    uses_creator --> new_skill_repo
    
    new_skill_repo --> pr_creation
    pr_creation --> readme_update
    readme_update --> new_entry
    new_entry --> readme_updated
    
    readme_updated -.->|"contains improved"| skill_creator_entry
    readme_updated -.->|"contains improved"| template_skill_entry
```

**Diagram: Self-Referential Meta-Tool Feedback Loop**

This feedback loop demonstrates how:

1. The registry [README.md:90-91]() documents meta-tools
2. Developers discover these tools via the registry
3. Developers use the tools to create new skills
4. New skills are submitted back to the registry via PR
5. The updated registry provides better documentation of the meta-tools

**Sources:** [README.md:87-91](), [README.md:93-101]()

---

## Integration with Contribution Workflow

The meta-tools directly support the contribution process documented in the registry's contribution section.

```mermaid
graph TB
    subgraph "Discovery Phase"
        user_need["Developer needs to<br/>create new skill"]
        browse_readme["Browse README.md<br/>[Lines 1-106]"]
        find_util["Navigate to<br/>Utility & Automation<br/>[Lines 87-91]"]
    end
    
    subgraph "Acquisition Phase"
        click_creator["Click skill-creator link<br/>[Line 90]"]
        click_template["Click template-skill link<br/>[Line 91]"]
        
        visit_anthropic["Visit github.com/<br/>anthropics/skills"]
        
        review_creator["Review skill-creator<br/>documentation"]
        clone_template["Clone template-skill<br/>repository"]
    end
    
    subgraph "Implementation Phase"
        implement["Implement new skill<br/>following guidelines"]
        test["Test skill with Claude"]
        document["Write skill documentation"]
    end
    
    subgraph "Contribution Phase"
        fork_registry["Fork awesome-claude-skills<br/>[README.md:97]"]
        add_entry["Add new skill entry<br/>to appropriate section"]
        submit_pr["Submit Pull Request<br/>[README.md:99]"]
    end
    
    user_need --> browse_readme
    browse_readme --> find_util
    
    find_util --> click_creator
    find_util --> click_template
    
    click_creator --> visit_anthropic
    click_template --> visit_anthropic
    
    visit_anthropic --> review_creator
    visit_anthropic --> clone_template
    
    review_creator --> implement
    clone_template --> implement
    
    implement --> test
    test --> document
    
    document --> fork_registry
    fork_registry --> add_entry
    add_entry --> submit_pr
```

**Diagram: Meta-Tool Integration with Contribution Workflow**

The contribution guidelines at [README.md:93-101]() reference the standard Git fork/PR workflow. The meta-tools provide the technical scaffolding that makes this workflow practical:

| Workflow Step | Meta-Tool Support |
|---------------|-------------------|
| **Fork repo** | `template-skill` provides initial structure |
| **Make changes** | `skill-creator` provides implementation guidance |
| **Submit PR** | Both tools ensure consistency with registry standards |

**Sources:** [README.md:87-91](), [README.md:93-101]()

---

## Comparison with Other Automation Categories

The Utility & Automation category differs from other automation-focused categories in its scope and target audience.

| Category | Focus | Example Skills | Target Audience |
|----------|-------|----------------|-----------------|
| **Utility & Automation** [Line 87]() | General file management + meta-tools | file-organizer, skill-creator | End users + skill developers |
| **Development & Code Tools** [Line 25]() | Software development automation | TDD, git worktrees | Software developers |
| **Collaboration & PM** [Line 72]() | Project workflow automation | git-pushing, test-fixing | Team leads, engineers |
| **Security & Web Testing** [Line 79]() | Security testing automation | FFUF fuzzing, Playwright | Security engineers, QA |

**Key Distinction:** Utility & Automation is the only category containing tools that facilitate the creation of entries in other categories (meta-tools), while other automation categories focus on domain-specific task automation.

**Sources:** [README.md:87-91](), [README.md:25-33](), [README.md:72-76](), [README.md:79-84]()

---

## Repository Distribution

Skills in this category are distributed across two repository tiers:

### Anthropic Official Repository

```
github.com/anthropics/skills
├── skill-creator/          [Referenced in README.md:90]
└── template-skill/         [Referenced in README.md:91]
```

**Purpose:** Provides official meta-tools maintained by Anthropic that define skill creation standards.

### ComposioHQ Community Hub

```
github.com/ComposioHQ/awesome-claude-skills
├── file-organizer/         [Referenced in README.md:88]
└── invoice-organizer/      [Referenced in README.md:89]
```

**Purpose:** Community-contributed utility tools for general automation tasks.

**Sources:** [README.md:88-91]()

---

## Usage Patterns

### Pattern 1: End-User Automation

```mermaid
graph LR
    user["End User"]
    discover["Discover utility skill<br/>in README.md"]
    
    file_org_skill["file-organizer<br/>[Line 88]"]
    invoice_org_skill["invoice-organizer<br/>[Line 89]"]
    
    external_repo["External Repository"]
    integrate["Integrate with Claude"]
    automate["Automate task"]
    
    user --> discover
    discover --> file_org_skill
    discover --> invoice_org_skill
    
    file_org_skill --> external_repo
    invoice_org_skill --> external_repo
    
    external_repo --> integrate
    integrate --> automate
```

**Diagram: End-User Automation Pattern**

**Sources:** [README.md:88-89]()

### Pattern 2: Skill Developer Meta-Usage

```mermaid
graph LR
    developer["Skill Developer"]
    discover["Discover meta-tools<br/>in README.md"]
    
    creator["skill-creator<br/>[Line 90]"]
    template["template-skill<br/>[Line 91]"]
    
    anthropic_repo["github.com/anthropics/skills"]
    
    create_new["Create new skill"]
    contribute["Contribute to registry<br/>[Lines 93-101]"]
    
    developer --> discover
    discover --> creator
    discover --> template
    
    creator --> anthropic_repo
    template --> anthropic_repo
    
    anthropic_repo --> create_new
    create_new --> contribute
    contribute -.->|"adds entry to"| discover
```

**Diagram: Skill Developer Meta-Usage Pattern**

**Sources:** [README.md:90-91](), [README.md:93-101]()

---

## Key Characteristics

### Dual Purpose Architecture

The Utility & Automation category serves two distinct purposes:

| Purpose | Skills | Users | Impact Scope |
|---------|--------|-------|--------------|
| **Task Automation** | file-organizer, invoice-organizer | End users | Automates individual workflows |
| **Ecosystem Expansion** | skill-creator, template-skill | Skill developers | Enables registry growth |

### Meta-Tool Properties

The meta-tools exhibit unique properties within the registry:

1. **Self-Documenting:** The registry documents tools that define how to create registry entries
2. **Circular Dependency:** Tools enable creating skills that may include new meta-tools
3. **Standards Definition:** Meta-tools define de facto standards for the entire ecosystem
4. **Gatekeeping Function:** Tools shape what kinds of skills can be easily created

**Sources:** [README.md:87-91]()

---

## Relationship to Registry Architecture

```mermaid
graph TB
    subgraph "Registry Layer [README.md]"
        toc["Table of Contents<br/>[Lines 3-13]"]
        util_section["## Utility & Automation<br/>[Line 87]"]
        entries["Skill Entries<br/>[Lines 88-91]"]
    end
    
    subgraph "Meta-Tool Layer"
        skill_creator_impl["skill-creator<br/>implementation"]
        template_skill_impl["template-skill<br/>implementation"]
        
        guidelines["Skill creation<br/>guidelines"]
        structure["Project structure<br/>templates"]
    end
    
    subgraph "Contribution Layer"
        fork["Fork workflow<br/>[Line 97]"]
        modify["Modify README<br/>[Line 98]"]
        pr["Submit PR<br/>[Line 99]"]
    end
    
    subgraph "Ecosystem Layer"
        new_skills["New skills created<br/>using meta-tools"]
        new_categories["Potential new<br/>categories"]
        expanded_registry["Expanded registry"]
    end
    
    toc --> util_section
    util_section --> entries
    
    entries -.->|"link to"| skill_creator_impl
    entries -.->|"link to"| template_skill_impl
    
    skill_creator_impl --> guidelines
    template_skill_impl --> structure
    
    guidelines --> new_skills
    structure --> new_skills
    
    new_skills --> fork
    fork --> modify
    modify --> pr
    
    pr --> expanded_registry
    expanded_registry -.->|"improves"| entries
    
    new_skills -.->|"may create"| new_categories
```

**Diagram: Meta-Tools in Registry Architecture**

The meta-tools occupy a unique position in the architecture:

- **Registry Layer:** Meta-tools are documented like any other skill at [README.md:90-91]()
- **Meta-Tool Layer:** Provide implementation guidance beyond what's in the registry
- **Contribution Layer:** Enable the fork/PR workflow at [README.md:97-99]()
- **Ecosystem Layer:** Facilitate ongoing registry expansion

**Sources:** [README.md:3-13](), [README.md:87-91](), [README.md:93-101]()

---

## Summary

The Utility & Automation category contains 4 skills that serve two distinct purposes:

**Task Automation (2 skills):**
- `file-organizer` [README.md:88](): File system organization
- `invoice-organizer` [README.md:89](): Invoice and receipt processing

**Meta-Tools (2 skills):**
- `skill-creator` [README.md:90](): Skill creation guidance
- `template-skill` [README.md:91](): Project structure template

The meta-tools create a self-referential feedback loop where the registry documents tools that enable its own expansion, making this category architecturally unique within the registry. While other categories provide domain-specific automation, Utility & Automation provides both general-purpose utilities and the meta-infrastructure for ecosystem growth.

**Sources:** [README.md:87-91]()

---

# Page: Repository Ecosystem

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

# Page: Official Anthropic Skills

# Official Anthropic Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the **official baseline skills** hosted at `github.com/anthropics/skills`, which is maintained by Anthropic as the canonical reference implementation for Claude AI capabilities. These 9 skills provide foundational functionality across document processing, development tooling, testing, and meta-skill creation. The official repository establishes patterns and conventions that community-maintained skills often extend or emulate.

For community-extended collections built on these foundations, see [Community Hubs](#3.2). For domain-specific skill repositories, see [Specialized Collections](#3.3).

**Sources:** [README.md:1-106]()

---

## Repository Overview

The official Anthropic skills repository contains 9 skills distributed across 5 functional domains:

| Domain | Skill Count | Skills |
|--------|-------------|--------|
| **Document Processing** | 4 | `docx`, `pdf`, `pptx`, `xlsx` |
| **Development Tools** | 1 | `artifacts-builder` |
| **Writing & Communications** | 1 | `internal-comms` |
| **Testing & Quality Assurance** | 1 | `webapp-testing` |
| **Meta-Tools** | 2 | `skill-creator`, `template-skill` |

These skills represent approximately **22.5%** of the total 40 skills in the registry, but they provide the architectural foundation that other skill repositories reference and extend.

**Sources:** [README.md:17-92]()

---

## Repository Structure

```mermaid
graph TB
    subgraph "anthropics/skills Repository"
        root["github.com/anthropics/skills"]
        
        subgraph "Document Processing"
            doc_dir["document-skills/"]
            docx["docx/"]
            pdf["pdf/"]
            pptx["pptx/"]
            xlsx["xlsx/"]
        end
        
        subgraph "Development Tools"
            artifacts["artifacts-builder/"]
        end
        
        subgraph "Writing Tools"
            comms["internal-comms/"]
        end
        
        subgraph "Testing Infrastructure"
            webapp["webapp-testing/"]
        end
        
        subgraph "Meta-Infrastructure"
            creator["skill-creator/"]
            template["template-skill/"]
        end
    end
    
    root --> doc_dir
    doc_dir --> docx
    doc_dir --> pdf
    doc_dir --> pptx
    doc_dir --> xlsx
    
    root --> artifacts
    root --> comms
    root --> webapp
    root --> creator
    root --> template
```

**Directory Organization Pattern:** Document skills are grouped under a `document-skills/` subdirectory, while other skills exist as top-level directories. This organizational structure suggests document processing was conceived as a cohesive skill family, whereas other skills represent independent capabilities.

**Sources:** [README.md:18-21](), [README.md:26](), [README.md:53](), [README.md:82](), [README.md:90-91]()

---

## Document Processing Skills

The official repository provides all 4 document processing skills, forming a complete suite for office document manipulation. These skills enable Claude to interact with standard business document formats without external dependencies.

### Technical Capabilities Matrix

| Skill | Read | Write | Edit | Extract | Format | Analyze |
|-------|------|-------|------|---------|--------|---------|
| `docx` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `pdf` | ✓ | ✗ | ✓ | ✓ | ✗ | ✓ |
| `pptx` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |
| `xlsx` | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

### Document Skills Architecture

```mermaid
graph LR
    subgraph "Input Sources"
        user_files["User Files"]
        templates["Templates"]
    end
    
    subgraph "document-skills/"
        docx_skill["docx/<br/>Word Documents"]
        pdf_skill["pdf/<br/>PDF Files"]
        pptx_skill["pptx/<br/>Presentations"]
        xlsx_skill["xlsx/<br/>Spreadsheets"]
    end
    
    subgraph "Operations"
        create["Create New"]
        edit["Edit Existing"]
        extract["Extract Data"]
        analyze["Analyze Content"]
        format["Apply Formatting"]
    end
    
    subgraph "Output Artifacts"
        reports["Business Reports"]
        presentations["Slide Decks"]
        data_tables["Data Tables"]
        annotated["Annotated Documents"]
    end
    
    user_files --> docx_skill
    user_files --> pdf_skill
    user_files --> pptx_skill
    user_files --> xlsx_skill
    templates --> docx_skill
    templates --> pptx_skill
    
    docx_skill --> create
    docx_skill --> edit
    docx_skill --> format
    
    pdf_skill --> extract
    pdf_skill --> analyze
    
    pptx_skill --> create
    pptx_skill --> edit
    pptx_skill --> format
    
    xlsx_skill --> create
    xlsx_skill --> edit
    xlsx_skill --> analyze
    
    create --> reports
    create --> presentations
    edit --> annotated
    format --> reports
    analyze --> data_tables
```

### Skill-Specific Capabilities

#### `docx` - Word Document Manipulation
Located at `document-skills/docx/`, this skill provides:
- **Creation:** Generate Word documents from scratch with structured content
- **Editing:** Modify existing documents with tracked changes
- **Comments:** Add, read, and respond to document comments
- **Formatting:** Apply styles, fonts, colors, headers, footers
- **Analysis:** Parse document structure and extract metadata

**Sources:** [README.md:18]()

#### `pdf` - PDF Processing
Located at `document-skills/pdf/`, this skill handles:
- **Text Extraction:** Pull text content while preserving structure
- **Table Extraction:** Parse tabular data from PDF layouts
- **Metadata Extraction:** Access document properties and annotations
- **Merging:** Combine multiple PDFs into single documents
- **Annotation:** Add notes and markup to existing PDFs

**Note:** PDF skills focus on reading and annotation rather than creation, reflecting PDF's role as a distribution format rather than an authoring format.

**Sources:** [README.md:19]()

#### `pptx` - Presentation Management
Located at `document-skills/pptx/`, this skill enables:
- **Reading:** Parse existing slide content and structure
- **Generation:** Create presentations from content specifications
- **Layout Management:** Adjust slide layouts and master templates
- **Template Application:** Apply consistent branding and styles
- **Content Adjustment:** Modify text, images, and slide ordering

**Sources:** [README.md:20]()

#### `xlsx` - Spreadsheet Operations
Located at `document-skills/xlsx/`, this skill supports:
- **Spreadsheet Manipulation:** Create, read, modify workbooks and sheets
- **Formula Processing:** Insert and evaluate Excel formulas
- **Chart Generation:** Create visualizations from data
- **Data Transformations:** Sort, filter, pivot, aggregate data
- **Multi-sheet Operations:** Work across multiple worksheets

**Sources:** [README.md:21]()

---

## Development Tools

### `artifacts-builder` - Interactive Frontend Development

Located at `artifacts-builder/`, this skill provides a comprehensive suite for creating sophisticated HTML artifacts within `claude.ai`.

#### Technology Stack

```mermaid
graph TB
    subgraph "artifacts-builder/"
        skill_root["Skill Entry Point"]
        
        subgraph "Frontend Technologies"
            react["React Components"]
            tailwind["Tailwind CSS"]
            shadcn["shadcn/ui Library"]
        end
        
        subgraph "Capabilities"
            multi_comp["Multi-Component<br/>Applications"]
            modern_ui["Modern UI<br/>Patterns"]
            interactive["Interactive<br/>Elements"]
        end
    end
    
    subgraph "Output Artifacts"
        html_artifact["claude.ai<br/>HTML Artifact"]
        dashboard["Dashboards"]
        tools["Interactive Tools"]
        demos["Prototypes"]
    end
    
    skill_root --> react
    skill_root --> tailwind
    skill_root --> shadcn
    
    react --> multi_comp
    tailwind --> modern_ui
    shadcn --> modern_ui
    
    multi_comp --> interactive
    modern_ui --> interactive
    
    interactive --> html_artifact
    html_artifact --> dashboard
    html_artifact --> tools
    html_artifact --> demos
```

**Use Cases:**
- Building elaborate multi-component web applications
- Creating interactive dashboards with modern UI frameworks
- Prototyping frontend interfaces rapidly
- Generating production-ready React components with Tailwind styling

**Sources:** [README.md:26]()

---

## Writing & Communications

### `internal-comms` - Corporate Communication Generation

Located at `internal-comms/`, this skill specializes in creating internal business communications.

#### Communication Types Supported

```mermaid
graph LR
    subgraph "internal-comms/"
        skill["Skill Core"]
    end
    
    subgraph "Input Context"
        updates["Project Updates"]
        data["Performance Data"]
        decisions["Leadership Decisions"]
        feedback["Team Feedback"]
    end
    
    subgraph "Output Documents"
        status["Status Reports"]
        leadership["Leadership Updates"]
        team_comms["Team Communications"]
        announcements["Announcements"]
    end
    
    subgraph "Communication Attributes"
        tone["Appropriate Tone"]
        structure["Clear Structure"]
        audience["Audience-Specific"]
        actionable["Actionable Items"]
    end
    
    updates --> skill
    data --> skill
    decisions --> skill
    feedback --> skill
    
    skill --> status
    skill --> leadership
    skill --> team_comms
    skill --> announcements
    
    status --> tone
    leadership --> structure
    team_comms --> audience
    announcements --> actionable
```

**Key Features:**
- **Status Reports:** Regular progress updates with metrics and blockers
- **Leadership Updates:** Executive summaries with strategic insights
- **Tone Calibration:** Adjusts formality and detail level for target audience
- **Structure Templates:** Follows organizational communication patterns

**Sources:** [README.md:53]()

---

## Testing & Quality Assurance

### `webapp-testing` - Playwright-Based Web Application Testing

Located at `webapp-testing/`, this skill provides a toolkit for automated testing of local web applications using Playwright.

#### Testing Architecture

```mermaid
graph TB
    subgraph "webapp-testing/"
        skill_core["Skill Core"]
        
        subgraph "Playwright Integration"
            browser["Browser Control"]
            selectors["Element Selection"]
            actions["User Actions"]
            assertions["Test Assertions"]
        end
    end
    
    subgraph "Target Applications"
        local_app["Local Web App<br/>localhost:port"]
        dev_env["Development<br/>Environment"]
    end
    
    subgraph "Test Operations"
        nav["Navigation"]
        interact["Interaction<br/>(clicks, inputs)"]
        validate["Validation<br/>(assertions)"]
        capture["Screenshot<br/>Capture"]
    end
    
    subgraph "Test Outputs"
        pass_fail["Pass/Fail Results"]
        screenshots["Test Evidence"]
        errors["Error Reports"]
        coverage["Test Coverage"]
    end
    
    skill_core --> browser
    skill_core --> selectors
    skill_core --> actions
    skill_core --> assertions
    
    browser --> local_app
    local_app --> dev_env
    
    actions --> nav
    actions --> interact
    assertions --> validate
    browser --> capture
    
    nav --> pass_fail
    interact --> pass_fail
    validate --> pass_fail
    capture --> screenshots
    validate --> errors
    pass_fail --> coverage
```

**Technical Capabilities:**
- **Browser Automation:** Control Chrome, Firefox, Safari via Playwright
- **Element Interaction:** Click, type, hover, drag operations
- **State Validation:** Assert DOM state, text content, visibility
- **Screenshot Capture:** Visual regression testing support
- **Network Monitoring:** Track API calls and responses

**Typical Workflow:**
1. Launch local web application on development server
2. Navigate to application routes
3. Interact with UI elements (forms, buttons, menus)
4. Assert expected behavior and state changes
5. Capture evidence and report results

**Sources:** [README.md:82]()

---

## Meta-Tools for Skill Creation

The official repository includes two meta-tools that enable the ecosystem's self-extending capability. These tools facilitate the creation of new skills that can be contributed back to the registry.

### Meta-Tool Architecture

```mermaid
graph TB
    subgraph "Official Repository"
        creator["skill-creator/<br/>Template & Helper"]
        template["template-skill/<br/>Minimal Skeleton"]
    end
    
    subgraph "Skill Development Process"
        idea["Skill Concept"]
        scaffold["Project Scaffolding"]
        impl["Implementation"]
        test["Testing"]
        doc["Documentation"]
    end
    
    subgraph "Output Artifact"
        new_skill["New Skill<br/>Repository"]
        readme["README.md"]
        code["Implementation<br/>Files"]
    end
    
    subgraph "Integration Path"
        pr["Pull Request to<br/>awesome-claude-skills"]
        registry["Registry Update"]
    end
    
    idea --> creator
    creator --> scaffold
    template --> scaffold
    
    scaffold --> impl
    impl --> test
    test --> doc
    
    doc --> new_skill
    new_skill --> readme
    new_skill --> code
    
    new_skill --> pr
    pr --> registry
```

### `skill-creator` - Guided Skill Development

Located at `skill-creator/`, this tool provides:
- **Template Generation:** Bootstrap new skill project structure
- **Best Practices Guidance:** Follow Anthropic's conventions
- **Documentation Templates:** Pre-formatted README and usage instructions
- **Testing Scaffolds:** Example test cases and validation patterns

**Sources:** [README.md:90]()

### `template-skill` - Minimal Project Skeleton

Located at `template-skill/`, this provides:
- **Directory Structure:** Standard file organization
- **Configuration Files:** Essential setup files
- **Placeholder Content:** Example implementations to replace
- **Documentation Outline:** Skeleton README with required sections

**Relationship Between Meta-Tools:**
- `skill-creator` is the **active tool** that guides developers through creation
- `template-skill` is the **passive scaffold** that provides starting structure
- Used together, they reduce friction in skill development

**Sources:** [README.md:91]()

---

## Skill Interdependencies

Official Anthropic skills exhibit both **functional independence** and **conceptual relationships**:

```mermaid
graph TB
    subgraph "Independent Functional Domains"
        doc_proc["Document<br/>Processing"]
        dev_tools["Development<br/>Tools"]
        write_comm["Writing &<br/>Communications"]
        test_qa["Testing &<br/>QA"]
    end
    
    subgraph "Cross-Cutting Patterns"
        output["Document<br/>Output"]
        automation["Workflow<br/>Automation"]
        quality["Quality<br/>Assurance"]
    end
    
    subgraph "Meta-Layer"
        meta["skill-creator +<br/>template-skill"]
    end
    
    doc_proc --> output
    artifacts["artifacts-builder"] --> output
    internal_comms["internal-comms"] --> output
    
    artifacts --> automation
    webapp["webapp-testing"] --> automation
    
    webapp --> quality
    
    meta -.->|"enables creation of"| doc_proc
    meta -.->|"enables creation of"| dev_tools
    meta -.->|"enables creation of"| write_comm
    meta -.->|"enables creation of"| test_qa
```

**Conceptual Relationships:**
- **Document Skills** share common patterns for file I/O and structure manipulation
- **`artifacts-builder`** and **`internal-comms`** both produce formatted output, but target different consumption contexts (web vs. corporate)
- **`webapp-testing`** validates artifacts produced by **`artifacts-builder`**
- **Meta-tools** enable creation of all other skill types

**Sources:** [README.md:17-92]()

---

## Integration with Registry Ecosystem

The official skills serve as **baseline implementations** that influence the broader ecosystem:

```mermaid
graph TB
    subgraph "Official Baseline"
        anthro_repo["anthropics/skills<br/>9 Official Skills"]
        doc_skills["Document Skills<br/>(4)"]
        dev_skill["artifacts-builder"]
        meta_tools["Meta-Tools<br/>(2)"]
    end
    
    subgraph "Community Extensions"
        obra["obra/superpowers<br/>Development Workflows"]
        composio["ComposioHQ<br/>Utilities & Automation"]
        kdense["K-Dense-AI<br/>Scientific Skills"]
    end
    
    subgraph "Extension Patterns"
        extend["Extend<br/>Capabilities"]
        specialize["Domain<br/>Specialization"]
        complement["Complement<br/>Gaps"]
    end
    
    anthro_repo --> doc_skills
    anthro_repo --> dev_skill
    anthro_repo --> meta_tools
    
    doc_skills -.->|"pattern reference"| obra
    dev_skill -.->|"development model"| obra
    meta_tools -.->|"creation tools"| composio
    
    doc_skills -.->|"inspire"| kdense
    
    obra --> extend
    composio --> complement
    kdense --> specialize
```

**Influence Patterns:**
1. **Document Skills:** Establish patterns for file format manipulation that specialized domains (scientific papers, genealogy records) adapt
2. **`artifacts-builder`:** Demonstrates modern web technology integration, influencing how community tools approach frontend development
3. **Meta-Tools:** Provide scaffolding used by community contributors, creating consistency across the ecosystem
4. **Testing Infrastructure:** `webapp-testing` establishes quality assurance patterns that testing-focused skills extend

**Sources:** [README.md:1-106]()

---

## Official Skills Coverage Analysis

### Functional Domain Coverage

| Domain | Official Coverage | Gap Analysis |
|--------|-------------------|--------------|
| **Document Processing** | Complete (4/4 major formats) | No gaps |
| **Web Development** | Partial (artifacts only) | No backend/API skills |
| **Testing** | Partial (web UI only) | No unit/integration testing |
| **Communications** | Narrow (internal only) | No external/marketing comms |
| **Meta-Tools** | Complete | No gaps |

### Strategic Positioning

The official repository focuses on:
1. **Foundational capabilities** (document processing, basic testing)
2. **Quality references** (meta-tools establish patterns)
3. **High-value use cases** (internal communications, web artifacts)

The official repository deliberately **does not cover**:
- Domain-specific workflows (scientific research, security testing)
- Advanced development operations (TDD, Git worktrees, debugging)
- Media processing (video, images, EPUBs)
- Data analysis tools

This strategic positioning allows:
- **Community innovation** in specialized domains
- **Official quality baseline** for common operations
- **Ecosystem growth** without centralized bottleneck

**Sources:** [README.md:1-106]()

---

## Repository URL Reference

All official Anthropic skills are hosted under the base URL structure:

```
https://github.com/anthropics/skills/tree/main/<skill-path>
```

Where `<skill-path>` follows these patterns:

| Skill | Repository Path |
|-------|----------------|
| `docx` | `document-skills/docx` |
| `pdf` | `document-skills/pdf` |
| `pptx` | `document-skills/pptx` |
| `xlsx` | `document-skills/xlsx` |
| `artifacts-builder` | `artifacts-builder` |
| `internal-comms` | `internal-comms` |
| `webapp-testing` | `webapp-testing` |
| `skill-creator` | `skill-creator` |
| `template-skill` | `template-skill` |

**Sources:** [README.md:18-21](), [README.md:26](), [README.md:53](), [README.md:82](), [README.md:90-91]()

---

# Page: Community Hubs

# Community Hubs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents the major community-maintained skill collections that form the middle tier of the Claude Skills ecosystem. Community Hubs are multi-skill repositories maintained by individual contributors or organizations that extend Claude's capabilities beyond the official Anthropic baseline. These hubs aggregate related skills with a specific focus area (development workflows, utilities, knowledge management, or engineering automation) and serve as the primary source for ~26 of the 40+ skills documented in the registry.

For official Anthropic-maintained skills, see [Official Anthropic Skills](#3.1). For domain-specific specialized collections, see [Specialized Collections](#3.3).

---

## Hub Architecture and Role

Community Hubs serve as intermediate aggregation points between the central registry and individual skill implementations. Unlike the official Anthropic repository which provides baseline document processing capabilities, Community Hubs focus on extending Claude's functionality into specific workflow domains.

```mermaid
graph TB
    registry["awesome-claude-skills<br/>README.md<br/>Central Registry"]
    
    subgraph obra["obra/superpowers"]
        obra_tdd["test-driven-development"]
        obra_git["using-git-worktrees"]
        obra_finish["finishing-a-development-branch"]
        obra_trace["root-cause-tracing"]
        obra_brain["brainstorming"]
        obra_defense["defense-in-depth"]
        obra_debug["systematic-debugging"]
    end
    
    subgraph composio["ComposioHQ/awesome-claude-skills"]
        comp_research["content-research-writer"]
        comp_video["video-downloader"]
        comp_image["image-enhancer"]
        comp_meeting["meeting-insights-analyzer"]
        comp_file["file-organizer"]
        comp_invoice["invoice-organizer"]
    end
    
    subgraph tapestry["michalparkola/tapestry-skills-for-claude-code"]
        tap_article["article-extractor"]
        tap_tapestry["tapestry"]
        tap_ship["ship-learn-next"]
        tap_youtube["youtube-transcript"]
    end
    
    subgraph marketplace["mhattingpete/claude-skills-marketplace"]
        market_push["git-pushing"]
        market_review["review-implementing"]
        market_test["test-fixing"]
    end
    
    registry --> obra
    registry --> composio
    registry --> tapestry
    registry --> marketplace
    
    obra --> obra_tdd
    obra --> obra_git
    obra --> obra_finish
    obra --> obra_trace
    obra --> obra_brain
    obra --> obra_defense
    obra --> obra_debug
    
    composio --> comp_research
    composio --> comp_video
    composio --> comp_image
    composio --> comp_meeting
    composio --> comp_file
    composio --> comp_invoice
    
    tapestry --> tap_article
    tapestry --> tap_tapestry
    tapestry --> tap_ship
    tapestry --> tap_youtube
    
    marketplace --> market_push
    marketplace --> market_review
    marketplace --> market_test
```

**Sources:** [README.md:27-29](), [README.md:37](), [README.md:51-52](), [README.md:54](), [README.md:59-60](), [README.md:65-67](), [README.md:73-76](), [README.md:81](), [README.md:83](), [README.md:88-89]()

---

## Major Community Hubs

### obra/superpowers

**Repository:** `github.com/obra/superpowers`  
**Focus:** Development workflows, debugging, and software engineering best practices  
**Skill Count:** 7 skills (18% of total registry)

The `obra/superpowers` hub provides the largest collection of development-focused skills in the ecosystem. It emphasizes test-driven development, Git workflow management, and systematic problem-solving approaches.

| Skill | Path in Registry | Primary Function |
|-------|------------------|------------------|
| `test-driven-development` | Development & Code Tools | Implement features/bugfixes with tests before code |
| `using-git-worktrees` | Development & Code Tools | Create isolated Git worktrees with safety verification |
| `finishing-a-development-branch` | Development & Code Tools | Guide branch completion with workflow options |
| `root-cause-tracing` | Data & Analysis | Trace errors back to original trigger |
| `brainstorming` | Writing & Research | Transform rough ideas through structured questioning |
| `defense-in-depth` | Security & Web Testing | Multi-layered testing and security practices |
| `systematic-debugging` | Security & Web Testing | Structured approach to bugs and test failures |

**Specialization Pattern:** This hub follows a methodology-first approach where each skill enforces a specific software engineering discipline (TDD, systematic debugging, defense-in-depth) rather than providing raw tool access.

**Sources:** [README.md:27-29](), [README.md:37](), [README.md:54](), [README.md:81](), [README.md:83]()

---

### ComposioHQ/awesome-claude-skills

**Repository:** `github.com/ComposioHQ/awesome-claude-skills`  
**Focus:** Utility automation and content processing  
**Skill Count:** 6 skills (15% of total registry)

The ComposioHQ hub specializes in practical utility skills for file management, content creation, and media processing. Unlike `obra/superpowers`' methodology focus, this hub provides direct automation capabilities.

| Skill | Path in Registry | Primary Function |
|-------|------------------|------------------|
| `content-research-writer` | Writing & Research | Research-backed content with citations and feedback |
| `video-downloader` | Media & Content | Download videos from YouTube and other platforms |
| `image-enhancer` | Media & Content | Improve image quality, especially screenshots |
| `meeting-insights-analyzer` | Collaboration & Project Management | Transform meeting transcripts into insights |
| `file-organizer` | Utility & Automation | Intelligent file/folder organization |
| `invoice-organizer` | Utility & Automation | Organize invoices and receipts for taxes |

**Specialization Pattern:** This hub targets non-developer workflows, providing automation for knowledge workers, content creators, and business operations.

**Sources:** [README.md:52](), [README.md:66-67](), [README.md:76](), [README.md:88-89]()

---

### michalparkola/tapestry-skills-for-claude-code

**Repository:** `github.com/michalparkola/tapestry-skills-for-claude-code`  
**Focus:** Knowledge management and document processing  
**Skill Count:** 4 skills (10% of total registry)

The tapestry hub provides skills for building interconnected knowledge networks from distributed content sources. The name `tapestry` reflects the hub's core concept of weaving together information from multiple sources.

| Skill | Path in Registry | Primary Function |
|-------|------------------|------------------|
| `article-extractor` | Writing & Research | Extract full text and metadata from web pages |
| `tapestry` | Learning & Knowledge | Interlink and summarize documents into networks |
| `ship-learn-next` | Learning & Knowledge | Iterate on what to build/learn via feedback loops |
| `youtube-transcript` | Media & Content | Fetch YouTube transcripts and create summaries |

**Specialization Pattern:** Skills work together as a pipeline: `article-extractor` and `youtube-transcript` gather content, `tapestry` links it into knowledge networks, and `ship-learn-next` guides decision-making based on accumulated knowledge.

**Sources:** [README.md:51](), [README.md:59-60](), [README.md:65]()

---

### mhattingpete/claude-skills-marketplace

**Repository:** `github.com/mhattingpete/claude-skills-marketplace`  
**Focus:** Engineering workflow automation  
**Skill Count:** 3 skills (8% of total registry)

The marketplace hub provides Git automation and code review capabilities under the `engineering-workflow-plugin` namespace. All skills follow a consistent `{action}-{noun}` naming pattern.

| Skill | Path in Registry | Primary Function |
|-------|------------------|------------------|
| `git-pushing` | Collaboration & Project Management | Automate Git operations and repository interactions |
| `review-implementing` | Collaboration & Project Management | Evaluate code implementation plans vs specs |
| `test-fixing` | Collaboration & Project Management | Detect failing tests and propose patches |

**Directory Structure:**
```
engineering-workflow-plugin/
└── skills/
    ├── git-pushing/
    ├── review-implementing/
    └── test-fixing/
```

**Specialization Pattern:** Narrow focus on code review and testing cycles, complementing `obra/superpowers`' broader development methodology.

**Sources:** [README.md:73-75]()

---

## Skill Distribution Analysis

Community Hubs collectively provide 20 of the ~40 skills in the registry (50%), with the remaining skills split between official Anthropic repositories (document skills), specialized collections (scientific tools), and individual contributors.

```mermaid
graph LR
    subgraph distribution["Skill Distribution by Hub"]
        obra_count["obra/superpowers<br/>7 skills<br/>35% of community"]
        composio_count["ComposioHQ<br/>6 skills<br/>30% of community"]
        tapestry_count["tapestry-skills<br/>4 skills<br/>20% of community"]
        marketplace_count["claude-skills-marketplace<br/>3 skills<br/>15% of community"]
    end
    
    subgraph categories["Category Coverage"]
        dev["Development & Code<br/>obra: 3/7 skills"]
        analysis["Data & Analysis<br/>obra: 1/2 skills"]
        writing["Writing & Research<br/>tapestry: 1/5, ComposioHQ: 1/5, obra: 1/5"]
        knowledge["Learning & Knowledge<br/>tapestry: 2/2 skills"]
        media["Media & Content<br/>tapestry: 1/4, ComposioHQ: 2/4"]
        collab["Collaboration<br/>marketplace: 3/4 skills"]
        security["Security & Testing<br/>obra: 2/4 skills"]
        utility["Utility & Automation<br/>ComposioHQ: 2/4 skills"]
    end
    
    obra_count --> dev
    obra_count --> analysis
    obra_count --> writing
    obra_count --> security
    
    composio_count --> writing
    composio_count --> media
    composio_count --> collab
    composio_count --> utility
    
    tapestry_count --> writing
    tapestry_count --> knowledge
    tapestry_count --> media
    
    marketplace_count --> collab
```

**Key Observations:**

1. **obra/superpowers dominates development tooling** (3 of 7 Development & Code skills)
2. **ComposioHQ fills utility gaps** (2 of 4 Utility & Automation skills)
3. **tapestry owns knowledge management** (2 of 2 Learning & Knowledge skills)
4. **marketplace specializes in collaboration** (3 of 4 Collaboration & Project Management skills)

**Sources:** [README.md:25-33](), [README.md:36-38](), [README.md:50-55](), [README.md:58-61](), [README.md:64-68](), [README.md:72-76](), [README.md:79-83](), [README.md:87-91]()

---

## Domain Specialization Matrix

Each hub exhibits clear domain specialization based on the functional categories they populate:

| Hub | Primary Domain | Secondary Domains | Notable Absence |
|-----|---------------|-------------------|-----------------|
| obra/superpowers | Development (43%) | Security (29%), Analysis (14%) | Media, Utility, Document |
| ComposioHQ | Utility (33%) | Media (33%), Collaboration (17%) | Development, Security, Scientific |
| tapestry-skills | Knowledge (50%) | Writing (25%), Media (25%) | Development, Security, Utility |
| claude-skills-marketplace | Collaboration (100%) | None | All other categories |

```mermaid
graph TB
    subgraph domains["Domain Specialization"]
        dev_domain["Development Domain"]
        util_domain["Utility Domain"]
        knowledge_domain["Knowledge Domain"]
        collab_domain["Collaboration Domain"]
    end
    
    subgraph hubs["Community Hubs"]
        obra["obra/superpowers<br/>Methodology-First"]
        composio["ComposioHQ<br/>Automation-First"]
        tapestry["tapestry-skills<br/>Knowledge-First"]
        marketplace["marketplace<br/>Workflow-First"]
    end
    
    obra -->|"test-driven-development<br/>using-git-worktrees<br/>finishing-a-development-branch"| dev_domain
    
    composio -->|"file-organizer<br/>invoice-organizer"| util_domain
    
    tapestry -->|"tapestry<br/>ship-learn-next"| knowledge_domain
    
    marketplace -->|"git-pushing<br/>review-implementing<br/>test-fixing"| collab_domain
    
    obra -->|"systematic-debugging<br/>defense-in-depth"| collab_domain
    composio -->|"meeting-insights-analyzer"| collab_domain
    tapestry -->|"article-extractor"| collab_domain
```

**Sources:** [README.md:25-91]()

---

## Integration with Registry Structure

Community Hub skills are referenced in [README.md]() using consistent markdown link syntax that includes the full GitHub path to each skill's directory:

```markdown
- [skill-name](https://github.com/owner/repo/tree/main/path/to/skill) - Description
```

**Example References from Registry:**

| Line | Hub | Skill | Link Format |
|------|-----|-------|-------------|
| 27 | obra | test-driven-development | `github.com/obra/superpowers/tree/main/skills/test-driven-development` |
| 52 | ComposioHQ | content-research-writer | `github.com/ComposioHQ/awesome-claude-skills/tree/master/content-research-writer` |
| 59 | tapestry | tapestry | `github.com/michalparkola/tapestry-skills-for-claude-code/tree/main/tapestry` |
| 73 | marketplace | git-pushing | `github.com/mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/git-pushing` |

**Path Patterns:**

- **obra:** `/tree/main/skills/{skill-name}/`
- **ComposioHQ:** `/tree/master/{skill-name}/` or `/blob/master/{skill-name}/`
- **tapestry:** `/tree/main/{skill-name}/`
- **marketplace:** `/tree/main/engineering-workflow-plugin/skills/{skill-name}/`

**Sources:** [README.md:27](), [README.md:52](), [README.md:59](), [README.md:73]()

---

## Hub Evolution and Maintenance

Community Hubs demonstrate different maintenance patterns:

### Active Hubs
- **obra/superpowers**: Actively maintained with 7 skills spanning multiple categories
- **ComposioHQ/awesome-claude-skills**: Growing utility and automation collection

### Focused Hubs
- **michalparkola/tapestry-skills-for-claude-code**: Stable 4-skill ecosystem focused on knowledge management
- **mhattingpete/claude-skills-marketplace**: Specialized 3-skill plugin for engineering workflows

### Contribution Model

Unlike the central registry which only maintains documentation, Community Hubs contain actual skill implementations with executable code, configuration files, and detailed documentation. Contributors can:

1. **To the hub directly**: Fork the hub repository and submit PRs for new skills or improvements
2. **To the registry**: Update [README.md]() to reference new skills from the hub

For details on contributing to the registry itself, see [Contributing to the Registry](#5).

**Sources:** [README.md:93-101]()

---

## Relationship to Other Repository Types

Community Hubs occupy the middle tier between official repositories and individual contributors:

```mermaid
graph TB
    anthropic["anthropics/skills<br/>Official Repository<br/>Baseline Skills"]
    
    obra["obra/superpowers<br/>Community Hub<br/>7 skills"]
    composio["ComposioHQ/awesome-claude-skills<br/>Community Hub<br/>6 skills"]
    tapestry["michalparkola/tapestry-skills-for-claude-code<br/>Community Hub<br/>4 skills"]
    marketplace["mhattingpete/claude-skills-marketplace<br/>Community Hub<br/>3 skills"]
    
    kdense["K-Dense-AI/claude-scientific-skills<br/>Specialized Collection<br/>4 skills"]
    
    individual1["omkamal/pypict-claude-skill<br/>Individual Contributor"]
    individual2["zxkane/aws-skills<br/>Individual Contributor"]
    individual3["jthack/ffuf_claude_skill<br/>Individual Contributor"]
    
    registry["BehiSecc/awesome-claude-skills<br/>Central Registry<br/>Documentation Only"]
    
    anthropic -->|"provides baseline"| obra
    anthropic -->|"provides baseline"| composio
    
    obra -.->|"inspires"| individual1
    composio -.->|"extends"| individual2
    
    kdense -.->|"specializes"| anthropic
    
    registry -->|"links to"| anthropic
    registry -->|"links to"| obra
    registry -->|"links to"| composio
    registry -->|"links to"| tapestry
    registry -->|"links to"| marketplace
    registry -->|"links to"| kdense
    registry -->|"links to"| individual1
    registry -->|"links to"| individual2
    registry -->|"links to"| individual3
```

**Distinguishing Characteristics:**

| Type | Skill Count | Maintenance | Focus | Example |
|------|-------------|-------------|-------|---------|
| Official | 4-5 | Anthropic | Core baseline | anthropics/skills |
| Community Hub | 3-7 | Individual/Org | Domain extension | obra/superpowers |
| Specialized | 4+ | Domain experts | Vertical depth | K-Dense-AI/claude-scientific-skills |
| Individual | 1 | Single author | Specific tool | omkamal/pypict-claude-skill |

Community Hubs differ from Specialized Collections (see [Specialized Collections](#3.3)) in breadth vs. depth: hubs provide diverse skills across categories, while specialized collections provide comprehensive coverage of a single domain (e.g., scientific research).

**Sources:** [README.md:17-91]()

---

## Finding and Using Hub Skills

To use a skill from a Community Hub:

1. **Discovery**: Navigate the [README.md table of contents]() to find relevant categories
2. **Selection**: Review skill descriptions in [README.md:17-91]()
3. **Access**: Click the GitHub link to reach the hub repository
4. **Implementation**: Follow the skill's README in its repository
5. **Integration**: Configure Claude to use the skill per the hub's documentation

For step-by-step guidance on this process, see [How to Use This Registry](#1.2).

**Sources:** [README.md:3-13](), [README.md:17-91]()

---

# Page: Specialized Collections

# Specialized Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents **specialized collections** - domain-specific external repositories that provide deep expertise in particular fields through curated sets of related skills. Unlike community hubs (see [Community Hubs](#3.2)) which aggregate general-purpose skills across multiple domains, specialized collections focus on a single vertical such as scientific research, finance, or legal workflows.

The primary example in the current registry is `K-Dense-AI/claude-scientific-skills`, which provides comprehensive coverage of the scientific research domain through 26 databases, 58 Python packages, and multiple platform integrations. This page details the structure, purpose, and integration patterns of specialized collections within the broader ecosystem.

For information about official baseline skills from Anthropic, see [Official Anthropic Skills](#3.1). For meta-tools that enable creating new specialized collections, see [Meta-Tools for Skill Creation](#5.1).

---

## Characteristics of Specialized Collections

Specialized collections differ from other repository types in several key aspects:

| Characteristic | Specialized Collections | Community Hubs | Official Skills |
|---|---|---|---|
| **Scope** | Single domain (vertical) | Multiple domains (horizontal) | Core functionality |
| **Depth** | Comprehensive coverage | Broad but shallow | Baseline implementations |
| **Target Users** | Domain experts | General developers | All users |
| **Skill Count** | Multiple related skills (4+) | Many unrelated skills (10+) | Few foundational skills |
| **Maintenance** | Domain specialists | Community contributors | Anthropic team |
| **Example** | `K-Dense-AI/claude-scientific-skills` | `obra/superpowers` | `anthropics/skills` |

**Sources:** [README.md:42-46]()

---

## K-Dense-AI Scientific Skills Collection

The `K-Dense-AI/claude-scientific-skills` repository is the registry's primary specialized collection, providing a complete toolkit for scientific research workflows. It is organized into four interconnected skills that span the research lifecycle.

### Collection Structure

```mermaid
graph TB
    subgraph Registry["README.md Registry Entries"]
        entry_db["scientific-databases<br/>[README.md:43]()"]
        entry_pkg["scientific-packages<br/>[README.md:45]()"]
        entry_int["scientific-integrations<br/>[README.md:44]()"]
        entry_think["scientific-thinking<br/>[README.md:46]()"]
    end
    
    subgraph ExternalRepo["K-Dense-AI/claude-scientific-skills"]
        repo_db["scientific-databases/<br/>26 Scientific Databases"]
        repo_pkg["scientific-packages/<br/>58 Python Packages"]
        repo_int["scientific-integrations/<br/>Lab Platforms"]
        repo_think["scientific-thinking/<br/>Analysis Tools"]
    end
    
    entry_db -.->|"github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases"| repo_db
    entry_pkg -.->|"github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-packages"| repo_pkg
    entry_int -.->|"github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-integrations"| repo_int
    entry_think -.->|"github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-thinking"| repo_think
    
    repo_db --> repo_pkg
    repo_db --> repo_think
    repo_pkg --> repo_int
    repo_think --> repo_int
```

**Diagram: K-Dense-AI Scientific Skills Collection Structure**

**Sources:** [README.md:42-46]()

---

### Scientific Databases Skill

The `scientific-databases` skill provides access to 26 scientific databases across multiple research domains. This skill enables data acquisition and retrieval workflows that feed into downstream analysis and integration steps.

**Registry Entry:** [README.md:43]()

**External Repository:** `github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases`

**Key Databases Included:**
- **PubMed** - Biomedical literature
- **PubChem** - Chemical compounds
- **UniProt** - Protein sequences and functional information
- **ChEMBL** - Bioactive drug-like molecules
- **AlphaFold DB** - Protein structure predictions

**Use Cases:**
- Literature searches for research background
- Chemical compound property lookups
- Protein sequence and structure retrieval
- Drug target identification
- Cross-database entity linking

**Sources:** [README.md:43]()

---

### Scientific Packages Skill

The `scientific-packages` skill provides 58 specialized Python packages for computational analysis, covering bioinformatics, cheminformatics, machine learning, and data processing.

**Registry Entry:** [README.md:45]()

**External Repository:** `github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-packages`

**Package Categories:**
- **Bioinformatics** - Sequence analysis, alignment, phylogenetics
- **Cheminformatics** - Molecular descriptors, similarity, QSAR
- **Machine Learning** - Model training, validation, feature engineering
- **Data Analysis** - Statistical methods, visualization, preprocessing

**Typical Workflow:**
1. Import data from `scientific-databases`
2. Process using relevant packages from this skill
3. Integrate results into lab platforms via `scientific-integrations`
4. Document findings using `scientific-thinking`

**Sources:** [README.md:45]()

---

### Scientific Integrations Skill

The `scientific-integrations` skill connects Claude to lab automation and workflow management platforms, enabling programmatic control of experimental workflows.

**Registry Entry:** [README.md:44]()

**External Repository:** `github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-integrations`

**Supported Platforms:**
- **Benchling** - Electronic lab notebook (ELN) and LIMS
- **DNAnexus** - Cloud-based genomics analysis
- **Opentrons** - Liquid handling automation
- **Additional platforms** - Various lab equipment and workflow systems

**Integration Patterns:**
- Retrieve experimental data from ELN systems
- Submit computational jobs to cloud platforms
- Control robotic lab equipment
- Synchronize results back to workflow management tools

**Sources:** [README.md:44]()

---

### Scientific Thinking Skill

The `scientific-thinking` skill provides analysis tools and document processing capabilities for scientific writing, visualization, and methodology validation.

**Registry Entry:** [README.md:46]()

**External Repository:** `github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-thinking`

**Capabilities:**
- Analyze scientific writing for clarity and rigor
- Process research documents and extract methodology
- Validate experimental designs
- Generate visualizations of scientific concepts
- Format citations and references

**Usage Context:**
This skill typically operates as the final stage in the research workflow, consuming outputs from the other three skills to produce publication-ready materials.

**Sources:** [README.md:46]()

---

## Skill Interdependencies

The four skills in the K-Dense-AI collection are designed to work together as a complete research pipeline:

```mermaid
graph LR
    subgraph DataAcquisition["Data Acquisition"]
        databases["scientific-databases<br/>26 Databases"]
    end
    
    subgraph Computation["Computational Analysis"]
        packages["scientific-packages<br/>58 Python Packages"]
    end
    
    subgraph Automation["Lab Automation"]
        integrations["scientific-integrations<br/>Benchling, DNAnexus, Opentrons"]
    end
    
    subgraph Documentation["Documentation"]
        thinking["scientific-thinking<br/>Writing & Visualization"]
    end
    
    databases --> packages
    databases --> thinking
    packages --> integrations
    packages --> thinking
    integrations --> thinking
```

**Diagram: Scientific Skills Workflow Dependencies**

**Sources:** [README.md:42-46]()

---

## Registry Integration Pattern

Specialized collections follow a specific integration pattern in the registry that differs from how individual skills are registered:

```mermaid
graph TB
    subgraph Category["Category: Scientific & Research Tools<br/>[README.md:42]()"]
        skill1["- scientific-databases<br/>[README.md:43]()"]
        skill2["- scientific-integrations<br/>[README.md:44]()"]
        skill3["- scientific-packages<br/>[README.md:45]()"]
        skill4["- scientific-thinking<br/>[README.md:46]()"]
    end
    
    subgraph ExternalCollection["K-Dense-AI/claude-scientific-skills"]
        collection_readme["Collection README"]
        dir1["scientific-databases/"]
        dir2["scientific-integrations/"]
        dir3["scientific-packages/"]
        dir4["scientific-thinking/"]
    end
    
    skill1 -.->|"External Link"| dir1
    skill2 -.->|"External Link"| dir2
    skill3 -.->|"External Link"| dir3
    skill4 -.->|"External Link"| dir4
    
    collection_readme --> dir1
    collection_readme --> dir2
    collection_readme --> dir3
    collection_readme --> dir4
```

**Diagram: Registry to Specialized Collection Mapping**

Each skill in a specialized collection:
1. Receives its own entry in the registry under a relevant category ([README.md:42-46]())
2. Links directly to its subdirectory in the external collection repository
3. Maintains a concise description in the registry highlighting key capabilities
4. References sibling skills implicitly through the shared collection namespace

**Sources:** [README.md:42-46]()

---

## Comparison with Other Repository Types

The following table illustrates how specialized collections position themselves relative to other ecosystem participants:

| Aspect | Official Skills | Community Hubs | Specialized Collections |
|---|---|---|---|
| **Repository Example** | `anthropics/skills` | `obra/superpowers` | `K-Dense-AI/claude-scientific-skills` |
| **Registry Entries** | Document skills (4) | Development tools (7) | Scientific tools (4) |
| **Organization Strategy** | Feature-based | Workflow-based | Domain-based |
| **User Learning Curve** | Low (general use) | Medium (dev-focused) | High (domain expertise) |
| **Cross-skill Dependencies** | Minimal | Some | Strong |
| **Documentation Depth** | Standard | Practical examples | Domain-specific tutorials |
| **Target Workflow** | Individual tasks | Software development | End-to-end research |

**Sources:** [README.md:17-21](), [README.md:25-32](), [README.md:42-46]()

---

## Ecosystem Position

Specialized collections occupy a unique tier in the multi-tier repository ecosystem:

```mermaid
graph TB
    subgraph Tier1["Tier 1: Official Foundation"]
        anthropic["anthropics/skills<br/>Baseline Skills"]
    end
    
    subgraph Tier2["Tier 2: Community Extensions"]
        obra["obra/superpowers<br/>Dev Tools"]
        composio["ComposioHQ/awesome-claude-skills<br/>Utilities"]
    end
    
    subgraph Tier3["Tier 3: Specialized Domains"]
        kdense["K-Dense-AI/claude-scientific-skills<br/>Scientific Research"]
        future1["[Future: Legal Collection]"]
        future2["[Future: Finance Collection]"]
    end
    
    subgraph Registry["BehiSecc/awesome-claude-skills"]
        readme["README.md<br/>Central Directory"]
    end
    
    anthropic -.->|"Baseline for"| obra
    anthropic -.->|"Baseline for"| composio
    obra -.->|"Generic tools used by"| kdense
    
    readme -.->|"Indexes"| anthropic
    readme -.->|"Indexes"| obra
    readme -.->|"Indexes"| composio
    readme -.->|"Indexes"| kdense
    readme -.->|"Indexes"| future1
    readme -.->|"Indexes"| future2
```

**Diagram: Specialized Collections in the Ecosystem Hierarchy**

Specialized collections:
- Build on official skills as foundational components
- Leverage community hub tools for generic development tasks
- Provide domain-specific expertise that neither tier 1 nor tier 2 addresses
- Serve niche user communities with deep requirements in specific fields

**Sources:** [README.md:1-106]()

---

## Potential Future Specialized Collections

While `K-Dense-AI/claude-scientific-skills` is currently the only specialized collection in the registry, the pattern supports expansion into other domains:

| Domain | Potential Skills | Use Cases |
|---|---|---|
| **Legal** | Contract analysis, case law search, compliance checking, document discovery | Law firms, corporate legal departments |
| **Finance** | Risk modeling, portfolio optimization, regulatory reporting, market data | Investment firms, banks, fintech |
| **Healthcare** | Clinical guidelines, medical coding, patient records, drug interactions | Hospitals, clinics, health tech |
| **Manufacturing** | Supply chain optimization, quality control, equipment maintenance, CAD integration | Industrial companies, factories |
| **Education** | Curriculum design, assessment creation, learning analytics, content adaptation | Schools, EdTech platforms |

Each domain would follow the K-Dense-AI pattern:
- Multiple interconnected skills covering the workflow
- Deep integration with domain-specific tools and platforms
- Comprehensive data source coverage
- Domain expert maintenance

**Sources:** Inferred from registry structure at [README.md:1-106]()

---

## Creating a New Specialized Collection

To create a new specialized collection that integrates with the registry:

1. **Identify the domain** - Choose a vertical with:
   - Distinct workflow patterns not covered by general skills
   - Multiple interdependent subtasks requiring 4+ skills
   - Active user community with domain expertise
   - Existing tools/platforms requiring integration

2. **Design the skill structure** - Following the K-Dense-AI pattern:
   - Data acquisition skill (databases, APIs, sources)
   - Processing skill (packages, libraries, algorithms)
   - Integration skill (platforms, tools, automation)
   - Documentation skill (formatting, visualization, reporting)

3. **Implement skills** - Using meta-tools (see [Meta-Tools for Skill Creation](#5.1)):
   - Use `skill-creator` ([README.md:90]()) for templates
   - Use `template-skill` ([README.md:91]()) for project structure
   - Follow contribution guidelines (see [Contribution Guidelines](#5.2))

4. **Register with the ecosystem**:
   - Create a category in the registry if needed
   - Add individual skill entries following format at [README.md:43-46]()
   - Link to external repository subdirectories
   - Submit pull request (see [Contributing to the Registry](#5))

**Sources:** [README.md:42-46](), [README.md:90-91](), [README.md:93-101]()

---

## Summary

Specialized collections represent the **domain expertise layer** of the Claude skills ecosystem. They differ from official skills and community hubs through:

- **Vertical focus** - Single domain rather than horizontal tools
- **Deep integration** - Multiple interconnected skills forming complete workflows  
- **Expert maintenance** - Curated by domain specialists rather than general developers
- **Comprehensive coverage** - Extensive data sources, packages, and platform integrations

The K-Dense-AI scientific skills collection serves as the reference implementation, providing 26 databases, 58 packages, platform integrations, and analysis tools across four cohesive skills. This pattern is extensible to other domains including legal, finance, healthcare, and manufacturing.

**Sources:** [README.md:1-106]()

---

# Page: Cross-Cutting Workflows

# Cross-Cutting Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page illustrates how skills from different categories work together to support complete end-to-end workflows. While the registry organizes skills into 10 functional categories (see [Skill Categories](#2)), real-world usage involves combining multiple skills across category boundaries. This page identifies three parallel workflow streams—Development, Scientific Research, and Content Creation—and the shared cross-cutting concerns that apply to all three.

For detailed breakdowns of individual workflows, see:
- [Development Workflow](#4.1) - Complete software development lifecycle
- [Scientific Research Workflow](#4.2) - Research pipeline from data to publication
- [Content Creation Workflow](#4.3) - Content production from ideation to knowledge management

## Three Parallel Workflow Streams

The skills in this registry support three primary workflow streams that operate in parallel:

| Workflow Stream | Primary Categories Involved | Key Skill Count | Output Type |
|----------------|----------------------------|-----------------|-------------|
| **Development** | Development & Code Tools, Collaboration, Security & Web Testing | 15 skills | Software artifacts, tests, deployments |
| **Scientific Research** | Scientific & Research Tools, Data & Analysis | 6 skills | Research papers, data analyses, lab protocols |
| **Content Creation** | Writing & Research, Media & Content, Learning & Knowledge | 11 skills | Articles, videos, knowledge bases |

Each workflow progresses through distinct stages, but all three share common cross-cutting concerns for debugging, security, documentation, and knowledge management.

**Workflow Stream Overview**

```mermaid
graph TB
    subgraph development["Development Workflow Stream"]
        dev_ideation["Ideation & Design"]
        dev_implement["Implementation"]
        dev_test["Testing & QA"]
        dev_secure["Security Validation"]
        dev_deploy["Deployment & Review"]
    end
    
    subgraph scientific["Scientific Research Workflow Stream"]
        sci_data["Data Acquisition"]
        sci_compute["Computational Analysis"]
        sci_lab["Lab Integration"]
        sci_document["Publication & Documentation"]
    end
    
    subgraph content["Content Creation Workflow Stream"]
        content_research["Research & Source Gathering"]
        content_ideate["Ideation & Outlining"]
        content_produce["Content Production"]
        content_enhance["Enhancement & Refinement"]
        content_manage["Knowledge Management"]
    end
    
    subgraph crosscut["Cross-Cutting Concerns"]
        debug["Debugging & Error Analysis<br/>root-cause-tracing<br/>systematic-debugging"]
        security["Security & Testing<br/>defense-in-depth<br/>ffuf_claude_skill<br/>webapp-testing"]
        docs["Documentation<br/>docx, pdf, pptx, xlsx<br/>internal-comms"]
        knowledge["Knowledge Management<br/>tapestry<br/>ship-learn-next"]
    end
    
    dev_ideation --> dev_implement
    dev_implement --> dev_test
    dev_test --> dev_secure
    dev_secure --> dev_deploy
    
    sci_data --> sci_compute
    sci_compute --> sci_lab
    sci_lab --> sci_document
    
    content_research --> content_ideate
    content_ideate --> content_produce
    content_produce --> content_enhance
    content_enhance --> content_manage
    
    dev_implement -.-> debug
    dev_test -.-> security
    dev_deploy -.-> docs
    
    sci_compute -.-> debug
    sci_document -.-> docs
    
    content_produce -.-> docs
    content_manage -.-> knowledge
    
    knowledge -.-> content_research
    knowledge -.-> sci_document
```

Sources: [README.md:17-91]()

## Shared Cross-Cutting Concerns

While the three workflow streams serve different domains, they all depend on four categories of skills that cut across domain boundaries:

### Debugging and Error Analysis

Two skills provide systematic approaches to diagnosing failures across all workflows:

- **`root-cause-tracing`** [README.md:37]() - Traces errors deep in execution back to their original trigger
- **`systematic-debugging`** [README.md:83]() - Applies when encountering any bug, test failure, or unexpected behavior

These skills are applicable whether debugging scientific computation failures, development test failures, or content production pipeline issues.

### Security and Testing

Four skills provide multi-layered security validation and web testing capabilities:

- **`defense-in-depth`** [README.md:81]() - Multi-layered testing and security best practices
- **`ffuf_claude_skill`** [README.md:80]() - Fuzzing and vulnerability analysis
- **`webapp-testing`** [README.md:82]() - Playwright-based web application testing
- **`pypict-claude-skill`** [README.md:30]() - Pairwise combinatorial test case design

These apply to development workflows (securing code), scientific workflows (validating web-based research tools), and content workflows (testing content delivery platforms).

### Documentation and Output Generation

The four document processing skills support output generation across all workflows:

- **`docx`** [README.md:18]() - Word documents with tracked changes, comments, formatting
- **`pdf`** [README.md:19]() - Text extraction, table parsing, annotation
- **`pptx`** [README.md:20]() - Slide generation and template management
- **`xlsx`** [README.md:21]() - Spreadsheet manipulation, formulas, charts

Development teams use these for design documents and status reports via **`internal-comms`** [README.md:53](). Scientists use them for research papers and data visualizations. Content creators use them for formatted output and data presentation.

### Knowledge Management and Feedback Loops

Two skills create feedback loops that improve subsequent work:

- **`tapestry`** [README.md:59]() - Interlinks and summarizes related documents into knowledge networks
- **`ship-learn-next`** [README.md:60]() - Iterates on what to build or learn next based on feedback

These skills capture learnings from completed workflows and feed them back into future planning stages across all three streams.

Sources: [README.md:17-21](), [README.md:37](), [README.md:59-60](), [README.md:80-83]()

## Skill Interaction Patterns

**Cross-Category Skill Dependencies**

```mermaid
graph LR
    subgraph development_cat["Development & Code Tools"]
        tdd["test-driven-development"]
        git_worktrees["using-git-worktrees"]
        finish_branch["finishing-a-development-branch"]
        artifacts["artifacts-builder"]
    end
    
    subgraph collab_cat["Collaboration & PM"]
        git_push["git-pushing"]
        review_impl["review-implementing"]
        test_fix["test-fixing"]
    end
    
    subgraph security_cat["Security & Web Testing"]
        webapp_test["webapp-testing"]
        defense["defense-in-depth"]
        sys_debug["systematic-debugging"]
    end
    
    subgraph data_cat["Data & Analysis"]
        root_cause["root-cause-tracing"]
    end
    
    subgraph doc_cat["Document Skills"]
        docx["docx"]
        pptx["pptx"]
    end
    
    subgraph utility_cat["Utility & Automation"]
        internal_comms["internal-comms"]
    end
    
    tdd --> test_fix
    git_worktrees --> git_push
    finish_branch --> review_impl
    artifacts --> webapp_test
    
    test_fix --> sys_debug
    sys_debug --> root_cause
    
    review_impl --> docx
    finish_branch --> internal_comms
    
    webapp_test --> defense
    
    docx --> internal_comms
```

This diagram shows representative dependencies between skills from different categories. For example:
- **`test-driven-development`** generates tests that may fail, requiring **`test-fixing`**
- **`test-fixing`** may need **`systematic-debugging`** for complex failures
- **`systematic-debugging`** can escalate to **`root-cause-tracing`** for deep execution traces
- **`finishing-a-development-branch`** produces documentation using **`internal-comms`**, which uses **`docx`**

Sources: [README.md:27-32](), [README.md:37](), [README.md:53](), [README.md:73-76](), [README.md:82-83]()

## Category Utilization by Workflow

Different workflows emphasize different category combinations:

**Workflow-Category Matrix**

```mermaid
graph TB
    subgraph workflows["Workflow Streams"]
        dev_workflow["Development Workflow"]
        sci_workflow["Scientific Workflow"]
        content_workflow["Content Workflow"]
    end
    
    subgraph categories["Skill Categories"]
        direction TB
        dev_tools["Development & Code Tools<br/>7 skills"]
        collab["Collaboration & PM<br/>4 skills"]
        security["Security & Testing<br/>4 skills"]
        
        sci_research["Scientific & Research<br/>4 skills"]
        data_analysis["Data & Analysis<br/>2 skills"]
        
        writing["Writing & Research<br/>5 skills"]
        media["Media & Content<br/>4 skills"]
        learning["Learning & Knowledge<br/>2 skills"]
        
        docs["Document Skills<br/>4 skills"]
    end
    
    dev_workflow --> dev_tools
    dev_workflow --> collab
    dev_workflow --> security
    dev_workflow --> docs
    
    sci_workflow --> sci_research
    sci_workflow --> data_analysis
    sci_workflow --> docs
    
    content_workflow --> writing
    content_workflow --> media
    content_workflow --> learning
    content_workflow --> docs
    
    dev_tools -.->|uses| security
    security -.->|uses| data_analysis
    
    sci_research -.->|uses| data_analysis
    
    writing -.->|uses| media
    media -.->|uses| learning
```

**Category Utilization Summary:**

| Category | Development | Scientific | Content | Multi-Workflow |
|----------|-------------|------------|---------|----------------|
| Development & Code Tools | Primary | - | - | No |
| Collaboration & PM | Primary | - | - | No |
| Security & Web Testing | Primary | Secondary | - | Yes (via testing) |
| Scientific & Research Tools | - | Primary | - | No |
| Data & Analysis | Secondary | Primary | - | Yes (debugging) |
| Writing & Research | - | - | Primary | No |
| Media & Content | - | - | Primary | No |
| Learning & Knowledge | Secondary | Secondary | Primary | Yes (feedback loops) |
| Document Skills | Secondary | Secondary | Secondary | **Yes (all workflows)** |
| Utility & Automation | Secondary | - | Secondary | Yes (meta-tools) |

The **Document Skills** category is the only one used as a secondary concern across all three workflows, making it the most universally applicable cross-cutting category.

Sources: [README.md:3-13](), [README.md:17-91]()

## Workflow Entry and Exit Points

**Complete Workflow Integration Pattern**

```mermaid
graph TB
    subgraph entry["Entry Points"]
        brainstorm["brainstorming<br/>Initial ideation"]
        sci_db["scientific-databases<br/>Data sourcing"]
        article_extract["article-extractor<br/>Content sourcing"]
    end
    
    subgraph dev_path["Development Path"]
        tdd["test-driven-development"]
        git_work["using-git-worktrees"]
        artifacts_b["artifacts-builder"]
        webapp["webapp-testing"]
        defense_d["defense-in-depth"]
    end
    
    subgraph sci_path["Scientific Path"]
        sci_pkg["scientific-packages<br/>58 Python packages"]
        sci_integ["scientific-integrations<br/>Lab automation"]
        sci_think["scientific-thinking<br/>Analysis & writing"]
    end
    
    subgraph content_path["Content Path"]
        research_writer["content-research-writer"]
        youtube["youtube-transcript"]
        image_enh["image-enhancer"]
    end
    
    subgraph exit["Exit Points & Knowledge Capture"]
        internal_comm["internal-comms<br/>Status reports"]
        tapestry_exit["tapestry<br/>Knowledge networks"]
        ship_learn["ship-learn-next<br/>Feedback loops"]
        doc_output["docx/pdf/pptx<br/>Final documents"]
    end
    
    brainstorm --> tdd
    brainstorm --> research_writer
    
    sci_db --> sci_pkg
    
    article_extract --> research_writer
    article_extract --> youtube
    
    tdd --> git_work
    git_work --> artifacts_b
    artifacts_b --> webapp
    webapp --> defense_d
    
    sci_pkg --> sci_integ
    sci_integ --> sci_think
    
    research_writer --> image_enh
    youtube --> research_writer
    
    defense_d --> internal_comm
    sci_think --> doc_output
    image_enh --> doc_output
    
    internal_comm --> tapestry_exit
    doc_output --> tapestry_exit
    tapestry_exit --> ship_learn
    
    ship_learn -.->|informs next| brainstorm
    ship_learn -.->|informs next| sci_db
    ship_learn -.->|informs next| article_extract
```

This diagram shows representative skill sequences within each workflow:

**Development Path:**
1. **`brainstorming`** → **`test-driven-development`** → **`using-git-worktrees`**
2. **`artifacts-builder`** → **`webapp-testing`** → **`defense-in-depth`**
3. Exit via **`internal-comms`** using **`docx`**

**Scientific Path:**
1. **`scientific-databases`** → **`scientific-packages`** → **`scientific-integrations`**
2. **`scientific-thinking`** for analysis and documentation
3. Exit via **`docx`**/**`pdf`** for publication

**Content Path:**
1. **`article-extractor`**/**`youtube-transcript`** → **`content-research-writer`**
2. **`image-enhancer`** for visual content
3. Exit via **`docx`**/**`pptx`** for formatted output

All paths converge at **`tapestry`** for knowledge capture, which feeds **`ship-learn-next`** to inform future work cycles.

Sources: [README.md:26](), [README.md:27](), [README.md:28](), [README.md:42-46](), [README.md:51-54](), [README.md:59-60](), [README.md:65-67](), [README.md:82]()

## Multi-Skill Collaboration Scenarios

### Scenario 1: Development Bug Resolution

When a test fails during development, multiple skills collaborate:

```mermaid
graph LR
    fail["Test Failure<br/>Detected"]
    test_fixing["test-fixing<br/>Proposes patches"]
    sys_debug["systematic-debugging<br/>Structured approach"]
    root_trace["root-cause-tracing<br/>Deep execution trace"]
    worktree["using-git-worktrees<br/>Isolated fix environment"]
    review["review-implementing<br/>Validate fix"]
    
    fail --> test_fixing
    test_fixing --> sys_debug
    sys_debug --> root_trace
    root_trace --> worktree
    worktree --> review
```

**Skill Sequence:**
1. **`test-fixing`** [README.md:75]() detects failure and proposes initial patch
2. If patch is insufficient, **`systematic-debugging`** [README.md:83]() applies structured diagnosis
3. For deep issues, **`root-cause-tracing`** [README.md:37]() traces back to original trigger
4. **`using-git-worktrees`** [README.md:28]() creates isolated environment for fix
5. **`review-implementing`** [README.md:74]() validates fix against specifications

### Scenario 2: Scientific Research Publication

Producing a research paper involves skills from multiple categories:

```mermaid
graph LR
    data["scientific-databases<br/>Data acquisition"]
    compute["scientific-packages<br/>Analysis computation"]
    analyze["scientific-thinking<br/>Result interpretation"]
    write["content-research-writer<br/>Writing with citations"]
    format["docx<br/>Manuscript formatting"]
    visualize["pptx<br/>Figure preparation"]
    
    data --> compute
    compute --> analyze
    analyze --> write
    write --> format
    analyze --> visualize
    visualize --> format
```

**Skill Sequence:**
1. **`scientific-databases`** [README.md:43]() accesses 26 databases for source data
2. **`scientific-packages`** [README.md:45]() uses 58 Python packages for computation
3. **`scientific-thinking`** [README.md:46]() interprets results and checks methodology
4. **`content-research-writer`** [README.md:52]() drafts manuscript with citations
5. **`pptx`** [README.md:20]() creates figures and diagrams
6. **`docx`** [README.md:18]() formats final manuscript with tracked changes

### Scenario 3: Content Production with Multimedia

Creating comprehensive content with multiple media types:

```mermaid
graph TB
    sources["Source Materials"]
    article["article-extractor"]
    youtube["youtube-transcript"]
    epub["claude-epub-skill"]
    
    research["content-research-writer"]
    video["video-downloader"]
    images["image-enhancer"]
    
    draft["Draft Content"]
    tapestry_k["tapestry"]
    ship["ship-learn-next"]
    
    sources --> article
    sources --> youtube
    sources --> epub
    
    article --> research
    youtube --> research
    epub --> research
    
    sources --> video
    sources --> images
    
    research --> draft
    video --> draft
    images --> draft
    
    draft --> tapestry_k
    tapestry_k --> ship
```

**Skill Sequence:**
1. **`article-extractor`** [README.md:51](), **`youtube-transcript`** [README.md:65](), **`claude-epub-skill`** [README.md:68]() gather text sources
2. **`content-research-writer`** [README.md:52]() synthesizes into draft with citations
3. **`video-downloader`** [README.md:66]() and **`image-enhancer`** [README.md:67]() prepare multimedia assets
4. **`tapestry`** [README.md:59]() links draft to related content in knowledge network
5. **`ship-learn-next`** [README.md:60]() captures learnings for next iteration

Sources: [README.md:28](), [README.md:37](), [README.md:43-46](), [README.md:51-52](), [README.md:59-60](), [README.md:65-68](), [README.md:74-75](), [README.md:83]()

## Cross-Workflow Skill Reuse

Some skills are reusable across multiple workflows with minimal adaptation:

**Multi-Workflow Skills**

| Skill | Primary Workflow | Secondary Applications | Reusability Factor |
|-------|------------------|------------------------|-------------------|
| **`systematic-debugging`** | Development | Scientific computation debugging | High |
| **`root-cause-tracing`** | Development | Scientific pipeline failures, content build errors | High |
| **`docx`**/**`pdf`**/**`pptx`**/**`xlsx`** | All workflows | Universal documentation | **Very High** |
| **`tapestry`** | Content | Development documentation, scientific literature management | High |
| **`ship-learn-next`** | Content | Development iteration planning, research project planning | Medium |
| **`brainstorming`** | Development | Scientific hypothesis generation, content ideation | Medium |
| **`webapp-testing`** | Development | Scientific web tool validation, content platform testing | Medium |
| **`csv-data-summarizer-claude-skill`** | Data Analysis | Scientific data exploration, development metrics | Medium |

The document processing skills (**`docx`**, **`pdf`**, **`pptx`**, **`xlsx`**) have the highest reusability factor as they support output generation for all workflows.

Sources: [README.md:17-21](), [README.md:37](), [README.md:54](), [README.md:59-60](), [README.md:82-83]()

## Workflow Transition Points

Skills that facilitate transitions between workflow stages or between different workflows:

**Transition Facilitator Skills**

```mermaid
graph TB
    subgraph stage_transitions["Stage Transitions Within Workflow"]
        finish["finishing-a-development-branch<br/>Dev → Review transition"]
        meeting["meeting-insights-analyzer<br/>Planning → Action transition"]
    end
    
    subgraph workflow_transitions["Between-Workflow Transitions"]
        tapestry_trans["tapestry<br/>Links insights across workflows"]
        internal_c["internal-comms<br/>Dev updates to stakeholders"]
    end
    
    subgraph feedback_transitions["Feedback Loop Transitions"]
        ship_l["ship-learn-next<br/>Completed → Next iteration"]
    end
    
    finish -.->|produces| internal_c
    meeting -.->|informs| tapestry_trans
    internal_c -.->|feeds| tapestry_trans
    tapestry_trans -.->|enables| ship_l
```

- **`finishing-a-development-branch`** [README.md:29]() - Guides transition from development to review/merge
- **`meeting-insights-analyzer`** [README.md:76]() - Transforms discussions into actionable items
- **`tapestry`** [README.md:59]() - Creates connections between artifacts from different workflows
- **`internal-comms`** [README.md:53]() - Translates technical work into stakeholder communications
- **`ship-learn-next`** [README.md:60]() - Closes feedback loop to start next cycle

Sources: [README.md:29](), [README.md:53](), [README.md:59-60](), [README.md:76]()

## Summary

Cross-cutting workflows demonstrate that the registry's categorical organization is a convenience for discovery, not a constraint on usage. Real-world workflows combine skills from multiple categories:

- **Three parallel streams** (Development, Scientific, Content) serve different domains but share structural patterns
- **Four cross-cutting concerns** (debugging, security, documentation, knowledge management) apply universally
- **Document skills** have the highest cross-workflow applicability
- **Feedback loop skills** (**`tapestry`**, **`ship-learn-next`**) connect workflow outputs back to inputs
- **Multi-skill collaboration** is the norm rather than the exception

For detailed step-by-step breakdowns of each workflow, see the child pages: [Development Workflow](#4.1), [Scientific Research Workflow](#4.2), and [Content Creation Workflow](#4.3).

Sources: [README.md:1-106]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how skills from the registry work together to support a complete software development lifecycle. It covers the progression from initial brainstorming through test-driven implementation, Git-based version control, automated testing, security validation, and deployment workflows.

For information about scientific research workflows, see [Scientific Research Workflow](#4.2). For content creation workflows, see [Content Creation Workflow](#4.3). For general skill categorization, see [Development & Code Tools](#2.2).

**Sources:** [README.md:1-106]()

## Development Lifecycle Overview

The development workflow integrates 7 primary development skills with 4 collaboration skills, 4 security/testing skills, and 2 debugging skills to form a complete software delivery pipeline. The workflow is organized into four sequential phases with cross-cutting concerns that apply throughout.

### Workflow Phases

| Phase | Primary Skills | Purpose |
|-------|---------------|---------|
| **Ideation** | `brainstorming` | Transform rough ideas into structured designs |
| **Implementation** | `test-driven-development`, `using-git-worktrees`, `artifacts-builder`, `aws-skills` | Write code with TDD methodology in isolated environments |
| **Testing** | `pypict-claude-skill`, `webapp-testing`, `test-fixing` | Validate functionality with combinatorial and end-to-end tests |
| **Deployment** | `finishing-a-development-branch`, `git-pushing`, `review-implementing` | Complete work, merge changes, and deploy |

| Cross-Cutting Concern | Skills | Applied During |
|----------------------|--------|----------------|
| **Debugging** | `systematic-debugging`, `root-cause-tracing` | All phases when errors occur |
| **Security** | `defense-in-depth`, `ffuf_claude_skill` | Testing and pre-deployment phases |
| **Code Quality** | `move-code-quality-skill` | Implementation and review phases (Move language) |

**Sources:** [README.md:25-33](), [README.md:36-38](), [README.md:72-76](), [README.md:79-84]()

## Complete Development Workflow

### End-to-End Skill Integration

```mermaid
graph TB
    subgraph "Phase 1: Ideation"
        brainstorm["brainstorming<br/>obra/superpowers"]
    end
    
    subgraph "Phase 2: Implementation"
        tdd["test-driven-development<br/>obra/superpowers"]
        worktree["using-git-worktrees<br/>obra/superpowers"]
        artifacts["artifacts-builder<br/>anthropics/skills"]
        aws["aws-skills<br/>zxkane/aws-skills"]
        move_quality["move-code-quality-skill<br/>1NickPappas/move-code-quality-skill"]
    end
    
    subgraph "Phase 3: Testing & Validation"
        pict["pypict-claude-skill<br/>omkamal/pypict-claude-skill"]
        webapp["webapp-testing<br/>anthropics/skills"]
        test_fix["test-fixing<br/>mhattingpete/claude-skills-marketplace"]
        defense["defense-in-depth<br/>obra/superpowers"]
        ffuf["ffuf_claude_skill<br/>jthack/ffuf_claude_skill"]
    end
    
    subgraph "Phase 4: Deployment"
        finish["finishing-a-development-branch<br/>obra/superpowers"]
        push["git-pushing<br/>mhattingpete/claude-skills-marketplace"]
        review["review-implementing<br/>mhattingpete/claude-skills-marketplace"]
    end
    
    subgraph "Cross-Cutting: Debugging"
        systematic["systematic-debugging<br/>obra/superpowers"]
        trace["root-cause-tracing<br/>obra/superpowers"]
    end
    
    brainstorm --> tdd
    tdd --> worktree
    worktree --> artifacts
    worktree --> aws
    artifacts --> pict
    aws --> pict
    
    tdd -.->|"Move language"| move_quality
    
    pict --> webapp
    webapp --> test_fix
    test_fix --> defense
    defense --> ffuf
    
    ffuf --> finish
    finish --> push
    push --> review
    
    systematic -.->|"applies to"| tdd
    systematic -.->|"applies to"| pict
    systematic -.->|"applies to"| webapp
    
    trace -.->|"applies to"| test_fix
    trace -.->|"applies to"| ffuf
```

**Sources:** [README.md:25-33](), [README.md:36-38](), [README.md:72-84]()

## Phase 1: Ideation and Planning

### Brainstorming Skill

The `brainstorming` skill initiates the development workflow by transforming rough ideas into structured designs through systematic questioning and alternative exploration.

**Skill Location:** `obra/superpowers/tree/main/skills/brainstorming`

**Usage Pattern:**
- Input: Rough concept or problem statement
- Process: Structured questioning, alternative exploration
- Output: Fully-formed design specification

**Transition to Implementation:** Once a design is solidified, the workflow transitions to test-driven development where specifications are encoded as tests before implementation begins.

**Sources:** [README.md:54-55]()

## Phase 2: Implementation with TDD

### Test-Driven Development Entry Point

The `test-driven-development` skill enforces TDD methodology as the primary implementation approach. This skill should be invoked **before writing any implementation code** for features or bugfixes.

**Skill Location:** `obra/superpowers/tree/main/skills/test-driven-development`

**TDD Workflow:**

```mermaid
stateDiagram-v2
    [*] --> WriteTest
    WriteTest --> RunTest
    RunTest --> TestFails: Red
    TestFails --> WriteCode
    WriteCode --> RunTest
    RunTest --> TestPasses: Green
    TestPasses --> Refactor
    Refactor --> RunTest
    RunTest --> NextFeature: All Green
    NextFeature --> [*]
```

**Sources:** [README.md:27-27]()

### Git Worktrees for Isolation

The `using-git-worktrees` skill creates isolated development environments for parallel work streams without affecting the main working directory.

**Skill Location:** `obra/superpowers/blob/main/skills/using-git-worktrees/`

**Capabilities:**
- Smart directory selection for worktree placement
- Safety verification to prevent conflicts
- Isolated branch environments for parallel feature development

**Integration Point:** Use after selecting a feature to implement but before starting TDD cycles. Each worktree becomes a sandbox for a complete TDD iteration.

**Sources:** [README.md:28-28]()

### Artifact Builder for Frontend Development

The `artifacts-builder` skill provides tools for creating multi-component HTML artifacts using React, Tailwind CSS, and shadcn/ui for frontend development workflows.

**Skill Location:** `anthropics/skills/tree/main/artifacts-builder`

**Technology Stack:**
- React components
- Tailwind CSS for styling
- shadcn/ui component library

**Use Case:** Frontend feature implementation within TDD cycles, particularly for claude.ai artifact development.

**Sources:** [README.md:26-26]()

### AWS Development Skills

The `aws-skills` collection provides cloud development capabilities with infrastructure-as-code and serverless patterns.

**Skill Location:** `zxkane/aws-skills`

**Capabilities:**
- CDK (Cloud Development Kit) best practices
- Cost optimization through MCP servers
- Serverless and event-driven architecture patterns

**Integration Point:** Use during implementation when developing cloud-native applications or infrastructure components.

**Sources:** [README.md:31-31]()

### Code Quality Analysis (Move Language)

The `move-code-quality-skill` enforces language-specific best practices for Move smart contracts.

**Skill Location:** `1NickPappas/move-code-quality-skill`

**Analysis Criteria:**
- Compliance with Move 2024 Edition standards
- Move Book Code Quality Checklist validation

**Integration Point:** Apply after implementation but before testing phase for Move language projects.

**Sources:** [README.md:32-32]()

## Phase 3: Testing and Validation

### Combinatorial Test Design

The `pypict-claude-skill` generates optimized test suites using PICT (Pairwise Independent Combinatorial Testing) methodology.

**Skill Location:** `omkamal/pypict-claude-skill`

**Test Generation Approach:**

```mermaid
graph LR
    requirements["Requirements/Code"] --> parameters["Identify Parameters"]
    parameters --> combinations["Generate Combinations"]
    combinations --> pairwise["Apply Pairwise Coverage"]
    pairwise --> suite["Optimized Test Suite"]
```

**Output:** Comprehensive test cases with pairwise coverage, reducing test suite size while maintaining coverage.

**Sources:** [README.md:30-30]()

### Web Application Testing

The `webapp-testing` skill provides Playwright-based toolkit for interacting with and testing local web applications.

**Skill Location:** `anthropics/skills/tree/main/webapp-testing`

**Testing Capabilities:**
- Browser automation via Playwright
- Local application interaction
- End-to-end test execution

**Integration Point:** Use after unit tests pass to validate integration and user-facing functionality.

**Sources:** [README.md:82-82]()

### Test Failure Resolution

The `test-fixing` skill detects failing tests and proposes patches or fixes.

**Skill Location:** `mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/test-fixing`

**Workflow:**

| Step | Action | Skill Role |
|------|--------|-----------|
| 1 | Detect test failure | Parse test output |
| 2 | Analyze failure cause | Root cause identification |
| 3 | Propose fix | Generate patch |
| 4 | Validate fix | Re-run tests |

**Sources:** [README.md:75-75]()

### Security Validation

Two complementary skills provide security testing:

**Defense-in-Depth Strategy**

**Skill Location:** `obra/superpowers/blob/main/skills/defense-in-depth`

Implements multi-layered testing and security best practices across the application stack.

**FFUF Fuzzing**

**Skill Location:** `jthack/ffuf_claude_skill`

Integrates Claude with FFUF (Fuzz Faster U Fool) for vulnerability scanning and fuzzing analysis.

**Security Testing Sequence:**
1. Apply `defense-in-depth` principles during architecture review
2. Execute `ffuf_claude_skill` for automated vulnerability scanning
3. Address findings before deployment phase

**Sources:** [README.md:80-81]()

## Phase 4: Review and Deployment

### Branch Completion Workflow

The `finishing-a-development-branch` skill orchestrates the completion of development work.

**Skill Location:** `obra/superpowers/tree/main/skills/finishing-a-development-branch`

**Capabilities:**
- Present clear workflow options
- Handle chosen completion path
- Ensure clean branch state

**Decision Points:**

```mermaid
graph TB
    start["Development Complete"] --> assess["finishing-a-development-branch"]
    assess --> merge_ready{"Ready to Merge?"}
    merge_ready -->|Yes| push["git-pushing"]
    merge_ready -->|No| more_work["Continue Development"]
    push --> review_impl["review-implementing"]
    review_impl --> deployed["Deployed"]
    more_work --> start
```

**Sources:** [README.md:29-29]()

### Git Operations Automation

The `git-pushing` skill automates Git operations and repository interactions.

**Skill Location:** `mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/git-pushing`

**Automated Operations:**
- Push commits to remote
- Branch management
- Repository state synchronization

**Sources:** [README.md:73-73]()

### Implementation Review

The `review-implementing` skill evaluates code implementation against specifications.

**Skill Location:** `mhattingpete/claude-skills-marketplace/tree/main/engineering-workflow-plugin/skills/review-implementing`

**Review Process:**
- Alignment with design specifications
- Implementation plan validation
- Pre-merge quality gates

**Sources:** [README.md:74-74]()

## Cross-Cutting Debugging Concerns

### Systematic Debugging

The `systematic-debugging` skill should be invoked when encountering **any** bug, test failure, or unexpected behavior **before proposing fixes**.

**Skill Location:** `obra/superpowers/blob/main/skills/systematic-debugging`

**Application Points:**
- During TDD when tests fail unexpectedly
- During integration testing when behavior deviates from expectations
- During security testing when vulnerabilities are discovered

**Debugging Methodology:**

```mermaid
graph TD
    observe["Observe Behavior"] --> reproduce["Reproduce Issue"]
    reproduce --> isolate["Isolate Problem"]
    isolate --> hypothesis["Form Hypothesis"]
    hypothesis --> test_hyp["Test Hypothesis"]
    test_hyp --> confirmed{"Confirmed?"}
    confirmed -->|No| hypothesis
    confirmed -->|Yes| fix["Implement Fix"]
```

**Sources:** [README.md:83-83]()

### Root Cause Tracing

The `root-cause-tracing` skill traces execution paths backward from error manifestation to original trigger.

**Skill Location:** `obra/superpowers/tree/main/skills/root-cause-tracing`

**Use Case:** When errors occur deep in the execution stack and the triggering condition is not immediately apparent.

**Tracing Process:**
- Start at error manifestation point
- Trace execution backward through call stack
- Identify original trigger condition
- Map causal relationship

**Sources:** [README.md:37-37]()

## Skill-to-Repository Mapping

### External Repository Locations

| Skill | Repository | Path |
|-------|-----------|------|
| `brainstorming` | `obra/superpowers` | `/skills/brainstorming` |
| `test-driven-development` | `obra/superpowers` | `/skills/test-driven-development` |
| `using-git-worktrees` | `obra/superpowers` | `/skills/using-git-worktrees/` |
| `finishing-a-development-branch` | `obra/superpowers` | `/skills/finishing-a-development-branch` |
| `systematic-debugging` | `obra/superpowers` | `/skills/systematic-debugging` |
| `defense-in-depth` | `obra/superpowers` | `/skills/defense-in-depth` |
| `root-cause-tracing` | `obra/superpowers` | `/skills/root-cause-tracing` |
| `artifacts-builder` | `anthropics/skills` | `/artifacts-builder` |
| `webapp-testing` | `anthropics/skills` | `/webapp-testing` |
| `pypict-claude-skill` | `omkamal/pypict-claude-skill` | Root |
| `aws-skills` | `zxkane/aws-skills` | Root |
| `move-code-quality-skill` | `1NickPappas/move-code-quality-skill` | Root |
| `ffuf_claude_skill` | `jthack/ffuf_claude_skill` | Root |
| `git-pushing` | `mhattingpete/claude-skills-marketplace` | `/engineering-workflow-plugin/skills/git-pushing` |
| `review-implementing` | `mhattingpete/claude-skills-marketplace` | `/engineering-workflow-plugin/skills/review-implementing` |
| `test-fixing` | `mhattingpete/claude-skills-marketplace` | `/engineering-workflow-plugin/skills/test-fixing` |

**Sources:** [README.md:25-84]()

## Workflow Integration Example

### Complete Feature Development Cycle

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Brain as brainstorming
    participant TDD as test-driven-development
    participant Worktree as using-git-worktrees
    participant PICT as pypict-claude-skill
    participant WebTest as webapp-testing
    participant Debug as systematic-debugging
    participant Finish as finishing-a-development-branch
    participant Push as git-pushing
    participant Review as review-implementing
    
    Dev->>Brain: "Need user login feature"
    Brain->>Dev: Structured design
    Dev->>TDD: Begin implementation
    TDD->>Worktree: Create isolated environment
    Worktree->>TDD: Branch ready
    
    loop TDD Cycle
        TDD->>TDD: Write test (Red)
        TDD->>TDD: Implement (Green)
        TDD->>TDD: Refactor
    end
    
    TDD->>PICT: Generate test cases
    PICT->>WebTest: Pairwise test suite
    WebTest->>WebTest: Execute E2E tests
    
    alt Test Failure
        WebTest->>Debug: Test fails
        Debug->>TDD: Root cause identified
    end
    
    WebTest->>Finish: All tests pass
    Finish->>Push: Ready to merge
    Push->>Review: Code pushed
    Review->>Dev: Deployed
```

**Sources:** [README.md:25-84]()

## Skill Selection Guidelines

### When to Use Each Skill

| Scenario | Recommended Skill | Phase |
|----------|------------------|-------|
| Starting new feature | `brainstorming` → `test-driven-development` | Ideation → Implementation |
| Need parallel work streams | `using-git-worktrees` | Implementation |
| Building frontend artifacts | `artifacts-builder` | Implementation |
| Deploying to AWS | `aws-skills` | Implementation |
| Validating Move smart contracts | `move-code-quality-skill` | Implementation |
| Designing comprehensive tests | `pypict-claude-skill` | Testing |
| Testing web applications | `webapp-testing` | Testing |
| Test failures occur | `test-fixing` → `systematic-debugging` | Testing |
| Pre-deployment security | `defense-in-depth` → `ffuf_claude_skill` | Testing |
| Deep execution errors | `root-cause-tracing` | Cross-cutting |
| Any bug or unexpected behavior | `systematic-debugging` | Cross-cutting |
| Ready to merge | `finishing-a-development-branch` | Deployment |
| Pushing changes | `git-pushing` | Deployment |
| Pre-merge review | `review-implementing` | Deployment |

**Sources:** [README.md:25-84]()

## Multi-Repository Development Pattern

The development workflow spans multiple external repositories, following the registry's hub-and-spoke architecture. Skills are distributed across:

- **Anthropic Official** (`anthropics/skills`): `artifacts-builder`, `webapp-testing`
- **obra Community Hub** (`obra/superpowers`): TDD, Git worktrees, brainstorming, debugging, security
- **Specialized Contributors**: PICT testing, AWS development, Move quality, fuzzing

This distributed architecture means developers typically:
1. Access the registry at `BehiSecc/awesome-claude-skills` for discovery
2. Navigate to external repositories for skill implementation
3. Integrate skills into their Claude workflows
4. Contribute improvements back to respective repositories

For more information on repository ecosystem structure, see [Repository Ecosystem](#3).

**Sources:** [README.md:1-106]()

---

# Page: Scientific Research Workflow

# Scientific Research Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how skills from the Scientific & Research Tools category integrate to support a complete research pipeline, from initial data acquisition through computational analysis, laboratory automation, and final documentation. The workflow demonstrates how four specialized skills hosted at K-Dense-AI/claude-scientific-skills work together across research stages.

For information about standalone scientific tools, see [Scientific & Research Tools](#2.4). For general document creation workflows, see [Content Creation Workflow](#4.3). For code-based research implementation, see [Development Workflow](#4.1).

**Sources:** [README.md:42-47]()

## Workflow Overview

The scientific research workflow consists of four sequential stages, each supported by dedicated Claude skills. The pipeline begins with data retrieval from external sources, progresses through computational analysis, optionally integrates with laboratory equipment, and concludes with documentation and publication preparation.

### Research Pipeline Stages

```mermaid
graph TB
    subgraph "Stage 1: Data Acquisition"
        databases["scientific-databases<br/>26 database sources"]
        pubmed["PubMed queries"]
        pubchem["PubChem compounds"]
        uniprot["UniProt proteins"]
        chembl["ChEMBL bioactivity"]
        alphafold["AlphaFold structures"]
    end
    
    subgraph "Stage 2: Computational Analysis"
        packages["scientific-packages<br/>58 Python packages"]
        bioinf["Bioinformatics analysis"]
        cheminf["Cheminformatics processing"]
        ml["Machine learning models"]
        dataproc["Data transformations"]
    end
    
    subgraph "Stage 3: Lab Integration"
        integrations["scientific-integrations<br/>Platform automation"]
        benchling["Benchling notebooks"]
        dnanexus["DNAnexus workflows"]
        opentrons["Opentrons protocols"]
        labflow["Lab workflow management"]
    end
    
    subgraph "Stage 4: Documentation"
        thinking["scientific-thinking<br/>Document processing"]
        analysis["Methodology analysis"]
        viz["Visualization tools"]
        writing["Scientific writing"]
        doc_skills["Document skills<br/>docx, pdf, pptx"]
    end
    
    databases --> packages
    pubmed --> bioinf
    pubchem --> cheminf
    uniprot --> bioinf
    chembl --> cheminf
    alphafold --> bioinf
    
    packages --> integrations
    bioinf --> labflow
    cheminf --> labflow
    ml --> analysis
    dataproc --> analysis
    
    integrations --> thinking
    benchling --> writing
    dnanexus --> writing
    opentrons --> writing
    labflow --> writing
    
    thinking --> doc_skills
    analysis --> doc_skills
    viz --> doc_skills
    writing --> doc_skills
```

**Sources:** [README.md:42-47]()

## Stage 1: Data Acquisition with scientific-databases

The `scientific-databases` skill provides access to 26 external scientific data repositories. This skill acts as the entry point for research workflows, enabling Claude to query and retrieve structured data from domain-specific databases.

### Database Coverage by Domain

| Domain | Databases | Primary Use Cases |
|--------|-----------|-------------------|
| **Biomedical Literature** | PubMed | Citation retrieval, literature review, hypothesis validation |
| **Chemical Compounds** | PubChem, ChEMBL | Compound properties, drug discovery, structure-activity relationships |
| **Protein Data** | UniProt, AlphaFold DB | Sequence analysis, structure prediction, functional annotation |
| **Genomics** | NCBI databases | Gene expression, variant analysis, sequence alignment |
| **Specialized Repositories** | 20+ additional sources | Domain-specific data (crystallography, metabolomics, etc.) |

### Typical Query Patterns

The `scientific-databases` skill supports multiple retrieval patterns depending on research objectives:

1. **Literature Search**: Query PubMed for publications matching specific keywords, authors, or MeSH terms
2. **Compound Lookup**: Retrieve chemical structures and properties from PubChem using compound IDs or SMILES notation
3. **Protein Investigation**: Access sequence data, structural predictions, and functional annotations from UniProt/AlphaFold
4. **Cross-Database Validation**: Correlate findings across multiple databases to verify hypotheses

**Sources:** [README.md:43]()

## Stage 2: Computational Analysis with scientific-packages

The `scientific-packages` skill provides Claude access to 58 specialized Python packages for processing and analyzing scientific data. This stage transforms raw data from Stage 1 into actionable insights through computational methods.

### Package Distribution

```mermaid
graph LR
    packages["scientific-packages<br/>58 packages total"]
    
    subgraph "Bioinformatics Domain"
        bio["Sequence analysis<br/>Structure prediction<br/>Phylogenetics"]
    end
    
    subgraph "Cheminformatics Domain"
        chem["Molecular modeling<br/>Descriptor calculation<br/>QSAR analysis"]
    end
    
    subgraph "Machine Learning Domain"
        ml["Model training<br/>Feature engineering<br/>Prediction pipelines"]
    end
    
    subgraph "Data Analysis Domain"
        data["Statistical testing<br/>Visualization<br/>Data transformation"]
    end
    
    packages --> bio
    packages --> chem
    packages --> ml
    packages --> data
```

### Analysis Workflow Example

A typical computational analysis workflow using `scientific-packages`:

1. **Data Ingestion**: Load data retrieved from `scientific-databases` into pandas/numpy arrays
2. **Preprocessing**: Clean, normalize, and transform data using domain-specific packages
3. **Analysis Execution**: Apply statistical tests, machine learning models, or domain algorithms
4. **Results Generation**: Export processed data, statistical summaries, and visualizations
5. **Validation**: Cross-check results using alternative packages or methods

**Integration Point**: The output from this stage feeds directly into `scientific-integrations` for experimental validation or `scientific-thinking` for interpretation.

**Sources:** [README.md:45]()

## Stage 3: Lab Integration with scientific-integrations

The `scientific-integrations` skill connects Claude to laboratory automation platforms and workflow management systems. This stage bridges computational predictions with physical experiments.

### Supported Platforms

| Platform | Capability | Workflow Integration |
|----------|------------|---------------------|
| **Benchling** | Electronic lab notebook (ELN), inventory management | Document experimental protocols, track sample lineage |
| **DNAnexus** | Genomics data platform, workflow execution | Coordinate large-scale sequencing pipelines |
| **Opentrons** | Liquid handling robot automation | Generate and execute lab protocols programmatically |
| **Additional Platforms** | Various LIMS and automation systems | Domain-specific laboratory workflows |

### Laboratory Workflow Coordination

```mermaid
graph TB
    compute["Computational Results<br/>from scientific-packages"]
    
    subgraph "scientific-integrations Interface"
        protocol["Protocol Generation"]
        execution["Workflow Execution"]
        tracking["Sample Tracking"]
        results["Results Collection"]
    end
    
    subgraph "Physical Lab Platforms"
        benchling_plat["Benchling<br/>ELN & inventory"]
        dnanexus_plat["DNAnexus<br/>Genomics workflows"]
        opentrons_plat["Opentrons<br/>Robot automation"]
    end
    
    compute --> protocol
    protocol --> execution
    
    execution --> benchling_plat
    execution --> dnanexus_plat
    execution --> opentrons_plat
    
    benchling_plat --> tracking
    dnanexus_plat --> tracking
    opentrons_plat --> tracking
    
    tracking --> results
    results --> compute
```

### Automation Patterns

The `scientific-integrations` skill enables two primary automation patterns:

1. **Prediction-to-Experiment Loop**: Computational models from `scientific-packages` generate experimental designs that are executed via platform APIs, with results fed back to refine models
2. **High-Throughput Screening**: Automated protocols execute repetitive experiments (e.g., compound testing) with minimal human intervention, using Opentrons for liquid handling and Benchling for data recording

**Sources:** [README.md:44]()

## Stage 4: Documentation with scientific-thinking

The `scientific-thinking` skill provides tools for analyzing methodology, creating visualizations, and processing scientific writing. This stage transforms experimental results into publishable research outputs.

### Documentation Capabilities

The `scientific-thinking` skill encompasses:

- **Methodology Analysis**: Evaluate experimental designs, identify confounding variables, suggest controls
- **Visualization Tools**: Generate publication-quality figures, plots, and diagrams from analysis results
- **Scientific Writing Support**: Structure manuscripts, check citation formatting, maintain consistent terminology
- **Document Processing**: Parse and extract information from scientific papers and reports

### Cross-Category Integration

Scientific documentation workflows leverage skills from multiple categories:

| Task | Primary Skill | Supporting Skills |
|------|--------------|-------------------|
| Manuscript Drafting | `scientific-thinking` | `docx` (formatting), `internal-comms` (status updates) |
| Figure Generation | `scientific-thinking` | `pptx` (slide decks), `image-enhancer` (quality improvement) |
| Literature Review | `scientific-thinking` | `article-extractor` (web scraping), `content-research-writer` (citations) |
| Supplementary Materials | `scientific-thinking` | `xlsx` (data tables), `pdf` (compilation) |

### Publication Workflow

```mermaid
graph TB
    exp_results["Experimental Results<br/>from scientific-integrations"]
    comp_results["Computational Results<br/>from scientific-packages"]
    
    subgraph "scientific-thinking Processing"
        method["Methodology Review"]
        viz["Visualization Generation"]
        interp["Results Interpretation"]
        draft["Manuscript Drafting"]
    end
    
    subgraph "Document Skills Cross-Integration"
        docx_skill["docx skill<br/>Word formatting"]
        pptx_skill["pptx skill<br/>Presentation slides"]
        xlsx_skill["xlsx skill<br/>Supplementary tables"]
        pdf_skill["pdf skill<br/>Final compilation"]
    end
    
    subgraph "External Skills"
        research_writer["content-research-writer<br/>Citations & references"]
        article_extract["article-extractor<br/>Literature retrieval"]
    end
    
    exp_results --> method
    comp_results --> method
    method --> viz
    viz --> interp
    interp --> draft
    
    draft --> docx_skill
    viz --> pptx_skill
    method --> xlsx_skill
    
    docx_skill --> pdf_skill
    pptx_skill --> pdf_skill
    xlsx_skill --> pdf_skill
    
    article_extract --> draft
    research_writer --> draft
```

**Sources:** [README.md:46](), [README.md:17-21](), [README.md:50-56]()

## Complete Research Pipeline

The following diagram illustrates how all four scientific skills work together in a typical research project, from initial hypothesis to published results.

### End-to-End Workflow Architecture

```mermaid
graph TB
    hypothesis["Research Hypothesis"]
    
    subgraph "Data Layer"
        db_skill["scientific-databases<br/>K-Dense-AI repo"]
        pubmed_api["PubMed API"]
        pubchem_api["PubChem API"]
        uniprot_api["UniProt API"]
        alphafold_api["AlphaFold DB API"]
        other_dbs["23+ other databases"]
    end
    
    subgraph "Computation Layer"
        pkg_skill["scientific-packages<br/>K-Dense-AI repo"]
        bioinf_pkgs["Bioinformatics packages"]
        chem_pkgs["Cheminformatics packages"]
        ml_pkgs["ML/AI packages"]
        stats_pkgs["Statistical packages"]
    end
    
    subgraph "Experimental Layer"
        int_skill["scientific-integrations<br/>K-Dense-AI repo"]
        benchling_api["Benchling API"]
        dnanexus_api["DNAnexus API"]
        opentrons_api["Opentrons API"]
        other_platforms["Other LIMS/automation"]
    end
    
    subgraph "Documentation Layer"
        think_skill["scientific-thinking<br/>K-Dense-AI repo"]
        method_tools["Methodology analysis"]
        viz_tools["Visualization tools"]
        writing_tools["Writing assistance"]
    end
    
    subgraph "Publication Layer"
        doc_skills["document-skills<br/>Anthropic official"]
        manuscripts["Manuscripts"]
        presentations["Presentations"]
        supplements["Supplementary data"]
    end
    
    hypothesis --> db_skill
    
    db_skill --> pubmed_api
    db_skill --> pubchem_api
    db_skill --> uniprot_api
    db_skill --> alphafold_api
    db_skill --> other_dbs
    
    pubmed_api --> pkg_skill
    pubchem_api --> pkg_skill
    uniprot_api --> pkg_skill
    alphafold_api --> pkg_skill
    other_dbs --> pkg_skill
    
    pkg_skill --> bioinf_pkgs
    pkg_skill --> chem_pkgs
    pkg_skill --> ml_pkgs
    pkg_skill --> stats_pkgs
    
    bioinf_pkgs --> int_skill
    chem_pkgs --> int_skill
    ml_pkgs --> int_skill
    stats_pkgs --> int_skill
    
    int_skill --> benchling_api
    int_skill --> dnanexus_api
    int_skill --> opentrons_api
    int_skill --> other_platforms
    
    benchling_api --> think_skill
    dnanexus_api --> think_skill
    opentrons_api --> think_skill
    other_platforms --> think_skill
    
    think_skill --> method_tools
    think_skill --> viz_tools
    think_skill --> writing_tools
    
    method_tools --> doc_skills
    viz_tools --> doc_skills
    writing_tools --> doc_skills
    
    doc_skills --> manuscripts
    doc_skills --> presentations
    doc_skills --> supplements
```

**Sources:** [README.md:42-47]()

## Cross-Category Skill Dependencies

Scientific research workflows depend on skills from multiple categories beyond the core Scientific & Research Tools category. The following table maps workflow stages to supporting skills.

### Supporting Skill Matrix

| Workflow Stage | Primary Category | Supporting Categories | Specific Skills |
|----------------|-----------------|----------------------|-----------------|
| **Literature Review** | Scientific & Research Tools | Writing & Research, Media & Content | `article-extractor`, `youtube-transcript`, `claude-epub-skill` |
| **Data Processing** | Scientific & Research Tools | Data & Analysis | `csv-data-summarizer-claude-skill` |
| **Code Implementation** | Scientific & Research Tools | Development & Code Tools | `test-driven-development`, `systematic-debugging` |
| **Results Visualization** | Scientific & Research Tools | Document Skills | `pptx`, `xlsx` |
| **Manuscript Preparation** | Scientific & Research Tools | Document Skills, Writing & Research | `docx`, `content-research-writer` |
| **Collaboration** | Scientific & Research Tools | Collaboration & Project Management | `git-pushing`, `review-implementing` |

### Debug and Quality Assurance

Research workflows frequently encounter errors requiring systematic debugging:

1. **Data Pipeline Failures**: Use `root-cause-tracing` from Data & Analysis to trace errors in multi-stage data transformations
2. **Code Errors in Analysis**: Apply `systematic-debugging` from Security & Web Testing before proposing fixes to statistical or ML code
3. **Test Failures**: Deploy `test-fixing` from Collaboration & Project Management for regression tests in analysis pipelines

**Sources:** [README.md:36-38](), [README.md:72-76](), [README.md:79-84]()

## Workflow Patterns and Use Cases

### Pattern 1: Drug Discovery Pipeline

```mermaid
graph LR
    target["Identify Protein Target<br/>scientific-databases:UniProt"]
    compounds["Screen Compounds<br/>scientific-databases:PubChem"]
    predict["Predict Binding<br/>scientific-packages:cheminformatics"]
    validate["Lab Validation<br/>scientific-integrations:Opentrons"]
    analyze["Analyze Results<br/>scientific-packages:statistics"]
    document["Document Findings<br/>scientific-thinking+docx"]
    
    target --> compounds
    compounds --> predict
    predict --> validate
    validate --> analyze
    analyze --> document
```

### Pattern 2: Genomics Analysis Pipeline

```mermaid
graph LR
    sequence["Retrieve Sequences<br/>scientific-databases:NCBI"]
    align["Sequence Alignment<br/>scientific-packages:bioinformatics"]
    variant["Variant Calling<br/>scientific-integrations:DNAnexus"]
    annotate["Functional Annotation<br/>scientific-packages:genomics"]
    visualize["Generate Figures<br/>scientific-thinking:visualization"]
    publish["Create Manuscript<br/>scientific-thinking+docx"]
    
    sequence --> align
    align --> variant
    variant --> annotate
    annotate --> visualize
    visualize --> publish
```

### Pattern 3: Literature-Driven Hypothesis Testing

```mermaid
graph LR
    literature["Extract Literature<br/>scientific-databases:PubMed"]
    hypothesis["Formulate Hypothesis<br/>scientific-thinking:analysis"]
    retrieve["Retrieve Data<br/>scientific-databases:multiple"]
    compute["Computational Test<br/>scientific-packages:ML+stats"]
    interpret["Interpret Results<br/>scientific-thinking:methodology"]
    write["Write Paper<br/>scientific-thinking+docx"]
    
    literature --> hypothesis
    hypothesis --> retrieve
    retrieve --> compute
    compute --> interpret
    interpret --> write
```

**Sources:** [README.md:42-47]()

## Repository Structure

All four scientific skills are hosted in the same GitHub organization and repository, providing a cohesive skill ecosystem for research workflows.

### K-Dense-AI Organization Structure

| Skill Name | Repository Path | Lines in README |
|------------|----------------|-----------------|
| `scientific-databases` | github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-databases | [README.md:43]() |
| `scientific-integrations` | github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-integrations | [README.md:44]() |
| `scientific-packages` | github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-packages | [README.md:45]() |
| `scientific-thinking` | github.com/K-Dense-AI/claude-scientific-skills/tree/main/scientific-thinking | [README.md:46]() |

This centralized repository structure indicates intentional design for skill interoperability. Unlike other categories where skills may come from diverse sources, the scientific skills are maintained as a unified collection by K-Dense-AI.

**Sources:** [README.md:42-47]()

## Quantitative Skill Coverage

The scientific skills provide extensive coverage of research tools and platforms:

| Metric | Value | Skill Source |
|--------|-------|--------------|
| **Scientific Databases** | 26 | `scientific-databases` |
| **Python Packages** | 58 | `scientific-packages` |
| **Platform Integrations** | 5+ (Benchling, DNAnexus, Opentrons, etc.) | `scientific-integrations` |
| **Document Analysis Tools** | Unspecified | `scientific-thinking` |

This makes the Scientific & Research Tools category one of the most comprehensive single-domain collections in the registry, with 89+ integrated external resources (26 databases + 58 packages + 5+ platforms).

**Sources:** [README.md:43](), [README.md:45](), [README.md:44]()

---

# Page: Content Creation Workflow

# Content Creation Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document details the **content creation workflow** that integrates skills from the Writing & Research, Media & Content, Learning & Knowledge, and Document Skills categories. The workflow covers the complete content pipeline: research (gathering information from articles, videos, and books), ideation (brainstorming and planning), production (writing and creating), enhancement (improving quality and formatting), and knowledge management (organizing and building feedback loops).

For development-focused workflows, see [Development Workflow](#4.1). For scientific research pipelines, see [Scientific Research Workflow](#4.2). For skill-specific details, refer to the individual category pages: [Writing & Research](#2.5), [Media & Content](#2.7), [Learning & Knowledge](#2.6), and [Document Skills](#2.1).

**Sources**: [README.md:1-106]()

---

## Complete Content Creation Pipeline

The content creation workflow operates as a five-phase pipeline with feedback loops connecting knowledge management back to research, enabling iterative improvement.

### Pipeline Architecture Diagram

```mermaid
graph TB
    subgraph Research["Phase 1: Research"]
        article_extractor["article-extractor<br/>Extract web articles"]
        youtube_transcript["youtube-transcript<br/>Fetch video transcripts"]
        epub_skill["claude-epub-skill<br/>Parse ebook contents"]
        video_downloader["video-downloader<br/>Download videos"]
    end
    
    subgraph Ideation["Phase 2: Ideation"]
        brainstorming["brainstorming<br/>Transform ideas into designs"]
        ship_learn_next["ship-learn-next<br/>Iterate on next steps"]
    end
    
    subgraph Production["Phase 3: Production"]
        content_research_writer["content-research-writer<br/>Write with citations"]
        internal_comms["internal-comms<br/>Status reports & updates"]
        family_history["family-history-research<br/>Genealogy projects"]
    end
    
    subgraph Enhancement["Phase 4: Enhancement"]
        image_enhancer["image-enhancer<br/>Improve screenshots"]
        docx["docx<br/>Word formatting"]
        pptx["pptx<br/>Presentation slides"]
        pdf["pdf<br/>PDF generation"]
        xlsx["xlsx<br/>Spreadsheet tables"]
    end
    
    subgraph Knowledge["Phase 5: Knowledge Management"]
        tapestry["tapestry<br/>Interlink documents"]
        knowledge_loop["ship-learn-next<br/>Feedback analysis"]
    end
    
    article_extractor --> brainstorming
    youtube_transcript --> brainstorming
    epub_skill --> brainstorming
    video_downloader --> brainstorming
    
    brainstorming --> content_research_writer
    brainstorming --> internal_comms
    brainstorming --> family_history
    ship_learn_next --> content_research_writer
    
    content_research_writer --> image_enhancer
    internal_comms --> docx
    internal_comms --> pptx
    content_research_writer --> pdf
    family_history --> docx
    
    image_enhancer --> tapestry
    docx --> tapestry
    pptx --> tapestry
    pdf --> tapestry
    xlsx --> tapestry
    
    tapestry --> knowledge_loop
    knowledge_loop -.->|feedback| article_extractor
    knowledge_loop -.->|feedback| youtube_transcript
    knowledge_loop -.->|feedback| brainstorming
```

**Sources**: [README.md:50-68](), [README.md:17-21](), [README.md:58-60]()

---

## Phase 1: Research - Information Gathering

The research phase uses four specialized skills to collect source material from diverse formats. Each skill targets a specific content type and provides structured extraction capabilities.

### Research Skills Mapping

| Skill | Repository | Input Format | Output |
|-------|-----------|--------------|---------|
| `article-extractor` | michalparkola/tapestry-skills-for-claude-code | Web URLs | Full text + metadata |
| `youtube-transcript` | michalparkola/tapestry-skills-for-claude-code | YouTube URLs | Video transcripts + summaries |
| `claude-epub-skill` | smerchek/claude-epub-skill | EPUB files | Parsed book contents |
| `video-downloader` | ComposioHQ/awesome-claude-skills | Video URLs | Downloaded media files |

**Sources**: [README.md:51](), [README.md:65](), [README.md:68](), [README.md:66]()

### Research Phase Data Flow

```mermaid
graph LR
    subgraph Inputs["Content Sources"]
        web["Web Articles<br/>URLs"]
        yt["YouTube Videos<br/>URLs"]
        books["EPUB Books<br/>Files"]
        media["Video Platforms<br/>URLs"]
    end
    
    subgraph Tools["Extraction Tools"]
        extractor["article-extractor"]
        transcript["youtube-transcript"]
        epub["claude-epub-skill"]
        downloader["video-downloader"]
    end
    
    subgraph Outputs["Structured Data"]
        text["Article text<br/>+ metadata"]
        trans["Transcripts<br/>+ summaries"]
        chapters["Book contents<br/>+ structure"]
        files["Video files<br/>+ offline access"]
    end
    
    web --> extractor
    yt --> transcript
    books --> epub
    media --> downloader
    
    extractor --> text
    transcript --> trans
    epub --> chapters
    downloader --> files
    
    text --> next["To Ideation Phase"]
    trans --> next
    chapters --> next
    files --> next
```

**Key Characteristics**:
- **Parallel Extraction**: All four skills operate independently, allowing simultaneous research across multiple sources
- **Format Diversity**: Supports text (articles), audio (transcripts), structured documents (books), and binary media (videos)
- **Metadata Preservation**: Skills maintain source attribution, timestamps, and structural information

**Sources**: [README.md:51](), [README.md:65](), [README.md:66](), [README.md:68]()

---

## Phase 2: Ideation - Structured Planning

Ideation transforms raw research into actionable plans using two complementary skills: `brainstorming` for exploration and `ship-learn-next` for iterative refinement.

### Ideation Skill Responsibilities

```mermaid
graph TB
    subgraph Input["Research Data"]
        research["Extracted articles<br/>Transcripts<br/>Book contents"]
    end
    
    subgraph brainstorming_process["brainstorming"]
        rough_ideas["Rough ideas"]
        structured_questions["Structured questioning"]
        alternatives["Alternative exploration"]
        formed_designs["Fully-formed designs"]
        
        rough_ideas --> structured_questions
        structured_questions --> alternatives
        alternatives --> formed_designs
    end
    
    subgraph ship_learn_process["ship-learn-next"]
        feedback_analysis["Feedback analysis"]
        next_iteration["What to build/learn next"]
        priority["Prioritization"]
        
        feedback_analysis --> next_iteration
        next_iteration --> priority
    end
    
    research --> rough_ideas
    research --> feedback_analysis
    
    formed_designs --> production["To Production Phase"]
    priority --> production
    
    formed_designs -.->|feedback loop| feedback_analysis
```

**Workflow Pattern**:
1. **Divergent Thinking** (`brainstorming`): Explores multiple angles, questions assumptions, generates alternatives
2. **Convergent Refinement** (`ship-learn-next`): Analyzes feedback, prioritizes directions, determines next steps
3. **Iterative Cycles**: Designs feed back into analysis for continuous improvement

**Sources**: [README.md:54](), [README.md:60]()

---

## Phase 3: Production - Content Creation

Production phase skills transform structured plans into finished content. Three primary skills handle different content types: `content-research-writer` for long-form content, `internal-comms` for organizational communications, and `family-history-research` for specialized genealogy projects.

### Production Skills Architecture

```mermaid
graph TB
    subgraph Plans["From Ideation"]
        design["Fully-formed designs"]
        priorities["Prioritized tasks"]
    end
    
    subgraph content_research_writer_system["content-research-writer"]
        research_conduct["Conduct research"]
        citations["Add citations"]
        hooks["Improve hooks"]
        outline_iter["Iterate outlines"]
        section_feedback["Real-time section feedback"]
        
        research_conduct --> citations
        citations --> hooks
        hooks --> outline_iter
        outline_iter --> section_feedback
    end
    
    subgraph internal_comms_system["internal-comms"]
        status_reports["Status reports"]
        leadership_updates["Leadership updates"]
        org_comms["Organizational messages"]
        
        status_reports --> org_comms
        leadership_updates --> org_comms
    end
    
    subgraph family_history_system["family-history-research"]
        research_planning["Research planning"]
        genealogy_projects["Genealogy projects"]
        
        research_planning --> genealogy_projects
    end
    
    design --> research_conduct
    design --> status_reports
    priorities --> research_planning
    
    section_feedback --> high_quality["High-quality long-form content"]
    org_comms --> internal_docs["Internal documents"]
    genealogy_projects --> research_docs["Research documentation"]
    
    high_quality --> enhancement["To Enhancement Phase"]
    internal_docs --> enhancement
    research_docs --> enhancement
```

**Production Capabilities**:

| Skill | Repository | Use Case | Key Features |
|-------|-----------|----------|--------------|
| `content-research-writer` | ComposioHQ/awesome-claude-skills | Long-form content | Research integration, citations, iterative feedback |
| `internal-comms` | anthropics/skills | Organizational updates | Status reports, leadership communications |
| `family-history-research` | emaynard/claude-family-history-research-skill | Genealogy research | Research planning, project assistance |

**Sources**: [README.md:52](), [README.md:53](), [README.md:55]()

---

## Phase 4: Enhancement - Quality & Formatting

Enhancement transforms raw content into polished, presentation-ready materials. This phase integrates one media enhancement tool and four document formatting skills.

### Enhancement Pipeline

```mermaid
graph LR
    subgraph RawContent["Raw Content"]
        text_content["Text documents"]
        screenshots["Screenshots"]
        data_tables["Data & tables"]
    end
    
    subgraph MediaEnhancement["Media Processing"]
        image_enhancer["image-enhancer<br/>Improve quality"]
    end
    
    subgraph DocumentFormatting["Document Formatting"]
        docx_skill["docx<br/>Word docs<br/>tracked changes"]
        pptx_skill["pptx<br/>Presentations<br/>layouts"]
        pdf_skill["pdf<br/>Extract/merge<br/>annotate"]
        xlsx_skill["xlsx<br/>Spreadsheets<br/>formulas/charts"]
    end
    
    subgraph OutputFormats["Polished Output"]
        enhanced_images["Enhanced visuals"]
        formatted_docs["Formatted documents"]
        presentations["Slide decks"]
        reports["PDF reports"]
        spreadsheets["Data tables"]
    end
    
    screenshots --> image_enhancer
    image_enhancer --> enhanced_images
    
    text_content --> docx_skill
    text_content --> pptx_skill
    text_content --> pdf_skill
    data_tables --> xlsx_skill
    
    docx_skill --> formatted_docs
    pptx_skill --> presentations
    pdf_skill --> reports
    xlsx_skill --> spreadsheets
    
    enhanced_images --> km["To Knowledge Management"]
    formatted_docs --> km
    presentations --> km
    reports --> km
    spreadsheets --> km
```

**Document Skill Capabilities**:

- **`docx`**: Create/edit Word documents with tracked changes, comments, formatting [README.md:18]()
- **`pptx`**: Generate slides with layouts and templates [README.md:20]()
- **`pdf`**: Extract text/tables, merge, annotate PDFs [README.md:19]()
- **`xlsx`**: Manipulate spreadsheets with formulas, charts, transformations [README.md:21]()
- **`image-enhancer`**: Improve screenshot quality [README.md:67]()

**Sources**: [README.md:17-21](), [README.md:67]()

---

## Phase 5: Knowledge Management - Organization & Feedback

The final phase builds knowledge networks from completed content and establishes feedback loops for continuous improvement. Two skills operate in tandem: `tapestry` for document interlinking and `ship-learn-next` for iterative planning.

### Knowledge Management System

```mermaid
graph TB
    subgraph EnhancedContent["Enhanced Content"]
        docs["Formatted documents"]
        presentations["Slide decks"]
        reports["PDF reports"]
        images["Enhanced images"]
    end
    
    subgraph tapestry_system["tapestry"]
        interlink["Interlink documents"]
        summarize["Summarize relationships"]
        network_build["Build knowledge networks"]
        
        interlink --> summarize
        summarize --> network_build
    end
    
    subgraph ship_learn_system["ship-learn-next"]
        feedback_collect["Collect feedback"]
        iteration_plan["Plan next iteration"]
        learning_track["Track learning progress"]
        
        feedback_collect --> iteration_plan
        iteration_plan --> learning_track
    end
    
    subgraph Outputs["Knowledge Artifacts"]
        knowledge_net["Knowledge networks"]
        feedback_insights["Feedback insights"]
        next_actions["Next action items"]
    end
    
    docs --> interlink
    presentations --> interlink
    reports --> interlink
    images --> interlink
    
    network_build --> knowledge_net
    network_build --> feedback_collect
    
    learning_track --> feedback_insights
    learning_track --> next_actions
    
    next_actions -.->|restart cycle| research_phase["Phase 1: Research"]
    feedback_insights -.->|inform| ideation_phase["Phase 2: Ideation"]
```

**Feedback Loop Mechanisms**:

1. **Document Interlinking** (`tapestry`): Connects related content into networks, revealing gaps and relationships
2. **Iterative Planning** (`ship-learn-next`): Analyzes network gaps to determine what to build/learn next
3. **Cycle Restart**: Insights from knowledge networks feed back into research phase, identifying new sources to explore

**Sources**: [README.md:59](), [README.md:60]()

---

## Cross-Phase Integration Patterns

Skills from different phases integrate through three primary patterns:

### Integration Pattern 1: Research-to-Production

```mermaid
graph LR
    subgraph Pattern1["Research Citation Flow"]
        extract["article-extractor<br/>Extract source"]
        metadata["Metadata preservation"]
        writer["content-research-writer<br/>Add citations"]
    end
    
    extract --> metadata
    metadata --> writer
```

The `article-extractor` preserves source URLs and metadata, which `content-research-writer` uses for automatic citation generation.

**Sources**: [README.md:51](), [README.md:52]()

### Integration Pattern 2: Production-to-Enhancement

```mermaid
graph LR
    subgraph Pattern2["Document Generation Flow"]
        writer["content-research-writer<br/>Generate text"]
        comms["internal-comms<br/>Create reports"]
        format["Document skills<br/>(docx/pptx/pdf/xlsx)"]
    end
    
    writer --> format
    comms --> format
```

Production skills generate raw text that document formatting skills transform into professional formats.

**Sources**: [README.md:52](), [README.md:53](), [README.md:17-21]()

### Integration Pattern 3: Enhancement-to-Knowledge

```mermaid
graph LR
    subgraph Pattern3["Knowledge Network Building"]
        enhanced["Enhanced documents"]
        tapestry_link["tapestry<br/>Interlink"]
        network["Knowledge networks"]
        feedback_loop["ship-learn-next<br/>Analyze gaps"]
    end
    
    enhanced --> tapestry_link
    tapestry_link --> network
    network --> feedback_loop
    feedback_loop -.->|identify missing sources| research["Research phase"]
```

Enhanced documents feed into knowledge networks, which identify gaps that restart the research cycle.

**Sources**: [README.md:59](), [README.md:60]()

---

## Example Workflow: Blog Article Creation

This concrete example demonstrates how the five phases integrate for a typical blog article project.

### Workflow Execution Sequence

| Phase | Skills Used | Input | Output |
|-------|-------------|-------|--------|
| 1. Research | `article-extractor`, `youtube-transcript` | Topic keywords, 5 article URLs, 2 YouTube URLs | Extracted text, 2 video transcripts |
| 2. Ideation | `brainstorming` | Raw research data | Structured outline with 3 alternative angles |
| 3. Production | `content-research-writer` | Chosen outline | 2000-word article with 12 citations |
| 4. Enhancement | `image-enhancer`, `docx` | Draft article, 4 screenshots | Formatted Word doc with enhanced visuals |
| 5. Knowledge | `tapestry` | Completed article | Linked to 8 related documents in knowledge network |

**Feedback Loop**: `ship-learn-next` analyzes article performance, identifying 3 underexplored topics for next research cycle.

**Sources**: [README.md:51](), [README.md:65](), [README.md:54](), [README.md:52](), [README.md:67](), [README.md:18](), [README.md:59](), [README.md:60]()

---

## Example Workflow: Internal Status Report

For organizational communications, the workflow emphasizes efficiency and standardization.

### Status Report Pipeline

```mermaid
graph LR
    subgraph Week1["Week 1"]
        collect["Collect team updates"]
        draft["brainstorming<br/>Structure report"]
        write["internal-comms<br/>Generate report"]
        format["pptx<br/>Slide format"]
    end
    
    subgraph Week2["Week 2"]
        link["tapestry<br/>Link to previous reports"]
        analyze["ship-learn-next<br/>Identify trends"]
        improve["Iterate template"]
    end
    
    collect --> draft
    draft --> write
    write --> format
    format --> link
    link --> analyze
    analyze --> improve
    improve -.->|refine process| draft
```

**Key Optimizations**:
- **Template Reuse**: `internal-comms` maintains consistent structure across reports
- **Trend Analysis**: `tapestry` links historical reports, revealing patterns
- **Process Improvement**: `ship-learn-next` identifies repetitive sections for automation

**Sources**: [README.md:53](), [README.md:54](), [README.md:20](), [README.md:59](), [README.md:60]()

---

## Specialized Content Types

### Genealogy Research Workflow

The `family-history-research` skill provides a specialized production path:

```mermaid
graph TB
    subgraph SpecializedFlow["Genealogy-Specific Flow"]
        plan["family-history-research<br/>Plan research project"]
        sources["Identify historical sources"]
        extract["article-extractor<br/>Extract records"]
        document["docx<br/>Family tree document"]
        organize["tapestry<br/>Link generations"]
    end
    
    plan --> sources
    sources --> extract
    extract --> document
    document --> organize
```

This workflow bypasses `brainstorming` and `content-research-writer`, using domain-specific planning instead.

**Sources**: [README.md:55](), [README.md:51](), [README.md:18](), [README.md:59]()

### Video Content Analysis

For video-heavy research, `youtube-transcript` and `video-downloader` work in parallel:

```mermaid
graph LR
    subgraph VideoFlow["Video Content Pipeline"]
        url["YouTube URL"]
        transcript_get["youtube-transcript<br/>Get transcript"]
        video_get["video-downloader<br/>Download file"]
        analyze["Parallel analysis"]
        combine["Combine insights"]
    end
    
    url --> transcript_get
    url --> video_get
    transcript_get --> analyze
    video_get --> analyze
    analyze --> combine
```

**Use Case**: Transcripts enable text-based analysis while downloaded files support frame-by-frame visual review.

**Sources**: [README.md:65](), [README.md:66]()

---

## Feedback Loop Mechanics

The `ship-learn-next` skill establishes two types of feedback loops:

### Immediate Feedback (Within Project)

```mermaid
graph TB
    subgraph ImmediateFeedback["Within-Project Iteration"]
        produce["Production phase"]
        review["Initial review"]
        gaps["ship-learn-next<br/>Identify gaps"]
        research_more["Research phase<br/>(additional sources)"]
        improve["Improve production"]
    end
    
    produce --> review
    review --> gaps
    gaps --> research_more
    research_more --> improve
    improve -.->|iterate| review
```

**Sources**: [README.md:60]()

### Long-Term Feedback (Across Projects)

```mermaid
graph TB
    subgraph LongTermFeedback["Cross-Project Learning"]
        project1["Project 1 complete"]
        network1["tapestry<br/>Build network"]
        insights["ship-learn-next<br/>Analyze patterns"]
        project2["Project 2 planning"]
    end
    
    project1 --> network1
    network1 --> insights
    insights --> project2
    project2 -.->|contributes to| network1
```

**Pattern**: Each completed project adds to the knowledge network, making subsequent projects more informed.

**Sources**: [README.md:59](), [README.md:60]()

---

## Common Integration Points with Other Workflows

Content creation workflows intersect with development and scientific workflows at several points:

### Document Skills as Shared Infrastructure

```mermaid
graph TB
    subgraph ContentWorkflow["Content Creation"]
        content["content-research-writer"]
    end
    
    subgraph DevWorkflow["Development Workflow"]
        dev_docs["Code documentation"]
    end
    
    subgraph SciWorkflow["Scientific Workflow"]
        sci_docs["Research papers"]
    end
    
    subgraph SharedInfra["Shared Document Skills"]
        docx_shared["docx"]
        pdf_shared["pdf"]
        pptx_shared["pptx"]
    end
    
    content --> docx_shared
    dev_docs --> docx_shared
    sci_docs --> docx_shared
    
    content --> pdf_shared
    dev_docs --> pdf_shared
    sci_docs --> pdf_shared
    
    content --> pptx_shared
    dev_docs --> pptx_shared
    sci_docs --> pptx_shared
```

**Cross-Reference**: See [Development Workflow](#4.1) for code documentation pipelines and [Scientific Research Workflow](#4.2) for paper writing processes.

**Sources**: [README.md:17-21](), [README.md:52](), [README.md:53]()

---

## Summary

The content creation workflow is a **five-phase pipeline** with feedback loops:

1. **Research**: Four skills extract content from web articles, videos, books, and media
2. **Ideation**: Two skills transform research into structured plans through brainstorming and iterative refinement
3. **Production**: Three skills generate long-form content, internal communications, and specialized research
4. **Enhancement**: Five skills improve quality and format output (one media enhancer, four document formatters)
5. **Knowledge Management**: Two skills build knowledge networks and establish feedback loops

**Key Characteristics**:
- **Parallel Execution**: Research skills operate independently
- **Feedback Loops**: Knowledge management feeds insights back to research and ideation
- **Shared Infrastructure**: Document formatting skills serve all three major workflows (content, development, scientific)
- **Specialization**: Some production skills target specific domains (genealogy, internal comms)

**Sources**: [README.md:17-21](), [README.md:50-68](), [README.md:58-60]()

---

# Page: Contributing to the Registry

# Contributing to the Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document describes the process for contributing to the Awesome Claude Skills registry, including the fork/pull request workflow, issue reporting mechanisms, and the meta-tools that facilitate skill creation. This page focuses on modifying the registry itself (the README.md file); for information about creating new skills to add to external repositories, see [Meta-Tools for Skill Creation](#5.1). For specific formatting and style guidelines, see [Contribution Guidelines](#5.2).

## Purpose and Scope

The contribution system enables community members to:
- Add new skill entries to the registry
- Update existing skill descriptions or links
- Report broken links or outdated information
- Propose new categories or reorganizations
- Improve documentation clarity

All contributions modify a single file: [README.md:1-106](). The registry contains no executable code—only curated metadata linking to external skill repositories.

## Registry Architecture

### Single-File Registry Structure

The entire registry is implemented in [README.md:1-106](), organized into the following sections:

```mermaid
graph TB
    subgraph "README.md Structure"
        header["Header<br/>[README.md:1-1]()"]
        toc["Table of Contents<br/>[README.md:3-13]()"]
        
        subgraph "Category Sections [lines 17-91]"
            cat1["Document Skills<br/>[README.md:17-21]()"]
            cat2["Development & Code Tools<br/>[README.md:25-32]()"]
            cat3["Data & Analysis<br/>[README.md:36-38]()"]
            cat4["Scientific & Research Tools<br/>[README.md:42-46]()"]
            cat5["Writing & Research<br/>[README.md:50-55]()"]
            cat6["Learning & Knowledge<br/>[README.md:58-60]()"]
            cat7["Media & Content<br/>[README.md:64-68]()"]
            cat8["Collaboration & Project Management<br/>[README.md:72-76]()"]
            cat9["Security & Web Testing<br/>[README.md:79-83]()"]
            cat10["Utility & Automation<br/>[README.md:87-91]()"]
        end
        
        contrib["Contribution Section<br/>[README.md:93-101]()"]
        contact["Contact Section<br/>[README.md:103-105]()"]
    end
    
    header --> toc
    toc --> cat1
    toc --> cat2
    toc --> cat3
    toc --> cat4
    toc --> cat5
    toc --> cat6
    toc --> cat7
    toc --> cat8
    toc --> cat9
    toc --> cat10
    
    cat1 --> contrib
    cat2 --> contrib
    cat3 --> contrib
    cat4 --> contrib
    cat5 --> contrib
    cat6 --> contrib
    cat7 --> contrib
    cat8 --> contrib
    cat9 --> contrib
    cat10 --> contrib
    
    contrib --> contact
```

**Sources:** [README.md:1-106]()

### Skill Entry Format

Each skill entry follows a consistent markdown format defined in lines 18-91:

| Component | Syntax | Example |
|-----------|--------|---------|
| List marker | `- ` | `- ` |
| Skill name (hyperlink) | `[name](url)` | `[docx](https://github.com/anthropics/skills/tree/main/document-skills/docx)` |
| Separator | ` - ` | ` - ` |
| Description | Free text ending with period | `Create, edit, analyze Word docs with tracked changes, comments, formatting.` |

Example from [README.md:18]():
```markdown
- [docx](https://github.com/anthropics/skills/tree/main/document-skills/docx) - Create, edit, analyze Word docs with tracked changes, comments, formatting.
```

**Sources:** [README.md:18-91]()

## Contribution Workflows

### Fork/Pull Request Process

The standard contribution workflow is documented in [README.md:93-99]():

```mermaid
graph TB
    original["BehiSecc/awesome-claude-skills<br/>Original Repository"]
    
    fork["Fork Repository<br/>(GitHub UI)"]
    clone["Clone Fork to Local<br/>git clone"]
    
    subgraph "Local Development"
        checkout["Create Feature Branch<br/>git checkout -b"]
        
        subgraph "Modify README.md"
            add_toc["Update Table of Contents<br/>[README.md:3-13]()"]
            add_category["Add/Modify Category Section<br/>[README.md:17-91]()"]
            format_entry["Format Skill Entry<br/>Markdown: - [name](url) - description"]
        end
        
        commit["Stage and Commit<br/>git add README.md<br/>git commit -m"]
        push["Push to Fork<br/>git push origin branch-name"]
    end
    
    pr["Create Pull Request<br/>(GitHub UI)"]
    review["Maintainer Review"]
    merge["Merge to Main"]
    
    original --> fork
    fork --> clone
    clone --> checkout
    checkout --> add_toc
    checkout --> add_category
    checkout --> format_entry
    
    add_toc --> commit
    add_category --> commit
    format_entry --> commit
    
    commit --> push
    push --> pr
    pr --> review
    review --> merge
    merge --> original
```

**Sources:** [README.md:93-99]()

### Step-by-Step Fork/PR Instructions

#### 1. Fork the Repository
Navigate to `https://github.com/BehiSecc/awesome-claude-skills` and click "Fork" in the GitHub UI.

#### 2. Clone Your Fork
```bash
git clone https://github.com/YOUR_USERNAME/awesome-claude-skills.git
cd awesome-claude-skills
```

#### 3. Create a Feature Branch
```bash
git checkout -b add-skill-name
```

#### 4. Modify README.md
Edit [README.md:1-106]() following these patterns:

**Adding a new skill to an existing category:**
- Locate the appropriate category section ([README.md:17-91]())
- Add a new line in the same format as surrounding entries
- Maintain alphabetical ordering within the category (optional but preferred)

Example addition to Development & Code Tools [README.md:25-32]():
```markdown
- [new-skill-name](https://github.com/username/skill-repo) - Brief description of capabilities.
```

**Adding a new category:**
- Add category link to Table of Contents [README.md:3-13]()
- Create new category section with appropriate emoji and header
- Add skill entries in standard format

#### 5. Commit Changes
```bash
git add README.md
git commit -m "Add [skill-name] to [category] category"
```

#### 6. Push to Your Fork
```bash
git push origin add-skill-name
```

#### 7. Create Pull Request
Navigate to your fork on GitHub and click "Compare & pull request". Provide:
- Clear title describing the change
- Description of the skill being added (if applicable)
- Verification that links work and descriptions are accurate

**Sources:** [README.md:93-99]()

### Issue Reporting Workflow

Alternative contribution path for users who do not wish to submit code changes directly, documented in [README.md:101]():

```mermaid
graph LR
    subgraph "Issue Types"
        broken["Broken Link"]
        outdated["Outdated Information"]
        suggestion["New Skill Suggestion"]
        improvement["Documentation Improvement"]
    end
    
    issue["Open GitHub Issue<br/>(BehiSecc/awesome-claude-skills)"]
    
    maintainer["Maintainer Triages"]
    
    subgraph "Resolution Paths"
        fix_direct["Maintainer Fixes Directly"]
        request_pr["Maintainer Requests PR from Reporter"]
        discussion["Discussion/Refinement"]
    end
    
    broken --> issue
    outdated --> issue
    suggestion --> issue
    improvement --> issue
    
    issue --> maintainer
    
    maintainer --> fix_direct
    maintainer --> request_pr
    maintainer --> discussion
    
    fix_direct --> close["Close Issue"]
    request_pr --> close
    discussion --> close
```

**Issue Reporting Guidelines:**

| Issue Type | Template |
|-----------|----------|
| **Broken Link** | Title: `[Broken Link] skill-name`<br/>Body: Link URL, observed behavior, suggested fix |
| **Outdated Info** | Title: `[Update] skill-name description`<br/>Body: Current text, proposed correction, source |
| **New Skill** | Title: `[New Skill] skill-name for category`<br/>Body: Repository URL, capabilities description, category justification |
| **Documentation** | Title: `[Docs] Improve section-name`<br/>Body: Current issue, proposed improvement |

**Sources:** [README.md:101]()

## Modification Patterns

### Adding Skills to Existing Categories

Current category distribution from [README.md:17-91]():

| Category | Line Range | Current Count | Pattern |
|----------|-----------|---------------|---------|
| Document Skills | 17-21 | 4 | Official Anthropic skills |
| Development & Code Tools | 25-32 | 7 | Mix of official and community |
| Data & Analysis | 36-38 | 2 | Community-focused |
| Scientific & Research Tools | 42-46 | 4 | Specialized collection (K-Dense-AI) |
| Writing & Research | 50-55 | 5 | Mixed sources |
| Learning & Knowledge | 58-60 | 2 | Single-source (tapestry-skills) |
| Media & Content | 64-68 | 4 | Community tools |
| Collaboration & Project Management | 72-76 | 4 | Engineering workflow focus |
| Security & Web Testing | 79-83 | 4 | Mixed official and community |
| Utility & Automation | 87-91 | 4 | Includes meta-tools |

When adding a skill:
1. Identify target category based on primary function
2. Follow existing entry format: `- [name](url) - description.`
3. Ensure description is concise (one sentence preferred)
4. Verify external link is accessible and points to skill documentation
5. Update Table of Contents [README.md:3-13]() if adding new category

**Sources:** [README.md:17-91]()

### Table of Contents Synchronization

The Table of Contents [README.md:3-13]() uses markdown anchor links to category headers:

```markdown
- [Category Name](#-category-name)
```

Pattern for category headers [README.md:17-91]():
```markdown
## 📄 Document Skills
## 🛠 Development & Code Tools
```

**Anchor generation rules:**
- Convert to lowercase
- Replace spaces with hyphens
- Remove special characters except emoji
- Keep emoji prefix in header but omit from anchor

Example:
- Header: `## 🔬 Scientific & Research Tools` [README.md:42]()
- Anchor: `#-scientific--research-tools` [README.md:7]()

**Sources:** [README.md:3-13](), [README.md:17-91]()

## Meta-Tools Integration

### Self-Referential Skill Creation System

The registry includes two meta-tools in the Utility & Automation category [README.md:87-91]() that facilitate creating new skills:

```mermaid
graph TB
    subgraph "Registry [README.md]"
        skill_creator["skill-creator<br/>[README.md:90]()<br/>Template/helper for building skills"]
        template_skill["template-skill<br/>[README.md:91]()<br/>Minimal skeleton structure"]
    end
    
    subgraph "External Repositories"
        creator_repo["anthropics/skills/skill-creator<br/>Provides guidance and templates"]
        template_repo["anthropics/skills/template-skill<br/>Project structure skeleton"]
    end
    
    developer["Skill Developer"]
    
    subgraph "New Skill Development"
        use_creator["Use skill-creator for guidance"]
        clone_template["Clone template-skill structure"]
        implement["Implement skill logic"]
        document["Write skill documentation"]
        publish["Publish to GitHub"]
    end
    
    subgraph "Registry Contribution"
        test_skill["Test skill implementation"]
        add_entry["Add entry to README.md"]
        submit_pr["Submit PR to registry"]
    end
    
    skill_creator --> creator_repo
    template_skill --> template_repo
    
    developer --> use_creator
    developer --> clone_template
    
    creator_repo --> use_creator
    template_repo --> clone_template
    
    use_creator --> implement
    clone_template --> implement
    implement --> document
    document --> publish
    
    publish --> test_skill
    test_skill --> add_entry
    add_entry --> submit_pr
    
    submit_pr --> skill_creator
    submit_pr --> template_skill
```

This creates a self-extending feedback loop where:
1. Registry documents meta-tools [README.md:90-91]()
2. Developers use meta-tools to create new skills
3. New skills are added back to registry via PR
4. Registry grows and documents more tools

**Sources:** [README.md:90-91]()

### Using Meta-Tools for Contribution

**skill-creator** [README.md:90]():
- Provides templates and helpers for building Claude skills
- Located at: `https://github.com/anthropics/skills/tree/main/skill-creator`
- Use when designing a new skill from scratch

**template-skill** [README.md:91]():
- Minimal skeleton for skill project structure
- Located at: `https://github.com/anthropics/skills/tree/main/template-skill`
- Use as starting point for skill implementation

**Workflow integration:**
1. Use `skill-creator` to plan skill capabilities and structure
2. Clone `template-skill` for basic project scaffolding
3. Implement skill functionality in external repository
4. Test skill with Claude
5. Add entry to registry [README.md:87-91]() following standard format
6. Submit PR per workflow documented in [README.md:93-99]()

**Sources:** [README.md:87-91](), [README.md:93-99]()

## Quality Guidelines

### Description Best Practices

Analysis of existing descriptions [README.md:18-91]() shows consistent patterns:

**Good description characteristics:**
- Single sentence format
- Action-oriented verbs (Create, Extract, Analyze, etc.)
- Specific capabilities mentioned
- No marketing language or subjectives

**Examples from registry:**

| Good | Poor (hypothetical) |
|------|---------------------|
| `Extract text, tables, metadata, merge & annotate PDFs.` [README.md:19]() | `Amazing PDF tool that will revolutionize your workflow!` |
| `Access to 26 scientific databases including PubMed, PubChem, UniProt, ChEMBL, and AlphaFold DB.` [README.md:43]() | `Comprehensive scientific database access solution.` |
| `Transform rough ideas into fully-formed designs through structured questioning and alternative exploration.` [README.md:54]() | `Great brainstorming tool for ideation.` |

**Description formula:**
```
[Primary Action] [Object Type] [Key Features/Methods] [Additional Capabilities]
```

**Sources:** [README.md:18-91]()

### Link Verification

All skill links must:
1. Point to a public GitHub repository or subdirectory
2. Lead to documentation (README.md or similar)
3. Be accessible without authentication
4. Contain actual skill implementation or instructions

**Common link patterns in registry:**

| Repository Type | Example from [README.md]() |
|----------------|--------------------------|
| Anthropic official | `https://github.com/anthropics/skills/tree/main/skill-name` [README.md:18-21, 26, 82, 90-91]() |
| Community collection | `https://github.com/obra/superpowers/tree/main/skills/skill-name` [README.md:27-29, 37, 54, 81, 83]() |
| Individual repository | `https://github.com/username/skill-repo` [README.md:30-32, 38, etc.]() |
| Specialized organization | `https://github.com/K-Dense-AI/claude-scientific-skills/tree/main/skill-name` [README.md:43-46]() |

**Sources:** [README.md:18-91]()

## Maintenance Responsibilities

### Contributor Responsibilities

When submitting a PR:
- Verify all links are functional
- Test skill description accuracy
- Follow existing formatting patterns [README.md:18-91]()
- Update Table of Contents if adding category [README.md:3-13]()
- Respond to maintainer feedback promptly

### Maintainer Responsibilities

Repository maintainer (contact at [README.md:103-105]()):
- Review PRs for formatting consistency
- Verify external repository links
- Ensure skills fit category taxonomy
- Merge approved contributions
- Triage and respond to issues [README.md:101]()
- Maintain documentation clarity

**Sources:** [README.md:93-101](), [README.md:103-105]()

## Contribution Impact

### Registry Growth Metrics

Current state from [README.md:1-106]():
- **Total categories:** 10
- **Total skills:** ~40
- **External repositories referenced:** 15+ distinct GitHub organizations
- **Single file size:** 106 lines

Growth is constrained by:
- Quality threshold (skills must provide clear value)
- Category taxonomy (must fit existing organization)
- External repository requirement (registry links to implementations, doesn't host them)

### Contribution Value Proposition

Contributing to this registry provides:
1. **Discoverability:** Skills gain visibility in curated directory
2. **Ecosystem integration:** Skills become part of connected workflow (see [Cross-Cutting Workflows](#4))
3. **Community validation:** Inclusion signals quality and utility
4. **Network effects:** More skills attract more users and contributors

**Sources:** [README.md:1-106]()

---

# Page: Meta-Tools for Skill Creation

# Meta-Tools for Skill Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes the two meta-tools documented in the registry that enable the creation of new Claude skills: `skill-creator` and `template-skill`. These tools implement a self-referential pattern where the registry documents tools that facilitate adding more entries back to the registry itself, creating a self-extending ecosystem.

For information about the actual contribution process and Git workflow, see [Contribution Guidelines](#5.2). For details about other utility tools, see [Utility & Automation](#2.10).

**Sources:** [README.md:87-91]()

---

## Overview of Meta-Tools

The registry lists two meta-tools in the Utility & Automation category that serve a unique purpose: they are tools for creating the very type of artifacts (skills) that populate the registry. Both tools are hosted in the official Anthropic skills repository at `github.com/anthropics/skills`.

| Tool | Repository Path | Purpose |
|------|----------------|---------|
| `skill-creator` | `anthropics/skills/tree/main/skill-creator` | Template and helper system for building new Claude skills |
| `template-skill` | `anthropics/skills/tree/main/template-skill` | Minimal skeleton providing base project structure |

These tools reduce the barrier to entry for skill creation by providing standardized scaffolding and guidance, enabling developers to focus on skill-specific logic rather than boilerplate infrastructure.

**Sources:** [README.md:90-91]()

---

## Meta-Tool Architecture

The following diagram illustrates how the two meta-tools differ in their approach and level of support:

```mermaid
graph TB
    subgraph "Meta-Tool Layer"
        skill_creator["skill-creator<br/>(Template + Helper)"]
        template_skill["template-skill<br/>(Minimal Skeleton)"]
    end
    
    subgraph "skill-creator Components"
        sc_guidance["Interactive Guidance"]
        sc_templates["Reusable Templates"]
        sc_examples["Example Patterns"]
        sc_best_practices["Best Practices"]
    end
    
    subgraph "template-skill Components"
        ts_structure["Directory Structure"]
        ts_readme["README Template"]
        ts_manifest["Skill Manifest"]
        ts_placeholder["Placeholder Code"]
    end
    
    subgraph "Developer Experience"
        beginner["Beginner Developer"]
        experienced["Experienced Developer"]
    end
    
    subgraph "Output"
        new_skill["New Skill Implementation"]
    end
    
    beginner --> skill_creator
    experienced --> template_skill
    
    skill_creator --> sc_guidance
    skill_creator --> sc_templates
    skill_creator --> sc_examples
    skill_creator --> sc_best_practices
    
    template_skill --> ts_structure
    template_skill --> ts_readme
    template_skill --> ts_manifest
    template_skill --> ts_placeholder
    
    sc_guidance --> new_skill
    sc_templates --> new_skill
    sc_examples --> new_skill
    sc_best_practices --> new_skill
    
    ts_structure --> new_skill
    ts_readme --> new_skill
    ts_manifest --> new_skill
    ts_placeholder --> new_skill
```

**Sources:** [README.md:90-91]()

---

## skill-creator: Template and Helper System

The `skill-creator` tool, located at `anthropics/skills/tree/main/skill-creator`, functions as a comprehensive template and helper system for building new Claude skills. It provides more than just file structure—it includes interactive guidance and example patterns.

### Key Characteristics

- **Guided Creation**: Provides step-by-step assistance through the skill development process
- **Template Library**: Includes reusable templates for common skill patterns
- **Documentation Examples**: Demonstrates best practices for skill documentation
- **Integration Patterns**: Shows how to structure skill manifests and configuration files

### Typical Usage Pattern

```mermaid
graph LR
    developer["Developer with Skill Idea"]
    skill_creator["skill-creator"]
    
    subgraph "Creation Process"
        define["Define Skill Purpose"]
        select["Select Template Type"]
        customize["Customize Components"]
        validate["Validate Structure"]
    end
    
    output["Complete Skill Package"]
    registry["Registry Submission"]
    
    developer --> skill_creator
    skill_creator --> define
    define --> select
    select --> customize
    customize --> validate
    validate --> output
    output --> registry
```

The `skill-creator` is designed for developers who want comprehensive guidance and examples during the skill creation process. It reduces the cognitive load by providing decision frameworks and proven patterns.

**Sources:** [README.md:90]()

---

## template-skill: Minimal Project Skeleton

The `template-skill` tool, located at `anthropics/skills/tree/main/template-skill`, provides a minimal skeleton for new skill project structure. It takes a bare-bones approach, offering just enough scaffolding to get started without imposing specific patterns or constraints.

### Project Structure Components

The template provides the essential files that every skill repository should contain:

| Component | Purpose |
|-----------|---------|
| Directory Layout | Standard folder organization for skill files |
| README Template | Basic documentation structure with required sections |
| Skill Manifest | Configuration file defining skill metadata and capabilities |
| Placeholder Code | Minimal example code showing integration points |

### Comparison with skill-creator

```mermaid
graph TB
    subgraph "Approach Comparison"
        direction LR
        
        subgraph "skill-creator Approach"
            sc_philosophy["Comprehensive Guidance"]
            sc_who["Target: Beginners"]
            sc_when["When: Learning skill patterns"]
        end
        
        subgraph "template-skill Approach"
            ts_philosophy["Minimal Scaffolding"]
            ts_who["Target: Experienced developers"]
            ts_when["When: Quick start needed"]
        end
    end
    
    subgraph "Common Ground"
        shared_output["Both produce valid skill structure"]
        shared_goal["Both enable registry submission"]
    end
    
    sc_philosophy --> shared_output
    ts_philosophy --> shared_output
    shared_output --> shared_goal
```

Experienced developers who understand skill architecture can use `template-skill` to quickly bootstrap a new project without navigating through guidance they don't need. This tool prioritizes speed over education.

**Sources:** [README.md:91]()

---

## Self-Referential Feedback Loop

The meta-tools create a self-extending ecosystem where the registry documents the very tools needed to expand itself. This architectural pattern enables continuous growth without requiring centralized coordination.

### Feedback Loop Mechanics

```mermaid
graph TB
    subgraph "Current State"
        current_registry["README.md<br/>Lines 1-106<br/>10 categories<br/>~40 skills"]
    end
    
    subgraph "Meta-Tool Discovery"
        user_reads["Developer reads registry"]
        finds_meta["Discovers skill-creator<br/>and template-skill<br/>Lines 90-91"]
    end
    
    subgraph "Skill Creation Phase"
        downloads["Clones meta-tool repository"]
        creates["Creates new skill using templates"]
        tests["Tests skill implementation"]
        documents["Writes skill documentation"]
    end
    
    subgraph "Contribution Phase"
        forks["Forks awesome-claude-skills"]
        edits["Adds entry to README.md<br/>Lines 87-91 region"]
        submits["Submits Pull Request"]
    end
    
    subgraph "Updated State"
        merged["PR merged"]
        expanded_registry["README.md<br/>10+ categories<br/>40+ skills"]
    end
    
    current_registry --> user_reads
    user_reads --> finds_meta
    finds_meta --> downloads
    downloads --> creates
    creates --> tests
    tests --> documents
    documents --> forks
    forks --> edits
    edits --> submits
    submits --> merged
    merged --> expanded_registry
    
    expanded_registry -.->|"provides improved<br/>meta-tools to"| user_reads
```

**Sources:** [README.md:87-106]()

### Self-Extension Properties

The registry exhibits three key properties that enable self-extension:

1. **Discoverability**: Meta-tools are listed alongside regular skills in the table of contents [README.md:3-13]()
2. **External Hosting**: Meta-tools are hosted at `anthropics/skills`, separate from the registry, allowing independent evolution
3. **Contribution Documentation**: The registry includes contribution instructions [README.md:93-101]() that reference the meta-tools implicitly

This creates a positive feedback loop: as more skills are added using the meta-tools, the registry becomes more valuable, attracting more developers who discover the meta-tools and create more skills.

**Sources:** [README.md:1-106]()

---

## Integration with Contribution Workflow

The meta-tools serve as the technical enabler for the contribution workflow documented in section 5.2. The relationship between meta-tools and the contribution process follows this pattern:

```mermaid
graph TB
    subgraph "Pre-Contribution Phase"
        idea["Developer has skill idea"]
        consults_registry["Consults README.md<br/>Lines 87-91"]
        selects_tool["Selects skill-creator<br/>or template-skill"]
    end
    
    subgraph "Implementation Phase"
        uses_meta["Uses meta-tool"]
        builds_skill["Builds skill in separate repo"]
        publishes_repo["Publishes to GitHub"]
    end
    
    subgraph "Documentation Phase"
        forks_registry["Forks awesome-claude-skills"]
        adds_entry["Adds skill entry<br/>to appropriate category"]
        formats_line["Formats as:<br/>- [name](url) - description"]
    end
    
    subgraph "Submission Phase"
        creates_pr["Creates Pull Request"]
        review["Maintainer reviews"]
        merge["Merges to main"]
    end
    
    idea --> consults_registry
    consults_registry --> selects_tool
    selects_tool --> uses_meta
    uses_meta --> builds_skill
    builds_skill --> publishes_repo
    publishes_repo --> forks_registry
    forks_registry --> adds_entry
    adds_entry --> formats_line
    formats_line --> creates_pr
    creates_pr --> review
    review --> merge
```

**Sources:** [README.md:87-106]()

### Entry Format Consistency

The meta-tools implicitly guide developers toward creating skills that can be documented using the registry's standard format:

```
- [skill-name](repository-url) - Brief description of capabilities
```

This format appears consistently across all categories in [README.md:18-91](). The meta-tools help ensure new skills have:
- A clear, descriptive name
- A publicly accessible repository URL
- A concise, action-oriented description

**Sources:** [README.md:18-91]()

---

## Comparison with Other Skill Creation Approaches

The meta-tools represent one approach to skill creation among several possibilities:

| Approach | Starting Point | Complexity | Best For |
|----------|---------------|------------|----------|
| `skill-creator` | Comprehensive template | Medium-High | First-time skill developers |
| `template-skill` | Minimal skeleton | Low | Experienced developers |
| Forking Existing Skill | Working implementation | Medium | Similar use cases to existing skill |
| From Scratch | Empty repository | High | Unique architectures or constraints |

The registry currently documents 40+ skills [README.md:1-106](), many of which were likely created using approaches other than the meta-tools. The meta-tools were introduced as official Anthropic resources to standardize and simplify the creation process.

**Sources:** [README.md:1-106]()

---

## Meta-Tool Hosting Strategy

Both meta-tools are hosted at `anthropics/skills` rather than in the `awesome-claude-skills` registry repository. This separation has architectural implications:

```mermaid
graph TB
    subgraph "Registry Repository<br/>BehiSecc/awesome-claude-skills"
        readme["README.md<br/>Documentation Only"]
        meta_links["Lines 90-91<br/>External links to meta-tools"]
    end
    
    subgraph "Implementation Repository<br/>anthropics/skills"
        skill_creator_impl["skill-creator/<br/>Template files<br/>Helper scripts<br/>Documentation"]
        template_skill_impl["template-skill/<br/>Skeleton structure<br/>Placeholder files<br/>Basic README"]
    end
    
    subgraph "Developer Workflow"
        reads["Developer reads registry"]
        clicks["Clicks meta-tool link"]
        accesses["Accesses implementation"]
        clones["Clones/downloads"]
        uses["Uses locally"]
    end
    
    readme --> meta_links
    meta_links -.->|"External link"| skill_creator_impl
    meta_links -.->|"External link"| template_skill_impl
    
    reads --> clicks
    clicks --> accesses
    accesses --> clones
    clones --> uses
```

**Sources:** [README.md:90-91]()

### Benefits of Separation

1. **Version Independence**: Meta-tools can evolve without requiring registry updates
2. **Official Maintenance**: Anthropic maintains the meta-tools with the same standards as other official skills
3. **Consistent Pattern**: Follows the same hub-and-spoke architecture as all other skills in the registry
4. **Reduced Repository Size**: The registry remains a lightweight documentation file

This architectural decision reinforces that `awesome-claude-skills` is a directory service, not a distribution mechanism—even for the tools that create new skills.

**Sources:** [README.md:1-106]()

---

# Page: Contribution Guidelines

# Contribution Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides practical guidance for contributing new skills or improvements to the Awesome Claude Skills registry. It covers the fork/PR workflow, README.md editing procedures, skill entry formatting requirements, and pull request submission standards. For information about the meta-tools that assist in creating new skills to add to the registry, see [Meta-Tools for Skill Creation](#5.1). For the overall contribution philosophy and ecosystem structure, see [Contributing to the Registry](#5).

## Purpose and Scope

The contribution process for this registry focuses exclusively on updating a single documentation file ([README.md:1-106]()) rather than implementing executable code. Contributors modify structured markdown content to add new skill entries, improve descriptions, or correct broken links. This page documents the mechanical steps of forking the repository, editing the README, formatting entries according to established patterns, and submitting pull requests.

---

## Repository Structure for Contributors

The repository follows a minimal structure optimized for documentation-only contributions:

```mermaid
graph TB
    subgraph "BehiSecc/awesome-claude-skills Repository"
        readme["README.md<br/>(lines 1-106)<br/>Single source of truth"]
        contrib_section["Contribution Section<br/>(lines 93-101)"]
        toc["Table of Contents<br/>(lines 3-13)"]
        categories["10 Category Sections<br/>(lines 17-91)"]
    end
    
    subgraph "Contribution Targets"
        new_skill["New Skill Entry<br/>(add to category)"]
        improve_desc["Improve Description<br/>(edit existing line)"]
        fix_link["Fix Broken Link<br/>(update URL)"]
        new_category["New Category<br/>(add section + TOC)"]
    end
    
    readme --> contrib_section
    readme --> toc
    readme --> categories
    
    categories --> new_skill
    categories --> improve_desc
    categories --> fix_link
    toc --> new_category
    categories --> new_category
    
    contrib_section -.->|documents| new_skill
```

**Key Technical Details:**
- **Single File Editing**: All contributions modify [README.md:1-106]()
- **No Code Changes**: Repository contains no executable code to modify
- **Markdown-Only**: Contributors work exclusively with markdown syntax
- **Link-Centric**: Primary task is adding/updating external GitHub URLs

**Sources:** [README.md:1-106]()

---

## Fork and Pull Request Workflow

The contribution process follows standard Git collaboration patterns documented at [README.md:93-101]():

```mermaid
sequenceDiagram
    participant C as Contributor
    participant F as Fork<br/>(github.com/contributor/awesome-claude-skills)
    participant O as Origin<br/>(github.com/BehiSecc/awesome-claude-skills)
    
    C->>O: 1. Navigate to repository
    C->>F: 2. Click "Fork" button
    O->>F: Create fork copy
    C->>F: 3. Clone fork locally
    C->>F: 4. Edit README.md
    Note over C,F: Add/modify skill entries<br/>Update descriptions<br/>Fix formatting
    C->>F: 5. git commit -m "Add [skill-name]"
    C->>F: 6. git push origin main
    C->>O: 7. Create Pull Request
    Note over C,O: PR title: "Add [skill-name] to [Category]"<br/>PR description: Explain changes
    O->>O: 8. Review and merge
```

**Step-by-Step Commands:**

1. **Fork the repository** (via GitHub UI)
2. **Clone your fork:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/awesome-claude-skills.git
   cd awesome-claude-skills
   ```
3. **Edit README.md** (see formatting sections below)
4. **Commit changes:**
   ```bash
   git add README.md
   git commit -m "Add skill-name to Category Name"
   ```
5. **Push to your fork:**
   ```bash
   git push origin main
   ```
6. **Create PR** via GitHub UI targeting `BehiSecc/awesome-claude-skills:main`

**Sources:** [README.md:93-101]()

---

## Skill Entry Format Specification

Each skill entry in the registry follows a precise markdown format. Analyzing existing entries reveals the pattern:

### Anatomy of a Skill Entry

```mermaid
graph LR
    subgraph "Skill Entry Components"
        bullet["-"]
        link_open["["]
        skill_name["skill-name"]
        link_close["]"]
        url_open["("]
        github_url["https://github.com/org/repo/tree/branch/path"]
        url_close[")"]
        separator[" - "]
        description["Description text ending with period."]
    end
    
    bullet --> link_open
    link_open --> skill_name
    skill_name --> link_close
    link_close --> url_open
    url_open --> github_url
    github_url --> url_close
    url_close --> separator
    separator --> description
```

**Concrete Examples from README.md:**

| Line | Skill Name | Link Structure | Description Pattern |
|------|-----------|----------------|---------------------|
| [18]() | `docx` | `[docx](https://github.com/anthropics/skills/tree/main/document-skills/docx)` | Action verbs + capabilities |
| [27]() | `test-driven-development` | `[test-driven-development](https://github.com/obra/superpowers/tree/main/skills/test-driven-development)` | When-to-use guidance |
| [52]() | `content-research-writer` | `[content-research-writer](https://github.com/ComposioHQ/awesome-claude-skills/tree/master/content-research-writer)` | Detailed feature list |

**Format Rules:**

1. **Bullet Point**: Start with `- ` (dash + space)
2. **Link Syntax**: `[skill-name](full-github-url)`
3. **Separator**: ` - ` (space-dash-space) between link and description
4. **Description**: 
   - Start with capital letter
   - End with period
   - Use present tense action verbs
   - Focus on capabilities, not implementation
   - Keep under 150 characters when possible
5. **Skill Name Conventions**:
   - Use kebab-case (lowercase with hyphens)
   - Match the repository name or directory name
   - Be descriptive and searchable

**Sources:** [README.md:18-91]()

---

## Category Selection and Placement

Contributors must determine the appropriate category for new skill entries by analyzing functionality:

```mermaid
graph TD
    start["New Skill"]
    
    q1{"Processes<br/>documents?"}
    q2{"Development<br/>tool?"}
    q3{"Data analysis?"}
    q4{"Scientific<br/>research?"}
    q5{"Content<br/>creation?"}
    q6{"Knowledge<br/>management?"}
    q7{"Media<br/>processing?"}
    q8{"Team<br/>collaboration?"}
    q9{"Security or<br/>testing?"}
    
    doc["Document Skills<br/>(lines 17-21)"]
    dev["Development & Code Tools<br/>(lines 25-32)"]
    data["Data & Analysis<br/>(lines 36-38)"]
    sci["Scientific & Research Tools<br/>(lines 42-46)"]
    write["Writing & Research<br/>(lines 50-55)"]
    learn["Learning & Knowledge<br/>(lines 58-60)"]
    media["Media & Content<br/>(lines 64-68)"]
    collab["Collaboration & Project Management<br/>(lines 72-76)"]
    security["Security & Web Testing<br/>(lines 79-83)"]
    util["Utility & Automation<br/>(lines 87-91)"]
    
    start --> q1
    q1 -->|Yes| doc
    q1 -->|No| q2
    q2 -->|Yes| dev
    q2 -->|No| q3
    q3 -->|Yes| data
    q3 -->|No| q4
    q4 -->|Yes| sci
    q4 -->|No| q5
    q5 -->|Yes| write
    q5 -->|No| q6
    q6 -->|Yes| learn
    q6 -->|No| q7
    q7 -->|Yes| media
    q7 -->|No| q8
    q8 -->|Yes| collab
    q8 -->|No| q9
    q9 -->|Yes| security
    q9 -->|No| util
```

**Category Headers and Emoji Prefixes:**

| Category | Lines | Header Format | Current Count |
|----------|-------|---------------|---------------|
| Document Skills | [17-21]() | `## 📄 Document Skills` | 4 skills |
| Development & Code Tools | [25-32]() | `## 🛠 Development & Code Tools` | 7 skills |
| Data & Analysis | [36-38]() | `## 📊 Data & Analysis` | 2 skills |
| Scientific & Research Tools | [42-46]() | `## 🔬 Scientific & Research Tools` | 4 skills |
| Writing & Research | [50-55]() | `## ✍️ Writing & Research` | 5 skills |
| Learning & Knowledge | [58-60]() | `## 📘 Learning & Knowledge` | 2 skills |
| Media & Content | [64-68]() | `## 🎬 Media & Content` | 4 skills |
| Collaboration & Project Management | [72-76]() | `## 🤝 Collaboration & Project Management` | 4 skills |
| Security & Web Testing | [79-83]() | `## 🛡 Security & Web Testing` | 4 skills |
| Utility & Automation | [87-91]() | `## 🔧 Utility & Automation` | 4 skills |

**Placement Within Category:**
- Add new entries at the **end** of the category list
- Maintain alphabetical ordering is **not** required
- Preserve blank lines between categories (2 blank lines after each section)

**Sources:** [README.md:3-91]()

---

## Table of Contents Updates

When adding a skill to an existing category, the Table of Contents [README.md:3-13]() requires **no modification**. TOC entries link to category section headers, not individual skills.

However, if proposing a **new category**, both sections must be updated:

```mermaid
graph TD
    subgraph "TOC Entry (lines 3-13)"
        toc_item["- [Category Name](#-category-name)"]
    end
    
    subgraph "Category Section (lines 17-91)"
        header["## 🆕 Category Name"]
        skill1["- [skill1](url) - Description."]
        skill2["- [skill2](url) - Description."]
    end
    
    toc_item -.->|anchor link| header
    header --> skill1
    header --> skill2
    
    note1["Anchor format:<br/>#-category-name<br/>(lowercase, hyphens, no emoji)"]
    note2["Header format:<br/>## 🆕 Category Name<br/>(with emoji)"]
    
    toc_item -.-> note1
    header -.-> note2
```

**TOC Link Format:**
- Use markdown anchor syntax: `#-category-name`
- Convert to lowercase
- Replace spaces with hyphens
- Omit emoji from anchor
- Example: `Writing & Research` → `#-writing--research`

**Sources:** [README.md:3-13]()

---

## Description Writing Guidelines

Analyzing existing skill descriptions reveals patterns that contributors should follow:

```mermaid
graph LR
    subgraph "Description Styles by Category"
        style1["Action-Oriented<br/>(docx, pdf, pptx)"]
        style2["Use-Case Focused<br/>(test-driven-development)"]
        style3["Feature-List Heavy<br/>(content-research-writer)"]
        style4["Technical Specification<br/>(pypict-claude-skill)"]
    end
    
    subgraph "Common Elements"
        verbs["Action Verbs:<br/>Create, Extract, Analyze,<br/>Transform, Integrate"]
        scope["Scope Indicators:<br/>File formats, platforms,<br/>use cases"]
        benefits["Implicit Benefits:<br/>Capabilities enabled,<br/>problems solved"]
    end
    
    style1 --> verbs
    style2 --> scope
    style3 --> verbs
    style3 --> scope
    style4 --> scope
    
    verbs --> benefits
    scope --> benefits
```

**Description Patterns by Line Number:**

| Pattern | Example Lines | Characteristics |
|---------|---------------|-----------------|
| **Capability List** | [18](), [19](), [20]() | "Create, edit, analyze..." format |
| **When-to-Use** | [27](), [37]() | "Use when..." guidance |
| **Feature Enumeration** | [52]() | Long list with commas |
| **Technical Spec** | [30]() | Includes acronyms and technical terms |
| **Platform Integration** | [43-46]() | Lists databases/platforms by name |

**Writing Checklist:**
- [ ] Starts with verb or "Use when..."
- [ ] Describes what the skill **does**, not how
- [ ] Mentions specific file formats, platforms, or technologies
- [ ] Ends with period
- [ ] Avoids promotional language ("amazing", "powerful")
- [ ] Under 200 characters (most are 50-150)
- [ ] No first-person pronouns

**Sources:** [README.md:18-91]()

---

## Link Validation Requirements

All skill entries must link to valid, accessible GitHub repositories. The standard pattern is:

```
https://github.com/{organization}/{repository}/tree/{branch}/{path}
```

**Link Structure Components:**

```mermaid
graph LR
    subgraph "URL Components"
        protocol["https://"]
        domain["github.com/"]
        org["organization/"]
        repo["repository/"]
        tree["tree/"]
        branch["main or master/"]
        path["path/to/skill"]
    end
    
    protocol --> domain
    domain --> org
    org --> repo
    repo --> tree
    tree --> branch
    branch --> path
    
    subgraph "Valid Examples from README.md"
        ex1["anthropics/skills/tree/main/document-skills/docx"]
        ex2["obra/superpowers/tree/main/skills/test-driven-development"]
        ex3["ComposioHQ/awesome-claude-skills/tree/master/content-research-writer"]
    end
```

**Pre-Submission Checklist:**
1. **Test the Link**: Click to verify it loads in browser
2. **Check Repository Exists**: Confirm organization and repo names are correct
3. **Verify Branch**: Use `main`, `master`, or actual default branch name
4. **Validate Path**: Ensure path points to skill directory or documentation
5. **Avoid Blob URLs**: Use `tree` for directories, not `blob` for files
6. **No Trailing Slashes**: Most entries omit trailing slash (compare [18-91]())

**Common Link Errors:**
- Wrong branch name (`main` vs `master`)
- Using `blob` instead of `tree`
- Linking to file instead of directory
- Outdated repository location (moved/renamed)

**Sources:** [README.md:18-91]()

---

## Pull Request Submission Standards

After editing README.md, contributors create pull requests following these conventions:

### PR Title Format

```
Add [skill-name] to [Category Name]
```

**Examples:**
- `Add debugging-helper to Data & Analysis`
- `Add pdf-merger to Document Skills`
- `Fix link for test-driven-development`

### PR Description Template

```markdown
## Summary
Brief explanation of the skill being added and why it's valuable.

## Changes
- Added [skill-name] entry to [Category Name] section
- Updated description to include [specific capabilities]
- (Optional) Fixed formatting in related entries

## Checklist
- [ ] Tested external GitHub link
- [ ] Verified skill entry formatting matches existing patterns
- [ ] Confirmed description is clear and concise
- [ ] Checked for typos and grammatical errors
- [ ] (If new category) Updated Table of Contents
```

### Review Process Expectations

```mermaid
sequenceDiagram
    participant C as Contributor
    participant PR as Pull Request
    participant M as Maintainer
    participant R as Repository
    
    C->>PR: Submit PR with changes
    M->>PR: Review submission
    
    alt PR Approved
        M->>PR: Approve changes
        PR->>R: Merge to main branch
        R->>C: Notify merge success
    else Changes Requested
        M->>C: Request modifications
        Note over M,C: Link validation<br/>Formatting corrections<br/>Description improvements
        C->>PR: Push updates
        PR->>M: Re-review
    else PR Rejected
        M->>C: Explain rejection
        Note over M,C: Duplicate entry<br/>Off-topic skill<br/>Incomplete information
    end
```

**Typical Review Timeline:**
- Most PRs reviewed within 1-7 days
- Simple additions merge faster than category changes
- Link validation may require testing time

**Sources:** [README.md:93-101]()

---

## Alternative: Issue Reporting

For users who cannot or prefer not to fork/edit directly, [README.md:101]() documents the issue-reporting path:

**When to Open an Issue:**
- Broken link discovered in existing entry
- Skill description needs improvement/clarification
- Suggestion for new skill without time to format PR
- Category reorganization proposal
- General registry improvement ideas

**Issue Title Format:**
- **Broken Link**: `[BUG] Broken link: [skill-name]`
- **New Skill Suggestion**: `[SUGGESTION] Add [skill-name] to [Category]`
- **Improvement**: `[ENHANCEMENT] Improve description for [skill-name]`

**Issue Template Example:**

```markdown
**Issue Type:** [BUG / SUGGESTION / ENHANCEMENT]

**Skill Name:** [skill-name]
**Category:** [Category Name]
**Current Link:** [if applicable]

**Description:**
[Explain the issue or suggestion]

**Proposed Solution:**
[If suggesting new skill, provide GitHub link and description]
```

**Sources:** [README.md:101]()

---

## Special Case: Meta-Tool Entries

The registry includes self-referential entries for tools that help create new skills [README.md:90-91](). When adding meta-tools, consider:

**Meta-Tool Identification:**
- Tools that facilitate skill creation (e.g., `skill-creator`, `template-skill`)
- Belong in **Utility & Automation** category
- Descriptions should explain meta-purpose clearly

**Example Meta-Tool Entries:**

| Line | Skill | Description Style |
|------|-------|------------------|
| [90]() | `skill-creator` | "Template / helper to build new Claude skills." |
| [91]() | `template-skill` | "Minimal skeleton for a new skill project structure." |

These entries document tools that contributors might use **before** submitting new skills to the registry, creating a self-extending ecosystem loop (see [Meta-Tools for Skill Creation](#5.1) for conceptual details).

**Sources:** [README.md:90-91]()

---

## Commit Message Conventions

While not strictly enforced, following semantic commit patterns improves repository history:

**Recommended Format:**
```
<type>: <description>

[optional body]
```

**Common Types:**
- `add:` - New skill entry
- `fix:` - Correct broken link or typo
- `improve:` - Enhance existing description
- `docs:` - Meta-documentation changes
- `chore:` - Formatting/cleanup

**Examples:**
```bash
git commit -m "add: Include pypict-claude-skill in Development & Code Tools"
git commit -m "fix: Update link for test-driven-development skill"
git commit -m "improve: Clarify description for content-research-writer"
```

**Sources:** [README.md:93-101]()

---

## Validation Checklist Before Submission

Before submitting a pull request, verify all requirements:

| Check | Requirement | How to Verify |
|-------|-------------|---------------|
| ✅ **Formatting** | Entry follows `- [name](url) - Description.` pattern | Compare with [18-91]() |
| ✅ **Link** | URL points to valid GitHub repository/directory | Click link in preview |
| ✅ **Category** | Skill placed in correct category section | Review [17-91]() |
| ✅ **Description** | Clear, concise, follows style patterns | Read aloud for clarity |
| ✅ **Grammar** | No typos, proper capitalization, ends with period | Run spellcheck |
| ✅ **TOC** | (Only if new category) Table of Contents updated | Verify [3-13]() |
| ✅ **Spacing** | Blank lines preserved between categories | Check [16-92]() |
| ✅ **Uniqueness** | Skill not already listed | Search README |

**Final Pre-Submission Test:**
1. Preview README.md in GitHub's markdown renderer
2. Click all modified/added links to confirm they work
3. Read your description as if you're a user discovering the skill for the first time
4. Compare formatting with 2-3 existing entries in the same category

**Sources:** [README.md:1-106]()