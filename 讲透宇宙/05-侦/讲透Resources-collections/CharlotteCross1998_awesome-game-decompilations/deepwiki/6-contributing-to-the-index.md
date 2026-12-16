<!-- source: DeepWiki mcp.deepwiki.com · repo CharlotteCross1998/awesome-game-decompilations · page 6 Contributing to the Index · fetched 2026-11-16 -->

# Contributing to the Index

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This page provides a high-level guide for contributors wishing to add new projects to the `awesome-game-decompilations` repository. As a curated index, the repository follows strict formatting and organizational rules to ensure that end-users can easily find and identify the status of various decompilation, recompilation, and disassembly efforts.

### Contribution Overview

The lifecycle of a contribution typically follows a standard path: identification of a project, formatting the entry, performing an AI audit, and placing it within the repository structure. Because the repository is currently "Under construction" [README.md:12-15](), new entries are often staged before being moved to their final platform-specific categories.

#### Workflow Diagram: Contribution Pipeline

```mermaid
graph TD
    subgraph "Natural Language Space"
    A["New Project Identified"] --> B["Format Entry"]
    B --> C["AI Audit Step"]
    end

    subgraph "Code Entity Space (README.md)"
    C --> D["Uncategorised Section"]
    D --> E["Console-Specific Section"]
    E --> F["Alphabetical Sort"]
    end

    style D stroke-dasharray: 5 5
```
Sources: [README.md:1-15](), [README.md:105-106]()

### Standard Entry Format

All entries in the index must follow a specific Markdown list format to maintain consistency. This format includes the game title as a hyperlink to the source repository. If a project has been identified as using AI tools for code generation, it must be prefixed with a specific warning emoji.

For detailed specifications on naming conventions and link requirements, see [Entry Format & Categorization Rules](#6.1).

**Example Entry Structure:**
- `- [Game Title](URL)`
- `- [⚠️ Game Title (AI Assisted)](URL)`

Sources: [README.md:18-19](), [README.md:58-59]()

### Categorization Hierarchy

The repository is organized by target hardware platform (e.g., `## NES / Famicom`, `## Nintendo 64`). Within each platform section, games are listed alphabetically. 

For projects that are new or whose target platform is not yet formally categorized in the main list, the `## Uncategorised` section serves as a staging area. Contributors are encouraged to place new entries here if they are unsure of the final placement.

For details on platform sections and the sorting logic, see [Entry Format & Categorization Rules](#6.1).

#### Mapping Hierarchy to README Sections

```mermaid
graph TD
    ROOT["README.md"] --> C_SEC["## Consoles"]
    C_SEC --> N64["## Nintendo 64"]
    C_SEC --> GCN["## Nintendo Gamecube"]
    ROOT --> UNC["## Uncategorised"]
    
    N64 --> ITEM1["- [Animal Forest](...)"]
    UNC --> ITEM2["- [Captain Toad](...)"]
```
Sources: [README.md:44-62](), [README.md:105-110]()

### AI Disclosure Policy

The repository maintains a mandatory transparency policy regarding the use of Artificial Intelligence in programming. While AI-assisted projects are permitted, they must be clearly disclosed to the end-user using the `⚠️` emoji. 

Contributors must perform a brief audit of the target repository's README or commit history to check for AI involvement. When in doubt, or to report a missing disclosure, contributors should use the dedicated community discussion channel.

For the step-by-step audit process and reporting instructions, see [AI Disclosure Workflow](#6.2).

Sources: [README.md:7-9]()

### Community and Policy Discussions

Technical policy decisions, such as the AI disclosure mandate or major restructuring of the index, are handled via GitHub Discussions. If a contributor is unsure about the validity of a project (e.g., whether it qualifies as a "decompilation" versus a "reimplementation"), they should consult the community before submitting a Pull Request.

- **Policy Discussion:** [GitHub Discussion #31](https://github.com/CharlotteCross1998/awesome-game-decompilations/discussions/31)

Sources: [README.md:9]()

---

