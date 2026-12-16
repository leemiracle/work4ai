<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 1 Home · fetched 2026-11-19 -->

# Home

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This wiki documents the **Awesome Claude Skills** repository, a curated catalog of Claude Skills, community resources, and related tools. The repository serves as a discovery hub for the Claude Skills ecosystem, cataloging skills maintained by Anthropic, community collections, and individual contributions.

This page provides an overview of the repository's purpose, architecture, and position within the Claude Skills ecosystem. For detailed information about specific topics:
- For the core concept and definition, see [What are Claude Skills](#1.1)
- For a comparison with other extension methods, see [Skills vs MCP vs System Prompts](#1.2)
- For installation and setup, see [Getting Started](#2)
- For internal structure and execution models, see [Skill Architecture](#3)
- For development workflows, see [Creating Skills](#4)
- For security guidance, see [Security](#7)
- For contributing to this repository, see [Contributing to This Repository](#8)

## Repository Purpose and Scope

The `awesome-claude-skills` repository is a **curation and discovery platform**, not a skills hosting platform. It catalogs skills distributed across multiple sources while providing documentation, best practices, and contribution guidelines [README.md:1-14]().

The repository does not:
- Host the actual skill files (except documentation).
- Provide skill execution infrastructure.
- Manage skill versions or dependencies.

The repository does:
- Catalog available skills from official and community sources [README.md:59-126]().
- Link to external skill repositories and collections.
- Document skill creation and usage patterns.
- Provide security guidance for skill vetting.
- Facilitate community contributions through pull requests [README.md:11]().

**Sources:** [README.md:1-14](), [README.md:59-126]()

## Claude Skills Technical Overview

Claude Skills are specialized folders containing instructions, scripts, and resources that Claude dynamically discovers and loads when relevant to tasks [README.md:15-18](). They teach Claude how to perform tasks in a repeatable way.

### Skill Folder Structure

A skill is defined by a standardized directory structure, primarily centered around a `SKILL.md` file [README.md:17]().

```mermaid
graph LR
    subgraph "Skill Folder [e.g. skills/docx/]"
        SkillFolder["Skill Root Directory"]
        SKILLMD["SKILL.md"]
        ScriptsDir["scripts/"]
        ResourcesDir["resources/"]
    end
    
    subgraph "SKILL.md [Core Logic]"
        Frontmatter["YAML Frontmatter<br/>(name, description)"]
        Instructions["Markdown Instructions<br/>(Usage, Examples)"]
    end
    
    subgraph "Assets"
        Scripts["Executable Scripts<br/>(Python, JS, etc.)"]
        Resources["Supporting Files<br/>(Templates, JSON)"]
    end
    
    SkillFolder --> SKILLMD
    SkillFolder --> ScriptsDir
    SkillFolder --> ResourcesDir
    
    SKILLMD --> Frontmatter
    SKILLMD --> Instructions
    
    ScriptsDir --> Scripts
    ResourcesDir --> Resources
```

### Progressive Disclosure Architecture

Skills employ a **progressive disclosure architecture** to maintain efficiency and prevent context window exhaustion [README.md:21-27]():

1.  **Metadata loading** (~100 tokens): Claude scans available Skills via the `description` in the YAML frontmatter to identify relevant matches [README.md:23]().
2.  **Full instructions** (<5k tokens): The complete `SKILL.md` content loads only when Claude determines the Skill applies to the current prompt [README.md:24]().
3.  **Bundled resources**: Executable scripts and supplementary files load only as needed during task execution [README.md:25]().

**Sources:** [README.md:15-27]()

## Ecosystem Topology

The repository operates as a hub-and-spoke discovery layer, connecting users to distributed skill sources across different Claude execution environments.

```mermaid
graph TB
    subgraph "Claude Execution Platforms"
        ClaudeWeb["Claude.ai Web Interface<br/>Settings > Capabilities"]
        ClaudeCode["Claude Code CLI<br/>/plugin commands"]
        ClaudeAPI["Claude API<br/>/v1/skills endpoint"]
    end
    
    subgraph "awesome-claude-skills [This Repo]"
        Catalog["README.md Catalog"]
        Guidelines["CONTRIBUTING.md"]
    end
    
    subgraph "Distributed Skill Sources"
        OfficialRepo["anthropics/skills<br/>(Official Skills)"]
        Superpowers["obra/superpowers<br/>(Core Library)"]
        IndividualRepos["Community Repositories<br/>(ios-simulator, playwright, etc.)"]
    end
    
    Catalog -. "Catalogs" .-> OfficialRepo
    Catalog -. "Catalogs" .-> Superpowers
    Catalog -. "Catalogs" .-> IndividualRepos
    
    OfficialRepo --> ClaudeWeb
    OfficialRepo --> ClaudeCode
    OfficialRepo --> ClaudeAPI
    
    Superpowers --> ClaudeCode
    
    IndividualRepos --> ClaudeCode
    IndividualRepos --> ClaudeAPI
    
    ClaudeWeb -. "Enables" .-> Users["Users & Developers"]
    ClaudeCode -. "Enables" .-> Users
    ClaudeAPI -. "Enables" .-> Users
```

### Access and Installation Methods

Skills are accessible via three primary methods [README.md:29-50]():

| Interface | Installation / Access Method | Scope |
| :--- | :--- | :--- |
| **Claude.ai Web** | Settings > Capabilities > Skills Toggle [README.md:31-36]() | Browse/Upload custom skills |
| **Claude Code CLI** | `/plugin marketplace add` or `/plugin add` [README.md:40-46]() | Install from marketplace or local |
| **Claude API** | `/v1/skills` endpoint [README.md:48-50]() | Programmatic integration |

**Sources:** [README.md:29-57]()

## Catalog Organization

The `README.md` organizes the ecosystem into several distinct tiers of functionality:

### 1. Official Skills
Maintained by Anthropic, these focus on core productivity and creative tasks:
*   **Document Manipulation**: `docx`, `pdf`, `pptx`, `xlsx` [README.md:61-68]().
*   **Design**: `algorithmic-art`, `canvas-design`, `slack-gif-creator` [README.md:70-74]().
*   **Development**: `frontend-design`, `web-artifacts-builder`, `mcp-builder`, `webapp-testing` [README.md:76-81]().
*   **Skill Creation**: The `skill-creator` tool itself [README.md:88-90]().

### 2. Community Collections
Large-scale libraries that extend Claude's core capabilities:
*   **obra/superpowers**: A library of 20+ skills including `/brainstorm`, `/write-plan`, and `/execute-plan` [README.md:101-105]().
*   **obra/superpowers-lab**: Experimental techniques and refined skills [README.md:107-111]().

### 3. Individual Skills
Targeted solutions for specific technical niches, such as `ios-simulator-skill`, `ffuf-web-fuzzing`, and `claude-d3js-skill` [README.md:113-126]().

**Sources:** [README.md:59-126]()

## Navigation to Detailed Documentation

For deeper technical coverage, visit the following child pages:

*   **[What are Claude Skills](#1.1)**: Explains the "Portable Expertise" concept and the structural requirements of a skill folder.
*   **[Skills vs MCP vs System Prompts](#1.2)**: A technical comparison of extension paradigms, explaining when to use the Skills execution model versus the Model Context Protocol (MCP).

**Sources:** [README.md:15-27](), [README.md:234-259]()

---

