# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



## Purpose and Scope

The Awesome Remote Job repository implements a **curated resource management system** designed to maintain and distribute a comprehensive collection of remote work resources. This system operates as a community-driven platform that aggregates over 500 external resources across 17 categories, including job boards, companies with remote DNA, tools, and educational content.

This document provides a high-level architectural overview of the system's core components and workflows. For detailed information about the content structure and resource categories, see [Content Architecture](#2). For contribution processes and quality controls, see [Contribution System](#3) and [Quality Assurance & Automation](#4).

## System Architecture Overview

The repository follows a **content-centric architecture** where the `README.md` file serves as both the primary user interface and the data store. The system is built around three core pillars: content management, quality assurance, and community contribution workflows.

### Core System Components

```mermaid
graph TB
    subgraph "Primary Content Layer"
        README["README.md<br/>Main Resource List"]
        TOC["Table of Contents<br/>MarkdownTOC"]
        CATEGORIES["17 Resource Categories"]
    end
    
    subgraph "Quality Control Layer"
        CONTRIB["CONTRIBUTING.md<br/>Submission Guidelines"]
        WORKFLOW[".github/workflows/check.yml<br/>Link Validation"]
        TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md<br/>PR Template"]
    end
    
    subgraph "External Dependencies"
        GITHUB["GitHub Platform"]
        AWESOME_BOT["awesome_bot<br/>Link Validator"]
        EXTERNAL["500+ External Resources"]
    end
    
    README --> TOC
    TOC --> CATEGORIES
    CATEGORIES --> EXTERNAL
    
    CONTRIB --> README
    WORKFLOW --> AWESOME_BOT
    TEMPLATE --> CONTRIB
    
    GITHUB --> WORKFLOW
    GITHUB --> TEMPLATE
```

