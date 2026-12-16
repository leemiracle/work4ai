<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-openclaw-skills · page 2 Architecture · fetched 2026-11-19 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



This document provides a high-level overview of the OpenClaw skills ecosystem architecture, including the platform runtime, skill registry, quality filtering pipeline, and installation mechanisms [README.md:32-35](). For detailed information about specific subsystems, see the child pages: [Ecosystem Overview](#2.1), [Curation and Filtering Pipeline](#2.2), [Security Architecture](#2.3), [Skill Lifecycle](#2.4), [Installation Methods](#2.5), [Multi-Agent Collaboration](#2.6), and [Integration and Deployment](#2.7).

## System Overview

The OpenClaw skills ecosystem is a locally-running AI assistant platform that extends its capabilities through a curated marketplace of community-built skills [README.md:32-35](). The architecture implements a quality funnel where a public registry (`ClawHub`) containing thousands of total skills flows through filtering to produce a curated catalog of ~5,200 skills [README.md:11-18](), [README.md:70-80]().

### High-Level Architecture

The following diagram bridges natural language concepts to code entity space, utilizing actual file paths, CLI commands, and registry names present in the codebase.

```mermaid
graph TB
    subgraph "UserEnvironment" ["User Environment"]
        User["User/Developer"]
        LocalAgent["OpenClaw Agent<br/>Local Runtime"]
    end
    
    subgraph "SkillStorage" ["Skill Storage - Three-Tier Priority"]
        Workspace["[project]/skills/<br/>Workspace Skills<br/>(Priority 1)"]
        Global["~/.openclaw/skills/<br/>Global Skills<br/>(Priority 2)"]
        Bundled["Bundled Skills<br/>Factory Defaults<br/>(Priority 3)"]
    end
    
    subgraph "DiscoveryLayer" ["Discovery Layer"]
        AwesomeList["awesome-openclaw-skills<br/>README.md<br/>5,200+ curated skills"]
        CategoryPages["Category Sections<br/>README.md sections"]
    end
    
    subgraph "QualityFunnel" ["Quality Funnel"]
        ClawHub["ClawHub Registry<br/>Public skills registry"]
        FilterPipeline["Filtering Pipeline<br/>7,215 skills excluded"]
        OfficialRepo["github.com/openclaw/skills<br/>Official Repository"]
    end
    
    subgraph "InstallationMethods" ["Installation Methods"]
        OCLI["openclaw skills install [slug]"]
        CCLI["npx clawhub install [slug]"]
        Manual["Manual Copy to<br/>filesystem"]
        Chat["GitHub URL in Chat<br/>Auto-setup"]
    end
    
    subgraph "SecurityLayer" ["Security Layer"]
        VirusTotal["VirusTotal Partnership<br/>Malware Scanning"]
        Snyk["Snyk Scanner<br/>Dependency Checks"]
        TrustHub["Agent Trust Hub<br/>Trust Scoring"]
    end
    
    User -->|interacts with| LocalAgent
    LocalAgent -->|loads skills| Workspace
    LocalAgent -->|loads skills| Global
    LocalAgent -->|loads skills| Bundled
    
    User -->|discovers| AwesomeList
    AwesomeList -->|organized by| CategoryPages
    
    AwesomeList -->|curated from| ClawHub
    ClawHub -->|filtered by| FilterPipeline
    FilterPipeline -->|accepts to| OfficialRepo
    
    User -->|installs via| OCLI
    User -->|installs via| CCLI
    User -->|installs via| Manual
    User -->|installs via| Chat
    
    OCLI --> Global
    CCLI --> Global
    Manual --> Workspace
    Chat --> Global
    
    ClawHub -.->|scanned by| VirusTotal
    AwesomeList -.->|verified by| Snyk
    AwesomeList -.->|scored by| TrustHub
```

Sources: [README.md:11-19](), [README.md:32-35](), [README.md:38-62](), [README.md:70-80](), [README.md:150-155]()

## Core Components

### Skill Registry Hierarchy

| Registry | Count | Purpose | Location |
|----------|-------|---------|----------|
| ClawHub | Public | Public registry, all submitted skills | `https://clawhub.ai/` [README.md:84-84]() |
| Awesome List | ~5,200 | Curated, quality-filtered subset | This repository [README.md:18-18]() |

The filtering removes **7,215 skills** across five categories: spam (4,065), duplicates (1,040), low-quality (851), crypto/finance (886), and malicious (373) [README.md:71-80]().

For details on the ecosystem components, see [Ecosystem Overview](#2.1).

Sources: [README.md:18-18](), [README.md:71-80](), [README.md:84-84]()

### Skill Storage and Loading Priority

The local runtime resolves skills using a specific directory priority to ensure project-specific modifications take precedence [README.md:61-62]().

```mermaid
graph LR
    subgraph "SkillResolutionOrder" ["Skill Resolution Order"]
        Request["Skill Request"]
        Check1["Check Workspace<br/>[project]/skills/"]
        Check2["Check Global<br/>~/.openclaw/skills/"]
        Check3["Check Bundled<br/>Factory Defaults"]
        Load["Load Skill"]
        NotFound["Error: Skill Not Found"]
    end
    
    Request --> Check1
    Check1 -->|"Found"| Load
    Check1 -->|"Not Found"| Check2
    Check2 -->|"Found"| Load
    Check2 -->|"Not Found"| Check3
    Check3 -->|"Found"| Load
    Check3 -->|"Not Found"| NotFound
```

**Priority System**:
1. **Workspace**: `<project>/skills/` - Project-specific overrides [README.md:59-62]()
2. **Global**: `~/.openclaw/skills/` - User-wide installations [README.md:58-62]()
3. **Bundled**: Factory defaults shipped with OpenClaw [README.md:61-62]()

For installation specifics, see [Installation Methods](#2.5).

Sources: [README.md:56-62]()

## Skill Discovery and Installation Flow

The following diagram maps the user journey to specific code artifacts and CLI interfaces.

```mermaid
graph TB
    subgraph "DiscoveryPhase" ["Discovery Phase"]
        Browse["Browse README.md<br/>Table of Contents"]
        FindSkill["Find Skill<br/>e.g., steipete/slack"]
        CheckLinks["Check Links<br/>ClawHub Link"]
    end
    
    subgraph "InstallationPhase" ["Installation Phase"]
        Method{Choose Method}
        OCLI["openclaw skills install [slug]"]
        CCLI["npx clawhub install [slug]"]
        Manual["Copy to filesystem<br/>~/.openclaw/skills/"]
        Chat["Paste GitHub URL<br/>in agent chat"]
    end
    
    subgraph "ValidationPhase" ["Validation Phase"]
        Load["Agent loads skill"]
        Use["Skill available"]
    end
    
    Browse --> FindSkill
    FindSkill --> CheckLinks
    CheckLinks --> Method
    
    Method -->|"Option 1"| OCLI
    Method -->|"Option 2"| CCLI
    Method -->|"Option 3"| Manual
    Method -->|"Option 4"| Chat
    
    OCLI --> Load
    CCLI --> Load
    Manual --> Load
    Chat --> Load
    
    Load --> Use
```

**Installation Methods**:

| Method | Command/Action | Target Directory | Use Case |
|--------|----------------|------------------|----------|
| OpenClaw CLI | `openclaw skills install <skill-slug>` | `~/.openclaw/skills/` | Standard workspace installation [README.md:41-43]() |
| ClawHub CLI | `npx clawhub install <skill-slug>` | Registry-managed folder | External/Standalone usage [README.md:47-50]() |
| Manual Copy | Copy folder to skills directory | Workspace or Global [README.md:56-60]() | Developers, manual testing [README.md:52-60]() |
| Chat-based | Paste GitHub URL in chat | `~/.openclaw/skills/` | Seamless background setup [README.md:63-66]() |

For details on skill lifecycles, see [Skill Lifecycle](#2.4).

Sources: [README.md:38-66]()

## Quality and Security Pipeline

Skills undergo a multi-stage filtering process before inclusion in the Awesome list, filtering out spam, duplicates, low-quality entries, crypto/finance, and malicious contributions [README.md:71-80]().

**Security Policy**: Skills are curated under a **curated, not audited** philosophy [README.md:146-148](). OpenClaw's **VirusTotal partnership** provides automated scanning, complemented by tools like the **Snyk Skill Security Scanner** and **Agent Trust Hub** [README.md:149-155]().

For details on curation, see [Curation and Filtering Pipeline](#2.2) and [Security Architecture](#2.3).

Sources: [README.md:70-80](), [README.md:146-155]()

## External Integrations

### 🕸️ Web Data and Search
- **Crawlbase**: Web data infrastructure with MCP server support (`crawl`, `crawl_markdown`, `crawl_screenshot`) [README.md:91-98]().
- **SerpApi**: Real-time Google Search, YouTube, Amazon Product, and web search data through a single API [README.md:101-108]().

### 🛡️ Security Auditing
- **trentclaw**: Audits OpenClaw configurations, installed skills, and custom code, returning fixes as diffs [README.md:111-118]().

For deeper integration and multi-agent options, see [Multi-Agent Collaboration](#2.6) and [Integration and Deployment](#2.7).

Sources: [README.md:91-118]()

## Related Pages

For detailed information about specific architectural subsystems, see:

- [Ecosystem Overview](#2.1) - Detailed component breakdown
- [Curation and Filtering Pipeline](#2.2) - Five-stage filtering process
- [Security Architecture](#2.3) - Defense-in-depth security model
- [Skill Lifecycle](#2.4) - Publication and contribution pipeline
- [Installation Methods](#2.5) - Installation paths and priority system
- [Multi-Agent Collaboration](#2.6) - Agent-to-agent protocols and marketplaces
- [Integration and Deployment](#2.7) - Composio, LLM providers, hosting options

---

