# Page: Awesome Overview

# Awesome Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)
- [contributing.md](contributing.md)
- [readme.md](readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the Awesome Lists project - a curated index of high-quality lists about various topics in technology and beyond. The project operates as a centralized directory linking to 1000+ external repositories, each maintaining their own focused "awesome list" on specific subjects. This page covers the system architecture, organizational structure, and core philosophy that governs the Awesome ecosystem.

For detailed information about contributing to the project, see [Contributing to Awesome](#2). For quality standards and validation mechanisms, see [Quality Standards and Governance](#3). For visual identity assets, see [Badge System](#4).

## System Architecture

The Awesome Lists repository follows a hub-and-spoke architecture where a single file serves as the primary entry point to the entire ecosystem. The system's value is concentrated in curation and organization rather than code or functionality.

### Core System Files

| File | Importance Score | Role | Primary Function |
|------|------------------|------|------------------|
| `readme.md` | 1176.30 | Central Index | Main directory of 1000+ awesome lists across 20+ categories |
| `pull_request_template.md` | 50.39 | Quality Gate | 70+ point checklist enforcing submission standards |
| `contributing.md` | 27.71 | Contributor Guide | Instructions for quick edits and new list submissions |
| `awesome.md` | 22.61 | Manifesto | Defines "awesome" philosophy and quality standards |
| `.github/workflows/repo_linter.sh` | 7.18 | Automation | Validates external repositories against standards |
| `code-of-conduct.md` | 5.36 | Governance | Community behavioral standards |
| `.gitattributes` | 3.95 | Technical Config | Union merge strategy prevents readme.md conflicts |
| `license` | 2.35 | Legal | CC0 public domain dedication |

**Architecture Observation**: The importance score of `readme.md` (1176.30) is approximately 50x higher than any other file, indicating the system's primary value lies in its curated index rather than documentation or tooling.

**Sources**: readme.md:1-1191, contributing.md:1-31, awesome.md:1-86, High-level diagrams

### File Dependency Architecture

```mermaid
graph TB
    subgraph "Primary Entry Point"
        README["readme.md<br/>Lines 1-1191<br/>1000+ list links"]
    end
    
    subgraph "Meta Documentation"
        AWESOME["awesome.md<br/>Lines 1-86<br/>Manifesto"]
        CONTRIB["contributing.md<br/>Lines 1-31<br/>Guide"]
        CREATE["create-list.md<br/>List creation"]
    end
    
    subgraph "Quality Control"
        PRTEMPLATE["pull_request_template.md<br/>70+ requirements"]
        LINTER[".github/workflows/repo_linter.sh<br/>Automated validation"]
        COC["code-of-conduct.md<br/>Community rules"]
    end
    
    subgraph "Assets"
        BADGES["Badge files<br/>awesome-badge.svg<br/>mentioned-badge.svg"]
        LOGOS["Logo files<br/>logo.svg<br/>logo.png"]
    end
    
    README -->|"Line 79: links to"| AWESOME
    README -->|"Line 80: links to"| CONTRIB
    README -->|"Line 81: links to"| CREATE
    README -->|"Line 2: displays"| LOGOS
    
    CONTRIB -->|"Line 7: references"| PRTEMPLATE
    CONTRIB -->|"Line 11: references"| CREATE
    CONTRIB -->|"Line 3: references"| COC
    
    PRTEMPLATE -->|"enforces standards from"| AWESOME
    LINTER -->|"validates against"| AWESOME
    
    AWESOME -->|"Lines 11-29: defines"| BADGES
    README -->|"categorized links to"| EXTERNAL["1000+ External<br/>Awesome List Repos"]
    
    LINTER -->|"validates"| EXTERNAL
```

**Sources**: readme.md:1-1191, contributing.md:1-31, awesome.md:1-86

## The Central Index Structure

The `readme.md` file serves as the primary value proposition of the Awesome Lists project. It organizes 1000+ curated lists into a hierarchical taxonomy of 20+ major categories.

### Category Organization

[readme.md:93-121]() defines the table of contents structure. The main categories are:

| Category | Line Range | Typical Content | Example Lists |
|----------|-----------|-----------------|---------------|
| Platforms | 123-187 | Operating systems, cloud platforms, development environments | Node.js, iOS, Android, Linux, AWS |
| Programming Languages | 188-270 | Language-specific resources and tooling | JavaScript, Python, Rust, Go, Java |
| Front-End Development | 283-370 | UI frameworks, web technologies, design systems | React, Vue.js, CSS, WebAssembly |
| Back-End Development | 371-406 | Server frameworks, infrastructure, DevOps | Docker, Kubernetes, Flask, Django |
| Computer Science | 407-447 | Academic topics, ML, AI, algorithms | Machine Learning, Deep Learning, Cryptography |
| Big Data | 448-459 | Data engineering, analytics platforms | Hadoop, Apache Spark, Data Engineering |
| Theory | 460-476 | Algorithms, mathematics, academic papers | Algorithms, Math, Papers We Love |
| Books | 477-485 | Curated book collections | Free Programming Books, Go Books |
| Editors | 486-494 | Text editor configurations and plugins | Vim, Emacs, VS Code |
| Gaming | 495-526 | Game development tools and engines | Unity, Godot, Game Development |
| Development Environment | 527-552 | Command-line tools, shell configurations | Shell, GitHub, Git, SSH |
| Entertainment | 553-560 | Non-technical content | Science Fiction, Podcasts |
| Databases | 561-582 | Database systems and tooling | MySQL, PostgreSQL, MongoDB |
| Media | 583-599 | Fonts, audio, video, icons | FFmpeg, Icons, Audio Visualization |
| Learn | 600-618 | Educational resources | Learn to Program, Tech Videos, Roadmaps |
| Security | 619-650 | Security tools, practices, research | Application Security, CTF, Hacking |
| Content Management Systems | 651-664 | CMS platforms | Drupal, WordPress, Directus |
| Hardware | 665-678 | Robotics, IoT, electronics | Robotics, Internet of Things, Electronics |
| Business | 679-693 | Entrepreneurship, management | Indie, Engineering Team Management |
| Work | 694-705 | Remote work, productivity, interviews | Remote Jobs, Productivity, Code Review |
| Networking | 706-714 | Network protocols and tools | Software-Defined Networking, SNMP |
| Decentralized Systems | 715-734 | Blockchain, cryptocurrencies | Bitcoin, Ethereum, Mastodon |
| Health and Social Science | 735-750 | Medical software, social impact | Healthcare, Neuroscience, Digital History |
| Events | 751-756 | Tech conferences and meetups | Creative Tech Events, Events in Italy |
| Testing | 757-770 | Testing frameworks and methodologies | Selenium, Playwright, JMeter |
| Miscellaneous | 771-1191 | Uncategorized topics | JSON, CSV, Creative Commons |

**Sources**: readme.md:93-1191

### Index Entry Format

Each list entry in [readme.md:125-1191]() follows a consistent format:

```markdown
- [List Name](https://github.com/owner/repo#readme) - Brief description.
```

Some entries include sub-items with additional indentation:

```markdown
- [Parent Topic](URL) - Description.
    - [Child Topic](URL) - Specific sub-area description.
```

**Example from readme.md**:
- Line 190: `- [JavaScript](https://github.com/sorrycc/awesome-javascript#readme)`
- Line 191-206: Nested JavaScript sub-topics (Promises, Standard Style, Must Watch Talks, etc.)

**Sources**: readme.md:125-1191

### Entry Point Navigation

```mermaid
graph LR
    subgraph "External Access"
        SHORTURL["awesome.re<br/>DNS shortcut"]
        GITHUB["github.com/sindresorhus/awesome"]
    end
    
    subgraph "readme.md Navigation"
        HEADER["Lines 1-92<br/>Logo + Sponsors"]
        NAV["Lines 79-83<br/>Navigation links"]
        TOC["Lines 93-121<br/>Table of Contents"]
        CATEGORIES["Lines 123-1191<br/>20+ category sections"]
    end
    
    subgraph "Meta Pages"
        AWESOME_MD["awesome.md"]
        CONTRIB_MD["contributing.md"]
        CREATE_MD["create-list.md"]
    end
    
    SHORTURL -->|"resolves to"| GITHUB
    GITHUB --> HEADER
    HEADER --> NAV
    NAV -->|"Line 79"| AWESOME_MD
    NAV -->|"Line 80"| CONTRIB_MD
    NAV -->|"Line 81"| CREATE_MD
    NAV --> TOC
    TOC --> CATEGORIES
    
    CATEGORIES -->|"1000+ links"| EXTERNAL["External Awesome<br/>List Repositories"]
```

**Sources**: readme.md:1-92, readme.md:79-83, readme.md:93-121

## System Philosophy: Curation Over Collection

The Awesome manifesto defined in `awesome.md` establishes the core principle that distinguishes this system from a simple link directory.

### The "Awesome" Definition

[awesome.md:1-10]() establishes the fundamental philosophy:

> "If you want your list to be included on `awesome`, try to only include actual awesome stuff in your list. After all, it's a curation, not a collection."

> "Research if the stuff you're including is actually awesome. Only put stuff on the list that you or another contributor can personally recommend. You should rather leave stuff out than include too much."

This principle mandates:
1. **Personal Recommendation**: Contributors must personally vouch for items
2. **Quality Over Quantity**: Prefer omission to inclusion of mediocre content
3. **Active Curation**: Lists require ongoing maintenance and quality control

**Sources**: awesome.md:1-10

### Quality Standards Enforcement

```mermaid
graph TD
    PHILOSOPHY["awesome.md Philosophy<br/>Lines 1-10<br/>'Curation not collection'"]
    
    subgraph "Documentation Standards"
        DESC["Lines 55-58<br/>Explain why items are awesome"]
        SCOPE["Lines 59-62<br/>Clear list scope definition"]
        GRAMMAR["Lines 63-66<br/>Grammatical correctness"]
        LICENSE["Lines 67-72<br/>CC0 recommended"]
        CONTRIB["Lines 73-78<br/>Contribution guidelines required"]
        STYLE["Lines 79-82<br/>TOC, categories, consistency"]
    end
    
    subgraph "Badge System"
        AWESOME_BADGE["Lines 11-30<br/>For awesome lists"]
        MENTIONED_BADGE["Lines 31-54<br/>For featured projects"]
    end
    
    PHILOSOPHY --> DESC
    PHILOSOPHY --> SCOPE
    PHILOSOPHY --> GRAMMAR
    PHILOSOPHY --> LICENSE
    PHILOSOPHY --> CONTRIB
    PHILOSOPHY --> STYLE
    
    PHILOSOPHY --> AWESOME_BADGE
    PHILOSOPHY --> MENTIONED_BADGE
```

**Sources**: awesome.md:1-86

### Badge System as Quality Signal

The manifesto defines two badge types that create visual identity across the decentralized ecosystem:

**Awesome Badge** [awesome.md:11-30]():
- For lists included in the Awesome index
- Three variants: regular, flat, flat2
- Must be placed at top of list next to title
- Cannot be modified

**Mentioned Badge** [awesome.md:31-54]():
- For projects featured in an Awesome list
- Two variants: regular, flat
- Requires list name and URL customization
- Encourages projects to signal their inclusion

**Sources**: awesome.md:11-54

## System Scale and Metrics

### Quantitative Analysis

Based on the table of contents structure and category sections:

| Metric | Value | Source |
|--------|-------|--------|
| Major Categories | 20+ | readme.md:93-121 |
| Total Curated Lists | ~1000+ | Estimated from line count and density |
| Platforms Listed | 40+ | readme.md:123-187 |
| Programming Languages | 35+ | readme.md:188-270 |
| Front-End Topics | 50+ | readme.md:283-370 |
| Back-End Topics | 15+ | readme.md:371-406 |
| Security Topics | 30+ | readme.md:619-650 |
| Miscellaneous Topics | 80+ | readme.md:771-1191 |

### Growth and Maintenance Patterns

The `.gitattributes` configuration [.gitattributes:3]() uses a union merge strategy for `readme.md`:

```
readme.md merge=union
```

This technical decision prevents merge conflicts when multiple contributors simultaneously add new list entries to different sections of the file, enabling the system to scale with frequent concurrent updates.

**Sources**: readme.md:93-1191, .gitattributes:3, High-level diagrams

## Information Access Patterns

### User Journey Diagram

```mermaid
sequenceDiagram
    actor User
    participant SHORTURL as "awesome.re"
    participant README as "readme.md<br/>Lines 1-1191"
    participant TOC as "Table of Contents<br/>Lines 93-121"
    participant CATEGORY as "Category Section<br/>(e.g., Lines 188-270)"
    participant EXTERNAL as "External Awesome List<br/>(e.g., awesome-python)"
    
    User->>SHORTURL: Navigate to awesome.re
    SHORTURL->>README: Resolve to GitHub repo
    README->>User: Display logo, sponsors (Lines 1-92)
    README->>User: Show navigation links (Lines 79-83)
    User->>TOC: Browse categories
    TOC->>User: Return 20+ category links
    User->>CATEGORY: Click "Programming Languages"
    CATEGORY->>User: Display 35+ language lists
    User->>EXTERNAL: Click specific list (e.g., Python)
    EXTERNAL->>User: Access curated Python resources
```

**Sources**: readme.md:1-1191, readme.md:79-87

### Category Distribution

The repository structure emphasizes breadth over depth, with categories of varying sizes:

```mermaid
graph TB
    ROOT["readme.md<br/>Central Index"]
    
    subgraph "Large Categories (30+ items)"
        PLATFORMS["Platforms<br/>Lines 123-187<br/>40+ platforms"]
        PROG_LANG["Programming Languages<br/>Lines 188-270<br/>35+ languages"]
        FRONTEND["Front-End Development<br/>Lines 283-370<br/>50+ topics"]
        MISC["Miscellaneous<br/>Lines 771-1191<br/>80+ topics"]
    end
    
    subgraph "Medium Categories (10-30 items)"
        BACKEND["Back-End Development<br/>Lines 371-406<br/>15+ frameworks"]
        SECURITY["Security<br/>Lines 619-650<br/>30+ topics"]
        GAMING["Gaming<br/>Lines 495-526<br/>25+ topics"]
    end
    
    subgraph "Small Categories (<10 items)"
        BOOKS["Books<br/>Lines 477-485<br/>5 topics"]
        EDITORS["Editors<br/>Lines 486-494<br/>4 editors"]
        EVENTS["Events<br/>Lines 751-756<br/>3 topics"]
    end
    
    ROOT --> PLATFORMS
    ROOT --> PROG_LANG
    ROOT --> FRONTEND
    ROOT --> MISC
    ROOT --> BACKEND
    ROOT --> SECURITY
    ROOT --> GAMING
    ROOT --> BOOKS
    ROOT --> EDITORS
    ROOT --> EVENTS
```

**Sources**: readme.md:93-121, readme.md:123-1191

## Technical Infrastructure Supporting the Index

### Repository Configuration

The system uses minimal technical infrastructure, focusing configuration on supporting the contribution workflow:

**`.gitattributes` Configuration** [.gitattributes:1-5]():
```
* text=auto eol=lf
*.ai binary
readme.md merge=union
.github/workflows/repo_linter.sh linguist-vendored
```

- Line 1: Normalizes line endings to LF
- Line 2: Treats Adobe Illustrator files as binary
- Line 3: **Critical**: Union merge strategy prevents concurrent edit conflicts
- Line 4: Excludes linter from language statistics

**`.editorconfig` Configuration** [.editorconfig:1-11]():
- Enforces tab indentation
- UTF-8 charset
- Trims trailing whitespace
- Ensures consistent formatting across contributors

**Sources**: .gitattributes:1-5, .editorconfig:1-11, High-level diagrams

### Automation System

The [.github/workflows/repo_linter.sh]() script (importance: 7.18) validates new list submissions by:
1. Parsing git diff to extract new repository URLs
2. Cloning external repositories
3. Running `awesome-lint` (external npm package) for validation
4. Reporting results to maintainers

This automated validation reduces manual review burden for technical compliance checks while maintaining quality standards.

**Sources**: High-level diagrams (Diagram 3: Quality Assurance and Validation Ecosystem)

## Licensing and Legal Framework

The project uses Creative Commons CC0 1.0 Universal public domain dedication [license:1-121](), which:
- Waives all copyright and related rights
- Allows unlimited use, modification, and distribution
- Applies globally to the extent permitted by law
- Includes fallback permissive license if waiver is not legally possible

This licensing choice aligns with the project's goal of maximum accessibility and reuse of curated information.

**Sources**: license:1-121, awesome.md:67-72

## Integration with Contribution Workflow

The `contributing.md` file [contributing.md:1-31]() provides the entry point for participation, offering two contribution paths:

**Quick Edits** [contributing.md:13-24]():
- For adding items to existing lists
- Uses GitHub web interface
- No local setup required
- Simplified 6-step process

**New Awesome Lists** [contributing.md:5-11]():
- Requires adherence to `pull_request_template.md` checklist
- Must follow `create-list.md` instructions
- Subject to automated validation via repo_linter.sh
- Requires manual maintainer review

This dual-path system allows the index to grow through both community additions and rigorous new list submissions.

For detailed contribution procedures, see [Contributing to Awesome](#2).

**Sources**: contributing.md:1-31, High-level diagrams (Diagram 2: Contributor Journey)

---

# Page: The Main Awesome Lists Directory

# The Main Awesome Lists Directory

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [readme.md](readme.md)

</details>



This document describes the structure, organization, and implementation of `readme.md`, the central index file that serves as the primary entry point to the Awesome Lists ecosystem. This file is the most important component in the repository with an importance score of 1176.30, containing links to 1000+ curated external awesome list repositories organized across 20+ major categories.

For information about the quality standards that govern these lists, see [The Awesome Philosophy](#1.2). For details on how to contribute new lists to this directory, see [Creating a New Awesome List](#2.2).

---

## File Overview

The `readme.md` file is located at the repository root and serves multiple functions:

| Function | Line Range | Description |
|----------|------------|-------------|
| Branding & Logo | [readme.md:1-7]() | Centered Awesome logo with visual identity |
| Sponsor Section | [readme.md:8-77]() | Community supporter acknowledgments |
| Navigation Header | [readme.md:78-92]() | Top-level links to contribution guides and external resources |
| Table of Contents | [readme.md:93-122]() | Index of 20+ major categories |
| Categorized Lists | [readme.md:123-909]() | The main directory of 1000+ curated lists |
| Related Resources | [readme.md:910-917]() | Meta-resources for discovering and tracking lists |

The file uses a hub-and-spoke architecture where this single file connects to 1000+ external repositories, making it the most critical component of the system by several orders of magnitude.

**Sources:** [readme.md:1-917]()

---

## Structural Anatomy

```mermaid
graph TB
    subgraph "readme.md File Structure"
        LOGO["Logo & Branding<br/>[readme.md:1-7]"]
        SPONSORS["Sponsor Section<br/>[readme.md:8-77]"]
        NAV["Navigation Links<br/>[readme.md:78-92]<br/>awesome.md | contributing.md | create-list.md"]
        TOC["Table of Contents<br/>[readme.md:93-122]<br/>20+ category anchors"]
        
        PLATFORMS["## Platforms<br/>[readme.md:123-187]<br/>64 lists"]
        PROGLANG["## Programming Languages<br/>[readme.md:188-270]<br/>82 lists"]
        FRONTEND["## Front-End Development<br/>[readme.md:283-370]<br/>87 lists"]
        BACKEND["## Back-End Development<br/>[readme.md:371-406]<br/>35 lists"]
        CS["## Computer Science<br/>[readme.md:407-447]<br/>40 lists"]
        MISC["## Miscellaneous<br/>[readme.md:771-909]<br/>138 lists"]
        
        RELATED["## Related<br/>[readme.md:910-917]<br/>Meta-resources"]
    end
    
    LOGO --> SPONSORS
    SPONSORS --> NAV
    NAV --> TOC
    
    TOC -->|"internal anchor links"| PLATFORMS
    TOC -->|"internal anchor links"| PROGLANG
    TOC -->|"internal anchor links"| FRONTEND
    TOC -->|"internal anchor links"| BACKEND
    TOC -->|"internal anchor links"| CS
    TOC -->|"internal anchor links"| MISC
    
    PLATFORMS -->|"64 external links"| EXT1["External Repositories"]
    PROGLANG -->|"82 external links"| EXT2["External Repositories"]
    FRONTEND -->|"87 external links"| EXT3["External Repositories"]
    
    MISC --> RELATED
```

**Diagram: File Organization and Content Flow**

The file follows a top-down structure where users first encounter branding, then navigation aids, followed by the comprehensive categorized directory, and finally meta-resources for discovery.

**Sources:** [readme.md:1-917]()

---

## Navigation System

### Top-Level Navigation

The navigation header at [readme.md:78-83]() provides four essential links:

```markdown
<a href="awesome.md">What is an awesome list?</a>
<a href="contributing.md">Contribution guide</a>
<a href="create-list.md">Creating a list</a>
<a href="https://twitter.com/awesome__re">Twitter</a>
```

This navigation system connects the index to key documentation:
- `awesome.md` - Standards and philosophy
- `contributing.md` - Quick contribution workflow
- `create-list.md` - New list creation guide
- External social media presence

The "awesome.re" short URL at [readme.md:87]() provides a memorable entry point that resolves directly to this index.

**Sources:** [readme.md:78-92]()

### Table of Contents Structure

The table of contents at [readme.md:93-122]() uses Markdown anchor links to enable rapid navigation:

```markdown
## Contents

- [Platforms](#platforms)
- [Programming Languages](#programming-languages)
- [Front-End Development](#front-end-development)
...
- [Miscellaneous](#miscellaneous)
- [Related](#related)
```

Each anchor corresponds to a level-2 heading (`##`) in the document body, creating an internal navigation system that works on GitHub's rendered Markdown.

**Sources:** [readme.md:93-122]()

---

## Category System

The directory organizes 1000+ lists into 22 major categories. The distribution and structure are as follows:

### Category Distribution Table

| Category | Line Range | Heading | Approximate List Count |
|----------|------------|---------|------------------------|
| Platforms | [readme.md:123-187]() | `## Platforms` | 64 |
| Programming Languages | [readme.md:188-270]() | `## Programming Languages` | 82 |
| Front-End Development | [readme.md:283-370]() | `## Front-End Development` | 87 |
| Back-End Development | [readme.md:371-406]() | `## Back-End Development` | 35 |
| Computer Science | [readme.md:407-447]() | `## Computer Science` | 40 |
| Big Data | [readme.md:448-459]() | `## Big Data` | 8 |
| Theory | [readme.md:460-476]() | `## Theory` | 6 |
| Books | [readme.md:477-485]() | `## Books` | 5 |
| Editors | [readme.md:486-494]() | `## Editors` | 6 |
| Gaming | [readme.md:495-526]() | `## Gaming` | 26 |
| Development Environment | [readme.md:527-552]() | `## Development Environment` | 21 |
| Entertainment | [readme.md:553-560]() | `## Entertainment` | 4 |
| Databases | [readme.md:561-582]() | `## Databases` | 18 |
| Media | [readme.md:583-599]() | `## Media` | 13 |
| Learn | [readme.md:600-618]() | `## Learn` | 13 |
| Security | [readme.md:619-650]() | `## Security` | 30 |
| Content Management Systems | [readme.md:651-664]() | `## Content Management Systems` | 9 |
| Hardware | [readme.md:665-678]() | `## Hardware` | 8 |
| Business | [readme.md:679-693]() | `## Business` | 12 |
| Work | [readme.md:694-705]() | `## Work` | 8 |
| Networking | [readme.md:706-714]() | `## Networking` | 5 |
| Decentralized Systems | [readme.md:715-734]() | `## Decentralized Systems` | 15 |
| Health and Social Science | [readme.md:735-750]() | `## Health and Social Science` | 12 |
| Events | [readme.md:751-756]() | `## Events` | 3 |
| Testing | [readme.md:757-770]() | `## Testing` | 9 |
| Miscellaneous | [readme.md:771-909]() | `## Miscellaneous` | 138 |
| Related | [readme.md:910-917]() | `## Related` | 5 |

**Sources:** [readme.md:93-917]()

### Category Hierarchy Diagram

```mermaid
graph TB
    subgraph "Technology Domains"
        PLATFORMS["Platforms<br/>Lines 123-187<br/>64 lists"]
        PROGLANG["Programming Languages<br/>Lines 188-270<br/>82 lists"]
        FRONTEND["Front-End Development<br/>Lines 283-370<br/>87 lists"]
        BACKEND["Back-End Development<br/>Lines 371-406<br/>35 lists"]
    end
    
    subgraph "Academic & Research"
        CS["Computer Science<br/>Lines 407-447<br/>40 lists"]
        BIGDATA["Big Data<br/>Lines 448-459<br/>8 lists"]
        THEORY["Theory<br/>Lines 460-476<br/>6 lists"]
        HEALTH["Health & Social Science<br/>Lines 735-750<br/>12 lists"]
    end
    
    subgraph "Development Tools"
        EDITORS["Editors<br/>Lines 486-494<br/>6 lists"]
        DEVENV["Development Environment<br/>Lines 527-552<br/>21 lists"]
        TESTING["Testing<br/>Lines 757-770<br/>9 lists"]
    end
    
    subgraph "Infrastructure & Data"
        DATABASES["Databases<br/>Lines 561-582<br/>18 lists"]
        NETWORKING["Networking<br/>Lines 706-714<br/>5 lists"]
        SECURITY["Security<br/>Lines 619-650<br/>30 lists"]
        DECENTRAL["Decentralized Systems<br/>Lines 715-734<br/>15 lists"]
    end
    
    subgraph "Content & Media"
        MEDIA["Media<br/>Lines 583-599<br/>13 lists"]
        CMS["Content Management Systems<br/>Lines 651-664<br/>9 lists"]
        GAMING["Gaming<br/>Lines 495-526<br/>26 lists"]
    end
    
    subgraph "Learning & Business"
        BOOKS["Books<br/>Lines 477-485<br/>5 lists"]
        LEARN["Learn<br/>Lines 600-618<br/>13 lists"]
        BUSINESS["Business<br/>Lines 679-693<br/>12 lists"]
        WORK["Work<br/>Lines 694-705<br/>8 lists"]
    end
    
    subgraph "Catch-All"
        MISC["Miscellaneous<br/>Lines 771-909<br/>138 lists<br/>(Largest category)"]
    end
```

**Diagram: Category Organization by Domain**

The Miscellaneous category at [readme.md:771-909]() contains 138 lists - the largest single category - serving as a catch-all for topics that don't fit cleanly into other domains.

**Sources:** [readme.md:93-909]()

---

## Entry Format and Standards

### Basic Entry Structure

Each list entry follows a consistent Markdown format:

```markdown
- [Display Name](https://github.com/owner/repo#readme) - Short description.
```

**Example from Platforms category** at [readme.md:125]():
```markdown
- [Node.js](https://github.com/sindresorhus/awesome-nodejs#readme) - Async non-blocking event-driven JavaScript runtime built on Chrome's V8 JavaScript engine.
```

### Format Components

| Component | Purpose | Example |
|-----------|---------|---------|
| List marker | Unordered list item | `-` |
| Display name | Human-readable title | `[Node.js]` |
| Repository URL | Link to external list | `(https://github.com/sindresorhus/awesome-nodejs#readme)` |
| Description | Brief explanation | `- Async non-blocking event-driven JavaScript runtime...` |
| Anchor | Links to README | `#readme` suffix |

**Sources:** [readme.md:125-909]()

### Hierarchical Nesting

The directory supports two-level nesting for subcategories using indentation:

**Example from Programming Languages at [readme.md:190-206]():**

```markdown
- [JavaScript](https://github.com/sorrycc/awesome-javascript#readme)
	- [Promises](https://github.com/wbinnssmith/awesome-promises#readme)
	- [Standard Style](https://github.com/standard/awesome-standard#readme) - Style guide and linter.
	- [Must Watch Talks](https://github.com/bolshchikov/js-must-watch#readme)
```

The parent entry (`JavaScript`) uses standard list formatting, while child entries are indented with a tab character, creating visual hierarchy.

**Sources:** [readme.md:190-206]()

### Entry Pattern Analysis

```mermaid
graph LR
    ENTRY["List Entry"] --> NAME["Display Name"]
    ENTRY --> REPO["Repository URL"]
    ENTRY --> DESC["Description"]
    
    NAME --> |"Markdown link syntax"| LINK1["[Display Text]"]
    REPO --> |"GitHub URL pattern"| URL["github.com/owner/repo#readme"]
    DESC --> |"Follows hyphen"| TEXT["- Brief explanation ending with period"]
    
    URL --> OWNER["Repository Owner"]
    URL --> REPONAME["Repository Name"]
    URL --> ANCHOR["#readme anchor"]
    
    ENTRY --> |"Optional"| CHILDREN["Child Entries<br/>(indented with tab)"]
```

**Diagram: Entry Format Pattern**

**Sources:** [readme.md:125-909]()

---

## Formatting Conventions

### Description Guidelines

Descriptions follow specific conventions visible throughout the file:

1. **Brevity**: Most descriptions are 5-15 words at [readme.md:125-909]()
2. **Terminal punctuation**: All descriptions end with a period
3. **Sentence fragments**: Often omit subject for conciseness
4. **Technology focus**: Emphasize technical capabilities or purpose

**Examples:**

- [readme.md:125](): `"Async non-blocking event-driven JavaScript runtime built on Chrome's V8 JavaScript engine."`
- [readme.md:148](): `"Cloud platform as a service."`
- [readme.md:242](): `"Popular secure object-oriented language designed for flexibility to 'write once, run anywhere'."`

### URL Structure

All repository links follow a consistent pattern:

```
https://github.com/{owner}/{repository}#readme
```

The `#readme` anchor ensures users land at the list's README content rather than the repository root.

**Sources:** [readme.md:125-909]()

---

## Special Sections

### Separator Banners

The file includes visual separator sections for emphasis. At [readme.md:271-281](), a "Stand With Ukraine" banner separates Programming Languages from Front-End Development:

```markdown
<br>
<hr>
<br>
<br>
<a href="https://vshymanskyy.github.io/StandWithUkraine">
	<img src="https://raw.githubusercontent.com/vshymanskyy/StandWithUkraine/main/banner2-direct.svg">
</a>
<br>
<br>
<hr>
<br>
```

This provides visual breaks between major thematic sections while supporting a social cause.

**Sources:** [readme.md:271-281]()

### Related Resources Section

The final section at [readme.md:910-917]() provides meta-resources:

```markdown
## Related

- [All Awesome Lists](https://github.com/topics/awesome) - All the Awesome lists on GitHub.
- [Awesome Search](https://awesomelists.top) - Quick search for Awesome lists.
- [StumbleUponAwesome](https://github.com/basharovV/StumbleUponAwesome) - Discover random pages from the Awesome dataset using a browser extension.
- [Awesome CLI](https://github.com/umutphp/awesome-cli) - A simple command-line tool to dive into Awesome lists.
- [Track Awesome List](https://www.trackawesomelist.com) - View the latest updates of Awesome lists.
```

These external tools and indexes provide alternative discovery mechanisms beyond the main directory.

**Sources:** [readme.md:910-917]()

---

## Content Scale and Scope

### Distribution Analysis

```mermaid
graph TD
    ROOT["readme.md<br/>Total: 1000+ lists"]
    
    ROOT --> TOP3["Top 3 Categories<br/>256 lists (25%)"]
    ROOT --> MID8["Middle 8 Categories<br/>235 lists (23%)"]
    ROOT --> SMALL11["Small 11 Categories<br/>371 lists (37%)"]
    ROOT --> MISC["Miscellaneous<br/>138 lists (14%)"]
    
    TOP3 --> FRONTEND_L["Front-End: 87"]
    TOP3 --> PROGLANG_L["Programming: 82"]
    TOP3 --> PLATFORMS_L["Platforms: 64"]
    
    MID8 --> CS_L["Computer Science: 40"]
    MID8 --> BACKEND_L["Back-End: 35"]
    MID8 --> SECURITY_L["Security: 30"]
    MID8 --> GAMING_L["Gaming: 26"]
    MID8 --> DEVENV_L["Dev Environment: 21"]
    MID8 --> DATABASES_L["Databases: 18"]
    MID8 --> DECENTRAL_L["Decentralized: 15"]
    MID8 --> MEDIA_L["Media: 13"]
    
    SMALL11 --> LEARN_L["Learn: 13"]
    SMALL11 --> BUSINESS_L["Business: 12"]
    SMALL11 --> HEALTH_L["Health: 12"]
    SMALL11 --> CMS_L["CMS: 9"]
    SMALL11 --> TESTING_L["Testing: 9"]
    SMALL11 --> WORK_L["Work: 8"]
    SMALL11 --> BIGDATA_L["Big Data: 8"]
    SMALL11 --> HARDWARE_L["Hardware: 8"]
    SMALL11 --> THEORY_L["Theory: 6"]
    SMALL11 --> EDITORS_L["Editors: 6"]
    SMALL11 --> NETWORKING_L["Networking: 5"]
```

**Diagram: List Distribution Across Categories**

The distribution shows:
- **Heavy concentration**: Top 3 categories contain 25% of all lists
- **Long tail**: 11 categories have fewer than 10 lists each
- **Miscellaneous dominance**: Single largest category at 14% of total

**Sources:** [readme.md:93-909]()

---

## Index Maintenance

### Merge Strategy

The repository uses a special Git merge strategy for `readme.md` configured in `.gitattributes` at [.gitattributes:8]():

```
readme.md merge=union
```

This `union` merge strategy automatically combines changes from different branches without conflicts, essential for a file that receives frequent concurrent updates from multiple contributors. When two contributors add different lists simultaneously, Git merges both additions rather than creating a conflict.

**Sources:** [.gitattributes:8]()

### Update Workflow

```mermaid
sequenceDiagram
    participant C1 as "Contributor 1"
    participant C2 as "Contributor 2"
    participant README as "readme.md"
    participant GIT as "Git Union Merge"
    participant MAIN as "main branch"
    
    C1->>README: "Add list to Platforms<br/>[line 150]"
    C2->>README: "Add list to Databases<br/>[line 575]"
    
    C1->>MAIN: "Submit PR #1"
    C2->>MAIN: "Submit PR #2"
    
    MAIN->>GIT: "Merge PR #1"
    GIT->>README: "Union merge: combine changes"
    
    MAIN->>GIT: "Merge PR #2"
    GIT->>README: "Union merge: no conflict"
    
    README->>MAIN: "Both additions preserved<br/>No manual conflict resolution"
```

**Diagram: Concurrent Update Handling**

This technical solution prevents the scaling problem that would otherwise occur with 1000+ lists and frequent updates.

**Sources:** [.gitattributes:8]()

---

## Discovery Patterns

### Search Optimization

The file structure optimizes for multiple discovery patterns:

| Pattern | Mechanism | Example |
|---------|-----------|---------|
| Browse by category | Table of contents navigation | User clicks `#platforms` to see platform lists |
| Keyword search | Browser find (Ctrl+F) | Searching "React" finds entries at [readme.md:294-296]() |
| Hierarchical exploration | Indented subcategories | JavaScript → Promises → Functional Programming |
| Sequential scanning | Logical category order | Platforms → Languages → Front-End → Back-End |

### External Link Pattern

All 1000+ external links follow this structure:

```
https://github.com/{owner}/{repository}#readme
```

Examples:
- [readme.md:125](): `https://github.com/sindresorhus/awesome-nodejs#readme`
- [readme.md:210](): `https://github.com/vinta/awesome-python#readme`
- [readme.md:294](): `https://github.com/enaqx/awesome-react#readme`

The consistent pattern enables:
- Automated link validation (used by CI/CD at [.github/workflows/repo_linter.sh]())
- Programmatic extraction for indexing tools
- Reliable navigation experience

**Sources:** [readme.md:125-909](), [.github/workflows/repo_linter.sh]()

---

## Integration Points

### Cross-Document References

The navigation header at [readme.md:78-83]() creates explicit integration with other documentation:

```mermaid
graph LR
    README["readme.md<br/>Main Index"] --> AWESOME["awesome.md<br/>Standards Document"]
    README --> CONTRIB["contributing.md<br/>Quick Contribution"]
    README --> CREATE["create-list.md<br/>New List Guide"]
    
    AWESOME -.->|"Defines quality for"| README
    CONTRIB -.->|"Guides edits to"| README
    CREATE -.->|"Templates new entries for"| README
```

**Diagram: Documentation Integration**

These bidirectional relationships ensure the index remains connected to its governance and contribution systems.

**Sources:** [readme.md:78-83]()

### External Tool Integration

The Related section at [readme.md:910-917]() connects to ecosystem tools:

- **[Track Awesome List](https://www.trackawesomelist.com)**: Monitors updates to lists linked from this index
- **[Awesome Search](https://awesomelists.top)**: Provides full-text search across all linked lists
- **[StumbleUponAwesome](https://github.com/basharovV/StumbleUponAwesome)**: Random discovery browser extension
- **[Awesome CLI](https://github.com/umutphp/awesome-cli)**: Command-line navigation tool

These tools parse the consistent structure of `readme.md` to provide enhanced discovery experiences.

**Sources:** [readme.md:910-917]()

---

## Technical Characteristics

### File Metadata

| Property | Value |
|----------|-------|
| File path | `readme.md` |
| Importance score | 1176.30 (50x higher than next file) |
| Total lines | ~917 |
| External links | 1000+ |
| Categories | 22 major + subcategories |
| Format | GitHub-flavored Markdown |
| Merge strategy | `union` (from [.gitattributes:8]()) |

### Rendering Optimization

The file uses GitHub-specific Markdown features:

1. **Anchor links**: `#platforms` resolves to `## Platforms` heading
2. **HTML for branding**: [readme.md:1-77]() uses `<div>`, `<img>`, `<a>` tags for precise layout control
3. **Image embedding**: Logo and sponsor images use absolute URLs
4. **Line breaks**: Strategic `<br>` tags create visual spacing

These features ensure optimal rendering on GitHub's Markdown processor.

**Sources:** [readme.md:1-917](), [.gitattributes:8]()

---

## Summary

The `readme.md` file serves as the central hub of the Awesome Lists ecosystem through:

1. **Comprehensive indexing**: 1000+ curated lists across 22 major categories
2. **Consistent formatting**: Standardized entry structure enables both human and machine parsing
3. **Scalable architecture**: Union merge strategy prevents conflicts at scale
4. **Integrated navigation**: Bidirectional links to documentation and external tools
5. **Hierarchical organization**: Two-level nesting provides category and subcategory structure

With an importance score of 1176.30 - 50 times higher than any other file - this index represents the primary value proposition of the entire repository. Its structure balances human readability with technical maintainability, enabling both casual browsing and programmatic access.

**Sources:** [readme.md:1-917](), [.gitattributes:8]()

---

# Page: The Awesome Philosophy

# The Awesome Philosophy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)

</details>



This document explains the core philosophical principles and quality standards that govern the awesome ecosystem, as defined in the official manifesto. It covers the fundamental principle of "only awesome is awesome," quality curation standards, and the philosophical foundation for badges and community guidelines.

For information about the practical application of these principles in contribution workflows, see [Contributing to Awesome](#2). For technical implementation of quality enforcement, see [Quality Control System](#3).

## The Manifesto Foundation

The awesome ecosystem is built on a fundamental philosophical distinction between **curation** and **collection**. This principle is codified in the official manifesto and serves as the foundation for all quality standards and community practices.

### Core Principle: "Only Awesome is Awesome"

The central tenet of the awesome philosophy is expressed in the manifesto's core principle: curation over collection. This means that inclusion in an awesome list requires deliberate evaluation rather than exhaustive compilation.

```mermaid
graph TD
    manifesto["awesome.md manifesto"]
    principle["Only awesome is awesome"]
    curation["Curation not collection"]
    research["Research requirement"]
    personal["Personal recommendation"]
    quality["Quality over quantity"]
    
    manifesto --> principle
    principle --> curation
    curation --> research
    curation --> personal
    curation --> quality
    
    research --> exclude["Rather leave stuff out"]
    personal --> include["Only personally recommended"]
    quality --> awesome["Actually awesome stuff"]
```
**Philosophical Hierarchy of Awesome Standards**

The manifesto establishes that contributors must research whether items are "actually awesome" and should only include items they can personally recommend. The philosophy explicitly states it's better to exclude questionable items than to include too much content.

**Sources:** [awesome.md:1-10]()

### Philosophical Implementation Pipeline

The awesome philosophy is implemented through a structured approach that bridges abstract principles to concrete quality standards:

```mermaid
flowchart LR
    subgraph "Philosophy"
        manifesto["awesome.md"]
        awesome_principle["Only awesome is awesome"]
        curation_principle["Curation not collection"]
    end
    
    subgraph "Standards"
        comment_requirement["Comment on why awesome"]
        clear_scope["Clear list scope"]
        grammar_standards["Grammar requirements"]
        license_guidance["License selection"]
    end
    
    subgraph "Implementation"
        badge_system["Badge recognition"]
        contribution_guidelines["Contributing.md"]
        pr_requirements["Pull request validation"]
    end
    
    manifesto --> awesome_principle
    awesome_principle --> curation_principle
    curation_principle --> comment_requirement
    comment_requirement --> clear_scope
    clear_scope --> grammar_standards
    grammar_standards --> license_guidance
    license_guidance --> badge_system
    badge_system --> contribution_guidelines
    contribution_guidelines --> pr_requirements
```
**Philosophy to Implementation Pipeline**

**Sources:** [awesome.md:1-86]()

## Quality Curation Standards

The manifesto defines specific quality standards that operationalize the "only awesome is awesome" principle:

### Explanatory Requirements

The philosophy requires that list maintainers not only curate content but also explain their curation decisions. Each item should include commentary on why it's awesome and how readers will benefit from it.

### Scope Definition

Lists must have succinct descriptions and cover specific, well-defined scopes. The manifesto encourages linking to other awesome lists when they already cover subjects adequately, preventing redundant collection.

### Technical Standards

| Standard | Requirement | Purpose |
|----------|------------|---------|
| Grammar | Grammatically correct, typo-free | Maintains professional quality |
| Markdown | No formatting errors | Ensures consistency |
| License | Creative Commons (CC0 recommended) | Enables proper distribution |
| TOC | Table of contents required | Improves navigation |
| Consistency | All entries follow same format | Professional presentation |

**Sources:** [awesome.md:55-86]()

## Badge Philosophy and Recognition System

The badge system represents the philosophical principle of recognition and quality validation within the awesome ecosystem:

```mermaid
graph TB
    subgraph "Badge Types"
        awesome_badge["Awesome Badge"]
        mentioned_badge["Mentioned Badge"]
    end
    
    subgraph "Badge Recipients"
        awesome_lists["Awesome Lists"]
        featured_projects["Featured Projects"]
    end
    
    subgraph "Badge Variants"
        regular["badge.svg"]
        flat["badge-flat.svg"] 
        flat2["badge-flat2.svg"]
        mentioned_regular["mentioned-badge.svg"]
        mentioned_flat["mentioned-badge-flat.svg"]
    end
    
    subgraph "Usage Rules"
        no_modification["No modifications allowed"]
        private_allowed["Private lists allowed"]
        optional["Optional for projects"]
        encourage["Maintainers encourage usage"]
    end
    
    awesome_badge --> awesome_lists
    mentioned_badge --> featured_projects
    
    awesome_badge --> regular
    awesome_badge --> flat
    awesome_badge --> flat2
    mentioned_badge --> mentioned_regular
    mentioned_badge --> mentioned_flat
    
    awesome_lists --> no_modification
    featured_projects --> private_allowed
    awesome_lists --> optional
    featured_projects --> encourage
```
**Badge System Architecture**

### Awesome Badge Philosophy

The awesome badge serves as a quality certification for lists that adhere to the manifesto principles. Lists can use the badge regardless of inclusion in the main directory, extending the philosophy beyond the central repository.

### Mentioned Badge Philosophy  

The mentioned badge creates a bidirectional recognition system where featured projects can display their inclusion in awesome lists. This encourages quality projects and creates network effects that reinforce the curation philosophy.

**Sources:** [awesome.md:11-54]()

## Community Philosophy and Governance

The manifesto establishes philosophical principles for community interaction and governance:

### Inclusive Decision Making

The philosophy emphasizes respecting diverse opinions and reconsidering decisions when community disagreement exists. This reflects a collaborative approach to curation rather than authoritarian gatekeeping.

### Contribution Philosophy

The manifesto encourages clear contribution guidelines and suggests adapting existing templates rather than creating from scratch, promoting consistency across the ecosystem while allowing customization.

### Open Licensing Philosophy

The recommendation for CC0 licensing reflects a commitment to maximum openness and reusability, supporting the philosophy that awesome content should benefit the entire community without legal barriers.

**Sources:** [awesome.md:67-86]()

## Implementation in Codebase

The philosophical principles are implemented through specific code entities and documentation files:

| Philosophy | Implementation | Code Entity |
|------------|----------------|-------------|
| Curation standards | Quality requirements | `awesome.md` manifesto |
| Badge system | Recognition mechanism | Badge SVG assets |
| Community governance | Contribution guidelines | `contributing.md` |
| Quality enforcement | Automated validation | GitHub Actions workflow |

The manifesto serves as the foundational document that informs all other quality control mechanisms and community practices throughout the awesome ecosystem.

**Sources:** [awesome.md:1-86]()

---

# Page: Contributing to Awesome

# Contributing to Awesome

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)
- [create-list.md](create-list.md)
- [pull_request_template.md](pull_request_template.md)

</details>



This document provides a comprehensive overview of contributing to the awesome ecosystem, covering the different types of contributions and general workflow processes. The awesome repository operates as a curated meta-directory that maintains quality through community-driven processes and automated validation.

For specific step-by-step instructions on adding items to existing lists, see [Adding to Existing Lists](#2.1). For creating entirely new awesome lists, see [Creating a New List](#2.2). For detailed pull request requirements and validation checklists, see [Pull Request Requirements](#2.3).

## Types of Contributions

The awesome ecosystem supports three primary contribution types, each with distinct workflows and requirements:

| Contribution Type | Target | Process Complexity | Review Requirements |
|------------------|--------|-------------------|-------------------|
| Adding to existing lists | External awesome repositories | Low | External maintainer review |
| Adding new lists | This repository (`sindresorhus/awesome`) | High | Template compliance + peer review |
| Creating new lists | New repository creation | High | 30-day maturation + full validation |

### Contributing to External Lists

Most contribution activity occurs in external awesome repositories. Contributors add items directly to the target list's `readme.md` file following that repository's specific guidelines and maintainer preferences.

### Contributing to the Meta-Directory

Adding new awesome lists to the central directory requires adherence to strict quality standards defined in [pull_request_template.md:1-50]() and validation through the automated workflow system.

### Creating New Awesome Lists

New list creation involves establishing a new repository, allowing 30-day maturation, and meeting all quality criteria before submission to the meta-directory.

Sources: [contributing.md:5-31]()

## Contribution Workflow Overview

```mermaid
flowchart TD
    START["Contributor Intent"]
    
    subgraph "Contribution Path Decision"
        TYPE_CHECK{"Contribution Type?"}
        EXISTING["Add to Existing List"]
        NEW_ENTRY["Add New List to Directory"]
        CREATE_LIST["Create New Awesome List"]
    end
    
    subgraph "External Repository Process"
        EXT_README["Edit External readme.md"]
        EXT_PR["Submit External PR"]
        EXT_REVIEW["External Maintainer Review"]
    end
    
    subgraph "Meta-Directory Process"
        PREREQ["Check Prerequisites"]
        TEMPLATE["Follow pull_request_template.md"]
        PEER_REV["Complete 2 PR Reviews"]
        META_PR["Submit PR to sindresorhus/awesome"]
        AUTO_VALIDATE["GitHub Actions Validation"]
        MANUAL_REVIEW["Maintainer Review"]
    end
    
    subgraph "New List Creation Process"
        SETUP_REPO["Create Repository"]
        WAIT_30["Wait 30 Days"]
        BUILD_CONTENT["Develop List Content"]
        MEET_STANDARDS["Meet Quality Standards"]
        SUBMIT_META["Submit to Meta-Directory"]
    end
    
    START --> TYPE_CHECK
    TYPE_CHECK -->|"Existing Item"| EXISTING
    TYPE_CHECK -->|"New List Entry"| NEW_ENTRY
    TYPE_CHECK -->|"Brand New List"| CREATE_LIST
    
    EXISTING --> EXT_README
    EXT_README --> EXT_PR
    EXT_PR --> EXT_REVIEW
    
    NEW_ENTRY --> PREREQ
    PREREQ --> TEMPLATE
    TEMPLATE --> PEER_REV
    PEER_REV --> META_PR
    META_PR --> AUTO_VALIDATE
    AUTO_VALIDATE --> MANUAL_REVIEW
    
    CREATE_LIST --> SETUP_REPO
    SETUP_REPO --> WAIT_30
    WAIT_30 --> BUILD_CONTENT
    BUILD_CONTENT --> MEET_STANDARDS
    MEET_STANDARDS --> SUBMIT_META
    SUBMIT_META --> PREREQ
```

Sources: [contributing.md:5-31]()

## Prerequisites and Requirements

### GitHub Account Requirement

All contributions require a GitHub account as specified in [contributing.md:17](). The platform provides the collaborative infrastructure for pull requests, code review, and automated validation.

### Code of Conduct Compliance

Contributors must abide by the terms defined in [code-of-conduct.md]() as referenced in [contributing.md:3](). This establishes behavioral standards and community expectations across the entire awesome ecosystem.

### Technical Prerequisites

Contributors need familiarity with:
- GitHub Flavored Markdown syntax
- Git workflow and pull request process
- Basic understanding of awesome list formatting conventions

Sources: [contributing.md:3](), [contributing.md:17](), [contributing.md:22]()

## Quality Standards Framework

```mermaid
graph TB
    subgraph "Documentation Standards"
        CONTRIB["contributing.md"]
        TEMPLATE["pull_request_template.md"]
        CREATE["create-list.md"]
        COC["code-of-conduct.md"]
    end
    
    subgraph "Validation Processes"
        PEER["2 PR Reviews Required"]
        AUTO["Automated GitHub Actions"]
        LINT["awesome-lint Validation"]
        MANUAL["Maintainer Review"]
    end
    
    subgraph "Quality Gates"
        AGE["30-Day Maturation"]
        STANDARDS["Awesome Manifesto Compliance"]
        FORMAT["Formatting Requirements"]
        UNICORN["Unicorn Verification"]
    end
    
    subgraph "File Targets"
        README["readme.md"]
        TARGET_REPO["External Repository"]
    end
    
    CONTRIB --> PEER
    TEMPLATE --> AUTO
    CREATE --> AGE
    COC --> MANUAL
    
    PEER --> STANDARDS
    AUTO --> LINT
    AGE --> STANDARDS
    
    STANDARDS --> FORMAT
    FORMAT --> UNICORN
    LINT --> MANUAL
    UNICORN --> MANUAL
    
    MANUAL --> README
    PEER --> TARGET_REPO
```

Sources: [contributing.md:7](), [contributing.md:11](), [contributing.md:28]()

## Pull Request Update Process

When maintainers request changes to pull requests, contributors can modify their submissions through several methods as outlined in [contributing.md:30](). Common reasons for revision requests include:

- Spelling errors or formatting issues
- Non-compliance with awesome list guidelines
- Missing required template elements
- Insufficient peer review completion

The update process maintains the original pull request while allowing iterative improvements based on maintainer feedback.

Sources: [contributing.md:26-31]()

## Integration with Automated Systems

The contribution system integrates with automated validation through GitHub Actions workflows that execute quality checks on submitted pull requests. This automation supplements manual review processes while maintaining the community-driven nature of awesome list curation.

For detailed information about automated validation processes, see [Automated Validation](#3.3). For comprehensive quality standards, see [Content Quality Standards](#3.2).

Sources: [contributing.md:7]()

---

# Page: Quick Contribution Guide

# Quick Contribution Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contributing.md](contributing.md)

</details>



## Purpose and Scope

This document describes the streamlined process for adding items to existing awesome lists using GitHub's web-based editing interface. This workflow is designed for contributors who want to make quick additions without creating entirely new lists or setting up a local development environment.

For creating your own awesome list from scratch, see [Creating a New Awesome List](#2.2). For detailed pull request requirements and the comprehensive checklist, see [Pull Request Guidelines and Checklist](#2.3). For understanding what makes content appropriate for inclusion, see [The Awesome Philosophy](#1.2).

**Sources:** [contributing.md:13-24]()

---

## Contribution Workflow Overview

The quick contribution process allows contributors to propose additions directly through GitHub's web interface without cloning repositories or using git commands. This process is specifically designed for:

- Adding new items to existing awesome lists
- Making minor corrections or improvements
- Contributing single-line additions to the main index at [readme.md]()

The workflow takes advantage of GitHub's built-in file editor and automatically generates a pull request from the changes.

**Sources:** [contributing.md:13-17]()

---

## Prerequisites

Before beginning the quick contribution process, contributors must have:

| Requirement | Description | Reference |
|------------|-------------|-----------|
| GitHub Account | A registered account on GitHub.com | [contributing.md:17]() |
| Code of Conduct Acceptance | Agreement to abide by community standards | [contributing.md:3]() |
| Basic Markdown Knowledge | Understanding of GitHub Flavored Markdown syntax | [contributing.md:22]() |

New contributors unfamiliar with GitHub can refer to the first-contributions guide referenced in [contributing.md:17]().

**Sources:** [contributing.md:17](), [contributing.md:3]()

---

## Step-by-Step Web Editing Workflow

### Process Flow Diagram

```mermaid
sequenceDiagram
    actor Contributor
    participant GitHub as "GitHub Web Interface"
    participant RepoPage as "Repository Page<br/>(e.g., sindresorhus/awesome)"
    participant ReadmeFile as "readme.md File View"
    participant Editor as "In-Browser Editor"
    participant ProposeForm as "Propose Changes Form"
    participant PRSystem as "Pull Request System"
    participant Maintainer

    Contributor->>GitHub: "1. Navigate to target repository"
    GitHub->>RepoPage: "Display repository home page"
    
    Contributor->>RepoPage: "2. Click on readme.md"
    RepoPage->>ReadmeFile: "Display file contents"
    
    Contributor->>ReadmeFile: "3. Click edit icon (pencil)"
    ReadmeFile->>Editor: "Fork if needed & open editor"
    
    Contributor->>Editor: "4. Edit file using GFM"
    Note over Editor: "Follow list guidelines<br/>Insert item in appropriate location"
    
    Contributor->>Editor: "5. Click 'Propose file change'"
    Editor->>ProposeForm: "Show commit message form"
    
    Contributor->>ProposeForm: "6. Explain reasoning for change"
    ProposeForm->>PRSystem: "Generate pull request"
    
    Contributor->>PRSystem: "7. Submit pull request"
    PRSystem->>Maintainer: "Notify of new PR"
    
    alt Changes Requested
        Maintainer->>Contributor: "Request modifications"
        Contributor->>Editor: "Update PR branch"
    else Approved
        Maintainer->>PRSystem: "Merge changes"
    end
```

**Sources:** [contributing.md:19-24]()

### Detailed Step Instructions

#### Step 1: Access the Repository

Navigate to the GitHub page of the awesome list you wish to contribute to. The URL pattern follows:

```
https://github.com/{owner}/{repository}
```

Example: `https://github.com/sindresorhus/awesome` as shown in [contributing.md:19]().

#### Step 2: Open the readme.md File

Click on the `readme.md` file from the repository's file listing. This file contains the curated list of items and follows the structure documented in [The Main Awesome Lists Directory](#1.1).

**Sources:** [contributing.md:20]()

#### Step 3: Initiate Editing

Click the edit icon (pencil symbol) in the file view. GitHub will automatically fork the repository to your account if you don't have write access, creating a branch for your changes.

**Sources:** [contributing.md:21]()

#### Step 4: Edit Content

The in-browser editor provides a text area for modifying the file. Key considerations:

- **Markdown Format**: Use GitHub Flavored Markdown syntax as referenced in [contributing.md:22]()
- **List Guidelines**: Adherence to guidelines from [pull_request_template.md]() is required (detailed in [Pull Request Guidelines and Checklist](#2.3))
- **Alphabetical Ordering**: Most lists maintain alphabetical ordering within sections
- **Description Format**: Typically follows the pattern: `- [Item Name](url) - Brief description.`

**Sources:** [contributing.md:22]()

#### Step 5: Propose Changes

After editing, scroll to the bottom of the page to find the "Propose file change" form. This creates a commit in your forked branch.

**Sources:** [contributing.md:23]()

#### Step 6: Provide Rationale

In the commit message fields:

- **Summary Line**: Brief description of what you're adding
- **Extended Description**: Explain why this addition is valuable and awesome

The rationale helps maintainers understand the contribution's merit and ensures it aligns with the curation philosophy documented in [The Awesome Philosophy](#1.2).

**Sources:** [contributing.md:23]()

#### Step 7: Submit Pull Request

After proposing the file change, GitHub displays a pull request creation page. Review the changes and submit the pull request. The PR will automatically populate with the template from [pull_request_template.md](), which includes a comprehensive checklist.

**Sources:** [contributing.md:24]()

---

## File and System Interactions

### Component Interaction Diagram

```mermaid
graph TB
    WebEditor["GitHub Web Editor<br/>(browser-based)"]
    ContribGuide["contributing.md<br/>Lines 13-24<br/>Quick contribution steps"]
    ReadmeFile["readme.md<br/>(target file)"]
    PRTemplate["pull_request_template.md<br/>Auto-populated checklist"]
    GitAttr[".gitattributes<br/>Union merge strategy"]
    Workflow[".github/workflows/main.yml<br/>CI/CD validation"]
    
    ContribGuide -->|"Documents process for"| WebEditor
    WebEditor -->|"Modifies"| ReadmeFile
    WebEditor -->|"Triggers fork and branch creation"| GitFork["Forked Repository<br/>(contributor's account)"]
    
    GitFork -->|"Generates"| PullRequest["Pull Request"]
    PullRequest -->|"Populated with template from"| PRTemplate
    
    ReadmeFile -->|"Merge strategy defined in"| GitAttr
    PullRequest -->|"Triggers"| Workflow
    
    Workflow -->|"Validates changes to"| ReadmeFile
```

**Sources:** [contributing.md:13-24](), [.gitattributes]() (referenced in system overview), [.github/workflows/main.yml]() (referenced in system overview)

---

## Markdown Formatting Requirements

### GitHub Flavored Markdown Syntax

Contributors must use GitHub Flavored Markdown (GFM) syntax when editing [readme.md](). Common formatting patterns include:

| Element | Syntax | Example |
|---------|--------|---------|
| Link | `[Text](URL)` | `[Awesome Node.js](https://github.com/sindresorhus/awesome-nodejs)` |
| Description | `- [Name](URL) - Description.` | `- [Express](https://expressjs.com) - Web framework.` |
| Bold | `**text**` | `**Important note**` |
| Code | `` `code` `` | `` `npm install` `` |
| Headings | `## Heading` | `## Contents` |

The GFM specification is referenced in [contributing.md:22]() and provides additional features beyond standard Markdown, including task lists, tables, and strikethrough.

**Sources:** [contributing.md:22]()

### List Item Format Standards

While detailed requirements are in [Pull Request Guidelines and Checklist](#2.3), basic formatting for list items typically follows:

```markdown
- [Project Name](https://project-url.com) - Brief description that explains what makes it awesome.
```

Key formatting rules:
- Single dash (`-`) for list items
- Project name in square brackets before URL
- Space-dash-space before description
- Period at end of description
- Descriptions should be concise but informative

**Sources:** [contributing.md:22]()

---

## Updating Pull Requests

### Post-Submission Modification Process

Maintainers may request changes to pull requests before merging. Common reasons include:

- Spelling or grammar errors
- Non-compliance with list guidelines
- Incorrect formatting
- Missing or inadequate descriptions
- Alphabetical ordering issues

When changes are requested, contributors need to update their PR branch.

**Sources:** [contributing.md:26-28]()

### Amendment Methods

The contributing guide references an external resource for amending commits located at:

```
https://github.com/RichardLitt/knowledge/blob/master/github/amending-a-commit-guide.md
```

This guide covers multiple approaches for updating pull requests:

1. **Web Interface Method**: Return to the forked repository and edit the file again
2. **Git Commit Amendment**: Use `git commit --amend` for local changes
3. **Additional Commits**: Push new commits to the same branch
4. **Force Push**: Use `git push --force` after amending (with caution)

The PR automatically updates when the branch receives new commits.

**Sources:** [contributing.md:30]()

### Update Workflow

```mermaid
flowchart TD
    PRSubmitted["Pull Request Submitted"]
    MaintainerReview["Maintainer Reviews PR"]
    Decision{"Changes<br/>Needed?"}
    Approved["PR Approved"]
    Merged["Changes Merged to Main"]
    
    RequestChanges["Maintainer Requests Changes"]
    ContribNotified["Contributor Notified via GitHub"]
    
    EditBranch["Contributor Edits Branch<br/>(via web or git)"]
    PushUpdate["Push Updates to PR Branch"]
    PRUpdated["PR Automatically Updates"]
    
    PRSubmitted --> MaintainerReview
    MaintainerReview --> Decision
    
    Decision -->|"No"| Approved
    Decision -->|"Yes"| RequestChanges
    
    Approved --> Merged
    
    RequestChanges --> ContribNotified
    ContribNotified --> EditBranch
    EditBranch --> PushUpdate
    PushUpdate --> PRUpdated
    PRUpdated --> MaintainerReview
```

**Sources:** [contributing.md:26-30]()

---

## Relationship to Other Contribution Paths

The quick contribution workflow documented in [contributing.md:13-24]() is one of three distinct contribution paths:

| Contribution Type | Documented In | Complexity | Use Case |
|------------------|---------------|------------|----------|
| **Quick Edit** (this page) | [contributing.md:13-24]() | Low | Adding items to existing lists |
| **New Awesome List** | [create-list.md]() | High | Creating entirely new curated lists |
| **Add List to Index** | [pull_request_template.md]() | Medium | Submitting new list to main directory |

Each path has different requirements and validation processes as shown in Diagram 2 of the system overview.

**Sources:** [contributing.md:5-11]()

---

## Common Workflow Patterns

### Typical Contribution Scenarios

```mermaid
graph LR
    Start["Contributor Discovers<br/>Missing Awesome Item"]
    
    CheckExists{"Item Already<br/>in List?"}
    CheckQuality{"Meets Awesome<br/>Standards?"}
    
    FindList["Identify Appropriate<br/>Awesome List"]
    Navigate["Navigate to Repository<br/>GitHub Page"]
    EditFile["Edit readme.md<br/>via Web Interface"]
    AddItem["Add Item Following<br/>GFM Format"]
    Propose["Propose File Change<br/>with Explanation"]
    SubmitPR["Submit Pull Request"]
    
    AlreadyExists["No Action Needed"]
    NotAwesome["Consider if Truly<br/>Worth Adding"]
    
    Start --> CheckExists
    CheckExists -->|"No"| CheckQuality
    CheckExists -->|"Yes"| AlreadyExists
    
    CheckQuality -->|"Yes"| FindList
    CheckQuality -->|"No"| NotAwesome
    
    FindList --> Navigate
    Navigate --> EditFile
    EditFile --> AddItem
    AddItem --> Propose
    Propose --> SubmitPR
```

**Sources:** [contributing.md:13-24]()

---

## Integration with Quality Systems

### Validation Flow

Even quick contributions through the web interface undergo validation:

1. **Template Application**: [pull_request_template.md]() automatically populates with checklist
2. **Automated Linting**: Changes to [readme.md]() trigger [.github/workflows/main.yml]()
3. **Manual Review**: Maintainers verify against [awesome.md]() standards
4. **Merge Strategy**: [.gitattributes]() union merge prevents conflicts

The comprehensive validation process is documented in [Automated Quality Validation](#3.3) and [Pull Request Guidelines and Checklist](#2.3).

**Sources:** [contributing.md:7](), [contributing.md:22]()

---

## Key Files Referenced

| File | Purpose | Lines Referenced |
|------|---------|------------------|
| [contributing.md]() | Primary documentation for quick contribution workflow | 3, 7, 13-24, 26-30 |
| [pull_request_template.md]() | Auto-populated checklist for PRs | Referenced at line 7 |
| [code-of-conduct.md]() | Community standards | Referenced at line 3 |
| [readme.md]() | Target file for most quick contributions | Referenced at lines 20-22 |

**Sources:** [contributing.md:1-31]()

---

# Page: Creating a New Awesome List

# Creating a New List

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)
- [create-list.md](create-list.md)

</details>



This document provides comprehensive guidance for creating and submitting a new Awesome list to the main Awesome repository. The process involves strict adherence to the Awesome manifesto, a mandatory 30-day maturation period, and compliance with quality standards defined in the `awesome.md` and `create-list.md` files.

For information about contributing to existing lists instead of creating a new one, see [Adding to Existing Lists](#2.1). For details about the pull request submission process, see [Pull Request Requirements](#2.3).

Sources: [create-list.md:1-9](), [awesome.md:1-86]()

## Understanding the Awesome Philosophy

Before creating a new list, you must understand the core philosophy defined in `awesome.md`. The Awesome manifesto establishes the fundamental principle:

> If you want your list to be included on `awesome`, try to only include actual awesome stuff in your list. After all, it's a curation, not a collection.

The manifesto defines "awesome" with the principle **"Only awesome is awesome"**:

> Research if the stuff you're including is actually awesome. Only put stuff on the list that you or another contributor can personally recommend. You should rather leave stuff out than include too much.

This means your list must be a **curation** of personally recommended resources, not a comprehensive directory of everything available in your domain.

Sources: [awesome.md:3-9]()

## Creation Workflow

Creating and submitting a new Awesome list follows the process defined in `create-list.md`:

#### List Creation Process Flow

```mermaid
flowchart TD
    A["New List Idea"] --> B["Read awesome.md manifesto"]
    B --> C["Read pull_request_template.md guidelines"]
    C --> D["Search existing lists in readme.md"]
    D -->|"Duplicate found"| E["Contribute to existing list"]
    D -->|"No duplicate"| F["Create repository"]
    F --> G["Structure according to awesome.md standards"]
    G --> H["Add curated content"]
    H --> I["Run awesome-lint validation"]
    I -->|"Issues found"| J["Fix linting issues"]
    J --> I
    I -->|"Passes validation"| K["Wait minimum 30 days"]
    K --> L["Review pull_request_template.md again"]
    L --> M["Submit pull request"]
    M --> N["Maintainer review process"]
```

The mandatory steps from `create-list.md` are:

1. **Read compliance documents**: `awesome.md` manifesto and `pull_request_template.md` guidelines
2. **Search for duplicates**: Check the main repository to avoid creating duplicate lists
3. **30-day maturation period**: Wait at least 30 days after creating your list before submission
4. **Final review**: Re-read the list guidelines in `pull_request_template.md` before submitting

Sources: [create-list.md:3-7]()

## Prerequisites and Requirements

Before creating a list, you must satisfy the requirements defined in `create-list.md` and `awesome.md`:

#### Mandatory Prerequisites

| Requirement | Source | Details |
|-------------|--------|---------|
| **Duplicate Check** | `create-list.md:4` | Search existing lists to avoid duplication |
| **Personal Recommendation** | `awesome.md:9` | Only include items you can personally recommend |
| **Manifesto Compliance** | `create-list.md:3` | List must comply with `awesome.md` standards |
| **Guidelines Compliance** | `create-list.md:3` | Must follow `pull_request_template.md` requirements |

#### Expert Curation Requirement

```mermaid
graph TD
    A["Personal Expertise Requirement"] --> B["awesome.md: Only awesome is awesome"]
    B --> C["Research if stuff is actually awesome"]
    C --> D["Personal or contributor recommendation"]
    D --> E["Rather leave stuff out than include too much"]
    
    F["Quality Standards"] --> G["awesome.md: Comment on why something is awesome"]
    G --> H["Inform readers why it's on the list"]
    H --> I["Explain how they will benefit"]
```

The `awesome.md` manifesto emphasizes that you must have sufficient expertise to personally vouch for the resources you include, as the principle states you should "only put stuff on the list that you or another contributor can personally recommend."

Sources: [create-list.md:3-4](), [awesome.md:8-9](), [awesome.md:55-57]()

## Setting Up Your Repository

Your repository structure and configuration must follow specific guidelines to be accepted into the Awesome list.

### Repository Naming

The repository name must follow the format `awesome-name-of-list` in lowercase slug format.

Examples:
- ✅ `awesome-swift`
- ✅ `awesome-web-typography`
- ❌ `awesome-Swift`
- ❌ `AwesomeWebTypography`

Sources: [pull_request_template.md:53-57]()

### Branch Configuration

Ensure your default branch is named `main`, not `master`.

Sources: [pull_request_template.md:45]()

### GitHub Topics

Add `awesome-list` and `awesome` as GitHub topics to your repository. You are encouraged to add more relevant topics as well.

Sources: [pull_request_template.md:64]()

## Structuring Your List

A properly structured Awesome list follows specific formatting and organization guidelines. Below is the expected structure of an Awesome list repository:

```mermaid
graph TD
    A[Repository Root] --> B[README.md]
    A --> C[LICENSE]
    A --> D[contributing.md]
    
    B --> E[Title and Badge]
    B --> F[Description]
    B --> G[Contents Section]
    G --> G1[Category 1]
    G --> G2[Category 2]
    G --> G3[Category 3]
    B --> H[Content Lists]
    H --> H1[Category 1 Items]
    H --> H2[Category 2 Items]
    H --> H3[Category 3 Items]
    B --> I[Optional Footnotes Section]
```

Sources: [pull_request_template.md:46-50](), [pull_request_template.md:58-62](), [pull_request_template.md:73-83]()

### README.md Requirements

Your README.md must include:

1. **Title**: In title case format (e.g., `# Awesome Swift`)
2. **Awesome Badge**: Placed on the right side of the readme heading
3. **Description**: A succinct description of the project/theme at the top
4. **Table of Contents**: Named "Contents" as the first section
5. **Organized Content**: Properly categorized list items with descriptions

Sources: [pull_request_template.md:58-62](), [pull_request_template.md:73-83]()

### Title and Description

The title should be in title case format, and the description should be clear and concise.

Examples of good descriptions:
- ✅ `Mobile operating system for Apple phones and tablets.`
- ✅ `Prototyping interactive UI designs.`

Examples of bad descriptions:
- ❌ `Resources and tools for iOS development.`
- ❌ `Awesome Framer packages and tools.`

Sources: [pull_request_template.md:46-50](), [pull_request_template.md:58-62]()

### Contents Section

The Contents section should:
- Be the first section in the list
- Be named "Contents" (not "Table of Contents")
- Have at most one level of nested lists, preferably none
- Not include "Contributing" or "Footnotes" sections

Sources: [pull_request_template.md:78-83]()

### List Items Formatting

Each list item should follow consistent formatting:

- The link and description are separated by a dash
- The description starts with an uppercase character and ends with a period
- Use consistent and correct naming (e.g., `Node.js`, not `NodeJS`)

Example:
```
- [AVA](https://github.com/avajs/ava) - JavaScript test runner.
```

Sources: [pull_request_template.md:95-98]()

## Required Supporting Files

### License Requirements

The `awesome.md` file provides specific licensing guidance for Awesome lists:

#### Recommended License

```markdown
Creative Commons licenses are perfect for this purpose. We would recommend CC0.
```

#### License Restrictions

The `awesome.md` manifesto explicitly states:

> Code licenses like MIT, BSD, GPL, and so forth are not recommended.

#### License Selection Rationale

```mermaid
graph TD
    A["awesome.md license guidance"] --> B["CC0 recommended"]
    A --> C["Creative Commons acceptable"]
    A --> D["Code licenses not recommended"]
    
    B --> E["choosealicense.com/no-license/ concerns"]
    E --> F["Without license: people cannot reproduce, distribute, or create derivative works"]
    
    D --> G["MIT, BSD, GPL inappropriate"]
    G --> H["Code licenses not suitable for content curation"]
```

The license choice addresses the problem described in `awesome.md`: "if you haven't selected a license, it basically means the people are not allowed to reproduce, distribute or create derivative works."

Sources: [awesome.md:67-71]()

### Contribution Guidelines

The `awesome.md` manifesto requires inclusion of contribution guidelines:

> People who are contributing to your list should have a clear understanding of how they should do so.

#### Implementation Options

The `awesome.md` file provides a practical solution:

> If you don't feel like writing one from scratch, feel free to take our `contributing.md` and modify it to your own needs.

#### Contributing File Integration

```mermaid
graph LR
    A["awesome.md requirement"] --> B["Include contribution guidelines"]
    B --> C["Option 1: Custom guidelines"]
    B --> D["Option 2: Adapt existing contributing.md"]
    
    D --> E["Modify sindresorhus/awesome contributing.md"]
    E --> F["Customize for your list's needs"]
    
    C --> G["Write from scratch"]
    G --> H["Ensure clarity for contributors"]
```

This ensures contributors have clear understanding of your list's specific requirements and submission process.

Sources: [awesome.md:73-77]()

## Visual Elements

### Project Logo/Illustration

Include a project logo or illustration whenever possible:
- Center it, make it fullwidth, or place it at the top-right of the README
- The image should link to the project website or relevant website
- Use a high-DPI image, set to maximum half the width of the original image

Sources: [pull_request_template.md:68-72]()

### Awesome Badge

The `awesome.md` file specifies three badge variants for Awesome lists:

```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)
```

#### Badge Usage Rules

- **Placement**: Add to the top of your list, right next to the title
- **Modification**: Badges must not be modified in any way
- **Usage scope**: Allowed on lists not included in the main repository and private lists
- **Selection**: Choose either the regular badge or one of the flat variants

#### Badge Integration Diagram

```mermaid
graph LR
    A["awesome.md badge specifications"] --> B["Three badge variants"]
    B --> C["badge.svg - Regular"]
    B --> D["badge-flat.svg - Flat style"]
    B --> E["badge-flat2.svg - Alternative flat"]
    
    F["Badge placement rules"] --> G["Top of README"]
    G --> H["Next to title"]
    H --> I["Links to awesome.re"]
```

Sources: [awesome.md:11-29]()

## Content Quality Requirements

### Selection Criteria

Only include genuinely awesome resources in your list:

1. **Personal recommendation**: Only include items you can personally recommend
2. **Maintained**: Avoid unmaintained, archived, or deprecated items
3. **Documented**: Items should have adequate documentation
4. **Curated**: Focus on the best, not everything

Sources: [awesome.md:3-9](), [pull_request_template.md:66-67]()

### Content Format

For each item in your list:

1. **Descriptive**: Include a description unless the title is descriptive enough (rarely the case)
2. **Informative**: Explain why an item is awesome and how readers will benefit
3. **Grammatically correct**: Ensure proper spelling, grammar, and Markdown formatting

Sources: [pull_request_template.md:73](), [awesome.md:55-65]()

## The 30-Day Maturation Period

The `create-list.md` file mandates a waiting period before submission:

> **Wait at least 30 days after creating a list before submitting it, to give it a chance to mature.**

#### Maturation Timeline

```mermaid
timeline
    title List Maturation Process
    
    section Day 0
        Repository Creation : Create repository
                           : Initial commit
                           : Basic structure setup
    
    section Days 1-15
        Content Development : Add curated resources
                          : Follow awesome.md guidelines
                          : Implement feedback
    
    section Days 16-29
        Quality Refinement : Review all entries
                        : Ensure personal recommendations
                        : Run awesome-lint validation
    
    section Day 30+
        Submission Ready : Re-read pull_request_template.md
                        : Submit pull request
                        : Begin review process
```

#### Maturation Benefits

The 30-day period serves multiple purposes defined by the process:

1. **Content Quality**: Allows time to curate truly awesome resources following the "only awesome is awesome" principle
2. **Community Feedback**: Provides opportunity for initial community engagement
3. **Standards Compliance**: Ensures thorough review of `awesome.md` and `pull_request_template.md` requirements
4. **Commitment Validation**: Demonstrates long-term commitment to maintaining the list

Sources: [create-list.md:6]()

## Quality Validation Process

The `create-list.md` file emphasizes compliance validation throughout the creation process:

#### File-Based Validation Requirements

```mermaid
graph TD
    A["create-list.md validation requirements"] --> B["Read awesome.md manifesto"]
    A --> C["Read pull_request_template.md guidelines"]
    A --> D["Ensure list complies"]
    
    B --> E["Only awesome is awesome principle"]
    B --> F["Badge requirements"]
    B --> G["Content quality standards"]
    
    C --> H["Formatting requirements"]
    C --> I["Submission guidelines"]
    C --> J["Repository structure"]
    
    K["Before submission"] --> L["Re-read pull_request_template.md"]
    L --> M["Verify compliance"]
```

#### Compliance Checklist

Based on `create-list.md` and `awesome.md` requirements:

| Validation Area | Source File | Requirement |
|----------------|-------------|-------------|
| **Manifesto Compliance** | `awesome.md` | Only include personally recommended awesome resources |
| **Content Quality** | `awesome.md` | Comment on why something is awesome |
| **Badge Integration** | `awesome.md` | Include appropriate Awesome badge |
| **License** | `awesome.md` | Use CC0 or Creative Commons license |
| **Grammar** | `awesome.md` | Ensure grammatically correct, typo-free content |
| **List Scope** | `awesome.md` | Make clear what the list is about |
| **Guidelines Review** | `create-list.md` | Re-read `pull_request_template.md` before submission |

Sources: [create-list.md:3-7](), [awesome.md:3-86]()

## Submission Process

When you're ready to submit your list, create a pull request to the main Awesome repository following these guidelines:

1. The pull request should be 100% ready, not a draft/WIP
2. Title format: `Add Name of List` (without the word "Awesome")
3. Review at least 2 other open pull requests
4. Be responsive to feedback and requests for changes

Sources: [pull_request_template.md:15-28](), [create-list.md:7-8]()

## Maintenance Best Practices

After your list is accepted, ongoing maintenance is essential:

1. **Regular updates**: Keep the list current by adding new awesome resources
2. **Content quality**: Periodically review existing entries for continued relevance
3. **Community engagement**: Encourage and review contributions from others
4. **Fix broken links**: Regularly check and fix broken links
5. **Stay on-topic**: Maintain the focused scope of your list

## Common Mistakes to Avoid

| Mistake | Correct Approach |
|---------|------------------|
| Including "Awesome" in PR title | Use format "Add Name of List" |
| Self-describing list in README entry | Describe the topic, not the list itself |
| Hard-wrapping text | Use soft wrapping |
| Including CI badges | Omit CI badges (even if using CI) |
| Using code licenses | Use Creative Commons licenses |
| Including everything related to the topic | Curate only the best resources |
| Insufficient descriptions | Include meaningful descriptions for each item |

Sources: [pull_request_template.md:20-34](), [pull_request_template.md:83-101]()

## Conclusion

Creating an Awesome list is a significant contribution to the developer community. By following these guidelines, your list will maintain the high quality standards that make the Awesome ecosystem valuable.

Remember that an Awesome list is a labor of love and commitment to quality. Take your time to create something truly awesome!

---

# Page: Pull Request Guidelines and Checklist

# Pull Request Guidelines and Checklist

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pull_request_template.md](pull_request_template.md)

</details>



## Purpose and Scope

This page documents the comprehensive requirements defined in `pull_request_template.md` for submitting pull requests to the Awesome lists index. The template enforces a 70+ point checklist that contributors must complete before their PR can be merged. This checklist is divided into two main categories: requirements for the pull request submission itself, and requirements for the Awesome list being added.

For general contribution workflows, see [Quick Contribution Guide](#2.1). For instructions on creating a new list from scratch, see [Creating a New Awesome List](#2.2). For the underlying quality philosophy, see [The Awesome Manifesto](#3.1).

**Sources:** [pull_request_template.md:1-104]()

---

## Pull Request Template Structure

The `pull_request_template.md` file auto-populates the pull request description form when contributors open a new PR. It contains two primary requirement sections followed by a verification mechanism.

### Template Components

| Component | Lines | Purpose |
|-----------|-------|---------|
| URL placeholder | 5 | Where contributor inserts the list URL |
| Explanation placeholder | 7 | Justification for inclusion |
| Submission confirmation | 9 | Legal/guideline acknowledgment |
| PR-level requirements | 15-39 | Rules for the submission itself |
| List-level requirements | 41-101 | Standards the Awesome list must meet |
| Re-read reminder | 103 | Emphasis on thoroughness |

**Sources:** [pull_request_template.md:1-104]()

---

## Mandatory Peer Review System

### Review Requirement

Contributors must review at least 2 other open pull requests before their own PR will be considered. This requirement appears as the third checkbox in the template.

```
- [ ] **You have to review at least 2 other [open pull requests].**
```

### Review Quality Standards

The template explicitly defines what constitutes an acceptable review:

| Acceptable | Not Acceptable |
|------------|----------------|
| Pointing out mistakes | Simply commenting "looks good" |
| Suggesting improvements | Just marking PR as approved |
| Identifying guideline violations | Only pointing out lint violations |
| Thorough examination | Superficial comments |

Contributors must **comment in their PR which other PRs they reviewed**, and reviewers can look at previous PR reviews for inspiration on review quality.

### Peer Review Flow

```mermaid
graph TD
    Contributor["Contributor prepares list"]
    FindPRs["Search open PRs:<br/>github.com/sindresorhus/awesome/pulls"]
    PrioritizeUnreviewed["Prioritize unreviewed PRs"]
    ConductReview["Conduct thorough review<br/>- Check all guidelines<br/>- Point out mistakes<br/>- Suggest improvements"]
    DocumentReview["Comment in own PR:<br/>'Reviewed PR #1234 and #5678'"]
    SubmitOwnPR["Submit own PR"]
    
    Contributor --> FindPRs
    FindPRs --> PrioritizeUnreviewed
    PrioritizeUnreviewed --> ConductReview
    ConductReview --> DocumentReview
    DocumentReview --> SubmitOwnPR
    
    ConductReview -->|"Review quality check"| LowEffort["Superficial review"]
    ConductReview -->|"Review quality check"| HighEffort["Thorough review"]
    
    LowEffort -->|"Does not count"| ConductReview
    HighEffort -->|"Counts as 1 review"| DocumentReview
```

**Sources:** [pull_request_template.md:17-18]()

---

## Pull Request Submission Requirements

### No Draft/WIP Pull Requests

PRs must be 100% complete before opening. Contributors should use issue #2242 for "incubation visibility" while working on their list.

```
- [ ] Don't open a Draft / WIP pull request while you work on the guidelines.
      Instead use #2242 for incubation visibility.
```

**Sources:** [pull_request_template.md:15]()

### PR Title Format

The PR title must follow the exact format: `Add Name of List`. It must not contain the word "Awesome".

#### Valid PR Titles

| Format | Example |
|--------|---------|
| `Add [Name]` | `Add Swift` |
| `Add [Multi-word Name]` | `Add Software Architecture` |

#### Invalid PR Titles

| Format | Example | Reason |
|--------|---------|--------|
| Generic update | `Update readme.md` | Not descriptive |
| Contains "Awesome" | `Add Awesome Swift` | Redundant wording |
| Wrong case | `add Swift` | Not capitalized |
| Wrong case | `Add swift` | List name not capitalized |
| Wrong tense | `Adding Swift` | Present continuous |
| Wrong tense | `Added Swift` | Past tense |

**Sources:** [pull_request_template.md:20-28]()

### Entry Description Requirements

The entry in `readme.md` must follow strict formatting rules:

```mermaid
graph LR
    Entry["List entry in readme.md"]
    
    Entry --> Format["Format: - [Name](URL) - Description."]
    
    Format --> NameRule["Name: Title case"]
    Format --> URLRule["URL: Ends with #readme"]
    Format --> DescRule["Description rules"]
    
    DescRule --> DescStart["Starts uppercase"]
    DescRule --> DescEnd["Ends with period"]
    DescRule --> DescContent["Describes project/theme<br/>NOT the list itself"]
    DescRule --> DescNoName["Does not contain list name"]
```

#### Correct Examples

```markdown
- [iOS](https://github.com/user/awesome-ios#readme) - Mobile operating system for Apple phones and tablets.
- [Framer](https://github.com/user/awesome-framer#readme) - Prototyping interactive UI designs.
```

#### Incorrect Examples

| Example | Problem |
|---------|---------|
| `- [iOS](…) - Resources and tools for iOS development.` | Describes the list, not the topic |
| `- [Framer](…)` | Missing description |
| `- [Framer](…) - prototyping interactive UI designs` | Lowercase start, no period |

**Sources:** [pull_request_template.md:29-37]()

### Entry Placement

Entries must be added at the **bottom of the appropriate category** in `readme.md`. This placement rule helps prevent merge conflicts when multiple PRs are merged.

**Sources:** [pull_request_template.md:35]()

### Content Restrictions

```
- [ ] No blockchain-related lists.
```

This explicit restriction appears in the template without further explanation.

**Sources:** [pull_request_template.md:38]()

---

## Awesome List Quality Requirements

### 30-Day Maturation Period

```
- [ ] **Has been around for at least 30 days.**
      That means 30 days from either the first real commit or when it was
      open-sourced. Whatever is most recent.
```

This requirement prevents premature submissions and ensures lists have demonstrated sustained effort.

**Sources:** [pull_request_template.md:43]()

### Automated Linting

Contributors must run `awesome-lint` on their list before submission:

```bash
awesome-lint
```

If there are false-positives or issues that cannot be fixed, contributors should report them to the awesome-lint repository.

**Sources:** [pull_request_template.md:44]()

### Repository Naming Conventions

The repository and heading must follow specific formats:

| Element | Format | Valid Example | Invalid Example |
|---------|--------|---------------|-----------------|
| Repo name | `awesome-name-of-list` (lowercase slug) | `awesome-swift` | `awesome-Swift` |
| Repo name | `awesome-name-of-list` (lowercase slug) | `awesome-web-typography` | `AwesomeWebTypography` |
| Heading | `# Awesome Name of List` (title case) | `# Awesome Swift` | `# awesome-swift` |
| Heading | `# Awesome Name of List` (title case) | `# Awesome Web Typography` | `# AwesomeSwift` |

**Sources:** [pull_request_template.md:53-62]()

### Default Branch Naming

```
- [ ] The default branch should be named `main`, not `master`.
```

This requirement aligns with GitHub's move away from slavery-related terminology.

**Sources:** [pull_request_template.md:45]()

### README Structure Requirements

```mermaid
graph TD
    README["README.md requirements"]
    
    README --> TopSection["Top section"]
    README --> ContentSection["Content section"]
    README --> BottomSection["Bottom section"]
    
    TopSection --> Logo["Project logo/illustration<br/>(optional but encouraged)"]
    TopSection --> Badge["Awesome badge<br/>(mandatory)"]
    TopSection --> Description["Succinct description<br/>(mandatory)"]
    
    ContentSection --> TOC["Table of Contents<br/>Named 'Contents'"]
    ContentSection --> Items["List items with descriptions"]
    
    BottomSection --> Contributing["Contributing section<br/>(optional link)"]
    BottomSection --> Footnotes["Footnotes section<br/>(optional)"]
    
    TOC --> TOCRules["- First section in list<br/>- One level nesting max<br/>- No Contributing/Footnotes in TOC"]
```

**Sources:** [pull_request_template.md:46-94]()

#### Succinct Description

The description at the top must describe the project/theme, not the list itself:

| Valid | Invalid |
|-------|---------|
| `Mobile operating system for Apple phones and tablets.` | `Resources and tools for iOS development.` |
| `Prototyping interactive UI designs.` | `Awesome Framer packages and tools.` |

**Sources:** [pull_request_template.md:46-50]()

#### Project Logo Requirements

When including a logo or illustration:

- Should be **high-DPI** (maximum half the width of original)
- Should be centered, fullwidth, or top-right
- Should link to the project website
- Must not duplicate "Awesome X" branding if header already says "Awesome X"

**Sources:** [pull_request_template.md:68-72]()

#### Table of Contents Rules

The TOC section has specific requirements:

| Requirement | Rule |
|-------------|------|
| Name | Must be "Contents", not "Table of Contents" |
| Position | First section in the list |
| Nesting | Only one level of nested lists, preferably none |
| Exclusions | Must not feature "Contributing" or "Footnotes" sections |

**Sources:** [pull_request_template.md:78-82]()

#### Awesome Badge Placement

The Awesome badge must be included and placed correctly:

- **Standard placement:** Right side of readme heading
- **Alternative placement:** Centered if list has centered graphics header
- **Link target:** Must link back to the main Awesome list (this repository)

For badge specifications, see [Badge Usage Guidelines](#4.1).

**Sources:** [pull_request_template.md:74-77]()

### Licensing Requirements

#### Accepted Licenses

```mermaid
graph TD
    License["Licensing requirement"]
    
    License --> Recommended["Strongly recommended:<br/>CC0 1.0"]
    License --> Acceptable["Also acceptable:<br/>Any Creative Commons license"]
    License --> Rejected["NOT acceptable"]
    
    Rejected --> CodeLicenses["Code licenses:<br/>MIT, BSD, Apache, GPL"]
    Rejected --> Other["WTFPL, Unlicense"]
```

#### License File Requirements

- File must be named `license` or `LICENSE`
- Must be placed in repository root
- Must contain full license text
- **Must NOT** add license name/text to readme.md (GitHub displays this automatically)

#### Quick License Setup

The template provides a URL shortcut for adding CC0:

```
https://github.com/<user>/<repo>/community/license/new?branch=main&template=cc0-1.0
```

Replace `<user>` and `<repo>` with actual values.

**Sources:** [pull_request_template.md:83-88]()

### Contribution Guidelines File

```
- [ ] Has contribution guidelines
      - The file should be named `contributing.md`.
      - It can optionally be linked from the readme in a dedicated section
        titled `Contributing`, positioned at the top or bottom.
      - The section should not appear in the Table of Contents.
```

**Sources:** [pull_request_template.md:90-93]()

### Footnotes Section

All non-essential content (copyright notices, source links, expansive content pointers) should be grouped in a `Footnotes` section:

- Located at bottom of readme
- Must not be present in Table of Contents

**Sources:** [pull_request_template.md:94]()

### Content Quality Standards

#### Curation Requirements

```
- [ ] Only has awesome items. Awesome lists are curations of the best,
      not everything.
- [ ] Does not contain items that are unmaintained, has archived repo,
      deprecated, or missing docs.
```

Unmaintained items can be included only in a separate Markdown file.

**Sources:** [pull_request_template.md:66-67]()

#### Formatting Consistency

| Requirement | Example |
|-------------|---------|
| Link/description separator | Dash with spaces: `- [AVA](…) - JavaScript test runner.` |
| Description capitalization | Starts with uppercase |
| Description punctuation | Ends with period |
| Naming consistency | Correct: `Node.js`, Incorrect: `NodeJS` or `node.js` |

**Sources:** [pull_request_template.md:95-98]()

#### Prohibited Content

The template explicitly prohibits:

| Item | Reason |
|------|--------|
| Hard-wrapping | Reduces readability |
| CI badges (e.g., GitHub Actions) | No value in readme |
| "Inspired by awesome-foo" links | Awesome badge is sufficient |

**Sources:** [pull_request_template.md:99-101]()

### Repository Configuration

```
- [ ] Non-generated Markdown file in a GitHub repo.
- [ ] The repo should have `awesome-list` & `awesome` as GitHub topics.
- [ ] Not a duplicate. Please search for existing submissions.
```

Contributors are encouraged to add additional relevant topics beyond the two required ones.

**Sources:** [pull_request_template.md:63-65]()

---

## The "Unicorn" Verification Mechanism

### Purpose

The template includes a unique verification mechanism to ensure contributors have thoroughly read all guidelines:

```
To verify that you've read all the guidelines, please comment on your pull
request with just the word `unicorn`.
```

This requirement appears in the middle of the licensing section, deliberately placed to catch those who only skim the checklist.

### Implementation

The word "unicorn" must be posted as a comment on the PR. Simply checking the box is insufficient—the comment serves as proof of thorough reading.

**Sources:** [pull_request_template.md:89]()

---

## Pull Request Review Process Flow

```mermaid
sequenceDiagram
    participant Contributor
    participant Template as "pull_request_template.md"
    participant Issue2242 as "Issue #2242<br/>(Incubation)"
    participant PeerReview as "Peer Review Process"
    participant AwesomeLint as "awesome-lint"
    participant RepoLinter as "repo_linter.sh"
    participant Maintainer
    
    Contributor->>Issue2242: "1. Announce list (optional)"
    Note over Contributor: Wait 30 days from first commit
    
    Contributor->>AwesomeLint: "2. Run awesome-lint locally"
    AwesomeLint-->>Contributor: "Validation results"
    
    Contributor->>PeerReview: "3. Review 2 other open PRs"
    Note over PeerReview: Must be thorough reviews<br/>pointing out specific issues
    
    Contributor->>Template: "4. Open PR (100% complete)"
    Template-->>Contributor: "Auto-populated checklist"
    
    Contributor->>Contributor: "5. Fill URL and explanation"
    Contributor->>Contributor: "6. Check all 70+ boxes"
    Contributor->>Contributor: "7. Comment 'unicorn'"
    Contributor->>Contributor: "8. List reviewed PRs"
    
    Template->>RepoLinter: "9. GitHub Actions triggered"
    RepoLinter->>AwesomeLint: "Clone and lint repo"
    RepoLinter-->>Maintainer: "Automated results"
    
    Maintainer->>Template: "10. Review checklist"
    
    alt Missing unicorn comment
        Maintainer->>Contributor: "Reject: Did not read guidelines"
    else Incomplete checklist
        Maintainer->>Contributor: "Request changes"
    else Guidelines violated
        Maintainer->>Contributor: "Request changes"
    else All requirements met
        Maintainer->>Contributor: "Approve and merge"
    end
```

**Sources:** [pull_request_template.md:1-104]()

---

## Validation Layers

The pull request system employs three validation layers:

```mermaid
graph TB
    subgraph "Layer 1: Pre-Submission"
        Read["Read all guidelines"]
        Wait["Wait 30 days"]
        Lint["Run awesome-lint"]
        PeerRev["Review 2 PRs"]
    end
    
    subgraph "Layer 2: Automated Validation"
        GHActions["GitHub Actions<br/>.github/workflows/main.yml"]
        RepoLinter["repo_linter.sh"]
        AwesomeLintAuto["awesome-lint<br/>(automated run)"]
    end
    
    subgraph "Layer 3: Manual Review"
        Checklist["70+ point checklist"]
        Unicorn["Unicorn comment present?"]
        PeerProof["Peer review documented?"]
        QualityJudgment["Subjective quality assessment"]
    end
    
    Read --> Wait
    Wait --> Lint
    Lint --> PeerRev
    
    PeerRev --> SubmitPR["Submit PR"]
    
    SubmitPR --> GHActions
    GHActions --> RepoLinter
    RepoLinter --> AwesomeLintAuto
    
    AwesomeLintAuto --> Checklist
    Checklist --> Unicorn
    Unicorn --> PeerProof
    PeerProof --> QualityJudgment
    
    QualityJudgment --> Decision{"Approve?"}
    Decision -->|"Yes"| Merge["Merge to main"]
    Decision -->|"No"| Reject["Request changes<br/>or close"]
```

**Sources:** [pull_request_template.md:1-104]()

---

## Common Rejection Reasons

### Immediate Closure Triggers

The template explicitly states conditions that will cause immediate PR closure:

| Trigger | Template Text |
|---------|---------------|
| Insufficient effort | "If you have not put in considerable effort into your list, your pull request will be immediately closed." |
| Wasting time | "Don't waste my time. Do a good job, adhere to all the guidelines, and be responsive." |

**Sources:** [pull_request_template.md:16,51-52]()

### Common Mistakes

Based on the template's emphasis and examples, common mistakes include:

| Category | Common Mistakes |
|----------|-----------------|
| PR Title | Including "Awesome", wrong capitalization, wrong tense |
| Description | Describing the list instead of the topic, missing period, lowercase start |
| Checklist | Skipping items, superficial peer reviews |
| Verification | Missing "unicorn" comment |
| Timing | Submitting before 30-day maturation |
| README Structure | Missing Table of Contents, wrong TOC name, no Awesome badge |
| Licensing | Using code license instead of Creative Commons |
| Naming | Wrong repo name format, wrong heading format |

**Sources:** [pull_request_template.md:20-101]()

---

## Checklist Categories Summary

The 70+ requirements can be grouped into functional categories:

| Category | Requirements | Purpose |
|----------|-------------|---------|
| **Process** | No WIP PRs, peer review, responsiveness | Ensure contributor engagement |
| **PR Format** | Title format, entry description, placement | Maintain consistency in main index |
| **List Maturity** | 30-day requirement, effort expectation | Prevent low-quality submissions |
| **Technical** | awesome-lint, GitHub topics, branch name | Enable automation and discoverability |
| **README Structure** | Description, TOC, logo, badge | Ensure usability and brand consistency |
| **Licensing** | CC0 recommendation, file placement | Legal compliance |
| **Content Quality** | Curation not collection, no unmaintained items | Maintain "awesome" standard |
| **Formatting** | Consistent naming, proper punctuation, no hard-wrap | Professional appearance |
| **Restrictions** | No blockchain, no CI badges, no "inspired by" | Reduce clutter and controversy |
| **Verification** | "Unicorn" comment | Proof of guideline reading |

**Sources:** [pull_request_template.md:1-104]()

---

## Template Emphasis Patterns

The template uses formatting to emphasize critical requirements:

### Bold Text Usage

Bold text appears for:
- The 30-day maturation requirement
- The peer review requirement  
- The effort expectation
- The "don't waste my time" warning

### Repeated Instructions

The template emphasizes thoroughness by:
- Opening with "Please read it multiple times"
- Closing with "**Go to the top and read it again.**"
- Warning "most people miss a lot"

These patterns reveal the maintainer's experience with contributors who submit incomplete or low-effort PRs.

**Sources:** [pull_request_template.md:11,16,43,51,103]()

---

## Integration with Automated Systems

The checklist requirements align with automated validation performed by:

1. **GitHub Actions workflow** ([.github/workflows/main.yml]()) - Triggers on PRs modifying `readme.md`
2. **repo_linter.sh** - Parses diff, extracts new repo URLs, clones and lints them
3. **awesome-lint** - External npm package that validates list structure

For details on automated validation, see [Automated Quality Validation](#3.3).

**Sources:** [pull_request_template.md:44]()

---

## Relationship to Other Guidelines

The pull request template references and enforces standards from:

- **awesome.md** - Core philosophy and badge requirements (see [The Awesome Manifesto](#3.1))
- **create-list.md** - Detailed list creation instructions (see [Creating a New Awesome List](#2.2))
- **contributing.md** - General contribution workflows (see [Quick Contribution Guide](#2.1))

The template serves as the enforcement mechanism for all these guidelines, consolidating them into a single checklist that must be completed before merge.

**Sources:** [pull_request_template.md:19]()

---

# Page: Quality Standards and Governance

# Quality Standards and Governance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/repo_linter.sh](.github/workflows/repo_linter.sh)
- [awesome.md](awesome.md)
- [code-of-conduct.md](code-of-conduct.md)
- [pull_request_template.md](pull_request_template.md)

</details>



## Purpose and Scope

This document provides an overview of the multi-layered quality assurance system that maintains high standards across the 1000+ lists in the Awesome ecosystem. The governance framework combines three complementary mechanisms: content standards defined in the Awesome Manifesto, community behavioral guidelines through the Code of Conduct, and automated technical validation via CI/CD workflows.

The quality system operates at multiple levels to ensure that only truly "awesome" content—curated rather than collected—is accepted into the main index. This page describes the overall architecture and interaction of these quality mechanisms. For detailed information about specific components, see:
- [The Awesome Manifesto](#3.1) - Content curation principles and structural requirements
- [Community Code of Conduct](#3.2) - Behavioral standards and enforcement
- [Automated Quality Validation](#3.3) - CI/CD workflow and linting infrastructure

## Quality Assurance Architecture

The Awesome project employs a defense-in-depth approach with three distinct quality control layers that operate sequentially and interdependently. This architecture ensures that quality issues are caught at multiple stages, reducing maintainer burden while maintaining high standards.

```mermaid
graph TB
    subgraph "Layer 1: Pre-Submission Education"
        awesome_md["awesome.md<br/>Manifesto & Standards"]
        create_list["create-list.md<br/>Creation Guide"]
        contributing_md["contributing.md<br/>Contribution Guide"]
    end
    
    subgraph "Layer 2: Submission Requirements"
        pr_template["pull_request_template.md<br/>70+ Item Checklist"]
        maturation["30-Day Maturation Gate"]
        peer_review["Mandatory Peer Review<br/>(2 PRs minimum)"]
        unicorn_comment["Unicorn Comment<br/>Verification Token"]
    end
    
    subgraph "Layer 3: Automated Technical Validation"
        gh_actions["main.yml<br/>GitHub Actions Trigger"]
        repo_linter["repo_linter.sh<br/>Git Diff Parser"]
        awesome_lint["awesome-lint<br/>External Validator"]
    end
    
    subgraph "Layer 4: Manual Review"
        maintainer_review["Maintainer Review"]
        checklist_verification["Checklist Verification"]
        standards_compliance["Standards Compliance Check"]
    end
    
    subgraph "Behavioral Governance"
        code_of_conduct["code-of-conduct.md<br/>Contributor Covenant"]
        enforcement["Enforcement Mechanism<br/>sindresorhus@gmail.com"]
    end
    
    contributor["Contributor"] --> awesome_md
    contributor --> create_list
    contributor --> contributing_md
    
    awesome_md --> pr_template
    create_list --> pr_template
    
    pr_template --> maturation
    pr_template --> peer_review
    pr_template --> unicorn_comment
    
    unicorn_comment --> gh_actions
    gh_actions --> repo_linter
    repo_linter --> awesome_lint
    
    awesome_lint --> maintainer_review
    maintainer_review --> checklist_verification
    maintainer_review --> standards_compliance
    
    standards_compliance --> merge_decision["Merge Decision"]
    
    code_of_conduct -.-> contributor
    code_of_conduct -.-> maintainer_review
    
    merge_decision -->|"Approved"| readme_md["readme.md<br/>Main Index"]
    merge_decision -->|"Rejected"| iteration["Request Changes"]
    iteration -.-> contributor
```

**Quality Gate Distribution by Importance Score:**

| Layer | Key Component | Importance | Purpose |
|-------|--------------|-----------|---------|
| Pre-Submission | `awesome.md` | 22.61 | Define content standards |
| Submission | `pull_request_template.md` | 50.39 | Enforce 70+ requirements |
| Automated | `repo_linter.sh` | 4.78 | Technical validation |
| Manual | Maintainer review | N/A | Subjective quality assessment |
| Behavioral | `code-of-conduct.md` | 5.36 | Community governance |

Sources: [pull_request_template.md:1-104](), [awesome.md:1-86](), [code-of-conduct.md:1-75](), [.github/workflows/repo_linter.sh:1-23](), [.github/workflows/main.yml:1-15]()

## Quality Control Mechanisms

### The Pull Request Template: Central Quality Enforcement

The `pull_request_template.md` file serves as the primary quality enforcement mechanism with an importance score of 50.39—more than double any individual guideline document. It contains over 70 specific requirements organized into two major categories: pull request requirements and awesome list requirements.

```mermaid
graph LR
    subgraph "PR Template Structure"
        header["PR Header<br/>URL & Description Placeholders"]
        requirements_section["Requirements Section<br/>Lines 13-40"]
        list_requirements["List Requirements<br/>Lines 41-102"]
        verification["Verification Command<br/>Line 103"]
    end
    
    subgraph "Key Quality Gates"
        no_draft["No Draft PRs<br/>Line 15"]
        peer_review_req["Review 2 Other PRs<br/>Line 17-18"]
        title_format["Title Format Check<br/>Lines 20-28"]
        description_format["Description Format<br/>Lines 29-34"]
        maturity_gate["30-Day Maturity<br/>Line 43"]
        awesome_lint_req["awesome-lint Validation<br/>Line 44"]
        unicorn_token["Unicorn Comment<br/>Line 89"]
    end
    
    subgraph "Enforced Standards"
        awesome_md_ref["References awesome.md<br/>Line 19"]
        license_requirement["CC0 License Preferred<br/>Lines 83-89"]
        badge_requirement["Awesome Badge Required<br/>Lines 74-77"]
        toc_requirement["Table of Contents<br/>Lines 78-82"]
    end
    
    header --> requirements_section
    requirements_section --> list_requirements
    list_requirements --> verification
    
    requirements_section --> no_draft
    requirements_section --> peer_review_req
    requirements_section --> title_format
    requirements_section --> description_format
    
    list_requirements --> maturity_gate
    list_requirements --> awesome_lint_req
    list_requirements --> unicorn_token
    
    list_requirements --> awesome_md_ref
    list_requirements --> license_requirement
    list_requirements --> badge_requirement
    list_requirements --> toc_requirement
```

**Critical Quality Gates in pull_request_template.md:**

| Gate | Line Reference | Purpose | Enforcement |
|------|----------------|---------|-------------|
| No Draft PRs | [15]() | Prevent incomplete submissions | Manual check |
| Peer Review Requirement | [17-18]() | Foster community engagement | Contributor must comment |
| Title Format | [20-28]() | Standardize naming (`Add Name of List`) | Manual verification |
| 30-Day Maturation | [43]() | Ensure project stability | Timestamp check |
| `awesome-lint` Validation | [44]() | Technical compliance | Automated via CI/CD |
| Unicorn Comment | [89]() | Verify guideline reading | Manual check |
| CC0 License | [84]() | Preferred licensing | Manual verification |

Sources: [pull_request_template.md:1-104]()

### The Three-Layer Validation System

The quality assurance system operates through three distinct but interconnected layers, each catching different classes of issues:

```mermaid
sequenceDiagram
    participant Contributor
    participant awesome_md as "awesome.md<br/>(Standards)"
    participant pr_template as "pull_request_template.md<br/>(Checklist)"
    participant main_yml as "main.yml<br/>(CI Trigger)"
    participant repo_linter as "repo_linter.sh<br/>(Parser)"
    participant awesome_lint as "awesome-lint<br/>(Validator)"
    participant Maintainer
    
    Note over Contributor,awesome_md: Layer 1: Educational
    Contributor->>awesome_md: Read manifesto
    awesome_md-->>Contributor: Learn curation principles
    
    Note over Contributor,pr_template: Layer 2: Structural
    Contributor->>pr_template: Open PR with checklist
    pr_template-->>Contributor: 70+ requirements
    Contributor->>Contributor: Wait 30 days
    Contributor->>Contributor: Review 2 other PRs
    Contributor->>pr_template: Comment "unicorn"
    
    Note over main_yml,awesome_lint: Layer 3: Automated Technical
    pr_template->>main_yml: PR modifies readme.md
    main_yml->>repo_linter: Execute linter script
    repo_linter->>repo_linter: Parse git diff (lines 4-11)
    repo_linter->>repo_linter: Extract repo URL (lines 9-11)
    repo_linter->>repo_linter: Clone repository (lines 18-20)
    repo_linter->>awesome_lint: Run npx awesome-lint (line 21)
    awesome_lint-->>Maintainer: Validation results
    
    Note over Maintainer: Layer 4: Manual Subjective
    Maintainer->>pr_template: Verify checklist completion
    Maintainer->>awesome_md: Check standards compliance
    Maintainer->>Maintainer: Assess curation quality
    
    alt All checks pass
        Maintainer->>Contributor: Approve and merge
    else Issues found
        Maintainer->>Contributor: Request changes
    end
```

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/repo_linter.sh:1-23](), [pull_request_template.md:17-18,43,44,89](), [awesome.md:1-86]()

### Automated Validation Pipeline

The CI/CD workflow automatically validates new list submissions by cloning and linting the external repository. This automation significantly reduces maintainer burden by catching technical issues before human review.

**Workflow Trigger Configuration:**

The `main.yml` workflow triggers only on pull requests that modify `readme.md`:

```
Trigger Conditions (main.yml):
- Event: pull_request
- Branch: main (line 3)
- Path filter: readme.md (line 5)
- Runner: ubuntu-latest (line 8)
- Steps: Checkout with full history (line 12) + Execute linter (line 14)
```

**Repository Linter Logic:**

The `repo_linter.sh` script implements a sophisticated parsing strategy:

```mermaid
flowchart TD
    start["repo_linter.sh Execution"]
    
    git_diff["git diff origin/main -- readme.md<br/>(Line 5)"]
    grep_plus["grep ^+<br/>Find lines starting with +<br/>(Line 7)"]
    grep_readme["grep -Eo 'https.*#readme'<br/>Extract URL pattern<br/>(Line 9)"]
    sed_clean["sed 's/#readme//'<br/>Remove #readme suffix<br/>(Line 11)"]
    
    check_empty{"REPO_TO_LINT<br/>empty?<br/>(Line 14)"}
    
    exit_quiet["Echo 'No new link found'<br/>(Line 15)"]
    
    clone_setup["mkdir cloned && cd cloned<br/>(Lines 18-19)"]
    git_clone["git clone $REPO_TO_LINT .<br/>(Line 20)"]
    run_lint["npx awesome-lint<br/>(Line 21)"]
    
    start --> git_diff
    git_diff --> grep_plus
    grep_plus --> grep_readme
    grep_readme --> sed_clean
    sed_clean --> check_empty
    
    check_empty -->|"Yes"| exit_quiet
    check_empty -->|"No"| clone_setup
    clone_setup --> git_clone
    git_clone --> run_lint
```

**Key Implementation Details:**

| Step | Code Reference | Purpose |
|------|----------------|---------|
| Git Diff | [repo_linter.sh:5]() | Compare PR branch to `origin/main` |
| Filter Additions | [repo_linter.sh:7]() | Find only added lines (`grep ^+`) |
| URL Extraction | [repo_linter.sh:9]() | Regex pattern match for repository URLs |
| Suffix Removal | [repo_linter.sh:11]() | Clean `#readme` from URL |
| Empty Check | [repo_linter.sh:14]() | Exit gracefully if no new link |
| Repository Clone | [repo_linter.sh:18-20]() | Fetch external repository |
| Lint Execution | [repo_linter.sh:21]() | Run `awesome-lint` validation |

Sources: [.github/workflows/main.yml:1-15](), [.github/workflows/repo_linter.sh:1-23]()

## Standards and Philosophy

### The Awesome Manifesto

The `awesome.md` file defines the philosophical foundation of what makes content "awesome". It establishes the fundamental principle: **"curation, not collection"** ([awesome.md:3]()).

**Core Principles from awesome.md:**

| Principle | Line Reference | Description |
|-----------|----------------|-------------|
| Only Awesome is Awesome | [7-9]() | Personal recommendation required; leave stuff out rather than include too much |
| Descriptive Explanations | [55-57]() | Inform readers *why* items are on the list and how they benefit |
| Clear Scope | [59-61]() | Succinct description at top; list covers specific scope only |
| Grammar Standards | [63-65]() | Grammatically correct, typo-free, no Markdown errors |
| CC0 License Recommendation | [67-71]() | Creative Commons CC0 preferred over code licenses |
| Contribution Guidelines | [73-77]() | Clear understanding of how to contribute |
| Proper Stylization | [79-81]() | Table of contents, categories, images, consistent formatting |
| Respect Opinions | [83-85]() | Accept other people's perspectives |

**Badge System Standards:**

The manifesto defines two badge types with strict usage rules:

1. **Awesome Badge** ([awesome.md:12-28]()):
   - For awesome lists themselves
   - Placed at top next to title
   - Three variants: regular, flat, flat2
   - Cannot be modified
   - Allowed on private lists

2. **Mentioned Badge** ([awesome.md:31-53]()):
   - For projects featured in awesome lists
   - Requires placeholder customization (list name and URL)
   - Two variants: regular, flat
   - Cannot be modified

Sources: [awesome.md:1-86]()

### Community Behavioral Standards

The `code-of-conduct.md` implements the Contributor Covenant v1.4, establishing behavioral expectations for all participants. This governance layer operates independently from content quality standards, focusing on interpersonal conduct.

**Code of Conduct Structure:**

```mermaid
graph TB
    subgraph "Pledge Section"
        pledge["Our Pledge<br/>Lines 3-10<br/>Harassment-free environment"]
    end
    
    subgraph "Standards Definition"
        positive["Positive Behaviors<br/>Lines 14-21<br/>Welcoming, respectful, empathetic"]
        negative["Unacceptable Behaviors<br/>Lines 23-32<br/>Harassment, trolling, privacy violations"]
    end
    
    subgraph "Responsibilities"
        maintainer_duties["Maintainer Responsibilities<br/>Lines 36-44<br/>Clarify standards, corrective action"]
    end
    
    subgraph "Scope"
        applicability["Scope Definition<br/>Lines 48-53<br/>Project and public spaces"]
    end
    
    subgraph "Enforcement"
        reporting["Reporting Mechanism<br/>Lines 57-58<br/>sindresorhus@gmail.com"]
        investigation["Investigation Process<br/>Lines 59-60<br/>Review and respond"]
        consequences["Consequences<br/>Lines 64-66<br/>Maintainer repercussions possible"]
    end
    
    pledge --> positive
    pledge --> negative
    positive --> maintainer_duties
    negative --> maintainer_duties
    maintainer_duties --> applicability
    applicability --> reporting
    reporting --> investigation
    investigation --> consequences
```

**Key Elements:**

| Component | Line Reference | Purpose |
|-----------|----------------|---------|
| Pledge | [5-10]() | Commitment to inclusive environment |
| Positive Standards | [17-21]() | Expected behaviors (inclusive language, respect, empathy) |
| Negative Standards | [25-32]() | Prohibited behaviors (harassment, trolling, doxxing) |
| Maintainer Powers | [36-44]() | Authority to remove/edit contributions and ban contributors |
| Reporting Email | [58]() | `sindresorhus@gmail.com` for incident reports |
| Confidentiality | [61]() | Reporter privacy maintained |
| Attribution | [70-71]() | Contributor Covenant v1.4 |

Sources: [code-of-conduct.md:1-75]()

## Quality Metrics and Enforcement

### Requirement Density Analysis

The pull request template contains over 70 discrete quality requirements distributed across two main categories. This high requirement density creates significant friction, intentionally filtering for committed contributors:

**Requirement Distribution:**

| Category | Requirements | Complexity |
|----------|-------------|------------|
| Pull Request Meta | ~13 | Low to Medium |
| List Content | ~40 | High |
| List Structure | ~15 | Medium |
| Process | ~5 | High (time-based) |

**Process Barriers:**

1. **30-Day Maturation** ([pull_request_template.md:43]()): Prevents premature submissions
2. **Peer Review Mandate** ([pull_request_template.md:17-18]()): Requires reviewing 2 other PRs with substantial feedback
3. **Unicorn Comment** ([pull_request_template.md:89]()): Forcing function to verify guideline reading
4. **No Blockchain** ([pull_request_template.md:38]()): Explicit category exclusion

### Enforcement Mechanisms

The system employs multiple enforcement layers:

```mermaid
graph TD
    submission["Contributor Submission"]
    
    subgraph "Automated Enforcement"
        ci_trigger["GitHub Actions Triggered"]
        linter_parse["repo_linter.sh parses diff"]
        lint_execution["awesome-lint validates structure"]
        lint_result["Technical validation result"]
    end
    
    subgraph "Manual Enforcement"
        checklist_review["Maintainer reviews 70+ checklist"]
        unicorn_check["Verify unicorn comment present"]
        peer_review_check["Confirm 2 PRs reviewed"]
        maturity_check["Verify 30-day age"]
        subjective_quality["Assess curation quality"]
    end
    
    subgraph "Behavioral Enforcement"
        conduct_violation{"Code of Conduct<br/>Violation?"}
        warning["Warning"]
        temp_ban["Temporary Ban"]
        perm_ban["Permanent Ban"]
    end
    
    submission --> ci_trigger
    ci_trigger --> linter_parse
    linter_parse --> lint_execution
    lint_execution --> lint_result
    
    lint_result --> checklist_review
    checklist_review --> unicorn_check
    checklist_review --> peer_review_check
    checklist_review --> maturity_check
    checklist_review --> subjective_quality
    
    submission -.-> conduct_violation
    checklist_review -.-> conduct_violation
    
    conduct_violation -->|"Minor"| warning
    conduct_violation -->|"Moderate"| temp_ban
    conduct_violation -->|"Severe"| perm_ban
    
    lint_result -->|"Fail"| rejection["Reject PR"]
    unicorn_check -->|"Missing"| rejection
    peer_review_check -->|"Incomplete"| changes_requested["Request Changes"]
    maturity_check -->|"Too Young"| changes_requested
    subjective_quality -->|"Low Quality"| changes_requested
    
    subjective_quality -->|"Passes All Gates"| merge["Merge to readme.md"]
```

Sources: [pull_request_template.md:1-104](), [code-of-conduct.md:36-44,57-62](), [.github/workflows/repo_linter.sh:1-23]()

## Integration with Contribution Pipeline

The quality standards integrate tightly with the contribution workflow documented in [Contributing to Awesome](#2). The standards layer enforces the requirements defined by the contribution guides, creating a cohesive system.

**Standards Enforcement at Each Contribution Stage:**

| Stage | Quality Document | Enforcement Type |
|-------|------------------|------------------|
| Pre-submission learning | `awesome.md` | Educational |
| List creation | `create-list.md` + `awesome.md` | Structural guidance |
| PR submission | `pull_request_template.md` | Checklist enforcement |
| Automated validation | `repo_linter.sh` + `awesome-lint` | Technical verification |
| Maintainer review | All documents | Comprehensive assessment |
| Behavioral compliance | `code-of-conduct.md` | Continuous enforcement |

The comprehensive nature of these standards—combined importance score of ~80 for quality documents—reflects the project's commitment to maintaining high curation standards across a decentralized ecosystem of 1000+ lists.

Sources: [pull_request_template.md:1-104](), [awesome.md:1-86](), [code-of-conduct.md:1-75](), [.github/workflows/repo_linter.sh:1-23](), [.github/workflows/main.yml:1-15]()

---

# Page: The Awesome Manifesto

# The Awesome Manifesto

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)

</details>



## Purpose and Scope

This document defines the core standards and philosophy encoded in [awesome.md:1-86](), which serves as the authoritative specification for what qualifies as an "awesome list." The manifesto establishes both philosophical principles (curation over collection, personal recommendation requirements) and technical requirements (structural formatting, licensing, contribution guidelines) that all awesome lists must follow to maintain quality standards across the ecosystem.

For information about the contribution workflow and how these standards are enforced through peer review, see [Pull Request Guidelines and Checklist](#2.3). For the broader philosophical context, see [The Awesome Philosophy](#1.2). For badge implementation details and visual specifications, see [Badge Usage Guidelines](#4.1).

---

## Purpose and Scope

The Awesome Manifesto, defined in [awesome.md:1-86](), establishes the quality standards and structural requirements that all awesome lists must follow to be included in the main Awesome index. This document serves as both a philosophical guide ("what makes something awesome") and a technical specification for list structure, licensing, and presentation.

The manifesto combines three layers of requirements:

1. **Content Philosophy**: Principles for what makes content "awesome" (curation over collection, personal recommendation)
2. **Structural Standards**: Technical requirements for list formatting, organization, and licensing
3. **Community Guidelines**: Rules for maintainers about collaboration and governance

This document covers the standards defined in [awesome.md:1-86](). For contributor behavior expectations, see [Community Code of Conduct](#3.2). For the automated enforcement of these standards, see [Automated Quality Validation](#3.3). For the practical application of these standards in the submission process, see [Pull Request Guidelines and Checklist](#2.3).

---

## Overview and Purpose

The Awesome Manifesto defines the quality standards and philosophical principles that govern what qualifies as an "awesome" list. This document ([awesome.md:1-86]()) serves as the authoritative specification for all awesome lists in the ecosystem, with an importance score of 22.61 in the codebase. It establishes content curation principles, structural requirements, licensing recommendations, and usage guidelines for the badge system.

The manifesto is referenced by both the pull request template (see [Pull Request Guidelines and Checklist](#2.3)) and the list creation guide (see [Creating a New Awesome List](#2.2)), making it a foundational quality standard enforced across all 1000+ lists in the ecosystem.

For information about the broader quality assurance system that enforces these standards, see [Quality Standards and Governance](#3). For automated validation of manifesto compliance, see [Automated Quality Validation](#3.3).

Sources: [awesome.md:1-86]()

---

## Purpose and Scope

The Awesome Manifesto defines the qualitative standards and structural requirements that all awesome lists must meet to be included in the main Awesome index. Located at [awesome.md:1-86](), this document serves as the authoritative specification for what makes a list "awesome" rather than merely a collection of links.

This page documents the manifesto's requirements across five key areas:
- Content curation philosophy ("awesome is awesome")
- Badge system usage rules for both lists and featured projects
- Structural and formatting requirements
- Licensing recommendations
- Contribution governance principles

For details on how these standards are enforced through automation, see [Automated Quality Validation](#3.3). For the specific requirements checked during pull request review, see [Pull Request Guidelines and Checklist](#2.3). For badge visual specifications, see [Badge Assets and Variants](#4.2).

**Sources:** [awesome.md:1-86]()

---

## Core Philosophy: Curation Over Collection

The Awesome Manifesto establishes the fundamental principle that distinguishes an "awesome list" from a simple collection of links: **curation over quantity**. This philosophy is stated explicitly in [awesome.md:3]() and forms the foundation of all quality standards.

### The "Only Awesome Is Awesome" Principle

The manifesto opens with a critical question: "what is awesome?" [awesome.md:5](). The answer is defined by a personal recommendation standard:

> Research if the stuff you're including is actually awesome. Only put stuff on the list that you or another contributor can personally recommend. You should rather leave stuff out than include too much.

This principle, stated in [awesome.md:7-9](), establishes the fundamental quality bar: **curation over collection**. List maintainers are explicitly instructed to prefer exclusion over inclusion, ensuring that every item meets the "awesome" threshold rather than creating comprehensive but diluted directories.

**Key Principle**: Only items that contributors can personally recommend should be included. This creates a trust-based system where list quality depends on genuine human curation rather than algorithmic aggregation.

Sources: [awesome.md:1-10]()

---

## Purpose and Scope

The Awesome Manifesto ([awesome.md:1-86]()) defines the **quality standards, structural requirements, and philosophical principles** that all awesome lists must follow to be included in the main Awesome index. This document (importance score: 22.61) serves as the authoritative specification for what makes a list "awesome" and provides technical requirements for badge usage, licensing, formatting, and contribution guidelines.

The manifesto operates as a **quality gate** in the contribution pipeline. Lists submitted via pull requests are manually reviewed against these standards by maintainers, and automated validation tools check compliance with structural requirements. For information about the automated validation process, see [Automated Quality Validation](#3.3). For the complete pull request checklist that enforces these standards, see [Pull Request Guidelines and Checklist](#2.3).

**Sources:** [awesome.md:1-86]()

---

## Core Philosophy: Curation vs. Collection

The fundamental principle of the Awesome ecosystem is stated directly: **"After all, it's a curation, not a collection"** [awesome.md:3](). This distinction drives all subsequent quality standards.

### The "Only Awesome is Awesome" Principle

The manifesto defines "awesome" through a research and personal recommendation requirement:

| Requirement | Description |
|-------------|-------------|
| Research | Contributors must research whether items are actually awesome before inclusion |
| Personal Recommendation | Items should only be included if the contributor or another contributor can personally recommend them |
| Quality Over Quantity | "You should rather leave stuff out than include too much" [awesome.md:9]() |

This creates a **subjective quality filter** that cannot be fully automated. The manifesto intentionally avoids objective metrics (star counts, download numbers, etc.) and instead relies on human judgment and personal experience.

### System Architecture: Quality Gates

```mermaid
graph TB
    subgraph "Philosophical Layer"
        CURATE["awesome.md:3<br/>Curation not Collection"]
        RESEARCH["awesome.md:9<br/>Research Required"]
        PERSONAL["awesome.md:9<br/>Personal Recommendation"]
    end
    
    subgraph "Implementation Layer"
        COMMENT["awesome.md:55-57<br/>Comment on Why"]
        CLEAR["awesome.md:59-61<br/>Clear Scope"]
        GRAMMAR["awesome.md:63-65<br/>Grammar Check"]
    end
    
    subgraph "Enforcement Layer"
        MANUAL["Manual Maintainer Review"]
        COMMUNITY["Peer Review System"]
        UNICORN["PR Template Unicorn Check"]
    end
    
    CURATE --> RESEARCH
    CURATE --> PERSONAL
    
    RESEARCH --> COMMENT
    PERSONAL --> COMMENT
    CURATE --> CLEAR
    
    COMMENT --> MANUAL
    CLEAR --> MANUAL
    GRAMMAR --> MANUAL
    
    MANUAL --> COMMUNITY
    COMMUNITY --> UNICORN
    
    UNICORN --> MERGE["Merge Decision"]
```

**Sources:** [awesome.md:1-10]()

---

## Badge System Standards

The manifesto defines two distinct badge types with specific usage rules and technical restrictions.

### Awesome Badge (For Lists)

The Awesome badge is exclusively for Awesome lists themselves. Three visual variants are provided:

| Variant | URL | Use Case |
|---------|-----|----------|
| Regular | `https://awesome.re/badge.svg` | Standard badge with shadow effect |
| Flat | `https://awesome.re/badge-flat.svg` | Flat design without shadow |
| Flat2 | `https://awesome.re/badge-flat2.svg` | Alternative flat design |

**Placement Requirements:**
- Must be placed at the **top of the list, right next to the title** [awesome.md:19]()
- Example implementation: [awesome-nodejs repository](https://github.com/sindresorhus/awesome-nodejs)

**Usage Permissions:**
- Allowed on lists **not included** in the main Awesome index [awesome.md:27]()
- Allowed on **private lists** [awesome.md:27]()
- **Strict modification prohibition:** "The badges should not be modified in any way" [awesome.md:29]()

### Mentioned Badge (For Featured Projects)

The Mentioned badge is for **projects featured in an Awesome list**, not for the lists themselves [awesome.md:33](). This creates a two-tier badge ecosystem.

**Technical Implementation:**

The badge requires parameterization with list name and URL:

```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
```

**Example Usage:**

The Chalk project can display this badge because it appears in Awesome Node.js:

```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

**Badge Distribution Strategy:**

The manifesto encourages list maintainers to **promote badge adoption** among featured projects [awesome.md:51](), creating network effects where the Awesome brand spreads beyond the central repository.

### Badge System Architecture

```mermaid
graph LR
    subgraph "Badge Types"
        AWESOME_BADGE["badge.svg<br/>badge-flat.svg<br/>badge-flat2.svg"]
        MENTIONED_BADGE["mentioned-badge.svg<br/>mentioned-badge-flat.svg"]
    end
    
    subgraph "Badge Consumers"
        AWESOME_LIST["Awesome Lists<br/>e.g., awesome-nodejs"]
        FEATURED_PROJECT["Featured Projects<br/>e.g., Chalk"]
    end
    
    subgraph "Badge Rules"
        PLACEMENT["Top of readme.md<br/>Next to title"]
        MODIFICATION["No modifications allowed"]
        PARAMETRIZE["Fill in list name and URL"]
    end
    
    AWESOME_BADGE --> AWESOME_LIST
    MENTIONED_BADGE --> FEATURED_PROJECT
    
    AWESOME_LIST --> PLACEMENT
    AWESOME_LIST --> MODIFICATION
    
    FEATURED_PROJECT --> PARAMETRIZE
    FEATURED_PROJECT --> MODIFICATION
```

**Sources:** [awesome.md:11-53]()

---

## Content Quality Requirements

Beyond the philosophical principles, the manifesto specifies concrete content standards.

### Explanatory Comments

**Requirement:** Apart from listing items, contributors must explain **why** each item is on the list and **how readers will benefit** [awesome.md:56-57]().

**Purpose:** This prevents simple link dumping and enforces the "curation not collection" principle at the item level.

### Scope Definition

**Requirement:** Lists must have a **succinct description at the top** that clearly defines scope [awesome.md:60](). Lists should cover "a certain scope and nothing else" [awesome.md:61]().

**Cross-Referencing Strategy:** The manifesto encourages linking to other Awesome lists if they already cover a subject well enough [awesome.md:61](), preventing duplication and maintaining the network structure.

### Grammar and Formatting

**Standards:**
- Grammatically correct text [awesome.md:65]()
- Typo-free content [awesome.md:65]()
- No Markdown formatting errors [awesome.md:65]()
- **Applies to pull requests:** Grammar standards extend to contributions [awesome.md:65]()

This creates a **quality bar for contributors**, not just list maintainers.

**Sources:** [awesome.md:55-65]()

---

## Licensing Requirements

The manifesto provides specific guidance on legal framework, with a strong recommendation for public domain dedication.

### License Selection Mandate

**Warning:** Lists without a license effectively prohibit reproduction, distribution, and derivative works [awesome.md:69-70]().

### Recommended License: CC0

**Primary Recommendation:** Creative Commons Zero (CC0) [awesome.md:71]()

**Rationale:** CC0 provides public domain dedication, which aligns with the open curation philosophy.

### Prohibited Licenses

**Code licenses are not recommended:**
- MIT
- BSD
- GPL
- Other software licenses [awesome.md:71]()

**Reason:** Awesome lists are content/curation, not software code, so Creative Commons licenses are more appropriate [awesome.md:71]().

### License Architecture

```mermaid
graph TB
    subgraph "License Decision Tree"
        NO_LICENSE["No License Selected"]
        CC_LICENSES["Creative Commons Licenses"]
        CC0["CC0 Public Domain"]
        CODE_LICENSES["MIT, BSD, GPL, etc."]
    end
    
    subgraph "Outcomes"
        PROHIBITED["Reproduction/Distribution<br/>PROHIBITED"]
        ACCEPTABLE["Acceptable But<br/>Not Recommended"]
        RECOMMENDED["RECOMMENDED<br/>for Awesome Lists"]
        NOT_RECOMMENDED["NOT RECOMMENDED<br/>Wrong License Type"]
    end
    
    NO_LICENSE --> PROHIBITED
    CC_LICENSES --> ACCEPTABLE
    CC0 --> RECOMMENDED
    CODE_LICENSES --> NOT_RECOMMENDED
```

For detailed information about the CC0 license implementation in the main Awesome repository, see [License and Legal Framework](#5.2).

**Sources:** [awesome.md:67-71]()

---

## Structural Requirements

The manifesto specifies organizational and formatting standards for list structure.

### Table of Contents

**Requirement:** Create a table of contents for navigation [awesome.md:81]()

**Implementation Guidance:** The manifesto links to [table of contents generators](https://github.com/sindresorhus/stuff/blob/main/toc-generators.md) [awesome.md:81](), indicating this is a common enough need to warrant tooling.

### Content Organization

**Requirements:**
- Organize content into **different categories** [awesome.md:81]()
- Use **images if suitable** [awesome.md:81]()
- Ensure **all entries are consistent** [awesome.md:81]()

**Example Consistency Rule:** All entry descriptions should end in a period (`.`) [awesome.md:81]()

### Structural Elements Table

| Element | Requirement | Purpose |
|---------|-------------|---------|
| Table of Contents | Mandatory | Navigation in long lists |
| Categories | Mandatory | Logical organization |
| Images | Optional ("if suitable") | Visual enhancement |
| Description Consistency | Mandatory | Professional appearance |
| Punctuation Consistency | Mandatory | Example: all descriptions end with `.` |

**Sources:** [awesome.md:79-81]()

---

## Contribution Guidelines

The manifesto establishes meta-requirements for how lists should handle their own contributions.

### Mandatory Contribution Documentation

**Requirement:** Lists must include contribution guidelines so people understand how to contribute [awesome.md:73-77]().

### Template Availability

**Provided Template:** The manifesto offers the main repository's `contributing.md` as a starting template that can be modified for individual list needs [awesome.md:77]().

**Template Location:** `contributing.md` in the Awesome repository

**Usage Permission:** "Feel free to take our contributing.md and modify it to your own needs" [awesome.md:77]()

This creates a **contribution template propagation system** where quality standards cascade from the main repository to individual lists.

### Contribution Governance Flow

```mermaid
graph LR
    subgraph "Main Awesome Repository"
        MAIN_CONTRIB["contributing.md<br/>Main Template"]
        MANIFESTO["awesome.md<br/>Requirements"]
    end
    
    subgraph "Individual Awesome List"
        LIST_CONTRIB["CONTRIBUTING.md<br/>List-Specific"]
        LIST_README["README.md<br/>List Content"]
    end
    
    subgraph "Contributors"
        EXTERNAL_CONTRIB["External Contributors"]
    end
    
    MANIFESTO --> |"Requires"| LIST_CONTRIB
    MAIN_CONTRIB --> |"Template for"| LIST_CONTRIB
    
    EXTERNAL_CONTRIB --> LIST_CONTRIB
    LIST_CONTRIB --> LIST_README
    
    LIST_CONTRIB --> |"Enforces"| MANIFESTO
```

For the complete contribution workflow in the main repository, see [Contributing to Awesome](#2).

**Sources:** [awesome.md:73-77]()

---

## Community Governance

The manifesto includes explicit guidance on list ownership and community dynamics.

### Respecting Community Opinion

**Principle:** List owners must respect other people's opinions [awesome.md:84-85]().

**Decision-Making Process:** "If there are plenty of users not agreeing with your decision, give it a second thought" [awesome.md:85]()

This prevents **maintainer dictatorship** and establishes community-driven governance for individual lists.

### Governance Model

The governance structure implied by the manifesto:

| Role | Authority | Constraints |
|------|-----------|-------------|
| List Owner | Primary decision-maker | Must respect community opinion |
| Community Members | Provide feedback and disagreement | Can influence decisions through volume |
| Main Awesome Maintainers | Enforce manifesto standards | Can reject non-compliant lists |

### Conflict Resolution Architecture

```mermaid
graph TB
    DECISION["List Owner Makes Decision"]
    FEEDBACK["Community Provides Feedback"]
    AGREEMENT{"Community<br/>Agreement?"}
    RECONSIDER["Owner Reconsiders<br/>awesome.md:85"]
    IMPLEMENT["Decision Implemented"]
    
    DECISION --> FEEDBACK
    FEEDBACK --> AGREEMENT
    
    AGREEMENT -->|"Plenty disagree"| RECONSIDER
    AGREEMENT -->|"General agreement"| IMPLEMENT
    
    RECONSIDER --> DECISION
```

**Sources:** [awesome.md:83-86]()

---

## Manifesto Enforcement Mechanisms

The manifesto's standards are enforced through multiple layers of the contribution system.

### Manual Review Integration

The pull request template (see [Pull Request Guidelines and Checklist](#2.3)) includes explicit checklist items that map to manifesto requirements:

- Badge placement verification
- License presence check
- Grammar and formatting review
- Scope clarity assessment

### Automated Validation

The `repo_linter.sh` script (see [Automated Quality Validation](#3.3)) performs technical validation:

- Clones submitted repositories
- Runs `awesome-lint` npm package
- Reports structural compliance issues

### Three-Layer Enforcement Model

```mermaid
graph TB
    subgraph "Layer 1: Pre-Submission"
        READ_MANIFESTO["Read awesome.md<br/>Education"]
        SELF_CHECK["Self-Check Against Standards<br/>Contributor Responsibility"]
    end
    
    subgraph "Layer 2: Automated"
        LINT["repo_linter.sh<br/>Technical Validation"]
        GH_ACTIONS["GitHub Actions<br/>CI/CD Pipeline"]
    end
    
    subgraph "Layer 3: Human Review"
        CHECKLIST["PR Template Checklist<br/>70+ Items"]
        MAINTAINER["Maintainer Judgment<br/>Subjective Quality"]
        UNICORN["Unicorn Comment<br/>Proof of Reading"]
    end
    
    subgraph "Decision"
        APPROVE["Approve and Merge"]
        REJECT["Reject or Request Changes"]
    end
    
    READ_MANIFESTO --> SELF_CHECK
    SELF_CHECK --> LINT
    LINT --> GH_ACTIONS
    GH_ACTIONS --> CHECKLIST
    CHECKLIST --> MAINTAINER
    MAINTAINER --> UNICORN
    
    UNICORN --> APPROVE
    UNICORN --> REJECT
    
    REJECT -.->|"Feedback Loop"| READ_MANIFESTO
```

### Enforcement Coverage Analysis

| Manifesto Requirement | Automated Check | Manual Check | Education |
|----------------------|-----------------|--------------|-----------|
| Badge presence | ✓ (awesome-lint) | ✓ (checklist) | ✓ (manifesto) |
| License selection | ✓ (awesome-lint) | ✓ (checklist) | ✓ (manifesto) |
| Table of contents | ✓ (awesome-lint) | ✓ (checklist) | ✓ (manifesto) |
| Grammar quality | ✗ | ✓ (checklist) | ✓ (manifesto) |
| Curation philosophy | ✗ | ✓ (maintainer) | ✓ (manifesto) |
| Community respect | ✗ | ✗ | ✓ (manifesto) |

**Observation:** Technical requirements have automated coverage, while subjective quality and community governance rely entirely on education and manual review.

**Sources:** [awesome.md:1-86]()

---

## Manifesto as System Documentation

The `awesome.md` file serves multiple architectural roles beyond being a quality standard document.

### Role 1: Specification Document

The manifesto acts as a **formal specification** for what constitutes an Awesome list. This enables:
- Automated tooling (awesome-lint) to validate compliance
- Checklist creation for pull request reviews
- Consistent quality across 1000+ decentralized lists

### Role 2: Contributor Education

With an importance score of 22.61, the manifesto is the second-most critical documentation file after the main index. This reflects its role in **scaling quality through education** rather than centralized control.

### Role 3: Badge Contract

The manifesto defines the **terms of use for Awesome badges**, creating a brand licensing system:
- Badges can be used outside the main index [awesome.md:27]()
- Badges cannot be modified [awesome.md:29,53]()
- Badge usage implies adherence to standards

### System Architecture Position

```mermaid
graph TB
    subgraph "Information Architecture"
        README["readme.md<br/>Index of 1000+ lists<br/>Importance: 1176.30"]
        MANIFESTO["awesome.md<br/>Quality Standards<br/>Importance: 22.61"]
        CONTRIB["contributing.md<br/>How to Contribute<br/>Importance: 27.71"]
    end
    
    subgraph "Contribution Pipeline"
        PR_TEMPLATE["pull_request_template.md<br/>Enforcement Checklist<br/>Importance: 50.39"]
        LINTER["repo_linter.sh<br/>Automated Validation<br/>Importance: 7.18"]
    end
    
    subgraph "External Lists"
        AWESOME_LISTS["1000+ Awesome Lists<br/>Decentralized Repositories"]
    end
    
    README -->|"Links to"| AWESOME_LISTS
    README -->|"References"| MANIFESTO
    README -->|"References"| CONTRIB
    
    CONTRIB -->|"Directs to"| MANIFESTO
    CONTRIB -->|"Directs to"| PR_TEMPLATE
    
    PR_TEMPLATE -->|"Enforces"| MANIFESTO
    LINTER -->|"Validates"| MANIFESTO
    
    AWESOME_LISTS -->|"Must comply with"| MANIFESTO
```

The manifesto's central position in the enforcement pipeline explains its high importance score (22.61) despite being smaller than other documentation files.

**Sources:** [awesome.md:1-86]()

---

## Summary: Manifesto Standards Reference

The following table provides a quick reference for all standards defined in the manifesto:

| Category | Standard | Requirement Level | Enforcement Method |
|----------|----------|-------------------|-------------------|
| **Philosophy** | Curation not collection | Mandatory | Manual review |
| **Philosophy** | Personal recommendation | Mandatory | Manual review |
| **Philosophy** | Research required | Mandatory | Manual review |
| **Badge** | Awesome badge at top | Mandatory | Automated + Manual |
| **Badge** | No badge modifications | Mandatory | Visual inspection |
| **Badge** | Mentioned badge parametrization | Mandatory | Not enforced (for external projects) |
| **Content** | Explain why items are awesome | Mandatory | Manual review |
| **Content** | Clear scope definition | Mandatory | Manual review |
| **Content** | Grammar correctness | Mandatory | Manual review |
| **License** | Must have a license | Mandatory | Automated + Manual |
| **License** | CC0 recommended | Recommended | Manual review |
| **License** | Code licenses not recommended | Recommended | Manual review |
| **Structure** | Table of contents | Mandatory | Automated |
| **Structure** | Category organization | Mandatory | Manual review |
| **Structure** | Entry consistency | Mandatory | Manual review |
| **Governance** | Contribution guidelines | Mandatory | Manual review |
| **Governance** | Respect community opinion | Mandatory | Post-merge monitoring |

**File References:**
- Manifesto source: [awesome.md:1-86]()
- Enforcement checklist: Referenced in pull_request_template.md
- Automated validation: Referenced in .github/workflows/repo_linter.sh
- License recommendation implementation: See [License and Legal Framework](#5.2)

**Sources:** [awesome.md:1-86]()

---

# Page: Community Code of Conduct

# Community Code of Conduct

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code-of-conduct.md](code-of-conduct.md)

</details>



This document details the Contributor Covenant Code of Conduct that governs behavioral standards for all participants in the Awesome project. It specifies acceptable and unacceptable behaviors, maintainer enforcement authority, reporting procedures through `sindresorhus@gmail.com`, and scope of application across project spaces.

The Code of Conduct operates independently from content quality standards documented in [The Awesome Manifesto](#3.1) and technical validation covered in [Automated Quality Validation](#3.3).

## Code of Conduct Framework

The repository implements Contributor Covenant version 1.4 as defined in `code-of-conduct.md`. This framework establishes behavioral requirements, enforcement mechanisms, and governance roles that apply to all project interactions.

### Framework Structure Diagram

```mermaid
graph TB
    subgraph "code-of-conduct.md"
        Pledge["Our Pledge<br/>lines 3-10"]
        Standards["Our Standards<br/>lines 12-32"]
        Responsibilities["Our Responsibilities<br/>lines 34-44"]
        Scope["Scope<br/>lines 46-53"]
        Enforcement["Enforcement<br/>lines 55-66"]
    end
    
    subgraph "Enforcement Contact"
        Email["sindresorhus@gmail.com"]
    end
    
    subgraph "Applicable To"
        Contributors["Contributors"]
        Maintainers["Project Maintainers"]
        Representatives["Project Representatives"]
    end
    
    Pledge --> Contributors
    Pledge --> Maintainers
    Standards --> Contributors
    Responsibilities --> Maintainers
    Scope --> Contributors
    Scope --> Representatives
    Enforcement --> Email
    Email --> Maintainers
```

**Sources**: [code-of-conduct.md:1-74]()

## Our Pledge

All contributors and maintainers commit to making participation harassment-free for everyone regardless of:

- Age, body size, disability, ethnicity
- Gender identity and expression, experience level
- Nationality, personal appearance, race, religion
- Sexual identity and orientation

This pledge establishes the baseline expectation for inclusive participation in all project activities.

**Sources**: [code-of-conduct.md:3-10]()

## Our Standards

### Acceptable Behaviors

Behaviors that contribute to a positive environment:

| Behavior | Definition |
|----------|------------|
| **Welcoming Language** | Using inclusive and accessible communication |
| **Respectful Disagreement** | Being respectful of differing viewpoints and experiences |
| **Constructive Feedback** | Gracefully accepting constructive criticism |
| **Community Priority** | Focusing on what is best for the community |
| **Empathetic Interaction** | Showing empathy towards other community members |

**Sources**: [code-of-conduct.md:14-21]()

### Unacceptable Behaviors

Behaviors that violate community standards:

| Violation Category | Examples |
|-------------------|----------|
| **Sexual Misconduct** | Sexualized language/imagery, unwelcome sexual attention or advances |
| **Harassment** | Trolling, insulting/derogatory comments, personal or political attacks |
| **Privacy Breach** | Publishing others' private information (physical/electronic address) without permission |
| **Public Harassment** | Public or private harassment of any form |
| **Professional Violations** | Conduct reasonably considered inappropriate in a professional setting |

**Sources**: [code-of-conduct.md:23-32]()

## Our Responsibilities

Project maintainers are responsible for clarifying acceptable behavior standards and taking appropriate corrective action in response to violations.

### Maintainer Authority

Maintainers have the right and responsibility to:

| Action | Scope |
|--------|-------|
| **Remove** | Delete comments, commits, code, wiki edits, issues, and other contributions not aligned to Code of Conduct |
| **Edit** | Modify content that violates standards |
| **Reject** | Deny contributions that violate behavioral expectations |
| **Ban Temporarily** | Suspend contributors for inappropriate, threatening, offensive, or harmful behaviors |
| **Ban Permanently** | Remove contributors for severe or repeated violations |

### Enforcement Authority Diagram

```mermaid
graph TB
    subgraph "Maintainer Powers (lines 34-44)"
        Clarify["Clarify Standards"]
        Remove["Remove Content"]
        Edit["Edit Content"]
        Reject["Reject Contributions"]
        BanTemp["Temporary Ban"]
        BanPerm["Permanent Ban"]
    end
    
    subgraph "Content Types"
        Comments["Comments"]
        Commits["Commits"]
        Code["Code"]
        Wiki["Wiki Edits"]
        Issues["Issues"]
        Other["Other Contributions"]
    end
    
    subgraph "Violation Severity"
        Minor["Minor: Not Aligned to CoC"]
        Moderate["Moderate: Inappropriate/Offensive"]
        Severe["Severe: Threatening/Harmful"]
    end
    
    Minor --> Remove
    Minor --> Edit
    Moderate --> Reject
    Moderate --> BanTemp
    Severe --> BanPerm
    
    Remove --> Comments
    Remove --> Commits
    Edit --> Code
    Reject --> Wiki
    BanTemp --> Issues
    BanPerm --> Other
```

**Sources**: [code-of-conduct.md:34-44]()

## Scope

The Code of Conduct applies in two contexts:

### Project Spaces

All interactions within project spaces are covered:

- Repository interactions (issues, pull requests, discussions)
- Wiki contributions and edits
- Official communication channels
- Project-related documentation

### Public Representation

When individuals represent the project or community in public spaces:

| Representation Type | Examples |
|--------------------|----------|
| **Official Email** | Using official project email addresses |
| **Social Media** | Posting via official social media accounts |
| **Event Representation** | Acting as appointed representative at online or offline events |
| **Other Representation** | As further defined and clarified by project maintainers |

**Sources**: [code-of-conduct.md:46-53]()

## Enforcement

### Reporting Violations

**Contact**: `sindresorhus@gmail.com`

Report instances of abusive, harassing, or otherwise unacceptable behavior to the project team. All complaints trigger the following process:

| Step | Action | Guarantee |
|------|--------|-----------|
| **Submission** | Contact sindresorhus@gmail.com | All reports accepted |
| **Review** | Project team reviews and investigates | Thorough examination |
| **Response** | Team determines appropriate action | Response matches circumstances |
| **Confidentiality** | Protect reporter identity | Obligated confidentiality |

### Enforcement Workflow

```mermaid
sequenceDiagram
    participant Reporter as "Reporter"
    participant Email as "sindresorhus@gmail.com"
    participant Team as "Project Team"
    participant Violator as "Reported Party"
    participant Leadership as "Project Leadership"
    
    Reporter->>Email: "Report violation (line 57-58)"
    Email->>Team: "Receive complaint"
    Team->>Team: "Review and investigate (line 59)"
    Team->>Team: "Determine response (line 60)"
    
    Note over Team,Reporter: "Maintain confidentiality (line 61)"
    
    Team->>Reporter: "Provide appropriate response (line 60)"
    Team->>Violator: "Take corrective action"
    
    alt "Maintainer violation (lines 64-66)"
        Team->>Leadership: "Report maintainer failure"
        Leadership->>Violator: "Temporary or permanent repercussions"
    end
```

### Enforcement Against Maintainers

Project maintainers who do not follow or enforce the Code of Conduct in good faith may face temporary or permanent repercussions as determined by other members of the project's leadership.

Specific enforcement policies may be posted separately.

**Sources**: [code-of-conduct.md:55-66]()

## Relationship to Other Governance Systems

The Code of Conduct operates as the behavioral governance layer, distinct from content and technical governance:

```mermaid
graph LR
    subgraph "code-of-conduct.md"
        CoC["Behavioral Standards"]
    end
    
    subgraph "awesome.md"
        Manifesto["Content Standards"]
    end
    
    subgraph "pull_request_template.md"
        PRTemplate["Submission Standards"]
    end
    
    subgraph ".github/workflows/"
        Linter["Technical Validation"]
    end
    
    Contributor["Contributor"]
    
    Contributor --> CoC
    Contributor --> Manifesto
    Contributor --> PRTemplate
    
    CoC -.-> Manifesto
    Manifesto --> PRTemplate
    PRTemplate --> Linter
```

| Governance Layer | File | Focus |
|-----------------|------|-------|
| **Behavioral** | `code-of-conduct.md` | How participants interact |
| **Content** | `awesome.md` | What makes lists awesome |
| **Process** | `pull_request_template.md` | How to submit contributions |
| **Technical** | `.github/workflows/` | Automated quality checks |

The Code of Conduct provides the behavioral foundation enabling constructive engagement with content standards and technical requirements.

**Sources**: [code-of-conduct.md:1-74]()

## Attribution and Versioning

The Code of Conduct is adapted from the Contributor Covenant version 1.4, providing a well-established framework for community governance. This adaptation ensures compatibility with widely-accepted open source community standards while maintaining the specific needs of the awesome ecosystem.

**Sources**: [code-of-conduct.md:68-74]()

---

# Page: Automated Quality Validation

# Automated Quality Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.github/workflows/repo_linter.sh](.github/workflows/repo_linter.sh)

</details>



## Purpose and Scope

This document details the CI/CD workflow that automatically validates external repositories when new awesome lists are submitted via pull requests. The automated quality validation system is a critical component of the quality assurance layer that verifies submitted repositories against the criteria defined in page 1.2 (The Awesome Philosophy).

The validation system automatically checks repositories included in pull requests to ensure they comply with Awesome standards before they are added to the main index in `readme.md`. This reduces manual review burden and maintains consistent quality across all 1000+ awesome lists.

For information about the broader quality standards framework, see page 3 (Quality Standards and Governance), and for details on PR requirements, see page 2.3 (Pull Request Guidelines and Checklist).

Sources: [.github/workflows/main.yml:1-14](), [.github/workflows/repo_linter.sh:1-23]()
</thinking>

## GitHub Actions Workflow Trigger

The automated validation is triggered by GitHub Actions whenever a pull request modifies `readme.md` and targets the `main` branch. The workflow configuration specifies:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| Trigger event | `pull_request` | Activates on PR submission |
| Branch filter | `branches: [main]` | Only PRs to main branch |
| Path filter | `paths: ['readme.md']` | Only when readme.md changes |
| Runner | `ubuntu-latest` | Execution environment |
| Checkout depth | `fetch-depth: 0` | Full git history for diffing |
| Script execution | `./.github/workflows/repo_linter.sh` | Validation logic |

Sources: [.github/workflows/main.yml:1-14]()

## Validation Workflow

The automated validation is triggered whenever a pull request modifies `readme.md`, which contains the Awesome Lists Index. The system automatically extracts repository URLs from the git diff, clones each repository, and runs the `awesome-lint` npm package against them.

### Automated Validation Process Flow

```mermaid
sequenceDiagram
    actor Contributor
    participant PR as "Pull Request"
    participant GHActions as "GitHub Actions<br/>(main.yml)"
    participant RepoLinter as "repo_linter.sh"
    participant GitDiff as "git diff origin/main"
    participant Clone as "git clone"
    participant AwesomeLint as "npx awesome-lint"
    
    Contributor->>PR: "Submit PR modifying readme.md"
    PR->>GHActions: "Trigger on: pull_request"
    GHActions->>RepoLinter: "Execute ./.github/workflows/repo_linter.sh"
    RepoLinter->>GitDiff: "Extract changes: git diff origin/main -- readme.md"
    GitDiff->>RepoLinter: "Return added lines (grep ^+)"
    RepoLinter->>RepoLinter: "Parse URL: grep -Eo 'https.*#readme'"
    RepoLinter->>RepoLinter: "Clean URL: sed 's/#readme//'"
    alt "URL found"
        RepoLinter->>Clone: "mkdir cloned && git clone $REPO_TO_LINT"
        Clone->>RepoLinter: "Repository cloned"
        RepoLinter->>AwesomeLint: "npx awesome-lint"
        AwesomeLint->>RepoLinter: "Validation results"
        RepoLinter->>GHActions: "Return exit code"
        GHActions->>PR: "Update check status"
    else "No URL found"
        RepoLinter->>GHActions: "Exit quietly"
    end
```

Sources: [.github/workflows/main.yml:1-14](), [.github/workflows/repo_linter.sh:1-23]()

## GitHub Actions Configuration

The workflow is defined in `.github/workflows/main.yml` with a job named `lint` that runs on `ubuntu-latest`. The workflow uses `actions/checkout@v4` to clone the repository with full history (`fetch-depth: 0`), which is required for the `git diff origin/main` command to compare against the main branch.

### Workflow Job Structure

```mermaid
graph TD
    PREvent["on: pull_request<br/>branches: [main]<br/>paths: ['readme.md']"]
    LintJob["jobs:<br/>  lint:<br/>    runs-on: ubuntu-latest"]
    CheckoutStep["uses: actions/checkout@v4<br/>with:<br/>  fetch-depth: 0"]
    LinterStep["run: ./.github/workflows/repo_linter.sh"]
    
    PREvent --> LintJob
    LintJob --> CheckoutStep
    CheckoutStep --> LinterStep
```

The `fetch-depth: 0` parameter is critical because `repo_linter.sh` needs access to `origin/main` to compute the diff. Without full history, the script cannot determine what URLs were added in the pull request.

Sources: [.github/workflows/main.yml:1-14]()

## Repository Linter Script Logic

The `repo_linter.sh` script extracts and validates repository URLs using a Unix pipeline. The script assigns the extracted URL to the `REPO_TO_LINT` environment variable.

### Script Execution Flow

```mermaid
flowchart TD
    Start["repo_linter.sh"]
    GitDiff["REPO_TO_LINT=$(<br/>git diff origin/main -- readme.md<br/>)"]
    GrepPlus["| grep ^+"]
    GrepURL["| grep -Eo 'https.*#readme'"]
    SedClean["| sed 's/#readme//'"]
    CheckEmpty{"[ -z $REPO_TO_LINT ]"}
    EchoNo["echo 'No new link found...'"]
    EchoClone["echo 'Cloning $REPO_TO_LINT'"]
    MkdirCloned["mkdir cloned"]
    CdCloned["cd cloned"]
    GitClone["git clone $REPO_TO_LINT ."]
    NpxLint["npx awesome-lint"]
    
    Start --> GitDiff
    GitDiff --> GrepPlus
    GrepPlus --> GrepURL
    GrepURL --> SedClean
    SedClean --> CheckEmpty
    CheckEmpty -->|"Yes (empty)"| EchoNo
    CheckEmpty -->|"No (URL found)"| EchoClone
    EchoClone --> MkdirCloned
    MkdirCloned --> CdCloned
    CdCloned --> GitClone
    GitClone --> NpxLint
```

Sources: [.github/workflows/repo_linter.sh:1-23]()

## URL Extraction Pipeline

The `REPO_TO_LINT` variable is set using a command substitution that chains four Unix commands:

| Step | Command | Line(s) | Purpose |
|------|---------|---------|---------|
| 1 | `git diff origin/main -- readme.md` | 5 | Compare current branch against main, scoped to readme.md only |
| 2 | `grep ^+` | 7 | Filter added lines (lines starting with `+` in diff output) |
| 3 | `grep -Eo 'https.*#readme'` | 9 | Extract URLs matching pattern `https://...#readme` using extended regex |
| 4 | `sed 's/#readme//'` | 11 | Strip `#readme` anchor to get clean clone URL |

The pipeline specifically looks for the `#readme` anchor because Awesome list entries follow the format: `- [List Name](https://github.com/user/repo#readme) - Description`. This pattern ensures only properly formatted list entries trigger validation.

The script uses `[ -z "$REPO_TO_LINT" ]` at line 14 to check if the variable is empty. If no URL matches the pattern, the script exits with the message "No new link found in the format: https://....#readme" (line 15).

Sources: [.github/workflows/repo_linter.sh:3-16]()

## Repository Cloning and Linting

When a valid URL is extracted, the script:

1. Creates a `cloned` directory (line 18)
2. Changes into that directory (line 19)
3. Runs `git clone "$REPO_TO_LINT" .` to clone the repository (line 20)
4. Executes `npx awesome-lint` to validate the cloned repository (line 21)

The `npx` command downloads and runs the `awesome-lint` npm package without requiring a global installation. This ensures the latest version of the linter is always used. The clone URL has the `#readme` anchor stripped, allowing `git clone` to work correctly.

### Validation System Architecture

```mermaid
graph TB
    ReadmeMD["readme.md<br/>(main awesome index)"]
    PR["Pull Request<br/>(contributor change)"]
    MainYML[".github/workflows/main.yml<br/>(workflow trigger)"]
    RepoLinterSH[".github/workflows/repo_linter.sh<br/>(extraction logic)"]
    GitClone["git clone command<br/>(fetch external repo)"]
    AwesomeLint["npx awesome-lint<br/>(npm package)"]
    ExternalRepo["External Repository<br/>(submitted awesome list)"]
    
    ReadmeMD --> PR
    PR --> MainYML
    MainYML --> RepoLinterSH
    RepoLinterSH --> GitClone
    GitClone --> ExternalRepo
    ExternalRepo --> AwesomeLint
    AwesomeLint --> RepoLinterSH
```

Sources: [.github/workflows/main.yml:1-14](), [.github/workflows/repo_linter.sh:17-21]()

## Awesome-Lint Validation Rules

The `npx awesome-lint` command executes the external `awesome-lint` npm package against the cloned repository. This package validates that the external repository conforms to Awesome standards. The validation checks include:

| Validation Category | Requirements Checked |
|---------------------|---------------------|
| Repository structure | Valid README.md file exists |
| Markdown formatting | Proper Markdown syntax, heading hierarchy |
| List organization | Alphabetically sorted entries within categories |
| Link integrity | No dead links, no redirects, HTTPS only |
| Awesome badge | Correct badge placement and format |
| License | Presence of appropriate open license (CC0 recommended) |
| Table of contents | Properly formatted TOC with anchor links |
| Content quality | Descriptions present, no promotional language |

The validation enforces standards defined in page 3.1 (The Awesome Manifesto). If `awesome-lint` detects violations, it returns a non-zero exit code, causing the GitHub Actions check to fail and preventing the PR from being merged until issues are resolved.

Sources: [.github/workflows/repo_linter.sh:21]()

## Troubleshooting Validation Issues

When the automated validation fails for a pull request, contributors should:

1. Review the GitHub Actions check output for specific error messages
2. Verify that the repository URL is correctly formatted
3. Check the repository against the `awesome-lint` rules
4. Fix any identified issues in the target repository
5. Update the pull request, which will trigger a new validation run

If the repository being added doesn't comply with Awesome standards, contributors should work with the repository owner to bring it up to the required quality level before it can be included in the Awesome list.

Sources: [.github/workflows/repo_linter.sh:13-22]()

---

# Page: Badge System

# Badge System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)
- [media/badge.ai](media/badge.ai)
- [media/badge.svg](media/badge.svg)
- [media/mentioned-badge.sketch](media/mentioned-badge.sketch)
- [media/mentioned-badge.svg](media/mentioned-badge.svg)

</details>



The badge system provides visual identity markers for awesome lists and featured projects through two badge types hosted at awesome.re. The system consists of five SVG badge variants: three awesome badges ([media/badge.svg](), [media/badge-flat.svg](), [media/badge-flat2.svg]()) for lists and two mentioned badges ([media/mentioned-badge.svg](), [media/mentioned-badge-flat.svg]()) for projects. Implementation follows standardized markdown patterns defined in [awesome.md:11-53]().

Related pages: [The Awesome Philosophy](#1.2), [Contributing to Awesome](#2), [Badge Usage Guidelines](#4.1), [Badge Assets and Variants](#4.2).

## Badge Types and File Structure

### Awesome Badge Files

**Purpose**: Identifies lists meeting awesome standards defined in [awesome.md:1-86]().

**File Structure**:
```
media/
├── badge.svg          # Regular variant (default)
├── badge-flat.svg     # Flat variant
├── badge-flat2.svg    # Alternative flat variant
└── badge.ai           # Source design file
```

**Markdown Implementation**:
```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)
```

**Usage Requirements** (from [awesome.md:19]()):
- Placement: Top of list README, next to title
- Modification: Prohibited per [awesome.md:29]()
- Eligibility: Lists included in [readme.md]() or allowed for private lists

Sources: [awesome.md:11-30](), [media/badge.svg:1-2](), [media/badge-flat.svg](), [media/badge-flat2.svg]()

### Mentioned Badge Files

**Purpose**: Indicates project featured in an awesome list (not for lists themselves, per [awesome.md:33]()).

**File Structure**:
```
media/
├── mentioned-badge.svg       # Regular variant
├── mentioned-badge-flat.svg  # Flat variant
└── mentioned-badge.sketch    # Source design file
```

**Markdown Template**:
```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge-flat.svg)](https://github.com/<INSERT LIST URL>)
```

**Implementation Example** (from [awesome.md:48]()):
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

**Requirements**:
- Placeholders: Must fill `<INSERT LIST NAME>` and `<INSERT LIST URL>` from [awesome.md:38-42]()
- Usage: Optional for projects per [awesome.md:51]()
- Modification: Prohibited per [awesome.md:53]()

Sources: [awesome.md:31-53](), [media/mentioned-badge.svg:1-2](), [media/mentioned-badge-flat.svg]()

## Badge Markdown Syntax Bridge

This diagram maps badge types to their markdown implementations and hosting URLs:

```mermaid
graph LR
    subgraph "Badge Files"
        BSvg["media/badge.svg"]
        BFlat["media/badge-flat.svg"]
        BFlat2["media/badge-flat2.svg"]
        MSvg["media/mentioned-badge.svg"]
        MFlat["media/mentioned-badge-flat.svg"]
    end
    
    subgraph "Hosted URLs"
        URL1["awesome.re/badge.svg"]
        URL2["awesome.re/badge-flat.svg"]
        URL3["awesome.re/badge-flat2.svg"]
        URL4["awesome.re/mentioned-badge.svg"]
        URL5["awesome.re/mentioned-badge-flat.svg"]
    end
    
    subgraph "Markdown Syntax"
        MD1["[![Awesome](URL)](awesome.re)"]
        MD2["[![Mentioned in LIST](URL)](github.com/LIST_URL)"]
    end
    
    subgraph "Implementation Location"
        List["Awesome List README.md"]
        Project["Featured Project README.md"]
    end
    
    BSvg --> URL1
    BFlat --> URL2
    BFlat2 --> URL3
    MSvg --> URL4
    MFlat --> URL5
    
    URL1 --> MD1
    URL2 --> MD1
    URL3 --> MD1
    URL4 --> MD2
    URL5 --> MD2
    
    MD1 --> List
    MD2 --> Project
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

## Badge Visual Specifications

### SVG Technical Details

**Awesome Badge** ([media/badge.svg:1]()):
- Dimensions: 110×20 pixels
- Format: SVG with embedded styles
- Colors: `#CCA6C4` (left section), `#494368` (right section)
- Text: "awesome" in left section
- Structure: Uses `<mask>`, `<linearGradient>`, and `<path>` elements

**Mentioned Badge** ([media/mentioned-badge.svg:1]()):
- Dimensions: 110×20 pixels  
- Format: SVG with embedded filters and gradients
- Colors: `#CCA6C4` (left section), `#494368` (right section)
- Text: "mentioned in" (left), "Awesome" (right)
- Effects: Uses `<filter>`, `<linearGradient>`, and shadow effects

### Design Source Files

| Badge Type | Source File | Format | Purpose |
|------------|-------------|--------|---------|
| Awesome | [media/badge.ai]() | Adobe Illustrator | Editable source for badge.svg variants |
| Mentioned | [media/mentioned-badge.sketch]() | Sketch | Editable source for mentioned-badge.svg variants |

### Badge Variant Comparison

```mermaid
graph TD
    subgraph "Awesome Badge Variants"
        Regular["badge.svg<br/>Default style with gradients"]
        Flat["badge-flat.svg<br/>Flat design variant"]
        Flat2["badge-flat2.svg<br/>Alternative flat design"]
    end
    
    subgraph "Mentioned Badge Variants"
        MRegular["mentioned-badge.svg<br/>Default style with shadow"]
        MFlat["mentioned-badge-flat.svg<br/>Flat design variant"]
    end
    
    subgraph "Selection Criteria"
        Choice["List maintainer or project owner choice"]
        Style["Match repository aesthetic"]
    end
    
    Choice --> Regular
    Choice --> Flat
    Choice --> Flat2
    Choice --> MRegular
    Choice --> MFlat
    Style --> Choice
```

Sources: [media/badge.svg:1](), [media/badge-flat.svg](), [media/badge-flat2.svg](), [media/mentioned-badge.svg:1](), [media/mentioned-badge-flat.svg]()

## Badge Implementation Rules

### awesome.md Specification Compliance

The following rules from [awesome.md]() govern badge usage:

**Awesome Badge Rules**:
1. **Placement**: "Add an awesome badge to the top of your list, right next to the title" ([awesome.md:19]())
2. **Modification**: "The badges should not be modified in any way" ([awesome.md:29]())
3. **Eligibility**: "You are allowed to use the badge on lists not included here and also on private lists" ([awesome.md:27]())
4. **Linking**: Must link to `https://awesome.re` ([awesome.md:22-24]())

**Mentioned Badge Rules**:
1. **Audience**: "This badge is intended for projects featured in an Awesome list (**not for Awesome lists themselves**)" ([awesome.md:33]())
2. **Template**: Must fill placeholders: `<INSERT LIST NAME>` and `<INSERT LIST URL>` ([awesome.md:38-42]())
3. **Modification**: "The badges should not be modified in any way" ([awesome.md:53]())
4. **Optional**: "It's totally optional for projects" ([awesome.md:33]())
5. **Encouragement**: "If you're an Awesome list maintainer, you could encourage projects in your list to add the badge" ([awesome.md:51]())

### Implementation Enforcement

```mermaid
graph TD
    subgraph "Badge Addition Workflow"
        Maintainer["List Maintainer"]
        Project["Project Owner"]
    end
    
    subgraph "Awesome Badge Process"
        AddList["Add list to readme.md"]
        PlaceBadge["Place badge in list README"]
        LinkAwesome["Link to awesome.re"]
        CheckMod["Verify no modifications"]
    end
    
    subgraph "Mentioned Badge Process"
        Featured["Project featured in list"]
        Optional["Project owner decides"]
        FillTemplate["Fill template placeholders"]
        LinkList["Link to github.com/LIST_URL"]
        CheckModM["Verify no modifications"]
    end
    
    Maintainer --> AddList
    AddList --> PlaceBadge
    PlaceBadge --> LinkAwesome
    LinkAwesome --> CheckMod
    
    Maintainer -.->|"Encourages"| Optional
    Featured --> Optional
    Optional -->|"If yes"| FillTemplate
    FillTemplate --> LinkList
    LinkList --> CheckModM
```

Sources: [awesome.md:11-53]()

### Placeholder Substitution Example

**Template** ([awesome.md:40-42]()):
```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
```

**Substitution Steps**:
1. Replace `<INSERT LIST NAME>` with list display name (e.g., "Node.js")
2. Replace `<INSERT LIST URL>` with GitHub repository path (e.g., "sindresorhus/awesome-nodejs")

**Result** ([awesome.md:48]()):
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:38-49]()

## Badge Ecosystem Integration

### File Reference Network

```mermaid
graph TB
    subgraph "Repository Files"
        AwesomeMd["awesome.md<br/>Lines 11-53: Badge specs"]
        ReadmeMd["readme.md<br/>Lists 1000+ repositories"]
        ContribMd["contributing.md<br/>Contribution workflow"]
        MediaDir["media/<br/>Badge SVG files"]
    end
    
    subgraph "External Hosting"
        AwesomeRe["awesome.re domain<br/>Badge CDN endpoint"]
    end
    
    subgraph "Consumer Repositories"
        Lists["Awesome List READMEs<br/>Contains badge.svg reference"]
        Projects["Project READMEs<br/>Contains mentioned-badge.svg"]
    end
    
    AwesomeMd -->|"Defines syntax"| Lists
    AwesomeMd -->|"Defines syntax"| Projects
    MediaDir -->|"Hosted at"| AwesomeRe
    AwesomeRe -->|"Referenced by"| Lists
    AwesomeRe -->|"Referenced by"| Projects
    ReadmeMd -.->|"Links to"| Lists
    ContribMd -.->|"References"| AwesomeMd
```

Sources: [awesome.md:11-53](), [readme.md](), [contributing.md]()

### Badge URL Pattern

| Component | Pattern | Example |
|-----------|---------|---------|
| Protocol | `https://` | `https://` |
| Domain | `awesome.re` | `awesome.re` |
| Badge Path | `/badge.svg` or `/mentioned-badge.svg` | `/badge-flat.svg` |
| Link Target | `(https://awesome.re)` or `(https://github.com/USER/REPO)` | `(https://awesome.re)` |

**Full Awesome Badge Syntax**:
```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
```

**Full Mentioned Badge Syntax**:
```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

## Technical Implementation Details

### Badge Variants and URLs

The badge system provides multiple visual styles to accommodate different design preferences:

| Badge Type | Regular | Flat | Flat Alternative |
|------------|---------|------|------------------|
| Awesome | `https://awesome.re/badge.svg` | `https://awesome.re/badge-flat.svg` | `https://awesome.re/badge-flat2.svg` |
| Mentioned | `https://awesome.re/mentioned-badge.svg` | `https://awesome.re/mentioned-badge-flat.svg` | N/A |

### Markdown Implementation Patterns

```markdown
# Awesome Badge Implementation
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)

# Mentioned Badge Template
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge-flat.svg)](https://github.com/<INSERT LIST URL>)

# Mentioned Badge Example
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

Sources: [awesome.md:21-25](), [awesome.md:40-49]()

---

# Page: Badge Usage Guidelines

# Badge Usage Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [awesome.md](awesome.md)

</details>



This document provides technical specifications and implementation guidelines for using badges in the awesome ecosystem. It covers proper integration, display requirements, and linking protocols for both awesome list badges and mentioned badges.

For information about badge asset specifications and design files, see [Badge Assets](#4.2). For overall badge system architecture, see [Badge System](#4).

## Badge Types and Purpose

The awesome ecosystem provides two distinct badge types, each serving different roles in the community recognition system:

| Badge Type | Target Audience | Purpose | Visual Variants |
|------------|----------------|---------|-----------------|
| Awesome Badge | Awesome list maintainers | Identifies curated awesome lists | 3 variants (regular, flat, flat2) |
| Mentioned Badge | Project maintainers | Shows featured status in awesome lists | 2 variants (regular, flat) |

### Badge Type Usage Diagram

```mermaid
graph TB
    subgraph "Badge Ecosystem"
        ListMaintainer["List Maintainer"]
        ProjectMaintainer["Project Maintainer"]
        
        subgraph "Badge Types"
            AwesomeBadge["Awesome Badge<br/>badge.svg"]
            MentionedBadge["Mentioned Badge<br/>mentioned-badge.svg"]
        end
        
        subgraph "Target Repositories"
            AwesomeList["Awesome List Repository<br/>e.g., awesome-nodejs"]
            FeaturedProject["Featured Project<br/>e.g., chalk/chalk"]
        end
    end
    
    ListMaintainer --> AwesomeBadge
    AwesomeBadge --> AwesomeList
    
    ProjectMaintainer --> MentionedBadge
    MentionedBadge --> FeaturedProject
    
    AwesomeList -.->|"features"| FeaturedProject
```

**Sources:** [awesome.md:11-53]()

## Awesome Badge Implementation

### Badge Variants and URLs

The awesome badge is available in three visual variants, each hosted at `awesome.re`:

| Variant | URL | Use Case |
|---------|-----|----------|
| Regular | `https://awesome.re/badge.svg` | Standard implementation |
| Flat | `https://awesome.re/badge-flat.svg` | Flat design preference |
| Flat2 | `https://awesome.re/badge-flat2.svg` | Alternative flat design |

### Markdown Implementation

All awesome badges must link to `https://awesome.re` and use the following markdown syntax:

```markdown
[![Awesome](https://awesome.re/badge.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat.svg)](https://awesome.re)
[![Awesome](https://awesome.re/badge-flat2.svg)](https://awesome.re)
```

### Placement Requirements

The awesome badge must be positioned at the top of the README file, immediately adjacent to the list title. Reference implementation can be found in the [awesome-nodejs](https://github.com/sindresorhus/awesome-nodejs) repository.

### Usage Permissions

- ✅ Awesome lists included in the main directory
- ✅ Awesome lists not included in the main directory  
- ✅ Private awesome lists
- ❌ Modified or altered badge variants

**Sources:** [awesome.md:11-29]()

## Mentioned Badge Implementation

### Badge Purpose and Scope

The mentioned badge is designed exclusively for projects that are featured within awesome lists. It serves as a recognition mechanism for projects that have achieved curation standards.

**Critical Restriction:** Mentioned badges are not for awesome lists themselves - only for projects featured within those lists.

### Badge Variants and URLs

| Variant | URL | 
|---------|-----|
| Regular | `https://awesome.re/mentioned-badge.svg` |
| Flat | `https://awesome.re/mentioned-badge-flat.svg` |

### Template Implementation

Mentioned badges require placeholder substitution for proper implementation:

```markdown
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge.svg)](https://github.com/<INSERT LIST URL>)
[![Mentioned in Awesome <INSERT LIST NAME>](https://awesome.re/mentioned-badge-flat.svg)](https://github.com/<INSERT LIST URL>)
```

### Concrete Implementation Example

For a project featured in awesome-nodejs:

```markdown
[![Mentioned in Awesome Node.js](https://awesome.re/mentioned-badge.svg)](https://github.com/sindresorhus/awesome-nodejs)
```

### Mentioned Badge Integration Flow

```mermaid
sequenceDiagram
    participant AL as "Awesome List"
    participant P as "Project"
    participant LM as "List Maintainer"
    participant PM as "Project Maintainer"
    
    Note over AL,PM: Mentioned Badge Integration Process
    
    AL->>P: Features project in curated list
    LM->>PM: Encourages badge adoption
    PM->>PM: Implements mentioned badge
    PM->>P: Adds badge to project README
    P->>AL: Links back to awesome list
    
    Note over P: Badge shows:<br/>"Mentioned in Awesome [LIST]"<br/>Links to specific awesome list
```

**Sources:** [awesome.md:31-53]()

## Badge Modification Restrictions

Both awesome and mentioned badges are subject to strict modification policies:

### Prohibited Modifications
- Altering badge appearance or styling
- Changing badge dimensions or proportions  
- Modifying badge text or iconography
- Using custom colors or themes
- Hosting badges on alternative domains

### Enforcement
Badge integrity is maintained through community oversight and automated validation systems documented in [Automated Validation](#3.3).

**Sources:** [awesome.md:29,53]()

## Implementation Verification

### Validation Checklist

| Component | Awesome Badge | Mentioned Badge |
|-----------|---------------|-----------------|
| Correct URL | `awesome.re/badge*.svg` | `awesome.re/mentioned-badge*.svg` |
| Proper linking | Links to `awesome.re` | Links to specific awesome list |
| Placement | Top of README, next to title | Project README (flexible) |
| Placeholder completion | N/A | List name and URL filled |
| Target validity | Must be awesome list | Must be featured project |

### Badge URL Structure Analysis

```mermaid
graph LR
    subgraph "awesome.re Domain"
        Domain["awesome.re"]
        
        subgraph "Awesome Badge Paths"
            BadgeRegular["badge.svg"]
            BadgeFlat["badge-flat.svg"] 
            BadgeFlat2["badge-flat2.svg"]
        end
        
        subgraph "Mentioned Badge Paths"
            MentionedRegular["mentioned-badge.svg"]
            MentionedFlat["mentioned-badge-flat.svg"]
        end
    end
    
    subgraph "Link Targets"
        AwesomeRe["awesome.re<br/>(for awesome badges)"]
        GithubList["github.com/user/awesome-list<br/>(for mentioned badges)"]
    end
    
    Domain --> BadgeRegular
    Domain --> BadgeFlat
    Domain --> BadgeFlat2
    Domain --> MentionedRegular
    Domain --> MentionedFlat
    
    BadgeRegular --> AwesomeRe
    BadgeFlat --> AwesomeRe
    BadgeFlat2 --> AwesomeRe
    
    MentionedRegular --> GithubList
    MentionedFlat --> GithubList
```

**Sources:** [awesome.md:15-24,35-42]()

---

# Page: Badge Assets and Variants

# Badge Assets and Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/badge-flat.svg](media/badge-flat.svg)
- [media/badge-flat2.svg](media/badge-flat2.svg)
- [media/badge.ai](media/badge.ai)
- [media/badge.svg](media/badge.svg)
- [media/mentioned-badge-flat.svg](media/mentioned-badge-flat.svg)
- [media/mentioned-badge.sketch](media/mentioned-badge.sketch)
- [media/mentioned-badge.svg](media/mentioned-badge.svg)

</details>



This document catalogs all visual badge assets in the Awesome repository, including the three Awesome badge variants and two Mentioned badge variants. It provides technical specifications, file locations, and design details for each badge type.

For badge usage rules and placement guidelines, see [Badge Usage Guidelines](#4.1). For logo assets and brand specifications, see [Logo and Brand Assets](#4.3).

## Badge Types and Variants

The Awesome badge system consists of two badge types, each with multiple visual variants:

- **Awesome Badges**: Display "awesome" text with the Awesome logo, used by awesome lists themselves
- **Mentioned Badges**: Display "Mentioned in an Awesome list" text, used by projects featured in awesome lists

```mermaid
graph TB
    subgraph "Awesome Badge Variants"
        AB1["media/badge.svg<br/>Regular variant<br/>110x20px"]
        AB2["media/badge-flat.svg<br/>Flat variant<br/>110x20px"]
        AB3["media/badge-flat2.svg<br/>Flat2 variant<br/>86x20px"]
    end
    
    subgraph "Mentioned Badge Variants"
        MB1["media/mentioned-badge.svg<br/>Regular variant<br/>110x20px"]
        MB2["media/mentioned-badge-flat.svg<br/>Flat variant<br/>110x20px"]
    end
    
    subgraph "Source Files"
        SRC["media/mentioned-badge.sketch<br/>Sketch source file"]
    end
    
    SRC -.->|"design source"| MB1
    SRC -.->|"design source"| MB2
```

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2](), [media/badge-flat2.svg:1-2](), [media/mentioned-badge.svg:1-1](), [media/mentioned-badge-flat.svg:1-1](), [media/mentioned-badge.sketch:1-97]()

## Awesome Badge Variants

The Awesome badge displays the word "awesome" alongside the Awesome logo. Three visual variants are available with different rendering complexities and dimensions.

### Variant Comparison Table

| Variant | File Path | Dimensions | Colors (Left/Right) | Rendering Complexity | Use Case |
|---------|-----------|------------|---------------------|---------------------|----------|
| Regular | `media/badge.svg` | 110×20px | #CCA6C4 / #494368 | High (masks, filters, gradients) | Default badge with rich visual effects |
| Flat | `media/badge-flat.svg` | 110×20px | #CCA6C4 / #494368 | Low (simple paths) | Simplified badge without effects |
| Flat2 | `media/badge-flat2.svg` | 86×20px | #fc60a8 / #494368 | Minimal (embedded SVG) | Compact badge with primary brand color |

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2](), [media/badge-flat2.svg:1-2]()

### Regular Variant (badge.svg)

The default Awesome badge with full visual effects.

**Technical Specifications:**
- **Dimensions**: 110×20 pixels
- **Structure**: Uses SVG mask (`id="b"`) and filter (`id="a"`) for advanced rendering
- **Color scheme**:
  - Left section: `#CCA6C4` (light purple)
  - Right section: `#494368` (dark purple)
  - Logo primary: `#DDA4CA`
  - Logo accent: `#261120`
- **Effects**: Linear gradient overlay for subtle shine effect
- **Typography**: Sans-serif font stack (`-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif`)

```mermaid
graph LR
    SVG["media/badge.svg"]
    
    SVG --> MASK["Mask element<br/>id='b'"]
    SVG --> FILTER["Filter element<br/>id='a'"]
    SVG --> GRADIENT["LinearGradient<br/>id='c'"]
    SVG --> LOGO["Logo paths<br/>fill=#DDA4CA<br/>fill=#261120"]
    SVG --> TEXT["Text 'awesome'<br/>fill=#FFF"]
    
    MASK --> BG1["Left rect<br/>#CCA6C4<br/>0,0 34x20"]
    MASK --> BG2["Right rect<br/>#494368<br/>34,0 77x20"]
    
    GRADIENT --> OVERLAY["Shine overlay<br/>0,0 111x20"]
```

**Sources:** [media/badge.svg:1-2]()

### Flat Variant (badge-flat.svg)

A simplified version without complex SVG effects.

**Technical Specifications:**
- **Dimensions**: 110×20 pixels
- **Structure**: Simple path-based rendering, no masks or filters
- **Color scheme**: Identical to regular variant
- **Effects**: None (flat rendering)
- **Typography**: Same font stack as regular variant
- **File size**: Smaller than regular variant due to simplified structure

**Structural differences from regular:**
- No `<mask>` element
- No `<filter>` element
- Direct path rendering instead of masked composition
- Logo rendered with simple `<path>` elements at lines [media/badge-flat.svg:1]()

**Sources:** [media/badge-flat.svg:1-2]()

### Flat2 Variant (badge-flat2.svg)

The most compact variant with minimal rendering overhead.

**Technical Specifications:**
- **Dimensions**: 86×20 pixels (24px narrower than other variants)
- **Structure**: Minimal SVG with embedded logo viewBox
- **Color scheme**:
  - Left section: `#fc60a8` (primary brand pink - different from other variants!)
  - Right section: `#494368` (dark purple - consistent)
- **Logo rendering**: Embedded as nested SVG with `viewBox="0 0 154.8 80.1"` scaled to 14px width
- **Typography**: Same font stack, scaled for compact layout

**Key differences:**
- Uses primary brand color `#fc60a8` instead of lighter purple
- Logo embedded as `<svg viewBox>` element at [media/badge-flat2.svg:1]()
- Significantly narrower width for space-constrained contexts

**Sources:** [media/badge-flat2.svg:1-2]()

## Mentioned Badge Variants

The Mentioned badge displays "Mentioned in an Awesome list" text for projects featured in awesome lists. Two variants are available.

### Variant Comparison Table

| Variant | File Path | Dimensions | Shadow Effects | Text Rendering |
|---------|-----------|------------|----------------|----------------|
| Regular | `media/mentioned-badge.svg` | 110×20px | Yes (drop shadow with blur) | Path definitions with text elements |
| Flat | `media/mentioned-badge-flat.svg` | 110×20px | No | Path definitions with text elements |

**Sources:** [media/mentioned-badge.svg:1-1](), [media/mentioned-badge-flat.svg:1-1]()

### Regular Variant (mentioned-badge.svg)

The default Mentioned badge with shadow effects.

**Technical Specifications:**
- **Dimensions**: 110×20 pixels
- **Title attribute**: "Mentioned in an Awesome list"
- **Structure**: Complex SVG with multiple path definitions in `<defs>` section
- **Color scheme**:
  - Left section: `#CCA6C4`
  - Right section: `#494368`
  - Logo colors: `#DDA4CA` and `#261120`
- **Text rendering**: Uses path definitions (ids `a` and `e`) for precise text rendering
- **Shadow effect**: 
  - Filter `id="d"` with `feOffset dy=".2"` and `feGaussianBlur stdDeviation=".1"`
  - Applied to text elements for depth

```mermaid
graph TB
    SVG["media/mentioned-badge.svg"]
    
    SVG --> DEFS["Defs section"]
    SVG --> MASK["Mask id='b'"]
    SVG --> CONTENT["Visual content"]
    
    DEFS --> PATH_A["Path id='a'<br/>Text 'Mentioned...' outline"]
    DEFS --> PATH_E["Path id='e'<br/>Duplicate text outline"]
    DEFS --> FILTER_D["Filter id='d'<br/>Shadow effect"]
    DEFS --> GRAD_C["LinearGradient id='c'<br/>Shine overlay"]
    
    CONTENT --> LOGO_PATHS["Logo group<br/>nonzero fill-rule"]
    CONTENT --> TEXT_PATHS["Text paths<br/>'awesome' word"]
    CONTENT --> USE_E["use xlink:href='#e'<br/>with filter='url(#d)'"]
```

**Sources:** [media/mentioned-badge.svg:1-1]()

### Flat Variant (mentioned-badge-flat.svg)

Simplified version without shadow effects.

**Technical Specifications:**
- **Dimensions**: 110×20 pixels
- **Structure**: Similar to regular but without filter effects
- **Color scheme**: Identical to regular variant
- **Effects**: No shadow (flat rendering)
- **Rendering**: Direct path rendering without filter references

**Structural differences from regular:**
- No shadow filter definition at [media/mentioned-badge-flat.svg:1-1]()
- Simplified defs section
- Text paths rendered without `feOffset` or `feGaussianBlur`
- Smaller file size due to removed filter complexity

**Sources:** [media/mentioned-badge-flat.svg:1-1]()

## File Structure and Organization

All badge assets are located in the `media/` directory at the repository root.

```mermaid
graph TB
    ROOT["Repository Root"]
    MEDIA["media/<br/>Badge assets directory"]
    
    ROOT --> MEDIA
    
    MEDIA --> AB_REG["badge.svg<br/>Regular awesome badge<br/>1.05 importance"]
    MEDIA --> AB_FLAT["badge-flat.svg<br/>Flat awesome badge<br/>1.14 importance"]
    MEDIA --> AB_FLAT2["badge-flat2.svg<br/>Flat2 awesome badge<br/>2.31 importance"]
    
    MEDIA --> MB_REG["mentioned-badge.svg<br/>Regular mentioned badge<br/>1.14 importance"]
    MEDIA --> MB_FLAT["mentioned-badge-flat.svg<br/>Flat mentioned badge<br/>1.14 importance"]
    
    MEDIA --> SOURCE["mentioned-badge.sketch<br/>Sketch source file<br/>1.14 importance"]
```

**Importance scores** indicate edit frequency, with `badge-flat2.svg` being the most frequently updated (2.31).

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2](), [media/badge-flat2.svg:1-2](), [media/mentioned-badge.svg:1-1](), [media/mentioned-badge-flat.svg:1-1](), [media/mentioned-badge.sketch:1-97]()

## Design Specifications

### Color Palette

| Color Code | Usage | Variant Availability |
|------------|-------|---------------------|
| `#fc60a8` | Primary brand pink (left section) | badge-flat2.svg only |
| `#CCA6C4` | Light purple (left section) | All except badge-flat2.svg |
| `#494368` | Dark purple (right section) | All variants |
| `#DDA4CA` | Logo primary fill | All variants |
| `#261120` | Logo accent fill | All variants |
| `#FFF` | Text fill | All variants |

**Note**: The `badge-flat2.svg` variant uses the primary brand color `#fc60a8` which is also documented in the logo specifications (see [Logo and Brand Assets](#4.3)).

**Sources:** [media/badge.svg:1-2](), [media/badge-flat2.svg:1-2]()

### Typography Specifications

**Font stack** (used across all variants):
```
-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif
```

**Text properties:**
- Font size: 110 (SVG units)
- Fill: `#FFF` (white)
- Text anchor: middle
- Encoding: UTF-8

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2]()

### Logo Rendering

The Awesome logo (crown/mustache icon) is rendered differently across variants:

**Regular and Flat variants:**
- Multiple path elements with explicit coordinates
- Logo dimensions: Approximately 18px wide × 10px tall
- Positioned at left edge of badge
- Two-color rendering: `#DDA4CA` (primary) and `#261120` (accent)

**Flat2 variant:**
- Embedded SVG with `viewBox="0 0 154.8 80.1"`
- Scaled to 14px width via `width="14"` attribute
- Single path element defining crown shape at [media/badge-flat2.svg:1]()
- Position: 5px offset from left edge

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2](), [media/badge-flat2.svg:1-2]()

## Source Files

### Sketch Source File

The `media/mentioned-badge.sketch` file is a binary Sketch design file containing the master design for the Mentioned badge variants.

**File details:**
- Format: Sketch application format (binary)
- Contents: Design artboards, layers, and export settings for mentioned badges
- Size: Compressed archive format (note ZIP-like structure at [media/mentioned-badge.sketch:1-97]())
- Usage: Source of truth for Mentioned badge designs

**Editing workflow:**
1. Open `mentioned-badge.sketch` in Sketch application
2. Modify design elements
3. Export to `mentioned-badge.svg` and `mentioned-badge-flat.svg`
4. Commit both Sketch source and exported SVG files

**Note**: No Sketch source file exists for Awesome badge variants, suggesting they are maintained directly as SVG files or derived from logo sources.

**Sources:** [media/mentioned-badge.sketch:1-97]()

## Variant Selection Guide

| Use Case | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| GitHub README with rich rendering support | `badge.svg` or `mentioned-badge.svg` | Full visual effects render correctly |
| Markdown renderers with limited SVG support | `badge-flat.svg` or `mentioned-badge-flat.svg` | Simpler rendering requirements |
| Space-constrained layouts | `badge-flat2.svg` | Narrower width (86px vs 110px) |
| Consistent brand color display | `badge-flat2.svg` | Uses primary brand pink `#fc60a8` |
| Documentation with shadow effects | `mentioned-badge.svg` | Drop shadow adds depth |
| Print or high-contrast contexts | Flat variants | No transparency or effect dependencies |

**Sources:** [media/badge.svg:1-2](), [media/badge-flat.svg:1-2](), [media/badge-flat2.svg:1-2](), [media/mentioned-badge.svg:1-1](), [media/mentioned-badge-flat.svg:1-1]()

---

# Page: Logo and Brand Assets

# Logo and Brand Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [media/logo.ai](media/logo.ai)
- [media/logo.png](media/logo.png)
- [media/logo.svg](media/logo.svg)
- [media/readme.md](media/readme.md)

</details>



This document specifies the visual identity assets for the Awesome project, including logo files, color palette, and typography specifications. These assets establish the visual brand across the main repository and all external awesome lists in the ecosystem.

For badge usage and variants, see [Badge Assets and Variants](#4.2). For badge placement and modification rules, see [Badge Usage Guidelines](#4.1).

## Overview

The Awesome logo system consists of source design files and multiple export formats optimized for different use cases. All logo assets are stored in the `media/` directory and are freely available for modification and use.

## Asset Inventory

The repository provides logo assets in three formats:

| Format | File Path | Purpose |
|--------|-----------|---------|
| Adobe Illustrator | `media/logo.ai` | Editable source file for design modifications |
| SVG | `media/logo.svg` | Vector format for web and scalable applications |
| PNG | `media/logo.png` | Raster format (1000×700px) for general use |

**Sources:** [media/readme.md:1-10](), [media/logo.ai:1-139](), [media/logo.svg:1-1](), [media/logo.png:1-13]()

### File Format Specifications

```mermaid
graph TB
    SourceFile["media/logo.ai<br/>(Adobe Illustrator CC 2014)<br/>1000×700px artboard"]
    SVGExport["media/logo.svg<br/>(Scalable Vector)<br/>ViewBox: -178.3 -167.1 1000 700"]
    PNGExport["media/logo.png<br/>(Raster Image)<br/>1000×700px, RGB color"]
    
    SourceFile -->|"Export"| SVGExport
    SourceFile -->|"Export"| PNGExport
    
    SVGExport -->|"Web usage<br/>Infinite scaling"| WebContext["Web Applications"]
    PNGExport -->|"Raster contexts<br/>Fixed dimensions"| PrintContext["Documentation/Print"]
```

**Sources:** [media/logo.ai:17-37](), [media/logo.svg:1-1]()

## Color Palette

The Awesome brand uses a two-color palette with specific hexadecimal values:

| Color Role | Hex Value | RGB Equivalent | Usage Context |
|------------|-----------|----------------|---------------|
| Primary | `#fc60a8` | rgb(252, 96, 168) | Logo accent, vibrant pink |
| Secondary | `#494368` | rgb(73, 67, 104) | Logo text, dark purple-gray |

**Sources:** [media/readme.md:5-6]()

### Color Implementation

The SVG logo file implements the color palette through path fill attributes:

```mermaid
graph LR
    PrimaryColor["Primary Color<br/>#fc60a8"]
    SecondaryColor["Secondary Color<br/>#494368"]
    
    PrimaryColor -->|"fill attribute"| IconPath["SVG Path:<br/>Logo icon/symbol"]
    SecondaryColor -->|"fill attribute"| TextPath["SVG Path:<br/>'AWESOME' text"]
```

The primary color (`#fc60a8`) fills the logo icon/symbol, while the secondary color (`#494368`) fills the "AWESOME" text component.

**Sources:** [media/logo.svg:1-1]()

## Typography

The Awesome logotype uses the **Orbitron** font family:

| Property | Value |
|----------|-------|
| Font Family | Orbitron |
| Source | Google Fonts |
| URL | https://fonts.google.com/specimen/Orbitron |

Orbitron is a geometric sans-serif typeface designed for display purposes, providing a modern, technical aesthetic consistent with the project's software development focus.

**Sources:** [media/readme.md:7](), [media/logo.ai:69]()

## Source File Metadata

The Adobe Illustrator source file contains embedded metadata:

```mermaid
graph TB
    AIFile["media/logo.ai"]
    
    AIFile --> Creator["Creator:<br/>Sindre Sorhus"]
    AIFile --> Title["Title:<br/>'awesome logo'"]
    AIFile --> Font["Font Note:<br/>'Orbitron'"]
    AIFile --> URL["Project URL:<br/>github.com/sindresorhus/awesome"]
    AIFile --> Created["Created:<br/>2015-05-23"]
    AIFile --> Modified["Modified:<br/>2015-06-27"]
```

**Sources:** [media/logo.ai:59-78]()

## Technical Dimensions

### SVG ViewBox Configuration

The SVG logo uses a viewBox coordinate system to ensure proper scaling:

```
viewBox="-178.3 -167.1 1000 700"
```

This defines:
- X origin: -178.3
- Y origin: -167.1
- Width: 1000 units
- Height: 700 units

The negative origin values indicate that the logo artwork extends beyond the conventional top-left origin point, centering the composition within the viewBox.

**Sources:** [media/logo.svg:1-1]()

### Adobe Illustrator Artboard

The source `.ai` file specifies:
- Canvas size: 1000×700 pixels
- Art box: [207.434, 145.865, 792.566, 579.543]
- Bleed box: [0.0, 0.0, 1000.0, 700.0]
- Trim box: [0.0, 0.0, 1000.0, 700.0]

**Sources:** [media/logo.ai:7]()

## Usage Permissions

The logo assets are provided with explicit modification and usage rights:

> "You are free to use and modify the logo for your Awesome list or other usage."

This permission statement indicates that:
- Logo modification is explicitly allowed
- Usage context includes both awesome lists and general purposes
- No restrictive licensing applies to the logo assets themselves

Note: This logo usage permission operates under the broader CC0 public domain dedication that covers the entire repository. See [License and Legal Framework](#5.2) for details on the overall licensing framework.

**Sources:** [media/readme.md:9]()

## File Organization

```mermaid
graph TB
    MediaDir["media/<br/>(directory)"]
    
    MediaDir --> Readme["readme.md<br/>(specifications)"]
    MediaDir --> LogoAI["logo.ai<br/>(source file)"]
    MediaDir --> LogoSVG["logo.svg<br/>(vector export)"]
    MediaDir --> LogoPNG["logo.png<br/>(raster export)"]
    MediaDir --> BadgeFiles["badge-*.svg<br/>(badge variants)"]
    
    Readme -->|"Documents"| ColorSpec["Color palette:<br/>#fc60a8, #494368"]
    Readme -->|"Documents"| FontSpec["Typography:<br/>Orbitron"]
    Readme -->|"Documents"| UsageTerms["Usage permissions"]
```

All logo-related assets are centralized in the `media/` directory alongside badge assets, with `media/readme.md` serving as the authoritative specification document.

**Sources:** [media/readme.md:1-10]()

---

# Page: Technical Configuration

# Technical Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)
- [license](license)

</details>



## Purpose and Scope

This document provides an overview of the repository-level configuration files that support the Awesome project's contribution workflow. These technical configurations standardize development environments, prevent merge conflicts at scale, and establish the legal framework for the curation ecosystem.

This page covers three core configuration files: `.gitattributes`, `.editorconfig`, and `license`. For detailed coverage of Git configuration and the critical union merge strategy, see [Git and Development Environment](#5.1). For comprehensive legal framework documentation, see [License and Legal Framework](#5.2).

## Configuration System Overview

The Awesome repository employs three distinct configuration layers to ensure consistent, scalable, and legally compliant contributions from a distributed community:

| Configuration File | Purpose | Key Technical Feature | Importance Score |
|-------------------|---------|----------------------|------------------|
| `.gitattributes` | Version control behavior | Union merge strategy for `readme.md` prevents conflicts | 3.95 |
| `.editorconfig` | Development environment | Tab-based indentation, LF line endings | 1.10 |
| `license` | Legal framework | CC0 1.0 Universal public domain dedication | 2.35 |

These configurations solve specific scaling problems inherent to a repository with 1000+ external links and frequent concurrent contributions.

Sources: [.gitattributes:1-5](), [.editorconfig:1-9](), [license:1-41]()

## Configuration Integration Architecture

```mermaid
graph TB
    subgraph "Developer Workspace"
        DEV["Developer"]
        EDITOR["Text Editor / IDE"]
        GIT_CLIENT["Git Client"]
    end
    
    subgraph "Repository Configuration"
        EDITORCONFIG[".editorconfig"]
        GITATTRIBUTES[".gitattributes"]
        LICENSE["license"]
    end
    
    subgraph "Version Control Operations"
        COMMIT["git commit"]
        MERGE["git merge"]
        CLONE["git clone"]
    end
    
    subgraph "Contribution Workflow"
        README["readme.md"]
        PR["Pull Request"]
        MAIN["main branch"]
    end
    
    DEV --> EDITOR
    EDITOR -.->|"reads on startup"| EDITORCONFIG
    
    EDITORCONFIG -.->|"enforces indent_style=tab"| EDITOR
    EDITORCONFIG -.->|"enforces end_of_line=lf"| EDITOR
    EDITORCONFIG -.->|"enforces charset=utf-8"| EDITOR
    
    DEV --> GIT_CLIENT
    GIT_CLIENT --> COMMIT
    GIT_CLIENT --> MERGE
    GIT_CLIENT --> CLONE
    
    GITATTRIBUTES -.->|"normalizes to eol=lf"| COMMIT
    GITATTRIBUTES -.->|"applies merge=union"| MERGE
    GITATTRIBUTES -.->|"treats *.ai as binary"| CLONE
    
    COMMIT --> README
    README --> PR
    MERGE -.->|"union strategy prevents conflicts"| README
    PR --> MAIN
    
    LICENSE -.->|"covers all contributions"| README
    LICENSE -.->|"CC0 waiver applies"| MAIN
```

**Configuration Integration Flow**

This diagram illustrates how each configuration file influences different stages of the development and contribution lifecycle. The `.editorconfig` file is read by text editors before code is written, ensuring consistent formatting. The `.gitattributes` file controls Git behavior during commit and merge operations, with special handling for `readme.md`. The `license` file provides legal coverage for all content in the repository.

Sources: [.gitattributes:1-5](), [.editorconfig:1-9](), [license:1-40]()

## Git Attribute Configuration Details

The `.gitattributes` file contains four critical directives that solve specific technical challenges:

```mermaid
graph LR
    subgraph "Line 1: * text=auto eol=lf"
        RULE1["All text files"]
        NORMALIZE1["Normalize to LF"]
        BENEFIT1["Cross-platform consistency"]
    end
    
    subgraph "Line 2: *.ai binary"
        RULE2["Adobe Illustrator files"]
        TREAT2["Treat as binary"]
        BENEFIT2["No diff attempts"]
    end
    
    subgraph "Line 3: readme.md merge=union"
        RULE3["readme.md file"]
        STRATEGY3["Union merge strategy"]
        BENEFIT3["Prevents merge conflicts"]
    end
    
    subgraph "Line 4: linguist-detectable"
        RULE4["repo_linter.sh"]
        EXCLUDE4["Exclude from language stats"]
        BENEFIT4["Accurate repository metrics"]
    end
    
    RULE1 --> NORMALIZE1 --> BENEFIT1
    RULE2 --> TREAT2 --> BENEFIT2
    RULE3 --> STRATEGY3 --> BENEFIT3
    RULE4 --> EXCLUDE4 --> BENEFIT4
```

**Git Attribute Directive Breakdown**

Each line in `.gitattributes` addresses a specific technical requirement. The most critical is line 3, which applies a union merge strategy to `readme.md`. This strategy automatically accepts both sides of a merge conflict by concatenating changes, which is safe for the list-based structure of the main index file.

Sources: [.gitattributes:1-4]()

### Critical Merge Strategy

The `merge=union` directive on line 3 is architecturally significant. With 1000+ lists and frequent pull requests, standard three-way merging would create constant conflicts when multiple contributors modify different sections of `readme.md` simultaneously. The union strategy solves this by:

1. Accepting all additions from both branches
2. Preserving the relative ordering of each branch's changes
3. Eliminating the need for manual conflict resolution

This works because `readme.md` is an append-mostly data structure where new list entries are added to categorical sections, and concurrent modifications rarely affect the same line ranges.

Sources: [.gitattributes:3]()

## Editor Configuration Standardization

The `.editorconfig` file enforces consistent coding style across all contributors, regardless of their IDE or text editor:

| Property | Value | Effect |
|----------|-------|--------|
| `indent_style` | `tab` | All indentation uses tab characters |
| `end_of_line` | `lf` | Unix-style line endings (matches `.gitattributes`) |
| `charset` | `utf-8` | UTF-8 encoding for Unicode support |
| `trim_trailing_whitespace` | `true` | Removes whitespace at line ends |
| `insert_final_newline` | `true` | Ensures POSIX-compliant text files |

The `[*]` selector on line 3 applies these rules to all files in the repository. Editors like VSCode, IntelliJ IDEA, and Vim with the EditorConfig plugin automatically detect and apply these settings.

Sources: [.editorconfig:1-9]()

## License Framework

The repository uses the CC0 1.0 Universal license, which is a public domain dedication rather than a traditional copyright license. This choice is deliberate for a curation project:

```mermaid
graph TD
    AFFIRMER["Affirmer (Repository Owner)"]
    WORK["Work (Curated List Content)"]
    WAIVER["Copyright Waiver"]
    FALLBACK["Public License Fallback"]
    PUBLIC["Public Domain / Commons"]
    
    AFFIRMER -->|"creates"| WORK
    AFFIRMER -->|"voluntarily applies"| WAIVER
    WAIVER -->|"waives Copyright and Related Rights"| WORK
    WORK -->|"enters"| PUBLIC
    
    WAIVER -.->|"if legally invalid"| FALLBACK
    FALLBACK -.->|"grants royalty-free license"| WORK
    
    PUBLIC -->|"anyone can use"| USE1["Commercial Use"]
    PUBLIC -->|"anyone can use"| USE2["Modification"]
    PUBLIC -->|"anyone can use"| USE3["Distribution"]
    PUBLIC -->|"anyone can use"| USE4["Private Use"]
```

**CC0 Waiver and Fallback Mechanism**

The CC0 license operates as a two-stage mechanism. The primary approach is a complete waiver of copyright (lines 11-26 in `license`), which attempts to place the work directly into the public domain. If the waiver is invalid in certain jurisdictions, a fallback public license grants all the same permissions (lines 27-28).

Sources: [license:1-40]()

### License Scope and Limitations

The CC0 license covers the curated content in `readme.md` and documentation files, but explicitly does **not** cover:

- Trademark rights (the "Awesome" brand)
- Patent rights
- Moral rights in jurisdictions that recognize them

These exclusions are specified in [license:32-38](). The license ensures that anyone can fork, modify, redistribute, or commercially use the Awesome index without restriction, while protecting the brand identity.

Sources: [license:30-38]()

## Configuration File Relationships

| Configuration | Applies To | Scope | Enforcement Mechanism |
|--------------|-----------|-------|----------------------|
| `.gitattributes` | Git operations | Repository-wide | Git client built-in |
| `.editorconfig` | Editor behavior | Repository-wide | Editor plugin |
| `license` | Legal rights | All repository content | Legal framework |

The `.gitattributes` and `.editorconfig` files both enforce `eol=lf` (line ending normalization), providing defense-in-depth for cross-platform consistency. This redundancy ensures that even if a contributor's editor doesn't support EditorConfig, Git will normalize line endings on commit.

Sources: [.gitattributes:1](), [.editorconfig:5]()

## Configuration Dependencies

```mermaid
graph TB
    GIT["Git 2.x"]
    EDITOR_PLUGIN["EditorConfig Plugin"]
    LEGAL["Creative Commons Framework"]
    
    GITATTRIBUTES[".gitattributes"]
    EDITORCONFIG[".editorconfig"]
    LICENSE["license"]
    
    GITATTRIBUTES -.->|"requires"| GIT
    EDITORCONFIG -.->|"requires"| EDITOR_PLUGIN
    LICENSE -.->|"references"| LEGAL
    
    GIT -->|"provides eol normalization"| FEATURE1["text=auto"]
    GIT -->|"provides binary detection"| FEATURE2["*.ai binary"]
    GIT -->|"provides merge strategies"| FEATURE3["merge=union"]
    GIT -->|"provides linguist attributes"| FEATURE4["-linguist-detectable"]
    
    EDITOR_PLUGIN -->|"reads root=true"| EDITORCONFIG
    EDITOR_PLUGIN -->|"applies [*] rules"| EDITORCONFIG
    
    LEGAL -->|"defines CC0 1.0 terms"| LICENSE
    LEGAL -->|"hosted at"| URL["creativecommons.org/publicdomain/zero/1.0"]
```

**External Dependencies for Configuration System**

Each configuration file depends on external systems for implementation. The `.gitattributes` file relies on Git's built-in attribute system (available since Git 1.7.2). The `.editorconfig` file requires editor support either natively or via plugin. The `license` file references the canonical CC0 1.0 specification hosted by Creative Commons (line 40).

Sources: [.gitattributes:1-4](), [.editorconfig:1-9](), [license:40]()

## Technical Implementation Summary

The three configuration files form a minimal but complete technical foundation:

1. **`.gitattributes`** (3.95 importance): Solves merge conflicts through `merge=union` strategy, normalizes line endings, and handles binary files. Critical for scaling to 1000+ list entries.

2. **`.editorconfig`** (1.10 importance): Enforces consistent code style across diverse contributor environments. Works with 20+ major editors and IDEs.

3. **`license`** (2.35 importance): Provides legal certainty through public domain dedication with patent/trademark exclusions. Enables unrestricted reuse.

For detailed configuration directives and implementation specifics, see [Git and Development Environment](#5.1). For legal framework details and licensing implications, see [License and Legal Framework](#5.2).

Sources: [.gitattributes:1-5](), [.editorconfig:1-9](), [license:1-41]()

---

# Page: Git and Development Environment

# Git and Development Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.editorconfig](.editorconfig)
- [.gitattributes](.gitattributes)

</details>



This document covers the technical repository configuration that ensures consistency across the awesome ecosystem with 1000+ external lists and frequent concurrent contributions. It details the Git attributes and editor settings that maintain uniform file handling, line endings, and code formatting standards across all contributors and development environments.

For information about automated quality validation, see [Automated Validation](#3.3). For licensing configuration details, see [Licensing](#5.2).

## Configuration Files Overview

The repository uses two primary configuration files to maintain consistency across different development environments and Git operations.

### Configuration Files and Git Attributes

```mermaid
graph TB
    subgraph "Repository Root Files"
        GITATTR[".gitattributes<br/>importance: 3.95"]
        EDITOR[".editorconfig<br/>importance: 1.10"]
    end
    
    subgraph "Git Attributes Settings"
        MERGE["readme.md merge=union"]
        EOL["* text=auto eol=lf"]
        BINARY["*.ai binary"]
        LINGUIST["repo_linter.sh -linguist-detectable"]
    end
    
    subgraph "EditorConfig Settings"
        INDENT["indent_style = tab"]
        CHARSET["charset = utf-8"]
        WHITESPACE["trim_trailing_whitespace = true"]
        NEWLINE["insert_final_newline = true"]
        EOL_EDITOR["end_of_line = lf"]
    end
    
    GITATTR --> MERGE
    GITATTR --> EOL
    GITATTR --> BINARY
    GITATTR --> LINGUIST
    
    EDITOR --> INDENT
    EDITOR --> CHARSET
    EDITOR --> WHITESPACE
    EDITOR --> NEWLINE
    EDITOR --> EOL_EDITOR
```

Sources: [.gitattributes:1-5](), [.editorconfig:1-9]()

## Git Attributes Configuration

The `.gitattributes` file defines how Git handles different file types and operations within the repository.

### Line Ending Normalization

The global text handling rule ensures consistent line endings across platforms:

| Configuration | Value | Purpose |
|---------------|-------|---------|
| `* text=auto eol=lf` | Auto-detect text files, force LF endings | Cross-platform consistency |

This setting automatically detects text files and normalizes them to use Unix-style line feeds (LF), preventing Windows CRLF line ending issues that could affect the readme.md file and contribution workflow.

### Binary File Handling

Specific file types are marked as binary to prevent Git from attempting text operations:

| File Pattern | Attribute | Purpose |
|--------------|-----------|---------|
| `*.ai` | `binary` | Adobe Illustrator files for badge assets |

### Union Merge Strategy for Scale

The main directory file uses a union merge strategy to prevent conflicts at scale:

```mermaid
graph TB
    subgraph "Scale Challenge"
        SCALE["1000+ lists in readme.md"]
        CONCURRENT["Multiple concurrent PRs"]
        PROBLEM["Merge conflicts in same file"]
    end
    
    subgraph "Git Attributes Solution"
        GITATTR_LINE["readme.md merge=union"]
        UNION_DRIVER["Git union merge driver"]
    end
    
    subgraph "Merge Scenarios"
        PR1["PR #1: Add awesome-nodejs<br/>Line 245"]
        PR2["PR #2: Add awesome-python<br/>Line 312"]
        PR3["PR #3: Add awesome-react<br/>Line 189"]
    end
    
    subgraph "Resolution"
        AUTO_MERGE["Automatic merge:<br/>All 3 entries included"]
        NO_CONFLICT["No manual conflict resolution"]
        MAINTAINER["Maintainer: merge without conflicts"]
    end
    
    SCALE --> PROBLEM
    CONCURRENT --> PROBLEM
    
    PROBLEM --> GITATTR_LINE
    GITATTR_LINE --> UNION_DRIVER
    
    PR1 --> UNION_DRIVER
    PR2 --> UNION_DRIVER
    PR3 --> UNION_DRIVER
    
    UNION_DRIVER --> AUTO_MERGE
    AUTO_MERGE --> NO_CONFLICT
    NO_CONFLICT --> MAINTAINER
```

The `readme.md merge=union` directive at [.gitattributes:3]() is critical infrastructure for scaling. Without it, the frequent addition of new awesome lists to the central index would create constant merge conflicts requiring manual resolution. The union merge driver automatically combines both versions of conflicting changes, making it possible for maintainers to merge multiple PRs that all modify `readme.md` without encountering conflicts.

This is an elegant technical solution to a fundamental scaling challenge: the repository acts as an index to 1000+ lists with frequent concurrent contributions. The union strategy works because new list additions are typically appended to different sections of the file, so combining both versions produces correct results.

### Language Detection Exclusion

The repository excludes specific scripts from GitHub's language statistics:

| File | Attribute | Purpose |
|------|-----------|---------|
| `.github/workflows/repo_linter.sh` | `-linguist-detectable` | Exclude automation scripts from language detection |

Sources: [.gitattributes:1-5]()

## Editor Configuration

The `.editorconfig` file standardizes code formatting across different editors and IDEs used by contributors.

### Global Editor Settings and File Mapping

```mermaid
graph TB
    subgraph "EditorConfig Structure"
        ROOT["root = true<br/>line 1"]
        WILDCARD["[*]<br/>line 3"]
    end
    
    subgraph "Rules from .editorconfig:4-8"
        INDENT["indent_style = tab"]
        EOL_RULE["end_of_line = lf"]
        CHARSET["charset = utf-8"]
        TRIM["trim_trailing_whitespace = true"]
        FINAL["insert_final_newline = true"]
    end
    
    subgraph "Applied To Repository Files"
        README_MD["readme.md<br/>1000+ list entries"]
        CONTRIB_MD["contributing.md"]
        AWESOME_MD["awesome.md"]
        CREATE_MD["create-list.md"]
        PRTEMPLATE["pull_request_template.md"]
    end
    
    ROOT --> WILDCARD
    WILDCARD --> INDENT
    WILDCARD --> EOL_RULE
    WILDCARD --> CHARSET
    WILDCARD --> TRIM
    WILDCARD --> FINAL
    
    INDENT --> README_MD
    EOL_RULE --> README_MD
    CHARSET --> README_MD
    TRIM --> README_MD
    FINAL --> README_MD
    
    INDENT --> CONTRIB_MD
    INDENT --> AWESOME_MD
    INDENT --> CREATE_MD
    INDENT --> PRTEMPLATE
```
</thinking>

## Configuration Integration

The two configuration files work together to create a consistent development environment that supports the awesome ecosystem's quality standards.

### Cross-Configuration Consistency

```mermaid
graph TB
    subgraph "File Level"
        GITATTR_EOL[".gitattributes: eol=lf"]
        EDITOR_EOL[".editorconfig: end_of_line = lf"]
    end
    
    subgraph "Operation Level"
        GIT_OPS["Git Operations"]
        EDITOR_OPS["Editor Operations"]
    end
    
    subgraph "Outcome"
        CONSISTENT["Consistent Line Endings"]
        CLEAN_DIFFS["Clean Git Diffs"]
        NO_CONFLICTS["Reduced Merge Conflicts"]
    end
    
    GITATTR_EOL --> GIT_OPS
    EDITOR_EOL --> EDITOR_OPS
    
    GIT_OPS --> CONSISTENT
    EDITOR_OPS --> CONSISTENT
    
    CONSISTENT --> CLEAN_DIFFS
    CONSISTENT --> NO_CONFLICTS
```
</old_str>
<new_str>
## Configuration Integration

The two configuration files work together to create a consistent development environment that supports the awesome ecosystem's quality standards at scale.

### Line Ending Consistency Across Operations

```mermaid
graph TB
    subgraph ".gitattributes:1"
        GITATTR_AUTO["* text=auto eol=lf"]
    end
    
    subgraph ".editorconfig:5"
        EDITOR_EOL["end_of_line = lf"]
    end
    
    subgraph "Git Operations"
        CHECKOUT["git checkout"]
        COMMIT["git commit"]
        MERGE["git merge"]
    end
    
    subgraph "Editor Operations"
        SAVE["File save in VS Code, Vim, etc."]
        FORMAT["Auto-format on save"]
    end
    
    subgraph "File System State"
        README["readme.md"]
        CONTRIB["contributing.md"]
        AWESOME["awesome.md"]
    end
    
    subgraph "Benefits"
        NO_CRLF["No Windows CRLF issues"]
        CLEAN_DIFFS["Clean git diff output"]
        UNION_MERGE["Union merge works correctly"]
    end
    
    GITATTR_AUTO --> CHECKOUT
    GITATTR_AUTO --> COMMIT
    GITATTR_AUTO --> MERGE
    
    EDITOR_EOL --> SAVE
    EDITOR_EOL --> FORMAT
    
    CHECKOUT --> README
    SAVE --> README
    
    COMMIT --> CONTRIB
    FORMAT --> CONTRIB
    
    MERGE --> AWESOME
    
    README --> NO_CRLF
    CONTRIB --> CLEAN_DIFFS
    AWESOME --> UNION_MERGE
```

### Configuration Details

| Setting | Value | Impact |
|---------|--------|--------|
| `indent_style` | `tab` | Consistent indentation in markdown lists |
| `end_of_line` | `lf` | Matches Git attributes LF normalization |
| `charset` | `utf-8` | Unicode support for international content |
| `trim_trailing_whitespace` | `true` | Clean markdown formatting |
| `insert_final_newline` | `true` | POSIX compliance and Git diff clarity |

Sources: [.editorconfig:3-8]()

## Configuration Integration

The two configuration files work together to create a consistent development environment that supports the awesome ecosystem's quality standards.

### Cross-Configuration Consistency

```mermaid
graph TB
    subgraph "File Level"
        GITATTR_EOL[".gitattributes: eol=lf"]
        EDITOR_EOL[".editorconfig: end_of_line = lf"]
    end
    
    subgraph "Operation Level"
        GIT_OPS["Git Operations"]
        EDITOR_OPS["Editor Operations"]
    end
    
    subgraph "Outcome"
        CONSISTENT["Consistent Line Endings"]
        CLEAN_DIFFS["Clean Git Diffs"]
        NO_CONFLICTS["Reduced Merge Conflicts"]
    end
    
    GITATTR_EOL --> GIT_OPS
    EDITOR_EOL --> EDITOR_OPS
    
    GIT_OPS --> CONSISTENT
    EDITOR_OPS --> CONSISTENT
    
    CONSISTENT --> CLEAN_DIFFS
    CONSISTENT --> NO_CONFLICTS
```

### Developer Workflow Impact

The configuration ensures that regardless of contributor platform or editor choice:

1. **Line endings** remain consistent (LF) across all text files
2. **Indentation** uses tabs for proper markdown list formatting  
3. **Character encoding** supports international awesome lists
4. **Whitespace** is automatically cleaned to maintain formatting standards
5. **Merge conflicts** in readme.md are automatically resolved through union strategy

This technical foundation supports the broader quality control system by ensuring that formatting inconsistencies don't interfere with content review and automated validation processes.

Sources: [.gitattributes:1-5](), [.editorconfig:1-9]()

---

# Page: License and Legal Framework

# Licensing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [license](license)

</details>



This document describes the legal framework governing the awesome repository and its content. It covers the CC0 1.0 Universal license implementation, public domain dedication mechanics, and the rights and obligations for contributors and users of awesome list content.

For information about repository technical configuration, see [Repository Setup](#5.1).

## CC0 1.0 Universal License

The awesome repository operates under the CC0 1.0 Universal license, which provides a comprehensive public domain dedication mechanism. This license is implemented through the `license` file in the repository root.

### License Structure

The CC0 license consists of three primary components that work together to maximize public access:

```mermaid
graph TB
    subgraph "CC0_License_Components"
        PURPOSE["Statement of Purpose"]
        WAIVER["Copyright Waiver"]
        FALLBACK["Public License Fallback"]
        LIMITATIONS["Limitations and Disclaimers"]
    end
    
    subgraph "Legal_Framework"
        COPYRIGHT["Copyright and Related Rights"]
        TERRITORIES["All Territories Worldwide"]
        DURATION["Maximum Duration Permitted"]
        PURPOSES["Any Purpose Including Commercial"]
    end
    
    subgraph "Repository_Application"
        LICENSE_FILE["license file"]
        AWESOME_CONTENT["Awesome Lists Directory"]
        CONTRIB_CONTENT["Contribution Guidelines"]
        BADGE_ASSETS["Badge System Assets"]
    end
    
    PURPOSE --> WAIVER
    WAIVER --> FALLBACK
    FALLBACK --> LIMITATIONS
    
    COPYRIGHT --> TERRITORIES
    COPYRIGHT --> DURATION
    COPYRIGHT --> PURPOSES
    
    LICENSE_FILE --> PURPOSE
    AWESOME_CONTENT --> COPYRIGHT
    CONTRIB_CONTENT --> COPYRIGHT
    BADGE_ASSETS --> COPYRIGHT
```

Sources: [license:1-41]()

### Statement of Purpose

The license begins with a clear statement of intent to contribute to a commons of creative works. The purpose explicitly supports building upon, modifying, and redistributing content freely for any purpose, including commercial use.

**Key Principles:**
- Permanent relinquishment of exclusive rights
- Contribution to creative commons
- Promotion of free culture
- No expectation of compensation

Sources: [license:3-9]()

## Public Domain Dedication

### Rights Waived

The CC0 license waives comprehensive copyright and related rights across multiple categories:

| Right Category | Description | Scope |
|---|---|---|
| Reproduction Rights | Right to reproduce, adapt, distribute | Global |
| Moral Rights | Author attribution and integrity rights | Retained by original authors |
| Publicity Rights | Image and likeness protections | Person-specific |
| Competition Rights | Unfair competition protections | Limited by paragraph 4(a) |
| Data Rights | Extraction and reuse rights | Database-specific |
| Database Rights | EU Directive 96/9/EC compliance | European and national implementations |

Sources: [license:11-24]()

### Waiver Mechanism

```mermaid
flowchart LR
    subgraph "Waiver_Process"
        AFFIRMER["Affirmer (Repository Owner)"]
        WAIVER_DECLARATION["Waiver Declaration"]
        PUBLIC_BENEFIT["Public Benefit"]
    end
    
    subgraph "Waiver_Scope"
        TERRITORIAL["All Territories Worldwide"]
        TEMPORAL["Maximum Duration by Law"]
        MEDIUM["Any Current or Future Medium"]
        PURPOSE["Any Purpose Whatsoever"]
    end
    
    subgraph "Beneficiaries"
        PUBLIC_LARGE["Each Member of Public"]
        COMMERCIAL_USERS["Commercial Users"]
        DERIVATIVE_CREATORS["Derivative Work Creators"]
        REDISTRIBUTORS["Content Redistributors"]
    end
    
    AFFIRMER --> WAIVER_DECLARATION
    WAIVER_DECLARATION --> PUBLIC_BENEFIT
    
    WAIVER_DECLARATION --> TERRITORIAL
    WAIVER_DECLARATION --> TEMPORAL
    WAIVER_DECLARATION --> MEDIUM
    WAIVER_DECLARATION --> PURPOSE
    
    PUBLIC_BENEFIT --> PUBLIC_LARGE
    PUBLIC_BENEFIT --> COMMERCIAL_USERS
    PUBLIC_BENEFIT --> DERIVATIVE_CREATORS
    PUBLIC_BENEFIT --> REDISTRIBUTORS
```

Sources: [license:26-26]()

## Rights and Obligations Framework

### Fallback License Provisions

The license includes a fallback mechanism that activates if any part of the waiver is deemed legally invalid. This ensures maximum permissiveness regardless of jurisdictional variations:

**Fallback License Terms:**
- Royalty-free access
- Non-transferable but universally applicable
- Non-sublicensable to prevent restriction layers
- Non-exclusive to allow multiple usage
- Irrevocable and unconditional

Sources: [license:28-28]()

### Limitations and Disclaimers

The license explicitly excludes certain rights and responsibilities:

```mermaid
graph TB
    subgraph "Excluded_Rights"
        TRADEMARK["Trademark Rights"]
        PATENT["Patent Rights"]
        AFFIRMER_RETAINED["Rights Retained by Affirmer"]
    end
    
    subgraph "Disclaimer_Categories"
        WARRANTIES["No Warranties"]
        REPRESENTATIONS["No Representations"]
        STATUTORY["No Statutory Guarantees"]
        IMPLIED["No Implied Guarantees"]
    end
    
    subgraph "Responsibility_Disclaimers"
        THIRD_PARTY["Third Party Rights Clearing"]
        PERMISSIONS["Permission Obtaining"]
        CONSENTS["Consent Requirements"]
        OTHER_COPYRIGHTS["Other Copyright Conflicts"]
    end
    
    TRADEMARK --> WARRANTIES
    PATENT --> WARRANTIES
    AFFIRMER_RETAINED --> WARRANTIES
    
    WARRANTIES --> THIRD_PARTY
    REPRESENTATIONS --> PERMISSIONS
    STATUTORY --> CONSENTS
    IMPLIED --> OTHER_COPYRIGHTS
```

Sources: [license:30-38]()

## Implications for Contributors

### Contribution Rights Transfer

When contributors submit content to the awesome repository, they effectively dedicate their contributions to the public domain under CC0 terms. This creates a uniform licensing environment across all repository content.

**Contributor Obligations:**
- Ensure authority to dedicate rights
- Understand irrevocable nature of dedication
- Accept responsibility for third-party rights
- Acknowledge no warranty provisions

### Content Integration

All content integrated into the awesome ecosystem inherits the CC0 licensing framework:

- Directory listings in `readme.md`
- Contribution guidelines and standards
- Badge assets and specifications
- Documentation and templates

Sources: [license:1-41]()

## Implications for Users

### Usage Rights

Users of awesome repository content receive maximum usage flexibility:

**Permitted Uses:**
- Commercial redistribution without attribution requirements
- Modification and derivative work creation
- Integration into proprietary systems
- Sublicensing under different terms for derivatives

### Risk Management

Users must independently manage certain risks:

- Third-party intellectual property conflicts
- Jurisdiction-specific legal requirements
- Trademark and patent infringement
- Privacy and publicity rights compliance

### No Warranty Protection

The CC0 license provides content "as-is" without any warranties regarding:

- Title validity
- Merchantability
- Fitness for particular purposes
- Non-infringement guarantees
- Error absence or accuracy

Sources: [license:34-36]()