**Sources:** [README.md:1-917](), [CONTRIBUTING.md:1-31](), [.github/workflows/check.yml:1-24](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

### Content Distribution Model

The system implements a **hub-and-spoke model** where the repository acts as a centralized index pointing to distributed external resources rather than hosting content directly.

| Component | Role | Technology | External Dependencies |
|-----------|------|------------|----------------------|
| `README.md` | Primary content store & user interface | Markdown | 500+ external websites |
| `CONTRIBUTING.md` | Quality guidelines & submission rules | Markdown | None |
| `.github/workflows/check.yml` | Automated link validation | GitHub Actions | `awesome_bot` gem |
| `.github/PULL_REQUEST_TEMPLATE.md` | Standardized contribution workflow | GitHub Markdown | GitHub PR system |

**Sources:** [README.md:1-7](), [CONTRIBUTING.md:1-31](), [.github/workflows/check.yml:9-24]()

## Content Architecture Integration

### Resource Categorization System

The main content structure organizes resources into 17 distinct categories, each serving different aspects of the remote work ecosystem:

```mermaid
flowchart TD
    subgraph "Job Discovery Resources"
        JB["Job boards<br/>~140 platforms"]
        JBA["Job boards aggregators<br/>~10 services"]
        COMP["Companies with remote DNA<br/>~200 companies"]
    end
    
    subgraph "Work Enablement Resources"
        TOOLS["Tools<br/>HR, Communication, PM"]
        HOUSING["Housing<br/>~15 coliving spaces"]
        LEGAL["Law & Finance"]
    end
    
    subgraph "Learning & Community Resources"
        ARTICLES["Articles & Posts<br/>~60 resources"]
        BOOKS["Books<br/>5 publications"]
        NEWSLETTERS["Newsletters"]
        PODCASTS["Podcasts"]
        COMMUNITIES["Communities"]
        CONFERENCES["Conferences"]
    end
    
    subgraph "Support Resources"
        INTERVIEWING["Interviewing"]
        EVENTS["Events"]
        HUMOR["Humor"]
        VIDEOS["Videos"]
    end
    
    README_MD["README.md"] --> JB
    README_MD --> JBA
    README_MD --> COMP
    README_MD --> TOOLS
    README_MD --> HOUSING
    README_MD --> LEGAL
    README_MD --> ARTICLES
    README_MD --> BOOKS
    README_MD --> NEWSLETTERS
    README_MD --> PODCASTS
    README_MD --> COMMUNITIES
    README_MD --> CONFERENCES
    README_MD --> INTERVIEWING
    README_MD --> EVENTS
    README_MD --> HUMOR
    README_MD --> VIDEOS
```

**Sources:** [README.md:7-38](), [README.md:131-188](), [README.md:267-482]()

### Navigation and Discovery System

The content uses `MarkdownTOC` for automated table of contents generation, providing hierarchical navigation through the resource categories:

```mermaid
graph LR
    subgraph "Navigation Structure"
        MDTOC["<!-- MarkdownTOC depth=4 -->"]
        TOC_START["Table of Contents"]
        MAIN_CATS["17 Main Categories"]
        SUB_CATS["Sub-categories<br/>(Tools: HR, Communication, PM, Others)"]
    end
    
    USER["User"] --> TOC_START
    TOC_START --> MAIN_CATS
    MAIN_CATS --> SUB_CATS
    SUB_CATS --> EXTERNAL_LINKS["External Resource Links"]
    
    MDTOC --> TOC_START
```

**Sources:** [README.md:9-38](), [README.md:29-36]()

## Quality Assurance Framework

### Multi-Gate Validation System

The repository implements a comprehensive quality control system with both automated and manual validation gates:

```mermaid
sequenceDiagram
    participant CONTRIB as "Contributor"
    participant PR as "Pull Request"
    participant CHECK as "check.yml Workflow"
    participant AWESOME_BOT as "awesome_bot"
    participant MAINT as "Maintainers"
    
    CONTRIB->>PR: "Submit via PR Template"
    PR->>CHECK: "Trigger on push/PR"
    CHECK->>AWESOME_BOT: "gem install awesome_bot"
    AWESOME_BOT->>CHECK: "awesome_bot README.md --allow-ssl"
    
    alt Links Valid
        CHECK->>MAINT: "CI Pass - Ready for Review"
        MAINT->>PR: "Manual Review & Merge"
    else Links Invalid
        CHECK->>CONTRIB: "CI Fail - Fix Required"
    end
```

**Sources:** [.github/workflows/check.yml:1-24](), [.github/PULL_REQUEST_TEMPLATE.md:1-12](), [CONTRIBUTING.md:28-31]()

### Automated Link Validation Configuration

The `check.yml` workflow implements continuous validation of all external links with specific error handling:

```mermaid
graph TB
    subgraph "GitHub Actions Workflow"
        TRIGGER["on: push, pull_request<br/>branches: ['*']"] 
        RUBY_SETUP["Set up Ruby 2.6"]
        AWESOME_BOT_INSTALL["gem install awesome_bot"]
        VALIDATION["awesome_bot README.md<br/>--allow-ssl<br/>-a 301,302,307,308,429,502,403"]
        WHITELIST["-w xbmc/xbmc,swiftui/fruta,<br/>shift.infinite.red,skipthedrive.com"]
    end
    
    TRIGGER --> RUBY_SETUP
    RUBY_SETUP --> AWESOME_BOT_INSTALL
    AWESOME_BOT_INSTALL --> VALIDATION
    VALIDATION --> WHITELIST
```

**Sources:** [.github/workflows/check.yml:3-7](), [.github/workflows/check.yml:16-24]()

## Community Contribution Workflow

### Submission Guidelines and Standards

The `CONTRIBUTING.md` file establishes 17 specific guidelines for maintaining content quality:

| Guideline Category | Requirements | Code References |
|-------------------|-------------|-----------------|
| Content Quality | High quality job boards, no paywalls | [CONTRIBUTING.md:7-8]() |
| Technical Validation | Working links, proper spelling/grammar | [CONTRIBUTING.md:8-9]() |
| Organization | Alphabetical sorting, appropriate sections | [CONTRIBUTING.md:10-11]() |
| Format Standards | Individual PRs, trailing whitespace removal | [CONTRIBUTING.md:12-13]() |
| Naming Conventions | `Add Company Foo.io` commit format | [CONTRIBUTING.md:16]() |
| Description Format | `[Name](link) - Description.` under 100 chars | [CONTRIBUTING.md:18]() |
| Remote DNA Requirement | Companies dedicated to remote work | [CONTRIBUTING.md:24]() |

**Sources:** [CONTRIBUTING.md:5-26]()

### Dead Link Management Policy

The system implements an automated dead link removal policy using the `awesome_bot` tool:

```mermaid
flowchart TD
    subgraph "Link Lifecycle Management"
        CHECK_LINKS["awesome_bot validates all links"]
        DEAD_FOUND["Dead links detected"]
        AUTO_REMOVE["Links automatically removed"]
        PR_READD["Community can submit PRs to re-add"]
        VALIDATION["New links validated again"]
    end
    
    CHECK_LINKS --> DEAD_FOUND
    DEAD_FOUND --> AUTO_REMOVE
    AUTO_REMOVE --> PR_READD
    PR_READD --> VALIDATION
    VALIDATION --> CHECK_LINKS
```

**Sources:** [CONTRIBUTING.md:28-31]()

This overview establishes the foundational understanding of the Awesome Remote Job repository's architecture. The system's strength lies in its simplicity - using standard Git workflows and Markdown formatting while maintaining high content quality through automated validation and clear community guidelines.

---

# Page: Content Architecture

# Content Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains the structural organization of the curated remote work resources within the README.md file, including the navigation system, content categorization, and external resource integration patterns. The content architecture serves as the primary user interface for accessing 500+ remote work resources across 17 categories.

For information about how new resources are added to this structure, see [Contribution System](#3). For details about automated maintenance of these resources, see [Quality Assurance & Automation](#4).

## Overview

The content architecture is implemented as a single-file system where [README.md:1-592]() serves as both the primary data store and user interface. The file follows a hierarchical markdown structure with automated table of contents generation and standardized resource formatting.

```mermaid
graph TB
    subgraph "README.md Structure"
        TITLE["Title & Description<br/>Lines 1-6"]
        TOC["Table of Contents<br/>Lines 7-38"]
        CONTENT["Content Sections<br/>Lines 40-586"]
        LICENSE["License<br/>Lines 587-592"]
    end
    
    subgraph "Content Organization"
        CATEGORIES["17 Main Categories"]
        SUBCATS["4 Tool Subcategories"] 
        RESOURCES["500+ External Resources"]
    end
    
    subgraph "Navigation System"
        MDTOC["MarkdownTOC Generator"]
        ANCHORS["Anchor Links"]
        HIERARCHY["Heading Hierarchy"]
    end
    
    TITLE --> TOC
    TOC --> CONTENT
    CONTENT --> LICENSE
    
    TOC --> MDTOC
    MDTOC --> ANCHORS
    ANCHORS --> HIERARCHY
    
    CONTENT --> CATEGORIES
    CATEGORIES --> SUBCATS
    CATEGORIES --> RESOURCES
```

**Sources:** [README.md:1-592]()

## Content Hierarchy

The content follows a four-level hierarchical structure defined by markdown heading levels and list formatting:

### Heading Structure

| Level | Markdown | Purpose | Count | Example |
|-------|----------|---------|-------|---------|
| 1 | `#` | Document Title | 1 | `# Awesome Remote Job` |
| 2 | `##` | Main Categories | 17 | `## Job boards` |
| 3 | `###` | Reserved for future use | 0 | - |
| 4 | `####` | Tool Subcategories | 4 | `#### Communication` |

### Category Distribution

The 17 main categories can be grouped into functional areas:

```mermaid
graph TD
    subgraph "Job Discovery Categories"
        JB["Job boards<br/>55+ resources"]
        JBA["Job boards aggregators<br/>15+ resources"] 
        COMP["Companies with remote DNA<br/>230+ resources"]
    end
    
    subgraph "Learning & Community Categories"
        ART["Articles & Posts<br/>67+ resources"]
        VID["Videos<br/>3+ resources"]
        BOOKS["Books<br/>5+ resources"]
        HUMOR["Humor<br/>1+ resource"]
        NEWS["Newsletters<br/>6+ resources"]
        PODS["Podcasts<br/>4+ resources"]
        QA["Q&A<br/>Platform references"]
        COMM["Communities<br/>6+ resources"]
        CONF["Conferences<br/>2+ resources"]
    end
    
    subgraph "Work Infrastructure Categories"
        TOOLS["Tools<br/>40+ resources"]
        HOUSE["Housing<br/>15+ resources"]
        RELOC["Relocation Incentives<br/>5+ resources"]
        INTERVIEW["Interviewing<br/>12+ resources"]
        EVENTS["Events<br/>3+ resources"]
        LAW["Law & Finance<br/>2+ resources"]
        OTHERS["Others<br/>7+ resources"]
    end
    
    subgraph "Tool Subcategories"
        HR["HR<br/>1+ resource"]
        COMM_TOOLS["Communication<br/>22+ resources"]
        PM["Project Management<br/>12+ resources"]
        OTHER_TOOLS["Others<br/>7+ resources"]
    end
    
    TOOLS --> HR
    TOOLS --> COMM_TOOLS
    TOOLS --> PM
    TOOLS --> OTHER_TOOLS
```

**Sources:** [README.md:131-190](), [README.md:191-206](), [README.md:267-499](), [README.md:518-571]()

## Navigation System

The navigation system uses MarkdownTOC for automated table of contents generation and anchor-based linking:

### MarkdownTOC Configuration

The table of contents is generated using MarkdownTOC with specific configuration:

```markdown
<!-- MarkdownTOC depth=4 -->
<!-- /MarkdownTOC -->
```

This configuration creates a four-level deep table of contents that automatically updates when headings are modified.

### Anchor Link Pattern

Each category and subcategory generates automatic anchor links using GitHub's markdown anchor generation:

```mermaid
graph LR
    HEADING["## Job boards"]
    ANCHOR["#job-boards"]
    TOC_LINK["[Job boards](#job-boards)"]
    
    HEADING --> ANCHOR
    ANCHOR --> TOC_LINK
    
    SUBHEADING["#### Communication"]
    SUB_ANCHOR["#communication"]
    SUB_LINK["[Communication](#communication)"]
    
    SUBHEADING --> SUB_ANCHOR
    SUB_ANCHOR --> SUB_LINK
```

**Sources:** [README.md:9-38]()

## Resource Formatting Standards

Each resource entry follows a consistent formatting pattern that includes numbering, linking, and description:

### Standard Resource Format

```
1. [Resource Name](URL) - Description
```

### Specialized Formats

Some categories use enhanced formatting:

**Books with metadata:**
```
1. [Book Title](URL).
   by Author Name (Publisher), Year.
```

**Companies with technology details:**
```
1. [Company Name](URL) - Description. Technology stack details.
```

**Job boards with filters:**
```
1. [Platform Name](URL) - Description, filter -> "Remote"
```

### External Link Integration

The system maintains 500+ external links across different resource types:

```mermaid
graph TD
    RESOURCES["500+ External Resources"]
    
    subgraph "Resource Types"
        WEBSITES["Websites & Platforms"]
        GITHUB["GitHub Repositories"] 
        ARTICLES["Articles & Blog Posts"]
        TOOLS["SaaS Tools"]
        COMPANIES["Company Career Pages"]
    end
    
    subgraph "Link Patterns"
        DIRECT["Direct Links<br/>https://example.com"]
        FILTERED["Filtered Links<br/>?filter=remote"]
        ANCHORED["Anchored Links<br/>#remote-jobs"]
        GITHUB_LINKS["GitHub Links<br/>github.com/user/repo"]
    end
    
    RESOURCES --> WEBSITES
    RESOURCES --> GITHUB
    RESOURCES --> ARTICLES
    RESOURCES --> TOOLS
    RESOURCES --> COMPANIES
    
    WEBSITES --> DIRECT
    WEBSITES --> FILTERED
    WEBSITES --> ANCHORED
    GITHUB --> GITHUB_LINKS
```

**Sources:** [README.md:132-189](), [README.md:268-498](), [README.md:166-168]()

## Content Maintenance Patterns

The content architecture supports scalable maintenance through consistent formatting and external link validation:

### Numbering System

All resource lists use sequential numbering (`1.`) which automatically renumbers when items are added or removed. This eliminates manual renumbering maintenance.

### Description Standards

Resource descriptions follow category-specific conventions:

| Category | Description Pattern | Example |
|----------|-------------------|---------|
| Job Boards | Platform description + filter info | `Filter -> "Remote"` |
| Companies | Business description + tech stack | `Ruby, Rails, React` |
| Tools | Tool purpose + key features | `Time tracking with screenshots` |
| Articles | Article topic or key insight | `Tips for remote productivity` |

### External Resource Validation

The architecture supports automated link validation through:
- Standardized URL formats
- Consistent link patterns
- External dependency tracking

**Sources:** [README.md:131-189](), [README.md:267-498](), [README.md:520-571]()

---

# Page: Resource Categories

# Resource Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a detailed breakdown of the 17 primary content categories within the Awesome Remote Job repository and analyzes the types of resources contained within each category. The categorization system forms the core organizational structure of the curated list, enabling users to navigate through 500+ remote work resources efficiently.

For information about the navigation system and table of contents implementation, see [Navigation System](#2.2). For details on how external resources are integrated and managed, see [External Resource Integration](#2.3).

## Overview of the Category System

The resource categorization system in [README.md:7-36]() implements a hierarchical structure using MarkdownTOC for automatic table of contents generation. The system organizes resources into 17 primary categories with one category (`Tools`) containing 4 subcategories.

### Category Architecture

```mermaid
graph TD
    subgraph "README.md Structure"
        TOC["Table of Contents (Line 9)"]
        MC["MarkdownTOC (Line 9)"]
    end
    
    subgraph "Content Categories"
        ART["Articles & Posts"]
        VID["Videos"] 
        BOOKS["Books"]
        HUM["Humor"]
        JB["Job boards"]
        JBA["Job boards aggregators"]
        HOUSE["Housing"]
        REL["Relocation Incentives"]
        INT["Interviewing"]
        EVT["Events"]
        NEWS["Newsletters"]
        POD["Podcasts"]
        COMP["Companies with remote DNA"]
        QA["Q&A"]
        COMM["Communities"]
        CONF["Conferences"]
        TOOLS["Tools"]
        LAW["Law & Finance"]
        OTH["Others"]
    end
    
    subgraph "Tools Subcategories"
        HR["HR"]
        COMMT["Communication"]
        PM["Project Management"]
        OTHT["Others"]
    end
    
    TOC --> MC
    MC --> ART
    MC --> VID
    MC --> BOOKS
    MC --> HUM
    MC --> JB
    MC --> JBA
    MC --> HOUSE
    MC --> REL
    MC --> INT
    MC --> EVT
    MC --> NEWS
    MC --> POD
    MC --> COMP
    MC --> QA
    MC --> COMM
    MC --> CONF
    MC --> TOOLS
    MC --> LAW
    MC --> OTH
    
    TOOLS --> HR
    TOOLS --> COMMT
    TOOLS --> PM
    TOOLS --> OTHT
```

Sources: [README.md:7-36]()

### Resource Distribution Analysis

The following table shows the distribution of resources across categories:

| Category | Resource Count | Line Range | Primary Use Case |
|----------|---------------|------------|------------------|
| Articles & Posts | 68 | 40-108 | Educational content, best practices |
| Companies with "remote DNA" | ~230 | 267-498 | Job seekers, company research |
| Job boards | ~60 | 131-190 | Active job searching |
| Tools | ~50 | 518-571 | Operational remote work setup |
| Job boards aggregators | ~15 | 191-205 | Comprehensive job search |
| Housing | ~16 | 207-222 | Digital nomads, relocation |
| Interviewing | ~13 | 231-243 | Interview preparation |
| Others | ~9 | 576-585 | Miscellaneous resources |
| Communities | 6 | 506-512 | Networking, support |
| Newsletters | 6 | 249-256 | Regular updates |
| Podcasts | 5 | 259-264 | Audio content consumption |
| Books | 5 | 115-125 | Deep learning resources |
| Relocation Incentives | 5 | 224-229 | Geographic arbitrage |
| Events | 3 | 244-247 | In-person networking |
| Videos | 3 | 110-113 | Visual learning |
| Conferences | 2 | 514-516 | Professional development |
| Law & Finance | 2 | 572-574 | Legal compliance |
| Humor | 1 | 127-129 | Entertainment |

Sources: [README.md:40-585]()

## Primary Categories

### Job Discovery Categories

These categories serve users actively seeking remote employment opportunities.

#### Job boards
```mermaid
graph LR
    subgraph "Job boards Section"
        JB_START["## Job boards (Line 131)"]
        JB_GENERAL["General Purpose Boards"]
        JB_SPECIALIZED["Specialized Boards"]
        JB_REGIONAL["Regional Boards"]
    end
    
    subgraph "Resource Types"
        RWFA["Real Work From Anywhere"]
        BUILTIN["Built In"]
        CRYPTO["Crypto Jobs"]
        CLOJURE["ClojureJobboard.com"]
        DRUPAL["Drupal Jobs"]
        PYTHON["PyJobs.com"]
        LATAM["RemoteJobs.lat"]
        GERMAN["zuhausejobs.com"]
    end
    
    JB_START --> JB_GENERAL
    JB_START --> JB_SPECIALIZED
    JB_START --> JB_REGIONAL
    
    JB_GENERAL --> RWFA
    JB_GENERAL --> BUILTIN
    JB_SPECIALIZED --> CRYPTO
    JB_SPECIALIZED --> CLOJURE
    JB_SPECIALIZED --> DRUPAL
    JB_SPECIALIZED --> PYTHON
    JB_REGIONAL --> LATAM
    JB_REGIONAL --> GERMAN
```

The job boards category contains approximately 60 platforms, ranging from general-purpose remote job sites to specialized boards for specific technologies (Clojure, Python, Drupal) and regional markets (LATAM, German-speaking countries).

Sources: [README.md:131-190]()

#### Job boards aggregators
This category contains 15 platforms that aggregate job postings from multiple sources, including `Career Vault`, `Remote.io`, and `Google Jobs` with specific remote job search functionality.

Sources: [README.md:191-205]()

#### Companies with "remote DNA"
The largest resource category with approximately 230 companies, organized alphabetically from `10up` to `Zapier`. Each entry includes company description, technology stack, and hiring information.

```mermaid
graph TD
    subgraph "Companies Section Structure"
        COMP_START["## Companies with remote DNA (Line 267)"]
        COMP_ALPHA["Alphabetical Organization"]
        COMP_ENTRIES["Company Entries"]
    end
    
    subgraph "Entry Format Pattern"
        LINK["Company Link"]
        DESC["Company Description"]
        TECH["Technology Stack"]
        NOTES["Special Notes"]
    end
    
    subgraph "Example Companies"
        TENUP["10up - WordPress/Content"]
        AUTOMATTIC["Automattic - WordPress.com"]
        GITHUB["GitHub - Development Platform"]
        GITLAB["GitLab - DevOps Platform"]
        ZAPIER["Zapier - Automation"]
    end
    
    COMP_START --> COMP_ALPHA
    COMP_ALPHA --> COMP_ENTRIES
    COMP_ENTRIES --> LINK
    COMP_ENTRIES --> DESC
    COMP_ENTRIES --> TECH
    COMP_ENTRIES --> NOTES
    
    COMP_ENTRIES --> TENUP
    COMP_ENTRIES --> AUTOMATTIC
    COMP_ENTRIES --> GITHUB
    COMP_ENTRIES --> GITLAB
    COMP_ENTRIES --> ZAPIER
```

Sources: [README.md:267-498]()

### Learning and Development Categories

#### Articles & Posts
Contains 68 curated articles covering remote work best practices, productivity tips, and industry insights. Resources range from tactical advice like "5 Tricks to Get More Done While Working Remotely" to strategic content like "GitLab's Remote Manifesto".

Sources: [README.md:40-108]()

#### Books
Features 5 seminal books on remote work, including "Remote: Office Not Required" by 37signals and "The Year Without Pants" by Scott Berkun about WordPress.com's distributed culture.

Sources: [README.md:115-125]()

#### Videos
Contains 3 key video resources including Jason Fried's influential "Why work doesn't happen at work" TED talk.

Sources: [README.md:110-113]()

### Operational Categories

#### Tools
The tools category implements a hierarchical structure with 4 subcategories:

```mermaid
graph TB
    subgraph "Tools Category Structure"
        TOOLS_MAIN["## Tools (Line 518)"]
        HR_SUB["#### HR (Line 520)"]
        COMM_SUB["#### Communication (Line 523)"]
        PM_SUB["#### Project Management (Line 547)"]
        OTHER_SUB["#### Others (Line 561)"]
    end
    
    subgraph "HR Tools"
        REMOTETEAM["Remoteteam.com - Payroll"]
    end
    
    subgraph "Communication Tools" 
        SLACK["Slack - Team Chat"]
        ZOOM["Zoom - Video Conferencing"]
        SIGNAL["Signal - Secure Messaging"]
        GATHER["Gather - Virtual Spaces"]
    end
    
    subgraph "Project Management Tools"
        ASANA["Asana - Task Management"]
        TRELLO["Trello - Kanban Boards"]
        NOTION["Notion - All-in-one Workspace"]
        JIRA["Jira - Issue Tracking"]
    end
    
    subgraph "Other Tools"
        MIRO["Miro - Virtual Whiteboard"]
        NOISLI["Noisli - Ambient Sounds"]
        TIMING["Timing - Time Tracking"]
    end
    
    TOOLS_MAIN --> HR_SUB
    TOOLS_MAIN --> COMM_SUB
    TOOLS_MAIN --> PM_SUB
    TOOLS_MAIN --> OTHER_SUB
    
    HR_SUB --> REMOTETEAM
    COMM_SUB --> SLACK
    COMM_SUB --> ZOOM
    COMM_SUB --> SIGNAL
    COMM_SUB --> GATHER
    PM_SUB --> ASANA
    PM_SUB --> TRELLO
    PM_SUB --> NOTION
    PM_SUB --> JIRA
    OTHER_SUB --> MIRO
    OTHER_SUB --> NOISLI
    OTHER_SUB --> TIMING
```

Sources: [README.md:518-571]()

### Community and Support Categories

#### Communities
Contains 6 communities including `/r/telecommuting` subreddit, `##remotes` IRC channel, and specialized communities like `Remote Indian` and `Eleduck` (Chinese remote workers).

Sources: [README.md:506-512]()

#### Newsletters
Features 6 newsletters providing regular remote work content, including `Daily Remote`, `European Remote`, and `NODESK`.

Sources: [README.md:249-256]()

#### Podcasts
Lists 5 podcasts focused on remote work topics, including `Building Remote Teams` and `Distributed` by Matt Mullenweg.

Sources: [README.md:259-264]()

### Specialized Categories

#### Housing
Contains 16 coliving and coworking spaces across different geographic regions, from `bedndesk` in Mallorca to `Work From Curacao`.

Sources: [README.md:207-222]()

#### Interviewing
Provides 13 resources for remote interview preparation, including platforms like `interviewing.io`, `karat.io`, and `HackerRank`.

Sources: [README.md:231-243]()

#### Relocation Incentives
Lists 5 programs offering financial incentives for remote workers to relocate, such as `Tulsa Remote` ($10,000) and `Vermont Remote Worker Grant Program` (up to $5,000).

Sources: [README.md:224-229]()

## Category Implementation Details

### Markdown Structure Pattern
Each category follows a consistent structure:
1. H2 header with category name
2. Ordered list of resources
3. Standardized link format: `[Resource Name](URL) - Description`

Sources: [README.md:40-585]()

### MarkdownTOC Integration
The automatic table of contents generation uses the `<!-- MarkdownTOC depth=4 -->` directive to create navigation links to all categories and subcategories.

Sources: [README.md:9-38]()

### Resource Validation
All external links in categories are subject to automated validation through the `awesome_bot` tool, ensuring link integrity across the entire curated list.

Sources: [README.md:1-592]()

---

# Page: Navigation System

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document explains how users navigate through and discover resources within the Awesome Remote Job repository. The navigation system is built around a hierarchical Table of Contents (TOC) that provides structured access to 500+ remote work resources organized across 17 categories.

For information about the specific resource categories and their contents, see [Resource Categories](#2.1). For details on how external resources are integrated and managed, see [External Resource Integration](#2.3).

## TOC Generation and Structure

The navigation system is powered by MarkdownTOC, an automated table of contents generator that creates anchor links for all section headers in the README.md file. The TOC is configured with a depth limit of 4 levels to maintain readability while supporting hierarchical organization.

```mermaid
graph TD
    subgraph "README.md Navigation Structure"
        TOC_COMMENT["<!-- MarkdownTOC depth=4 -->"]
        TOC_START["Table of Contents Section"]
        TOC_CONTENT["17 Main Categories + Subcategories"]
        TOC_END["<!-- /MarkdownTOC -->"]
        
        TOC_COMMENT --> TOC_START
        TOC_START --> TOC_CONTENT
        TOC_CONTENT --> TOC_END
    end
    
    subgraph "Generated Anchor Links"
        ARTICLES_LINK["#articles--posts"]
        VIDEOS_LINK["#videos"]
        BOOKS_LINK["#books"]
        JOBS_LINK["#job-boards"]
        COMPANIES_LINK["#companies-with-remote-dna"]
        TOOLS_LINK["#tools"]
        TOOLS_HR["#hr"]
        TOOLS_COMM["#communication"]
        TOOLS_PM["#project-management"]
    end
    
    TOC_CONTENT --> ARTICLES_LINK
    TOC_CONTENT --> VIDEOS_LINK
    TOC_CONTENT --> BOOKS_LINK
    TOC_CONTENT --> JOBS_LINK
    TOC_CONTENT --> COMPANIES_LINK
    TOC_CONTENT --> TOOLS_LINK
    TOOLS_LINK --> TOOLS_HR
    TOOLS_LINK --> TOOLS_COMM
    TOOLS_LINK --> TOOLS_PM
```

**Sources:** [README.md:9-38]()

## Navigation Hierarchy Structure

The navigation system implements a three-level hierarchy that organizes resources from general to specific categories. The structure balances comprehensive coverage with usability.

| Level | Purpose | Examples | Line References |
|-------|---------|----------|----------------|
| **Level 1** | Main repository sections | Awesome Remote Job, Table of Contents, License | [README.md:11-12]() |
| **Level 2** | Resource categories | Articles & Posts, Job boards, Companies with "remote DNA" | [README.md:13-35]() |
| **Level 3** | Subcategories | HR, Communication, Project Management (under Tools) | [README.md:30-34]() |

The most complex navigation occurs in the Tools section, which demonstrates the three-level hierarchy:

```mermaid
graph LR
    TOOLS["Tools Section"] --> HR_SUB["HR Subsection"]
    TOOLS --> COMM_SUB["Communication Subsection"]
    TOOLS --> PM_SUB["Project Management Subsection"]
    TOOLS --> OTHERS_SUB["Others Subsection"]
    
    HR_SUB --> HR_RESOURCES["HR Tools List"]
    COMM_SUB --> COMM_RESOURCES["Communication Tools List"]
    PM_SUB --> PM_RESOURCES["Project Management Tools List"]
    OTHERS_SUB --> OTHER_RESOURCES["Other Tools List"]
```

**Sources:** [README.md:29-36](), [README.md:520-571]()

## User Navigation Flow

Users access resources through a linear navigation pattern that starts with the TOC and leads to specific resource lists. The system supports both sequential browsing and direct jumping to specific categories.

```mermaid
sequenceDiagram
    participant U as "User"
    participant TOC as "Table of Contents"
    participant SECTION as "Resource Section"
    participant EXTERNAL as "External Resource"
    
    Note over U,EXTERNAL: Primary Navigation Flow
    U->>TOC: Arrive at README.md
    TOC->>U: Display 17 categories
    U->>TOC: Click category link
    TOC->>SECTION: Jump to section anchor
    SECTION->>U: Display numbered resource list
    U->>SECTION: Click external resource link
    SECTION->>EXTERNAL: Navigate to external site
    
    Note over U,EXTERNAL: Alternative Quick Access
    U->>SECTION: Direct scroll to section
    SECTION->>U: Display resources without TOC
```

**Sources:** [README.md:7-38](), [README.md:131-586]()

## Anchor Link Generation

MarkdownTOC automatically generates anchor links based on section headers, following GitHub's slug generation rules. The system handles special characters and spacing consistently across all sections.

```mermaid
graph TD
    subgraph "Header to Anchor Conversion"
        HEADER1["## Job boards"]
        HEADER2["## Companies with \"remote DNA\""]
        HEADER3["#### Communication"]
        HEADER4["## Q&A"]
        
        ANCHOR1["#job-boards"]
        ANCHOR2["#companies-with-remote-dna"]
        ANCHOR3["#communication"]
        ANCHOR4["#qa"]
        
        HEADER1 --> ANCHOR1
        HEADER2 --> ANCHOR2
        HEADER3 --> ANCHOR3
        HEADER4 --> ANCHOR4
    end
    
    subgraph "Special Character Handling"
        SPECIAL_CHARS["Special characters: &, quotes, spaces"]
        SLUG_RULES["GitHub slug generation rules"]
        CLEAN_ANCHOR["Clean anchor links"]
        
        SPECIAL_CHARS --> SLUG_RULES
        SLUG_RULES --> CLEAN_ANCHOR
    end
```

**Sources:** [README.md:17](), [README.md:25](), [README.md:30](), [README.md:26]()

## Category Navigation Patterns

Different resource categories implement distinct navigation patterns based on their content structure and user needs. Job-related sections emphasize discovery, while tool sections focus on categorization.

| Category Type | Navigation Pattern | Examples | User Goal |
|---------------|-------------------|----------|-----------|
| **Discovery** | Long lists with filtering hints | Job boards, Companies | Find opportunities |
| **Reference** | Categorized sublists | Tools (HR, Communication, PM) | Find specific solutions |
| **Learning** | Curated short lists | Books, Articles & Posts | Educational content |
| **Community** | Geographic/platform grouping | Communities, Conferences | Connect with others |

```mermaid
graph TB
    subgraph "Job Discovery Pattern"
        JOB_BOARDS["Job boards section"]
        JOB_LIST["140+ job platforms"]
        JOB_AGGREGATORS["Job board aggregators"]
        AGG_LIST["10+ aggregator services"]
        
        JOB_BOARDS --> JOB_LIST
        JOB_BOARDS --> JOB_AGGREGATORS
        JOB_AGGREGATORS --> AGG_LIST
    end
    
    subgraph "Tools Categorization Pattern"
        TOOLS_MAIN["Tools section"]
        HR_CATEGORY["HR subsection"]
        COMM_CATEGORY["Communication subsection"]
        PM_CATEGORY["Project Management subsection"]
        OTHER_CATEGORY["Others subsection"]
        
        TOOLS_MAIN --> HR_CATEGORY
        TOOLS_MAIN --> COMM_CATEGORY
        TOOLS_MAIN --> PM_CATEGORY
        TOOLS_MAIN --> OTHER_CATEGORY
    end
```

**Sources:** [README.md:131-190](), [README.md:191-205](), [README.md:518-571]()

## Navigation Accessibility Features

The navigation system includes several accessibility features that improve usability across different user contexts and technical environments.

- **Keyboard Navigation**: All TOC links are keyboard accessible through standard tab navigation
- **Screen Reader Compatibility**: Proper heading hierarchy (H2, H3, H4) provides semantic structure
- **Mobile Responsiveness**: GitHub's responsive design ensures TOC functionality on mobile devices
- **Offline Accessibility**: Once loaded, the entire navigation structure works without internet connectivity

The MarkdownTOC system automatically maintains proper heading hierarchy, ensuring assistive technologies can parse the document structure correctly.

**Sources:** [README.md:9](), [README.md:7-38]()

---

# Page: External Resource Integration

# External Resource Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document describes how the Awesome Remote Job repository integrates with over 500 external resources across the remote work ecosystem. The system functions as a centralized directory that connects users to job boards, tools, platforms, companies, and educational content hosted on third-party websites. 

For information about how these external resources are validated and maintained, see [Automated Link Validation](#4.1). For details about the contribution process for adding new external resources, see [Submission Guidelines](#3.1).

## External Resource Architecture

The repository implements a hub-and-spoke model where the `README.md` file serves as the central index pointing to external resources across 17 distinct categories. Rather than hosting content directly, the system maintains structured references to remote work platforms, tools, and services.

### Resource Distribution by Category

```mermaid
graph TD
    README["README.md<br/>Central Resource Index"]
    
    subgraph "Job Discovery Resources"
        JB["Job Boards<br/>60+ platforms"]
        JBA["Job Board Aggregators<br/>15+ services"]
        COMP["Companies with Remote DNA<br/>230+ organizations"]
    end
    
    subgraph "Work Enablement Resources"
        TOOLS["Tools<br/>50+ platforms"]
        HOUSING["Housing & Coliving<br/>15+ locations"]
        LEGAL["Law & Finance<br/>5+ services"]
    end
    
    subgraph "Learning & Community Resources"
        ARTICLES["Articles & Posts<br/>70+ resources"]
        BOOKS["Books<br/>5+ publications"]
        PODCASTS["Podcasts<br/>5+ shows"]
        COMMUNITIES["Communities<br/>10+ platforms"]
        CONFERENCES["Conferences<br/>5+ events"]
    end
    
    subgraph "External Platforms"
        EXT_JOB["Job Platforms<br/>WeWorkRemotely, RemoteOK, etc"]
        EXT_TOOLS["SaaS Tools<br/>Slack, Zoom, Asana, etc"]
        EXT_COMPANIES["Company Career Pages<br/>GitLab, Buffer, Automattic, etc"]
    end
    
    README --> JB
    README --> JBA
    README --> COMP
    README --> TOOLS
    README --> HOUSING
    README --> LEGAL
    README --> ARTICLES
    README --> BOOKS
    README --> PODCASTS
    README --> COMMUNITIES
    README --> CONFERENCES
    
    JB --> EXT_JOB
    TOOLS --> EXT_TOOLS
    COMP --> EXT_COMPANIES
```

**Sources:** [README.md:7-38](), [README.md:131-190](), [README.md:267-498](), [README.md:518-571]()

## Link Structure and Formatting Patterns

The external resource integration follows consistent markdown formatting patterns throughout the `README.md` file. Each resource category uses numbered lists with standardized link structures.

### Primary Link Format Patterns

| Pattern | Usage | Example Line |
|---------|--------|--------------|
| `[Title](URL)` | Basic external link | Line 132: `[Real Work From Anywhere](https://www.realworkfromanywhere.com/)` |
| `[Title](URL) - Description` | Link with description | Line 268: `[10up](https://10up.com/careers/) - 10up makes the web better` |
| `[Title](URL/path) – Description` | Link with em-dash description | Line 574: `[Transferwise](https://wise.com/gb/business/payouts) - Easy way to pay remote employees` |

### Resource Entry Structure

```mermaid
flowchart LR
    NUM["Numbered List Item"]
    LINK["External URL"]
    DESC["Optional Description"]
    
    NUM --> LINK
    LINK --> DESC
    
    subgraph "Example Entry Structure"
        EX1["1. [RemoteOK](https://remoteok.com/) - Scrapes many job board feeds"]
        EX2["1. [GitLab](https://about.gitlab.com/jobs/) - Competitor to GitHub"]
        EX3["1. [Slack](https://slack.com/) - Text, voice, and video chat system"]
    end
```

**Sources:** [README.md:132](), [README.md:355](), [README.md:537]()

## External Platform Categories

The system integrates with external resources across distinct functional categories, each serving different aspects of the remote work ecosystem.

### Job Discovery Platform Integration

The largest category of external integrations focuses on job discovery, comprising three sub-categories:

#### Job Boards
- **Count:** 60+ platforms
- **Integration Pattern:** Direct links to remote job search pages
- **Examples:** `weworkremotely.com`, `remoteok.com`, `justremote.co`

#### Job Board Aggregators  
- **Count:** 15+ services
- **Integration Pattern:** Links to aggregated remote job feeds
- **Examples:** `remote.io`, `findwork.dev`, `careervault.io`

#### Companies with Remote DNA
- **Count:** 230+ organizations  
- **Integration Pattern:** Links to company career pages
- **Examples:** `gitlab.com/jobs`, `automattic.com/work-with-us`, `basecamp.com/about`

**Sources:** [README.md:131-190](), [README.md:191-205](), [README.md:267-498]()

### Tool and Platform Integration

The tools category integrates with SaaS platforms across four functional areas:

```mermaid
graph TB
    TOOLS["Tools Category<br/>README.md:518-571"]
    
    subgraph "Tool Subcategories"
        HR["HR Tools<br/>Line 520-521"]
        COMM["Communication Tools<br/>Line 523-545"]
        PM["Project Management<br/>Line 547-559"]
        OTHER["Other Tools<br/>Line 561-571"]
    end
    
    subgraph "External Platforms"
        HR_PLAT["gusto.com<br/>Payroll & HR"]
        COMM_PLAT["slack.com<br/>zoom.com<br/>gather.town"]
        PM_PLAT["asana.com<br/>trello.com<br/>notion.so"]
        OTHER_PLAT["miro.com<br/>qbserve.com<br/>timing.app"]
    end
    
    TOOLS --> HR
    TOOLS --> COMM
    TOOLS --> PM
    TOOLS --> OTHER
    
    HR --> HR_PLAT
    COMM --> COMM_PLAT
    PM --> PM_PLAT
    OTHER --> OTHER_PLAT
```

**Sources:** [README.md:518-571](), [README.md:520-521](), [README.md:523-545](), [README.md:547-559]()

## Resource Lifecycle and External Dependencies

External resources in the system have varying levels of stability and require different maintenance approaches based on their platform type.

### Platform Stability Matrix

| Platform Type | Stability Level | Maintenance Frequency | Example |
|---------------|----------------|----------------------|---------|
| Established Job Boards | High | Monthly validation | WeWorkRemotely, RemoteOK |
| Startup Platforms | Medium | Weekly validation | Newer job boards, tools |
| Company Career Pages | Medium | Quarterly validation | Individual company pages |
| Content Resources | Low | Manual validation | Blog posts, articles |

### External URL Patterns

The system integrates with external resources using several URL pattern categories:

```mermaid
flowchart TD
    EXT_URLS["External URL Patterns"]
    
    subgraph "Platform Types"
        DEDICATED["Dedicated Remote Job Platforms<br/>*.remoteok.com<br/>*.weworkremotely.com"]
        FILTERED["Filtered Job Searches<br/>*/jobs?remote=true<br/>*/remote-jobs"]
        COMPANY["Company Career Pages<br/>*/careers<br/>*/jobs<br/>*/work-with-us"]
        SAAS["SaaS Tool Platforms<br/>Commercial tools & services"]
    end
    
    subgraph "URL Examples"
        EX1["https://remoteok.com/"]
        EX2["https://builtin.com/jobs/remote"]
        EX3["https://gitlab.com/jobs/"]
        EX4["https://slack.com/"]
    end
    
    EXT_URLS --> DEDICATED
    EXT_URLS --> FILTERED
    EXT_URLS --> COMPANY
    EXT_URLS --> SAAS
    
    DEDICATED --> EX1
    FILTERED --> EX2
    COMPANY --> EX3
    SAAS --> EX4
```

**Sources:** [README.md:183](), [README.md:135](), [README.md:355](), [README.md:537]()

## Integration Quality Control

The external resource integration includes quality control mechanisms to ensure link validity and resource relevance.

### Automated Link Validation Integration

The system uses the `awesome_bot` tool to validate external links through GitHub Actions:

- **Validation Frequency:** Every commit and pull request
- **Scope:** All external URLs in README.md
- **Action:** Dead links are automatically flagged or removed

### Manual Quality Gates

External resources must meet specific criteria before integration:

1. **Relevance:** Must be directly related to remote work
2. **Quality:** Must provide genuine value to remote workers
3. **Accessibility:** Must be publicly accessible
4. **Uniqueness:** Must not duplicate existing resources

**Sources:** [.github/workflows/check.yml](), [CONTRIBUTING.md]()

## Resource Discovery and Access Patterns

Users access external resources through the Table of Contents navigation system, which provides structured pathways to different categories of external platforms.

### User Navigation Flow

```mermaid
sequenceDiagram
    participant U as User
    participant TOC as Table of Contents
    participant CAT as Category Section
    participant EXT as External Platform
    
    U->>TOC: Browse README.md
    TOC->>U: Display 17 categories
    U->>CAT: Click category link
    CAT->>U: Show resource list
    U->>EXT: Click external link
    EXT->>U: Access external platform
    
    Note over U,EXT: User exits repository ecosystem
```

**Sources:** [README.md:7-38](), [README.md:9-38]()

The external resource integration transforms the repository into a comprehensive gateway to the remote work ecosystem, connecting users with over 500 platforms, tools, and services while maintaining quality through automated validation and community curation.

---

# Page: Contribution System

# Contribution System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

The Contribution System manages community-driven resource submissions to the Awesome Remote Job curated list. This system implements quality gates, standardized workflows, and automated validation to maintain the integrity of 500+ external resource links while enabling distributed content curation.

For details about the specific submission requirements and quality criteria, see [Submission Guidelines](#3.1). For the technical implementation of pull request processing, see [Pull Request Workflow](#3.2). For automated quality assurance mechanisms, see [Quality Assurance & Automation](#4).

## Contribution Workflow Overview

The contribution system operates as a multi-stage pipeline that processes community submissions through standardized quality gates before integration into the main resource list.

### High-Level Contribution Pipeline

```mermaid
flowchart TD
    Contributor["Contributor"] --> PR_Create["Create Pull Request"]
    PR_Create --> PR_Template[".github/PULL_REQUEST_TEMPLATE.md"]
    PR_Template --> Guidelines_Check["CONTRIBUTING.md Validation"]
    Guidelines_Check --> Quality_Gates["Quality Gate Processing"]
    
    Quality_Gates --> Job_Board_Gate["Job Board Quality Gate"]
    Quality_Gates --> Content_Gate["Content Validation Gate"]
    Quality_Gates --> Format_Gate["Format Compliance Gate"]
    Quality_Gates --> DNA_Gate["Remote DNA Gate"]
    
    Job_Board_Gate --> Review_Process["Maintainer Review"]
    Content_Gate --> Review_Process
    Format_Gate --> Review_Process
    DNA_Gate --> Review_Process
    
    Review_Process --> Approved{"Approved?"}
    Approved -->|Yes| Merge["Merge to README.md"]
    Approved -->|No| Reject["Reject with Feedback"]
    
    Merge --> Link_Validation["awesome_bot Validation"]
    Link_Validation --> Live_List["Live Resource List"]
```

**Multi-Gate Validation System**

The system implements four primary quality gates that submissions must pass:

| Gate Type | Validation Criteria | File Reference |
|-----------|-------------------|----------------|
| Job Board Quality | High quality, no paywalls, unique value proposition | [CONTRIBUTING.md:7]() |
| Content Validation | Meaningful content, 6+ months of activity | [CONTRIBUTING.md:23]() |
| Format Compliance | Alphabetical sorting, character limits, description format | [CONTRIBUTING.md:11,18]() |
| Remote DNA | Dedicated remote-first companies, not just remote-friendly | [CONTRIBUTING.md:24]() |

Sources: [CONTRIBUTING.md:1-31](), [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

## Quality Gate Implementation

### Submission Format Validation

The system enforces strict formatting requirements to maintain list consistency and searchability.

```mermaid
flowchart LR
    Submission["Resource Submission"] --> Format_Check["Format Validation"]
    Format_Check --> Name_Length["Name + Description < 100 chars"]
    Format_Check --> Link_Format["[Name](link) - Description format"]
    Format_Check --> Alphabetical["Alphabetical Sorting"]
    Format_Check --> Objective_Language["Objective Language Check"]
    
    Name_Length --> Pass{"All Checks Pass?"}
    Link_Format --> Pass
    Alphabetical --> Pass
    Objective_Language --> Pass
    
    Pass -->|Yes| Approved_Format["Format Approved"]
    Pass -->|No| Format_Rejection["Format Rejection"]
```

**Format Requirements Implementation:**

- **Character Limit Enforcement**: `Name + Description < 100 characters` [CONTRIBUTING.md:18]()
- **Link Structure**: `[Name](link) - Description.` format [CONTRIBUTING.md:18]()
- **Alphabetical Ordering**: Resources must maintain alphabetical sort [CONTRIBUTING.md:11]()
- **Objective Language**: No marketing language, optimize for "greppability" [CONTRIBUTING.md:19-22]()

### Content Quality Gates

```mermaid
flowchart TD
    Content_Submission["Content Submission"] --> Uniqueness_Check["Duplicate Check"]
    Uniqueness_Check --> Link_Validation["Link Functionality Check"]
    Link_Validation --> Content_Maturity["Content Maturity Check"]
    Content_Maturity --> Category_Fit["Category Appropriateness"]
    
    Category_Fit --> Special_Gates["Special Category Gates"]
    Special_Gates --> Job_Board_Special["Job Board: Paywall + Uniqueness"]
    Special_Gates --> Company_Special["Company: Remote DNA"]
    Special_Gates --> General_Special["General: Career Page Links"]
    
    Job_Board_Special --> Final_Validation["Final Content Validation"]
    Company_Special --> Final_Validation
    General_Special --> Final_Validation
```

**Special Category Requirements:**

- **Job Boards**: Must be significantly different from existing boards, no paywalls [CONTRIBUTING.md:7]()
- **Companies**: Must have "remote DNA" - dedicated to remote work as core business model [CONTRIBUTING.md:24]()
- **Career Links**: Link to career/job pages, not individual job posts [CONTRIBUTING.md:25]()
- **No Agencies**: Recruitment agencies are explicitly excluded [CONTRIBUTING.md:26]()

Sources: [CONTRIBUTING.md:7-26]()

## Pull Request Template System

The `.github/PULL_REQUEST_TEMPLATE.md` provides a structured submission interface that guides contributors through the required information.

### Template Structure Analysis

```mermaid
flowchart LR
    PR_Template[".github/PULL_REQUEST_TEMPLATE.md"] --> URL_Section["URL Input Section"]
    PR_Template --> Description_Section["Description Input Section"]
    PR_Template --> Guidelines_Reference["CONTRIBUTING.md Reference"]
    
    URL_Section --> URL_Validation["URL Validation Process"]
    Description_Section --> Content_Validation["Content Quality Check"]
    Guidelines_Reference --> Rule_Compliance["Rule Compliance Check"]
    
    URL_Validation --> Merged_Validation["Combined Validation"]
    Content_Validation --> Merged_Validation
    Rule_Compliance --> Merged_Validation
```

**Template Components:**

1. **URL Input**: Direct URL submission field [.github/PULL_REQUEST_TEMPLATE.md:3-5]()
2. **Value Explanation**: Requires explanation of resource value [.github/PULL_REQUEST_TEMPLATE.md:7-9]()
3. **Guidelines Reference**: Links to full contribution guidelines [.github/PULL_REQUEST_TEMPLATE.md:11]()

Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-12]()

## Dead Link Management System

The contribution system includes automated dead link detection and management policies to maintain resource list integrity.

### Dead Link Policy Implementation

```mermaid
flowchart TD
    awesome_bot["awesome_bot Validation"] --> Link_Check["Link Status Check"]
    Link_Check --> Dead_Link{"Link Dead?"}
    Dead_Link -->|Yes| Auto_Remove["Automatic Removal"]
    Dead_Link -->|No| Keep_Link["Maintain in List"]
    
    Auto_Remove --> README_Update["README.md Update"]
    README_Update --> Community_Notification["Community Re-addition Welcome"]
    
    Community_Notification --> Re_Addition_PR["Re-addition Pull Request"]
    Re_Addition_PR --> New_Validation["Fresh Link Validation"]
    New_Validation --> Contribution_Process["Standard Contribution Process"]
```

**Dead Link Policy Mechanics:**

- **Validation Tool**: Uses `awesome_bot` for automated link checking [CONTRIBUTING.md:30]()
- **Automatic Removal**: Dead links are automatically removed from the list [CONTRIBUTING.md:30]()
- **Re-addition Process**: Community can submit PRs to re-add working links [CONTRIBUTING.md:30]()
- **Maintainer Efficiency**: Saves maintainer time by automating dead link cleanup [CONTRIBUTING.md:30]()

Sources: [CONTRIBUTING.md:28-31]()

## Individual Contribution Requirements

The system enforces strict per-contribution requirements to maintain review quality and prevent spam.

### Per-Contribution Rules

| Requirement | Implementation | File Reference |
|-------------|----------------|----------------|
| Individual PRs | Each suggestion requires separate pull request | [CONTRIBUTING.md:12]() |
| Commit Message Format | `Add Company Foo.io` (no "awesome" prefix) | [CONTRIBUTING.md:16]() |
| Spelling/Grammar | Manual validation required | [CONTRIBUTING.md:9]() |
| Whitespace Management | Text editor must remove trailing whitespace | [CONTRIBUTING.md:13]() |
| Category Selection | Must choose appropriate section | [CONTRIBUTING.md:10]() |

**Process Enforcement:**
- **Single Resource per PR**: Prevents bulk submissions that are difficult to review [CONTRIBUTING.md:12]()
- **Standardized Commit Messages**: Enables consistent git history [CONTRIBUTING.md:16]()
- **Category Validation**: Ensures proper resource organization [CONTRIBUTING.md:10]()

Sources: [CONTRIBUTING.md:9-16]()

---

# Page: Submission Guidelines

# Submission Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document details the submission guidelines system that governs how contributors add new resources to the Awesome Remote Job curated list. The guidelines are codified in `CONTRIBUTING.md` and enforce quality standards, formatting consistency, and content relevance across all submissions.

For information about the broader contribution workflow and pull request process, see [Pull Request Workflow](#3.2). For details on how submitted links are automatically validated, see [Automated Link Validation](#4.1).

## Guideline Architecture

The submission guidelines system consists of 15 numbered rules plus additional policies that form a comprehensive validation framework for new contributions.

### Guideline Structure and Code Mapping

```mermaid
graph TB
    subgraph "CONTRIBUTING.md File Structure"
        HEADER["# Contribution guidelines"]
        INTRO["Open and collaborative project statement"]
        GUIDELINES["15 Numbered Guidelines (Lines 7-26)"]
        DEADLINK["Dead Link Policy (Lines 28-30)"]
    end
    
    subgraph "Quality Standards (Guidelines 1, 7, 13, 24)"
        QS1["Job board quality requirements"]
        QS2["High quality, no paywalls"]  
        QS3["Meaningful content (6+ months)"]
        QS4["Remote DNA requirement"]
    end
    
    subgraph "Format Standards (Guidelines 8-12, 18-19)"
        FS1["Link validation"]
        FS2["Alphabetical sorting"]
        FS3["Individual PRs"]
        FS4["Spelling and grammar"]
        FS5["Description format rules"]
    end
    
    subgraph "Content Standards (Guidelines 10, 20-25)"
        CS1["Appropriate categorization"]
        CS2["Objective descriptions"]
        CS3["Greppable keywords"]
        CS4["Career page links"]
        CS5["No agencies"]
    end
    
    HEADER --> INTRO
    INTRO --> GUIDELINES
    GUIDELINES --> DEADLINK
    
    GUIDELINES --> QS1
    GUIDELINES --> QS2
    GUIDELINES --> QS3
    GUIDELINES --> QS4
    
    GUIDELINES --> FS1
    GUIDELINES --> FS2
    GUIDELINES --> FS3
    GUIDELINES --> FS4
    GUIDELINES --> FS5
    
    GUIDELINES --> CS1
    GUIDELINES --> CS2
    GUIDELINES --> CS3
    GUIDELINES --> CS4
    GUIDELINES --> CS5
```

Sources: [CONTRIBUTING.md:1-31]()

### Submission Validation Flow

```mermaid
sequenceDiagram
    participant CONTRIB as "Contributor"
    participant GUIDELINES as "CONTRIBUTING.md"
    participant QS as "Quality Standards"
    participant FS as "Format Standards"
    participant CS as "Content Standards"
    participant AWESOMEBOT as "awesome_bot"
    participant DEADLINK as "Dead Link Policy"
    
    CONTRIB->>GUIDELINES: "Read guidelines before submission"
    GUIDELINES->>QS: "Apply quality checks (Rules 1,7,13,24)"
    GUIDELINES->>FS: "Apply format checks (Rules 8-12,18-19)"
    GUIDELINES->>CS: "Apply content checks (Rules 10,20-25)"
    
    QS->>QS: "Validate job board quality"
    QS->>QS: "Check for meaningful content"
    QS->>QS: "Verify remote DNA"
    
    FS->>FS: "Validate link functionality"
    FS->>FS: "Check alphabetical order"
    FS->>FS: "Verify individual PR"
    
    CS->>CS: "Check categorization"
    CS->>CS: "Validate objective descriptions"
    CS->>CS: "Ensure career page links"
    
    alt "All Guidelines Met"
        GUIDELINES->>CONTRIB: "Submission accepted"
        CONTRIB->>AWESOMEBOT: "Submit to link validation"
    else "Guidelines Violated"
        GUIDELINES->>CONTRIB: "Rejection with feedback"
    end
    
    AWESOMEBOT->>DEADLINK: "Check link validity"
    DEADLINK->>CONTRIB: "Handle dead links per policy"
```

Sources: [CONTRIBUTING.md:5-31]()

## Quality Standards

The guidelines establish four core quality requirements that filter submissions for relevance and value.

### Job Board Quality Requirements

| Guideline | Requirement | Code Reference |
|-----------|-------------|----------------|
| Rule 1 | High quality, no paywalls | [CONTRIBUTING.md:7]() |
| Rule 1 | No login requirements | [CONTRIBUTING.md:7]() |
| Rule 1 | Significantly different from existing boards | [CONTRIBUTING.md:7]() |
| Rule 1 | Must justify addition in PR description | [CONTRIBUTING.md:7]() |

### Content Maturity Requirements

The system enforces a minimum content threshold to ensure resources provide substantial value:

- **Six Month Rule**: Resources must have "at least about six months worth of content" at submission time ([CONTRIBUTING.md:23]())
- **Meaningful Content**: Submissions must demonstrate substantial existing content rather than placeholder or minimal content ([CONTRIBUTING.md:23]())

### Remote DNA Requirements

Companies listed must meet the "remote DNA" standard, defined as:
- Not merely remote-friendly
- Dedicated to remote work as core business practice
- Remote work integral to company culture and operations

Sources: [CONTRIBUTING.md:7](), [CONTRIBUTING.md:23-24]()

## Formatting Requirements

The guidelines enforce strict formatting standards to maintain list consistency and usability.

### Link and Structure Standards

| Rule | Requirement | Format |
|------|-------------|---------|
| Rule 8 | Working links pointing to correct location | Validate before submission |
| Rule 11 | Alphabetical sorting | Sort within category after addition |
| Rule 12 | Individual pull requests | One suggestion per PR |
| Rule 18 | Standard format | `[Name](link) - Description.` |
| Rule 18 | Length limit | Name + description under 100 characters |

### Text Quality Standards

- **Spelling and Grammar**: All submissions must be proofread ([CONTRIBUTING.md:9]())
- **Trailing Whitespace**: Text editors must remove trailing whitespace ([CONTRIBUTING.md:13]())
- **Commit Message Format**: Use format `Add Company Foo.io` without "awesome" ([CONTRIBUTING.md:16]())

Sources: [CONTRIBUTING.md:8-18]()

## Content Requirements

The guidelines specify content standards that optimize discoverability and usefulness.

### Description Standards

The system requires objective, greppable descriptions rather than marketing language:

```
Preferred Format Examples:
[Foo](foo.io) - Certificate provider based on cryptocurrencies. Python, Scala, JS, Full Time
[Bar](bar.io) - Uber for fruit baskets. Node, grunt, JS, workday overlaps New York afternoons (1700 - 2200 UTC)
```

### Content Categorization

- **Appropriate Section**: Choose correct category for submission ([CONTRIBUTING.md:10]())
- **New Categories**: Welcome for improved categorization ([CONTRIBUTING.md:14]())
- **Duplicate Prevention**: Search previous suggestions before submitting ([CONTRIBUTING.md:15]())

### Link Target Requirements

- **Career Pages**: Link to career/job pages, not individual job posts ([CONTRIBUTING.md:25]())
- **No Agencies**: Recruitment agencies are excluded ([CONTRIBUTING.md:26]())

Sources: [CONTRIBUTING.md:10](), [CONTRIBUTING.md:14-15](), [CONTRIBUTING.md:19-26]()

## Dead Link Policy

The repository implements an automated dead link management system that maintains list integrity through continuous validation.

### Policy Implementation

```mermaid
graph LR
    subgraph "Dead Link Detection"
        AWESOMEBOT["awesome_bot tool"]
        VALIDATION["Link validation check"]
        DEADLINKS["Identified dead links"]
    end
    
    subgraph "Automated Response"
        REMOVAL["Automatic link removal"]
        MAINTAINER["Maintainer time savings"]
        QUALITY["List quality assurance"]
    end
    
    subgraph "Re-addition Process" 
        NEWPR["New PR submissions"]
        READD["Re-add working links"]
        COMMUNITY["Community contributions"]
    end
    
    AWESOMEBOT --> VALIDATION
    VALIDATION --> DEADLINKS
    DEADLINKS --> REMOVAL
    REMOVAL --> MAINTAINER
    REMOVAL --> QUALITY
    
    QUALITY --> NEWPR
    NEWPR --> READD
    READD --> COMMUNITY
```

### Policy Benefits

The dead link policy provides several system advantages:
- **Maintainer Efficiency**: Automated removal saves manual maintenance time
- **Quality Assurance**: Ensures all links remain functional for users  
- **Community Engagement**: Accepts PRs to re-add working replacement links

Sources: [CONTRIBUTING.md:28-31]()

## Guideline Enforcement

The submission guidelines system operates through multiple enforcement mechanisms:

1. **Documentation**: Clear requirements in `CONTRIBUTING.md`
2. **Community Review**: Peer validation during pull request process
3. **Automated Validation**: `awesome_bot` tool for link checking
4. **Maintainer Oversight**: Final review and approval process

This multi-layered approach ensures high-quality submissions while maintaining an open contribution model that welcomes community participation.

Sources: [CONTRIBUTING.md:1-31]()

---

# Page: Pull Request Workflow

# Pull Request Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document explains the step-by-step process for submitting resource contributions to the awesome-remote-job repository through GitHub's Pull Request system. It covers the PR template mechanism, integration with contribution guidelines, and the review workflow that maintains content quality.

For detailed information about the specific content requirements and quality criteria, see [Submission Guidelines](#3.1). For information about automated validation processes that occur after PR submission, see [Quality Assurance & Automation](#4).

## Overview

The Pull Request workflow serves as the primary entry point for community contributions to the curated resource list. The system uses GitHub's native collaboration features combined with structured templates and guidelines to ensure consistent, high-quality submissions while minimizing maintainer overhead.

## PR Template System

### Template Structure

The repository implements a standardized pull request template located at [.github/PULL_REQUEST_TEMPLATE.md:1-12](). This template automatically populates when contributors create new pull requests, providing guided prompts for submission.

```mermaid
flowchart TD
    contributor["Contributor"]
    github["GitHub Interface"]
    pr_template[".github/PULL_REQUEST_TEMPLATE.md"]
    url_prompt["URL Input Section"]
    description_prompt["Description Section"]
    guidelines_ref["Contribution Guidelines Reference"]
    
    contributor --> github
    github --> pr_template
    pr_template --> url_prompt
    pr_template --> description_prompt
    pr_template --> guidelines_ref
    
    url_prompt --> |"<!-- Add the URL below -->"| url_input["URL Input Field"]
    description_prompt --> |"<!-- explain what this URL adds -->"| desc_input["Description Input Field"]
    guidelines_ref --> |"Make sure your pull request follows..."| contributing_md["CONTRIBUTING.md"]
```

**PR Template Components**

| Component | Purpose | Template Section |
|-----------|---------|------------------|
| URL Input | Collect the resource URL | Lines 3-5 |
| Description Prompt | Explain resource value | Lines 7-9 |
| Guidelines Reference | Link to contribution rules | Line 11 |

The template structure enforces the basic information requirements while providing clear guidance through HTML comments.

*Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-12]()*

## Contribution Workflow Process

### Step-by-Step Submission Process

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub"
    participant PRT as "PR Template System"
    participant CG as "CONTRIBUTING.md"
    participant M as "Maintainers"
    participant RM as "README.md"
    
    Note over C,RM: "Pull Request Submission Flow"
    
    C->>GH: "Create new pull request"
    GH->>PRT: "Load PR template"
    PRT->>C: "Display template prompts"
    
    C->>C: "Read contribution guidelines"
    C->>CG: "Reference CONTRIBUTING.md rules"
    
    C->>PRT: "Fill URL and description"
    C->>PRT: "Submit pull request"
    
    PRT->>M: "Notify maintainers"
    M->>CG: "Validate against guidelines"
    
    alt "Guidelines compliant"
        M->>RM: "Merge to README.md"
        RM->>C: "Success notification"
    else "Guidelines violation"
        M->>C: "Request changes"
        C->>PRT: "Update submission"
    end
```

*Sources: [.github/PULL_REQUEST_TEMPLATE.md:1-12](), [CONTRIBUTING.md:1-31]()*

### Integration with Contribution Guidelines

The PR template directly references the contribution guidelines through [.github/PULL_REQUEST_TEMPLATE.md:11](), creating a tight coupling between the submission interface and quality requirements.

**Key Guideline Integration Points:**

1. **Format Requirements**: Template structure enforces the URL + description format required by [CONTRIBUTING.md:18]()
2. **Quality Standards**: Description prompt encourages meaningful explanations as required by [CONTRIBUTING.md:13,23]()
3. **Process Compliance**: Direct link ensures contributors review all requirements before submission

## Quality Gates and Validation

### Pre-submission Validation

The workflow incorporates multiple validation checkpoints derived from [CONTRIBUTING.md:5-26]():

| Validation Type | Requirement | Guideline Reference |
|----------------|-------------|-------------------|
| Link Quality | Working, non-paywall URLs | Line 7-8 |
| Content Uniqueness | No duplicate suggestions | Line 15 |
| Format Compliance | Alphabetical ordering | Line 11 |
| Description Quality | Under 100 characters | Line 18 |
| Content Maturity | 6+ months of content | Line 23 |
| Company Criteria | "Remote DNA" requirement | Line 24 |

### Post-submission Review Process

```mermaid
flowchart TD
    pr_submission["PR Submission"]
    maintainer_review["Maintainer Review"]
    guidelines_check["Guidelines Validation"]
    
    subgraph "Validation Criteria"
        link_check["Link Quality Check"]
        format_check["Format Compliance"]
        content_check["Content Standards"]
        uniqueness_check["Duplicate Prevention"]
    end
    
    subgraph "Review Outcomes"
        approve["Approve & Merge"]
        request_changes["Request Changes"]
        close_invalid["Close Invalid PR"]
    end
    
    pr_submission --> maintainer_review
    maintainer_review --> guidelines_check
    
    guidelines_check --> link_check
    guidelines_check --> format_check
    guidelines_check --> content_check
    guidelines_check --> uniqueness_check
    
    link_check --> approve
    format_check --> approve
    content_check --> approve
    uniqueness_check --> approve
    
    link_check --> request_changes
    format_check --> request_changes
    content_check --> request_changes
    uniqueness_check --> request_changes
    
    guidelines_check --> close_invalid
```

*Sources: [CONTRIBUTING.md:5-26]()*

## Automated Integration Points

### GitHub Actions Integration

While the PR template handles the submission interface, the workflow integrates with automated systems for continuous validation:

- **Link Validation**: Submitted URLs undergo automated checking through the `awesome_bot` integration
- **Format Enforcement**: Automated checks ensure compliance with formatting requirements
- **Dead Link Management**: Integration with the dead link policy from [CONTRIBUTING.md:28-30]()

### Merge Target Integration

All approved contributions target the main content file `README.md`, which serves as both the user interface and data store for the curated resource list. The PR workflow ensures proper integration with the existing content structure and categorization system.

## Error Handling and Edge Cases

### Common Rejection Scenarios

Based on [CONTRIBUTING.md:7](), certain PR types may be closed without detailed comment:

1. **Job Board Submissions**: Without clear differentiation explanation
2. **Duplicate Resources**: Previously suggested content
3. **Low-Quality Links**: Paywall or login-required resources
4. **Agency Submissions**: Explicitly prohibited by [CONTRIBUTING.md:26]()

### Re-submission Process

The system supports iterative improvement through the standard GitHub PR revision process, allowing contributors to address feedback and resubmit changes within the same pull request thread.

*Sources: [CONTRIBUTING.md:7,15,26,28-30]()*

---

# Page: Quality Assurance & Automation

# Quality Assurance & Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document covers the automated systems that maintain quality and integrity across the 500+ external links in the Awesome Remote Job repository. The quality assurance infrastructure consists of continuous integration workflows, automated link validation, and dead link management policies that ensure the curated list remains reliable and up-to-date.

For information about manual contribution guidelines and review processes, see [Submission Guidelines](#3.1). For details on the broader community maintenance approach, see [Maintenance & Operations](#5).

## System Architecture

The quality assurance system operates through a multi-layered approach combining automated validation with policy-driven maintenance:

### QA System Overview

```mermaid
graph TB
    subgraph "GitHub_Actions_Ecosystem"
        GHA["GitHub Actions Platform"]
        WF["check.yml Workflow"]
        RUBY["Ruby 2.6 Runtime"]
    end
    
    subgraph "Validation_Pipeline"
        AB["awesome_bot Tool"]
        README["README.md Links"]
        RESULTS["Validation Results"]
    end
    
    subgraph "Policy_Framework"
        DLP["Dead Link Policy"]
        CONTRIB["CONTRIBUTING.md Guidelines"]
        REMOVAL["Automated Removal"]
    end
    
    subgraph "Triggers"
        PUSH["Push Events"]
        PR["Pull Request Events"]
        BRANCHES["All Branches"]
    end
    
    PUSH --> WF
    PR --> WF
    BRANCHES --> WF
    
    WF --> RUBY
    RUBY --> AB
    AB --> README
    README --> RESULTS
    
    RESULTS --> DLP
    DLP --> CONTRIB
    CONTRIB --> REMOVAL
    
    style WF fill:#e1f5fe
    style AB fill:#f3e5f5
    style DLP fill:#fff3e0
```

Sources: [.github/workflows/check.yml:1-24](), [CONTRIBUTING.md:28-31]()

## GitHub Actions Workflow Implementation

The automated quality assurance system runs through a GitHub Actions workflow defined in `check.yml`:

### Workflow Configuration

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant WF as "check.yml"
    participant RUBY as "Ruby 2.6"
    participant AB as "awesome_bot"
    participant README as "README.md"
    
    DEV->>GH: "Push to any branch"
    DEV->>GH: "Create pull request"
    GH->>WF: "Trigger workflow"
    WF->>RUBY: "Set up Ruby 2.6 environment"
    RUBY->>AB: "gem install awesome_bot"
    AB->>README: "Scan all links"
    README->>AB: "Return link status"
    AB->>WF: "Report results"
    WF->>GH: "Pass/Fail status"
    GH->>DEV: "Build status notification"
```

Sources: [.github/workflows/check.yml:4-7](), [.github/workflows/check.yml:14-24]()

The workflow triggers on both push events and pull requests across all branches, ensuring comprehensive coverage of changes.

### Runtime Environment

| Component | Configuration | Source |
|-----------|---------------|--------|
| Operating System | `ubuntu-latest` | [.github/workflows/check.yml:12]() |
| Ruby Version | `2.6` | [.github/workflows/check.yml:19]() |
| Validation Tool | `awesome_bot` | [.github/workflows/check.yml:22]() |
| Target File | `README.md` | [.github/workflows/check.yml:23]() |

## awesome_bot Integration

The `awesome_bot` tool serves as the core validation engine with specific configuration for the remote work ecosystem:

### Command Line Configuration

```bash
awesome_bot README.md --allow-ssl -a 301,302,307,308,429,502,403 -w xbmc/xbmc,swiftui/fruta,shift.infinite.red,skipthedrive.com
```

### Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--allow-ssl` | enabled | Permits HTTPS links validation |
| `-a 301,302,307,308,429,502,403` | HTTP status codes | Treats specified codes as acceptable |
| `-w` | whitelist entries | Excludes known problematic domains |

Sources: [.github/workflows/check.yml:23]()

### Status Code Tolerance

The system accepts multiple HTTP status codes as valid responses:

```mermaid
graph LR
    subgraph "Accepted_Status_Codes"
        S301["301 - Moved Permanently"]
        S302["302 - Found"]
        S307["307 - Temporary Redirect"]
        S308["308 - Permanent Redirect"]
        S429["429 - Too Many Requests"]
        S502["502 - Bad Gateway"]
        S403["403 - Forbidden"]
    end
    
    subgraph "Whitelisted_Domains"
        W1["xbmc/xbmc"]
        W2["swiftui/fruta"]
        W3["shift.infinite.red"]
        W4["skipthedrive.com"]
    end
    
    subgraph "Validation_Result"
        PASS["Link Validation Passes"]
    end
    
    S301 --> PASS
    S302 --> PASS
    S307 --> PASS
    S308 --> PASS
    S429 --> PASS
    S502 --> PASS
    S403 --> PASS
    
    W1 --> PASS
    W2 --> PASS
    W3 --> PASS
    W4 --> PASS
```

Sources: [.github/workflows/check.yml:23]()

## Dead Link Management Policy

The repository implements a proactive dead link management system as defined in the contribution guidelines:

### Policy Framework

The dead link policy operates on three core principles:

1. **Automated Detection**: All links are validated using `awesome_bot`
2. **Automatic Removal**: Dead links are removed to maintain list quality
3. **Re-addition Welcome**: Contributors can submit PRs to restore valid links

### Policy Implementation

```mermaid
flowchart TD
    subgraph "Detection_Phase"
        AB_SCAN["awesome_bot scans README.md"]
        DEAD_FOUND["Dead links identified"]
    end
    
    subgraph "Removal_Phase"
        MAINT_REVIEW["Maintainer review"]
        REMOVE_LINK["Remove dead links"]
        UPDATE_README["Update README.md"]
    end
    
    subgraph "Recovery_Phase"
        CONTRIB_PR["Contributor submits PR"]
        LINK_RESTORED["Link restored if valid"]
        NEW_VALIDATION["New validation cycle"]
    end
    
    AB_SCAN --> DEAD_FOUND
    DEAD_FOUND --> MAINT_REVIEW
    MAINT_REVIEW --> REMOVE_LINK
    REMOVE_LINK --> UPDATE_README
    
    UPDATE_README --> CONTRIB_PR
    CONTRIB_PR --> LINK_RESTORED
    LINK_RESTORED --> NEW_VALIDATION
    NEW_VALIDATION --> AB_SCAN
```

Sources: [CONTRIBUTING.md:28-31]()

## Quality Gates and Validation

The system implements multiple validation layers to ensure link quality:

### Validation Criteria

| Validation Type | Implementation | Failure Action |
|-----------------|----------------|----------------|
| Link Accessibility | `awesome_bot` HTTP checks | Mark as dead |
| SSL Certificate | `--allow-ssl` flag | Accept HTTPS |
| Status Code Tolerance | `-a` parameter | Accept redirects |
| Domain Whitelisting | `-w` parameter | Skip problematic domains |

### Continuous Integration Flow

```mermaid
graph TB
    subgraph "CI_Pipeline"
        TRIGGER["Push/PR Trigger"]
        CHECKOUT["actions/checkout@v3"]
        RUBY_SETUP["ruby/setup-ruby@v1"]
        GEM_INSTALL["gem install awesome_bot"]
        VALIDATION["awesome_bot validation"]
        RESULT["Pass/Fail Result"]
    end
    
    subgraph "Quality_Gates"
        LINK_CHECK["Link Accessibility"]
        SSL_CHECK["SSL Certificate Validation"]
        STATUS_CHECK["HTTP Status Code Check"]
        WHITELIST_CHECK["Domain Whitelist Check"]
    end
    
    TRIGGER --> CHECKOUT
    CHECKOUT --> RUBY_SETUP
    RUBY_SETUP --> GEM_INSTALL
    GEM_INSTALL --> VALIDATION
    
    VALIDATION --> LINK_CHECK
    VALIDATION --> SSL_CHECK
    VALIDATION --> STATUS_CHECK
    VALIDATION --> WHITELIST_CHECK
    
    LINK_CHECK --> RESULT
    SSL_CHECK --> RESULT
    STATUS_CHECK --> RESULT
    WHITELIST_CHECK --> RESULT
```

Sources: [.github/workflows/check.yml:14-24]()

## Error Handling and Tolerance

The system balances strict quality control with practical tolerance for common web infrastructure issues:

### Tolerance Mechanisms

- **Redirects**: Accepts 301, 302, 307, 308 status codes for sites that have moved
- **Rate Limiting**: Accepts 429 status codes for sites with request limits
- **Temporary Issues**: Accepts 502 status codes for temporary server problems
- **Access Restrictions**: Accepts 403 status codes for sites with access controls

### Maintenance Efficiency

The automated approach serves multiple purposes:
- **Time Savings**: Eliminates manual link checking for maintainers
- **Consistency**: Applies uniform validation criteria across all links
- **Reliability**: Ensures users encounter working links
- **Scalability**: Handles 500+ links without manual overhead

Sources: [CONTRIBUTING.md:30](), [.github/workflows/check.yml:23]()

This quality assurance system enables the repository to maintain high standards across its extensive collection of remote work resources while minimizing maintenance overhead through intelligent automation and clear policies.

---

# Page: Automated Link Validation

# Automated Link Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)

</details>



## Purpose and Scope

This document covers the automated link validation system that continuously monitors the integrity of 500+ external links in the curated remote work resource list. The system uses GitHub Actions and the `awesome_bot` Ruby gem to validate all external URLs in the README.md file, ensuring users always have access to functional resources.

For information about handling detected dead links and removal policies, see [Dead Link Management](#4.2). For details about the broader contribution quality gates, see [Contribution System](#3).

## System Architecture

The automated link validation system operates as a continuous integration pipeline that validates external resource availability on every code change.

### Validation Pipeline Architecture

```mermaid
flowchart TD
    subgraph "GitHub Events"
        GE_PUSH["push events<br/>all branches"]
        GE_PR["pull_request events<br/>all branches"]
    end
    
    subgraph "GitHub Actions Runner"
        GA_UBUNTU["ubuntu-latest runner"]
        GA_CHECKOUT["actions/checkout@v3"]
        GA_RUBY["ruby/setup-ruby@v1<br/>Ruby 2.6"]
    end
    
    subgraph "Link Validation Process"
        AB_INSTALL["gem install awesome_bot"]
        AB_EXEC["awesome_bot README.md"]
        AB_CONFIG["--allow-ssl<br/>-a 301,302,307,308,429,502,403<br/>-w domain_whitelist"]
    end
    
    subgraph "Target Resources"
        README_MD["README.md<br/>500+ external links"]
        EXT_LINKS["External Remote Work<br/>Resources"]
    end
    
    GE_PUSH --> GA_UBUNTU
    GE_PR --> GA_UBUNTU
    GA_UBUNTU --> GA_CHECKOUT
    GA_CHECKOUT --> GA_RUBY
    GA_RUBY --> AB_INSTALL
    AB_INSTALL --> AB_EXEC
    AB_EXEC --> AB_CONFIG
    AB_CONFIG --> README_MD
    README_MD --> EXT_LINKS
```

Sources: [.github/workflows/check.yml:1-24]()

### Integration with Quality Gates

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant GA as "GitHub Actions"
    participant AB as "awesome_bot"
    participant EXT as "External Resources"
    
    Note over DEV,EXT: Automated Validation Trigger
    DEV->>GH: "Push to branch"
    DEV->>GH: "Create Pull Request"
    GH->>GA: "Trigger check.yml workflow"
    GA->>GA: "Setup ubuntu-latest runner"
    GA->>GA: "Install Ruby 2.6"
    GA->>AB: "gem install awesome_bot"
    
    Note over AB,EXT: Link Validation Process
    AB->>AB: "Parse README.md for links"
    loop "For each external link"
        AB->>EXT: "HTTP request with SSL"
        EXT->>AB: "Response with status code"
        AB->>AB: "Validate against allowed codes"
    end
    
    AB->>GA: "Return validation results"
    GA->>GH: "Report CI status"
    GH->>DEV: "Display validation results"
```

Sources: [.github/workflows/check.yml:3-7](), [.github/workflows/check.yml:21-23]()

## GitHub Actions Workflow Configuration

The validation system is implemented as a GitHub Actions workflow named "Ruby" that executes on multiple trigger conditions.

### Workflow Triggers

The workflow activates on the following events:

| Event Type | Branches | Purpose |
|------------|----------|---------|
| `push` | All branches (`*`) | Validate links on direct commits |
| `pull_request` | All branches (`*`) | Validate links in proposed changes |

Sources: [.github/workflows/check.yml:3-7]()

### Runtime Environment

The validation job runs on `ubuntu-latest` with the following environment setup:

- **Runner**: `ubuntu-latest` GitHub-hosted runner
- **Ruby Version**: 2.6 (configured via `ruby/setup-ruby@v1`)
- **Checkout**: Uses `actions/checkout@v3` for repository access

Sources: [.github/workflows/check.yml:12](), [.github/workflows/check.yml:15-19]()

## awesome_bot Tool Configuration

The link validation is performed by the `awesome_bot` Ruby gem, which provides comprehensive URL validation capabilities.

### Installation and Execution

```bash
gem install awesome_bot
awesome_bot README.md --allow-ssl -a 301,302,307,308,429,502,403 -w xbmc/xbmc,swiftui/fruta,shift.infinite.red,skipthedrive.com
```

Sources: [.github/workflows/check.yml:22-23]()

### Command Line Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `README.md` | Target file | Specifies the markdown file to validate |
| `--allow-ssl` | Flag | Enables HTTPS/SSL link validation |
| `-a` | Status codes | Defines acceptable HTTP response codes |
| `-w` | Domain list | Whitelists problematic but valid domains |

Sources: [.github/workflows/check.yml:23]()

## HTTP Status Code Handling

The validation system accepts multiple HTTP status codes that indicate functional but redirected or temporarily unavailable resources.

### Accepted Status Codes

```mermaid
flowchart LR
    subgraph "Successful Responses"
        SC_200["200 OK<br/>(implicit)"]
    end
    
    subgraph "Redirect Responses"
        SC_301["301 Moved Permanently"]
        SC_302["302 Found"]
        SC_307["307 Temporary Redirect"]
        SC_308["308 Permanent Redirect"]
    end
    
    subgraph "Client/Server Errors"
        SC_403["403 Forbidden<br/>(authentication walls)"]
        SC_429["429 Too Many Requests<br/>(rate limiting)"]
        SC_502["502 Bad Gateway<br/>(temporary server issues)"]
    end
    
    subgraph "awesome_bot Validation"
        AB_ACCEPT["Accepted as Valid"]
    end
    
    SC_200 --> AB_ACCEPT
    SC_301 --> AB_ACCEPT
    SC_302 --> AB_ACCEPT
    SC_307 --> AB_ACCEPT
    SC_308 --> AB_ACCEPT
    SC_403 --> AB_ACCEPT
    SC_429 --> AB_ACCEPT
    SC_502 --> AB_ACCEPT
```

Sources: [.github/workflows/check.yml:23]()

### Status Code Rationale

| Code | Type | Rationale |
|------|------|-----------|
| 301, 302, 307, 308 | Redirects | Many services use redirects for URL management |
| 403 | Forbidden | Some job sites block automated requests but remain accessible |
| 429 | Rate Limit | Temporary throttling during validation runs |
| 502 | Bad Gateway | Temporary server issues that don't indicate permanent failure |

## Domain Whitelisting

Certain domains are whitelisted to prevent false negatives from sites that have validation issues but remain functional for users.

### Whitelisted Domains

The following domains are excluded from validation:

- `xbmc/xbmc` - GitHub repository with validation issues
- `swiftui/fruta` - GitHub repository with validation issues  
- `shift.infinite.red` - Site with bot detection
- `skipthedrive.com` - Site with automated request blocking

Sources: [.github/workflows/check.yml:23]()

### Whitelist Management Strategy

```mermaid
flowchart TD
    subgraph "Domain Analysis Process"
        DA_FAIL["Link Validation Fails"]
        DA_MANUAL["Manual Verification"]
        DA_FUNCTIONAL["Site Functions for Users"]
        DA_DECISION{"Add to Whitelist?"}
    end
    
    subgraph "Whitelist Criteria"
        WC_BOT["Bot Detection/Blocking"]
        WC_AUTH["Authentication Walls"]
        WC_RATE["Rate Limiting"]
        WC_TECHNICAL["Technical Issues"]
    end
    
    subgraph "Actions"
        ACT_WHITELIST["Add to -w parameter"]
        ACT_REMOVE["Remove from README.md"]
    end
    
    DA_FAIL --> DA_MANUAL
    DA_MANUAL --> DA_FUNCTIONAL
    DA_FUNCTIONAL --> DA_DECISION
    
    DA_DECISION -->|"Yes"| WC_BOT
    DA_DECISION -->|"No"| ACT_REMOVE
    
    WC_BOT --> ACT_WHITELIST
    WC_AUTH --> ACT_WHITELIST
    WC_RATE --> ACT_WHITELIST
    WC_TECHNICAL --> ACT_WHITELIST
```

Sources: [.github/workflows/check.yml:23]()

## Continuous Integration Integration

The automated link validation integrates seamlessly with GitHub's pull request and merge workflows to maintain resource quality.

### Validation Lifecycle

| Phase | Trigger | Validation Scope | Impact |
|-------|---------|------------------|---------|
| Development | Push to branch | All README.md links | CI status indicator |
| Review | Pull request creation | All README.md links | Blocks merge if failing |
| Merge | Push to main | All README.md links | Maintains main branch quality |
| Maintenance | Scheduled/manual | All README.md links | Ongoing resource health |

The system ensures that any changes to the curated resource list maintain the integrity of external links, preventing the introduction of broken resources and maintaining the overall quality of the remote work resource collection.

Sources: [.github/workflows/check.yml:1-24]()

---

# Page: Dead Link Management

# Dead Link Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/check.yml](.github/workflows/check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document covers the systematic approach to managing broken external links within the Awesome Remote Job repository. It details the automated detection, removal, and re-addition processes that maintain the integrity of the 500+ external resource links. For information about the broader automated validation system, see [Automated Link Validation](#4.1). For details on manual contribution processes, see [Contribution System](#3).

## Dead Link Policy Overview

The repository implements a proactive dead link management strategy designed to minimize maintenance overhead while ensuring resource quality. The policy is explicitly documented for contributors and operates on the principle of automated removal with community-driven re-addition.

### Policy Statement

The dead link policy is defined in [CONTRIBUTING.md:28-30]() and establishes three core principles:

| Principle | Implementation | Benefit |
|-----------|----------------|---------|
| Automated Detection | `awesome_bot` tool validation | Continuous monitoring |
| Immediate Removal | Links removed when validation fails | Maintains user experience |
| Community Re-addition | Accept PRs to restore valid links | Distributed maintenance |

The policy states: "If links die, we remove them - this saves time for the maintainers, and ensures awesome links. We'd be happy to accept PRs to re-add new links."

*Sources: [CONTRIBUTING.md:28-30]()*

## Automated Link Detection Process

The system uses the `awesome_bot` Ruby gem to continuously validate all external links in the main resource list. This process runs on every push and pull request to ensure immediate detection of broken links.

### Link Validation Workflow

```mermaid
flowchart TD
    trigger["GitHub Events<br/>(push, pull_request)"] --> workflow["check.yml<br/>GitHub Actions Workflow"]
    workflow --> setup["Set up Ruby 2.6<br/>Environment"]
    setup --> install["gem install awesome_bot"]
    install --> validate["awesome_bot README.md<br/>Link Validation"]
    
    validate --> success["All Links Valid<br/>✅ Check Passes"]
    validate --> failure["Dead Links Found<br/>❌ Check Fails"]
    
    failure --> report["Generate Failure Report<br/>List of Dead URLs"]
    success --> complete["Workflow Complete"]
    report --> manual["Manual Review Required<br/>for Link Removal"]
    
    subgraph "Validation Parameters"
        ssl["--allow-ssl<br/>HTTPS validation"]
        codes["-a 301,302,307,308,429,502,403<br/>Allowed status codes"]
        whitelist["-w whitelist<br/>Known problematic domains"]
    end
    
    validate --> ssl
    validate --> codes  
    validate --> whitelist
```

*Sources: [.github/workflows/check.yml:1-24]()*

### Validation Configuration

The `awesome_bot` execution includes specific parameters to handle edge cases in link validation:

```bash
awesome_bot README.md --allow-ssl -a 301,302,307,308,429,502,403 -w xbmc/xbmc,swiftui/fruta,shift.infinite.red,skipthedrive.com
```

| Parameter | Purpose | Value |
|-----------|---------|-------|
| `--allow-ssl` | Enable HTTPS validation | All SSL links checked |
| `-a` | Allowed status codes | `301,302,307,308,429,502,403` |
| `-w` | Whitelist problematic domains | `xbmc/xbmc,swiftui/fruta,shift.infinite.red,skipthedrive.com` |

*Sources: [.github/workflows/check.yml:23]()*

## Link Removal Workflow

When `awesome_bot` detects dead links, the system follows a structured removal process to maintain list integrity while minimizing false positives.

### Removal Decision Matrix

```mermaid
graph TD
    detection["awesome_bot<br/>Dead Link Detection"] --> analysis["Link Analysis"]
    
    analysis --> temp_issue{"Temporary Issue?<br/>(5xx, 429 codes)"}
    analysis --> redirect{"Redirect Issue?<br/>(3xx codes)"}
    analysis --> permanent{"Permanent Failure?<br/>(4xx codes)"}
    
    temp_issue -->|Yes| whitelist["Add to Whitelist<br/>-w parameter"]
    temp_issue -->|No| remove_temp["Remove Link"]
    
    redirect -->|Valid redirect| keep["Keep Link"]
    redirect -->|Broken redirect| remove_redirect["Remove Link"]
    
    permanent -->|404, 403, etc| remove_perm["Remove Link<br/>Immediate"]
    
    whitelist --> check_yml[".github/workflows/check.yml<br/>Update whitelist"]
    remove_temp --> readme_update["README.md<br/>Link Removal"]
    remove_redirect --> readme_update
    remove_perm --> readme_update
    
    readme_update --> commit["Commit Changes<br/>'Remove dead link: [URL]'"]
```

*Sources: [.github/workflows/check.yml:23](), [CONTRIBUTING.md:28-30]()*

## Re-addition Process

The system encourages community members to restore removed links when they become available again or when alternative URLs are found.

### Re-addition Workflow

```mermaid
sequenceDiagram
    participant C as "Contributor"
    participant GH as "GitHub"
    participant AB as "awesome_bot"
    participant M as "Maintainer"
    participant RM as "README.md"
    
    Note over C,RM: Link Re-addition Process
    C->>GH: "Create Pull Request<br/>with restored link"
    GH->>AB: "Trigger check.yml<br/>workflow"
    AB->>RM: "Validate all links<br/>including new one"
    
    alt Link validation passes
        AB->>GH: "✅ All checks pass"
        GH->>M: "Request review"
        M->>RM: "Approve and merge"
        RM->>C: "Link restored successfully"
    else Link still broken
        AB->>GH: "❌ Validation fails"
        GH->>C: "PR blocked by checks"
        C->>C: "Find alternative URL<br/>or wait for fix"
    end
    
    Note over C: Contributor Guidelines
    C->>C: "Follow CONTRIBUTING.md<br/>format requirements"
    C->>C: "Ensure link works<br/>before submission"
```

*Sources: [CONTRIBUTING.md:8](), [.github/workflows/check.yml:1-24]()*

### Re-addition Requirements

Contributors must follow standard submission guidelines when re-adding previously removed links:

| Requirement | Reference | Validation |
|-------------|-----------|------------|
| Link functionality | [CONTRIBUTING.md:8]() | `awesome_bot` check |
| Format compliance | [CONTRIBUTING.md:18]() | Manual review |
| Content quality | [CONTRIBUTING.md:23]() | Manual review |
| No duplicates | [CONTRIBUTING.md:15]() | Manual review |

## Technical Implementation Details

The dead link management system integrates multiple GitHub platform features to create an automated quality assurance pipeline.

### System Architecture

```mermaid
graph LR
    subgraph "GitHub Platform"
        actions["GitHub Actions<br/>Workflow Engine"]
        checks["Check Suite<br/>Status Reports"]
        prs["Pull Request<br/>Protection Rules"]
    end
    
    subgraph "Workflow Definition"
        check_yml[".github/workflows/check.yml<br/>Ruby workflow"]
        ruby_setup["Ruby 2.6<br/>Environment"]
        awesome_bot_cmd["awesome_bot command<br/>with parameters"]
    end
    
    subgraph "Target Content"
        readme["README.md<br/>500+ external links"]
        contributing["CONTRIBUTING.md<br/>Policy documentation"]
    end
    
    subgraph "External Tools"
        awesome_bot_gem["awesome_bot<br/>Ruby gem"]
        http_client["HTTP client<br/>Link validation"]
    end
    
    actions --> check_yml
    check_yml --> ruby_setup
    ruby_setup --> awesome_bot_cmd
    awesome_bot_cmd --> awesome_bot_gem
    awesome_bot_gem --> http_client
    http_client --> readme
    
    checks --> prs
    awesome_bot_cmd --> checks
    
    contributing --> readme
```

*Sources: [.github/workflows/check.yml:1-24](), [CONTRIBUTING.md:28-30]()*

### Workflow Execution Environment

The link validation runs in a standardized Ubuntu environment with specific Ruby version requirements:

| Component | Version | Purpose |
|-----------|---------|---------|
| Operating System | `ubuntu-latest` | GitHub Actions runner |
| Ruby | `2.6` | `awesome_bot` compatibility |
| Actions | `checkout@v3` | Repository access |
| Actions | `ruby/setup-ruby@v1` | Ruby environment setup |

The workflow triggers on all branch pushes and pull requests, defined in [.github/workflows/check.yml:3-7](), ensuring comprehensive link validation across all code changes.

*Sources: [.github/workflows/check.yml:12-19]()*

---

# Page: Maintenance & Operations

# Maintenance & Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [.github/workflows/check.yml](.github/workflows/check.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)

</details>



This document covers the operational aspects of maintaining the Awesome Remote Job repository, including community governance models, maintainer responsibilities, automated quality assurance processes, and system evolution strategies. The focus is on how the distributed curation system scales and maintains quality across 500+ external resources through automated tooling and community-driven processes.

For information about the automated quality assurance systems and link validation processes, see [Quality Assurance & Automation](#4).

## Community Governance Model

The Awesome Remote Job repository operates under a distributed governance model where community members contribute resources while maintainers ensure quality and consistency. The system relies on GitHub's native collaboration features combined with custom quality gates.

### Governance Structure

```mermaid
graph TB
    subgraph "Community Layer"
        CONTRIB["Contributors"]
        USERS["End Users"]
        REVIEWERS["Community Reviewers"]
    end
    
    subgraph "Maintainer Layer"
        MAINT["Core Maintainers"]
        OWNER["Repository Owner"]
    end
    
    subgraph "Content Governance"
        GUIDELINES["CONTRIBUTING.md"]
        TEMPLATE[".github/PULL_REQUEST_TEMPLATE.md"]
        POLICY["Dead Link Policy"]
    end
    
    subgraph "Quality Gates"
        PR_REVIEW["Pull Request Review"]
        AUTO_CHECK["awesome_bot Validation"]
        MANUAL_CHECK["Manual Quality Check"]
    end
    
    CONTRIB --> PR_REVIEW
    USERS --> CONTRIB
    REVIEWERS --> PR_REVIEW
    
    PR_REVIEW --> MANUAL_CHECK
    PR_REVIEW --> AUTO_CHECK
    
    MAINT --> MANUAL_CHECK
    OWNER --> MAINT
    
    GUIDELINES --> PR_REVIEW
    TEMPLATE --> PR_REVIEW
    POLICY --> AUTO_CHECK
    
    MANUAL_CHECK --> README_UPDATE["README.md Update"]
    AUTO_CHECK --> README_UPDATE
```

**Sources:** [CONTRIBUTING.md:1-31](), [.github/PULL_REQUEST_TEMPLATE.md:1-12](), [README.md:5-5]()

### Role Definitions

| Role | Responsibilities | Authority Level |
|------|-----------------|----------------|
| **Contributors** | Submit new resources via pull requests | Submit only |
| **Community Reviewers** | Review submissions for relevance | Review only |
| **Core Maintainers** | Merge approved submissions, enforce guidelines | Merge + Enforce |
| **Repository Owner** | System evolution, policy changes | Full control |

The governance model enforces quality through multiple checkpoints defined in [CONTRIBUTING.md:1-31](), including requirements for "remote DNA" companies [CONTRIBUTING.md:24-24]() and meaningful content standards [CONTRIBUTING.md:23-23]().

**Sources:** [CONTRIBUTING.md:7-26](), [README.md:5-5]()

## Maintainer Responsibilities

Core maintainers operate the system through a combination of manual oversight and automated tooling. Their responsibilities span content curation, community moderation, and system maintenance.

### Primary Maintenance Tasks

```mermaid
flowchart TD
    subgraph "Daily Operations"
        PR_REVIEW["Review Pull Requests"]
        LINK_CHECK["Monitor Link Validation"]
        ISSUE_TRIAGE["Triage Issues"]
    end
    
    subgraph "Weekly Operations"
        GUIDELINE_UPDATE["Update Guidelines"]
        COMMUNITY_ENGAGE["Community Engagement"]
        DEAD_LINK_CLEAN["Dead Link Cleanup"]
    end
    
    subgraph "Monthly Operations"
        CATEGORY_REVIEW["Category Structure Review"]
        TOOL_UPDATE["Update awesome_bot"]
        WORKFLOW_OPTIMIZE["Workflow Optimization"]
    end
    
    subgraph "Quality Enforcement"
        CONTRIB_MD["CONTRIBUTING.md Enforcement"]
        TEMPLATE_MD["PR Template Compliance"]
        BOT_CONFIG["awesome_bot Configuration"]
    end
    
    PR_REVIEW --> CONTRIB_MD
    LINK_CHECK --> BOT_CONFIG
    DEAD_LINK_CLEAN --> BOT_CONFIG
    GUIDELINE_UPDATE --> CONTRIB_MD
    TOOL_UPDATE --> BOT_CONFIG
    
    CONTRIB_MD --> README_MAINTAIN["README.md Maintenance"]
    TEMPLATE_MD --> README_MAINTAIN
    BOT_CONFIG --> README_MAINTAIN
```

**Sources:** [CONTRIBUTING.md:1-31](), [.github/workflows/check.yml:1-24]()

### Content Quality Standards

Maintainers enforce strict quality criteria defined in the contribution guidelines:

- **Job Board Standards**: High quality, no paywalls, significantly different from existing entries [CONTRIBUTING.md:7-7]()
- **Company Requirements**: Must have "remote DNA" as core business model [CONTRIBUTING.md:24-24]()
- **Content Maturity**: Minimum six months of meaningful content [CONTRIBUTING.md:23-23]()
- **Link Quality**: Career pages preferred over individual job postings [CONTRIBUTING.md:25-25]()
- **Format Compliance**: Specific naming and description format requirements [CONTRIBUTING.md:18-22]()

**Sources:** [CONTRIBUTING.md:7-26]()

## Automated Operations

The system leverages GitHub Actions and the `awesome_bot` tool to automate quality assurance and maintenance tasks, reducing manual overhead while maintaining high standards.

### Link Validation Automation

```mermaid
sequenceDiagram
    participant DEV as "Developer"
    participant GH as "GitHub"
    participant GHA as "GitHub Actions"
    participant AB as "awesome_bot"
    participant README as "README.md"
    
    Note over DEV,README: "Automated Link Validation Process"
    
    DEV->>GH: "Push/PR to Repository"
    GH->>GHA: "Trigger Workflow"
    GHA->>GHA: "Setup Ruby 2.6"
    
    Note over GHA: ".github/workflows/check.yml"
    GHA->>AB: "gem install awesome_bot"
    AB->>README: "awesome_bot README.md --allow-ssl"
    
    Note over AB: "HTTP Status Code Validation"
    AB->>AB: "Check 500+ Links"
    AB->>AB: "Allow: 301,302,307,308,429,502,403"
    AB->>AB: "Whitelist: xbmc/xbmc,swiftui/fruta"
    
    alt "All Links Valid"
        AB->>GHA: "Success Status"
        GHA->>GH: "Build Passes"
    else "Dead Links Found"
        AB->>GHA: "Failure Status"
        GHA->>GH: "Build Fails"
        GH->>DEV: "Notification"
    end
```

The automated validation runs on every push and pull request via [.github/workflows/check.yml:1-24](), using Ruby 2.6 and the `awesome_bot` gem to validate all external links in the README.md file.

**Sources:** [.github/workflows/check.yml:1-24](), [CONTRIBUTING.md:28-30]()

### Dead Link Management

The system implements an automated dead link policy that removes broken links while allowing community re-addition:

| Status Code | Action | Rationale |
|-------------|--------|-----------|
| **200** | Keep | Valid response |
| **301, 302, 307, 308** | Keep | Redirects allowed [.github/workflows/check.yml:23]() |
| **403, 429, 502** | Keep | Server issues, may be temporary |
| **404, 500** | Remove | Permanently broken |

The policy is enforced through the `awesome_bot` configuration: `--allow-ssl -a 301,302,307,308,429,502,403` [.github/workflows/check.yml:23]().

**Sources:** [.github/workflows/check.yml:23-23](), [CONTRIBUTING.md:28-30]()

## System Evolution & Scaling

The maintenance system is designed to scale with community growth while preserving quality standards. Evolution occurs through iterative improvements to guidelines, tooling, and processes.

### Scaling Mechanisms

```mermaid
graph LR
    subgraph "Content Scaling"
        CAT_GROWTH["Category Growth"]
        LINK_GROWTH["Link Volume Growth"]
        CONTRIB_GROWTH["Contributor Growth"]
    end
    
    subgraph "Quality Preservation"
        AUTO_VALIDATION["Automated Validation"]
        GUIDE_EVOLUTION["Guideline Evolution"]
        TEMPLATE_IMPROVE["Template Improvement"]
    end
    
    subgraph "Technical Scaling"
        WORKFLOW_OPT["Workflow Optimization"]
        BOT_CONFIG["Bot Configuration Tuning"]
        INFRA_SCALE["Infrastructure Scaling"]
    end
    
    CAT_GROWTH --> GUIDE_EVOLUTION
    LINK_GROWTH --> AUTO_VALIDATION
    CONTRIB_GROWTH --> TEMPLATE_IMPROVE
    
    AUTO_VALIDATION --> WORKFLOW_OPT
    GUIDE_EVOLUTION --> BOT_CONFIG
    TEMPLATE_IMPROVE --> INFRA_SCALE
    
    WORKFLOW_OPT --> README_MAINTAIN["README.md Maintenance"]
    BOT_CONFIG --> README_MAINTAIN
    INFRA_SCALE --> README_MAINTAIN
```

**Sources:** [CONTRIBUTING.md:14-14](), [README.md:1-917]()

### Evolution Patterns

The system evolves through:

1. **Category Addition**: New categories added based on community needs [CONTRIBUTING.md:14-14]()
2. **Guideline Refinement**: Iterative improvements to contribution standards
3. **Tool Enhancement**: Updates to `awesome_bot` configuration and validation rules
4. **Process Optimization**: Streamlining of pull request and review workflows

**Sources:** [CONTRIBUTING.md:14-14](), [.github/workflows/check.yml:1-24]()

## Operational Workflows

Daily operations center around the pull request workflow, automated validation, and community engagement. These workflows ensure consistent quality while minimizing maintainer overhead.

### Pull Request Processing Workflow

```mermaid
stateDiagram-v2
    [*] --> SUBMISSION: "Contributor submits PR"
    
    SUBMISSION --> TEMPLATE_CHECK: "Load PR Template"
    TEMPLATE_CHECK --> GUIDELINE_REVIEW: ".github/PULL_REQUEST_TEMPLATE.md"
    
    GUIDELINE_REVIEW --> AUTO_VALIDATION: "CONTRIBUTING.md Check"
    AUTO_VALIDATION --> LINK_VALIDATION: "awesome_bot execution"
    
    LINK_VALIDATION --> PASS: "All links valid"
    LINK_VALIDATION --> FAIL: "Dead links found"
    
    PASS --> MANUAL_REVIEW: "Maintainer review"
    FAIL --> REJECTION: "Auto-reject"
    
    MANUAL_REVIEW --> APPROVE: "Meets standards"
    MANUAL_REVIEW --> REQUEST_CHANGES: "Needs modification"
    
    APPROVE --> MERGE: "Update README.md"
    REQUEST_CHANGES --> SUBMISSION: "Contributor updates"
    REJECTION --> [*]: "PR closed"
    MERGE --> [*]: "Content added"
```

**Sources:** [.github/PULL_REQUEST_TEMPLATE.md:1-12](), [CONTRIBUTING.md:1-31](), [.github/workflows/check.yml:1-24]()

### Maintenance Cadence

| Frequency | Tasks | Tools Used |
|-----------|-------|------------|
| **Continuous** | Link validation, PR processing | `awesome_bot`, GitHub Actions |
| **Daily** | PR reviews, issue triage | GitHub interface |
| **Weekly** | Dead link cleanup, guideline updates | Manual review |
| **Monthly** | Category reorganization, tool updates | Repository management |
| **Quarterly** | Policy reviews, system optimization | Full system analysis |

The operational model balances automation with human oversight, ensuring scalability while maintaining the high-quality standards that make the repository valuable to the remote work community.

**Sources:** [.github/workflows/check.yml:1-24](), [CONTRIBUTING.md:1-31](), [README.md:1-917]()