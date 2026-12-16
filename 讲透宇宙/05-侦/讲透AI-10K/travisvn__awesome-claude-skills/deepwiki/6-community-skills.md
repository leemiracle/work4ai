<!-- source: DeepWiki mcp.deepwiki.com · repo travisvn/awesome-claude-skills · page 6 Community Skills · fetched 2026-11-19 -->

# Community Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page documents community-maintained Claude Skills—third-party extensions created and distributed by individuals and organizations outside of Anthropic. Community skills extend Claude's capabilities through specialized workflows, development patterns, and domain-specific expertise contributed by the broader ecosystem.

For official Anthropic-maintained skills, see [Official Skills](#5). For security considerations when using community skills, see [Security](#7). For creating your own skills, see [Creating Skills](#4).

**Sources:** [README.md:92-127]()

---

## Community Skills Ecosystem

Community skills exist in a distributed ecosystem spanning individual repositories, curated collections, and marketplace plugins. Unlike official skills which are centrally maintained, community skills are distributed across GitHub repositories with varying levels of maturity, documentation, and verification.

### Distribution and Discovery Architecture

The ecosystem operates on a hub-and-spoke model where `awesome-claude-skills` acts as a curated discovery layer pointing to distributed skill sources. The `superpowers-marketplace` plugin provides packaged access to the `obra/superpowers` ecosystem through Claude Code's marketplace commands.

```mermaid
graph TB
    subgraph "Skill Sources (Code Entity Space)"
        OfficialSkills["anthropics/skills<br/>(Official Repository)"]
        SuperpowersCore["obra/superpowers<br/>(Core Collection)"]
        SuperpowersSkills["obra/superpowers-skills<br/>(Community Editable)"]
        SuperpowersLab["obra/superpowers-lab<br/>(Experimental)"]
        IndividualRepos["Individual Repositories<br/>(ios-simulator-skill, ffuf-web-fuzzing, etc.)"]
    end
    
    subgraph "Marketplace & CLI (System Space)"
        CLIMarketplace["/plugin marketplace add"]
        CLILocal["/plugin add /path"]
        SuperpowersMarket["obra/superpowers-marketplace"]
    end
    
    subgraph "Installation Methods"
        WebUI["claude.ai Settings > Capabilities"]
        API["/v1/skills API endpoint"]
    end
    
    subgraph "Discovery Layer"
        AwesomeList["travisvn/awesome-claude-skills<br/>README.md"]
    end
    
    OfficialSkills -.cataloged by.-> AwesomeList
    SuperpowersCore -.cataloged by.-> AwesomeList
    SuperpowersLab -.cataloged by.-> AwesomeList
    IndividualRepos -.cataloged by.-> AwesomeList
    
    SuperpowersCore --> SuperpowersMarket
    SuperpowersLab --> SuperpowersMarket
    
    SuperpowersMarket --> CLIMarketplace
    IndividualRepos --> CLILocal
    AwesomeList --> WebUI
    
    CLIMarketplace --> ClaudeCode["Claude Code CLI"]
    CLILocal --> ClaudeCode
    WebUI --> ClaudeDesktop["Claude Desktop/Web"]
```

**Sources:** [README.md:31-50](), [README.md:101-112](), [README.md:115-127]()

---

## Collections & Libraries

### Superpowers Collection

The `obra/superpowers` collection is a comprehensive skills library for Claude Code containing 20+ battle-tested skills focused on development workflows, TDD patterns, and collaborative programming. It introduces specific commands like `/brainstorm` and `/write-plan` to the Claude environment.

For details, see [Superpowers Collection](#6.1).

**Key Components:**
- **Main Repository:** `github.com/obra/superpowers` [README.md:101]()
- **Marketplace Plugin:** `obra/superpowers-marketplace` [README.md:105]()
- **Core Commands:** `/brainstorm`, `/write-plan`, `/execute-plan` [README.md:102]()

**Sources:** [README.md:101-106]()

### Superpowers Lab

The `superpowers-lab` repository contains experimental skills for the Claude Code Superpowers ecosystem. These skills use cutting-edge techniques still under refinement and may change over time as patterns are validated.

For details, see [Superpowers Lab](#6.2).

**Key Characteristics:**
- Experimental techniques and patterns [README.md:108]()
- Higher change frequency than the core collection [README.md:108]()
- Accessible via the `superpowers-marketplace` plugin [README.md:110]()

**Sources:** [README.md:107-111]()

---

## Notable Individual Skills

Individual community skills are standalone repositories maintained by independent developers. These skills target specific use cases not covered by official skills or larger collections, ranging from security fuzzing to mobile simulation.

For details, see [Notable Individual Skills](#6.3).

### High-Level Skill Mapping

The following diagram bridges specific community repositories (Code Entity Space) to their functional domains in the Claude ecosystem (Natural Language Space).

```mermaid
graph LR
    subgraph "Functional Domains (Natural Language)"
        MobileDev["Mobile Development & Testing"]
        Security["Penetration Testing & Fuzzing"]
        Automation["Browser & Web Automation"]
        DataViz["Data Visualization"]
        Science["Scientific Research"]
    end
    
    subgraph "Community Repositories (Code Entities)"
        IOSSim["conorluddy/ios-simulator-skill"]
        FFuf["jthack/ffuf_claude_skill"]
        Playwright["lackeyjb/playwright-skill"]
        D3js["chrisvoncsefalvay/claude-d3js-skill"]
        Scientific["K-Dense-AI/claude-scientific-skills"]
    end
    
    IOSSim --> MobileDev
    FFuf --> Security
    Playwright --> Automation
    D3js --> DataViz
    Scientific --> Science
```

### Notable Skills Summary

| Skill | Repository | Key Capability |
|-------|-----------|----------------|
| **ios-simulator-skill** | `conorluddy/ios-simulator-skill` | iOS app building and navigation [README.md:119]() |
| **ffuf-web-fuzzing** | `jthack/ffuf_claude_skill` | Expert guidance for ffuf web fuzzing [README.md:120]() |
| **playwright-skill** | `lackeyjb/playwright-skill` | Browser automation using Playwright [README.md:121]() |
| **claude-d3js-skill** | `chrisvoncsefalvay/claude-d3js-skill` | Visualizations in d3.js [README.md:122]() |
| **loki-mode** | `asklokesh/claudeskill-loki-mode` | Multi-agent autonomous startup system [README.md:125]() |

**Sources:** [README.md:117-126]()

---

## Installation and Trust

### Installation Methods by Platform

Community skills are installed differently depending on the user's interface:

*   **Claude Code CLI**: Uses `/plugin marketplace add` for collections or `/plugin add <path|url>` for individual repositories [README.md:42-45]().
*   **Claude.ai Web**: Managed via **Settings > Capabilities** by uploading skill folders or `SKILL.md` files [README.md:33-35]().
*   **Claude API**: Programmatic access via the `/v1/skills` endpoint [README.md:50]().

### Security Warning

All community skills are subject to the security warning in the repository:

> [!Warning]
> Skills can execute arbitrary code in Claude's environment. [README.md:94-97]()

For comprehensive security guidance including skill auditing procedures, see [Security](#7).

**Sources:** [README.md:31-50](), [README.md:94-98]()

---

